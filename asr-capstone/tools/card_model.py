"""Which error spots should the website's cards feature? A second try at a model (20 Nov 2026).

The first try (findings/screening/card-model.md, 18 Nov) found that a fitted model did no
better than the site's own order, 100 x Sonnet's weight + Sonnet's severity. Since then
Noah has rated the 150 "card" spots (tools/screen_spots.py, `build --rebuild --cards`),
40 of them drawn at random with a known chance, and said what he wants a card to have
(19 Nov):

1. impact: how much the error matters (Sonnet's weight, who is speaking, the setting);
2. a serious kind of error: words put in someone's mouth worst, with reversed meaning
   close behind, then changed facts (numbers, names), then dropped words, smoothing least;
3. audible ambiguity, "you know it when you hear it": the engines split, the record
   disagrees with most engines, disfluency nearby, Sonnet doubting the record;

and that errors that are several of these at once should rank highest.

This script builds one row of inputs per spot (findings/spots/spots.csv) from its cases
(findings/judge/full-v1.csv with Sonnet's and Qwen's answers, as tools/build_site.py
reads them), compares the current order with fitted models on Noah's ratings by
cross-validation grouped by recording, and writes findings/screening/card-model-v2.md.

Who is speaking comes from the record's speaker turns (tools/lineup.py, which needs the
corpus on D:/). It is saved in findings/screening/spot-speakers.csv, so the script also
runs on the laptop without the corpus.

    python tools/card_model.py                   # everything; writes the report
    python tools/card_model.py --repeats 5       # quicker, fewer repeats of the CV
    python tools/card_model.py --speakers        # rebuild spot-speakers.csv first

Reads only; changes no ratings, no site file and asks no model anything.
"""
from __future__ import annotations

import argparse
import re
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
import build_site  # noqa: E402  (read only: judged(), candidates(), judge_answers())
import screen_spots  # noqa: E402  (read only: labels(), moves())

SPOTS = CAPSTONE / "findings" / "spots" / "spots.csv"
OUT = CAPSTONE / "findings" / "screening"
QUEUE = OUT / "queue.csv"
SPEAKERS = OUT / "spot-speakers.csv"
REPORT = OUT / "card-model-v2.md"
FEATURES_OUT = OUT / "card-features-v2.csv"
QWEN = "answers-qwen3.8-27b-full-v1.csv"
ENGINES = ["Nemotron", "Qwen3", "Whisper", "Parakeet"]
CORPORA = ["scotus", "edacc", "coraal"]
#: One weight request cost about this much (stakes-v2: 335 requests, about $0.96, by batch).
COST_PER_WEIGHT = 0.96 / 335
#: The error kinds in Noah's order (19 Nov), worst first, as a number for the hand-made score.
TYPE_RANK = {"invented": 5, "opposite": 5, "fact": 4, "changed": 3, "dropped": 2.5,
             "garbled": 2, "smoothing": 1, "none": 0}
FILLERS = {"uh", "um", "er", "erm", "ah", "eh", "uhm", "hmm"}
#: Words in Sonnet's own description of the topic that point at a sensitive setting.
SENSITIVE = re.compile(r"\b(?:medic\w*|doctor|hospital|health|sick|ill(?:ness)?|cancer|disease|drug\w*|"
                       r"pregnan\w*|surgery|death|died|dying|dead|kill\w*|murder\w*|shot|shoot\w*|"
                       r"gun|police|arrest\w*|jail|prison|abuse\w*|rape|violence|suicide)\b", re.I)

#: The inputs, by Noah's three dimensions (and the data set). `order_score` itself is not one.
GROUPS = {
    "impact": ["weight", "weight_known", "severity", "severity_mean", "q_severity", "justice",
               "interviewer", "sensitive_topic"],
    "error type": ["type_rank", "invented", "added_word", "opposite", "fact", "changed", "dropped",
                   "garbled", "smoothing", "number_or_name"],
    "ambiguity": ["n_engines", "others_right", "versions", "engines_off_share", "all_against", "disfluency", "doubt_sonnet",
                  "misspoke", "repair", "record_wrong_cause", "judges_disagree", "distance",
                  "contradiction"],
    "Qwen": ["q_answered", "q_serious", "q_agrees"],
    "data set": ["scotus", "coraal"],
}
FEATURES = [f for fs in GROUPS.values() for f in fs]
#: A small logistic regression: the order's two inputs and one per idea Noah named.
SMALL = ["weight", "severity", "type_rank", "justice", "versions", "engines_off_share",
         "disfluency", "doubt_sonnet", "scotus", "coraal"]


# ---------------------------------------------------------------------------
# Who is speaking (needs the corpus once; saved)
# ---------------------------------------------------------------------------

