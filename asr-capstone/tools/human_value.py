"""Hypotheses 4 to 7: what a person adds that an engine does not. The data for all four.

The plan is hypothesis-tests.md, "Hypotheses 4 to 7" (written 1 Dec 2026, before this ran).
This tool only finds and counts; the tests are in the notebooks, which read what it writes.

The two halves
--------------
Every recording is put in "explore" or "confirm" at random, within each part of each data set
(seed 1201; findings/human-value/halves.csv). The code is settled on the explore half. The
confirm half is extracted once, after the code is committed.

A region, and an error run
--------------------------
For one engine, a region is a stretch where it differs from the record, between two words that
match: record words [a, b) and the engine's words h there. A swap has both; an omission has no
h; an addition has a == b.

  engine's run   one engine's region, where more than half of the OTHER engines wrote exactly
                 the record from word a-1 to word b (nothing swapped, left out or added).
  record's run   a region that more than half of the engines have in exactly the same words
                 (same a, same b, same h).

Length: the larger of b - a and len(h). Each run carries flags, and `keep` is False when any
is set: a number in it; it crosses from one speaker's turn to the next; it is made only of
interjections or single letters (cut-off words); or it only repeats or drops a repeat of the
words beside it (a stutter or restart kept or tidied; `repeats` below).

What is written, per half, into findings/human-value/
------------------------------------------------------
  runs-<half>.csv.gz       one row per run (hypotheses 5, 6, 7)
  speakers-<half>.csv      record words per speaker per recording (hypothesis 6)
  overlap-<half>.csv       per recording and engine: its error words, and how many of them
                           another engine also has (hypothesis 7, part A); and how often two
                           transcripts agree on a three-word stretch (hypothesis 5's check)
  soundalike-<half>.csv    places where the record and an engine differ by one word and the
                           two words are said the same way (hypothesis 4)
  agreed-<half>.csv        explore only: places where every transcript wrote the same word
                           of a sound-alike pair (the pool for the judge's controls)

    python tools/human_value.py halves
    python tools/human_value.py extract explore
    python tools/human_value.py extract confirm      # once, after the code is committed
"""
from __future__ import annotations

import os

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"       # processor only

import argparse
import random
import re
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lineup  # noqa: E402

OUT = lineup.FINDINGS / "human-value"
SEED = 1201
INTERJECTIONS = {"uhhuh", "oh", "ah", "hm", "hmm", "mm", "mhm", "eh", "er", "huh", "ooh", "aw"}
WINDOW = 3          # words in the "agree word for word" check


# ---------------------------------------------------------------- the halves

def halves() -> pd.DataFrame:
    """Each recording's half. Made once and saved; read back afterwards so it never moves."""
    path = OUT / "halves.csv"
    if path.exists():
        return pd.read_csv(path, dtype=str)
    rows = []
    for corpus, parts in lineup.PARTS.items():
        by_part = defaultdict(list)
        for job in lineup.recordings(corpus):
            by_part[job["term"]].append(job["docket"])
        for part in parts:
            names = sorted(by_part[part])
            random.Random(f"{SEED}-{corpus}-{part}").shuffle(names)
            cut = (len(names) + 1) // 2
            rows += [{"corpus": corpus, "part": part, "recording": r,
                      "half": "explore" if k < cut else "confirm"} for k, r in enumerate(names)]
    out = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    out.to_csv(path, index=False)
    return out


# ---------------------------------------------------------------- sound-alike words

_SAYS = None


def says(word: str) -> str:
    """The CMU dictionary's first (main) way of saying a word, stress marks removed; "" if
    it does not have the word. Only the first: its other entries are reduced forms ("are"
    and "or" both as "er"), and those pairs are not said alike in careful speech."""
    global _SAYS
    if _SAYS is None:
        import cmudict
        _SAYS = {w: " ".join(re.sub(r"\d", "", p) for p in prons[0])
                 for w, prons in cmudict.dict().items() if prons}
    return _SAYS.get(word, "")


def sound_alike(a: str, b: str) -> bool:
    """Two different words of two or more letters, said the same way."""
    return a != b and len(a) > 1 and len(b) > 1 and says(a) != "" and says(a) == says(b)


def repeats(seq: list, before: list, after: list) -> bool:
    """seq only repeats the words beside it: "there is there is" before "there is", or
    "a a a" after "a". True when seq carries on some repeating pattern into what follows
    it, or out of what comes before it."""
    L = len(seq)
    for p in range(1, L + 1):
        fwd = seq + after[:p]
        if len(fwd) == L + p and all(seq[k] == fwd[k + p] for k in range(L)):
            return True
        back = before[len(before) - p:] + seq if len(before) >= p else None
        if back and all(seq[k] == back[k] for k in range(L)):
            return True
    return False


def capital(word: str) -> bool:
    """A capitalised word, not all capitals and not "I" (error_meaning.capital)."""
    w = word.strip("\"'“”‘’([-")
    low = w.lower()
    return bool(w) and w[0].isupper() and not w.isupper() and low != "i" and not low.startswith(("i'", "i’"))


# ---------------------------------------------------------------- one recording

