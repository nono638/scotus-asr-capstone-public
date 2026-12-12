"""The scoring-rule page: where OpenAI's normalizer counts an error that is only how the
words were written (Noah, 21 Nov 2026: "this normalizer stuff should have its own page and
we should make a list of problems to address ... We should even point to cases in audio").

Reads findings/normalizer/spots.csv and counts.csv (tools/normalizer_audit.py), picks two
examples of each problem by a rule (EXAMPLE_RULE), cuts a short clip of each into
site/clips/normalizer/, and hands tools/build_site.py the page's data. Every number in a
sentence is a statistic with its hover box (site_stats.put).

    python tools/normalizer_audit.py      # first (about a quarter of an hour)
    python tools/build_site.py            # builds site/normalizer.html with the rest
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import site_stats  # noqa: E402

CAPSTONE = Path(__file__).resolve().parent.parent
FINDINGS = CAPSTONE / "findings" / "normalizer"
CLIPS = CAPSTONE / "site" / "clips" / "normalizer"
NAMES = {"scotus": "Supreme Court", "coraal": "CORAAL", "earnings22": "Earnings-22", "edacc": "EdAcc"}
ORDER = ["scotus", "coraal", "edacc", "earnings22"]
#: Data sets whose audio may be played here (Earnings-22's has no stated licence).
AUDIO = ["scotus", "coraal", "edacc"]
#: Seconds of audio either side of an example, and the most a clip may run.
PAD, LONGEST = 3.0, 14.0

#: Each problem, in OpenAI's normalizer as published (checked 21 Nov 2026 on whole sentences
#: with whisper_normalizer 0.1.15, a packaging of OpenAI's code): what it does, and what we
#: would ask its maintainers to change. "other" (stretches the two scorings simply lined up
#: differently) is not a problem of the normalizer and is not on the page.
GROUPS = {
    "parentheses": {
        "title": "Letters and numbers in parentheses are deleted",
        "does": "It deletes anything in parentheses, meant for notes such as “(laughs)”. So a statute’s "
                "“922(g)(3)” becomes “922”, and an engine that writes “922 G three”, as the words are spoken, "
                "is charged two added words.",
        "ask": "Delete only bracketed notes, and keep a short letter or number in parentheses as a word: "
               "“922(g)(3)” as “922 g 3”. The Open ASR Leaderboard’s version has done this since 3 November "
               "2026: it removes only a list of non-speech tags.",
    },
    "compound": {
        "title": "Hyphens and compounds",
        "does": "It turns a hyphen into a space but leaves a closed compound alone, so “multi-factor” "
                "(“multi factor”) against “multifactor” is two errors, and “street lights” against "
                "“streetlights” is two more.",
        "ask": "Treat a hyphenated compound as the same word written open or closed (“trade-off”, "
               "“trade off”, “tradeoff”). For open against closed, use a list, since a few pairs differ in "
               "meaning (“may be” and “maybe”). The Open ASR Leaderboard’s version now joins split compounds "
               "when it lines the words up.",
    },
    "possessive": {
        "title": "Possessives read as “is”",
        "does": "It expands every ’s after a word as “is”, so “attorney’s fees” becomes “attorney is fees”, "
                "and an engine that writes “attorneys’ fees”, which sounds the same, is charged two errors.",
        "ask": "Expand ’s as “is” only after a pronoun or a question word (“it’s”, “what’s”), as the Open "
               "ASR Leaderboard’s version now does. After a noun, accept either reading: the possessive "
               "(“attorney’s”, “attorneys’”, “attorneys”) or “is” and “has” (“your line’s open”).",
    },
    "number": {
        "title": "Numbers glued, split or dotted",
        "does": "It glues numbers said apart into one, even across a comma: “five, six pages” becomes "
                "“56 pages”, two errors against a transcript that wrote “5, 6 pages”, and “in 1990 two cases” "
                "becomes “in 1992 cases”. It keeps a full stop inside a number, so “201.57” against “201 57” is "
                "two errors, and it turns the word “oh” into a zero, even in “she said oh, I see”.",
        "ask": "Compare digit strings with the spaces between them ignored, so “56” and “5 6” match. "
               "Ignore a full stop only between parts of two or more digits, as in a section number "
               "(“201.57”), not in a decimal such as “3.5”. Read “oh” as zero only inside a run of digits.",
    },
    "initialism": {
        "title": "Initialisms with and without full stops",
        "does": "It turns the full stops in “U.S.C.” into spaces, “u s c”, but leaves “USC” as one word: "
                "three errors for the same three letters.",
        "ask": "Join a run of single letters, so “U.S.C.”, “U S C” and “USC” are one word, taking care with "
               "“a” and “I”. The Open ASR Leaderboard’s version now does this.",
    },
    "case_name": {
        "title": "Case names: v., vs. and versus",
        "does": "It turns “v.” into “v” and “vs.” into “vs”, and keeps “versus” as it is: three spellings "
                "of one spoken word, each an error against the others.",
        "ask": "Treat “v.”, “vs.” and “versus” as one word.",
    },
    "roman": {
        "title": "Roman numerals",
        "does": "It keeps “Article III” as “iii” but writes “Article three” as “3”, so the same "
                "words are an error.",
        "ask": "Read a Roman numeral after “Article”, “Title”, “Chapter” and the like as its number.",
    },
    "alternate": {
        "title": "Two spellings of one word",
        "does": "It keeps “alright” and “all right”, and “etc.” and “et cetera”, apart: the same words, "
                "spelled two accepted ways.",
        "ask": "Extend its spelling list, which already maps British spellings to American ones, to other "
               "accepted alternates such as “alright” and “all right”, “etc.” and “et cetera”, as NIST’s "
               "mapping files did. The Open ASR Leaderboard’s version already maps these two.",
    },
    "contraction": {
        "title": "Contractions read one way",
        "does": "It reads every ’d as “would” and every ’s as “is”, except before a few words (“been”, "
                "“gone”, “done”, “got”), so “I’d seen it” is scored as “I would seen it” against an "
                "engine’s “I had seen it”. A comment in its own code says of that short list: “ideally it "
                "should be any past participles, but it’s harder”.",
        "ask": "Where a contraction can stand for two words, accept either.",
    },
    "cannot": {
        "title": "“cannot” and “can not”",
        "does": "It expands “can’t” to “can not” but keeps “cannot” as one word, so “can’t” against "
                "“cannot” is two errors.",
        "ask": "Treat “cannot” as “can not”.",
    },
    "subsection": {
        "title": "“Subsection” said aloud",
        "does": "Speakers read a citation aloud, “375 subsection A”, and a court record writes “375(a)”. "
                "The engine that wrote what was said is charged an added word.",
        "ask": "This one is a choice about the record, not a fault in the normalizer: we drop “subsection” "
               "only inside a citation.",
        "notOpenai": True,
    },
    "odd_word": {
        "title": "“shan’t” and “o’clock”",
        "does": "It turns “shan’t” into “sha not” and “5 o’clock” into “50 clock”.",
        "ask": "Expand “shan’t” as “shall not”, and keep “o’clock” as one word.",
    },
}

#: How the examples are picked, so a rebuild picks the same ones: from the data sets whose
#: audio may be played, a short stretch, one per recording, in a fixed shuffled order (a hash
#: of where it is), the Supreme Court first where it has one. EXCLUDE lists, by recording and
#: problem, the picked ones that a reading (21 Nov 2026) showed do not show their problem
#: cleanly, with the reason; the rule then takes the next.
EXAMPLE_RULE = "from the data sets whose audio may be played, chosen by a fixed rule"
EXCLUDE: dict[tuple[str, str, str], str] = {
    ("scotus", "10-313", "possessive"): "the stretch also holds a stammer the engines left out (“that's -- that's”)",
    ("scotus", "10-235", "contraction"): "the engine also wrote words the record does not have (“case is”)",
    ("scotus", "24-621", "number"): "not a formatting difference: the record left out the spoken word “dollars”",
}


def _load() -> tuple[pd.DataFrame, pd.DataFrame]:
    spots = pd.read_csv(FINDINGS / "spots.csv", dtype=str, keep_default_na=False)
    spots["errors"] = spots.errors.astype(int)
    spots["start"] = spots.start.astype(float)
    spots["end"] = spots.end.astype(float)
    counts = pd.read_csv(FINDINGS / "counts.csv")
    import normalizer_audit
    return spots[~spots.group.isin(normalizer_audit.LEFT_OUT)], counts


_openai = None


def _whole(text: str) -> str:
    """OpenAI's normalizer on a piece of text, as in tools/normalizer_audit.whole()."""
    import normalizer_audit
    return normalizer_audit.whole(text)


