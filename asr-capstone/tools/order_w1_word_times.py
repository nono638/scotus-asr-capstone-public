"""Put the finished Whisper W1 runs' word times in order, without transcribing again.

The W1 runs (14-16 Nov 2026) time each word with the forced aligner, one segment at a
time with half a second of audio either side. So a segment's first word can start a
little before the word before it: 171,469 first words of a segment start before the
word before them across the four runs, and 293,348 words in all before it ends (all
moved by this, 16 Nov 2026). `faster_whisper_engine.put_words_in_order` now fixes this as a run
is made; this applies the same function to the runs already made, in place.

Only word times change. The words, the segments and their times stay as they were, so
error rates do not move. Each file records how many words were moved
(`settings.words_put_in_order`), and a file that has that is skipped, so running this
twice does nothing.

    python tools/order_w1_word_times.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))

import lineup  # noqa: E402
from scotus_asr.asr.base import Segment, Word  # noqa: E402
from scotus_asr.asr.faster_whisper_engine import put_words_in_order  # noqa: E402
from scotus_asr.store import atomic_write_text  # noqa: E402

RUNS = [lineup.scotus_root() / "runs" / "run-scotus250-whisper-w1",
        *(lineup.corpus_root(c) / "runs" / f"run-{c}-whisper-w1" for c in ("edacc", "coraal", "earnings22"))]


def segments_of(data: dict) -> list[Segment]:
    """The segments with every field the run wrote, Whisper's decoding figures included
    (reread_parakeet_gaps.raw_segments leaves those out)."""
    return [Segment(**{**s, "words": [Word(**w) for w in s.get("words", [])]})
            for s in data.get("segments", [])]


def main() -> int:
    for run in RUNS:
        files = moved = skipped = 0
        for path in sorted((run / "asr").glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            if "words_put_in_order" in data.get("settings", {}):
                skipped += 1
                continue
            segments = segments_of(data)
            assert [x.to_dict() for x in segments] == data["segments"], path
            n = put_words_in_order(segments)
            data["segments"] = [s.to_dict() for s in segments]
            data.setdefault("settings", {})["words_put_in_order"] = n
            atomic_write_text(path, json.dumps(data, ensure_ascii=False))
            files += 1
            moved += n
        print(f"{run.name}: {files} files, {moved} words moved, {skipped} already done", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
