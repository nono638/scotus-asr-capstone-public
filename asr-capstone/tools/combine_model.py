"""Hypothesis 14: a learned model in place of the trust table.

The plan is hypothesis-tests.md, "Hypothesis 14" (written 4 Dec 2026, before this ran). Noah's
idea: a decision tree for when to use which engine, more complex models that still do not
overfit, in its own notebook.

What the model does
-------------------
`combine.py` lays the four engines on Qwen3's words. At every slot where they do not all
agree, each different thing written there is a candidate (one may be "nothing"). The model
gives each candidate the chance that it is what the record has. The combined transcript takes
the candidate with the highest chance, and keeps Qwen3's unless another beats it by a margin.
The features (FEATURES) read the engines' words and Qwen3's word times, never the record.

The sets
--------
  explore   the Supreme Court explore half: training, with cross-validation inside it
  ot2016    October Term 2016: the test, once (needs Nemotron's run, named in OT2016_RUNS)
  confirm, ot2018   reported as "already seen", not tests

Steps
-----
  python tools/combine_model.py build explore     the candidates of every recording (cached
                                                  outside the repository: they hold the record)
  python tools/combine_model.py cv                5-fold cross-validation, whole recordings in
                                                  a fold; every setting in GRID and MARGINS
  python tools/combine_model.py fit               the best setting, refitted on the whole
                                                  explore half, saved with its hash
  python tools/combine_model.py describe          what the models lean on (importances.csv)
  python tools/combine_model.py build ot2016      then
  python tools/combine_model.py apply ot2016      the frozen model and the frozen table, scored

Writes findings/combine/model/: word-counts.json, cv.csv, cv-recordings.csv, chosen.json,
tree.joblib, tree.txt, recordings-<set>.csv. The chosen model's file (a forest, 34 MB) is kept
beside the cached candidates, outside the repository; chosen.json holds its hash and a hash of
its predictions on the explore half, and `fit` rebuilds it exactly from the seed.
"""
from __future__ import annotations

import os

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"       # processor only

import argparse
import difflib
import hashlib
import json
import math
import pickle
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import combine  # noqa: E402
import crowd  # noqa: E402
import lineup  # noqa: E402

OUT = combine.OUT / "model"
SEED = combine.SEED
ENGINES = combine.ENGINES                       # Qwen3, Whisper, Parakeet, Nemotron
NOTHING, NONE = combine.NOTHING, combine.NONE
FOLDS = 5

#: Terms outside lineup.PARTS, each with its own run folders.
OT2016_RUNS = {"Qwen3": "run-scotus-ot2016-qwen3-reread", "Whisper": "run-scotus-ot2016-whisper-w1",
               "Parakeet": "run-scotus-ot2016-parakeet-guarded",
               "Nemotron": "run-scotus-ot2016-nemotron-3300s-fallback"}
FRESH = {"ot2016": ("OT2016", OT2016_RUNS), "ot2018": ("OT2018", combine.OT2018_RUNS)}

#: What the model sees, in this order. Fixed in the plan.
FEATURES = [
    "gap",                  # the slot is a gap (Qwen3 wrote nothing there), not one of its words
    "groups",               # how many different things were written at the slot
    "wrote_nothing",        # how many of the four engines wrote nothing there
    "by_qwen3", "by_whisper", "by_parakeet", "by_nemotron",    # who wrote this candidate
    "backers",              # how many engines wrote it
    "biggest_rival",        # how many wrote the best-backed other candidate
    "is_nothing",           # the candidate is "nothing"
    "words", "letters", "digit", "common",      # the candidate's own text
    "like_qwen3",           # how like Qwen3's word it is, letter for letter (0 to 1)
    "qwen3_letters", "qwen3_common",            # Qwen3's word at the slot
    "near_whisper", "near_parakeet", "near_nemotron",   # share of Qwen3's nearest 50 words each wrote the same
    "backers_near",         # the same share, averaged over this candidate's backers (Qwen3 counts as 1)
    "near_disputed",        # disputed words among Qwen3's nearest 10
    "near_gaps",            # gaps among the nearest 10 places
    "rate",                 # Qwen3's words a second over its nearest 20 words
]

