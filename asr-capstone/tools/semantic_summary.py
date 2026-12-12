"""Sum up tools/semantic_distance.py: how far each engine moves the meaning, per data set.

Reads the per-recording files in D:/scotus-corpus/experiments/semantic/ and writes:
    findings/semantic/by-recording.csv      one row per recording and engine
    findings/semantic/by-engine.csv         one row per data set and engine, with 95% ranges
    findings/semantic/calibration.csv       threshold and ceiling per data set

Choices (research report section 3, pilot README):
- Sentences of 4+ reference words only; shorter ones ("yeah", "uh-huh") give noisy
  distances. Sentences the engine wrote nothing for have no distance; they are counted
  as a share ("deleted") instead.
- A recording's score is the mean distance over its sentences; an engine's is the mean
  over recordings, with a 95% range from resampling recordings (2,000 draws), so one long
  recording cannot carry an engine.
- "Moved": the share of sentences past the threshold that best separated Sonnet's
  meaning-changed from meaning-kept pairs in the pilot (Youden's J on gemma_std).
- Ceiling: median distance between two random reference sentences of 4+ words from the
  same data set (400 pairs, embedded here on the processor). The floor is about 0 (pilot:
  0.005 with a filler added), so "share of ceiling" = distance / ceiling.
- Flags per 1,000 compared-or-same sentences: negation on one side only, numbers differ.
- Contradictions per 1,000: flagged for negation and past the NLI model's contradiction line
  (semantic_distance.CONTRADICTION_LINE). "Moved" counts them too, whatever their
  distance: Gemma alone misses about 1 reversal in 6 (negation pilot, 15 Nov 2026).

    python tools/semantic_summary.py
"""
from __future__ import annotations

import os

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"       # processor only; see semantic_distance.py

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_curve

sys.path.insert(0, str(Path(__file__).resolve().parent))
import semantic_distance as sd  # noqa: E402

CAP = Path(__file__).resolve().parent.parent
OUT = CAP / "findings" / "semantic"
MIN_WORDS, DRAWS, PAIRS = 4, 2000, 400
rng = np.random.default_rng(698)


def threshold() -> float:
    p = pd.read_csv(OUT / "pilot" / "scores.csv")
    p = p[p.group.isin(["same", "reworded", "changed", "opposite"])]
    y = p.group.isin(["changed", "opposite"])
    fpr, tpr, cut = roc_curve(y, p.gemma_std)
    return float(cut[np.argmax(tpr - fpr)])


def ceilings(rows: pd.DataFrame) -> dict[str, float]:
    model = sd.load_model()[0]
    out = {}
    for corpus, g in rows.groupby("corpus"):
        refs = g.loc[g.ref_words >= MIN_WORDS, "reference"].drop_duplicates().to_numpy()
        a, b = rng.choice(refs, PAIRS), rng.choice(refs, PAIRS)
        ea = model.encode(list(a), prompt_name=sd.PROMPT, normalize_embeddings=True)
        eb = model.encode(list(b), prompt_name=sd.PROMPT, normalize_embeddings=True)
        out[corpus] = float(np.median(1 - (ea * eb).sum(1)))
    return out


def ci(values: np.ndarray) -> tuple[float, float]:
    if len(values) < 2:
        return (np.nan, np.nan)
    means = rng.choice(values, (DRAWS, len(values))).mean(1)
    return tuple(np.percentile(means, [2.5, 97.5]))


def main() -> int:
    files = sorted(sd.OUT.glob("*/*.csv.gz"))
    rows = pd.concat((pd.read_csv(f, keep_default_na=False, na_values={"distance": [""], "contradiction": [""]}) for f in files),
                     ignore_index=True)
    rows = rows[rows.ref_words >= MIN_WORDS].copy()
    # the flags as semantic_distance.flags defines them now, from the saved text
    rows["negation"], rows["number"] = zip(*(sd.flags(r, e) for r, e in zip(rows.reference, rows.engine_text)))
    rows = rows.drop(columns="engine_text")
    cut = threshold()
    ceiling = ceilings(rows)
    scored = rows[rows.status != "deleted"].copy()
    scored["reversal"] = scored.negation & (scored.contradiction > sd.CONTRADICTION_LINE)
    scored["moved_gemma"] = scored.distance > cut
    scored["moved"] = scored.moved_gemma | scored.reversal
    flags = {"negation": "negation", "number": "number", "reversal": "reversal", "moved_gemma": "moved_gemma"}
    rec = (scored.groupby(["corpus", "engine", "recording"])
           .agg(sentences=("distance", "size"), distance=("distance", "mean"), moved=("moved", "mean"),
                **{f: (c, "mean") for f, c in flags.items()})
           .join(rows.assign(deleted=rows.status == "deleted")
                 .groupby(["corpus", "engine", "recording"]).deleted.mean()))
    rec.to_csv(OUT / "by-recording.csv")
    out = []
    for (corpus, engine), g in rec.groupby(level=["corpus", "engine"]):
        lo, hi = ci(g.distance.to_numpy())
        out.append({"corpus": corpus, "engine": engine, "recordings": len(g), "sentences": int(g.sentences.sum()),
                    "distance": g.distance.mean(), "distance_lo": lo, "distance_hi": hi,
                    "share_of_ceiling": g.distance.mean() / ceiling[corpus],
                    "moved": g.moved.mean(), "moved_gemma_only": g.moved_gemma.mean(), "deleted": g.deleted.mean(),
                    "negation_per_1000": 1000 * g.negation.mean(), "number_per_1000": 1000 * g.number.mean(),
                    "contradictions_per_1000": 1000 * g.reversal.mean()})
    table = pd.DataFrame(out).round(4)
    table.to_csv(OUT / "by-engine.csv", index=False)
    pd.DataFrame([{"corpus": c, "ceiling": v, "threshold": cut} for c, v in ceiling.items()]).round(4) \
        .to_csv(OUT / "calibration.csv", index=False)
    pd.set_option("display.width", 220)
    print(f"threshold {cut:.4f}; ceilings {({k: round(v, 3) for k, v in ceiling.items()})}")
    print(table.to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
