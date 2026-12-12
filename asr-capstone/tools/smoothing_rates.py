"""Smoothing and over-literal writing per hour of audio, for each engine (18 Nov 2026).

judge_smoothing.py's tables give shares of the cases drawn in each cell, which cannot be
compared across engines: a cell's size depends on how often that engine differs at all.
Here each judged case stands for cell_size / (cases drawn in its cell) spots, so the totals
estimate every spot in pairs.csv.gz that passed the sample's filters, and are divided by the
hours of audio. A "smoothed" (or "literal") verdict on the engine shown counts for every
engine that wrote the same words there (`differ`). Parakeet is measured where it alone
differs (A, C); the other engines where they differ and Parakeet matches the record (B).
The 95% ranges come from drawing the judged cases again within each cell (bootstrap).

    python tools/smoothing_rates.py              # sample v2
    python tools/smoothing_rates.py --version v1
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import judge_smoothing as j  # noqa: E402

FINDINGS = Path(__file__).resolve().parent.parent / "findings"


def judged(version: str) -> pd.DataFrame:
    j.SAMPLE = j.OUT / f"judge-sample-{version}.csv"
    answers = pd.read_csv(j.OUT / f"answers-{j.MODEL}-smoothing-{version}.csv", dtype=str, keep_default_na=False)
    answers = answers[(answers.prompt == j.PROMPT) & (answers.valid == "True")].drop_duplicates("case", keep="last")
    rows = []
    for a in answers.itertuples():
        x = json.loads(a.answer)
        rows.append({"case": a.case, "label_1": x["engine_1"], "label_2": x["engine_2"],
                     "stype": x.get("smoothing_type", ""), "meaning_changed": x.get("meaning_changed", "")})
    t = pd.DataFrame(j.read_sample()).merge(pd.DataFrame(rows), on="case")
    t = t[t.swap_of == ""]
    first = t.parakeet_is == "1"
    t["parakeet"] = t.label_1.where(first, t.label_2)
    t["other"] = t.label_2.where(first, t.label_1)
    t["drawn"] = t.groupby("cell").case.transform("size")
    t["w"] = t.cell_size.astype(float) / t.drawn
    pairs = pd.read_csv(j.PAIRS, low_memory=False, usecols=["corpus", "recording", "start", "differ"])
    pairs["recording"] = pairs.recording.astype(str)
    t["recording"] = t.recording.astype(str)
    t["start"] = t.start.astype(float).round(2)
    pairs["start"] = pairs.start.astype(float).round(2)
    t = t.merge(pairs.drop_duplicates(["corpus", "recording", "start"]), on=["corpus", "recording", "start"], how="left")
    return t


def credits(t: pd.DataFrame, verdict: str) -> pd.DataFrame:
    """Weighted spots where each engine's words got `verdict`. "content" is "smoothed" other
    than a restart or filler deleted: a word, grammar, dialect or words added."""
    if verdict == "content":
        t, verdict = t[~t.stype.isin(["restart_or_filler_deleted", "none", ""])], "smoothed"
    elif verdict == "meaning":
        t, verdict = t[t.meaning_changed == "yes"], "smoothed"
    out = []
    for r in t.itertuples():
        letter = r.case[0]
        if letter in "AC" and r.parakeet == verdict:
            out.append((r.corpus, "Parakeet", r.w, r.cell))
        if letter == "B" and r.other == verdict:
            who = [e for e in str(r.differ or r.lm_engine).replace(",", " ").split() if e != "Parakeet"] or [r.lm_engine]
            out += [(r.corpus, e, r.w, r.cell) for e in who]
    return pd.DataFrame(out, columns=["corpus", "engine", "w", "cell"])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="v2")
    ap.add_argument("--reps", type=int, default=400)
    ap.add_argument("--verdicts", default="smoothed,content,meaning,literal",
                    help="smoothed; content (not restarts or fillers); meaning (smoothed and the meaning changed); literal")
    args = ap.parse_args()
    t = judged(args.version)
    rec = pd.read_csv(FINDINGS / "recordings.csv", dtype={"recording": str})
    hours = rec.groupby(["corpus", "engine"]).minutes.sum() / 60
    rng = np.random.default_rng(2026)
    for verdict in args.verdicts.split(","):
        point = credits(t, verdict).groupby(["corpus", "engine"]).w.sum()
        boots = []
        cells = [g.index.to_numpy() for _, g in t.groupby("cell")]
        for _ in range(args.reps):
            b = t.loc[np.concatenate([rng.choice(ix, len(ix)) for ix in cells])]
            boots.append(credits(b, verdict).groupby(["corpus", "engine"]).w.sum())
        boots = pd.concat(boots, axis=1).fillna(0)
        rows = []
        for (c, e), v in point.items():
            h = hours.get((c, e))
            if not h:
                continue
            lo, hi = np.percentile(boots.loc[(c, e)] if (c, e) in boots.index else [0], [2.5, 97.5])
            rows.append({"data set": c, "engine": e, "per hour": round(v / h, 1),
                         "95% range": f"{lo / h:.1f} to {hi / h:.1f}", "spots (estimated)": round(v)})
        out = pd.DataFrame(rows).sort_values(["data set", "per hour"], ascending=[True, False])
        print(f"\n{verdict.upper()}: spots per hour of audio where Sonnet calls the engine's words {verdict} "
              f"(sample {args.version})")
        print(out.to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
