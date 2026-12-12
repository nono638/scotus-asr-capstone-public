"""The RunPod Nemotron runner, tested without a network, a GPU or a key.

Every part that decides something - when to stop spending, which seconds each piece
keeps, whose words get which time, what is left after a crash, whether the pod is
always terminated - is checked here, so the only things left for the paid smoke test
are the ones that need the real model.
"""

from __future__ import annotations

import base64
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from scotus_asr.asr.base import Word
from scotus_asr.asr.parakeet_engine import keep_window
from scotus_asr.config import AsrSettings
from scotus_asr.remote import keys
from scotus_asr.remote.budget import BudgetGuard, can_start
from scotus_asr.remote.chunks import Piece, plan_pieces
from scotus_asr.remote.nemotron_client import (Answer, FatalError, RetryableError,
                                               attach_times, clean_text, parse_reply)
from scotus_asr.remote.pod import PodSession, create_body
from scotus_asr.remote.runpod_api import Balance, NoCapacity
from scotus_asr.remote.runner import engine_name, transcribe_piece
from scotus_asr.remote.work import WorkSet
from scotus_asr.stages import _load_asr_result
from scotus_asr.store import atomic_write_json

FAKE_KEY = "rpa_" + "A1b2C3d4" * 6


# --- keys -------------------------------------------------------------------------

def test_key_is_picked_out_of_a_note(tmp_path, monkeypatch):
    monkeypatch.delenv("RUNPOD_API_KEY", raising=False)
    monkeypatch.setattr(keys, "_cached", [])
    path = tmp_path / "RunPod API.txt"
    path.write_text(f"RunPod key for the capstone:\n  {FAKE_KEY}  \n", encoding="utf-8")
    assert keys.api_key(path) == FAKE_KEY


def test_environment_wins_and_missing_key_names_the_file(tmp_path, monkeypatch):
    monkeypatch.setattr(keys, "_cached", [])
    monkeypatch.setenv("RUNPOD_API_KEY", FAKE_KEY)
    assert keys.api_key(tmp_path / "absent.txt") == FAKE_KEY
    monkeypatch.setattr(keys, "_cached", [])
    monkeypatch.delenv("RUNPOD_API_KEY")
    with pytest.raises(SystemExit, match="absent.txt"):
        keys.api_key(tmp_path / "absent.txt")


def test_the_key_never_appears_in_descriptions_or_scrubbed_text():
    assert FAKE_KEY not in keys.describe(FAKE_KEY)
    assert "looks like a RunPod key" in keys.describe(FAKE_KEY)
    message = f"GET https://api.runpod.io/graphql?api_key={FAKE_KEY} failed"
    assert FAKE_KEY not in keys.scrub(message)
    assert "other-secret" not in keys.scrub("x other-secret y", "other-secret")


# --- budget -----------------------------------------------------------------------

def test_balance_is_estimated_between_readings():
    guard = BudgetGuard(rate_per_hour=2.0)
    guard.start(Balance(10.0, 0.0, read_at=0.0), now=0.0)
    assert guard.estimated_balance(1800) == pytest.approx(9.0)
    assert guard.spent(1800) == pytest.approx(1.0)


def test_guard_stops_at_the_floor_the_cap_the_clock_and_a_stall():
    guard = BudgetGuard(rate_per_hour=2.0, floor=0.5, max_spend=3.0, max_hours=4)
    guard.start(Balance(10.0, 0.0, 0.0), now=0.0)
    assert guard.check(60) == (False, "")
    stop, why = guard.check(1.6 * 3600)
    assert stop and "spent" in why
    guard = BudgetGuard(rate_per_hour=2.0, floor=0.5)
    guard.start(Balance(1.0, 0.0, 0.0), now=0.0)
    stop, why = guard.check(0.3 * 3600)
    assert stop and "floor" in why
    guard = BudgetGuard(rate_per_hour=1.0, max_hours=2)
    guard.start(Balance(20.0, 0.0, 0.0), 0.0)
    assert guard.check(2 * 3600 + 1)[0]
    guard = BudgetGuard(rate_per_hour=1.0, stall_minutes=15)
    guard.start(Balance(20.0, 0.0, 0.0), 0.0)
    guard.progress(100.0)
    assert not guard.check(100 + 14 * 60)[0]
    assert guard.check(100 + 16 * 60)[0]