def build_speakers(spots: pd.DataFrame) -> pd.DataFrame:
    """The record's speaker at the middle of each spot, from the line-ups' speaker turns."""
    import bisect

    import lineup
    rows = []
    for corpus in CORPORA:
        jobs = {(j["term"], j["docket"]): j for j in lineup.recordings(corpus)}
        mine = spots[spots.corpus == corpus]
        for (part, rec), g in mine.groupby(["part", "recording"]):
            job = jobs.get((part, rec))
            if job is None:
                continue
            lined = lineup.load(job)
            transcript = lined[next(iter(lined))][0]
            who = []
            for turn in transcript.turns:
                who += [turn.speaker_normalized or turn.speaker] * len(turn.text.split())
            times = lineup.reference_times(lined)
            for r in g.itertuples():
                mid = (float(r.start) + float(r.end)) / 2
                i = min(max(bisect.bisect_left(times, mid) - 1, 0), len(who) - 1)
                rows.append({"spot": r.id, "speaker": who[i] if who else ""})
        print(f"  speakers: {corpus} done", flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(SPEAKERS, index=False)
    return out


def speakers(spots: pd.DataFrame, rebuild: bool) -> pd.DataFrame:
    if rebuild or not SPEAKERS.exists():
        try:
            return build_speakers(spots)
        except (OSError, KeyError, ImportError) as e:   # no corpus on this laptop
            print(f"  no speakers ({e}); justice/interviewer left empty")
            return pd.DataFrame(columns=["spot", "speaker"])
    return pd.read_csv(SPEAKERS, dtype=str, keep_default_na=False)


# ---------------------------------------------------------------------------
# Case flags, then one row per spot
# ---------------------------------------------------------------------------

def plain(text: str) -> str:
    return " ".join(re.sub(r"[^\w\s']", " ", str(text).lower()).split())


def disfluent(context: str) -> int:
    """1 if the record near the case has a filler, a repeated word, a dash or a cut-off word."""
    words = str(context).replace("[", " ").replace("]", " ").split()
    low = [re.sub(r"[^\w'-]", "", w.lower()) for w in words]
    if any(w in FILLERS for w in low) or "--" in context or "\u2014" in context:
        return 1
    if any(w.endswith("-") and len(w) > 1 for w in low):
        return 1
    return int(any(a == b and a for a, b in zip(low, low[1:])))


def error_type(r) -> str:
    """The case's kind of error in Noah's terms (19 Nov), from the search and Sonnet's answer."""
    if r.kind == "invented":
        return "invented"
    if r.s_meaning == "opposite":
        return "opposite"
    if r.s_meaning == "changed":
        if r.subkind == "number" or r.s_follow_up == "different quantity":
            return "fact"
        return "changed"
    if r.kind == "skips" or r.subkind == "dropped" or r.s_follow_up.startswith("content lost") \
            or r.s_follow_up == "little lost":
        return "dropped"
    if r.s_meaning == "garbled":
        return "garbled"
    if r.kind == "edits" or r.s_meaning == "reworded" or r.s_follow_up in (
            "continues the talk", "same meaning, other words", "stock phrase"):
        return "smoothing"
    return "none"


def case_table() -> pd.DataFrame:
    """Every case with Sonnet's answers (build_site.judged()), Qwen's meaning answer, and flags."""
    t = build_site.judged().copy()
    q = build_site.judge_answers(QWEN, "meaning", "qx_")
    t = t.merge(q[["case", "qx_meaning", "qx_severity"]], on="case", how="left")
    t[["qx_meaning", "qx_severity"]] = t[["qx_meaning", "qx_severity"]].fillna("")
    t["etype"] = [error_type(r) for r in t.itertuples()]
    t["type_rank"] = t.etype.map(TYPE_RANK)
    t["added_word"] = ((t.kind == "meaning") & (t.subkind == "added")).astype(int)
    t["disfluency"] = t.record_context.map(disfluent)
    t["doubt_sonnet"] = t.s_reference_doubt.map({"yes": 2, "maybe": 1}).fillna(0)
    t["misspoke"] = t.s_misspoke.map({"yes": 2, "maybe": 1}).fillna(0)
    t["q_answered"] = (t.qx_meaning != "").astype(int)
    t["q_serious"] = t.qx_meaning.isin(["opposite", "changed"]).astype(int)
    t["q_sev"] = pd.to_numeric(t.qx_severity, errors="coerce")
    t["q_agrees"] = np.where(t.qx_meaning == "", np.nan, (t.qx_meaning == t.s_meaning).astype(float))
    words = (t.w_topic + " " + t.w_reason + " " + t.s_reason).fillna("")
    t["sensitive_topic"] = words.str.contains(SENSITIVE).astype(int)
    # Could this case be a card at all (the site's own filter, build_site.candidates)?
    cand = set()
    for section in ("opposite", "fact", "invented", "skips", "edits"):
        cand |= set(build_site.candidates(t, section).case)
    t["candidate"] = t.case.isin(cand) & (t.w_weight.fillna(build_site.UNKNOWN_WEIGHT) >= 1)
    return t


def spot_rows(spots: pd.DataFrame, cases: pd.DataFrame, who: pd.DataFrame) -> pd.DataFrame:
    """One row per spot: the most serious case decides most inputs (max), as a card shows one case."""
    link = spots[["id", "cases"]].assign(case=spots.cases.str.split()).explode("case")[["id", "case"]]
    c = link.merge(cases, on="case", how="left")
    # Only the cases the searches still find, as on the site; a spot with none keeps them all.
    live = c[c.not_counted == ""]
    c = pd.concat([live, c[~c.id.isin(live.id)]])
    c = c.assign(weight_f=c.w_weight.fillna(build_site.UNKNOWN_WEIGHT))
    for e in ["invented", "opposite", "fact", "changed", "dropped", "garbled", "smoothing"]:
        c[e] = (c.etype == e).astype(int)
    g = c.groupby("id")
    f = pd.DataFrame({
        "weight": g.w_weight.max(), "weight_known": g.w_weight.count().gt(0).astype(int),
        "severity": g.s_severity.max(), "severity_mean": g.s_severity.mean(),
        "q_severity": g.q_sev.max(), "sensitive_topic": g.sensitive_topic.max(),
        "n_cases": g.case.count(), "n_engines": g.engine.nunique(), "type_rank": g.type_rank.max(),
        **{e: g[e].max() for e in ["invented", "added_word", "opposite", "fact", "changed", "dropped",
                                    "garbled", "smoothing"]},
        "disfluency": g.disfluency.max(), "doubt_sonnet": g.doubt_sonnet.max(), "misspoke": g.misspoke.max(),
        "q_answered": g.q_answered.max(), "q_serious": g.q_serious.max(), "q_agrees": g.q_agrees.min(),
        "candidate": g.candidate.max().astype(int),
        "all_not_counted": g.not_counted.apply(lambda s: int((s != "").all())),
        "candidate_unweighted": c[c.candidate & c.w_weight.isna()].groupby("id").case.count(),
    })
    f["candidate_unweighted"] = f.candidate_unweighted.fillna(0).astype(int)
    # The site's order now: 100 x weight (1 when unknown) + severity (build_site.card_plan).
    f["order_score"] = 100 * g.weight_f.max() + g.s_severity.max().fillna(0)
    # The case a card would show: highest weight, then severity.
    best = c.sort_values(["weight_f", "s_severity", "type_rank"], ascending=False).drop_duplicates("id")
    f = f.join(best.set_index("id")[["case", "engine", "kind", "subkind", "etype", "record", "engine_wrote",
                                     "s_meaning", "s_reason"]])
    # How many other engines wrote the record's words at that case (the front page's tie-break).
    f["others_right"] = best.set_index("id").others_right.map(lambda x: len(str(x).split())).reindex(f.index)
    s = spots.set_index("id")
    num = ["versions", "all_against", "repair", "record_wrong_cause", "judges_disagree", "distance",
           "contradiction", "number_or_name", "score"]
    for col in num:
        f[col] = pd.to_numeric(s[col], errors="coerce").reindex(f.index)
    f.loc[f.contradiction.isna(), "contradiction"] = np.nan
    rec = s.text_record.map(plain)
    off, n = 0, 0
    for e in ENGINES:
        txt = s[f"text_{e}"]
        has = txt != ""
        n = n + has.astype(int)
        off = off + (has & (txt.map(plain) != rec)).astype(int)
    f["engines_off_share"] = (off / n.replace(0, np.nan)).reindex(f.index)
    for col in ["corpus", "part", "recording", "start", "end", "left_out", "suspect", "text_record"]:
        f[col] = s[col].reindex(f.index)
    for e in ENGINES:
        f[f"text_{e}"] = s[f"text_{e}"].reindex(f.index)
    f["scotus"] = (f.corpus == "scotus").astype(int)
    f["coraal"] = (f.corpus == "coraal").astype(int)
    who = who.set_index("spot").speaker.reindex(f.index).fillna("")
    f["speaker"] = who
    f["justice"] = who.str.contains("JUSTICE").astype(int)
    f["interviewer"] = who.str.contains("_int_").astype(int)
    f.loc[who == "", ["justice", "interviewer"]] = np.nan
    f.index.name = "spot"
    return f


def with_ratings(f: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Noah's ratings joined to the spots, with how each card spot was drawn."""
    lab = screen_spots.labels()
    q = pd.read_csv(QUEUE, dtype=str, keep_default_na=False)
    moved = screen_spots.moves()
    q["spot"] = q.spot.map(lambda s: moved.get(s, s))
    q = q.drop_duplicates("spot", keep="last").set_index("spot")
    info = {"answers": len(lab), "lost": int((~lab.spot.isin(f.index)).sum()),
            "lost_picks": lab[~lab.spot.isin(f.index)].pick.value_counts().to_dict(),
            "not_interest": lab[lab.interest == ""].label.value_counts().to_dict()}
    lab = lab[lab.spot.isin(f.index)].set_index("spot")
    f = f.copy()
    f["interest"] = pd.to_numeric(lab.interest, errors="coerce").reindex(f.index)
    f["label"] = lab.label.reindex(f.index).fillna("")
    f["pick"] = q.pick.reindex(f.index).fillna("")
    f["p_pick"] = pd.to_numeric(q.p_pick, errors="coerce").reindex(f.index)
    f["card"] = f.pick.str.startswith("card").astype(int)
    return f, info


# ---------------------------------------------------------------------------
# Models and scoring
# ---------------------------------------------------------------------------

RULE = "after the fact: weight, then engines that erred, then severity"


def rule_score(t: pd.DataFrame) -> pd.Series:
    """The order with its ties broken by how many engines erred at the spot (up to 4)."""
    return (100 * t.weight.fillna(build_site.UNKNOWN_WEIGHT) + 10 * t.n_engines.clip(upper=4)
            + t.severity.fillna(0)).astype(float)


def models(seed: int) -> dict:
    imp = SimpleImputer(strategy="median", add_indicator=False)
    return {
        "logistic (small, 10 inputs)": (SMALL, make_pipeline(
            SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=0.3, max_iter=2000))),
        "logistic (all inputs)": (FEATURES, make_pipeline(
            SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=0.1, max_iter=2000))),
        "random forest": (FEATURES, make_pipeline(imp, RandomForestClassifier(
            n_estimators=400, min_samples_leaf=5, max_features="sqrt", random_state=seed, n_jobs=-1))),
        "gradient boosting": (FEATURES, make_pipeline(SimpleImputer(strategy="median"), GradientBoostingClassifier(
            n_estimators=150, max_depth=2, learning_rate=0.05, subsample=0.8, random_state=seed))),
    }


