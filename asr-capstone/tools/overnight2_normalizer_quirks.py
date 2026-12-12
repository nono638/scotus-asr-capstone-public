r"""Overnight 2, parts C and D: where the scoring's text normalizer changes what is scored, and
OpenAI's normalizer against the project's NCRA-style rule.

The question. Before any word is counted, both the reference and the engine's text go through
OpenAI's English normalizer (the Whisper paper's) and then the project's own rules
(`pipeline/scotus_asr/scoring/normalize.py`, `harmonise.py`): the "benchmark rule".
(C) Which of those rules change what is scored in a way a reader would not expect (contractions
expanded, "'s" read as "is", "cause" read as "because", "hm" and "mm-hmm", numbers, titles,
spellings, hyphens, words deleted whole), how often does each happen for each engine and data
set, and how far could each move a word error rate at most?
(D) How does each engine score under the court reporters' grading rule
(`pipeline/scotus_asr/scoring/ncra.py`, built from the NCRA's "What is an Error?" guide, never
wired into the scoring before) next to the benchmark rule?

How to run it (processor only; every recording of the four data sets, four engines; about a
quarter of an hour on 12 processes; it re-transcribes nothing and rewrites no existing file):

    ..\.venv\Scripts\python.exe tools\overnight2_normalizer_quirks.py
    ..\.venv\Scripts\python.exe tools\overnight2_normalizer_quirks.py --probes-only   (no D: drive needed)
    ..\.venv\Scripts\python.exe tools\overnight2_normalizer_quirks.py --limit 3       (a quick test: 3 recordings a data set)

It reads the stored transcripts and references of the line-up's runs (`tools/lineup.py`, on D:)
and `findings/recordings.csv` (to check that its benchmark scores are the published ones).

What it writes (new files only, all under `findings/overnight-2/`):

    C-probes.csv              test sentences through each normalizer: input -> output
    C-probe-pairs.csv         test pairs (reference, engine): errors counted under each rule
    C-contractions.csv        per data set, engine and contraction rule: how often the form is
                              written on each side, and the scored errors it hides or creates
    C-contraction-pairs.csv   the commonest written pairs behind those counts (examples)
    C-other-rules.csv         the same for the other rules (back-channels, fillers, numbers,
                              titles, spellings, hyphens, brackets, curly apostrophes)
    C-other-pairs.csv         the commonest written pairs behind those counts (examples)
    C-word-forms.csv          how often each back-channel and filler spelling is written
    C-wer-switches.csv        the benchmark rule with one rule switched off at a time, rescored
                              (no contraction expansion; fillers kept; "hm" rule off)
    D-probes.csv              the probes, for the notebook (benchmark, OpenAI alone, NCRA)
    D-probe-pairs.csv         the probe pairs, for the notebook
    D-wer-by-rule.csv         pooled error rate per data set and engine under each rule
    D-wer-per-recording.csv   the same per recording (errors and reference words)
    D-disagreements.csv       how many errors one rule counts and the other does not, by kind
    D-real-pairs.csv          real stretches where the two rules score differently, with both
                              alignments (drawn at random, seed 2026)
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import jiwer
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))

from scotus_asr.scoring import normalize  # noqa: E402
from scotus_asr.scoring.align import align_words  # noqa: E402
from scotus_asr.scoring.harmonise import ALTERNATES, CONTRACTED, SUBSECTION_WORDS, _glue_pieces  # noqa: E402
from scotus_asr.scoring.ncra import _american, ncra_tokens  # noqa: E402

CAPSTONE = Path(__file__).resolve().parent.parent
OUT = CAPSTONE / "findings" / "overnight-2"
CORPORA = ["scotus", "coraal", "edacc", "earnings22"]
ENGINES = ["Qwen3", "Whisper", "Parakeet", "Nemotron"]
SEED = 2026
#: A stretch longer than this many tokens on either side is not sorted into a kind.
LONGEST = 8

# --------------------------------------------------------------------------------------
# The normalizers. OpenAI's is built once per process; every result is remembered, because
# the scoring normalizes one word at a time and the same words come round again and again.
# --------------------------------------------------------------------------------------

_made: dict[str, object] = {}


def _openai(kind: str = "plain"):
    """OpenAI's English normalizer; "fillers" keeps its fillers, "nocontr" expands no contraction."""
    if kind not in _made:
        from whisper_normalizer.english import EnglishTextNormalizer

        n = EnglishTextNormalizer()
        if kind == "fillers":
            n.ignore_patterns = r"\b(qqqqzzzzqqqq)\b"
        if kind == "nocontr":
            # Titles ("mr" -> "mister ") end in a space in OpenAI's table; contractions do not.
            n.replacers = {k: v for k, v in n.replacers.items() if v.endswith(" ")}
        _made[kind] = n
    return _made[kind]


def _remember(fn):
    seen: dict[str, str] = {}

    def wrapped(text: str) -> str:
        out = seen.get(text)
        if out is None:
            out = seen[text] = fn(text)
        return out

    return wrapped


@_remember
def openai_whole(text: str) -> str:
    """OpenAI's normalizer alone on a stretch of text, as a leaderboard applies it."""
    return " ".join(_openai()(text).split())


_INNER_APOSTROPHE = re.compile(r"(?<=\w)['’](?=\w)")


def _no_hm(text: str) -> str:
    return openai_whole(text)


def _fillers_kept(text: str) -> str:
    return " ".join(_openai("fillers")(text).split())


def _no_contractions(text: str) -> str:
    # An apostrophe inside a word becomes letters, so "we'll" stays apart from "well".
    text = _INNER_APOSTROPHE.sub("qz", text)
    return " ".join(t for t in _openai("nocontr")(text).split() if not normalize._HM.match(t))


#: The benchmark rule with one rule switched off. Registered beside the project's own rules
#: for this process only (nothing on disk changes), so `align_words` runs its usual two passes.
SWITCHES = {"q_no_contractions": _no_contractions, "q_fillers_kept": _fillers_kept, "q_no_hm": _no_hm}
normalize.NORMALIZERS["standard"] = _remember(normalize._standard)      # same answers, remembered
for _name, _fn in SWITCHES.items():
    normalize.NORMALIZERS[_name] = _remember(_fn)
    normalize.WHOLE_NUMBER_PHRASES.add(_name)

_standard = normalize.NORMALIZERS["standard"]


def benchmark_one_side(text: str) -> str:
    """The benchmark rule on one text (the part of it that needs no second text)."""
    from scotus_asr.scoring.harmonise import join_cannot

    t = normalize.normalize_tokens(text.split(), "standard", harmonise=True)
    return " ".join(join_cannot(t.tokens, t.source_index)[0])


def ncra(text: str) -> str:
    return " ".join(ncra_tokens(text))


_ncra_seen: dict[str, tuple] = {}


def ncra_key(text: str) -> tuple:
    out = _ncra_seen.get(text)
    if out is None:
        out = _ncra_seen[text] = tuple(ncra_tokens(text))
    return out


