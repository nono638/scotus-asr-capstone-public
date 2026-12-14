"""Slide charts for the presentation: the same 36 charts, with few words and large type.

The question
    Can someone in the audience get the point of each chart in a few seconds? The charts from
    final_visualizations.py carry a long title, a two-line explanation and a paragraph of small
    print, which suits a page and not a slide. (Asked for by Noah on 12 December 2026.)

How to run (from asr-capstone; no GPU, no network, about a minute):
    ..\\.venv\\Scripts\\python.exe tools\\slide_visualizations.py
    ..\\.venv\\Scripts\\python.exe tools\\slide_visualizations.py 07 12     # only these charts

How it works
    It runs each chart function of final_visualizations.py as it stands, so the bars, dots and
    lines are the same drawing from the same files under findings/. Only three things differ:
    the title and the line under it are the short ones in WORDS below, set in larger type; the
    small print and the source line are left off; and the plot is taller, because it gets the
    room the words gave up. The drawing itself keeps the size it was laid out and checked at
    (making every letter larger was tried, and names under the bars ran into each other).

    No figure is typed in here. A short title takes its numbers from the long title of the same
    chart ({t[0]} is the first number in it, {s[0]} the first in its sub-title), and the long
    title computes them from the files. Each entry in WORDS says how many numbers it expects to
    find; if a long title is reworded so that the count changes, this script stops and names the
    chart, and the short title has to be checked by hand.

    The small print left off here is not optional reading: it says what was counted, by what,
    and what the chart does not show. It is in final-paper/final-visualizations/ and on the
    site, and belongs in the speaker's notes.

What it writes
    final-paper/slide-visualizations/NN-name.png, 200 dpi, 16:9, white background, the same file
    names as final-paper/final-visualizations/. Nothing else is changed: the long charts and the
    site's charts are untouched.
"""
from __future__ import annotations

import re
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import final_visualizations as fv  # noqa: E402

OUT = fv.ROOT / "final-paper" / "slide-visualizations"
NUM = re.compile(r"(?<![\w.-])\d{1,3}(?:,\d{3})*(?:\.\d+)?(?![\w])|(?<![\w.-])\d+(?:\.\d+)?(?![\w])")