#: The same features in words, for the notebook's pictures and tables.
PLAIN = {
    "gap": "a gap in Qwen3's words", "groups": "different things written here",
    "wrote_nothing": "engines that wrote nothing here",
    "by_qwen3": "Qwen3 wrote it", "by_whisper": "Whisper wrote it", "by_parakeet": "Parakeet wrote it",
    "by_nemotron": "Nemotron wrote it", "backers": "engines that wrote it",
    "biggest_rival": "engines behind the best rival", "is_nothing": "it is 'nothing'",
    "words": "its words", "letters": "its letters", "digit": "it has a digit",
    "common": "how common it is (log)", "like_qwen3": "likeness to Qwen3's word (1 = Qwen3's own)",
    "qwen3_letters": "letters in Qwen3's word", "qwen3_common": "how common Qwen3's word is (log)",
    "near_whisper": "Whisper agreeing nearby", "near_parakeet": "Parakeet agreeing nearby",
    "near_nemotron": "Nemotron agreeing nearby", "backers_near": "its backers agreeing nearby",
    "near_disputed": "disputed words nearby (of 10)", "near_gaps": "gaps nearby",
    "rate": "Qwen3's words a second",
}

#: Every setting tried, written here before the cross-validation was run.
GRID = {
    "tree": [{"max_depth": 3}, {"max_depth": 4}],
    "logistic": [{"C": 0.1}, {"C": 1.0}],
    "forest": [{"min_samples_leaf": 200}, {"min_samples_leaf": 50}],
    "boosted": [{"max_leaf_nodes": 15}, {"max_leaf_nodes": 31}],
}
MARGINS = [0.0, 0.05, 0.1, 0.2]


def make(family: str, setting: dict):
    """One unfitted model. Everything not in GRID is fixed here."""
    from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.tree import DecisionTreeClassifier
    if family == "tree":
        return DecisionTreeClassifier(min_samples_leaf=500, random_state=SEED, **setting)
    if family == "logistic":
        return make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, **setting))
    if family == "forest":
        return RandomForestClassifier(n_estimators=300, max_features="sqrt", n_jobs=-1,
                                      random_state=SEED, **setting)
    if family == "boosted":
        return HistGradientBoostingClassifier(max_iter=200, learning_rate=0.1, min_samples_leaf=200,
                                              l2_regularization=1.0, random_state=SEED, **setting)
    raise ValueError(family)


def name_of(family: str, setting: dict) -> str:
    return family + " " + ", ".join(f"{k}={v}" for k, v in setting.items())


# ---------------------------------------------------------------- the candidates of one recording

def cache_dir() -> Path:
    return lineup.scotus_root() / "experiments" / "combine-model"


def jobs_for(which: str) -> list[dict]:
    if which in ("explore", "confirm"):
        return [j for j in combine.jobs_for(which) if j["corpus"] == "scotus"]
    term, runs = FRESH[which]
    root = lineup.scotus_root()
    models = [lineup.model_run(e, root / "runs" / runs[e]) for e in ENGINES]
    have = set.intersection(*(m.recordings() for m in models))
    manifest = json.loads((root / "cases" / "manifest.json").read_text(encoding="utf-8"))
    return [{"corpus": "scotus", "term": term, "docket": e["case_id"], "models": models, "not_cached": True}
            for e in sorted(manifest, key=lambda e: e["case_id"])
            if f"OT{e['term']}" == term and e["case_id"] in have]


def window_share(flags: np.ndarray, half: int) -> np.ndarray:
    """For each place i, the mean of flags over [i-half, i+half] without i itself."""
    n = len(flags)
    total = np.concatenate([[0.0], np.cumsum(flags, dtype=float)])
    lo = np.clip(np.arange(n) - half, 0, n)
    hi = np.clip(np.arange(n) + half + 1, 0, n)
    count = (hi - lo - 1).clip(min=1)
    return (total[hi] - total[lo] - flags) / count


