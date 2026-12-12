"""Where OpenAI's normalizer counts an error that is only how the words were written
(Noah, 21 Nov 2026: "There's no point spending millions of dollars developing ASR models if
they're being evaluated in a way that is conflating issues downstream").

Every recording, every engine, scored twice:

  openai   OpenAI's English normalizer (the Whisper paper's, as the leaderboards use it),
           with only what our pipeline needs to apply it word by word and keep timestamps:
           a run of number words is normalized as one phrase, as a whole text would be
           (normalize.WHOLE_NUMBER_PHRASES), and every spelling of "hm" is a filler.
  ours     the same, then Noah's common-sense rules (pipeline/scotus_asr/scoring/harmonise.py).

A spot is a stretch the openai scoring counts as one or more errors and ours counts as the
same words, and that OpenAI's normalizer still finds different when it is given the stretch
whole (a few matching words either side), as the published method gives it whole texts. Each is put in the first group that fits (GROUPS, in order), from the words as
written on each side. "contraction" spots where the next word is "been", "gone", "done" or
"got" are left out: OpenAI's normalizer gets those right when it sees the whole sentence,
and only our word-by-word use of it got them wrong.

    python tools/normalizer_audit.py

Writes findings/normalizer/spots.csv (one row per spot), counts.csv (by data set, engine
and group, with each engine's errors under both scorings) and README.md's numbers are
read from them by tools/normalizer_page.py.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lineup  # noqa: E402
from scotus_asr.scoring.align import align_words  # noqa: E402
from scotus_asr.scoring.harmonise import ALTERNATES, ROMAN, ROMAN_AFTER, SUBSECTION_WORDS  # noqa: E402

OUT = lineup.FINDINGS / "normalizer"
CORPORA = ["scotus", "coraal", "earnings22", "edacc"]

#: The groups, in the order a spot is tested against them, with what the page calls them.
GROUPS = {
    "case_name": "Case names: v., vs. and versus",
    "parentheses": "Section letters in parentheses",
    "subsection": "“subsection” said aloud",
    "contraction": "Contractions read one way",
    "cannot": "“cannot” and “can not”",
    "odd_word": "“shan’t” and “o’clock”",
    "number": "Numbers glued, split or dotted",
    "initialism": "Initialisms with and without full stops",
    "possessive": "Possessives read as “is”",
    "roman": "Roman numerals",
    "alternate": "Two spellings of one word",
    "compound": "Hyphens and compounds",
    "other": "Other",
    "undecided": "Spacing pairs the author has yet to mark",
}
#: Groups left out of every number on the site: "other" is not a normalizing difference (or
#: not only one), and "undecided" rests on a spacing pair such as "every day" / "everyday"
#: that our rules forgive only until Noah marks the list (fact-check, 21 Nov 2026).
LEFT_OUT = ("other", "undecided")
#: "uh-huh" against "mm-hm": our rules call them one answer, but they are different sounds,
#: so that is our choice and not two spellings of one word.
BACKCHANNEL = {w for w, v in ALTERNATES.items() if v == "uhhuh"} | {"uhhuh", "mhm", "mm", "hm", "hmm"}
#: Past this many errors a "contraction" or "possessive" stretch is an engine writing whole
#: sentences the record lacks, with an apostrophe somewhere in it.
LONGEST_SMALL = 4
_SIGN = re.compile(r"[$£€%]")
_undecided = None


def undecided_pairs() -> set[tuple[str, str]]:
    """(split, closed) spacing pairs suggested "your call" and not yet marked by Noah."""
    global _undecided
    if _undecided is None:
        from scotus_asr.scoring.harmonise import PAIRS_FILE
        t = pd.read_csv(PAIRS_FILE, dtype=str, keep_default_na=False)
        t = t[(t.verdict.str.strip() == "") & (t.suggested == "your call")]
        _undecided = {(a.lower(), b.lower()) for a, b in zip(t.split, t.closed)}
    return _undecided


def settle(group: str, record: list[str], engine: list[str], errors: int, record_window: str, engine_window: str) -> str:
    """Move a stretch out of its group when it is not only a writing difference."""
    low = [re.sub(r"[^\w-]", "", w).lower() for w in record + engine]
    if any(w in BACKCHANNEL for w in low):
        return "other"
    if group == "number" and bool(_SIGN.search(record_window)) != bool(_SIGN.search(engine_window)):
        return "other"          # a currency or percent sign on one side only may be a spoken word left out
    if group in ("contraction", "possessive") and errors > LONGEST_SMALL:
        return "other"
    if group == "compound":
        sides = [[x for x in re.sub(r"[^\w\s-]", "", " ".join(side)).lower().replace("-", " ").split()] for side in (record, engine)]
        split = max(sides, key=len)
        if (" ".join(split), "".join(split)) in undecided_pairs():
            return "undecided"
    return group

_PAREN = re.compile(r"\([A-Za-z0-9]{1,4}\)")
_INITIALS = re.compile(r"(?:^|\W)(?:[A-Za-z]\.){2,}")
_CONTRACTED = re.compile(r"['’]([ds])$", re.IGNORECASE)
_POSSESSIVE = re.compile(r"(?:['’]s|s['’])$", re.IGNORECASE)
_CONTEXT_FIXED = {"been", "gone", "done", "got"}


def bare(word: str) -> str:
    return re.sub(r"^[^\w$]+|[^\w%]+$", "", word.strip()).lower()


def group_of(record: list[str], engine: list[str], next_word: str, prev_word: str = "") -> str | None:
    """The group a spot falls in, from the words as written; None to leave it out."""
    both = record + engine
    low = [bare(w) for w in both]
    # A case name: both sides wrote the word, one "v." and the other "versus". ("TV" against
    # "T V" has a lone "v" on one side only, and is an initialism.)
    vs = {"v", "vs", "versus"}
    if vs & set(low) and (not record or not engine or (vs & {bare(w) for w in record} and vs & {bare(w) for w in engine})):
        return "case_name"
    if any(_PAREN.search(w) for w in both):
        return "parentheses"
    # "subsection" said in a citation and left out of the record: the engine has the word,
    # the record does not, and a section label follows it ("375 subsection A").
    eng_low = [bare(w) for w in engine]
    rec_low = [bare(w) for w in record]
    if any(w in SUBSECTION_WORDS and not (set(rec_low) & SUBSECTION_WORDS)
           and k + 1 < len(engine) and re.match(r"^\(?[a-z0-9]{1,3}\)?$", eng_low[k + 1])
           for k, w in enumerate(eng_low)):
        return "subsection"
    if any(_CONTRACTED.search(re.sub(r"[^\w'’]+$", "", w)) for w in both):
        if bare(next_word) in _CONTEXT_FIXED:
            return None
        if any(re.sub(r"[^\w'’]+$", "", w).lower().endswith(("'d", "’d")) for w in both) \
                or any(w in ("is", "has") for w in low):
            return "contraction"
    if "cannot" in low or ("can" in low and any(w.endswith("n't") or w.endswith("n’t") for w in low)):
        return "cannot"
    if any(w in ("shan't", "shan’t", "o'clock", "o’clock") for w in low):
        return "odd_word"
    upper = [re.sub(r"[^\w]", "", w) for w in both]
    if any(w.isupper() and w.lower() in ROMAN and len(w) >= 2 for w in upper):   # "III", not the pronoun "I"
        return "roman"
    if bare(prev_word) in ROMAN_AFTER and any(w in ROMAN for w in low):              # "Article I"
        return "roman"
    if any(ch.isdigit() for w in both for ch in w):
        return "number"
    if any(_INITIALS.search(w) for w in both) or (len(low) > 1 and all(len(w) == 1 for w in low)):
        return "initialism"
    for side in (record, engine):                                                    # "T V" against "TV"
        letters = [bare(w) for w in side]
        if len(letters) > 1 and all(len(w) == 1 for w in letters) and record and engine                 and "".join(bare(w) for w in record) == "".join(bare(w) for w in engine):
            return "initialism"
    if any(_POSSESSIVE.search(re.sub(r"[^\w'’]+$", "", w)) for w in both):
        return "possessive"
    if any(w in ALTERNATES or w + "." in ALTERNATES for w in low):
        return "alternate"
    if "".join(re.sub(r"[^\w]", "", w) for w in record).lower() == "".join(re.sub(r"[^\w]", "", w) for w in engine).lower():
        return "compound"
    return "other"


_openai = None


def whole(text: str) -> str:
    """OpenAI's English normalizer on a whole stretch of text, as the leaderboards use it."""
    global _openai
    if _openai is None:
        from whisper_normalizer.english import EnglishTextNormalizer
        _openai = EnglishTextNormalizer()
    return " ".join(_openai(text).split())


