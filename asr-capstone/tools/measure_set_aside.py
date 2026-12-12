"""How much the set-aside fix (11 November 2026) moves each engine's error rate, and how it depends on its reach.

A reference line that cannot be scored fairly (CORAAL's /uncertain words/ and bleeps,
EdAcc's read-aloud passages) is set aside, and the engine's words for it are dropped.
Until 11 November they were dropped by the engine's word times alone (`drop_ignored`,
NIST sclite's midpoint rule); since then by lining up the words (`drop_set_aside`,
pipeline/scotus_asr/scoring/metrics.py). This scores every recording of CORAAL and
EdAcc both ways, the new way at several reaches, on the benchmark rule:

    python tools/measure_set_aside.py

Writes findings/set-aside/sweep.csv: one row per data set, engine and rule, with
reference words, substitutions, deletions, insertions, the error rate, and how many
engine words were dropped. The Supreme Court and Earnings-22 have no set-aside lines,
so the fix cannot change them and they are left out.
"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))

import lineup  # noqa: E402
from scotus_asr.scoring.align import align_words  # noqa: E402
from scotus_asr.scoring.metrics import drop_ignored, drop_set_aside  # noqa: E402
from scotus_asr.stages import _load_asr_result  # noqa: E402
from scotus_asr.transcripts.model import Transcript  # noqa: E402

OUT = CAPSTONE / "findings" / "set-aside"
CORPORA = ["coraal", "edacc"]
REACHES = [2.0, 5.0, 10.0, 30.0]


def one(job: dict) -> list[dict]:
    rows = []
    for run in job["models"]:
        transcript = Transcript.from_dict(json.loads(run.reference_file(job["docket"]).read_text(encoding="utf-8")))
        words = _load_asr_result(run.asr_file(job["docket"])).words
        rules = {"old (word times)": drop_ignored(words, transcript.ignore)}
        for reach in REACHES:
            rules[f"new, reach {reach:g} s"] = drop_set_aside(transcript, words, reach)
        for rule, kept in rules.items():
            a = align_words(transcript.full_text().split(), [w.text for w in kept], "standard", harmonise=True)
            rows.append({"corpus": job["corpus"], "recording": job["docket"], "engine": run.name, "rule": rule,
                         "words": len(a.reference.tokens), "substituted": a.substitutions,
                         "deleted": a.deletions, "inserted": a.insertions,
                         "engine_words": len(words), "dropped": len(words) - len(kept)})
    return rows


def main() -> int:
    jobs = [job for corpus in CORPORA for job in lineup.recordings(corpus)]
    with ProcessPoolExecutor(12) as pool:
        rows = [r for got in pool.map(one, jobs, chunksize=2) for r in got]
    t = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    t.to_csv(OUT / "per-recording.csv", index=False)
    s = t.groupby(["corpus", "engine", "rule"], sort=False)[
        ["words", "substituted", "deleted", "inserted", "engine_words", "dropped"]].sum().reset_index()
    s["error_rate"] = (100 * (s.substituted + s.deleted + s.inserted) / s.words).round(2)
    s.to_csv(OUT / "sweep.csv", index=False)
    print(s.pivot_table(index=["corpus", "engine"], columns="rule", values="error_rate", sort=False).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
