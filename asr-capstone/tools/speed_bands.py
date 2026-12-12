"""Hypothesis 13: each engine's error rate at the speeds court reporters certify at. An estimate.

The plan is hypothesis-tests.md, "Hypotheses 8 to 13". NCRA's skills tests are dictated at 180,
200 and 225 words a minute for the Registered Professional Reporter and 200, 240 and 260 for
the Registered Merit Reporter. The bands were fixed before anything was counted:

    under 180, 180-200, 200-225, 225-260, 260 and over        (words a minute)

A word's speed is the word table's `local_rate`: record words per second within 3 seconds
either side of it, so six seconds of speech. It moves in steps of 10 words a minute. A band
includes its lower edge.

Only the engines are measured. The record's errors are found through the engines agreeing
against it, which is not a fair count by speed.

Reads the four-engine word tables on the 5090 laptop (<scotus_corpus>/word-tables/
four-engines-OT<year>.csv.gz, from tools/word_table.py). Writes into findings/speed-bands/:

  counts.csv   per recording and band: record words, and each engine's wrong words
  bands.csv    per band and engine: error rate with a 95% range from resampling recordings,
               and the share of all words in the band; all four terms, each term, and
               all four terms counting calm words only (away from dashes and speaker changes)

    python tools/speed_bands.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lineup  # noqa: E402

OUT = lineup.FINDINGS / "speed-bands"
TERMS = ["OT2010", "OT2017", "OT2021", "OT2025"]
EDGES = [0, 180, 200, 225, 260, np.inf]
BANDS = ["under 180", "180-200", "200-225", "225-260", "260 and over"]
SEED, BOOT = 1201, 2000
CALM_TURN = 10          # words from a change of speaker; the error model's "far"


def counts() -> pd.DataFrame:
    rows = []
    for term in TERMS:
        path = lineup.scotus_root() / "word-tables" / f"four-engines-{term}.csv.gz"
        table = pd.read_csv(path, dtype={"recording": str})
        engines = [c for c in table.columns if c.startswith("ok_")]
        table = table.dropna(subset=["local_rate"])
        # local_rate is a whole number of words over six seconds; rounding keeps 200 in 200-225.
        per_minute = (table.local_rate * 60).round()
        table["band"] = pd.cut(per_minute, EDGES, labels=BANDS, right=False).astype(str)
        # Added after the bands were first seen, to qualify them: two people talking at once
        # put more record words into six seconds, so a "fast" stretch may be crosstalk. A calm
        # word has no reporter's dash within two words and is more than CALM_TURN words from a
        # change of speaker.
        table["calm"] = ((table.near_dash == 0) & (table.words_to_turn > CALM_TURN)).astype(int)
        for e in engines:
            table[e.replace("ok_", "wrong_")] = 1 - table[e]
            table[e.replace("ok_", "calmwrong_")] = (1 - table[e]) * table.calm
        wrong = [e.replace("ok_", "wrong_") for e in engines]
        extra = ["calm", "near_dash"] + [e.replace("ok_", "calmwrong_") for e in engines]
        got = table.groupby(["recording", "band"])[wrong + extra].sum()
        got.insert(0, "words", table.groupby(["recording", "band"]).size())
        got = got.reset_index()
        got.insert(0, "term", term)
        rows.append(got)
        print(f"{term}: {len(table):,} words in {table.recording.nunique()} recordings")
    return pd.concat(rows, ignore_index=True)


def calm_only(c: pd.DataFrame) -> pd.DataFrame:
    """The same table counting only calm words."""
    out = c[["term", "recording", "band"]].copy()
    out["words"] = c.calm
    for col in c.columns:
        if col.startswith("calmwrong_"):
            out[col.replace("calmwrong_", "wrong_")] = c[col]
    return out


def rates(c: pd.DataFrame, label: str) -> list[dict]:
    """Error rate per band and engine over these recordings, with a range."""
    engines = [col[len("wrong_"):] for col in c.columns if col.startswith("wrong_")]
    recordings = sorted(c.recording.unique())
    place = {r: k for k, r in enumerate(recordings)}
    draws = np.random.default_rng(SEED).integers(0, len(recordings), size=(BOOT, len(recordings)))
    total = c.words.sum()
    rows = []
    for band in BANDS:
        mine = c[c.band == band]
        words = np.zeros(len(recordings))
        words[[place[r] for r in mine.recording]] = mine.words
        for e in engines:
            wrong = np.zeros(len(recordings))
            wrong[[place[r] for r in mine.recording]] = mine[f"wrong_{e}"]
            with np.errstate(divide="ignore", invalid="ignore"):
                low, high = np.nanpercentile(100 * wrong[draws].sum(axis=1) / words[draws].sum(axis=1),
                                             [2.5, 97.5])
            rows.append({"terms": label, "band": band, "engine": e, "words": int(words.sum()),
                         "share_of_words": words.sum() / total,
                         "error_rate": 100 * wrong.sum() / words.sum(), "low": low, "high": high})
    return rows


def main() -> int:
    c = counts()
    OUT.mkdir(parents=True, exist_ok=True)
    c.to_csv(OUT / "counts.csv", index=False)
    rows = rates(c, "all four")
    for term in TERMS:
        rows += rates(c[c.term == term], term)
    rows += rates(calm_only(c), "all four, calm words only")
    bands = pd.DataFrame(rows)
    by_band = c.groupby("band")[["words", "calm", "near_dash"]].sum()
    print((by_band[["calm", "near_dash"]].div(by_band.words, axis=0)).reindex(BANDS).round(3))
    calm = bands[bands.terms == "all four, calm words only"]
    print(calm.pivot(index="band", columns="engine", values="error_rate").reindex(BANDS).round(2))
    print(calm.groupby("band").share_of_words.first().reindex(BANDS).round(3))
    bands.round(4).to_csv(OUT / "bands.csv", index=False)
    everything = bands[bands.terms == "all four"]
    print(everything.pivot(index="band", columns="engine", values="error_rate").reindex(BANDS).round(2))
    print(everything.groupby("band").share_of_words.first().reindex(BANDS).round(3))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
