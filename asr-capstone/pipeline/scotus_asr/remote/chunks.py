"""Cutting recordings into pieces and encoding them, before any pod is rented.

**The pieces are Qwen3's:** 280 seconds with 8 seconds shared between neighbours,
cut by the same loop as `asr/qwen3_engine.py`. Two reasons:
* the comparison with Qwen3 is like for like, and the seam code that drops words
  two pieces both wrote (`scoring/seams.py`) already handles exactly this layout;
* RunPod's public proxy cuts any request off at 100 seconds, so an hour-long
  request cannot go through it. A 280-second piece is answered in seconds.

**MP3, 16 kHz mono, about 64 kbps,** written by soundfile (libsndfile has an MP3
encoder; this laptop has no ffmpeg). That is about the bitrate the Supreme Court
publishes its own MP3s at, and a third of the size of lossless FLAC, which matters
because every byte goes up the laptop's connection. The smoke test sends one clip
both ways to check the encoding changes nothing that matters.

Everything is cut once, by `prepare`, with the pieces cached on D:, so no rented GPU
time is spent waiting for the laptop to decode audio.
"""

from __future__ import annotations

import io
import logging
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from pathlib import Path

from ..store import atomic_write_bytes, atomic_write_json, read_json

logger = logging.getLogger(__name__)

SAMPLE_RATE = 16_000
CHUNK_SECONDS = 280.0
OVERLAP_SECONDS = 8.0
#: libsndfile's MP3 setting: 0 is the highest bitrate, 1 the lowest. Measured on 280 s
#: of court audio at 16 kHz mono: 0.0 -> 160 kbps, 0.3 -> 112, 0.5 -> 80, 0.7 -> 56.
#: 0.6 sits at about 64 (`prepare` logs the real bitrate of every recording). FLAC of
#: the same audio was 168 kbps.
MP3_COMPRESSION = 0.6


@dataclass(frozen=True)
class Piece:
    """One stretch of a recording, sent to the model as one request."""

    docket: str
    index: int
    offset: float   # seconds from the start of the recording
    seconds: float  # how long the piece is


def plan_pieces(docket: str, total_seconds: float,
                chunk: float = CHUNK_SECONDS, overlap: float = OVERLAP_SECONDS) -> list[Piece]:
    """Where each piece starts and how long it is. The Qwen3 engine's loop, exactly.

    A last stretch under a second is dropped, as the Qwen3 engine drops it.
    """
    pieces: list[Piece] = []
    step = chunk - overlap
    offset, index = 0.0, 0
    while offset < total_seconds:
        seconds = min(offset + chunk, total_seconds) - offset
        if seconds < 1.0:
            break
        pieces.append(Piece(docket, index, round(offset, 3), round(seconds, 3)))
        index += 1
        offset += step
    return pieces


def encode(samples, fmt: str = "MP3") -> bytes:
    """16 kHz mono samples as MP3 (default) or FLAC bytes."""
    import soundfile as sf  # noqa: PLC0415

    buffer = io.BytesIO()
    if fmt == "MP3":
        sf.write(buffer, samples, SAMPLE_RATE, format="MP3", subtype="MPEG_LAYER_III",
                 bitrate_mode="CONSTANT", compression_level=MP3_COMPRESSION)
    else:
        sf.write(buffer, samples, SAMPLE_RATE, format="FLAC", subtype="PCM_16")
    return buffer.getvalue()


def piece_dir(work_dir: Path, docket: str) -> Path:
    return work_dir / "pieces" / docket


def piece_path(work_dir: Path, piece: Piece) -> Path:
    return piece_dir(work_dir, piece.docket) / f"{piece.index:03d}.mp3"


def plan_path(work_dir: Path, docket: str) -> Path:
    return piece_dir(work_dir, docket) / "plan.json"


def load_plan(work_dir: Path, docket: str) -> tuple[float, list[Piece]] | None:
    """The saved plan for a recording: (total seconds, pieces), or None if not cut yet."""
    path = plan_path(work_dir, docket)
    if not path.exists():
        return None
    data = read_json(path)
    return data["total_seconds"], [Piece(**p) for p in data["pieces"]]


def cut_recording(work_dir: Path, docket: str, audio: Path,
                  chunk: float = CHUNK_SECONDS, overlap: float = OVERLAP_SECONDS) -> dict:
    """Decode one recording, cut it into pieces and save them. Skips what exists.

    `work_dir` holds one piece length only: a different length needs its own folder
    (the whole-recording test cuts 55-minute pieces into nemotron-pieces-3300s/).

    Returns a summary for the log: pieces, seconds, bytes.
    """
    import librosa  # noqa: PLC0415

    existing = load_plan(work_dir, docket)
    if existing and all(piece_path(work_dir, p).exists() for p in existing[1]):
        total, pieces = existing
        size = sum(piece_path(work_dir, p).stat().st_size for p in pieces)
        return {"docket": docket, "pieces": len(pieces), "seconds": total, "bytes": size,
                "cached": True}

    samples, _ = librosa.load(str(audio), sr=SAMPLE_RATE, mono=True)
    total = len(samples) / SAMPLE_RATE
    pieces = plan_pieces(docket, total, chunk, overlap)
    size = 0
    for piece in pieces:
        first = int(piece.offset * SAMPLE_RATE)
        last = int((piece.offset + piece.seconds) * SAMPLE_RATE)
        data = encode(samples[first:last])
        atomic_write_bytes(piece_path(work_dir, piece), data)
        size += len(data)
    # The plan is written last: a plan on disk means every piece is there.
    atomic_write_json(plan_path(work_dir, docket), {
        "docket": docket, "audio": str(audio), "total_seconds": round(total, 3),
        "chunk_seconds": chunk, "overlap_seconds": overlap,
        "sample_rate": SAMPLE_RATE, "format": "MP3", "mp3_compression": MP3_COMPRESSION,
        "pieces": [asdict(p) for p in pieces],
    })
    return {"docket": docket, "pieces": len(pieces), "seconds": total, "bytes": size,
            "cached": False}


def cut_all(work_dir: Path, jobs: list[dict], workers: int = 4,
            chunk: float = CHUNK_SECONDS, overlap: float = OVERLAP_SECONDS) -> list[dict]:
    """Cut every recording in the job list, several at a time. Logs as it goes."""
    done: list[dict] = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(cut_recording, work_dir, j["docket"], Path(j["audio"]),
                               chunk, overlap): j
                   for j in jobs}
        for number, future in enumerate(as_completed(futures), 1):
            job = futures[future]
            try:
                summary = future.result()
            except Exception as error:  # noqa: BLE001 - one bad file must not stop the rest
                logger.error("[%s] could not cut %s: %s", job["docket"], job["audio"], error)
                continue
            done.append(summary)
            kbps = summary["bytes"] * 8 / 1000 / max(summary["seconds"], 1)
            logger.info("[%s] %d/%d: %d pieces, %.0f min, %.1f MB (%.0f kbps)%s",
                        summary["docket"], number, len(jobs), summary["pieces"],
                        summary["seconds"] / 60, summary["bytes"] / 1e6, kbps,
                        " (already cut)" if summary["cached"] else "")
    return done