def per_word(al, n: int):
    """Per record word: 'eq' / 'err' / None, and the record words an engine word was added before."""
    st, ins = [None] * n, set()
    rs = al.reference.source_index
    for c in al.chunks:
        if c.kind == "insert":
            ins.add(rs[c.ref_start] if c.ref_start < len(rs) else n)
            continue
        for k in range(c.ref_start, c.ref_end):
            w = rs[k]
            if st[w] != "err":
                st[w] = "eq" if c.kind == "equal" else "err"
    return st, ins


def one(job: dict) -> tuple[list[dict], list[dict]]:
    spots, totals = [], []
    for run in job["models"]:
        transcript = lineup.Transcript.from_dict(json.loads(run.reference_file(job["docket"]).read_text(encoding="utf-8")))
        words = lineup.drop_set_aside(transcript, lineup._load_asr_result(run.asr_file(job["docket"])).words)
        refw, hypw = transcript.full_text().split(), [w.text for w in words]
        a = align_words(refw, hypw, "standard", harmonise=False)
        b = align_words(refw, hypw, "standard", harmonise=True)
        n = len(refw)
        sb, ib = per_word(b, n)
        totals.append({"corpus": job["corpus"], "recording": str(job["docket"]), "engine": run.name,
                       "words_openai": len(a.reference.tokens), "errors_openai": a.substitutions + a.deletions + a.insertions,
                       "words_ours": len(b.reference.tokens), "errors_ours": b.substitutions + b.deletions + b.insertions})
        rs, hs = a.reference.source_index, a.hypothesis.source_index
        chunks = a.chunks
        i = 0
        while i < len(chunks):
            if chunks[i].kind == "equal":
                i += 1
                continue
            j = i
            while j < len(chunks) and chunks[j].kind != "equal":
                j += 1
            run_chunks = chunks[i:j]
            r0, r1 = run_chunks[0].ref_start, run_chunks[-1].ref_end
            h0, h1 = run_chunks[0].hyp_start, run_chunks[-1].hyp_end
            i = j
            ref_words = sorted({rs[k] for k in range(r0, r1)})
            anchor = rs[r0] if r0 < len(rs) else n          # the record word after the spot
            after = rs[r1] if r1 < len(rs) else n
            # Forgiven only if our scoring has no error on the spot's words or on the record
            # word either side of it: an engine word added between "can" and "say" may be
            # our "cannot" for "can", one word swapped, which is still an error.
            first = ref_words[0] if ref_words else anchor
            last = ref_words[-1] if ref_words else anchor - 1
            around = [w for w in (first - 1, last + 1) if 0 <= w < n]
            if any(sb[w] == "err" for w in set(ref_words) | set(around)):
                continue
            if any(w in ib for w in set(ref_words) | {anchor, after} | set(around)):
                continue
            hyp_words = sorted({hs[k] for k in range(h0, h1)})
            record = refw[ref_words[0]:ref_words[-1] + 1] if ref_words else []
            engine = hypw[hyp_words[0]:hyp_words[-1] + 1] if hyp_words else []
            next_word = refw[ref_words[-1] + 1] if ref_words and ref_words[-1] + 1 < n else ""
            # A side with no words (the normalizer deleted "(b)(1)") is sorted by its neighbours.
            record_seen = record or [refw[w] for w in (anchor - 1, anchor) if 0 <= w < n]
            if hyp_words:
                engine_seen = engine
            else:
                k = [hs[x] for x in (h0 - 1, h0) if 0 <= x < len(hs)]
                engine_seen = [hypw[w] for w in sorted(set(k))]
            prev_word = refw[first - 1] if first - 1 >= 0 else ""
            group = group_of(record_seen, engine_seen, next_word, prev_word)
            if group is None:
                continue
            # The published method normalizes whole texts. Keep the spot only if OpenAI's
            # normalizer, given the stretch whole (three matching words either side, which
            # line up one for one), still finds the record and the engine different; a
            # difference that only came from normalizing one word at a time is ours, not its.
            rl, rr = max(0, r0 - 3), min(len(rs), r1 + 3)
            hl, hr = max(0, h0 - 3), min(len(hs), h1 + 3)
            r_win = refw[rs[rl]:(rs[rr - 1] + 1)] if rr > rl else []
            h_win = hypw[hs[hl]:(hs[hr - 1] + 1)] if hr > hl else []
            r_norm, h_norm = whole(" ".join(r_win)), whole(" ".join(h_win))
            if r_norm == h_norm:
                continue
            errors = sum(max(c.ref_end - c.ref_start, c.hyp_end - c.hyp_start) for c in run_chunks)
            group = settle(group, record, engine, errors, " ".join(r_win), " ".join(h_win))
            if hyp_words:
                start, end = words[hyp_words[0]].start, words[hyp_words[-1]].end
            else:
                k = hs[h0 - 1] if h0 > 0 else 0
                start = end = words[k].end if words else 0.0
            lo = max(0, (ref_words[0] if ref_words else anchor) - 8)
            hi = (ref_words[-1] + 1 if ref_words else anchor)
            spots.append({
                "corpus": job["corpus"], "part": job["term"], "recording": str(job["docket"]), "engine": run.name,
                "group": group, "errors": errors, "start": round(start, 2), "end": round(end, 2),
                "record": " ".join(record), "engine_wrote": " ".join(engine),
                "record_context": " ".join(refw[lo:ref_words[0] if ref_words else anchor]) + " [" + " ".join(record) + "] "
                                  + " ".join(refw[hi:hi + 8]),
                "record_openai": " ".join(a.reference.tokens[r0:r1]), "engine_openai": " ".join(a.hypothesis.tokens[h0:h1]),
                # The stretch as OpenAI's normalizer sees it whole, for showing on the page.
                "record_window": " ".join(r_win), "engine_window": " ".join(h_win),
                "record_window_openai": r_norm, "engine_window_openai": h_norm,
            })
    return spots, totals


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [j for c in CORPORA for j in lineup.recordings(c)]
    spots, totals = [], []
    with ProcessPoolExecutor(8) as pool:
        for n, (s, t) in enumerate(pool.map(one, jobs, chunksize=2), 1):
            spots += s
            totals += t
            if n % 100 == 0 or n == len(jobs):
                print(f"[{n}/{len(jobs)}] {len(spots):,} spots", flush=True)
    spots = pd.DataFrame(spots)
    spots.to_csv(OUT / "spots.csv", index=False, encoding="utf-8")
    totals = pd.DataFrame(totals).groupby(["corpus", "engine"], sort=False).sum(numeric_only=True).reset_index()
    by = spots.groupby(["corpus", "engine", "group"]).errors.sum().unstack(fill_value=0)
    counts = totals.merge(by, left_on=["corpus", "engine"], right_index=True, how="left").fillna(0)
    counts.to_csv(OUT / "counts.csv", index=False, encoding="utf-8")
    print(spots.groupby(["group", "corpus"]).errors.sum().unstack(fill_value=0).to_string())
    counts["forgiven"] = counts[[g for g in GROUPS if g in counts and g not in LEFT_OUT]].sum(axis=1)
    counts["share"] = (100 * counts.forgiven / counts.errors_openai).round(2)
    print(counts[["corpus", "engine", "errors_openai", "forgiven", "share"]].to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