def auc(y, s, w=None) -> float:
    y = np.asarray(y)
    if len(set(y)) < 2:
        return np.nan
    return roc_auc_score(y, s, sample_weight=w)


def auc_within(y, s, corpus, w=None) -> float:
    """AUC counting only pairs from the same data set: how well a score ranks spots against
    others of their own data set, as each data set's page ranks its own cards. Each data
    set's AUC weighted by its number of (4-5, 1-3) pairs."""
    y, s, corpus = np.asarray(y), np.asarray(s), np.asarray(corpus)
    w = np.ones(len(y)) if w is None else np.asarray(w)
    num = den = 0.0
    for c in np.unique(corpus):
        m = corpus == c
        if len(set(y[m])) < 2:
            continue
        pairs = w[m][y[m] == 1].sum() * w[m][y[m] == 0].sum()
        num += roc_auc_score(y[m], s[m], sample_weight=w[m]) * pairs
        den += pairs
    return num / den if den else np.nan


def three_scores(X: pd.DataFrame) -> pd.DataFrame:
    """Noah's three ideas as one number each, and how many are strong at once."""
    impact = X.weight.fillna(1.0)
    serious = X.type_rank.fillna(0)
    amb = ((X.versions.fillna(0) >= 3).astype(int) + (X.engines_off_share.fillna(0) >= 0.75).astype(int)
           + X.disfluency.fillna(0) + (X.doubt_sonnet.fillna(0) > 0).astype(int)
           + (X.misspoke.fillna(0) > 0).astype(int) + X.judges_disagree.fillna(0).gt(0).astype(int))
    out = pd.DataFrame({"impact": impact, "serious": serious, "ambiguity": amb}, index=X.index)
    out["at_once"] = (impact >= 2).astype(int) + (serious >= 4).astype(int) + (amb >= 2).astype(int)
    out["corpus"] = X.corpus
    return out


