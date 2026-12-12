"""Pieces of audio where an engine wrote far fewer words than the other engines did.

Written on 12 November 2026 for the audit of left-out speech (findings/audit/). The
pipeline tries a piece again only when it comes back in a loop or completely empty
(asr/base.py, decode_with_fallback). A piece that stops early, say 100 words for 280 s of
talk, passes every check. Nobody had looked for those across all runs.

For each engine and each of its pieces (tools/piece_map.py gives the joins), from the saved
transcripts only:

- `words`: the engine's words that start inside the piece;
- `others`: the middle value of the other engines' word counts over the same seconds;
- `tail_gap`: seconds from the engine's last word in the piece to the piece's end, and
  `others_in_tail`: the other engines' words in that gap.

A piece is `thin` when the others wrote at least MIN_OTHERS words and the engine wrote under
THIN_SHARE of that. It `stopped early` when the tail gap is over TAIL seconds and the others
wrote at least TAIL_WORDS there. Whisper has no pieces of ours, so its row is the whole
recording in 300 s windows, for comparison.

    python tools/check_thin_pieces.py            # writes findings/audit/thin-pieces.csv
"""

from __future__ import annotations

import bisect
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))

import lineup  # noqa: E402
import piece_map  # noqa: E402

OUT = CAPSTONE / "findings" / "audit"
CORPORA = ["scotus", "edacc", "coraal", "earnings22"]
MIN_OTHERS, THIN_SHARE = 40, 0.6
TAIL, TAIL_WORDS = 15.0, 25
WINDOW = 300.0


def one(job: dict) -> list[dict]:
    starts, seconds = {}, 0.0
    for m in job["models"]:
        path = m.run_dir / "asr" / f"{job['docket']}.{m.engine}.json"
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        starts[m.name] = sorted(w["start"] for s in data["segments"] for w in s.get("words", []))
        seconds = max(seconds, float(data.get("audio_seconds") or 0.0))
    count = lambda name, lo, hi: bisect.bisect_left(starts[name], hi) - bisect.bisect_left(starts[name], lo)
    rows = []
    for m in job["models"]:
        if m.name not in starts:
            continue
        joins = [t for t, _ in piece_map.joins(m, job["docket"], seconds)]
        if not joins:   # Whisper: plain windows, for comparison
            joins = [k * WINDOW for k in range(1, int(seconds // WINDOW) + 1)]
        edges = [0.0] + [t for t in joins if 0 < t < seconds] + [seconds]
        for k in range(len(edges) - 1):
            lo, hi = edges[k], edges[k + 1]
            if hi - lo < 20:
                continue
            others = sorted(count(o, lo, hi) for o in starts if o != m.name)
            if not others:
                continue
            mid = others[len(others) // 2]
            words = count(m.name, lo, hi)
            i = bisect.bisect_left(starts[m.name], hi)
            last = starts[m.name][i - 1] if i > 0 and starts[m.name][i - 1] >= lo else lo
            tail = sorted(count(o, last + 1, hi) for o in starts if o != m.name)
            in_tail = tail[len(tail) // 2]
            thin = mid >= MIN_OTHERS and words < THIN_SHARE * mid
            early = hi - last > TAIL and in_tail >= TAIL_WORDS
            if thin or early:
                rows.append({"corpus": job["corpus"], "recording": job["docket"], "engine": m.name,
                             "piece": k, "start": round(lo, 1), "end": round(hi, 1), "words": words,
                             "others": mid, "tail_gap": round(hi - last, 1), "others_in_tail": in_tail,
                             "thin": thin, "stopped_early": early})
    return rows + [{"corpus": job["corpus"], "recording": job["docket"], "engine": m.name, "piece": -1,
                    "pieces": len(piece_map.joins(m, job["docket"], seconds)) + 1} for m in job["models"]
                   if m.name in starts]


def main() -> int:
    jobs = [j for c in (sys.argv[1:] or CORPORA) for j in lineup.recordings(c)]
    with ProcessPoolExecutor(6) as pool:
        rows = [r for got in pool.map(one, jobs, chunksize=4) for r in got]
    t = pd.DataFrame(rows)
    totals = t[t.piece == -1].groupby(["corpus", "engine"]).pieces.sum()
    found = t[t.piece >= 0].drop(columns="pieces")
    OUT.mkdir(parents=True, exist_ok=True)
    found.to_csv(OUT / "thin-pieces.csv", index=False)
    summary = pd.DataFrame({"pieces": totals,
                            "thin": found[found.thin].groupby(["corpus", "engine"]).size(),
                            "stopped_early": found[found.stopped_early].groupby(["corpus", "engine"]).size(),
                            "words_short": found.assign(short=(found.others - found.words).clip(lower=0))
                            .groupby(["corpus", "engine"]).short.sum()}).fillna(0).astype(int)
    print(summary.to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