# --------------------------------------------------------------------------------------
# Probes
# --------------------------------------------------------------------------------------

PROBES = [
    # (group, text)
    ("contraction", "I'd like to go."), ("contraction", "I would like to go."),
    ("contraction", "I'd gone home."), ("contraction", "I had gone home."),
    ("contraction", "I'd seen it before."), ("contraction", "He's here."),
    ("contraction", "He's been here."), ("contraction", "He's finished already."),
    ("contraction", "It's had its day."), ("contraction", "Who's there? Whose is it?"),
    ("contraction", "Let's go."), ("contraction", "that's what's happening"),
    ("contraction", "You can't. You cannot. You can not."), ("contraction", "I won't. I shan't. I don't."),
    ("contraction", "they'd've, should've, shoulda"), ("contraction", "don’t (curly apostrophe)"),
    ("contraction", "it’s (curly apostrophe)"),
    ("possessive", "the court's ruling"), ("possessive", "The court's going to rule."),
    ("possessive", "the courts ruling"), ("possessive", "Roberts's view and the Respondents' brief"),
    ("possessive", "everyone's rights"), ("possessive", "one's own home"),
    ("cause", "'cause I said so"), ("cause", "because I said so"),
    ("cause", "the probable cause standard"), ("cause", "the cause of action"),
    ("informal", "I'm gonna go."), ("informal", "I am going to go."),
    ("informal", "We gotta wanna kinda sorta dunno."), ("informal", "I'ma tell you. Imma tell you."),
    ("informal", "finna tryna lemme gimme"), ("informal", "y'all come back"),
    ("informal", "you all come back"), ("informal", "ya'll come back"),
    ("informal", "It ain't right."), ("informal", "It isn't right."),
    ("informal", "tell 'em"), ("informal", "tell them"), ("informal", "nothin' goin' on"),
    ("informal", "nothing going on"), ("informal", "yes, ma'am"),
    ("back-channel", "Hm. Hmm. Hmmm. Mm. Mmm."), ("back-channel", "Mhm. Mm-hmm. Mm-hm. Uh-huh."),
    ("back-channel", "mm hmm"), ("back-channel", "mmhmm"),
    ("back-channel", "Uh-uh. Huh-uh. Mm-mm. Unh-unh. Nuh-uh."),
    ("filler", "Um, I, uh, think so."), ("filler", "uhh umm uhm erm er ah eh huh"),
    ("filler", "Oh, I see."), ("filler", "I -- I think -- we -- we do."), ("filler", "it- it- it w- was"),
    ("number", "one point five"), ("number", "1.5"), ("number", "one and a half"), ("number", "1 1/2"),
    ("number", "a half"), ("number", "$1.5 million"), ("number", "1.5 million dollars"),
    ("number", "one point five million dollars"), ("number", "$5"), ("number", "five dollars"),
    ("number", "five bucks"), ("number", "$5.25"), ("number", "five dollars and twenty-five cents"),
    ("number", "2 percent"), ("number", "two percent"), ("number", "2%"),
    ("number", "nineteen ninety-five"), ("number", "1995"), ("number", "the 1990s"),
    ("number", "the nineties"), ("number", "twenty oh six"), ("number", "2006"), ("number", "six oh two"),
    ("number", "oh one"), ("number", "zero point five"), ("number", "0.5"), ("number", "point five"),
    ("number", "first"), ("number", "1st"), ("number", "the Fifth Amendment"),
    ("number", "the 5th Amendment"), ("number", "one"), ("number", "1"), ("number", "no one"),
    ("number", "one or two"), ("number", "a hundred"), ("number", "100"), ("number", "a thousand"),
    ("number", "1,000"), ("number", "two thirds"), ("number", "2/3"), ("number", "double oh seven"),
    ("number", "five o'clock"), ("number", "5:00"), ("number", "10:30"), ("number", "ten thirty"),
    ("number", "May 1st, 1951"), ("number", "May first, nineteen fifty-one"),
    ("number", "Section 1983"), ("number", "section nineteen eighty-three"),
    ("number", "ninth grade"), ("number", "9th grade"), ("number", "twenty-ninth"),
    ("number", "wait one second"), ("number", "wait 1 second"), ("number", "a second time"),
    ("number", "twenty-four thousand"), ("number", "24,000"), ("number", "the 1990's"), ("number", "the '90s"),
    ("number", "50/50"), ("number", "10 a.m."), ("number", "Q1"),
    ("symbol", "um… I think"), ("symbol", "wait… what"), ("symbol", "R&D"), ("symbol", "you & me"),
    ("symbol", "401(k)"), ("symbol", "401k"),
    ("citation", "3553(e)"), ("citation", "3553 e"), ("citation", "375 subsection A"),
    ("citation", "Title VII"), ("citation", "Title 7"), ("citation", "Article III"),
    ("spelling", "colour"), ("spelling", "favourite programme centre"), ("spelling", "judgement"),
    ("spelling", "travelling"), ("spelling", "grey"), ("spelling", "café naïve"),
    ("title", "Mr. Smith"), ("title", "Mister Smith"), ("title", "Mrs. Smith"), ("title", "Missus Smith"),
    ("title", "Ms. Smith"), ("title", "Miss Smith"), ("title", "Dr. Jones"), ("title", "Doctor Jones"),
    ("title", "St. Louis"), ("title", "Saint Louis"), ("title", "Main St."), ("title", "Gen. Verrilli"),
    ("title", "General Verrilli"), ("title", "the sales rep said"), ("title", "the gen pop"),
    ("title", "rev per share"), ("title", "hon, come here"), ("title", "Jr."),
    ("initialism", "the U.S. Government"), ("initialism", "the US Government"), ("initialism", "U.S.C."),
    ("initialism", "AT&T"),
    ("hyphen", "e-mail"), ("hyphen", "email"), ("hyphen", "e mail"), ("hyphen", "well-known"),
    ("hyphen", "well known"), ("hyphen", "cash flow"), ("hyphen", "cashflow"), ("hyphen", "co-operate"),
    ("alternate", "OK"), ("alternate", "okay"), ("alternate", "O.K."), ("alternate", "alright"),
    ("alternate", "all right"), ("alternate", "versus"), ("alternate", "vs."), ("alternate", "v."),
    ("alternate", "etc."), ("alternate", "et cetera"),
    ("deleted", "(Laughter.)"), ("deleted", "(Laughter and applause.)"),
    ("deleted", "He said (inaudible) twice."), ("deleted", "[inaudible]"), ("deleted", "<laugh>"),
    ("kept", "the the the"), ("kept", "yeah yes yep"), ("kept", "Thank you. Thank you."),
]

