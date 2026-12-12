"""Which error spots should the website's cards feature? Third try (20 Nov 2026).

v2 (tools/card_model.py, findings/screening/card-model-v2.md) found that most of what a
fitted model learns from Noah's ratings is how many engines erred at the spot. Noah's
observations on v2 (findings/screening/card-model-log.md) add three ideas, built here as
inputs on top of v2's:

1. which engines erred: one 0/1 input per engine (Canary and Granite pooled), and "a
   language-model engine erred and Parakeet didn't" (Parakeet is the only engine without a
   language model in its decoder);
2. a mishearing or an opinion: whether the engine's words sound like the record's
   (Metaphone sound codes and spelling distance, as in tools/find_typos.py). A sound-alike
   swap is a mishearing; a fluent word that sounds different is the "opinionated" kind;
3. what the passage is about: the record's passage (about 60 words around the spot)
   embedded with the model used for meaning distance (tools/semantic_distance.py), and its
   similarity to six plain descriptions ("violence, weapons or crime" ...).

The comparison is v2's: 5-fold cross-validation grouped by recording, repeated, AUC counted
within each data set, on all rated spots, the 150 card spots, and the 40 drawn at random
(weighted 1/p_pick). Writes findings/screening/card-model-v3.md.

The 40 "card-test" spots (drawn 20 Nov, not yet rated) are never used here: not to fit, not
to choose inputs, not to look at. `--test` scores every ranking on them once they are rated:
it fits on all other rated spots and reports AUC on the card-test spots alone.

    python tools/card_model_v3.py                 # everything; writes the report
    python tools/card_model_v3.py --repeats 5     # quicker
    python tools/card_model_v3.py --topics        # rebuild spot-topics.csv (needs D:/ corpus)
    python tools/card_model_v3.py --topics-only   # just that, no report (tools/rebuild.py)
    python tools/card_model_v3.py --test          # the held-out check, once Noah has rated them

The passages come from the record's line-ups (needs the corpus on D:/); the six
similarities are saved in findings/screening/spot-topics.csv so the script runs on either
laptop. The passages and their embeddings are cached in findings/screening/cache/ (not in git).

Reads only; changes no ratings, no site file and asks no paid model anything.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
import warnings
from pathlib import Path

import jellyfish
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
import build_site  # noqa: E402  (read only)
import card_model as v2  # noqa: E402  (v2's inputs, scoring and helpers)

OUT = CAPSTONE / "findings" / "screening"
REPORT = OUT / "card-model-v3.md"
TEST_REPORT = OUT / "card-model-v3-test.md"
FEATURES_OUT = OUT / "card-features-v3.csv"
TOPICS_FILE = OUT / "spot-topics.csv"
CACHE = OUT / "cache"

MAIN = ["Qwen3", "Whisper", "Parakeet", "Nemotron"]      # the four the rating page shows
#: Engines with a language model in the decoder: all but Parakeet.
LM_ENGINES = {"Qwen3", "Whisper", "Nemotron", "Canary", "Granite"}
CARD_PICKS = ("card-shown", "card-top", "card-explore")
TEST_PICK = "card-test"
#: Every held-out random draw: card-test (20 Nov) and the blind batch's random spots (blind-random,
#: 20 Nov, rated with engine names hidden). Never fitted on; scored together by --test.
TEST_PICKS = ("card-test", "blind-random")

#: The plain descriptions a passage is compared with.
TOPICS = {
    "violence": "violence, weapons or crime",
    "ruling": "a court's ruling or legal stakes",
    "police": "police, arrest or prison",
    "hardship": "medical or personal hardship",
    "money": "money and business results",
    "small_talk": "everyday small talk",
}
TOPIC_COLS = [f"topic_{k}" for k in TOPICS]
#: Words either side of the spot's middle taken as its passage.
PASSAGE_WORDS = 30

GROUPS = {
    **v2.GROUPS,
    "engines": ["eng_Qwen3", "eng_Whisper", "eng_Parakeet", "eng_Nemotron", "eng_other", "lm_not_parakeet"],
    "mishearing/opinion": ["sub_any", "soundalike_share", "not_soundalike_any", "lm_opinion", "sound_dist_max"],
    "topic": TOPIC_COLS,
}
FEATURES = [f for fs in GROUPS.values() for f in fs]
V2_FEATURES = v2.FEATURES

ORDER = "site's order: 100 x weight + severity"
V2_RULE = "v2 rule: 100 x weight + 10 x engines + severity"


# ---------------------------------------------------------------------------
# Mishearing or opinion: do the engine's words sound like the record's?
# ---------------------------------------------------------------------------

_ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
         "sixteen seventeen eighteen nineteen").split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def say(n: int) -> str:
    """A whole number in words, so "15" and "fifty" can be compared by sound."""
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ("" if n % 10 == 0 else " " + _ONES[n % 10])
    if n < 1000:
        return _ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + say(n % 100))
    if n < 1_000_000:
        return say(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + say(n % 1000))
    return " ".join(_ONES[int(d)] for d in str(n))


def sound_words(text: str) -> list[str]:
    text = re.sub(r"\d+", lambda m: " " + say(int(m.group())) + " ", str(text).lower())
    text = text.replace("'", "").replace("\u2019", "")
    return re.sub(r"[^a-z\s]", " ", text).split()


def sound_compare(record: str, wrote: str) -> tuple[float, float]:
    """(sound distance, spelling distance), each 0-1, of the words that differ; NaN when one
    side is empty (dropped or added words, not a swap). Sound: Metaphone codes of the
    words run together, edit distance over the longer code. Spelling: the same on letters."""
    a, b = sound_words(record), sound_words(wrote)
    while a and b and a[0] == b[0]:
        a, b = a[1:], b[1:]
    while a and b and a[-1] == b[-1]:
        a, b = a[:-1], b[:-1]
    if not a or not b:
        return np.nan, np.nan
    ja, jb = "".join(a), "".join(b)
    ca, cb = jellyfish.metaphone(ja), jellyfish.metaphone(jb)
    sound = jellyfish.levenshtein_distance(ca, cb) / max(len(ca), len(cb), 1)
    spell = jellyfish.damerau_levenshtein_distance(ja, jb) / max(len(ja), len(jb))
    return sound, spell


def sound_alike(sound: float, spell: float) -> float:
    """A swap counts as a sound-alike (a mishearing) when at most half the sound code and at
    most half the letters differ: can/can't, intrastate/interstate, was/wasn't, fifteen/fifty.
    Set by reading examples of candidate cases, before looking at any rating."""
    if np.isnan(sound):
        return np.nan
    return float(sound <= 0.5 and spell <= 0.5)


# ---------------------------------------------------------------------------
# What the passage is about
# ---------------------------------------------------------------------------

def passages(f: pd.DataFrame, need: pd.Index) -> pd.Series:
    """About 60 words of the record around each needed spot's middle, from the line-ups."""
    import bisect

    import lineup
    out = {}
    for corpus in v2.CORPORA:
        jobs = {(j["term"], j["docket"]): j for j in lineup.recordings(corpus)}
        mine = f.loc[f.index.isin(need) & (f.corpus == corpus)]
        for (part, rec), g in mine.groupby(["part", "recording"]):
            job = jobs.get((part, rec))
            if job is None:
                continue
            lined = lineup.load(job)
            transcript = lined[next(iter(lined))][0]
            words = [w for turn in transcript.turns for w in turn.text.split()]
            times = lineup.reference_times(lined)
            for spot, r in g.iterrows():
                mid = (float(r.start) + float(r.end)) / 2
                i = min(max(bisect.bisect_left(times, mid) - 1, 0), len(words) - 1)
                out[spot] = " ".join(words[max(0, i - PASSAGE_WORDS): i + PASSAGE_WORDS])
        print(f"  passages: {corpus} done", flush=True)
    return pd.Series(out, dtype=str)


