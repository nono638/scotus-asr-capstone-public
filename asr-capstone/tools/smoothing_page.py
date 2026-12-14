"""The data for the site's "Which engines tidy speech" page (until 14 Dec 2026 "Language-model smoothing") (site/smoothing.html).

tools/build_site.py calls page_data() and fills tools/site_page/smoothing.html with it.
Everything is read from findings/smoothing/ (and one table in findings/failures/edits/),
so the page rebuilds on either laptop. Nothing here needs the corpus or a graphics card.

What it reads:

    findings/smoothing/counts.csv                 spots per data set, direction and engine
    findings/smoothing/judge-sample-v2.csv        the pairs the judge was shown
    findings/smoothing/answers-claude-sonnet-5-5-smoothing-v2.csv   the judge's answers
    findings/failures/edits/restart-rates.csv     restarts kept, for the confound box
    findings/smoothing/asymmetry.csv              word swaps to a more common word (Limits)
    findings/nemotron/subset10-two-references-with-nemotron.csv   Nemotron's two prompts

The sentences that state a number or a "most" are written here, in sentences(), so the
number is worked out each time and cannot go stale (claims audit of 14 Nov 2026); each
puts its statistic in a hover box with the rows behind it (tools/site_stats.py).

The example pairs are chosen by rule (pick_examples), so the page shows the same ones
every time until the files change. A case that reads badly is taken out by adding it to
EXCLUDED with a reason, not by editing the page.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pandas as pd

import reference_by
from site_stats import JUDGE, Stat, put

CAPSTONE = Path(__file__).resolve().parent.parent
SMOOTHING = CAPSTONE / "findings" / "smoothing"
SAMPLE = SMOOTHING / "judge-sample-v2.csv"
ANSWERS = SMOOTHING / "answers-claude-sonnet-5-5-smoothing-v2.csv"
COUNTS = SMOOTHING / "counts.csv"
RESTARTS = CAPSTONE / "findings" / "failures" / "edits" / "restart-rates.csv"
ASYMMETRY = SMOOTHING / "asymmetry.csv"
PROMPTS = CAPSTONE / "findings" / "nemotron" / "subset10-two-references-with-nemotron.csv"
PROMPT = "s0.1"         # the judge prompt whose answers count (as in tools/judge_smoothing.py)

import catalog  # noqa: E402
CORPORA = catalog.NAMES
LM_ENGINES = ["Qwen3", "Nemotron", "Whisper", "Canary", "Granite"]
LETTER = {"lm_recovered": "A", "lm_overrode": "B", "parakeet_alone_vs_reference": "C"}

#: The engines table, from findings/smoothing/README.md ("The engines").
ENGINES = [
    {"engine": "Parakeet", "model": "Parakeet TDT 0.6B v3", "design": "Transducer",
     "text": "Prediction network, about 12 million parameters",
     "style": "Mostly Whisper's output, then 7,500 hours of human transcripts. Its policy on fillers is not stated.",
     "size": 12e6},
    {"engine": "Canary", "model": "Canary-1b-v2 (EdAcc only)", "design": "Encoder-decoder",
     "text": "Its own decoder, 151 million", "style": "Mostly Whisper's output. Not stated.", "size": 151e6},
    {"engine": "Whisper", "model": "Whisper large-v3", "design": "Encoder-decoder",
     "text": "Its own decoder, about 0.9 billion",
     "style": "Web captions and an earlier Whisper's output. Its text looks tidied.", "size": 0.9e9},
    {"engine": "Granite", "model": "Granite Speech 4.1 2B (EdAcc only)", "design": "Audio encoder and a text language model",
     "text": "Language model, about 1.6 billion", "style": "Not stated.", "size": 1.6e9},
    {"engine": "Qwen3", "model": "Qwen3-ASR 1.7B", "design": "Audio encoder and a text language model",
     "text": "Language model, 1.7 billion", "style": "Not stated.", "size": 1.7e9},
    {"engine": "Nemotron", "model": "Nemotron 3.5 Transcribe", "design": "Audio encoder and a text language model",
     "text": "Language model, 30 billion",
     "style": "Told by its prompt: “Wording: verbatim, including fillers and repetitions”.", "size": 30e9},
]

#: What the judge could say about each engine, and about the kind of smoothing, in the page's words.
LABELS = {"matches": "Matches the reference",
          "literal": "Literal: stays close to the sound (a non-word, a sound-alike that makes no sense, a repeat kept)",
          "smoothed": "Smoothed: tidier or more usual than the reference",
          "other_error": "Another kind of error"}
SMOOTHING_TYPES = {"restart_or_filler_deleted": "Restart or filler deleted",
                   "word_added": "Word added (an insertion)",
                   "usual_word": "A more usual word (a substitution)",
                   "grammar_fixed": "Grammar fixed",
                   "dialect_standardized": "Dialect or spoken form standardized",
                   "other": "Smoothed in another way",
                   "none": "No smoothing"}

# ---- which examples the page shows ---------------------------------------------------
PER_DATASET = 4         # examples for each of A and B, per data set
C_EXAMPLES = 3          # examples for C, over all data sets
MIN_CONFIDENCE = {"A": 4, "B": 3, "C": 3}
#: B: the order the smoothing types are tried in, and the most of each on one data set,
#: so the list is not all deleted fillers.
B_ORDER = ["dialect_standardized", "usual_word", "grammar_fixed", "restart_or_filler_deleted", "word_added", "other"]
B_MOST = {"restart_or_filler_deleted": 1}
B_MOST_OTHERWISE = 2
#: A: Parakeet's non-words first; names last (a misspelt name shows little).
A_TYPE_RANK = {"non_word": 0, "name": 2}
#: C: a repeated or cut-off word first.
C_TYPE_RANK = {"repeat_added": 0, "cutoff_added": 0}

#: Cases the rule picked that were taken out: the recording it is in, and the reason. A new
#: sample gives the same numbers to other pairs (the six taken out of sample v1 were left here
#: until 25 Nov 2026, naming unrelated pairs of v2), so check_excluded stops on a mismatch.
EXCLUDED: dict[str, tuple[str, str]] = {
    "B0346": ("VLD_se0_ag4_f_01_1", "Nemotron's own transcript has stray times (\"00:00.30 00:00.00\") just before the spot"),
}


def check_excluded(t: pd.DataFrame) -> None:
    """Every case taken out is the pair it was when it was taken out."""
    where = dict(zip(t["case"], t["recording"]))
    for case, (recording, _) in EXCLUDED.items():
        if where.get(case) != recording:
            raise SystemExit(f"STOP: EXCLUDED names {case} of {recording}, but the sample has it in {where.get(case)}.")


# ---------------------------------------------------------------------------
# The judge's answers, joined to the pairs it was shown
# ---------------------------------------------------------------------------

def join_answers(sample: pd.DataFrame, answers: pd.DataFrame) -> pd.DataFrame:
    """One row per answered case: the sample's columns, the judge's answer, and its two
    labels turned back from "Engine 1" and "Engine 2" into `parakeet` and `other`.
    The same join as tools/judge_smoothing.py's summary()."""
    answers = answers[(answers["prompt"] == PROMPT) & (answers["valid"] == "True")]
    answers = answers.drop_duplicates("case", keep="last")      # a newer answer counts
    rows = []
    for a in answers.itertuples():
        answer = json.loads(a.answer)
        answer["label_1"], answer["label_2"] = answer.pop("engine_1"), answer.pop("engine_2")
        rows.append({"case": a.case, **answer})
    t = sample.merge(pd.DataFrame(rows), on="case")
    first = t["parakeet_is"].astype(str) == "1"
    t["parakeet"] = t["label_1"].where(first, t["label_2"])
    t["other"] = t["label_2"].where(first, t["label_1"])
    t["letter"] = t["direction"].map(LETTER)
    t["confidence"] = t["confidence"].astype(int)
    return t


