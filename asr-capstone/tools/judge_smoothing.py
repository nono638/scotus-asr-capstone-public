"""Ask Claude Sonnet which engine is "literal" and which is "smoothed" at a sample of spots.

tools/find_smoothing.py lists about 250,000 short spots where Parakeet (tiny text side)
and an engine with a strong language model come out differently against the reference
(findings/smoothing/pairs.csv.gz). Its features are rough: a frequency ratio and a guess
at the type. This tool implements the judge question drafted in
findings/smoothing/README.md ("A judge question for these pairs"): the judge sees the
reference with the spot marked, then the two engines' versions as "Engine 1" and
"Engine 2" with no names and in random order, and says for each whether it matches the
reference, is too literal, is smoothed or is another kind of error.

Nothing here is heard. The judge reads text only, as we do.

The sample (--make-sample), about 3,000 spots plus 200 asked twice:

    A  lm_recovered                  250 per data set: Parakeet alone differs; half
                                     non-words or names, half real-word swaps
    B  lm_overrode                   350 per data set, the same number for each
                                     language-model engine: that engine differs (alone, or
                                     with others that wrote the same thing); names, numbers
                                     and fillers left out
    C  parakeet_alone_vs_reference   150 per data set: repeat_added and cutoff_added
                                     first, then small_word_added

Each cell is drawn at random with a fixed seed, and the sample keeps the size of the
cell it came from, so shares can be scaled back up. 200 of the cases are sent a second
time with the two engines swapped, to see how often the answer follows the position.

Before drawing, spots our own pipeline could have spoiled are left out:

    - within 15 s of a join between two pieces of audio, for either engine of the pair
      (tools/piece_map.py);
    - within 10 s of a line the reference sets aside from scoring (CORAAL, EdAcc);
    - the same words spelled another way ("etc." / "et cetera", "Ms." / "Miss",
      "supply's" / "supply has"), spots where both engines wrote the same words, and
      spots that are only fillers.

Sending reuses tools/judge_failures.py: the same request body, the same Batch API code
(run_batch), the same check of each answer. The batch id and what each request was are
saved as soon as the batch is sent (findings/judge/batch-claude-sonnet-5-5-smoothing-v1.json,
which git ignores), so running --batch again collects the answers and never pays twice.
The model's thinking goes to findings/judge/requests-claude-sonnet-5-5-smoothing-v1.jsonl.

    python tools/judge_smoothing.py --make-sample      # write judge-sample-v1.csv
    python tools/judge_smoothing.py --dry-run 6        # print 6 prompts, send nothing
    python tools/judge_smoothing.py --estimate-only    # how many requests, about what cost
    python tools/judge_smoothing.py --batch            # SEND (costs money), then wait and collect
    python tools/judge_smoothing.py --batch --max-new 50   # a first 50 only, to look at
    python tools/judge_smoothing.py --summary          # the tables

Only --batch talks to Anthropic. Everything else is local and free.

Two small changes from the README's draft, both following what the meaning judge
learned (findings/judge/prompting-research.md): the spot is marked with <mark> tags
instead of [[ ]], and an engine that wrote nothing there shows "(nothing written)".
"""

from __future__ import annotations

import argparse
import csv
import functools
import itertools
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import find_meaning_changes as fm  # noqa: E402
import find_smoothing as fs  # noqa: E402
import judge_failures as jf  # noqa: E402
import lineup  # noqa: E402
import piece_map  # noqa: E402

OUT = fs.OUT                                    # findings/smoothing
PAIRS = OUT / "pairs.csv.gz"
#: v2 (18 Nov 2026): drawn again from pairs.csv.gz after the 13-17 Nov repairs and the CORAAL
#: speaker fix; v1 (12 Nov) and its answers are kept as they were.
VERSION = "v2"
SAMPLE = OUT / f"judge-sample-{VERSION}.csv"
MODEL = "claude-sonnet-5-5"
NAME = f"smoothing-{VERSION}"                   # in the answers, batch and log file names
ANSWERS = OUT / f"answers-{MODEL}-{NAME}.csv"
PROMPT = "s0.1"                                 # change it whenever the wording changes
ASK = "smoothing"
SEED = 2026

NEAR_JOIN = 15.0        # seconds from a join between audio pieces
NEAR_SET_ASIDE = 10.0   # seconds from a set-aside line of the reference
SET_ASIDE_CORPORA = {"coraal", "edacc"}

PARAKEET = fs.WEAK
LETTER = {"lm_recovered": "A", "lm_overrode": "B", "parakeet_alone_vs_reference": "C"}
PER_CORPUS = {"A": 250, "B": 350, "C": 150}
SWAPPED = {"A": 67, "B": 93, "C": 40}           # the 200 asked twice, in proportion

