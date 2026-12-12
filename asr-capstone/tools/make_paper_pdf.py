"""Turn the final paper (final-paper/paper.md) into final-paper/final-paper.pdf (8 Dec 2026).

Adapted from midterm/make_pdf.py, as final-paper/outline.md planned: the paper is written in
Markdown and Edge prints it, in 12-point type with one-inch margins and page numbers. Quarto
would need a system-wide install, which the project's rules forbid; the syllabus accepts PDF.

Takes the paper from "## Abstract" (added 8 Dec, when the professor's comments asked for one) or
else "## 1. Introduction" to the end (or to a "## Notes" heading, if there is one), adds the
title block, and prints it. Then it reports:
    - the page count, against the syllabus's "no less than 15 to 20 pages";
    - any [CHECK ...] or [placeholder] still in the text;
    - any image the text names that does not exist (figures are in final-paper/figures/, drawn
      by tools/paper_figures.py);
    - any number from the outline's "Numbers that must not appear" list (a warning to look,
      since a number can also appear for another reason).

    python asr-capstone/tools/make_paper_pdf.py [--source PATH] [--out PATH]
"""
import argparse
import re
import sys
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

CAPSTONE = Path(__file__).resolve().parent.parent
PAPER = CAPSTONE / "final-paper"

# The title is still Noah's question 3 in final-paper/outline.md; the midterm's for now.
TITLE = "When the Best Score Is Not the Best Record"
SUBTITLE = "How speech recognition engines and human transcribers handle ambiguous speech"
BYLINE = "Noah Collin · DATA 698 Capstone, CUNY School of Professional Studies · Final paper, 13 December 2026"

#: final-paper/outline.md, "Numbers that must not appear (out of date or wrong)".
STALE = [
    (r"\b146\b", "the midterm's miscounted reversal count (146/121/80); today 126/92/87/81"),
    (r"\b124\b[^.\n]{0,20}\b93\b", "the midterm's reversal counts 124/93/89/81; today 126/92/87/81"),
    (r"(?i)\b4 (serious )?of 188\b", "a weighted share times 188, not a count"),
    (r"\b234\b", "the flip README's old figure note; the count is 199 (Whisper better, verbatim)"),
    (r"\b8 to 13 ?%", "the midterm's searched-for cases, not comparable to the random sample"),
    (r"\b15\.8\b", "the seven-engine 2017 error model; the four-engine figure is 10.0"),
    (r"(?i)\b41 times\b", "the seven-engine 2017 error model; the four-engine figure is about 78 times"),
]

CSS = """
@page { size: Letter; margin: 1in; }
body { font-family: "Times New Roman", Times, serif; font-size: 12pt; line-height: 1.15;
       color: #000; }
h1.title { font-size: 17pt; text-align: center; margin: 0 0 4pt; }
p.subtitle { font-size: 12.5pt; text-align: center; font-style: italic; margin: 0 0 6pt; }
p.byline { font-size: 10.5pt; text-align: center; margin: 0 0 18pt; }
h2 { font-size: 13.5pt; margin: 16pt 0 4pt; break-after: avoid; }
h3 { font-size: 12pt; margin: 12pt 0 3pt; break-after: avoid; }
p { margin: 0 0 7pt; text-align: left; }
ul, ol { margin: 0 0 7pt; padding-left: 20pt; }
li { margin-bottom: 3pt; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; line-height: 1.2;
        margin: 4pt 0 10pt; break-inside: avoid; }
th, td { border: 0.5pt solid #999; padding: 3pt 4pt; vertical-align: top; text-align: left; }
th { background: #eee; }
img { display: block; max-width: 6.5in; max-height: 4.3in; margin: 6pt auto 2pt; }
p.figure { break-inside: avoid; break-after: avoid; }
p.caption { font-size: 10pt; margin-bottom: 10pt; break-inside: avoid; }
p.caption.table { break-after: avoid; margin-bottom: 3pt; }
code { font-family: Consolas, monospace; font-size: 10pt; }
.refs p { padding-left: 0.4in; text-indent: -0.4in; font-size: 10.5pt; margin-bottom: 3pt; }
"""