def regions(al) -> list[tuple[int, int, tuple, int]]:
    """An engine's regions: (a, b, its words there, where they start in its own tokens)."""
    hyp = al.hypothesis.tokens
    out, cur = [], None
    for c in al.chunks:
        if c.kind == "equal":
            if cur:
                out.append(cur)
                cur = None
            continue
        if cur is None:
            cur = [c.ref_start, c.ref_end, [], c.hyp_start]
        cur[1] = c.ref_end
        cur[2] += hyp[c.hyp_start:c.hyp_end]
    if cur:
        out.append(cur)
    return [(a, b, tuple(h), j) for a, b, h, j in out]


def one(job: dict) -> dict:
    lined = lineup.load(job)
    names = list(lined)
    n = len(names)
    transcript, ref_words, first, _ = lined[names[0]]
    tokens = first.reference.tokens
    rs = first.reference.source_index
    N = len(tokens)
    turn_of_word = lineup.word_turns(transcript)
    turn = [turn_of_word[rs[t]] if rs[t] < len(turn_of_word) else -1 for t in range(N)]
    speaker_of = [t.speaker for t in transcript.turns]
    base = {"corpus": job["corpus"], "part": job["term"], "recording": job["docket"]}

    def speaker(i):
        k = turn[min(max(i, 0), N - 1)] if N else -1
        return speaker_of[k] if 0 <= k < len(speaker_of) else ""

    # Each engine's regions, and per record word a code: 0 where it matches, else its region.
    # An addition (a == b) is hung on the record word after it.
    regs, code = {}, {}
    ids: dict[tuple, int] = {}
    for e in names:
        regs[e] = regions(lined[e][2])
        k = np.zeros(N, dtype=np.int64)
        for a, b, h, _ in regs[e]:
            key = ids.setdefault((a, b, h), len(ids) + 1)
            if a == b:
                if N:
                    k[min(a, N - 1)] = key
            else:
                k[a:b] = key
        code[e] = k
    wrong = {e: code[e] != 0 for e in names}

    def clean_span(e, a, b):
        """Engine e wrote exactly the record from word a-1 to word b."""
        lo, hi = max(a - 1, 0), min(b + 1, N)
        return not wrong[e][lo:hi].any()

    def flags(a, b, h):
        ref = tokens[a:b]
        changed = list(ref) + list(h)
        digit = any(ch.isdigit() for t in changed for ch in t)
        lo, hi = max(a - 1, 0), min(b, N - 1)
        # Speakers, not turns: CORAAL splits one speaker's talk into many lines.
        crosses = len({speaker(i) for i in range(lo, hi + 1)}) > 1
        noise = all(t in INTERJECTIONS or (len(t) == 1 and t not in ("a", "i")) for t in changed)
        stutter = False
        if not (ref and h):                       # only left out, or only added
            seq = list(ref or h)
            L = len(seq)
            stutter = repeats(seq, list(tokens[max(a - L, 0):a]), list(tokens[b:b + L]))
        return digit, crosses, noise, stutter

    runs = []

    def add_run(side, a, b, h, backers, of):
        digit, crosses, noise, stutter = flags(a, b, h)
        kind = "omitted" if not h else "added" if a == b else "swap"
        if side == "record":                      # seen from the record: it has what they lack
            kind = {"omitted": "added", "added": "omitted"}.get(kind, kind)
        runs.append({**base, "side": side, "pos": a, "ref_len": b - a, "hyp_len": len(h),
                     "length": max(b - a, len(h)), "kind": kind,
                     "record_words": " ".join(tokens[a:b]), "other_words": " ".join(h),
                     "backers": backers, "of": of, "speaker": speaker(a),
                     "digit": digit, "crosses_turn": crosses, "noise": noise, "stutter": stutter,
                     "keep": not (digit or crosses or noise or stutter)})

    # The record's runs: the same region in more than half of the engines.
    shared = Counter(key for e in names for key in {(a, b, h) for a, b, h, _ in regs[e]})
    for (a, b, h), k in shared.items():
        if k * 2 > n:
            add_run("record", a, b, h, k, n)
    # An engine's runs: more than half of the others wrote the record there.
    for e in names:
        rest = [o for o in names if o != e]
        for a, b, h, _ in regs[e]:
            k = sum(clean_span(o, a, b) for o in rest)
            if k * 2 > len(rest):
                add_run(e, a, b, h, k, len(rest))

    # Hypothesis 7, part A, and the three-word agreement check.
    overlap = []
    rate = {e: float(wrong[e].mean()) if N else 0.0 for e in names}
    for e in names:
        rest = [o for o in names if o != e]
        mine = wrong[e]
        any_other = np.zeros(N, bool)
        same_one = np.zeros(N, bool)
        same_all = np.ones(N, bool)
        for o in rest:
            any_other |= wrong[o]
            same = code[o] == code[e]
            same_one |= same
            same_all &= same
        chance = 1.0 - float(np.prod([1.0 - rate[o] for o in rest]))
        row = {**base, "engine": e, "words": N, "wrong": int(mine.sum()),
               "another_wrong_too": int((mine & any_other).sum()),
               "chance_another_wrong": float(mine.sum()) * chance,
               "another_same": int((mine & same_one).sum()),
               "all_same": int((mine & same_all).sum())}
        if N >= WINDOW:
            ok = ~mine
            row["windows"] = N - WINDOW + 1
            row["agree_record"] = int((ok[:-2] & ok[1:-1] & ok[2:]).sum())
            for o in rest:
                same = code[o] == code[e]
                row[f"agree_{o}"] = int((same[:-2] & same[1:-1] & same[2:]).sum())
        overlap.append(row)

    # Hypothesis 6: record words per speaker.
    per = Counter(speaker(i) for i in range(N))
    speakers = [{**base, "speaker": s, "words": k} for s, k in per.items()]

    # Hypothesis 4: one-word swaps between words said the same way.
    def raw(e, j):
        al, words = lined[e][2], lined[e][3]
        return words[al.hypothesis.source_index[j]].text

    swaps = defaultdict(dict)                     # record word index -> {engine: (its word, raw)}
    for e in names:
        for a, b, h, j in regs[e]:
            if b - a == 1 and len(h) == 1:
                swaps[a][e] = (h[0], raw(e, j))
    sound, times = [], None
    for i, by in swaps.items():
        alike = Counter(w for w, _ in by.values() if sound_alike(tokens[i], w))
        if not alike:
            continue
        other = alike.most_common(1)[0][0]
        other_raw = next(r for w, r in by.values() if w == other)
        wrote = {e: "record" if code[e][i] == 0 and clean_span(e, i, i + 1)
                 else "other" if by.get(e, ("",))[0] == other else "else" for e in names}
        if times is None:
            times = lineup.reference_times(lined)
        record_raw = ref_words[rs[i]]
        sound.append({**base, "pos": i, "time": round(times[rs[i]], 2), "speaker": speaker(i),
                      "record_word": tokens[i], "other_word": other,
                      "record_raw": record_raw, "other_raw": other_raw,
                      "name": capital(record_raw) or capital(other_raw),
                      "turn_start": i == 0 or turn[i - 1] != turn[i],
                      "n_record": sum(v == "record" for v in wrote.values()),
                      "n_other": sum(v == "other" for v in wrote.values()),
                      "n_engines": n, **{f"wrote_{e}": wrote[e] for e in names}})

    # The pool for the judge's controls: every transcript wrote the same word, and that word
    # has some sound-alike. Which pairs are used is decided when the controls are drawn.
    agreed = []
    if N:
        all_ok = np.ones(N, bool)
        for e in names:
            all_ok &= ~wrong[e]
        for i in np.flatnonzero(all_ok):
            if says(tokens[i]):
                agreed.append((tokens[i], int(i)))
    return {"runs": runs, "overlap": overlap, "speakers": speakers, "sound": sound,
            "agreed": [{**base, "word": w, "pos": i} for w, i in agreed], "words": N}


