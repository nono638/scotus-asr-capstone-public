"""How far each engine's word times sit from where the words were said, recording by recording.

Started on 11 November 2026: while measuring the set-aside fix, Nemotron's words near EdAcc's
set-aside lines sat a median 6.3 s away, against 0.1-2 s for the other engines. Word times
feed the card clips, the stretch of audio the judges get, and the set-aside matching, so a
shift matters. Two checks, both on words an engine got right (lined up equal with the
reference, benchmark rule, from the saved line-ups in findings/failures/cache/):

- **Against the other engines.** For each reference word that at least two other engines
  also got right, this engine's start time minus the median of theirs.
- **Against the reference.** CORAAL and EdAcc give each reference line a start and end time
  (the Supreme Court record has none; Earnings-22 has none). How often the engine's word
  midpoint falls more than 1 s outside its own line, and by how much.

    python tools/check_word_times.py                 # every data set
    python tools/check_word_times.py edacc coraal    # some

Writes findings/word-times/per-recording.csv (one row per data set, recording and engine:
words checked, median and 90th-percentile offset against the others, the median offset in
each tenth of the recording, and the share outside their own line) and prints a summary.
"""

from __future__ import annotations

import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))

import lineup  # noqa: E402

OUT = CAPSTONE / "findings" / "word-times"
CORPORA = ["edacc", "coraal", "earnings22", "scotus"]
#: How far outside its own reference line a word may sit before it counts as outside.
LINE_SLACK = 1.0


def one(job: dict) -> list[dict]:
    lined = lineup.load(job)
    names = list(lined)
    transcript, reference_words = lined[names[0]][0], lined[names[0]][1]
    turn_of = lineup.word_turns(transcript)
    turns = transcript.turns
    # starts[name][raw reference word index] = (start, end) of the engine word matched to it
    starts: dict[str, dict[int, tuple[float, float]]] = {}
    for name in names:
        _, _, alignment, words = lined[name]
        rs, hs = alignment.reference.source_index, alignment.hypothesis.source_index
        got = {}
        for c in alignment.chunks:
            if c.kind != "equal":
                continue
            for i, j in zip(range(c.ref_start, c.ref_end), range(c.hyp_start, c.hyp_end)):
                w = words[hs[j]]
                if w.start is not None and rs[i] not in got:
                    got[rs[i]] = (w.start, w.end if w.end is not None else w.start)
        starts[name] = got
    length = max((t for got in starts.values() for t, _ in got.values()), default=1.0) or 1.0
    rows = []
    for name in names:
        offsets, tenths = [], [[] for _ in range(10)]
        outside, outside_by, timed = 0, [], 0
        for i, (start, end) in starts[name].items():
            others = [starts[o][i][0] for o in names if o != name and i in starts[o]]
            if len(others) >= 2:
                off = start - statistics.median(others)
                offsets.append(off)
                tenths[min(9, int(10 * start / length))].append(off)
            turn = turns[turn_of[i]] if i < len(turn_of) else None
            if turn is not None and turn.start is not None and turn.end is not None:
                timed += 1
                mid = (start + end) / 2
                gap = max(turn.start - mid, mid - turn.end, 0.0)
                if gap > LINE_SLACK:
                    outside += 1
                    outside_by.append(gap)
        row = {"corpus": job["corpus"], "recording": job["docket"], "engine": name,
               "words": len(offsets),
               "median_offset": round(statistics.median(offsets), 3) if offsets else None,
               "p90_abs_offset": round(sorted(abs(o) for o in offsets)[int(0.9 * (len(offsets) - 1))], 3) if offsets else None,
               "share_over_1s": round(sum(abs(o) > 1 for o in offsets) / len(offsets), 4) if offsets else None,
               "lines_timed_words": timed,
               "share_outside_line": round(outside / timed, 4) if timed else None,
               "median_outside_by": round(statistics.median(outside_by), 2) if outside_by else None}
        for k, t in enumerate(tenths):
            row[f"tenth_{k + 1}"] = round(statistics.median(t), 2) if t else None
        rows.append(row)
    return rows


def main() -> int:
    corpora = sys.argv[1:] or CORPORA
    jobs = [job for corpus in corpora for job in lineup.recordings(corpus)]
    with ProcessPoolExecutor(12) as pool:
        rows = [r for got in pool.map(one, jobs, chunksize=2) for r in got]
    t = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    t.to_csv(OUT / "per-recording.csv", index=False)
    pd.set_option("display.width", 200)
    summary = t.groupby(["corpus", "engine"], sort=False).agg(
        recordings=("recording", "size"), words=("words", "sum"),
        median_of_medians=("median_offset", "median"),
        worst_recording=("median_offset", lambda s: s.loc[s.abs().idxmax()] if s.notna().any() else None),
        recordings_off_over_1s=("median_offset", lambda s: int((s.abs() > 1).sum())),
        share_outside_line=("share_outside_line", "median"))
    print(summary.to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