def embed(texts: list[str]) -> dict[str, np.ndarray]:
    """Sentence vectors from the meaning-distance model, cached by text in CACHE."""
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / "topic-embeddings.npz"
    key = lambda t: hashlib.sha1(t.encode("utf-8")).hexdigest()  # noqa: E731
    known = dict(np.load(path)) if path.exists() else {}
    todo = sorted({t for t in texts if key(t) not in known}, key=len)
    if todo:
        import semantic_distance   # sets the card hidden: the model runs on the processor
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(semantic_distance.MODEL_ID, device="cpu")
        print(f"  embedding {len(todo)} texts on the processor ({semantic_distance.MODEL_ID})", flush=True)
        vecs = model.encode(todo, prompt_name=semantic_distance.PROMPT, batch_size=32,
                            normalize_embeddings=True, show_progress_bar=False)
        known.update({key(t): v for t, v in zip(todo, vecs)})
        np.savez_compressed(path, **known)
    return {t: known[key(t)] for t in texts}


def build_topics(f: pd.DataFrame, cases_ctx: pd.Series) -> pd.DataFrame:
    """Each needed spot's similarity to the six descriptions, saved to spot-topics.csv.
    Needed: card candidates, rated spots and spots in the queue."""
    need = f.index[(f.candidate == 1) | (f.label != "") | (f.pick != "")]
    try:
        text = passages(f, need)
        source = pd.Series("passage", index=text.index)
    except (OSError, KeyError, ImportError) as e:   # no corpus on this laptop
        print(f"  no line-ups ({e}); using the record's words near the case")
        text, source = pd.Series(dtype=str), pd.Series(dtype=str)
    missing = need.difference(text.index)
    text = pd.concat([text, cases_ctx.reindex(missing).fillna("")])
    source = pd.concat([source, pd.Series("case context", index=missing)])
    text = text[text.str.strip() != ""]
    CACHE.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"spot": text.index, "passage": text.values}).to_csv(CACHE / "spot-passages.csv", index=False)
    vec = embed(list(text.values) + list(TOPICS.values()))
    P = np.vstack([vec[t] for t in text.values])
    D = np.vstack([vec[d] for d in TOPICS.values()])
    sims = pd.DataFrame(P @ D.T, index=text.index, columns=TOPIC_COLS).round(5)
    sims["source"] = source.reindex(sims.index)
    sims.index.name = "spot"
    sims.to_csv(TOPICS_FILE)
    return sims


# ---------------------------------------------------------------------------
# The new inputs, one row per spot
# ---------------------------------------------------------------------------

def live_cases(spots: pd.DataFrame, cases: pd.DataFrame) -> pd.DataFrame:
    """Each spot's cases the searches still count (all of them if none), as v2 uses them."""
    link = spots[["id", "cases"]].assign(case=spots.cases.str.split()).explode("case")[["id", "case"]]
    c = link.merge(cases, on="case", how="left")
    live = c[c.not_counted == ""]
    return pd.concat([live, c[~c.id.isin(live.id)]])


def new_inputs(spots: pd.DataFrame, cases: pd.DataFrame) -> pd.DataFrame:
    c = live_cases(spots, cases).copy()
    sd = [sound_compare(a, b) if k in ("meaning", "edits") else (np.nan, np.nan)
          for a, b, k in zip(c.record, c.engine_wrote, c.kind)]
    c["sound_dist"] = [x[0] for x in sd]
    c["spell_dist"] = [x[1] for x in sd]
    c["soundalike"] = [sound_alike(a, b) for a, b in sd]
    c["sub"] = c.sound_dist.notna().astype(int)
    c["not_soundalike"] = (c.soundalike == 0).astype(int)
    c["lm"] = c.engine.isin(LM_ENGINES).astype(int)
    c["lm_opinion_case"] = c.lm * c.not_soundalike
    c["main"] = c.engine.isin(MAIN).astype(int)
    c["weight_f"] = c.w_weight.fillna(build_site.UNKNOWN_WEIGHT)
    g = c.groupby("id")
    engines = g.engine.agg(lambda s: set(s))
    out = pd.DataFrame({
        **{f"eng_{e}": engines.map(lambda s, e=e: int(e in s)) for e in MAIN},
        "eng_other": engines.map(lambda s: int(bool(s & {"Canary", "Granite"}))),
        "lm_not_parakeet": engines.map(lambda s: int(bool(s & LM_ENGINES) and "Parakeet" not in s)),
        "sub_any": g["sub"].max(),
        "soundalike_share": g.soundalike.mean(),      # NaN when no swap at the spot
        "not_soundalike_any": g.not_soundalike.max(),
        "lm_opinion": g.lm_opinion_case.max(),
        "sound_dist_max": g.sound_dist.max(),
        "engines_list": engines.map(lambda s: ", ".join(sorted(s, key=lambda e: (e not in MAIN, e)))),
    })
    # The case a card would show, preferring the four engines the rating page shows (Noah
    # never heard Canary's or Granite's version), then highest weight, severity, type.
    best = c.sort_values(["main", "weight_f", "s_severity", "type_rank"], ascending=False).drop_duplicates("id")
    best = best.set_index("id")
    out["shown_case"] = best.case
    out["shown_engine"] = best.engine
    out["shown_kind"] = pd.Series(np.where(best.soundalike == 1, "sound-alike swap",
                                           np.where(best.soundalike == 0, "swap, not sound-alike",
                                                    "dropped or added words")), index=best.index)
    out["shown_record"] = best.record
    out["shown_wrote"] = best.engine_wrote
    out["shown_context"] = best.record_context.str.replace(r"[\[\]]", "", regex=True)
    out["main_case_other"] = best.engine.isin(["Canary", "Granite"]).astype(int)
    out.index.name = "spot"
    return out