#: A: the two halves of each data set's 250.
A_SWAPS = {"other_word", "rare_to_common", "common_to_rare", "small_word_swap"}
#: B: types left out (the README: "names, numbers and fillers left out").
B_LEFT_OUT = {"name", "number", "filler_added", "filler_dropped"}
#: C: what is drawn first, and what fills the rest.
C_FIRST = {"repeat_added", "cutoff_added"}
C_THEN = {"small_word_added"}

REFERENCE_WORDS = 30    # words of the reference shown either side of the spot
ENGINE_WORDS = 12       # words of each engine's own text shown either side

#: The same word written two ways. Left: what one side may have; right: how it is read.
SAME_WORD = {"etc": "et cetera", "vs": "versus", "v": "versus", "ms": "miss", "mr": "mister",
             "mrs": "missus", "dr": "doctor", "ok": "okay", "ii": "2", "iii": "3", "&": "and",
             "%": "percent", "st": "saint", "jr": "junior", "alright": "all right"}
#: Short endings and what they stand for ("supply's" is "supply is" or "supply has").
ENDINGS = {"'s": [" is", " has", " us"], "'d": [" would", " had"], "'re": [" are"],
           "'ve": [" have"], "'ll": [" will"], "n't": [" not"]}


# ---------------------------------------------------------------------------
# Leaving out spots our own pipeline could have spoiled
# ---------------------------------------------------------------------------

@functools.lru_cache(maxsize=None)
def jobs_by_recording() -> dict:
    """(data set, recording) -> the line-up's job, which names each engine's run."""
    return {(corpus, job["docket"]): job for corpus in lineup.PARTS for job in lineup.recordings(corpus)}


@functools.lru_cache(maxsize=None)
def audio_seconds(corpus: str, recording: str) -> float:
    """How long the recording is, from the first engine's saved transcript."""
    run = jobs_by_recording()[(corpus, recording)]["models"][0]
    data = json.loads((run.run_dir / "asr" / f"{recording}.{run.engine}.json").read_text(encoding="utf-8"))
    return float(data.get("audio_seconds") or 0.0)


@functools.lru_cache(maxsize=None)
def joins(corpus: str, recording: str, engine: str) -> tuple:
    """Every join between audio pieces in one engine's transcript of a recording."""
    job = jobs_by_recording()[(corpus, recording)]
    run = next(m for m in job["models"] if m.name == engine)
    return tuple(piece_map.joins(run, recording, audio_seconds(corpus, recording)))


def near_join(row: dict) -> bool:
    """Whether the spot is within NEAR_JOIN seconds of a join, for either engine of the pair."""
    start, end = float(row["start"]), float(row["end"])
    for engine in (PARAKEET, row["lm_engine"]):
        distance, _ = piece_map.nearest(list(joins(row["corpus"], row["recording"], engine)), start, end)
        if distance is not None and distance <= NEAR_JOIN:
            return True
    return False


@functools.lru_cache(maxsize=None)
def set_aside_spans(corpus: str, recording: str) -> tuple:
    """The stretches a reference sets aside from scoring (as set_aside_spans in build_site.py)."""
    root = lineup.scotus_root() if corpus == "scotus" else lineup.corpus_root(corpus)
    for path in sorted((root / "runs").glob(f"run-*/reference/{recording}.json")):
        return tuple(tuple(span) for span in json.loads(path.read_text(encoding="utf-8")).get("ignore", []))
    return ()


def near_set_aside(row: dict) -> bool:
    if row["corpus"] not in SET_ASIDE_CORPORA:
        return False
    start, end = float(row["start"]), float(row["end"])
    return any(a - NEAR_SET_ASIDE <= end and start <= b + NEAR_SET_ASIDE
               for a, b in set_aside_spans(row["corpus"], row["recording"]))


def words_of(text: str) -> list[str]:
    """Lower-case words, with the punctuation around them taken off."""
    text = text.lower().replace("’", "'").replace("%", " % ").replace("&", " & ")
    return [w for w in (w.strip(".,?!;:\"()[]-'") or w.strip(".,?!;:\"()[]-") for w in text.split()) if w]


def readings(text: str) -> set[str]:
    """Every way the text can be read, with spaces and punctuation gone: "supply's"
    gives "supply's", "supplyis" and "supplyhas"; "etc." gives "etc" and "etcetera".
    The apostrophe stays, so "we're" is not "were" and "power's" is not "powers"."""
    choices = []
    for word in words_of(text):
        if word in SAME_WORD:
            choices.append([word, SAME_WORD[word]])
            continue
        ways = [word]
        for ending, others in ENDINGS.items():
            if word.endswith(ending) and len(word) > len(ending):
                ways += [word[: -len(ending)] + other for other in others]
        choices.append(ways)
    if len(choices) > 6:          # a spot is a few words at most; this is only a guard
        choices = [[c[0]] for c in choices]
    return {re.sub(r"[^a-z0-9']", "", "".join(way)) for way in itertools.product(*choices)}


