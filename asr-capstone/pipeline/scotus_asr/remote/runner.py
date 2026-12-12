"""The loop: rent a pod, check it works, send pieces, save answers, stop in time.

One session, start to finish:
1. Read the balance. Refuse to start if one hour of the card plus the floor is
   more than is left.
2. Rent the pod (or reuse a live one) and wait for the model server, following its
   setup log. The money rules apply during setup too.
3. The smoke gates, on the first session of a run (see `smoke`). Any failure ends
   the session and terminates the pod.
4. Send pieces, a pool of workers at a time, recording by recording. Each answer is
   saved the moment it arrives; a recording is assembled when its last piece is in.
5. Every minute: a progress line (balance, spend, speed, what is left, the projected
   cost to finish), and the budget guard. A `remote-STOP` file in the run folder
   also stops it, cleanly.
6. Stop sending, let the pieces in flight finish (each takes seconds), terminate.

Workers: starts at 12. Each proxy timeout or server error halves it (to no fewer
than 2); a long clean stretch with quick answers adds 2, up to 32.
"""

from __future__ import annotations

import logging
import re
import threading
import time
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from dataclasses import asdict
from pathlib import Path
from typing import Any

import requests

from ..asr.base import compression_ratio, loop_settings, looks_like_a_loop
from ..store import atomic_write_json, read_json
from . import chunks
from .budget import BudgetGuard, can_start
from .chunks import Piece
from .nemotron_client import (COLLAPSE_MAX_PERIOD, COLLAPSE_MIN_COPIES, COLLAPSE_MIN_WORDS,
                              LONG_MAX_TOKENS, LONG_REQUEST_TIMEOUT, MAX_TOKENS, MODEL,
                              PROMPTS, REQUEST_TIMEOUT, FatalError, NemotronClient,
                              RetryableError, collapse_repeats)
from .pod import (DIRECT_PORTS, GPU_CANDIDATES, PROXY_PORTS, PodSession, SetupFailed,
                  proxy_url)
from .runpod_api import RunPodApi
from .work import WorkSet

logger = logging.getLogger(__name__)

TEMPERATURES = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
#: A piece is sent this many times over a flaky connection before it is left for the
#: next session.
PIECE_ATTEMPTS = 4
#: This many pieces in a row that the server refuses outright ends the session: the
#: same request is failing for a reason sending more will not fix.
MAX_FATAL_IN_A_ROW = 5
PROGRESS_EVERY = 60.0
BALANCE_EVERY = 120.0


#: Pieces longer than this are "whole recordings" (NVIDIA's 55-minute layout): one
#: greedy decode and NVIDIA's loop clean-up, not the temperature retries, whose
#: thresholds were measured on 100-600 s chunks and misfire on an hour of text.
LONG_PIECE_SECONDS = 600.0


def engine_name(prompt: str, precision: str, chunk: float = 280.0) -> str:
    """The name in the transcript files: precision, prompt and piece length are part
    of the result."""
    name = "Nemotron-3.5-Transcribe-30B-A4B"
    if precision == "fp8":
        name += "-FP8"
    if prompt != "verbatim":
        name += f"-{prompt}"
    if chunk != 280.0:
        name += f"-{int(chunk)}s"
    return name


def _send(client, piece, audio, session, temperature):
    """One request, retried over a flaky connection; a FatalError goes up."""
    for attempt in range(1, PIECE_ATTEMPTS + 1):
        try:
            return client.transcribe(audio, piece.offset, piece.seconds,
                                     temperature=temperature, session=session)
        except RetryableError:
            if attempt == PIECE_ATTEMPTS:
                raise
            time.sleep(3 * attempt)


def transcribe_long_piece(client: NemotronClient, piece: Piece, audio: bytes,
                          session: requests.Session) -> dict[str, Any]:
    """A whole-recording piece, as NVIDIA runs its long-form benchmark: greedy, once,
    then long exact repetitions collapsed (`collapse_repeats`)."""
    answer = _send(client, piece, audio, session, 0.0)
    words, dropped = collapse_repeats(answer.words)
    if dropped:
        logger.warning("[%s] piece %d: collapsed a repetition loop (%d words dropped).",
                       piece.docket, piece.index, dropped)
    text = "".join(w.text for w in words).strip()
    return {
        "text": text, "words": [asdict(w) for w in words], "temperature": 0.0,
        "compression_ratio": compression_ratio(text), "loop_suspected": dropped > 0,
        "loop_words_dropped": dropped, "alignment_error": answer.alignment_error,
        "timed_words": answer.timed_words, "interpolated_words": answer.interpolated_words,
        "output_tokens": answer.output_tokens, "latency": round(answer.latency, 3),
        "requests": 1,
    }