def _key(r) -> str:
    return hashlib.sha1(f"{r.corpus}|{r.recording}|{r.engine}|{r.start:.2f}".encode()).hexdigest()


def examples(spots: pd.DataFrame, group: str, n: int = 2) -> list[dict]:
    t = spots[(spots.group == group) & spots.corpus.isin(AUDIO)].copy()
    t = t[(t.record_window.str.split().str.len() <= 12) & (t.engine_window.str.split().str.len() <= 12)
          & (t.end - t.start < 6)]
    if t.empty:
        return []
    # The stretch shown must start and end on the same words on both sides, so the only
    # difference in it is the one being explained.
    ends = [_whole(a.split()[0]) == _whole(b.split()[0]) and _whole(a.split()[-1]) == _whole(b.split()[-1])
            for a, b in zip(t.record_window, t.engine_window)]
    t = t[ends]
    # The count shown must be what OpenAI's normalizer gives on the two lines shown. (Our
    # word-by-word scoring can charge a stretch more: fact-check, 21 Nov 2026.)
    import jiwer
    shown = [(lambda o: o.substitutions + o.deletions + o.insertions)(jiwer.process_words(a, b)) if a and b else -1
             for a, b in zip(t.record_window_openai, t.engine_window_openai)]
    t = t[[n == e for n, e in zip(shown, t.errors)]]
    if group == "number":
        # A currency sign on one side only may stand for a spoken "dollars" that one side left
        # out, which is not a formatting difference.
        t = t[[("$" in a or "£" in a) == ("$" in b or "£" in b) for a, b in zip(t.record_window, t.engine_window)]]
    if t.empty:
        return []
    t["k"] = [_key(r) for r in t.itertuples()]
    t["first"] = (t.corpus != "scotus").astype(int)
    # Numbers: the clearest cases first, a full stop inside a number or numbers glued together.
    t["clear"] = 0
    if group == "number":
        t["clear"] = [0 if re.search(r"\d\.\d\d", a + " " + b) or re.search(r"\b\d{3,}\b", b) and " " in a else 1
                      for a, b in zip(t.record_window_openai, t.engine_window_openai)]
    t = t.sort_values(["first", "clear", "k"])
    t_kinds = {"dotted" if re.search(r"\d\.\d\d", a + " " + b) else "glued"
               for a, b in zip(t.record_window_openai, t.engine_window_openai)} if group == "number" else set()
    out, seen, kinds = [], set(), set()
    for r in t.itertuples():
        if (r.corpus, r.recording, group) in EXCLUDE or (r.corpus, r.recording) in seen:
            continue
        # Numbers: the two examples show two kinds, a full stop inside a number and numbers glued.
        kind = "dotted" if re.search(r"\d\.\d\d", r.record_window_openai + " " + r.engine_window_openai) else "glued"
        if group == "number" and kind in kinds and set(t_kinds) - kinds:
            continue
        kinds.add(kind)
        seen.add((r.corpus, r.recording))
        out.append(r)
        if len(out) == n:
            break
    return [example(r) for r in out]


