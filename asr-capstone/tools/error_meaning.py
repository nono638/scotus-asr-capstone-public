"""Do the human record's errors change the meaning less than the engines' errors do?

Noah's hypothesis (22 Nov 2026): human stenographers and transcribers, though imperfect,
take care not to insert meaning or negate a sentence; for an engine that is one of
several kinds of error it makes. Test: find the places where one side stands alone
against a majority, and measure how far the lone side's word moves the meaning.

Two kinds of spot, found the same way in the line-ups (tools/lineup.py)
-------------------------------------------------------------------------
record   the record stands alone: more than half of the engines make the same one-token
         change against it, with the tokens either side matching the record for each of
         them. The majority's version is taken as what was said.
engine   one engine stands alone: it makes a one-token change against the record, with
         the tokens either side matching, and more than half of the other engines wrote
         exactly the record there. The record's version is taken as what was said.
A one-token change is a swap (one token for another), an omission (the lone side lacks a
token the majority has) or an addition (the lone side has a token the majority lacks).
Tokens are the scoring's (standard rule): "can't" is "can not", so a dropped "not" is an
omission of one token, and "um"/"uh" are already gone.

Left out: tokens with digits (number writing); interjections ("uh-huh", "oh", "hmm");
single letters other than "a" and "i" (cut-off starts of words: "w-", "s-"); an omitted
or added token that repeats its neighbour (a stutter tidied or kept); and spots with fewer
than MIN_TOKENS tokens of context in the turn (a one-word turn such as "no").
Marked, not left out: word_form (the same word in another form, find_typos.word_form)
and repeated (the same change in 3+ recordings of the data set: a habit, not a slip).

How a spot is scored: a minimal pair
------------------------------------
Two versions of the same stretch of record tokens, SIDE tokens either side of the spot
within one speaker's turn, which differ only in the disputed token: the lone side's and
the majority's. Both sides of every spot are scored the same way, so a record slip and
an engine slip are measured on the same footing. SIDE = 6 makes stretches of about 12
words, the length of the pilot that set the "moved" line (findings/semantic/pilot/).
- distance     1 - cosine of EmbeddingGemma-300m's vectors (STS prompt), as
               semantic_distance.py; symmetric.
- moved        distance past semantic_summary.threshold(), or a contradiction.
- negation     one side's disputed token is a negation word (semantic_distance.NEGATION)
               and the other side's is not. Only the disputed token is tested, so "ain't"
               against "didn't" is not a reversal.
- contradiction the NLI model's chance the two contradict (larger of both directions),
               for spots with the negation flag; contradicts = past CONTRADICTION_LINE.

The negation flag and the NLI check are worked out for every spot. The embedding
distance is worked out for a random sample (RECORD_SAMPLE per data set for the record,
ENGINE_SAMPLE per data set and engine), weighted back to the pool sizes.

Not settled by text: a majority of engines can share a wrong hearing (or a language
model's tidying of dialect), so a "record" spot is where the record is disputed, not
where it is shown wrong. tools/whose_error.py is the listening check.

    python tools/error_meaning.py find      # about a minute; writes spots-all.csv.gz
    python tools/error_meaning.py score     # processor only, about 45 minutes
    python tools/error_meaning.py summary   # the tables again from scored.csv.gz
"""
from __future__ import annotations

import os

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"       # processor only; see semantic_distance.py

import argparse
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lineup  # noqa: E402
from find_typos import word_form  # noqa: E402

OUT = lineup.FINDINGS / "error-meaning"
SIDE = 6
MIN_TOKENS = 4          # context needed on the majority's side, as semantic_summary.MIN_WORDS
RECORD_SAMPLE, ENGINE_SAMPLE = 8000, 2000
REPEATED_IN = 3
INTERJECTIONS = {"uhhuh", "oh", "ah", "hm", "hmm", "mm", "mhm", "eh", "er", "huh", "ooh", "aw"}
NEGATION = {"not", "no", "never", "nor", "nothing", "nobody", "none", "neither", "nowhere",
            "aint", "cannot", "nope"}