def test_reported_spend_rate_is_used_when_higher():
    guard = BudgetGuard(rate_per_hour=1.0)
    guard.start(Balance(10.0, 3.0, 0.0), 0.0)  # something else is running too
    assert guard.estimated_balance(3600) == pytest.approx(7.0)


def test_can_start_needs_an_hour_plus_the_floor():
    assert not can_start(Balance(2.0, 0, 0), 1.69, 0.5)[0]
    assert can_start(Balance(2.5, 0, 0), 1.69, 0.5)[0]


# --- pieces -------------------------------------------------------------------------

@pytest.mark.parametrize("total", [30.0, 279.5, 280.0, 600.0, 3600.0, 4987.3])
def test_no_second_falls_between_pieces(total):
    """Every second is kept by a piece, and away from the end by exactly one.

    A recording just over a piece long (279.5, 280) gets a short last piece, as the
    Qwen3 engine cuts it; then the first piece keeps to its own end and the two
    overlap by a few seconds. That is Qwen3's behaviour too, kept the same on
    purpose, and the seam code drops the words both wrote.
    """
    pieces = plan_pieces("x", total)
    windows = [keep_window(p.offset, p.index, total, 280.0, 8.0) for p in pieces]
    assert windows[0][0] == 0.0
    for (_, until), (start, _) in zip(windows, windows[1:]):
        assert until >= start - 1e-9
    if total > 600:
        for (_, until), (start, _) in zip(windows[:-2], windows[1:-1]):
            assert until == pytest.approx(start)
    assert windows[-1][1] >= total - 1.0
    assert all(p.seconds <= 280.0 for p in pieces)


def test_pieces_match_the_qwen3_loop():
    pieces = plan_pieces("x", 3600.0)
    assert [p.offset for p in pieces[:3]] == [0.0, 272.0, 544.0]
    assert len(pieces) == 14  # 0, 272, ..., 3536; the Qwen3 engine cuts the same


# --- answers ------------------------------------------------------------------------

CARD_REPLY = {
    "choices": [{"message": {"content": "<spk:0> Mr. Chief Justice, and may it please the Court."}}],
    "usage": {"completion_tokens": 18},
    "ctc_timestamps": {
        "words": [{"word": "mr", "start": 0.5, "end": 0.7, "speaker": 0},
                  {"word": "chief", "start": 0.7, "end": 1.0, "speaker": 0},
                  {"word": "justice", "start": 1.0, "end": 1.5, "speaker": 0},
                  {"word": "and", "start": 1.6, "end": 1.7, "speaker": 0},
                  {"word": "may", "start": 1.7, "end": 1.9, "speaker": 0},
                  {"word": "it", "start": 1.9, "end": 2.0, "speaker": 0},
                  {"word": "please", "start": 2.0, "end": 2.3, "speaker": 0},
                  {"word": "the", "start": 2.3, "end": 2.4, "speaker": 0},
                  {"word": "court", "start": 2.4, "end": 2.9, "speaker": 0}],
        "error": None,
    },
}


def test_reply_keeps_the_texts_words_and_takes_the_alignments_times():
    answer = parse_reply(CARD_REPLY, offset=100.0)
    assert answer.text == "Mr. Chief Justice, and may it please the Court."
    assert [w.text for w in answer.words][:3] == [" Mr.", " Chief", " Justice,"]
    assert answer.words[0].start == pytest.approx(100.5)
    assert answer.words[-1].end == pytest.approx(102.9)
    assert answer.timed_words == 9 and answer.interpolated_words == 0
    assert answer.alignment_error is None and answer.output_tokens == 18


def test_words_the_alignment_missed_are_placed_between_neighbours():
    aligned = [{"word": "one", "start": 1.0, "end": 1.2}, {"word": "four", "start": 4.0, "end": 4.2}]
    words, timed, guessed = attach_times(["One", "two", "three", "four."], aligned, 0.0)
    assert (timed, guessed) == (2, 2)
    assert 1.2 <= words[1].start < words[2].start < 4.0
    starts = [w.start for w in words]
    assert starts == sorted(starts)