PROBE_PAIRS = [
    # (group, reference, engine, what it shows)
    ("contraction", "I'd like to go", "I would like to go", "a contraction against its full form"),
    ("contraction", "I'd seen it", "I had seen it", "'d that means had"),
    ("contraction", "he's finished already", "he has finished already", "'s that means has"),
    ("contraction", "I don't know", "I do not know", "a contraction against its full form"),
    ("contraction", "I don't know", "I don’t know", "the same words, one with a curly apostrophe"),
    ("contraction", "it's over", "its over", "a sound-alike: it's against its"),
    ("contraction", "who's there", "whose there", "a sound-alike: who's against whose"),
    ("contraction", "they're here", "their here", "a sound-alike: they're against their"),
    ("contraction", "it ain't right", "it isn't right", "ain't made standard"),
    ("possessive", "the court's ruling", "the courts ruling", "possessive against plural"),
    ("possessive", "the court's going to rule", "the court is going to rule", "'s that means is, on a noun"),
    ("possessive", "everyone's rights", "everyones rights", "possessive of a pronoun"),
    ("possessive", "THE PEOPLE'S CHOICE", "the people's choice", "the same words, the reference in capitals (EdAcc)"),
    ("cause", "'cause I said so", "because I said so", "'cause against because"),
    ("cause", "the probable cause standard", "the probable because standard", "cause, the noun, against because"),
    ("informal", "I'm gonna go", "I am going to go", "gonna against going to"),
    ("informal", "y'all come back", "you all come back", "y'all against you all"),
    ("informal", "tell 'em", "tell them", "'em against them"),
    ("informal", "nothin' goin' on", "nothing going on", "dropped g"),
    ("back-channel", "Mm-hmm. I did.", "I did.", "a yes sound left out"),
    ("back-channel", "Mm-hmm. I did.", "Mm. I did.", "a yes sound written as a hum"),
    ("back-channel", "Mm-hmm. I did.", "Uh-huh. I did.", "two yes sounds"),
    ("back-channel", "Mm-hmm. I did.", "mm hmm I did", "a yes sound written as two words"),
    ("back-channel", "Uh-uh. I didn't.", "Uh-huh. I didn't.", "a no sound against a yes sound"),
    ("back-channel", "Mm-mm. I didn't.", "I didn't.", "a no sound left out"),
    ("back-channel", "Hm. I see.", "I see.", "a hum left out"),
    ("filler", "Um, I, uh, think so", "I think so", "fillers left out"),
    ("filler", "Er, I think so", "I think so", "a filler OpenAI's list does not have"),
    ("filler", "I -- I think we -- we do", "I think we do", "restarts written once"),
    ("number", "one point five", "1.5", "a decimal in words"),
    ("number", "one and a half", "1.5", "a half in words"),
    ("number", "one and a half", "1 1/2", "a half as a fraction"),
    ("number", "1.5 million dollars", "$1.5 million", "money with a scale word"),
    ("number", "five dollars and twenty-five cents", "$5.25", "dollars and cents"),
    ("number", "a hundred dollars", "$100", "a hundred"),
    ("number", "nineteen ninety-five", "1995", "a year in words"),
    ("number", "the nineties", "the 1990s", "a decade"),
    ("number", "five o'clock", "5:00", "a time"),
    ("number", "ten thirty", "10:30", "a time"),
    ("number", "two thirds", "2/3", "a fraction"),
    ("number", "May first, 1951", "May 1, 1951", "a date"),
    ("number", "the Fifth Amendment", "the 5th Amendment", "an ordinal"),
    ("number", "oh, one more", "0, one more", "oh read as zero"),
    ("number", "no one came", "no 1 came", "one as a digit"),
    ("number", "in the ninth grade", "in the 9th grade", "ninth, the one ordinal OpenAI's table misses"),
    ("number", "twenty-four thousand people", "24,000 people", "a hyphen inside a number in words"),
    ("number", "raised $12.3 million", "raised twelve point three million dollars", "money with a scale word, in words"),
    ("number", "wait one second", "wait 1 second", "\"one second\" read as a number"),
    ("number", "count one, two", "count one two", "the same words, a comma between two numbers"),
    ("symbol", "and, uh… I'm also", "and I'm also", "a filler with an ellipsis"),
    ("symbol", "you & me", "you and me", "an ampersand"),
    ("symbol", "our R&D spend", "our R and D spend", "an ampersand inside a word"),
    ("symbol", "a 401(k) plan", "a 401k plan", "parentheses inside a word"),
    ("citation", "section 3553(e)", "section 3553 E", "a section letter in parentheses"),
    ("citation", "Title VII", "Title 7", "a Roman numeral"),
    ("spelling", "the colour of the centre", "the color of the center", "British against American"),
    ("title", "Mr. Smith", "Mister Smith", "a title"),
    ("title", "Ms. Smith", "Miss Smith", "Ms. against Miss"),
    ("title", "Main St.", "Main Street", "St. read as saint"),
    ("title", "the sales rep said", "the sales representative said", "rep read as representative"),
    ("initialism", "the U.S. Government", "the US Government", "full stops in an initialism"),
    ("hyphen", "an e-mail", "an email", "a hyphen"),
    ("hyphen", "the cash flow", "the cashflow", "open against closed compound"),
    ("hyphen", "a well-known case", "a well known case", "a hyphen"),
    ("alternate", "all right", "alright", "two spellings"),
    ("alternate", "Roe v. Wade", "Roe versus Wade", "v. against versus"),
    ("alternate", "OK", "okay", "two spellings"),
    ("deleted", "Yes. (Laughter.) No.", "Yes. No.", "a note in parentheses"),
]


def _errors(ref: str, hyp: str) -> int:
    if not ref.strip():
        return len(hyp.split())
    o = jiwer.process_words(ref, hyp)
    return o.substitutions + o.deletions + o.insertions


def _show(ref_tokens: list[str], hyp_tokens: list[str]) -> str:
    """An alignment on one line: matching words plain, differences in brackets."""
    if not ref_tokens:
        return " ".join(f"[nothing > {t}]" for t in hyp_tokens)
    o = jiwer.process_words(" ".join(ref_tokens), " ".join(hyp_tokens))
    out = []
    for c in o.alignments[0]:
        r, h = ref_tokens[c.ref_start_idx:c.ref_end_idx], hyp_tokens[c.hyp_start_idx:c.hyp_end_idx]
        if c.type == "equal":
            out += r
        elif c.type == "substitute":
            out += [f"[{a} > {b}]" for a, b in zip(r, h)]
        elif c.type == "delete":
            out += [f"[{a} > nothing]" for a in r]
        else:
            out += [f"[nothing > {b}]" for b in h]
    return " ".join(out)


def score_pair(ref_words: list[str], hyp_words: list[str], hyp_text: str | None = None) -> dict:
    """One stretch scored under the three rules, with the tokens and the alignment of each."""
    ref_text = " ".join(w.strip() for w in ref_words)
    hyp_text = hyp_text if hyp_text is not None else " ".join(w.strip() for w in hyp_words)
    b = align_words(ref_words, hyp_words, "standard", harmonise=True)
    bench_r, bench_h = b.reference.tokens, b.hypothesis.tokens
    o_r, o_h = openai_whole(ref_text).split(), openai_whole(hyp_text).split()
    n_r, n_h = list(ncra_tokens(ref_text)), list(ncra_tokens(hyp_text))
    return {
        "benchmark_errors": b.substitutions + b.deletions + b.insertions,
        "openai_errors": _errors(" ".join(o_r), " ".join(o_h)),
        "ncra_errors": _errors(" ".join(n_r), " ".join(n_h)),
        "benchmark_alignment": _show(bench_r, bench_h),
        "openai_alignment": _show(o_r, o_h),
        "ncra_alignment": _show(n_r, n_h),
    }


