"""Find likely typos in the human records: places where every engine heard one word and
the record has another that is a slip of the fingers, not a different hearing.

Noah (19 Nov 2026): "when we see that most ASR agrees on something, and the human
transcript has a word there but the wrong word, it's most likely a typo." And on the
Supreme Court's records, which court reporters write in steno: a steno slip is not a
misspelling but the wrong word from the steno dictionary, one key off. His example, in
16-1495 (City of Hays v. Vogt): "grand injuries" for "grand juries". In Plover's
dictionary "juries" is SKWREURS and "injuries" SKWR*EURS: one key (the asterisk) apart.

How a spot is found
-------------------
For each recording (tools/lineup.py), a record word is a candidate when
- every engine lines up a single different word against it (a 1-for-1 substitution),
- the engines all wrote the same word, and
- the words on either side match the record for every engine, with no extra engine word
  squeezed in next to the swap ("the country's doing" against "the country is doing"
  is not a swap of "country's" for "is"), and
- the record's word and each engine's word are each one compared word as written: not
  two words the comparison joined ("the Re" read as "there") or one word it split
  ("mark-to-market" read as "mark to market"),
so it is a clean one-word swap the engines agree on, not a garbled stretch or an
artefact of how the two texts were lined up. (Both tests added 21 Nov 2026, after the
listening sample in tools/whose_error.py turned up such spots.)

How a candidate is sorted
-------------------------
Three measures, each on the normalised words ("standard" rule: lower case, no
punctuation):
- spelling distance: Damerau-Levenshtein (a swapped pair of letters counts as one);
- sound: whether the Metaphone codes match (jellyfish);
- steno distance: the fewest keys that differ between any of Plover's outlines for the
  two words, outlines of the same number of strokes compared stroke by stroke. 0 means
  one outline writes both words (a conflict).
Then the first that fits, in this order:
  word_form      the same word in another form: an ending ("cost"/"costs") or a tense or
                 modal swap ("are"/"were", "can"/"could"); rewording, style or tidying
  repeated_pair  the same swap in 3+ recordings of the data set: a habit of the engines
                 or of the transcript style ("comity" -> "comedy"), not a one-off slip
  not_a_word     the record's word is not a known word, and is spelled within 2 of
                 the engines' word: a misspelling
  steno_one_key  both are words of 4+ letters, 0-1 steno keys apart
  one_letter     both are words, spelled 1 apart, and they do not sound alike
  sound_alike    the Metaphone codes match
  other_word     none of these: a different hearing, a correction, or the engines wrong
Every data set gets every test. Only the Supreme Court's records are steno, so the other
three show how often a pair lands in a group by chance or by other causes: the control.

A known word is one in Plover's dictionary or one the engines wrote 3 times or more.
Numbers and words with digits are left out.

Run:  python tools/find_typos.py [corpus ...]
Writes findings/typos/candidates.csv and findings/typos/summary.txt.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import jellyfish
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lineup  # noqa: E402

OUT = lineup.FINDINGS / "typos"
PLOVER = OUT / "cache" / "plover-main.json"
PLOVER_URL = "https://raw.githubusercontent.com/openstenoproject/plover/main/plover/assets/main.json"
CONTEXT = 8            # record words shown on each side
KNOWN_FROM_ENGINES = 3
GROUPS = ["word_form", "repeated_pair", "not_a_word", "steno_one_key", "one_letter",
          "sound_alike", "other_word"]

# ---------------------------------------------------------------- steno

#: The steno keyboard in order. S, T, P and R appear on both sides of the vowels.
LEFT = "#STKPWHR"
VOWELS = "AO*EU"
RIGHT = "FRPBLGTSDZ"
ORDER = LEFT + VOWELS + RIGHT


def parse_stroke(stroke: str) -> frozenset[int] | None:
    """The keys of one stroke, as positions on the keyboard. None if it holds digits
    or anything not on a steno keyboard."""
    if any(c.isdigit() for c in stroke):
        return None
    if "-" in stroke:
        left, right = stroke.split("-", 1)
        parts = [(left, 0), (right, len(LEFT) + len(VOWELS))]
    else:
        parts = [(stroke, 0)]
    keys = set()
    for text, start in parts:
        p = start
        for c in text:
            while p < len(ORDER) and ORDER[p] != c:
                p += 1
            if p == len(ORDER):
                return None
            keys.add(p)
            p += 1
    return frozenset(keys)


def load_plover() -> dict[str, list[tuple[frozenset[int], ...]]]:
    """Plover's dictionary turned round: each plain word and its outlines, parsed."""
    if not PLOVER.exists():
        PLOVER.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(PLOVER_URL, PLOVER)
    raw = json.loads(PLOVER.read_text(encoding="utf-8"))
    out: dict[str, list[tuple[frozenset[int], ...]]] = defaultdict(list)
    for outline, word in raw.items():
        word = word.strip().lower()
        if not re.fullmatch(r"[a-z']+", word):
            continue
        strokes = tuple(parse_stroke(s) for s in outline.split("/"))
        if all(s is not None for s in strokes):
            out[word].append(strokes)
    return dict(out)


