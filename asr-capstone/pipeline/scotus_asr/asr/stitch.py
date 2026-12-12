"""Join overlapping pieces of a long recording by matching their words, not their times.

Written on 12 November 2026 for the audit (findings/audit/README.md, point 5). Canary
and Granite decode a long recording in short pieces (40 s and 60 s) that share 8 s with
their neighbours. The old rule, `parakeet_engine.keep_window`, kept a word from the
earlier piece if its start time fell before the middle of the shared 8 s, and from the
later piece otherwise. Those times come from the forced aligner, which is least reliable
at the edges of a piece. When the earlier piece timed a word just after the middle and
the later piece timed it just before, both threw it away. On EdAcc that cost Canary
about 0.48 points of word error rate and Granite 0.42 (`tools/check_join_errors.py`),
for example Canary's "this is [not] for me" at 548.0 s in EDACC-C22.

The fix is the one NVIDIA's NeMo toolkit uses for buffered long-audio decoding (its
"LCS" merge): line up the words the two pieces wrote in the shared stretch, find the
longest run they agree on, and cut in the middle of that run. Both pieces heard those
words with plenty of audio either side, so nothing is lost and nothing is written
twice. Times are used only to find the shared stretch and to reject a match that is
clearly in the wrong place (a common phrase like "you know" said twice).

When the shared stretch has no run of two matching words (silence, or the two pieces
disagree completely), the old time rule decides, so the result is never worse than
before for lack of a match.

    stitcher = Stitcher(chunk_seconds=40, overlap_seconds=8, total_seconds=...)
    for each piece: done = stitcher.add(index, offset, words, ...)  # the previous piece, finished
    done = stitcher.finish()                                         # the last piece
"""

from __future__ import annotations

import difflib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .base import Segment, Word

#: Seconds either side of the shared stretch that still count as in it. The aligner
#: can put a word a little outside the overlap, most of all at a piece's edge.
SLACK_SECONDS = 2.0

#: The shortest run of matching words trusted as the join. One word ("the", "yeah")
#: matches by chance far too often.
MIN_RUN = 2

#: A matched run whose two copies are timed further apart than this is a coincidence
#: (the same phrase said twice), not the same words.
MAX_TIME_GAP = 4.0

_NOT_LETTERS = re.compile(r"[^\w']+")


def plain(text: str) -> str:
    """A word as it is compared: lower case, punctuation off."""
    return _NOT_LETTERS.sub("", text.lower()).strip("'")


@dataclass
class Join:
    """Where two neighbouring pieces were joined.

    Attributes:
        left_keep: How many of the earlier piece's words are kept (from its start).
        right_from: The first of the later piece's words that is kept.
        how: "text" when a run of matching words decided, "time" when the old
            midpoint rule did.
        run: How many words the matching run had (0 for "time").
    """

    left_keep: int
    right_from: int
    how: str
    run: int = 0


