"""Make a Nemotron run folder: its job list and the court's (or corpus's) reference.

Nemotron transcribes the same recordings the paper compares, so the list comes from
`lineup.recordings()`: every recording every default engine has done (258 Supreme
Court arguments in four terms; the finished parts of EdAcc, CORAAL and Earnings-22).
The reference transcripts are copied from the first engine's run, as
`tools/redecode_chunks.py` does, so the score stage reads the very same reference.
Each job also names Qwen3's transcript, which the smoke test compares against.

    python tools/nemotron_jobs.py --corpus scotus
    python tools/nemotron_jobs.py --corpus earnings22 --prompt clean
    python tools/nemotron_jobs.py --corpus coraal --chunk 3300
    python tools/nemotron_jobs.py --corpus scotus --extra-term OT2018 [--chunk 3300]

--extra-term is a Supreme Court term transcribed outside the line-up (EXTRA_TERMS: OT2018,
the fresh term for hypotheses 8 and 9, kept out of `lineup.PARTS` so the site's numbers do
not move). Its folders are run-scotus-ot2018-nemotron[-3300s].

Writes <runs dir>/run-<scotus250|corpus>-nemotron[-clean][-3300s]/jobs.json and reference/.
--chunk 3300 is NVIDIA's long-form set-up (55-minute pieces, 5 s overlap), which closed
most of Nemotron's gap in findings/nemotron/README.md; it writes remote-run.json so the
runner cuts and sends whole recordings (run it with --direct: the proxy cuts requests
at 100 s). Then: python -m scotus_asr.remote prepare --run <that folder>
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lineup  # noqa: E402


BASE = "Nemotron-3.5-Transcribe-30B-A4B"
#: Piece length -> overlap. 280 s is the Qwen3 layout; 3300 s is NVIDIA's long-form one.
OVERLAP = {280: 8.0, 3300: 5.0}


def suffix(prompt: str, chunk: int) -> str:
    """The engine name's ending, as scotus_asr.remote.runner.engine_name writes it."""
    return (f"-{prompt}" if prompt != "verbatim" else "") + (f"-{chunk}s" if chunk != 280 else "")


#: Supreme Court terms outside lineup.PARTS: the local engines' run folders for each.
#: (tools/combine.py names the same folders in OT2018_RUNS, with Nemotron's added.)
EXTRA_TERMS = {"OT2018": {"Qwen3": "run-scotus-ot2018-qwen3-reread",
                          "Whisper": "run-scotus-ot2018-whisper-w1",
                          "Parakeet": "run-scotus-ot2018-parakeet-guarded"},
               # The test term of hypothesis 14 (tools/combine_model.py, OT2016_RUNS).
               "OT2016": {"Qwen3": "run-scotus-ot2016-qwen3-reread",
                          "Whisper": "run-scotus-ot2016-whisper-w1",
                          "Parakeet": "run-scotus-ot2016-parakeet-guarded"}}


def run_folder(corpus: str, prompt: str, chunk: int = 280, extra_term: str | None = None) -> Path:
    root = lineup.scotus_root() if corpus == "scotus" else lineup.corpus_root(corpus)
    name = "run-scotus250-nemotron" if corpus == "scotus" else f"run-{corpus}-nemotron"
    if extra_term:
        name = f"run-scotus-{extra_term.lower()}-nemotron"
    return root / "runs" / (name + suffix(prompt, chunk))


def extra_jobs(term: str) -> list[dict]:
    """The recordings of a term outside the line-up, shaped like `lineup.recordings()`."""
    root = lineup.scotus_root()
    models = [lineup.model_run(name, root / "runs" / run) for name, run in EXTRA_TERMS[term].items()]
    have = set.intersection(*(m.recordings() for m in models))
    manifest = json.loads((root / "cases" / "manifest.json").read_text(encoding="utf-8"))
    return [{"corpus": "scotus", "term": term, "docket": e["case_id"], "models": models,
             "audio": root / "cases" / e["folder"] / f"{e['docket']}_audio.mp3"}
            for e in sorted(manifest, key=lambda e: e["case_id"])
            if f"OT{e['term']}" == term and e["case_id"] in have]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--corpus", required=True, choices=sorted(lineup.PARTS))
    parser.add_argument("--part", action="append", help="only these parts (terms, splits)")
    parser.add_argument("--prompt", default="verbatim", choices=["verbatim", "clean"])
    parser.add_argument("--chunk", type=int, default=280, choices=sorted(OVERLAP),
                        help="piece length in seconds (default 280, the Qwen3 layout)")
    parser.add_argument("--extra-term", choices=sorted(EXTRA_TERMS),
                        help="a Supreme Court term outside the line-up, instead of the line-up's recordings")
    args = parser.parse_args()
    if args.extra_term and (args.corpus != "scotus" or args.part):
        parser.error("--extra-term goes with --corpus scotus and no --part")

    jobs = extra_jobs(args.extra_term) if args.extra_term else lineup.recordings(args.corpus, args.part)
    run = run_folder(args.corpus, args.prompt, args.chunk, args.extra_term)
    (run / "reference").mkdir(parents=True, exist_ok=True)
    out = []
    for job in jobs:
        models = {m.name: m for m in job["models"]}
        first = job["models"][0]
        reference = first.reference_file(job["docket"])
        target = run / "reference" / reference.name
        if not target.exists():
            shutil.copy2(reference, target)
        compare = models.get("Qwen3")
        out.append({"docket": job["docket"], "audio": str(job["audio"]),
                    "reference": str(target), "corpus": args.corpus, "part": job["term"],
                    "compare": str(compare.asr_file(job["docket"])) if compare else ""})
    (run / "jobs.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    if args.chunk != 280:
        (run / "remote-run.json").write_text(json.dumps({
            "prompt": args.prompt, "chunk_seconds": float(args.chunk),
            "overlap_seconds": OVERLAP[args.chunk],
            "pieces": str(run.parent / f"nemotron-pieces-{args.chunk}s"),
        }, indent=1), encoding="utf-8")
    # A settings overlay naming exactly these recordings, for the score stage:
    #   python -m scotus_asr.cli score --config config/nemotron.yaml
    #       [--config config/corpora/<corpus>.yaml] --config <run>/score-cases.yaml --run-id <run>
    # EdAcc is scored one split at a time, so it also gets one overlay per split.
    model = f"asr:\n  model: {BASE}{suffix(args.prompt, args.chunk)}\n" if args.chunk != 280 else ""
    by_part = {}
    for job in out:
        by_part.setdefault(job["part"], []).append(job["docket"])
    overlays = {"score-cases.yaml": [job["docket"] for job in out]}
    if args.corpus == "edacc":
        overlays |= {f"score-cases-{part}.yaml": dockets for part, dockets in by_part.items()}
    for name, dockets in overlays.items():
        listed = "\n".join(f"    - {json.dumps(d)}" for d in dockets)
        (run / name).write_text(f"# The recordings in jobs.json (tools/nemotron_jobs.py).\n{model}"
                                f"corpus:\n  recordings:\n{listed}\n", encoding="utf-8")
    parts = {part: len(dockets) for part, dockets in by_part.items()}
    print(f"{run}: {len(out)} recordings ({', '.join(f'{k} {v}' for k, v in parts.items())}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