def same_words(a: str, b: str) -> bool:
    return bool(readings(a) & readings(b))


def only_fillers(*texts: str) -> bool:
    """Whether every word in these texts is a filler ("uh-huh" against "huh")."""
    words = [w for t in texts for w in re.split(r"[^a-z]+", t.lower()) if w]
    return bool(words) and all(w in fs.FILLERS for w in words)


# ---------------------------------------------------------------------------
# The sample
# ---------------------------------------------------------------------------

def pick_one(names: list[str], key: str) -> str:
    """One name at random, the same one every time for the same spot."""
    return random.Random(f"{SEED} engine {key}").choice(sorted(names))


def candidates(pairs: pd.DataFrame) -> list[dict]:
    """Every (spot, language-model engine) pair that could be drawn, with its cell.

    A and C spots get one language-model engine, picked at random from those that
    match the reference. A B spot is a candidate once for each engine that differs."""
    out = []
    for row in pairs.to_dict("records"):
        letter = LETTER[row["direction"]]
        key = f"{row['corpus']} {row['recording']} {row['ref_token']}"
        differ, match = row["differ"].split(), row["match"].split()
        if letter == "B":
            wrote = {n: fm.letters(row[f"text_{n}"].lower().split()) for n in differ}
            if len(set(wrote.values())) != 1:
                continue        # several engines differ and wrote different things
            chosen = [(n, n) for n in differ if row[f"type_{n}"] not in B_LEFT_OUT]
        else:
            if row["alone"] != "True":
                continue
            if letter == "A":
                if row["type"] in ("name", "non_word") or row["non_word"] == "True":
                    group = "nonword_or_name"
                elif row["type"] in A_SWAPS:
                    group = "word_swap"
                else:
                    continue
            else:
                if row["type"] in C_FIRST:
                    group = "repeat_or_cutoff"
                elif row["type"] in C_THEN:
                    group = "small_word_added"
                else:
                    continue
            chosen = [(pick_one([n for n in match if n != PARAKEET], key), group)]
        for engine, group in chosen:
            out.append({**row, "letter": letter, "spot": key, "lm_engine": engine, "group": group,
                        "cell": f"{letter}/{row['corpus']}/{group}"})
    return out


def differing(row: dict) -> str:
    """The engine of the pair that differs from the reference: Parakeet in A and C."""
    return row["lm_engine"] if row["letter"] == "B" else PARAKEET


def exclude(rows: list[dict]) -> list[dict]:
    """Take out the spots listed in the docstring, and print how many each step removed."""
    steps = [
        (f"within {NEAR_JOIN:.0f} s of a join between audio pieces (either engine)", near_join),
        (f"within {NEAR_SET_ASIDE:.0f} s of a set-aside line (CORAAL, EdAcc)", near_set_aside),
        ("the same words spelled another way", lambda r: same_words(r["record"], r[f"text_{differing(r)}"])),
        ("both engines wrote the same words",
         lambda r: same_words(r[f"text_{PARAKEET}"], r[f"text_{r['lm_engine']}"])),
        ("only fillers on both sides",
         lambda r: only_fillers(r["record"], r[f"text_{PARAKEET}"], r[f"text_{r['lm_engine']}"])),
    ]
    print(f"\nCandidates before anything is left out: {count_by_letter(rows)}")
    for label, test in steps:
        kept = [r for r in rows if not test(r)]
        gone = Counter(r["letter"] for r in rows) - Counter(r["letter"] for r in kept)
        print(f"  left out, {label}: {len(rows) - len(kept):,}  "
              f"(A {gone['A']:,}, B {gone['B']:,}, C {gone['C']:,})")
        rows = kept
    print(f"Candidates left: {count_by_letter(rows)}")
    return rows


def count_by_letter(rows: list[dict]) -> str:
    n = Counter(r["letter"] for r in rows)
    return f"{len(rows):,}  (A {n['A']:,}, B {n['B']:,}, C {n['C']:,})"