def topic_inputs(f: pd.DataFrame, rebuild: bool) -> pd.DataFrame:
    if rebuild or not TOPICS_FILE.exists():
        sims = build_topics(f, f.shown_context)
    else:
        sims = pd.read_csv(TOPICS_FILE, index_col="spot")
    raw = sims[TOPIC_COLS].reindex(f.index)
    # Relative to the passage's own average over the six: "more about violence than about
    # the others", which removes how close a passage is to any description at all.
    rel = raw.sub(raw.mean(axis=1), axis=0)
    has = raw.notna().all(axis=1)
    rel["top_topic"] = raw[has].idxmax(axis=1).str.replace("topic_", "", regex=False).reindex(f.index)
    rel["topic_source"] = sims.source.reindex(f.index)
    return rel


def ratings(f: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    f, info = v2.with_ratings(f)
    # v2 counts every pick starting "card" as a card spot; the test draw must not be one.
    f["card"] = f.pick.isin(CARD_PICKS).astype(int)
    f["test"] = f.pick.isin(TEST_PICKS).astype(int)
    return f, info


# ---------------------------------------------------------------------------
# Models and scoring
# ---------------------------------------------------------------------------

def parakeet_only(t: pd.DataFrame) -> pd.Series:
    return ((t.eng_Parakeet == 1) & (t.n_engines == 1)).astype(int)


def rule_v3(t: pd.DataFrame) -> pd.Series:
    """Found after looking at these ratings (see the report): v2's rule, but a spot where
    Parakeet alone erred counts no engines (minus 10)."""
    return v2.rule_score(t) - 10 * parakeet_only(t)


#: Tried before the ratings were looked at, as the direct form of "opinion, not mishearing".
LM_RULE = "tried first: v2 rule + 5 if a language-model engine wrote a non-sound-alike word"
V3_RULE = "v3 rule (after the fact): v2 rule, but Parakeet alone counts no engines"


def models(seed: int) -> dict:
    return {
        "v2 gradient boosting": (V2_FEATURES, make_pipeline(SimpleImputer(strategy="median"), GradientBoostingClassifier(
            n_estimators=150, max_depth=2, learning_rate=0.05, subsample=0.8, random_state=seed))),
        "v3 logistic": (FEATURES, make_pipeline(
            SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=0.1, max_iter=3000))),
        "v3 random forest": (FEATURES, make_pipeline(SimpleImputer(strategy="median"), RandomForestClassifier(
            n_estimators=400, min_samples_leaf=5, max_features="sqrt", random_state=seed, n_jobs=-1))),
        "v3 gradient boosting": (FEATURES, make_pipeline(SimpleImputer(strategy="median"), GradientBoostingClassifier(
            n_estimators=150, max_depth=2, learning_rate=0.05, subsample=0.8, random_state=seed))),
    }


IMPORTANCE_MODELS = ("v3 gradient boosting", "v3 random forest", "v3 logistic")


def cross_validate(R: pd.DataFrame, repeats: int, importance: int = 0) -> tuple[dict, dict, dict]:
    """v2's cross-validation (5 folds grouped by recording, `repeats` seeds), for the v3
    models; the first `importance` repeats also shuffle each input and each group of inputs
    in the held-out fold and record the drop in within-data-set AUC."""
    y, groups, corpus = R.target.values, R.recording.values, R.corpus.values
    oof, imp, gimp = {}, {}, {}
    for rep in range(repeats):
        cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=1000 + rep)
        made = models(rep)
        for name in made:
            oof.setdefault(name, []).append(np.full(len(R), np.nan))
        for tr, te in cv.split(R, y, groups):
            for name, (cols, model) in models(rep).items():
                X = R[cols].astype(float)
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    model.fit(X.iloc[tr], y[tr])
                    p = model.predict_proba(X.iloc[te])[:, 1]
                oof[name][-1][te] = p
                if rep < importance and name in IMPORTANCE_MODELS:
                    base = v2.auc_within(y[te], p, corpus[te])
                    rng = np.random.default_rng(rep)
                    todo = ((imp, {c: [c] for c in cols}),
                            (gimp, {g: [c for c in fs if c in cols] for g, fs in GROUPS.items()}))
                    for target, sets in todo:
                        for key, cs in sets.items():
                            drops = []
                            for _ in range(3):
                                Xp = X.iloc[te].copy()
                                Xp[cs] = Xp[cs].values[rng.permutation(len(te))]
                                with warnings.catch_warnings():
                                    warnings.simplefilter("ignore")
                                    drops.append(base - v2.auc_within(y[te], model.predict_proba(Xp)[:, 1], corpus[te]))
                            target.setdefault(name, {}).setdefault(key, []).append(np.mean(drops))
        print(f"  repeat {rep + 1} of {repeats}", flush=True)
    return oof, imp, gimp


def masks(R: pd.DataFrame) -> dict:
    return {"all": np.ones(len(R), bool), "card": R.card.values == 1,
            "card-explore": (R.pick == "card-explore").values, "card-top": (R.pick == "card-top").values}


# v2's scoring helpers read v2.masks; point them at v3's card definition.
v2.masks = masks


def paired(R, a, b, sub, n=1000):
    return v2.paired(R, a, b, sub, n)


def mean_rank(runs: list[np.ndarray]) -> np.ndarray:
    return np.nanmean(np.vstack([pd.Series(r).rank().values for r in runs]), axis=0)


# ---------------------------------------------------------------------------
# Plain tables for Noah's observations
# ---------------------------------------------------------------------------

def share_table(R: pd.DataFrame, by: pd.Series, order: list[str] | None = None,
                rate: pd.Series | None = None) -> str:
    """Rated 4-5 / rated, per data set, and against what the data sets' own rates predict
    (`rate`: 4-5 share per data set; by default that of R itself)."""
    rate = R.groupby("corpus").target.mean() if rate is None else rate
    t = pd.DataFrame({"by": by.values, "corpus": R.corpus.values, "y": R.target.values}, index=R.index)
    t["expect"] = t.corpus.map(rate)
    rows = order or sorted(t.by.dropna().unique())
    s = ("| | Supreme Court | EdAcc | CORAAL | all | expected from data sets |\n"
         "|---|---|---|---|---|---|\n")
    for k in rows:
        g = t[t.by == k]
        if g.empty:
            continue
        cells = []
        for c in ("scotus", "edacc", "coraal"):
            h = g[g.corpus == c]
            cells.append(f"{int(h.y.sum())}/{len(h)}" if len(h) else "-")
        s += (f"| {k} | " + " | ".join(cells) + f" | {int(g.y.sum())}/{len(g)} ({g.y.mean():.0%}) | "
              f"{g.expect.sum():.1f} ({g.expect.mean():.0%}) |\n")
    return s