def judged() -> pd.DataFrame:
    return join_answers(pd.read_csv(SAMPLE, dtype=str, keep_default_na=False),
                        pd.read_csv(ANSWERS, dtype=str, keep_default_na=False))


def pct(part: int, whole: int) -> float:
    return round(100 * part / whole, 1) if whole else 0.0


def shares(values: pd.Series, names: dict) -> list[dict]:
    """Percent of each choice, biggest first, leaving out choices nobody gave."""
    rows = [{"what": label, "n": int((values == key).sum()), "pct": pct(int((values == key).sum()), len(values))}
            for key, label in names.items()]
    return sorted([r for r in rows if r["n"]], key=lambda r: -r["n"])


def judge_tables(t: pd.DataFrame) -> dict:
    """The judge's results for A, B and C, and the order-swap check."""
    first = t[t["swap_of"] == ""]
    a, b, c = (first[first["letter"] == letter] for letter in "ABC")
    yes = lambda g, column: pct(int((g[column] == "yes").sum()), len(g))  # noqa: E731
    smoothed = b[b["other"] == "smoothed"]
    out = {
        "A": {"n": len(a), "parakeet": shares(a["parakeet"], LABELS),
              "literal": pct(int((a["parakeet"] == "literal").sum()), len(a)),
              "otherMatches": pct(int((a["other"] == "matches").sum()), len(a)),
              "meaningChanged": yes(a, "meaning_changed"), "referenceDoubt": yes(a, "reference_looks_tidied_or_wrong")},
        "B": {"n": len(b), "other": shares(b["other"], LABELS),
              "smoothed": pct(len(smoothed), len(b)),
              # The judge's smoothing_type over all B pairs, as judge_smoothing.py --summary counts it.
              "types": [r for r in shares(b["smoothing_type"], SMOOTHING_TYPES) if r["what"] != SMOOTHING_TYPES["none"]],
              # The same, over the pairs called smoothed only: the page's chart of what the tidying was.
              "smoothedTypes": [r for r in shares(smoothed["smoothing_type"], SMOOTHING_TYPES)
                                if r["what"] != SMOOTHING_TYPES["none"]],
              "smoothedN": len(smoothed),
              "byEngine": [{"engine": e, "n": len(g), "smoothed": pct(int((g["other"] == "smoothed").sum()), len(g)),
                            "literal": pct(int((g["other"] == "literal").sum()), len(g)),
                            "other_error": pct(int((g["other"] == "other_error").sum()), len(g))}
                           for e in LM_ENGINES for g in [b[b["lm_engine"] == e]] if len(g)],
              "meaningChanged": yes(b, "meaning_changed"), "referenceDoubt": yes(b, "reference_looks_tidied_or_wrong")},
        "C": {"n": len(c), "parakeet": shares(c["parakeet"], LABELS),
              "meaningChanged": yes(c, "meaning_changed"), "referenceDoubt": yes(c, "reference_looks_tidied_or_wrong")},
    }
    again = t[t["swap_of"] != ""].merge(first, left_on="swap_of", right_on="case", suffixes=("_swap", ""))
    same = (again["parakeet"] == again["parakeet_swap"]) & (again["other"] == again["other_swap"])
    # Followed the position: the labels stayed with "Engine 1" and "Engine 2" although the
    # engines behind them changed places (and the two labels differ, so it can be told).
    followed = ((again["label_1"] == again["label_1_swap"]) & (again["label_2"] == again["label_2_swap"])
                & (again["label_1"] != again["label_2"]))
    out["swap"] = {"n": len(again), "same": int(same.sum()), "samePct": pct(int(same.sum()), len(again)),
                   "followed": int(followed.sum()), "otherwise": int((~same & ~followed).sum())}
    out["cases"] = len(first)
    return out


