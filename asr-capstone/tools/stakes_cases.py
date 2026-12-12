"""Write findings/judge/stakes-v1.csv: every case that could become a card on the site,
for the judge's weight question (prompt 0.7 in tools/judge_failures.py).

Those are the judged cases that pass a section's filters (build_site.candidates()) and
the hand-read shortlists' cases. Asked once:

    python tools/stakes_cases.py
    python tools/judge_failures.py --prompt 0.7 --model claude-sonnet-5-5 --think --batch \
        --sample full-v1 --subset stakes-v1 --ask weight --sizes minute
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import build_site as b  # noqa: E402


def main() -> None:
    t = b.judged()
    picked = [b.candidates(t, section).assign(section=section) for section, *_ in b.SECTIONS]
    # The hand-read shortlists: matched to their case the way card_plan() does.
    hand = []
    for kind, _, _ in b.KINDS:
        path = b.FAILURES / kind / "shortlist.csv"
        if not path.exists():
            continue
        for r in pd.read_csv(path, keep_default_na=False).itertuples():
            j = b.hand_case(t, r.corpus, str(r.recording), r.engine, kind, float(r.start))
            if j is not None:
                hand.append(j.to_frame().T.assign(section="hand"))
            else:
                print(f"  shortlist row with no case: {r.corpus} {r.recording} {r.engine} {kind} {r.start}")
    out = pd.concat(picked + hand)[["case", "corpus", "section"]].drop_duplicates("case")
    path = b.FINDINGS / "judge" / "stakes-v1.csv"
    out.to_csv(path, index=False, lineterminator="\n")
    print(f"{len(out):,} cases to {path}")
    print(out.groupby(["corpus", "section"]).size().unstack(fill_value=0))


if __name__ == "__main__":
    main()
