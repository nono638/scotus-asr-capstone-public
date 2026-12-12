"""Does Nemotron do better on whole recordings, or with written numbers? A 2x2 test.

Nemotron came last on the Supreme Court and Earnings-22 (findings/nemotron/README.md),
4-6 points worse than NVIDIA's published long-form figures for the same data sets,
where Whisper came within 1.5. Two differences from NVIDIA's set-up are suspects:

    piece length   we sent 280 s pieces (the same as Qwen3, and under RunPod's 100 s
                   proxy limit per request); NVIDIA sends 55-minute pieces with 5 s
                   of overlap, the length the model is built for
    number form    our prompt gets "six oh two" for 602; NVIDIA's own written-number
                   wording puts "numbers in their standard written form" inside the
                   prompt's Formatting field (technical report, Appendix A.1)

So the same 30 recordings (10 Supreme Court, 10 Earnings-22, 10 CORAAL, fixed seed)
are run four ways:

                        verbatim prompt          verbatim-numbers prompt
    280 s pieces        the main runs (done)     run-<corpus>-280s-numbers
    55-min pieces       run-<corpus>-3300s       run-<corpus>-3300s-numbers

    python tools/nemotron_whole_test.py            make the run folders
    python -m scotus_asr.remote prepare --run <folder>       (each 3300s folder)
    python -m scotus_asr.remote run --direct --cloud SECURE --run <first> --then ...
    python tools/nemotron_whole_test.py --score    score every folder
    python tools/nemotron_whole_test.py --report   the comparison

Folders: <corpus root>/experiments/nemotron-whole/. Writes
findings/nemotron/whole-recording-test.csv.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

CAPSTONE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lineup  # noqa: E402

PYTHON = CAPSTONE.parent / ".venv" / "Scripts" / "python.exe"
OUT = CAPSTONE / "findings" / "nemotron" / "whole-recording-test.csv"
CORPORA = ("scotus", "earnings22", "coraal")
PER_CORPUS = 10
SEED = 20261109
BASE = "Nemotron-3.5-Transcribe-30B-A4B"

#: name -> (prompt, chunk seconds, overlap seconds, engine name)
CONDITIONS = {
    "280s-numbers": ("verbatim-numbers", 280.0, 8.0, f"{BASE}-verbatim-numbers"),
    "3300s": ("verbatim", 3300.0, 5.0, f"{BASE}-3300s"),
    "3300s-numbers": ("verbatim-numbers", 3300.0, 5.0, f"{BASE}-verbatim-numbers-3300s"),
}


def root(corpus: str) -> Path:
    return lineup.scotus_root() if corpus == "scotus" else lineup.corpus_root(corpus)


def main_run(corpus: str) -> Path:
    name = "run-scotus250-nemotron" if corpus == "scotus" else f"run-{corpus}-nemotron"
    return root(corpus) / "runs" / name


def experiment_dir(corpus: str) -> Path:
    return root(corpus) / "experiments" / "nemotron-whole"


def chosen(corpus: str) -> list[dict]:
    """The same 10 recordings every time: a fixed seed over the main run's jobs."""
    jobs = json.loads((main_run(corpus) / "jobs.json").read_text(encoding="utf-8"))
    return sorted(random.Random(SEED).sample(jobs, PER_CORPUS), key=lambda j: j["docket"])


