"""tools/rebuild.py, tools/catalog.py and site_stats' word ranges (23 Nov 2026)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import catalog  # noqa: E402
import rebuild  # noqa: E402
import site_stats  # noqa: E402


def good_state(src="S", judged="J"):
    return {"steps": {s.name: {"ok": True, "sources": src, "judgements": judged,
                               "print": rebuild.step_print(s, src, judged)} for s in rebuild.STEPS}}


def test_nothing_to_do_when_every_print_matches():
    assert rebuild.plan(good_state(), "S", "J")[0] == len(rebuild.STEPS)


def test_new_transcripts_start_at_the_line_ups():
    first, why = rebuild.plan(good_state(), "S2", "J")
    assert rebuild.STEPS[first].name == "lineups" and "transcripts" in why


def test_new_judgements_start_at_the_first_step_that_reads_them():
    first, _ = rebuild.plan(good_state(), "S", "J2")
    assert rebuild.STEPS[first].name == "spots"


def test_a_failed_step_runs_again():
    state = good_state()
    state["steps"]["data"]["ok"] = False
    assert rebuild.STEPS[rebuild.plan(state, "S", "J")[0]].name == "data"


def test_word_must_fit_its_number():
    s = site_stats.Stat("x", "things", "here", n=46, of=100)
    site_stats.check_word(s, "often")
    with pytest.raises(ValueError, match="outside"):
        site_stats.check_word(s, "usually")
    with pytest.raises(ValueError, match="no range"):
        site_stats.check_word(s, "nearly always")


def test_lists_of_data_sets_agree():
    assert catalog.problems() == []
    assert set(catalog.WITH_AUDIO) <= set(catalog.CORPORA)


def test_main_engines_ran_on_every_data_set():
    main = catalog.main_engines()
    assert {"Qwen3", "Whisper", "Parakeet", "Nemotron"} <= set(main)
    assert "Canary" not in main     # EdAcc only
