"""Sonnet's labels per engine, on the four-engine searches (Nemotron added).

The meaning-change search keeps a word change only when at least half the other
engines heard the reference's word. Adding Nemotron raised that bar for every engine
(one of two others became two of three), so full-v1's counts, made with three engines,
cannot be set beside Nemotron's. This takes every case in findings/with-nemotron/failures
and looks up the label Sonnet already gave it: full-v1 for the original engines,
nemotron-v1 for Nemotron. Nothing is sent to any judge. A few percent of the other
engines' cases have no label (cases the earlier searches did not have); they are counted
in `cases` but not `labelled`.

    python tools/judge_by_engine.py

Writes findings/with-nemotron/judge/sonnet-by-engine.csv.
"""
import collections
import csv
import json
from pathlib import Path

FINDINGS = Path(__file__).resolve().parent.parent / "findings"
KINDS = ["meaning", "invented", "edits", "skips"]
KEY = ("corpus", "recording", "engine", "kind", "subkind", "start", "end", "record", "engine_wrote")
#: The labels that count as "the change matters", as in findings/judge/README.md.
MATTERS = {"changed", "opposite", "garbled"}
OUT = FINDINGS / "with-nemotron" / "judge" / "sonnet-by-engine.csv"


def rows(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def labels(sample, answers):
    """{case key: Sonnet's meaning label}; a later answer for a case replaces an earlier one."""
    by_case = {r["case"]: r for r in rows(sample)}
    out = {}
    for a in rows(answers):
        if a["valid"] != "True" or a["case"] not in by_case:
            continue
        meaning = json.loads(a["answer"]).get("meaning")
        if meaning:
            s = by_case[a["case"]]
            out[tuple(s[k] for k in KEY)] = meaning
    return out


def main():
    known = labels(FINDINGS / "judge/full-v1.csv", FINDINGS / "judge/answers-claude-sonnet-5-5-full-v1.csv")
    known.update(labels(FINDINGS / "with-nemotron/judge/nemotron-v1.csv",
                        FINDINGS / "with-nemotron/judge/answers-claude-sonnet-5-5-nemotron-v1.csv"))

    table = collections.defaultdict(collections.Counter)
    for kind in KINDS:
        for r in rows(FINDINGS / "with-nemotron/failures" / kind / "candidates.csv"):
            r.setdefault("kind", kind)
            label = known.get(tuple(r.get(k, "") for k in KEY), "(no label)")
            for corpus in (r["corpus"], "ALL"):
                table[(r["engine"], corpus)][label] += 1

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        out = csv.writer(f)
        out.writerow(["engine", "corpus", "cases", "labelled", "matters", "opposite", "changed",
                      "garbled", "reworded", "same"])
        for (engine, corpus), c in sorted(table.items()):
            n = sum(c.values())
            m = sum(c[x] for x in MATTERS)
            out.writerow([engine, corpus, n, n - c["(no label)"], m, c["opposite"], c["changed"],
                          c["garbled"], c["reworded"], c["same"]])
            print(f"{engine:9} {corpus:10} cases {n:6}  labelled {n - c['(no label)']:6}  matters {m:6}"
                  f"  opposite {c['opposite']:4}")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
