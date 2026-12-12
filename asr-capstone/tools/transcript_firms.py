"""Which court-reporting firm made each Supreme Court transcript.

Written on 12 November 2026 so each card on the site can name who made its reference
transcript ("Reference transcript, by Heritage Reporting Corporation"). The Court's
transcripts page says Heritage has made them since the 2017 term and Alderson Reporting
Company before, but this reads the firm off each transcript's own pages rather than
assuming it from the year.

    python tools/transcript_firms.py
    -> findings/scotus-transcript-firms.csv   (folder, docket, term, firm)

Reads D:/scotus-corpus/cases/<folder>/<docket>_transcript.pdf, so it runs on the 5090
laptop; the CSV it writes is what build_site.py reads.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

import pymupdf

CASES = Path("D:/scotus-corpus/cases")
OUT = Path(__file__).resolve().parents[1] / "findings" / "scotus-transcript-firms.csv"
FIRMS = {"Heritage Reporting": "Heritage Reporting Corporation",
         "Alderson Reporting": "Alderson Reporting Company",
         "Alderson Court Reporting": "Alderson Reporting Company"}


def firm_of(pdf: Path) -> str:
    """The firm named on the transcript's pages, or "" when none is."""
    with pymupdf.open(pdf) as doc:
        # The firm's name is on the cover and in the page footers; the first
        # pages and the last are enough.
        pages = list(range(min(3, doc.page_count))) + [doc.page_count - 1]
        text = " ".join(doc[i].get_text() for i in sorted(set(pages)))
    text = re.sub(r"\s+", " ", text)
    found = sorted({name for key, name in FIRMS.items() if key in text})
    return found[0] if len(found) == 1 else "; ".join(found)


def main() -> None:
    rows = []
    for folder in sorted(p for p in CASES.iterdir() if p.is_dir()):
        pdfs = list(folder.glob("*_transcript.pdf"))
        if not pdfs:
            continue
        term = folder.name.split("_")[0]
        docket = pdfs[0].name.removesuffix("_transcript.pdf")
        rows.append({"folder": folder.name, "docket": docket, "term": term, "firm": firm_of(pdfs[0])})
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["folder", "docket", "term", "firm"])
        w.writeheader()
        w.writerows(rows)
    by = {}
    for r in rows:
        by.setdefault((r["term"], r["firm"] or "(none found)"), 0)
        by[(r["term"], r["firm"] or "(none found)")] += 1
    for (term, firm), n in sorted(by.items()):
        print(f"{term}  {firm}: {n}")
    print(f"wrote {len(rows)} rows to {OUT}")


if __name__ == "__main__":
    main()
