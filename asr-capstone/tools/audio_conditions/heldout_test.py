"""Hypothesis 15: do the audio-condition findings hold on two terms they were not found on?

The plan, with every prediction and the rule for each, is in hypothesis-tests.md ("Hypothesis
15", committed 10 Dec 2026 before the held-out word table existed). October Terms 2016 and
2018 (135 Supreme Court arguments, the same four engines) were labelled by the same tools into
a folder of their own. This runs condition_model.py's per-data-set model and three of
condition_followups.py's steps on that folder, unchanged, and sets each result beside the
original from the 258 arguments of the four terms.

How to run (from asr-capstone/, in the tables environment, after master_tables.py --words and
--join have been run with the same two settings):
    $env:AUDIO_CONDITIONS_SET = 'heldout'
    $env:AUDIO_CONDITIONS_DIR = 'D:/scotus-corpus/experiments/audio-conditions/heldout'
    D:\\audio-labels-env\\venvs\\tables\\Scripts\\python.exe tools/audio_conditions/heldout_test.py

Writes, in findings/audio-conditions/heldout/: adjusted.csv (the model, as the original file),
clean-audio.csv, error-shares.csv, engine-robustness.csv (the three follow-ups) and
verdicts.csv (one row per prediction: original, held-out, interval, verdict).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

if os.environ.get("AUDIO_CONDITIONS_SET") != "heldout" or "heldout" not in os.environ.get("AUDIO_CONDITIONS_DIR", ""):
    sys.exit("set AUDIO_CONDITIONS_SET=heldout and AUDIO_CONDITIONS_DIR to the held-out folder first")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import condition_followups as fu  # noqa: E402
import condition_model as cm  # noqa: E402

ORIGINAL = Path(__file__).resolve().parents[2] / "findings" / "audio-conditions"
OUT = ORIGINAL / "heldout"
FACTOR = 1.5   # "confirmed": within this factor of the original, interval excluding 1 on its side
#: (name in the plan, term, level, main or secondary)
RATIOS = [("15a overlap only", "turns", "overlap only", "main"),
          ("15b overlap and speaker change", "turns", "overlap and speaker change", "main"),
          ("15c speaker change only", "turns", "speaker change only", "main"),
          ("15d low or very low SNR, adjusted", "low or very low SNR", "yes", "main"),
          ("justice against advocate", "who", "justice", "secondary"),
          ("poor quality", "poor quality", "yes", "secondary"),
          ("fast speech", "fast speech", "yes", "secondary"),
          ("slow speech", "slow speech", "yes", "secondary")]


def verdict(orig: float, new: float, lo: float, hi: float) -> str:
    same_side = lo > 1 if orig > 1 else hi < 1
    if not same_side:
        return "not confirmed"
    return "confirmed" if orig / FACTOR <= new <= orig * FACTOR else "same direction only"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cm.CORPORA = ["scotus"]
    fu.OUT = OUT
    # A label with no span anywhere in the held-out terms has no column: it is 0 everywhere.
    have = set(cm._label_columns())
    probe = pd.DataFrame({c: [0.0] for c in have} | {"n_speaker_changes": [0]})
    # (Since 11 Dec 2026 only the missing column is taken as 0. Before, the whole condition was
    # switched off, which was wrong for a condition built from two columns when one was there.
    # On October Terms 2016 and 2018 every column of every tested condition exists, so the
    # committed results do not depend on this.)
    for name, rule in list(cm.CONDITIONS.items()):
        absent, trial = [], probe
        while True:
            try:
                rule(trial)
                break
            except KeyError as missing:
                column = missing.args[0]
                if column in absent:
                    raise
                absent.append(column)
                trial = trial.assign(**{column: 0.0})
        if absent:
            print(f"no column {absent} in the held-out table: taken as 0 everywhere in '{name}'")
            cm.CONDITIONS[name] = lambda s, rule=rule, absent=tuple(absent): rule(
                s.assign(**{c: 0.0 for c in absent if c not in s.columns}))
    s = fu.frame()
    print(s.groupby("part", observed=True)["recording"].nunique().to_string())

    rng = np.random.default_rng(20261210)
    c = cm.cells(s, cm.COMMON, cm.GROUPS["scotus"])
    rows = cm.run_model(c, cm.GROUPS["scotus"], "scotus", "data set", "4 engines", reps=300, rng=rng)
    rows += cm.run_model(c, cm.GROUPS["scotus"], "scotus", "within recording", "4 engines", reps=0, rng=rng,
                         fixed="recording")
    new = pd.DataFrame(rows)
    new.to_csv(OUT / "adjusted.csv", index=False)

    old = pd.read_csv(ORIGINAL / "adjusted.csv")
    old = old[(old["corpus"] == "scotus") & (old["model"] == "data set") & (old["engine"] == "4 engines")]
    held = new[new["model"] == "data set"]
    out = []

    def row(frame: pd.DataFrame, term: str, level: str):
        m = frame[(frame["term"] == term) & (frame["level"].astype(str) == level)]
        return m.iloc[0] if len(m) else None

    for name, term, level, kind in RATIOS:
        o, h = row(old, term, level), row(held, term, level)
        if h is None:
            out.append({"prediction": name, "kind": kind, "original": o["rate_ratio"], "verdict": "no estimate"})
            continue
        out.append({"prediction": name, "kind": kind, "original": o["rate_ratio"],
                    "original_lo": o["ratio_lo"], "original_hi": o["ratio_hi"],
                    "heldout": h["rate_ratio"], "heldout_lo": h["ratio_lo"], "heldout_hi": h["ratio_hi"],
                    "heldout_recordings": h["recordings_with"], "heldout_ref_tokens": h["ref_tokens_with"],
                    "verdict": verdict(o["rate_ratio"], h["rate_ratio"], h["ratio_lo"], h["ratio_hi"])})
    o, h = row(old, "low or very low SNR", "yes"), row(held, "low or very low SNR", "yes")
    if h is not None:
        fold = h["raw_ratio"] / h["rate_ratio"]
        out.append({"prediction": "15e raw low-SNR ratio at least twice the adjusted one", "kind": "main",
                    "original": round(o["raw_ratio"] / o["rate_ratio"], 2), "heldout": round(fold, 2),
                    "verdict": "confirmed" if fold >= 2 else "not confirmed"})

    for step in ("clean", "shares", "engines"):
        print(f"\n===== {step} =====")
        fu.STEPS[step]()
    sh = pd.read_csv(OUT / "error-shares.csv")
    sh = sh[(sh["corpus"] == "scotus") & sh["split"].str.startswith("four")
            & sh["seconds"].isin(["overlap", "speaker change"])]
    words, errors = sh["share_of_words_pct"].sum(), sh["share_of_errors_pct"].sum()
    out.append({"prediction": "overlap and speaker changes: under 10% of words, over 20% of errors",
                "kind": "secondary", "original": "6% of words, 26% of errors",
                "heldout": f"{words:.1f}% of words, {errors:.1f}% of errors",
                "verdict": "confirmed" if words < 10 and errors > 20 else "not confirmed"})
    cl = pd.read_csv(OUT / "clean-audio.csv")
    best = cl.loc[cl["wer_clean"].idxmin()]
    out.append({"prediction": "best engine on clean seconds between 2.5% and 3.7%", "kind": "secondary",
                "original": "3.05 (Qwen3)", "heldout": f"{best['wer_clean']} ({best['engine']})",
                "verdict": "confirmed" if 2.5 <= best["wer_clean"] <= 3.7 else "not confirmed"})
    er = pd.read_csv(OUT / "engine-robustness.csv")
    er = er[er["condition"] == "overlap"]
    least = bool(len(er)) and bool((er["extra_ratio"] > 1).all())
    out.append({"prediction": "Whisper's error rate rises least in overlap", "kind": "secondary",
                "original": "every other engine's extra ratio above 1",
                "heldout": "; ".join(f"{r.engine} {r.extra_ratio} ({r.lo}-{r.hi})" for r in er.itertuples()),
                "verdict": "confirmed" if least else "not confirmed"})

    v = pd.DataFrame(out)
    v.to_csv(OUT / "verdicts.csv", index=False)
    pd.set_option("display.width", 250, "display.max_colwidth", 70)
    print("\n" + v.to_string(index=False))
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