def paper_text(source: Path) -> str:
    text = source.read_text(encoding="utf-8")
    start = next((h for h in ("## Abstract", "## 1. Introduction") if h in text), None)
    if start is None:
        raise SystemExit(f"STOP: {source} has no '## Abstract' or '## 1. Introduction' heading to start from")
    body = text[text.index(start):]
    m = re.search(r"^## Notes\b", body, re.M)
    if m:
        body = body[:m.start()]
    return body.rstrip().rstrip("-").rstrip()


def to_html(body: str) -> str:
    html = markdown.markdown(body, extensions=["tables", "sane_lists"])
    # Captions: a paragraph starting "Figure n." or "Table n." gets the caption style.
    html = re.sub(r"<p>(Figure \d+\.)", r'<p class="caption"><b>\1</b>', html)
    html = re.sub(r"<p>(Table \d+\.)", r'<p class="caption table"><b>\1</b>', html)
    html = re.sub(r"<p>(<img [^>]+>)</p>", r'<p class="figure">\1</p>', html)
    # Hanging indent for the reference list.
    i = html.find("<h2>References</h2>")
    if i >= 0:
        html = html[:i] + '<div class="refs">' + html[i:] + "</div>"
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{TITLE}</title>
<style>{CSS}</style></head><body>
<h1 class="title">{TITLE}</h1><p class="subtitle">{SUBTITLE}</p><p class="byline">{BYLINE}</p>
{html}</body></html>"""


def checks(body: str, base: Path) -> list[str]:
    """What is still unfinished or stale in the text."""
    found = [f"still marked: {m[:110]}" for m in re.findall(r"\[(?:CHECK[^\]]*|placeholder[^\]]*|repository link)\]", body)]
    for src in re.findall(r"!\[[^\]]*\]\(([^)\s]+)", body):
        if not (base / src).exists():
            found.append(f"image not found: {src}")
    for pattern, why in STALE:
        for m in re.finditer(pattern, body):
            line = body.count("\n", 0, m.start()) + 1
            found.append(f"stale number? '{m.group(0)}' (line {line} of the paper's text): {why}")
    return found


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--source", type=Path, default=PAPER / "paper.md")
    ap.add_argument("--out", type=Path, default=PAPER / "final-paper.pdf")
    args = ap.parse_args()
    args.source, args.out = args.source.resolve(), args.out.resolve()   # the browser needs full paths
    if not args.source.exists():
        raise SystemExit(f"STOP: {args.source} does not exist yet")
    body = paper_text(args.source)
    # The page is written beside the paper so its relative image paths (figures/...) resolve.
    html = args.source.parent / "_print.html"
    html.write_text(to_html(body), encoding="utf-8")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="msedge")   # Playwright's own Chromium is not installed
            page = browser.new_page()
            page.goto(html.as_uri())
            page.wait_for_load_state("networkidle")
            page.pdf(path=str(args.out), format="Letter", print_background=True,
                     margin={"top": "1in", "bottom": "1in", "left": "1in", "right": "1in"},
                     display_header_footer=True, header_template="<span></span>",
                     footer_template='<div style="font-size:9pt;width:100%;text-align:center;'
                                     'font-family:Times New Roman"><span class="pageNumber"></span></div>')
            browser.close()
    finally:
        html.unlink(missing_ok=True)
    pages = len(re.findall(rb"/Type\s*/Page[^s]", args.out.read_bytes()))
    print(f"wrote {args.out}: {pages} pages (the syllabus asks for no less than 15 to 20), "
          f"{len(body.split()):,} words from the introduction to the end")
    left = checks(body, args.source.parent)
    if left:
        print(f"\nTo look at ({len(left)}):")
        for x in left:
            print("  ", x)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
