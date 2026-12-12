"""Write a data set's saved references again, in every run, from today's corpus code.

Each run keeps its own copy of every recording's reference (reference/<recording>.json,
written by the transcript stage when the run was made), and scoring, the line-ups and the
searches all read that copy. A change to how a corpus reads its transcripts - CORAAL's
best-guess `/words/` scored since 11 November 2026 (corpora/coraal.py) - reaches a run
only when its copies are written again. This does that, keeping the old ones in the run's
superseded-reference-<date>/.

    python tools/rewrite_references.py coraal            # every CORAAL run
    python tools/rewrite_references.py coraal --dry-run  # say what would change

Rewritten references are newer than the saved line-ups, so tools/lineup.py builds those
again by itself; the run folders' scores need tools/rescore_runs.py.
"""

from __future__ import annotations

import argparse
import datetime
import json
import shutil
import sys
from pathlib import Path

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "pipeline"))

from scotus_asr.config import local_path  # noqa: E402
from scotus_asr.store import atomic_write_json  # noqa: E402


def corpus_for(name: str):
    root = local_path("asr_corpora") / name
    if name == "coraal":
        from scotus_asr.corpora.coraal import CoraalCorpus
        return CoraalCorpus(root)
    if name == "edacc":
        from scotus_asr.corpora.edacc import EdaccCorpus
        return EdaccCorpus(root)
    raise SystemExit(f"no rewrite set up for {name!r}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("corpus")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    corpus = corpus_for(args.corpus)
    by_id = {r.id: r for r in corpus.recordings()}
    fresh: dict[str, dict] = {}
    stamp = datetime.date.today().isoformat()
    for run in sorted((local_path("asr_corpora") / args.corpus / "runs").glob("run-*")):
        refs = sorted((run / "reference").glob("*.json"))
        if not refs:
            continue
        changed = 0
        for path in refs:
            if path.stem not in by_id:
                raise SystemExit(f"{path}: no recording {path.stem!r} in the corpus index")
            if path.stem not in fresh:
                fresh[path.stem] = corpus.reference(by_id[path.stem]).to_dict()
            if json.loads(path.read_text(encoding="utf-8")) != fresh[path.stem]:
                changed += 1
        print(f"{run.name}: {changed} of {len(refs)} references change", flush=True)
        if args.dry_run or not changed:
            continue
        keep = run / f"superseded-reference-{stamp}"
        if not keep.exists():
            shutil.copytree(run / "reference", keep)
        for path in refs:
            atomic_write_json(path, fresh[path.stem])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