def write_probes() -> None:
    rows = []
    for group, text in PROBES:
        words = text.split()
        rows.append({
            "group": group, "input": text,
            "openai_whole_text": openai_whole(text),
            "openai_word_by_word": normalize.normalize_tokens(words, "standard", harmonise=False).text,
            "benchmark": benchmark_one_side(text),
            "lowercase_nopunct": normalize.normalize_tokens(words, "lowercase_nopunct").text,
            "ncra": ncra(text),
        })
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "C-probes.csv", index=False, encoding="utf-8")
    t[["group", "input", "benchmark", "openai_whole_text", "ncra"]].to_csv(
        OUT / "D-probes.csv", index=False, encoding="utf-8")
    rows = []
    for group, ref, hyp, what in PROBE_PAIRS:
        rows.append({"group": group, "what": what, "reference": ref, "engine": hyp,
                     **score_pair(ref.split(), hyp.split())})
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "C-probe-pairs.csv", index=False, encoding="utf-8")
    t.to_csv(OUT / "D-probe-pairs.csv", index=False, encoding="utf-8")
    print(f"probes: {len(PROBES)} sentences, {len(PROBE_PAIRS)} pairs")


# --------------------------------------------------------------------------------------
# Sorting written words into rules
# --------------------------------------------------------------------------------------

def bare(word: str) -> str:
    """A written word, lower case, edge punctuation off, apostrophes kept and made straight."""
    word = word.strip().replace("’", "'").replace("‘", "'").lower()
    return re.sub(r"^[^\w'$]+|[^\w'%]+$", "", word)


_PRONOUN_S = {b + "'s" for b in CONTRACTED} - {"let's"}
_INFORMAL = {"gonna", "wanna", "gotta", "kinda", "sorta", "dunno", "woulda", "coulda", "shoulda"}

#: The contraction rules, tested in this order on one bare word. Name, test, what the
#: benchmark rule does with it.
CONTRACTION_RULES = [
    ("'cause (with apostrophe)", lambda w: w == "'cause", "-> because"),
    ("cause (no apostrophe)", lambda w: w == "cause", "-> because, the noun too (\"probable cause\" -> \"probable because\")"),
    ("gonna", lambda w: w == "gonna", "-> going to"),
    ("wanna", lambda w: w == "wanna", "-> want to"),
    ("gotta", lambda w: w == "gotta", "-> got to"),
    ("kinda / sorta", lambda w: w in ("kinda", "sorta"), "-> kind of / sort of"),
    ("dunno", lambda w: w == "dunno", "-> do not know"),
    ("woulda / coulda / shoulda", lambda w: w in ("woulda", "coulda", "shoulda"), "-> would have ..."),
    ("I'ma / imma", lambda w: w in ("i'ma", "imma", "i'mma"), "-> i am going to (\"I'mma\" is left as \"i mma\")"),
    ("finna / tryna / lemme / gimme", lambda w: w in ("finna", "tryna", "lemme", "gimme", "tryin'a"), "left as written"),
    ("y'all", lambda w: w in ("y'all", "yall"), "y'all -> you all (\"yall\" is left as written)"),
    ("ya'll", lambda w: w == "ya'll", "-> ya will"),
    ("ain't", lambda w: w in ("ain't", "aint"), "-> aint (one word; not \"is not\")"),
    ("can't", lambda w: w == "can't", "-> cannot (OpenAI: can not; project joins it)"),
    ("won't / shan't", lambda w: w in ("won't", "shan't"), "-> will not / shall not"),
    ("n't (others)", lambda w: w.endswith("n't"), "-> not as a word of its own"),
    ("let's", lambda w: w == "let's", "-> let us"),
    ("'s on a pronoun (it's, that's, he's)", lambda w: w in _PRONOUN_S, "-> is (-> has before been, got, gotten)"),
    ("'s on any other word (court's)", lambda w: w.endswith("'s"), "project: -> plural (\"courts\"); OpenAI alone: -> \"court is\""),
    ("s' (plural possessive)", lambda w: len(w) > 2 and w.endswith("s'"), "project: apostrophe dropped; OpenAI alone: the same"),
    ("'d", lambda w: w.endswith("'d"), "-> would (\"had\" only when the other side wrote had)"),
    ("'ll", lambda w: w.endswith("'ll"), "-> will"),
    ("'re", lambda w: w.endswith("'re"), "-> are"),
    ("'ve", lambda w: w.endswith("'ve"), "-> have"),
    ("'m", lambda w: w.endswith("'m"), "-> am"),
    ("'em", lambda w: w in ("'em", "em"), "left as \"em\" (not \"them\")"),
    ("-in' (dropped g)", lambda w: len(w) > 4 and w.endswith("in'"), "left as written (\"goin\")"),
    ("ma'am", lambda w: w == "ma'am", "-> madam"),
]
RULE_DOES = {name: does for name, _, does in CONTRACTION_RULES}

_YES = re.compile(r"^(?:uh-?huh|uh-?hum|mm-?hmm+|mm-?hm|mhm+|mmhmm|m-?hm+|um-?hum|unh-?hunh)$")
_NO = re.compile(r"^(?:uh-uh|huh-uh|mm-mm|unh-unh|nuh-uh|uh-unh|hunh-uh|nuh-unh)$")
_OPENAI_FILLERS = {"hmm", "mm", "mhm", "mmm", "uh", "um"}
_OTHER_FILLERS = {"uhh", "uhhh", "umm", "ummm", "uhm", "erm", "er", "ah", "eh", "huh", "ahh", "ehm", "em-hm"}
_TITLES = {"mr", "mrs", "st", "dr", "prof", "capt", "gov", "ald", "gen", "sen", "rep", "pres", "rev", "hon",
           "asst", "assoc", "lt", "col", "jr", "sr", "esq"}
_TITLE_FULL = {"mister", "missus", "saint", "doctor", "professor", "captain", "governor", "alderman",
               "general", "senator", "representative", "president", "reverend", "honorable", "assistant",
               "associate", "lieutenant", "colonel", "junior", "senior", "esquire", "miss", "ms", "street"}
_ALTERNATE_WORDS = {"alright", "ok", "o.k", "okay", "versus", "vs", "v", "etc", "etcetera", "mt", "mount",
                    "o'clock"}
_NUMBER_WORDS = normalize._NUMBER_WORDS - {"second", "seconds"}
_ROMAN = re.compile(r"^(?:ii|iii|iv|vi|vii|viii|ix|xi|xii|xiii|xiv)$")


def contraction_rule(word: str) -> str:
    for name, test, _ in CONTRACTION_RULES:
        if test(word):
            return name
    return ""


