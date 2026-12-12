"""Where each engine's transcript of a recording switches from one piece of audio to the next.

Written on 11 November 2026 for the audit of left-out speech (findings/audit/). Until then
find_skips.py and find_breakdowns.py took the piece length from a run's config_used.yaml.
That was wrong in two ways:

- **Nemotron.** config_used.yaml says 280 s pieces with 8 s shared, a value hard-coded in
  asr/nemotron_engine.py. The runs the line-up uses (`*-nemotron-3300s-fallback`) are built
  from 3,300 s pieces with 5 s shared, and a failed piece's stretch is filled from the 280 s
  run (tools/nemotron_fallback.py, listed in the run's fallback.csv). So the real joins were
  never looked at, and a "seam" was marked every 272 s where there is none.
- **Parakeet's half-cuts.** A runaway piece is decoded as two halves with no shared audio.
  The cut is only written to run.log, and a `-reread` run's log holds only the cuts made
  during the re-read, not the ones made in the run it was copied from.

`joins()` gives every join for one engine and recording, each with its kind:

    seam        the middle of the audio two neighbouring pieces share
    half cut    where a runaway piece was cut in two (no shared audio)
    run join    where a stretch taken from the 280 s run meets a 3,300 s piece
    splice      either end of a stretch run again and spliced in (tools/nemotron_splice.py,
                broken_stretches.py; the stretches are in findings/integrity/splice-log*.csv)

The saved transcript's own settings are the source for piece length (they are right for
Nemotron), with config_used.yaml only as a fallback.

**Spliced copies (fixed 8 Dec 2026).** A splice copies a run to `<name>-spliced`, then
`-spliced-2`. Until 8 Dec only a name ending in `-3300s-fallback` was read as a fallback run,
so for the spliced Nemotron runs the line-up has used since 16 Nov the run joins and the
280 s seams were missed, and the splices' own ends were never joins at all. tools/audit_skips.py
skipped its check of Nemotron's raw replies for the same reason, so on 8 Dec Earnings-22's
"depends on piece length" fell from 54 to 0 without anything having been fixed.
`fallback_name()` now sees through the suffix, and `spliced()` reads the splice logs.
"""

from __future__ import annotations

import csv
import functools
import json
import re
from pathlib import Path

import yaml

FALLBACK_SUFFIX = "-3300s-fallback"
#: tools/nemotron_splice.py (and Granite's splice) name their copies -spliced, -spliced-2, ...
SPLICED = re.compile(r"-spliced(?:-(\d+))?$")
INTEGRITY = Path(__file__).resolve().parent.parent / "findings" / "integrity"
#: Each engine's splice logs, oldest first. A run spliced n times holds the first n logs that
#: name its data set (Supreme Court: 16 Nov, then 8 Dec; Earnings-22: 8 Dec only).
SPLICE_LOGS = {"Nemotron": ("splice-log.csv", "splice-log-nemotron-2026-12-08.csv"),
               "Granite": ("splice-log-granite.csv",)}


def fallback_name(run_dir: Path) -> str | None:
    """The name of the Nemotron fallback run this run is, or was spliced from; None for any other run."""
    name = SPLICED.sub("", run_dir.name)
    return name if name.endswith(FALLBACK_SUFFIX) else None


@functools.lru_cache(maxsize=None)
def spliced(run_dir: Path, engine: str) -> dict[str, tuple[tuple[float, float], ...]]:
    """Recording -> the (start, end) of each stretch spliced into this run; empty for a run not spliced."""
    m = SPLICED.search(run_dir.name)
    if not m:
        return {}
    times = int(m.group(1) or 1)
    found: dict[str, list[tuple[float, float]]] = {}
    logs = [INTEGRITY / name for name in SPLICE_LOGS.get(engine, ())]
    corpus_logs: dict[str, int] = {}
    for log in logs:
        if not log.exists():
            raise SystemExit(f"{log} is missing; piece_map needs it for the joins of {run_dir.name}")
        with log.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        corpora = {r["corpus"] for r in rows if run_dir.name.startswith(f"run-{r['corpus']}")}
        for corpus in corpora:
            corpus_logs[corpus] = corpus_logs.get(corpus, 0) + 1
            if corpus_logs[corpus] > times:
                continue                       # a later splice than this copy has
            for r in rows:
                if r["corpus"] == corpus and r.get("action", "spliced") in ("", "spliced"):
                    found.setdefault(r["recording"], []).append((float(r["broken_from"]), float(r["broken_to"])))
    return {rec: tuple(sorted(s)) for rec, s in found.items()}