# chart: (numbers in the long title, numbers in the long sub-title, short title, short line under it)
WORDS = {
    "01": (2, 2, "{t[0]} hours of audio in four data sets; {t[1]}% is Supreme Court",
           "Hours of audio per data set. {s[0]} recordings, each transcribed by all four engines."),
    "02": (6, 0, "{t[0]} to {t[1]} words in 100 wrong on the Supreme Court; {t[3]} to {t[4]} elsewhere",
           "Word error rate (WER) by engine and data set. Lower is better. Best engine in bold."),
    "03": (0, 0, "Supreme Court recordings are all alike; the others vary widely",
           "Share of recordings at each word error rate. Black line: the middle recording."),
    "04": (0, 0, "Supreme Court: a tight band. Elsewhere: excellent to unusable",
           "One dot per recording, at its word error rate. Black bar: the middle recording."),
    "05": (2, 1, "Scored as the record is written, no transcript reaches {t[1]}%",
           "One dot per argument. Solid: benchmark rule. Hollow: capitals and punctuation counted too."),
    "06": (4, 1, "Other data sets: {t[0]} to {t[1]} times the Supreme Court's error rate",
           "Hollow: as measured. Solid: audio quality held equal ({t[2]} to {t[3]} times). Bars: {s[0]}% ranges."),
    "07": (1, 0, "In noisy audio the Supreme Court's lead disappears",
           "Word error rate by signal-to-noise ratio (SNR). Higher SNR means cleaner audio."),
    "08": (3, 0, "The Supreme Court is not the cleanest audio",
           "Share of words in each signal-to-noise band. Top band: {t[0]}% Supreme Court, {t[1]}% Earnings-22."),
    "09": (2, 0, "Two people talking at once: {t[0]}% of words differ from the record, against {t[1]}%",
           "Supreme Court. Word error rate by what is happening in that second of audio."),
    "10": (2, 1, "Overlap and speaker changes: {t[0]}% of the words, {t[1]}% of the errors",
           "Supreme Court. Where the words fall, and where the engines' errors fall."),
    "11": (1, 3, "All {t[0]} audio effects held on two terms never looked at",
           "How many times higher the error rate is with each condition. Solid: first terms. Hollow: held-out terms."),
    "12": (2, 1, "Every engine gets at least {t[0]}% of overlapping speech wrong",
           "Supreme Court. Left: error rate with one speaker (pale) and in overlap (solid). Right: the multiple."),
    "13": (0, 1, "Overlapping speech goes with more errors in every data set",
           "How many times higher the error rate is than with one speaker. Solid: overlap. Hollow: speaker change."),
    "14": (0, 2, "The surer the overlap, the higher the error rate",
           "Word error rate by the overlap detector's score ({s[0]} = one speaker, {s[1]} = two at once)."),
    "15": (3, 0, "The damage is local: {t[0]}% wrong in overlap, {t[1]}% two seconds away",
           "Supreme Court. Word error rate by distance from the nearest overlapping speech."),
    "16": (2, 0, "Noise matters most with one speaker: {t[0]}% wrong becomes {t[1]}%",
           "Supreme Court. Word error rate in ordinary (pale) and noisy (dark) seconds, by turn-taking."),
    "17": (3, 0, "Clean audio is not solved: the best engine still gets {t[0]}% wrong",
           "Bars: word error rate on clean seconds only. Black line: the same engine on all audio."),
    "18": (0, 0, "Engines do not mostly invent words in silence",
           "Added words per minute: where there is speech (pale) and where there is none (solid)."),
    "19": (4, 5, "Most errors do not matter: about {t[2]} in {t[3]} are serious",
           "Left: error sentences by how serious an AI judge rated them. Right: the share rated serious."),
    "20": (1, 3, "Fewest serious errors per hour on the Supreme Court: Whisper, {t[0]}",
           "Serious errors per hour of audio, as rated by an AI judge. Bars: {s[2]}% ranges. Lower is better."),
    "21": (2, 3, "Bad audio makes more errors, not worse ones",
           "Share of error sentences an AI judge rated serious, by what the audio was like. Bars: {s[2]}% ranges."),
    "22": (4, 1, "The author called {t[1]} of {t[0]} sentences serious; AI judges, {t[2]} and {t[3]}",
           "Share of all error sentences that would be serious, by each rater's standard. Bars: {s[0]}% ranges."),
    "23": (2, 3, "A sentence's error rate is a weak sign of a serious error",
           "How well each score picks out serious sentences ({s[0]} is a coin toss, {s[1]} is perfect)."),
    "24": (3, 2, "In very short sentences the error rate points the wrong way",
           "How well error rate (black) and wrong-word count (grey) pick out serious errors, by sentence length."),
    "25": (0, 0, "Qwen3 leads under every scoring rule; last place changes",
           "Supreme Court. Word error rate of each engine under four scoring rules."),
    "26": (2, 0, "Under a stricter rule every engine is {t[0]} to {t[1]} points worse",
           "Word error rate under the benchmark rule (solid) and an NCRA-style rule (pale). Same best engine."),
    "27": (3, 1, "Qwen3 reaches {t[0]}% on {t[1]}% of arguments, or {t[2]}% by a stricter rule",
           "Share of Supreme Court arguments at {t[0]}% accuracy. Solid: benchmark rule. Pale: NCRA-style rule."),
    "28": (0, 1, "The best engine depends on which human transcript is used",
           "Word error rate on the same {s[0]} earnings calls, against a verbatim and a clean transcript."),
    "29": (2, 0, "In {t[0]} of {t[1]} arguments the winner depends on the scoring rule",
           "One dot per argument: Qwen3's lead over Whisper under two rules. Dark dots change winner."),
    "30": (3, 1, "Parakeet reversed the meaning most often: {t[0]} times",
           "Supreme Court. Places where the engine says the opposite of the human transcript. Others: {t[1]} to {t[2]}."),
    "31": (3, 0, "Legal terms go wrong {t[0]} times as often as ordinary words",
           "Supreme Court. Share of words wrong: ordinary content words (pale) and legal terms (solid)."),
    "32": (2, 1, "Engines rewrite African American English into standard English",
           "CORAAL. Share of African American English grammar written in the standard form. Bars: {s[0]}% ranges."),
    "33": (2, 0, "Within CORAAL, the place matters more than the engine",
           "Word error rate of each engine on each part of CORAAL: from about {t[0]}% to {t[1]}%."),
    "34": (1, 2, "East and Southeast Asian speakers: {t[0]} times the error rate",
           "EdAcc. Error rate by first language, as a multiple of English-only speakers. Bars: {s[1]}% ranges."),
    "35": (2, 2, "Fast speech looks worse, but the cause is interruption",
           "Supreme Court. Error rate on slow (pale) and fast (solid) words. Left: all words. Right: calm words only."),
    "36": (2, 0, "Combining the four engines removes {t[0]} to {t[1]}% of Qwen3's errors",
           "Word error rate: Qwen3 alone, a plain vote of the four engines, and a learned trust table."),
}