# ---------------------------------------------------------------------------
# Rates per data set, and the two numbers in the confound box
# ---------------------------------------------------------------------------

def rates() -> dict:
    """Spots per 1,000 reference words for A and B: a row per engine, a column per data set."""
    counts = pd.read_csv(COUNTS)
    out = {}
    for direction, letter in (("lm_recovered", "A"), ("lm_overrode", "B")):
        rows = []
        for engine in LM_ENGINES:
            row = {"engine": engine}
            for corpus in CORPORA:
                got = counts[(counts.direction == direction) & (counts.engine == engine) & (counts.corpus == corpus)]
                row[corpus] = float(got.per_1000_words.iloc[0]) if len(got) else None
            rows.append(row)
        out[letter] = rows
    words = counts[counts.corpus.isin(list(CORPORA))].drop_duplicates("corpus")
    out["recordingsWords"] = int(words.reference_words.sum())
    return out


def restarts_kept() -> dict:
    """Share of the Supreme Court reference's restarts each engine wrote, in percent."""
    t = pd.read_csv(RESTARTS)
    t = t[t.corpus == "scotus"]
    return {r.engine: float(r.kept_pct) for r in t.itertuples()}


# ---------------------------------------------------------------------------
# The sentences that carry a number, worked out here so they cannot go stale
# ---------------------------------------------------------------------------

WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven"]
PAIR_COLS = ["case", "corpus", "recording", "start", "lm_engine", "type", "record", "parakeet", "other",
             "smoothing_type", "confidence", "reference_looks_tidied_or_wrong", "reason"]


def weighted(g: pd.DataFrame, column: str, label: str) -> float:
    """Share of `label` with each pair weighted back up to the spots of its cell (cell_size
    over the pairs drawn from that cell), as if every spot had been judged."""
    w = g["cell_size"].astype(float) / g.groupby("cell")["case"].transform("count")
    return float((w * (g[column] == label)).sum() / w.sum())


def times_in_ten(s: Stat) -> str:
    return f"{round(10 * s.share)} times in 10"


def least_smoothed(b: pd.DataFrame) -> tuple[str, Stat]:
    """Which of the engines judged on every data set is called smoothed least often, and
    whether its gap to each of the others is beyond chance (95% range, resampling recordings)."""
    from findings_page import bootstrap, verdict
    every = [e for e in LM_ENGINES if b[b["lm_engine"] == e]["corpus"].nunique() == len(CORPORA)]
    hit = b.assign(s=(b["other"] == "smoothed").astype(int))
    per = hit.groupby(["recording", "lm_engine"])["s"].agg(["sum", "count"]).unstack(fill_value=0)
    share = {e: hit[hit["lm_engine"] == e]["s"].mean() for e in every}
    low = min(every, key=share.get)
    gaps = []
    for e in every:
        if e == low:
            continue
        lo, hi = bootstrap(per, lambda p, e=e: 100 * (p["sum"][e].sum() / max(p["count"][e].sum(), 1)
                                                        - p["sum"][low].sum() / max(p["count"][low].sum(), 1)))
        gaps.append((e, lo, hi, verdict(lo, hi)))
    g = hit[hit["lm_engine"] == low]
    s = put(Stat("smoothing-least-smoothed",
                 f"pairs where {low} differs and Parakeet matches the reference that the judge called smoothed; "
                 + ", ".join(f"{e} {int(hit[hit.lm_engine == e].s.sum())} of {int((hit.lm_engine == e).sum())}"
                             for e in every if e != low) + f"; {JUDGE}",
                 "smoothing/judge-sample-v2.csv and answers-claude-sonnet-5-5-smoothing-v2.csv",
                 n=int(g["s"].sum()), of=len(g),
                 note="; ".join(f"{e} minus {low}: 95% range {lo:+.1f} to {hi:+.1f} points, {v}" for e, lo, hi, v in gaps)
                      + ", resampling recordings",
                 rows=hit[hit["lm_engine"].isin(every)][PAIR_COLS]))
    others = sorted(gaps, key=lambda x: share[x[0]])
    alike = {round(100 * share[e]) for e, *_ in others}
    against = (f"{alike.pop()}% for " + " and ".join(e for e, *_ in others) if len(alike) == 1
               else ", ".join(f"{100 * share[e]:.0f}% for {e}" for e, *_ in others))
    beyond = all(v == "beyond chance" for *_, v in others)
    text = (f"{low}{', told to write verbatim,' if low == 'Nemotron' else ''} is called smoothed least often: "
            f"{s.mark()} of its pairs, against {against}, "
            + ("a gap beyond chance." if beyond else "not all beyond chance."))
    return low, text, s, share