def steno_distance(a: str, b: str, outlines: dict) -> int | None:
    """Fewest keys apart over any outlines of the same length; None if either word has
    no outline in Plover's dictionary or no two outlines have the same length."""
    best = None
    for x in outlines.get(a, ()):
        for y in outlines.get(b, ()):
            if len(x) != len(y):
                continue
            d = sum(len(s ^ t) for s, t in zip(x, y))
            if best is None or d < best:
                best = d
    return best


# ---------------------------------------------------------------- finding

def one(job: dict) -> dict:
    """The candidates in one recording, and its counts."""
    lined = lineup.load(job)
    names = list(lined)
    transcript, reference_words, first, _ = lined[names[0]]
    n_tokens = len(first.reference.tokens)
    rs = first.reference.source_index
    turn_of = lineup.word_turns(transcript)

    # For each engine: per reference token, ("equal", None) or ("sub", hyp token, raw word).
    per_engine = {}
    inserted_before: set[int] = set()   # reference positions with an engine word added just before
    engine_tokens = Counter()
    for name in names:
        _, _, al, words = lined[name]
        engine_tokens.update(al.hypothesis.tokens)
        state: list[tuple] = [("other",)] * n_tokens
        hs = al.hypothesis.source_index
        for c in al.chunks:
            if c.kind == "equal":
                for i in range(c.ref_start, c.ref_end):
                    state[i] = ("equal",)
            elif c.kind == "insert":
                inserted_before.add(c.ref_start)
            elif c.kind == "substitute" and c.ref_length == 1 and c.hyp_length == 1:
                j = c.hyp_start
                raw = words[hs[j]].text
                # The engine's word as written must be this one compared word alone.
                if as_compared(raw) == [al.hypothesis.tokens[j]]:
                    state[c.ref_start] = ("sub", al.hypothesis.tokens[j], raw)
        per_engine[name] = state

    times = None
    rows = []
    for i in range(1, n_tokens - 1):
        states = [per_engine[n][i] for n in names]
        if any(s[0] != "sub" for s in states):
            continue
        heard = {s[1] for s in states}
        if len(heard) != 1:
            continue
        if any(per_engine[n][k][0] != "equal" for n in names for k in (i - 1, i + 1)):
            continue
        if i in inserted_before or i + 1 in inserted_before:
            continue
        ref_token = first.reference.tokens[i]
        if as_compared(reference_words[rs[i]]) != [ref_token]:
            continue
        hyp_token = states[0][1]
        if any(ch.isdigit() for ch in ref_token + hyp_token):
            continue
        if times is None:
            times = lineup.reference_times(lined)
        w = rs[i]
        rows.append({
            "corpus": job["corpus"], "part": job["term"], "recording": job["docket"],
            "time": round(times[w], 2), "speaker": transcript.turns[turn_of[w]].speaker
            if w < len(turn_of) else "",
            "record_word": reference_words[w], "record": ref_token, "engines": hyp_token,
            "engine_words": " | ".join(f"{n}: {s[2]}" for n, s in zip(names, states)),
            "n_engines": len(names),
            "record_context": " ".join(reference_words[max(0, w - CONTEXT):w]) + " ["
            + reference_words[w] + "] " + " ".join(reference_words[w + 1:w + 1 + CONTEXT]),
        })
    return {"corpus": job["corpus"], "rows": rows, "ref_tokens": n_tokens,
            "engine_tokens": engine_tokens}


def as_compared(word: str) -> list[str]:
    """One written word as the comparison reads it on its own (standard rule, with the
    harmonise fixes), before any joining with its neighbours."""
    return lineup.normalize_tokens([word], "standard", harmonise=True).tokens


#: Tense, modal and other swaps of one word for its own other form. Reworded speech, a
#: style rule or an engine tidying, not a slip of the fingers.
GRAMMAR_SWAPS = [{"are", "were", "is", "was", "be", "been"}, {"can", "could"}, {"will", "would"},
                 {"shall", "should"}, {"may", "might"}, {"do", "did", "does", "done"},
                 {"have", "had", "has"}, {"say", "said", "says"}, {"go", "went", "goes", "gone"},
                 {"get", "got", "gets"}, {"come", "came", "comes"}, {"know", "knew", "knows"},
                 {"see", "saw", "seen"}, {"think", "thought"}, {"take", "took", "taken"},
                 {"tell", "told"}, {"make", "made"}, {"yes", "yeah", "yep", "yup"},
                 {"toward", "towards"}, {"a", "an", "the"}]


