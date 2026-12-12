"""The site's "Show normalized text" box: which normalized forms the builders send.

The pages lower-case a word and drop its punctuation themselves, so the builders
only list the words that need more than that.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

from build_explorer import usual_forms  # noqa: E402
from build_site import normalized_forms, plain, with_normalized, word_forms  # noqa: E402


def test_only_words_the_page_cannot_work_out_are_listed():
    words = ["Well,", "uh,", "I", "don't", "know."]
    forms = normalized_forms(words)
    # "Well," and "know." only lose a capital and punctuation: the page does that.
    assert forms == {"1": "", "3": "do not"}
    assert plain("Well,") == "well" and plain("know.") == "know"


def test_a_word_outside_ascii_is_always_listed():
    assert normalized_forms(["café"]) == {"0": "cafe"}


def test_card_lines_get_their_forms():
    timed = with_normalized({"who": "Whisper", "w": [["It's", 0.0, 0.2], ["fine.", 0.2, 0.5, 1]]})
    assert timed["n"] == {"0": "it is"}
    text = with_normalized({"who": "Record", "before": "He said,", "mark": "Don't", "after": ""})
    assert text["norm"] == {"before": "he said", "mark": "do not", "after": ""}


def test_word_forms_keeps_one_slot_per_word():
    # "health care" scored as one token: the second word has nothing left.
    assert word_forms(["health", "care", "now"], ["healthcare", "now"], [0, 2]) == ["healthcare", "", "now"]


def test_usual_forms_are_stored_once_per_word():
    record = (["I", "don't", "um", "know"], ["i", "do not", "", "know"])
    engine = (["i", "don't", "know"], ["i", "do not", "know"])
    assert usual_forms([record, engine]) == {"don't": "do not", "um": ""}