def candidates(job: dict) -> dict:
    """One recording: every candidate at every disputed slot, with its features and its label.

    Returns the record's words, what Qwen3 gives at each slot ("outputs": joined and split,
    it is Qwen3's transcript), and a table with one row per candidate. `place` is the slot's
    index in outputs, so a choice is made by putting the candidate's text there.
    """
    lined, tokens, ref = combine.four(job)
    word, gap = combine.labels(lined[combine.PIVOT][2])
    base = tokens[combine.PIVOT]
    n = len(base)

    all_slots = list(combine.slots(tokens))
    agree = np.ones((3, n))                      # the other engines against Qwen3, per word
    for kind, i, contents in all_slots:
        if kind == "word":
            for e in range(3):
                agree[e, i] = contents[e + 1] == contents[0]
    near = np.vstack([window_share(agree[e], 25) for e in range(3)])
    disputed = (agree.min(axis=0) == 0).astype(float)
    near_disputed = window_share(disputed, 5) * 10
    gap_at = np.zeros(n + 1)
    for kind, i, _ in all_slots:
        if kind == "gap":
            gap_at[i] = 1
    gap_total = np.concatenate([[0.0], np.cumsum(gap_at)])

    # Qwen3's speaking rate, from its own word times.
    al, timed = lined[combine.PIVOT][2], lined[combine.PIVOT][3]
    start = np.array([timed[k].start if timed[k].start is not None else np.nan
                      for k in al.hypothesis.source_index], dtype=float)
    rate = np.full(n, np.nan)
    for i in range(n):
        a, b = max(0, i - 10), min(n - 1, i + 10)
        seconds = start[b] - start[a]
        if b > a and np.isfinite(seconds) and seconds > 0.5:
            rate[i] = min((b - a) / seconds, 10.0)
    typical = float(np.nanmedian(rate)) if np.isfinite(rate).any() else 3.0
    rate = np.where(np.isfinite(rate), rate, typical)

    outputs: list[str] = []
    rows = []
    slot_id = 0
    for kind, i, contents in all_slots:
        outputs.append(contents[0])              # Qwen3's word, or NOTHING at a gap
        key, wrote = combine.pattern(contents)
        if kind == "word" and key == "AAAA":
            continue
        truth = word[i] if kind == "word" else gap.get(i, NOTHING)
        at = min(i, n - 1)
        backers = {g: [e for e in range(4) if key[e] == g] for g in set(key)}
        lo, hi = max(0, i - 5), min(n, i + 5)
        for g, who in backers.items():
            text = wrote[g]
            first = text.split()[0] if text else ""
            quality = [1.0 if e == 0 else near[e - 1, at] for e in who]
            rows.append({
                "slot": slot_id, "place": len(outputs) - 1, "kind": kind, "pattern": key, "letter": g,
                "text": text, "first": first, "qwen3_text": contents[0],
                "right": int(text == truth),
                "gap": int(kind == "gap"), "groups": len(backers),
                "wrote_nothing": sum(c == NOTHING for c in contents),
                "by_qwen3": int(0 in who), "by_whisper": int(1 in who), "by_parakeet": int(2 in who),
                "by_nemotron": int(3 in who), "backers": len(who),
                "biggest_rival": max((len(w) for h, w in backers.items() if h != g), default=0),
                "is_nothing": int(text == NOTHING),
                "words": len(text.split()), "letters": len(text.replace(" ", "")),
                "digit": int(any(ch.isdigit() for ch in text)),
                "like_qwen3": (1.0 if text == contents[0] else 0.0 if not text or not contents[0]
                               else difflib.SequenceMatcher(None, text, contents[0], autojunk=False).ratio()),
                "qwen3_letters": len(contents[0]),
                "near_whisper": near[0, at], "near_parakeet": near[1, at], "near_nemotron": near[2, at],
                "backers_near": float(np.mean(quality)),
                "near_disputed": near_disputed[at],
                "near_gaps": gap_total[hi + 1] - gap_total[lo] - (1 if kind == "gap" else 0),
                "rate": rate[at],
            })
        slot_id += 1
    return {"corpus": job["corpus"], "part": job["term"], "recording": job["docket"], "ref": ref,
            "outputs": outputs, "rows": pd.DataFrame(rows),
            "qwen3_counts": Counter(base)}


def build(which: str, workers: int) -> None:
    jobs = jobs_for(which)
    print(f"{which}: {len(jobs)} recordings", flush=True)
    started = time.monotonic()
    got = []
    with ProcessPoolExecutor(workers) as pool:
        for k, res in enumerate(pool.map(candidates, jobs, chunksize=2), 1):
            got.append(res)
            if k % 20 == 0:
                print(f"  {k}/{len(jobs)}  {(time.monotonic() - started) / 60:.1f} min", flush=True)
    cache_dir().mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    if which == "explore":
        counts: Counter = Counter()
        for r in got:
            counts.update(r["qwen3_counts"])
        (OUT / "word-counts.json").write_text(json.dumps(dict(counts.most_common()), ensure_ascii=False),
                                              encoding="utf-8")
    with open(cache_dir() / f"{which}.pkl", "wb") as stream:
        pickle.dump(got, stream)
    rows = sum(len(r["rows"]) for r in got)
    slots = sum(r["rows"].slot.nunique() for r in got)
    print(f"{which}: {slots:,} disputed slots, {rows:,} candidates -> {cache_dir() / (which + '.pkl')}")