@functools.lru_cache(maxsize=None)
def piece_settings(run_dir: Path, engine: str) -> tuple[float, float] | None:
    """(piece seconds, shared seconds) for a run, or None if the engine was given whole files."""
    for path in sorted((run_dir / "asr").glob(f"*.{engine}.json")):
        settings = json.loads(path.read_text(encoding="utf-8")).get("settings") or {}
        if "chunk_seconds" in settings:
            if not settings["chunk_seconds"]:
                return None
            return float(settings["chunk_seconds"]), float(settings.get("overlap_seconds") or 0.0)
        break
    config = yaml.safe_load((run_dir / "config_used.yaml").read_text(encoding="utf-8"))
    asr = config.get("asr", {})
    if not asr.get("chunk_seconds"):
        return None
    return float(asr["chunk_seconds"]), float(asr.get("overlap_seconds", 0.0))


def _log_cuts(log: Path) -> dict[str, list[float]]:
    found: dict[str, list[float]] = {}
    if not log.exists():
        return found
    current = None
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        named = re.search(r"\[([^/\]]+)/asr/", line)
        if named:
            current = named.group(1)
        if "halves separately" in line.lower() and current:
            cut = re.search(r"(\d+)s of audio at (\d+)s in", line)
            if cut:
                found.setdefault(current, []).append(int(cut.group(2)) + int(cut.group(1)) / 2)
    return found


@functools.lru_cache(maxsize=None)
def half_cuts(run_dir: Path) -> dict[str, tuple[float, ...]]:
    """Where a runaway piece was cut in two, by recording: this run's log and the run it re-read."""
    found: dict[str, set[float]] = {}
    dirs = [run_dir]
    if run_dir.name.endswith("-reread"):
        dirs.append(run_dir.with_name(run_dir.name[: -len("-reread")]))
    for d in dirs:
        for recording, cuts in _log_cuts(d / "run.log").items():
            found.setdefault(recording, set()).update(cuts)
    return {r: tuple(sorted(c)) for r, c in found.items()}


@functools.lru_cache(maxsize=None)
def fallback_pieces(run_dir: Path) -> dict[str, dict[int, str]]:
    """For a Nemotron fallback run: recording -> piece number -> "3300 s" or "280 s"."""
    path = run_dir / "fallback.csv"
    out: dict[str, dict[int, str]] = {}
    if path.exists():
        with path.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                out.setdefault(row["recording"], {})[int(row["piece"])] = row["used"]
    return out


def grid(piece: float, shared: float, seconds: float) -> list[float]:
    """The seams of a recording cut into equal pieces: the middle of each shared stretch."""
    out, cut = [], piece - shared
    while cut < seconds:
        out.append(cut + shared / 2)
        cut += piece - shared
    return out


def joins(run, recording: str, seconds: float) -> list[tuple[float, str]]:
    """Every (time, kind) where this engine's transcript of the recording changes piece."""
    settings = piece_settings(run.run_dir, run.engine)
    if settings is None:
        return []
    piece, shared = settings
    out: list[tuple[float, str]] = []
    used = fallback_pieces(run.run_dir).get(str(recording))
    base = fallback_name(run.run_dir)
    if used and base:
        short_dir = run.run_dir.with_name(base[: -len(FALLBACK_SUFFIX)])
        short = None
        for path in sorted((short_dir / "asr").glob("*.json")):
            s = json.loads(path.read_text(encoding="utf-8")).get("settings") or {}
            short = (float(s.get("chunk_seconds") or 280.0), float(s.get("overlap_seconds") or 8.0))
            break
        short = short or (280.0, 8.0)
        short_seams = grid(*short, seconds)
        edges = [0.0] + grid(piece, shared, seconds) + [seconds]
        for k in range(len(edges) - 1):
            start, until = edges[k], edges[k + 1]
            mine = used.get(k, "3300 s")
            if k > 0:
                before = used.get(k - 1, "3300 s")
                out.append((start, "seam" if mine == before == "3300 s" else "run join"))
            if mine != "3300 s":
                out += [(t, "seam") for t in short_seams if start + 0.01 < t < until - 0.01]
    else:
        out += [(t, "seam") for t in grid(piece, shared, seconds)]
    out += [(t, "half cut") for t in half_cuts(run.run_dir).get(str(recording), ())]
    out += [(t, "splice") for s in spliced(run.run_dir, run.engine).get(str(recording), ()) for t in s]
    return sorted(out)


def nearest(joins_: list[tuple[float, str]], start: float, end: float) -> tuple[float | None, str]:
    """How far the stretch [start, end] is from the nearest join (0 if one is inside), and its kind."""
    best, kind = None, ""
    for t, k in joins_:
        d = 0.0 if start <= t <= end else min(abs(start - t), abs(end - t))
        if best is None or d < best:
            best, kind = d, k
    return (round(best, 2) if best is not None else None), kind