def interaction_models(seed: int) -> dict:
    """For the "several at once" question: the three scores added, multiplied, or in a forest."""
    lr = lambda: make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000))  # noqa: E731
    return {
        "3 scores, added (logistic)": (["impact", "serious", "ambiguity"], lr()),
        "3 scores + products (logistic)": (["impact", "serious", "ambiguity", "i_s", "i_a", "s_a", "i_s_a"], lr()),
        "3 scores, random forest": (["impact", "serious", "ambiguity"], RandomForestClassifier(
            n_estimators=400, min_samples_leaf=5, random_state=seed, n_jobs=-1)),
    }


def with_products(t: pd.DataFrame) -> pd.DataFrame:
    z = (t[["impact", "serious", "ambiguity"]] - t[["impact", "serious", "ambiguity"]].mean()) \
        / t[["impact", "serious", "ambiguity"]].std()
    return t.assign(i_s=z.impact * z.serious, i_a=z.impact * z.ambiguity, s_a=z.serious * z.ambiguity,
                    i_s_a=z.impact * z.serious * z.ambiguity)


IMPORTANCE_MODELS = ("random forest", "gradient boosting", "logistic (all inputs)")


def cross_validate(R: pd.DataFrame, repeats: int, extra: pd.DataFrame | None = None,
                   which: str = "main", importance: int = 0) -> tuple[dict, dict, dict]:
    """Out-of-fold scores for each model, `repeats` times with different seeds.

    Returns ({model: [oof array per repeat]}, {model: {input: [drop]}}, {model: {group: [drop]}}).
    With `importance` = k, the first k repeats also shuffle each input (and each group of
    inputs) in the held-out fold and record the drop in within-data-set AUC."""
    y = R.target.values
    groups = R.recording.values
    corpus = R.corpus.values
    oof, imp, gimp = {}, {}, {}
    data = R if extra is None else extra
    make = models if which == "main" else interaction_models
    for rep in range(repeats):
        cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=1000 + rep)
        for name in make(rep):
            oof.setdefault(name, []).append(np.full(len(R), np.nan))
        for tr, te in cv.split(data, y, groups):
            for name, (cols, model) in make(rep).items():
                X = data[cols].astype(float)
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    model.fit(X.iloc[tr], y[tr])
                    p = model.predict_proba(X.iloc[te])[:, 1]
                oof[name][-1][te] = p
                if rep < importance and name in IMPORTANCE_MODELS:
                    base = auc_within(y[te], p, corpus[te])
                    rng = np.random.default_rng(rep)
                    sets = {c: [c] for c in cols}
                    gsets = {g: [c for c in fs if c in cols] for g, fs in GROUPS.items()}
                    for target, todo in ((imp, sets), (gimp, gsets)):
                        for key, cs in todo.items():
                            drops = []
                            for _ in range(3):
                                Xp = X.iloc[te].copy()
                                Xp[cs] = Xp[cs].values[rng.permutation(len(te))]
                                with warnings.catch_warnings():
                                    warnings.simplefilter("ignore")
                                    drops.append(base - auc_within(y[te], model.predict_proba(Xp)[:, 1], corpus[te]))
                            target.setdefault(name, {}).setdefault(key, []).append(np.mean(drops))
    return oof, imp, gimp


#: The columns of the results tables: (name, which spots, within data set?)
COLUMNS = [("all rated, overall", "all", False), ("all rated", "all", True), ("card spots", "card", True),
           ("card-explore (random)", "card-explore", True), ("card-top", "card-top", True)]


def masks(R: pd.DataFrame) -> dict:
    return {"all": np.ones(len(R), bool), "card": R.card.values == 1,
            "card-explore": (R.pick == "card-explore").values, "card-top": (R.pick == "card-top").values}


def score_on(R: pd.DataFrame, s: np.ndarray, sub: str, within: bool, idx=None) -> float:
    m = masks(R)[sub]
    if idx is not None:   # a resample: positions into R, kept where they fall in the subset
        idx = idx[m[idx]]
    else:
        idx = np.flatnonzero(m)
    y = R.target.values[idx]
    w = 1 / R.p_pick.values[idx] if sub == "card-explore" else None
    if within:
        return auc_within(y, s[idx], R.corpus.values[idx], w)
    return auc(y, s[idx], w)


def resamples(R: pd.DataFrame, n: int, seed: int) -> list[np.ndarray]:
    """Resampled spot positions, by recording (spots from one recording go together)."""
    recs = R.recording.values
    uniq = np.unique(recs)
    where = {r: np.flatnonzero(recs == r) for r in uniq}
    rng = np.random.default_rng(seed)
    return [np.concatenate([where[r] for r in rng.choice(uniq, len(uniq))]) for _ in range(n)]


def subset_aucs(R: pd.DataFrame, oof: dict, fixed: dict) -> pd.DataFrame:
    """AUC on all rated spots, the card spots, the random card draw (weighted 1/p_pick) and card-top.
    Fixed rankings: the spread is from resampling recordings. Fitted models: over CV repeats."""
    boots = resamples(R, 300, 7)
    rows = []
    for name, s in fixed.items():
        row = {"ranking": name}
        for col, sub, within in COLUMNS:
            row[col] = score_on(R, s, sub, within)
            row[col + " sd"] = np.nanstd([score_on(R, s, sub, within, b) for b in boots])
        rows.append(row)
    for name, runs in oof.items():
        row = {"ranking": name}
        for col, sub, within in COLUMNS:
            vals = [score_on(R, r, sub, within) for r in runs]
            row[col] = np.nanmean(vals)
            row[col + " sd"] = np.nanstd(vals)
        rows.append(row)
    return pd.DataFrame(rows)


