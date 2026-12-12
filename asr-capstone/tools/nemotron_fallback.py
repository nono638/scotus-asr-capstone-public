"""Nemotron on whole recordings, with a fallback where a 55-minute piece failed.

On whole recordings (55-minute pieces, NVIDIA's set-up) Nemotron is much better on
most recordings than on 280 s pieces, but now and then a long piece fails, and it
fails big: it loops (repeating whole paragraphs until the 24,000-token limit) or it
quietly leaves out half of what was said. On 280 s pieces it fails differently, by
ending a piece early. Both runs exist, so each stretch can use whichever decoding did
not fail, judged only from Nemotron's own output:

    use the whole-recording piece, unless
      - it shows a loop: the loop clean-up fired, it hit the token limit, its text
        compresses more than 4 times (`compression_ratio`), or it runs above 250
        words a minute (the pipeline's own loop thresholds); or
      - it has fewer than 70% of the words the 280 s run gives for the same stretch
        (and that run gives at least 20)
    in which case the 280 s run's words for that stretch are used instead.

The stretch is the piece's kept window (`keep_window`, the same as assembly), so every
second of the recording comes from exactly one decoding. Nothing in either run is
changed. Writes, per data set, run-<corpus>-nemotron-3300s-fallback/ beside them, with
the transcripts (engine Nemotron-3.5-Transcribe-30B-A4B-3300s-fallback), the
references, jobs.json, score overlays and fallback.csv (one row per piece: its words
both ways and which was used, and why). Then score it like any run.

**Word times (12 November 2026).** Nemotron's own word times drift on long pieces, by
minutes on many Supreme Court and Earnings-22 recordings (tools/check_word_times.py), and
"which piece keeps this word" is decided by time. So before anything is chosen, the words
of both runs take their times from the other engines that wrote the same words
(tools/retime_words.py: Parakeet, then Whisper, then Qwen3; the rest spread between their
neighbours). fallback.csv gives the share of each piece's words that found a time this way.
The text is not changed. The runs' own files keep the model's times.

**Holes (8 December 2026).** Neither decoding is checked against the speech itself, and a
280 s piece can end early with no sign in its own output. So after combining, holes() counts
Nemotron's words minute by minute against the other engines' and writes holes.csv; any minute
listed must be mended (tools/broken_stretches.py's docstring gives the order) before the run is
used. That step was missing in November: Earnings-22 was never mended, and on the Supreme Court
only the first minute of each long hole was (findings/integrity/README.md, 8 Dec).

    python tools/nemotron_fallback.py [--corpus scotus ...]
    python tools/nemotron_fallback.py --extra-term OT2018     (a term outside the line-up)
    python tools/nemotron_fallback.py --holes [RUN_DIR] --corpus earnings22   (only the check)
"""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import sys
from pathlib import Path

CAPSTONE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAPSTONE / "pipeline"))
sys.path.insert(0, str(CAPSTONE / "tools"))
import lineup  # noqa: E402
import nemotron_jobs  # noqa: E402
import retime_words  # noqa: E402

BASE = nemotron_jobs.BASE
LONG, SHORT, OUT = f"{BASE}-3300s", BASE, f"{BASE}-3300s-fallback"
LOOP_WPM, LOOP_RATIO, MIN_SECONDS_FOR_RATE = 250.0, 4.0, 45.0
SHORT_SHARE, MIN_SHORT_WORDS = 0.70, 20
#: holes(): a minute with at least HOLE_MIN_WORDS donor words (median of the donors) is a hole
#: when Nemotron has under HOLE_SHARE of them, and a loop when it has over LOOP_SHARE of them.
HOLE_MIN_WORDS, HOLE_SHARE, LOOP_SHARE = 30, 0.5, 2.0
#: Whose word times Nemotron's words take, in order of trust.
DONORS = ["Parakeet", "Whisper", "Qwen3"]


def runs(corpus: str, extra_term: str | None = None) -> tuple[Path, Path, Path]:
    long_run = nemotron_jobs.run_folder(corpus, "verbatim", 3300, extra_term)
    short_run = nemotron_jobs.run_folder(corpus, "verbatim", 280, extra_term)
    return long_run, short_run, long_run.parent / f"{long_run.name}-fallback"


def why_not_long(answer: dict, long_words: int, short_words: int, max_tokens: int) -> str:
    """'' if the long piece is fine; otherwise the reason to use the short run."""
    seconds = float(answer["seconds"])
    if answer.get("loop_suspected"):
        return f"loop clean-up dropped {answer.get('loop_words_dropped')} words"
    if (answer.get("output_tokens") or 0) >= max_tokens:
        return "hit the token limit"
    if (answer.get("compression_ratio") or 0) > LOOP_RATIO:
        return f"compression ratio {answer['compression_ratio']:.1f}"
    if seconds >= MIN_SECONDS_FOR_RATE and long_words / seconds * 60 > LOOP_WPM:
        return f"{long_words / seconds * 60:.0f} words a minute"
    if short_words >= MIN_SHORT_WORDS and long_words < SHORT_SHARE * short_words:
        return f"{long_words} words against {short_words} in the 280 s run"
    return ""