def transcribe_piece(client: NemotronClient, piece: Piece, audio: bytes,
                     session: requests.Session) -> dict[str, Any]:
    """One piece, with the loop check every engine here gets.

    Greedy first. A piece that comes back looking like a repetition loop (or empty,
    from a stretch long enough to hold words) is decoded again at the next
    temperature; if none passes, the least repetitive is kept. Retryable errors are
    retried here with a short back-off; a FatalError goes up. Whole-recording pieces
    go to `transcribe_long_piece` instead.
    """
    if piece.seconds > LONG_PIECE_SECONDS:
        return transcribe_long_piece(client, piece, audio, session)
    attempts = []
    for temperature in TEMPERATURES:
        answer = _send(client, piece, audio, session, temperature)
        ratio = compression_ratio(answer.text)
        bad, why = looks_like_a_loop(answer.text, piece.seconds)
        if not answer.text.strip() and piece.seconds >= 20:
            bad, why = True, "no words at all"
        attempts.append((ratio, temperature, answer, why))
        if not bad:
            break
        logger.warning("[%s] piece %d at temperature %.1f: %s. Decoding it again.",
                       piece.docket, piece.index, temperature, why)
    ratio, temperature, answer, why = attempts[-1] if not why else min(attempts, key=lambda a: a[0])
    return {
        "text": answer.text,
        "words": [asdict(w) for w in answer.words],
        "temperature": temperature,
        "compression_ratio": ratio,
        "loop_suspected": bool(why) and len(attempts) == len(TEMPERATURES),
        "alignment_error": answer.alignment_error,
        "timed_words": answer.timed_words,
        "interpolated_words": answer.interpolated_words,
        "output_tokens": answer.output_tokens,
        "latency": round(sum(a[2].latency for a in attempts), 3),
        "requests": len(attempts),
    }


