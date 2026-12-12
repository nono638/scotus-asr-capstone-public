"""The evaluation page's "spots", and which of them are worth asking people about
(hosting/EVALUATION-DESIGN.md).

A spot is a few seconds of speech where the transcripts disagree. It shows five
sources - the official record, Nemotron, Qwen3, Whisper and Parakeet - over the same
stretch of words, found through the same word alignment the whole-recording pages use
(tools/lineup.py, read from its saved copies, so nothing is re-run). Versions that are
the same under the NCRA normaliser (pipeline/scotus_asr/scoring/ncra.py) become one
row. Rows are shown lower case, without punctuation or hesitations, numbers as
figures, and with the words that differ underlined.

Where the spots come from: every live judge case (findings/judge/full-v1.csv) in a
recording whose audio the public site may play (Supreme Court, EdAcc and CORAAL;
never Earnings-22, whose audio has no licence). Cases that overlap become one spot.

What is worth asking (Noah, 10 November): spots where an engine smooths speech into
something fluent that wasn't said, and real disagreements between the machines and
the record - not places where recognition falls apart for a predictable, structural
reason. So first, spots are set aside (kept in spots.csv with `left_out`, never asked):

    a change of speaker inside (crosstalk)           dropped in spots_in()
    Sonnet called it garbled                         "garbled"
    an engine changed more than MAX_CHANGED tokens   "an engine rewrote a long stretch"
    a skip search case                               "speech skipped"
    inside a breakdown (blackout, loop, stray text)  findings/failures/breakdown/
    a CORAAL bleep in the record                     "bleeped"

Then the "worth asking" score adds up signals that are already computed:

    smoothing    a dialect edit (findings/failures/edits)                        4
                 Sonnet's dialect pass: an AAE feature was lost                   3
                 Sonnet: "content lost, gap hidden" / "continues the talk"        3
                   ... "same meaning, other words"                                1.5
                 Sonnet's cause pass: "usual phrase" or "made up" 3, "dialect or accent" 2
                 Parakeet matches the record, Qwen3 or Nemotron doesn't           2
                 words added where nobody spoke                                   1
    meaning      a negation flipped, or Sonnet says "opposite"                    3
                 Sonnet says "changed"                                            2
    disagreement all four engines agree with each other, not the record          3
                 Sonnet doubted the record: yes 3, maybe 1.5; its repair pass said the
                 record looks wrong: yes 3, maybe 1.5; its cause: "reference wrong" 2
                 Sonnet and Qwen disagree (harmless against meaning)              2
                 all four engines write four different things                    1
    added 15 Nov (findings/screening/README.md)
                 the NLI model says an engine's sentence contradicts the record
                   (findings/semantic/) - counted with the negation points           3
                 an engine's sentence is far in meaning (EmbeddingGemma distance
                   SEMANTIC_FAR or more)                                           1
                 the embedding and Sonnet disagree (Sonnet harmless but the
                   distance large, or Sonnet "changed" but the distance small)    1.5
    less so      a number or a name -2; a short common word -1

Spots that may show our pipeline rather than the engine get a `suspect` reason and are
never targeted or screened as candidates (Noah, 15 Nov: "is it possible to handle all of
them?"): a differing engine within SEAM_SLACK s of one of its piece joins
(tools/piece_map.py) whose error no engine away from a join shares, word times out of order, an engine with no words there, the
sources' times for the spot more than SPREAD s apart, versions that differ only in
spelling or spacing, markup in the record, or only Whisper differs while the line-up
still uses its runs from before the window-jump fix (W1).

Noah screens candidates first (tools/screen_spots.py, findings/screening/labels.csv):
spots he rates 4-5 go to the front of the targeted pool, then 3; those he rates 1-2,
marks "our bug" or can't make out are never targeted.

Then three pools for the rating page (rate.js picks from them about 80/10/10):

    targeted   up to TARGETED spots scoring MIN_SCORE or more, in score order
    ordinary   200 of the rest, drawn at random once from the lower half of the scores and
               kept since (findings/spots/ordinary.csv; fixed_ordinary())
    checks     spots Noah has answered himself (hosting/check-spots.csv, optional)

Writes findings/spots/:

    spots.csv      every candidate spot: where it is, its signals and score, its pool
    spots.json     what the rating page shows (no sources: the page is blind)
    transcript-sources.json
                   where each version came from and what the AI judges said, uploaded to
                   Firestore from the admin page; never put on the public site

    python tools/build_spots.py
"""

from __future__ import annotations

import argparse
import bisect
import collections
import difflib
import hashlib
import json
import random
import re
import sys
import time
from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))

import build_site  # noqa: E402
import catalog  # noqa: E402  (the data sets and engines: one list)
import lineup  # noqa: E402
import listening_spots  # noqa: E402  (Noah's blind listening sample, on the rating page too)
import piece_map  # noqa: E402
import screen_spots  # noqa: E402
from scotus_asr.scoring.ncra import ncra_normalize, ncra_tokens  # noqa: E402

JUDGE = CAPSTONE / "findings" / "judge"
EXPLORER = CAPSTONE / "explorer"
OUT = CAPSTONE / "findings" / "spots"
#: The ordinary spots, drawn once and kept (fixed_ordinary()).
FIXED_ORDINARY = OUT / "ordinary.csv"
CHECKS = CAPSTONE / "hosting" / "check-spots.csv"
#: The model fitted to Noah's ratings (tools/card_scores.py): spot, ensemble.
CARD_SCORES = CAPSTONE / "findings" / "screening" / "card-scores.csv"
LABELS = CAPSTONE / "findings" / "screening" / "labels.csv"
SEMANTIC = lineup.scotus_root() / "experiments" / "semantic"

#: Data sets whose audio may be played (Earnings-22's has no stated licence).
WITH_AUDIO = catalog.WITH_AUDIO
#: The rating page's four, in this order (the author's call to change: raters' answers depend on it).
ENGINES = ["Nemotron", "Qwen3", "Whisper", "Parakeet"]
SONNET = "answers-claude-sonnet-5-5-full-v1.csv"
QWEN = "answers-qwen3.8-27b-full-v1.csv"

