"""Hypotheses 4 to 7: the tests, read by the notebooks in notebooks/human-value-*.ipynb.

The plan is hypothesis-tests.md, "Hypotheses 4 to 7"; the formulas are in hypothesis-math.md,
"Hypotheses 4 to 6". This file reads only findings/human-value/ (written by
tools/human_value.py and tools/human_value_judge.py), so it runs on either laptop.

Every function takes a half ("explore" or "confirm") and returns a table with one row per
data set. The Supreme Court's confirm-half row is the test; the rest is labelled in the
notebooks.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

FOLDER = Path(__file__).resolve().parent.parent / "findings" / "human-value"
CORPORA = ["scotus", "coraal", "edacc", "earnings22"]
NAMES = {"scotus": "Supreme Court", "coraal": "CORAAL", "edacc": "EdAcc", "earnings22": "Earnings-22"}
SEED = 1201
FLIPS, BOOT = 10_000, 2_000
LONG = 3                # words: a long run
MIN_WORDS = 500         # a speaker needs this many record words to be a unit


# ---------------------------------------------------------------- reading

def runs(half: str) -> pd.DataFrame:
    """The kept runs (numbers, speaker changes, interjections and repeats left out)."""
    r = pd.read_csv(FOLDER / f"runs-{half}.csv.gz", keep_default_na=False, low_memory=False,
                    dtype={"recording": str, "speaker": str})
    return r[r.keep].copy()


def words(half: str) -> pd.DataFrame:
    """Record words per recording."""
    o = pd.read_csv(FOLDER / f"overlap-{half}.csv", dtype={"recording": str})
    return o.groupby(["corpus", "recording"], as_index=False).words.first()


def engines(table: pd.DataFrame) -> list[str]:
    return sorted(s for s in table.side.unique() if s != "record")


# ---------------------------------------------------------------- the paired test

def sign_flip_p(d: np.ndarray, seed: int = SEED) -> float:
    """One-sided p for mean(d) > 0: each recording's difference keeps or flips its sign."""
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(FLIPS, len(d)))
    return float((1 + ((signs * d).mean(axis=1) >= d.mean() - 1e-12).sum()) / (1 + FLIPS))


