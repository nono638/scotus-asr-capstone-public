"""Deciding what counts as a difference before anything is scored.

This module is where the project's central argument lives, so it is worth being
explicit about it.

Published word error rates - the 2.6% and 5.63% figures you see quoted - are
computed after stripping punctuation, capitalisation and speaker attribution, and
after deleting filler words and expanding contractions. A verbatim legal record is
*defined* by those things. So a single number cannot answer the question; you have
to score the same pair of texts more than once and report the difference.

Three ways of comparing, each isolating something different:

`standard`
    The normalizer from the Whisper paper. Lower-cases, removes punctuation,
    deletes fillers such as "uh" and "um", expands contractions, standardises
    numbers. Use this and only this when comparing against published benchmark
    numbers, because it is what those numbers were computed with.

`lowercase_nopunct`
    Lower-cases and drops punctuation, and does nothing else. Fillers stay,
    contractions stay as spoken. The gap between this and `standard` is the cost
    of the Whisper normalizer's *extra* tidying, which is otherwise invisible.

`verbatim`
    Collapses runs of whitespace. Nothing else. Punctuation, capitalisation and
    every "uh" are scored as words in their own right. This is the one that
    reflects what a certified transcript is judged against.

Reporting all three, and treating the distance between them as a finding rather
than an inconvenience, is the point.

`standard_numbers` (added 9 November 2026)
    `standard`, except that a run of number words is normalized as one phrase.
    Words are normalized one at a time (see `normalize_tokens`), and Whisper's
    number rules only work on whole phrases: "six oh two" became "6 0 2" and could
    never match the record's "602", so an engine that writes numbers as spoken
    (Nemotron) was charged for formatting. Normalizing the run whole gives "602",
    as the published leaderboards do, which normalize the whole text at once.
    Every engine gets the same treatment.

    **Since 17 November 2026 `standard` does this too** (Noah: "we should adopt
    numbers how other ASR evaluation happens"). The per-word version charged
    "nineteen thousand" against "19,000" and "twenty oh six" against "2006", which
    no leaderboard does. Figures computed with `standard` before that date read
    numbers one word at a time; `standard_numbers` is now the same rule.

Our one change to `standard` (13 November 2026): every spelling of the closed-mouth
"hm" sound is a filler. Whisper's normalizer drops "hmm", "mm", "mmm" and "mhm" but
keeps "hm" and "hmmm", so an engine that spells the sound "hm" (Nemotron, 18,364 times
on CORAAL, where CORAAL writes "Mm") was charged an inserted word for a spelling. Any
word made only of h's and m's ("hm", "hmmm", "mmmm") is now dropped too. It is a
normalization choice of this project, not in the OpenAI normalizer; figures from
before this date used Whisper's list alone.

**Two passes (21 November 2026).** With `harmonise=True`, which every figure the site
and paper quote uses, the comparison is OpenAI's normalizer (above) followed by Noah's
common-sense rules in `harmonise.py`: citations ("375(a)" = "375 A" = "375 subsection
A"), case names ("v." = "vs." = "versus"), numbers glued or split ("170.70" = "170 70"),
hyphens and spacing ("red-nosed" = "red nosed"), possessives, initialisms and the
alternates list. `harmonise.py`'s introduction lists them and says why each runs where
it does. `harmonise=False` gives OpenAI's normalizer alone, as published leaderboards
compute it.

A court-reporting rule, built from the NCRA's grading guide, is in `ncra.py`
(10 November 2026). It is not in `NORMALIZERS` yet: adding it would add a score to
every rescored run.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Callable

#: Everything that is not a letter, a digit, an apostrophe or whitespace.
_PUNCTUATION = re.compile(r"[^\w\s']", flags=re.UNICODE)

#: The "hm" sound in any spelling: h's then m's ("hm", "hmmm"), or two or more m's
#: ("mm", "mmmm"), or "mhm". One "m" alone is left: it can be a letter.
_HM = re.compile(r"^(?:h+m+|m{2,}|m+h+m+)$")

#: Cached because building Whisper's normalizer loads a spelling table.
_whisper_normalizer: Callable[[str], str] | None = None


def _standard(text: str) -> str:
    """Apply the normalizer from the Whisper paper.

    Imported and built lazily: it loads a spelling-mapping file, and the verbatim
    comparison must not pay that cost.
    """
    global _whisper_normalizer
    if _whisper_normalizer is None:
        from whisper_normalizer.english import EnglishTextNormalizer

        _whisper_normalizer = EnglishTextNormalizer()
    return " ".join(t for t in _whisper_normalizer(text).split() if not _HM.match(t))


def _lowercase_nopunct(text: str) -> str:
    """Lower-case and remove punctuation, changing nothing else."""
    text = unicodedata.normalize("NFKC", text).lower()
    text = _PUNCTUATION.sub(" ", text)
    return " ".join(text.split())


def _verbatim(text: str) -> str:
    """Collapse whitespace and leave everything else exactly as it is."""
    return " ".join(unicodedata.normalize("NFKC", text).split())


#: The comparisons to run, by name. Scoring walks this, so adding a fourth way of
#: comparing means adding one entry here (and, if it groups words, in
#: WHOLE_NUMBER_PHRASES) and nothing else.
NORMALIZERS: dict[str, Callable[[str], str]] = {
    "standard": _standard,
    "lowercase_nopunct": _lowercase_nopunct,
    "verbatim": _verbatim,
    "standard_numbers": _standard,
}

#: The comparisons that normalize a run of number words as one phrase. `standard`
#: joined on 17 November 2026: the leaderboards normalize whole texts, so their
#: number rules see whole phrases, and so does ours now. `standard_numbers` is kept
#: as a name (the same rule) so older scripts and saved scores still read.
WHOLE_NUMBER_PHRASES = {"standard", "standard_numbers"}

#: The comparisons kept exactly as the leaderboards compute them: no harmonise fixes.
BENCHMARK_RULES = {"standard", "standard_numbers"}

_NUMBER_WORDS = set(
    "zero oh one two three four five six seven eight nine ten eleven twelve thirteen "
    "fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty "
    "sixty seventy eighty ninety hundred thousand million billion trillion "
    "first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth "
    "thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth "
    "twentieth thirtieth fortieth fiftieth sixtieth seventieth eightieth ninetieth "
    "hundredth thousandth millionth billionth "
    "tens twenties thirties forties fifties sixties seventies eighties nineties "
    "hundreds thousands millions billions".split()
)
#: Allowed inside a run, between number words: "six hundred and two", "one point
#: five", "four and a half".
_JOINING_WORDS = {"and", "point", "a", "half", "quarter", "quarters"}
#: Allowed at the end of a run: "sixteen percent", "two dollars", "five cents".
_UNIT_WORDS = {"percent", "dollar", "dollars", "cent", "cents", "pound", "pounds",
               "euro", "euros"}
_BARE = re.compile(r"[^\w%$€£]+", flags=re.UNICODE)
#: A word ending like this ends a sentence or clause, so a run stops after it.
_CLAUSE_END = re.compile(r"[.?!;:,]$")


def _number_kind(word: str) -> str:
    """'number', 'join', 'unit' or '' for one word as written."""
    bare = _BARE.sub("", word.lower())
    if any(ch.isdigit() for ch in bare):
        return "number"
    if bare in _NUMBER_WORDS:
        return "number"
    if bare in _JOINING_WORDS:
        return "join"
    if bare in _UNIT_WORDS or bare in {"%", "$"}:
        return "unit"
    return ""


def number_phrases(words: list[str]) -> list[tuple[int, int]]:
    """The (start, end) spans of `words` that hold a number phrase.

    A phrase is number words, with joining words only between them and a unit word
    only at its end, and it stops after a word that ends a clause. It needs two
    number words, or one and a unit ("sixteen percent"): a single number word is
    left alone, since normalizing it whole is the same as normalizing it alone.
    """
    spans: list[tuple[int, int]] = []
    i = 0
    while i < len(words):
        if _number_kind(words[i]) != "number":
            i += 1
            continue
        start, end, last_number, numbers, unit = i, i + 1, i + 1, 1, False
        j = i
        while not _CLAUSE_END.search(words[j]) and j + 1 < len(words):
            kind = _number_kind(words[j + 1])
            if kind == "number":
                numbers += 1
                last_number = j + 2
            elif kind == "unit":
                last_number, unit = j + 2, True
                break
            elif kind != "join":
                break
            j += 1
        end = max(last_number, end)
        if numbers >= 2 or unit:
            spans.append((start, end))
        i = end
    return spans


@dataclass(frozen=True)
class TokenizedText:
    """Normalized tokens, and where each came from.

    Normalizing can change how many words there are - "I'd" becomes "I would",
    and "(Laughter.)" disappears altogether. So a token's position is not its
    original word's position, and anything that wants to map a scoring result
    back to a timestamp needs the link between them.

    That link is what turns "forty words are missing" into "forty seconds are
    missing starting at 1:12:30", which is the number a court reporter cares
    about.

    Attributes:
        tokens: The tokens actually compared.
        source_index: For each token, which original word it came from. Several
            tokens can share one source word.
    """

    tokens: list[str]
    source_index: list[int]

    def __len__(self) -> int:
        return len(self.tokens)

    @property
    def text(self) -> str:
        """The tokens joined back into a string."""
        return " ".join(self.tokens)


def normalize_tokens(
    words: list[str], normalizer: str = "standard", harmonise: bool = False
) -> TokenizedText:
    """Normalize a list of words, keeping track of where each token came from.

    Each word is normalized on its own rather than the whole text at once. That
    is slightly slower, and it is what makes the mapping back to timestamps
    possible: normalizing everything in one go would lose which token came from
    which word.

    Args:
        words: The words, as spoken or as transcribed.
        normalizer: Which comparison to use. See this module's introduction.
        harmonise: Apply the fixes in `harmonise` first, so that differences
            nobody could hear - "3553(e)" against "3553E", "Vogt's" against
            "votes" - are not counted. Off by default, so the original figures
            can still be reproduced exactly.

    Returns:
        The tokens and their source word positions. A word that normalizes away
        to nothing - a stage direction, a filler under `standard` - contributes
        no tokens, which is correct: it is not being compared.

    Raises:
        KeyError: If the normalizer name is not one of `NORMALIZERS`.
    """
    try:
        transform = NORMALIZERS[normalizer]
    except KeyError:
        raise KeyError(
            f"No normalizer called {normalizer!r}. "
            f"Available: {', '.join(sorted(NORMALIZERS))}."
        ) from None

    tokens: list[str] = []
    source_index: list[int] = []

    if harmonise:
        from .harmonise import fix_words, fix_words_verbatim

        fixed = fix_words_verbatim(words) if normalizer == "verbatim" else fix_words(words)
    else:
        fixed = [[word] for word in words]

    # One entry per piece, with the original word it came from.
    flat = [(position, piece) for position, pieces in enumerate(fixed) for piece in pieces]
    # Runs of number words are normalized as one phrase; every token from a run
    # points at the run's first word.
    groups: list[tuple[int, str]] = []
    i = 0
    spans = number_phrases([p for _, p in flat]) if normalizer in WHOLE_NUMBER_PHRASES else []
    for start, end in spans:
        groups.extend(flat[i:start])
        groups.append((flat[start][0], " ".join(p for _, p in flat[start:end])))
        i = end
    groups.extend(flat[i:])

    for position, piece in groups:
        for token in transform(piece).split():
            tokens.append(token)
            source_index.append(position)

    return TokenizedText(tokens=tokens, source_index=source_index)
