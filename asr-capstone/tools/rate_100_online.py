"""Noah's 100 held-out sentences, rated away from the laptop: build the online page, and
bring its answers back into findings/severity/noah-100.csv.

    python asr-capstone/tools/rate_100_online.py build --out page.html
    python asr-capstone/tools/rate_100_online.py merge answers.json

build writes one HTML page (template: rate_100_online_page.html) holding, for each
sentence, only what the laptop page shows: its number, its data set and its two texts. It
also holds the judge's guide to the five levels and its note on African American English,
as rate_100.py shows them. Of the laptop's answers it carries one thing: whether a sentence
already has a level (true or false), so the page can skip it. The levels, the other
answers and the notes stay on the laptop. No judge's answer and no engine name is in the
page. The page is published as a private claude.ai artifact; it saves each choice in that
artifact's own database, which only its owner can read or write.

merge reads the answers given on the page, as a JSON list of objects with the columns
number, severity_0_to_4, reader_would_notice_y_n, record_looks_wrong_y and notes (the
page's "Copy my answers" button gives exactly this). An answer is written into its row
of the sheet. Where the laptop already had a level and the page gave one too, the page's
wins: the page says so before the choice is made. Each value is checked against what
rate_100.py allows. merge prints counts and sentence numbers only, never a rating.
Close the sheet in Excel first.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import judge_failures
import rate_100

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "rate_100_online_page.html"
FIELDS = [*rate_100.ALLOWED, "notes"]


def build(sheet: Path, out: Path) -> None:
    _, rows = rate_100.read_sheet(sheet)
    data = {"rows": [{"number": int(r["number"]), "data_set": r["data_set"],
                      "reference_in_context": r["reference_in_context"],
                      "engine_in_context": r["engine_in_context"],
                      "laptop": bool(r["severity_0_to_4"].strip())} for r in rows],
            "guide": judge_failures.SEVERITY_GUIDE, "aae_note": judge_failures.AAE_NOTE}
    # JSON inside a <script> element: a "<" could close the element early, so write it escaped.
    text = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    page = TEMPLATE.read_text(encoding="utf-8")
    if page.count("__DATA__") != 1:
        raise SystemExit("STOP: the template must hold __DATA__ exactly once")
    out.write_text(page.replace("__DATA__", text), encoding="utf-8")
    laptop = sum(r["laptop"] for r in data["rows"])
    print(f"wrote {out}: {len(rows)} sentences, {laptop} marked as rated on the laptop")


def merge(sheet: Path, answers_path: Path) -> None:
    answers = json.loads(answers_path.read_text(encoding="utf-8-sig"))
    if isinstance(answers, dict):  # also accept {"answers": [...]}
        answers = answers.get("answers", [])
    columns, rows = rate_100.read_sheet(sheet)
    by_number = {r["number"]: r for r in rows}
    filled, replaced, problems = [], [], []
    for answer in answers:
        number = str(answer.get("number", ""))
        row = by_number.get(number)
        if row is None:
            problems.append(f"no sentence numbered {number!r}")
            continue
        bad = [c for c, ok in rate_100.ALLOWED.items() if str(answer.get(c, "")) not in ok]
        if bad:
            problems.append(f"sentence {number}: a value in {', '.join(bad)} is not allowed")
            continue
        new = {c: str(answer.get(c, "")) for c in rate_100.ALLOWED}
        new["notes"] = " ".join(str(answer.get("notes", "")).split())[:1000]
        if all(v == "" for v in new.values()):
            continue
        if all(row[c] == new[c] for c in FIELDS):
            continue
        (replaced if row["severity_0_to_4"].strip() else filled).append(int(number))
        row.update(new)
    if problems:
        raise SystemExit("STOP, nothing written:\n  " + "\n  ".join(problems))
    rate_100.write_sheet(sheet, columns, rows)
    rated = sum(1 for r in rows if r["severity_0_to_4"].strip())
    print(f"{len(answers)} answers read. Filled {len(filled)} rows; changed {len(replaced)} rows "
          f"that the laptop had rated{': ' + ', '.join(map(str, sorted(replaced))) if replaced else ''}.")
    print(f"Sentences with a level now: {rated} of {len(rows)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--sheet", type=Path, default=rate_100.SHEET, help="the CSV (for testing on a copy)")
    sub = parser.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build", help="write the online page")
    b.add_argument("--out", type=Path, required=True)
    m = sub.add_parser("merge", help="put the page's answers into the sheet")
    m.add_argument("answers", type=Path)
    args = parser.parse_args()
    if args.command == "build":
        build(args.sheet, args.out)
    else:
        merge(args.sheet, args.answers)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