def draw(rows: list[dict]) -> list[dict]:
    """The sample: each data set's cells filled at random, a spot never used twice."""
    by_cell = defaultdict(list)
    for row in rows:
        by_cell[row["cell"]].append(row)
    taken, used = [], set()

    def take(cell: str, n: int) -> int:
        free = [r for r in by_cell.get(cell, []) if r["spot"] not in used]
        got = random.Random(f"{SEED} {cell}").sample(free, min(n, len(free)))
        for r in got:
            used.add(r["spot"])
            taken.append({**r, "cell_size": len(by_cell[cell])})
        return len(got)

    for corpus in lineup.PARTS:
        # A: half and half; a short half is made up from the other.
        half = PER_CORPUS["A"] // 2
        got = take(f"A/{corpus}/nonword_or_name", half)
        got += take(f"A/{corpus}/word_swap", PER_CORPUS["A"] - got)
        if got < PER_CORPUS["A"]:
            got += take(f"A/{corpus}/nonword_or_name", PER_CORPUS["A"] - got)
        # B: the same number for each language-model engine this data set has.
        engines = [n for n in fs.STRONG if f"B/{corpus}/{n}" in by_cell]
        for k, engine in enumerate(engines):
            share = PER_CORPUS["B"] // len(engines) + (k < PER_CORPUS["B"] % len(engines))
            take(f"B/{corpus}/{engine}", share)
        # C: repeats and cut-off words first, then small extra words.
        got = take(f"C/{corpus}/repeat_or_cutoff", PER_CORPUS["C"])
        take(f"C/{corpus}/small_word_added", PER_CORPUS["C"] - got)
    return taken


def wider_context(row: dict, cache: dict) -> dict:
    """The reference and both engines around the spot, from the saved line-up, with
    the spot in [[ ]]. Falls back to the shorter context in pairs.csv.gz if the spot
    is not found again exactly."""
    key = (row["corpus"], row["recording"])
    if key not in cache:
        cache.clear()           # one recording at a time: the rows come in recording order
        lined = fm.load(jobs_by_recording()[key])
        cache[key] = (lined, {})
    lined, views = cache[key]
    first = next(iter(lined.values()))
    reference_words, ref_tok, ref_src = first[1], first[2].reference.tokens, first[2].reference.source_index
    s = int(row["ref_token"])
    e = s + len(row["record_tokens"].split())

    def marked(words: list[str], k0: int, k1: int, around: int) -> str:
        return " ".join(words[max(0, k0 - around):k0] + ["[[" + " ".join(words[k0:k1]) + "]]"]
                        + words[k1:k1 + around])

    def saved(context: str, text: str) -> str:
        # pairs.csv.gz marks with single brackets, and has no context for an engine that matched
        if f"[{text}]" not in context:
            return f"[[{text}]]"
        return context.replace(f"[{text}]", f"[[{text}]]", 1)

    out = {"fell_back": ""}
    w0, w1 = fs.whole_words(ref_src, reference_words, ref_tok, s, e)
    if " ".join(reference_words[w0:w1]) == row["record"]:
        out["reference_context"] = marked(reference_words, w0, w1, REFERENCE_WORDS)
    else:
        out["reference_context"], out["fell_back"] = saved(row["record_context"], row["record"]), "reference"
    for engine in (PARAKEET, row["lm_engine"]):
        if engine not in views:
            views[engine] = fs.view(lined[engine][2])
        hyp_tok, hyp_src = lined[engine][2].hypothesis.tokens, lined[engine][2].hypothesis.source_index
        raw = [w.text.strip() for w in lined[engine][3]]
        k0, k1 = fs.whole_words(hyp_src, raw, hyp_tok, *fs.engine_tokens(views[engine], s, e))
        if " ".join(raw[k0:k1]) == row[f"text_{engine}"]:
            out[engine] = marked(raw, k0, k1, ENGINE_WORDS)
        else:
            out[engine] = saved(row[f"context_{engine}"], row[f"text_{engine}"])
            out["fell_back"] = (out["fell_back"] + " " + engine).strip()
    return out


COLUMNS = ["case", "direction", "corpus", "part", "recording", "start", "end", "ref_token", "cell",
           "cell_size", "type", "lm_engine", "parakeet_is", "engine_1", "engine_2", "swap_of",
           "record", "text_1", "text_2", "reference_context", "context_1", "context_2", "fell_back"]


