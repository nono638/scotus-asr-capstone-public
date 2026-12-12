"""A normalizer built from the NCRA's grading rules for court reporters' skills tests.

Source: NCRA, "What is an Error? Grading Guidelines for the RSR, RPR and RMR Skills
Tests", last updated March 2026 (literature/pdfs/ncra-2026-what-is-an-error-rpr.pdf).
Rule numbers below (rule 9, note H) are that guide's.

Whisper's normalizer (the `standard` rule in `normalize.py`) decides what counts as a
difference the way speech-recognition benchmarks do. This one decides it the way an
NCRA grader does. The two disagree in ways that matter for this project.

Kept, because the guide counts them as errors:
- a contraction against two words, "don't" / "do not" (rule 9). Whisper expands them.
- a compound word against two words or a hyphen, "dropout" / "drop out" (rule 15).
  Whisper turns hyphens into spaces.
- an acronym against its expansion, "CIA" / "Central Intelligence Agency" (rule 14).
- "Mrs." against "Ms." (note H), and a missing dollar sign (rule 11).
- Q and A markers at the start of a line (rule 10).
- the yes and no sounds: "uh-huh" and "mm-hmm" (yes), "huh-uh" and "uh-uh" (no).
  The guide's tests are dictated, so it never mentions them, but a court record
  treats them as answers. Whisper turns "uh-huh" and "huh-uh" both into "huh", and
  deletes "uh-uh" and "mm-hmm" outright.

Removed, because the guide says they are not errors:
- numbers in words against digits: "May one, nineteen fifty one" = "May 1, 1951"
  (rule 11), "four and a half" = "4 1/2", "five foot six" = "5' 6" (rule 12).
- times: "one o'clock" = "1:00" = "1 o'clock" = "1" (rule 16).
- ranges: "one through ten" = "1-10" (rule 12).
- ordinal against cardinal in a date: "May 1st" = "May 1" (note C).
- "Ms." against "Miss" (note H).
- optional capitals (note B) and misplaced commas (note A).

Left alone, because the guide asks for a judgment a normalizer cannot make:
- capitals "clearly needed" (rule 13). Case is folded instead, except in acronyms.
- commas "required by the rules of punctuation" (rule 7). See `punctuation`.
- names that sound alike (note D).
- inconsistent number style: "one through 10" is an error under rule 12, but it
  normalizes the same as "1-10" here.
- transposed words count once each (rule 4); a word alignment counts them twice.

My own choices, not the guide's. Each is named so it can be argued with:
- hesitations ("uh", "um", "er", "hmm", "mm") are dropped, as court transcripts and
  Whisper both do. `fillers="keep"` keeps them.
- British spellings become American, using Whisper's spelling table. The tests follow
  Merriam-Webster, so a grader would mark "colour" misspelled; but it is a regional
  spelling, not a hearing error. `american=False` turns this off.
- "Mr." = "mister", "Dr." = "doctor", "v." = "vs." = "versus", "OK" = "okay".
- speaker labels ("JUSTICE THOMAS:") and anything in brackets ("(Laughter.)",
  "[inaudible]") are dropped, in the spirit of note F.
- numbers read out as digits become one number: "six oh two" = "602", and a time
  read out loud matches the written one: "ten thirty" and "10:30" both become "1030".
  The output is for comparing, not for reading.

Use it from Python:

    >>> ncra_normalize("Uh-huh. May one, nineteen fifty one.")
    'uh-huh may 1 1951'

or from the command line:

    python -m scotus_asr.scoring.ncra "text"
    python -m scotus_asr.scoring.ncra --compare "Huh-uh." "Uh-huh."

It needs nothing outside the standard library. If `whisper_normalizer` is installed
it borrows its British-to-American spelling table; without it, spellings are left alone.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
import unicodedata
from decimal import Decimal

# --- word lists -------------------------------------------------------------------

_DIGITS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine".split())}
_TEENS = {w: i + 10 for i, w in enumerate(
    "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
_TENS = {w: (i + 2) * 10 for i, w in enumerate(
    "twenty thirty forty fifty sixty seventy eighty ninety".split())}
_SCALES = {"thousand": 10**3, "million": 10**6, "billion": 10**9, "trillion": 10**12}
_ORDINALS = {
    "first": ("unit", 1), "second": ("unit", 2), "third": ("unit", 3), "fourth": ("unit", 4),
    "fifth": ("unit", 5), "sixth": ("unit", 6), "seventh": ("unit", 7), "eighth": ("unit", 8),
    "ninth": ("unit", 9), "tenth": ("teen", 10), "eleventh": ("teen", 11),
    "twelfth": ("teen", 12), "thirteenth": ("teen", 13), "fourteenth": ("teen", 14),
    "fifteenth": ("teen", 15), "sixteenth": ("teen", 16), "seventeenth": ("teen", 17),
    "eighteenth": ("teen", 18), "nineteenth": ("teen", 19), "twentieth": ("tens", 20),
    "thirtieth": ("tens", 30), "fortieth": ("tens", 40), "fiftieth": ("tens", 50),
    "sixtieth": ("tens", 60), "seventieth": ("tens", 70), "eightieth": ("tens", 80),
    "ninetieth": ("tens", 90), "hundredth": ("hundred", 100),
    "thousandth": ("scale", 10**3), "millionth": ("scale", 10**6),
}
_NUMBER_WORDS = set(_DIGITS) | set(_TEENS) | set(_TENS) | set(_SCALES) | set(_ORDINALS) | {"hundred"}
#: Words that can be one digit of a number read out digit by digit ("six oh two").
_DIGIT_READ = {**_DIGITS, "oh": 0}

_MONTHS = set("january february march april may june july august september october "
              "november december jan feb mar apr jun jul aug sep sept oct nov dec".split())

#: Hesitations, dropped unless fillers="keep".
_FILLERS = {"uh", "uhh", "uhhh", "um", "umm", "uhm", "er", "erm", "hmm", "hm", "hmmm", "mm", "mmm"}

#: The yes and no sounds, by spelling. Each family becomes one spelling.
_YES_NO = [
    (re.compile(r"^(?:uh|unh|un)-?(?:huh|hum|hm+)$"), "uh-huh", "yes"),
    (re.compile(r"^(?:m+|um|hm+)-?h+m+$"), "mm-hmm", "yes"),
    (re.compile(r"^(?:huh|hunh)-?(?:uh|unh)$"), "huh-uh", "no"),
    (re.compile(r"^(?:uh|unh|uhn)-(?:uh|unh|uhn)$"), "uh-uh", "no"),
    (re.compile(r"^nuh-?(?:uh|unh)$"), "nuh-uh", "no"),
    (re.compile(r"^(?:m+|hm+)-m+$"), "mm-mm", "no"),
]
#: The same sounds written as two words.
_YES_NO_PAIRS = {("uh", "huh"): "uh-huh", ("huh", "uh"): "huh-uh",
                 ("mm", "hmm"): "mm-hmm", ("mm", "hm"): "mm-hmm", ("m", "hm"): "mm-hmm"}

_WORD_SWAPS = {"ok": "okay", "OK": "okay", "versus": "v", "vs": "v", "missus": "mrs"}
_SENTENCE_MARKS = {".", "?"}
_CLAUSE_MARKS = {",", ";", ":"}

_Q_MARK, _A_MARK = "QQMARKQQ", "AAMARKAA"

# --- text-level rewrites, before splitting into tokens ------------------------------

#: "3553(e)", "1252(b)(9)": a subsection stuck to its section joins it ("3553e").
_SUBSECTION = re.compile(r"(?<=\w)\(([A-Za-z0-9]{1,4})\)")
_BRACKETED = re.compile(r"\[[^\]]*\]|\([^)]*\)|<[^>]*>|\{[^}]*\}")
_QA_MARKER = re.compile(r"(?m)^[ \t]*([QA])[.:][ \t]+")
_SPEAKER_LABEL = re.compile(r"(?m)^[ \t]*[A-Z][A-Z0-9.'\- ]*[A-Z.]:")
_TITLES = [
    (re.compile(r"\b(?:Mrs|MRS|mrs)\b\.?"), "mrs"),
    (re.compile(r"\b(?:Mr|MR|mr)\b\.?"), "mister"),
    (re.compile(r"\b(?:Ms|ms)\b\.?|\b(?:Miss|miss|MISS)\b"), "ms"),
    (re.compile(r"\b(?:Dr|DR|dr)\b\."), "doctor"),
    (re.compile(r"\b(?:vs?|Vs?)\.(?=\s)"), "v"),
]
_DOTTED_ACRONYM = re.compile(r"\b((?:[A-Za-z]\.){2,})(?!\w)")
_THOUSANDS = re.compile(r"(?<=\d),(?=\d{3}(?!\d))")
_WHOLE_DOLLARS = re.compile(r"(\$\d+)\.00\b")
_ON_THE_HOUR = re.compile(r"\b(\d{1,2}):00\b")
_CLOCK = re.compile(r"\b(\d{1,2}):(\d{2})\b")
#: A range is small numbers or years: "1-10", "1990-1995". Other hyphenated numbers
#: are one number: docket "11-681" = "11681", phone "555-1212" = "5551212".
_RANGE = re.compile(r"\b(\d{1,2}|\d{4})\s*[-–]\s*(\d{1,2}|\d{4})\b(?!-)")
_HYPHENATED_NUMBER = re.compile(r"\b(\d+)-(?=\d)")
_FEET_INCHES = re.compile(r"(\d)\s*['′]\s*(\d+)\s*[\"″]")
_FEET = re.compile(r"(\d)\s*['′]\s*(?=\d)")
_PERCENT = re.compile(r"(\d)\s*%")
_PER_CENT = re.compile(r"\bper cent\b", re.IGNORECASE)

_TOKEN = re.compile(r"""
    \$?\d+(?:[./]\d+)*%?[^\W_]*                # 143, $143.60, 1/2, 2.5%, 1st, 1950s, 3553e
  | [^\W\d_]+(?:['\-][^\W\d_]+)*               # words, with inner apostrophes and hyphens
  | \.\.\.|[.?!,;:]                            # punctuation, kept as tokens for now
""", re.VERBOSE)
_PLAIN_NUMBER = re.compile(r"^\$?\d+(?:\.\d+)?$")
_DIGIT_ORDINAL = re.compile(r"^(\d+)(?:st|nd|rd|th)$")

_spelling: dict[str, str] | None = None


def _american(word: str) -> str:
    """The American spelling of `word`, from Whisper's table if it is installed."""
    global _spelling
    if _spelling is None:
        try:
            from whisper_normalizer.english import EnglishSpellingNormalizer

            _spelling = EnglishSpellingNormalizer().mapping
        except ImportError:
            _spelling = {}
    return _spelling.get(word, word)


def _tidy_text(text: str) -> str:
    """Rewrites on the raw text: quotes, brackets, labels, titles, digit forms."""
    text = unicodedata.normalize("NFKC", text)
    text = (text.replace("‘", "'").replace("’", "'").replace("“", '"')
            .replace("”", '"').replace("⁄", "/"))
    text = re.sub(r"\s*[—―]\s*|\s+--+\s*|--+", " -- ", text)
    if not re.search(r"[a-z]", text):  # an all-capitals text: nothing in it is an acronym
        text = text.lower()
    while _SUBSECTION.search(text):
        text = _SUBSECTION.sub(r"\1", text)
    text = _BRACKETED.sub(" ", text)
    text = _QA_MARKER.sub(lambda m: f" {_Q_MARK if m.group(1) == 'Q' else _A_MARK} ", text)
    text = _SPEAKER_LABEL.sub(" ", text)
    for pattern, replacement in _TITLES:
        text = pattern.sub(replacement, text)
    text = _DOTTED_ACRONYM.sub(lambda m: m.group(1).replace(".", "").upper(), text)
    text = _THOUSANDS.sub("", text)
    text = _WHOLE_DOLLARS.sub(r"\1", text)
    text = _ON_THE_HOUR.sub(r"\1", text)
    text = _CLOCK.sub(r"\1\2", text)
    text = _RANGE.sub(lambda m: f"{m.group(1)} through {m.group(2)}"
                      if len(m.group(1)) == len(m.group(2)) or len(m.group(2)) <= 2 else m.group(0), text)
    text = _HYPHENATED_NUMBER.sub(r"\1", text)
    text = _FEET_INCHES.sub(r"\1 foot \2 inch ", text)  # 5' 6" (rule 12: one error)
    text = _FEET.sub(r"\1 foot ", text)                  # 5' 6 = 5 foot 6
    text = _PERCENT.sub(r"\1%", text)
    text = _PER_CENT.sub("percent", text)
    return text


def _tokens(text: str) -> list[str]:
    """Split into words, numbers and punctuation; fold case except in acronyms."""
    out = []
    for tok in _TOKEN.findall(text):
        if tok[0].isalpha():
            letters = tok.replace("'", "").replace("-", "")
            acronym = len(letters) >= 2 and tok.rstrip("s").replace("'", "").isupper()
            if not acronym:
                tok = tok.lower()
            # Split hyphenated number words: "twenty-two", "twenty-first".
            parts = tok.split("-")
            if len(parts) > 1 and all(p in _NUMBER_WORDS for p in parts):
                out.extend(parts)
                continue
        elif tok[0] in "$0123456789":
            tok = tok.lower()
        out.append(tok)
    return out


# --- numbers --------------------------------------------------------------------------

def _kind(word: str) -> tuple[str, int, bool] | None:
    """('unit'|'teen'|'tens'|'hundred'|'scale', value, is_ordinal) for a number word."""
    if word in _DIGITS and word != "zero":
        return "unit", _DIGITS[word], False
    if word in _TEENS:
        return "teen", _TEENS[word], False
    if word in _TENS:
        return "tens", _TENS[word], False
    if word == "hundred":
        return "hundred", 100, False
    if word in _SCALES:
        return "scale", _SCALES[word], False
    if word in _ORDINALS:
        kind, value = _ORDINALS[word]
        return kind, value, True
    return None


def _cardinal(tokens: list[str], i: int) -> tuple[int, int, bool] | None:
    """Read one cardinal number starting at `i`: (value, end, is_ordinal)."""
    total, current, last, j, ordinal = 0, 0, None, i, False
    if tokens[i] == "a" and i + 1 < len(tokens) and tokens[i + 1] in {"hundred", *_SCALES}:
        current, last, j = 1, "unit", i + 1
    while j < len(tokens):
        word = tokens[j]
        if (word == "and" and last in ("hundred", "scale") and j + 1 < len(tokens)
                and _kind(tokens[j + 1]) and _kind(tokens[j + 1])[0] in ("unit", "teen", "tens")):
            j += 1
            continue
        k = _kind(word)
        if k is None:
            break
        kind, value, is_ord = k
        if kind == "unit" and (last in (None, "hundred", "scale") or (last == "tens" and current % 10 == 0)):
            current += value
        elif kind in ("teen", "tens") and last in (None, "hundred", "scale"):
            current += value
        elif kind == "hundred" and last in ("unit", "teen", "tens", None) and current < 100:
            current = (current or 1) * 100
        elif kind == "scale" and last is not None and (current or total):
            total += (current or 1) * value
            current = 0
        else:
            break
        last, j = kind, j + 1
        if is_ord:
            ordinal = True
            break
    if j == i:
        return None
    return total + current, j, ordinal


def _pair(tokens: list[str], i: int) -> tuple[str, int] | None:
    """A number read in two halves: "nineteen fifty one", "ten thirty", "six oh two"."""
    if i + 1 >= len(tokens):
        return None
    first = tokens[i]
    if not ((first in _DIGITS and first != "zero") or first in _TEENS or first == "twenty"):
        return None
    head = _DIGITS.get(first) or _TEENS.get(first) or _TENS.get(first)
    second, nxt = None, tokens[i + 1]
    if nxt in ("oh", "zero") and i + 2 < len(tokens) and tokens[i + 2] in _DIGITS and tokens[i + 2] != "zero":
        second, end = _DIGITS[tokens[i + 2]], i + 3
    elif nxt in _TEENS:
        second, end = _TEENS[nxt], i + 2
    elif nxt in _TENS:
        second, end = _TENS[nxt], i + 2
        if end < len(tokens) and tokens[end] in _DIGITS and tokens[end] != "zero":
            second, end = second + _DIGITS[tokens[end]], end + 1
    if second is None:
        return None
    return f"{head}{second:02d}", end


def _ordinal_suffix(n: int) -> str:
    if 10 <= n % 100 <= 13:
        return "th"
    return {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")


def _number_text(value: Decimal) -> str:
    """Digits for `value`: whole numbers without a decimal point, others as written
    ("143.60" keeps its cents)."""
    if value == value.to_integral_value():
        return str(int(value))
    return str(value)


def _after_number(tokens: list[str], e: int, value: Decimal) -> tuple[list[str], int]:
    """Words that belong with a number just read: decimals, scales, units, halves, times."""
    # "two point five"
    if e + 1 < len(tokens) and tokens[e] == "point" and tokens[e + 1] in _DIGIT_READ:
        digits = ""
        e += 1
        while e < len(tokens) and tokens[e] in _DIGIT_READ:
            digits += str(_DIGIT_READ[tokens[e]])
            e += 1
        value = Decimal(f"{int(value)}.{digits}")
    # "1.5 million", "one point five million"
    if e < len(tokens) and tokens[e] in _SCALES:
        value *= _SCALES[tokens[e]]
        e += 1
    text = _number_text(value)
    extra: list[str] = []
    if tokens[e:e + 3] == ["and", "a", "half"]:
        extra, e = ["1/2"], e + 3
    if e < len(tokens) and tokens[e] in ("percent", "%"):
        text, e = text + "%", e + 1
    elif e < len(tokens) and tokens[e] in ("dollars", "dollar"):
        text, e = "$" + text, e + 1
        # "... dollars, and sixty cents"
        k = e
        while k < len(tokens) and tokens[k] in (",", "and"):
            k += 1
        cents = _cardinal(tokens, k) if k < len(tokens) else None
        if cents and not cents[2] and cents[1] < len(tokens) and tokens[cents[1]] in ("cents", "cent") and "." not in text:
            text, e = f"{text}.{cents[0]:02d}", cents[1] + 1
    elif e < len(tokens) and tokens[e] == "o'clock":
        e += 1
    if e < len(tokens) and tokens[e].lower() in ("am", "pm"):
        extra, e = extra + [tokens[e].upper()], e + 1
    return [text, *extra], e


def _convert_numbers(tokens: list[str]) -> list[str]:
    """Turn number words into digits, and put digit forms into one canonical shape."""
    out: list[str] = []
    i, n = 0, len(tokens)
    while i < n:
        t = tokens[i]
        nxt = tokens[i + 1] if i + 1 < n else ""
        if t in ("a", "one") and nxt == "half":
            out.append("1/2")
            i += 2
            continue
        if t == "zero":
            out.append("0")
            i += 1
            continue
        # Digit by digit, three or more: "five five five one two one two".
        if t in _DIGITS:
            j = i
            while j < n and tokens[j] in _DIGIT_READ:
                j += 1
            if j - i >= 3:
                out.append("".join(str(_DIGIT_READ[w]) for w in tokens[i:j]))
                i = j
                continue
        if _PLAIN_NUMBER.match(t):
            dollar = t.startswith("$")
            words, i = _after_number(tokens, i + 1, Decimal(t.lstrip("$")))
            if dollar and not words[0].startswith("$"):
                words[0] = "$" + words[0]
            out.extend(words)
            continue
        if t not in _NUMBER_WORDS and not (t == "a" and nxt in {"hundred", *_SCALES}):
            out.append(t)
            i += 1
            continue
        # A number read in two halves, unless the next word starts one itself:
        # in "May one, nineteen fifty one" the "one" stands alone.
        pair = _pair(tokens, i)
        if pair and not (t in _DIGITS and _pair(tokens, i + 1)):
            words, i = _after_number(tokens, pair[1], Decimal(pair[0]))
            out.extend(words)
            continue
        read = _cardinal(tokens, i)
        if read is None:
            out.append(t)
            i += 1
            continue
        value, end, ordinal = read
        if ordinal:
            out.append(f"{value}{_ordinal_suffix(value)}")
            i = end
            continue
        words, i = _after_number(tokens, end, Decimal(value))
        out.extend(words)
    # In a date, "May 1st" = "May 1" (note C).
    for k in range(1, len(out)):
        m = _DIGIT_ORDINAL.match(out[k])
        if m and out[k - 1] in _MONTHS:
            out[k] = m.group(1)
    return out


# --- the normalizer -------------------------------------------------------------------

def ncra_tokens(text: str, punctuation: str = "none", fillers: str = "drop",
                yes_no: str = "spelling", american: bool = True) -> list[str]:
    """Normalize `text` by the NCRA's grading rules and return the tokens.

    Args:
        text: Any transcript text: a sentence, a page, or a whole recording.
        punctuation: "none" drops all punctuation. "sentence" keeps full stops and
            question marks (rule 8: a missing question mark is an error). "all" also
            keeps commas, semicolons and colons (rule 7), with the caveat that the
            guide only counts commas the rules of punctuation require, which this
            cannot tell apart from optional ones.
        fillers: "drop" removes hesitations ("uh", "um"); "keep" leaves them in.
        yes_no: "spelling" unifies spellings of each sound ("mhm" = "mm-hmm") but
            keeps different sounds apart. "meaning" makes every yes sound "uh-huh"
            and every no sound "uh-uh".
        american: Use American spellings for British ones.
    """
    if punctuation not in ("none", "sentence", "all"):
        raise ValueError(f"punctuation must be none, sentence or all, not {punctuation!r}")
    tokens = _tokens(_tidy_text(text))

    # The yes and no sounds, before hesitations are dropped.
    joined: list[str] = []
    i = 0
    while i < len(tokens):
        pair = (tokens[i], tokens[i + 1]) if i + 1 < len(tokens) else None
        if pair in _YES_NO_PAIRS:
            joined.append(_YES_NO_PAIRS[pair])
            i += 2
            continue
        word = tokens[i]
        for pattern, spelling, meaning in _YES_NO:
            if pattern.match(word):
                word = spelling if yes_no == "spelling" else ("uh-huh" if meaning == "yes" else "uh-uh")
                break
        joined.append(word)
        i += 1
    tokens = joined

    tokens = _convert_numbers(tokens)

    out: list[str] = []
    for tok in tokens:
        if fillers == "drop" and tok in _FILLERS:
            continue
        tok = _WORD_SWAPS.get(tok, tok)
        if tok == _Q_MARK:
            tok = "Q"
        elif tok == _A_MARK:
            tok = "A"
        elif american and tok.islower():
            tok = _american(tok)
        if tok in ("...", "--"):
            continue
        if tok == "!":
            tok = "."
        if tok in _SENTENCE_MARKS and punctuation == "none":
            continue
        if tok in _CLAUSE_MARKS and punctuation != "all":
            continue
        marks = _SENTENCE_MARKS | _CLAUSE_MARKS
        if tok in marks and (not out or out[-1] in marks):
            continue  # no leading or doubled punctuation
        out.append(tok)
    return out


def ncra_normalize(text: str, **options) -> str:
    """`ncra_tokens`, joined with spaces. Takes the same options."""
    return " ".join(ncra_tokens(text, **options))


# --- command line ---------------------------------------------------------------------

def _main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m scotus_asr.scoring.ncra",
        description="Normalize text by the NCRA's skills-test grading rules.")
    parser.add_argument("text", nargs="*", help="text to normalize (or use --file / stdin)")
    parser.add_argument("--file", help="read the text from this file")
    parser.add_argument("--compare", nargs=2, metavar=("A", "B"),
                        help="normalize two texts and show where they still differ")
    parser.add_argument("--punctuation", choices=["none", "sentence", "all"], default="none")
    parser.add_argument("--fillers", choices=["drop", "keep"], default="drop")
    parser.add_argument("--yes-no", choices=["spelling", "meaning"], default="spelling")
    parser.add_argument("--british", action="store_true", help="keep British spellings")
    args = parser.parse_args(argv)
    options = dict(punctuation=args.punctuation, fillers=args.fillers,
                   yes_no=args.yes_no, american=not args.british)

    if args.compare:
        a, b = (ncra_tokens(t, **options) for t in args.compare)
        print("A:", " ".join(a))
        print("B:", " ".join(b))
        diffs = [op for op in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes()
                 if op[0] != "equal"]
        if not diffs:
            print("No differences the NCRA would count (within what a normalizer can see).")
        for tag, a0, a1, b0, b1 in diffs:
            print(f"  {tag:8} A: {' '.join(a[a0:a1]) or '-':30} B: {' '.join(b[b0:b1]) or '-'}")
        return 0

    if args.file:
        with open(args.file, encoding="utf-8") as f:
            text = f.read()
    elif args.text:
        text = " ".join(args.text)
    else:
        text = sys.stdin.read()
    print(ncra_normalize(text, **options))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
