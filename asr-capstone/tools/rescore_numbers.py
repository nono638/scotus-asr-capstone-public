"""Score every engine again with numbers compared as numbers (`standard_numbers`).

`standard` normalizes one word at a time, so Whisper's number rules never see a whole
number: "six oh two" became "6 0 2" against the record's "602", and an engine that
writes numbers as spoken (Nemotron) was charged for formatting rather than hearing.
`standard_numbers` (pipeline/scotus_asr/scoring/normalize.py) normalizes each run of
number words as one phrase, as the leaderboards do with the whole text. Everything
else is the same, and every engine gets it alike.

Nothing in the run folders is changed. Each engine's saved transcription is read
back and scored exactly as the score stage does (`score_case`: speaker labels off,
ignored stretches dropped, seam repeats removed), under `standard` and
`standard_numbers`. The `standard` figure must match the run's own
results/scores.csv; the script checks that and says so.

Engines and recordings are the line-up's (`lineup.recordings`, the paper's 258
arguments and the other data sets' finished parts), plus every Nemotron run.

    python tools/rescore_numbers.py

Writes findings/numbers/per-recording.csv and findings/numbers/by-dataset.csv.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

CAPSTONE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))
import lineup  # noqa: E402

OUT = CAPSTONE / "findings" / "numbers"
RULES = ("standard", "standard_numbers")
CORPORA = ("scotus", "earnings22", "coraal", "edacc")
NEMOTRON = "Nemotron-3.5-Transcribe-30B-A4B"


def nemotron_runs(corpus: str) -> dict[str, tuple[Path, str]]:
    """Every Nemotron run on this data set that exists: name -> (run folder, engine)."""
    root = lineup.scotus_root() if corpus == "scotus" else lineup.corpus_root(corpus)
    stem = "run-scotus250-nemotron" if corpus == "scotus" else f"run-{corpus}-nemotron"
    runs = {"Nemotron": (stem, NEMOTRON),
            "Nemotron (whole recordings)": (f"{stem}-3300s", f"{NEMOTRON}-3300s"),
            "Nemotron (whole, with fallback)": (f"{stem}-3300s-fallback",
                                                f"{NEMOTRON}-3300s-fallback")}
    if corpus == "earnings22":
        runs["Nemotron (clean prompt)"] = (f"{stem}-clean", f"{NEMOTRON}-clean")
    return {name: (root / "runs" / folder, engine) for name, (folder, engine) in runs.items()
            if (root / "runs" / folder).exists()}


def score(job: tuple) -> dict | None:
    """One engine on one recording, under both rules."""
    from scotus_asr.scoring.align import align_words
    from scotus_asr.scoring.metrics import drop_set_aside, written_words
    from scotus_asr.stages import _load_asr_result
    from scotus_asr.transcripts.model import Transcript

    corpus, part, docket, name, run_dir, engine = job
    asr = Path(run_dir) / "asr" / f"{docket}.{engine}.json"
    if not asr.exists():
        return None
    reference_file = Path(run_dir) / "reference" / f"{docket}.json"
    transcript = Transcript.from_dict(json.loads(reference_file.read_text(encoding="utf-8")))
    reference = transcript.full_text(include_speakers=False).split()
    result = _load_asr_result(asr)
    hypothesis = written_words([w.text for w in drop_set_aside(transcript, result.words)])
    hypothesis = hypothesis or result.text.split()
    row = {"dataset": corpus, "part": part, "recording": docket, "engine": name,
           "run": Path(run_dir).name}
    for rule in RULES:
        a = align_words(reference, hypothesis, rule, harmonise=False)
        row[f"{rule}_wer"] = round(a.wer * 100, 4)
        row[f"{rule}_errors"] = a.substitutions + a.deletions + a.insertions
        row[f"{rule}_words"] = len(a.reference.tokens)
    return row


def published(run_dir: Path) -> dict[str, float]:
    """The run's own standard-rule WER per recording, from its scores.csv."""
    path = run_dir / "results" / "scores.csv"
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as stream:
        return {r["docket"]: float(r["wer"]) * 100 for r in csv.DictReader(stream)
                if r["normalizer"] == "standard"}


def main() -> int:
    jobs = []
    for corpus in CORPORA:
        recordings = lineup.recordings(corpus)
        extra = nemotron_runs(corpus)
        for rec in recordings:
            for m in rec["models"]:
                jobs.append((corpus, rec["term"], rec["docket"], m.name, str(m.run_dir), m.engine))
            for name, (run_dir, engine) in extra.items():
                jobs.append((corpus, rec["term"], rec["docket"], name, str(run_dir), engine))
    print(f"{len(jobs)} engine-recordings to score", flush=True)
    with ProcessPoolExecutor() as pool:
        rows = [r for r in pool.map(score, jobs, chunksize=4) if r]

    # The standard figure must be the one the score stage wrote.
    folders = {Path(j[4]).name: Path(j[4]) for j in jobs}
    cache: dict[str, dict] = {}
    worst, checked, missing = 0.0, 0, 0
    for row in rows:
        if row["run"] not in cache:
            cache[row["run"]] = published(folders[row["run"]])
        before = cache[row["run"]].get(row["recording"])
        if before is None:
            missing += 1
            continue
        checked += 1
        worst = max(worst, abs(before - row["standard_wer"]))
    print(f"standard rule against each run's scores.csv: {checked} checked, worst difference "
          f"{worst:.4f} points; {missing} not yet scored by the pipeline")

    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "per-recording.csv", "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    # Means over the recordings every engine in the table has, per data set.
    groups: dict = defaultdict(lambda: defaultdict(dict))
    for row in rows:
        groups[row["dataset"]][row["engine"]][row["recording"]] = row
    table = []
    for corpus in CORPORA:
        for name, by_rec in groups[corpus].items():
            values = list(by_rec.values())
            out = {"dataset": corpus, "engine": name, "recordings": len(values)}
            for rule in RULES:
                out[rule] = round(sum(v[f"{rule}_wer"] for v in values) / len(values), 2)
            out["change"] = round(out["standard_numbers"] - out["standard"], 2)
            table.append(out)
    with open(OUT / "by-dataset.csv", "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(table[0]))
        writer.writeheader()
        writer.writerows(table)
    for t in table:
        print(f"{t['dataset']:11s} {t['engine']:30s} {t['recordings']:4d}  standard {t['standard']:6.2f}"
              f"  numbers {t['standard_numbers']:6.2f}  change {t['change']:+.2f}")
    print(f"\nWrote {OUT / 'per-recording.csv'} and {OUT / 'by-dataset.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