#: Reference tokens of context on each side of a case, before widening to the
#: edges of every engine's differences.
CONTEXT = 2
#: Every source must agree on this many tokens at each edge of a spot, so all rows
#: start and end at the same place in the audio (Noah, 10 November: rows that ran
#: on or stopped short were not a fair comparison).
ANCHOR = 2
#: Longer spots are too much to read and compare; they are left out.
MAX_TOKENS = 30
MAX_SECONDS = 15
TARGETED = 1500
SEED = 2026
#: Each data set's share of the targeted and ordinary pools (Noah, 15 Nov 2026: "majority
#: supreme court, but a narrow majority"). Before this the pools followed how many spots
#: each data set had, which left the Supreme Court at about 1 in 10. A data set that runs
#: short gives its places to the others in score order.
SHARE = {"scotus": 0.55, "edacc": 0.225, "coraal": 0.225}

#: Spots below this score are not targeted, however few are left.
MIN_SCORE = 3
#: More tokens than this changed by one engine is falling apart, not smoothing.
MAX_CHANGED = 6
#: Speech models built on a large language model (Qwen3-ASR; Nemotron 3.5
#: Transcribe, run from a prompt). Parakeet is a transducer with little language model.
LLM_ENGINES = ["Qwen3", "Nemotron"]
#: Sonnet's follow-up labels and cause labels that describe smoothing.
SMOOTH_FOLLOW = {"content lost, gap hidden": 3, "continues the talk": 3, "same meaning, other words": 1.5}
SMOOTH_CAUSE = {"usual phrase": 3, "made up": 3, "dialect or accent": 2}

#: Bug fingerprints: seconds from a piece join that count as at it (as find_skips), and
#: how far apart the sources' times for one spot may be.
SEAM_SLACK = 2.0
SPREAD = 3.0
MARKUP = re.compile(r"[\[\]{}<>]|\b(unintelligible|inaudible|indiscernible|crosstalk)\b", re.I)
#: EmbeddingGemma distances (findings/semantic/): the pilot's changed-vs-kept line, and
#: "far" at about twice it. A sentence under half the line is close.
SEMANTIC_LINE = 0.0917
SEMANTIC_FAR = 0.2
CONTRADICTION = 0.5

#: Why cases were left out, counted for the summary.
dropped: collections.Counter = collections.Counter()

HARMLESS = {"same", "reworded"}
MEANING = {"changed", "opposite", "garbled"}
WORST = {"opposite": 3, "changed": 2, "garbled": 1, "reworded": 0, "same": 0}
DOUBT = {"yes": 2, "maybe": 1}


# ---------------------------------------------------------------------------
# Words for showing
# ---------------------------------------------------------------------------

_CLOCK = re.compile(r"\b(\d{1,2}):(\d{2})\b")


def display(text: str) -> list[str]:
    """The words as a rater sees them: lower case, no punctuation, no "uh"/"um",
    numbers as figures (the NCRA normaliser's choices), but a clock time kept as
    "10:30" where the text wrote one, rather than the normaliser's "1030"."""
    clocks = {f"{h}{m}": f"{h}:{m}" for h, m in _CLOCK.findall(text)}
    out = []
    for tok in ncra_tokens(text):
        tok = clocks.get(tok, tok)
        out.append(tok if tok in ("Q", "A") else tok.lower())
    return out


def underline(rows: list[list[str]]) -> list[list[int]]:
    """For each row, 1 for a word that fewer than half of the other rows have at
    that place: where the versions disagree. (Requiring every other row to have it
    underlined whole lines whenever one engine dropped a stretch.)"""
    marks = []
    for i, a in enumerate(rows):
        hits = [0] * len(a)
        for j, b in enumerate(rows):
            if i == j:
                continue
            for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
                for k in range(blk.a, blk.a + blk.size):
                    hits[k] += 1
        others = len(rows) - 1
        marks.append([1 if 2 * h < others else 0 for h in hits])
    return marks


def tidy(engine: str, text: str) -> str:
    """Whisper's split hyphens and numbers joined back, as the website shows them."""
    if engine == "Whisper":
        text = build_site.join_number_pieces(lineup.join_split_hyphens(text))
    return text


# ---------------------------------------------------------------------------
# Spans on the reference, and every engine's words over them
# ---------------------------------------------------------------------------

def widen(chunks_by_engine: dict, t0: int, t1: int, n: int) -> tuple[int, int]:
    """Widen [t0, t1) until no engine's difference is cut in two, so every source
    covers the same speech."""
    while True:
        a, b = t0, t1
        for chunks in chunks_by_engine.values():
            for c in chunks:
                if c.kind == "equal" or c.ref_start == c.ref_end:
                    continue
                if c.ref_start < b and c.ref_end > a:
                    a, b = min(a, c.ref_start), max(b, c.ref_end)
        a, b = max(0, a), min(n, b)
        if (a, b) == (t0, t1):
            return a, b
        t0, t1 = a, b


def anchored(chunks_by_engine: dict, t0: int, t1: int) -> tuple[bool, bool]:
    """Whether every engine agrees with the record on the first ANCHOR and the last
    ANCHOR tokens of [t0, t1): (left, right). With both, every row starts and ends on
    the same words, so all of them cover the same stretch of audio."""
    def has(chunks, a, b):
        return any(c.kind == "equal" and c.ref_start <= a and c.ref_end >= b for c in chunks)
    left = all(has(ch, t0, t0 + ANCHOR) for ch in chunks_by_engine.values())
    right = all(has(ch, t1 - ANCHOR, t1) for ch in chunks_by_engine.values())
    return left, right


def settle(chunks_by_engine: dict, t0: int, t1: int, n: int) -> tuple[int, int] | None:
    """Widen [t0, t1) until no difference is cut in two and both edges are anchored,
    or give up (None) past MAX_TOKENS."""
    while True:
        t0, t1 = widen(chunks_by_engine, t0, t1, n)
        if t1 - t0 > MAX_TOKENS:
            return None
        left, right = anchored(chunks_by_engine, t0, t1)
        if left and right:
            return t0, t1
        if (not left and t0 == 0) or (not right and t1 == n):
            return None
        t0 -= 0 if left else 1
        t1 += 0 if right else 1