def sentences(t: pd.DataFrame) -> dict:
    """The page's sentences that state a number or a "most", with the statistics in them."""
    first = t[t["swap_of"] == ""]
    a, b = first[first["letter"] == "A"], first[first["letter"] == "B"]
    smoothed = b[b["other"] == "smoothed"]
    out = {}

    # The lede.
    engines = pd.DataFrame(ENGINES)
    llm = engines[engines["design"].str.contains("text language model")]
    sides = put(Stat("smoothing-text-sides",
                     "engines here built on a pretrained text language model: "
                     + ", ".join(f"{r.engine} ({r.text.split(', ')[-1]})" for r in llm.itertuples())
                     + ". Whisper's and Canary's decoders learned only from transcripts; Parakeet's text side is a "
                       "prediction network of about 12 million",
                     "smoothing/README.md (The engines)", n=len(llm), of=len(engines),
                     rows=engines[["engine", "model", "design", "text"]]))
    lit = put(Stat("smoothing-a-literal",
                   "pairs where only Parakeet wrote a different word (its deletions and insertions were not sampled) "
                   f"and the judge called Parakeet's version literal: a non-word or a sound-alike; {JUDGE}",
                   "smoothing/judge-sample-v2.csv and answers-claude-sonnet-5-5-smoothing-v2.csv",
                   n=int((a["parakeet"] == "literal").sum()), of=len(a),
                   note=f"Weighted back up to all the spots the pairs were drawn from: {100 * weighted(a, 'parakeet', 'literal'):.0f}%",
                   rows=a[PAIR_COLS]))
    by_set = {c: (int((g["other"] == "smoothed").sum()), len(g)) for c, g in b.groupby("corpus")}
    smo = put(Stat("smoothing-b-smoothed",
                   f"pairs where Parakeet matches the reference and another engine differs, which the judge called "
                   f"smoothed (tidier or more usual than the reference); {JUDGE}",
                   "smoothing/judge-sample-v2.csv and answers-claude-sonnet-5-5-smoothing-v2.csv",
                   n=len(smoothed), of=len(b),
                   note="By data set: " + ", ".join(f"{CORPORA[c]} {k} of {n}" for c, (k, n) in by_set.items())
                        + f". Weighted back up to all the spots: {100 * weighted(b, 'other', 'smoothed'):.0f}%",
                   rows=b[PAIR_COLS]))
    court = b[b["corpus"] == "scotus"]
    smo_court = put(Stat("smoothing-b-smoothed-scotus",
                         f"Supreme Court pairs where Parakeet matches the reference and another engine differs, which "
                         f"the judge called smoothed; {JUDGE}",
                         "smoothing/judge-sample-v2.csv and answers-claude-sonnet-5-5-smoothing-v2.csv",
                         n=int((court["other"] == "smoothed").sum()), of=len(court), rows=court[PAIR_COLS]))
    kinds = smoothed["smoothing_type"].value_counts()
    top = kinds.index[0]
    kind = put(Stat("smoothing-b-kind",
                    f"of the pairs called smoothed, the kind the judge named most often: "
                    f"{SMOOTHING_TYPES[top].lower()}; next, " + ", ".join(
                        f"{SMOOTHING_TYPES[k].lower()} {n}" for k, n in kinds.iloc[1:4].items()),
                    "smoothing/answers-claude-sonnet-5-5-smoothing-v2.csv",
                    n=int(kinds.iloc[0]), of=len(smoothed), rows=smoothed[PAIR_COLS]))
    bigger = len(engines) - 1
    # The lede in three short sentences; the rest of what it used to say is under its "More"
    # (ledeMore). Redesign of 20 Nov 2026: one line per idea, the detail folded.
    mostly = top == "restart_or_filler_deleted" and kind.share > 0.5
    # 14 Dec 2026 (Noah agreed to "Which engines tidy speech"): the opening leads with what was counted,
    # the Supreme Court's lower share and which engine tidies least and most. The language-model idea is
    # no longer the frame; it is stated as the idea tested, with what the results say, under "More".
    low, _, least_stat, share = least_smoothed(b)
    high = max(share, key=share.get)
    largest = max(share, key=lambda e: next(x["size"] for x in ENGINES if x["engine"] == e))
    ranking = (f"Of the engines judged on every data set, {high} is called tidier most often ({100 * share[high]:.0f}% of "
               f"its pairs) and {low} least ({least_stat.mark()})"
               + (f", though {low} has the largest language model of them." if low == largest else "."))
    out["lede"] = (
        f"Where Parakeet matches the human transcript and another engine doesn't, an AI judge calls that engine's text "
        f"tidier {smo.mark(times_in_ten(smo))}, {kind.mark('most often') if mostly else kind.mark('often')} because it "
        f"dropped a restart or a filler. On the Supreme Court it is {smo_court.mark()} of the time. {ranking} "
        "The judge read text only, from a sample, and nobody has checked it by ear.")
    out["ledeMore"] = (
        "Tidying, also called smoothing, means writing fluent, usual text in place of the speaker's own words. "
        f"The idea this page set out to test is that a large language model causes it. "
        f"{WORDS[bigger].capitalize()} of these {WORDS[len(engines)]} engines write their words with a text side many "
        f"times larger than Parakeet's, and {sides.mark(WORDS[len(llm)])} of them are built on a large language model, "
        "a model trained on text to predict likely words. Where Parakeet alone writes a wrong word, the judge calls it a "
        f"non-word or sound-alike {lit.mark(times_in_ten(lit))}, which fits the idea. The rest of the page mostly does "
        "not: which engine tidies most does not follow the size of its language model, an engine's prompt can change "
        "its style, and the engines with a language model swap in a more common word no more often than Parakeet does.")
    # The headline over the chart of what the tidying was.
    out["kinds"] = (f"{kind.mark('Most')} of the tidying is a dropped restart or filler." if mostly
                    else f"The kind of tidying named {kind.mark('most often')} is: {SMOOTHING_TYPES[top].lower()}.")

    # The confound box: restarts, and Nemotron's two prompts.
    r = pd.read_csv(RESTARTS)
    r = r[r.corpus == "scotus"].set_index("engine")
    size = {e["engine"]: e["text"].split(", ")[-1] for e in ENGINES}
    kept = put(Stat("smoothing-restarts-size",
                    "Supreme Court restarts that Qwen3 (text side " + size["Qwen3"] + ") wrote as the reference has them; "
                    + ", ".join(f"{e} ({size[e]}) {r.loc[e, 'kept_pct']:.0f}%" for e in r.index if e != "Qwen3"),
                    "failures/edits/restart-rates.csv", n=int(r.loc["Qwen3", "kept"]), of=int(r.loc["Qwen3", "in_record"]),
                    rows=r.reset_index()))
    out["restartFact"] = (
        f"Qwen3 and Whisper both have a strong text side. Qwen3 wrote about {r.loc['Qwen3', 'kept_pct']:.0f}% of the "
        f"restarts in the Supreme Court reference. Whisper wrote about {r.loc['Whisper', 'kept_pct']:.0f}%. (A restart "
        "here is a word or short phrase the reference writes twice in a row, as in “I, I think”.) So the size of the "
        f"language model {kept.mark('does not decide')} whether restarts are kept.")

    p = pd.read_csv(PROMPTS)
    p = p[p.who.isin(["Nemotron", "Nemotron-clean"]) & (p.rule == "lowercase_nopunct")]
    g = p.groupby(["who", "reference"])[["errors", "ref_words"]].sum()
    wer = (100 * g.errors / g.ref_words).to_dict()
    clean = put(Stat("smoothing-nemotron-prompts",
                     "words wrong for Nemotron with the clean prompt, against the tidied reference of ten Earnings-22 calls "
                     "(case and punctuation ignored, fillers kept)",
                     "nemotron/subset10-two-references-with-nemotron.csv",
                     n=int(g.loc[("Nemotron-clean", "clean"), "errors"]), of=int(g.loc[("Nemotron-clean", "clean"), "ref_words"]),
                     note=f"Verbatim prompt: {wer[('Nemotron', 'verbatim')]:.1f}% against the verbatim reference, "
                          f"{wer[('Nemotron', 'clean')]:.1f}% against the tidied one. Clean prompt: "
                          f"{wer[('Nemotron-clean', 'verbatim')]:.1f}% and {wer[('Nemotron-clean', 'clean')]:.1f}%",
                     rows=p))
    after = f"{wer[('Nemotron-clean', 'clean')]:.1f}%"
    out["nemotronFact"] = (
        "Nemotron is told to be verbatim by its prompt: “Wording: verbatim, including fillers and repetitions”. So its "
        "style can be set without changing its design: on ten earnings calls, a clean prompt took its error against the "
        f"tidied reference from {wer[('Nemotron', 'clean')]:.1f}% to {clean.mark(after)}.")

    # The judge's shares, weighted back up.
    # "Barely move" only while it is true (typed until 18 Nov 2026, when sample v2 came in).
    wa, wb = 100 * weighted(a, "parakeet", "literal"), 100 * weighted(b, "other", "smoothed")
    ra, rb = 100 * (a["parakeet"] == "literal").mean(), 100 * (b["other"] == "smoothed").mean()
    moves = "barely move" if max(abs(wa - ra), abs(wb - rb)) < 3 else "become"
    out["weights"] = (
        "The judge is an AI and it read text only. Its labels are one model's opinion of three pieces of text. The shares "
        f"here are shares of the sampled pairs. Weighted back up to the spots they were drawn from, the main ones {moves} "
        f"(Parakeet literal {wa:.0f}%, the other engine smoothed {wb:.0f}%).")

    # B by engine.
    _, least, _, _ = least_smoothed(b)
    ed = b[b["corpus"] == "edacc"]
    ed_share = {e: 100 * (g["other"] == "smoothed").mean() for e, g in ed.groupby("lm_engine")}
    late = [e for e in ("Canary", "Granite") if e in ed_share]
    rest = [v for e, v in ed_share.items() if e not in late]
    out["byEngine"] = least
    out["byEngineMore"] = (
        (f"{' and '.join(late)} were judged on EdAcc pairs only ({' and '.join(f'{ed_share[e]:.0f}%' for e in late)}, "
           f"where the others are {min(rest):.0f} to {max(rest):.0f}% on EdAcc), so compare them with the others with care."
           if late else ""))

    # Limits: the rare-to-common test.
    s = pd.read_csv(ASYMMETRY)
    s = s[(s.corpus == "ALL") & (s.spots_counted == "other side right")].set_index("engine")
    pk, others = s.loc["Parakeet", "swap_more_common_pct"], s.drop("Parakeet")["swap_more_common_pct"]
    out["asymmetry"] = (
        "One sign of smoothing that was looked for did not appear: the language-model engines' word swaps go to a more "
        + ("common word no more often than Parakeet's" if others.max() <= pk else "common word about as often as Parakeet's")
        + f" ({others.min():.0f} to {others.max():.0f}%, against {pk:.0f}%; findings/smoothing/asymmetry.csv).")
    return out


