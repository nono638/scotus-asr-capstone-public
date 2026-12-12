"""Is an engine better on a short clip than on the long piece it was given, away from the error?

The integrity check (integrity_check.py) found many Nemotron errors gone when the same
audio was decoded as a 60-second clip. That could mean Nemotron is better on short input,
or only that each decode makes different mistakes (old ones vanish, new ones appear). This
tells the two apart: in each clip, away from the sampled error (which was picked because
the line-up transcript got it wrong), it scores the line-up transcript and the clip's
transcript against the same stretch of the record with the study's own normalisation.

    python tools/integrity_context.py --engine Nemotron

Writes findings/integrity/context-<engine>.csv (one row per clip) and prints the totals.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import integrity_check as ic  # noqa: E402
import lineup  # noqa: E402
from scotus_asr.scoring.align import align_words  # noqa: E402
from scotus_asr.scoring.normalize import normalize_tokens  # noqa: E402

EDGE = 8.0   # seconds trimmed from each end of a clip (words cut in half, no run-up)
AROUND = 3.0  # seconds left out either side of the sampled error


def norm(words: list[str]) -> list[str]:
    return normalize_tokens(words, "standard", harmonise=True).tokens if words else []


def distance(a: list[str], b: list[str]) -> int:
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def scored_errors(ref: list[str], hyp: list[str], scored: set[int]) -> tuple[int, int]:
    """(record tokens, errors) counted only where the record's word index is in `scored`."""
    al = align_words(ref, hyp, "standard", harmonise=True)
    src = al.reference.source_index
    n = sum(1 for k in range(len(src)) if src[k] in scored)
    errors = 0
    for ch in al.chunks:
        if ch.kind == "equal":
            continue
        k = min(ch.ref_start, len(src) - 1)
        if k >= 0 and src[k] in scored:
            errors += max(ch.ref_end - ch.ref_start, ch.hyp_end - ch.hyp_start)
    return n, errors


def clip_words(engine: str, case: str, clip: str, lo: float) -> list[tuple[float, str]] | None:
    if engine == "Nemotron":
        path = next((ic.NEMOTRON_RUN / "asr").glob(f"{case}-{clip}.*.json"), None)
        if path is None:
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return [(lo + float(w["start"]), w["text"]) for s in data["segments"]
                for w in s.get("words", []) if w.get("start") is not None]
    return None  # the laptop engines' decodes keep text only (see integrity_check.decode)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--engine", default="Nemotron")
    a = p.parse_args()
    sample = pd.read_csv(ic.SAMPLE, dtype=str, keep_default_na=False)
    sample = sample[sample.engine == a.engine]
    bounds = json.loads((ic.NEMOTRON_RUN / "clip-bounds.json").read_text(encoding="utf-8"))
    rows, cache = [], {}
    for c in sample.itertuples():
        key = (c.corpus, c.recording)
        if key not in cache:
            job = ic.jobs_of(c.corpus)[c.recording]
            lined = lineup.load(job)
            ref = lined[a.engine][1]
            cache = {key: (ref, lineup.reference_times(lined),
                           [(w.start, w.text) for w in lined[a.engine][3] if w.start is not None])}
        ref, rtimes, saved = cache[key]
        s, e = float(c.start), float(c.end)
        for clip in ("a", "b"):
            lo, hi = bounds[f"{c.case}-{clip}"]
            new = clip_words(a.engine, c.case, clip, lo)
            if new is None:
                continue
            # The record's words a little wider than the clip; each whole transcript is
            # lined up against them, and errors are counted only where the record's word
            # falls inside the clip (less EDGE) and away from the sampled error. So no
            # transcript's own word times decide what is counted.
            idx = [i for i, t in enumerate(rtimes) if lo - 2 <= t < hi + 2]
            if not idx:
                continue
            i0, i1 = idx[0], idx[-1] + 1
            scored = {i - i0 for i in range(i0, i1)
                      if lo + EDGE <= rtimes[i] < hi - EDGE and not (s - AROUND <= rtimes[i] < e + AROUND)}
            old = [w for t, w in saved if lo - 30 <= t < hi + 30]  # wide: alignment, not times, decides
            r_n, old_err = scored_errors(ref[i0:i1], old, scored)
            _, new_err = scored_errors(ref[i0:i1], [w for _, w in new], scored)
            rows.append({"case": c.case, "clip": clip, "corpus": c.corpus, "kind": c.kind,
                         "record_words": r_n, "lineup_errors": old_err, "clip_errors": new_err})
    out = pd.DataFrame(rows)
    out.to_csv(ic.OUT / f"context-{a.engine.lower()}.csv", index=False)
    out = out[out.record_words >= 20]
    print(f"{len(out)} clips with at least 20 record words away from the error\n")
    g = out.groupby("corpus")[["record_words", "lineup_errors", "clip_errors"]].sum()
    g.loc["All"] = g.sum()
    g["lineup_rate"] = (g.lineup_errors / g.record_words).round(3)
    g["clip_rate"] = (g.clip_errors / g.record_words).round(3)
    print(g.to_string())
    better = (out.clip_errors < out.lineup_errors).sum()
    worse = (out.clip_errors > out.lineup_errors).sum()
    print(f"\nclip better in {better} windows, worse in {worse}, equal in {len(out) - better - worse}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
