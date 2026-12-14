"""The "Which engines tidy speech" page (once "Language-model smoothing"): which example pairs the rule picks.

tools/smoothing_page.py chooses the examples in code so the page rebuilds the same
way. These tests give the rule a small table and check what it takes and leaves.
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

from smoothing_page import PER_DATASET, around, named, pick_examples  # noqa: E402


def row(case, recording, corpus="scotus", **changes):
    """One judged pair. The letter of the case id gives its direction."""
    letter = case[0]
    base = {"case": case, "letter": letter, "corpus": corpus, "recording": recording, "swap_of": "",
            "confidence": 4, "reference_looks_tidied_or_wrong": "no", "type": "other_word",
            "parakeet": "matches" if letter == "B" else "literal",
            "other": "smoothed" if letter == "B" else "matches",
            "smoothing_type": "restart_or_filler_deleted" if letter == "B" else "none"}
    return {**base, **changes}


def picked(rows, excluded=()):
    return pick_examples(pd.DataFrame(rows), excluded)


def test_a_takes_only_sure_cases_whose_labels_agree_with_the_heading():
    got = picked([
        row("A0001", "r1"),
        row("A0002", "r2", confidence=3),                               # not sure enough
        row("A0003", "r3", reference_looks_tidied_or_wrong="yes"),      # the reference is doubted
        row("A0004", "r4", parakeet="smoothed"),                        # Parakeet was not literal
        row("A0005", "r5", other="other_error"),                        # the other engine did not match
        row("A0006", "r6", swap_of="A0001"),                            # a swapped repeat
        row("A0007", "r7", parakeet="other_error"),
    ])
    assert got["A"]["scotus"] == ["A0001", "A0007"]     # literal before other_error


def test_a_puts_non_words_first_names_last_and_uses_each_recording_once():
    got = picked([
        row("A0001", "r1", type="name"),
        row("A0002", "r2", type="other_word"),
        row("A0003", "r3", type="non_word"),
        row("A0004", "r3", type="non_word"),            # the same recording as A0003
    ])
    chosen = got["A"]["scotus"]
    assert len(chosen) == 3 and chosen[-1] == "A0001" and chosen[1] == "A0002"
    assert chosen[0] in ("A0003", "A0004")


def test_a_stops_at_the_most_for_a_data_set_and_keeps_data_sets_apart():
    rows = [row(f"A{k:04d}", f"r{k}") for k in range(1, 8)] + [row("A0100", "c1", corpus="coraal")]
    got = picked(rows)
    assert len(got["A"]["scotus"]) == PER_DATASET and got["A"]["coraal"] == ["A0100"]


def test_b_spreads_the_smoothing_types_and_shows_one_deleted_restart():
    rows = [row(f"B{k:04d}", f"r{k}") for k in range(1, 9)]             # eight deleted restarts
    rows += [row("B0020", "r20", smoothing_type="usual_word"),
             row("B0021", "r21", smoothing_type="grammar_fixed"),
             row("B0022", "r22", smoothing_type="usual_word", other="literal")]     # not called smoothed
    got = picked(rows)["B"]["scotus"]
    restarts = [c for c in got if c < "B0020"]
    assert len(restarts) == 1 and "B0020" in got and "B0021" in got and "B0022" not in got
    assert got.index("B0020") < got.index(restarts[0])  # the rarer kinds come first


def test_b_prefers_a_repeated_word_dropped_for_its_deleted_restart():
    got = picked([row("B0001", "r1", type="small_word_dropped"), row("B0002", "r2", type="repeat_dropped")])
    assert got["B"]["scotus"] == ["B0002"]


def test_c_allows_confidence_three_and_puts_a_doubted_reference_first():
    got = picked([
        row("C0001", "r1", confidence=3),
        row("C0002", "r2", corpus="coraal", confidence=3, reference_looks_tidied_or_wrong="yes"),
        row("C0003", "r3", corpus="edacc", confidence=2),               # a guess: left out
        row("C0004", "r4", corpus="edacc", confidence=3, parakeet="smoothed"),
    ])
    assert got["C"] == ["C0002", "C0001"]


def test_an_excluded_case_is_never_picked():
    rows = [row("A0001", "r1"), row("A0002", "r2")]
    assert picked(rows, excluded={"A0001": "read and taken out"})["A"]["scotus"] == ["A0002"]


def test_the_same_table_gives_the_same_examples_in_any_row_order():
    rows = [row(f"A{k:04d}", f"r{k}") for k in range(1, 12)]
    assert picked(rows) == picked(rows[::-1])


def test_context_is_cut_to_a_few_words_and_the_reason_names_the_engines():
    cut = around("one two three four [[the spot]] five six seven", 2)
    assert cut == {"before": "… three four", "mark": "the spot", "after": "five six …"}
    assert around("a [[]] b", 3) == {"before": "a", "mark": "", "after": "b"}
    said = named("Engine 1 wrote it. Engine 2's version differs.", {"engine_1": "Whisper", "engine_2": "Parakeet"})
    assert said == "Whisper wrote it. Parakeet's version differs."