# ---------------------------------------------------------------------------
# The example pairs
# ---------------------------------------------------------------------------

def tie_break(case: str) -> str:
    """A fixed order that is not the file's order, so one recording's part does not fill the list."""
    return hashlib.md5(case.encode("utf-8")).hexdigest()


def eligible(t: pd.DataFrame, letter: str, excluded=()) -> pd.DataFrame:
    """The cases that may be shown under a direction: sure enough, and the judge's labels
    agree with what the heading says."""
    g = t[(t["letter"] == letter) & (t["swap_of"] == "") & ~t["case"].isin(set(excluded))
          & (t["confidence"] >= MIN_CONFIDENCE[letter])]
    if letter == "A":
        g = g[g["parakeet"].isin(["literal", "other_error"]) & (g["other"] == "matches")
              & (g["reference_looks_tidied_or_wrong"] == "no")]
    elif letter == "B":
        g = g[(g["parakeet"] == "matches") & (g["other"] == "smoothed")
              & (g["reference_looks_tidied_or_wrong"] == "no")]
    else:
        g = g[(g["parakeet"] == "literal") & (g["other"] == "matches")]
    return g.assign(tie=g["case"].map(tie_break))


def pick_examples(t: pd.DataFrame, excluded=()) -> dict:
    """The case ids to show: {"A": {data set: [...]}, "B": {data set: [...]}, "C": [...]}.

    A  up to PER_DATASET per data set, each from a different recording. Parakeet's version
       called literal before other_error; a non-word before another word, a name last.
    B  up to PER_DATASET per data set, each from a different recording, taking the smoothing
       types in turn (B_ORDER) and at most B_MOST of one type.
    C  up to C_EXAMPLES over all data sets, one per data set first. Cases where the judge
       doubted the reference come first, then the surer ones, then repeats and cut-off words.
    """
    out = {"A": {}, "B": {}, "C": []}

    a = eligible(t, "A", excluded)
    a = a.assign(rank=(a["parakeet"] != "literal").astype(int) * 10 + a["type"].map(A_TYPE_RANK).fillna(1))
    for corpus, g in a.groupby("corpus"):
        g = g.sort_values(["rank", "tie"]).drop_duplicates("recording")
        out["A"][corpus] = g["case"].head(PER_DATASET).tolist()

    b = eligible(t, "B", excluded)
    for corpus, g in b.groupby("corpus"):
        # A repeated word dropped is a restart deleted; it shows more than a dropped "you know".
        g = g.assign(rank=(g["type"] != "repeat_dropped").astype(int)).sort_values(["rank", "tie"])
        queues = {kind: g[g["smoothing_type"] == kind].to_dict("records") for kind in B_ORDER}
        taken, recordings, count = [], set(), {kind: 0 for kind in B_ORDER}
        moved = True
        while len(taken) < PER_DATASET and moved:
            moved = False
            for kind in B_ORDER:
                if len(taken) >= PER_DATASET or count[kind] >= B_MOST.get(kind, B_MOST_OTHERWISE):
                    continue
                while queues[kind] and queues[kind][0]["recording"] in recordings:
                    queues[kind].pop(0)
                if queues[kind]:
                    row = queues[kind].pop(0)
                    taken.append(row["case"])
                    recordings.add(row["recording"])
                    count[kind] += 1
                    moved = True
        out["B"][corpus] = taken

    c = eligible(t, "C", excluded)
    c = c.assign(doubt=(c["reference_looks_tidied_or_wrong"] != "yes").astype(int),
                 rank=c["type"].map(C_TYPE_RANK).fillna(1))
    c = c.sort_values(["doubt", "confidence", "rank", "tie"], ascending=[True, False, True, True])
    one_each = c.drop_duplicates("corpus")
    rest = c[~c["case"].isin(one_each["case"])].drop_duplicates("recording")
    out["C"] = pd.concat([one_each, rest])["case"].head(C_EXAMPLES).tolist()
    return out