def read(which: str) -> tuple[list[dict], pd.DataFrame]:
    """The cached recordings and one table of all their candidates, with the word-count features."""
    with open(cache_dir() / f"{which}.pkl", "rb") as stream:
        recs = pickle.load(stream)
    counts = json.loads((OUT / "word-counts.json").read_text(encoding="utf-8"))
    parts = []
    for k, r in enumerate(recs):
        t = r["rows"].copy()
        t["rec"] = k
        parts.append(t)
    table = pd.concat(parts, ignore_index=True)
    table["common"] = [math.log1p(counts.get(w, 0)) for w in table["first"]]
    table["qwen3_common"] = [math.log1p(counts.get(w, 0)) for w in table["qwen3_text"]]
    return recs, table


# ---------------------------------------------------------------- choices and scores

def choose(table: pd.DataFrame, chance: np.ndarray, margin: float) -> pd.DataFrame:
    """The candidate taken at each slot: the likeliest, unless it fails to beat Qwen3's by the margin.

    Returns the rows taken that differ from Qwen3's (rec, place, text).
    """
    t = table[["rec", "slot", "place", "text", "by_qwen3"]].copy()
    t["chance"] = chance
    t["key"] = t.rec.to_numpy() * 10_000_000 + t.slot.to_numpy()
    own = t[t.by_qwen3 == 1].set_index("key")["chance"]
    best = t.loc[t.groupby("key")["chance"].idxmax()]
    best = best[best.by_qwen3 == 0]
    return best[best.chance.to_numpy() > own.reindex(best.key).to_numpy() + margin][["rec", "place", "text"]]


def table_choice(table: pd.DataFrame, trust: dict[tuple[str, str], str]) -> pd.DataFrame:
    """The trust table's choices at the same slots, as rows (rec, place, text)."""
    take = [trust.get((k, p)) for k, p in zip(table.kind, table.pattern)]
    hit = table[(pd.Series(take, index=table.index) == table.letter) & (table.by_qwen3 == 0)]
    return hit[["rec", "place", "text"]]


def score_one(args: tuple) -> tuple[int, int, int]:
    ref, outputs, changes = args
    out = list(outputs)
    for place, text in changes:
        out[place] = text
    words = " ".join(w for w in out if w).split()
    s, d, i, _ = crowd.score_tokens(ref, words)
    return s, d, i


def score(recs: list[dict], chosen: pd.DataFrame, pool, only: list[int] | None = None) -> pd.DataFrame:
    """Errors of each recording's transcript after these choices (wrong, left out, added)."""
    by_rec: dict[int, list] = {}
    for rec, place, text in zip(chosen.rec, chosen.place, chosen.text):
        by_rec.setdefault(rec, []).append((place, text))
    which = only if only is not None else list(range(len(recs)))
    got = pool.map(score_one, [(recs[k]["ref"], recs[k]["outputs"], by_rec.get(k, [])) for k in which],
                   chunksize=8)
    return pd.DataFrame([{"rec": k, "recording": recs[k]["recording"], "part": recs[k]["part"],
                          "words": len(recs[k]["ref"]), "wrong": s, "left_out": d, "added": i,
                          "changed": len(by_rec.get(k, []))}
                         for k, (s, d, i) in zip(which, got)])


def rate(scores: pd.DataFrame) -> float:
    return 100 * (scores.wrong + scores.left_out + scores.added).sum() / scores.words.sum()


def folds(n: int) -> np.ndarray:
    """A fold number for each recording: whole recordings, shuffled once with the seed."""
    order = np.random.default_rng(SEED).permutation(n)
    fold = np.empty(n, dtype=int)
    fold[order] = np.arange(n) % FOLDS
    return fold


# ---------------------------------------------------------------- cross-validation

