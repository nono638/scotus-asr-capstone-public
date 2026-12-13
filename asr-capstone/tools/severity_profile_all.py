"""The severity profile retrained on every judged sentence (Noah, 12 Dec 2026).

The question
------------
The severity profile (tools/severity.py `fit`, frozen 5 Dec in findings/severity/model.joblib)
is a logistic regression that gives each error sentence a chance of each of the judge's five
levels of seriousness (0 to 4; "serious" is level 3 or 4). It was trained on the explore half
of the first judged draw: 1,504 sentences rated by Claude Sonnet. Sonnet has since rated
15,893. If the same recipe (same 24 factors, same target, same settings) is trained on all of
them, how well does it fit, can it tell serious sentences from the rest, and does the share
it calls serious match Sonnet's own?

How to run (the project's own Python; the processor is enough, about two minutes)
--------------------------------------------------------------------------------
    .venv/Scripts/python.exe asr-capstone/tools/severity_profile_all.py
    .venv/Scripts/python.exe asr-capstone/tools/severity_profile_all.py --check-factors

`--check-factors` also rebuilds the 24 factors from the sentence tables on D:/scotus-corpus
(5090 laptop only) and stops if they differ from the copy in the repository.

What it reads (all in the repository, no transcript text)
---------------------------------------------------------
    findings/overnight-audit/10-judged-factors.csv   every judged sentence: keys, weights, the 24
                                                     factors, Sonnet's level (audit_overnight_models.py data)
    findings/judge/answers-claude-sonnet-5-5-sentences-v1.csv, -v2.csv   to count the answers again
    findings/severity/sample-weights-v2.csv          to count the drawn sentences again
    findings/severity/model.joblib, chosen.json, cv.csv   the existing profile, read only

What it writes (only under findings/severity-profile-all/; nothing existing is changed)
-----------------------------------------------------------------------------------
    counts.csv         where the judged sentences come from, counted three ways
    summary.csv        every figure, three columns: the existing profile's own cross-validation,
                       the frozen profile on sentences it never saw, the retrained profile
    folds.csv          the retrained profile, fold by fold
    confusion.csv      Sonnet's level against the level the retrained profile thinks most likely
    profile.csv        share of error sentences at each level, per data set: Sonnet, and the profile
    serious-bins.csv   the profile's serious chance in bins, against Sonnet's answers
    coefficients.csv   the retrained profile's weights (inputs scaled to unit spread)
    model-all.joblib   the retrained profile itself, fitted on all the sentences

How it is done
--------------
The recipe is imported from severity.py, not copied: `make("logistic", {"C": 1.0})` (inputs
scaled, multinomial logistic regression, max_iter 5000), trained with the sampling weights
scaled to average 1, as `fit` did. Cross-validation is `fit`'s own scheme: the recordings are
shuffled once with seed 1201 and dealt into five folds, so every sentence of a recording is in
one fold, and each fold is predicted by a model trained on the other four. Ranges are 95%, from
resampling whole recordings 2,000 times (severity.py `with_range`).

Every figure is given two ways. "Weighted" uses the sampling weights, so it describes all
987,291 error sentences of the four main engines; this is how the existing profile reports.
"Unweighted" counts each judged sentence once; the sample was drawn to be rich in likely
serious sentences, so its raw shares are higher.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

import audit_overnight_models as aom  # noqa: E402  (judged(): the judged sentences and their factors)
import severity as sv                 # noqa: E402  (the recipe, the metrics, the bootstrap)

OUT = sv.FINDINGS / "severity-profile-all"
KIND, SETTING = "logistic", {"C": 1.0}
LEVELS = sv.LEVELS
BINS = [0, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.4, 1.0001]

EXISTING = "existing profile: cross-validated on its own 1,504 training sentences"
FROZEN = "existing profile (frozen): on the sentences it never saw"
RETRAINED = "retrained profile: cross-validated on all judged sentences"


def save(table: pd.DataFrame, name: str, digits: int = 5) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    table.round(digits).to_csv(OUT / name, index=False)
    print(f"  wrote findings/severity-profile-all/{name} ({len(table):,} rows)", flush=True)


# ---------------------------------------------------------------- the count

def counts(rows: pd.DataFrame) -> pd.DataFrame:
    """The judged sentences counted three ways: the answers files, the list of drawn
    sentences, and the factor table this tool trains on."""
    a1, a2 = sv.answers("sonnet"), sv.answers("sonnet", "sentences-v2")
    drawn = pd.read_csv(sv.OUT / "sample-weights-v2.csv", dtype={"recording": str})
    sample = drawn[drawn.source == "sample"]
    answered = set(a1.case) | set(a2.case)
    out = [
        ("valid Sonnet answers, first draw file (sentences-v1), all", len(a1)),
        ("  of those, error sentences of the sample", int(a1.case.isin(sample.case).sum())),
        ("  of those, controls (sentence pairs with no error; not error sentences)",
         int(a1.case.isin(drawn[drawn.source == "control"].case).sum())),
        ("  of those, anything else (Noah's held-out 100 are inside the sample)",
         int((~a1.case.isin(drawn.case)).sum())),
        ("valid Sonnet answers, second draw file (sentences-v2)", len(a2)),
        ("drawn error sentences in sample-weights-v2.csv (source = sample)", len(sample)),
        ("  first draw", int((sample.draw == 1).sum())),
        ("  second draw", int((sample.draw == 2).sum())),
        ("  with a valid Sonnet answer", int(sample.case.isin(answered).sum())),
        ("drawn but stale, never sent to the judge (not counted)", int((drawn.source == "stale").sum())),
        ("judged error sentences in the factor table (what this tool trains on)", len(rows)),
        ("  recordings they come from", rows.rec.nunique()),
        ("  Sonnet level 3 or 4 (serious)", int(rows.serious.sum())),
        ("  explore half of the first draw (the existing profile's training sentences)",
         int(((rows.draw == 1) & (rows.half == "explore")).sum())),
        ("all error sentences of the four main engines (the sum of the weights)", round(float(rows.weight.sum()))),
    ]
    if set(rows.case) != set(sample.case[sample.case.isin(answered)]):
        raise SystemExit("STOP: the factor table and the answers files do not hold the same judged sentences")
    return pd.DataFrame(out, columns=["what", "count"])


def check_factors(rows: pd.DataFrame) -> None:
    """Rebuild the factors from the sentence tables on D:/ and compare them with the copy."""
    if not sv.BIG.exists():
        raise SystemExit(f"STOP: {sv.BIG} is not on this machine; --check-factors needs the 5090 laptop")
    worst = 0.0
    for corpus in sv.CORPORA:
        mine = rows[rows.corpus == corpus]
        t = sv.read_sentences(corpus)
        m = mine[["case", *aom.KEYS]].merge(t, on=aom.KEYS, how="left", validate="one_to_one")
        if m.status.isna().any():
            raise SystemExit(f"STOP: {corpus}: judged sentences missing from the table on D:/")
        gap = np.abs(sv.factors(m).to_numpy() - mine[sv.FACTORS].to_numpy(float)).max()
        worst = max(worst, float(gap))
        print(f"  {corpus}: {len(mine):,} sentences, largest difference in any factor {gap:.1e}")
    if worst > 1e-5:
        raise SystemExit("STOP: the factors in the repository differ from the tables on D:/")


# ---------------------------------------------------------------- the model

def fold_numbers(rows: pd.DataFrame) -> np.ndarray:
    """severity.py `fit`'s folds: the recordings shuffled once with the seed, dealt into five."""
    recs = sorted(set(rows.rec))
    fold_of = dict(zip(recs, np.random.default_rng(sv.SEED).permutation(len(recs)) % sv.FOLDS))
    return rows.rec.map(fold_of).to_numpy()


