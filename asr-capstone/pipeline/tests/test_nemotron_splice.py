"""Where a whole hole goes back in (tools/nemotron_splice.py, 8 Dec 2026).

A stretch where Nemotron kept no word has nothing to take out; its new words go in by the
alignment, not by the old words' times. Earnings-22 4430051: the first Nemotron word timed
after 120 s was tied to the record's first minute, so placing the 120-240 s stretch by time
put it inside the 0-60 s stretch's block and the splice stopped.
"""

import sys
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import nemotron_splice as ns  # noqa: E402

# Record: 300 words, one a second. Nemotron: 70 words, all tied to the record's first
# 60 words (the last ten as extra words), then nothing until record word 240.
TIMES = [float(i) for i in range(300)]
CHUNKS = [("equal", 0, 60, 0, 60), ("insert", 60, 60, 60, 70), ("delete", 60, 240, 70, 70),
          ("equal", 240, 300, 70, 130)]
AL = NS(reference=NS(source_index=list(range(300))), hypothesis=NS(source_index=list(range(130))),
        chunks=[NS(kind=k, ref_start=a, ref_end=b, hyp_start=c, hyp_end=d) for k, a, b, c, d in CHUNKS])
# The extra words carry times from minute 2, as the hole scrambles them.
WORDS = [NS(start=float(i)) for i in range(60)] + [NS(start=120.5)] * 10 + [NS(start=240.0 + i) for i in range(60)]
LINED = {ns.ENGINE: (None, None, AL, WORDS)}


def test_a_whole_hole_goes_after_the_block_before_it():
    assert ns.aligned_block(LINED, TIMES, 120, 240) is None
    first = ns.aligned_block(LINED, TIMES, 0, 60)
    assert first == (0, 60)
    assert ns.insertion_point(LINED, TIMES, 120) == 70  # after the extra words, not among them


def test_a_hole_at_the_end_goes_last():
    assert ns.insertion_point(LINED, TIMES, 400) == len(WORDS)


def test_a_redo_no_better_is_held_back(tmp_path):
    score = tmp_path / "broken-redo-nemotron.csv"
    score.write_text(f"stretch,new_errors,{ns.ENGINE}_errors\nbetter,5,90\nsame,60,60\nworse,146,111\n")
    run = tmp_path / "run-broken-nemotron"
    stretches = [{"docket": k, "corpus": "edacc", "recording": "x", "s": 0, "e": 60, "run": run, "score": score}
                 for k in ("better", "same", "worse", "unscored")]
    keep, held = ns.held_back(stretches)
    assert [d["docket"] for d in keep] == ["better"]
    assert [h["stretch"] for h in held] == ["same", "worse", "unscored"]
    assert held[-1]["action"] == "held back: not scored"
