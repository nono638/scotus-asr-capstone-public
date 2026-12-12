"""The card score the website uses: an average of four fitted models (20 Nov 2026).

The held-out random spots (findings/screening/card-model-log.md, "The blind batch, scored")
showed that the site's weight-first order runs against Noah's ear on unselected card
candidates, while every fitted model beat it; which fitted model was best changed from
batch to batch. So the card order becomes a rank-averaged ensemble of the four that beat
the order (the same configurations as tools/card_model_v3.py):

- v2 gradient boosting (v2's inputs), v3 logistic, v3 random forest, v3 gradient boosting.

Each model scores every candidate spot; each model's scores become percentile ranks within
the spot's data set (each data set's page ranks only its own cards); the ensemble score is
the mean of the four percentile ranks.

Training data: every spot Noah rated 1-5 (screen_spots.labels()), the held-out random
batches included; target "rated 4-5". For the 30 spots he re-rated blind
(screen_spots.rerates()) a 1-5 re-rate replaces the first answer. Answers given on 16 Nov
2026 or earlier count half (his taste moved after them; the re-rates showed it); a re-rate
counts in full. Five seeds averaged for the forest and the boosting.

    python tools/card_scores.py --score        # fit on everything, write card-scores.csv
    python tools/card_scores.py --report       # cross-validation + held-out check, write card-model-ensemble.md
                                               # (also rewrites card-scores.csv, which its top-10 lists use)
    python tools/card_scores.py                # both
    python tools/card_scores.py --report --repeats 5   # quicker

card-scores.csv has one row per card candidate spot (the pool the random draws came from,
rated or not, plus any spot behind a card on the site now): spot, corpus, cases, the four
models' percentile ranks, ensemble, ensemble_rank (1 = best within its data set). The site
maps a card's case to its spot through `cases`.

Reads only; changes no ratings, no site file and asks no paid model anything.
"""
from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
import build_site  # noqa: E402  (read only)
import card_model as v2  # noqa: E402
import card_model_v3 as v3  # noqa: E402
import screen_spots  # noqa: E402  (read only: labels(), rerates())

OUT = CAPSTONE / "findings" / "screening"
SCORES = OUT / "card-scores.csv"
REPORT = OUT / "card-model-ensemble.md"
#: How many rated spots the last --report fitted on, for the site (21 Nov 2026).
COUNTS = OUT / "card-model-ensemble.json"

#: The four members, by their names in card_model_v3.models(), and their column in card-scores.csv.
MEMBERS = {"v2 gradient boosting": "v2_boosting", "v3 logistic": "v3_logistic",
           "v3 random forest": "v3_forest", "v3 gradient boosting": "v3_boosting"}
ENSEMBLE = "ensemble (mean of the four percentile ranks)"
#: Answers given on or before this day count EARLY_WEIGHT (the at column is UTC).
EARLY_LAST_DAY = "2026-11-16"
EARLY_WEIGHT = 0.5
SEEDS = 5
RANDOM_PICKS = ("card-explore",) + v3.TEST_PICKS
CORPUS_NAMES = {"scotus": "Supreme Court", "edacc": "EdAcc", "coraal": "CORAAL"}


# ---------------------------------------------------------------------------
# Training data, the candidate pool, and the ensemble
# ---------------------------------------------------------------------------

def training(f: pd.DataFrame) -> pd.DataFrame:
    """Every spot rated 1-5, with re-rates in place of first answers and the sample weights."""
    lab = screen_spots.labels().set_index("spot")
    re = screen_spots.rerates().set_index("spot")
    re = re[pd.to_numeric(re.interest, errors="coerce").between(1, 5)]
    R = f[f.interest.between(1, 5)].copy()
    R["first_interest"] = R.interest
    R["at"] = lab["at"].reindex(R.index).fillna("")
    R["rerated"] = R.index.isin(re.index).astype(int)
    R.loc[R.rerated == 1, "interest"] = pd.to_numeric(re.interest.reindex(R.index[R.rerated == 1]))
    early = R["at"].str[:10] <= EARLY_LAST_DAY
    R["w"] = np.where(early & (R.rerated == 0), EARLY_WEIGHT, 1.0)
    R["target"] = (R.interest >= 4).astype(int)
    return R