def cross_validate(workers: int) -> None:
    recs, table = read("explore")
    X, y = table[FEATURES].to_numpy(dtype=float), table["right"].to_numpy()
    fold = folds(len(recs))
    row_fold = fold[table.rec.to_numpy()]
    counts = pd.read_csv(combine.OUT / "patterns-explore.csv", dtype={"recording": str, "pattern": str},
                         keep_default_na=False)
    counts = counts[counts.corpus == "scotus"]
    name_fold = {r["recording"]: fold[k] for k, r in enumerate(recs)}
    print(f"explore: {len(recs)} recordings, {table.slot.groupby(table.rec).nunique().sum():,} disputed slots, "
          f"{len(table):,} candidates, {y.mean():.3f} of them right", flush=True)

    results, per_recording = [], []
    with ProcessPoolExecutor(workers) as pool:
        qwen3 = score(recs, table.iloc[:0][["rec", "place", "text"]], pool)
        per_recording.append(qwen3.assign(model="Qwen3 alone", margin=np.nan))
        results.append({"family": "Qwen3 alone", "model": "Qwen3 alone", "margin": np.nan, "error_rate": rate(qwen3),
                        "changed": 0})
        # The trust table, relearned on the other four folds each time.
        parts = []
        for f in range(FOLDS):
            mine = counts[counts.recording.map(name_fold) != f]
            learned = combine.learn_table(mine)
            trust = {(k, p): t for k, p, t in zip(learned.kind, learned.pattern, learned["take"])
                     if t != combine.KEEP[k]}
            parts.append(table_choice(table[row_fold == f], trust))
        tab = score(recs, pd.concat(parts), pool)
        per_recording.append(tab.assign(model="trust table (relearned in each fold)", margin=np.nan))
        results.append({"family": "trust table", "model": "trust table (relearned in each fold)", "margin": np.nan,
                        "error_rate": rate(tab), "changed": int(tab.changed.sum())})
        print(f"Qwen3 alone {rate(qwen3):.4f}   trust table, relearned in each fold {rate(tab):.4f}", flush=True)

        for family, settings in GRID.items():
            for setting in settings:
                started = time.monotonic()
                chance = np.zeros(len(table))
                for f in range(FOLDS):
                    model = make(family, setting).fit(X[row_fold != f], y[row_fold != f])
                    chance[row_fold == f] = model.predict_proba(X[row_fold == f])[:, 1]
                slug = "".join(ch if ch.isalnum() else "-" for ch in name_of(family, setting))
                np.save(cache_dir() / f"out-of-fold-{slug}.npy", chance)
                for margin in MARGINS:
                    s = score(recs, choose(table, chance, margin), pool)
                    per_recording.append(s.assign(model=name_of(family, setting), margin=margin))
                    results.append({"family": family, "model": name_of(family, setting), "margin": margin,
                                    "error_rate": rate(s), "changed": int(s.changed.sum()),
                                    "log_loss": float(-np.mean(np.where(y == 1, np.log(chance.clip(1e-9)),
                                                                        np.log((1 - chance).clip(1e-9)))))})
                    print(f"{name_of(family, setting):34s} margin {margin:4.2f}  {rate(s):.4f}  "
                          f"changed {int(s.changed.sum()):,}", flush=True)
                print(f"   ({(time.monotonic() - started) / 60:.1f} min)", flush=True)
    pd.DataFrame(results).to_csv(OUT / "cv.csv", index=False)
    pd.concat(per_recording).drop(columns="rec").to_csv(OUT / "cv-recordings.csv", index=False)


# ---------------------------------------------------------------- the chosen model

def best_of(cv: pd.DataFrame, family: str | None = None) -> pd.Series:
    """The setting with the lowest cross-validated error rate (ties: the earlier row)."""
    models = cv[cv.family.isin(GRID)] if family is None else cv[cv.family == family]
    return models.loc[models.error_rate.idxmin()]


def setting_of(name: str) -> tuple[str, dict]:
    for family, settings in GRID.items():
        for setting in settings:
            if name_of(family, setting) == name:
                return family, setting
    raise KeyError(name)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def model_path(label: str) -> Path:
    """The shallow tree is small and lives in findings; the chosen model may be tens of MB."""
    return OUT / "tree.joblib" if label == "tree" else cache_dir() / "model.joblib"


def chances_sha(chance: np.ndarray) -> str:
    return hashlib.sha256(np.round(chance, 6).astype("<f8").tobytes()).hexdigest()


