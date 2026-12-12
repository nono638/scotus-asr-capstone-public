"""Hypotheses 8 to 10 and 12: the tests and estimates, read by notebooks/combine-*.ipynb.

The plan is hypothesis-tests.md, "Hypotheses 8 to 13"; the formulas are in hypothesis-math.md,
"Hypotheses 8 to 13". This file reads only findings/combine/ (written by tools/combine.py),
so it runs on either laptop.

Every function takes a half ("explore", "confirm" or "ot2018") and returns a table with one
row per data set. The Supreme Court's confirm-half row is the test. On the explore half the
trust table and the line are scored on the recordings they were learned from, so those
figures flatter them; the notebooks label them as exploration.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from human_value_tests import BOOT, CORPORA, NAMES, SEED, holm, sign_flip_p  # noqa: F401

FOLDER = Path(__file__).resolve().parent.parent / "findings" / "combine"
TRANSCRIPTS = ["qwen3", "combined", "vote", "ceiling"]
KINDS = ["wrong", "left_out", "added"]
WORTH_IT = 0.05         # the smallest relative gain worth four engines, set beforehand
FLAGS = {"any": "any other engine differs", "two": "at least two differ"}


# ---------------------------------------------------------------- reading

def recordings(half: str) -> pd.DataFrame:
    """One row per recording, with each transcript's errors added up."""
    r = pd.read_csv(FOLDER / f"recordings-{half}.csv", dtype={"recording": str})
    for t in TRANSCRIPTS:
        r[t] = r[[f"{t}_{k}" for k in KINDS]].sum(axis=1)
    r["disputed"] = (r.flag_any + r.gaps_any) / r.qwen3_words
    r["disputed_two"] = (r.flag_two + r.gaps_two) / r.qwen3_words
    r["error_rate"] = 100 * r.qwen3 / r.words
    return r


def table(corpus: str = "scotus") -> pd.DataFrame:
    """The trust table for one data set, the commonest patterns first."""
    return pd.read_csv(FOLDER / f"table-{corpus}.csv", dtype={"pattern": str}, keep_default_na=False)


def draws(n: int) -> np.ndarray:
    """Recordings resampled with replacement: BOOT rows of n places."""
    return np.random.default_rng(SEED).integers(0, n, size=(BOOT, n))


def span(values: np.ndarray) -> tuple[float, float]:
    low, high = np.nanpercentile(values, [2.5, 97.5])
    return float(low), float(high)


def by_corpus(half: str):
    r = recordings(half)
    for corpus in CORPORA:
        mine = r[r.corpus == corpus].reset_index(drop=True)
        if len(mine):
            yield corpus, mine


# ---------------------------------------------------------------- hypothesis 8

def h8(half: str) -> pd.DataFrame:
    """The combined transcript against Qwen3 alone. Rates are errors per 100 record words."""
    rows = {}
    for corpus, r in by_corpus(half):
        d = (100 * (r.qwen3 - r.combined) / r.words).to_numpy()
        i = draws(len(r))
        q, c, v = r.qwen3.to_numpy(), r.combined.to_numpy(), r.vote.to_numpy()
        low, high = span(d[i].mean(axis=1))
        g_low, g_high = span(1 - c[i].sum(axis=1) / q[i].sum(axis=1))
        v_low, v_high = span(1 - v[i].sum(axis=1) / q[i].sum(axis=1))
        words = r.words.sum()
        rows[NAMES[corpus]] = {
            "recordings": len(r), "Qwen3": 100 * q.sum() / words, "combined": 100 * c.sum() / words,
            "difference": d.mean(), "low": low, "high": high, "p": sign_flip_p(d),
            "gain": 1 - c.sum() / q.sum(), "gain low": g_low, "gain high": g_high,
            "better in": int((d > 0).sum()), "worse in": int((d < 0).sum()),
            "slots changed per 1,000 words": 1000 * r.changed.sum() / r.qwen3_words.sum(),
            "plain vote": 100 * v.sum() / words, "vote gain": 1 - v.sum() / q.sum(),
            "vote gain low": v_low, "vote gain high": v_high,
            "ceiling": 100 * r.ceiling.sum() / words}
    return pd.DataFrame(rows).T


