"""Read the answers CSV that the public site's admin page downloads (admin.html).

    python tools/read_ratings.py answers-all-2026-11-20.csv            # a short summary
    python tools/read_ratings.py answers-all-2026-11-20.csv --split    # one file per licence

In Python:

    import read_ratings
    t = read_ratings.load("answers-all-2026-11-20.csv")       # one row per person per spot
    v = read_ratings.long(t)                                  # one row per person per version

One row per person per spot. `answers` becomes a dict {version: answer}, `order` and
`played` lists, the times real timestamps, and the two profile answers and the
verified mark True/False. `long()` adds who wrote each version, from
findings/spots/transcript-sources.json. The `uid` is the only thing that links one person's
answers; there are no emails or names in the file.

Rows are checked against findings/spots/spots.csv: a row whose spot isn't there, or
whose data set disagrees with the spot's, is dropped and counted (the database checks
that a row's licence matches its data set, but not that the spot really belongs to
that data set; hosting/AUTH-REVIEW.md, risk 3).

--split writes one file per licence beside the input, because CORAAL's material
(CC BY-NC-SA 4.0) must not be merged with EdAcc's (CC BY-SA 4.0) in anything
published (going-public.md, section 1).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
SPOTS = CAPSTONE / "findings" / "spots"
SLUG = {"CC BY 4.0": "scotus", "CC BY-SA 4.0": "edacc", "CC BY-NC-SA 4.0": "coraal"}


def undo_formula_guard(text: str) -> str:
    """The admin page puts a ' before a cell starting with = + - @ (so a spreadsheet
    doesn't run it); take it off again."""
    return text[1:] if len(text) > 1 and text[0] == "'" and text[1] in "=+-@" else text


def raw(path: str | Path) -> pd.DataFrame:
    t = pd.read_csv(path, dtype=str, keep_default_na=False)
    for col in t.columns:
        t[col] = t[col].map(undo_formula_guard)
    return t


def known(t: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Only rows whose spot is in spots.csv, or the listening sample's list
    (tools/listening_spots.py, 23 Nov 2026), with the same data set."""
    spots = pd.read_csv(SPOTS / "spots.csv", dtype=str, keep_default_na=False, usecols=["id", "corpus"])
    import listening_spots
    corpus_of = dict(zip(spots.id, spots.corpus)) | dict(zip(listening_spots.ids().id, listening_spots.ids().corpus))
    # A rebuild can give a spot a new id; follow it (findings/screening/spot-moves.csv).
    import screen_spots
    moved = screen_spots.moves()
    t = t.assign(answered_as=t.spot, spot=t.spot.map(lambda s: moved.get(s, s)))
    ok = [corpus_of.get(s) == c for s, c in zip(t.spot, t.corpus)]
    return t[ok], len(t) - sum(ok)


def load(path: str | Path) -> pd.DataFrame:
    t, dropped = known(raw(path))
    if dropped:
        print(f"read_ratings: dropped {dropped} row(s) whose spot or data set isn't in findings/spots/spots.csv")
    t = t.copy()
    t["answers"] = t.answers_json.map(lambda s: json.loads(s) if s else {})
    for col in ("order", "played"):
        t[col] = t[col].map(lambda s: [p for p in s.split(";") if p])
    for col in ("punct", "court_reporter", "transcriptionist", "verified"):
        t[col] = t[col].str.lower().map({"true": True, "false": False}).astype("boolean")
    t["seconds"] = pd.to_numeric(t.seconds, errors="coerce")
    # Added 22 Nov 2026 (guidelines 1.1); older downloads don't have them. 0 and "" mean not answered.
    for col in ("difference", "comment"):
        if col not in t:
            t[col] = ""
    t["interest"] = pd.to_numeric(t.interest, errors="coerce").replace(0, pd.NA) if "interest" in t else pd.NA
    # Added 23 Nov 2026 (guidelines 1.2): "the audio fits more than one version". Not asked before.
    t["ambiguous"] = (t.ambiguous.str.lower().map({"true": True, "false": False}).astype("boolean")
                      if "ambiguous" in t else pd.array([pd.NA] * len(t), dtype="boolean"))
    # Added 24 Nov 2026 (guidelines 1.3): hearing (clear, difficult, cant) and fits (no, possibly,
    # yes), asked once for the clip; "" means not asked, or fits left out by someone who couldn't
    # make the words out. From 1.3 on a version is never marked cant_hear, and fits replaces the
    # ambiguous tick: where fits was answered, ambiguous is whether it was "yes".
    for col in ("hearing", "fits"):
        if col not in t:
            t[col] = ""
    t["ambiguous"] = t.ambiguous.where(t.fits == "", (t.fits == "yes").astype("boolean"))
    for col in ("created", "updated"):
        t[col] = pd.to_datetime(t[col], utc=True, errors="coerce")
    return t


def long(t: pd.DataFrame) -> pd.DataFrame:
    """One row per person per version: where it was shown (1 = first), the answer,
    whether it was starred, and who wrote it (from transcript-sources.json)."""
    reveals = json.loads((SPOTS / "transcript-sources.json").read_text(encoding="utf-8"))
    rows = []
    for r in t.itertuples():
        for pos, v in enumerate(r.order, 1):
            sources = reveals.get(r.spot, {}).get("sources", {}).get(v, [])
            rows.append({"uid": r.uid, "spot": r.spot, "corpus": r.corpus, "version": v, "shown": pos,
                         "answer": r.answers.get(v, ""), "best": r.best == v, "sources": " ".join(sources),
                         "is_record": "record" in sources, "court_reporter": r.court_reporter,
                         "transcriptionist": r.transcriptionist, "verified": r.verified})
    return pd.DataFrame(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--split", action="store_true", help="write one CSV per licence beside the input")
    args = parser.parse_args()
    t = load(args.csv)
    print(f"{len(t)} answers on {t.spot.nunique()} spots by {t.uid.nunique()} people")
    if len(t):
        print(t.groupby("corpus").size().to_string())
        v = long(t)
        print("\nAnswers per version:\n" + v.answer.value_counts().to_string())
        print("\nThe record's version:\n" + v[v.is_record].answer.value_counts().to_string())
    if args.split:
        good, _ = known(raw(args.csv))
        for licence, part in good.groupby("licence"):
            out = args.csv.with_name(f"{args.csv.stem}-{SLUG.get(licence, 'other')}.csv")
            part.to_csv(out, index=False)
            print(f"wrote {out.name}: {len(part)} rows, {licence}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
