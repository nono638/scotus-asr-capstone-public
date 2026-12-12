"""Give one engine's words the times of other engines that wrote the same words.

Written on 12 November 2026. Nemotron's own word times (`ctc_timestamps`) drift on the
55-minute pieces NVIDIA's set-up uses: tools/check_word_times.py found its median word more
than 1 s off in 161 of 258 Supreme Court recordings and 48 of 125 Earnings-22 calls, the
worst by 528 s, with whole five-minute windows holding no words and the next holding twice
too many. Every other engine is within 0.3 s. The text is unaffected, and so are the error
rates, which line up words, not times. But the times decide which piece keeps a word at a
join, where a card's clip is cut, how much text a judge is shown, and what counts as words
written over quiet audio.

So Nemotron's words take their times from the engines whose times can be trusted:

1. Each donor's words are lined up with Nemotron's (difflib, on lower-cased words with
   punctuation removed). Only runs of at least MIN_RUN matching words count, so a stray
   "the" far away cannot anchor anything.
2. A Nemotron word takes the time of the first donor that has it (Parakeet, whose times are
   the model's own, then Whisper, then Qwen3).
3. Anchors that would make time run backwards are dropped (the longest run that never goes
   backwards is kept).
4. Words with no anchor are spread evenly between the anchors either side.

`borrow()` returns the new (start, end) per word and how many were anchored.

    python tools/retime_words.py scotus 17-459     # try it on one recording, print the result
"""

from __future__ import annotations

import bisect
import difflib
import re
import sys

MIN_RUN = 3
#: An unanchored word lasts at most this long.
WORD_SECONDS = 0.4


def key(text: str) -> str:
    return re.sub(r"[^\w']", "", text.lower()).strip("'")


def _anchors(mine: list[str], donor: list[tuple[str, float, float]]) -> dict[int, tuple[float, float]]:
    theirs = [key(t) for t, _, _ in donor]
    keep = [i for i, k in enumerate(theirs) if k]
    theirs = [theirs[i] for i in keep]
    blocks = difflib.SequenceMatcher(None, mine, theirs, autojunk=False).get_matching_blocks()
    out = {}
    for b in blocks:
        if b.size >= MIN_RUN:
            for n in range(b.size):
                _, start, end = donor[keep[b.b + n]]
                out[b.a + n] = (start, end)
    return out


def _never_backwards(items: list[tuple[int, float]]) -> set[int]:
    """Indices of the longest run of (index, time) whose times never go backwards."""
    tails, tail_at, prev = [], [], {}
    for n, (i, t) in enumerate(items):
        k = bisect.bisect_right(tails, t)
        if k == len(tails):
            tails.append(t)
            tail_at.append(n)
        else:
            tails[k], tail_at[k] = t, n
        prev[n] = tail_at[k - 1] if k else None
    keep, n = set(), tail_at[-1] if tail_at else None
    while n is not None:
        keep.add(items[n][0])
        n = prev[n]
    return keep


def anchors(words: list[str], donors: list[list[tuple[str, float, float]]],
            lo: float, hi: float) -> dict[int, tuple[float, float]]:
    """The (start, end) a donor gives each word it shares with `words`; time never runs backwards."""
    mine = [key(w) for w in words]
    real = [i for i, k in enumerate(mine) if k]
    index_of = {n: i for n, i in enumerate(real)}
    found: dict[int, tuple[float, float]] = {}
    for donor in donors:
        donor = [d for d in donor if lo - 5 <= d[1] <= hi + 5]
        for n, times in _anchors([mine[i] for i in real], donor).items():
            found.setdefault(index_of[n], times)
    good = _never_backwards(sorted((i, t[0]) for i, t in found.items()))
    return {i: t for i, t in found.items() if i in good}


def borrow(words: list[str], donors: list[list[tuple[str, float, float]]],
           lo: float, hi: float) -> tuple[list[tuple[float, float]], int]:
    """New (start, end) for each of `words`, said between lo and hi seconds; and how many were anchored."""
    found = anchors(words, donors, lo, hi)
    out: list[tuple[float, float] | None] = [found.get(i) for i in range(len(words))]
    anchored = sorted(found)
    edges = [(-1, lo)] + [(i, found[i][0]) for i in anchored] + [(len(words), hi)]
    for (i0, _), (i1, t1) in zip(edges, edges[1:]):
        gap = i1 - i0 - 1
        if gap <= 0:
            continue
        t0 = found[i0][1] if i0 >= 0 else lo
        t0 = min(t0, t1)
        step = (t1 - t0) / (gap + 1)
        for n in range(gap):
            start = t0 + step * (n + 1)
            out[i0 + 1 + n] = (round(start, 3), round(min(start + WORD_SECONDS, start + step), 3))
    return [o for o in out], len(found)   # type: ignore[misc]


def main() -> int:
    import json
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
    import lineup
    corpus, recording = sys.argv[1], sys.argv[2]
    job = next(j for j in lineup.recordings(corpus) if str(j["docket"]) == recording)
    words_of = {}
    for m in job["models"]:
        data = json.loads((m.run_dir / "asr" / f"{recording}.{m.engine}.json").read_text(encoding="utf-8"))
        words_of[m.name] = [(w["text"], w["start"], w["end"]) for s in data["segments"] for w in s["words"]]
        seconds = float(data["audio_seconds"])
    mine = words_of["Nemotron"]
    new, anchored = borrow([w[0] for w in mine], [words_of[d] for d in ("Parakeet", "Whisper", "Qwen3")], 0.0, seconds)
    moved = sorted(abs(n[0] - o[1]) for n, o in zip(new, mine))
    print(f"{recording}: {len(mine)} words, {anchored} anchored ({anchored / len(mine):.1%}); "
          f"moved by a median {moved[len(moved) // 2]:.1f} s, the most {moved[-1]:.1f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