def make_sample() -> int:
    jf.SUFFIX = f"-{NAME}"
    if ANSWERS.exists() or jf.batch_file(MODEL).exists():
        raise SystemExit(f"STOP: {SAMPLE.name} has already been sent or answered; it is kept fixed. "
                         "Give a new sample a new name (SAMPLE, NAME) instead.")
    pairs = pd.read_csv(PAIRS, dtype=str, keep_default_na=False)
    print(f"{len(pairs):,} spots in {PAIRS.name}")
    rows = exclude(candidates(pairs))
    taken = draw(rows)
    taken.sort(key=lambda r: (r["letter"], r["corpus"], r["part"], r["recording"], int(r["ref_token"])))

    cache, sample, number = {}, [], Counter()
    for row in sorted(taken, key=lambda r: (r["corpus"], r["recording"])):
        row["_context"] = wider_context(row, cache)
    for row in taken:
        number[row["letter"]] += 1
        context = row["_context"]
        # Which engine is shown first is random, and the same every time for the same spot.
        parakeet_first = random.Random(f"{SEED} order {row['spot']}").random() < 0.5
        order = [PARAKEET, row["lm_engine"]] if parakeet_first else [row["lm_engine"], PARAKEET]
        sample.append({
            "case": f"{row['letter']}{number[row['letter']]:04d}", "direction": row["direction"],
            **{k: row[k] for k in ("corpus", "part", "recording", "start", "end", "ref_token", "cell", "cell_size")},
            "type": row[f"type_{row['lm_engine']}"] if row["letter"] == "B" else row["type"],
            "lm_engine": row["lm_engine"], "parakeet_is": 1 if parakeet_first else 2,
            "engine_1": order[0], "engine_2": order[1], "swap_of": "", "record": row["record"],
            "text_1": row[f"text_{order[0]}"], "text_2": row[f"text_{order[1]}"],
            "reference_context": context["reference_context"],
            "context_1": context[order[0]], "context_2": context[order[1]], "fell_back": context["fell_back"]})

    # 200 of them a second time, with the two engines swapped.
    for letter, n in SWAPPED.items():
        mine = [r for r in sample if r["case"].startswith(letter)]
        for r in random.Random(f"{SEED} swapped {letter}").sample(mine, min(n, len(mine))):
            sample.append({**r, "case": r["case"] + "-swapped", "swap_of": r["case"],
                           "parakeet_is": 3 - r["parakeet_is"],
                           "engine_1": r["engine_2"], "engine_2": r["engine_1"],
                           "text_1": r["text_2"], "text_2": r["text_1"],
                           "context_1": r["context_2"], "context_2": r["context_1"]})
    table = pd.DataFrame(sample, columns=COLUMNS).sort_values("case")
    table.to_csv(SAMPLE, index=False)

    first = table[table.swap_of == ""]
    print(f"\nwrote {SAMPLE}: {len(first):,} cases and {len(table) - len(first)} asked again swapped")
    print("\nCases by direction and data set:")
    print(pd.crosstab(first.case.str[0], first.corpus, margins=True).to_string())
    print("\nCases by cell (drawn of how many were left to draw from):")
    cells = first.groupby("cell").agg(drawn=("case", "size"), cell_size=("cell_size", "first"))
    print(cells.to_string())
    print("\nB cases by language-model engine:")
    b = first[first.case.str[0] == "B"]
    print(pd.crosstab(b.corpus, b.lm_engine, margins=True).to_string())
    print(f"\nParakeet is Engine 1 in {(first.parakeet_is == 1).mean():.0%} of cases.")
    print(f"Context from pairs.csv.gz instead of the line-up (spot not found again): "
          f"{(first.fell_back != '').sum()} cases")
    short = {letter: PER_CORPUS[letter] * len(lineup.PARTS) - (first.case.str[0] == letter).sum()
             for letter in PER_CORPUS}
    if any(short.values()):
        print("SHORT of the plan: " + ", ".join(f"{k} by {int(v)}" for k, v in short.items() if v))
    return 0


# ---------------------------------------------------------------------------
# The prompt
# ---------------------------------------------------------------------------

QUESTION = (
    "Two speech-to-text engines wrote the marked spot differently. A transcript can go wrong in two "
    "ways. It can be too literal: it follows the sound and writes something that is not a word or "
    "makes no sense. Or it can be smoothed: it writes fluent, ordinary text that is tidier or more "
    "usual than what the reference has. Compare each engine with the reference at the marked spot. "
    "Judge only from the text. If the reference itself looks wrong or tidied, say so.")
NOT_DIFFERENCES = (
    "Capital letters, punctuation and another spelling of the same word are not differences. "
    "Neither are \"uh\" and \"um\": the scoring ignores them.")
AAE_SMOOTHING = (
    "So a dialect feature in the reference is the speaker's own grammar, not a mistake. An engine "
    "that writes it as standard English has smoothed it (dialect_standardized).")

