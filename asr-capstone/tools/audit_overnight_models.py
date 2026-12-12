"""Overnight audit, 10-11 Dec 2026, items 9 and 10: the fitted models.

The questions
-------------
Item 9.  Where the project sets a random forest beside a logistic regression, was the
         comparison fair (same rows, inputs, folds grouped by recording, metric, settings not
         picked on the test folds, weights)? And does the order survive one grouped
         cross-validation written here, repeated with several seeds?
         Three places: the severity model (tools/severity.py: no forest was ever tried, so
         this is a new comparison), hypothesis 14's combining model (tools/combine_model.py)
         and the card-picking models (tools/card_model_v3.py).
Item 10. The second, larger judged sample (tools/severity.py sample-more / larger): is the
         draw what the code says, and what happens to the severity model (a multinomial
         logistic regression on 24 factors, Sonnet's level as the target) when it is
         refitted with the new answers, or tested on them?

How to run (the project's own Python; the processor is enough)
---------------------------------------------------------------
    python tools/audit_overnight_models.py data     # needs D:/scotus-corpus: the judged sentences' factors
    python tools/audit_overnight_models.py draw     # item 10a: checks on the second draw
    python tools/audit_overnight_models.py item9    # forest against logistic, severity sample
    python tools/audit_overnight_models.py item10   # the severity model three ways (needs D:/ for the per-hour part)
    python tools/audit_overnight_models.py pairs    # after item10: judged serious errors per hour, each pair of engines
    python tools/audit_overnight_models.py h14      # needs D:/: hypothesis 14's candidates, forest against logistic
    python tools/audit_overnight_models.py card     # the card models, forest against logistic

What it writes (only under findings/overnight-audit/, names starting 09- or 10-)
-------------------------------------------------------------------------------
    10-judged-factors.csv          one row per judged error sentence of both draws: keys, weights, the
                                   24 factors and Sonnet's level (no text)
    10-draw-checks.csv             the checks on the second draw, one line each
    10-draw-cells.csv              per data set x engine: pool, drawn first, drawn now, stale, judged
    09-severity-cv-folds.csv       every fold of every seed: forest and logistic, each metric
    09-severity-cv-summary.csv     the same, averaged, with the spread and the paired difference
    09-h14-saved-folds.csv, 09-h14-own-cv.csv, 09-h14-summary.csv     hypothesis 14's candidates
    09-card-cv.csv, 09-card-summary.csv                                the card models
    10-retrain-metrics.csv         the severity model three ways: discrimination and calibration
    10-calibration-bins.csv        the model's serious chance against Sonnet's answers, in bins
    10-coefficients.csv            the model's weights, first draw against both draws
    10-importance.csv              the drop in area under the curve when each factor is shuffled, old and new
    10-per-hour.csv                serious errors per hour by engine and data set: frozen model, refitted
                                   model, and the judged sample of both draws
    10-per-hour-pairs.csv          the judged per-hour figures, each pair of engines within a data set

It reads the judges' answers as data. It never reads findings/context-judge/answers.csv, prints no
row of Noah's ratings (the card models use them in totals only), changes no existing file and
calls nothing over the network.
"""
from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
CAPSTONE = TOOLS.parent
OUT = CAPSTONE / "findings" / "overnight-audit"
SEV = CAPSTONE / "findings" / "severity"
JUDGE = CAPSTONE / "findings" / "judge"
KEYS = ["corpus", "part", "recording", "engine", "sentence", "half"]
SEEDS = [11, 22, 33, 44, 55]
FOLDS = 5
LEVELS = [0, 1, 2, 3, 4]


def save(table: pd.DataFrame, name: str, digits: int = 5) -> None:
    assert name.startswith(("09-", "10-"))
    OUT.mkdir(parents=True, exist_ok=True)
    table.round(digits).to_csv(OUT / name, index=False)
    print(f"  wrote findings/overnight-audit/{name} ({len(table):,} rows)", flush=True)


# ---------------------------------------------------------------- the judged sentences

def build_data() -> None:
    """Both draws' judged sentences with their factors, from the 5 Dec sentence tables on D:/."""
    import severity as sv
    drawn = pd.read_csv(SEV / "sample-weights-v2.csv", dtype={"recording": str})
    first = pd.read_csv(SEV / "sample-weights.csv", dtype={"recording": str}).set_index("case")
    parts = []
    for corpus in sv.CORPORA:
        t = sv.read_sentences(corpus)
        mine = drawn[drawn.corpus == corpus].merge(t, on=KEYS, how="left", validate="one_to_one")
        if mine.status.isna().any():
            raise SystemExit(f"{corpus}: some drawn sentences are not in the table")
        X = sv.factors(mine)
        keep = mine[["case", *KEYS, "source", "group", "pool", "drawn", "weight", "noah", "draw"]].copy()
        keep["sampling_group_now"] = sv.group_of(mine).to_numpy()
        keep["status"] = mine.status.to_numpy()
        parts.append(pd.concat([keep, X], axis=1))
    rows = pd.concat(parts, ignore_index=True)
    rows["weight_first"] = rows.case.map(first.weight)
    got = pd.concat([sv.answers("sonnet").assign(answer_file="sentences-v1"),
                     sv.answers("sonnet", "sentences-v2").assign(answer_file="sentences-v2")])
    assert got.case.is_unique
    rows = rows.merge(got.rename(columns={"severity": "sonnet_severity", "meaning": "sonnet_meaning"})
                      [["case", "sonnet_severity", "sonnet_meaning", "answer_file"]], on="case", how="left")
    save(rows.sort_values("case"), "10-judged-factors.csv", 6)
    print(rows.groupby(["draw", "source"]).agg(rows=("case", "size"), judged=("sonnet_severity", "count")).to_string())


def judged() -> pd.DataFrame:
    rows = pd.read_csv(OUT / "10-judged-factors.csv", dtype={"recording": str})
    rows = rows[(rows.source == "sample") & rows.sonnet_severity.notna()].reset_index(drop=True)
    rows["sonnet_severity"] = rows.sonnet_severity.astype(int)
    rows["serious"] = (rows.sonnet_severity >= 3).astype(int)
    rows["rec"] = rows.corpus + "|" + rows.recording
    return rows


def factor_names() -> list[str]:
    return json.loads((SEV / "chosen.json").read_text(encoding="utf-8"))["factors"]


# ---------------------------------------------------------------- item 10a: the second draw