def fit() -> None:
    import joblib
    from sklearn.tree import export_text
    recs, table = read("explore")
    X, y = table[FEATURES].to_numpy(dtype=float), table["right"].to_numpy()
    cv = pd.read_csv(OUT / "cv.csv")
    chosen, tree_row = best_of(cv), best_of(cv, "tree")
    note = {"features": FEATURES, "trained_on": "Supreme Court explore half",
            "recordings": len(recs), "candidates": int(len(table)), "seed": SEED}
    for label, row, file in [("model", chosen, "model.joblib"), ("tree", tree_row, "tree.joblib")]:
        family, setting = setting_of(row.model)
        model = make(family, setting).fit(X, y)
        path = model_path(label)
        joblib.dump(model, path, compress=3)
        note[label] = {"name": row.model, "family": family, "setting": setting, "margin": float(row.margin),
                       "cross_validated_error_rate": float(row.error_rate), "file": file,
                       "in_repository": path.parent == OUT,
                       "sha256": sha(path), "megabytes": round(path.stat().st_size / 1e6, 2),
                       "explore_predictions_sha256": chances_sha(model.predict_proba(X)[:, 1])}
        if label == "tree":
            (OUT / "tree.txt").write_text(export_text(model, feature_names=FEATURES, decimals=2, show_weights=True),
                                          encoding="utf-8")
        print(f"{label}: {row.model}, margin {row.margin}, cross-validated {row.error_rate:.4f}, "
              f"{note[label]['megabytes']} MB, sha256 {note[label]['sha256'][:12]}")
    note["word_counts_sha256"] = sha(OUT / "word-counts.json")
    (OUT / "chosen.json").write_text(json.dumps(note, indent=1), encoding="utf-8")


def apply(which: str, workers: int) -> None:
    """The frozen model, the frozen shallow tree and the frozen trust table on one set."""
    import joblib
    recs, table = read(which)
    X = table[FEATURES].to_numpy(dtype=float)
    note = json.loads((OUT / "chosen.json").read_text(encoding="utf-8"))
    trust = combine.read_table("scotus")
    out = pd.DataFrame({"recording": [r["recording"] for r in recs], "part": [r["part"] for r in recs],
                        "words": [len(r["ref"]) for r in recs]})
    with ProcessPoolExecutor(workers) as pool:
        ways = {"qwen3": table.iloc[:0][["rec", "place", "text"]], "table": table_choice(table, trust)}
        for label in ("model", "tree"):
            assert sha(model_path(label)) == note[label]["sha256"], f"{label} is not the frozen one"
            chance = joblib.load(model_path(label)).predict_proba(X)[:, 1]
            ways[label] = choose(table, chance, note[label]["margin"])
        for label, chosen in ways.items():
            s = score(recs, chosen, pool)
            for k in ["wrong", "left_out", "added"]:
                out[f"{label}_{k}"] = s[k].to_numpy()
            out[f"{label}_changed"] = s.changed.to_numpy()
            print(f"{which}: {label:6s} {rate(s):.4f}", flush=True)
    out.to_csv(OUT / f"recordings-{which}.csv", index=False)


def describe() -> None:
    """What the fitted models lean on, for the notebook (description, not a test).

    importances.csv: the forest's own importances (how much each feature's splits cut the
    impurity, which favours features with many values) and the weights of the logistic
    regression on standardised features, both fitted on the whole explore half.
    """
    import joblib
    recs, table = read("explore")
    X, y = table[FEATURES].to_numpy(dtype=float), table["right"].to_numpy()
    forest = joblib.load(model_path("model"))
    logistic = make("logistic", {"C": 0.1}).fit(X, y)
    pd.DataFrame({"feature": FEATURES, "forest_importance": forest.feature_importances_,
                  "logistic_weight": logistic[-1].coef_[0]}).to_csv(OUT / "importances.csv", index=False)
    print(pd.read_csv(OUT / "importances.csv").sort_values("forest_importance", ascending=False).to_string(index=False))


# ---------------------------------------------------------------- for the notebook (reads findings only)

WORTH_IT = 0.02         # the smallest gain over the table worth the added complexity, set beforehand
WAYS = {"qwen3": "Qwen3 alone", "table": "trust table", "tree": "shallow tree", "model": "the model (forest)"}


def recordings(which: str) -> pd.DataFrame:
    r = pd.read_csv(OUT / f"recordings-{which}.csv", dtype={"recording": str})
    for way in WAYS:
        r[way] = r[[f"{way}_wrong", f"{way}_left_out", f"{way}_added"]].sum(axis=1)
    return r


