"""Two questions about human raters (overnight audit 2, 11 Dec 2026).

E. Noah rated 96 of his 100 held-out error sentences for severity (0 to 4; "serious" is 3 or 4).
   Weighted back to all the error sentences they stand for, what share does he call serious,
   and how does that compare with Sonnet's and Qwen's share on the same 96 sentences?

F. On the public site's rating page, how many answers did each rater other than Noah give, and
   how well do two raters agree on the clips both rated?

How to run (from asr-capstone, with the project's Python):

    ..\\.venv\\Scripts\\python.exe tools\\overnight2_raters.py noah
    ..\\.venv\\Scripts\\python.exe tools\\overnight2_raters.py site <answers-all-DATE.csv> --noah-uid <id>

`noah` needs nothing but the repository. `site` needs the file that the site's admin page
downloads ("answers-all-<date>.csv"), which only Noah can make, and Noah's own id on the site,
which is not written anywhere in the repository. `--robot-uid` (may be repeated) names accounts to
leave out. No network, no GPU, no paid call.

What it writes, all under findings/overnight-2/ and all totals (never one person's answer to one
item, never an id, never an email address):

    E-weighted-serious.csv     noah: each rater's serious share, by weighting, with ranges
    E-crosstab-serious.csv     noah: the 2 by 2 tables of counts behind McNemar's test
    E-strata.csv               noah: how many rated sentences each data set and group holds
    F-rater-counts.csv         site: answers per rater (as "rater A", ...) and data set
    F-agreement.csv            site: agreement of each pair of raters on shared clips
    F-crosstab.csv             site: the pair's answers against each other, as counts

The weights for E. The 3,008 were drawn in cells (data set, engine, half, group A to D); a
sentence's first weight is its cell's pool over the number drawn. Noah's 100 were then drawn from
the confirm half of that sample, 6 or 7 per data set and group, any engine. So the chance a
sentence reached Noah is the product of two steps, and its weight is

    (pool of its cell / drawn in its cell) x (sampled in its data set and group / rated by Noah there)

("product"). The four sentences he could not rate are treated as missing at random inside their
data set and group. A second weighting ("collapsed") ignores the engine: every rated sentence in
a data set and group gets the same weight, that group's whole pool over the number rated. Both
are shown beside the plain, unweighted share. Ranges come from resampling whole recordings.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
OUT = TOOLS.parent / "findings" / "overnight-2"
SEVERITY = TOOLS.parent / "findings" / "severity"
SEED, BOOT = 1211, 5000
FEW = 10          # a rater with fewer answers than this is reported only as "under 10"


def span(values: np.ndarray) -> tuple[float, float]:
    low, high = np.nanpercentile(values, [2.5, 97.5])
    return float(low), float(high)


def mcnemar_exact(only_first: int, only_second: int) -> float:
    """Two-sided exact McNemar: the discordant pairs split like a fair coin."""
    n, k = only_first + only_second, min(only_first, only_second)
    if n == 0:
        return float("nan")
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def kappa(a: np.ndarray, b: np.ndarray, k: int, w: np.ndarray | None = None, quadratic: bool = False) -> float:
    """Cohen's kappa on categories 0..k-1; `w` weights the items; quadratic weights if asked."""
    seen = np.zeros((k, k))
    np.add.at(seen, (a, b), np.ones(len(a)) if w is None else w)
    if not seen.sum():
        return float("nan")
    seen /= seen.sum()
    expected = np.outer(seen.sum(1), seen.sum(0))
    d = np.subtract.outer(np.arange(k), np.arange(k))
    cost = (d ** 2) if quadratic else (d != 0).astype(float)
    bottom = (cost * expected).sum()
    return float(1 - (cost * seen).sum() / bottom) if bottom else float("nan")


# ------------------------------------------------------------------------------------ E