# ---------------------------------------------------------------- finding

def engine_states(al, n_tokens: int):
    """Per reference token: ("equal",), ("sub", token), ("del",) or ("other",); and per
    gap (before reference token i) the tokens the engine added there."""
    state = [("other",)] * n_tokens
    added: dict[int, list[str]] = {}
    added_at: dict[int, int] = {}
    hyp = al.hypothesis.tokens
    for c in al.chunks:
        if c.kind == "equal":
            for i in range(c.ref_start, c.ref_end):
                state[i] = ("equal",)
        elif c.kind == "insert":
            added[c.ref_start] = hyp[c.hyp_start:c.hyp_end]
            added_at[c.ref_start] = c.hyp_start
        elif c.kind == "delete" and c.ref_end - c.ref_start == 1:
            state[c.ref_start] = ("del",)
        elif c.kind == "substitute" and c.ref_end - c.ref_start == 1 and c.hyp_end - c.hyp_start == 1:
            state[c.ref_start] = ("sub", hyp[c.hyp_start], c.hyp_start)
    return state, added, added_at


def one(job: dict) -> list[dict]:
    lined = lineup.load(job)
    names = list(lined)
    n = len(names)
    transcript, ref_words, first, _ = lined[names[0]]
    tokens = first.reference.tokens
    rs = first.reference.source_index
    turn_of_word = lineup.word_turns(transcript)
    turn = [turn_of_word[rs[t]] if rs[t] < len(turn_of_word) else -1 for t in range(len(tokens))]
    states, added, added_at = {}, {}, {}
    for name in names:
        states[name], added[name], added_at[name] = engine_states(lined[name][2], len(tokens))
    times = None
    spans = np.array([(t.start, t.end) for t in transcript.turns
                      if t.start is not None and t.end is not None], dtype=float).reshape(-1, 2)
    speakers = [t.speaker for t in transcript.turns if t.start is not None and t.end is not None]

    def raw(name, j):
        """An engine's word as written, for its token j."""
        al, words = lined[name][2], lined[name][3]
        return words[al.hypothesis.source_index[j]].text

    def ref_raw(i):
        return ref_words[rs[i]] if 0 <= i < len(tokens) else ""

    def eq(name, i):
        return 0 <= i < len(tokens) and states[name][i][0] == "equal"

    def calm(name, i):
        """Token i is a lone change for this engine: neighbours equal, nothing added
        just before or after it."""
        return eq(name, i - 1) and eq(name, i + 1) and i not in added[name] and i + 1 not in added[name]

    def gap_calm(name, i):
        """Nothing else changed around gap i: tokens i-1 and i equal, nothing added at
        the gaps either side."""
        return eq(name, i - 1) and eq(name, i) and i - 1 not in added[name] and i + 1 not in added[name]

    rows = []

    def keep(kind, i, wrong, right, source, backers, others, lone_raw, majority_raw):
        nonlocal times
        changed = wrong or right
        if any(ch.isdigit() for ch in changed) or changed in INTERJECTIONS:
            return
        if len(changed) == 1 and changed not in ("a", "i"):
            return
        if kind != "swap":
            # The token beside it: for a gap, i-1 and i; for a token, i-1 and i+1.
            beside = (i - 1, i) if (source == "record") == (kind == "omitted") else (i - 1, i + 1)
            if any(0 <= k < len(tokens) and tokens[k] == changed for k in beside):
                return
        if times is None:
            times = lineup.reference_times(lined)
        at = i if i < len(tokens) else len(tokens) - 1
        w = rs[at]
        gap = (source == "record" and kind == "omitted") or (source != "record" and kind == "added")
        edge = (turn[i - 1] != turn[i]) if gap else (turn[i - 1] != turn[i] or turn[i + 1] != turn[i])
        t = times[w]
        if len(spans):
            on = (spans[:, 0] <= t) & (spans[:, 1] >= t)
            overlap = len({speakers[k] for k in np.flatnonzero(on)}) >= 2
        else:
            overlap = None
        rows.append({"corpus": job["corpus"], "part": job["term"], "recording": job["docket"],
                     "time": round(t, 2), "pos": i, "source": source, "kind": kind,
                     "wrong": wrong, "right": right, "backers": backers, "others": others,
                     "n_engines": n, "lone_raw": lone_raw, "majority_raw": majority_raw,
                     "before_raw": ref_raw(i - 1), "turn_edge": edge, "overlap": overlap})

    # The record alone.
    for i in range(1, len(tokens) - 1):
        swaps = Counter(states[e][i][1] for e in names if states[e][i][0] == "sub" and calm(e, i))
        if swaps:
            tok, k = swaps.most_common(1)[0]
            if k * 2 > n:
                e = next(e for e in names if states[e][i][:2] == ("sub", tok) and calm(e, i))
                keep("swap", i, tokens[i], tok, "record", k, n, ref_raw(i), raw(e, states[e][i][2]))
        k = sum(states[e][i][0] == "del" and calm(e, i) for e in names)
        if k * 2 > n:
            keep("added", i, tokens[i], "", "record", k, n, ref_raw(i), "")
        ins = Counter(added[e][i][0] for e in names if len(added[e].get(i, [])) == 1 and gap_calm(e, i))
        if ins:
            tok, k = ins.most_common(1)[0]
            if k * 2 > n:
                e = next(e for e in names if added[e].get(i) == [tok] and gap_calm(e, i))
                keep("omitted", i, "", tok, "record", k, n, "", raw(e, added_at[e][i]))

    # One engine alone.
    for e in names:
        rest = [o for o in names if o != e]
        for i in range(1, len(tokens) - 1):
            s = states[e][i]
            if s[0] in ("sub", "del") and calm(e, i):
                k = sum(eq(o, i) for o in rest)
                if k * 2 > len(rest):
                    if s[0] == "sub":
                        keep("swap", i, s[1], tokens[i], e, k, len(rest), raw(e, s[2]), ref_raw(i))
                    else:
                        keep("omitted", i, "", tokens[i], e, k, len(rest), "", ref_raw(i))
            if len(added[e].get(i, [])) == 1 and gap_calm(e, i):
                k = sum(i not in added[o] and gap_calm(o, i) for o in rest)
                if k * 2 > len(rest):
                    keep("added", i, added[e][i][0], "", e, k, len(rest), raw(e, added_at[e][i]), "")

    for r in rows:
        r["window_wrong"], r["window_right"] = windows(tokens, turn, r)
    return [r for r in rows if len(r["window_right"].split()) >= MIN_TOKENS]