def test_no_alignment_spreads_words_over_the_piece_and_says_so():
    words, timed, guessed = attach_times(["a", "b", "c", "d"], [], 10.0, seconds=8.0)
    assert (timed, guessed) == (0, 4)
    assert words[0].start == 10.0 and words[-1].end == 18.0


def test_special_tags_are_removed():
    assert clean_text("<spk:1> Yes. <noise> No ") == "Yes. No"


# --- the ledger: resume and assembly -------------------------------------------------

def _work(tmp_path, total=600.0) -> WorkSet:
    from scotus_asr.remote.chunks import plan_path

    run, cut = tmp_path / "run", tmp_path / "cut"
    run.mkdir()
    (run / "jobs.json").write_text(json.dumps([{"docket": "21-1", "audio": "x.mp3"}]),
                                   encoding="utf-8")
    pieces = plan_pieces("21-1", total)
    atomic_write_json(plan_path(cut, "21-1"), {
        "docket": "21-1", "total_seconds": total, "pieces": [vars(p) for p in pieces]})
    return WorkSet(run, cut, engine_name("verbatim", "bf16"),
                   "nvidia/x", {"chunk_seconds": 280.0, "overlap_seconds": 8.0})


def _answer(piece: Piece) -> dict:
    # A word every 2 seconds across the whole piece, text naming its time.
    words = []
    t = piece.offset
    while t < piece.offset + piece.seconds - 0.5:
        words.append({"text": f" w{int(t)}", "start": round(t, 3), "end": round(t + 0.4, 3),
                      "probability": None})
        t += 2.0
    return {"text": "".join(w["text"] for w in words).strip(), "words": words,
            "latency": 3.0, "temperature": 0.0, "compression_ratio": 1.0}


def test_resume_sends_only_what_is_missing_and_assembly_keeps_each_word_once(tmp_path):
    work = _work(tmp_path)
    pending = list(work.pending())
    assert len(pending) == 3
    work.save_answer(pending[0], _answer(pending[0]))
    # A crash here; a new WorkSet reads only the files.
    again = WorkSet(work.run_dir, work.pieces_dir, work.engine, work.model, work.settings)
    left = list(again.pending())
    assert [p.index for p in left] == [1, 2]
    assert not again.assemble("21-1")
    for piece in left:
        again.save_answer(piece, _answer(piece))
    assert again.assemble("21-1")
    assert list(again.pending()) == []

    result = _load_asr_result(again.store.asr_path("21-1", again.engine))
    times = [w.start for w in result.words]
    assert times == sorted(times)
    assert len(times) == len(set(times)), "a word near a seam was kept twice"
    assert times[0] == 0.0 and times[-1] >= 596.0
    assert result.engine == "Nemotron-3.5-Transcribe-30B-A4B"
    assert result.settings["chunk_seconds"] == 280.0


def test_engine_names_carry_precision_and_prompt():
    assert engine_name("verbatim", "bf16") == "Nemotron-3.5-Transcribe-30B-A4B"
    assert engine_name("clean", "fp8") == "Nemotron-3.5-Transcribe-30B-A4B-FP8-clean"
    assert (engine_name("verbatim-numbers", "bf16", 3300.0)
            == "Nemotron-3.5-Transcribe-30B-A4B-verbatim-numbers-3300s")


def test_whole_recording_pieces_follow_nvidias_layout():
    pieces = plan_pieces("x", 5000.0, 3300.0, 5.0)
    assert [(p.offset, p.seconds) for p in pieces] == [(0.0, 3300.0), (3295.0, 1705.0)]
    assert len(plan_pieces("x", 3000.0, 3300.0, 5.0)) == 1


