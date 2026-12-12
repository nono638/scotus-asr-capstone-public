"""List the spacing pairs for Noah to mark "same" or "different" (21 Nov 2026).

Noah's common-sense rules (pipeline/scotus_asr/scoring/harmonise.py) forgive a spot where
the record and an engine have the same letters and differ only in spacing, when the
spacing is a choice of how to write it: a hyphen ("red-nosed" / "red nosed"), digits
("170.70" / "170 70"), one written word ("AT&T"), spelled letters ("u s c" / "usc").
Everything else is counted, unless Noah has marked the pair "same" in
pipeline/scotus_asr/scoring/spacing-pairs.csv. Some of those are a writing choice
("cash flow" / "cashflow", "insofar" / "in so far"); others are two different words that
happen to spell one ("are a" / "area", "so on" / "soon"). Which is which is a court
reporter's call, so this lists them for Noah.

It scores every recording on the benchmark rule with the rules as they are, straight
from the transcripts (the saved line-ups are left alone), and writes the list sorted by
how often each pair is counted. Verdicts already marked are kept.

    python tools/spacing_pairs.py [--min 3]

Columns of spacing-pairs.csv:
    split       the open form, as the comparison sees it ("cash flow")
    closed      the joined form ("cashflow")
    verdict     Noah's mark: same or different. It wins over the suggestion.
    suggested   Claude's guess: same, different, or "your call" (open or closed changes the
                grammar: "every day" / "everyday"). Where Noah has not marked a pair, this
                decides it, and "your call" counts as same (Noah, 21 Nov 2026).
    count       how many times the pair is counted as an error, all engines, all data sets
    record_split, engine_split   of those, how often the record wrote it open / the engine did
    where       counts by data set
    example     one recording where it happens
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lineup  # noqa: E402
from scotus_asr.scoring.align import align_words  # noqa: E402
from scotus_asr.scoring.harmonise import PAIRS_FILE, _bare  # noqa: E402

CORPORA = ["scotus", "coraal", "earnings22", "edacc"]
COLUMNS = ["split", "closed", "verdict", "suggested", "count", "record_split", "engine_split",
           "where", "example"]

#: Short words that, run into a neighbour, usually make a different word ("are a" ->
#: "area", "a part" -> "apart", "so on" -> "soon"). Only shapes the suggestion.
SHORT = {"a", "an", "the", "are", "so", "me", "in", "on", "to", "at", "be", "by", "of", "i",
         "is", "it", "as", "we", "he", "no", "or", "may", "you", "they", "for", "with"}


def one(job: dict) -> list[tuple]:
    """(split, closed, which side was open, corpus, recording) for each counted pair."""
    out = []
    for run in job["models"]:
        transcript = lineup.Transcript.from_dict(
            __import__("json").loads(run.reference_file(job["docket"]).read_text(encoding="utf-8")))
        words = lineup.drop_set_aside(transcript, lineup._load_asr_result(run.asr_file(job["docket"])).words)
        report: list = []
        align_words(transcript.full_text().split(), [w.text for w in words], "standard",
                    harmonise=True, spacing_report=report)
        for record, engine, why in report:
            r, e = record.split(), engine.split()
            if why or len(r) == len(e):
                continue
            split, closed, side = (r, e, "record") if len(r) > len(e) else (e, r, "engine")
            out.append((" ".join(map(_bare, split)), " ".join(map(_bare, closed)), side,
                        job["corpus"], str(job["docket"])))
    return out


#: Pairs where writing it open or closed changes the grammar, which a court reporter
#: corrects: "every day" / "everyday", "any one" / "anyone", "some time" / "sometime".
DETERMINERS = {"some", "any", "every", "no"}
#: A verb and its particle against the noun: "set up" / "setup", "carry out" / "carryout".
PARTICLES = {"up", "out", "down", "over", "off", "back", "away", "through", "around", "in", "on"}


def suggest(split: str, closed: str) -> str:
    """Claude's first guess, to speed Noah's marking; the scoring never reads it.

    different  a short function word run into its neighbour: "are a" / "area",
               "on to" / "onto", "may be" / "maybe", "in equity" / "inequity"
    your call  open or closed changes the grammar: "every day" / "everyday" (a
               determiner), "set up" / "setup" (verb against noun)
    same       anything else, mostly compound nouns and names: "cash flow", "web site"
    """
    words = split.split()
    if words[0] in DETERMINERS or (len(words) == 2 and words[1] in PARTICLES and words[0] not in SHORT):
        return "your call"
    if any(w in SHORT for w in words):
        return "different"
    return "same"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--min", type=int, default=3, help="leave out pairs counted fewer times")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    marked = {}
    if PAIRS_FILE.exists():
        with PAIRS_FILE.open(encoding="utf-8", newline="") as f:
            marked = {(r["split"], r["closed"]): r.get("verdict", "") for r in csv.DictReader(f)}

    jobs = [j for c in CORPORA for j in lineup.recordings(c)]
    count, sides, where, example = Counter(), defaultdict(Counter), defaultdict(Counter), {}
    with ProcessPoolExecutor(args.workers) as pool:
        for n, rows in enumerate(pool.map(one, jobs, chunksize=2), 1):
            for split, closed, side, corpus, recording in rows:
                k = (split, closed)
                count[k] += 1
                sides[k][side] += 1
                where[k][corpus] += 1
                example.setdefault(k, f"{corpus} {recording}")
            if n % 100 == 0 or n == len(jobs):
                print(f"[{n}/{len(jobs)}] {len(count)} pairs", flush=True)

    keep = [k for k, c in count.most_common() if c >= args.min or marked.get(k)]
    with PAIRS_FILE.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLUMNS)
        w.writeheader()
        for k in keep:
            w.writerow({"split": k[0], "closed": k[1], "verdict": marked.get(k, ""),
                        "suggested": suggest(*k), "count": count[k],
                        "record_split": sides[k]["record"], "engine_split": sides[k]["engine"],
                        "where": "; ".join(f"{c} {n}" for c, n in where[k].most_common()),
                        "example": example[k]})
    total = sum(count.values())
    shown = sum(count[k] for k in keep)
    print(f"{len(count)} pairs counted {total:,} times; {len(keep)} listed (counted {args.min}+ times), "
          f"covering {shown:,} -> {PAIRS_FILE}")


if __name__ == "__main__":
    main()