def windows(tokens: list[str], turn: list[int], r: dict) -> tuple[str, str]:
    """The stretch around the spot, once with the lone side's token, once with the
    majority's. A gap spot (one side has a token the other lacks) sits before token pos."""
    i = r["pos"]
    gap = (r["source"] == "record" and r["kind"] == "omitted") or (r["source"] != "record" and r["kind"] == "added")
    centre = i if not gap else max(i - 1, 0)
    t = turn[centre]
    lo = i - 1
    left = []
    while lo >= 0 and len(left) < SIDE and turn[lo] == t:
        left.insert(0, tokens[lo])
        lo -= 1
    hi = i if gap else i + 1
    right = []
    while hi < len(tokens) and len(right) < SIDE and turn[hi] == t:
        right.append(tokens[hi])
        hi += 1
    wrong, right_ = [r["wrong"]] if r["wrong"] else [], [r["right"]] if r["right"] else []
    return " ".join(left + wrong + right), " ".join(left + right_ + right)


def find(corpora: list[str], workers: int) -> None:
    started = time.monotonic()
    jobs = [job for corpus in corpora for job in lineup.recordings(corpus)]
    rows = []
    with ProcessPoolExecutor(workers) as pool:
        for number, result in enumerate(pool.map(one, jobs, chunksize=2), 1):
            rows += result
            if number % 100 == 0 or number == len(jobs):
                print(f"[{number}/{len(jobs)}] {len(rows)} spots "
                      f"{(time.monotonic() - started) / 60:.1f} min", flush=True)
    df = pd.DataFrame(rows)
    df["negation"] = df.wrong.isin(NEGATION) != df.right.isin(NEGATION)
    df["word_form"] = [kind == "swap" and word_form(a, b) for kind, a, b in zip(df.kind, df.wrong, df.right)]
    pair = df.groupby(["corpus", "source", "kind", "wrong", "right"]).recording.transform("nunique")
    df["repeated"] = pair >= REPEATED_IN
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "spots-all.csv.gz", index=False, encoding="utf-8")
    print(df.groupby(["corpus", "source"]).size().unstack(fill_value=0).to_string())