def engine_set(R: pd.DataFrame) -> pd.Series:
    def name(r):
        on = [e for e in MAIN if r[f"eng_{e}"] == 1] + (["Canary/Granite"] if r.eng_other == 1 else [])
        if len(on) == 1:
            return f"{on[0]} only"
        if len(on) == 0:
            return "none"
        return "two or more engines"
    return R.apply(name, axis=1)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def build(rebuild_topics: bool) -> tuple[pd.DataFrame, dict]:
    spots = pd.read_csv(v2.SPOTS, dtype=str, keep_default_na=False)
    spots = spots[spots.corpus.isin(v2.CORPORA)]
    print(f"spots: {len(spots)}", flush=True)
    cases = v2.case_table()
    who = v2.speakers(spots, False)
    f = v2.spot_rows(spots, cases, who)
    f = f.join(new_inputs(spots, cases))
    f, info = ratings(f)
    f = f.join(topic_inputs(f, rebuild_topics))
    f["spot_id"] = f.index
    f["order_score"] = f.order_score.astype(float)
    f["rule_v2"] = v2.rule_score(f)
    f["rule_v3"] = rule_v3(f)
    keep = [c for c in f.columns if not c.startswith("text_") and c not in
            ("s_reason", "record", "engine_wrote", "spot_id", "shown_record", "shown_wrote", "shown_context")]
    f.to_csv(FEATURES_OUT, columns=keep)
    return f, info


def fixed_rankings(R: pd.DataFrame) -> dict:
    return {ORDER: R.order_score.values,
            V2_RULE: R.rule_v2.values,
            "engines that erred here (alone)": R.n_engines.clip(upper=4).values.astype(float),
            LM_RULE: (R.rule_v2 + 5 * R.lm_opinion.fillna(0)).values,
            V3_RULE: R.rule_v3.values}


def test_mode(f: pd.DataFrame, seeds: int = 5) -> int:
    """Score every ranking once on the card-test spots, fitted on all other rated spots."""
    T = f[(f.test == 1)]
    rated = T[T.interest.between(1, 5)]
    if rated.empty:
        print(f"card-test: 0 of {len(T)} rated, not yet rated. Nothing to score.")
        return 0
    if len(rated) < len(T):
        print(f"card-test: only {len(rated)} of {len(T)} rated (or marked bug/inaudible); scoring what there is. "
              "Score again once all are rated.")
    R = f[f.interest.between(1, 5) & (f.test == 0)].copy()
    R["target"] = (R.interest >= 4).astype(int)
    rated = rated.copy()
    rated["target"] = (rated.interest >= 4).astype(int)
    scores = {k: v for k, v in fixed_rankings(rated).items()}
    for name in models(0):
        ps = []
        for s in range(seeds):
            cols, m = models(s)[name]
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                m.fit(R[cols].astype(float), R.target.values)
                ps.append(m.predict_proba(rated[cols].astype(float))[:, 1])
        scores[name] = np.mean(ps, axis=0)
    y, corpus, w = rated.target.values, rated.corpus.values, 1 / rated.p_pick.values
    recs = rated.recording.values
    uniq = np.unique(recs)
    rng = np.random.default_rng(3)
    boots = [np.concatenate([np.flatnonzero(recs == r) for r in rng.choice(uniq, len(uniq))]) for _ in range(1000)]
    lines = [f"# Card model: the held-out test (card-test spots)", "",
             f"{len(rated)} of {len(T)} card-test spots rated 1-5, {int(y.sum())} of them 4-5. Fitted models "
             f"were fitted on the other {len(R)} rated spots ({seeds} seeds averaged). AUC within data set, "
             "weighted by 1/p_pick; 95% interval from resampling recordings.", "",
             "| ranking | AUC within data set | 95% interval | AUC overall |", "|---|---|---|---|"]
    for name, s in scores.items():
        a = v2.auc_within(y, s, corpus, w)
        b = [v2.auc_within(y[i], s[i], corpus[i], w[i]) for i in boots]
        lines.append(f"| {name} | {a:.3f} | {np.nanpercentile(b, 2.5):.3f} to {np.nanpercentile(b, 97.5):.3f} | "
                     f"{v2.auc(y, s, w):.3f} |")
    text = "\n".join(lines) + "\n"
    print(text)
    TEST_REPORT.write_text(text, encoding="utf-8")
    print(f"wrote {TEST_REPORT}")
    return 0


def reasons(final_models: tuple, R: pd.DataFrame, U: pd.DataFrame) -> pd.DataFrame:
    """For each spot, how much each input group lifts it: its chance with the group set to
    the rated spots' typical (median) values, taken from its real chance. The data set is
    left out: each data set's page ranks only its own cards."""
    cols, model = final_models
    X = U[cols].astype(float)
    base = model.predict_proba(X)[:, 1]
    med = R[cols].astype(float).median()
    drops = {}
    for g, fs in GROUPS.items():
        if g == "data set":
            continue
        Xg = X.copy()
        for c in fs:
            if c in cols:
                Xg[c] = med[c]
        drops[g] = base - model.predict_proba(Xg)[:, 1]
    return pd.DataFrame(drops, index=U.index)


def describe_reason(r: pd.Series, d: pd.Series) -> str:
    """Plain words for the (up to three) groups that lift this spot most."""
    words = []
    for g in d.sort_values(ascending=False).index[:3]:
        if d[g] < 0.02:
            break
        if g == "ambiguity":
            words.append(f"{r.n_engines:.0f} engines erred" if r.n_engines >= 2 else "ambiguity inputs")
        elif g == "engines":
            words.append(f"which engines ({r.engines_list})")
        elif g == "mishearing/opinion":
            words.append("kind of swap")
        elif g == "topic":
            words.append(f"passage topic (closest: {str(r.top_topic).replace('_', ' ')})")
        elif g == "impact":
            words.append(f"weight {r.weight:.0f}, severity {r.severity:.0f}")
        elif g == "error type":
            words.append(f"error type ({r.etype})")
        else:
            words.append(g)
        words[-1] += f" +{d[g]:.2f}"
    return "; ".join(words) or "-"


ABLATIONS = {
    "v3 random forest, all inputs": None,
    "without topic": ["topic"],
    "without topic and mishearing/opinion (= v2 inputs + engines)": ["topic", "mishearing/opinion"],
    "v2's inputs only": ["topic", "mishearing/opinion", "engines"],
}


def ablation(R: pd.DataFrame, repeats: int = 8) -> pd.DataFrame:
    """The v3 random forest with groups of new inputs taken out, same cross-validation."""
    y, card = R.target.values, R.card.values == 1
    rows = []
    for name, drop in ABLATIONS.items():
        cols = [c for c in FEATURES if not drop or not any(c in GROUPS[g] for g in drop)]
        a, c = [], []
        for rep in range(repeats):
            oof = np.full(len(R), np.nan)
            cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=1000 + rep)
            for tr, te in cv.split(R, y, R.recording.values):
                m = models(rep)["v3 random forest"][1]
                X = R[cols].astype(float)
                m.fit(X.iloc[tr], y[tr])
                oof[te] = m.predict_proba(X.iloc[te])[:, 1]
            a.append(v2.auc_within(y, oof, R.corpus.values))
            c.append(v2.auc_within(y[card], oof[card], R.corpus.values[card]))
        rows.append({"model": name, "inputs": len(cols), "all": np.mean(a), "all sd": np.std(a),
                     "card": np.mean(c), "card sd": np.std(c)})
        print(f"  ablation: {name} done", flush=True)
    return pd.DataFrame(rows)