def clock(seconds: float) -> str:
    s = int(seconds)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def around(context: str, words: int) -> dict:
    """A saved context ("... words [[the spot]] words ...") as before, mark and after,
    keeping `words` words either side."""
    before, _, rest = context.partition("[[")
    mark, _, after = rest.partition("]]")
    b, a = before.split(), after.split()
    return {"before": ("… " if len(b) > words else "") + " ".join(b[-words:]),
            "mark": mark.strip(),
            "after": " ".join(a[:words]) + (" …" if len(a) > words else "")}


def named(reason: str, row: dict) -> str:
    """The judge's reason with "Engine 1" and "Engine 2" turned back into the engines' names."""
    return re.sub(r"Engine ([12])", lambda m: row[f"engine_{m.group(1)}"], reason)


#: The examples' clips and timed words, so the page rebuilds without the recordings (24 Nov 2026).
AUDIO = SMOOTHING / "example-audio.json"
CLIP_DIR = CAPSTONE / "site" / "clips" / "smoothing"


def spot_words(words, context: str, start: float, end: float) -> set[int]:
    """The indexes of an engine's words that are the spot: the words marked in `context`, run
    together ("Yoda s" is "Yoda's" here), with the most of the same words beside them, then
    nearest the spot's time ("she she told 'em who she were" has three to choose from).
    Empty when the engine wrote nothing there."""
    c = around(context, 4)
    mark = c["mark"]
    flat = lambda w: re.sub(r"[^a-z0-9]", "", str(w).lower())  # noqa: E731
    want = flat(mark)
    if not want:
        return set()
    near = [i for i, w in enumerate(words) if w.start is not None and start - 6 <= w.start <= end + 6]
    best = None
    for i in near:
        got = ""
        for j in range(i, min(i + 8, len(words))):
            got += flat(words[j].text)
            if got == want:
                before = [flat(w) for w in c["before"].split() if flat(w)]
                after = [flat(w) for w in c["after"].split() if flat(w)]
                beside = [flat(w.text) for w in words[max(0, i - 4):i]], [flat(w.text) for w in words[j + 1:j + 5]]
                same = sum(a == b for a, b in zip(reversed(before), reversed(beside[0]))) + sum(a == b for a, b in zip(after, beside[1]))
                rank = (-same, abs(words[i].start - start))
                if best is None or rank < best[0]:
                    best = (rank, set(range(i, j + 1)))
                break
            if not want.startswith(got):
                break
    return best[1] if best else set()


