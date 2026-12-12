"""Joins in a spliced copy of a Nemotron run (tools/piece_map.py, 8 Dec 2026).

A splice copies a run to `<name>-spliced`, then `-spliced-2`. Until 8 Dec only a name ending
in -3300s-fallback was read as a fallback run, so the spliced runs' run joins were missed and
the audit of left-out speech quietly skipped its piece-length check.
"""

import csv
import json
import sys
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import piece_map  # noqa: E402


def test_a_spliced_copy_is_still_a_fallback_run():
    for name in ("run-x-nemotron-3300s-fallback", "run-x-nemotron-3300s-fallback-spliced",
                 "run-x-nemotron-3300s-fallback-spliced-2"):
        assert piece_map.fallback_name(Path(name)) == "run-x-nemotron-3300s-fallback"
    assert piece_map.fallback_name(Path("run-x-granite-joined-spliced")) is None


def _run(tmp_path, name):
    d = tmp_path / name
    (d / "asr").mkdir(parents=True)
    (d / "asr" / "r1.Nemotron.json").write_text(json.dumps(
        {"settings": {"chunk_seconds": 3300, "overlap_seconds": 5}, "segments": []}), encoding="utf-8")
    with (d / "fallback.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["recording", "piece", "used"])
        w.writerows([["r1", 0, "280 s"], ["r1", 1, "3300 s"]])
    return d


def _logs(tmp_path, monkeypatch):
    rows = {"old.csv": [["x", "r1", 600.0, 660.0, ""]],
            "new.csv": [["x", "r1", 1200.0, 1320.0, "spliced"], ["x", "r1", 1800.0, 1860.0, "held back: 9 errors"]]}
    for name, rs in rows.items():
        with (tmp_path / name).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["corpus", "recording", "broken_from", "broken_to", "action"])
            w.writerows(rs)
    monkeypatch.setattr(piece_map, "INTEGRITY", tmp_path)
    monkeypatch.setitem(piece_map.SPLICE_LOGS, "Nemotron", ("old.csv", "new.csv"))
    piece_map.spliced.cache_clear()
    piece_map.fallback_pieces.cache_clear()
    piece_map.piece_settings.cache_clear()


def test_a_spliced_copy_keeps_its_run_joins_and_adds_its_splices(tmp_path, monkeypatch):
    _logs(tmp_path, monkeypatch)
    plain = _run(tmp_path, "run-x-nemotron-3300s-fallback")
    once = _run(tmp_path, "run-x-nemotron-3300s-fallback-spliced")
    twice = _run(tmp_path, "run-x-nemotron-3300s-fallback-spliced-2")
    kinds = lambda d: [(round(t), k) for t, k in piece_map.joins(NS(run_dir=d, engine="Nemotron"), "r1", 4000.0)
                       if k in ("run join", "splice")]
    assert kinds(plain) == [(3298, "run join")]
    # Once spliced: the first log only. Twice: both, but not the stretch held back.
    assert kinds(once) == [(600, "splice"), (660, "splice"), (3298, "run join")]
    assert kinds(twice) == [(600, "splice"), (660, "splice"), (1200, "splice"), (1320, "splice"),
                            (3298, "run join")]