def test_loop_collapse_keeps_one_copy_and_leaves_real_repeats():
    from scotus_asr.remote.nemotron_client import collapse_repeats

    def words(text):
        return [Word(" " + t, float(i), i + 0.5) for i, t in enumerate(text.split())]

    looped = words("so the court held " + "that the statute applies " * 12 + "and then")
    kept, dropped = collapse_repeats(looped)
    assert dropped == 44
    assert " ".join(w.text.strip() for w in kept) == "so the court held that the statute applies and then"
    real, none = collapse_repeats(words("no, no, no, no. I think the answer is yes."))
    assert none == 0 and len(real) == 10


def test_a_run_folder_sets_its_own_prompt_and_piece_length(tmp_path):
    import argparse

    from scotus_asr.remote.__main__ import _work

    run = tmp_path / "run-x-3300s-numbers"
    run.mkdir()
    (run / "jobs.json").write_text("[]", encoding="utf-8")
    (run / "remote-run.json").write_text(json.dumps(
        {"prompt": "verbatim-numbers", "chunk_seconds": 3300, "overlap_seconds": 5,
         "pieces": str(tmp_path / "p")}), encoding="utf-8")
    args = argparse.Namespace(run=str(run), pieces=None, prompt="verbatim", precision="bf16")
    work = _work(args)
    assert args.prompt == "verbatim-numbers"
    assert work.engine == "Nemotron-3.5-Transcribe-30B-A4B-verbatim-numbers-3300s"
    assert work.settings == {"chunk_seconds": 3300.0, "overlap_seconds": 5.0}
    assert work.pieces_dir == tmp_path / "p"


def test_registry_names_the_files_and_refuses_to_transcribe():
    from scotus_asr.asr.registry import build_engine

    engine = build_engine(AsrSettings(engine="nemotron", model="Nemotron-3.5-Transcribe-30B-A4B"))
    assert engine.name == engine_name("verbatim", "bf16")
    with pytest.raises(RuntimeError, match="RunPod"):
        engine.transcribe(Path("x.mp3"), "21-1")


# --- the loop check on one piece ---------------------------------------------------

class FakeClient:
    def __init__(self, replies):
        self.replies = list(replies)
        self.temperatures = []

    def transcribe(self, audio, offset, seconds, temperature=0.0, session=None):
        self.temperatures.append(temperature)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        words = [Word(" " + t, offset + i, offset + i + 0.5) for i, t in enumerate(reply.split())]
        return Answer(text=reply, words=words, latency=1.0, timed_words=len(words))


GOOD = ("Counsel, you may proceed when ready. Thank you, Mr. Chief Justice, and may it "
        "please the Court. The question in this case is whether the statute reaches "
        "conduct that occurred before it was enacted, and we think the text answers that "
        "question plainly. Justice Kagan asked earlier about the second clause, which "
        "speaks only of pending cases, not of claims that had already been resolved.")


def test_a_looping_piece_is_decoded_again_hotter(monkeypatch):
    monkeypatch.setattr("scotus_asr.remote.runner.time.sleep", lambda s: None)
    loop = " ".join(["the partisan measure"] * 60)
    good = GOOD
    client = FakeClient([loop, good])
    answer = transcribe_piece(client, Piece("x", 0, 0.0, 280.0), b"", None)
    assert client.temperatures == [0.0, 0.2]
    assert answer["temperature"] == 0.2 and answer["requests"] == 2
    assert not answer["loop_suspected"]


def test_flaky_connection_is_retried_inside_the_piece(monkeypatch):
    monkeypatch.setattr("scotus_asr.remote.runner.time.sleep", lambda s: None)
    client = FakeClient([RetryableError("524"), RetryableError("timeout"), GOOD])
    answer = transcribe_piece(client, Piece("x", 0, 0.0, 280.0), b"", None)
    assert answer["temperature"] == 0.0 and answer["text"].startswith("Counsel")


def test_a_refused_piece_goes_up_at_once():
    client = FakeClient([FatalError("HTTP 400")])
    with pytest.raises(FatalError):
        transcribe_piece(client, Piece("x", 0, 0.0, 280.0), b"", None)


# --- the pod is always terminated ---------------------------------------------------