# ---------------------------------------------------------------- scoring

def score() -> None:
    import semantic_distance as sd
    import semantic_summary as ss

    df = pd.read_csv(OUT / "spots-all.csv.gz", keep_default_na=False,
                     dtype={"wrong": str, "right": str, "recording": str, "part": str})
    for col in ("negation", "word_form", "repeated"):
        df[col] = df[col].astype(str) == "True"
    rng = np.random.default_rng(698)
    df["weight"] = np.nan                       # set for the rows sampled for the distance
    for (corpus, source), g in df.groupby(["corpus", "source"]):
        cap = RECORD_SAMPLE if source == "record" else ENGINE_SAMPLE
        take = g.index if len(g) <= cap else g.index[np.sort(rng.choice(len(g), cap, replace=False))]
        df.loc[take, "weight"] = len(g) / len(take)
    s = df
    model, nli = sd.load_model()
    started = time.monotonic()
    sampled = s[s.weight.notna()]
    texts = sorted(set(sampled.window_wrong) | set(sampled.window_right), key=len)
    print(f"embedding {len(texts):,} texts for {len(s):,} spots", flush=True)
    vectors = dict(zip(texts, model.encode(texts, prompt_name=sd.PROMPT, batch_size=64,
                                           normalize_embeddings=True, show_progress_bar=False)))
    s["distance"] = np.nan
    s.loc[sampled.index, "distance"] = [round(float(1 - np.dot(vectors[a], vectors[b])), 5)
                                        for a, b in zip(sampled.window_wrong, sampled.window_right)]
    print(f"embedded in {(time.monotonic() - started) / 60:.1f} min", flush=True)

    check = s[s.negation]
    labels = {v.lower(): int(k) for k, v in nli.config.id2label.items()}
    c = labels["contradiction"]
    pairs = list(zip(check.window_wrong, check.window_right))
    probs = nli.predict(pairs + [(b, a) for a, b in pairs], batch_size=32, apply_softmax=True)
    s["contradiction"] = np.nan
    s.loc[check.index, "contradiction"] = [round(float(max(f[c], b[c])), 4)
                                           for f, b in zip(probs[:len(pairs)], probs[len(pairs):])]
    s["contradicts"] = s.contradiction.fillna(0) > sd.CONTRADICTION_LINE
    line = ss.threshold()
    s["moved"] = np.where(s.distance.isna(), np.nan, (s.distance > line) | s.contradicts)
    s.to_csv(OUT / "scored.csv.gz", index=False, encoding="utf-8")
    print(f"scored in {(time.monotonic() - started) / 60:.1f} min; moved line {line:.4f}", flush=True)
    summarise(s, line)


def wmean(x: pd.Series, w: pd.Series) -> float:
    return float(np.average(x, weights=w))


def wmedian(x: pd.Series, w: pd.Series) -> float:
    order = np.argsort(x.to_numpy())
    xs, ws = x.to_numpy()[order], w.to_numpy()[order]
    return float(xs[np.searchsorted(np.cumsum(ws), ws.sum() / 2)])