def h14(which: str, way: str = "model", against: str = "table") -> pd.Series:
    """One way of combining against another on one set: errors per 100 record words, the paired
    difference with its range and one-sided p (sign flips), and the relative gain with its range."""
    from human_value_tests import BOOT, sign_flip_p
    r = recordings(which)
    a, b, w = r[against].to_numpy(), r[way].to_numpy(), r.words.to_numpy()
    d = 100 * (a - b) / w
    i = np.random.default_rng(SEED).integers(0, len(r), size=(BOOT, len(r)))
    low, high = np.percentile(d[i].mean(axis=1), [2.5, 97.5])
    g_low, g_high = np.percentile(1 - b[i].sum(axis=1) / a[i].sum(axis=1), [2.5, 97.5])
    return pd.Series({"recordings": len(r), WAYS[against]: 100 * a.sum() / w.sum(), WAYS[way]: 100 * b.sum() / w.sum(),
                      "difference": d.mean(), "low": low, "high": high, "p": sign_flip_p(d),
                      "fewer errors": 1 - b.sum() / a.sum(), "fewer low": g_low, "fewer high": g_high,
                      "better in": int((d > 0).sum()), "worse in": int((d < 0).sum())})


def kinds(which: str) -> pd.DataFrame:
    """Wrong, left-out and added words per 100 record words, and slots changed per 1,000."""
    r = recordings(which)
    w = r.words.sum()
    return pd.DataFrame({WAYS[way]: {"errors": 100 * r[way].sum() / w, "wrong": 100 * r[f"{way}_wrong"].sum() / w,
                                     "left out": 100 * r[f"{way}_left_out"].sum() / w,
                                     "added": 100 * r[f"{way}_added"].sum() / w,
                                     "slots changed per 1,000 words": 1000 * r[f"{way}_changed"].sum() / w}
                         for way in WAYS}).T


def _say(name: str, low: float, high: float) -> str:
    """One feature's range on the way to a leaf, in words."""
    if name == "like_qwen3":
        return "another engine's word" if high < 1 else "Qwen3's own word"
    if name in ("common", "qwen3_common"):            # log(1 + times seen in Qwen3's explore-half transcripts)
        whose = "the word" if name == "common" else "Qwen3's word"
        cuts = [f"{math.expm1(v):,.0f}" for v in (low, high)]
        if math.isinf(low):
            return f"{whose} seen {cuts[1]} times or fewer"
        return f"{whose} seen over {cuts[0]} times" if math.isinf(high) else f"{whose} seen {cuts[0]} to {cuts[1]} times"
    what = {"backers": "engines that wrote it", "wrote_nothing": "engines that wrote nothing here",
            "near_disputed": "disputed words among the nearest 10"}.get(name, name)
    least = None if math.isinf(low) else math.floor(low) + 1
    most = None if math.isinf(high) else math.floor(high)
    if least is not None and most is not None:
        return f"{what}: {least}" if least == most else f"{what}: {least} to {most}"
    return f"{what}: {least} or more" if most is None else f"{what}: {most} or fewer"


def tree_leaves() -> pd.DataFrame:
    """Each leaf of the shallow tree: the questions that lead to it, how many explore-half
    candidates land there and the share of them that matched the record."""
    import joblib
    t = joblib.load(OUT / "tree.joblib").tree_
    rows = []

    def walk(node: int, bounds: dict[str, tuple[float, float]]) -> None:
        if t.children_left[node] == -1:
            wrong, right = t.value[node][0]
            rows.append({"the candidate": "; ".join(_say(k, *v) for k, v in bounds.items()),
                         "candidates": int(t.n_node_samples[node]), "share right": right / (wrong + right)})
            return
        name, cut = FEATURES[t.feature[node]], float(t.threshold[node])
        low, high = bounds.get(name, (-math.inf, math.inf))
        walk(t.children_left[node], {**bounds, name: (low, min(high, cut))})
        walk(t.children_right[node], {**bounds, name: (max(low, cut), high)})

    walk(0, {})
    return pd.DataFrame(rows)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["build", "cv", "fit", "apply", "describe"])
    ap.add_argument("which", nargs="?", choices=["explore", "confirm", "ot2018", "ot2016"])
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.what in ("build", "apply") and not args.which:
        ap.error(f"{args.what} needs a set")
    if args.what == "build":
        build(args.which, args.workers)
    elif args.what == "cv":
        cross_validate(args.workers)
    elif args.what == "fit":
        fit()
    elif args.what == "describe":
        describe()
    else:
        apply(args.which, args.workers)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