def combine(corpus: str, extra_term: str | None = None) -> list[dict]:
    from scotus_asr.asr.base import AsrResult, Segment, Word
    from scotus_asr.asr.parakeet_engine import keep_window
    from scotus_asr.stages import _load_asr_result
    from scotus_asr.store import RunStore

    import dataclasses

    long_run, short_run, out = runs(corpus, extra_term)
    listed = nemotron_jobs.extra_jobs(extra_term) if extra_term else lineup.recordings(corpus)
    donor_runs = {str(j["docket"]): [m for name in DONORS for m in j["models"] if m.name == name]
                  for j in listed}

    def donors_of(docket: str) -> list:
        found = []
        for m in donor_runs.get(docket, []):
            path = m.run_dir / "asr" / f"{docket}.{m.engine}.json"
            if path.exists():
                data = json.loads(path.read_text(encoding="utf-8"))
                found.append([(w["text"], w["start"], w["end"]) for s in data["segments"] for w in s.get("words", [])])
        return found
    jobs = json.loads((long_run / "jobs.json").read_text(encoding="utf-8"))
    remote = json.loads((long_run / "remote-run.json").read_text(encoding="utf-8"))
    pieces_dir = Path(remote["pieces"]) / "pieces"
    store = RunStore(out)
    (out / "reference").mkdir(parents=True, exist_ok=True)
    report, done = [], []
    for job in jobs:
        docket = job["docket"]
        long_file = long_run / "asr" / f"{docket}.{LONG}.json"
        short_file = short_run / "asr" / f"{docket}.{SHORT}.json"
        if not short_file.exists():
            continue
        # A recording whose whole-recording pieces are not all back (the session
        # ended first) takes those pieces' windows from the 280 s run too.
        settings_from = long_file if long_file.exists() else short_file
        settings = json.loads(settings_from.read_text(encoding="utf-8"))["settings"]
        plan = json.loads((pieces_dir / docket / "plan.json").read_text(encoding="utf-8"))
        total, chunk, overlap = plan["total_seconds"], plan["chunk_seconds"], plan["overlap_seconds"]
        donors = donors_of(docket)
        short_words = _load_asr_result(short_file).words
        times, _ = retime_words.borrow([w.text for w in short_words], donors, 0.0, total)
        short_words = [dataclasses.replace(w, start=t[0], end=t[1]) for w, t in zip(short_words, times)]
        segments, runtime = [], 0.0
        for piece in plan["pieces"]:
            answer_file = long_run / "pieces-out" / docket / f"{piece['index']:03d}.json"
            start, until = keep_window(piece["offset"], piece["index"], total, chunk, overlap)
            theirs = [w for w in short_words if start <= w.start < until]
            if answer_file.exists():
                answer = json.loads(answer_file.read_text(encoding="utf-8"))
                runtime += float(answer.get("latency") or 0.0)
                theirs_all = [Word(**w) for w in answer.get("words", [])]
                times, anchored = retime_words.borrow([w.text for w in theirs_all], donors, piece["offset"],
                                                      piece["offset"] + piece["seconds"])
                theirs_all = [dataclasses.replace(w, start=t[0], end=t[1]) for w, t in zip(theirs_all, times)]
                timed_share = round(anchored / len(theirs_all), 3) if theirs_all else None
                mine = [w for w in theirs_all if start <= w.start < until]
                reason = why_not_long(answer, len(answer.get("words", [])),
                                      sum(1 for w in short_words if piece["offset"] <= w.start
                                          < piece["offset"] + piece["seconds"]),
                                      int(settings.get("max_tokens", 24000)))
            else:
                answer, mine, reason, timed_share = {}, [], "no whole-recording answer", None
            kept = theirs if reason else mine
            report.append({"dataset": corpus, "recording": docket, "piece": piece["index"],
                           "seconds": round(piece["seconds"], 1), "long_words": len(mine),
                           "short_words": len(theirs), "used": "280 s" if reason else "3300 s",
                           "reason": reason, "times_borrowed_share": timed_share})
            if kept:
                segments.append(Segment(index=piece["index"], start=kept[0].start, end=kept[-1].end,
                                        text="".join(w.text for w in kept).strip(), words=kept,
                                        compression_ratio=answer.get("compression_ratio"),
                                        temperature=answer.get("temperature")))
        result = AsrResult(docket=docket, engine=OUT, model=settings.get("model", BASE),
                           segments=segments, audio_seconds=total, runtime_seconds=runtime,
                           language="en",
                           settings={**settings, "fallback": "tools/nemotron_fallback.py: "
                                     "a failed 3300 s piece's window comes from the 280 s run",
                                     "word_times": "borrowed from Parakeet, Whisper and Qwen3 where they wrote "
                                                   "the same words (tools/retime_words.py); the model's own "
                                                   "ctc_timestamps drift on long pieces"})
        store.write_json(store.asr_path(docket, OUT), result.to_dict())
        reference = long_run / "reference" / f"{docket}.json"
        if not (out / "reference" / reference.name).exists():
            shutil.copy2(reference, out / "reference" / reference.name)
        done.append(job)

    (out / "jobs.json").write_text(json.dumps(done, indent=1), encoding="utf-8")
    for overlay in long_run.glob("score-cases*.yaml"):
        text = overlay.read_text(encoding="utf-8").replace(f"model: {LONG}\n", f"model: {OUT}\n")
        (out / overlay.name).write_text(text, encoding="utf-8")
    with open(out / "fallback.csv", "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(report[0]))
        writer.writeheader()
        writer.writerows(report)
    used = [r for r in report if r["used"] == "280 s"]
    print(f"{extra_term or corpus}: {len(done)} recordings, {len(report)} pieces; {len(used)} fell back "
          f"to the 280 s run ({sum(r['seconds'] for r in used) / 3600:.1f} h of audio) -> {out}")
    return report


def holes(corpus: str, run_dir: Path | None = None, extra_term: str | None = None) -> list[dict]:
    """Minutes where a Nemotron run has far fewer, or far more, words than the other engines.

    Added 8 Dec 2026. The fallback above swaps a failed 3300 s piece for the 280 s run, but
    nothing checked the 280 s pieces themselves, and they fail by ending early: t02071
    (Earnings-22 4430051) lost 3330-3540 s that way, t02302 (4463693) 731-837 s. The broken-
    minute sweep (tools/broken_stretches.py) found such holes only through the line-up, and
    until 8 Dec booked a long hole on its first minute alone. This check needs no reference
    and no scoring, so it runs as soon as a run is made: in each minute, Nemotron's words
    (by the times it borrowed) against the median of the donor engines' words. A minute is a
    hole when the donors have at least HOLE_MIN_WORDS and Nemotron under HOLE_SHARE of them;
    a loop when Nemotron has over LOOP_SHARE of them. Writes holes.csv in the run folder.
    """
    from statistics import median
    run_dir = run_dir or runs(corpus, extra_term)[2]
    listed = nemotron_jobs.extra_jobs(extra_term) if extra_term else lineup.recordings(corpus)
    rows = []
    for job in listed:
        docket = str(job["docket"])
        path = next((run_dir / "asr").glob(f"{docket}.*.json"), None)
        if path is None:
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        mine = [w["start"] for s in data["segments"] for w in s.get("words", []) if w.get("start") is not None]
        donors = []
        for m in job["models"]:
            if m.name in DONORS and (m.run_dir / "asr" / f"{docket}.{m.engine}.json").exists():
                d = json.loads((m.run_dir / "asr" / f"{docket}.{m.engine}.json").read_text(encoding="utf-8"))
                donors.append([w["start"] for s in d["segments"] for w in s.get("words", [])
                               if w.get("start") is not None])
        if not donors:
            continue
        last = int(max(max(t) for t in donors if t) // 60) if any(donors) else -1
        for minute in range(last + 1):
            count = lambda ts: sum(1 for t in ts if minute * 60 <= t < minute * 60 + 60)
            theirs, ours = median(count(t) for t in donors), count(mine)
            if theirs < HOLE_MIN_WORDS:
                continue
            kind = "hole" if ours < HOLE_SHARE * theirs else "loop" if ours > LOOP_SHARE * theirs else ""
            if kind:
                rows.append({"dataset": corpus, "recording": docket, "start": minute * 60.0,
                             "end": minute * 60.0 + 60, "kind": kind, "nemotron_words": ours,
                             "donor_median_words": theirs})
    with open(run_dir / "holes.csv", "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["dataset", "recording", "start", "end", "kind",
                                                    "nemotron_words", "donor_median_words"])
        writer.writeheader()
        writer.writerows(rows)
    n_rec = len({r["recording"] for r in rows})
    kinds = {k: sum(r["kind"] == k for r in rows) for k in ("hole", "loop")}
    print(f"{extra_term or corpus}: {kinds['hole']} minutes with a hole and {kinds['loop']} with too many "
          f"words, in {n_rec} recordings -> {run_dir / 'holes.csv'}")
    if rows:
        print("   Mend them before using the run: tools/broken_stretches.py (sweep), then redo-jobs, the RunPod "
              "run, nemotron_splice.py (see broken_stretches.py's docstring).")
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--corpus", action="append", choices=sorted(lineup.PARTS))
    parser.add_argument("--extra-term", choices=sorted(nemotron_jobs.EXTRA_TERMS),
                        help="only this Supreme Court term outside the line-up")
    parser.add_argument("--holes", nargs="?", const="", metavar="RUN_DIR",
                        help="only check for holes: in the fallback run, or in RUN_DIR (one --corpus)")
    args = parser.parse_args()
    if args.holes is not None:
        for corpus in (["scotus"] if args.extra_term else args.corpus or ["scotus", "coraal", "earnings22", "edacc"]):
            holes(corpus, Path(args.holes) if args.holes else None, args.extra_term)
        return 0
    if args.extra_term:
        combine("scotus", args.extra_term)
        holes("scotus", extra_term=args.extra_term)
        return 0
    for corpus in args.corpus or ["scotus", "coraal", "earnings22", "edacc"]:
        combine(corpus)
        holes(corpus)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