def pool(f: pd.DataFrame) -> pd.Index:
    """The card candidates: judged cases asked the weight question (stakes-v1), in a spot the
    site shows, as screen_spots draws its random batches; plus the spots behind the cards on
    the site now (findings/site/card-ids.csv, matched as screen_spots.card_rows does)."""
    every = pd.read_csv(screen_spots.SPOTS / "spots.csv", keep_default_na=False)
    j = build_site.judged()
    cand = j[j.case.isin(pd.read_csv(screen_spots.STAKES, dtype=str).case) & j.corpus.isin(v2.CORPORA)]
    holder = {c: i for i, cs in zip(every.id, every.cases) for c in str(cs).split()}
    show = set(json.loads((screen_spots.SPOTS / "details.json").read_text(encoding="utf-8")))
    cand = cand.assign(spot=cand.case.map(holder)).dropna(subset=["spot"])
    cand = cand[cand.spot.isin(show)]
    return pd.Index(sorted(set(cand.spot) | set(f.index[f.candidate == 1]) | on_site(f, cand)))


def on_site(f: pd.DataFrame, cand: pd.DataFrame | None = None) -> set:
    """Spots behind the cards on the site now, matched by data set, recording, engine and time."""
    if cand is None:
        every = pd.read_csv(screen_spots.SPOTS / "spots.csv", keep_default_na=False)
        cand = build_site.judged()
        holder = {c: i for i, cs in zip(every.id, every.cases) for c in str(cs).split()}
        cand = cand.assign(spot=cand.case.map(holder)).dropna(subset=["spot"])
    ids = pd.read_csv(screen_spots.CARD_IDS, dtype=str, keep_default_na=False)
    ids = ids[ids.last_shown == ids.last_shown.max()]
    shown = set()
    for r in ids.itertuples():
        m = cand[(cand.corpus == r.corpus) & (cand.recording == r.recording) & (cand.engine == r.engine)
                 & ((cand.start - float(r.start)).abs() <= 1.0)]
        shown |= set(m.spot)
    return shown & set(f.index)


def fit(model, X: pd.DataFrame, y: np.ndarray, w: np.ndarray):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model.fit(X, y, **{f"{model.steps[-1][0]}__sample_weight": w})
    return model


def predict(model, X: pd.DataFrame) -> np.ndarray:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return model.predict_proba(X)[:, 1]


def member_scores(R: pd.DataFrame, P: pd.DataFrame, seeds: list[int]) -> dict:
    """Each member's chance of a 4-5 for the spots in P, fitted on R (weights R.w), averaged
    over the seeds given (the logistic regression has no seed and is fitted once)."""
    out = {}
    for name in MEMBERS:
        runs = []
        for s in seeds if name != "v3 logistic" else seeds[:1]:
            cols, m = v3.models(s)[name]
            fit(m, R[cols].astype(float), R.target.values, R.w.values)
            runs.append(predict(m, P[cols].astype(float)))
        out[name] = np.mean(runs, axis=0)
    return out


def pct_within(s: np.ndarray, corpus: np.ndarray) -> np.ndarray:
    """Percentile rank (0-1, ties averaged) of each score among the others of its data set."""
    return pd.Series(s).groupby(corpus).rank(pct=True).values


def ensemble(scores: dict, corpus: np.ndarray) -> tuple[dict, np.ndarray]:
    ranks = {name: pct_within(s, corpus) for name, s in scores.items()}
    return ranks, np.mean([ranks[n] for n in MEMBERS], axis=0)


# ---------------------------------------------------------------------------
# --score: the file the site reads
# ---------------------------------------------------------------------------

def score(f: pd.DataFrame, R: pd.DataFrame) -> pd.DataFrame:
    P = f.loc[pool(f)]
    scores = member_scores(R, P, list(range(SEEDS)))
    ranks, ens = ensemble(scores, P.corpus.values)
    out = pd.DataFrame({"spot": P.index, "corpus": P.corpus.values,
                        "cases": pd.read_csv(v2.SPOTS, dtype=str, keep_default_na=False)
                        .set_index("id").cases.reindex(P.index).values,
                        **{MEMBERS[n]: np.round(ranks[n], 4) for n in MEMBERS},
                        "ensemble": np.round(ens, 4)})
    out = out.sort_values(["corpus", "ensemble", "spot"], ascending=[True, False, True])
    out["ensemble_rank"] = out.groupby("corpus").cumcount() + 1
    out.to_csv(SCORES, index=False)
    print(f"wrote {SCORES}: {len(out)} spots ({out.corpus.value_counts().to_dict()}); fitted on {len(R)} rated spots")
    return out


# ---------------------------------------------------------------------------
# --report: cross-validation and the held-out check
# ---------------------------------------------------------------------------

