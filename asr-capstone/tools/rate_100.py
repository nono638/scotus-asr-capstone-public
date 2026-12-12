"""A page on this laptop for Noah to rate his 100 held-out sentences, one at a time.

    python asr-capstone/tools/rate_100.py

It opens http://127.0.0.1:8795/ in the browser. Every click is saved straight into
findings/severity/noah-100.csv, the same file and the same columns as before, so a
rating session can stop at any point and carry on later. Close Excel first: Excel
locks the file and the page cannot save while it is open there.

The page shows the same two texts as the sheet and nothing else about a sentence:
no judge's level, no engine name. It shows the judge's own guide to the five levels
(SEVERITY_GUIDE in judge_failures.py), and the judge's note on African American
English for the CORAAL sentences, so Noah and the judge rate against the same words.
It also marks the words that differ between the two bracketed stretches.

Only this laptop can reach it (127.0.0.1). Stop it with Ctrl+C.
"""
import argparse
import csv
import json
import os
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import judge_failures

HERE = Path(__file__).resolve().parent
SHEET = HERE.parent / "findings" / "severity" / "noah-100.csv"
PAGE = HERE / "rate_100_page.html"

# What each of Noah's columns may hold. Anything else is refused, not saved.
ALLOWED = {"severity_0_to_4": {"", "0", "1", "2", "3", "4"},
           "reader_would_notice_y_n": {"", "y", "n"},
           "record_looks_wrong_y": {"", "y"}}
lock = threading.Lock()


def read_sheet(path: Path) -> tuple[list[str], list[dict]]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    return list(reader.fieldnames), rows


def write_sheet(path: Path, columns: list[str], rows: list[dict]) -> None:
    """Written whole to a second file, then swapped in, so a crash cannot leave half a sheet."""
    spare = path.with_name(path.name + ".saving")
    with open(spare, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(spare, path)


def save_one(path: Path, answer: dict) -> int:
    """Put one sentence's answers in the sheet. Returns how many sentences have a level."""
    for column, allowed in ALLOWED.items():
        if answer.get(column, "") not in allowed:
            raise ValueError(f"{column} cannot be {answer.get(column)!r}")
    notes = " ".join(str(answer.get("notes", "")).split())[:1000]
    with lock:
        # Read from the file each time, so the file is the only copy of the ratings.
        columns, rows = read_sheet(path)
        row = next((r for r in rows if r["number"] == str(answer.get("number"))), None)
        if row is None:
            raise ValueError(f"no sentence numbered {answer.get('number')!r}")
        for column in ALLOWED:
            row[column] = answer.get(column, "")
        row["notes"] = notes
        write_sheet(path, columns, rows)
        return sum(1 for r in rows if r["severity_0_to_4"].strip())


def handler_for(path: Path, port: int):
    class Handler(BaseHTTPRequestHandler):
        def send(self, code: int, body: bytes, kind: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def send_json(self, code: int, value: dict) -> None:
            self.send(code, json.dumps(value).encode("utf-8"), "application/json; charset=utf-8")

        def do_GET(self) -> None:
            if self.path == "/":
                self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            elif self.path == "/rows":
                with lock:
                    _, rows = read_sheet(path)
                self.send_json(200, {"rows": rows, "guide": judge_failures.SEVERITY_GUIDE,
                                     "aae_note": judge_failures.AAE_NOTE})
            else:
                self.send(404, b"not found", "text/plain")

        def do_POST(self) -> None:
            # Only this page may save: a page on another site cannot send JSON here
            # without the browser asking first, and nothing here answers that question.
            from_here = self.headers.get("Host", "") in (f"127.0.0.1:{port}", f"localhost:{port}")
            is_json = self.headers.get("Content-Type", "").startswith("application/json")
            if self.path != "/save" or not from_here or not is_json:
                self.send(403, b"refused", "text/plain")
                return
            try:
                answer = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
                self.send_json(200, {"rated": save_one(path, answer)})
            except PermissionError:
                self.send_json(423, {"error": "The file is open in another program, probably Excel. "
                                              "Close it there, then click the level again."})
            except (ValueError, KeyError, json.JSONDecodeError) as problem:
                self.send_json(400, {"error": str(problem)})

        def log_message(self, *args) -> None:
            pass

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--sheet", type=Path, default=SHEET, help="the CSV to rate (for testing on a copy)")
    parser.add_argument("--port", type=int, default=8795)
    parser.add_argument("--no-browser", action="store_true", help="do not open the page")
    args = parser.parse_args()

    columns, rows = read_sheet(args.sheet)
    missing = [c for c in ["number", "reference_in_context", "engine_in_context", "notes", *ALLOWED] if c not in columns]
    if missing:
        raise SystemExit(f"STOP: {args.sheet} has no column {', '.join(missing)}")
    rated = sum(1 for r in rows if r["severity_0_to_4"].strip())
    address = f"http://127.0.0.1:{args.port}/"
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler_for(args.sheet, args.port))
    print(f"{len(rows)} sentences, {rated} rated so far. Saving into {args.sheet}", flush=True)
    print(f"Rate them at {address}  (Ctrl+C here to stop)", flush=True)
    if not args.no_browser:
        webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("stopped")


if __name__ == "__main__":
    main()
