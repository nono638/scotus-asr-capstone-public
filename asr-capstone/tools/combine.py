"""Hypotheses 8 to 13: several engines combined, and what their disagreement shows.

The plan is hypothesis-tests.md, "Hypotheses 8 to 13" (written 2 Dec 2026, before this ran).
This tool only lays the transcripts side by side and counts; the tests are in
tools/combine_tests.py and the notebooks, which read what it writes.

Slots
-----
Qwen3 is the pivot: the transcript the others are laid against (crowd.columns). Nothing in
the laying-out reads the record.

  word slot   one of Qwen3's words, with what each other engine wrote at that place
  gap slot    a place between two of Qwen3's words where another engine wrote something

The pattern at a slot is four characters, one per engine in the order Qwen3, Whisper,
Parakeet, Nemotron. Engines that wrote the identical thing share a letter, given out in that
order, and "-" means the engine wrote nothing. "AAAA": all four agree. "ABBB": the other
three agree against Qwen3. "A-A-": Whisper and Nemotron wrote nothing where Qwen3 and
Parakeet wrote the same word. "-AA-": Whisper and Parakeet added the same words in a gap.

The trust table
---------------
For each pattern, which group's words to take. It keeps Qwen3's (letter A at a word slot,
"-" at a gap) unless the pattern has at least 500 slots from at least 20 explore-half
recordings and another group matched the record more often than Qwen3's group in at least
97.5% of 2,000 resamplings of recordings. Learned on the explore half only, one table per
data set. Applying it reads the engines' words only.

What is written into findings/combine/
--------------------------------------
  patterns-explore.csv     per recording and pattern: slots, and how often each group
                           matched the record (the explore half only; the table's input)
  table-<data set>.csv     the trust table
  lines.csv                hypothesis 9's line per data set, fitted on the explore half
                           (and 9b's, on the slots at least two engines dispute)
  recordings-<half>.csv    per recording: errors of Qwen3, the combination, the plain vote
                           and the ceiling; the flags' work and catch (hypotheses 8 to 10)
  wordlist-<half>.csv      per recording and engine: one-for-one wrong words, and how many
                           are a pair repeated 3+ times (hypothesis 12)
  pairs-<half>.csv         Qwen3's repeated pairs themselves, to show

    python tools/combine.py patterns           # the explore half only
    python tools/combine.py table
    python tools/combine.py apply explore
    python tools/combine.py line
    python tools/combine.py apply confirm      # once, after the code and table are committed
    python tools/combine.py apply ot2018       # once, after the term is transcribed
"""
from __future__ import annotations

import os

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"       # processor only

import argparse
import json
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crowd  # noqa: E402
import lineup  # noqa: E402

OUT = lineup.FINDINGS / "combine"
HALVES = lineup.FINDINGS / "human-value" / "halves.csv"
SEED = 1201
PIVOT = "Qwen3"
ENGINES = [PIVOT, "Whisper", "Parakeet", "Nemotron"]      # the four every data set has
LETTERS = "ABCD"
NONE = "-"
NOTHING = crowd.NOTHING
KEEP = {"word": "A", "gap": NONE}       # Qwen3's own group at each kind of slot
MIN_SLOTS, MIN_RECORDINGS, SURE, BOOT = 500, 20, 0.975, 2000
REPEATS = 3                             # hypothesis 12: a pair this many times in a recording

#: October Term 2018, transcribed after the table was committed. Not in lineup.PARTS, so
#: the site's numbers and the halves do not move. The runs are named when they exist.
OT2018_RUNS = {"Qwen3": "run-scotus-ot2018-qwen3-reread", "Whisper": "run-scotus-ot2018-whisper-w1",
               "Parakeet": "run-scotus-ot2018-parakeet-guarded",
               "Nemotron": "run-scotus-ot2018-nemotron-3300s-fallback"}


# ---------------------------------------------------------------- slots and patterns

def pattern(contents: list[str]) -> tuple[str, dict[str, str]]:
    """The pattern of who wrote the same thing, and what each group wrote.

    contents is in the order of ENGINES. Returns ("ABB-", {"A": ..., "B": ..., "-": ""}).
    """
    letter: dict[str, str] = {}
    key = []
    for text in contents:
        if text == NOTHING:
            key.append(NONE)
        else:
            if text not in letter:
                letter[text] = LETTERS[len(letter)]
            key.append(letter[text])
    wrote = {v: k for k, v in letter.items()}
    wrote[NONE] = NOTHING
    return "".join(key), wrote


