"""A shortlist of smoothing examples for Noah to listen to, on this laptop only (25 Nov 2026).

The smoothing page's examples were picked by rule, not for interest. Noah agreed to rank the
1,958 pairs that may be shown by how much the meaning changes (tools/smoothing_interest.py),
have Claude read the top of the lists, and listen to a shortlist himself. Claude read about 270:
the top 16 of "overrode" and 14 of "recovered" per data set and the top 24 of the third group,
then the dialect, more-usual-word, grammar and added-word ones as well, since the meaning score
undervalues those. The SHORTLIST below is Claude's choice from those. Six a list, up to four
to be shown. The third group's pairs barely move the meaning at all, so it was not ranked.

The page says who wrote what, so what Noah hears here chooses examples. It is not a blind test
and no rate may be computed from it.

Two answers for each:
    show    yes / maybe / no
    heard   what was said at the spot: reference / parakeet / other / neither / unclear
Saved to findings/smoothing/shortlist-answers.csv at once (the last answer for a case counts).

The clips stay outside the repository and the site: Earnings-22's audio may not be published.

    python tools/smoothing_shortlist.py --build    # cut the clips (once)
    python tools/smoothing_shortlist.py            # open the page
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd

import smoothing_page as page

OUT = page.SMOOTHING / "shortlist-answers.csv"
FIELDS = ["case", "show", "heard", "note", "at"]
CLIPS = Path("D:/scotus-corpus/experiments/smoothing-shortlist")
HTML = Path(__file__).resolve().parent / "smoothing_shortlist.html"
SHOW = {"yes", "maybe", "no"}
HEARD = {"reference", "parakeet", "other", "neither", "unclear"}

SHORTLIST = """
A0759 A0958 A0790 A0854 A0778 A0819
A0750 A0666 A0535 A0523 A0637 A0593
A0232 A0075 A0072 A0214 A0128 A0108
A0431 A0462 A0277 A0334 A0467 A0253
B1398 B1295 B1328 B1146 B1254 B1304
B0894 B0824 B1005 B0771 B0727 B0990
B0314 B0132 B0175 B0116 B0309 B0100
B0429 B0380 B0679 B0591 B0366 B0684
C0585 C0531 C0571 C0258 C0105 C0049
""".split()
GROUPS = {"A": "The language model recovered a word", "B": "The language model overrode it",
          "C": "Parakeet kept something the reference lacks"}


def rows() -> dict[str, dict]:
    t = page.judged()
    fit = pd.concat([page.eligible(t, letter, page.EXCLUDED) for letter in "ABC"])
    known = set(fit["case"])
    missing = [c for c in SHORTLIST if c not in known]
    if missing or len(set(SHORTLIST)) != len(SHORTLIST):
        raise SystemExit(f"STOP: not cases that may be shown, or twice in the list: {missing}")
    return {r["case"]: r for r in t.to_dict("records") if r["case"] in set(SHORTLIST)}


def build() -> int:
    import clips
    import lineup
    import soundfile as sf
    CLIPS.mkdir(parents=True, exist_ok=True)
    have = rows()
    for corpus in sorted({r["corpus"] for r in have.values()}):
        jobs = {(str(j["term"]), str(j["docket"])): j for j in lineup.recordings(corpus)}
        for case in SHORTLIST:
            r, out = have[case], CLIPS / f"{case}.mp3"
            if r["corpus"] != corpus or out.exists():
                continue
            job = jobs[(str(r["part"]), str(r["recording"]))]
            start, end = float(r["start"]), float(r["end"])
            breaks = clips.sentence_breaks([lineup.load(job)["Parakeet"][3]])
            a, b = clips.snap_window(start, end, clips.SHORT, breaks, sf.info(job["audio"]).duration)
            clips.cut_clip(Path(job["audio"]), a, b, out)
            clips.normalize_clip(out)
            print(f"{case} {corpus} {r['recording']} {a:.1f}-{b:.1f}", flush=True)
    print(f"{sum((CLIPS / f'{c}.mp3').exists() for c in SHORTLIST)} of {len(SHORTLIST)} clips in {CLIPS}")
    return 0


def answers() -> dict[str, dict]:
    if not OUT.exists():
        return {}
    df = pd.read_csv(OUT, dtype=str, keep_default_na=False).drop_duplicates("case", keep="last")
    return {r["case"]: r for r in df.to_dict("records")}


def items() -> list[dict]:
    have, done = rows(), answers()
    out = []
    for case in SHORTLIST:
        e = page.example(have[case])
        out.append({**{k: e[k] for k in ("case", "letter", "dataset", "recording", "at", "other", "reference",
                                          "parakeet", "otherLine", "smoothing", "reason")},
                    "group": GROUPS[e["letter"]], "answer": done.get(case)})
    return out


def save(a: dict) -> None:
    if a.get("case") not in SHORTLIST or a.get("show") not in SHOW or a.get("heard") not in HEARD:
        raise ValueError("not an answer")
    new = not OUT.exists()
    with OUT.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(FIELDS)
        w.writerow([a["case"], a["show"], a["heard"], " ".join(str(a.get("note", "")).split())[:500],
                    datetime.now(timezone.utc).isoformat(timespec="seconds")])


class Handler(BaseHTTPRequestHandler):
    def reply(self, body: bytes, kind: str, code: int = 200) -> None:
        """Sends a part of the file when the browser asks for one, so a clip can be replayed from its start."""
        part = self.headers.get("Range", "")
        if code == 200 and part.startswith("bytes="):
            a, _, b = part[6:].partition("-")
            first, last = int(a or 0), min(int(b) if b else len(body) - 1, len(body) - 1)
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {first}-{last}/{len(body)}")
            body = body[first:last + 1]
        else:
            self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            return self.reply(HTML.read_bytes(), "text/html; charset=utf-8")
        if path == "/api/items":
            return self.reply(json.dumps(items(), ensure_ascii=False).encode(), "application/json; charset=utf-8")
        name = path.removeprefix("/clip/").removesuffix(".mp3")
        if path.startswith("/clip/") and name in SHORTLIST and (CLIPS / f"{name}.mp3").exists():
            return self.reply((CLIPS / f"{name}.mp3").read_bytes(), "audio/mpeg")
        self.reply(b"not found", "text/plain", 404)

    def do_POST(self):
        # Only this page may save: another site open in the browser would send its own Origin.
        if self.headers.get("Origin", "") not in (f"http://{self.headers.get('Host')}", ""):
            return self.reply(b"no", "text/plain", 403)
        try:
            save(json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0)))))
        except (ValueError, KeyError) as e:
            return self.reply(str(e).encode(), "text/plain", 400)
        self.reply(b"{}", "application/json")

    def log_message(self, *args):
        pass


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--build", action="store_true", help="cut the clips")
    p.add_argument("--port", type=int, default=8793)
    p.add_argument("--no-browser", action="store_true")
    a = p.parse_args()
    if a.build:
        return build()
    items()     # stop here, not in the browser, if the list is wrong
    server = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    url = f"http://127.0.0.1:{a.port}/"
    print(f"Open {url}   (Ctrl+C ends it; every answer is already saved)")
    if not a.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