def engine_words(chunks, hs: list[int], t0: int, t1: int) -> tuple[int, int] | None:
    """The engine's own word range [first, last + 1) lined up with reference tokens
    [t0, t1). Words it added just outside the edges are left out: the edges are
    anchored (every source agrees there), so the rows cover the same speech."""
    got = []
    for c in chunks:
        if c.ref_start == c.ref_end:
            if t0 < c.ref_start < t1:
                got.extend(range(c.hyp_start, c.hyp_end))
        elif c.kind == "equal":
            lo, hi = max(t0, c.ref_start), min(t1, c.ref_end)
            if lo < hi:
                got.extend(range(c.hyp_start + lo - c.ref_start, c.hyp_start + hi - c.ref_start))
        elif c.ref_start < t1 and c.ref_end > t0:
            got.extend(range(c.hyp_start, c.hyp_end))
    got = [hs[k] for k in got if k < len(hs)]
    return (min(got), max(got) + 1) if got else None


def case_span(case, flat: list[str], ref_time: list[float], rs: list[int]) -> tuple[int, int] | None:
    """The reference tokens a case is about, found as build_explorer.mark_reference
    finds them: by the record's words near the case's time. A case with no record
    words (words added) sits at the word nearest its time."""
    start, end = float(case.start), float(case.end or case.start)
    want = [build_site.plain(w) for w in str(case.record).split() if build_site.plain(w)]
    lo = bisect.bisect_left(ref_time, start - 30)
    hi = bisect.bisect_right(ref_time, end + 30)
    w0 = w1 = None
    if want:
        hits = [i for i in range(lo, max(lo, hi - len(want) + 1)) if flat[i:i + len(want)] == want]
        if hits:
            w0 = min(hits, key=lambda i: abs(ref_time[i] - start))
            w1 = w0 + len(want)
    if w0 is None:
        w0 = min(bisect.bisect_left(ref_time, start), len(ref_time) - 1)
        w1 = w0
    # Word indexes to token indexes (a word can be several tokens, or none).
    t0 = bisect.bisect_left(rs, w0)
    t1 = bisect.bisect_left(rs, w1)
    return t0, t1


def spot_id(corpus: str, recording: str, w0: int, w1: int) -> str:
    """Stable across rebuilds while the span is the same, so saved answers keep
    their spot. The span is the record's own words [w0, w1): until 18 Nov 2026 it was
    the aligner's tokens, whose numbering moves whenever the tokenising rules or an
    engine's run change, and 240 of the 319 spots Noah had rated took new ids. Where an
    id still changes, record_moves() notes where the spot went."""
    return "s" + hashlib.sha1(f"{corpus}|{recording}|w{w0}|{w1}".encode()).hexdigest()[:9]


def record_moves(old: pd.DataFrame, new: pd.DataFrame, keep: set[str]) -> None:
    """Note, in screen_spots.MOVES, where each answered spot (keep) went when a rebuild
    took its id away: the new spot with the same record words starting within 2 s, or
    else the one holding most of its cases. Answers are never rewritten; whatever reads
    them follows the moves (screen_spots.moves())."""
    gone = old[old.id.isin(keep) & ~old.id.isin(set(new.id))]
    if gone.empty:
        return
    by_rec = {k: g for k, g in new.groupby(["corpus", "recording"])}
    holder = {c: i for i, cs in zip(new.id, new.cases) for c in str(cs).split()}
    rows, lost = [], 0
    for r in gone.itertuples():
        g = by_rec.get((r.corpus, r.recording))
        to, how = "", ""
        if g is not None:
            same = g[(g.text_record == r.text_record) & ((g.start.astype(float) - float(r.start)).abs() < 2)]
            if len(same):
                to, how = same.iloc[0].id, "same record words"
        if not to:
            hits = collections.Counter(holder[c] for c in str(r.cases).split() if c in holder)
            if hits:
                to, how = hits.most_common(1)[0][0], "holds its cases"
        if to:
            rows.append({"old": r.id, "new": to, "how": how, "on": time.strftime("%Y-%m-%d")})
        else:
            lost += 1
    screen_spots.MOVES.parent.mkdir(parents=True, exist_ok=True)
    first = not screen_spots.MOVES.exists()
    pd.DataFrame(rows, columns=["old", "new", "how", "on"]).to_csv(
        screen_spots.MOVES, mode="a", header=first, index=False, lineterminator="\n")
    print(f"answered spots with a new id: {len(rows)} followed "
          f"({sum(r['how'] == 'same record words' for r in rows)} same words), {lost} with no spot now")


def speaker_runs(transcript) -> list[int]:
    """For each record word, a number that changes only when the speaker does.

    lineup.word_turns() numbers the record's lines, and CORAAL's record breaks one
    speaker's talk into many short lines (in one interview 1,555 of 1,756 line breaks
    are the same person going on). Counting lines left out most CORAAL spots as
    "speaker change inside" (found 18 Nov 2026); EdAcc and the Supreme Court start a
    line only when the speaker changes, so for them the two are the same."""
    out, run, last = [], -1, None
    for turn in transcript.turns:
        who = turn.speaker_normalized or turn.speaker
        if run < 0 or who != last:
            run, last = run + 1, who
        out += [run] * len(turn.text.split())
    return out