def slots(tokens: dict[str, list[str]]):
    """Every slot in the order of the transcript: (kind, place, what each engine wrote)."""
    names, candidates, gaps = crowd.columns({e: tokens[e] for e in ENGINES}, PIVOT)
    assert names == ENGINES
    for i in range(len(candidates) + 1):
        if gaps[i]:
            yield "gap", i, [gaps[i].get(e, NOTHING) for e in ENGINES]
        if i < len(candidates):
            yield "word", i, candidates[i]


def labels(alignment) -> tuple[list[str], dict[int, str]]:
    """What the record has at each of Qwen3's slots, from Qwen3's own line-up against it.

    word[j]: the record's word at Qwen3's word j, or NOTHING where Qwen3 added a word.
    gap[g]: the record's words Qwen3 left out just before its word g.
    """
    ref = alignment.reference.tokens
    word = [NOTHING] * len(alignment.hypothesis.tokens)
    gap: dict[int, str] = {}
    for c in alignment.chunks:
        if c.kind in ("equal", "substitute"):
            for k in range(c.hyp_end - c.hyp_start):
                word[c.hyp_start + k] = ref[c.ref_start + k]
        elif c.kind == "delete":
            left_out = " ".join(ref[c.ref_start:c.ref_end])
            gap[c.hyp_start] = f"{gap[c.hyp_start]} {left_out}" if c.hyp_start in gap else left_out
    return word, gap


def four(job: dict) -> tuple[dict, dict[str, list[str]], list[str]]:
    """One recording's line-ups, the four engines' words and the record's."""
    lined = lineup.load(job)
    tokens = {e: lined[e][2].hypothesis.tokens for e in ENGINES}
    return lined, tokens, lined[PIVOT][2].reference.tokens


# ---------------------------------------------------------------- the explore half: who was right

def count_patterns(job: dict) -> list[dict]:
    """Per pattern in one recording: its slots, and how often each group matched the record."""
    lined, tokens, _ = four(job)
    word, gap = labels(lined[PIVOT][2])
    seen: Counter = Counter()
    right: Counter = Counter()
    for kind, i, contents in slots(tokens):
        key, wrote = pattern(contents)
        truth = word[i] if kind == "word" else gap.get(i, NOTHING)
        seen[kind, key] += 1
        for group in set(key):
            if wrote[group] == truth:
                right[kind, key, group] += 1
    return [{"corpus": job["corpus"], "part": job["term"], "recording": job["docket"],
             "kind": kind, "pattern": key, "slots": n,
             **{f"right_{g}": right[kind, key, g] for g in LETTERS},
             "right_none": right[kind, key, NONE]}
            for (kind, key), n in seen.items()]


def learn_table(counts: pd.DataFrame) -> pd.DataFrame:
    """The trust table for one data set, from its explore-half counts."""
    recordings = sorted(counts.recording.unique())
    place = {r: k for k, r in enumerate(recordings)}
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, len(recordings), size=(BOOT, len(recordings)))
    rows = []
    for (kind, key), cell in counts.groupby(["kind", "pattern"]):
        keep = KEEP[kind]
        column = {g: f"right_{g}" for g in LETTERS} | {NONE: "right_none"}
        totals = {g: int(cell[column[g]].sum()) for g in set(key)}
        others = {g: n for g, n in totals.items() if g != keep}
        row = {"kind": kind, "pattern": key, "slots": int(cell.slots.sum()),
               "recordings": cell.recording.nunique(), "right_qwen3": totals.get(keep, 0),
               "best_other": "", "right_other": 0, "sure": np.nan, "take": keep}
        if others:
            other = max(sorted(others), key=others.get)
            row["best_other"], row["right_other"] = other, others[other]
            if (row["slots"] >= MIN_SLOTS and row["recordings"] >= MIN_RECORDINGS
                    and others[other] > totals.get(keep, 0)):
                a = np.zeros(len(recordings))
                q = np.zeros(len(recordings))
                for r, x, y in zip(cell.recording, cell[column[other]], cell[column[keep]]):
                    a[place[r]] += x
                    q[place[r]] += y
                row["sure"] = float((a[draws].sum(axis=1) > q[draws].sum(axis=1)).mean())
                if row["sure"] >= SURE:
                    row["take"] = other
        rows.append(row)
    return pd.DataFrame(rows).sort_values(["kind", "slots"], ascending=[False, False])