def bases(w: str) -> set[str]:
    """The word and what it could be with an ending taken off."""
    out = {w}
    for suffix, back in (("ies", "y"), ("es", ""), ("s", ""), ("ied", "y"), ("ed", ""), ("ed", "e"),
                         ("d", ""), ("ing", ""), ("ing", "e"), ("ly", ""), ("er", ""), ("est", "")):
        if w.endswith(suffix) and len(w) - len(suffix) >= 2:
            out.add(w[: len(w) - len(suffix)] + back)
    return out


def word_form(a: str, b: str) -> bool:
    """The same word in another form: an ending, or a tense or modal swap."""
    return bool(bases(a) & bases(b)) or any(a in s and b in s for s in GRAMMAR_SWAPS)


#: A swap seen in this many recordings of one data set is a habit, not a slip.
REPEATED_IN = 3


def sort_into_group(r: dict, known: set[str], outlines: dict, repeated: bool) -> dict:
    a, b = r["record"], r["engines"]
    spell = jellyfish.damerau_levenshtein_distance(a, b)
    sound = jellyfish.metaphone(a) == jellyfish.metaphone(b)
    steno = steno_distance(a, b, outlines)
    a_word, b_word = a in known, b in known
    if word_form(a, b):
        group = "word_form"
    elif repeated:
        group = "repeated_pair"
    elif not a_word and b_word and spell <= 2:
        group = "not_a_word"
    elif a_word and b_word and min(len(a), len(b)) >= 4 and steno is not None and steno <= 1:
        group = "steno_one_key"
    elif a_word and b_word and spell == 1 and not sound:
        group = "one_letter"
    elif sound:
        group = "sound_alike"
    else:
        group = "other_word"
    return {"spelling_distance": spell, "sound_alike": sound, "steno_keys": steno,
            "record_is_word": a_word, "group": group}


def summary(df: pd.DataFrame, ref_tokens: Counter) -> str:
    lines = ["Candidates: every engine wrote the same single word in place of the record's,",
             "with the words on either side matching. Per 10,000 record words.", ""]
    long_ = df[df.record.str.len() >= 4]
    for title, part in (("All words", df), ("Words of 4+ letters", long_)):
        lines.append(title)
        table = part.groupby(["corpus", "group"]).size().unstack(fill_value=0).reindex(columns=GROUPS, fill_value=0)
        table["all"] = table.sum(axis=1)
        rate = table.div(pd.Series(ref_tokens), axis=0) * 10_000
        both = table.astype(str) + " (" + rate.round(2).astype(str) + ")"
        both.insert(0, "record words", pd.Series(ref_tokens).map("{:,}".format))
        lines.append(both.to_string())
        lines.append("")
    for group in ("steno_one_key", "not_a_word", "one_letter"):
        lines.append(f"{group}, 15 drawn at random per data set (record -> engines):")
        for corpus, g in df[df.group == group].groupby("corpus"):
            pick = g.sample(min(15, len(g)), random_state=1)
            lines.append(f"  {corpus}: " + "; ".join(pick.record + " -> " + pick.engines))
        lines.append("")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("corpus", nargs="*", default=list(lineup.PARTS))
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    started = time.monotonic()
    outlines = load_plover()
    jobs = [job for corpus in args.corpus for job in lineup.recordings(corpus)]
    rows, ref_tokens, engine_tokens = [], Counter(), Counter()
    with ProcessPoolExecutor(args.workers) as pool:
        for number, result in enumerate(pool.map(one, jobs, chunksize=2), 1):
            rows += result["rows"]
            ref_tokens[result["corpus"]] += result["ref_tokens"]
            engine_tokens.update(result["engine_tokens"])
            if number % 50 == 0 or number == len(jobs):
                print(f"[{number}/{len(jobs)}] {len(rows)} candidates "
                      f"{(time.monotonic() - started) / 60:.1f} min", flush=True)

    known = set(outlines) | {t for t, n in engine_tokens.items() if n >= KNOWN_FROM_ENGINES}
    seen_in = defaultdict(set)
    for r in rows:
        seen_in[(r["corpus"], r["record"], r["engines"])].add(r["recording"])
    for r in rows:
        n = len(seen_in[(r["corpus"], r["record"], r["engines"])])
        r["pair_recordings"] = n
        r.update(sort_into_group(r, known, outlines, n >= REPEATED_IN))
    df = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "candidates.csv", index=False, encoding="utf-8")
    text = summary(df, ref_tokens)
    (OUT / "summary.txt").write_text(text, encoding="utf-8")
    print(text)
    test = df[(df.recording == "16-1495") & df.record.isin(["injuries", "injures"])]
    print("Check, grand injuries/injures in 16-1495:")
    print(test[["time", "record", "engines", "steno_keys", "group"]].to_string(index=False) if len(test)
          else "  NOT FOUND")


if __name__ == "__main__":
    main()
