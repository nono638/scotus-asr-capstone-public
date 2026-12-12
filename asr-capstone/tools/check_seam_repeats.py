"""Words written twice at a join between pieces, and word times stacked on one instant.

Written on 12 November 2026 for the audit (findings/audit/). Kept words are chosen by their
start times (asr/seams.py, keep_window). When an engine's times inside a piece are wrong, the
words said in the overlap can land on the wrong side of the join and be kept from both
pieces (written twice) or from neither (lost). Qwen3's forced aligner, given 280 s pieces
(its toolkit uses at most 180 s), sometimes puts a hundred words on one instant and squeezes
the rest of the piece.

For every engine and every join (tools/piece_map.py):

- `repeat`: the longest run of words, at least MIN_RUN long, that appears both in the
  LOOK words before the join and in the LOOK words after it, with the copies at most
  NEAR words from the join. Speakers do repeat themselves, so Whisper (no joins of ours;
  plain 300 s marks) is the baseline.
- `stacked`: the most words in the piece before the join that share one start time.

    python tools/check_seam_repeats.py          # after the clean-up; writes findings/audit/seam-repeats.csv
    python tools/check_seam_repeats.py --raw    # the files as written; seam-repeats-raw.csv
"""

from __future__ import annotations

import bisect
import collections
import difflib
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))

import lineup  # noqa: E402
import piece_map  # noqa: E402
from scotus_asr.stages import _load_asr_result  # noqa: E402

OUT = CAPSTONE / "findings" / "audit"
CORPORA = ["scotus", "edacc", "coraal", "earnings22"]
LOOK, MIN_RUN, NEAR = 40, 4, 6
WINDOW = 300.0
#: --raw reads the files as the engines wrote them, before the clean-up in scoring/seams.py.
CLEANED = "--raw" not in sys.argv


def key(text: str) -> str:
    return re.sub(r"[^\w']", "", text.lower())


def one(job: dict) -> list[dict]:
    rows = []
    for m in job["models"]:
        path = m.run_dir / "asr" / f"{job['docket']}.{m.engine}.json"
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if CLEANED:   # as scoring and the line-up read it: scoring/seams.py has removed repeats it found
            words = [(w.start, key(w.text)) for s in _load_asr_result(path).segments for w in s.words]
        else:
            words = [(w["start"], key(w["text"])) for s in data["segments"] for w in s.get("words", [])]
        words = [w for w in words if w[1]]
        starts = [w[0] for w in words]
        seconds = float(data.get("audio_seconds") or 0.0)
        joins = [(t, kind) for t, kind in piece_map.joins(m, job["docket"], seconds)]
        if not joins:
            joins = [(k * WINDOW, "none (baseline)") for k in range(1, int(seconds // WINDOW) + 1)]
        before_edge = 0.0
        for t, kind in sorted(joins):
            i = bisect.bisect_left(starts, t)
            a = [w[1] for w in words[max(0, i - LOOK):i]]
            b = [w[1] for w in words[i:i + LOOK]]
            m_ = difflib.SequenceMatcher(None, a, b, autojunk=False).find_longest_match()
            ok = m_.size >= MIN_RUN and len(a) - (m_.a + m_.size) <= NEAR and m_.b <= NEAR
            lo = bisect.bisect_left(starts, before_edge)
            stack = max(collections.Counter(starts[lo:i]).values(), default=0)
            rows.append({"corpus": job["corpus"], "recording": job["docket"], "engine": m.name,
                         "join": round(t, 1), "kind": kind, "piece_words": i - lo, "stacked": stack,
                         "repeat": m_.size if ok else 0,
                         "repeated": " ".join(a[m_.a:m_.a + m_.size]) if ok else ""})
            before_edge = t
    return rows


def main() -> int:
    jobs = [j for c in ([a for a in sys.argv[1:] if a != "--raw"] or CORPORA) for j in lineup.recordings(c)]
    with ProcessPoolExecutor(6) as pool:
        rows = [r for got in pool.map(one, jobs, chunksize=4) for r in got]
    t = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    t.to_csv(OUT / ("seam-repeats.csv" if CLEANED else "seam-repeats-raw.csv"), index=False)
    g = t.groupby(["corpus", "engine"])
    print(pd.DataFrame({"joins": g.size(), "repeats": g.repeat.apply(lambda s: (s > 0).sum()),
                        "words_twice": g.repeat.sum(),
                        "stacked_20": g.stacked.apply(lambda s: (s >= 20).sum()),
                        "stacked_5": g.stacked.apply(lambda s: (s >= 5).sum())}).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