def cut_example(row: dict, jobs: dict) -> dict | None:
    """One example's clip (two lengths, as on the cards) and its three lines with the words
    timed. The clip is not made for a data set whose audio may not be played (Earnings-22)."""
    import build_site
    import clips
    import lineup
    import soundfile as sf
    job = jobs.get((str(row["part"]), str(row["recording"])))
    if job is None:
        return None
    lined = lineup.load(job)
    start, end = float(row["start"]), float(row["end"])
    p = "1" if str(row["parakeet_is"]) == "1" else "2"
    o = "2" if p == "1" else "1"
    both = [("Parakeet", row[f"context_{p}"]), (row[f"engine_{o}"], row[f"context_{o}"])]
    if any(e not in lined for e, _ in both):
        return None
    duration = sf.info(job["audio"]).duration
    breaks = clips.sentence_breaks([lined[e][3] for e, _ in both])
    long_a, long_b = clips.snap_window(start, end, clips.LONG, breaks, duration)
    short_a, short_b = clips.snap_window(start, end, clips.SHORT, breaks, duration)
    a, b = min(long_a, short_a), max(long_b, short_b)
    clip = None
    if build_site.DATASETS[row["corpus"]].get("clips", True):
        clip = f"clips/smoothing/{row['case']}.mp3"
        clips.cut_clip(Path(job["audio"]), a, b, CAPSTONE / "site" / clip)
        clips.normalize_clip(CAPSTONE / "site" / clip)
    lines = []
    for engine, context in both:
        words = lined[engine][3]
        mark = around(context, 0)["mark"]
        spot = spot_words(words, context, start, end)
        if mark and not spot:
            print(f"  smoothing: {row['case']}: {engine}'s “{mark}” not found in its words; not marked")
        timed = clips.timed_words(words, a, b, spot)
        line = {"who": engine, "w": clips.join_hyphen_pieces(timed) if engine == "Whisper" else timed}
        if not mark:   # the engine wrote nothing at the spot: the gap goes before this time
            line["gap"] = round((start + end) / 2 - a, 2)
        lines.append(build_site.with_normalized(line))
    ref_words = lined["Parakeet"][1]
    times = lineup.reference_times(lined)
    mark = around(row["reference_context"], 0)["mark"]
    marked = build_site.find_passage(ref_words, times, mark, start)
    record = reference_by.reference_line(row["corpus"], job["docket"], job.get("term"),
                                         w=clips.timed_reference(ref_words, times, a, b, marked))
    if not mark:
        record["gap"] = round((start + end) / 2 - a, 2)
    return {"clip": clip, "view": "short",
            "views": [{"key": "short", "label": f"{round(short_b - short_a)} seconds" if clip else "Shorter passage",
                       "from": round(short_a - a, 2), "to": round(short_b - a, 2)},
                      {"key": "long", "label": f"{round(b - a)} seconds" if clip else "Longer passage", "from": 0.0, "to": round(b - a, 2)}],
            "lines": [build_site.with_normalized(record)] + lines}


def example_audio(cases: list[str], t: pd.DataFrame) -> dict:
    """Each shown example's clip and timed words, cut once and kept (AUDIO)."""
    have = json.loads(AUDIO.read_text(encoding="utf-8")) if AUDIO.exists() else {}
    rows = {r["case"]: r for r in t.to_dict("records")}
    todo = [c for c in cases if c not in have
            or (have[c]["clip"] and not (CAPSTONE / "site" / have[c]["clip"]).exists())]
    jobs: dict[str, dict] = {}
    for case in todo:
        corpus = rows[case]["corpus"]
        try:
            if corpus not in jobs:
                import lineup
                jobs[corpus] = {(str(j["term"]), str(j["docket"])): j for j in lineup.recordings(corpus)}
            made = cut_example(rows[case], jobs[corpus])
        except (FileNotFoundError, OSError) as e:   # the laptop without the recordings
            print(f"  smoothing: {case}: no clip ({e})")
            continue
        if made:
            print(f"  smoothing clip: {case} {corpus} {rows[case]['recording']}", flush=True)
            have[case] = made
    have = {c: have[c] for c in sorted(have) if c in cases}
    AUDIO.write_text(json.dumps(have, ensure_ascii=False, indent=0), encoding="utf-8")
    return have


