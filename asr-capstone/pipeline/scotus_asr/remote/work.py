"""Which pieces are done, and turning a finished recording into the pipeline's JSON.

**The files are the ledger.** A piece is done when its answer is on disk, written
atomically (`store.atomic_write_json`), so a crash, a closed laptop or a pod that
ran out of money can lose only the pieces that were in flight. Running again picks
up exactly where it stopped; nothing is counted twice and nothing has to be redone.

Layout of one run folder (e.g. D:/scotus-corpus/runs/run-scotus250-nemotron):

    jobs.json                       the recordings, their audio and reference
    reference/<docket>.json         the court's transcript, copied from an existing run
    pieces-out/<docket>/NNN.json    the model's answer for one piece
    asr/<docket>.<engine>.json      the finished recording, same shape as every engine
    remote.log, remote-ledger.jsonl what happened, piece by piece and session by session
    pod-state.json                  the pod this run is using, if any

The cut audio is shared between runs of one data set (the verbatim and clean passes
send the same pieces), in `<runs_dir>/nemotron-pieces/`.

A finished recording is assembled exactly as the Qwen3 engine assembles its chunks:
each piece keeps the words whose start falls in its `keep_window`
(`asr/parakeet_engine.py`), one segment per piece. `settings` records the chunk and
overlap, so `stages._load_asr_result` drops words two pieces both wrote.
"""

from __future__ import annotations

import json
import logging
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator

from ..asr.base import AsrResult, Segment, Word
from ..asr.parakeet_engine import keep_window
from ..store import RunStore, atomic_write_json, read_json
from . import chunks
from .chunks import Piece

logger = logging.getLogger(__name__)


@dataclass
class Job:
    """One recording to transcribe."""

    docket: str
    audio: str
    reference: str = ""
    corpus: str = ""
    part: str = ""
    compare: str = ""  # another engine's transcript of it, for the smoke test


def load_jobs(run_dir: Path) -> list[Job]:
    path = run_dir / "jobs.json"
    if not path.exists():
        raise SystemExit(f"No job list at {path}. Make one with tools/nemotron_jobs.py.")
    return [Job(**j) for j in read_json(path)]


class WorkSet:
    """The pieces of one run: what is left, saving answers, assembling recordings."""

    def __init__(self, run_dir: Path, pieces_dir: Path, engine: str, model: str,
                 settings: dict[str, Any]):
        self.run_dir = Path(run_dir)
        self.pieces_dir = Path(pieces_dir)
        self.engine = engine
        self.model = model
        self.settings = settings
        self.store = RunStore(self.run_dir)
        self.jobs = load_jobs(self.run_dir)
        self._ledger_lock = threading.Lock()

    # --- where things are ---------------------------------------------------

    def answer_path(self, piece: Piece) -> Path:
        return self.run_dir / "pieces-out" / piece.docket / f"{piece.index:03d}.json"

    def finished(self, docket: str) -> bool:
        return self.store.has(self.store.asr_path(docket, self.engine))

    def plan(self, docket: str) -> tuple[float, list[Piece]] | None:
        return chunks.load_plan(self.pieces_dir, docket)

    # --- what is left -------------------------------------------------------

    def pending(self, dockets: list[str] | None = None) -> Iterator[Piece]:
        """Every piece without an answer, recording by recording, in job order."""
        wanted = set(dockets) if dockets else None
        for job in self.jobs:
            if wanted is not None and job.docket not in wanted:
                continue
            if self.finished(job.docket):
                continue
            plan = self.plan(job.docket)
            if plan is None:
                logger.warning("[%s] not cut yet; run prepare. Skipping.", job.docket)
                continue
            for piece in plan[1]:
                if not self.answer_path(piece).exists():
                    yield piece

    def audio_seconds_left(self, dockets: list[str] | None = None) -> float:
        return sum(p.seconds for p in self.pending(dockets))

    # --- saving -------------------------------------------------------------

    def save_answer(self, piece: Piece, answer: dict[str, Any]) -> None:
        """Keep one piece's answer. Written atomically: present means complete."""
        atomic_write_json(self.answer_path(piece), {
            "docket": piece.docket, "index": piece.index, "offset": piece.offset,
            "seconds": piece.seconds, **answer})

    def ledger(self, entry: dict[str, Any]) -> None:
        """One line in remote-ledger.jsonl. Appended, flushed, never rewritten."""
        entry = {"at": time.strftime("%Y-%m-%dT%H:%M:%S"), **entry}
        with self._ledger_lock, open(self.run_dir / "remote-ledger.jsonl", "a",
                                     encoding="utf-8") as stream:
            stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
            stream.flush()

    # --- assembling ---------------------------------------------------------

    def assemble(self, docket: str) -> bool:
        """Write `asr/<docket>.<engine>.json` if every piece has an answer.

        Returns whether the recording is now finished.
        """
        if self.finished(docket):
            return True
        plan = self.plan(docket)
        if plan is None:
            return False
        total, pieces = plan
        answers = []
        for piece in pieces:
            path = self.answer_path(piece)
            if not path.exists():
                return False
            answers.append((piece, read_json(path)))

        chunk = self.settings["chunk_seconds"]
        overlap = self.settings["overlap_seconds"]
        segments: list[Segment] = []
        runtime = 0.0
        for piece, answer in answers:
            runtime += float(answer.get("latency") or 0.0)
            words = [Word(**w) for w in answer.get("words", [])]
            keep_from, keep_until = keep_window(piece.offset, piece.index, total, chunk, overlap)
            kept = [w for w in words if keep_from <= w.start < keep_until]
            if not kept:
                continue
            segments.append(Segment(
                index=piece.index, start=kept[0].start, end=kept[-1].end,
                text="".join(w.text for w in kept).strip(), words=kept,
                compression_ratio=answer.get("compression_ratio"),
                temperature=answer.get("temperature")))

        result = AsrResult(docket=docket, engine=self.engine, model=self.model,
                           segments=segments, audio_seconds=total, runtime_seconds=runtime,
                           language="en", settings=self.settings)
        self.store.write_json(self.store.asr_path(docket, self.engine), result.to_dict())
        logger.info("[%s] finished: %d words in %d pieces.", docket, result.word_count,
                    len(pieces))
        return True

    # --- for status ---------------------------------------------------------

    def summary(self) -> dict[str, Any]:
        """Recordings and audio done and left, from the files alone."""
        done = cut = 0
        seconds_total = seconds_left = 0.0
        for job in self.jobs:
            plan = self.plan(job.docket)
            if plan is None:
                continue
            cut += 1
            total, pieces = plan
            seconds_total += total
            if self.finished(job.docket):
                done += 1
                continue
            seconds_left += sum(p.seconds for p in pieces if not self.answer_path(p).exists())
        return {"recordings": len(self.jobs), "cut": cut, "finished": done,
                "audio_hours": seconds_total / 3600, "hours_left": seconds_left / 3600}
