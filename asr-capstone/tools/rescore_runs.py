"""Score finished runs again with today's scoring code, in place, keeping the old tables.

A run's results/scores.csv is written once, when the run is scored. Later fixes to the
scoring (the harmonise fixes in October, the seam clean-up of 7 November, the
`standard_numbers` rule of 9 November) reach a run only when it is scored again, and
some never were: Whisper's runs still held 22 October figures, 1.2 points off on
Earnings-22. This re-reads each run's saved transcriptions and references and scores
them exactly as the score stage does (`score_case`, the same columns, the same tables).

For each run:
  - results/ and scores/ are first copied to superseded-scores-<date>/ in the run;
  - the recordings are the ones its scores.csv already had (so a run that scored
    only some of its transcriptions keeps the same set), with the audio length taken
    from its old cases.csv (as the score stage got it from the audio);
  - scores/<recording>.<engine>.json and the four tables (scores.csv, cases.csv,
    omissions.csv, silences.csv) are written fresh. Other files in results/ are left.

    python tools/rescore_runs.py <run folder> [<run folder> ...]
    python tools/rescore_runs.py --stale        every run whose stored scores differ
                                                from today's on a sample of 4 recordings
"""

from __future__ import annotations

import argparse
import csv
import datetime
import glob
import json
import random
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

CAPSTONE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAPSTONE / "pipeline"))

RUN_GLOBS = ("D:/scotus-corpus/runs/run-*", "D:/asr-corpora/*/runs/run-*")
TABLES = ("scores.csv", "cases.csv", "omissions.csv", "silences.csv")


def engine_of(run: Path) -> str:
    engines = {p.name.split(".", 1)[1][: -len(".json")] for p in (run / "asr").glob("*.json")}
    if len(engines) != 1:
        raise ValueError(f"{run.name}: {len(engines)} engines in asr/, expected one")
    return engines.pop()


def old_rows(run: Path, table: str) -> list[dict]:
    path = run / "results" / table
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def score_one(run_dir: str, docket: str, engine: str, minutes: float | None):
    """The score stage's work for one recording, without writing anything."""
    from scotus_asr.config import ScoringSettings
    from scotus_asr.scoring.metrics import score_case
    from scotus_asr.stages import _load_asr_result
    from scotus_asr.transcripts.model import Transcript

    run = Path(run_dir)
    transcript = Transcript.from_dict(
        json.loads((run / "reference" / f"{docket}.json").read_text(encoding="utf-8")))
    result = _load_asr_result(run / "asr" / f"{docket}.{engine}.json")
    return docket, score_case(transcript, result, ScoringSettings(), audio_minutes=minutes)


def _score_args(args):
    return score_one(*args)


def is_stale(run: Path, sample: int = 4) -> bool:
    """Do the stored scores differ from today's on a few recordings?"""
    stored: dict = {}
    for row in old_rows(run, "scores.csv"):
        stored.setdefault(row["docket"], {})[row["normalizer"]] = float(row["wer"])
    if not stored:
        return False
    engine = engine_of(run)
    dockets = sorted(stored)
    random.Random(1).shuffle(dockets)
    for docket in dockets[:sample]:
        if not (run / "asr" / f"{docket}.{engine}.json").exists():
            continue
        _, case = score_one(str(run), docket, engine, None)
        for row in case.rows:
            old = stored[docket].get(row.normalizer)
            if old is None or abs(old - row.wer) > 5e-5:
                return True
    return False


def rescore(run: Path, pool: ProcessPoolExecutor) -> str:
    from scotus_asr.stages import (CASES_COLUMNS, OMISSIONS_COLUMNS, SCORES_COLUMNS,
                                   SILENCES_COLUMNS)
    from scotus_asr.store import RunStore

    engine = engine_of(run)
    cases = old_rows(run, "cases.csv")
    minutes = {r["docket"]: float(r["audio_minutes"]) for r in cases if r.get("audio_minutes")}
    dockets = sorted({r["docket"] for r in old_rows(run, "scores.csv")})
    dockets = [d for d in dockets if (run / "asr" / f"{d}.{engine}.json").exists()
               and (run / "reference" / f"{d}.json").exists()]

    backup = run / f"superseded-scores-{datetime.date.today().isoformat()}"
    if not backup.exists():
        for folder in ("results", "scores"):
            if (run / folder).exists():
                shutil.copytree(run / folder, backup / folder)

    jobs = [(str(run), d, engine, minutes.get(d)) for d in dockets]
    store = RunStore(run)
    for table in TABLES:
        store.results_path(table).unlink(missing_ok=True)
    for docket, case in pool.map(_score_args, jobs, chunksize=2):
        store.write_json(store.score_path(docket, engine), case.to_dict())
        store.append_csv_rows(store.results_path("scores.csv"),
                              [row.to_row() for row in case.rows], fieldnames=SCORES_COLUMNS)
        store.append_csv_row(store.results_path("cases.csv"), case.case_row(),
                             fieldnames=CASES_COLUMNS)
        store.append_csv_rows(store.results_path("omissions.csv"), case.omission_rows(),
                              fieldnames=OMISSIONS_COLUMNS)
        store.append_csv_rows(store.results_path("silences.csv"), case.silence_rows(),
                              fieldnames=SILENCES_COLUMNS)
    return f"{run.name}: {len(dockets)} recordings scored again ({engine}); old tables in {backup.name}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("runs", nargs="*", type=Path)
    parser.add_argument("--stale", action="store_true", help="find the stale runs and do those")
    args = parser.parse_args()
    runs = list(args.runs)
    if args.stale:
        candidates = [Path(p) for g in RUN_GLOBS for p in glob.glob(g)
                      if (Path(p) / "results" / "scores.csv").exists()]
        with ProcessPoolExecutor() as pool:
            flags = list(pool.map(is_stale, candidates))
        runs += [run for run, stale in zip(candidates, flags) if stale]
        print(f"{len(runs)} stale of {len(candidates)} runs: {', '.join(r.name for r in runs)}",
              flush=True)
    with ProcessPoolExecutor() as pool:
        for run in runs:
            print(rescore(run, pool), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