def train(rows: pd.DataFrame, wcol: str):
    w = (rows[wcol] / rows[wcol].mean()).to_numpy()
    return sv.train(KIND, SETTING, rows[sv.FACTORS].to_numpy(float), rows.sonnet_severity.to_numpy(dtype=int), w)


def cross_validated(rows: pd.DataFrame, wcol: str) -> tuple[np.ndarray, np.ndarray]:
    """A chance of each level for every sentence, from a model that never saw its recording."""
    fold = fold_numbers(rows)
    p = np.zeros((len(rows), len(LEVELS)))
    for f in range(sv.FOLDS):
        tr, te = rows[fold != f], rows[fold == f]
        assert not set(tr.rec) & set(te.rec), "a recording is in both training and test"
        p[fold == f] = sv.chances(train(tr, wcol), te[sv.FACTORS].to_numpy(float))
    return p, fold


# ---------------------------------------------------------------- the figures

def figures(which: str, rows: pd.DataFrame, p: np.ndarray, wcol: str, ranges: bool = True) -> list[dict]:
    """Every figure for one set of predictions, weighted and unweighted."""
    r = rows[["corpus", "recording"]].copy()
    y = rows.sonnet_severity.to_numpy(dtype=int)
    r["y"], r["truth"] = y, y >= 3
    r["chance"] = p[:, 3] + p[:, 4]            # the chance the sentence is serious
    r["level"] = p.argmax(1)                   # the most likely single level
    r["call"] = r.level >= 3                   # most likely level is 3 or 4
    r["over_half"] = r.chance >= 0.5           # serious chance over a half
    r["right"] = np.clip(p[np.arange(len(y)), y], 1e-6, 1.0)
    r["same"], r["within"] = r.level == y, np.abs(r.level - y) <= 1
    r["same_call"] = r.call == r.truth
    out = []
    for scored, w in (("weighted", rows[wcol].to_numpy(float)), ("unweighted", np.ones(len(rows)))):
        r["w"] = w
        base = np.array([(w * (y == k)).sum() for k in LEVELS]) / w.sum()

        def mean(col):
            return lambda t, m: float((m * t.w * t[col]).sum() / (m * t.w).sum())

        def of(col, among):
            return lambda t, m: (float((m * t.w * t[col] * t[among]).sum() / (m * t.w * t[among]).sum())
                                 if (m * t.w * t[among]).sum() else float("nan"))

        stats = [
            ("log loss, five levels (lower is better)", lambda t, m: float(-(m * t.w * np.log(t.right)).sum() / (m * t.w).sum())),
            ("accuracy: most likely level is Sonnet's level", mean("same")),
            ("most likely level within one of Sonnet's", mean("within")),
            ("accuracy: serious or not, by most likely level", mean("same_call")),
            ("AUC, serious against the rest", lambda t, m: sv.weighted_auc(t.chance.to_numpy(), t.truth.to_numpy(), (m * t.w).to_numpy())),
            ("serious share: Sonnet", mean("truth")),
            ("serious share: model, mean chance of serious", mean("chance")),
            ("serious share: model, most likely level is 3 or 4", mean("call")),
            ("serious share: model, serious chance over a half", mean("over_half")),
            ("model's mean chance minus Sonnet's share", lambda t, m: float((m * t.w * (t.chance - t.truth)).sum() / (m * t.w).sum())),
            ("of Sonnet's serious sentences, share the model calls serious (most likely level)", of("call", "truth")),
            ("of the sentences the model calls serious, share Sonnet does too", of("truth", "call")),
        ]
        for name, stat in stats:
            if ranges:
                value, low, high = sv.with_range(r, stat)
            else:
                value, low, high = stat(r, np.ones(len(r))), np.nan, np.nan
            out.append({"which": which, "scored": scored, "figure": name, "value": value, "low": low, "high": high})
        # The yardstick: the same profile (these sentences' own shares) for every sentence.
        yard = [("yardstick, same profile for every sentence: log loss", float(-(w * np.log(base[y])).sum() / w.sum())),
                ("yardstick, always the commonest level: accuracy", float(base.max())),
                ("yardstick, never serious: accuracy, serious or not", float(1 - base[3] - base[4]))]
        out += [{"which": which, "scored": scored, "figure": n, "value": v, "low": np.nan, "high": np.nan} for n, v in yard]
    for name, value in (("sentences", len(rows)), ("recordings", rows.rec.nunique()), ("Sonnet's serious, count", int(r.truth.sum())),
                        ("model's most likely level is 3 or 4, count", int(r.call.sum())),
                        ("model's serious chance over a half, count", int(r.over_half.sum()))):
        out.append({"which": which, "scored": "count", "figure": name, "value": value, "low": np.nan, "high": np.nan})
    return out