def other_rule(word: str, raw: str) -> str:
    """The other rule one written word falls under, or ""."""
    w = word.strip(".")
    if _YES.match(w):
        return "back-channel: yes sound (uh-huh, mm-hmm, mhm)"
    if _NO.match(w):
        return "back-channel: no sound (uh-uh, mm-mm, huh-uh)"
    if normalize._HM.match(w) and w not in _OPENAI_FILLERS:
        return "hum only the project drops (hm, hmmm)"
    if w in _OPENAI_FILLERS:
        return "filler OpenAI drops (uh, um, hmm, mm, mmm)"
    if w in _OTHER_FILLERS:
        return "filler nobody drops (er, ah, eh, huh, uhh, umm)"
    if w == "oh":
        return "oh -> 0"
    if any(ch in raw for ch in "([<"):
        return "brackets and parentheses"
    if w in SUBSECTION_WORDS:
        return "\"subsection\" in a citation"
    if w in _TITLES:
        return "title or abbreviation expanded (mr, dr, st, gen, rep)"
    parts = w.split("-")
    if any(ch.isdigit() for ch in w) or all(p in _NUMBER_WORDS for p in parts) or "$" in w or "%" in w or w in ("percent", "dollars", "dollar", "cents"):
        return "numbers, money, dates"
    if w in _ALTERNATE_WORDS or w in ALTERNATES:
        return "alternates list (ok, alright, versus, etc.)"
    if _ROMAN.match(w):
        return "Roman numerals"
    if re.search(r"\w\.\w", w):
        return "initialisms with full stops (U.S.)"
    if "-" in w.strip("-"):
        return "hyphens and compounds"
    if w.isalpha() and _american(w) != w:
        return "British spelling -> American"
    return ""


def curly(raw: str) -> bool:
    return bool(_INNER_APOSTROPHE.search(raw)) and "’" in raw


def sort_stretch(ref: list[str], hyp: list[str]) -> tuple[str, str]:
    """(contraction rule, other rule) of a stretch, from the written words on both sides."""
    both = ref + hyp
    bares = [bare(w) for w in both]
    contraction = next((r for r in map(contraction_rule, bares) if r), "")
    other = next((r for r in (other_rule(b, w) for b, w in zip(bares, both)) if r), "")
    if not other:
        if any(w in _TITLE_FULL for w in bares) and any(w.strip(".") in _TITLES for w in bares):
            other = "title or abbreviation expanded (mr, dr, st, gen, rep)"
        elif not contraction and ref and hyp and                 re.sub(r"[\W_]", "", "".join(bare(w) for w in ref)) == re.sub(r"[\W_]", "", "".join(bare(w) for w in hyp)):
            other = "same letters, spaced or joined differently (cash flow, cashflow)"
    return contraction, other


# --------------------------------------------------------------------------------------
# One recording, one engine
# --------------------------------------------------------------------------------------

def _spaced(pieces: list[str]) -> bool:
    """Whether the engine's words arrive with a leading space (so some are split pieces)."""
    return sum(1 for p in pieces if p[:1].isspace()) * 2 > len(pieces)


def _join(pieces: list[str], spaced: bool) -> list[str]:
    """Written words from timed pieces: a piece with no space that starts with punctuation
    belongs to the word before ("dope" + "-themed")."""
    out: list[str] = []
    for p in pieces:
        if spaced and out and p and not p[0].isspace() and not p[0].isalnum():
            out[-1] += p
        else:
            out.append(p.strip())
    return [w for w in out if w]


def _wer_counts(ref: str, hyp: str) -> tuple[int, int]:
    if not ref:
        return len(hyp.split()), 0
    o = jiwer.process_words(ref, hyp)
    return o.substitutions + o.deletions + o.insertions, o.hits + o.substitutions + o.deletions


class Side:
    """One side of an alignment, in written words (pieces glued as the scoring glues them)."""

    def __init__(self, words: list[str], tokens, spaced: bool = False):
        glued, first = _glue_pieces(words)
        self.raw = glued
        # A piece the engine timed apart with no space before it ("-themed" after "dope")
        # is shown, and read by the whole-text normalizers, as part of the word before.
        self.joined = [spaced and g > 0 and not words[p][:1].isspace() and not words[p].strip()[:1].isalnum()
                       for g, p in enumerate(first)]
        # The scoring also glues a word that starts with an apostrophe onto the word before
        # ("of" + "'em"). For showing, and for the whole-text normalizers, it is its own
        # word unless the engine really timed it as a piece with no space before it.
        ends = first[1:] + [len(words)]
        self.shown = []
        for a, b in zip(first, ends):
            text = words[a].strip()
            for piece in words[a + 1:b]:
                text += ("" if spaced and not piece[:1].isspace() else " ") + piece.strip()
            self.shown.append(text)
        at = {p: g for g, p in enumerate(first)}
        self.g = [at[p] for p in tokens.source_index]       # token -> written word
        self.tokens = tokens.tokens
        self.spaced = spaced
        self.n_tokens = Counter(self.g)
        self.bare = [bare(w) for w in glued]
        # A word the rule deletes whole: no token came from it, and alone it normalizes to
        # nothing ("uh", "(Laughter.)"). "Mm-hmm" has a token (the project keeps it).
        self.dropped = [g not in self.n_tokens and _standard(w.strip()) == "" for g, w in enumerate(glued)]

    def stretch(self, t0: int, t1: int) -> tuple[int, int]:
        """The written words behind tokens t0..t1, up to the next token's word."""
        if t0 >= len(self.g):
            return len(self.raw), len(self.raw)
        g0 = self.g[t0]
        if t1 <= t0:
            return g0, g0
        g1 = self.g[t1] if t1 < len(self.g) else len(self.raw)
        return g0, max(g1, self.g[t1 - 1] + 1)

    def text(self, g0: int, g1: int) -> str:
        out: list[str] = []
        for g in range(g0, g1):
            if out and self.joined[g]:
                out[-1] += self.shown[g]
            else:
                out.append(self.shown[g])
        return " ".join(out)

    def kept(self, g0: int, g1: int) -> list[int]:
        return [g for g in range(g0, g1) if not self.dropped[g]]