def join_point(left: list[Word], right: list[Word], shared_from: float, shared_until: float) -> Join:
    """Decide where the earlier piece ends and the later one takes over.

    Args:
        left: Every word the earlier piece wrote, in order, with recording times.
        right: Every word the later piece wrote.
        shared_from: Where the later piece starts (the start of the shared stretch).
        shared_until: Where the earlier piece ends (the end of the shared stretch).

    Returns:
        The join. Words of `left` before `left_keep` and words of `right` from
        `right_from` on are kept; every other word is the other piece's copy.
    """
    middle = (shared_from + shared_until) / 2
    by_time = Join(
        left_keep=sum(1 for w in left if w.start < middle),
        right_from=next((i for i, w in enumerate(right) if w.start >= middle), len(right)),
        how="time",
    )
    # The words of each piece that fall in the shared stretch (with slack). The
    # earlier piece's are a tail and the later piece's a head, so indexes stay simple.
    tail_from = next((i for i, w in enumerate(left) if w.start >= shared_from - SLACK_SECONDS), len(left))
    head_until = next((i for i, w in enumerate(right) if w.start >= shared_until + SLACK_SECONDS), len(right))
    tail, head = left[tail_from:], right[:head_until]
    a = [plain(w.text) for w in tail]
    b = [plain(w.text) for w in head]
    if not a or not b:
        return by_time

    blocks = difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()
    good = []
    for blk in blocks:
        if blk.size < MIN_RUN:
            continue
        # Empty strings (a word that was only punctuation) match each other; a run
        # must have real words in it.
        if not any(a[blk.a + k] for k in range(blk.size)):
            continue
        k = blk.size // 2
        if abs(tail[blk.a + k].start - head[blk.b + k].start) > MAX_TIME_GAP:
            continue
        good.append(blk)
    if not good:
        return by_time
    # The longest run; among equals, the one nearest the middle of the shared stretch.
    best = max(good, key=lambda blk: (blk.size, -abs(tail[blk.a + blk.size // 2].start - middle)))
    k = best.size // 2
    return Join(left_keep=tail_from + best.a + k, right_from=best.b + k, how="text", run=best.size)


@dataclass
class _Piece:
    index: int
    offset: float
    words: list[Word]
    fields: dict[str, Any]
    keep_from: int = 0


@dataclass
class Stitcher:
    """Hold each piece until the next one arrives, then decide their join.

    A piece's last kept word depends on the piece after it, so each piece is
    finished one step late. `add` returns the previous piece as a Segment (or None
    when it kept no words, or there was no previous piece); `finish` returns the
    last one. Every piece's full output is kept in `pieces`, and `joins` says how
    each join was decided, so the stitching can be redone without decoding again.
    """

    chunk_seconds: float
    overlap_seconds: float
    total_seconds: float
    pieces: list[dict[str, Any]] = field(default_factory=list)
    joins: list[dict[str, Any]] = field(default_factory=list)
    _held: _Piece | None = None

    def add(self, index: int, offset: float, words: list[Word], **fields: Any) -> Segment | None:
        """Take one decoded piece; return the previous piece, now finished.

        Args:
            index: The piece's position, counting from zero.
            offset: Where it starts in the recording, in seconds.
            words: Every word it wrote, with recording times, in order.
            **fields: Passed to its Segment (compression_ratio, temperature).
        """
        words = sorted(words, key=lambda w: w.start)
        self.pieces.append({
            "index": index, "offset": round(offset, 3),
            "seconds": round(min(self.chunk_seconds, self.total_seconds - offset), 3),
            "words": [[w.text, round(w.start, 3), round(w.end, 3)] for w in words],
            **{k: v for k, v in fields.items() if v is not None},
        })
        piece = _Piece(index, offset, words, fields)
        done = None
        if self._held is not None:
            prev = self._held
            join = join_point(prev.words, words, offset, prev.offset + self.chunk_seconds)
            self.joins.append({"after": prev.index, "how": join.how, "run": join.run,
                               "dropped_left": len(prev.words) - join.left_keep,
                               "dropped_right": join.right_from})
            done = self._segment(prev, join.left_keep)
            piece.keep_from = join.right_from
        self._held = piece
        return done

    def finish(self) -> Segment | None:
        """The last piece, kept to the end of the recording."""
        if self._held is None:
            return None
        done = self._segment(self._held, len(self._held.words))
        self._held = None
        return done

    @staticmethod
    def _segment(piece: _Piece, keep_until: int) -> Segment | None:
        kept = piece.words[piece.keep_from:keep_until]
        if not kept:
            return None
        return Segment(
            index=piece.index,
            start=kept[0].start,
            end=kept[-1].end,
            text="".join(w.text for w in kept).strip(),
            words=kept,
            **piece.fields,
        )

    def save(self, path: Path | None) -> None:
        """Write every piece's full output and how each join was decided.

        One JSON line per piece, then one line {"joins": [...]}. Kept beside the
        transcript so a later change to the stitching needs no new decoding.
        """
        if path is None:
            return
        lines = [json.dumps(p, ensure_ascii=False) for p in self.pieces]
        lines.append(json.dumps({"joins": self.joins}))
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def pieces_path(partial_path: Path | None, docket: str) -> Path | None:
    """Where a recording's raw pieces go: beside its streamed partial file."""
    if partial_path is None:
        return None
    return Path(partial_path).with_name(f"{docket}.pieces.jsonl")