def cross_validate(R: pd.DataFrame, repeats: int) -> dict:
    """5 folds grouped by recording, `repeats` times (seed = repeat, as card_model_v3). Each
    member's held-out chances, the same as percentile ranks within the fold's held-out part
    and data set, and the ensemble of those ranks."""
    y, groups, corpus = R.target.values, R.recording.values, R.corpus.values
    runs = {k: [] for k in list(MEMBERS) + [n + ", ranked in fold" for n in MEMBERS] + [ENSEMBLE]}
    for rep in range(repeats):
        cur = {k: np.full(len(R), np.nan) for k in runs}
        cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=1000 + rep)
        for tr, te in cv.split(R, y, groups):
            s = member_scores(R.iloc[tr], R.iloc[te], [rep])
            ranks, ens = ensemble(s, corpus[te])
            for n in MEMBERS:
                cur[n][te] = s[n]
                cur[n + ", ranked in fold"][te] = ranks[n]
            cur[ENSEMBLE][te] = ens
        for k in runs:
            runs[k].append(cur[k])
        print(f"  repeat {rep + 1} of {repeats}", flush=True)
    return runs


#: Columns of the cross-validation table: (name, which spots, weight by 1/p_pick?)
CV_COLUMNS = [("all rated", "all", False), ("card spots", "card", False),
              ("random draws", "random", True)]


def cv_masks(R: pd.DataFrame) -> dict:
    return {"all": np.ones(len(R), bool), "card": R.pick.isin(v3.CARD_PICKS).values,
            "random": R.pick.isin(RANDOM_PICKS).values}


def cv_auc(R: pd.DataFrame, s: np.ndarray, sub: str, weighted: bool) -> float:
    m = cv_masks(R)[sub]
    w = 1 / R.p_pick.values[m] if weighted else None
    return v2.auc_within(R.target.values[m], s[m], R.corpus.values[m], w)


def cv_table(R: pd.DataFrame, runs: dict) -> pd.DataFrame:
    rows = [{"ranking": v3.ORDER, **{c: cv_auc(R, R.order_score.values, sub, wt) for c, sub, wt in CV_COLUMNS},
             **{c + " sd": np.nan for c, _, _ in CV_COLUMNS}}]
    for name, rs in runs.items():
        row = {"ranking": name}
        for c, sub, wt in CV_COLUMNS:
            vals = [cv_auc(R, r, sub, wt) for r in rs]
            row[c], row[c + " sd"] = np.nanmean(vals), np.nanstd(vals)
        rows.append(row)
    return pd.DataFrame(rows).set_index("ranking")


def beats(R: pd.DataFrame, runs: dict) -> dict:
    """Per member: in how many repeats the ensemble's AUC (all rated, within data set) is
    above the member's, and the mean difference."""
    ens = [cv_auc(R, r, "all", False) for r in runs[ENSEMBLE]]
    out = {}
    for n in MEMBERS:
        mem = [cv_auc(R, r, "all", False) for r in runs[n]]
        d = np.array(ens) - np.array(mem)
        out[n] = (int((d > 0).sum()), len(d), float(d.mean()), float(d.min()), float(d.max()))
    return out