def h8_kinds(half: str) -> pd.DataFrame:
    """Each transcript's wrong, left-out and added words per 100 record words."""
    rows = {}
    for corpus, r in by_corpus(half):
        for t in TRANSCRIPTS:
            rows[NAMES[corpus], t] = {k.replace("_", " "): 100 * r[f"{t}_{k}"].sum() / r.words.sum()
                                      for k in KINDS}
    return pd.DataFrame(rows).T


def h8a(half: str) -> pd.DataFrame:
    """The ceiling: the error rate if the right group were always taken, with a range."""
    rows = {}
    for corpus, r in by_corpus(half):
        i = draws(len(r))
        q, top, w = r.qwen3.to_numpy(), r.ceiling.to_numpy(), r.words.to_numpy()
        low, high = span(100 * top[i].sum(axis=1) / w[i].sum(axis=1))
        g_low, g_high = span(1 - top[i].sum(axis=1) / q[i].sum(axis=1))
        rows[NAMES[corpus]] = {"Qwen3": 100 * q.sum() / w.sum(), "ceiling": 100 * top.sum() / w.sum(),
                               "low": low, "high": high, "errors it removes": 1 - top.sum() / q.sum(),
                               "removes low": g_low, "removes high": g_high}
    return pd.DataFrame(rows).T


# ---------------------------------------------------------------- hypothesis 9

def lines(flag: str = "any") -> pd.DataFrame:
    fitted = pd.read_csv(FOLDER / "lines.csv")
    return fitted[fitted.flag == flag].set_index("corpus")


def h9(half: str, flag: str = "any") -> pd.DataFrame:
    """Does the share of disputed slots predict Qwen3's error rate better than the average?

    flag="any" is hypothesis 9 as planned: slots at least one other engine disputes.
    flag="two" is hypothesis 9b: slots at least two dispute. It was added after the confirm
    half was run and before OT2018 was transcribed, so only its OT2018 row is a test.
    ot2018 is a Supreme Court term, so it uses the Supreme Court's line.
    """
    fitted = lines(flag)
    rows = {}
    for corpus, r in by_corpus(half):
        a, b, mean = fitted.loc[corpus, ["a", "b", "mean_error_rate"]]
        x = r["disputed" if flag == "any" else "disputed_two"].to_numpy()
        y = r.error_rate.to_numpy()
        off_line, off_mean = np.abs(y - (a + b * x)), np.abs(y - mean)
        d = off_mean - off_line
        i = draws(len(r))
        low, high = span(d[i].mean(axis=1))
        rank = pd.Series(x).corr(pd.Series(y), method="spearman")
        ranks = [pd.Series(x[k]).corr(pd.Series(y[k]), method="spearman") for k in i[:500]]
        worst = set(np.argsort(-y)[:int(np.ceil(len(r) / 10))])
        most = set(np.argsort(-x)[:int(np.ceil(len(r) / 5))])
        rows[NAMES[corpus]] = {
            "recordings": len(r), "off by, the average": off_mean.mean(),
            "off by, the line": off_line.mean(), "difference": d.mean(), "low": low, "high": high,
            "p": sign_flip_p(d), "rank correlation": rank, "rank low": span(np.array(ranks))[0],
            "rank high": span(np.array(ranks))[1],
            "variation explained": 1 - ((y - a - b * x) ** 2).sum() / ((y - mean) ** 2).sum(),
            "worst tenth": len(worst), "of them in the most-disputed fifth": len(worst & most)}
    return pd.DataFrame(rows).T


# ---------------------------------------------------------------- hypothesis 10

