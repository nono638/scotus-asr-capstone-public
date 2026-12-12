"""Does an engine make more errors next to the places where we join its pieces of audio?

Written on 12 November 2026 for the audit (findings/audit/). The card fact-check found two
cards whose "deleted" word sat exactly on a join: Canary's "this is [not] for me" at 548.0 s
and Granite's "I really [don't remember]" at 1564.0 s in EdAcc. A word lost at a join is our
stitching, not the engine's hearing. This counts how often that happens.

Every reference token gets a time from the engine's own words around it in the line-up
(tools/lineup.py). Tokens are sorted by how far they are from the engine's nearest join
(tools/piece_map.py), and for each distance band the tool counts the reference tokens, the
ones the engine left out (deletions), the ones it changed (substitutions) and the words it
added (insertions).

Whisper has no joins of ours, so it is measured at Parakeet's joins, as a control: any
rise there is the audio (a pause, a change of speaker), not a join.

A placebo, added 13 November 2026: every count is made again at fake joins, each real one
moved by half the usual gap between joins, where nothing is stitched. A deletion's gap
covers a stretch of time, so any point in time, join or not, catches more deletions than
words do; long deletions almost always cover one of Canary's joins, which come every 32 s.
Without the placebo that read as a join loss: on 12 November this tool said the old join
cost Canary about 0.48 points of EdAcc word error rate and Granite 0.42, but decoding again
with the text join (asr/stitch.py) gained 0.21 and 0.16. Only the gap between the real
and placebo columns is the join's doing. With the text join it is about zero.

    python tools/check_join_errors.py     # writes findings/audit/join-errors.csv
"""

from __future__ import annotations

import bisect
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))

import lineup  # noqa: E402
import piece_map  # noqa: E402

OUT = CAPSTONE / "findings" / "audit" / "join-errors.csv"
CORPORA = ["scotus", "edacc", "coraal", "earnings22"]
BANDS = [(0.5, "under 0.5 s"), (1.5, "0.5 to 1.5 s"), (4.0, "1.5 to 4 s"), (1e9, "over 4 s")]


def band(distance: float) -> str:
    return next(name for limit, name in BANDS if distance < limit)


def placebo(joins: list[float]) -> list[float]:
    """Fake joins: each real one moved by half the usual gap between joins."""
    if len(joins) < 2:
        return []
    gaps = sorted(b - a for a, b in zip(joins, joins[1:]))
    half = gaps[len(gaps) // 2] / 2
    return [t + half for t in joins]


def one(job: dict) -> Counter:
    lined = lineup.load(job)
    seconds = max((lined[e][3][-1].end or 0.0) for e in lined if lined[e][3])
    joins_of = {m.name: sorted(t for t, _ in piece_map.joins(m, job["docket"], seconds)) for m in job["models"]}
    counts: Counter = Counter()
    for name, (_, _, alignment, words) in lined.items():
        real = joins_of.get(name) or joins_of.get("Parakeet") or []
        if not real or not words:
            continue
        for which, joins in (("real", real), ("placebo", placebo(real))):
            if joins:
                count(counts, job["corpus"], name, which, joins, alignment, words)
    return counts


def count(counts: Counter, corpus: str, name: str, which: str, joins: list[float], alignment, words) -> None:
    """Add one engine's reference words, deletions, changes and additions by distance to `joins`."""
    source = alignment.hypothesis.source_index
    time_at = lambda h: words[source[min(max(h, 0), len(source) - 1)]].start if source else None
    for c in alignment.chunks:
        t = time_at(c.hyp_start if c.kind != "delete" else c.hyp_start - 1)
        if t is None:
            continue
        if c.kind == "delete":   # the gap the words fell into: from the word before to the word after
            t2 = time_at(c.hyp_start)
            lo, hi = min(t, t2), max(t, t2)
            i = bisect.bisect_left(joins, lo)
            distance = 0.0 if i < len(joins) and joins[i] <= hi else min(
                abs(j - x) for j in joins[max(i - 1, 0):i + 1] for x in (lo, hi))
        else:
            i = bisect.bisect_left(joins, t)
            distance = min(abs(j - t) for j in joins[max(i - 1, 0):i + 1])
        key = (corpus, name, which, band(distance))
        counts[(*key, "reference")] += c.ref_end - c.ref_start
        if c.kind == "delete":
            counts[(*key, "deleted")] += c.ref_end - c.ref_start
            counts[(*key, "deletions")] += 1
        elif c.kind == "substitute":
            counts[(*key, "changed")] += c.ref_end - c.ref_start
        elif c.kind == "insert":
            counts[(*key, "added")] += c.hyp_end - c.hyp_start


def main() -> int:
    jobs = [j for c in (sys.argv[1:] or CORPORA) for j in lineup.recordings(c)]
    total: Counter = Counter()
    with ProcessPoolExecutor(8) as pool:
        for got in pool.map(one, jobs, chunksize=4):
            total.update(got)
    rows = {}
    for (corpus, engine, which, where, what), n in total.items():
        rows.setdefault((corpus, engine, which, where), {})[what] = n
    t = pd.DataFrame([{"corpus": c, "engine": e, "joins": j, "from_join": w, **v}
                      for (c, e, j, w), v in rows.items()]).fillna(0)
    order = {name: n for n, (_, name) in enumerate(BANDS)}
    t = t.sort_values(["corpus", "engine", "joins", "from_join"],
                      key=lambda s: s.map(order) if s.name == "from_join" else s)
    for what in ("deleted", "changed", "added"):
        t[f"{what}_per_100"] = (100 * t[what] / t.reference).round(2)
    t.to_csv(OUT, index=False)
    for what in ("deleted", "added"):
        print(f"{what} per 100 reference words, at the real joins and at the placebo joins:")
        print(t.pivot(index=["corpus", "engine", "joins"], columns="from_join",
                      values=f"{what}_per_100")[[n for _, n in BANDS]].to_string())
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