def paired(counts: pd.DataFrame, w: pd.Series) -> dict:
    """counts: one row per recording, a column "record" and one per engine. w: its words.
    Rates are per 100,000 record words."""
    eng = [c for c in counts.columns if c != "record"]
    rate = counts.div(w, axis=0) * 1e5
    d = (rate[eng].mean(axis=1) - rate["record"]).to_numpy()
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(d), size=(BOOT, len(d)))
    c_rec, c_eng, ww = counts["record"].to_numpy(), counts[eng].mean(axis=1).to_numpy(), w.to_numpy()
    boot_d = d[idx].mean(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        boot_ratio = c_eng[idx].sum(axis=1) / c_rec[idx].sum(axis=1)
    lo, hi = np.percentile(boot_d, [2.5, 97.5])
    rlo, rhi = np.nanpercentile(boot_ratio, [2.5, 97.5])
    pooled = counts.sum() / w.sum() * 1e5
    return {"recordings": len(d), "record": pooled["record"], "average engine": pooled[eng].mean(),
            "difference": d.mean(), "low": lo, "high": hi,
            "ratio": pooled[eng].mean() / pooled["record"] if pooled["record"] else np.nan,
            "ratio low": rlo, "ratio high": rhi, "p": sign_flip_p(d),
            **{e: pooled[e] for e in eng}}


def per_recording(table: pd.DataFrame, w: pd.DataFrame, corpus: str, weight: str | None = None):
    """Counts per recording and side for one data set, with every recording present."""
    ww = w[w.corpus == corpus].set_index("recording").words
    t = table[table.corpus == corpus]
    sides = ["record"] + sorted(s for s in t.side.unique() if s != "record")
    if weight:
        c = t.pivot_table(index="recording", columns="side", values=weight, aggfunc="sum", fill_value=0)
    else:
        c = t.groupby(["recording", "side"]).size().unstack(fill_value=0)
    return c.reindex(index=ww.index, columns=sides, fill_value=0), ww


def holm(p: pd.Series) -> pd.Series:
    """Holm's correction of a set of p-values."""
    order = p.sort_values().index
    m, worst, out = len(p), 0.0, {}
    for k, i in enumerate(order):
        worst = max(worst, min(1.0, (m - k) * p[i]))
        out[i] = worst
    return pd.Series(out).reindex(p.index)


# ---------------------------------------------------------------- hypothesis 5

def h5(half: str, with_omitted: bool = False) -> pd.DataFrame:
    """Long runs (3+ words) per 100,000 record words, record against the average engine."""
    r, w = runs(half), words(half)
    long = r[(r.length >= LONG) & (with_omitted | (r.kind != "omitted"))]
    rows = []
    for c in CORPORA:
        counts, ww = per_recording(long, w, c)
        rows.append({"data set": NAMES[c], **paired(counts, ww)})
    return pd.DataFrame(rows).set_index("data set")


def h5_lengths(half: str) -> pd.DataFrame:
    """Each side's runs by length, per 100,000 record words, and the share of its error words
    that sit in long runs."""
    r, w = runs(half), words(half)
    r = r[r.kind != "omitted"].copy()
    r["bin"] = pd.cut(r.length, [0, 1, 2, 5, 10, 10**6], labels=["1", "2", "3-5", "6-10", "11+"])
    total = w.groupby("corpus").words.sum()
    rows = []
    for (c, side), g in r.groupby(["corpus", "side"]):
        row = {"data set": NAMES[c], "side": side,
               **(g.groupby("bin", observed=False).size() / total[c] * 1e5).round(1).to_dict(),
               "error words in long runs": g[g.length >= LONG].length.sum() / g.length.sum()}
        rows.append(row)
    return pd.DataFrame(rows).set_index(["data set", "side"])


def h5_agreement(half: str) -> pd.DataFrame:
    """The check on hypothesis 5's bias: how often two transcripts agree word for word on a
    three-word stretch, an engine with the record against an engine with another engine."""
    o = pd.read_csv(FOLDER / f"overlap-{half}.csv", dtype={"recording": str})
    rows = []
    for c, g in o.groupby("corpus"):
        others = [k for k in g.columns if k.startswith("agree_") and k != "agree_record"]
        n = g.windows.sum()
        with_engines = np.nanmean([g[k].sum() / g.loc[g[k].notna(), "windows"].sum() for k in others
                                   if g[k].notna().any()])
        rows.append({"data set": NAMES[c], "engine with the record": g.agree_record.sum() / n,
                     "engine with another engine": with_engines})
    return pd.DataFrame(rows).set_index("data set").reindex([NAMES[c] for c in CORPORA])


# ---------------------------------------------------------------- hypothesis 6

def spread(c: np.ndarray, w: np.ndarray) -> float:
    """How much units differ in their true rate, as a share of the average rate: the
    variance of the rates less what counting alone gives, square root, over the mean."""
    if len(c) < 3:
        return np.nan
    r = c / w
    tau2 = max(0.0, r.var(ddof=1) - (c / w ** 2).mean())
    return float(np.sqrt(tau2) / r.mean()) if r.mean() > 0 else np.nan


def units(half: str) -> pd.DataFrame:
    """One row per speaker per recording with MIN_WORDS record words: its words and each
    side's number of runs."""
    r = runs(half)
    s = pd.read_csv(FOLDER / f"speakers-{half}.csv", keep_default_na=False,
                    dtype={"recording": str, "speaker": str})
    s = s[s.words >= MIN_WORDS]
    c = r.groupby(["corpus", "recording", "speaker", "side"]).size().unstack(fill_value=0).reset_index()
    return s.merge(c, on=["corpus", "recording", "speaker"], how="left").fillna(0)


def h6(half: str) -> pd.DataFrame:
    u = units(half)
    rows = []
    for c in CORPORA:
        g = u[u.corpus == c]
        eng = [e for e in engines(runs(half)[lambda x: x.corpus == c])]

        def stat(frame):
            w = frame.words.to_numpy(float)
            rec = spread(frame["record"].to_numpy(float), w)
            each = [spread(frame[e].to_numpy(float), w) for e in eng]
            return rec, each

        rec, each = stat(g)
        groups = [frame for _, frame in g.groupby("recording")]
        rng = np.random.default_rng(SEED)
        boot = []
        for _ in range(BOOT):
            pick = pd.concat([groups[k] for k in rng.integers(0, len(groups), len(groups))])
            b_rec, b_each = stat(pick)
            boot.append(np.mean(b_each) - b_rec)
        boot = np.array(boot)
        lo, hi = np.nanpercentile(boot, [2.5, 97.5])
        rows.append({"data set": NAMES[c], "speakers": len(g), "recordings": len(groups),
                     "record": rec, "average engine": float(np.mean(each)),
                     "difference": float(np.mean(each)) - rec, "low": lo, "high": hi,
                     "p": float((1 + (boot <= 0).sum()) / (1 + BOOT)),
                     **dict(zip(eng, each))})
    return pd.DataFrame(rows).set_index("data set")


# ---------------------------------------------------------------- hypothesis 7

def h7_overlap(half: str) -> pd.DataFrame:
    """Of the words where an engine differs from the record: the share where another engine
    differs too (and what chance would give), where another wrote exactly the same, and where
    every engine wrote exactly the same. 95% ranges from resampling recordings."""
    o = pd.read_csv(FOLDER / f"overlap-{half}.csv", dtype={"recording": str})
    cols = ["another_wrong_too", "chance_another_wrong", "another_same", "all_same"]
    rows = []
    for (c, e), g in o.groupby(["corpus", "engine"]):
        rng = np.random.default_rng(SEED)
        idx = rng.integers(0, len(g), size=(BOOT, len(g)))
        wrong = g.wrong.to_numpy(float)
        row = {"data set": NAMES[c], "engine": e, "differing words": int(wrong.sum())}
        for k in cols:
            v = g[k].to_numpy(float)
            lo, hi = np.percentile(v[idx].sum(axis=1) / wrong[idx].sum(axis=1), [2.5, 97.5])
            row[k] = v.sum() / wrong.sum()
            if k != "chance_another_wrong":
                row[k + " range"] = f"{lo:.1%} to {hi:.1%}"
        rows.append(row)
    return pd.DataFrame(rows).set_index(["data set", "engine"])


def h7_predictable(half: str, at_least: int = 3) -> pd.DataFrame:
    """The share of runs whose exact pair of words turns up in `at_least` or more recordings
    of the data set: the record's runs (shared by most engines) against one engine's own."""
    r = runs(half)
    r = r[r.kind == "swap"].copy()
    r["who"] = np.where(r.side == "record", "shared by most engines", "one engine alone")
    n = r.groupby(["corpus", "who", "record_words", "other_words"]).recording.transform("nunique")
    r["repeats"] = n >= at_least
    t = r.groupby(["corpus", "who"]).repeats.agg(["mean", "size"]).unstack("who")
    t.index = [NAMES[c] for c in t.index]
    return t.reindex([NAMES[c] for c in CORPORA])


# ---------------------------------------------------------------- hypothesis 4

def h4_spots(half: str) -> pd.DataFrame:
    """The judged sound-alike spots, one row per spot and transcript that wrote the word the
    judge turned down."""
    s = pd.read_csv(FOLDER / f"soundalike-{half}.csv", keep_default_na=False, dtype={"recording": str})
    s = s[~s.name].copy()
    s["id"] = s.corpus + "|" + s.recording + "|" + s.pos.astype(str)
    a = pd.read_csv(FOLDER / f"answers-sound-{half}.csv", keep_default_na=False, dtype=str)
    a = a.drop_duplicates("id", keep="last")[["id", "answer", "picked"]]
    return s.merge(a, on="id", how="inner")


def h4_wrong(spots: pd.DataFrame) -> pd.DataFrame:
    """One row per wrong pick: the record's where the judge picked the other word, an
    engine's where it wrote the word the judge did not pick."""
    rows = []
    wrote = [c for c in spots.columns if c.startswith("wrote_")]
    for d in spots.itertuples():
        if d.picked == d.other_word:
            rows.append((d.corpus, d.recording, "record", d.record_word, d.other_word))
            loser = "record"
        elif d.picked == d.record_word:
            loser = "other"
        else:
            continue                                # same word, or can't tell: nobody's error
        for k in wrote:
            if getattr(d, k) == loser:
                rows.append((d.corpus, d.recording, k[6:], d.record_word, d.other_word))
    return pd.DataFrame(rows, columns=["corpus", "recording", "side", "record_word", "other_word"])


def h4(half: str, once_per_recording: bool = False, without_top_pair: bool = False) -> pd.DataFrame:
    spots, w = h4_spots(half), words(half)
    rows = []
    for c in CORPORA:
        wrong = h4_wrong(spots[spots.corpus == c])
        if without_top_pair and len(wrong):
            pair = spots[spots.corpus == c].groupby(["record_word", "other_word"]).size().idxmax()
            both = {pair, pair[::-1]}
            wrong = wrong[[(a, b) not in both for a, b in zip(wrong.record_word, wrong.other_word)]]
        if once_per_recording:
            wrong = wrong.drop_duplicates()
        counts, ww = per_recording(wrong, w, c)
        if "record" not in counts or counts.shape[1] < 2:
            continue
        rows.append({"data set": NAMES[c], "judged spots": int((spots.corpus == c).sum()),
                     **paired(counts, ww)})
    return pd.DataFrame(rows).set_index("data set")


def h5_kinds(half: str) -> pd.DataFrame:
    """Long runs per 100,000 record words by kind, for each side. Seen from the side itself:
    "added" is words it has that the majority lacks, "omitted" words it lacks."""
    r, w = runs(half), words(half).groupby("corpus").words.sum()
    t = r[r.length >= LONG].groupby(["corpus", "side", "kind"]).size().unstack(fill_value=0)
    t = t.div(w, level=0, axis=0) * 1e5
    t.index = pd.MultiIndex.from_tuples([(NAMES[c], s) for c, s in t.index], names=["data set", "side"])
    return t[["swap", "added", "omitted"]]


# ---------------------------------------------------------------- hypothesis 7, part B

WHOSE = FOLDER.parent / "whose-error"
#: The listening strata where every engine agrees against the record on one word.
ALL_AGREE = ["baseline", "steno_scotus", "steno_typed", "misspelt_typed"]


def listening() -> pd.DataFrame:
    """Noah's latest answer for each listening spot, with its stratum and pool."""
    q = pd.read_csv(WHOSE / "queue.csv", keep_default_na=False, dtype={"recording": str})
    a = pd.read_csv(WHOSE / "answers.csv", keep_default_na=False).drop_duplicates("item", keep="last")
    return q[["item", "stratum", "pool", "corpus"]].merge(a[["item", "verdict"]], on="item")


def h7_by_ear() -> pd.DataFrame:
    """Where every engine agrees against the record: the share Noah heard as the record's
    error, as the engines' shared error, and as neither, each stratum weighted by its pool.
    95% ranges from resampling the answers within each stratum."""
    d = listening()
    d = d[d.stratum.isin(ALL_AGREE) & (d.verdict != "")]
    d["what"] = d.verdict.map({"engines": "the record's error", "record": "the engines' shared error"}
                              ).fillna("neither or unclear")
    kinds = ["the record's error", "the engines' shared error", "neither or unclear"]

    def weighted(frame):
        tot = {k: 0.0 for k in kinds}
        for _, g in frame.groupby("stratum"):
            for k in kinds:
                tot[k] += g.pool.iloc[0] * (g.what == k).mean()
        s = sum(tot.values())
        return {k: v / s for k, v in tot.items()}

    est = weighted(d)
    rng = np.random.default_rng(SEED)
    boot = []
    for _ in range(BOOT):
        pick = pd.concat([g.iloc[rng.integers(0, len(g), len(g))] for _, g in d.groupby("stratum")])
        boot.append(weighted(pick))
    boot = pd.DataFrame(boot)
    out = pd.DataFrame({"share": est, "low": boot.quantile(0.025), "high": boot.quantile(0.975)})
    out.attrs["heard"] = d.groupby("stratum").size().to_dict()
    return out.reindex(kinds)


def h7_judge_check() -> pd.DataFrame:
    """The judge against Noah's ear, on every listening spot he settled one way or the other
    (all strata: with only the all-agree strata there are too few spots where the record was
    right). Rows: whose version Noah heard. Columns: whose version the judge picked."""
    d = listening()
    a = pd.read_csv(FOLDER / "answers-shared-noah.csv", keep_default_na=False, dtype=str)
    a = a.drop_duplicates("id", keep="last").rename(columns={"id": "item", "picked": "judge"})
    d = d.merge(a[["item", "judge"]], on="item")
    d = d[d.verdict.isin(["record", "engines"])]
    name = {"record": "the record's", "engines": "the engines'"}
    d["Noah heard"] = d.verdict.map(name)
    d["judge picked"] = d.judge.map(name).fillna("cannot tell")
    return pd.crosstab(d["Noah heard"], d["judge picked"])


def h7_by_judge() -> dict:
    """Where the record stands alone on one word (confirm half's sample): the share where the
    judge picked the engines' version, so the record's error. As answered, and corrected for
    how often the judge disagrees with Noah's ear (Rogan and Gladen's correction:
    (seen - false alarms) / (hits - false alarms)). The range resamples both the sample and
    the listening spots."""
    s = pd.read_csv(FOLDER / "shared-sample.csv", keep_default_na=False, dtype={"recording": str})
    a = pd.read_csv(FOLDER / "answers-shared-confirm.csv", keep_default_na=False, dtype=str)
    d = s.merge(a.drop_duplicates("id", keep="last")[["id", "picked"]], on="id")
    told = d[d.picked.isin(["record", "engines"])]
    picks = (told.picked == "engines").to_numpy(float)

    v = listening()
    j = pd.read_csv(FOLDER / "answers-shared-noah.csv", keep_default_na=False, dtype=str)
    v = v.merge(j.drop_duplicates("id", keep="last").rename(columns={"id": "item"})[["item", "picked"]], on="item")
    v = v[v.verdict.isin(["record", "engines"]) & v.picked.isin(["record", "engines"])]
    when_engines = (v[v.verdict == "engines"].picked == "engines").to_numpy(float)   # hits
    when_record = (v[v.verdict == "record"].picked == "engines").to_numpy(float)     # false alarms

    def fix(seen, hits, false):
        return min(max((seen - false) / (hits - false), 0.0), 1.0) if hits > false else np.nan

    rng = np.random.default_rng(SEED)
    boot = [fix(rng.choice(picks, len(picks)).mean(), rng.choice(when_engines, len(when_engines)).mean(),
                rng.choice(when_record, len(when_record)).mean()) for _ in range(BOOT)]
    lo, hi = np.nanpercentile(boot, [2.5, 97.5])
    return {"judged": len(d), "cannot tell": int(len(d) - len(told)),
            "record's error, as answered": picks.mean(),
            "judge's hits": when_engines.mean(), "of": len(when_engines),
            "judge's false alarms": when_record.mean(), "of ": len(when_record),
            "record's error, corrected": fix(picks.mean(), when_engines.mean(), when_record.mean()),
            "low": lo, "high": hi,
            "by data set": told.groupby("corpus").picked.apply(lambda p: (p == "engines").mean()).round(3).to_dict(),
            "by kind": told.groupby("kind").picked.apply(lambda p: (p == "engines").mean()).round(3).to_dict()}