def imp_table(d: dict) -> pd.DataFrame:
    return pd.DataFrame({m: {k: np.mean(v) for k, v in vals.items()} for m, vals in d.items()})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repeats", type=int, default=20, help="repeats of the 5-fold CV (default 20)")
    ap.add_argument("--topics", action="store_true", help="rebuild spot-topics.csv from the line-ups")
    ap.add_argument("--test", action="store_true", help="score every ranking on the rated card-test spots")
    ap.add_argument("--reuse", action="store_true",
                    help="reuse the last cross-validation (cache/v3-cv.pkl) and only rewrite the report")
    # The site needs only the topic similarities of new spots (card_scores.py reads them);
    # the report is research. tools/rebuild.py runs this (23 Nov 2026).
    ap.add_argument("--topics-only", action="store_true", help="rebuild spot-topics.csv and stop, without the report")
    a = ap.parse_args()

    f, info = build(a.topics or a.topics_only)
    if a.topics_only:
        print(f"spot-topics.csv rebuilt: {len(f):,} spots")
        return 0
    if a.test:
        return test_mode(f)

    # The card-test spots are never in R or U, rated or not.
    R = f[f.interest.between(1, 5) & (f.test == 0)].copy()
    R["target"] = (R.interest >= 4).astype(int)
    U = f[(f.label == "") & (f.candidate == 1) & (f.suspect == "") & (f.test == 0)].copy()
    n_test = int(f.test.sum())
    n_test_rated = int((f.test.eq(1) & f.interest.between(1, 5)).sum())
    R = R.reset_index().set_index("spot", drop=False)
    C = R[R.card == 1]
    fixed = fixed_rankings(R)

    import pickle
    saved = CACHE / "v3-cv.pkl"
    if a.reuse and saved.exists():
        cv = pickle.loads(saved.read_bytes())
        print(f"reusing the cross-validation from {saved} ({cv['repeats']} repeats)")
    else:
        print(f"cross-validating on {len(R)} rated spots ({R.target.sum()} rated 4-5), {a.repeats} repeats", flush=True)
        oof, imp, gimp = cross_validate(R, a.repeats, importance=min(3, a.repeats))
        oofc, _, _ = cross_validate(C, a.repeats)
        cv = {"oof": oof, "imp": imp, "gimp": gimp, "oofc": oofc, "repeats": a.repeats, "spots": list(R.index)}
        CACHE.mkdir(parents=True, exist_ok=True)
        saved.write_bytes(pickle.dumps(cv))
    assert cv["spots"] == list(R.index), "the rated spots changed since the saved run; run without --reuse"
    oof = cv["oof"]
    table = v2.subset_aucs(R, oof, fixed)
    print(table.round(3).to_string())
    tablec = v2.subset_aucs(C, cv["oofc"], {ORDER: C.order_score.values, V2_RULE: C.rule_v2.values})

    means = {name: mean_rank(runs) for name, runs in oof.items()}
    pairs = {}
    for name in ("v3 logistic", "v3 random forest", "v3 gradient boosting"):
        for base_name, base in ((ORDER, R.order_score.values), (V2_RULE, R.rule_v2.values),
                                ("v2 gradient boosting", means["v2 gradient boosting"])):
            for sub in ("all", "card", "card-explore"):
                pairs[(name, base_name, sub)] = paired(R, base, means[name], sub)
    for sub in ("all", "card", "card-explore"):
        pairs[(V3_RULE, V2_RULE, sub)] = paired(R, R.rule_v2.values, R.rule_v3.values, sub)
        pairs[("v2 gradient boosting", ORDER, sub)] = paired(R, R.order_score.values,
                                                             means["v2 gradient boosting"], sub)
    fi, gi = imp_table(cv["imp"]), imp_table(cv["gimp"])
    abl = ablation(R)

    t = table.set_index("ranking")
    best = max(["v3 logistic", "v3 random forest", "v3 gradient boosting"], key=lambda k: t.at[k, "card spots"])
    cols = models(0)[best][0]
    finals = [models(s)[best][1] for s in range(5)]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for m in finals:
            m.fit(R[cols].astype(float), R.target.values)
        U["model_p"] = np.mean([m.predict_proba(U[cols].astype(float))[:, 1] for m in finals], axis=0)
        D = sum(reasons((cols, m), R, U) for m in finals) / len(finals)
    tops = {"all": v2.top_list(U, "model_p")}
    for c in ("edacc", "coraal"):
        tops[c] = v2.top_list(U[U.corpus == c], "model_p", n=5)
    why = {s: describe_reason(U.loc[s], D.loc[s]) for T in tops.values() for s in T.index}

    write_report(R, U, info, table, tablec, pairs, fi, gi, best, tops, why, cv["repeats"], n_test, n_test_rated,
                 abl)
    print(f"wrote {REPORT}\n      {FEATURES_OUT}")
    return 0


def fmt_pair(p) -> str:
    d, lo, hi = p
    return f"{d:+.3f} ({lo:+.3f} to {hi:+.3f})"


def flag_rows(R: pd.DataFrame, flags: list[tuple[str, str]], rate: pd.Series) -> list[str]:
    out = ["| | Supreme Court | EdAcc | CORAAL | all | expected from data sets | AUC within data set, alone |",
           "|---|---|---|---|---|---|---|"]
    for col, label in flags:
        part = share_table(R, R[col].map({1: "yes", 0: "no"}), ["yes"], rate).splitlines()[2]
        a = v2.auc_within(R.target.values, R[col].values.astype(float), R.corpus.values)
        out.append(part.replace("| yes |", f"| {label} |") + f" {a:.2f} |")
    return out