def example(r) -> dict:
    import build_site
    import clips
    import lineup
    job = next(j for j in lineup.recordings(r.corpus) if str(j["docket"]) == r.recording and j["term"] == r.part)
    a, b = max(0.0, r.start - PAD), r.end + PAD
    if b - a > LONGEST:
        a, b = r.start - (LONGEST - (r.end - r.start)) / 2, r.end + (LONGEST - (r.end - r.start)) / 2
    name = f"{r.group}-{r.corpus}-{r.recording}-{r.engine}-{int(r.start * 10)}.mp3"
    path = CLIPS / name
    if not path.exists():
        clips.cut_clip(Path(job["audio"]), a, b, path)
        clips.normalize_clip(path)
    return {"group": r.group, "corpus": r.corpus, "dataset": NAMES[r.corpus], "engine": r.engine,
            "where": build_site.card_where(r.corpus, job, r.start),
            "record": r.record, "engineWrote": r.engine_wrote,
            "recordWindow": r.record_window, "engineWindow": r.engine_window,
            "recordOpenai": r.record_window_openai, "engineOpenai": r.engine_window_openai,
            "errors": int(r.errors), "clip": f"clips/normalizer/{name}", "seconds": round(b - a, 1)}


def _share_stat(id: str, n: int, of: int, what: str, rows: pd.DataFrame | None = None) -> site_stats.Stat:
    return site_stats.put(site_stats.Stat(id, what, "normalizer/spots.csv and normalizer/counts.csv",
                                          n=n, of=of, rows=rows))