def spots_in(job: dict, cases: pd.DataFrame) -> list[dict]:
    lined = lineup.load(job)
    names = [n for n in ENGINES if n in lined]
    _, ref_words, al0, _ = lined[names[0]]
    rs = al0.reference.source_index
    n = len(rs)
    ref_time = lineup.reference_times(lined)
    flat = [build_site.plain(w) for w in ref_words]
    chunks = {name: lined[name][2].chunks for name in names}

    turn_of = speaker_runs(lined[names[0]][0])
    runs = {m.name: m for m in job["models"]}
    seconds = (max(t for t in ref_time if t is not None) + 5.0) if ref_time else 0.0
    joins = {}
    for name in names:
        try:
            joins[name] = piece_map.joins(runs[name], job["docket"], seconds)
        except (OSError, ValueError, KeyError):
            joins[name] = []

    # The token range of each speaker's run, so the padding either side of a case
    # stays in its speaker's words: at the end of a turn it used to reach the next
    # person's "Mm-hm" and the whole spot was left out as crosstalk (18 Nov 2026).
    run_of = [turn_of[rs[t]] for t in range(n)]
    spans = []
    for case in cases.itertuples():
        t0, t1 = case_span(case, flat, ref_time, rs)
        k0, k1 = min(t0, n - 1), min(max(t1 - 1, t0), n - 1)
        lo, hi = t0, t1
        while lo > max(0, t0 - CONTEXT) and run_of[lo - 1] == run_of[k0]:
            lo -= 1
        while hi < min(n, t1 + CONTEXT) and run_of[hi] == run_of[k1]:
            hi += 1
        got = settle(chunks, lo, hi, n)
        if got:
            spans.append((*got, case.case))
        else:
            dropped["no common edges"] += 1
    spans.sort()
    merged: list[list] = []
    for a, b, cid in spans:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
            merged[-1][2].append(cid)
        else:
            merged.append([a, b, [cid]])

    out = []
    for a, b, cids in merged:
        got = settle(chunks, a, b, n)
        if not got:
            dropped["no common edges"] += len(cids)
            continue
        a, b = got
        w0, w1 = rs[a], rs[b - 1] + 1
        # Speaker changes: the record writes one turn after another, the engines one
        # stream, so where two people talk over each other no version can be right.
        # Left out: a change of speaker inside the spot, or another turn's words
        # timed inside it.
        if len(set(turn_of[w0:w1])) > 1:
            dropped["speaker change inside"] += len(cids)
            continue
        lo, hi = ref_time[w0], ref_time[w1 - 1]
        near = range(max(0, w0 - 60), min(len(ref_time), w1 + 60))
        if any(turn_of[i] != turn_of[w0] and lo < ref_time[i] < hi for i in near):
            dropped["overlapping speaker"] += len(cids)
            continue
        texts = {"record": " ".join(ref_words[w0:w1])}
        starts, ends = [ref_time[w0]], [ref_time[w1 - 1]]
        faults = {"blank": [], "times": [], "seam": []}
        for name in names:
            _, _, al, words = lined[name]
            got = engine_words(al.chunks, al.hypothesis.source_index, a, b)
            if got is None:
                texts[name] = ""
                faults["blank"].append(name)
                continue
            ws = words[got[0]:got[1]]
            texts[name] = tidy(name, " ".join(w.text.strip() for w in ws))
            starts.append(ws[0].start or ref_time[w0])
            ends.append(ws[-1].end or ref_time[w1 - 1])
            timed = [w for w in ws if w.start is not None]
            if (any(y.start < x.start - 0.05 for x, y in zip(timed, timed[1:]))
                    or any(w.end is not None and w.end < w.start for w in timed)):
                faults["times"].append(name)
        faults["spread"] = round(max(max(starts) - min(starts), max(ends) - min(ends)), 2)
        starts.sort()
        ends.sort()
        start, end = starts[len(starts) // 2], ends[len(ends) // 2]
        if end - start > MAX_SECONDS or end < start:
            continue
        for name in names:
            d, _ = piece_map.nearest(joins[name], start, end)
            if d is not None and d <= SEAM_SLACK:
                faults["seam"].append(name)
        out.append({"corpus": job["corpus"], "part": job["term"], "recording": job["docket"],
                    "id": spot_id(job["corpus"], job["docket"], w0, w1), "t0": a, "t1": b,
                    "start": round(start, 2), "end": round(end, 2), "cases": cids, "texts": texts,
                    "faults": faults, "whisper_fixed": "w1" in str(getattr(runs.get("Whisper"), "run_dir", ""))})
    return out


# ---------------------------------------------------------------------------
# Versions, signals and the score
# ---------------------------------------------------------------------------

def same_words(a: str, b: str) -> bool:
    """Whether the site's scoring (OpenAI's normalizer, then our rules) finds no error
    between two versions: "can not" and "cannot", "trade-off" and "tradeoff"."""
    from scotus_asr.scoring.align import align_words
    x, y = a.split(), b.split()
    if not x or not y:
        return False
    try:
        r = align_words(x, y, "standard", harmonise=True)
    except Exception:
        return False
    if not r.reference.tokens or not r.hypothesis.tokens:
        return False
    return r.substitutions + r.deletions + r.insertions == 0


def versions(spot: dict, scored: bool = False) -> list[dict]:
    """The distinct versions, in a fixed shuffled order (so the record is not
    always first in the file), each with its sources, words and underlines.

    scored=True also puts together versions the site's scoring calls the same words, so
    a rater is never asked about a difference that is only how the words were written
    (Noah, 22 Nov 2026)."""
    groups: dict[str, list[str]] = {}
    for src, text in spot["texts"].items():
        groups.setdefault(ncra_normalize(text), []).append(src)
    if scored:
        merged: dict[str, list[str]] = {}
        for key, sources in groups.items():
            text = spot["texts"][sources[0]]
            home = next((k for k, ss in merged.items() if same_words(spot["texts"][ss[0]], text)), key)
            merged.setdefault(home, []).extend(sources)
        groups = merged
    rows = []
    for key, sources in groups.items():
        # One way to show the group: a version written as a clock time if any,
        # else the record's, else the first.
        pick = next((s for s in sources if _CLOCK.search(spot["texts"][s])),
                    "record" if "record" in sources else sources[0])
        rows.append({"sources": sources, "words": display(spot["texts"][pick]), "key": key})
    random.Random(spot["id"]).shuffle(rows)
    marks = underline([r["words"] for r in rows])
    for i, (r, u) in enumerate(zip(rows, marks)):
        r["v"] = f"v{i + 1}"
        r["under"] = u
    return rows


def bucket(meaning: str) -> str:
    return "harmless" if meaning in HARMLESS else "wrong" if meaning in MEANING else ""


def changed_tokens(a: list[str], b: list[str]) -> int:
    """How many tokens differ between two versions (on either side)."""
    same = sum(blk.size for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks())
    return len(a) + len(b) - 2 * same


def structural(spot: dict, got: pd.DataFrame, kinds: pd.DataFrame, breakdowns: dict) -> str:
    """Why a spot is a predictable, structural failure and not worth a rater's time
    (Noah, 10 November: crosstalk and the like are known; the interesting spots are
    smoothing and real disagreements). '' if none. Speaker changes inside a spot are
    already left out in spots_in()."""
    if any(kinds.kind == "skips"):
        return "speech skipped"
    if any(got.get("s_meaning", pd.Series(dtype=str)) == "garbled") or any(got.get("s_follow_up", pd.Series(dtype=str)) == "garble"):
        return "garbled"
    for a, b in breakdowns.get((spot["corpus"], spot["recording"]), []):
        if a - 2 < spot["end"] and b + 2 > spot["start"]:
            return "inside a breakdown"
    if spot["corpus"] == "coraal" and "/" in spot["texts"]["record"]:
        return "bleeped"
    rec = ncra_tokens(spot["texts"]["record"])
    if max(changed_tokens(rec, ncra_tokens(spot["texts"][e])) for e in ENGINES if e in spot["texts"]) > MAX_CHANGED:
        return "an engine rewrote a long stretch"
    return ""


def differing(spot: dict) -> list[str]:
    """The engines whose words here are not the record's (after the NCRA normaliser)."""
    norm = {k: ncra_normalize(v) for k, v in spot["texts"].items()}
    return [e for e in ENGINES if e in norm and norm[e] != norm["record"]]


def suspect(spot: dict) -> str:
    """Why this spot may show our pipeline rather than the engine ('' if nothing
    points that way). See the module's docstring."""
    f, differ, why = spot["faults"], differing(spot), []
    # At a join, unless an engine away from any join wrote the same: then the join
    # cannot be what caused it.
    norm = {e: ncra_normalize(spot["texts"][e]) for e in differ}
    clear = {norm[e] for e in differ if e not in f["seam"]}
    if seam := [e for e in differ if e in f["seam"] and norm[e] not in clear]:
        why.append("near a piece join: " + ", ".join(seam))
    if f["times"]:
        why.append("word times out of order: " + ", ".join(f["times"]))
    if f["blank"]:
        why.append("no words: " + ", ".join(f["blank"]))
    if f["spread"] > SPREAD:
        why.append(f"sources' times {f['spread']:.1f} s apart")
    loose = {re.sub(r"[^0-9a-z]", "", ncra_normalize(v).lower()) for v in spot["texts"].values()}
    if len(loose) == 1:
        why.append("differs only in spelling or spacing")
    if MARKUP.search(spot["texts"]["record"]):
        why.append("markup in the record")
    if differ == ["Whisper"] and not spot["whisper_fixed"]:
        why.append("only Whisper differs, before its re-run")
    return "; ".join(why)


_sem_cache: dict = {}


def sentences(corpus: str, recording: str) -> pd.DataFrame:
    """The meaning measure's per-sentence rows for one recording (findings/semantic/),
    or an empty frame where it has not been run."""
    key = (corpus, recording)
    if key not in _sem_cache:
        path = SEMANTIC / corpus / f"{recording}.csv.gz"
        t = pd.DataFrame()
        if path.exists():
            t = pd.read_csv(path, keep_default_na=False, na_values={"distance": [""], "contradiction": [""]},
                            usecols=["engine", "start", "end", "distance", "contradiction"])
        _sem_cache.clear()          # one recording at a time is enough: spots come in order
        _sem_cache[key] = t
    return _sem_cache[key]


def meaning(spot: dict, got: pd.DataFrame, engine_of: dict) -> dict:
    """The meaning measure over this spot: the largest distance and contradiction among
    the differing engines' sentences that overlap it, and whether the embedding and
    Sonnet disagree about any of them."""
    sem = sentences(spot["corpus"], spot["recording"])
    out = {"distance": None, "contradiction": None, "embed_vs_judge": False}
    if sem.empty:
        return out
    here = sem[(sem.start <= spot["end"]) & (sem.end >= spot["start"])]
    dists, contras = [], []
    for e in differing(spot):
        mine = here[here.engine == e]
        if mine.empty:
            continue
        d, c = mine.distance.max(), mine.contradiction.max()
        if pd.notna(d):
            dists.append(d)
        if pd.notna(c):
            contras.append(c)
        said = {bucket(m) for cid, m in got.get("s_meaning", pd.Series(dtype=str)).items()
                if engine_of.get(cid) == e and m}
        if pd.notna(d) and (("harmless" in said and d >= SEMANTIC_FAR) or ("wrong" in said and d < SEMANTIC_LINE / 2)):
            out["embed_vs_judge"] = True
    out["distance"] = round(float(max(dists)), 4) if dists else None
    out["contradiction"] = round(float(max(contras)), 4) if contras else None
    return out


def signals(spot: dict, rows: list[dict], answers: pd.DataFrame, kinds: pd.DataFrame, sem: dict) -> dict:
    """What makes a spot worth asking about: an engine smoothing speech into
    something fluent that wasn't said, or a real disagreement between the machines
    and the record. Points as in the module's docstring."""
    got = answers.loc[answers.index.intersection(spot["cases"])]
    col = lambda name: list(got.get(name, []))
    doubt = max([DOUBT.get(v, 0) for v in col("s_reference_doubt")] or [0])
    repair = max([DOUBT.get(v, 0) for v in col("r_looks_wrong")] or [0])
    meanings = set(col("s_meaning"))
    follow = set(col("s_follow_up"))
    causes = set(col("c_cause"))
    qdis = any(bucket(s) and bucket(q) and bucket(s) != bucket(q)
               for s, q in zip(col("s_meaning"), col("q_meaning")))
    norm = {k: ncra_normalize(v) for k, v in spot["texts"].items()}
    engines = [norm[e] for e in ENGINES if e in norm]
    against = len(engines) == 4 and len(set(engines)) == 1 and engines[0] != norm["record"]
    # The transducer (Parakeet, little language model) wrote what the record has,
    # and a speech LLM (Qwen3 or Nemotron) wrote something else: the shape of
    # over-smoothing.
    llm_smooth = norm.get("Parakeet") == norm["record"] and any(norm.get(e) not in (None, norm["record"]) for e in LLM_ENGINES)
    parts = {
        "dialect_edit": 4 * any(kinds.kind == "edits"),
        "feature_lost": 3 * ("yes" in col("a_feature_lost")),
        "smoothed": max([SMOOTH_FOLLOW.get(f, 0) for f in follow] + [SMOOTH_CAUSE.get(c, 0) for c in causes] + [0]),
        "llm_smooth": 2 * llm_smooth,
        "words_added": 1 * any(kinds.kind == "invented"),
        "negation": 3 * (any(kinds.subkind == "negation") or "opposite" in meanings
                         or (sem["contradiction"] or 0) > CONTRADICTION),
        "far_meaning": 1 * ((sem["distance"] or 0) >= SEMANTIC_FAR),
        "embed_vs_judge": 1.5 * sem["embed_vs_judge"],
        "engines_split": 1 * (len(engines) == 4 and len(set(engines)) == 4),
        "meaning_changed": 2 * ("changed" in meanings),
        "all_against": 3 * against,
        "doubt": {2: 3, 1: 1.5}.get(doubt, 0),
        "repair": {2: 3, 1: 1.5}.get(repair, 0),
        "record_wrong_cause": 2 * ("reference wrong" in causes),
        "judges_disagree": 2 * qdis,
        "number_or_name": -2 * (any(kinds.subkind == "number") or "number or name" in causes),
        "short_word": -1 * ("short word" in causes),
    }
    return {**parts, "versions": len(rows), "distance": sem["distance"], "contradiction": sem["contradiction"],
            "score": round(sum(parts.values()), 2)}


def reveal(spot: dict, rows: list[dict], answers: pd.DataFrame, cases: pd.DataFrame) -> dict:
    """Who wrote each version, and the AI judges' answers mapped onto the four
    choices: same or reworded is a harmless slip; changed, opposite or garbled
    changes the meaning. The record's own row takes Sonnet's doubt about the
    record; an engine row that matches the record takes the record's answer."""
    got = answers.loc[answers.index.intersection(spot["cases"])]
    engine_of = cases.loc[spot["cases"], "engine"].to_dict()
    doubt = max([DOUBT.get(v, 0) for v in got.get("s_reference_doubt", [])] or [0])
    record_says = {2: "doubt", 1: "unsure", 0: "right"}[doubt]
    out = {"c": spot["corpus"], "sources": {}, "sonnet": {}, "qwen": {}, "why": {}}
    for r in rows:
        out["sources"][r["v"]] = r["sources"]
        if "record" in r["sources"]:
            out["sonnet"][r["v"]] = record_says
            reasons = [x for x in got.get("s_reason", []) if x]
            if doubt and reasons:
                out["why"][r["v"]] = reasons[0][:400]
            continue
        judges = [("sonnet", "s_meaning")] + ([("qwen", "q_meaning")] if build_site.SHOW_QWEN else [])
        for who, col in judges:
            labels = [(WORST.get(m, -1), m, cid) for cid, m in got.get(col, pd.Series(dtype=str)).items()
                      if m and engine_of.get(cid) in r["sources"]]
            if labels:
                _, m, cid = max(labels)
                out[who][r["v"]] = bucket(m)
                if who == "sonnet" and got.at[cid, "s_reason"]:
                    out["why"][r["v"]] = str(got.at[cid, "s_reason"])[:400]
    if not out["qwen"]:
        del out["qwen"]
    return out


def by_share(ranked: list[str], corpus_of: dict, n: int) -> list[str]:
    """The first n of `ranked`, each data set filling its SHARE in rank order; places a
    data set can't fill go to the others, still in rank order. Keeps the ranked order."""
    quota = {c: round(n * s) for c, s in SHARE.items()}
    taken, used = set(), {c: 0 for c in SHARE}
    for i in ranked:
        c = corpus_of[i]
        if used.get(c, 0) < quota.get(c, 0):
            taken.add(i)
            used[c] += 1
    for i in ranked:
        if len(taken) >= n:
            break
        taken.add(i)
    return [i for i in ranked if i in taken][:n]


def fixed_ordinary(fine_ids: set[str], passed: set[str], drawn: list[str], corpus_of: dict) -> list[str]:
    """The ordinary spots: the list in ordinary.csv, kept from rebuild to rebuild (Noah, 24 Nov
    2026), so each can gather several raters and the admin's upload stays good. Drawing them
    afresh had replaced 176 of the 200 when the pool changed slightly. A spot whose id changed
    is followed (screen_spots.moves()). One is replaced, in its place, by the next of `drawn`
    from its data set, only when it is unusable (no longer a spot, set aside, suspected of
    being our fault, or marked so by Noah) or when Noah's own rating (`passed`) puts it at the
    front of the targeted pool."""
    if not FIXED_ORDINARY.exists():
        raise SystemExit(f"{FIXED_ORDINARY} is missing: restore it from git. It is never drawn afresh.")
    kept = pd.read_csv(FIXED_ORDINARY, dtype=str, keep_default_na=False)
    moves = screen_spots.moves()
    usable = fine_ids - passed
    ids = [i if i in usable else moves.get(i, i) for i in kept.id]
    out: list[str] = []
    replaced = 0
    taken = {i for i in ids if i in usable}
    spare = [i for i in drawn if i in usable and i not in taken]
    for i, corpus in zip(ids, kept.corpus):
        if i not in usable or i in out:
            i = next((j for j in spare if corpus_of[j] == corpus), spare[0] if spare else None)
            if i is None:
                continue
            spare.remove(i)
            replaced += 1
        out.append(i)
    if out != list(kept.id):
        pd.DataFrame({"id": out, "corpus": [corpus_of[i] for i in out]}).to_csv(
            FIXED_ORDINARY, index=False, lineterminator="\n")
    print(f"ordinary: {len(out)} kept from {FIXED_ORDINARY.name}, {replaced} of them replaced")
    return out


def interleave(ranked: list[str], corpus_of: dict) -> list[str]:
    """The same spots, each data set still in its own rank order, dealt out so that every
    stretch holds the data sets in their SHARE (the one furthest behind its share goes next)."""
    queues = {c: [i for i in ranked if corpus_of[i] == c] for c in SHARE}
    out, used = [], {c: 0 for c in SHARE}
    while any(queues.values()):
        c = max((c for c in SHARE if queues[c]), key=lambda c: (SHARE[c] * (len(out) + 1) - used[c], SHARE[c]))
        out.append(queues[c].pop(0))
        used[c] += 1
    return out


def screened() -> dict[str, str]:
    """Noah's screening label for each spot he has seen (the last one he gave), under
    the spot's current id."""
    t = screen_spots.labels()
    return dict(zip(t.spot, t.label))


def checks() -> set[str]:
    """Spot ids Noah has answered himself and keeps as checks."""
    if not CHECKS.exists():
        return set()
    t = pd.read_csv(CHECKS, dtype=str, keep_default_na=False)
    return set(t.spot)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--limit", type=int, default=0, help="only the first N recordings (to try it)")
    args = parser.parse_args()

    full = pd.read_csv(JUDGE / "full-v1.csv", dtype=str, keep_default_na=False)
    full = full[(full.not_counted == "") & full.corpus.isin(WITH_AUDIO)]
    # The public site serves every publishable recording's audio (catalog-public.json);
    # catalog.json is the claude.ai artifacts' 245 MB subset, which held only 23 of the 258
    # Supreme Court arguments and 46 of 271 CORAAL tapes (found 15 Nov 2026).
    def catalog_file(c: str) -> Path:
        public = EXPLORER / c / "catalog-public.json"
        return public if public.exists() else EXPLORER / c / "catalog.json"
    audio = {(c, r["id"]) for c in WITH_AUDIO
             for r in json.loads(catalog_file(c).read_text(encoding="utf-8")) if r.get("audio")}
    full = full[[(c, r) in audio for c, r in zip(full.corpus, full.recording)]]

    answers = build_site.judge_answers(SONNET, "meaning", "s_").set_index("case")
    repair = build_site.judge_answers(SONNET, "repair", "r_").set_index("case")
    answers = answers.join(repair[["r_looks_wrong"]], how="outer")
    # Qwen's answers count toward the score wherever they exist (a disagreement is
    # worth asking about). They reach raters' reveals only once build_site.SHOW_QWEN
    # is on, as on the website, because its run is not finished.
    qwen = build_site.judge_answers(QWEN, "meaning", "q_").set_index("case")
    answers = answers.join(qwen[["q_meaning"]], how="left")
    # Sonnet's cause pass (what led to the error) and its dialect pass (was an AAE
    # feature lost), each asked of a few thousand cases.
    cause = build_site.judge_answers(SONNET, "cause", "c_").set_index("case")
    aae = build_site.judge_answers(SONNET, "aae", "a_").set_index("case")
    answers = answers.join(cause[["c_cause"]], how="left").join(aae[["a_feature_lost"]], how="left").fillna("")
    # Stretches where an engine broke down (blackouts, loops, stray scripts).
    bd = pd.read_csv(CAPSTONE / "findings" / "failures" / "breakdown" / "candidates.csv", dtype=str, keep_default_na=False)
    breakdowns: dict = {}
    for r in bd.itertuples():
        breakdowns.setdefault((r.corpus, r.recording), []).append((float(r.start), float(r.end)))

    jobs = {(c, j["docket"]): j for c in WITH_AUDIO for j in lineup.recordings(c)}
    keys = sorted({(c, r) for c, r in zip(full.corpus, full.recording)})
    if args.limit:
        keys = keys[:args.limit]
    spots = []
    for k, key in enumerate(keys, 1):
        if key not in jobs:
            print(f"no line-up for {key}; skipped")
            continue
        spots += spots_in(jobs[key], full[(full.corpus == key[0]) & (full.recording == key[1])])
        if k % 20 == 0:
            print(f"[{k}/{len(keys)}] {len(spots)} spots", flush=True)

    cases = full.set_index("case")
    table, public, reveals, details = [], {}, {}, {}
    for s in spots:
        rows = versions(s)
        if len(rows) < 2:
            continue
        # What a rater is shown: versions that score as the same words are one row.
        shown = versions(s, scored=True)
        kinds = cases.loc[s["cases"], ["kind", "subkind", "source"]]
        got = answers.loc[answers.index.intersection(s["cases"])]
        left_out = structural(s, got, kinds, breakdowns)
        if not left_out and len(shown) < 2:
            left_out = "same words"         # the versions differ only in how the words are written
        sem = meaning(s, got, cases.loc[s["cases"], "engine"].to_dict())
        sig = signals(s, rows, answers, kinds, sem)
        table.append({"id": s["id"], "corpus": s["corpus"], "part": s["part"], "recording": s["recording"],
                      "start": s["start"], "end": s["end"], "cases": " ".join(s["cases"]),
                      "left_out": left_out, "suspect": suspect(s), **sig,
                      **{f"text_{k}": v for k, v in s["texts"].items()}})
        short = [max(0.0, s["start"] - 1.0), s["end"] + 1.0]
        long = [max(0.0, s["start"] - 6.0), s["end"] + 6.0]
        public[s["id"]] = {"id": s["id"], "c": s["corpus"], "rec": s["recording"],
                           "views": [{"key": "short", "label": f"{round(short[1] - short[0])} seconds",
                                      "from": round(short[0], 2), "to": round(short[1], 2)},
                                     {"key": "long", "label": f"{round(long[1] - long[0])} seconds",
                                      "from": round(long[0], 2), "to": round(long[1], 2)}],
                           "rows": [{"v": r["v"], "w": r["words"], "u": r["under"]} for r in shown]}
        reveals[s["id"]] = reveal(s, shown, answers, cases)
        details[s["id"]] = {"rows": [{"v": r["v"], "sources": r["sources"], "w": r["words"], "u": r["under"]}
                                     for r in shown],
                            "texts": s["texts"], "reveal": reveals[s["id"]]}

    t = pd.DataFrame(table).sort_values(["score", "id"], ascending=[False, True])
    # Answered spots whose id this rebuild changed: note where they went, so the answers
    # follow them (18 Nov 2026).
    if (OUT / "spots.csv").exists() and not args.limit:
        before = pd.read_csv(OUT / "spots.csv", dtype=str, keep_default_na=False)
        # Spots on the rating page count as answered too: raters' answers are stored under
        # the spot's id, so a later rebuild must be able to follow them (22 Nov 2026).
        queued = set(before[before.pool != ""].id) if "pool" in before else set()
        answered = set(screen_spots.labels().spot) | checks() | queued
        record_moves(before, t.astype({"start": str}), answered)
    # Noah's screening (tools/screen_spots.py): interesting first, boring and "our bug" never
    # targeted. Spots that may show our pipeline are never targeted or ordinary.
    label = screened()
    t["screened"] = t.id.map(label).fillna("")
    fine = t[(t.left_out == "") & (t.suspect == "") & ~t.screened.isin(["bug", "inaudible"])]
    # The order raters are offered clips in (Noah, 22 Nov 2026, "the best use of their time"):
    # the spots Noah rated 5, then 4, then 3; then spots he has not heard that the model fitted
    # to his ratings scores (tools/card_scores.py), best first; then the rest by the older
    # worth-asking score. Inside each tier the data sets are interleaved to their shares, so no
    # stretch of the queue is one data set.
    corpus_of = dict(zip(t.id, t.corpus))
    interest = {s: int(i) for s, i in zip(screen_spots.labels().spot, screen_spots.labels().interest) if str(i).isdigit()}
    model = {}
    if CARD_SCORES.exists():
        cs = pd.read_csv(CARD_SCORES, dtype={"spot": str})
        model = dict(zip(cs.spot, cs.ensemble.astype(float)))
    worth = dict(zip(fine.id, fine.score))
    by_worth = lambda ids: sorted(ids, key=lambda i: (-model.get(i, -1.0), -worth[i], i))
    seen = fine[fine.screened.isin(["interesting", "maybe"])].id
    tiers = [by_worth([i for i in seen if interest.get(i) == n]) for n in (5, 4, 3)]
    tiers.append(by_worth([i for i in seen if interest.get(i) not in (3, 4, 5)]))        # a label with no number
    unseen = fine[fine.screened == ""]
    tiers.append(by_worth([i for i in unseen.id if i in model]))
    tiers.append([i for i in unseen[unseen.score >= MIN_SCORE].id if i not in model])
    passed = [i for tier in tiers[:4] for i in tier]
    ranked = [i for tier in tiers for i in tier]
    low = fine[fine.score <= max(0, fine.score.median())]
    drawn = list(low.id)
    random.Random(SEED).shuffle(drawn)
    # A limited run sees too few recordings to judge the list: it must not rewrite it.
    ordinary = [] if args.limit else fixed_ordinary(set(fine.id), set(passed), drawn, corpus_of)
    ranked = [i for i in ranked if i not in set(ordinary)]
    kept = set(by_share(ranked, corpus_of, TARGETED))
    targeted = [i for tier in tiers for i in interleave([j for j in tier if j in kept], corpus_of)]
    # The blind listening sample (Noah, 23 Nov 2026: raters do the task he did on the
    # whose-error page). Its spots are not in spots.csv (tools/listening_spots.py); they join
    # the targeted pool after his 5s, taken in turn with the rest.
    listen_public, listen_reveals, listen_rows = listening_spots.build()
    fives = sum(1 for i in tiers[0] if i in kept)
    targeted = listening_spots.order(listen_rows, targeted, fives)
    check = sorted(checks() & set(t.id))
    pool = {i: "targeted" for i in targeted} | {i: "ordinary" for i in ordinary} | {i: "check" for i in check}
    t["pool"] = t.id.map(pool).fillna("")

    OUT.mkdir(parents=True, exist_ok=True)
    t.to_csv(OUT / "spots.csv", index=False)
    chosen = [i for i in t.id if i in pool]
    (OUT / "spots.json").write_text(json.dumps({
        "about": "Spots for the rating page (tools/build_spots.py). No sources: the page is blind.",
        "spots": [public[i] for i in chosen] + listen_public, "targeted": targeted, "ordinary": ordinary,
        "checks": check,
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (OUT / "transcript-sources.json").write_text(json.dumps({i: reveals[i] for i in chosen} | listen_reveals,
                                                 ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    listening_spots.write(listen_rows)
    # Every spot's versions with their sources, for the local screening page only.
    (OUT / "details.json").write_text(json.dumps(details, ensure_ascii=False, separators=(",", ":")),
                                      encoding="utf-8")

    print(f"{len(t)} candidate spots from {len(full)} cases in {len(keys)} recordings")
    print("cases left out: " + ", ".join(f"{k} {v}" for k, v in dropped.most_common()))
    print("spots set aside as structural: " + ", ".join(f"{k} {v}" for k, v in t.left_out[t.left_out != ""].value_counts().items()))
    print(t.groupby("corpus").size().to_string())
    lowest = fine.set_index("id").score.get(targeted[-1]) if targeted else None
    print(f"targeted {len(targeted)} (score {lowest} and up; {len(passed)} passed by Noah; "
          f"{len(listen_public)} from the listening sample), ordinary {len(ordinary)}, checks {len(check)}")
    sus = t[(t.left_out == "") & (t.suspect != "")]
    print(f"suspected pipeline faults: {len(sus)} of {(t.left_out == '').sum()} spots")
    for why, n in sus.suspect.str.split("; ").explode().str.replace(r"(:.*| [0-9].*)", "", regex=True).value_counts().items():
        print(f"  {why}: {n}")
    print(t[t.pool == "targeted"].groupby("corpus").size().to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