class FakeApi:
    def __init__(self, full=()):
        self.full = set(full)
        self.created, self.terminated = [], []

    def create_pod(self, body):
        if body["gpu"]["id"] in self.full:
            raise NoCapacity("no capacity", 400, "none free")
        self.created.append(body)
        return {"id": "pod123", "gpu": {"id": body["gpu"]["id"]}, "cost": 1.69}

    def get_pod(self, pod_id):
        return None if pod_id in self.terminated else {"id": pod_id, "status": "RUNNING", "cost": 1.69}

    def terminate_pod(self, pod_id):
        self.terminated.append(pod_id)


def test_pod_is_terminated_when_the_work_raises(tmp_path):
    api = FakeApi(full={"A"})
    with pytest.raises(ValueError):
        with PodSession(api, tmp_path, "asr-nemotron-t", "COMMUNITY", {}, gpus=["A", "B"]) as pod:
            assert pod.gpu == "B" and pod.rate == 1.69
            assert (tmp_path / "pod-state.json").exists()
            raise ValueError("something broke mid-run")
    assert api.terminated == ["pod123"]
    assert not (tmp_path / "pod-state.json").exists()


def test_pod_is_terminated_on_ctrl_c(tmp_path):
    api = FakeApi()
    with pytest.raises(KeyboardInterrupt):
        with PodSession(api, tmp_path, "asr-nemotron-t", "COMMUNITY", {}, gpus=["A"]):
            raise KeyboardInterrupt
    assert api.terminated == ["pod123"]


def test_a_pod_dearer_than_the_cap_is_terminated_at_once(tmp_path):
    from scotus_asr.remote.pod import SetupFailed

    api = FakeApi()
    with pytest.raises(SetupFailed, match="cap"):
        with PodSession(api, tmp_path, "asr-nemotron-t", "COMMUNITY", {}, gpus=["A"], max_rate=1.0):
            pass
    assert api.terminated == ["pod123"]


def test_no_community_card_falls_back_to_secure(tmp_path):
    class CommunityFull(FakeApi):
        def create_pod(self, body):
            if body["cloud"] == "COMMUNITY":
                raise NoCapacity("no capacity", 400, "none free")
            return super().create_pod(body)

    api = CommunityFull()
    with PodSession(api, tmp_path, "asr-nemotron-t", "COMMUNITY", {}, gpus=["A"],
                    wait_for_card=0, fallback_cloud="SECURE", fallback_wait=0) as pod:
        assert pod.cloud == "SECURE" and pod.pod_id == "pod123"
    assert api.terminated == ["pod123"]


def test_minutes_until_the_next_clock_time():
    from scotus_asr.remote.__main__ import _minutes_until

    assert 0 < _minutes_until("04:00") <= 24 * 60


def test_a_live_pod_from_an_earlier_run_is_reused(tmp_path):
    api = FakeApi()
    atomic_write_json(tmp_path / "pod-state.json", {"pod_id": "old1", "token": "t", "rate": 1.69})
    with PodSession(api, tmp_path, "asr-nemotron-t", "COMMUNITY", {}, gpus=["A"]) as pod:
        assert pod.reused and pod.pod_id == "old1"
    assert api.created == [] and api.terminated == ["old1"]


def test_the_create_request_carries_the_script_and_never_the_account_key(tmp_path, monkeypatch):
    monkeypatch.setenv("RUNPOD_API_KEY", FAKE_KEY)
    body = create_body("asr-nemotron-x", "GPU", "COMMUNITY", {"MODE": "serve", "VLLM_TOKEN": "t"})
    assert FAKE_KEY not in json.dumps(body)
    script = base64.b64decode(body["env"]["SETUP_B64"]).decode()
    assert "\r" not in script and script.startswith("#!/usr/bin/env bash")
    assert body["ports"] == ["8000/http", "8001/http"]
    assert body["gpu"]["minCudaVersion"] == "13.0"


@pytest.mark.skipif(shutil.which("bash") is None, reason="no bash to check the script with")
def test_the_pod_script_parses():
    script = Path(__file__).resolve().parents[1] / "scotus_asr" / "remote" / "pod_setup.sh"
    text = script.read_text(encoding="utf-8").replace("\r\n", "\n")
    done = subprocess.run(["bash", "-n"], input=text, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
