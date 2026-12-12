"""The blind listening sample (tools/whose_error.py) as spots on the public rating page.

Noah, 23 Nov 2026: raters should do the same task he did on the whose-error page, so their
answers can be set beside his. Each item of findings/whose-error/queue.csv becomes a spot
with two rows, the record's line and the other line (most engines', or for the
negation_engine group the one engine's), shown blind like every spot. Earnings-22 items are
left out: the site may not play that audio.

tools/build_spots.py calls build() and order() whenever it writes the rating page's files,
so a rebuild keeps these spots. They are not in spots.csv (whose every row the card and
screening tools read as an error spot) but in findings/spots/listening.csv, with the
whose-error item and group of each, so answers can be matched to Noah's;
tools/read_ratings.py accepts spots from either list.

The queue's order (Noah, 23 Nov): his own 5s first, then these and the rest of the targeted
spots taken in turn. These go highest impact first (Noah, 24 Nov; priority()).

    python tools/listening_spots.py      # print what would be added
"""

from __future__ import annotations

import hashlib
import random
import re
import sys
from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
QUEUE = CAPSTONE / "findings" / "whose-error" / "queue.csv"
TABLE = CAPSTONE / "findings" / "spots" / "listening.csv"
#: The data sets whose audio the public site may play.
PLAYABLE = ("scotus", "edacc", "coraal")
#: Seconds of audio either side, as on the whose-error page (whose_error.PAD).
PAD = {"short": 2.0, "long": 7.0}
SEED = 2026
_MARK = re.compile(r"\[([^\]]*)\]")


def spot_id(r) -> str:
    """The rating page's id form (s + nine hex digits, which the database rules require),
    from where the clip is and what the two lines say, so a redrawn sample can't reuse one."""
    where = f"listen|{r.corpus}|{r.part}|{r.recording}|{float(r.start):.2f}|{float(r.end):.2f}|{r.record_word}|{r.engines}"
    return "s" + hashlib.sha1(where.encode()).hexdigest()[:9]


def row(context: str) -> tuple[list[str], list[int]]:
    """A line as a rater sees it (build_spots.display), the bracketed words underlined."""
    import build_spots
    m = _MARK.search(context)
    if not m:
        words = build_spots.display(context)
        return words, [0] * len(words)
    before, inside, after = (build_spots.display(context[:m.start()]), build_spots.display(m.group(1)),
                             build_spots.display(context[m.end():]))
    return before + inside + after, [0] * len(before) + [1] * len(inside) + [0] * len(after)


def other_side(r) -> list[str]:
    """Who wrote the line that isn't the record, as the account page will show it."""
    if r.stratum in ("negation_engine", "disputed_cards"):
        engine = r.detail.split()[0] if r.detail else ""
        return [engine] if r.stratum == "negation_engine" else [f"{engine} and most other speech engines"]
    return ["most of the speech engines"]


def build() -> tuple[list[dict], dict, list[dict]]:
    """(spots as the page shows them, reveals, rows for listening.csv), in the queue's order."""
    q = pd.read_csv(QUEUE, keep_default_na=False, dtype={"recording": str, "part": str})
    q = q[q.corpus.isin(PLAYABLE)]
    public, reveals, table = [], {}, []
    for r in q.itertuples():
        sid = spot_id(r)
        rec_w, rec_u = row(r.record_context)
        oth_w, oth_u = row(r.engine_context)
        if rec_w == oth_w:
            print(f"listening_spots: {r.item} shows the same words twice; left out")
            continue
        # Which row is v1 follows the queue's own coin toss (record_is_a), as on Noah's page.
        rec_v, oth_v = ("v1", "v2") if str(r.record_is_a) == "True" else ("v2", "v1")
        rows = sorted([{"v": rec_v, "w": rec_w, "u": rec_u}, {"v": oth_v, "w": oth_w, "u": oth_u}],
                      key=lambda x: x["v"])
        start, end = float(r.start), float(r.end)
        views = []
        for key, label in (("short", "short"), ("long", "long")):
            a, b = max(0.0, start - PAD[key]), end + PAD[key]
            views.append({"key": key, "label": f"{round(b - a)} seconds", "from": round(a, 2), "to": round(b, 2)})
        public.append({"id": sid, "c": r.corpus, "rec": r.recording, "views": views, "rows": rows})
        reveals[sid] = {"c": r.corpus, "sources": {rec_v: ["record"], oth_v: other_side(r)}}
        table.append({"id": sid, "corpus": r.corpus, "part": r.part, "recording": r.recording,
                      "start": start, "end": end, "item": r.item, "stratum": r.stratum, "record_v": rec_v})
    return public, reveals, table


def write(table: list[dict]) -> None:
    pd.DataFrame(table, columns=["id", "corpus", "part", "recording", "start", "end", "item", "stratum",
                                 "record_v"]).to_csv(TABLE, index=False, lineterminator="\n")


def ids() -> pd.DataFrame:
    """The listening spots on the rating page now (id, corpus, item, stratum, record_v)."""
    if not TABLE.exists():
        return pd.DataFrame(columns=["id", "corpus", "item", "stratum", "record_v"])
    return pd.read_csv(TABLE, dtype=str, keep_default_na=False)


def priority(r: dict) -> int:
    """Which listening spots raters get first (Noah, 24 Nov 2026: few raters will do
    hundreds, so the high-impact ones first). 0: Supreme Court negation, the court reporter
    against the engines on meaning; 1: Supreme Court steno near-misses, typo or mishearing;
    2: negation in CORAAL and EdAcc (research-assistant transcribers); 3: the rest."""
    if r["stratum"] in ("negation_record", "negation_engine"):
        return 0 if r["corpus"] == "scotus" else 2
    return 1 if r["stratum"] == "steno_scotus" else 3


def answered_by_noah() -> set[str]:
    """Whose-error items Noah has answered on his own page (findings/whose-error/answers.csv)."""
    path = QUEUE.with_name("answers.csv")
    if not path.exists():
        return set()
    return set(pd.read_csv(path, dtype=str, keep_default_na=False).item)


def order(listening: list[dict], targeted: list[str], first: int) -> list[str]:
    """The raters' targeted order: the first `first` (Noah's 5s) kept in front, then the
    listening spots and the rest of the targeted spots taken in turn. The listening spots go
    by priority(); within a group, those Noah has already answered first, so even a few
    raters give a check on his answers; ties in a seeded shuffle. Which spots Noah has
    answered can change between rebuilds, and so can the order; the page always offers the
    first spot still short of raters, so answers already given are not lost."""
    done = answered_by_noah()
    ids = sorted(r["id"] for r in listening)
    random.Random(SEED).shuffle(ids)
    tie = {i: k for k, i in enumerate(ids)}
    listening = [r["id"] for r in sorted(listening, key=lambda r: (priority(r), r["item"] not in done, tie[r["id"]]))]
    head, rest = targeted[:first], targeted[first:]
    out = list(head)
    for k in range(max(len(listening), len(rest))):
        out += listening[k:k + 1] + rest[k:k + 1]
    return out


def main() -> int:
    sys.path.insert(0, str(CAPSTONE / "tools"))
    public, reveals, table = build()
    t = pd.DataFrame(table)
    print(f"{len(public)} listening spots")
    print(pd.crosstab(t.stratum, t.corpus).to_string())
    for s in public[:3]:
        for r in s["rows"]:
            print(s["id"], r["v"], " ".join(w.upper() if u else w for w, u in zip(r["w"], r["u"])), reveals[s["id"]]["sources"][r["v"]])
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(CAPSTONE / "tools"))
    sys.exit(main())