ENGINE = {
    "matches": "the same words as the reference at the marked spot",
    "literal": "it differs from the reference by staying close to the sound: a non-word, a sound-alike "
               "that makes no sense here, or a repeated or cut-off word kept that the reference does not have",
    "smoothed": "it differs from the reference by being tidier or more usual: a more common word, "
                "grammar or dialect put right, a restart or small word dropped, a word added so it reads well",
    "other_error": "it differs from the reference in another way (a wrong word that is neither of these)",
}
SMOOTHING = {
    "none": "neither engine smoothed",
    "usual_word": "a more usual word or phrase in place of a rarer or odder one",
    "grammar_fixed": "grammar or agreement put right (\"they was\" -> \"they were\")",
    "dialect_standardized": "a dialect or spoken form written as standard English",
    "restart_or_filler_deleted": "a repeated word, a restart, a cut-off word or a filler left out",
    "word_added": "a word put in so the text reads well",
    "other": "smoothed in another way",
}
YES_NO = ["yes", "no"]
SCHEMA = jf.obj({"reason": jf.STR, "engine_1": jf.enum(list(ENGINE)), "engine_2": jf.enum(list(ENGINE)),
                 "smoothing_type": jf.enum(list(SMOOTHING)),
                 "smoothed_agrees_with_reference": jf.enum(["yes", "no", "not_applicable"]),
                 "meaning_changed": jf.enum(YES_NO), "reference_looks_tidied_or_wrong": jf.enum(YES_NO),
                 "confidence": {"type": "integer", "minimum": 1, "maximum": 4}})


def system(corpus: str) -> str:
    return (
        f"You compare two speech recognition engines' transcripts of {jf.RECORDING[corpus]} with a "
        f"reference transcript. The reference is {jf.REFERENCE[corpus]}. It is usually right, but people "
        "make mistakes too, and a transcriber may tidy what was said. You read text only; you cannot hear "
        "the audio. The spot to judge is marked with <mark> and </mark> in each text; "
        "<mark>(nothing written)</mark> means that text has no words there. Answer in JSON.")


NOTHING = "(nothing written)"


def tagged(context: str) -> str:
    """The saved [[ ]] marks as <mark> tags, with an empty spot written out."""
    return re.sub(r"\[\[(.*?)\]\]", lambda m: f"<mark>{m.group(1).strip() or NOTHING}</mark>",
                  context, count=1, flags=re.S)


def said(words: str) -> str:
    return f'"{words}"' if words.strip() else NOTHING


def message(row: dict) -> str:
    return "\n".join([
        "Reference transcript:", "... " + tagged(row["reference_context"]) + " ...", "",
        "Engine 1:", "... " + tagged(row["context_1"]) + " ...", "",
        "Engine 2:", "... " + tagged(row["context_2"]) + " ...", "",
        f"At the marked spot the reference has {said(row['record'])}; "
        f"Engine 1 has {said(row['text_1'])}; Engine 2 has {said(row['text_2'])}.", "",
        QUESTION, "", NOT_DIFFERENCES, "",
        *([jf.AAE_NOTE + " " + AAE_SMOOTHING, ""] if row["corpus"] == "coraal" else []),
        "Answer these, in this order:",
        "- reason: one or two plain sentences on what each engine did at the marked spot, compared with "
        "the reference.",
        "- engine_1: what Engine 1 did. One of",
        *[f"    {k}: {v}" for k, v in ENGINE.items()],
        "- engine_2: what Engine 2 did. The same four choices.",
        "- smoothing_type: if an engine smoothed, how. One of",
        *[f"    {k}: {v}" for k, v in SMOOTHING.items()],
        "- smoothed_agrees_with_reference: take the tidier or more fluent of the two engines' versions. "
        "Is it the same as the reference? yes or no; not_applicable if neither version is tidier or more "
        "fluent than the other.",
        "- meaning_changed: yes if either engine's version means something different from the reference "
        "at the marked spot; otherwise no.",
        "- reference_looks_tidied_or_wrong: yes if the reference itself looks wrong at the marked spot, "
        "or looks as if the transcriber tidied what was said; otherwise no.",
        "- confidence: 1 to 4. 1 is a guess, 4 is sure.",
    ])


def read_sample() -> list[dict]:
    if not SAMPLE.exists():
        raise SystemExit(f"No {SAMPLE.name} yet: run --make-sample first.")
    return pd.read_csv(SAMPLE, dtype=str, keep_default_na=False).to_dict("records")


def dry_run(n: int) -> int:
    """Print n prompts, taking A, B and C in turn. Sends nothing."""
    rows = read_sample()
    random.Random(SEED).shuffle(rows)
    by_letter = [[r for r in rows if r["case"].startswith(letter)] for letter in "ABC"]
    turn = [r for group in itertools.zip_longest(*by_letter) for r in group if r is not None]
    for row in turn[:n]:
        print(f"===== {row['case']}  {row['direction']}  {row['corpus']} {row['recording']} at {row['start']} s  "
              f"type {row['type']}  Engine 1 = {row['engine_1']}, Engine 2 = {row['engine_2']}")
        print(f"SYSTEM: {system(row['corpus'])}\nUSER:\n{message(row)}\n")
    print(f"({min(n, len(turn))} of {len(rows)} prompts printed; nothing sent)")
    return 0