def one(job: dict) -> dict:
    corpus, docket = job["corpus"], str(job["docket"])
    import lineup

    out = {"wer": [], "forms": Counter(), "hidden": Counter(), "charged": Counter(), "pairs": Counter(),
           "disagree": Counter(), "cands": []}
    for run in job["models"]:
        if run.name not in ENGINES:
            continue
        engine = run.name
        transcript = lineup.Transcript.from_dict(
            json.loads(run.reference_file(job["docket"]).read_text(encoding="utf-8")))
        words = lineup.drop_set_aside(transcript, lineup._load_asr_result(run.asr_file(job["docket"])).words)
        refw, hypw = transcript.full_text().split(), [w.text for w in words]
        spaced = _spaced(hypw)
        key = (corpus, engine)

        # ---- the scores -------------------------------------------------------------
        b = align_words(refw, hypw, "standard", harmonise=True)
        row = {"corpus": corpus, "part": job["term"], "recording": docket, "engine": engine,
               "benchmark_errors": b.substitutions + b.deletions + b.insertions,
               "benchmark_words": len(b.reference.tokens)}
        for name in SWITCHES:
            v = align_words(refw, hypw, name, harmonise=True)
            row[f"{name[2:]}_errors"] = v.substitutions + v.deletions + v.insertions
            row[f"{name[2:]}_words"] = len(v.reference.tokens)
        ref_text, hyp_text = " ".join(refw), " ".join(_join(hypw, spaced))
        row["openai_errors"], row["openai_words"] = _wer_counts(
            " ".join(_openai()(ref_text).split()), " ".join(_openai()(hyp_text).split()))
        ref_ncra, hyp_ncra = ncra_tokens(ref_text), ncra_tokens(hyp_text)
        row["ncra_errors"], row["ncra_words"] = _wer_counts(" ".join(ref_ncra), " ".join(hyp_ncra))
        # A guard: a bracket that never closes would make a whole-text normalizer delete
        # everything up to the next closing one. Count the tokens the whole-text reading loses
        # against reading the same text 200 words at a time.
        for side, text, whole in (("ref", refw, ref_ncra), ("hyp", _join(hypw, spaced), hyp_ncra)):
            pieces = sum(len(ncra_tokens(" ".join(text[i:i + 200]))) for i in range(0, len(text), 200))
            row[f"ncra_{side}_lost_whole"] = pieces - len(whole)
        out["wer"].append(row)

        # ---- how often each form is written -------------------------------------------
        R, H = Side(refw, b.reference), Side(hypw, b.hypothesis, spaced)
        for side, s in (("ref", R), ("hyp", H)):
            for raw, w in zip(s.raw, s.bare):
                if not w:
                    continue
                c = contraction_rule(w)
                if c:
                    out["forms"][key + ("contraction", c, side)] += 1
                    if curly(raw):
                        out["forms"][key + ("other", "curly apostrophe in a contraction", side)] += 1
                o = other_rule(w, raw)
                if o:
                    out["forms"][key + ("other", o, side)] += 1
                    if o.startswith(("back-channel", "hum", "filler", "oh")):
                        out["forms"][key + ("word", w.strip("."), side)] += 1

        # ---- tokens with no letter or digit: ".." is what is left of "uh…" ---------------
        label = "a scored token with no letter or digit (\"..\" left from \"uh…\")"
        for side, s in (("ref", R), ("hyp", H)):
            for t in s.tokens:
                if not any(ch.isalnum() for ch in t):
                    out["forms"][key + ("other", label, side)] += 1
                    out["pairs"][(corpus, "other", label, "token on the " + ("reference" if side == "ref" else "engine") + " side", t, "")] += 1
        for c in b.chunks:
            if c.kind != "equal":
                n = sum(1 for t in R.tokens[c.ref_start:c.ref_end] + H.tokens[c.hyp_start:c.hyp_end]
                        if not any(ch.isalnum() for ch in t))
                if n:
                    out["charged"][key + ("other", label, "errors")] += n
                    out["charged"][key + ("other", label, "stretches")] += 1   # one stretch, however many such tokens (was += n until 11 Dec 2026)

        # ---- which written words are scored whole as equal ------------------------------
        eq_r, eq_h = Counter(), Counter()
        chunks = b.chunks
        for c in chunks:
            if c.kind == "equal":
                for k in range(c.ref_end - c.ref_start):
                    eq_r[R.g[c.ref_start + k]] += 1
                    eq_h[H.g[c.hyp_start + k]] += 1
        rng = random.Random(f"{SEED}-{docket}-{engine}")
        cands: dict[str, list] = {"A": [], "B": []}
        seen = {"A": 0, "B": 0}

        def offer(kind: str, cand: tuple) -> None:
            """Keep up to 3 of each kind per recording and engine, each equally likely."""
            seen[kind] += 1
            if len(cands[kind]) < 3:
                cands[kind].append(cand)
            elif rng.random() < 3 / seen[kind]:
                cands[kind][rng.randrange(3)] = cand

        # ---- hidden: scored the same, written differently ------------------------------
        def close(event: tuple[int, int, int, int]) -> None:
            r0, r1, h0, h1 = event                     # token ranges
            a0, a1 = R.stretch(r0, r1)
            c0, c1 = H.stretch(h0, h1)
            ra, ha = R.kept(a0, a1), H.kept(c0, c1)
            if [R.bare[g] for g in ra] == [H.bare[g] for g in ha]:
                return
            if any(eq_r[g] != R.n_tokens[g] for g in ra if g in R.n_tokens) or \
                    any(eq_h[g] != H.n_tokens[g] for g in ha if g in H.n_tokens):
                return                                 # part of the word is in an error: not hidden
            rw, hw = [R.raw[g].strip() for g in ra], [H.raw[g].strip() for g in ha]
            contraction, other = sort_stretch(rw, hw)
            rtext, htext = R.text(a0, a1), H.text(c0, c1)
            same_ncra = ncra_key(rtext) == ncra_key(htext)
            same_openai = openai_whole(rtext) == openai_whole(htext)
            if contraction:
                out["hidden"][key + ("contraction", contraction)] += 1
                out["pairs"][(corpus, "contraction", contraction, "scored the same", " ".join(R.bare[g] for g in ra), " ".join(H.bare[g] for g in ha))] += 1
            label = other or ("" if contraction else "other")
            if label:
                out["hidden"][key + ("other", label)] += 1
                if label != "other":
                    out["pairs"][(corpus, "other", label, "scored the same", " ".join(R.bare[g] for g in ra), " ".join(H.bare[g] for g in ha))] += 1
            kind = contraction or label
            if not same_ncra:
                n = _errors(" ".join(ncra_key(rtext)), " ".join(ncra_key(htext)))
                out["disagree"][key + ("benchmark counts nothing, NCRA counts an error", kind)] += n
                offer("B", (r0, r1, h0, h1, kind))
            if not same_openai:
                out["disagree"][key + ("benchmark counts nothing, OpenAI alone counts an error", kind)] += 1

        for c in chunks:
            if c.kind != "equal":
                continue
            event = None
            for k in range(c.ref_end - c.ref_start):
                i, j = c.ref_start + k, c.hyp_start + k
                if event and (R.g[i] == R.g[event[1] - 1] or H.g[j] == H.g[event[3] - 1]):
                    event = (event[0], i + 1, event[2], j + 1)
                    continue
                if event:
                    close(event)
                event = (i, i + 1, j, j + 1)
            if event:
                close(event)

        # ---- charged: stretches the benchmark rule counts as errors ---------------------
        i = 0
        while i < len(chunks):
            if chunks[i].kind == "equal":
                i += 1
                continue
            j = i
            while j < len(chunks) and chunks[j].kind != "equal":
                j += 1
            spot = chunks[i:j]
            i = j
            r0, r1, h0, h1 = spot[0].ref_start, spot[-1].ref_end, spot[0].hyp_start, spot[-1].hyp_end
            errors = sum(max(c.ref_end - c.ref_start, c.hyp_end - c.hyp_start) for c in spot)
            if r1 - r0 > LONGEST or h1 - h0 > LONGEST:
                out["charged"][key + ("other", "long stretch (not sorted)", "errors")] += errors
                continue
            a0, a1 = R.stretch(r0, r1)
            c0, c1 = H.stretch(h0, h1)
            ra, ha = R.kept(a0, a1), H.kept(c0, c1)
            rb, hb = [R.bare[g] for g in ra], [H.bare[g] for g in ha]
            rw, hw = [R.raw[g].strip() for g in ra], [H.raw[g].strip() for g in ha]
            contraction, other = sort_stretch(rw, hw)
            is_curly = any(curly(w) for w in rw + hw)
            rtext, htext = R.text(a0, a1), H.text(c0, c1)
            same_written = rb == hb
            same_ncra = ncra_key(rtext) == ncra_key(htext)
            same_openai = openai_whole(rtext) == openai_whole(htext)
            labels = []
            if contraction:
                labels.append(("contraction", contraction))
            if other or not contraction:
                labels.append(("other", other or "other"))
            if is_curly:
                labels.append(("other", "curly apostrophe in a contraction"))
            for table, label in labels:
                k = key + (table, label)
                out["charged"][k + ("errors",)] += errors
                out["charged"][k + ("stretches",)] += 1
                if same_written:
                    out["charged"][k + ("errors_written_the_same",)] += errors
                if same_ncra:
                    out["charged"][k + ("errors_same_under_ncra",)] += errors
                if same_openai:
                    out["charged"][k + ("errors_same_under_openai_whole",)] += errors
                # One written word against one written word, more than one error: the
                # expansion made a one-word difference cost two ("it's" / "its").
                if len(rb) == 1 and len(hb) == 1 and errors > 1 and table == "contraction":
                    out["charged"][k + ("extra_errors_one_word_swap",)] += errors - 1
                if label != "other":
                    scored = "counted as an error" + ("; the NCRA rule counts none" if same_ncra else "")
                    out["pairs"][(corpus, table, label, scored, " ".join(rb), " ".join(hb))] += 1
            # "court's" (court is) against "court is": the project's possessive rule makes
            # the first "courts", so two errors where OpenAI's alone has none.
            if contraction.startswith("'s on any other word") and same_openai and not same_written:
                out["charged"][key + ("contraction", contraction, "errors_made_by_plural_rule")] += errors
            kind = contraction or other or "other"
            if same_ncra and not same_written:
                out["disagree"][key + ("benchmark counts an error, NCRA counts nothing", kind)] += errors
                offer("A", (r0, r1, h0, h1, kind))
            if same_openai and not same_written:
                out["disagree"][key + ("benchmark counts an error, OpenAI alone counts nothing", kind)] += errors

        # ---- candidates for the notebook's real pairs, with three matching tokens either side
        for kind_, kept in cands.items():
            for r0, r1, h0, h1, kind in kept:
                # Widen to three matching tokens either side (they line up one for one).
                left = min(3, r0, h0)
                right = min(3, len(R.g) - r1, len(H.g) - h1)
                a0, a1 = R.stretch(r0 - left, r1 + right)
                c0, c1 = H.stretch(h0 - left, h1 + right)
                ref_words = R.text(a0, a1).split()
                hyp_pieces = H.raw[c0:c1]
                if not ref_words or not hyp_pieces or len(ref_words) > 24 or len(hyp_pieces) > 24:
                    continue
                s = score_pair(ref_words, hyp_pieces, H.text(c0, c1))
                if s["benchmark_errors"] == s["ncra_errors"]:
                    continue
                out["cands"].append({"corpus": corpus, "recording": docket, "engine": engine,
                                     "which": "benchmark counts an error, NCRA counts nothing" if kind_ == "A"
                                     else "benchmark counts nothing, NCRA counts an error",
                                     "kind": kind, "reference": " ".join(ref_words), "engine_wrote": H.text(c0, c1), **s})
    return out


