"""Copy judge answers from a side sample onto the same cases in full-v1, under full-v1's ids.

Nemotron's cases were judged first as a side study (findings/with-nemotron/judge/nemotron-v1.csv,
10 November 2026). When Nemotron joined the line-up, tools/update_cases.py added the same cases
to full-v1 with new ids. This finds each one by what it says (update_cases.key: data set,
recording, engine, kind, and the words, ignoring capitals and punctuation) and appends its
answers to full-v1's answer files, so nothing is asked twice. A case full-v1 already has an
answer for, for that question, is left alone; run it again after the side run adds more and
only the new answers are copied.

    python tools/carry_answers.py --dry-run
    python tools/carry_answers.py
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

import pandas as pd

import update_cases

CAPSTONE = Path(__file__).resolve().parent.parent
JUDGE = CAPSTONE / "findings" / "judge"
SIDE = CAPSTONE / "findings" / "with-nemotron" / "judge"
#: (side sample, its answer files' model stems); answers go to answers-<stem>-full-v1.csv.
CARRY = [("nemotron-v1", ["claude-sonnet-5-5", "qwen3.8-27b"])]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--dry-run", action="store_true", help="Count what would be copied, and write nothing.")
    args = parser.parse_args()

    full = pd.read_csv(JUDGE / "full-v1.csv", dtype=str, keep_default_na=False)
    live = full[~full.not_counted.str.startswith("gone")]
    ids = defaultdict(list)
    for _, row in live.iterrows():
        ids[update_cases.key(row)].append(row["case"])

    for sample, stems in CARRY:
        side = pd.read_csv(SIDE / f"{sample}.csv", dtype=str, keep_default_na=False)
        side["part"] = side.get("part", "")
        to_full, ambiguous, missing = {}, 0, 0
        for _, row in side.iterrows():
            got = ids.get(update_cases.key(row), [])
            if len(got) == 1:
                to_full[row["case"]] = got[0]
            elif got:
                ambiguous += 1
            else:
                missing += 1
        print(f"{sample}: {len(side):,} cases; {len(to_full):,} found once in full-v1, "
              f"{ambiguous:,} more than once (left out), {missing:,} not found")
        for stem in stems:
            source = SIDE / f"answers-{stem}-{sample}.csv"
            if not source.exists():
                continue
            answers = pd.read_csv(source, dtype=str, keep_default_na=False)
            answers = answers[answers.case.isin(to_full)].copy()
            answers["case"] = answers.case.map(to_full)
            target = JUDGE / f"answers-{stem}-full-v1.csv"
            have = pd.read_csv(target, dtype=str, keep_default_na=False)
            done = set(zip(have.case, have.ask))
            new = answers[[(c, a) not in done for c, a in zip(answers.case, answers.ask)]]
            new = new[have.columns.intersection(new.columns)].reindex(columns=have.columns, fill_value="")
            print(f"  {stem}: {len(new):,} answers to copy into {target.name}")
            if not args.dry_run and len(new):
                new.to_csv(target, mode="a", header=False, index=False, lineterminator="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
