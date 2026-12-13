"""What a card calls its reference line, and who transcribed it.

Written on 12 November 2026 after feedback that "Record" did not tell a reader the top
line of a card is the human transcript every engine is scored against, nor whose it is.
Each card's reference line now carries a heading and a "transcribed by" line:

    Reference transcript ("ground truth")
    as transcribed by Heritage Reporting Corporation, the Court's official court reporters

Who made each data set's reference is set out, with quotes, in build_site.SOURCES. For
the Supreme Court the firm is read off each transcript's own pages
(tools/transcript_firms.py -> findings/scotus-transcript-firms.csv): Alderson Reporting
Company through the 2016 term, Heritage Reporting Corporation from 2017.
"""

from __future__ import annotations

import csv
import functools
from pathlib import Path

FIRMS_CSV = Path(__file__).resolve().parents[1] / "findings" / "scotus-transcript-firms.csv"

#: The heading on every reference line. "Ground truth" is the field's term for the
#: transcript a system is scored against; the quotation marks are there because a
#: human transcript can be wrong too (some cards say so). Since 20 Nov 2026 (Noah) it is
#: also italic, with a hover note ("…according to a fallible human."): the [[shown|detail]]
#: mark that site.js turns into the dotted-underline hover box.
LABEL = "Reference transcript ([[“ground truth”|…according to a fallible human.]])"

#: Who transcribed each data set's reference, when no single firm is named per recording.
BY = {
    "edacc": "as transcribed by professional transcribers (the corpus does not say who)",
    "coraal": "as transcribed by CORAAL project research assistants and checked by a linguist",
    "earnings22": "as transcribed by Rev’s human transcribers",
}


#: Who wrote the reference, as a card's title names them (Noah, 20 Nov 2026: "substituted x
#: for y" implies a ground truth everyone would agree on; the title says who wrote what).
WHO = {
    "scotus": "the court reporter",
    "coraal": "the research assistant",
    "edacc": "the transcriber",
    "earnings22": "Rev’s transcriber",
}


def who(corpus: str) -> str:
    return WHO.get(corpus, "the human transcript")


def name(corpus: str | None = None) -> str:
    """What the site's sentences call a data set's human transcript (Noah, 12 Dec 2026).

    Only the Supreme Court's transcript is made by court reporters, so only it is "the
    record". The others', and all four data sets together (no corpus given), are "the
    reference transcript". A sentence made once per data set takes its words from here
    (the mark {the_reference} in build_site.for_corpus). The explorer's and the rating
    pages' scripts have the same rule in JavaScript (refName in explorer_page/explorer.js,
    sourceName in public_page/account.js). Data columns, answers and file names that say
    "record" keep their names.
    """
    return "the record" if corpus == "scotus" else "the reference transcript"


@functools.cache
def _firms() -> tuple[dict, dict]:
    by_term, by_docket = {}, {}
    if not FIRMS_CSV.exists():
        return by_term, by_docket
    with FIRMS_CSV.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if not row["firm"]:
                continue
            by_term[(row["term"], row["docket"])] = row["firm"]
            by_docket.setdefault(row["docket"], set()).add(row["firm"])
    return by_term, by_docket


def scotus_firm(docket: str, term: str | None = None) -> str:
    """The firm that made one argument's transcript, or "" when it is not known."""
    docket = str(docket).split("_")[0]
    by_term, by_docket = _firms()
    if term and (term, docket) in by_term:
        return by_term[(term, docket)]
    firms = by_docket.get(docket, set())
    # A case argued twice can straddle the change of firm; without the term, say nothing.
    return next(iter(firms)) if len(firms) == 1 else ""


def by_line(corpus: str, recording: str = "", term: str | None = None) -> str:
    """The "as transcribed by ..." line for one recording, or "" when nobody is known."""
    if corpus == "scotus":
        firm = scotus_firm(recording, term)
        return f"as transcribed by {firm}, the Court’s official court reporters" if firm else ""
    return BY.get(corpus, "")


def reference_line(corpus: str, recording: str = "", term: str | None = None, **words) -> dict:
    """A card's reference line: the words plus its heading and who transcribed it."""
    return {"who": "Record", "label": LABEL, "by": by_line(corpus, recording, term), **words}
