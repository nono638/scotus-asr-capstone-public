"""Nemotron 3.5 Transcribe against the line-up's engines: mean WER per data set and rule.

Means are over the same recordings for every engine: the line-up's (`lineup.recordings`),
which for the Supreme Court is the paper's 258 arguments in four terms. Each engine's
scores come from its run's `results/scores.csv`, written by the pipeline's score stage,
so every engine is scored the same way (`scoring/normalize.py`).

    python tools/nemotron_table.py

Writes findings/nemotron/wer-by-dataset.csv and prints the table.
"""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lineup  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "findings" / "nemotron" / "wer-by-dataset.csv"
#: Nemotron's runs: 280 s pieces; whole recordings (55-minute pieces); and whole
#: recordings with a failed piece's stretch taken from the 280 s run
#: (tools/nemotron_fallback.py).
NEMOTRON_RUNS = {"Nemotron": "", "Nemotron (whole recordings)": "-3300s",
                 "Nemotron (whole, with fallback)": "-3300s-fallback"}
RULES = ("standard", "standard_numbers", "lowercase_nopunct", "verbatim")


def read_scores(run_dir: Path, wanted: set[str], keep) -> dict:
    found: dict = defaultdict(dict)
    path = run_dir / "results" / "scores.csv"
    if not path.exists():
        return found
    with open(path, encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            if row["docket"] in wanted and keep(row["docket"]):
                found[row["normalizer"]][row["docket"]] = float(row["wer"]) * 100
    return found


def main() -> int:
    rows = []
    for corpus in ("scotus", "earnings22", "coraal", "edacc"):
        jobs = lineup.recordings(corpus)
        wanted = {j["docket"] for j in jobs}
        part = {j["docket"]: j["term"] for j in jobs}
        engines: dict = {}
        if corpus == "scotus":
            runs = lineup.scotus_root() / "runs"
            for name, by_term in lineup.SCOTUS_RUNS.items():
                merged: dict = defaultdict(dict)
                for run in set(by_term.values()):
                    terms = {t for t, r in by_term.items() if r == run}
                    keep = (lambda d, terms=terms, by_term=by_term:
                            part[d] in terms or ("*" in terms and part[d] not in by_term))
                    for rule, values in read_scores(runs / run, wanted, keep).items():
                        merged[rule].update(values)
                engines[name] = merged
            for name, suffix in NEMOTRON_RUNS.items():
                engines[name] = read_scores(runs / f"run-scotus250-nemotron{suffix}", wanted,
                                            lambda d: True)
        else:
            runs = lineup.corpus_root(corpus) / "runs"
            for name, run in lineup.OTHER_RUNS[corpus].items():
                engines[name] = read_scores(runs / run, wanted, lambda d: True)
            for name, suffix in NEMOTRON_RUNS.items():
                engines[name] = read_scores(runs / f"run-{corpus}-nemotron{suffix}", wanted,
                                            lambda d: True)
            if corpus == "earnings22":
                engines["Nemotron (clean prompt)"] = read_scores(
                    runs / "run-earnings22-nemotron-clean", wanted, lambda d: True)
        for name, scores in engines.items():
            n = len(scores.get("standard", {}))
            row = {"dataset": corpus, "engine": name, "recordings": n}
            for rule in RULES:
                values = list(scores.get(rule, {}).values())
                row[rule] = round(sum(values) / len(values), 2) if values else ""
            rows.append(row)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["dataset", "engine", "recordings", *RULES])
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(f"{row['dataset']:11s} {row['engine']:24s} {row['recordings']:4d} "
              + " ".join(f"{row[r]!s:>7s}" for r in RULES))
    print(f"\nWrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