def heldout(R: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The ensemble and its members on the random held-out spots (card-test + blind-random),
    fitted on every other rated spot with the same weights. AUC within data set, weighted
    1/p_pick, 95% interval from resampling recordings (as card_model_v3 --test)."""
    T = R[R.pick.isin(v3.TEST_PICKS)]
    Tr = R[~R.pick.isin(v3.TEST_PICKS)]
    s = member_scores(Tr, T, list(range(SEEDS)))
    ranks, ens = ensemble(s, T.corpus.values)
    scores = {v3.ORDER: T.order_score.values, **s, ENSEMBLE: ens}
    y, corpus, w = T.target.values, T.corpus.values, 1 / T.p_pick.values
    recs = T.recording.values
    uniq = np.unique(recs)
    rng = np.random.default_rng(3)
    boots = [np.concatenate([np.flatnonzero(recs == r) for r in rng.choice(uniq, len(uniq))]) for _ in range(1000)]
    rows = []
    for name, sc in scores.items():
        b = [v2.auc_within(y[i], sc[i], corpus[i], w[i]) for i in boots]
        per = {f"batch {p}": v2.auc_within(y[T.pick.values == p], sc[T.pick.values == p],
                                           corpus[T.pick.values == p], w[T.pick.values == p]) for p in v3.TEST_PICKS}
        rows.append({"ranking": name, "auc": v2.auc_within(y, sc, corpus, w), "lo": np.nanpercentile(b, 2.5),
                     "hi": np.nanpercentile(b, 97.5), **per})
    return pd.DataFrame(rows).set_index("ranking"), T


def fmt_row(name: str, r: pd.Series) -> str:
    cells = []
    for c, _, _ in CV_COLUMNS:
        cells.append(f"{r[c]:.3f}" + ("" if pd.isna(r[c + " sd"]) else f" ± {r[c + ' sd']:.3f}"))
    return f"| {name} | " + " | ".join(cells) + " |"


def top_rows(f: pd.DataFrame, S: pd.DataFrame, R: pd.DataFrame, shown: set, corpus: str, n: int = 10) -> list[str]:
    T = S[S.corpus == corpus].sort_values("ensemble_rank").head(n)
    mine = S.spot[S.corpus == corpus].values
    order_rank = pd.Series(f.order_score.reindex(mine).values, index=mine).rank(ascending=False, method="min")
    out = ["| # | spot | on site now | record | engine wrote | engines that erred | kind | weight | site's order "
           "rank | ensemble | Noah's rating |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in T.itertuples():
        x = f.loc[r.spot]
        w = "?" if pd.isna(x.weight) else f"{x.weight:.0f}"
        if r.spot in R.index:
            q = R.loc[r.spot]
            rating = f"{q.first_interest:.0f}" + (f" (blind re-rate {q.interest:.0f})" if q.rerated else "")
        else:
            rating = x.label if x.label else "-"
        out.append(f"| {r.ensemble_rank} | {r.spot} | {'yes' if r.spot in shown else ''} | "
                   f"{v2.short(x.shown_record, 45) or '(nothing)'} | {v2.short(x.shown_wrote, 45) or '(nothing)'} | "
                   f"{x.engines_list} | "
                   f"{x.shown_kind} | {w} | {order_rank[r.spot]:.0f} | {r.ensemble:.3f} | {rating} |")
    return out


def report(f: pd.DataFrame, R: pd.DataFrame, S: pd.DataFrame, repeats: int) -> None:
    print(f"cross-validating on {len(R)} rated spots ({R.target.sum()} rated 4-5), {repeats} repeats", flush=True)
    runs = cross_validate(R, repeats)
    t = cv_table(R, runs)
    print(t.round(3).to_string())
    bt = beats(R, runs)
    h, T = heldout(R)
    print(h.round(3).to_string())
    shown = on_site(f)
    ids = pd.read_csv(screen_spots.CARD_IDS, dtype=str, keep_default_na=False)
    n_cards = int((ids.last_shown == ids.last_shown.max()).sum())
    assert shown <= set(S.spot), "a spot behind a card is missing from the pool"
    n_early = int(((R.w == EARLY_WEIGHT)).sum())
    n_re = int(R.rerated.sum())
    moved = int(((R.rerated == 1) & ((R.first_interest >= 4) != (R.interest >= 4))).sum())
    m = cv_masks(R)
    tb = {p: (int((R.pick == p).sum()), int(R[R.pick == p].target.sum())) for p in v3.TEST_PICKS}

    L = [
        "# The card score: an ensemble of four fitted models (20 Nov 2026)",
        "",
        "Script: `tools/card_scores.py` (builds on `tools/card_model_v3.py` and `tools/card_model.py`). "
        "The scores the site reads: `findings/screening/card-scores.csv`. The thread: `card-model-log.md`. "
        "Nothing here changes the site or a rating, and no paid model was asked anything.",
        "",
        "## What it is",
        "",
        "Four fitted models, each configured as in `card_model_v3.py`: v2 gradient boosting (v2's inputs), v3 "
        "logistic regression, v3 random forest and v3 gradient boosting (v3's inputs). Each scores every spot; "
        "each model's scores become percentile ranks within the spot's data set; the **ensemble score is the "
        "mean of the four percentile ranks**. Averaging ranks rather than chances keeps one model's scale "
        "(the forest's chances bunch together, the logistic's spread out) from outweighing the others.",
        "",
        "**Training data.** Every spot Noah rated 1-5 (`screen_spots.labels()`), now including the random "
        f"held-out batches: **{len(R)} spots, {int(R.target.sum())} rated 4-5** (target: rated 4-5). "
        f"For the {n_re} spots he re-rated blind, the re-rate replaces the first answer ({moved} of them "
        f"crossed the 4-5 line). **Sample weights:** answers given on 16 Nov 2026 (UTC) count 0.5, since the "
        f"re-rates showed his taste moved most after those first answers ({n_early} spots); every other answer, "
        "and every re-rate, counts 1. The weights go into every model's fit; the AUCs below count every spot "
        "the same. Forest and boosting average five seeds in the final fit.",
        "",
        "## Cross-validation",
        "",
        f"5 folds grouped by recording, {repeats} repeats (one seed per repeat, as in v3), on the {len(R)} spots "
        "with the weights above. AUC within data set: the chance a 4-5 spot outranks a 1-3 spot of the same data "
        "set. The ensemble's percentile ranks are computed inside each fold's held-out part. The members are "
        "shown on their chances (as in earlier reports) and on in-fold percentile ranks (what the ensemble "
        "averages); the two differ only because ranks from different folds are pooled. Mean ± spread over "
        f"repeats. *Card spots* are card-shown, card-top and card-explore ({int(m['card'].sum())}); *random "
        f"draws* are card-explore, card-test and blind-random ({int(m['random'].sum())}), weighted by 1/p_pick. "
        "The site's order needs no fitting, so it has no spread.",
        "",
        "| ranking | all rated | card spots | random draws |",
        "|---|---|---|---|",
    ]
    for name, r in t.iterrows():
        L.append(fmt_row(name, r))
    L += ["", "The ensemble against each member, all rated spots, per repeat:", "",
          "| member | repeats where the ensemble is higher | mean difference | range |", "|---|---|---|---|"]
    for n, (k, tot, d, lo, hi) in bt.items():
        L.append(f"| {n} | {k} of {tot} | {d:+.3f} | {lo:+.3f} to {hi:+.3f} |")

    L += [
        "",
        "## The random held-out spots",
        "",
        f"The {len(T)} rated spots of the two random batches (card-test {tb['card-test'][0]} rated, "
        f"{tb['card-test'][1]} at 4-5; blind-random {tb['blind-random'][0]}, {tb['blind-random'][1]} at 4-5), "
        f"scored by models fitted on the other {len(R) - len(T)} rated spots with the same re-rates and weights "
        "(five seeds averaged). Percentile ranks within data set among these spots. AUC within data set, "
        "weighted 1/p_pick; 95% interval from resampling recordings.",
        "",
        "**This is not a clean test.** These spots have been looked at already: their scores for each member "
        "are in `card-model-v3-test.md` and the log, and the ensemble was chosen *because* every member beat "
        "the order on them and no member won on both batches. The number below says the ensemble does not "
        "lose what its members had there; it is not fresh evidence that it ranks new spots well.",
        "",
        "| ranking | AUC, all " + str(len(T)) + " | 95% interval | card-test | blind-random |",
        "|---|---|---|---|---|",
    ]
    for name, r in h.iterrows():
        L.append(f"| {name} | {r.auc:.3f} | {r.lo:.3f} to {r.hi:.3f} | {r['batch card-test']:.3f} | "
                 f"{r['batch blind-random']:.3f} |")
    L += [
        "",
        "The member numbers differ a little from `card-model-v3-test.md`: the fits here use the re-rates and "
        "the half weight on 16 Nov answers.",
        "",
        "## What the ensemble puts first",
        "",
        f"The candidate pool: {len(S)} spots (card candidates as `screen_spots` draws them, including "
        f"the {len(shown)} spots matched to the {n_cards} cards on the site now), "
        + ", ".join(f"{CORPUS_NAMES[c]} {k}" for c, k in S.corpus.value_counts().items()) + ". "
        f"Fitted on all {len(R)} rated spots. Top 10 per data set by ensemble rank, rated spots included. "
        "*Record / engine wrote* and *kind* are the case a card would show (from the four main engines when "
        "the spot has one); *weight* is Sonnet's (0-3, ? when not asked); *site's order rank* is the spot's "
        "rank in the pool by 100 x weight + severity (ties share a rank); *Noah's rating* is his answer, with "
        "a blind re-rate if there is one, or his label (bug, inaudible) if not rated 1-5.",
        "",
    ]
    for c in v2.CORPORA:
        L += [f"### {CORPUS_NAMES[c]}", ""] + top_rows(f, S, R, shown, c) + [""]
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {REPORT}")
    # The counts the site quotes (site_stats.card_model_rated), as data rather than prose to parse.
    COUNTS.write_text(json.dumps({"rated": len(R), "rated_4_5": int(R.target.sum()),
                                  "fitted": pd.Timestamp.now().strftime("%Y-%m-%d")}, indent=1) + "\n",
                      encoding="utf-8")
    print(f"wrote {COUNTS}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--score", action="store_true", help="fit on every rated spot and write card-scores.csv")
    ap.add_argument("--report", action="store_true", help="cross-validate and write card-model-ensemble.md")
    ap.add_argument("--repeats", type=int, default=20, help="repeats of the 5-fold CV (default 20)")
    a = ap.parse_args()
    if not a.score and not a.report:
        a.score = a.report = True
    f, _ = v3.build(False)
    R = training(f)
    S = score(f, R) if a.score or a.report else None
    if a.report:
        report(f, R, S, a.repeats)
    return 0


if __name__ == "__main__":
    sys.exit(main())