def read_table(corpus: str) -> dict[tuple[str, str], str]:
    table = pd.read_csv(OUT / f"table-{corpus}.csv", dtype=str, keep_default_na=False)
    return {(k, p): t for k, p, t in zip(table.kind, table.pattern, table["take"]) if t != KEEP[k]}


# ---------------------------------------------------------------- applying the table

def combine(tokens: dict[str, list[str]], table: dict[tuple[str, str], str]) -> tuple[list[str], int]:
    """The combined transcript, from the engines' words and the table alone.

    Returns the words and how many slots the table changed from Qwen3's.
    """
    out: list[str] = []
    changed = 0
    for kind, _, contents in slots(tokens):
        key, wrote = pattern(contents)
        take = table.get((kind, key), KEEP[kind])
        changed += take != KEEP[kind]
        out.extend(wrote[take].split())
    return out, changed


def measure(job: dict, table: dict[tuple[str, str], str]) -> dict:
    """Everything hypotheses 8 to 10 and 12 need from one recording."""
    lined, tokens, ref = four(job)
    base = {"corpus": job["corpus"], "part": job["term"], "recording": job["docket"]}
    word, gap = labels(lined[PIVOT][2])

    combined, changed = combine(tokens, table)
    ceiling: list[str] = []
    n = Counter()
    for kind, i, contents in slots(tokens):
        disputing = sum(c != contents[0] for c in contents[1:])
        truth = word[i] if kind == "word" else gap.get(i, NOTHING)
        # The ceiling: the record's words wherever some engine wrote exactly them.
        ceiling.extend((truth if truth in contents else contents[0]).split())
        if kind == "word":
            wrong = truth != contents[0]
            n["flag_any"] += disputing >= 1
            n["flag_two"] += disputing >= 2
            n["errors"] += wrong
            n["caught_any"] += wrong and disputing >= 1
            n["caught_two"] += wrong and disputing >= 2
        else:
            n["gaps_any"] += 1
            n["gaps_two"] += disputing >= 2
            left_out = len(truth.split())
            n["caught_any"] += left_out
            n["caught_two"] += left_out * (disputing >= 2)
    n["errors"] += sum(len(text.split()) for text in gap.values())

    row = {**base, "words": len(ref), "qwen3_words": len(tokens[PIVOT]), "changed": changed}
    for name, written in [("qwen3", tokens[PIVOT]), ("combined", combined),
                          ("vote", crowd.vote(tokens, PIVOT)), ("ceiling", ceiling)]:
        s, d, i, _ = crowd.score_tokens(ref, written)
        row |= {f"{name}_wrong": s, f"{name}_left_out": d, f"{name}_added": i}
    row |= {k: int(n[k]) for k in ["flag_any", "flag_two", "gaps_any", "gaps_two", "errors",
                                   "caught_any", "caught_two"]}

    # Hypothesis 12: one-for-one wrong words, and the pairs that repeat.
    reference_words = lined[PIVOT][1]
    names_possible = crowd.can_spot_names(reference_words)
    lower_words = {w.strip(".,?!;:-'\"") for w in reference_words if w.islower()}
    wordlist, pairs = [], []
    for e in ENGINES:
        al = lined[e][2]
        swaps: Counter = Counter()
        for c in al.chunks:
            if c.kind == "substitute":
                for k in range(c.ref_end - c.ref_start):
                    original = reference_words[al.reference.source_index[c.ref_start + k]]
                    name = names_possible and crowd.looks_like_a_name(original, lower_words)
                    swaps[al.reference.tokens[c.ref_start + k], al.hypothesis.tokens[c.hyp_start + k],
                          bool(name)] += 1
        for name in (False, True):
            mine = {p: t for p, t in swaps.items() if p[2] == name}
            wordlist.append({**base, "engine": e, "name": name, "names_possible": names_possible,
                             "swaps": sum(mine.values()),
                             "repeated": sum(t for t in mine.values() if t >= REPEATS)})
        if e == PIVOT:
            pairs = [{**base, "record": r, "written": w, "name": name, "times": t}
                     for (r, w, name), t in swaps.items() if t >= REPEATS]
    return {"recordings": [row], "wordlist": wordlist, "pairs": pairs}