_now = {"id": ""}


def short_words(cid: str, title: str, subtitle: str) -> tuple[str, str]:
    """The short title and line for chart cid, with numbers taken from the long ones."""
    nt, ns, t_short, s_short = WORDS[cid]
    t, s = NUM.findall(title), NUM.findall(subtitle)
    if (len(t), len(s)) != (nt, ns):
        raise SystemExit(
            f"chart {cid}: the long title and sub-title now hold {len(t)} and {len(s)} numbers, not {nt} and {ns}.\n"
            f"   title:     {title}\n   sub-title: {subtitle}\n"
            "   Check the short words for this chart in WORDS (slide_visualizations.py), then correct the counts.")
    return t_short.format(t=t, s=s), s_short.format(t=t, s=s)


def frame(title, subtitle, note, source, nrows=1, ncols=1, sharex=False, sharey=False,
          left=0.07, right=0.97, wspace=0.12, hspace=0.3, xlabel_room=0.05, **grid):
    """Stands in for fv.frame(): the same 16:9 figure with the short words and no small print."""
    title, subtitle = short_words(_now["id"], title, subtitle)
    fig = fv.plt.figure(figsize=(12.8, 7.2))
    t = textwrap.wrap(title, 66)
    s = textwrap.wrap(subtitle, 118)
    y = 0.962
    fig.text(0.035, y, "\n".join(t), fontsize=24, fontweight="bold", va="top", ha="left", linespacing=1.15)
    y -= 0.054 * len(t) + 0.012
    fig.text(0.035, y, "\n".join(s), fontsize=14, color=fv.INK2, va="top", ha="left", linespacing=1.3)
    y -= 0.036 * len(s) + 0.07
    axes = fig.subplots(nrows, ncols, sharex=sharex, sharey=sharey, squeeze=False,
                        gridspec_kw=dict(left=left, right=right, top=y, bottom=0.04 + xlabel_room,
                                         wspace=wspace, hspace=hspace, **grid))
    for ax in axes.ravel():
        ax.tick_params(length=0)
        ax.set_axisbelow(True)
    return fig, (axes[0, 0] if nrows * ncols == 1 else axes)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=200, facecolor="white")
    fv.plt.close(fig)


def main(argv):
    missing = [f.__name__ for f in fv.CHARTS if f.__name__[1:3] not in WORDS]
    if missing:
        raise SystemExit(f"no short words yet for: {', '.join(missing)} (add them to WORDS)")
    fv.frame, fv.save = frame, save
    want = set(argv)
    for f in fv.CHARTS:
        cid = f.__name__[1:3]
        if want and cid not in want:
            continue
        _now["id"] = cid
        f()
        print(f"   {cid} done")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