def draw_checks() -> None:
    w2 = pd.read_csv(SEV / "sample-weights-v2.csv", dtype={"recording": str})
    w1 = pd.read_csv(SEV / "sample-weights.csv", dtype={"recording": str})
    counts = pd.read_csv(SEV / "sample-counts-v2.csv")
    counts1 = pd.read_csv(SEV / "sample-counts.csv")
    cases2 = pd.read_csv(JUDGE / "sentences-v2.csv", dtype=str, keep_default_na=False)
    cases1 = pd.read_csv(JUDGE / "sentences-v1.csv", dtype=str, keep_default_na=False)
    ans2 = pd.read_csv(JUDGE / "answers-claude-sonnet-5-5-sentences-v2.csv", dtype=str, keep_default_na=False)
    cell = ["corpus", "engine", "half", "group"]
    out = []

    def add(check: str, value, expected, ok=None) -> None:
        out.append({"check": check, "value": value, "expected": expected,
                    "ok": bool(value == expected) if ok is None else bool(ok)})

    s1, s2, stale = w2[(w2.draw == 1) & (w2.source == "sample")], w2[(w2.draw == 2) & (w2.source == "sample")], w2[w2.source == "stale"]
    add("first-draw sample rows in the v2 weights", len(s1), 3008)
    add("first-draw controls in the v2 weights", int(((w2.draw == 1) & (w2.source == "control")).sum()), 100)
    add("second-draw rows drawn (sample + stale)", len(s2) + len(stale), 12992)
    add("stale rows", len(stale), 107)
    add("stale rows that are Nemotron's", int((stale.engine == "Nemotron").sum()), 94)
    add("second-draw cases in sentences-v2.csv", len(cases2), 12885)
    add("sentences-v2.csv cases = v2 weights' draw-2 sample cases", set(cases2.case) == set(s2.case), True)
    add("no stale case is in sentences-v2.csv", len(set(stale.case) & set(cases2.case)), 0)
    add("case ids shared by sentences-v1.csv and sentences-v2.csv", len(set(cases1.case) & set(cases2.case)), 0)
    key = ["corpus", "recording", "engine", "sentence"]
    both = w2[w2.source.isin(["sample", "stale"])]
    add("a sentence (data set, recording, engine, sentence) in the list twice", int(both.duplicated(key).sum()), 0)
    add("a second-draw sentence that was also a first-draw sentence",
        len(s2.merge(s1[key], on=key)) + len(stale.merge(s1[key], on=key)), 0)
    add("a second-draw sentence that was a first-draw control",
        len(pd.concat([s2, stale]).merge(w1[w1.source == "control"][key], on=key)), 0)
    add("first-draw rows unchanged in the v2 weights (case, cell, pool)",
        bool(s1.set_index("case")[cell + ["pool"]].sort_index().equals(
            w1[w1.source == "sample"].set_index("case")[cell + ["pool"]].sort_index())), True)

    # Counts and weights per cell (data set x engine x half x group), from the rows themselves.
    per = both.groupby(cell).agg(pool=("pool", "first"), pools_in_cell=("pool", "nunique"),
                                 drawn_first=("draw", lambda d: int((d == 1).sum())),
                                 in_list_draw_2=("draw", lambda d: int((d == 2).sum())),
                                 stale=("source", lambda s: int((s == "stale").sum())),
                                 judged_rows=("source", lambda s: int((s == "sample").sum())),
                                 weight=("weight", "first"), weights_in_cell=("weight", "nunique")).reset_index()
    m = per.merge(counts, on=cell, suffixes=("", "_file"), how="outer")
    add("cells (data set x engine x half x group) with a row", len(per), 128)
    add("cells where the rows' counts differ from sample-counts-v2.csv",
        int(((m.drawn_first != m.drawn_first_file) | (m.in_list_draw_2 != m.drawn_now) | (m.stale != m.stale_file)
             | (m.judged_rows != m.drawn) | (m.pool != m.pool_file)).sum()), 0)
    add("cells with more than one pool or weight", int(((per.pools_in_cell > 1) | (per.weights_in_cell > 1)).sum()), 0)
    add("cells where weight is not pool / judged rows", int((~np.isclose(per.weight, per.pool / per.judged_rows)).sum()), 0)
    m1 = counts.merge(counts1, on=cell, suffixes=("", "_v1"))
    add("cells where the pool or the first draw differs from sample-counts.csv",
        int(((m1.pool != m1.pool_v1) | (m1.drawn_first != m1.drawn)).sum() if "drawn_v1" not in m1 else
            ((m1.pool != m1.pool_v1) | (m1.drawn_first != m1.drawn_v1)).sum()), 0)
    total_pool = int(counts.pool.sum())
    add("sum of the pools (all error sentences, four engines)", total_pool, 987291)
    sample_rows = w2[w2.source == "sample"]
    add("sum of the weights over the judged rows = sum of the pools", round(float(sample_rows.weight.sum())), total_pool)
    by_cell = sample_rows.groupby(cell).weight.sum().reset_index().merge(counts[cell + ["pool"]], on=cell)
    add("cells where the weights do not add up to the pool", int((~np.isclose(by_cell.weight, by_cell.pool)).sum()), 0)
    add("sum of the FIRST draw's own weights (sample-weights.csv)", round(float(w1[w1.source == "sample"].weight.sum())), total_pool)
    # The group shares the code asks for: 500 a half = A 117, B 80, C 133, D 170.
    target = {"A": 117, "B": 80, "C": 133, "D": 170}
    in_list = (counts.drawn_first + counts.drawn_now)
    short = counts[(in_list < counts.group.map(target)) & (counts.group != "D")]
    add("cells of A, B or C under the target because the pool ran out", len(short), len(short), ok=True)
    add("  of those, cells where the whole pool was taken", int((short.drawn_first + short.drawn_now == short.pool).sum()), len(short))
    halfsum = counts.assign(n=in_list).groupby(["corpus", "engine", "half"]).n.sum()
    add("data set x engine x half with 500 in the list (before stale)", int((halfsum == 500).sum()), 32)
    over = counts[(in_list > counts.group.map(target)) & (counts.group != "D")]
    add("cells of A, B or C over the target", len(over), 0)
    # The judge's answers.
    meaning = ans2[ans2.ask == "meaning"]
    add("valid meaning answers in the v2 answers file", int((meaning.valid == "True").sum()), 12885)
    add("invalid rows in the v2 answers file", int((ans2.valid != "True").sum()), 0)
    add("cases answered = cases sent", set(meaning.case) == set(cases2.case), True)
    for col in ("model", "prompt_version", "context"):
        if col in ans2.columns:
            add(f"distinct values of '{col}' in the v2 answers", " | ".join(sorted(ans2[col].unique())[:5]), "(see)", ok=True)
    ans1 = pd.read_csv(JUDGE / "answers-claude-sonnet-5-5-sentences-v1.csv", dtype=str, keep_default_na=False)
    for col in ("model", "prompt_version"):
        if col in ans1.columns:
            add(f"distinct values of '{col}' in the v1 answers", " | ".join(sorted(ans1[col].unique())[:5]), "(see)", ok=True)
    # The context each case carried in the case list (the judge's prompt adds its own minute).
    for name, c in (("first", cases1[cases1.source == "sample"] if "source" in cases1 else cases1), ("second", cases2)):
        words = c.record_context.str.replace(r"\[.*\]", "", regex=True).str.split().str.len()
        add(f"{name} draw: most words of context around the sentence in the case list", int(words.max()), 12)
    table = pd.DataFrame(out)
    save(table, "10-draw-checks.csv")
    cells = counts.assign(in_list=in_list).groupby(["corpus", "engine"]).agg(
        pool=("pool", "sum"), drawn_first=("drawn_first", "sum"), drawn_now=("drawn_now", "sum"),
        stale=("stale", "sum"), judged=("drawn", "sum")).reset_index()
    save(cells, "10-draw-cells.csv")
    pd.set_option("display.width", 250, "display.max_colwidth", 90)
    print(table.to_string(index=False))
    print(cells.to_string(index=False))
    print(counts.assign(in_list=in_list).groupby("group")[["pool", "drawn_first", "drawn_now", "stale", "drawn"]].sum().to_string())
    print("answer columns:", list(ans2.columns))