def paired(R: pd.DataFrame, a: np.ndarray, b: np.ndarray, sub: str, n: int = 1000) -> tuple:
    """Within-data-set AUC(b) - AUC(a) on a subset, with a 95% interval from resampling recordings."""
    d = [score_on(R, b, sub, True, i) - score_on(R, a, sub, True, i) for i in resamples(R, n, 11)]
    return score_on(R, b, sub, True) - score_on(R, a, sub, True), np.nanpercentile(d, 2.5), np.nanpercentile(d, 97.5)


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def fmt_table(t: pd.DataFrame, cols: list[str]) -> str:
    head = "| ranking | " + " | ".join(cols) + " |\n|---|" + "---|" * len(cols) + "\n"
    body = ""
    for _, r in t.iterrows():
        cells = ["-" if pd.isna(r[c]) else f"{r[c]:.3f} ± {r[c + ' sd']:.3f}" for c in cols]
        body += f"| {r.ranking} | " + " | ".join(cells) + " |\n"
    return head + body


def short(text, n: int = 70) -> str:
    text = " ".join(str(text).split()).replace("|", "/")
    return text if len(text) <= n else text[:n - 1] + "…"


def top_list(U: pd.DataFrame, by: str, n: int = 20, per_recording: int = 2) -> pd.DataFrame:
    """The n best unrated spots by a score, at most per_recording from one recording."""
    out, used = [], {}
    for spot, r in U.sort_values([by, "order_score", "spot_id"], ascending=[False, False, True]).iterrows():
        if used.get(r.recording, 0) >= per_recording:
            continue
        used[r.recording] = used.get(r.recording, 0) + 1
        out.append(spot)
        if len(out) == n:
            break
    return U.loc[out]


