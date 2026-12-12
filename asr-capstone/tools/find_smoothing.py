"""Places where Parakeet and the engines with a strong language model part ways.

The question: does an engine's design show in the kind of error it makes? Parakeet is
a transducer. The part of it that looks at the words already written is tiny (about
12M parameters). Qwen3, Nemotron, Whisper, Canary and Granite all write their text
with a much bigger language model (see engine-architectures.md). The guess is that a
strong language model "smooths": it writes fluent, usual text, which sometimes rescues
an unclear word and sometimes overrides what was really said. Parakeet should do the
opposite: stay near the sound, and write garble or a non-word when it is unsure.

This tool lists every short spot (up to three reference tokens, as
find_meaning_changes.py does) where Parakeet and at least one of the other engines
come out differently against the reference, and sorts each into a direction:

  lm_recovered   Parakeet differs from the reference; at least one language-model
                 engine wrote exactly what the reference has.
  lm_overrode    Parakeet wrote exactly what the reference has; at least one
                 language-model engine wrote something else.
  parakeet_alone_vs_reference
                 Parakeet differs and EVERY other engine matches the reference, and
                 what Parakeet did is the kind of thing a transcriber tidies away (it
                 has a repeated word, a cut-off word or a small extra word the
                 reference lacks, or another form of the same word). Parakeet may be
                 right about the sound here. Text cannot settle it: this is a list to
                 listen to. Spots where the Sonnet judge doubted the reference and
                 Parakeet differs are put here too, flagged.

Every recording comes from tools/lineup.py, already lined up word by word and cached.
In each engine's line-up a run of differences next to each other is one edit. Short
edits of all engines are merged where they overlap, and that is a spot. At each spot
every engine is one of:

  match     it wrote the reference's tokens, nothing more, nothing less
  differs   it has a short edit there
  unclear   its differences there run on past the spot (a longer garbled or
            overlapped stretch); it is not counted either way

Spots in overlapping talk are left out the same way find_meaning_changes.py does it.

For each engine that differs the tool works out a few simple things. None of them
is proof of anything; they are there so the pile can be counted and sorted.

  non-word     a word it wrote that is "not known": seen fewer than twice in all
               the references and fewer than five times in the references and
               every engine's output together
  freq_ratio   how common the word it wrote is next to the word the reference has,
               counted in the references of all four data sets (the rarest changed
               word on each side). Above 1: it wrote a more usual word.
  sound_alike  0 to 1, how alike the letters of the two sides are (difflib). Rough:
               letters, not sounds.
  type         a guess from the list in TYPES below.

IMPORTANT: design is not the only thing that differs between these engines. They
were also trained on different kinds of transcript (word-for-word or tidied), and
Nemotron is told to transcribe verbatim. So a difference here is "consistent with"
the design, never proof of it. Everything is text only; nothing was listened to.

Usage:
    python tools/find_smoothing.py                  # every data set
    python tools/find_smoothing.py --corpus scotus
    python tools/find_smoothing.py --limit 3        # first 3 recordings of each part

Writes findings/smoothing/pairs.csv.gz (one row per spot), counts.csv, types.csv and
asymmetry.csv. Processor only; about two minutes with the line-up cache full. A --limit or --corpus
run writes to the same files, so run it whole again afterwards.
"""

from __future__ import annotations

import argparse
import difflib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crowd  # noqa: E402
import find_meaning_changes as fm  # noqa: E402
import lineup  # noqa: E402

FINDINGS = lineup.CAPSTONE / "findings"
OUT = FINDINGS / "smoothing"

WEAK = "Parakeet"                                   # the one engine with a tiny text side
STRONG = ["Qwen3", "Nemotron", "Whisper", "Canary", "Granite"]
ENGINES = [WEAK] + STRONG

MAX_TOKENS = 3      # a spot's edits are at most this long on each side
MAX_GROWN = 4       # and the spot at most this long once whole words are taken
CONTEXT = 8         # words shown either side
KNOWN_IN_REFERENCES = 2   # a word is "known" if the references have it this often,
KNOWN_ANYWHERE = 5        # or references and engine outputs together this often
MUCH = 5.0          # "much more common" means at least this many times as common

