"""put_words_in_order: a segment's first word may not start before the word before it ends."""

from scotus_asr.asr.base import Segment, Word
from scotus_asr.asr.faster_whisper_engine import put_words_in_order


def test_first_word_of_a_segment_is_moved_to_the_end_of_the_word_before():
    segments = [Segment(0, 0.0, 2.0, "a b", [Word(" a", 0.0, 0.5, None), Word(" b", 0.6, 1.9, None)]),
                Segment(1, 2.0, 4.0, "c d", [Word(" c", 1.5, 2.4, None), Word(" d", 2.5, 3.0, None)])]
    assert put_words_in_order(segments) == 1
    c = segments[1].words[0]
    assert (c.text, c.start, c.end) == (" c", 1.9, 2.4)
    assert [w.text for s in segments for w in s.words] == [" a", " b", " c", " d"]


def test_a_word_ending_before_the_new_start_gets_a_zero_length():
    segments = [Segment(0, 0.0, 2.0, "a", [Word(" a", 0.0, 2.0, None)]),
                Segment(1, 2.0, 4.0, "b", [Word(" b", 1.6, 1.8, None)])]
    put_words_in_order(segments)
    b = segments[1].words[0]
    assert (b.start, b.end) == (2.0, 2.0)


def test_words_already_in_order_are_left_alone():
    words = [Word(" a", 0.0, 0.5, None), Word(" b", 0.5, 1.0, None)]
    segments = [Segment(0, 0.0, 1.0, "a b", list(words))]
    assert put_words_in_order(segments) == 0
    assert segments[0].words == words
