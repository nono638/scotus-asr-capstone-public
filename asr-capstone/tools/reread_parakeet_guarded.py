"""Apply Parakeet's guarded re-read to the transcripts the site uses, without transcribing again.

The 4-second gap re-read (`reread_parakeet_gaps.py`, 23 Oct 2026) still left skips:
stretches of 2-4 s, and stretches the re-read stalled on again. The guarded re-read
(`ParakeetEngine.reread_gaps_guarded`; chosen 15 Nov 2026 after the smoke test in
`findings/failures/skips/smoke-test-2026-11-14.md`, variant P2cw8) reads every blank
stretch of 2+ s with several lead-ins and keeps a reading only when two agree.

Parakeet's transcripts in the line-up come from several runs: the -reread runs, the
-capped re-runs where those exist, and OT2017's own run. This takes, for every recording
`tools/lineup.py` uses, exactly the file it uses now, re-reads it, and writes it to one
new run per data set:

    run-scotus250-parakeet-guarded   run-edacc-parakeet-guarded
    run-coraal-parakeet-guarded      run-earnings22-parakeet-guarded

each beside the old runs, with the references copied from the run each transcript came
from, the settings file of the run most of them came from (plus the re-read's settings
and where each recording came from), and the old runs' run.log files joined, so
find_skips sees the same pieces and half-splits as before. **The old runs are only
read, never changed.** A transcript already written is skipped, so a stopped run
carries on. Point lineup.py at the new runs once they are complete.

About 90 s of GPU per recording on the smoke test's 30 (chosen for having skips);
730 recordings in all. Needs about 3.5 GB of video memory.

    python tools/reread_parakeet_guarded.py [scotus edacc coraal earnings22] [--case ID ...]
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from collections import Counter
from pathlib import Path

import yaml

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))

import lineup  # noqa: E402
from reread_parakeet_gaps import raw_segments  # noqa: E402
from scotus_asr.asr import parakeet_engine  # noqa: E402
from scotus_asr.asr.parakeet_engine import ParakeetEngine, guarded_settings, load_audio  # noqa: E402
from scotus_asr.config import load_config  # noqa: E402
from scotus_asr.store import atomic_write_text  # noqa: E402

CORPORA = ["scotus", "edacc", "coraal", "earnings22"]


def target_run(corpus: str) -> Path:
    root = lineup.scotus_root() if corpus == "scotus" else lineup.corpus_root(corpus)
    stem = "scotus250" if corpus == "scotus" else corpus
    return root / "runs" / f"run-{stem}-parakeet-guarded"


def prepare(target: Path, jobs: list[dict]) -> None:
    """The new run's settings file and joined run.log, from the runs its transcripts come from."""
    (target / "asr").mkdir(parents=True, exist_ok=True)
    (target / "reference").mkdir(exist_ok=True)
    sources = Counter(parakeet(j).run_dir for j in jobs)
    main = sources.most_common(1)[0][0]
    chunking = {}
    for run_dir in sources:
        asr = yaml.safe_load((run_dir / "config_used.yaml").read_text(encoding="utf-8")).get("asr", {})
        chunking[run_dir.name] = (asr.get("chunk_seconds"), asr.get("overlap_seconds"))
    if len(set(chunking.values())) > 1:
        raise SystemExit(f"The source runs cut the audio differently, so one settings file "
                         f"cannot describe them: {chunking}")
    used = yaml.safe_load((main / "config_used.yaml").read_text(encoding="utf-8"))
    used.setdefault("asr", {})["guarded_reread"] = guarded_settings()
    used["guarded_reread_from"] = {j["docket"]: parakeet(j).run_dir.name for j in jobs}
    atomic_write_text(target / "config_used.yaml", yaml.safe_dump(used, sort_keys=False, allow_unicode=True))
    logs = [run_dir / "run.log" for run_dir in sorted(sources) if (run_dir / "run.log").exists()]
    atomic_write_text(target / "run.log", "".join(
        f"# --- {log.parent.name}/run.log ---\n" + log.read_text(encoding="utf-8", errors="replace")
        for log in logs))


def parakeet(job: dict):
    return next(m for m in job["models"] if m.name == "Parakeet")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("corpora", nargs="*", default=CORPORA, choices=CORPORA)
    parser.add_argument("--case", action="append", help="Only these recordings (repeatable).")
    args = parser.parse_args()

    engine = ParakeetEngine(load_config([CAPSTONE / "pipeline" / "config" / "parakeet.yaml"]).asr)
    for corpus in args.corpora:
        jobs = lineup.recordings(corpus)
        target = target_run(corpus)
        prepare(target, jobs)
        if args.case:
            jobs = [j for j in jobs if j["docket"] in args.case]
        print(f"{corpus}: {len(jobs)} recordings -> {target}", flush=True)
        done = 0
        for job in jobs:
            source = parakeet(job)
            docket = job["docket"]
            out = target / "asr" / source.asr_file(docket).name
            if out.exists():
                continue
            ref = target / "reference" / source.reference_file(docket).name
            if not ref.exists():
                shutil.copy2(source.reference_file(docket), ref)
            started = time.monotonic()
            data = json.loads(source.asr_file(docket).read_text(encoding="utf-8"))
            audio = load_audio(job["audio"])
            segments = raw_segments(data)
            stats = engine.reread_gaps_guarded(audio, segments, len(audio) / parakeet_engine.SAMPLE_RATE)
            data["segments"] = [s.to_dict() for s in segments]
            data["segment_count"] = len(segments)
            data["word_count"] = sum(len(s.words) for s in segments)
            data["settings"] = {**data.get("settings", {}), "guarded_reread": guarded_settings()}
            data["guarded_reread"] = {"from_run": source.run_dir.name, **stats,
                                      "seconds_taken": round(time.monotonic() - started, 1)}
            atomic_write_text(out, json.dumps(data, ensure_ascii=False))
            done += 1
            print(f"  {docket}: {stats['words_added']} words added from {stats['decodes']} decodes "
                  f"({stats['found_on_retry']} on a later lead-in, {stats['rejected']} left blank), "
                  f"{data['guarded_reread']['seconds_taken']}s", flush=True)
        left = sum(not (target / "asr" / parakeet(j).asr_file(j["docket"]).name).exists() for j in jobs)
        print(f"{corpus}: {done} written, {left} still to do", flush=True)
    print(f"Runaway chunks: {engine.runaway_chunks}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