#: The type guesses, in the order they are tried.
TYPES = {
    "aae_standardized": "an African American English feature the edits finder marks as standardized here",
    "name": "a name on either side",
    "number": "a number on either side",
    "repeat_dropped": "the reference has a word or phrase twice in a row (a restart); the engine wrote it once",
    "repeat_added": "the engine has a word or phrase twice in a row; the reference has it once",
    "cutoff_added": "the engine has an extra piece that is the start of the next word (a cut-off word)",
    "filler_dropped": "only a filler or a listener's noise left out (hm, mm, uh-huh)",
    "filler_added": "only a filler or a listener's noise put in",
    "small_word_dropped": "only small words left out (a, the, is, that ...)",
    "small_word_added": "only small words put in",
    "word_dropped": "a content word left out",
    "word_added": "a content word put in",
    "non_word": "the engine wrote a word that is not known (see KNOWN_ above)",
    "short_form": "a spoken short form against its full form ('em/them, cause/because)",
    "word_form": "another form of the same word (walk/walked, is/are, come/came): grammar or agreement",
    "small_word_swap": "one small word for another (a/the, in/on, that/this)",
    "rare_to_common": "a different word, at least 5 times as common as the reference's",
    "common_to_rare": "a different word, at most a fifth as common as the reference's",
    "other_word": "a different word of similar frequency",
    "other": "anything else (several words changed at once)",
}
#: What Parakeet has to have done for a spot to go on the listening list.
LITERAL_LOOKING = {"repeat_added", "cutoff_added", "small_word_added", "word_form", "short_form"}

#: Fillers the standard rule does not already take out before the line-up.
FILLERS = crowd.FILLERS | crowd.BACKCHANNELS | {"hm", "mmhmm", "uhhuh", "erm", "eh", "em", "mmm", "ha", "aw"}
SMALL = crowd.FUNCTION_WORDS | crowd.DISCOURSE | crowd.REPLIES | {"nope", "nah", "yep", "yup"}
SHORT_FORMS = [set(f.split()) for f in [
    "em them", "cause because cuz", "til till until", "ya you", "yall you", "round around",
    "bout about", "nah no", "yep yes yeah yup", "ok okay", "gotta got", "lemme let", "outta out",
    "kinda kind", "sorta sort", "dunno know", "alright right", "an and", "nope no"]]
GRAMMAR_SETS = [set(f.split()) for f in [
    "is are was were am be been", "has have had", "do does did", "a an the", "this that these those",
    "he she they it", "his her their its", "him her them", "will would", "can could"]]


# ---------------------------------------------------------------------------
# One engine's line-up, turned into things that are easy to look up
# ---------------------------------------------------------------------------

def view(alignment) -> dict:
    """Where each gap in the reference falls in the engine's tokens, and its edits.

    Gap g is the place just before reference token g. left[g] is the engine token
    index where that gap starts and right[g] where it ends; they differ only when the
    engine put words in there. A stretch of reference tokens S..E then lines up with
    engine tokens left[S]..left[E] (words put in before each token go with it).
    runs are the edits: (ref_start, ref_end, hyp_start, hyp_end) for each run of
    differences next to each other.
    """
    n = len(alignment.reference.tokens)
    left, right = [0] * (n + 1), [0] * (n + 1)
    ref_of = [None] * len(alignment.hypothesis.tokens)
    runs, run = [], None
    for c in alignment.chunks:
        if c.kind == "insert":
            left[c.ref_start], right[c.ref_start] = c.hyp_start, c.hyp_end
        else:
            for k, i in enumerate(range(c.ref_start, c.ref_end)):
                # a deleted token has no engine token; an equal or swapped one has its own
                at = c.hyp_start if c.kind == "delete" else c.hyp_start + k
                if right[i] == 0 or left[i] == right[i]:
                    left[i] = right[i] = at
                else:
                    right[i] = at
                if c.kind != "delete":
                    ref_of[at] = i
            left[c.ref_end] = right[c.ref_end] = c.hyp_end
        if c.kind == "equal":
            if run:
                runs.append(tuple(run))
            run = None
        elif run is None:
            run = [c.ref_start, c.ref_end, c.hyp_start, c.hyp_end]
        else:
            run[1], run[3] = c.ref_end, c.hyp_end
    if run:
        runs.append(tuple(run))
    return {"left": left, "right": right, "ref_of": ref_of, "runs": runs}


