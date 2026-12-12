"""How often does an engine reach the accuracy vendors advertise? A description, with no test.

The plan is hypothesis-tests.md, "Hypotheses 8 to 13", "Two descriptions". The bars are the
vendors' own (vendor-claims.md): FTR's "up to 95%" and "98%", and "about 90%" for Verbit's AI
before a person reviews it. None of them says how it is measured, so each recording is scored
two ways:

  benchmark rule   capitals and punctuation ignored, numbers and spellings evened out; the
                   way speech-to-text leaderboards score (findings/recordings.csv)
  verbatim rule    as written: capitals and punctuation count, as they do in a record (each
                   run's results/scores.csv)

Accuracy is 100 minus the word error rate, so a transcript with many added words can go
below zero. These are the open engines this project ran, not any vendor's product.

EdAcc's record is all capitals with no punctuation, so the verbatim rule says nothing there
and is left out.

Writes into findings/accuracy-bars/:
  per-recording.csv   each recording and engine: accuracy on both rules
  bars.csv            per data set, engine and rule: the share of recordings at or above
                      90%, 95% and 98%, with a 95% range from resampling recordings

    python tools/accuracy_bars.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lineup  # noqa: E402

OUT = lineup.FINDINGS / "accuracy-bars"
BARS = [90, 95, 98]
SEED, BOOT = 1201, 2000
NO_VERBATIM = {"edacc"}


def verbatim(corpus: str, run: str) -> pd.Series:
    """Each recording's verbatim word error rate in percent, from the run's own scoring."""
    root = lineup.scotus_root() if corpus == "scotus" else lineup.corpus_root(corpus)
    path = root / "runs" / run / "results" / "scores.csv"
    if not path.exists():
        print(f"  no scores.csv for {run}")
        return pd.Series(dtype=float)
    s = pd.read_csv(path, dtype={"docket": str})
    return s[s.normalizer == "verbatim"].drop_duplicates("docket", keep="last").set_index("docket").wer_percent


def main() -> int:
    r = pd.read_csv(lineup.FINDINGS / "recordings.csv", dtype={"recording": str})
    scale = 100 if r.error_rate.max() <= 1.5 else 1
    r["benchmark"] = 100 - scale * r.error_rate
    r["verbatim"] = np.nan
    for (corpus, run), mine in r.groupby(["corpus", "run"]):
        if corpus in NO_VERBATIM:
            continue
        wer = verbatim(corpus, run)
        r.loc[mine.index, "verbatim"] = 100 - mine.recording.map(wer)
    OUT.mkdir(parents=True, exist_ok=True)
    keep = ["corpus", "part", "recording", "engine", "minutes", "reference_words", "benchmark", "verbatim"]
    r[keep].round(3).to_csv(OUT / "per-recording.csv", index=False)

    rng = np.random.default_rng(SEED)
    rows = []
    for (corpus, engine), mine in r.groupby(["corpus", "engine"]):
        for rule in ["benchmark", "verbatim"]:
            a = mine[rule].dropna().to_numpy()
            if not len(a):
                continue
            draws = a[rng.integers(0, len(a), size=(BOOT, len(a)))]
            row = {"corpus": corpus, "engine": engine, "rule": rule, "recordings": len(a),
                   "median_accuracy": np.median(a), "lowest": a.min(), "highest": a.max()}
            for bar in BARS:
                low, high = np.percentile((draws >= bar).mean(axis=1), [2.5, 97.5])
                row |= {f"at_least_{bar}": (a >= bar).mean(), f"at_least_{bar}_low": low,
                        f"at_least_{bar}_high": high}
            rows.append(row)
    bars = pd.DataFrame(rows)
    bars.round(4).to_csv(OUT / "bars.csv", index=False)
    missing = r[(~r.corpus.isin(NO_VERBATIM)) & r.verbatim.isna()]
    print(f"{len(r)} rows; verbatim missing for {len(missing)} outside EdAcc")
    show = bars.pivot_table(index=["corpus", "engine"], columns="rule",
                            values=["median_accuracy", "at_least_90", "at_least_95", "at_least_98"])
    print(show.round(3).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