# ---------------------------------------------------------------- running it

def jobs_for(half: str) -> list[dict]:
    if half == "ot2018":
        root = lineup.scotus_root()
        models = [lineup.model_run(e, root / "runs" / OT2018_RUNS[e]) for e in ENGINES]
        have = set.intersection(*(m.recordings() for m in models))
        manifest = json.loads((root / "cases" / "manifest.json").read_text(encoding="utf-8"))
        return [{"corpus": "scotus", "term": "OT2018", "docket": e["case_id"], "models": models,
                 "not_cached": True}
                for e in sorted(manifest, key=lambda e: e["case_id"])
                if f"OT{e['term']}" == "OT2018" and e["case_id"] in have]
    chosen = pd.read_csv(HALVES, dtype=str)
    want = set(map(tuple, chosen[chosen.half == half][["corpus", "recording"]].values))
    return [j for c in lineup.PARTS for j in lineup.recordings(c) if (c, j["docket"]) in want]


def measure_with(tables: dict, job: dict) -> dict:
    return measure(job, tables[job["corpus"]])


def run(function, jobs: list[dict], workers: int) -> list:
    started = time.monotonic()
    got = []
    with ProcessPoolExecutor(workers) as pool:
        for k, res in enumerate(pool.map(function, jobs, chunksize=4), 1):
            got.append(res)
            if k % 100 == 0:
                print(f"  {k}/{len(jobs)}  {(time.monotonic() - started) / 60:.1f} min", flush=True)
    return got


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["patterns", "table", "apply", "line"])
    ap.add_argument("half", nargs="?", choices=["explore", "confirm", "ot2018"])
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    if args.what == "patterns":
        jobs = jobs_for("explore")
        print(f"explore: {len(jobs)} recordings", flush=True)
        rows = [r for part in run(count_patterns, jobs, args.workers) for r in part]
        pd.DataFrame(rows).to_csv(OUT / "patterns-explore.csv", index=False)
        print(f"{sum(r['slots'] for r in rows):,} slots")
    elif args.what == "table":
        counts = pd.read_csv(OUT / "patterns-explore.csv", dtype={"recording": str, "pattern": str},
                             keep_default_na=False)
        for corpus, mine in counts.groupby("corpus"):
            table = learn_table(mine)
            table.to_csv(OUT / f"table-{corpus}.csv", index=False)
            changed = table[table["take"] != table.kind.map(KEEP)]
            print(f"{corpus}: {len(table)} patterns, {len(changed)} overrule Qwen3")
            print(changed.to_string(index=False))
    elif args.what == "line":
        # "any": slots at least one other engine disputes (hypothesis 9, as planned).
        # "two": slots at least two dispute (hypothesis 9b, added after the confirm half
        # and before OT2018 was transcribed; tested on OT2018 only).
        r = pd.read_csv(OUT / "recordings-explore.csv", dtype={"recording": str})
        y = 100 * (r.qwen3_wrong + r.qwen3_left_out + r.qwen3_added) / r.words
        rows = []
        for flag in ("any", "two"):
            x = (r[f"flag_{flag}"] + r[f"gaps_{flag}"]) / r.qwen3_words
            for corpus in r.corpus.unique():
                m = r.corpus == corpus
                b, a = np.polyfit(x[m], y[m], 1)
                rows.append({"flag": flag, "corpus": corpus, "a": a, "b": b,
                             "mean_error_rate": y[m].mean(), "recordings": int(m.sum())})
        pd.DataFrame(rows).to_csv(OUT / "lines.csv", index=False)
        print(pd.DataFrame(rows).to_string(index=False))
    else:
        if not args.half:
            ap.error("apply needs a half")
        jobs = jobs_for(args.half)
        tables = {c: read_table(c) for c in {j["corpus"] for j in jobs}}
        print(f"{args.half}: {len(jobs)} recordings", flush=True)
        got = defaultdict(list)
        for res in run(partial(measure_with, tables), jobs, args.workers):
            for name, rows in res.items():
                got[name] += rows
        for name in ["recordings", "wordlist", "pairs"]:
            pd.DataFrame(got[name]).to_csv(OUT / f"{name}-{args.half}.csv", index=False)
        print(f"{args.half}: wrote {len(got['recordings'])} recordings")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
