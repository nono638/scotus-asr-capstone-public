"""Word times repaired from other engines' times (tools/retime_words.py, tools/retime_aligned.py)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import retime_aligned  # noqa: E402
import retime_words  # noqa: E402

SENTENCE = "the court held that the statute did not reach conduct outside the state at all".split()


def donor(start: float = 10.0, step: float = 0.5):
    return [(w, start + i * step, start + i * step + 0.3) for i, w in enumerate(SENTENCE)]


def test_matching_words_take_the_donor_time():
    new, anchored = retime_words.borrow(SENTENCE, [donor()], 0.0, 60.0)
    assert anchored == len(SENTENCE)
    assert [s for s, _ in new] == [10.0 + i * 0.5 for i in range(len(SENTENCE))]


def test_a_word_the_donor_lacks_sits_between_its_neighbours():
    words = SENTENCE[:5] + ["frankly"] + SENTENCE[5:]
    new, anchored = retime_words.borrow(words, [donor()], 0.0, 60.0)
    assert anchored == len(SENTENCE)
    assert new[4][0] <= new[5][0] <= new[6][0]


def test_a_short_chance_match_far_away_is_not_an_anchor():
    # Only two words in a row match, under MIN_RUN, so nothing is anchored.
    found = retime_words.anchors(["at", "all"], [donor()], 0.0, 60.0)
    assert found == {}


def test_time_never_runs_backwards():
    twice = SENTENCE + SENTENCE          # the second copy has no later donor words to take
    new, _ = retime_words.borrow(twice, [donor()], 0.0, 60.0)
    starts = [s for s, _ in new]
    assert starts == sorted(starts)


def test_repair_keeps_a_good_time_and_moves_a_stacked_one():
    # The aligner's own times: right for the first half, then every word on one instant.
    own = [(10.0 + i * 0.5 + 0.1, 10.0 + i * 0.5 + 0.4) for i in range(8)] + [(14.0, 14.0)] * (len(SENTENCE) - 8)
    new, changed = retime_aligned.repair(SENTENCE, own, [donor()], 0.0, 60.0)
    assert changed[:8] == [False] * 8 and new[:8] == own[:8]
    assert not any(changed[8:12])            # still within AGREE of the truth
    assert all(changed[-2:])                 # the last words were over 2 s early
    assert abs(new[-1][0] - (10.0 + (len(SENTENCE) - 1) * 0.5)) < 0.01


def test_repair_leaves_a_word_no_donor_wrote_where_it_fits():
    words = SENTENCE[:5] + ["frankly"] + SENTENCE[5:]
    own = [(10.0 + i * 0.5, 10.0 + i * 0.5 + 0.3) for i in range(5)] + [(12.4, 12.45)] + \
          [(10.0 + i * 0.5, 10.0 + i * 0.5 + 0.3) for i in range(5, len(SENTENCE))]
    new, changed = retime_aligned.repair(words, own, [donor()], 0.0, 60.0)
    assert not any(changed)
    assert new[5] == (12.4, 12.45)