def table(s: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Negation and contradiction over every spot; distance and moved over the sample,
    weighted back to the pool."""
    out = []
    for key, g in s.groupby(by):
        d = g[g.weight.notna()]
        out.append({**dict(zip(by, key if isinstance(key, tuple) else (key,))),
                    "spots": len(g), "sampled": len(d),
                    "mean_distance": round(wmean(d.distance, d.weight), 4),
                    "median_distance": round(wmedian(d.distance, d.weight), 4),
                    "moved_pct": round(100 * wmean(d.moved.astype(float), d.weight), 2),
                    "negation_pct": round(100 * g.negation.mean(), 2),
                    "contradicts_pct": round(100 * g.contradicts.mean(), 3),
                    "contradicts_per_10k": round(10000 * g.contradicts.mean(), 1),
                    "mean_nli_if_negation": round(g.contradiction[g.negation].dropna().mean(), 3)
                    if g.negation.any() else np.nan})
    return pd.DataFrame(out)


def summarise(s: pd.DataFrame, line: float, prefix: str = "", preface: list[str] | None = None) -> None:
    s = s.copy()
    s["side"] = np.where(s.source == "record", "record", "engine")
    s["clean"] = ~(s.word_form | s.repeated)
    parts = {
        "by data set and side": table(s, ["corpus", "side"]),
        "by data set, side and kind": table(s, ["corpus", "side", "kind"]),
        "by data set and source (each engine apart)": table(s, ["corpus", "source"]),
        "leaving out word forms and repeated changes": table(s[s.clean], ["corpus", "side"]),
        "only where every engine agrees (record) / every other engine backs the record (engine)":
            table(s[s.backers == s.others], ["corpus", "side"]),
    }
    text = [f"Minimal pairs, {SIDE} tokens either side. moved = distance > {line:.4f} or a contradiction.",
            "negation and contradicts: every spot. distance and moved: a random sample ('sampled'),",
            "weighted back to the pool.", ""]
    for title, t in parts.items():
        text += [title, t.to_string(index=False), ""]
    for (corpus, side), g in s[s.contradicts].groupby(["corpus", np.where(s[s.contradicts].source == "record", "record", "engine")]):
        pick = g.sample(min(8, len(g)), random_state=1)
        text.append(f"contradicts, {corpus} {side}, up to 8 drawn:")
        text += [f"  {r.source:9} {r.recording} {r.time:>8}: lone [{r.wrong}] majority [{r.right}]  |  {r.window_right}"
                 for r in pick.itertuples()]
        text.append("")
    r = ranges(s)
    r.to_csv(OUT / f"{prefix}record-vs-engines.csv", index=False)
    text = (preface or []) + text[:3] + [
        "record minus engines (engines pooled), 95% range from resampling recordings",
        r.to_string(index=False), ""] + text[3:]
    (OUT / f"{prefix}summary.txt").write_text("\n".join(text) + "\n", encoding="utf-8")
    parts["by data set and side"].to_csv(OUT / f"{prefix}by-side.csv", index=False)
    parts["by data set and source (each engine apart)"].to_csv(OUT / f"{prefix}by-source.csv", index=False)
    parts["by data set, side and kind"].to_csv(OUT / f"{prefix}by-kind.csv", index=False)
    print("\n".join(text))


# ---------------------------------------------------------------- cleaning

#: Answer words and backchannels. Added or dropped as a word on its own (punctuated, or at
#: the edge of a turn) they are a listener's "yeah" or an answer "No," caught by one side in
#: crosstalk, not a change to what a sentence says.
PARTICLES = {"yeah", "yes", "yep", "yup", "okay", "ok", "right", "no", "nope", "nah", "well",
             "alright", "sure", "so"}
#: Transcription conventions: the reporter writes quotation marks where a lawyer says
#: "quote"; CORAAL's transcribers write "'em".
CONVENTION_GAP = {"quote", "unquote", "endquote"}
CONVENTION_SWAP = [{"em", "them"}]
DIALECT_PAD = 0.3
PUNCT = (",", ".", "?", "!", "-", "—", ";", ":")
CLOSE = "\"')]”’"
REASONS = ["dialect", "convention", "name", "particle", "overlap"]
KEY = ["corpus", "recording", "pos", "source", "kind", "wrong", "right"]


def punctuated(word: str) -> bool:
    return word.rstrip(CLOSE).endswith(PUNCT)


def capital(word: str) -> bool:
    """A capitalised word, not all capitals (EdAcc's records are) and not I or I'm."""
    w = word.strip("\"'“”‘’([{-—.,?!;:")
    low = w.lower()
    return bool(w) and w[0].isupper() and not w.isupper() and low != "i" and not low.startswith(("i'", "i’"))


def cleaning_flags(df: pd.DataFrame) -> pd.DataFrame:
    """The five reasons a spot cannot be read as one side's error from the text, and the
    clause-negation flag (a negation, not an answer "No,")."""
    df = df.copy()
    for col in ("lone_raw", "majority_raw", "before_raw"):
        df[col] = df[col].fillna("").astype(str)
    edge = df.turn_edge.astype(str) == "True"
    word = pd.Series(np.where(df.wrong != "", df.wrong, df.right), index=df.index)
    has = pd.Series(np.where(df.lone_raw != "", df.lone_raw, df.majority_raw), index=df.index)
    gap_kind = df.kind != "swap"
    swap_convention = pd.Series([k == "swap" and {a, b} in CONVENTION_SWAP
                                 for k, a, b in zip(df.kind, df.wrong, df.right)], index=df.index)
    df["convention"] = (gap_kind & word.isin(CONVENTION_GAP)) | swap_convention
    starts = df.before_raw.map(lambda w: w == "" or punctuated(w))
    df["name"] = (df.lone_raw.map(capital) | df.majority_raw.map(capital)) & ~starts
    df["particle"] = gap_kind & word.isin(PARTICLES) & (has.map(punctuated) | edge)
    df["overlap"] = df.overlap.astype(str) == "True"
    inst = pd.read_csv(lineup.FINDINGS / "failures" / "edits" / "dialect-instances.csv",
                       usecols=["recording", "start", "end"], dtype={"recording": str}).drop_duplicates()
    df["dialect"] = False
    for rec, g in inst.groupby("recording"):
        idx = df.index[df.recording == rec]
        if len(idx):
            t = df.loc[idx, "time"].to_numpy(dtype=float)[:, None]
            hit = ((g.start.to_numpy() - DIALECT_PAD <= t) & (t <= g.end.to_numpy() + DIALECT_PAD)).any(axis=1)
            df.loc[idx, "dialect"] = hit
    # An answer "No," (punctuated, or at a turn edge) is not a negated sentence.
    answer = pd.Series(False, index=df.index)
    for tok_col, raw_col in (("wrong", "lone_raw"), ("right", "majority_raw")):
        answer |= df[tok_col].isin(["no", "nope", "nah"]) & (df[raw_col].map(punctuated) | edge)
    df["clause_negation"] = (df.negation.astype(str) == "True") & ~answer
    return df


def load_scored() -> pd.DataFrame:
    s = pd.read_csv(OUT / "scored.csv.gz", keep_default_na=False,
                    dtype={"wrong": str, "right": str, "recording": str, "part": str})
    s["contradiction"] = pd.to_numeric(s.contradiction, errors="coerce")
    for col in ("negation", "word_form", "repeated", "contradicts"):
        s[col] = s[col].astype(str) == "True"
    for col in ("weight", "distance", "moved"):
        s[col] = pd.to_numeric(s[col], errors="coerce")
    return s


def clean() -> None:
    """The comparison again without the spots the text cannot assign to one side."""
    import semantic_summary as ss

    s = load_scored()
    spots = pd.read_csv(OUT / "spots-all.csv.gz", keep_default_na=False,
                        dtype={"wrong": str, "right": str, "recording": str, "part": str})
    extra = ["lone_raw", "majority_raw", "before_raw", "turn_edge", "overlap"]
    s = s.drop(columns=[c for c in extra if c in s.columns]).merge(
        spots[KEY + extra], on=KEY, how="left", validate="one_to_one")
    assert s.turn_edge.notna().all(), "spots-all.csv.gz does not match scored.csv.gz: run find again"
    s = cleaning_flags(s)
    s["side"] = np.where(s.source == "record", "record", "engine")
    s["any_reason"] = s[REASONS].any(axis=1)
    removed = s.groupby(["corpus", "side"])[REASONS + ["any_reason"]].mean().mul(100).round(1)
    kept = s[~s.any_reason].drop(columns="side").copy()
    kept["negation"] = kept.clause_negation
    kept["contradicts"] = kept.contradicts & kept.clause_negation
    line = ss.threshold()
    kept["moved"] = np.where(kept.distance.isna(), np.nan, (kept.distance > line) | kept.contradicts)
    preface = ["Cleaned: % of each side's spots left out, by reason (a spot can have several).",
               removed.to_string(), "",
               "Below, 'negation' is clause negation (an answer 'No,' does not count), and",
               "'contradicts' counts only clause negations.", ""]
    s.to_csv(OUT / "flagged.csv.gz", index=False, encoding="utf-8")
    summarise(kept, line, prefix="clean-", preface=preface)


def ranges(s: pd.DataFrame, draws: int = 2000) -> pd.DataFrame:
    """Record minus engines (all engines pooled) per data set, with a 95% range from
    resampling whole recordings, since spots in one recording are not independent."""
    rng = np.random.default_rng(698)
    s = s.assign(side=np.where(s.source == "record", "record", "engine"))
    measures = (("mean_distance", "wd", "w", 1), ("moved_pct", "wm", "w", 100),
                ("negation_pct", "neg", "n", 100), ("contradicts_per_10k", "con", "n", 10000))
    rows = []
    for corpus, g in s.groupby("corpus"):
        a = g.groupby(["recording", "side"]).agg(n=("negation", "size"), neg=("negation", "sum"),
                                                 con=("contradicts", "sum")).unstack(fill_value=0)
        d = g[g.weight.notna()]
        d = d.assign(wd=d.weight * d.distance, wm=d.weight * d.moved)
        b = d.groupby(["recording", "side"]).agg(w=("weight", "sum"), wd=("wd", "sum"),
                                                 wm=("wm", "sum")).unstack(fill_value=0)
        t = a.join(b, how="outer").fillna(0)

        def stat(tt):
            return {m: (k * tt[(num, "record")].sum() / tt[(den, "record")].sum(),
                        k * tt[(num, "engine")].sum() / tt[(den, "engine")].sum())
                    for m, num, den, k in measures}
        diffs = {m[0]: [] for m in measures}
        for _ in range(draws):
            for m, (r, e) in stat(t.iloc[rng.integers(0, len(t), len(t))]).items():
                diffs[m].append(r - e)
        for m, (r, e) in stat(t).items():
            lo, hi = np.percentile(diffs[m], [2.5, 97.5])
            rows.append({"corpus": corpus, "measure": m, "record": round(r, 4), "engines": round(e, 4),
                         "record_minus_engines": round(r - e, 4), "range_95_lo": round(lo, 4),
                         "range_95_hi": round(hi, 4), "clear": not (lo <= 0 <= hi)})
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("stage", choices=["find", "score", "summary", "clean"])
    parser.add_argument("corpus", nargs="*", default=list(lineup.PARTS))
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    if args.stage == "find":
        find(args.corpus, args.workers)
    elif args.stage == "score":
        score()
    elif args.stage == "clean":
        clean()
    else:
        import semantic_summary as ss
        summarise(load_scored(), ss.threshold())


if __name__ == "__main__":
    main()