def top_rows(T: pd.DataFrame, why: dict) -> list[str]:
    out = ["| # | spot | data set | recording | at (s) | engines that erred | shown | kind | weight | sev. | "
           "score | record | engine wrote | why |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, (spot, r) in enumerate(T.iterrows(), 1):
        w = "?" if pd.isna(r.weight) else f"{r.weight:.0f}"
        out.append(f"| {k} | {spot} | {r.corpus} | {r.recording} | {float(r.start):.1f} | {r.engines_list} | "
                   f"{r.shown_engine} | {r.shown_kind} | {w} | {r.severity:.0f} | {r.model_p:.2f} | "
                   f"{v2.short(r.shown_record, 40)} | {v2.short(r.shown_wrote, 40)} | {why[spot]} |")
    return out


def write_report(R, U, info, table, tablec, pairs, fi, gi, best, tops, why, repeats, n_test,
                 n_test_rated, abl) -> None:
    cols = [c for c, _, _ in v2.COLUMNS]
    t = table.set_index("ranking")
    want = [ORDER, V2_RULE, "engines that erred here (alone)", "v2 gradient boosting", "v3 logistic",
            "v3 random forest", "v3 gradient boosting", LM_RULE, V3_RULE]
    table = t.loc[want].reset_index()
    C = R[R.card == 1]
    n_ex = int((R.pick == "card-explore").sum())
    other = R[R.engine.isin(["Canary", "Granite"])]
    other_v3 = R[R.shown_engine.isin(["Canary", "Granite"])]
    rate = R.groupby("corpus").target.mean()
    rate_c = C.groupby("corpus").target.mean()
    ENGINE_ROWS = ["Qwen3 only", "Whisper only", "Nemotron only", "Parakeet only", "Canary/Granite only",
                   "two or more engines"]

    L = [
        "# Ranking the website's cards, third try (20 Nov 2026)",
        "",
        "Script: `tools/card_model_v3.py` (builds on `tools/card_model.py`, v2). Inputs for every spot: "
        "`findings/screening/card-features-v3.csv` (not in git, rebuilt by the script); the passage-topic "
        "similarities: `findings/screening/spot-topics.csv`. Earlier tries: `card-model-v2.md`, `card-model.md`; "
        "the thread: `card-model-log.md`. Nothing here changes the site, and no paid model was asked anything.",
        "",
        f"**The held-out test.** The {n_test} `card-test` spots are left out of everything below (fitting, choosing "
        f"inputs, every table, the lists at the end), rated or not ({n_test_rated} of {n_test} were rated when this "
        "ran; Noah was rating them at the time). They are **not scored here**. Once all are rated, "
        "`python tools/card_model_v3.py --test` scores every ranking here on them once, fitted on all the other "
        "rated spots, and writes `card-model-v3-test.md`.",
        "",
        "## In short",
        "",
    ]
    L += short_summary(R, C, t, pairs, gi, best, rate, rate_c)
    L += [
        "",
        "## What was done",
        "",
        f"- **Ratings** as in v2, through `screen_spots.labels()`: **{len(R)} spots rated 1-5, "
        f"{int(R.target.sum())} of them 4-5**; {len(C)} card spots (card-shown, card-top, card-explore). "
        "Same target (rated 4-5), same cross-validation (5 folds grouped by recording, "
        f"{repeats} repeats), AUC counted within each data set, card-explore weighted by 1/p_pick.",
        "- **v2's inputs, unchanged**, plus three new groups:",
        "  - *Engines:* one 0/1 input per engine with a counted case at the spot (Qwen3, Whisper, Parakeet, "
        "Nemotron; Canary and Granite pooled as one), and \"a language-model engine erred and Parakeet "
        "didn't\". Every engine but Parakeet has a language model in its decoder.",
        "  - *Mishearing or opinion:* for each case where the engine wrote other words in place of the "
        "record's (a swap, not dropped or added words), the words that differ are compared by sound "
        "(Metaphone codes of the words run together, as in `tools/find_typos.py`; digits read out as words) "
        "and by spelling, each as a share of the longer code. A swap is **sound-alike** (a mishearing) when at "
        "most half the sound code and half the letters differ: can / can't, intrastate / interstate, was / "
        "wasn't, fifteen / fifty. A swap that fails this is the \"opinion\" kind: nearly / not, about / not, "
        "gonna / won't, original / appellate. The line was set by reading examples of candidate cases, before "
        "looking at any rating. Per spot: whether there is a swap at all, the share of swaps that sound alike, "
        "whether any does not, whether a language-model engine wrote one that does not (`lm_opinion`), and "
        "the largest sound distance.",
        f"  - *Topic:* the record's passage, {2 * PASSAGE_WORDS} words around the spot's middle from the "
        "line-ups, embedded with EmbeddingGemma-300m (the meaning-distance model, `tools/semantic_distance.py`, "
        "its STS prompt, on the processor), and its cosine similarity to six descriptions: "
        + "; ".join(f"\"{d}\"" for d in TOPICS.values())
        + ". Each is taken relative to the passage's average over the six (\"more about this than the "
        "others\"). Six numbers, not the raw 768, which would overfit about 430 ratings. Spot checks by eye: "
        "the passages most like \"violence\" are about fights, guns and riots; most like \"small talk\", "
        "friends chatting.",
        f"- **Canary and Granite.** The rating page shows only the four main engines, so Noah never saw "
        f"Canary's or Granite's version. In v2 the case a card would show was Canary's or Granite's in "
        f"{len(other)} rated spots. v3 picks the shown case from the four main engines whenever the spot has "
        f"one, which leaves **{len(other_v3)} rated spots** ({', '.join(f'{k} {v}' for k, v in other_v3.corpus.value_counts().items())}) "
        "whose only counted cases are Canary's or Granite's. They stay in, flagged by `eng_other`, so the "
        f"models can treat them apart; {int(other_v3.target.sum())} of them were rated 4-5.",
        "",
        "## Results",
        "",
        "### All rated spots (models fitted on all of them)",
        "",
        v2.fmt_table(table, cols),
        "\"Engines alone\" and the rules were found by looking at these ratings (the v3 rule after this run's "
        "tables), so their numbers flatter them until the card-test check. The fitted models are honest: they "
        f"learn inside each training fold. The card-explore column has only {n_ex} spots: a rough check, not a "
        "verdict. \"Tried first\" is the rule written before looking, the direct form of Noah's "
        "mishearing-or-opinion idea.",
        "",
        "Differences within data set, on the averaged held-out scores, with a 95% interval from resampling "
        "recordings:",
        "",
        "| comparison | all rated | card spots | card-explore |",
        "|---|---|---|---|",
    ]
    for (name, base, sub) in [k for k in pairs if k[2] == "all"]:
        L.append(f"| {name} minus {base} | " + " | ".join(fmt_pair(pairs[(name, base, s)]) for s in
                                                       ("all", "card", "card-explore")) + " |")
    L += [
        "",
        f"### Card spots only (models fitted on the {len(C)} rated card spots alone)",
        "",
        v2.fmt_table(tablec, ["all rated, overall", "all rated", "card-explore (random)", "card-top"])
        .replace("| all rated, overall | all rated |", "| card spots, overall | card spots |"),
        "",
        "## Which inputs matter",
        "",
        "Permutation importance on the held-out folds: the drop in within-data-set AUC when one input (or "
        "group) is shuffled, averaged over 5 folds x 3 repeats x 3 shuffles. Drops under about 0.01 are noise. "
        "Inputs that carry the same thing share the credit (shuffling one leaves the other), so a group can "
        "matter more than any of its inputs.",
        "",
        "By group:",
        "",
        "| group | v3 gradient boosting | v3 random forest | v3 logistic |",
        "|---|---|---|---|",
    ]
    for k, r in gi.sort_values(best, ascending=False).iterrows():
        L.append(f"| {k} | {r['v3 gradient boosting']:+.3f} | {r['v3 random forest']:+.3f} | {r['v3 logistic']:+.3f} |")
    L += ["", f"Single inputs (top 15 by {best}, and every new input):", "",
          "| input | v3 gradient boosting | v3 random forest | v3 logistic |", "|---|---|---|---|"]
    new = set(GROUPS["engines"] + GROUPS["mishearing/opinion"] + GROUPS["topic"])
    fs = fi.sort_values(best, ascending=False)
    for k in list(fs.head(15).index) + [k for k in fs.index[15:] if k in new]:
        r = fs.loc[k]
        L.append(f"| {k}{' (new)' if k in new else ''} | {r['v3 gradient boosting']:+.3f} | "
                 f"{r['v3 random forest']:+.3f} | {r['v3 logistic']:+.3f} |")

    L += [
        "",
        "**Taking groups out.** Permutation importance can credit a group that only stands in for another "
        "input: the topic group mostly separates court talk from conversation, which is the data set over "
        "again. So the v3 random forest was also cross-validated with groups removed (8 repeats, AUC within "
        "data set):",
        "",
        "| v3 random forest | inputs | all rated | card spots |",
        "|---|---|---|---|",
    ]
    for _, r in abl.iterrows():
        L.append(f"| {r.model} | {r.inputs} | {r['all']:.3f} ± {r['all sd']:.3f} | {r.card:.3f} ± {r['card sd']:.3f} |")
    L += [
        "",
        "Taking the topic and mishearing groups out costs nothing on all rated spots; the engines group is "
        "what adds over v2's inputs there. On the card spots the differences are inside the spread.",
    ]

    # --- Noah's observations, checked directly --------------------------------------------
    one = R[R.n_engines == 1]
    top_share = {e: (one[one[f"eng_{e}"] == 1].pick == "top").mean() for e in ("Qwen3", "Parakeet")}
    L += [
        "",
        "## Noah's observations, checked directly",
        "",
        "Rated 4-5 out of rated, per data set. *Expected* is what the data sets' own 4-5 rates predict for "
        "the same spots (Supreme Court spots are rated 4-5 far more often), so a row well above its "
        "expectation is rated higher than its data sets explain, and well below, lower.",
        "",
        "### Which engine erred",
        "",
        "All rated spots:",
        "",
        share_table(R, engine_set(R), ENGINE_ROWS, rate),
        "Card spots only (expected from the card spots' own rates):",
        "",
        share_table(C, engine_set(C), ENGINE_ROWS, rate_c),
        f"A caution on the Qwen3 row: {top_share['Qwen3']:.0%} of the rated spots where Qwen3 alone erred came "
        f"from the first screening queue (`top`, picked by the worth-asking score), against "
        f"{top_share['Parakeet']:.0%} of Parakeet's, and many of those are spots where Noah noted the record "
        "itself looks wrong. On the card spots, where all engines were picked the same way, Qwen3 alone is "
        "not rated above its data sets.",
        "",
        "Each engine's flag (it erred here, alone or with others), and a language-model engine without Parakeet, "
        "all rated spots:",
        "",
    ]
    L += flag_rows(R, [(f"eng_{e}", e) for e in MAIN] + [("eng_other", "Canary/Granite"),
                                                        ("lm_not_parakeet", "LM engine erred, Parakeet didn't")], rate)
    sw = R[R.shown_kind != "dropped or added words"]
    lab = sw.shown_engine.where(sw.shown_engine.isin(MAIN), "Canary/Granite") + ", " + \
        sw.shown_kind.map({"sound-alike swap": "sound-alike", "swap, not sound-alike": "not sound-alike"})
    single = R[R.n_engines == 1]
    single = single[single.shown_kind != "dropped or added words"]
    lab1 = single.shown_engine + " alone, " + \
        single.shown_kind.map({"sound-alike swap": "sound-alike", "swap, not sound-alike": "not sound-alike"})
    L += [
        "",
        "### Mishearing or opinion",
        "",
        "The case a card would show, all rated spots:",
        "",
        share_table(R, R.shown_kind, ["sound-alike swap", "swap, not sound-alike", "dropped or added words"], rate),
        "Card spots only:",
        "",
        share_table(C, C.shown_kind, ["sound-alike swap", "swap, not sound-alike", "dropped or added words"], rate_c),
        "By the engine of the case a card would show (swaps only, all rated spots):",
        "",
        share_table(sw, lab, [f"{e}, {k}" for e in MAIN + ["Canary/Granite"] for k in ("sound-alike", "not sound-alike")],
                    rate),
        "Spots where one engine alone erred (swaps only), so the count of engines is the same in every row:",
        "",
        share_table(single, lab1, [f"{e} alone, {k}" for e in MAIN for k in ("sound-alike", "not sound-alike")], rate),
        "Spot level, all rated spots:",
        "",
    ]
    L += flag_rows(R, [("not_soundalike_any", "some swap not sound-alike"),
                       ("lm_opinion", "an LM engine's swap, not sound-alike")], rate)
    a = v2.auc_within(R.target.values, -R.soundalike_share.fillna(R.soundalike_share.median()).values, R.corpus.values)
    L += ["", f"Share of swaps that sound alike, lowest first, as a ranking on its own: AUC {a:.2f} within data set.", ""]

    # --- topic ---
    exp = R.corpus.map(rate)
    L += [
        "### What the passage is about",
        "",
        "By the description the passage is closest to, all rated spots:",
        "",
        share_table(R, R.top_topic, list(TOPICS), rate),
        "By the passage's similarity to each description (relative to its average over the six), the top "
        "quarter of rated spots against the rest, and each similarity as a ranking on its own:",
        "",
        "| description | top quarter: 4-5 / rated | expected | the rest | expected | AUC within data set, alone |",
        "|---|---|---|---|---|---|",
    ]
    for k, d in TOPICS.items():
        col = f"topic_{k}"
        q = R[col] >= R[col].quantile(0.75)
        a = v2.auc_within(R.target.values, R[col].fillna(R[col].median()).values, R.corpus.values)
        L.append(f"| {d} | {int(R.target[q].sum())}/{int(q.sum())} ({R.target[q].mean():.0%}) | "
                 f"{exp[q].mean():.0%} | {int(R.target[~q].sum())}/{int((~q).sum())} ({R.target[~q].mean():.0%}) | "
                 f"{exp[~q].mean():.0%} | {a:.2f} |")
    src = R.topic_source.value_counts().to_dict()
    L += ["", "Passages for the rated spots: " + ", ".join(f"{v} from the {k}" for k, v in src.items()) + ".", ""]

    L += recommendation(R, C, t, pairs, best)
    rule_top = v2.top_list(U, "rule_v3")
    v2_top = v2.top_list(U, "rule_v2")
    order_top = v2.top_list(U, "order_score")
    T = tops["all"]
    L += [
        "",
        f"## What v3 would put forward next ({best})",
        "",
        f"Unrated card candidates as in v2 (the site's own filter, not held back as suspect), **leaving out the "
        f"{n_test} card-test spots**: {len(U)}. At most 2 per recording. Fitted on all {len(R)} rated spots "
        "(5 seeds averaged); score = its chance of a 4-5. *Why*: the input groups that lift it most (how much "
        "its chance falls if that group is set to a typical rated spot's values; the data set itself left out). "
        "Record and engine text are the case a card would show, and *kind* is that case's.",
        "",
        "### Top 20, all data sets",
        "",
    ] + top_rows(T, why) + [
        "",
        f"Shared with the top 20 of the site's order: {len(set(T.index) & set(order_top.index))}; of the v2 rule: "
        f"{len(set(T.index) & set(v2_top.index))}; of the v3 rule: {len(set(T.index) & set(rule_top.index))}. "
        "All 20 are Supreme Court spots, because the model's chance includes the data set and the Supreme "
        "Court is rated 4-5 most often; each data set's page ranks only its own, so the top 5 of the other two "
        "follow.",
        "",
        "### Top 5, EdAcc",
        "",
    ] + top_rows(tops["edacc"], why) + ["", "### Top 5, CORAAL", ""] + top_rows(tops["coraal"], why) + [""]
    L += data_problems(R, other, other_v3)
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")


def short_summary(R, C, t, pairs, gi, best, rate, rate_c) -> list[str]:
    def at(name, col="card spots"):
        return f"{t.at[name, col]:.2f}"
    po = R[(R.n_engines == 1) & (R.eng_Parakeet == 1)]
    poc = C[(C.n_engines == 1) & (C.eng_Parakeet == 1)]
    sa = R[R.shown_kind == "sound-alike swap"]
    ns = R[R.shown_kind == "swap, not sound-alike"]
    g = gi[best].sort_values(ascending=False)
    ta = {k: v2.auc_within(R.target.values, R[f"topic_{k}"].fillna(R[f"topic_{k}"].median()).values, R.corpus.values)
          for k in TOPICS}
    return [
        f"- **AUC on the card spots, within data set:** site's order {at(ORDER)}, v2 rule {at(V2_RULE)}, "
        f"v2 gradient boosting {at('v2 gradient boosting')}; v3 logistic {at('v3 logistic')}, v3 random forest "
        f"{at('v3 random forest')}, v3 gradient boosting {at('v3 gradient boosting')}. On all rated spots: "
        f"order {at(ORDER, 'all rated')}, v2 gradient boosting {at('v2 gradient boosting', 'all rated')}, "
        f"best v3 ({best}) {at(best, 'all rated')}.",
        f"- **The new inputs add little to a fitted model.** {best} minus v2's gradient boosting: "
        f"{fmt_pair(pairs[(best, 'v2 gradient boosting', 'card')])} on the card spots, "
        f"{fmt_pair(pairs[(best, 'v2 gradient boosting', 'all')])} on all rated spots. Input groups by "
        f"importance ({best}): " + ", ".join(f"{k} {v:+.3f}" for k, v in g.items()) + ".",
        f"- **Which engine: partly yes, but the clear part is Parakeet, not Qwen3.** Where Parakeet alone erred, "
        f"{int(po.target.sum())} of {len(po)} rated spots were rated 4-5 against {po.corpus.map(rate).sum():.0f} "
        f"expected from their data sets ({int(poc.target.sum())} of {len(poc)} card spots against "
        f"{poc.corpus.map(rate_c).sum():.0f}). Where Qwen3 alone erred the rating matches its data sets; it "
        "looked high in v2's count because most Qwen3-only spots are Supreme Court spots.",
        f"- **Mishearing or opinion: not as measured.** Swaps that sound alike were rated 4-5 in "
        f"{int(sa.target.sum())} of {len(sa)} (expected {sa.corpus.map(rate).sum():.0f}), swaps that don't in "
        f"{int(ns.target.sum())} of {len(ns)} (expected {ns.corpus.map(rate).sum():.0f}): if anything the "
        "sound-alike ones rate higher, because can / can't and is / isn't, the classic reversals, sound alike. "
        "And Parakeet's sound-alike swaps rate far below Qwen3's sound-alike swaps, so the kind of swap does "
        "not explain the engine difference.",
        f"- **Topic: no.** The topic group looks useful in the forest's importance ({gi.at['topic', best]:+.3f}), but "
        "taking it out costs nothing, and within a data set no description ranks the spots on its own (AUC "
        f"{min(ta.values()):.2f}-{max(ta.values()):.2f}; violence {ta['violence']:.2f}). It mostly re-tells the "
        "data set (court talk against conversation).",
        f"- **A rule the results suggest** (after the fact, so flattered): v2's rule, but a spot where Parakeet "
        f"alone erred counts no engines. Card spots {at(V3_RULE)} (v2 rule {at(V2_RULE)}), all rated "
        f"{at(V3_RULE, 'all rated')} (v2 rule {at(V2_RULE, 'all rated')}).",
    ]


def recommendation(R, C, t, pairs, best) -> list[str]:
    d_rule = pairs[(V3_RULE, V2_RULE, "card")]
    d_rule_all = pairs[(V3_RULE, V2_RULE, "all")]
    return [
        "## Recommendation",
        "",
        f"1. **Don't switch to a v3 model.** The new inputs do not lift a fitted model over v2's on the card "
        f"spots ({best} minus v2 gradient boosting: {fmt_pair(pairs[(best, 'v2 gradient boosting', 'card')])}), "
        "and a fitted model is harder to explain than a rule.",
        f"2. **If the order changes, the candidate is the v3 rule:** 100 x weight + 10 x engines that erred + "
        f"severity, where a spot that only Parakeet got wrong counts no engines. Over the v2 rule: "
        f"{fmt_pair(d_rule)} on the card spots, {fmt_pair(d_rule_all)} on all rated spots. It is one plain "
        "sentence on the site (\"errors several engines share rank higher; Parakeet's lone slips rank lower\"), "
        "but it was found on these ratings, so it is flattered. **Decide on the card-test spots:** once Noah "
        "has rated them, `python tools/card_model_v3.py --test` scores the order, both rules and the models "
        "on them once. If the v3 rule beats the order there, use it (Noah's call).",
        "3. **Drop the sound-alike and topic inputs** from further versions as built: neither shows in the "
        "ratings within a data set. The mishearing idea may still be right in a form the sound codes miss "
        "(Parakeet's lone errors are dull whatever their sound), but nothing here measures it.",
        "4. **Mind the engine name on the rating page.** The page names the engine on each version. The same "
        "kind of swap rates far lower from Parakeet than from Qwen3, which a real difference could explain or "
        "knowing the engine could. For the card-test spots or any later batch, hiding the engine names would "
        "settle it.",
    ]


def data_problems(R, other, other_v3) -> list[str]:
    return [
        "## Data problems noticed",
        "",
        f"- {len(other_v3)} rated spots have only Canary or Granite cases, so Noah rated a spot whose "
        "counted error he never saw (the page shows the four main engines); "
        f"{int(other_v3.target.sum())} were rated 4-5.",
        "- The first screening queue (`top`) leans heavily to Qwen3-only spots, many with the record itself in "
        "doubt; engine comparisons on all rated spots mix the engine with how the spot was picked. The card "
        "spots are the fairer view.",
        "- The meaning searches look for negation and number changes, so most candidate swaps are short "
        "function words (can / can't). The sound codes treat those as sound-alike by design; the "
        "\"opinion\" kind is mostly longer words, which are rarer among cards.",
        "",
    ]


if __name__ == "__main__":
    sys.exit(main())