# ---------------------------------------------------------------- shared: models and metrics

def logistic(C: float = 1.0):
    """The reported model's recipe (tools/severity.py make): scaled inputs, logistic regression."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000, C=C))


def forest(seed: int, leaf: int = 5, trees: int = 500):
    from sklearn.ensemble import RandomForestClassifier
    return RandomForestClassifier(n_estimators=trees, min_samples_leaf=leaf, max_features="sqrt",
                                  random_state=seed, n_jobs=-1)


def fit(model, X, y, w=None):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if w is None:
            return model.fit(X, y)
        if hasattr(model, "steps"):
            return model.fit(X, y, **{model.steps[-1][0] + "__sample_weight": w})
        return model.fit(X, y, sample_weight=w)


def metrics(truth: np.ndarray, p: np.ndarray, w: np.ndarray | None = None) -> dict:
    from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
    if truth.min() == truth.max():
        return {"auc": np.nan, "average_precision": np.nan, "brier": np.nan, "base_rate": float(truth.mean())}
    base = float(np.average(truth, weights=w))
    brier = float(brier_score_loss(truth, p, sample_weight=w))
    return {"auc": float(roc_auc_score(truth, p, sample_weight=w)),
            "average_precision": float(average_precision_score(truth, p, sample_weight=w)),
            "brier": brier, "brier_skill": 1 - brier / (base * (1 - base)), "base_rate": base,
            "mean_chance": float(np.average(p, weights=w))}


def chances5(model, X) -> np.ndarray:
    """A chance for each of the five levels, also when a level was never seen in training."""
    classes = [int(k) for k in (model.classes_ if not hasattr(model, "steps") else model[-1].classes_)]
    p = np.zeros((len(X), 5))
    p[:, classes] = model.predict_proba(X)
    return p


def log_loss5(p: np.ndarray, y: np.ndarray, w: np.ndarray) -> float:
    return float(-(w * np.log(np.clip(p[np.arange(len(y)), y], 1e-6, 1.0))).sum() / w.sum())


def boot(rows: pd.DataFrame, stat, n: int = 1000, seed: int = 1201) -> tuple[float, float]:
    """A 95% range from resampling whole recordings; `stat` takes the multiplier of each row."""
    codes, _ = pd.factorize(rows.rec)
    k = codes.max() + 1
    rng = np.random.default_rng(seed)
    values = [stat(np.bincount(rng.integers(0, k, k), minlength=k)[codes].astype(float)) for _ in range(n)]
    low, high = np.nanpercentile(np.array(values, dtype=float), [2.5, 97.5])
    return float(low), float(high)


def splits(rows: pd.DataFrame, seed: int):
    from sklearn.model_selection import StratifiedGroupKFold
    cv = StratifiedGroupKFold(n_splits=FOLDS, shuffle=True, random_state=seed)
    return list(cv.split(rows, rows.serious, rows.rec))


# ---------------------------------------------------------------- item 9, the severity sample

LEAVES = [1, 5, 20, 50]
CS = [0.01, 0.1, 1.0, 10.0]


def tuned(kind: str, X, y, w, groups, seed: int):
    """The setting with the best weighted log loss in a 3-fold grouped split of the TRAINING rows only."""
    from sklearn.model_selection import GroupKFold
    best = None
    for value in (CS if kind == "logistic" else LEAVES):
        loss = 0.0
        for tr, te in GroupKFold(3).split(X, y, groups):
            m = fit(logistic(value) if kind == "logistic" else forest(seed, value, 200), X[tr], y[tr], w[tr])
            p = np.clip(m.predict_proba(X[te])[:, 1], 1e-6, 1 - 1e-6)
            loss += -(w[te] * np.where(y[te] == 1, np.log(p), np.log(1 - p))).sum()
        if best is None or loss < best[0]:
            best = (loss, value)
    return best[1]


def item9() -> None:
    F = factor_names()
    everything = judged()
    fold_rows, oof_keep = [], {}
    for sample, rows, wcol in (("first draw", everything[everything.draw == 1].reset_index(drop=True), "weight_first"),
                               ("both draws", everything, "weight")):
        X, y5, yb = rows[F].to_numpy(float), rows.sonnet_severity.to_numpy(), rows.serious.to_numpy()
        w = (rows[wcol] / rows[wcol].mean()).to_numpy()
        ones = np.ones(len(rows))
        print(f"{sample}: {len(rows):,} sentences, {rows.rec.nunique()} recordings, {yb.sum()} serious", flush=True)
        variants = [(target, train_w) for target in ("five levels", "serious or not") for train_w in ("weighted", "unweighted")]
        variants.append(("serious or not", "weighted, settings tuned inside the training folds"))
        for seed in SEEDS:
            folds = splits(rows, seed)
            for target, train_w in variants:
                y = y5 if target == "five levels" else yb
                wt = ones if train_w == "unweighted" else w
                for kind in ("logistic", "forest"):
                    p = np.zeros(len(rows))
                    for f, (tr, te) in enumerate(folds):
                        setting = ""
                        if "tuned" in train_w:
                            value = tuned(kind, X[tr], y[tr], wt[tr], rows.rec.to_numpy()[tr], seed)
                            model = logistic(value) if kind == "logistic" else forest(seed, value)
                            setting = f"{'C' if kind == 'logistic' else 'min_samples_leaf'}={value}"
                        else:
                            model = logistic(1.0) if kind == "logistic" else forest(seed)
                        fit(model, X[tr], y[tr], wt[tr])
                        p5 = chances5(model, X[te]) if target == "five levels" else None
                        p[te] = p5[:, 3:].sum(axis=1) if p5 is not None else model.predict_proba(X[te])[:, 1]
                        for scored, we in (("weighted", w[te]), ("unweighted", None)):
                            row = {"sample": sample, "target": target, "training": train_w, "model": kind, "seed": seed,
                                   "fold": f, "test_sentences": len(te), "test_serious": int(yb[te].sum()),
                                   "test_recordings": rows.rec.iloc[te].nunique(), "scored": scored, "setting": setting,
                                   **metrics(yb[te], p[te], we)}
                            if p5 is not None:
                                row["log_loss_five_levels"] = log_loss5(p5, y5[te], w[te] if we is not None else np.ones(len(te)))
                            fold_rows.append(row)
                    oof_keep.setdefault((sample, target, train_w, kind), []).append(p)
            print(f"  seed {seed} done", flush=True)
    folds_table = pd.DataFrame(fold_rows)
    save(folds_table, "09-severity-cv-folds.csv")

    # Summary: mean over the 25 folds, the spread, and the paired difference forest minus logistic.
    out = []
    key = ["sample", "target", "training", "scored"]
    for k, g in folds_table.groupby(key, sort=False):
        wide = g.pivot_table(index=["seed", "fold"], columns="model", values=["auc", "average_precision", "brier", "log_loss_five_levels"]
                             if g.log_loss_five_levels.notna().any() else ["auc", "average_precision", "brier"])
        for metric in wide.columns.levels[0]:
            a, b = wide[metric]["forest"], wide[metric]["logistic"]
            d = a - b
            seed_means = d.groupby("seed").mean()
            better = (d > 0) if metric in ("auc", "average_precision") else (d < 0)
            out.append({**dict(zip(key, k)), "metric": metric, "forest": a.mean(), "forest_sd_folds": a.std(),
                        "logistic": b.mean(), "logistic_sd_folds": b.std(), "forest_minus_logistic": d.mean(),
                        "difference_sd_folds": d.std(), "difference_lowest_seed": seed_means.min(),
                        "difference_highest_seed": seed_means.max(), "folds_forest_better": int(better.sum()), "folds": len(d)})
    summary = pd.DataFrame(out)
    # A range for the difference from resampling recordings, on each sentence's out-of-fold chance averaged over the seeds.
    extra = []
    for sample, rows, wcol in (("first draw", everything[everything.draw == 1].reset_index(drop=True), "weight_first"),
                               ("both draws", everything, "weight")):
        yb, w = rows.serious.to_numpy(), rows[wcol].to_numpy()
        for (s, target, train_w, kind), runs in oof_keep.items():
            if s != sample or kind != "forest":
                continue
            pf, pl = np.mean(runs, axis=0), np.mean(oof_keep[(s, target, train_w, "logistic")], axis=0)
            for scored, we in (("weighted", w), ("unweighted", np.ones(len(rows)))):
                for metric in ("auc", "average_precision", "brier"):
                    stat = lambda m, pf=pf, pl=pl, we=we, metric=metric: (metrics(yb, pf, m * we)[metric] - metrics(yb, pl, m * we)[metric])
                    low, high = boot(rows, stat, 400)
                    extra.append({"sample": sample, "target": target, "training": train_w, "scored": scored, "metric": metric,
                                  "pooled_forest": metrics(yb, pf, we)[metric], "pooled_logistic": metrics(yb, pl, we)[metric],
                                  "pooled_difference": metrics(yb, pf, we)[metric] - metrics(yb, pl, we)[metric],
                                  "pooled_difference_lo": low, "pooled_difference_hi": high})
        print(f"  ranges for {sample} done", flush=True)
    summary = summary.merge(pd.DataFrame(extra), on=[*key, "metric"], how="left")
    save(summary, "09-severity-cv-summary.csv")
    tuned_rows = folds_table[folds_table.setting != ""].groupby(["sample", "model", "setting"]).size().div(2).rename("folds")
    print(tuned_rows.to_string())
    pd.set_option("display.width", 300)
    show = summary[summary.training.isin(["weighted", "weighted, settings tuned inside the training folds"])]
    print(show[["sample", "target", "training", "scored", "metric", "forest", "forest_sd_folds", "logistic", "logistic_sd_folds",
                "forest_minus_logistic", "difference_sd_folds", "folds_forest_better", "pooled_difference", "pooled_difference_lo",
                "pooled_difference_hi"]].round(4).to_string(index=False))


# ---------------------------------------------------------------- item 10: the severity model three ways

BINS = [0, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.4, 1.0001]


def calibration(truth: np.ndarray, p: np.ndarray, w: np.ndarray) -> tuple[float, float]:
    """Slope and intercept of the judge's answer on the model's log-odds (1 and 0 are perfect)."""
    from sklearn.linear_model import LogisticRegression
    z = np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6))).reshape(-1, 1)
    m = LogisticRegression(C=1e6, max_iter=1000).fit(z, truth, sample_weight=w / w.mean())
    return float(m.coef_[0, 0]), float(m.intercept_[0])


def describe(what: str, trained_on: str, tested_on: str, rows: pd.DataFrame, p5: np.ndarray, w: np.ndarray,
             bins: list, ranges: bool = True) -> dict:
    """Every figure for one model on one set of test sentences."""
    y5, yb = rows.sonnet_severity.to_numpy(), rows.serious.to_numpy()
    ps = p5[:, 3:].sum(axis=1)
    level = p5.argmax(1)
    row = {"what": what, "trained_on": trained_on, "tested_on": tested_on, "sentences": len(rows),
           "recordings": rows.rec.nunique(), "serious_judged_count": int(yb.sum())}
    for scored, we in (("weighted", w), ("unweighted", np.ones(len(rows)))):
        m = metrics(yb, ps, we)
        slope, intercept = calibration(yb, ps, we)
        tag = "" if scored == "weighted" else "_unweighted"
        row |= {f"auc{tag}": m["auc"], f"average_precision{tag}": m["average_precision"], f"brier{tag}": m["brier"],
                f"brier_skill{tag}": m["brier_skill"], f"serious_share_judged{tag}": m["base_rate"],
                f"serious_share_model{tag}": m["mean_chance"], f"calibration_slope{tag}": slope,
                f"calibration_intercept{tag}": intercept,
                f"within_one{tag}": float(np.average(np.abs(level - y5) <= 1, weights=we)),
                f"same_level{tag}": float(np.average(level == y5, weights=we)),
                f"log_loss_five_levels{tag}": log_loss5(p5, y5, we)}
    if ranges:
        for name, stat in (("auc", lambda m: metrics(yb, ps, m * w)["auc"]),
                           ("average_precision", lambda m: metrics(yb, ps, m * w)["average_precision"]),
                           ("serious_share_judged", lambda m: float(np.average(yb, weights=m * w))),
                           ("serious_share_model", lambda m: float(np.average(ps, weights=m * w))),
                           ("model_minus_judged", lambda m: float(np.average(ps - yb, weights=m * w)))):
            row[f"{name}_lo"], row[f"{name}_hi"] = boot(rows, stat, 1000)
    cut = pd.cut(ps, BINS, right=False)
    for interval, idx in pd.Series(np.arange(len(ps))).groupby(cut, observed=True):
        i = idx.to_numpy()
        bins.append({"what": what, "trained_on": trained_on, "tested_on": tested_on, "model_chance_from": interval.left,
                     "model_chance_to": min(interval.right, 1.0), "sentences": len(i), "serious_judged_count": int(yb[i].sum()),
                     "share_of_error_sentences_weighted": float(w[i].sum() / w.sum()),
                     "model_mean_chance_weighted": float(np.average(ps[i], weights=w[i])),
                     "judged_serious_share_weighted": float(np.average(yb[i], weights=w[i]))})
    return row


def permutation_importance(model, rows: pd.DataFrame, F: list[str], w: np.ndarray, repeats: int = 10) -> pd.Series:
    """The drop in weighted area under the curve when one factor is shuffled in the test sentences."""
    X, yb = rows[F].to_numpy(float), rows.serious.to_numpy()
    base = metrics(yb, chances5(model, X)[:, 3:].sum(axis=1), w)["auc"]
    rng = np.random.default_rng(1201)
    out = {}
    groups = {**{f: [f] for f in F if not f.startswith("is_")}, "the data set (4 columns)": [f for f in F if f.startswith("is_")]}
    for name, cols in groups.items():
        j = [F.index(c) for c in cols]
        drops = []
        for _ in range(repeats):
            Xp = X.copy()
            Xp[:, j] = X[rng.permutation(len(X))][:, j]
            drops.append(base - metrics(yb, chances5(model, Xp)[:, 3:].sum(axis=1), w)["auc"])
        out[name] = float(np.mean(drops))
    return pd.Series(out)


def item10() -> None:
    import joblib
    F = factor_names()
    rows = judged()
    # A weight for the second draw on its own: the cell's pool over the cell's second-draw judged rows.
    cell = ["corpus", "engine", "half", "group"]
    n2 = rows[rows.draw == 2].groupby(cell).case.transform("size")
    rows["weight_second"] = np.nan
    rows.loc[rows.draw == 2, "weight_second"] = rows.loc[rows.draw == 2, "pool"] / n2
    d1, d2 = rows[rows.draw == 1].reset_index(drop=True), rows[rows.draw == 2].reset_index(drop=True)
    ex1, co1 = d1[d1.half == "explore"].reset_index(drop=True), d1[d1.half == "confirm"].reset_index(drop=True)
    exb, cob = rows[rows.half == "explore"].reset_index(drop=True), rows[rows.half == "confirm"].reset_index(drop=True)
    shared = set(ex1.rec) & set(co1.rec)
    print(f"recordings in both halves: {len(shared)}; first-draw recordings {d1.rec.nunique()}, second-draw {d2.rec.nunique()}, "
          f"second-draw recordings not in the first draw {len(set(d2.rec) - set(d1.rec))}", flush=True)

    def train(t: pd.DataFrame, wcol: str, C: float = 1.0):
        w = (t[wcol] / t[wcol].mean()).to_numpy()
        return fit(logistic(C), t[F].to_numpy(float), t.sonnet_severity.to_numpy(), w)

    frozen = joblib.load(SEV / "model.joblib")
    mine = train(ex1, "weight_first")
    gap = float(np.abs(chances5(frozen, co1[F].to_numpy(float)) - chances5(mine, co1[F].to_numpy(float))).max())
    print(f"largest difference between the frozen model's chances and my refit's, on the first draw's confirm part: {gap:.2e}")
    out, bins = [], []

    def add(what, trained_on, tested_on, model, t, wcol):
        out.append(describe(what, trained_on, tested_on, t, chances5(model, t[F].to_numpy(float)), t[wcol].to_numpy(), bins))
        r = out[-1]
        print(f"  {what:44s} {tested_on:44s} n={r['sentences']:6,d} AUC {r['auc']:.3f} ({r['auc_lo']:.3f}-{r['auc_hi']:.3f}) "
              f"AP {r['average_precision']:.3f} Brier {r['brier']:.4f} model {100*r['serious_share_model']:.2f}% judged "
              f"{100*r['serious_share_judged']:.2f}% slope {r['calibration_slope']:.2f} within one {r['within_one']:.3f}", flush=True)

    first_explore = "first draw, explore half (1,504)"
    add("frozen model (model.joblib)", first_explore, "first draw, confirm half (the reported check)", frozen, co1, "weight_first")
    add("my refit of it", first_explore, "first draw, confirm half (the reported check)", mine, co1, "weight_first")
    add("frozen model (model.joblib)", first_explore, "second draw, confirm half (recordings never trained on)",
        frozen, d2[d2.half == "confirm"].reset_index(drop=True), "weight_second")
    add("frozen model (model.joblib)", first_explore, "second draw, explore half (new sentences, same recordings)",
        frozen, d2[d2.half == "explore"].reset_index(drop=True), "weight_second")
    add("frozen model (model.joblib)", first_explore, "second draw, all 12,885", frozen, d2, "weight_second")
    add("frozen model (model.joblib)", first_explore, "both draws, confirm half", frozen, cob, "weight")
    all_first = train(d1, "weight_first")
    add("same recipe, all of the first draw", "first draw, both halves (3,008)", "second draw, all 12,885 (same recordings)",
        all_first, d2, "weight_second")
    both_explore = train(exb, "weight")
    add("same recipe, both draws", "both draws, explore half", "both draws, confirm half", both_explore, cob, "weight")
    add("same recipe, both draws", "both draws, explore half", "first draw, confirm half (the reported check)",
        both_explore, co1, "weight_first")
    add("same recipe, both draws", "both draws, explore half", "second draw, confirm half (recordings never trained on)",
        both_explore, d2[d2.half == "confirm"].reset_index(drop=True), "weight_second")

    # Grouped cross-validation, five folds by recording, five seeds: first draw, and both draws.
    for name, t, wcol in (("first draw, all 3,008", d1, "weight_first"), ("both draws, all 15,893", rows, "weight")):
        X, y5, w = t[F].to_numpy(float), t.sonnet_severity.to_numpy(), t[wcol].to_numpy()
        runs, per_fold = [], []
        for seed in SEEDS:
            p5 = np.zeros((len(t), 5))
            for tr, te in splits(t, seed):
                m = fit(logistic(1.0), X[tr], y5[tr], w[tr] / w[tr].mean())
                p5[te] = chances5(m, X[te])
                per_fold.append(metrics(t.serious.to_numpy()[te], p5[te][:, 3:].sum(axis=1), w[te]))
            runs.append(p5)
        r = describe("same recipe, grouped cross-validation", f"{name}: the other four folds",
                     f"{name}: each fold in turn (5 folds by recording x 5 seeds, chances averaged)", t, np.mean(runs, axis=0), w, bins)
        pf = pd.DataFrame(per_fold)
        r |= {"cv_auc_mean_of_folds": pf.auc.mean(), "cv_auc_sd_of_folds": pf.auc.std(),
              "cv_average_precision_mean_of_folds": pf.average_precision.mean(),
              "cv_average_precision_sd_of_folds": pf.average_precision.std(),
              "cv_brier_mean_of_folds": pf.brier.mean(), "cv_brier_sd_of_folds": pf.brier.std()}
        out.append(r)
        print(f"  CV {name}: AUC {r['auc']:.3f} ({r['auc_lo']:.3f}-{r['auc_hi']:.3f}); folds {pf.auc.mean():.3f} +- {pf.auc.std():.3f}; "
              f"AP {r['average_precision']:.3f}; folds {pf.average_precision.mean():.3f} +- {pf.average_precision.std():.3f}; "
              f"Brier {r['brier']:.4f}; model {100*r['serious_share_model']:.2f}% judged {100*r['serious_share_judged']:.2f}%", flush=True)
    save(pd.DataFrame(out), "10-retrain-metrics.csv")
    save(pd.DataFrame(bins), "10-calibration-bins.csv")

    # The weights: frozen model against the refit on both draws (all 15,893), on scaled inputs.
    both_all = train(rows, "weight")
    coef = []
    for name, m in (("first draw, explore half (frozen)", frozen), ("both draws, explore half", both_explore), ("both draws, all", both_all)):
        c = m[-1].coef_          # levels x factors, on inputs scaled to unit spread
        for j, f in enumerate(F):
            coef.append({"model": name, "factor": f, **{f"level_{k}": c[i, j] for i, k in enumerate(m[-1].classes_)},
                         "serious_minus_rest": c[3:, j].mean() - c[:3, j].mean()})
    coef = pd.DataFrame(coef)
    imp_old = permutation_importance(frozen, co1, F, co1.weight_first.to_numpy())
    imp_new = permutation_importance(both_explore, cob, F, cob.weight.to_numpy())
    wide = coef.pivot(index="factor", columns="model", values="serious_minus_rest").reindex(F)
    wide.columns = [f"serious_minus_rest: {c}" for c in wide.columns]
    wide = wide.reset_index()
    imp = pd.DataFrame({"auc_drop_when_shuffled: frozen model on first-draw confirm": imp_old,
                        "auc_drop_when_shuffled: both-draw model on both-draw confirm": imp_new}).reset_index(names="factor")
    save(coef, "10-coefficients.csv")
    save(imp.sort_values(imp.columns[2], ascending=False), "10-importance.csv")
    pd.set_option("display.width", 250)
    print(imp.sort_values(imp.columns[2], ascending=False).round(4).to_string(index=False))
    print(wide.round(3).to_string(index=False))

    # Serious errors per hour by engine and data set: the frozen model, the refits, and the judged sample.
    import severity as sv
    cols = ["corpus", "recording", "engine", "status", "distance", "passage_distance", "negation", "contradiction", "number",
            "name", "n_sub", "n_del", "n_ins", "c_sub", "c_del", "c_ins", "ref_words", "mostly_deleted", "short",
            "f_invented", "f_skips", "f_edits", "f_breakdown"]
    models = {"frozen": frozen, "refit_both_explore": both_explore, "refit_both_all": both_all, "refit_first_all": all_first}
    parts = []
    for corpus in sv.CORPORA:
        t = sv.read_sentences(corpus, usecols=cols)
        t = t[(t.status != "same") & t.engine.isin(sv.MAIN)]
        X = sv.factors(t).to_numpy()
        frame = pd.DataFrame({"corpus": t.corpus.to_numpy(), "recording": t.recording.to_numpy(), "engine": t.engine.to_numpy(),
                              "error_sentences": 1, **{k: chances5(m, X)[:, 3:].sum(axis=1) for k, m in models.items()}})
        parts.append(frame.groupby(["corpus", "recording", "engine"], sort=False).sum().reset_index())
        print(f"  scored {corpus}: {len(t):,} error sentences", flush=True)
    rec = pd.concat(parts, ignore_index=True)
    hours = pd.read_csv(SEV / "measure1-by-recording.csv", dtype={"recording": str})[["corpus", "recording", "engine", "hours"]]
    rec = hours.merge(rec, on=["corpus", "recording", "engine"], how="inner")
    reported = pd.read_csv(SEV / "profile-by-engine.csv").set_index(["corpus", "engine"])
    table = []
    for (corpus, engine), g in rec.groupby(["corpus", "engine"], sort=False):
        row = {"corpus": corpus, "engine": engine, "hours": g.hours.sum(), "error_sentences": int(g.error_sentences.sum()),
               "reported_model_per_hour": reported.serious_per_hour[(corpus, engine)],
               "reported_model_share": reported.serious_per_100_errors[(corpus, engine)] / 100}
        for k in models:
            row[f"{k}_share"] = g[k].sum() / g.error_sentences.sum()
            row[f"{k}_per_hour"] = g[k].sum() / g.hours.sum()
        for name, t, wcol in (("judged_first", d1, "weight_first"), ("judged_both", rows, "weight")):
            c = t[(t.corpus == corpus) & (t.engine == engine)].reset_index(drop=True)
            w, yb = c[wcol].to_numpy(), c.serious.to_numpy()
            share = float(np.average(yb, weights=w))
            low, high = boot(c, lambda m: float(np.average(yb, weights=m * w)) if (m * w).sum() else np.nan, 2000)
            per = g.error_sentences.sum() / g.hours.sum()
            row |= {f"{name}_sentences": len(c), f"{name}_serious_count": int(yb.sum()), f"{name}_share": share,
                    f"{name}_share_lo": low, f"{name}_share_hi": high, f"{name}_per_hour": share * per,
                    f"{name}_per_hour_lo": low * per, f"{name}_per_hour_hi": high * per}
        table.append(row)
    table = pd.DataFrame(table)
    for k in ("reported_model", "frozen", "refit_both_all", "judged_first", "judged_both"):
        table[f"{k}_rank_in_data_set"] = table.groupby("corpus")[f"{k}_per_hour"].rank().astype(int)
    for k in ("frozen", "refit_both_explore", "refit_both_all"):
        table[f"{k}_outside_judged_both_range"] = (table[f"{k}_share"] < table.judged_both_share_lo) | (table[f"{k}_share"] > table.judged_both_share_hi)
        table[f"{k}_outside_judged_first_range"] = (table[f"{k}_share"] < table.judged_first_share_lo) | (table[f"{k}_share"] > table.judged_first_share_hi)
    save(table, "10-per-hour.csv")
    show = ["corpus", "engine", "reported_model_per_hour", "frozen_per_hour", "refit_both_all_per_hour", "judged_first_per_hour",
            "judged_both_per_hour", "judged_both_per_hour_lo", "judged_both_per_hour_hi", "frozen_share", "refit_both_all_share",
            "judged_both_share", "judged_both_share_lo", "judged_both_share_hi", "frozen_rank_in_data_set",
            "refit_both_all_rank_in_data_set", "judged_both_rank_in_data_set"]
    print(table[show].round(4).to_string(index=False))
    print("cells where the model's share is outside the judged range:",
          {c: int(table[c].sum()) for c in table.columns if "outside" in c})
    from scipy.stats import spearmanr
    for k in ("frozen", "refit_both_all"):
        print(f"  {k}: rank correlation of the 16 cells' serious share with the judged (both draws): "
              f"{spearmanr(table[f'{k}_share'], table.judged_both_share).statistic:.2f}; within data set, mean of 4: "
              f"{np.mean([spearmanr(g[f'{k}_share'], g.judged_both_share).statistic for _, g in table.groupby('corpus')]):.2f}")


# ---------------------------------------------------------------- item 9: hypothesis 14's candidates

def summarise_pairs(folds_table: pd.DataFrame, key: list[str], a: str, b: str, metric_names: list[str]) -> pd.DataFrame:
    """Mean and spread over folds of model `a`, model `b` and a minus b, fold by fold."""
    out = []
    for k, g in folds_table.groupby(key, sort=False):
        wide = g.pivot_table(index=["seed", "fold"], columns="model", values=metric_names)
        for metric in metric_names:
            x, y = wide[metric][a], wide[metric][b]
            d = x - y
            better = (d > 0) if metric in ("auc", "auc_within_data_set", "average_precision") else (d < 0)
            out.append({**dict(zip(key, k if isinstance(k, tuple) else (k,))), "metric": metric, a: x.mean(), f"{a}_sd_folds": x.std(),
                        b: y.mean(), f"{b}_sd_folds": y.std(), f"{a}_minus_{b}": d.mean(), "difference_sd_folds": d.std(),
                        "difference_lowest_seed": d.groupby("seed").mean().min(),
                        "difference_highest_seed": d.groupby("seed").mean().max(),
                        f"folds_{a}_better": int(better.sum()), "folds": len(d)})
    return pd.DataFrame(out)


def h14() -> None:
    """The combining model's candidates (explore half, 130 arguments): is each candidate the record's word?
    Reads the cache tools/combine_model.py made on D:/ on 4 Dec, and its saved out-of-fold chances."""
    import combine_model as cm
    from sklearn.model_selection import StratifiedGroupKFold
    recs, table = cm.read("explore")
    X, y = table[cm.FEATURES].to_numpy(dtype=float), table["right"].to_numpy().astype(int)
    rec = table.rec.to_numpy()
    print(f"{len(recs)} recordings, {len(table):,} candidates, {y.mean():.3f} right", flush=True)
    # (a) The project's own folds and saved chances, scored with three more measures.
    fold = cm.folds(len(recs))[rec]
    saved = []
    names = {"logistic C=0.1": "logistic-C-0-1", "logistic C=1.0": "logistic-C-1-0",
             "forest min_samples_leaf=200": "forest-min-samples-leaf-200", "forest min_samples_leaf=50": "forest-min-samples-leaf-50"}
    for name, slug in names.items():
        p = np.load(cm.cache_dir() / f"out-of-fold-{slug}.npy")
        assert len(p) == len(table)
        for f in range(cm.FOLDS):
            m = fold == f
            saved.append({"model": name, "seed": cm.SEED, "fold": f, "candidates": int(m.sum()), **metrics(y[m], p[m])})
        saved.append({"model": name, "seed": cm.SEED, "fold": "all", "candidates": len(y), **metrics(y, p)})
    saved = pd.DataFrame(saved)
    save(saved, "09-h14-saved-folds.csv")
    # (b) One grouped cross-validation written here, three seeds, the settings the project chose.
    own = []
    for seed in SEEDS[:3]:
        cv = StratifiedGroupKFold(n_splits=FOLDS, shuffle=True, random_state=seed)
        for f, (tr, te) in enumerate(cv.split(X, y, rec)):
            assert not set(rec[tr]) & set(rec[te])
            for name, model in (("logistic", cm.make("logistic", {"C": 1.0})), ("forest", cm.make("forest", {"min_samples_leaf": 50}))):
                if name == "forest":
                    model.set_params(random_state=seed)
                p = fit(model, X[tr], y[tr]).predict_proba(X[te])[:, 1]
                own.append({"model": name, "seed": seed, "fold": f, "candidates": len(te), **metrics(y[te], p)})
            print(f"  seed {seed} fold {f} done", flush=True)
    own = pd.DataFrame(own)
    save(own, "09-h14-own-cv.csv")
    m = ["auc", "average_precision", "brier"]
    s1 = summarise_pairs(saved[saved.fold != "all"].replace({"forest min_samples_leaf=50": "forest", "logistic C=1.0": "logistic"})
                         .query("model in ['forest', 'logistic']").assign(run="the project's folds and saved chances"), ["run"], "forest", "logistic", m)
    s2 = summarise_pairs(own.assign(run="grouped cross-validation written here, 3 seeds"), ["run"], "forest", "logistic", m)
    # (c) The project's own measure, errors per 100 words, recording by recording (findings/combine/model/cv-recordings.csv).
    per = pd.read_csv(CAPSTONE / "findings" / "combine" / "model" / "cv-recordings.csv", dtype={"recording": str})
    per = per[per.margin.fillna(0) == 0]
    per["errors"] = per.wrong + per.left_out + per.added
    wide = per.pivot_table(index="recording", columns="model", values=["errors", "words"])
    rows = []
    rng = np.random.default_rng(1201)
    pick = rng.integers(0, len(wide), size=(2000, len(wide)))
    for a, b in (("forest min_samples_leaf=50", "logistic C=0.1"), ("forest min_samples_leaf=50", "logistic C=1.0"),
                 ("forest min_samples_leaf=200", "logistic C=0.1"), ("forest min_samples_leaf=50", "trust table (relearned in each fold)"),
                 ("logistic C=0.1", "trust table (relearned in each fold)")):
        ea, eb, words = wide["errors"][a].to_numpy(), wide["errors"][b].to_numpy(), wide["words"][a].to_numpy()
        ratio = 100 * (1 - ea[pick].sum(1) / eb[pick].sum(1))
        rows.append({"model": a, "against": b, "errors_per_100_words": 100 * ea.sum() / words.sum(),
                     "against_errors_per_100_words": 100 * eb.sum() / words.sum(), "percent_fewer_errors": 100 * (1 - ea.sum() / eb.sum()),
                     "lo": np.percentile(ratio, 2.5), "hi": np.percentile(ratio, 97.5), "recordings_better": int((ea < eb).sum()),
                     "recordings_worse": int((ea > eb).sum()), "recordings": len(wide)})
    errors = pd.DataFrame(rows)
    save(pd.concat([s1, s2, errors.assign(run="errors per 100 words, the project's cross-validation, margin 0")], ignore_index=True),
         "09-h14-summary.csv")
    pd.set_option("display.width", 300)
    print(saved[saved.fold == "all"].round(4).to_string(index=False))
    print(pd.concat([s1, s2]).round(4).to_string(index=False))
    print(errors.round(3).to_string(index=False))


# ---------------------------------------------------------------- item 9: the card models

def card() -> None:
    """The card-picking models (tools/card_model_v3.py): 'rated 4 or 5 by Noah' from 53 inputs. Totals only."""
    import card_model_v3 as c3
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import StratifiedGroupKFold
    f = pd.read_csv(CAPSTONE / "findings" / "screening" / "card-features-v3.csv", index_col="spot", low_memory=False)
    R = f[f.interest.between(1, 5) & (f.test == 0)].copy()
    R["target"] = (R.interest >= 4).astype(int)
    y, groups, corpus = R.target.to_numpy(), R.recording.to_numpy(), R.corpus.to_numpy()
    X = R[c3.FEATURES].astype(float)
    print(f"{len(R)} rated spots (the held-out test picks left out), {int(y.sum())} rated 4 or 5, {R.recording.nunique()} recordings", flush=True)
    rows = []
    for seed in range(20):
        cv = StratifiedGroupKFold(n_splits=FOLDS, shuffle=True, random_state=5000 + seed)
        for fold, (tr, te) in enumerate(cv.split(X, y, groups)):
            assert not set(groups[tr]) & set(groups[te])
            for name, label in (("v3 logistic", "logistic"), ("v3 random forest", "forest")):
                cols, model = c3.models(seed)[name]
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    p = model.fit(X.iloc[tr][cols], y[tr]).predict_proba(X.iloc[te][cols])[:, 1]
                rows.append({"model": label, "seed": seed, "fold": fold, "spots": len(te), "rated_4_or_5": int(y[te].sum()),
                             **metrics(y[te], p), "auc_within_data_set": c3.v2.auc_within(y[te], p, corpus[te])})
    table = pd.DataFrame(rows)
    save(table, "09-card-cv.csv")
    s = summarise_pairs(table.assign(run="card models, 5 folds by recording x 20 seeds"), ["run"], "forest", "logistic",
                        ["auc", "auc_within_data_set", "average_precision", "brier"])
    save(s, "09-card-summary.csv")
    pd.set_option("display.width", 300)
    print(s.round(4).to_string(index=False))


def pairs() -> None:
    """Judged serious errors per hour (both draws, no model): each pair of engines within a data set, with a
    range for the difference from the same resamples of recordings. Per hour = the engine's weighted serious
    share times its error sentences per hour (the counts in 10-per-hour.csv, taken as fixed)."""
    rows = judged()
    cells = pd.read_csv(OUT / "10-per-hour.csv").set_index(["corpus", "engine"])
    out = []
    for corpus, g in rows.groupby("corpus", sort=False):
        g = g.reset_index(drop=True)
        codes, _ = pd.factorize(g.rec)
        k = codes.max() + 1
        rng = np.random.default_rng(1201)
        times = np.vstack([np.ones(k), *[np.bincount(rng.integers(0, k, k), minlength=k) for _ in range(2000)]])[:, codes]
        per = {}
        for engine, e in g.groupby("engine"):
            i = e.index.to_numpy()
            w, yb = e.weight.to_numpy(), e.serious.to_numpy()
            with np.errstate(invalid="ignore", divide="ignore"):
                share = (times[:, i] * w * yb).sum(1) / (times[:, i] * w).sum(1)
            per[engine] = share * cells.error_sentences[(corpus, engine)] / cells.hours[(corpus, engine)]
        engines = sorted(per)
        for a_i, a in enumerate(engines):
            for b in engines[a_i + 1:]:
                d = per[a] - per[b]
                low, high = np.nanpercentile(d[1:], [2.5, 97.5])
                out.append({"corpus": corpus, "engine_a": a, "engine_b": b, "per_hour_a": per[a][0], "per_hour_b": per[b][0],
                            "difference": d[0], "lo": low, "hi": high, "range_excludes_zero": bool(low > 0 or high < 0)})
    table = pd.DataFrame(out)
    save(table, "10-per-hour-pairs.csv")
    print(table.round(2).to_string(index=False))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("step", choices=["data", "draw", "item9", "item10", "pairs", "h14", "card"])
    args = parser.parse_args()
    {"data": build_data, "draw": draw_checks, "item9": item9, "item10": item10, "pairs": pairs, "h14": h14,
     "card": card}[args.step]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
