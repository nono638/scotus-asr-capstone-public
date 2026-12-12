"""Joining overlapping pieces by matching their words (scotus_asr/asr/stitch.py)."""

from scotus_asr.asr.base import Word
from scotus_asr.asr.parakeet_engine import keep_window
from scotus_asr.asr.stitch import Stitcher, join_point, plain


def words(spec):
    """'this@547.2 is@547.5' -> Words; each lasts 0.2 s."""
    out = []
    for item in spec.split():
        text, at = item.split("@")
        out.append(Word(" " + text, float(at), float(at) + 0.2))
    return out


def joined(left, right, shared_from, shared_until):
    j = join_point(left, right, shared_from, shared_until)
    return [plain(w.text) for w in left[:j.left_keep] + right[j.right_from:]], j


# Canary's EDACC-C22 case: pieces 512-552 s and 544-584 s, middle of the overlap 548 s.
# The earlier piece times "not" just after 548 and the later piece just before it.
LEFT = words("i@545.0 just@545.4 thought@546.0 this@547.2 is@547.6 not@548.1 for@549.5 me@549.9")
RIGHT = words("just@545.5 thought@546.1 this@547.3 is@547.6 not@547.9 for@548.6 me@549.0 and@550.5 then@551.0")


def test_old_rule_loses_the_word():
    keep = [w for w in LEFT if 512 + 0 <= w.start < keep_window(512, 16, 1000, 40, 8)[1]]
    take = [w for w in RIGHT if keep_window(544, 17, 1000, 40, 8)[0] <= w.start]
    assert "not" not in [plain(w.text) for w in keep + take]


def test_text_join_keeps_it_once():
    got, j = joined(LEFT, RIGHT, 544.0, 552.0)
    assert j.how == "text"
    assert got == ["i", "just", "thought", "this", "is", "not", "for", "me", "and", "then"]


def test_nothing_doubled_when_both_pieces_agree():
    left = words("a@540 b@545 c@546 d@547 e@549 f@550")
    right = words("c@546.1 d@547.1 e@549.1 f@550.1 g@553 h@556")
    got, _ = joined(left, right, 544.0, 552.0)
    assert got == ["a", "b", "c", "d", "e", "f", "g", "h"]


def test_silent_overlap_falls_back_to_time():
    left = words("one@540 two@543")
    right = words("three@553 four@555")
    got, j = joined(left, right, 544.0, 552.0)
    assert j.how == "time" and got == ["one", "two", "three", "four"]


def test_same_phrase_far_apart_is_not_a_match():
    # "you know" at 544 in the earlier piece and at 553 in the later: not the same words.
    left = words("so@543 you@544 know@544.4 then@545")
    right = words("well@551 you@553 know@553.3 right@554")
    _, j = joined(left, right, 544.0, 552.0)
    assert j.how == "time"


def test_punctuation_and_case_do_not_block_a_match():
    left = [Word(" This", 547.2, 547.4), Word(" is", 547.6, 547.8), Word(" not,", 548.1, 548.3)]
    right = [Word(" this", 547.3, 547.5), Word(" is", 547.6, 547.8), Word(" not", 547.9, 548.0),
             Word(" for", 548.6, 548.8)]
    got, j = joined(left, right, 544.0, 552.0)
    assert j.how == "text" and got == ["this", "is", "not", "for"]


def test_stitcher_three_pieces_and_saved_pieces(tmp_path):
    s = Stitcher(40.0, 8.0, 100.0)
    assert s.add(0, 0.0, words("a@1 b@20 c@33 d@35 e@37")) is None
    first = s.add(1, 32.0, words("c@33.1 d@35.1 e@37.1 f@50 g@66 h@69"))
    second = s.add(2, 64.0, words("g@66.1 h@69.1 i@80 j@99"))
    last = s.finish()
    text = [plain(w.text) for seg in (first, second, last) for w in seg.words]
    assert text == list("abcdefghij")
    assert [seg.index for seg in (first, second, last)] == [0, 1, 2]
    s.save(tmp_path / "x.pieces.jsonl")
    lines = (tmp_path / "x.pieces.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 4 and '"how": "text"' in lines[-1]


def test_empty_piece_in_the_middle():
    s = Stitcher(40.0, 8.0, 100.0)
    s.add(0, 0.0, words("a@1 b@20"))
    first = s.add(1, 32.0, [])
    assert [plain(w.text) for w in first.words] == ["a", "b"]
    assert s.add(2, 64.0, words("c@70 d@90")) is None   # the empty piece has nothing to give
    assert [plain(w.text) for w in s.finish().words] == ["c", "d"]