# --------------------------------------------------------------------------------------
# Putting it together
# --------------------------------------------------------------------------------------

def pct(errors, words) -> float:
    return round(100 * errors / words, 3) if words else float("nan")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--probes-only", action="store_true")
    parser.add_argument("--limit", type=int, default=0, help="recordings per data set (a test)")
    parser.add_argument("--workers", type=int, default=12)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "parts").mkdir(exist_ok=True)
    write_probes()
    if args.probes_only:
        return 0

    import lineup

    jobs = []
    for c in CORPORA:
        js = lineup.recordings(c)
        jobs += js[:args.limit] if args.limit else js
    jobs.sort(key=lambda j: -Path(j["audio"]).stat().st_size if Path(j["audio"]).exists() else 0)
    wer, forms, hidden, charged, pairs, disagree, cands = [], Counter(), Counter(), Counter(), Counter(), Counter(), []
    with ProcessPoolExecutor(args.workers) as pool:
        for n, r in enumerate(pool.map(one, jobs, chunksize=1), 1):
            wer += r["wer"]
            for total, part in ((forms, "forms"), (hidden, "hidden"), (charged, "charged"),
                                (pairs, "pairs"), (disagree, "disagree")):
                total.update(r[part])
            cands += r["cands"]
            if n % 50 == 0 or n == len(jobs):
                print(f"[{n}/{len(jobs)}]", flush=True)
    suffix = "-test" if args.limit else ""

    # ---- error rates by rule -----------------------------------------------------------
    per = pd.DataFrame(wer)
    per.to_csv(OUT / f"D-wer-per-recording{suffix}.csv", index=False, encoding="utf-8")
    rules = {"benchmark": "Benchmark rule (OpenAI's normalizer, then the project's rules)",
             "openai": "OpenAI's normalizer alone, whole text (as leaderboards)",
             "ncra": "NCRA rule (court reporters' grading guide, words only)",
             "no_contractions": "Benchmark rule, contractions not expanded",
             "fillers_kept": "Benchmark rule, fillers kept",
             "no_hm": "Benchmark rule, \"hm\" rule off"}
    rows = []
    for (corpus, engine), d in per.groupby(["corpus", "engine"], sort=False):
        for rule, label in rules.items():
            e, w = d[f"{rule}_errors"], d[f"{rule}_words"]
            rows.append({"corpus": corpus, "engine": engine, "rule": rule, "rule_label": label,
                         "recordings": len(d), "reference_words": int(w.sum()), "errors": int(e.sum()),
                         "wer_pooled": pct(e.sum(), w.sum()),
                         "wer_mean_of_recordings": round(float((100 * e / w).mean()), 3)})
    by = pd.DataFrame(rows)
    by["rank_in_data_set"] = by.groupby(["corpus", "rule"]).wer_pooled.rank(method="min").astype(int)
    main_rules = by[by.rule.isin(["benchmark", "openai", "ncra"])]
    main_rules.to_csv(OUT / f"D-wer-by-rule{suffix}.csv", index=False, encoding="utf-8")
    bench = by[by.rule == "benchmark"].set_index(["corpus", "engine"]).wer_pooled
    sw = by[by.rule.isin(["benchmark", "no_contractions", "fillers_kept", "no_hm"])].copy()
    sw["points_against_benchmark"] = [round(r.wer_pooled - bench[(r.corpus, r.engine)], 3) for r in sw.itertuples()]
    sw.to_csv(OUT / f"C-wer-switches{suffix}.csv", index=False, encoding="utf-8")
    words = by[by.rule == "benchmark"].set_index(["corpus", "engine"]).reference_words

    # A check against the published scores.
    published = pd.read_csv(CAPSTONE / "findings" / "recordings.csv", dtype={"recording": str})
    published["errors"] = published.substituted + published.dropped + published.added
    m = per.merge(published[["corpus", "recording", "engine", "errors", "reference_words"]],
                  on=["corpus", "recording", "engine"], how="left")
    off = m[(m.errors != m.benchmark_errors) | (m.reference_words != m.benchmark_words)]
    print(f"benchmark scores against findings/recordings.csv: {len(m) - len(off)} of {len(m)} identical")
    if len(off):
        print(off[["corpus", "recording", "engine", "errors", "benchmark_errors"]].head(10).to_string())
    lost = per[["ncra_ref_lost_whole", "ncra_hyp_lost_whole"]].abs().max(axis=1)
    print(f"NCRA whole-text reading against 200 words at a time: largest gap {int(lost.max())} tokens; "
          f"{int((lost > 50).sum())} recordings over 50")

    # ---- the rule tables ---------------------------------------------------------------
    def table(which: str, does: dict[str, str]) -> pd.DataFrame:
        labels = sorted({k[3] for k in forms if k[2] == which} | {k[3] for k in hidden if k[2] == which}
                        | {k[3] for k in charged if k[2] == which})
        rows = []
        for corpus in CORPORA:
            for engine in ENGINES:
                if (corpus, engine) not in words:
                    continue
                n = int(words[(corpus, engine)])
                for label in labels:
                    k = (corpus, engine, which, label)
                    g = lambda col: charged.get(k + (col,), 0)   # noqa: E731
                    row = {"corpus": corpus, "engine": engine, "rule": label, "what_the_rule_does": does.get(label, ""),
                           "written_in_reference": forms.get(k + ("ref",), 0),
                           "written_by_engine": forms.get(k + ("hyp",), 0),
                           "hidden_scored_same_written_differently": hidden.get(k, 0),
                           "charged_stretches": g("stretches"), "charged_errors": g("errors"),
                           "created_errors_written_the_same": g("errors_written_the_same"),
                           "charged_errors_same_under_openai_whole_text": g("errors_same_under_openai_whole"),
                           "charged_errors_same_under_ncra": g("errors_same_under_ncra")}
                    if which == "contraction":
                        row["extra_errors_one_word_swap"] = g("extra_errors_one_word_swap")
                        row["errors_made_by_plural_rule"] = g("errors_made_by_plural_rule")
                    row["reference_words"] = n
                    row["hidden_as_points_of_wer"] = pct(row["hidden_scored_same_written_differently"], n)
                    row["charged_as_points_of_wer"] = pct(row["charged_errors"], n)
                    row["upper_bound_points_of_wer"] = pct(
                        row["hidden_scored_same_written_differently"] + row["charged_errors"], n)
                    rows.append(row)
        return pd.DataFrame(rows)

    table("contraction", RULE_DOES).to_csv(OUT / f"C-contractions{suffix}.csv", index=False, encoding="utf-8")
    table("other", {}).to_csv(OUT / f"C-other-rules{suffix}.csv", index=False, encoding="utf-8")

    rows = [{"corpus": k[0], "engine": k[1], "word": k[3], "side": "reference" if k[4] == "ref" else "engine", "times": v}
            for k, v in forms.items() if k[2] == "word"]
    wf = pd.DataFrame(rows).pivot_table(index=["corpus", "word"], columns=["side", "engine"], values="times",
                                        aggfunc="sum", fill_value=0)
    wf.columns = [f"{a}_{b}" if a == "engine" else f"reference_as_scored_for_{b}" for a, b in wf.columns]
    wf = wf.reset_index()
    wf["most"] = wf.drop(columns=["corpus", "word"]).max(axis=1)
    wf[wf.most >= 5].sort_values(["corpus", "most"], ascending=[True, False]).drop(columns="most").to_csv(
        OUT / f"C-word-forms{suffix}.csv", index=False, encoding="utf-8")

    # The commonest written pairs behind each count: the examples.
    top = defaultdict(list)
    for (corpus, which, label, scored, r, h), v in pairs.items():
        top[(which, corpus, label, scored)].append((v, r, h))
    for which, name in (("contraction", "C-contraction-pairs"), ("other", "C-other-pairs")):
        rows = []
        for (w, corpus, label, scored), items in sorted(top.items()):
            if w != which:
                continue
            for v, r, h in sorted(items, reverse=True)[:10]:
                rows.append({"corpus": corpus, "rule": label, "scored": scored, "reference_wrote": r,
                             "engine_wrote": h, "times_all_four_engines": v})
        pd.DataFrame(rows).to_csv(OUT / f"{name}{suffix}.csv", index=False, encoding="utf-8")

    # ---- where the two rules disagree ----------------------------------------------------
    rows = [{"corpus": k[0], "engine": k[1], "which": k[2], "kind": k[3], "errors": v,
             "points_of_wer": pct(v, int(words[(k[0], k[1])]))} for k, v in disagree.items()]
    pd.DataFrame(rows).sort_values(["corpus", "engine", "which", "errors"], ascending=[True, True, True, False]).to_csv(
        OUT / f"D-disagreements{suffix}.csv", index=False, encoding="utf-8")

    # Real pairs for the notebook: a random draw, at most 6 for each data set and direction,
    # no more than two of one kind, short enough to read.
    rng = random.Random(SEED)
    cands.sort(key=lambda c: (c["corpus"], c["recording"], c["engine"], c["reference"]))
    rng.shuffle(cands)
    picked, count, kinds = [], Counter(), Counter()
    for c in cands:
        k = (c["corpus"], c["which"])
        if count[k] >= 6 or kinds[k + (c["kind"],)] >= 2 or len(c["reference"]) > 110 or len(c["engine_wrote"]) > 110:
            continue
        count[k] += 1
        kinds[k + (c["kind"],)] += 1
        picked.append(c)
    pd.DataFrame(picked).sort_values(["corpus", "which", "kind"]).to_csv(
        OUT / f"D-real-pairs{suffix}.csv", index=False, encoding="utf-8")
    print(f"real pairs: {len(picked)} drawn from {len(cands)} candidates (seed {SEED})")
    print(main_rules.pivot_table(index=["corpus", "engine"], columns="rule", values="wer_pooled").to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