def h10(half: str) -> pd.DataFrame:
    """Each flag's work (share of Qwen3's words flagged), its catch (share of Qwen3's errors
    on flagged slots) and what is left (errors per 100 unflagged words)."""
    rows = {}
    for corpus, r in by_corpus(half):
        i = draws(len(r))
        n, errors = r.qwen3_words.to_numpy(), r.errors.to_numpy()
        for flag, meaning in FLAGS.items():
            f, caught = r[f"flag_{flag}"].to_numpy(), r[f"caught_{flag}"].to_numpy()
            work = span(f[i].sum(axis=1) / n[i].sum(axis=1))
            catch = span(caught[i].sum(axis=1) / errors[i].sum(axis=1))
            left = span(100 * (errors - caught)[i].sum(axis=1) / (n - f)[i].sum(axis=1))
            rows[NAMES[corpus], meaning] = {
                "work": f.sum() / n.sum(), "work low": work[0], "work high": work[1],
                "catch": caught.sum() / errors.sum(), "catch low": catch[0], "catch high": catch[1],
                "left over": 100 * (errors - caught).sum() / (n - f).sum(),
                "left low": left[0], "left high": left[1],
                "error rate, all words": 100 * errors.sum() / n.sum(),
                "gaps flagged per 1,000 words": 1000 * r[f"gaps_{flag}"].sum() / n.sum()}
    return pd.DataFrame(rows).T


# ---------------------------------------------------------------- hypothesis 12

def h12(half: str) -> pd.DataFrame:
    """The share of an engine's one-for-one wrong words that are a pair (record word,
    written word) repeated three or more times in the same recording."""
    w = pd.read_csv(FOLDER / f"wordlist-{half}.csv", dtype={"recording": str})
    rows = {}
    for corpus in CORPORA:
        for engine in w[w.corpus == corpus].engine.unique():
            mine = w[(w.corpus == corpus) & (w.engine == engine)]
            both = mine.groupby("recording")[["swaps", "repeated"]].sum()
            i = draws(len(both))
            s, rep = both.swaps.to_numpy(), both.repeated.to_numpy()
            low, high = span(rep[i].sum(axis=1) / s[i].sum(axis=1))
            row = {"wrong words": int(s.sum()), "repeated": rep.sum() / s.sum(), "low": low, "high": high}
            if mine.names_possible.all():
                for name, label in [(True, "names"), (False, "other words")]:
                    part = mine[mine.name == name]
                    row[f"{label}: wrong words"] = int(part.swaps.sum())
                    row[f"{label}: repeated"] = part.repeated.sum() / max(part.swaps.sum(), 1)
            rows[NAMES[corpus], engine] = row
    return pd.DataFrame(rows).T


def pairs(half: str, corpus: str = "scotus", top: int = 15) -> pd.DataFrame:
    """Qwen3's most repeated wrong words in one recording, to show what they look like."""
    p = pd.read_csv(FOLDER / f"pairs-{half}.csv", dtype={"recording": str}, keep_default_na=False)
    return p[p.corpus == corpus].sort_values("times", ascending=False).head(top)[
        ["recording", "record", "written", "name", "times"]]


# ---------------------------------------------------------------- the two tests together

def verdicts(half: str = "confirm") -> pd.DataFrame:
    """The two main tests with Holm's correction across them, and the replications with
    Holm's correction across the three within each hypothesis."""
    eight, nine = h8(half), h9(half)
    main = pd.Series({"8 Trust rule": eight.loc["Supreme Court", "p"],
                      "9 Hard hearings": nine.loc["Supreme Court", "p"]})
    out = pd.DataFrame({"data set": "Supreme Court", "p": main, "Holm": holm(main)})
    rows = [out]
    for label, t in [("8 Trust rule", eight), ("9 Hard hearings", nine)]:
        others = t.drop(index="Supreme Court").p
        if len(others):
            rows.append(pd.DataFrame({"data set": others.index, "p": others.to_numpy(),
                                      "Holm": holm(others).to_numpy()},
                                     index=[f"{label} (replication)"] * len(others)))
    return pd.concat(rows)
