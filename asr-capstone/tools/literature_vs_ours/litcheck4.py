"""Earnings-22 Subset 10 against both human references, on the runs the line-up uses now.

Added 8 Dec 2026 for the McNamara/Heuser row of findings/literature-vs-ours/claims.csv.
findings/earnings22/subset10-two-references.csv (tools/subset10_two_refs.py, 1 Nov 2026)
was made from the older runs (Whisper before W1, Parakeet's -reread, Qwen3 before its
re-decode) and before the "hm" rule. This scores the same ten calls the same way
(score_case, both references, every rule) but takes each engine's run from tools/lineup.py,
Nemotron included. It only prints; it writes nothing.

    ..\\.venv\\Scripts\\python.exe tools/literature_vs_ours/litcheck4.py   (processor only, a few minutes)
"""
import sys
from pathlib import Path

import pandas as pd
import yaml

CAP = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CAP / "pipeline"))
sys.path.insert(0, str(CAP / "tools"))
from lineup import OTHER_RUNS  # noqa: E402
from scotus_asr.asr.base import AsrResult, Segment  # noqa: E402
from scotus_asr.config import ScoringSettings  # noqa: E402
from scotus_asr.corpora.earnings22 import Earnings22Corpus  # noqa: E402
from scotus_asr.scoring.metrics import score_case  # noqa: E402
from scotus_asr.stages import _load_asr_result  # noqa: E402

ROOT = Path("D:/asr-corpora/earnings22")
RUNS = OTHER_RUNS["earnings22"]
corpus = Earnings22Corpus(ROOT, split="subset10")
recs = corpus.recordings()
print(len(recs), "calls,", round(sum(r.audio_minutes for r in recs) / 60, 1), "hours")
print("runs:", RUNS)
rows = []


def settings(run_dir: Path) -> ScoringSettings:
    cfg = run_dir / "config_used.yaml"
    if not cfg.exists():  # Qwen3's -reread run has none; the scoring settings are the defaults
        return ScoringSettings()
    return ScoringSettings(**yaml.safe_load(cfg.read_text(encoding="utf-8")).get("scoring", {}))


def add(who, rec, result, scoring):
    for ref_name, ref in (("verbatim", corpus.reference(rec)), ("clean", corpus.nonverbatim_reference(rec))):
        for r in score_case(ref, result, scoring, rec.audio_minutes).rows:
            rows.append({"who": who, "call": rec.id, "reference": ref_name, "rule": r.normalizer,
                         "errors": r.substitutions + r.deletions + r.insertions, "ref_words": r.reference_tokens})


for engine, run in RUNS.items():
    run_dir = ROOT / "runs" / run
    sc = settings(run_dir)
    for rec in recs:
        add(engine, rec, _load_asr_result(next((run_dir / "asr").glob(f"{rec.id}.*.json"))), sc)

sc = settings(ROOT / "runs" / RUNS["Whisper"])
for rec in recs:
    text = corpus.nonverbatim_reference(rec).full_text(include_speakers=False)
    secs = rec.audio_minutes * 60
    add("Clean transcriber", rec, AsrResult(rec.id, "clean", "nlp", [Segment(0, 0.0, secs, text, [])], secs), sc)

t = pd.DataFrame(rows)
g = t.groupby(["who", "rule", "reference"])[["errors", "ref_words"]].sum()
g["wer"] = (100 * g.errors / g.ref_words).round(2)
wide = g.wer.unstack("reference")
wide["moves"] = (wide["verbatim"] - wide["clean"]).abs().round(2)
pd.set_option("display.width", 200)
print(wide.to_string())