def fold_table(rows: pd.DataFrame, p: np.ndarray, fold: np.ndarray, wcol: str) -> pd.DataFrame:
    out = []
    y, w = rows.sonnet_severity.to_numpy(dtype=int), rows[wcol].to_numpy(float)
    chance, level = p[:, 3] + p[:, 4], p.argmax(1)
    for f in range(sv.FOLDS):
        i = fold == f
        out.append({"fold": f, "recordings": rows.rec[i].nunique(), "sentences": int(i.sum()),
                    "sonnet_serious_count": int((y[i] >= 3).sum()),
                    "log_loss": sv.log_loss(p[i], y[i], w[i]),
                    "accuracy_same_level": float(np.average(level[i] == y[i], weights=w[i])),
                    "auc_serious": sv.weighted_auc(chance[i], y[i] >= 3, w[i]),
                    "serious_share_sonnet": float(np.average(y[i] >= 3, weights=w[i])),
                    "serious_share_model_mean_chance": float(np.average(chance[i], weights=w[i])),
                    "serious_share_model_most_likely": float(np.average(level[i] >= 3, weights=w[i])),
                    "log_loss_unweighted": sv.log_loss(p[i], y[i], np.ones(i.sum())),
                    "accuracy_same_level_unweighted": float((level[i] == y[i]).mean()),
                    "auc_serious_unweighted": sv.weighted_auc(chance[i], y[i] >= 3, np.ones(i.sum()))})
    return pd.DataFrame(out)