def example(row: dict) -> dict:
    """One example as the page draws it."""
    p = "1" if str(row["parakeet_is"]) == "1" else "2"
    o = "2" if p == "1" else "1"
    return {"corpus": row["corpus"], "start": float(row["start"]), "case": row["case"], "letter": row["letter"], "dataset": CORPORA[row["corpus"]], "recording": row["recording"],
            "at": clock(float(row["start"])), "other": row[f"engine_{o}"],
            "reference": around(row["reference_context"], 14),
            "referenceBy": reference_by.by_line(row["corpus"], str(row["recording"]), str(row.get("part") or "") or None),
            "parakeet": around(row[f"context_{p}"], 6), "otherLine": around(row[f"context_{o}"], 6),
            "smoothing": SMOOTHING_TYPES.get(row["smoothing_type"], "") if row["letter"] == "B" else "",
            "confidence": int(row["confidence"]),
            "referenceDoubt": row["reference_looks_tidied_or_wrong"] == "yes",
            "labels": {"parakeet": row["parakeet"], "other": row["other"]},
            "reason": named(row["reason"], row)}


def strips(t: pd.DataFrame, picked: dict) -> dict:
    """The two examples in the page's opening figure, one for each direction, with four
    words either side of the spot. Recovered: the first example the page shows. Overrode:
    the first example where the other engine left out a restart or filler the reference
    has (its version of the spot is empty), or else the first overrode example."""
    rows = {r["case"]: r for r in t.to_dict("records")}
    a = [c for corpus in CORPORA for c in picked["A"].get(corpus, [])]
    b = [c for corpus in CORPORA for c in picked["B"].get(corpus, [])]

    def dropped(case: str) -> bool:
        r = rows[case]
        o = "2" if str(r["parakeet_is"]) == "1" else "1"
        return r["smoothing_type"] == "restart_or_filler_deleted" and not around(r[f"context_{o}"], 0)["mark"]

    def short(case: str) -> dict:
        e = example(rows[case])
        r = rows[case]
        p = "1" if str(r["parakeet_is"]) == "1" else "2"
        o = "2" if p == "1" else "1"
        e.update(reference=around(r["reference_context"], 4), parakeet=around(r[f"context_{p}"], 4),
                 otherLine=around(r[f"context_{o}"], 4))
        return e
    out = {}
    if a:
        out["A"] = short(a[0])
    if b:
        out["B"] = short(next((c for c in b if dropped(c)), b[0]))
    return out


def examples(t: pd.DataFrame, excluded=None) -> dict:
    if excluded is None:
        check_excluded(t)
        excluded = EXCLUDED
    picked = pick_examples(t, excluded)
    rows = {r["case"]: r for r in t.to_dict("records")}
    per = [{"key": corpus, "name": name,
            "A": [example(rows[c]) for c in picked["A"].get(corpus, [])],
            "B": [example(rows[c]) for c in picked["B"].get(corpus, [])]}
           for corpus, name in CORPORA.items()]
    return {"datasets": per, "C": [example(rows[c]) for c in picked["C"]], "excluded": len(excluded),
            "strips": strips(t, picked),
            "perDataset": PER_DATASET,
            "short": any(len(d[letter]) < PER_DATASET for d in per for letter in "AB")}


def pair_counts(t: pd.DataFrame) -> list[dict]:
    """How many sampled pairs got each pair of labels, by direction, data set and engine: what
    the page's charts add up for the chosen engines and data sets (24 Nov 2026)."""
    first = t[(t["swap_of"] == "") & t["letter"].isin(["A", "B"])]
    g = first.groupby(["letter", "corpus", "lm_engine", "parakeet", "other", "smoothing_type"]).size()
    return [{"letter": k[0], "corpus": k[1], "engine": k[2], "parakeet": k[3], "other": k[4], "type": k[5], "n": int(n)}
            for k, n in g.items()]


def page_data(clips: bool = False) -> dict:
    """Everything tools/site_page/smoothing.html shows. With `clips`, each example comes with
    its audio (tools/build_site.py; the tests ask without)."""
    t = judged()
    shown = examples(t)
    if clips:
        every = [e for d in shown["datasets"] for e in d["A"] + d["B"]] + shown["C"] + list(shown["strips"].values())
        made = example_audio(list(dict.fromkeys(e["case"] for e in every)), t)
        for e in every:
            e["audio"] = made.get(e["case"])
    return {"counts": pair_counts(t), "types": SMOOTHING_TYPES, "engines": ENGINES, "restarts": restarts_kept(), "rates": rates(),
            "datasets": [{"key": k, "name": n} for k, n in CORPORA.items()],
            "judge": judge_tables(t), "examples": shown,
            "minConfidence": MIN_CONFIDENCE, "text": sentences(t)}


if __name__ == "__main__":
    # Print the chosen examples, to read them before the page goes out.
    import sys
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    d = page_data()

    def show(e: dict) -> None:
        line = lambda x: f"{x['before']} [[{x['mark']}]] {x['after']}"  # noqa: E731
        print(f"  {e['case']}  {e['dataset']}, {e['recording']}, {e['at']}  conf {e['confidence']}  {e['smoothing']}"
              f"{'  REFERENCE DOUBTED' if e['referenceDoubt'] else ''}")
        print(f"    Reference: {line(e['reference'])}\n    Parakeet:  {line(e['parakeet'])}")
        print(f"    {e['other']}: {line(e['otherLine'])}\n    Judge: {e['reason']}\n")

    for per in d["examples"]["datasets"]:
        for letter in "AB":
            print(f"== {per['name']} {letter}")
            for e in per[letter]:
                show(e)
    print("== C")
    for e in d["examples"]["C"]:
        show(e)
    print(json.dumps(d["judge"], indent=1)[:3000])