def page_data(built: dict) -> dict:
    spots, counts = _load()
    by = spots.groupby(["corpus", "engine"]).errors.sum()
    counts["forgiven"] = [int(by.get((c, e), 0)) for c, e in zip(counts.corpus, counts.engine)]
    counts["share"] = counts.forgiven / counts.errors_openai

    # Each engine on each data set: the share of the errors OpenAI's normalizer counts that are
    # only how the words were written.
    engines = []
    for c in ORDER:
        rows = counts[counts.corpus == c].sort_values("share", ascending=False)
        for r in rows.itertuples():
            s = _share_stat(f"normalizer-{c}-{r.engine.lower()}", r.forgiven, r.errors_openai,
                            f"errors that OpenAI's normalizer counts against {r.engine} on {NAMES[c]} where the "
                            "human transcript and the engine wrote the same words differently")
            engines.append({"corpus": c, "dataset": NAMES[c], "engine": r.engine, "share": round(100 * r.share, 2),
                            "forgiven": int(r.forgiven), "errors": int(r.errors_openai), "mark": s.mark(f"{100 * r.share:.1f}%")})
    ranges = {}
    for c in ORDER:
        rows = counts[counts.corpus == c]
        lo, hi = rows.share.min(), rows.share.max()
        ranges[c] = {"lo": round(100 * lo, 1), "hi": round(100 * hi, 1), "dataset": NAMES[c]}
    rest = counts[counts.corpus != "scotus"]
    other_range = {"lo": round(100 * rest.share.min(), 1), "hi": round(100 * rest.share.max(), 1)}
    total = _share_stat("normalizer-all", int(counts.forgiven.sum()), int(counts.errors_openai.sum()),
                        "errors OpenAI's normalizer counts, every engine and data set, where the human transcript and "
                        "the engine wrote the same words differently",
                        rows=spots.groupby(["corpus", "engine", "group"]).errors.sum().reset_index())
    scotus = counts[counts.corpus == "scotus"]
    scotus_stat = _share_stat("normalizer-scotus", int(scotus.forgiven.sum()), int(scotus.errors_openai.sum()),
                              "errors OpenAI's normalizer counts on the Supreme Court, all four engines, where the court "
                              "record and the engine wrote the same words differently")

    groups = []
    per = spots.groupby(["group", "corpus"]).errors.sum().unstack(fill_value=0)
    for g, text in sorted(GROUPS.items(), key=lambda kv: -int(per.loc[kv[0]].sum()) if kv[0] in per.index else 0):
        if g not in per.index:
            continue
        n = int(per.loc[g].sum())
        stat = _share_stat(f"normalizer-group-{g.replace('_', '-')}", n, int(counts.errors_openai.sum()),
                           f"errors OpenAI's normalizer counts, every engine and data set, of this kind: {text['title']}")
        groups.append({"id": g.replace("_", "-"), **text, "errors": n, "mark": stat.mark(f"{n:,}", "count"),
                       "byDataset": [{"dataset": NAMES[c], "errors": int(per.loc[g].get(c, 0))} for c in ORDER],
                       "examples": examples(spots, g)})
    # For the limits: the spacing-pair list, what is left out, and where our rules count more.
    import normalizer_audit
    from scotus_asr.scoring.harmonise import PAIRS_FILE
    everything = pd.read_csv(FINDINGS / "spots.csv", dtype=str, keep_default_na=False)
    undecided = int(everything[everything.group == "undecided"].errors.astype(int).sum())
    pairs = pd.read_csv(PAIRS_FILE, dtype=str, keep_default_na=False)
    more = counts[counts.corpus == "coraal"]
    more = more.errors_ours - more.errors_openai
    limits = {"pairs": f"{len(pairs):,}", "marked": int((pairs.verdict.str.strip() != "").sum()),
              "yourCall": len(normalizer_audit.undecided_pairs()), "undecided": f"{undecided:,}",
              "coraalMore": f"{int(more.min()):,} to {int(more.max()):,}", "passedOver": len(EXCLUDE)}
    return {"built": built["date"], "pages": built["pages"], "engines": engines, "ranges": ranges, "limits": limits,
            "total": total.mark(), "totalN": f"{total.n:,.0f}", "scotus": scotus_stat.mark(),
            "otherRange": other_range, "groups": groups, "rule": EXAMPLE_RULE,
            "credits": [site_stats._bs().CREDITS[c] for c in AUDIO],
            "credit": " ".join(site_stats._bs().DATASETS[c]["credit"] for c in AUDIO)}