def confusion(rows: pd.DataFrame, p: np.ndarray, wcol: str) -> pd.DataFrame:
    y, level, w = rows.sonnet_severity.to_numpy(dtype=int), p.argmax(1), rows[wcol].to_numpy(float)
    out = []
    for a in LEVELS:
        for b in LEVELS:
            i = (y == a) & (level == b)
            out.append({"sonnet_level": a, "model_most_likely_level": b, "sentences": int(i.sum()),
                        "share_of_error_sentences_weighted": float(w[i].sum() / w.sum())})
    return pd.DataFrame(out)


def profile(rows: pd.DataFrame, p: np.ndarray, wcol: str) -> pd.DataFrame:
    out = []
    for corpus, i in [("all", np.ones(len(rows), bool)), *[(c, (rows.corpus == c).to_numpy()) for c in sv.CORPORA]]:
        y, w = rows.sonnet_severity.to_numpy(dtype=int)[i], rows[wcol].to_numpy(float)[i]
        for k in LEVELS:
            out.append({"corpus": corpus, "level": k, "sentences": int(i.sum()),
                        "sonnet": float(np.average(y == k, weights=w)),
                        "model_mean_chance": float(np.average(p[i][:, k], weights=w)),
                        "model_most_likely_level": float(np.average(p[i].argmax(1) == k, weights=w))})
    return pd.DataFrame(out)


