"""Noah's common-sense rules: the second pass of the comparison, after OpenAI's.

The comparison runs in two passes (laid out this way on 21 Nov 2026; Noah: "1. We do an
OpenAI normalization pass. 2. We do a subsequent Noah's common-sense normalization pass"):

1. **OpenAI's normalizer** (`normalize._standard`, from the Whisper paper, as the
   leaderboards use it): lower case, no punctuation, fillers dropped, contractions
   expanded, numbers as digits, British spellings made American.
2. **Noah's common-sense rules** (this module): differences nobody could hear, or that
   are only how a word was written, are not counted. Two parts, by when they must run:

   - *Before* OpenAI's pass, on each written word (`fix_words`), because OpenAI's
     normalizer would destroy what they need: it deletes anything in parentheses, so
     "375(a)" would lose its "a". Subsection letters kept ("375(a)" = "375A" =
     "375 a"); possessives and plurals merged ("Vogt's" = "votes"); initialisms joined
     ("U.S.C." = "USC"); "versus" = "vs." = "v."; the word "subsection" dropped inside
     a citation; the alternate forms in ALTERNATES ("alright" = "all right").
   - *After* OpenAI's pass, at each spot where the two texts differ (`respace`): two
     stretches with the same letters that differ only in spacing are the same words
     ("red nosed" = "red-nosed" = "rednosed"; "170.70" = "17070" = "170 70"; "3 75" =
     "375") when the spacing is a choice of how to write them, not two different words
     ("are a" is not "area"). `same_spacing` has the test.

Until 21 Nov 2026 the joining was done by `join_compounds`: two neighbouring words were
joined, on both sides, wherever the joined word appeared anywhere in the recording's
texts. That forgave "cash flow" against "cashflow", but also joined "are a" into "area",
"so on" into "soon" and the record's "the Re test" into "there test" (about 7,000 joined
words inside counted errors; `tools/count_joins.py`). `respace` decides at each spot,
and only ever reshapes the engine's side to the record's, so the record's words, and the
word count an error rate divides by, are the same for every engine.

The first of these rules came from reading 157 flagged spots by hand
(`flagged-spots-review.md`, October 2026): about a fifth of them were not differences
at all. The scoring had made them:

- Whisper's normaliser deletes anything in parentheses, so "3553(e)" lost its
  "e" and every model that said it was charged with adding a word.
- It turns every 's into "is", so "Vogt's" became "vogt is" and could never
  match "votes", though the two sound the same.
- Hyphens split a word in two: "e-mails" became "e mails", "emails" stayed one.
- The same thing written two ways - "all right" and "alright", "$10" and
  "10 dollars", "U.S.C." and "usc" - counted as different words.

The fixes come in two strengths, because the rules ask different questions.

`fix_words` (for `standard` and `lowercase_nopunct`)
    These rules ask "are the words the same?" So anything that sounds identical
    is made identical: subsection letters kept, possessives and plurals merged,
    initialisms joined, the alternate forms in ALTERNATES mapped to one form.

`fix_words_verbatim` (for `verbatim`)
    This rule asks "is it the same record?" Style still counts - "Article III"
    against "Article 3", "v." against "versus" - is a real difference in a
    transcript. Only spellings a reporter is allowed to choose between are
    forgiven: a hyphenated, spaced or joined compound, and digits glued or split
    (`respace` runs for it too). Possessives are left alone, because where the
    apostrophe goes is part of a correct record.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

#: Words whose 's is "is", "has" or "us", never a possessive.
CONTRACTED = {
    "it", "that", "there", "here", "what", "who", "he", "she", "where", "how", "when",
    "why", "let", "this", "everyone", "everybody", "nobody", "somebody", "someone",
    "everything", "something", "nothing", "one", "which", "anyone", "anybody",
}

#: Roman numerals as they appear after "Article", "Title" and the like.
ROMAN = {"i": "1", "ii": "2", "iii": "3", "iv": "4", "v": "5", "vi": "6", "vii": "7",
         "viii": "8", "ix": "9", "x": "10", "xi": "11", "xii": "12", "xiii": "13", "xiv": "14"}
ROMAN_AFTER = {"article", "title", "chapter", "part", "patchak"}

#: The same word written different ways. Keys are compared in lower case, with
#: surrounding punctuation stripped. Edit freely: this is a list of judgement
#: calls, and the person making them should be a court reporter.
ALTERNATES = {
    "alright": "all right",
    "ok": "okay",
    "o.k.": "okay",
    "mt.": "mount",
    "mt": "mount",
    "uh-huh": "uhhuh",
    "uh-hum": "uhhuh",
    "mm-hmm": "uhhuh",
    "mm-hm": "uhhuh",
    "mhm": "uhhuh",
    "mm-mm": "mmmm",
    "uh-uh": "uhuh",
    # Whisper's normaliser keeps "etc" and "et cetera" apart, so writing the
    # abbreviation cost two errors (17 Nov 2026, Noah: spelling is not an error
    # anyone wants to see).
    "etc": "et cetera",
    "etcetera": "et cetera",
    # Case names (Noah, 21 Nov 2026: "sometimes it writes the literal word 'versus,'
    # sometimes it has a 'v.', sometimes it has a 'vs.' ... and each of these models is
    # being penalized"). OpenAI's normalizer makes "v." "v" and leaves the others apart.
    "versus": "v",
    "vs": "v",
    # OpenAI's normalizer makes "shan't" "sha not", and "5 o'clock" "50 clock" (21 Nov 2026).
    "shan't": "shall not",
    "shan’t": "shall not",
    "o'clock": "oclock",
    "o’clock": "oclock",
}

#: Said in a citation, and left out of a cleaned record (Noah, 21 Nov 2026: "they might
#: say '375 subsection A' ... The ASR models will transcribe that word 'subsection' or
#: just 'sub' for short and the human will not"). Dropped only between a number and a
#: section label, so "in subsection (a)" keeps its word. Not "clause": in "the Due
#: Process Clause" it is part of a name, and records really do leave it out.
SUBSECTION_WORDS = {"subsection", "sub", "subsec", "subparagraph"}
_CITED = re.compile(r"\d|^\([A-Za-z0-9]{1,4}\)")
_LABEL = re.compile(r"^(?:[a-z]|\d{1,3}|[ivx]{1,4})$", re.IGNORECASE)

#: An apostrophe is not counted as edge punctuation: in "Respondents'" it is
#: part of the possessive, which is handled on its own.
_EDGE_PUNCT = re.compile(r"^([\"(\[]*)(.*?)([\")\].,;:?!]*)$")
_SUBSECTION = re.compile(r"\(([A-Za-z0-9]{1,4})\)")
_INITIALISM = re.compile(r"^(?:[A-Za-z]\.){2,}$")
_DIGIT_LETTER = re.compile(r"(\d)([A-Za-rt-z])$")
_LETTER_DIGIT = re.compile(r"^([A-Za-z])(\d{1,3})$")
_POSSESSIVE = re.compile(r"^(.*?)(['’]s|s['’])$")
_INNER_HYPHEN = re.compile(r"(?<=\w)-(?=\w)")


def _split_edges(word: str) -> tuple[str, str, str]:
    """Leading punctuation, the word itself, trailing punctuation."""
    match = _EDGE_PUNCT.match(word)
    return match.group(1), match.group(2), match.group(3)


#: A piece of a word that the engine's timings split off: ".S." of "U.S.",
#: ",000" of "$5,000", "'Connor" of "O'Connor".
_SPLIT_PIECE = re.compile(r"^[.,'’%]\S*$")


def _glue_pieces(words: list[str]) -> tuple[list[str], list[int]]:
    """Put back together words the timings split at punctuation.

    Returns the glued words and, for each, the position of its first piece.
    """
    glued, first = [], []
    for i, word in enumerate(words):
        word = word.strip()  # some engines keep a leading space: " arm's"
        if glued and _SPLIT_PIECE.match(word) and (any(ch.isalnum() for ch in word) or word == "%"):
            glued[-1] += word
        else:
            glued.append(word)
            first.append(i)
    return glued, first


def fix_words(words: list[str]) -> list[list[str]]:
    """The word-level fixes for the two rules that compare words, not records.

    Returns one list per input word, because a fix can turn one word into two
    ("3553(e)" into "3553 e") and the caller needs to know where each piece came
    from. A word glued onto the one before it gets an empty list.
    """
    glued, first = _glue_pieces(words)
    fixed = _fix_glued(glued)
    out: list[list[str]] = [[] for _ in words]
    for position, pieces in zip(first, fixed):
        out[position] = pieces
    return out


def _fix_glued(words: list[str]) -> list[list[str]]:
    out = []
    for i, word in enumerate(words):
        # Subsection letters first, before the closing parenthesis can be
        # mistaken for punctuation: "3553(e)." -> "3553 e .", "(b)(1)" -> "b 1".
        if _SUBSECTION.search(word):
            pieces = [p for p in _SUBSECTION.sub(r" \1 ", word).split()
                      if any(ch.isalnum() for ch in p)]
            out.append([p for fixed in _fix_glued(pieces) for p in fixed] or [word])
            continue
        lead, core, trail = _split_edges(word)
        low = core.lower()
        previous = _split_edges(words[i - 1])[1].lower().split("-")[-1] if i else ""
        following = _split_edges(words[i + 1])[1].lower() if i + 1 < len(words) else ""

        if (low in SUBSECTION_WORDS and i and _CITED.search(words[i - 1].strip())
                and _LABEL.match(following)):
            out.append([])
            continue

        if low in ALTERNATES:
            core = ALTERNATES[low]
        elif (low + trail[:1]) in ALTERNATES:  # "O.K." keeps its last full stop in trail
            core, trail = ALTERNATES[low + trail[:1]], trail[1:]
        elif low in ROMAN and previous in ROMAN_AFTER:
            core = ROMAN[low]
        elif _INITIALISM.match(core + trail[:1]) and trail[:1] == ".":
            core, trail = (core + ".").replace(".", ""), trail[1:]
        elif _INITIALISM.match(core):
            core = core.replace(".", "")
        elif core.startswith("$") and core[1:].replace(",", "").replace(".", "").isdigit():
            core = core[1:] + (" dollar" if core[1:] == "1" else " dollars")
        elif core.endswith("%") and core[:-1].replace(".", "").isdigit():
            core = core[:-1] + " percent"

        # "3553e" -> "3553 e" and "B9" -> "B 9", so they line up with the
        # official "3553(e)" and "(b)(9)".
        core = _DIGIT_LETTER.sub(r"\1 \2", core)
        core = _LETTER_DIGIT.sub(r"\1 \2", core)

        # Possessives and plurals sound the same: "Vogt's", "Vogts'" and "Vogts".
        possessive = _POSSESSIVE.match(core)
        if possessive and " " not in core:
            base = possessive.group(1)
            if base.lower() in CONTRACTED:
                if following in ("been", "got", "gotten"):
                    core = base + " has"
            else:
                core = base + "s" if not base.lower().endswith("s") else base

        out.append(f"{lead}{core}{trail}".split() or [word])
    return out


def fix_words_verbatim(words: list[str]) -> list[list[str]]:
    """The verbatim fix: only a hyphen inside a word is forgiven."""
    return [[_INNER_HYPHEN.sub("", word)] for word in words]


#: The pairs of words that differ only in spacing and are not counted as an error
#: ("cash flow" = "cashflow"), as against two different words ("are a" / "area"). Built by
#: tools/spacing_pairs.py from the spots in the data (21 Nov 2026): each pair has Claude's
#: suggestion (same, different, or "your call" where open or closed changes the grammar,
#: "every day" / "everyday") and Noah's verdict. Noah's verdict wins; where he has not
#: marked one, the suggestion decides, and "your call" counts as same (Noah, 21 Nov 2026:
#: unmarked rows "follow suggestions"; the grammar pairs "forgiven until marked"). A pair
#: not in the list at all (seen fewer than 3 times) is counted.
PAIRS_FILE = Path(__file__).with_name("spacing-pairs.csv")
_pairs: set[tuple[str, str]] | None = None


def same_pairs() -> set[tuple[str, str]]:
    """The (split, closed) pairs not counted as an error, e.g. ("cash flow", "cashflow")."""
    global _pairs
    if _pairs is None:
        _pairs = set()
        if PAIRS_FILE.exists():
            with PAIRS_FILE.open(encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    verdict = row.get("verdict", "").strip().lower() or row.get("suggested", "").strip().lower()
                    if verdict in ("same", "your call"):
                        _pairs.add((row["split"].strip(), row["closed"].strip()))
    return _pairs


#: A full stop between digits with two or more digits after it is spacing, not a decimal
#: point: "170.70" (page 170, line 70) = "17070" = "170 70"; "8.30" = "830". With one
#: digit after it, it stays: "2.3" and "23" sound different.
_DIGIT_DOT = re.compile(r"(?<=\d)\.(?=\d\d)")


def _bare(token: str) -> str:
    """A token as a spacing match sees it: no inner hyphen, no full stop inside a number,
    and (for the verbatim rule's tokens) no other punctuation and no capitals."""
    token = _DIGIT_DOT.sub("", _INNER_HYPHEN.sub("", token))
    return re.sub(r"[^\w.]", "", token).strip(".").lower()


def _bare_verbatim(token: str) -> str:
    """The same for the verbatim rule, which keeps capitals and punctuation: a stretch
    matches only when spacing, hyphens or a full stop inside a number differ."""
    return _DIGIT_DOT.sub("", _INNER_HYPHEN.sub("", token))


def _written(words: list[str]) -> tuple[list[int], list[bool]]:
    """For each written word: which written word it belongs to (Whisper's timings split
    "red-nosed" into "red" and "-nosed", one written word), and whether it has a hyphen."""
    group, hyphen, n = [], [], -1
    for w in words:
        w = w.strip()
        piece = n >= 0 and len(w) > 1 and w[0] == "-"
        if not piece:
            n += 1
        group.append(n)
        hyphen.append(piece or bool(_INNER_HYPHEN.search(w)))
    return group, hyphen


def _spacing_matches(ref: list[str], hyp: list[str], bare=_bare) -> list[tuple[int, int, int, int]]:
    """Stretches (r0, r1, h0, h1) within one differing spot whose letters are the same."""
    out, i, h_from = [], 0, 0
    while i < len(ref):
        found = None
        for j in range(h_from, len(hyp)):
            i1, j1 = i + 1, j + 1
            a, b = bare(ref[i]), bare(hyp[j])
            while a != b and a and b:
                if b.startswith(a) and i1 < len(ref):
                    a += bare(ref[i1])
                    i1 += 1
                elif a.startswith(b) and j1 < len(hyp):
                    b += bare(hyp[j1])
                    j1 += 1
                else:
                    break
            if a == b and a:
                found = (i, i1, j, j1)
                break
        if found:
            out.append(found)
            i, h_from = found[1], found[3]
        else:
            i += 1
    return out


def same_spacing(ref: list[str], hyp: list[str], ref_written: tuple, hyp_written: tuple) -> str:
    """Why two stretches with the same letters are the same words, or "" if they are not.

    `ref_written` and `hyp_written` are (written-word number, has-a-hyphen) lists, one
    entry per token of the stretch. The same words when:

      number    digits glued or split, or a full stop inside a number: "170.70" =
                "170 70" = "17070" (Noah, 21 Nov 2026: digits "inappropriately glued or
                unglued" should not count)
      hyphen    either side wrote a hyphen there: "red-nosed" = "red nosed" (Noah: "if
                red nosed reindeer and red-nosed reindeer were counted as an error. I
                don't think it should")
      one word  the split side is one written word the normalizer split ("AT&T", read
                as "at t", against "ATT")
      letters   the split side is single letters: "u s c" = "usc"
      listed    the pair is marked "same" in spacing-pairs.csv: "cash flow" = "cashflow"

    Anything else is counted, including the same letters split differently on the two
    sides ("them a" / "the ma"). It is two different words that happen to spell one:
    "are a" against "area", the record's "the Re" against "there" (Noah, 21 Nov 2026,
    on "are a" to "area": "legitimately sounds like bugs").
    """
    if any(ch.isdigit() for ch in "".join(ref + hyp)):
        return "number"
    if any(ref_written[1]) or any(hyp_written[1]):
        return "hyphen"
    if len(ref) == len(hyp):
        return ""  # the same letters split differently ("them a" / "the ma"): different words
    if len(ref) > len(hyp):
        split, closed, groups = ref, hyp, ref_written[0]
    else:
        split, closed, groups = hyp, ref, hyp_written[0]
    if len(set(groups)) == 1:
        return "one word"
    if all(len(_bare(t)) == 1 for t in split):
        return "letters"
    if (" ".join(map(_bare, split)), " ".join(map(_bare, closed))) in same_pairs():
        return "listed"
    return ""


def join_cannot(tokens: list[str], source: list[int]) -> tuple[list[str], list[int]]:
    """"can not" as one word, "cannot", on both sides.

    OpenAI's normalizer expands "can't" to "can not". The old joining glued it back to
    "cannot" wherever "cannot" occurred, so the record's "can't" against an engine's "can"
    was one word changed, "cannot" for "can": the negation errors the site's cards show.
    Without it the "can" matches and the "not" is a word left out on its own, the same one
    error but no longer a clean swap for the searches. "can not" and "cannot" are one word
    written two ways (the pair list agrees), so this needs no list (21 Nov 2026).
    """
    out_t: list[str] = []
    out_s: list[int] = []
    i = 0
    while i < len(tokens):
        if tokens[i] == "can" and i + 1 < len(tokens) and tokens[i + 1] == "not":
            out_t.append("cannot")
            out_s.append(source[i])
            i += 2
            continue
        out_t.append(tokens[i])
        out_s.append(source[i])
        i += 1
    return out_t, out_s


#: A contraction that can stand for either word: "I'd" is "I had" or "I would", "it's" is
#: "it is" or "it has". OpenAI's normalizer picks one: "would" and "is", except before
#: "been", "gone", "done" or "got", which it can only see in a whole sentence, and
#: `normalize_tokens` gives it one word at a time. So "I'd gone" against "I had gone" was
#: charged a word (Noah, 21 Nov 2026, asking whether contractions are "getting converted
#: two times"); "I'd seen" and "it's had" it gets wrong even in a whole sentence.
EITHER = {"'d": {"would", "had"}, "'s": {"is", "has"}}
_CONTRACTED_END = re.compile(r"['’]([ds])$", re.IGNORECASE)


def settle_contractions(reference, hypothesis, chunks, reference_words: list[str],
                        hypothesis_words: list[str]):
    """The engine's tokens, where one side wrote "'d" or "'s" and the other spelled it out
    the other way, given the spelled-out word: the contraction does not say which it is."""
    from .normalize import TokenizedText

    rt, rs = reference.tokens, reference.source_index
    ht, hs = list(hypothesis.tokens), hypothesis.source_index
    for c in chunks:
        if c.type != "substitute":
            continue
        for k in range(min(c.ref_end_idx - c.ref_start_idx, c.hyp_end_idx - c.hyp_start_idx)):
            i, j = c.ref_start_idx + k, c.hyp_start_idx + k
            for ending, words in EITHER.items():
                if {rt[i], ht[j]} == words:
                    written = (reference_words[rs[i]].strip(".,?!;:\"”"),
                               hypothesis_words[hs[j]].strip().strip(".,?!;:\"”"))
                    if any((m := _CONTRACTED_END.search(w)) and "'" + m.group(1).lower() == ending
                           for w in written):
                        ht[j] = rt[i]
    return TokenizedText(tokens=ht, source_index=list(hs))


def respace(reference, hypothesis, chunks, reference_words: list[str],
            hypothesis_words: list[str], verbatim: bool = False, report: list | None = None):
    """The engine's tokens, with each stretch that differs from the record only in
    spacing rewritten in the record's spacing, so it lines up as the same words.

    `chunks` is a first alignment of the two (jiwer's). Only the engine's side changes,
    so the record's tokens are the same for every engine. A rewritten token points at
    the engine's first written word of the stretch. With `report`, every same-letters
    stretch found is appended as (record stretch, engine stretch, why); why is "" when
    the stretch is still counted as an error.
    """
    from .normalize import TokenizedText

    rt, rs = reference.tokens, reference.source_index
    ht, hs = hypothesis.tokens, hypothesis.source_index
    r_group, r_hyphen = _written(reference_words)
    h_group, h_hyphen = _written(hypothesis_words)
    new_t: list[str] = []
    new_s: list[int] = []
    copied = 0
    i = 0
    while i < len(chunks):
        if chunks[i].type == "equal":
            i += 1
            continue
        j = i
        while j < len(chunks) and chunks[j].type != "equal":
            j += 1
        r0, h0 = chunks[i].ref_start_idx, chunks[i].hyp_start_idx
        r1, h1 = chunks[j - 1].ref_end_idx, chunks[j - 1].hyp_end_idx
        for a0, a1, b0, b1 in _spacing_matches(rt[r0:r1], ht[h0:h1], _bare_verbatim if verbatim else _bare):
            a0, a1, b0, b1 = a0 + r0, a1 + r0, b0 + h0, b1 + h0
            why = same_spacing(
                rt[a0:a1], ht[b0:b1],
                ([r_group[rs[k]] for k in range(a0, a1)], [r_hyphen[rs[k]] for k in range(a0, a1)]),
                ([h_group[hs[k]] for k in range(b0, b1)], [h_hyphen[hs[k]] for k in range(b0, b1)]))
            if report is not None:
                report.append((" ".join(rt[a0:a1]), " ".join(ht[b0:b1]), why))
            if why:
                new_t += ht[copied:b0] + rt[a0:a1]
                new_s += hs[copied:b0] + [hs[b0]] * (a1 - a0)
                copied = b1
        i = j
    new_t += ht[copied:]
    new_s += hs[copied:]
    return TokenizedText(tokens=new_t, source_index=new_s)


def _key(token: str) -> str:
    """What two tokens are compared on when deciding to join them (join_compounds)."""
    return _INNER_HYPHEN.sub("", token)


def join_compounds(
    tokens: list[str], source: list[int], vocabulary: set[str]
) -> tuple[list[str], list[int]]:
    """Retired 21 Nov 2026: `respace` replaced it (see the module's introduction). Kept so
    the old joining can still be measured (tools/count_joins.py).

    Merge neighbouring tokens whose joined form is a word in `vocabulary`.

    "e mails" becomes "emails" when "emails" is used anywhere in either text.
    Repeats until nothing changes, so "u s c" can become "usc". The merged
    token keeps the first piece's source position.
    """
    tokens, source = list(tokens), list(source)
    changed = True
    while changed:
        changed = False
        out_t, out_s, i = [], [], 0
        while i < len(tokens):
            if i + 1 < len(tokens):
                joined = tokens[i] + tokens[i + 1]
                # Verbatim tokens carry punctuation: join only when the first
                # piece has none of its own at the end.
                letters = len(tokens[i]) == len(tokens[i + 1]) == 1  # "d c" -> "dc"
                # A repeated word is a stammer, never a compound: "I -- I"
                # must not become "ii" just because "Title II" is in the text.
                repeat = tokens[i] == tokens[i + 1]
                if (joined in vocabulary and (len(joined) >= 4 or letters)
                        and not repeat and tokens[i][-1:].isalnum()):
                    out_t.append(joined)
                    out_s.append(source[i])
                    i += 2
                    changed = True
                    continue
            out_t.append(tokens[i])
            out_s.append(source[i])
            i += 1
        tokens, source = out_t, out_s
    return tokens, source