class Session:
    """One rented pod's worth of work on one run. See the module note."""

    def __init__(self, args, work: WorkSet, api: RunPodApi,
                 then: list[tuple[WorkSet, str]] | None = None):
        """`then`: further run folders (each with its prompt) to do on the same pod
        after `work`, so one setup serves several data sets."""
        self.args = args
        self.works: list[tuple[WorkSet, str]] = [(work, args.prompt), *(then or [])]
        self.work = work
        self.prompt = args.prompt
        self.api = api
        self.guard: BudgetGuard | None = None
        self.pod: PodSession | None = None
        self.client: NemotronClient | None = None
        self.workers = args.workers
        self._local = threading.local()
        self._assemble_lock = threading.Lock()
        self._done_seconds = 0.0
        self._done_pieces = 0
        self._fatal_in_a_row = 0
        self._clean_streak = 0
        self._latencies: list[float] = []
        self._started = time.time()
        self._work_started: float | None = None

    # --- the parts ----------------------------------------------------------

    def _http(self) -> requests.Session:
        if not hasattr(self._local, "session"):
            self._local.session = requests.Session()
        return self._local.session

    def _stop_file(self) -> Path:
        return self.work.run_dir / "remote-STOP"

    def _guard_check(self) -> tuple[bool, str]:
        if self._stop_file().exists():
            return True, f"{self._stop_file().name} was found"
        return self.guard.check(time.time())

    def _refresh_balance(self) -> None:
        try:
            self.guard.observe(self.api.balance())
        except Exception as error:  # noqa: BLE001 - keep going on the estimate
            logger.warning("Could not read the balance (%s); going on the estimate.", error)

    def _progress(self, left_seconds: float) -> None:
        now = time.time()
        # From the first piece sent, not the rental: setup is not transcribing time.
        elapsed = now - (self._work_started or now)
        speed = self._done_seconds / elapsed if elapsed > 0 and self._done_seconds else 0.0
        hours_to_go = left_seconds / speed / 3600 if speed else float("nan")
        cost_to_go = hours_to_go * self.guard.rate_per_hour if speed else float("nan")
        latency = sorted(self._latencies[-200:])
        p90 = latency[int(len(latency) * 0.9)] if latency else 0.0
        logger.info(
            "PROGRESS: balance ~$%.2f, spent ~$%.2f this session at $%.2f/h | %d pieces, "
            "%.1f h of audio done, %.0fx real time | %.1f h of audio left -> ~%.1f h, "
            "~$%.2f more | %d workers, p90 answer %.0f s",
            self.guard.estimated_balance(now), self.guard.spent(now), self.guard.rate_per_hour,
            self._done_pieces, self._done_seconds / 3600, speed, left_seconds / 3600,
            hours_to_go, cost_to_go, self.workers, p90)

    def _settings(self, precision: str, versions: dict[str, str]) -> dict[str, Any]:
        return {
            "model": MODEL, "precision": precision, "prompt_kind": self.prompt,
            "prompt": PROMPTS[self.prompt], "served_by": "vLLM on a RunPod pod",
            "vllm": versions.get("vllm", ""), "nemo_commit": versions.get("nemo_commit", ""),
            "torch": versions.get("torch", ""), "gpu": versions.get("gpu", self.pod.gpu),
            "chunk_seconds": self.work.settings["chunk_seconds"],
            "overlap_seconds": self.work.settings["overlap_seconds"],
            "sample_rate": chunks.SAMPLE_RATE, "audio_format": "MP3",
            "mp3_compression": chunks.MP3_COMPRESSION, "max_tokens": self.client.max_tokens,
            "temperatures": list(TEMPERATURES), "word_times": "ctc_timestamps, matched to the text",
            "connection": "direct" if self.args.direct else "proxy",
            **loop_settings(),
            **({"long_piece_loop_cleanup": {"max_period": COLLAPSE_MAX_PERIOD,
                                            "min_copies": COLLAPSE_MIN_COPIES,
                                            "min_words": COLLAPSE_MIN_WORDS},
                "temperatures": [0.0]}
               if self.work.settings["chunk_seconds"] > LONG_PIECE_SECONDS else {}),
        }

    def _check_settings_match(self, settings: dict[str, Any]) -> None:
        """A run is one experiment: refuse a session that would mix precisions or prompts."""
        path = self.work.run_dir / "remote-settings.json"
        if not path.exists():
            atomic_write_json(path, settings)
            return
        first = read_json(path)
        for key in ("precision", "prompt_kind", "prompt", "chunk_seconds", "overlap_seconds"):
            if first.get(key) != settings.get(key):
                raise SetupFailed(f"This run used {key}={first.get(key)!r}; this session "
                                  f"would use {settings.get(key)!r}. Use a new run folder.")

    # --- the session --------------------------------------------------------

    def run(self) -> str:
        """Do one session. Returns why it stopped."""
        args = self.args
        left = sum(w.audio_seconds_left(args.case) for w, _ in self.works)
        if left <= 0:
            return "nothing left to do"
        balance = self.api.balance()
        ok, why = can_start(balance, args.expected_rate, args.floor)
        if not ok:
            return f"not started: {why}"
        logger.info("SESSION START: balance $%.2f, %.1f h of audio left in %d run(s): %s.",
                    balance.dollars, left / 3600, len(self.works),
                    ", ".join(f"{w.run_dir.name} ({p})" for w, p in self.works))

        env = {"MODE": "serve", "PRECISION": args.precision,
               "FP8_FALLBACK": "1" if args.fp8_fallback else "0",
               "IDLE_S": str(int(args.idle_minutes * 60)),
               "SETUP_TIMEOUT_S": str(int(args.setup_minutes * 60)),
               "MAX_LIFETIME_S": str(int(args.max_hours * 3600 + 1800)),
               "MAX_NUM_SEQS": str(args.max_num_seqs), "GPU_MEM_UTIL": str(args.gpu_mem),
               "NEMO_COMMIT": args.nemo_commit or ""}
        self.pod = PodSession(self.api, self.work.run_dir, f"asr-nemotron-{self.work.run_dir.name}",
                              args.cloud, env, gpus=args.gpu or GPU_CANDIDATES,
                              max_rate=args.max_rate, wait_for_card=args.wait_for_card,
                              fallback_cloud=args.fallback_cloud,
                              ports=DIRECT_PORTS if args.direct else PROXY_PORTS)
        stopped = "finished"
        with self.pod:
            self.guard = BudgetGuard(rate_per_hour=self.pod.rate or args.expected_rate,
                                     floor=args.floor, max_spend=args.max_spend,
                                     max_hours=args.max_hours,
                                     stall_minutes=args.stall_minutes)
            self.guard.start(balance, time.time())
            self.work.ledger({"event": "session_start", "pod": self.pod.pod_id,
                              "gpu": self.pod.gpu, "cloud": self.pod.cloud,
                              "rate": self.guard.rate_per_hour, "balance": balance.dollars,
                              "reused": self.pod.reused})
            try:
                # Direct: the pod's public address, for requests longer than the proxy's
                # 100 s limit (whole recordings). The token then travels over plain
                # HTTP; acceptable for a one-off token on a pod that lives an hour.
                url = (self.pod.direct_url(8000) if args.direct
                       else proxy_url(self.pod.pod_id, 8000))
                self.client = NemotronClient(url, self.pod.token, args.prompt)
                state = self.pod.wait_until_serving(self.client.ready, self._guard_check,
                                                    timeout=args.setup_minutes * 60)
                precision = state.get("precision", args.precision)
                versions = self.pod.versions()
                for number, (work, prompt) in enumerate(self.works):
                    self.work, self.prompt = work, prompt
                    self.client.prompt = prompt
                    chunk = work.settings["chunk_seconds"]
                    long_pieces = chunk > LONG_PIECE_SECONDS
                    if long_pieces and not args.direct:
                        raise SetupFailed(f"{work.run_dir.name} has {chunk:.0f} s pieces; "
                                          "they need --direct (the proxy stops at 100 s).")
                    self.client.max_tokens = LONG_MAX_TOKENS if long_pieces else MAX_TOKENS
                    self.client.timeout = LONG_REQUEST_TIMEOUT if long_pieces else REQUEST_TIMEOUT
                    if not work.audio_seconds_left(args.case):
                        logger.info("%s: nothing left to do.", work.run_dir.name)
                        continue
                    logger.info("RUN %d/%d: %s, %s prompt, %.0f s pieces, %.1f h of audio left.",
                                number + 1, len(self.works), work.run_dir.name, prompt, chunk,
                                work.audio_seconds_left(args.case) / 3600)
                    settings = self._settings(precision, versions)
                    if engine_name(prompt, precision, chunk) != work.engine:
                        raise SetupFailed(
                            f"The pod is serving {precision}, so its transcripts would be "
                            f"{engine_name(prompt, precision, chunk)}, not {work.engine}. "
                            f"Rerun with --precision {precision} and a run folder for it.")
                    self._check_settings_match(settings)
                    work.settings = settings
                    if not (work.run_dir / "remote-smoke.json").exists() or args.smoke:
                        # Strict on the session's first run: it proves the model works.
                        # On later runs the model is proven; a different data set can
                        # disagree with Qwen3 for reasons that are not Nemotron's fault.
                        smoke(self, strict=(number == 0))
                    if args.smoke_only:
                        stopped = "smoke test only"
                        continue
                    stopped = self._send_all()
                    work.ledger({"event": "run_end", "why": stopped, "pod": self.pod.pod_id})
                    if not stopped.startswith("finished"):
                        break
            except SetupFailed as error:
                stopped = f"setup failed: {error}"
                logger.error("%s", stopped)
            except KeyboardInterrupt:
                stopped = "Ctrl+C"
                raise
            finally:
                now = time.time()
                self._refresh_balance()
                self.works[0][0].ledger({"event": "session_end", "pod": self.pod.pod_id,
                                  "why": stopped, "spent_estimate": round(self.guard.spent(now), 3),
                                  "balance_estimate": round(self.guard.estimated_balance(now), 3),
                                  "pieces": self._done_pieces,
                                  "audio_hours": round(self._done_seconds / 3600, 3)})
        logger.info("SESSION END: %s.", stopped)
        return stopped

    def _send_all(self) -> str:
        """Send every piece left, until done or told to stop."""
        queue = list(self.work.pending(self.args.case))
        self._work_started = self._work_started or time.time()
        retry_round: list[Piece] = []
        rounds = 0
        last_progress = last_balance = time.time()
        self.guard.progress(time.time())
        in_flight: dict[Future, Piece] = {}
        stopped = ""
        with ThreadPoolExecutor(max_workers=32) as pool:
            while True:
                now = time.time()
                if not stopped:
                    stop, why = self._guard_check()
                    if stop:
                        stopped = why
                        logger.warning("STOPPING: %s. Letting %d pieces in flight finish.",
                                       why, len(in_flight))
                if not stopped:
                    if not queue and retry_round and rounds < 2:
                        queue, retry_round, rounds = retry_round, [], rounds + 1
                        logger.info("Trying %d pieces again that failed earlier.", len(queue))
                    while queue and len(in_flight) < self.workers:
                        piece = queue.pop(0)
                        in_flight[pool.submit(self._one, piece)] = piece
                if not in_flight:
                    if stopped:
                        return stopped
                    if not queue:
                        left = len(retry_round)
                        return "finished" if not left else f"finished, {left} pieces left for next time"
                done, _ = wait(list(in_flight), timeout=5, return_when=FIRST_COMPLETED)
                for future in done:
                    piece = in_flight.pop(future)
                    outcome = future.result()
                    if outcome == "retry":
                        retry_round.append(piece)
                    elif outcome == "fatal" and self._fatal_in_a_row >= MAX_FATAL_IN_A_ROW:
                        stopped = stopped or f"{self._fatal_in_a_row} pieces in a row refused"
                if now - last_balance >= BALANCE_EVERY:
                    self._refresh_balance()
                    last_balance = now
                if now - last_progress >= PROGRESS_EVERY:
                    left = sum(p.seconds for p in queue) + sum(p.seconds for p in retry_round)
                    self._progress(left)
                    self.pod.follow_log("watchdog.log", "watchdog")
                    last_progress = now

    def _one(self, piece: Piece) -> str:
        """Send one piece and save its answer. Returns "ok", "retry" or "fatal"."""
        audio = chunks.piece_path(self.work.pieces_dir, piece).read_bytes()
        try:
            answer = transcribe_piece(self.client, piece, audio, self._http())
        except RetryableError as error:
            self.workers = max(2, self.workers // 2)
            self._clean_streak = 0
            logger.warning("[%s] piece %d: %s. Workers down to %d; it goes back in the queue.",
                           piece.docket, piece.index, error, self.workers)
            self.work.ledger({"event": "piece_retry", "docket": piece.docket,
                              "index": piece.index, "error": str(error)[:300]})
            return "retry"
        except FatalError as error:
            self._fatal_in_a_row += 1
            logger.error("[%s] piece %d refused: %s", piece.docket, piece.index, error)
            self.work.ledger({"event": "piece_failed", "docket": piece.docket,
                              "index": piece.index, "error": str(error)[:500]})
            return "fatal"
        self._fatal_in_a_row = 0
        self.work.save_answer(piece, answer)
        self._done_pieces += 1
        self._done_seconds += piece.seconds
        self._latencies.append(answer["latency"] / max(answer["requests"], 1))
        self.guard.progress(time.time())
        self.work.ledger({"event": "piece", "docket": piece.docket, "index": piece.index,
                          "seconds": piece.seconds, "latency": answer["latency"],
                          "requests": answer["requests"], "words": len(answer["words"]),
                          "timed": answer["timed_words"], "tokens": answer["output_tokens"],
                          "alignment_error": answer["alignment_error"],
                          "temperature": answer["temperature"], "workers": self.workers})
        if answer["alignment_error"]:
            logger.warning("[%s] piece %d: word times failed (%s); times interpolated.",
                           piece.docket, piece.index, answer["alignment_error"])
        self._clean_streak += 1
        recent = self._latencies[-20:]
        if (self._clean_streak >= 40 and self.workers < 32 and recent
                and max(recent) < 45):
            self.workers += 2
            self._clean_streak = 0
            logger.info("Answers are quick; workers up to %d.", self.workers)
        with self._assemble_lock:  # two last pieces finishing together write once
            self.work.assemble(piece.docket)
        return "ok"


# --- the smoke gates ----------------------------------------------------------

_WORD = re.compile(r"[^\w']+")


def _norm_words(text: str) -> list[str]:
    return [w for w in (_WORD.sub("", t.lower()) for t in text.split()) if w]


def word_error_rate(reference: str, hypothesis: str) -> float:
    import jiwer  # noqa: PLC0415

    ref, hyp = " ".join(_norm_words(reference)), " ".join(_norm_words(hypothesis))
    if not ref:
        return 0.0 if not hyp else 1.0
    return float(jiwer.wer(ref, hyp))


def smoke(session: Session, strict: bool = True) -> None:
    """Check the model works as expected before paying for real work.

    Strict (the session's first run): a failed gate raises SetupFailed and the pod is
    terminated. Not strict (a later run on a proven model): a failed gate is logged as
    a warning and recorded in remote-smoke.json, and the work goes ahead.

    On the first recording's first minute:
    * an answer comes back, with text;
    * the alignment produced word times (no error), in order, inside the clip;
    * it agrees with Qwen3's transcript of the same minute to within 35% WER (two
      engines on clear court audio; Qwen3 scores about 4% against the record);
    * the same minute sent as lossless FLAC gives nearly the same text (under 5%),
      so the MP3 encoding is not costing accuracy;
    * the pod's watchdog saw the requests, so it will not mistake work for idleness.
    """
    import io  # noqa: PLC0415

    import soundfile as sf  # noqa: PLC0415

    work, client = session.work, session.client
    job = work.jobs[0]
    plan = work.plan(job.docket)
    if plan is None:
        raise SetupFailed(f"{job.docket} is not cut yet; run prepare first.")
    first = plan[1][0]
    samples, rate = sf.read(io.BytesIO(chunks.piece_path(work.pieces_dir, first).read_bytes()))
    minute = samples[: int(60 * rate)]
    results: dict[str, Any] = {"docket": job.docket, "seconds": 60}
    http = requests.Session()

    def gate(ok: bool, what: str) -> None:
        results.setdefault("gates", {})[what] = bool(ok)
        if ok:
            logger.info("SMOKE pass: %s", what)
            return
        if not strict:
            logger.warning("SMOKE WARN (model already proven this session): %s", what)
            return
        logger.info("SMOKE FAIL: %s", what)
        atomic_write_json(work.run_dir / "remote-smoke-failed.json", results)
        raise SetupFailed(f"smoke test failed: {what}")

    mp3 = client.transcribe(chunks.encode(minute, "MP3"), 0.0, 60.0, mime="audio/mpeg",
                            session=http)
    results.update(mp3_text=mp3.text, latency=mp3.latency, tokens=mp3.output_tokens,
                   timed=mp3.timed_words, interpolated=mp3.interpolated_words,
                   alignment_error=mp3.alignment_error)
    logger.info("SMOKE answer (%.1f s): %s", mp3.latency, mp3.text[:400])
    gate(len(mp3.text.split()) >= 50, f"{len(mp3.text.split())} words came back for 60 s")
    if not mp3.words:  # only reachable when not strict; nothing more to check
        atomic_write_json(work.run_dir / "remote-smoke.json", results)
        return
    gate(mp3.alignment_error is None, f"word times without error ({mp3.alignment_error})")
    share = mp3.timed_words / max(len(mp3.words), 1)
    gate(share >= 0.9, f"{share:.0%} of words matched an alignment time")
    starts = [w.start for w in mp3.words]
    gate(all(b >= a - 0.01 for a, b in zip(starts, starts[1:])), "word times in order")
    gate(0 <= starts[0] and mp3.words[-1].end <= 61.0,
         f"word times inside the clip ({starts[0]:.1f}-{mp3.words[-1].end:.1f} s)")

    if job.compare and Path(job.compare).exists():
        other = read_json(Path(job.compare))
        qwen = " ".join(w["text"] for s in other.get("segments", []) for w in s.get("words", [])
                        if w["start"] < 60.0)
        agree = word_error_rate(qwen, mp3.text)
        results["wer_vs_compare"] = agree
        gate(agree < 0.35, f"{agree:.1%} WER against {Path(job.compare).name} on the same minute")
    else:
        logger.info("SMOKE: no other engine's transcript to compare with; skipped.")

    flac = client.transcribe(chunks.encode(minute, "FLAC"), 0.0, 60.0, mime="audio/flac",
                             session=http)
    drift = word_error_rate(flac.text, mp3.text)
    results.update(flac_text=flac.text, mp3_vs_flac=drift)
    gate(drift < 0.05, f"MP3 and FLAC agree to {drift:.1%}")

    fillers = sum(t in ("uh", "um", "er", "ah") for t in _norm_words(mp3.text))
    results["fillers"] = fillers
    logger.info("SMOKE note: %d fillers (uh/um) in the verbatim minute.", fillers)

    time.sleep(35)  # the watchdog checks every 30 s
    lines = (session.pod.pod_file("watchdog.log") or "").strip().splitlines()
    seen = re.findall(r"activity=(\d+)", lines[-1]) if lines else []
    gate(bool(seen) and int(seen[0]) >= 2, f"the watchdog saw the requests ({lines[-1] if lines else 'no log'})")

    atomic_write_json(work.run_dir / "remote-smoke.json", results)
    logger.info("SMOKE: all gates passed.")