# ---------------------------------------------------------------- running it

def extract(half: str, workers: int) -> None:
    chosen = halves()
    want = set(map(tuple, chosen[chosen.half == half][["corpus", "recording"]].values))
    jobs = [j for c in lineup.PARTS for j in lineup.recordings(c) if (c, j["docket"]) in want]
    print(f"{half}: {len(jobs)} recordings", flush=True)
    started = time.monotonic()
    got = defaultdict(list)
    words = 0
    with ProcessPoolExecutor(workers) as pool:
        for k, res in enumerate(pool.map(one, jobs, chunksize=4), 1):
            words += res.pop("words")
            for name, rows in res.items():
                got[name] += rows
            if k % 50 == 0:
                print(f"  {k}/{len(jobs)}  {(time.monotonic() - started) / 60:.1f} min", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(got["runs"]).to_csv(OUT / f"runs-{half}.csv.gz", index=False)
    pd.DataFrame(got["overlap"]).to_csv(OUT / f"overlap-{half}.csv", index=False)
    pd.DataFrame(got["speakers"]).to_csv(OUT / f"speakers-{half}.csv", index=False)
    pd.DataFrame(got["sound"]).to_csv(OUT / f"soundalike-{half}.csv", index=False)
    if half == "explore":
        # Only the words that are the partner of a disputed sound-alike pair are worth keeping.
        sound = pd.DataFrame(got["sound"])
        pair_words = set(sound.record_word) | set(sound.other_word)
        agreed = pd.DataFrame(got["agreed"])
        agreed[agreed.word.isin(pair_words)].to_csv(OUT / f"agreed-{half}.csv.gz", index=False)
    print(f"{half}: {words:,} record words, {len(got['runs']):,} runs, "
          f"{len(got['sound']):,} sound-alike spots, {(time.monotonic() - started) / 60:.1f} min")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["halves", "extract"])
    ap.add_argument("half", nargs="?", choices=["explore", "confirm"])
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    if args.what == "halves":
        print(halves().groupby(["corpus", "half"]).size().unstack())
        return 0
    if not args.half:
        ap.error("extract needs a half")
    extract(args.half, args.workers)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
