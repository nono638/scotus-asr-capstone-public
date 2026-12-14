"""The presentation as a PowerPoint file: thirteen slides for a 15-minute talk.

The question
    Which slides, in which order, tell the project in about twelve minutes, leaving two or three
    for showing the website? (Asked for by Noah on 14 December 2026: "one or two intro slides,
    and then perhaps about 1 slide a minute".)

How to run (from asr-capstone; no GPU, no network, a few seconds):
    ..\\.venv\\Scripts\\python.exe tools\\slide_visualizations.py     # first, if the charts are stale
    ..\\.venv\\Scripts\\python.exe tools\\build_slides.py

How it works
    A chart slide is one picture from final-paper/slide-visualizations/ filling the slide; the
    chart carries its own short title, so the slide adds no words. Its speaker's notes are a line
    to say and then the chart's paragraph from final-paper/final-visualizations/README.md, which
    holds the small print the slide chart leaves off (what was counted, by what, and what the
    chart does not show). The two example errors on slide 10 are read from the built home page
    (site/index.html), so they are the cards the site shows. No figure is typed into a slide:
    the charts compute theirs, and the text slides state none.

    The order is DECK below. To change the talk, edit DECK and run this again. Running it
    replaces the file, so changes made by hand in PowerPoint are lost: keep a copy under another
    name before editing by hand.

What it writes
    final-paper/presentation.pptx (16:9). The title slide has a place for the speaker's name,
    left empty here because this folder is published.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "final-paper" / "slide-visualizations"
README = ROOT / "final-paper" / "final-visualizations" / "README.md"
OUT = ROOT / "final-paper" / "presentation.pptx"
SITE = "asrproject2026.pages.dev"
INK, MUTED, RED = RGBColor(0x1A, 0x1A, 0x1A), RGBColor(0x66, 0x66, 0x66), RGBColor(0xB4, 0x2B, 0x2B)
FONT = "Segoe UI"

# ("chart", number, what to say) or ("title" | "cards" | "bullets" | "close", ...).
DECK = [
    ("title", "Is machine transcription ready to replace a certified verbatim record?",
     "Four open speech-recognition engines against human transcripts, on four kinds of speech",
     "Who I am: a court reporter. Why I asked: vendors quote one accuracy number, and courts are being asked to "
     "trust it. The plan for the talk: how accurate, what the number hides, which errors matter, then the website."),
    ("chart", "01", "The setting. Four collections of real speech, each with a human transcript, each transcribed by "
                    "four open engines. Three engines ran on a laptop; the largest ran on a rented graphics card."),
    ("chart", "02", "The headline score. The Supreme Court is far easier than the other three, and no engine wins "
                    "everywhere. The gap between data sets is much bigger than the gap between engines."),
    ("chart", "06", "The first question anyone asks: is the Supreme Court just better audio? Only in part. "
                    "Holding measured audio quality equal shrinks the gap but does not close it."),
    ("chart", "27", "The score depends on the scoring rule. The same transcripts pass a 95% bar far more often under "
                    "the benchmark rule than under a rule closer to how court reporters are graded."),
    ("chart", "28", "And it depends on the reference. Two professional transcripts of the same calls disagree with "
                    "each other, and which one you score against changes the order of the engines."),
    ("chart", "09", "Where the errors are. When two people talk at once the error rate is about ten times higher. "
                    "Say aloud: this held on two terms never looked at. Also say: by ear, the engine was the one in "
                    "error in only half of the overlap clips I could judge; these are differences from the record."),
    ("chart", "19", "The turn in the talk, from how many errors to which errors. By an AI judge's rating, most "
                    "differences are nothing a reader would care about."),
    ("chart", "22", "But whose standard? I rated the same sentences, and I called far more of them serious than "
                    "either AI judge. One rater, who is the study's author, so the range is wide."),
    ("cards", "Two errors the accuracy score counts like any other",
     "These are the two cards at the top of the website. In the first, a number changes. In the second, nearly "
     "every word is right and the sentence says the opposite. They were picked to be clear, not drawn at random. "
     "I can play both on the site at the end."),
    ("chart", "36", "What worked a little and what did not. Combining the engines removes a few percent of the "
                    "errors, a planned test that held. Adding audio measurements to the combining model added "
                    "nothing: a planned test that showed no gain."),
    ("bullets", "Limits, and how AI was used",
     ["Every severity label is a language model reading text. Nobody listened to those sentences.",
      "One human rater checked the judges, and that rater is me.",
      "The human transcript is the yardstick, and it is sometimes the one that is wrong.",
      "Several findings were found after looking, not predicted. The slides say which were tested.",
      "Claude Code wrote nearly all the code and drafted the pages. I chose the questions, the data sets and "
      "the engines, and checked the work by listening."],
     "Keep this short. The point is that the listener knows what rests on a person's ear and what rests on a model."),
    ("close", "An accuracy score depends on how errors are counted, and it does not say which errors matter.",
     ["The engines are more accurate than I expected on clear, single-speaker speech.",
      "The score moves with the scoring rule and with the reference transcript.",
      "The errors cluster where people talk over each other."],
     "Then switch to the website for two or three minutes: the home page's two cards (play both), one data-set "
     "page, and the severity page."),
]


def chart_notes(number: str) -> str:
    """The chart's paragraph from the charts' README: the small print the slide leaves off."""
    text = README.read_text(encoding="utf-8")
    m = re.search(rf"^### {number}-[^\n]*\n(.*?)(?=^### |^## |\Z)", text, re.S | re.M)
    if not m:
        raise SystemExit(f"chart {number}: no section in {README.name}")
    return " ".join(m.group(1).split())


def home_cards() -> list[dict]:
    """The two cards at the top of the built home page."""
    page = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    data = json.JSONDecoder().raw_decode(page[page.index("const D = ") + 10:])[0]
    cards = data["contrast"]["cards"]
    if len(cards) != 2:
        raise SystemExit(f"the home page has {len(cards)} cards at the top, not 2; slide 10 needs rewriting")
    return cards


def write(frame, text: str, size: int, bold: bool = False, colour=INK, first: bool = False, space: int = 0):
    p = frame.paragraphs[0] if first else frame.add_paragraph()
    run = p.add_run()
    run.text = text
    run.font.size, run.font.bold, run.font.name = Pt(size), bold, FONT
    run.font.color.rgb = colour
    p.space_after = Pt(space)
    return p


def box(slide, left: float, top: float, width: float, height: float):
    frame = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height)).text_frame
    frame.word_wrap = True
    return frame


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
    blank = deck.slide_layouts[6]
    for kind, *rest in DECK:
        slide = deck.slides.add_slide(blank)
        if kind == "chart":
            number, say = rest
            picture = next(iter(CHARTS.glob(f"{number}-*.png")), None)
            if picture is None:
                raise SystemExit(f"no slide chart {number} in {CHARTS}; run slide_visualizations.py first")
            slide.shapes.add_picture(str(picture), Emu(0), Emu(0), width=deck.slide_width, height=deck.slide_height)
            notes = f"{say}\n\nThe chart's small print ({picture.name}): {chart_notes(number)}"
        elif kind == "title":
            title, sub, notes = rest
            f = box(slide, 0.9, 1.7, 11.5, 2.6)
            write(f, title, 40, bold=True, first=True, space=18)
            write(f, sub, 22, colour=MUTED)
            f = box(slide, 0.9, 5.4, 11.5, 1.2)
            write(f, "[Your name]", 20, first=True)
            write(f, f"CUNY SPS, DATA 698, Fall 2026   ·   {SITE}", 16, colour=MUTED)
        elif kind == "cards":
            title, notes = rest
            write(box(slide, 0.6, 0.45, 12.1, 1.0), title, 32, bold=True, first=True)
            for i, card in enumerate(home_cards()):
                f = box(slide, 0.6 + 6.2 * i, 1.75, 5.9, 5.2)
                write(f, card["title"], 22, bold=True, colour=RED, first=True, space=12)
                write(f, card["explanation"], 18, space=14)
                write(f, card["where"], 13, colour=MUTED)
        else:
            title, points, notes = rest
            top = 0.6 if kind == "bullets" else 1.0
            f = box(slide, 0.8, top, 11.7, 1.9)
            write(f, title, 32 if kind == "bullets" else 34, bold=True, first=True)
            f = box(slide, 0.8, top + (1.3 if kind == "bullets" else 2.3), 11.7, 3.8)
            for j, point in enumerate(points):
                write(f, "•  " + point, 20, first=j == 0, space=12)
            if kind == "close":
                write(box(slide, 0.8, 6.3, 11.7, 0.7), SITE, 24, bold=True, first=True)
        slide.notes_slide.notes_text_frame.text = notes
    deck.save(OUT)
    print(f"wrote {OUT} ({len(DECK)} slides)")


if __name__ == "__main__":
    main()