def noah() -> None:
    import severity as sv                      # read only: sample_rows() and the judges' answers
    OUT.mkdir(parents=True, exist_ok=True)
    sheet = pd.read_csv(SEVERITY / "noah-100.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    rated = sheet[sheet.severity_0_to_4.str.strip() != ""][["case", "severity_0_to_4"]].copy()
    rated["noah"] = rated.severity_0_to_4.astype(int)
    drawn = pd.read_csv(SEVERITY / "sample-weights.csv", dtype={"recording": str})
    drawn = drawn[drawn.source == "sample"]
    judges = drawn[["case"]]
    for judge in sv.JUDGES:
        judges = judges.merge(sv.answers(judge)[["case", "severity"]].rename(columns={"severity": judge}),
                              on="case", how="left")
    rows = (rated[["case", "noah"]].merge(drawn.drop(columns=["noah"]), on="case", validate="one_to_one")
            .merge(judges, on="case", validate="one_to_one"))
    if len(rows) != len(rated) or rows[list(sv.JUDGES)].isna().any().any():
        raise SystemExit("STOP: a rated sentence is missing from the sample or lacks a judge's answer")

    # The second step: how many sampled sentences each data set and group held (confirm half),
    # how many Noah was given and how many he rated.
    confirm = drawn[drawn.half == "confirm"]
    cells = confirm.groupby(["corpus", "group"]).agg(sampled=("case", "size")).reset_index()
    pool = (confirm.drop_duplicates(["corpus", "engine", "group"]).groupby(["corpus", "group"]).pool.sum()
            .rename("pool").reset_index())
    given = confirm[confirm.noah].groupby(["corpus", "group"]).size().rename("given").reset_index()
    got = rows.groupby(["corpus", "group"]).size().rename("rated").reset_index()
    cells = cells.merge(pool).merge(given, how="left").merge(got, how="left").fillna({"given": 0, "rated": 0})
    cells[["given", "rated"]] = cells[["given", "rated"]].astype(int)
    if (cells.rated == 0).any():
        raise SystemExit("STOP: a data set and group has no rated sentence; collapse groups first")
    engine_cells = rows.groupby(["corpus", "engine", "group"]).size()
    cells["engines_with_a_rated_sentence_of_4"] = [
        int((engine_cells.reset_index().query("corpus == @c and group == @g")[0] > 0).sum())
        for c, g in zip(cells.corpus, cells.group)]
    rows = rows.merge(cells[["corpus", "group", "sampled", "rated", "pool"]].rename(columns={"pool": "group_pool"}),
                      on=["corpus", "group"])
    rows["w_product"] = rows.weight * rows.sampled / rows.rated
    rows["w_collapsed"] = rows.group_pool / rows.rated
    rows["w_none"] = 1.0
    cells["pool_share"] = cells.pool / cells.pool.sum()
    cells["product_weight_share"] = [rows.w_product[(rows.corpus == c) & (rows.group == g)].sum() / rows.w_product.sum()
                                     for c, g in zip(cells.corpus, cells.group)]
    cells.round(4).to_csv(OUT / "E-strata.csv", index=False)

    raters = {"Noah": rows.noah.to_numpy(), "Sonnet": rows.sonnet.astype(int).to_numpy(),
              "Qwen": rows.qwen.astype(int).to_numpy()}
    rec = pd.factorize(rows.corpus + "|" + rows.recording)[0]
    n_rec = rec.max() + 1
    rng = np.random.default_rng(SEED)
    times = np.vstack([np.ones(len(rows))] +
                      [np.bincount(rng.integers(0, n_rec, n_rec), minlength=n_rec)[rec] for _ in range(BOOT)])
    weightings = {"product of the two sampling steps": "w_product",
                  "collapsed over engines": "w_collapsed", "unweighted": "w_none"}

    def share(hit: np.ndarray, w: np.ndarray, keep: np.ndarray) -> np.ndarray:
        m = times * (w * keep)
        with np.errstate(invalid="ignore", divide="ignore"):
            return (m * hit).sum(1) / m.sum(1)

    out = []
    scopes = [("all four data sets", np.ones(len(rows), bool))] + \
             [(sv.CORPUS_NAME.get(c, c), (rows.corpus == c).to_numpy()) for c in sv.CORPORA]
    for scope, keep in scopes:
        for label, col in weightings.items():
            w = rows[col].to_numpy()
            base = {"scope": scope, "weighting": label, "sentences": int(keep.sum()),
                    "recordings": int(len(set(rec[keep])))}
            shares = {name: share(levels >= 3, w, keep) for name, levels in raters.items()}
            for name, levels in raters.items():
                low, high = span(shares[name][1:])
                kish = (w[keep].sum() ** 2) / (w[keep] ** 2).sum()
                out.append(base | {"figure": f"{name}: serious share", "serious_sentences": int(((levels >= 3) & keep).sum()),
                                   "value": shares[name][0], "low": low, "high": high,
                                   "effective_sentences": kish})
            for other in ("Sonnet", "Qwen"):
                diff = shares["Noah"] - shares[other]
                low, high = span(diff[1:])
                out.append(base | {"figure": f"Noah minus {other}: serious share", "value": diff[0], "low": low, "high": high})
            if scope == "all four data sets":
                for other in ("Sonnet", "Qwen"):
                    a, b = raters["Noah"], raters[other]
                    boot = np.array([kappa(a, b, 5, t * w, quadratic=True) for t in times[1:1001]])
                    low, high = span(boot)
                    out.append(base | {"figure": f"Noah against {other}: quadratic kappa, levels 0 to 4",
                                       "value": kappa(a, b, 5, w, quadratic=True), "low": low, "high": high})
    table = pd.DataFrame(out)
    table.round(4).to_csv(OUT / "E-weighted-serious.csv", index=False)

    tabs = []
    for other in ("Sonnet", "Qwen"):
        a, b = raters["Noah"] >= 3, raters[other] >= 3
        both, a_only, b_only, neither = int((a & b).sum()), int((a & ~b).sum()), int((~a & b).sum()), int((~a & ~b).sum())
        tabs.append({"pair": f"Noah against {other}", "both serious": both, "Noah only": a_only,
                     f"judge only": b_only, "neither": neither, "sentences": len(a),
                     "McNemar exact p (two-sided)": mcnemar_exact(a_only, b_only)})
    a, b = raters["Sonnet"] >= 3, raters["Qwen"] >= 3
    tabs.append({"pair": "Sonnet against Qwen (Sonnet in Noah's place)", "both serious": int((a & b).sum()),
                 "Noah only": int((a & ~b).sum()), "judge only": int((~a & b).sum()), "neither": int((~a & ~b).sum()),
                 "sentences": len(a), "McNemar exact p (two-sided)": mcnemar_exact(int((a & ~b).sum()), int((~a & b).sum()))})
    tabs = pd.DataFrame(tabs)
    tabs.to_csv(OUT / "E-crosstab-serious.csv", index=False)

    pd.set_option("display.width", 250)
    print(f"{len(rows)} rated sentences from {n_rec} recordings; weights: product sums to "
          f"{rows.w_product.sum():,.0f}, collapsed to {rows.w_collapsed.sum():,.0f}, "
          f"confirm-half pool {cells.pool.sum():,}")
    print(f"largest single product weight as a share of the total: {rows.w_product.max() / rows.w_product.sum():.1%}")
    print(cells.round(3).to_string(index=False))
    print(table.round(4).to_string(index=False))
    print(tabs.to_string(index=False))


# ------------------------------------------------------------------------------------ F

ORDER = {"right": 0, "harmless": 1, "wrong": 2}     # the rating page's three answers, mildest first


def site(path: Path, noah_uid: str | None, robots: list[str]) -> None:
    import read_ratings
    OUT.mkdir(parents=True, exist_ok=True)
    if noah_uid is None:   # exports from 11 Dec 2026 mark the admin's own rows in a "mine" column
        raw = pd.read_csv(path, dtype=str, keep_default_na=False)
        mine = set(raw.loc[raw.get("mine", pd.Series("", index=raw.index)).str.lower() == "true", "uid"])
        if len(mine) != 1:
            raise SystemExit('the file has no "mine" column (or it marks no rows, or more than one account): '
                             "download it again from the admin page, or give --noah-uid")
        noah_uid = mine.pop()
    t = read_ratings.load(path)
    t = t[~t.uid.isin(robots)]
    # Pseudonyms: Noah by the id given; the others lettered by how many answers they have.
    others = t[t.uid != noah_uid].uid.value_counts()
    name = {noah_uid: "Noah"} | {u: f"rater {chr(65 + i)}" for i, u in enumerate(others.index)}
    if noah_uid not in set(t.uid):
        print("note: no answer in the file carries the id given for Noah")
    t = t.assign(rater=t.uid.map(name)).drop(columns=["uid"])

    counts = t.groupby(["rater", "corpus"]).size().rename("clips").reset_index()
    total = t.groupby("rater").size()
    counts = pd.concat([counts, total.rename("clips").reset_index().assign(corpus="all")], ignore_index=True)
    small = set(total[total < FEW].index)
    counts = counts[~(counts.rater.isin(small) & (counts.corpus != "all"))]
    counts["clips"] = [f"under {FEW}" if r in small else str(n) for r, n in zip(counts.rater, counts.clips)]
    counts.sort_values(["rater", "corpus"]).to_csv(OUT / "F-rater-counts.csv", index=False)

    v = read_ratings.long(t.rename(columns={"rater": "uid"})).rename(columns={"uid": "rater"})
    v = v[v.answer.isin(ORDER)]
    v["level"] = v.answer.map(ORDER)
    rng = np.random.default_rng(SEED)
    agree, tabs = [], []
    names = sorted(v.rater.unique())
    for i, first in enumerate(names):
        for second in names[i + 1:]:
            pair = v[v.rater == first].merge(v[v.rater == second], on=["spot", "version", "corpus"], suffixes=("_1", "_2"))
            clips = pair.spot.nunique()
            row = {"first": first, "second": second}
            if clips < FEW:
                agree.append(row | {"shared_clips": f"under {FEW}"})
                continue
            a, b = pair.level_1.to_numpy(), pair.level_2.to_numpy()
            code = pd.factorize(pair.spot)[0]
            stats = {"same answer": lambda x, y: float(np.mean(x == y)),
                     "kappa": lambda x, y: kappa(x, y, 3),
                     "quadratic kappa": lambda x, y: kappa(x, y, 3, quadratic=True)}
            boots = {k: [] for k in stats}
            for _ in range(2000):
                idx = np.flatnonzero(np.repeat(True, len(code)))
                pick = np.concatenate([idx[code == c] for c in rng.integers(0, clips, clips)])
                for k, f in stats.items():
                    boots[k].append(f(a[pick], b[pick]))
            row |= {"shared_clips": clips, "shared_versions": len(pair)}
            for k, f in stats.items():
                low, high = span(np.array(boots[k]))
                row |= {k: round(f(a, b), 3), f"{k}, low": round(low, 3), f"{k}, high": round(high, 3)}
            agree.append(row)
            tab = pd.crosstab(pair.answer_1, pair.answer_2).reindex(index=list(ORDER), columns=list(ORDER), fill_value=0)
            for r in ORDER:
                tabs.append({"first": first, "second": second, "first answered": r} | {f"second: {c}": int(tab.loc[r, c]) for c in ORDER})
    pd.DataFrame(agree).to_csv(OUT / "F-agreement.csv", index=False)
    pd.DataFrame(tabs).to_csv(OUT / "F-crosstab.csv", index=False)
    print(counts.to_string(index=False))
    print(pd.DataFrame(agree).to_string(index=False))
    print(pd.DataFrame(tabs).to_string(index=False))
    print("The queue was not random (cards were chosen for being interesting and ordered by score): "
          "none of this estimates a rate for all errors.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="what", required=True)
    sub.add_parser("noah")
    s = sub.add_parser("site")
    s.add_argument("csv", type=Path)
    s.add_argument("--noah-uid", default=None,
                   help="Noah's id on the site; not needed when the file has the \"mine\" column (exports from 11 Dec 2026)")
    s.add_argument("--robot-uid", action="append", default=[])
    args = parser.parse_args()
    if args.what == "noah":
        noah()
    else:
        site(args.csv, args.noah_uid, args.robot_uid)
    return 0


if __name__ == "__main__":
    sys.exit(main())