def touches(run: tuple, s: int, e: int) -> bool:
    """Whether an edit belongs to the spot S..E. Words put in at a gap go with the
    reference token after the gap; an empty spot is just the gap itself."""
    rs, re_ = run[0], run[1]
    if s == e:
        return rs <= s <= re_ if rs < re_ else rs == s
    return rs < e and re_ > s if rs < re_ else s <= rs < e


def merge(spans: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Short edits of all engines, merged where they overlap or start together."""
    out = []
    for s, e in sorted(set(spans)):
        if out and (s < out[-1][1] or s == out[-1][0]):
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def engine_tokens(v: dict, s: int, e: int) -> tuple[int, int]:
    """The engine token range lined up with reference tokens S..E."""
    return (v["left"][s], v["right"][s]) if s == e else (v["left"][s], v["left"][e])


def same_number(ref: list[str], hyp: list[str]) -> bool:
    """The same number written another way ("13.3" and "thirteen point three",
    "1897" and "eighteen ninety seven"), with the same words around it."""
    is_number = lambda t: any(ch.isdigit() for ch in t) or fm.is_number(t)
    nums_ref = [t for t in ref if is_number(t)]
    nums_hyp = [t for t in hyp if is_number(t)]
    if not nums_ref or not nums_hyp:
        return False
    rest = lambda tokens: [t for t in tokens if not is_number(t) and t not in ("point", "and")]
    if rest(ref) != rest(hyp):
        return False
    digits = lambda tokens: "".join(ch for t in tokens for ch in t if ch.isdigit())
    return digits(nums_ref) == digits(nums_hyp) or fm.same_number(
        fm.number_readings(nums_ref), fm.number_readings(nums_hyp))


def whole_words(source: list[int], raw: list[str], tokens: list[str], t0: int, t1: int) -> tuple[int, int]:
    """The raw words behind tokens t0..t1. Two words the line-up joined into one
    token ("sky chain" lined up with "skytrain") are both taken, by adding words
    until their letters cover the tokens'."""
    if t1 <= t0:
        k = source[t0] if t0 < len(source) else len(raw)
        return k, k
    k0, k1 = source[t0], source[t1 - 1] + 1
    limit = source[t1] if t1 < len(source) else len(raw)
    want = len(fm.letters(tokens[t0:t1]))
    while k1 < limit and len(fm.letters([w.lower() for w in raw[k0:k1]])) < want:
        k1 += 1
    return k0, k1


def bracket(words: list[str], k0: int, k1: int) -> str:
    text = words[max(0, k0 - CONTEXT):k0] + ["["] + words[k0:k1] + ["]"] + words[k1:k1 + CONTEXT]
    return " ".join(text).replace("[ ", "[").replace(" ]", "]")


# ---------------------------------------------------------------------------
# One recording
# ---------------------------------------------------------------------------

def one(job: dict) -> dict:
    """Every spot in one recording, plus its word counts for the frequency table."""
    lined = fm.load(job)
    names = [n for n in ENGINES if n in lined]
    transcript, reference_words, first, _ = lined[names[0]]
    ref_tok, ref_src = first.reference.tokens, first.reference.source_index
    turns = lineup.word_turns(transcript)
    times = lineup.reference_times(lined)
    lower_words = ({w.strip(".,?!;:-'\"") for w in reference_words if w[:1].islower()}
                   if crowd.can_spot_names(reference_words) else None)
    views = {n: view(lined[n][2]) for n in names}
    hyp_tok = {n: lined[n][2].hypothesis.tokens for n in names}
    hyp_src = {n: lined[n][2].hypothesis.source_index for n in names}
    raw = {n: [w.text.strip() for w in lined[n][3]] for n in names}

    counts = {"reference": Counter(ref_tok), "engines": Counter()}
    for n in names:
        counts["engines"].update(hyp_tok[n])

    short = [(r[0], r[1]) for n in names for r in views[n]["runs"]
             if r[1] - r[0] <= MAX_TOKENS and r[3] - r[2] <= MAX_TOKENS]
    rows, last_end = [], -1
    for s, e in merge(short):
        # Take whole words: "can't" is two tokens ("can not") and must stay together,
        # on the reference side and on each engine's side.
        for _ in range(3):
            while e > s and s > 0 and ref_src[s - 1] == ref_src[s]:
                s -= 1
            while e > s and e < len(ref_tok) and ref_src[e] == ref_src[e - 1]:
                e += 1
            for n in names:
                v = views[n]
                if not any(touches(r, s, e) for r in v["runs"]):
                    continue
                h0, h1 = engine_tokens(v, s, e)
                while h1 > h0 and h0 > 0 and hyp_src[n][h0 - 1] == hyp_src[n][h0]:
                    h0 -= 1
                    if v["ref_of"][h0] is not None:
                        s = min(s, v["ref_of"][h0])
                while h1 > h0 and h1 < len(hyp_tok[n]) and hyp_src[n][h1] == hyp_src[n][h1 - 1]:
                    h1 += 1
                    if v["ref_of"][h1 - 1] is not None:
                        e = max(e, v["ref_of"][h1 - 1] + 1)
        if e - s > MAX_GROWN or s < last_end:
            continue
        ref = ref_tok[s:e]

        # Each engine: match, differs or unclear.
        status, tokens, span = {}, {}, {}
        for n in names:
            v = views[n]
            h0, h1 = engine_tokens(v, s, e)
            mine = [r for r in v["runs"] if touches(r, s, e)]
            tokens[n], span[n] = hyp_tok[n][h0:h1], (h0, h1)
            if not mine or fm.letters(tokens[n]) == fm.letters(ref) or same_number(ref, tokens[n]):
                status[n] = "match"
            elif any(r[0] < s or r[1] > e or r[1] - r[0] > MAX_GROWN or r[3] - r[2] > MAX_GROWN
                     for r in mine):
                status[n] = "unclear"
            else:
                status[n] = "differs"
        strong = [n for n in names if n != WEAK]
        if status[WEAK] == "differs" and any(status[n] == "match" for n in strong):
            side = "parakeet_differs"
        elif status[WEAK] == "match" and any(status[n] == "differs" for n in strong):
            side = "lm_differs"
        else:
            continue

        # Where it is in the reference's own words, and when.
        w0, w1 = whole_words(ref_src, reference_words, ref_tok, s, e)
        start = times[min(w0, len(times) - 1)] if times else 0.0
        end = max(start, times[min(w1, len(times) - 1)]) if times else 0.0

        # Overlapping talk, as find_meaning_changes.py leaves it out.
        around = range(w0, w1) if w1 > w0 else range(max(0, w0 - 1), min(len(turns), w0 + 1))
        in_turns = {turns[w] for w in around if w < len(turns)}
        # Two people only if the lines are two speakers' (CORAAL breaks one speaker's talk
        # into many lines; until 18 Nov 2026 every break counted as a change of speaker).
        if not in_turns or len({transcript.turns[t].speaker for t in in_turns}) > 1:
            continue
        in_turns = {min(in_turns)}
        if job["corpus"] == "scotus":
            if any(crowd.near_interruption(reference_words, w)
                   for w in range(max(0, w0 - 1), min(len(reference_words), w1 + 1))):
                continue
        elif fm.speaker_overlap(transcript, next(iter(in_turns)), start, end + 0.01):
            continue
        last_end = e

        record = " ".join(reference_words[w0:w1])
        row = {"corpus": job["corpus"], "part": job["term"], "recording": job["docket"],
               "start": round(start, 2), "end": round(end, 2), "side": side,
               "record": record, "record_tokens": " ".join(ref),
               "record_context": bracket(reference_words, w0, w1),
               "before": " ".join(ref_tok[max(0, s - 4):s]), "after": " ".join(ref_tok[e:e + 4]),
               "ref_token": s,
               # "Uh-huh." and "Nope." have a capital and are never written small, but are no name.
               "name": bool(lower_words is not None and crowd.looks_like_a_name(record, lower_words)
                            and not all(t in FILLERS | SMALL for t in ref))}
        for n in names:
            h0, h1 = span[n]
            k0, k1 = whole_words(hyp_src[n], raw[n], hyp_tok[n], h0, h1)
            row[f"text_{n}"] = " ".join(raw[n][k0:k1])
            row[f"tokens_{n}"] = " ".join(tokens[n])
            row[f"status_{n}"] = status[n]
            # Its context only where it differs or is Parakeet: a match reads as the record.
            row[f"context_{n}"] = bracket(raw[n], k0, k1) if status[n] != "match" or n == WEAK else ""
            if status[n] == "differs":
                # The engine's own words either side, to see a word it wrote twice.
                row[f"near_{n}"] = (" ".join(hyp_tok[n][max(0, h0 - 4):h0]) + "|"
                                    + " ".join(hyp_tok[n][h1:h1 + 4]))
                # The engine's own clock, to find the same spot in the judge's files.
                words = lined[n][3]
                at = words[k0] if k0 < len(words) else (words[-1] if words else None)
                row[f"clock_{n}"] = at.start if at is not None and at.start is not None else start
                if lower_words is not None and any(
                        fm.capitalised_mid_sentence(words, k, lower_words) for k in range(k0, k1)):
                    row["name"] = True
        rows.append(row)
    return {"rows": rows, "counts": counts, "corpus": job["corpus"], "ref_tokens": len(ref_tok)}


# ---------------------------------------------------------------------------
# The simple features
# ---------------------------------------------------------------------------

def said_twice(piece: list[str], before: list[str], after: list[str]) -> bool:
    """Whether these tokens are the same as the ones right before or right after them."""
    k = len(piece)
    return bool(piece) and (before[-k:] == piece or after[:k] == piece)


def left_out(longer: list[str], shorter: list[str]) -> list[tuple[int, list[str]]] | None:
    """If `shorter` is `longer` with some stretches taken out, those stretches (with
    where each starts in `longer`); otherwise None."""
    matcher = difflib.SequenceMatcher(None, longer, shorter, autojunk=False)
    pieces = []
    for op, i0, i1, j0, j1 in matcher.get_opcodes():
        if op == "delete":
            pieces.append((i0, longer[i0:i1]))
        elif op != "equal":
            return None
    return pieces


def same_group(a: str, b: str, groups: list[set]) -> bool:
    return any(a in g and b in g for g in groups)


def describe(ref: list[str], hyp: list[str], before: list[str], after: list[str],
             hyp_before: list[str], hyp_after: list[str], ref_count: Counter, known: set) -> dict:
    """The type guess and the three numbers for one engine at one spot."""
    gone = [t for t in ref if t not in hyp]
    new = [t for t in hyp if t not in ref]
    out = {"type": "other", "non_word": any(t not in known and not t.isdigit() for t in new),
           "freq_ratio": None, "sound_alike": None}
    if gone and new:
        rare_ref = min(ref_count[t] for t in gone)
        rare_hyp = min(ref_count[t] for t in new)
        out["freq_ratio"] = float(f"{(rare_hyp + 1) / (rare_ref + 1):.3g}")
        out["sound_alike"] = round(difflib.SequenceMatcher(
            None, "".join(gone), "".join(new), autojunk=False).ratio(), 2)

    if any(ch.isdigit() for t in ref + hyp for ch in t):
        out["type"] = "number"
        return out
    dropped = left_out(ref, hyp)
    if dropped:
        if all(said_twice(p, (before + ref)[:len(before) + i], (ref + after)[i + len(p):])
               for i, p in dropped):
            out["type"] = "repeat_dropped"
        elif all(t in FILLERS for _, p in dropped for t in p):
            out["type"] = "filler_dropped"
        elif all(t in SMALL for _, p in dropped for t in p):
            out["type"] = "small_word_dropped"
        else:
            out["type"] = "word_dropped"
        return out
    added = left_out(hyp, ref)
    if added:
        nxt = lambda i, p: ((hyp + hyp_after)[i + len(p):] or [""])[0]
        if all(said_twice(p, (hyp_before + hyp)[:len(hyp_before) + i], (hyp + hyp_after)[i + len(p):])
               for i, p in added):
            out["type"] = "repeat_added"
        elif all(len(p) == 1 and len(p[0]) < len(nxt(i, p)) and nxt(i, p).startswith(p[0])
                 and (len(p[0]) >= 2 or p[0] not in ("a", "i")) for i, p in added):
            out["type"] = "cutoff_added"
        elif all(t in FILLERS for _, p in added for t in p):
            out["type"] = "filler_added"
        elif out["non_word"]:
            out["type"] = "non_word"
        elif all(t in SMALL for _, p in added for t in p):
            out["type"] = "small_word_added"
        else:
            out["type"] = "word_added"
        return out
    if out["non_word"]:
        out["type"] = "non_word"
    elif len(gone) == 1 and len(new) == 1:
        a, b = gone[0], new[0]
        if same_group(a, b, SHORT_FORMS):
            out["type"] = "short_form"
        elif same_group(a, b, GRAMMAR_SETS) or same_group(a, b, fm.VERB_FORMS) or (
                crowd.same_word_new_ending(a, b) or crowd.strip_ending(a) == crowd.strip_ending(b)):
            out["type"] = "word_form"
        elif a in SMALL and b in SMALL:
            out["type"] = "small_word_swap"
        elif out["freq_ratio"] >= MUCH:
            out["type"] = "rare_to_common"
        elif out["freq_ratio"] <= 1 / MUCH:
            out["type"] = "common_to_rare"
        else:
            out["type"] = "other_word"
    return out


# ---------------------------------------------------------------------------
# What is already known about a spot: the judge's answers, the edits finder
# ---------------------------------------------------------------------------

def judge_answers() -> dict:
    """Sonnet's text-only answers, by (data set, recording, engine): a list of
    (start, record letters, engine letters, answers). The cases are found again by
    their text and time, because some case lists were made before the candidates
    were last rebuilt."""
    found = defaultdict(list)
    files = [(FINDINGS / "judge" / "full-v1.csv",
              FINDINGS / "judge" / "answers-claude-sonnet-5-5-full-v1.csv"),
             (FINDINGS / "with-nemotron" / "judge" / "nemotron-v1.csv",
              FINDINGS / "with-nemotron" / "judge" / "answers-claude-sonnet-5-5-nemotron-v1.csv")]
    for cases_file, answers_file in files:
        if not cases_file.exists() or not answers_file.exists():
            continue
        cases = pd.read_csv(cases_file, dtype=str).fillna("")
        answers = pd.read_csv(answers_file, dtype=str).fillna("")
        answers = answers[answers["ask"].isin(["meaning", "cause"]) & (answers["valid"] == "True")]
        by_case = defaultdict(dict)
        for a in answers.itertuples():
            try:
                by_case[a.case].update(json.loads(a.answer))
            except ValueError:
                pass
        for c in cases.itertuples():
            if c.case in by_case and c.start:
                found[(c.corpus, c.recording, c.engine)].append(
                    (float(c.start), fm.letters(c.record.lower().split()),
                     fm.letters(c.engine_wrote.lower().split()), by_case[c.case]))
    return found


def standardized_places() -> dict:
    """Where the edits finder says an engine standardized an African American
    English feature: (recording, engine) -> list of (start, record tokens)."""
    path = FINDINGS / "failures" / "edits" / "dialect-instances.csv"
    found = defaultdict(list)
    if path.exists():
        table = pd.read_csv(path, dtype=str).fillna("")
        for r in table[table["outcome"] == "standardised"].itertuples():
            found[(r.recording, r.engine)].append((float(r.start), set(r.record_tokens.split())))
    return found


# ---------------------------------------------------------------------------
# Every recording
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--corpus", nargs="+", choices=list(lineup.PARTS), default=list(lineup.PARTS))
    parser.add_argument("--limit", type=int, help="only the first N recordings of each part")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    started = time.monotonic()
    jobs = []
    for corpus in args.corpus:
        seen = Counter()
        for job in lineup.recordings(corpus):
            seen[job["term"]] += 1
            if not args.limit or seen[job["term"]] <= args.limit:
                jobs.append(job)
    rows, ref_count, any_count, ref_tokens, recordings = [], Counter(), Counter(), Counter(), Counter()
    with ProcessPoolExecutor(min(8, args.workers)) as pool:
        for number, result in enumerate(pool.map(one, jobs, chunksize=4), 1):
            rows += result["rows"]
            ref_count.update(result["counts"]["reference"])
            any_count.update(result["counts"]["reference"])
            any_count.update(result["counts"]["engines"])
            ref_tokens[result["corpus"]] += result["ref_tokens"]
            recordings[result["corpus"]] += 1
            if number % 50 == 0 or number == len(jobs):
                print(f"[{number}/{len(jobs)}] {len(rows)} spots "
                      f"{(time.monotonic() - started) / 60:.1f} min", flush=True)
    known = {t for t, n in any_count.items() if n >= KNOWN_ANYWHERE or ref_count[t] >= KNOWN_IN_REFERENCES}

    judged, standardized = judge_answers(), standardized_places()
    out = []
    for row in rows:
        ref = row["record_tokens"].split()
        before, after = row.pop("before").split(), row.pop("after").split()
        differs = [n for n in ENGINES if row.get(f"status_{n}") == "differs"]
        labels, causes, doubt = [], [], False
        for n in differs:
            hyp = row[f"tokens_{n}"].split()
            hyp_before, hyp_after = (part.split() for part in row.pop(f"near_{n}").split("|"))
            d = describe(ref, hyp, before, after, hyp_before, hyp_after, ref_count, known)
            clock = row.pop(f"clock_{n}")
            if row["name"]:
                d["type"] = "name"
            # The feature's own words must be in the spot (or beside it, if the spot is
            # only words the engine put in).
            near = set(ref) if ref else set(before[-1:] + after[:1])
            if any(abs(t - clock) <= 2.0 and tokens & near
                   for t, tokens in standardized.get((row["recording"], n), [])):
                d["type"] = "aae_standardized"
            row[f"type_{n}"] = d["type"]
            row[f"_{n}"] = d
            # The judge's answer for this engine at this spot, if it was asked.
            mine = (fm.letters(row["record"].lower().split()), fm.letters(row[f"text_{n}"].lower().split()))
            for t, rec, eng, answer in judged.get((row["corpus"], row["recording"], n), []):
                if abs(t - clock) <= 3.0 and (rec, eng) == mine:
                    row[f"_{n}"]["sonnet"] = answer.get("meaning", "")
                    labels.append(f"{n}:{answer.get('meaning', '')}")
                    if answer.get("cause"):
                        causes.append(f"{n}:{answer['cause']}")
                    doubt = doubt or answer.get("reference_doubt") == "yes"
                    break
        row["sonnet_meaning"], row["sonnet_cause"] = "; ".join(labels), "; ".join(causes)
        row["reference_doubt"] = "yes" if doubt else ("no" if labels else "")
        others = [n for n in STRONG if f"status_{n}" in row]
        row["match"] = " ".join(n for n in ENGINES if row.get(f"status_{n}") == "match")
        row["differ"] = " ".join(differs)
        row["alone"] = len(differs) == 1 and all(
            row.get(f"status_{n}") == "match" for n in [WEAK] + others if n != differs[0])

        # The direction, and the engine whose features the row shows.
        if row["side"] == "parakeet_differs":
            key = WEAK
            literal = row["alone"] and row[f"type_{WEAK}"] in LITERAL_LOOKING
            row["direction"] = "parakeet_alone_vs_reference" if literal or doubt else "lm_recovered"
        else:
            if doubt:
                continue            # the reference itself is in doubt: not a fair example
            wrote = Counter(row[f"tokens_{n}"] for n in differs)
            key = max(differs, key=lambda n: (wrote[row[f"tokens_{n}"]], -ENGINES.index(n)))
            row["direction"] = "lm_overrode"
        d = row[f"_{key}"]
        row.update({"key_engine": key, "type": d["type"], "non_word": d["non_word"],
                    "freq_ratio": d["freq_ratio"], "sound_alike": d["sound_alike"]})
        out.append(row)

    columns = (["corpus", "part", "recording", "start", "end", "direction", "key_engine", "type",
                "record"] + [f"text_{n}" for n in ENGINES]
               + ["match", "differ", "alone", "non_word", "freq_ratio", "sound_alike",
                  "sonnet_meaning", "sonnet_cause", "reference_doubt", "record_context"]
               + [f"context_{n}" for n in ENGINES] + [f"type_{n}" for n in ENGINES]
               + ["record_tokens", "ref_token"])
    table = pd.DataFrame(out).sort_values(["corpus", "part", "recording", "ref_token"])
    OUT.mkdir(parents=True, exist_ok=True)
    # Gzipped: about a quarter of a million rows. pandas reads it as it is.
    # (mtime 0 so the same rows always give the same file.)
    table.to_csv(OUT / "pairs.csv.gz", index=False, columns=[c for c in columns if c in table],
                 compression={"method": "gzip", "mtime": 0})

    # ----- counts.csv: how many, and per 1,000 reference words -----
    count_rows, type_rows, test_rows = [], [], []
    for corpus in list(args.corpus) + ["ALL"]:
        part = table if corpus == "ALL" else table[table["corpus"] == corpus]
        words = sum(ref_tokens.values()) if corpus == "ALL" else ref_tokens[corpus]
        if not words:
            continue
        # Canary and Granite ran on EdAcc only, so their rates are over EdAcc's words.
        engine_words = {n: sum(ref_tokens[c] for c in ref_tokens
                               if (corpus in ("ALL", c)) and (n not in ("Canary", "Granite") or c == "edacc"))
                        for n in STRONG}
        for direction in ["lm_recovered", "lm_overrode", "parakeet_alone_vs_reference"]:
            here = part[part["direction"] == direction]
            count_rows.append({"corpus": corpus, "direction": direction, "engine": "any",
                               "spots": len(here), "reference_words": words,
                               "per_1000_words": round(1000 * len(here) / words, 2)})
            wanted = "differs" if direction == "lm_overrode" else "match"
            for n in STRONG:
                if f"status_{n}" not in here or not engine_words[n]:
                    continue
                k = int((here[f"status_{n}"] == wanted).sum())
                if not here[f"status_{n}"].notna().any():
                    continue
                count_rows.append({"corpus": corpus, "direction": direction, "engine": n, "spots": k,
                                   "reference_words": engine_words[n],
                                   "per_1000_words": round(1000 * k / engine_words[n], 2)})

        # ----- one line per engine: what its own differences look like -----
        for n in ENGINES:
            if n == WEAK:
                mine = [r for r in out if r["side"] == "parakeet_differs"]
            else:
                mine = [r for r in out if r["side"] == "lm_differs" and r.get(f"status_{n}") == "differs"]
            mine = [r for r in mine if corpus in ("ALL", r["corpus"])]
            for which, group in [("other side right", mine),
                                 ("only this engine differs", [r for r in mine if r["alone"]])]:
                if not group:
                    continue
                d = [r[f"_{n}"] for r in group]
                swaps = [x for x in d if x["freq_ratio"] is not None and x["type"] not in ("name", "number")]
                labelled = [x["sonnet"] for x in d if x.get("sonnet")]
                share = lambda k, of: round(100 * k / of, 1) if of else None
                types = Counter(x["type"] for x in d)
                test_rows.append({
                    "corpus": corpus, "engine": n, "spots_counted": which, "differences": len(d),
                    "word_swaps": len(swaps),
                    "swap_more_common_pct": share(sum(x["freq_ratio"] > 1 for x in swaps), len(swaps)),
                    "swap_much_more_common_pct": share(sum(x["freq_ratio"] >= MUCH for x in swaps), len(swaps)),
                    "swap_much_rarer_pct": share(sum(x["freq_ratio"] <= 1 / MUCH for x in swaps), len(swaps)),
                    "median_log10_freq_ratio": round(pd.Series(
                        [math.log10(x["freq_ratio"]) for x in swaps]).median(), 2) if swaps else None,
                    "non_word_pct": share(sum(x["non_word"] for x in d), len(d)),
                    "median_sound_alike": round(pd.Series([x["sound_alike"] for x in swaps]).median(), 2)
                    if swaps else None,
                    "sonnet_labelled": len(labelled),
                    "sonnet_garbled_pct": share(labelled.count("garbled"), len(labelled)),
                    "sonnet_changed_or_opposite_pct": share(
                        labelled.count("changed") + labelled.count("opposite"), len(labelled)),
                    "sonnet_same_or_reworded_pct": share(
                        labelled.count("same") + labelled.count("reworded"), len(labelled)),
                })
                for kind in TYPES:
                    type_rows.append({"corpus": corpus, "engine": n, "spots_counted": which,
                                      "type": kind, "differences": types[kind],
                                      "pct": share(types[kind], len(d)),
                                      "per_1000_words": round(
                                          1000 * types[kind] / (words if n == WEAK else engine_words[n]), 3)})
    pd.DataFrame(count_rows).to_csv(OUT / "counts.csv", index=False)
    pd.DataFrame(test_rows).to_csv(OUT / "asymmetry.csv", index=False)
    pd.DataFrame(type_rows).to_csv(OUT / "types.csv", index=False)

    dropped = sum(1 for r in rows if r["side"] == "lm_differs" and r["reference_doubt"] == "yes")
    with_label = int((table["sonnet_meaning"] != "").sum())
    print(f"\n{sum(recordings.values())} recordings, {sum(ref_tokens.values()):,} reference tokens, "
          f"{len(known):,} known words")
    print(table.groupby(["corpus", "direction"]).size().unstack(fill_value=0).to_string())
    print(f"{with_label:,} of {len(table):,} spots have a Sonnet label; "
          f"{dropped} lm_overrode spots left out for reference doubt")
    print(f"wrote {OUT / 'pairs.csv.gz'} in {(time.monotonic() - started) / 60:.1f} min")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