# ---------------------------------------------------------------------------
# Sending: judge_failures.py's batch code, pointed at our files
# ---------------------------------------------------------------------------

#: Output tokens a request, for the estimate. Sonnet with thinking allowed wrote 110 to 140
#: on every question judge_failures.py has asked it (130 on the meaning question). This
#: answer has more fields, so the low figure is a little above that and the high one is
#: three times it, in case this question makes it think more.
TOKENS_OUT = (150, 450)
CHARS_A_TOKEN = 3.5     # as judge_failures.py counts when it sizes a window


def send(args) -> int:
    done = set()
    if ANSWERS.exists():
        done = {r["case"] for r in csv.DictReader(ANSWERS.open(encoding="utf-8"))
                if r["prompt"] == PROMPT and not (args.redo_invalid and r["valid"] != "True")}
    rows = [r for r in read_sample() if r["case"] not in done]
    if args.max_new:
        rows = sorted(rows, key=lambda r: r["case"])[:args.max_new]
    jobs = [(r["case"], (ASK, "swapped" if r["swap_of"] else "first", system(r["corpus"]), message(r), SCHEMA, {}))
            for r in rows]

    schema_chars = len(json.dumps(jf.claude_schema(SCHEMA)))
    tokens_in = sum(len(j[1][2]) + len(j[1][3]) + schema_chars for j in jobs) / CHARS_A_TOKEN
    price_in, price_out = jf.BATCH_PRICES[MODEL]
    low, high = [(tokens_in * price_in + len(jobs) * out * price_out) / 1e6 for out in TOKENS_OUT]
    print(f"{MODEL}, thinking on (effort {jf.CLAUDE_EFFORT}), prompt {PROMPT}: {len(jobs):,} requests to send; "
          f"{len(done):,} already answered")
    if jobs:
        print(f"About {tokens_in / len(jobs):,.0f} tokens in a request ({tokens_in / 1e6:.2f} million in all, "
              f"counted as {CHARS_A_TOKEN} characters a token).")
        print(f"Estimated cost at batch prices (${price_in:.2f} in, ${price_out:.2f} out per million tokens): "
              f"about ${low:.2f} if each answer is {TOKENS_OUT[0]} tokens, ${high:.2f} if {TOKENS_OUT[1]}.")
        print("(judge_failures.py estimates from measured averages instead: 2,210 in and 130 out for its "
              f"meaning question, which would be ${len(jobs) * (2210 * price_in + 130 * price_out) / 1e6:.2f} "
              "for this many requests. These prompts are shorter.)")
    if args.estimate_only or not args.batch:
        print("Nothing sent." + ("" if args.estimate_only else " Add --batch to send."))
        return 0

    # judge_failures.py names its batch and log files by model and SUFFIX, and keeps them in
    # findings/judge/ (git ignores them there). The answers go to our own folder.
    jf.SUFFIX = f"-{NAME}"
    batch_args = argparse.Namespace(model=MODEL, think=True)
    return jf.run_batch(batch_args, jobs, {ASK: PROMPT}, "yes", ANSWERS)


# ---------------------------------------------------------------------------
# The tables
# ---------------------------------------------------------------------------

def shares(values: pd.Series, choices: list[str]) -> dict:
    """Percent of each choice, to one decimal."""
    return {c: round(100 * (values == c).mean(), 1) for c in choices}