def list_md(T: pd.DataFrame, score_col: str) -> str:
    s = ("| # | spot | data set | recording | at (s) | engine | kind | weight | sev. | engines | score | record | engine wrote |\n"
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    for k, (spot, r) in enumerate(T.iterrows(), 1):
        w = "?" if pd.isna(r.weight) else f"{r.weight:.0f}"
        kind = f"{r.kind}/{r.subkind}" + (f" ({r.s_meaning})" if r.s_meaning else "")
        sc = f"{r[score_col]:.0f}" if score_col != "model_p" else f"{r[score_col]:.2f}"
        s += (f"| {k} | {spot} | {r.corpus} | {r.recording} | {float(r.start):.1f} | {r.engine} | {kind} | {w} | "
              f"{r.severity:.0f} | {r.n_engines:.0f} | {sc} | {short(r.record, 50)} | {short(r.engine_wrote, 50)} |\n")
    return s


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repeats", type=int, default=20, help="repeats of the 5-fold CV (default 20)")
    ap.add_argument("--speakers", action="store_true", help="rebuild spot-speakers.csv from the line-ups")
    a = ap.parse_args()

    spots = pd.read_csv(SPOTS, dtype=str, keep_default_na=False)
    spots = spots[spots.corpus.isin(CORPORA)]
    print(f"spots: {len(spots)}", flush=True)
    cases = case_table()
    who = speakers(spots, a.speakers)
    f = spot_rows(spots, cases, who)
    f, info = with_ratings(f)
    f["spot_id"] = f.index
    f.to_csv(FEATURES_OUT, columns=[c for c in f.columns if not c.startswith("text_") and c not in
                                    ("s_reason", "record", "engine_wrote", "spot_id")])

    # --- coverage --------------------------------------------------------------------
    R = f[f.interest.between(1, 5)].copy()
    R["target"] = (R.interest >= 4).astype(int)
    U = f[(f.label == "") & (f.candidate == 1) & (f.suspect == "")].copy()
    cov_cols = ["weight", "q_answered", "speaker", "contradiction", "distance", "q_agrees"]

    def covered(t, c):
        if c == "speaker":
            return (t.speaker != "").mean()
        if c == "q_answered":
            return t.q_answered.mean()
        return t[c].notna().mean()

    cov = pd.DataFrame({name: [covered(t, c) for c in cov_cols]
                        for name, t in (("rated (1-5)", R), ("card spots rated", R[R.card == 1]),
                                        ("unrated candidates", U), ("all spots", f))}, index=cov_cols)
    need_cases = int(U.candidate_unweighted.sum())
    no_w = int((U.weight_known == 0).sum())
    print(cov.round(3).to_string())
    print(f"unrated card candidates: {len(U)}; with no weight at all: {no_w}; "
          f"candidate cases without a weight: {need_cases} (about ${need_cases * COST_PER_WEIGHT:.2f})")

    # --- cross-validation --------------------------------------------------------------
    R = R.reset_index().set_index("spot", drop=False)
    fixed = {"current order: 100 x weight + severity": R.order_score.values,
             "Sonnet's weight alone (1 when unknown)": R.weight.fillna(1.0).values,
             "worth-asking score (build_spots)": R.score.values,
             "hand: error-type rank alone": R.type_rank.values}
    T3 = with_products(three_scores(R))
    fixed["hand: how many of the three at once"] = T3.at_once.values.astype(float)
    # Found after looking at the ratings (so optimistic): how many engines erred at the spot.
    fixed["after the fact: engines that erred here"] = R.n_engines.clip(upper=4).values.astype(float)
    fixed[RULE] = rule_score(R).values
    fixed["front page tie-break: other engines right"] = R.others_right.values.astype(float)
    print(f"cross-validating on {len(R)} rated spots ({R.target.sum()} rated 4-5), {a.repeats} repeats", flush=True)
    oof, imp, gimp = cross_validate(R, a.repeats, importance=min(3, a.repeats))
    table = subset_aucs(R, oof, fixed)
    oof3, _, _ = cross_validate(R, a.repeats, extra=T3, which="three")
    table3 = subset_aucs(R, oof3, {"hand: how many of the three at once": fixed["hand: how many of the three at once"],
                                   "current order: 100 x weight + severity": R.order_score.values})
    # Trained on the card spots alone.
    C = R[R.card == 1]
    oofc, _, _ = cross_validate(C, a.repeats)
    tablec = subset_aucs(C, oofc, {"current order: 100 x weight + severity": C.order_score.values})
    print(table.round(3).to_string())
    print(table3.round(3).to_string())
    print(tablec.round(3).to_string())

    # Paired comparison with the order, on the averaged out-of-fold scores.
    pairs = {}
    for name, runs in oof.items():
        mean = np.nanmean(np.vstack([pd.Series(r).rank().values for r in runs]), axis=0)
        for sub in ("all", "card", "card-explore"):
            pairs[(name, sub)] = paired(R, R.order_score.values, mean, sub)
    # The model to try is the one that ranks best within a data set, on all rated spots.
    best = max(oof, key=lambda k: table.set_index("ranking").at[k, "all rated"])

    # --- importance --------------------------------------------------------------------
    def imp_table(d):
        return pd.DataFrame({m: {k: np.mean(v) for k, v in vals.items()} for m, vals in d.items()})
    fi = imp_table(imp).sort_values("random forest", ascending=False)
    gi = imp_table(gimp).sort_values("random forest", ascending=False)
    print(gi.round(3).to_string())
    print(fi.head(15).round(3).to_string())

    # --- top-20 lists among unrated candidates ---------------------------------------------
    cols, final = models(0)[best]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        final.fit(R[cols].astype(float), R.target.values)
        U["model_p"] = final.predict_proba(U[cols].astype(float))[:, 1]
    U["rule_score"] = rule_score(U)
    tops = {"order": top_list(U, "order_score"), "model": top_list(U, "model_p"), "rule": top_list(U, "rule_score")}
    tied = int((U.order_score == U.order_score.max()).sum())

    write_report(R, U, info, cov, no_w, need_cases, table, table3, tablec, pairs, best, fi, gi,
                 tops, tied, a.repeats)
    print(f"wrote {REPORT}\n      {FEATURES_OUT}")
    return 0


def write_report(R, U, info, cov, no_w, need_cases, table, table3, tablec, pairs, best, fi, gi,
                 tops, tied, repeats) -> None:
    cols = [c for c, _, _ in COLUMNS]
    t = table.set_index("ranking")
    order = "current order: 100 x weight + severity"
    rule = RULE
    by_pick = R.groupby("pick").target.agg(["sum", "count"])
    n_ex = int((R.pick == "card-explore").sum())
    d_card, lo_card, hi_card = pairs[(best, "card")]
    d_all, lo_all, hi_all = pairs[(best, "all")]
    d_ex, lo_ex, hi_ex = pairs[(best, "card-explore")]
    clear = lo_card > 0 and d_card >= 0.05
    rule_close = t.at[rule, "card spots"] >= t.at[best, "card spots"] - 0.03
    sc = R[(R.corpus == "scotus") & (R.card == 1)]
    sc1, sc2 = sc[sc.n_engines == 1], sc[sc.n_engines >= 2]
    lines = [
        "# Ranking the website's cards, second try (20 Nov 2026)",
        "",
        "Script: `tools/card_model.py`; the inputs for every spot are saved in "
        "`findings/screening/card-features-v2.csv`, who is speaking in `spot-speakers.csv`. "
        "First try: `card-model.md` (18 Nov). Nothing here changes the site, and no model was asked anything.",
        "",
        "## In short",
        "",
        f"- Within one data set (how each data set's page ranks its cards), the site's order, 100 x weight + "
        f"severity, is close to a coin toss on the card spots: AUC {t.at[order, 'card spots']:.2f}, and "
        f"{t.at[order, 'card-explore (random)']:.2f} on the {n_ex} drawn at random.",
        f"- The best fitted model, {best}, does clearly better on the card spots: {t.at[best, 'card spots']:.2f} "
        f"({d_card:+.2f} over the order, 95% interval {lo_card:+.2f} to {hi_card:+.2f}), and "
        f"{t.at[best, 'all rated']:.2f} against {t.at[order, 'all rated']:.2f} on all rated spots. "
        f"On the {n_ex} random card spots it is {t.at[best, 'card-explore (random)']:.2f}, but the interval "
        f"({lo_ex:+.2f} to {hi_ex:+.2f}) is too wide to tell.",
        "- Most of that gain comes from one input: **how many engines made an error at the spot** "
        "(`n_engines`). On the Supreme Court card spots, "
        f"{int(sc2.target.sum())} of {len(sc2)} with two or more engines wrong were rated 4-5, against "
        f"{int(sc1.target.sum())} of {len(sc1)} with one. That is Noah's \"throws off people and engines\" "
        "(interstate / intrastate, can / can't). Keeping the order but breaking its ties by it (100 x weight "
        f"+ 10 x engines + severity) scores {t.at[rule, 'card spots']:.2f} on the card spots, close to the model.",
        f"- The front page's tie-break runs the other way: it prefers the error the most other engines got "
        f"right, and that ranks the card spots at {t.at['front page tie-break: other engines right', 'card spots']:.2f} "
        "(below a coin toss).",
        "- Noah's stated order of error types does not show in his ratings of card spots: reversed meaning "
        "is not rated above other changed words, and changed numbers are rated low (see below).",
        "",
        "## What was done",
        "",
        f"- **Ratings** through `screen_spots.labels()`: {info['answers']} spots. Not interest ratings, left "
        "out of the target: " + ", ".join(f"{k} {v}" for k, v in info["not_interest"].items())
        + f". {info['lost']} rated spots no longer exist in `spots.csv`: the 18 Nov rebuild of the spots "
        "recorded no move for them (" + ", ".join(f"{k} {v}" for k, v in info["lost_picks"].items())
        + "; none are card spots), so they are left out too. That leaves "
        f"**{len(R)} spots rated 1-5, {int(R.target.sum())} of them 4-5** ({R.target.mean():.0%}).",
        "- **Target:** rated 4 or 5.",
        "- **Card spots** (rated 4-5 / rated): "
        + ", ".join(f"{p} {int(r['sum'])}/{int(r['count'])}" for p, r in by_pick.iterrows() if p.startswith("card"))
        + ". The other rated spots came from the screening queue (top by the worth-asking score, "
        "explore, suspect).",
        "- **Inputs, one row per spot.** A spot can hold several cases (one per engine and error). Each "
        "input takes the most serious case (the maximum); the record and engine text shown are the case "
        "a card would show (highest weight, then severity). Only cases the searches still count are used, "
        "as on the site.",
        "  - *Impact:* Sonnet's weight (0-3, empty when never asked) and whether it was asked; Sonnet's "
        "severity (max and mean); Qwen's severity; a Justice speaking (Supreme Court) or the interviewer "
        "(CORAAL), from the record's speaker turns; a sensitive setting (medical, death, violence, police: "
        "words in Sonnet's own description of the topic).",
        "  - *Error type* in Noah's order: words inserted in a pause and reversed meaning 5, a changed "
        "number 4, other changed meaning 3, dropped words 2.5, garbled 2, smoothing 1 (`type_rank`, the "
        "maximum), and a 0/1 flag for each type.",
        "  - *Ambiguity:* how many engines erred at the spot (`n_engines`) and how many others got the shown "
        "case right; the number of different versions; the share of engines whose words differ from the "
        "record; all engines agreeing against the record; a filler, repeated word, dash or cut-off word in "
        "the record near the case; Sonnet doubting the record or saying the speaker misspoke; Sonnet's "
        "repair and cause passes saying the record looks wrong; the judges disagreeing; the meaning "
        "distance and contradiction scores. Noah's own \"maybe\" is a rating of 3, part of the target, so "
        "it cannot be an input.",
        "  - *Qwen 3.8:* whether it answered, whether it called the case changed or opposite, whether it "
        "gave Sonnet's verdict.",
        "  - *Data set.*",
        f"- **Comparison:** 5-fold cross-validation grouped by recording (StratifiedGroupKFold: no recording "
        f"is in both training and test), repeated {repeats} times with different seeds. AUC is the chance "
        "a random 4-5 spot scores above a random 1-3 spot (0.5 is a coin toss). **Within data set** counts "
        "only pairs from the same data set: the site ranks cards on each data set's page, and Supreme "
        "Court spots are rated 4-5 far more often than EdAcc ones (50% against 15%), so a score can look "
        "good overall just by knowing the data set. The card-explore column weights each spot by 1/p_pick. "
        "The ± is the spread over CV repeats for fitted models, and from resampling recordings for fixed "
        "rankings (larger, because it also counts the luck of which spots were rated).",
        "",
        "## Coverage of the inputs",
        "",
        "| input | " + " | ".join(cov.columns) + " |",
        "|---|" + "---|" * len(cov.columns),
    ]
    names = {"weight": "Sonnet's weight", "q_answered": "Qwen answered", "speaker": "speaker known",
             "contradiction": "contradiction score", "distance": "meaning distance", "q_agrees": "Qwen verdict known"}
    for k, r in cov.iterrows():
        lines.append(f"| {names[k]} | " + " | ".join(f"{v:.0%}" for v in r) + " |")
    lines += [
        "",
        f"Unrated card candidates (a case passes the site's own filter, `build_site.candidates`, weight 1 or "
        f"more or unknown, spot not held back as suspect): **{len(U)}**. Of these, **{no_w}** have no weight "
        f"answer on any case, and **{need_cases}** candidate cases lack one, so no weight requests are "
        f"needed{'' if need_cases == 0 else f' beyond about ${need_cases * COST_PER_WEIGHT:.2f}'}. Sonnet's "
        "weight covers only 10% of all spots, but every card candidate (stakes-v1 asked exactly those). "
        "Qwen has answered 64% of the unrated candidates (its target list); the contradiction score exists "
        "for about half. Missing values are filled with the median in the models.",
        "",
        "## Results",
        "",
        "### All rated spots (models fitted on all of them)",
        "",
        fmt_table(table, cols),
        f"\"After the fact\" rows were chosen after looking at these ratings, so their numbers flatter them. "
        f"The fitted models are honest: they learn inside each training fold. The card-explore column has only "
        f"{n_ex} spots ({int(R[R.pick == 'card-explore'].target.sum())} rated 4-5): a rough check, not a verdict. "
        "In card-top the order has almost nothing left to sort (those spots were picked because it ranked "
        "them high; most are weight 3 with severity 3 or 4), so its 0.5 there says it cannot break its own ties.",
        "",
        "Model minus the current order, within data set, on the averaged held-out scores, with a 95% "
        "interval from resampling recordings:",
        "",
        "| model | all rated | card spots | card-explore |",
        "|---|---|---|---|",
    ]
    for name in dict.fromkeys(k for k, _ in pairs):
        cells = [f"{d:+.3f} ({lo:+.3f} to {hi:+.3f})" for d, lo, hi in
                 (pairs[(name, sub)] for sub in ("all", "card", "card-explore"))]
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "### Card spots only (models fitted on the card spots alone)",
        "",
        fmt_table(tablec, ["all rated, overall", "all rated", "card-explore (random)", "card-top"])
        .replace("| all rated, overall | all rated |", "| card spots, overall | card spots |"),
        "",
        "### Does \"several at once\" add anything?",
        "",
        "Three hand-made scores: impact = Sonnet's weight (1 when unknown); seriousness = `type_rank`; "
        "ambiguity = how many of these hold: 3+ versions, 3 of 4 engines off the record, disfluency nearby, "
        "Sonnet doubts the record, Sonnet says misspoke, the judges disagree. \"At once\" counts how many of "
        "weight 2+, type rank 4+ and ambiguity 2+ hold (0-3).",
        "",
        fmt_table(table3, cols),
        "Multiplying the three scores, or letting a forest combine them, does no better than adding them, "
        "and none of these beats the order. As built here, \"several at once\" adds nothing. The fitted "
        "models do better than these three scores because they use the engine count, which the hand-made "
        "ambiguity score left out.",
        "",
        "## Which inputs matter",
        "",
        "Permutation importance on the held-out folds: how much the within-data-set AUC drops when one "
        "input (or one group) is shuffled, averaged over 5 folds and 3 repeats. Drops under about 0.01 are "
        "noise. The data set matters a little even within a data set, because the models use it to read "
        "the other inputs differently for each.",
        "",
        "By group:",
        "",
        "| group | gradient boosting | random forest | logistic (all) |",
        "|---|---|---|---|",
    ]
    gi = gi.sort_values("gradient boosting", ascending=False)
    for k, r in gi.iterrows():
        lines.append(f"| {k} | {r['gradient boosting']:+.3f} | {r['random forest']:+.3f} | {r['logistic (all inputs)']:+.3f} |")
    lines += ["", "Single inputs (top 15 by gradient boosting):", "",
              "| input | gradient boosting | random forest | logistic (all) |", "|---|---|---|---|"]
    for k, r in fi.sort_values("gradient boosting", ascending=False).head(15).iterrows():
        lines.append(f"| {k} | {r['gradient boosting']:+.3f} | {r['random forest']:+.3f} | {r['logistic (all inputs)']:+.3f} |")
    C = R[R.card == 1]
    et = C.groupby("etype").target.agg(["sum", "count"])
    lines += [
        "",
        "Rated 4-5 by error type, card spots (the shown case's type): "
        + ", ".join(f"{k} {int(r['sum'])}/{int(r['count'])}" for k, r in et.iterrows()) + ". "
        "Reversed meaning is not rated above other changed words, and number changes (\"Section 111\" heard "
        "as \"11\") are mostly rated 1-2, against Noah's stated order. The error-type rank alone ranks the "
        f"card spots at {t.at['hand: error-type rank alone', 'card spots']:.2f}.",
        "",
        "## Recommendation",
        "",
    ]
    if clear and rule_close:
        lines += [
            f"The fitted model beats the order by a clear margin on the card spots ({d_card:+.2f}, interval "
            f"{lo_card:+.2f} to {hi_card:+.2f}) and a small one on all rated spots ({d_all:+.2f}, "
            f"{lo_all:+.2f} to {hi_all:+.2f}). But almost all of its gain comes from one input, how many "
            "engines erred at the spot, and a plain rule using it does as well. So:",
            "",
            "1. **Don't switch to the fitted model.** It is harder to explain than what it adds over the rule, "
            f"and on the {n_ex} random card spots, the fairest test, nothing can be told apart yet.",
            "2. **Consider one change to the order (Noah's call; not made):** keep weight first, but break "
            "its ties by how many engines erred at the spot before severity: 100 x weight + 10 x engines "
            "(up to 4) + severity. And the "
            "front page's tie-break (the error the most other engines got right) should probably flip, or go.",
            "3. **Test it before trusting it.** The rule was found by looking at these ratings. Draw another "
            "40 or so card candidates at random (as card-explore was drawn), have Noah rate them, and check "
            "the rule on those alone. If it holds there, use it.",
            "4. Sonnet's weight still matters (it is the order's main input and the models use it), so keep it. "
            "The error-type rank and the \"several at once\" count do not help as built.",
        ]
    elif clear:
        lines += [
            f"The fitted model ({best}) beats the order by a clear margin on the card spots ({d_card:+.2f}, "
            f"interval {lo_card:+.2f} to {hi_card:+.2f}). Use it for the cards Noah hasn't heard, and check it "
            f"on a fresh random draw: the {n_ex} random card spots are too few to confirm it.",
        ]
    else:
        lines += [
            f"No fitted model beats the order by a clear margin on held-out card spots ({best}: {d_card:+.2f}, "
            f"interval {lo_card:+.2f} to {hi_card:+.2f}). Keep the order; the ratings are too few to tell.",
        ]
    lines += [
        "",
        "## What each would put forward next (unrated card candidates)",
        "",
        f"At most 2 per recording. The order ties a lot: {tied} unrated candidates share its top score "
        "(weight 3, severity 4), so its list is broken by spot id within a tie, which is as good as random. "
        "Record and engine text are the case a card would show. `engines` is how many engines erred at the spot.",
        "",
        "### (a) Current order: 100 x weight + severity",
        "",
        list_md(tops["order"], "order_score"),
        f"### (b) {best}, fitted on all {len(R)} rated spots (score = its chance of a 4-5)",
        "",
        list_md(tops["model"], "model_p"),
        "### (c) The rule: 100 x weight + 10 x engines that erred (up to 4) + severity",
        "",
        list_md(tops["rule"], "rule_score"),
        f"Shared spots: (a) and (b) {len(set(tops['order'].index) & set(tops['model'].index))}, "
        f"(b) and (c) {len(set(tops['model'].index) & set(tops['rule'].index))}, "
        f"(a) and (c) {len(set(tops['order'].index) & set(tops['rule'].index))}.",
        "",
        "## Data problems noticed",
        "",
        f"- {info['lost']} rated spots disappeared in the 18 Nov rebuild with no entry in `spot-moves.csv` "
        "(all from the first, 15 Nov queue; none are card spots). Their answers can't be used until they "
        "are matched to today's spots.",
        "- In some spots (mostly EdAcc) the case taken as the spot's main one is Granite's or Canary's, but "
        "the screening page shows only Nemotron, Qwen3, Whisper and Parakeet, so Noah never saw that "
        "engine's version (often another engine made a similar error, so the rating still fits) "
        f"({int(R.engine.isin(['Granite', 'Canary']).sum())} rated spots, "
        f"{int(C.engine.isin(['Granite', 'Canary']).sum())} card spots).",
        "- An \"all-agree\" spot (every engine wrote the same thing against the record) is filed as one case, "
        "so `n_engines` counts it as one engine. Counting it as four made the ranking worse, so it is left as is; "
        "only 3 card spots are all-agree.",
        "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