def make() -> None:
    for corpus in CORPORA:
        jobs = chosen(corpus)
        for name, (prompt, chunk, overlap, engine) in CONDITIONS.items():
            run = experiment_dir(corpus) / f"run-{corpus}-{name}"
            (run / "reference").mkdir(parents=True, exist_ok=True)
            out = []
            for job in jobs:
                source = main_run(corpus) / "reference" / f"{job['docket']}.json"
                target = run / "reference" / source.name
                if not target.exists():
                    shutil.copy2(source, target)
                out.append({**job, "reference": str(target)})
            (run / "jobs.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
            pieces = (main_run(corpus).parent / "nemotron-pieces" if chunk == 280.0
                      else experiment_dir(corpus) / f"nemotron-pieces-{int(chunk)}s")
            (run / "remote-run.json").write_text(json.dumps({
                "prompt": prompt, "chunk_seconds": chunk, "overlap_seconds": overlap,
                "pieces": str(pieces), "experiment": "tools/nemotron_whole_test.py",
            }, indent=1), encoding="utf-8")
            dockets = "".join(f"    - {json.dumps(j['docket'])}\n" for j in out)
            (run / "score-cases.yaml").write_text(
                "# Written by tools/nemotron_whole_test.py\n"
                f"paths:\n  runs_dir: {json.dumps(str(experiment_dir(corpus)))}\n"
                f"asr:\n  engine: nemotron\n  model: {engine}\n"
                f"corpus:\n  recordings:\n{dockets}", encoding="utf-8")
            print(f"{run}: {len(out)} recordings, {prompt}, {chunk:.0f} s pieces")


def score() -> None:
    for corpus in CORPORA:
        for name in CONDITIONS:
            run = experiment_dir(corpus) / f"run-{corpus}-{name}"
            configs = ["--config", "config/nemotron.yaml"]
            if corpus != "scotus":
                configs += ["--config", f"config/corpora/{corpus}.yaml"]
            configs += ["--config", str(run / "score-cases.yaml")]
            done = subprocess.run([str(PYTHON), "-m", "scotus_asr.cli", "score", *configs,
                                   "--run-id", run.name], cwd=CAPSTONE / "pipeline",
                                  capture_output=True, text=True, encoding="utf-8",
                                  errors="replace")
            print(f"{run.name}: {done.stdout.strip().splitlines()[-1] if done.stdout.strip() else done.stderr[-300:]}")


# --- the comparison -----------------------------------------------------------------

DIGIT = re.compile(r"\d")


def breakdown(run_dir: Path, engine: str, docket: str) -> dict:
    """Standard-rule errors on one recording, split into the kinds that matter here."""
    sys.path.insert(0, str(CAPSTONE / "pipeline"))
    from scotus_asr.model_sets import ModelRun
    from scotus_asr.scoring.align import align_words
    from scotus_asr.scoring.metrics import drop_ignored
    from scotus_asr.stages import _load_asr_result
    from scotus_asr.transcripts.model import Transcript

    run = ModelRun("x", run_dir, engine)
    t = Transcript.from_dict(json.loads(run.reference_file(docket).read_text(encoding="utf-8")))
    words = drop_ignored(_load_asr_result(run.asr_file(docket)).words, t.ignore)
    a = align_words(t.full_text().split(), [w.text for w in words], "standard", harmonise=False)
    c = Counter(ref=len(a.reference.tokens), errors=a.substitutions + a.deletions + a.insertions)
    for ch in a.chunks:
        kind = getattr(ch.kind, "value", ch.kind)
        if kind == "equal":
            continue
        ref = a.reference.tokens[ch.ref_start:ch.ref_end]
        hyp = a.hypothesis.tokens[ch.hyp_start:ch.hyp_end]
        if any(DIGIT.search(x) for x in ref + hyp):
            c["number_errors"] += max(len(ref), len(hyp))
        elif kind == "delete" and len(ref) >= 10:
            c["long_skip_words"] += len(ref)
    return c


def report() -> None:
    rows = []
    for corpus in CORPORA:
        dockets = [j["docket"] for j in chosen(corpus)]
        conditions = {"280s": (main_run(corpus), BASE)}
        for name, (_, _, _, engine) in CONDITIONS.items():
            conditions[name] = (experiment_dir(corpus) / f"run-{corpus}-{name}", engine)
        for name, (run_dir, engine) in conditions.items():
            scores = {}
            path = run_dir / "results" / "scores.csv"
            if path.exists():
                with open(path, encoding="utf-8") as stream:
                    for row in csv.DictReader(stream):
                        if row["docket"] in dockets:
                            scores.setdefault(row["normalizer"], []).append(float(row["wer"]) * 100)
            have = [d for d in dockets if (run_dir / "asr" / f"{d}.{engine}.json").exists()]
            total = Counter()
            for d in have:
                total.update(breakdown(run_dir, engine, d))
            ref = total["ref"] or 1
            row = {"dataset": corpus, "condition": name, "recordings": len(have)}
            for rule in ("standard", "lowercase_nopunct", "verbatim"):
                vals = scores.get(rule, [])
                row[rule] = round(sum(vals) / len(vals), 2) if vals else ""
            row["number_error_pct"] = round(100 * total["number_errors"] / ref, 2)
            row["long_skip_pct"] = round(100 * total["long_skip_words"] / ref, 2)
            rows.append(row)
            print(f"{corpus:10s} {name:14s} {row['recordings']:3d}  std {row['standard']!s:>6s}  "
                  f"lnp {row['lowercase_nopunct']!s:>6s}  verb {row['verbatim']!s:>6s}  "
                  f"numbers {row['number_error_pct']:5.2f}%  long skips {row['long_skip_pct']:5.2f}%")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nWrote {OUT}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--score", action="store_true")
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()
    if args.score:
        score()
    elif args.report:
        report()
    else:
        make()