def bins(rows: pd.DataFrame, p: np.ndarray, wcol: str) -> pd.DataFrame:
    y, w, chance = rows.serious.to_numpy(), rows[wcol].to_numpy(float), p[:, 3] + p[:, 4]
    out = []
    for interval, idx in pd.Series(np.arange(len(chance))).groupby(pd.cut(chance, BINS, right=False), observed=True):
        i = idx.to_numpy()
        out.append({"model_chance_from": interval.left, "model_chance_to": min(interval.right, 1.0), "sentences": len(i),
                    "sonnet_serious_count": int(y[i].sum()),
                    "share_of_error_sentences_weighted": float(w[i].sum() / w.sum()),
                    "model_mean_chance_weighted": float(np.average(chance[i], weights=w[i])),
                    "sonnet_serious_share_weighted": float(np.average(y[i], weights=w[i]))})
    return pd.DataFrame(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check-factors", action="store_true", help="compare the factors with the tables on D:/ first")
    args = ap.parse_args()
    import joblib
    chosen = json.loads((sv.OUT / "chosen.json").read_text(encoding="utf-8"))
    if chosen["factors"] != sv.FACTORS or chosen["kind"] != KIND or chosen["setting"] != SETTING or chosen["training"] != "sample":
        raise SystemExit("STOP: the frozen profile's recipe is not the one this tool repeats")

    rows = aom.judged()     # error sentences of the sample with a Sonnet level; controls and stale rows left out
    table = counts(rows)
    save(table, "counts.csv")
    print(table.to_string(index=False))
    if args.check_factors:
        check_factors(rows)

    out = []
    # 1. The existing profile's own cross-validation, repeated: the first draw's explore half.
    ex1 = rows[(rows.draw == 1) & (rows.half == "explore")].reset_index(drop=True)
    p_old, _ = cross_validated(ex1, "weight_first")
    mine = sv.log_loss(p_old, ex1.sonnet_severity.to_numpy(dtype=int), ex1.weight_first.to_numpy())
    reported = pd.read_csv(sv.OUT / "cv.csv")
    reported = float(reported[(reported.training == "sample") & (reported.model == "logistic C=1.0")].log_loss.iloc[0])
    # cv.csv's own figure came from a different deal of the recordings into folds: `fit` shuffled
    # 368 recordings (28 of them held only older, searched-for cases, which the chosen model did
    # not train on), this tool shuffles the 340 that hold the 1,504 sentences. With `fit`'s deal
    # the recipe gives cv.csv's 0.7524 exactly (checked by hand on 12 Dec; it needs D:/).
    print(f"existing profile's cross-validated log loss: {mine:.4f} with this tool's folds, "
          f"{reported:.4f} in findings/severity/cv.csv (its own folds)")
    out += figures(EXISTING, ex1, p_old, "weight_first")

    # 2. The frozen profile on every judged sentence it was not trained on.
    frozen = joblib.load(sv.OUT / "model.joblib")
    gap = float(np.abs(sv.chances(frozen, ex1[sv.FACTORS].to_numpy(float))
                       - sv.chances(train(ex1, "weight_first"), ex1[sv.FACTORS].to_numpy(float))).max())
    print(f"frozen model against this tool's refit on the same 1,504 sentences: largest difference in a chance {gap:.1e}")
    if gap > 5e-3:     # the refit stops at the solver's tolerance, and the factors here are rounded to 6 places
        raise SystemExit("STOP: this tool's recipe does not give the frozen profile back")
    unseen = rows[~((rows.draw == 1) & (rows.half == "explore"))].reset_index(drop=True)
    out += figures(FROZEN, unseen, sv.chances(frozen, unseen[sv.FACTORS].to_numpy(float)), "weight")

    # 3. The same recipe on all the judged sentences, cross-validated by recording.
    p_new, fold = cross_validated(rows, "weight")
    out += figures(RETRAINED, rows, p_new, "weight")
    summary = pd.DataFrame(out)
    save(summary, "summary.csv")
    save(fold_table(rows, p_new, fold, "weight"), "folds.csv")
    save(confusion(rows, p_new, "weight"), "confusion.csv")
    save(profile(rows, p_new, "weight"), "profile.csv")
    save(bins(rows, p_new, "weight"), "serious-bins.csv")

    # The retrained profile itself, on every sentence (the cross-validation above says how good it is).
    model = train(rows, "weight")
    joblib.dump(model, OUT / "model-all.joblib")
    coef = model[-1].coef_
    save(pd.DataFrame([{"factor": f, "plain": sv.PLAIN[f], **{f"level_{k}": coef[i, j] for i, k in enumerate(model[-1].classes_)},
                        "serious_minus_rest": coef[3:, j].mean() - coef[:3, j].mean()} for j, f in enumerate(sv.FACTORS)]),
         "coefficients.csv")
    print("  wrote findings/severity-profile-all/model-all.joblib")

    pd.set_option("display.width", 250, "display.max_colwidth", 90)
    wide = summary.pivot_table(index=["scored", "figure"], columns="which", values="value", sort=False)[[EXISTING, FROZEN, RETRAINED]]
    wide.columns = ["existing, own CV (1,504)", "frozen, unseen", "retrained, CV (all)"]
    print(wide.round(4).to_string())
    auc = summary[summary.figure.str.startswith("AUC")]
    print(auc[["which", "scored", "value", "low", "high"]].round(4).to_string(index=False))
    print(pd.read_csv(OUT / "folds.csv").round(4).to_string(index=False))
    print(pd.read_csv(OUT / "confusion.csv").pivot(index="sonnet_level", columns="model_most_likely_level", values="sentences").to_string())
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
