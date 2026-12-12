"""Broken minutes: a long drop counts in every minute it covers (tools/broken_stretches.py, 8 Dec 2026).

Until 8 Dec a non-equal stretch was booked whole on the minute of its first record word, so a
hole several minutes long showed as one broken minute and only that minute was transcribed
again (21-439 kept no Nemotron word from 2336 to 3005 s).
"""

import sys
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import broken_stretches as bs  # noqa: E402

WORDS = 300  # one record word a second: five one-minute windows


def lined_with(chunks):
    al = NS(reference=NS(source_index=list(range(WORDS))), chunks=[NS(kind=k, ref_start=a, ref_end=b,
                                                                       hyp_start=c, hyp_end=d)
                                                                    for k, a, b, c, d in chunks])
    return {"Nemotron": (None, None, al, None)}


TIMES = [float(i) for i in range(WORDS)]


def test_a_three_minute_drop_is_broken_in_all_three_minutes():
    # Words 60-239 dropped: one jiwer chunk.
    counts = bs.window_errors(lined_with([("equal", 0, 60, 0, 60), ("delete", 60, 240, 60, 60),
                                          ("equal", 240, 300, 60, 120)]), TIMES)
    assert [counts[("Nemotron", w)] for w in range(5)] == [[60, 0], [60, 60], [60, 60], [60, 60], [60, 0]]


def test_extra_words_are_spread_over_the_stretch():
    # 120 record words written as 240 engine words: 240 errors over two minutes.
    counts = bs.window_errors(lined_with([("equal", 0, 60, 0, 60), ("substitute", 60, 180, 60, 300),
                                          ("equal", 180, 300, 300, 420)]), TIMES)
    assert counts[("Nemotron", 1)][1] == 120 and counts[("Nemotron", 2)][1] == 120


def test_extra_words_alone_go_where_they_sit():
    counts = bs.window_errors(lined_with([("equal", 0, 130, 0, 130), ("insert", 130, 130, 130, 170),
                                          ("equal", 130, 300, 170, 340)]), TIMES)
    assert counts[("Nemotron", 2)][1] == 40
    assert sum(v[1] for v in counts.values()) == 40