def summary() -> int:
    if not ANSWERS.exists():
        print(f"No answers yet: {ANSWERS.name} is not there. Run --batch first (it costs money).")
        return 0
    sample = pd.DataFrame(read_sample())
    answers = pd.read_csv(ANSWERS, dtype=str, keep_default_na=False)
    answers = answers[(answers["prompt"] == PROMPT) & (answers["valid"] == "True")]
    answers = answers.drop_duplicates("case", keep="last")      # a newer answer counts
    rows = []
    for a in answers.itertuples():
        answer = json.loads(a.answer)
        # The sample's engine_1 and engine_2 are the engines' names; these are the judge's labels.
        answer["label_1"], answer["label_2"] = answer.pop("engine_1"), answer.pop("engine_2")
        rows.append({"case": a.case, **answer})
    if not rows:
        print(f"{ANSWERS.name} has no valid answers for prompt {PROMPT}.")
        return 0
    t = sample.merge(pd.DataFrame(rows), on="case")
    # Engine 1 and Engine 2 back to who they were.
    is_first = t["parakeet_is"] == "1"
    t["parakeet"] = t["label_1"].where(is_first, t["label_2"])
    t["other"] = t["label_2"].where(is_first, t["label_1"])
    t["letter"] = t["case"].str[0]
    first = t[t["swap_of"] == ""]
    print(f"{len(first):,} of {(sample.swap_of == '').sum():,} cases answered ({MODEL}, prompt {PROMPT}); "
          f"{len(t) - len(first)} swapped repeats answered.")
    print("Shares are of the cases drawn, in percent. They are not weighted back up to the full counts: "
          "for that, weight each case by cell_size / (cases drawn in its cell).")
    pd.set_option("display.width", 200)

    labels = list(ENGINE)
    print("\n1. What each engine did, by direction and language-model engine (percent)")
    out = []
    for (letter, engine), g in list(first.groupby(["letter", "lm_engine"])) + \
            [((letter, "all"), g) for letter, g in first.groupby("letter")]:
        out.append({"direction": letter, "other engine": engine, "cases": len(g),
                    **{f"Parakeet {k}": v for k, v in shares(g["parakeet"], labels).items()},
                    **{f"other {k}": v for k, v in shares(g["other"], labels).items()}})
    print(pd.DataFrame(out).sort_values(["direction", "other engine"]).to_string(index=False))

    for number, (column, choices) in enumerate([
            ("smoothing_type", list(SMOOTHING)),
            ("smoothed_agrees_with_reference", ["yes", "no", "not_applicable"]),
            ("meaning_changed", YES_NO), ("reference_looks_tidied_or_wrong", YES_NO)], 2):
        print(f"\n{number}. {column}, by direction (percent)")
        print(pd.DataFrame([{"direction": letter, "cases": len(g), **shares(g[column], choices)}
                            for letter, g in first.groupby("letter")]).to_string(index=False))

    print("\n6. Confidence (1 a guess, 4 sure), by direction (percent)")
    print(pd.DataFrame([{"direction": letter, "cases": len(g), **shares(g["confidence"].astype(str), list("1234"))}
                        for letter, g in first.groupby("letter")]).to_string(index=False))

    print("\n7. Does the answer follow the position?")
    print("Every case, by where the engine was shown (the order is random, so the two lines should match):")
    print(pd.DataFrame([{"shown as": name, "cases": len(first), **shares(first[column], labels)}
                        for name, column in [("Engine 1", "label_1"), ("Engine 2", "label_2")]]
                       ).to_string(index=False))
    again = t[t["swap_of"] != ""].merge(first, left_on="swap_of", right_on="case", suffixes=("_swap", ""))
    if again.empty:
        print("No swapped repeat has both of its answers yet.")
        return 0
    same = (again["parakeet"] == again["parakeet_swap"]) & (again["other"] == again["other_swap"])
    # Followed the position: the labels stayed with "Engine 1" and "Engine 2" although the
    # engines behind them changed places (and the two labels differ, so it can be told).
    followed = ((again["label_1"] == again["label_1_swap"]) & (again["label_2"] == again["label_2_swap"])
                & (again["label_1"] != again["label_2"]))
    print(f"\nThe {len(again)} cases asked twice with the engines swapped:")
    print(f"  same answer for both engines either way round: {same.sum()} ({same.mean():.1%})")
    print(f"  Parakeet's label the same: {(again['parakeet'] == again['parakeet_swap']).mean():.1%}; "
          f"the other engine's: {(again['other'] == again['other_swap']).mean():.1%}")
    print(f"  the labels stayed with the position, not the engine: {followed.sum()} ({followed.mean():.1%})")
    print(f"  changed in some other way: {(~same & ~followed).sum()}")
    print(pd.DataFrame([{"direction": letter, "asked twice": len(g),
                         "same answer %": round(100 * same[g.index].mean(), 1),
                         "followed position %": round(100 * followed[g.index].mean(), 1)}
                        for letter, g in again.groupby("letter")]).to_string(index=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--make-sample", action="store_true", help=f"draw the sample and write {SAMPLE.name}")
    parser.add_argument("--dry-run", nargs="?", const=6, type=int, metavar="N",
                        help="print N prompts (default 6) and send nothing")
    parser.add_argument("--estimate-only", action="store_true",
                        help="count the requests and print the estimated cost, then stop without sending")
    parser.add_argument("--batch", action="store_true",
                        help="SEND everything not yet answered as one Claude batch at half price and wait "
                             "for it; run again to collect if stopped while waiting")
    parser.add_argument("--max-new", type=int, metavar="N", help="send only the first N cases with no answer yet")
    parser.add_argument("--redo-invalid", action="store_true",
                        help="ask again where the saved answer is invalid or was cut off")
    parser.add_argument("--summary", action="store_true", help="print the tables from the answers")
    args = parser.parse_args()
    # Transcripts hold characters the Windows console's own encoding cannot print.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    if args.make_sample:
        return make_sample()
    if args.dry_run is not None:
        return dry_run(args.dry_run)
    if args.summary:
        return summary()
    if args.batch or args.estimate_only:
        return send(args)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
