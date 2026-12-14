"""Presentation charts for the capstone: the best and most interesting findings, one PNG each.

The question
    Which results of the semester are worth a slide, and what does each look like when it is
    drawn honestly from today's result files? (Asked for by Noah on 11 December 2026.)

How to run (from asr-capstone; no GPU, no network, about a minute):
    ..\\.venv\\Scripts\\python.exe tools\\final_visualizations.py
    ..\\.venv\\Scripts\\python.exe tools\\final_visualizations.py 07 12     # only these charts

What it reads
    Only CSV files under findings/ (each chart names its file in small text at the bottom).
    No figure is typed in: every plotted number, and every number in a title, comes from a file.
    A file that is missing or half-written (a site rebuild may be running) is retried for a
    few minutes before the chart is given up.

What it writes
    final-paper/final-visualizations/NN-name.png, 200 dpi, 16:9, white background. One function
    per chart; running the script remakes every chart. The write-up beside them (README.md) is
    written by hand, not by this script.

Colours (checked with the dataviz skill's validate_palette.js, light mode, all pairs)
    One fixed colour per engine on every chart, and a separate fixed colour per data set.
    The Supreme Court, the reference data set, is drawn in ink; the other three in hues.
"""
from __future__ import annotations

import sys
import textwrap
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
F = ROOT / "findings"
OUT = ROOT / "final-paper" / "final-visualizations"

ENGINES = ["Qwen3", "Nemotron", "Parakeet", "Whisper"]
ENGINE_COLOUR = {"Qwen3": "#257de0", "Nemotron": "#f2a600", "Parakeet": "#00b894", "Whisper": "#ec4647"}
SETS = ["scotus", "coraal", "earnings22", "edacc"]
SET_NAME = {"scotus": "Supreme Court", "coraal": "CORAAL", "earnings22": "Earnings-22", "edacc": "EdAcc"}
SET_COLOUR = {"scotus": "#2b2b2b", "coraal": "#008a17", "earnings22": "#6a4ce2", "edacc": "#ee7fac"}
SET_KIND = {"scotus": "oral arguments", "coraal": "interviews, African American Language",
            "earnings22": "company earnings calls", "edacc": "video calls, many accents"}

INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
GREY, LIGHT = "#8c8c8c", "#c9c9c9"

plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 12, "text.color": INK,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.labelsize": 12,
    "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": 11.5, "ytick.labelsize": 11.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.grid": False, "figure.facecolor": "white", "axes.facecolor": "white",
    "legend.frameon": False, "legend.fontsize": 11.5,
})


# ---------------------------------------------------------------- helpers

def rd(rel: str, **kw) -> pd.DataFrame:
    """Read a CSV under findings/, waiting if a rebuild has it half-written."""
    last = None
    for _ in range(6):
        try:
            df = pd.read_csv(F / rel, **kw)
            if len(df):
                return df
            last = ValueError("empty file")
        except (FileNotFoundError, pd.errors.EmptyDataError, pd.errors.ParserError, PermissionError) as e:
            last = e
        print(f"   waiting a minute for findings/{rel} ({last})")
        time.sleep(60)
    raise RuntimeError(f"could not read findings/{rel}: {last}")


def tint(colour: str, keep: float = 0.4) -> tuple:
    rgb = np.array(matplotlib.colors.to_rgb(colour))
    return tuple(1 - keep * (1 - rgb))


def frame(title, subtitle, note, source, nrows=1, ncols=1, sharex=False, sharey=False,
          left=0.07, right=0.97, wspace=0.12, hspace=0.3, xlabel_room=0.05, **grid):
    """A 16:9 figure with the title, subtitle, footnote and source placed; returns fig, axes."""
    fig = plt.figure(figsize=(12.8, 7.2))
    t = textwrap.wrap(title, 74)
    s = [ln for para in subtitle.split("\n") for ln in textwrap.wrap(para, 135)]
    n = [ln for para in note.split("\n") for ln in textwrap.wrap(para, 165)] if note else []
    y = 0.965
    fig.text(0.035, y, "\n".join(t), fontsize=21, fontweight="bold", va="top", ha="left", linespacing=1.15)
    y -= 0.058 * len(t) + 0.008
    fig.text(0.035, y, "\n".join(s), fontsize=12.5, color=INK2, va="top", ha="left", linespacing=1.3)
    y -= 0.036 * len(s) + 0.06
    fig.text(0.035, 0.018, "Source: " + source, fontsize=9, color=INK2, va="bottom", ha="left")
    if n:
        fig.text(0.035, 0.05, "\n".join(n), fontsize=10, color=INK2, va="bottom", ha="left", linespacing=1.3)
    bottom = 0.065 + 0.03 * len(n) + xlabel_room
    axes = fig.subplots(nrows, ncols, sharex=sharex, sharey=sharey, squeeze=False,
                        gridspec_kw=dict(left=left, right=right, top=y, bottom=bottom,
                                         wspace=wspace, hspace=hspace, **grid))
    for ax in axes.ravel():
        ax.tick_params(length=0)
        ax.set_axisbelow(True)
    return fig, (axes[0, 0] if nrows * ncols == 1 else axes)


def ygrid(ax, pct=True, top=None):
    ax.grid(axis="y", color=GRID, linewidth=1)
    ax.set_ylim(0, top)
    if pct:
        ax.yaxis.set_major_formatter(lambda v, _: f"{v:g}%")


def xgrid(ax):
    ax.grid(axis="x", color=GRID, linewidth=1)
    ax.spines["bottom"].set_visible(False)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=200, facecolor="white")
    plt.close(fig)


def dodge(ys, gap):
    """Move label heights apart so none is closer than gap; keeps the order."""
    order = np.argsort(ys)
    out = np.array(ys, dtype=float)
    for a, b in zip(order[:-1], order[1:]):
        if out[b] - out[a] < gap:
            out[b] = out[a] + gap
    return out


def engine_axis(ax, small=False):
    ax.set_xticks(range(4), ENGINES, fontsize=10.5 if small else 12)
    ax.set_xlim(-0.6, 3.6)


def set_title(ax, corpus, extra=""):
    ax.set_title(SET_NAME[corpus] + extra, fontsize=13.5, fontweight="bold", color=INK, loc="left", pad=8)


def n_recordings():
    """Recordings per data set, counted from recordings.csv."""
    r = rd("recordings.csv")
    return r[r.engine == "Qwen3"].groupby("corpus").recording.count()


def bench():
    c = rd("overnight-2/C-wer-switches.csv")
    return c[c.rule == "benchmark"].set_index(["corpus", "engine"])


def legend_patches(ax_or_fig, items, **kw):
    handles = [Patch(facecolor=c, label=l) if not isinstance(c, Line2D) else c for l, c in items]
    return ax_or_fig.legend(handles=handles, **kw)


# ---------------------------------------------------------------- the charts

def c01_data_overview():
    r = rd("recordings.csv")
    one = r[r.engine == "Qwen3"].groupby("corpus").agg(
        hours=("minutes", lambda m: m.sum() / 60), n=("recording", "count"), words=("reference_words", "sum"))
    total = one.hours.sum()
    fig, ax = frame(
        f"The study: {total:.0f} hours of audio with human transcripts, in four data sets; "
        f"{100 * one.hours['scotus'] / total:.0f}% of it is Supreme Court argument",
        f"Hours of audio in each data set. Every recording was transcribed by all four engines: "
        f"{int(one.n.sum())} recordings and {one.words.sum() / 1e6:.1f} million words of human transcript in all.",
        "Counted: recordings the four engines were all scored on. The two held-out Supreme Court terms used once as a test are not in this count.",
        "findings/recordings.csv", left=0.25, xlabel_room=0.06)
    ys = range(4)[::-1]
    for y, c in zip(ys, SETS):
        ax.barh(y, one.hours[c], height=0.5, color=SET_COLOUR[c])
        ax.text(one.hours[c] + 4, y, f"{one.hours[c]:.0f} hours  ·  {one.n[c]} recordings  ·  "
                f"{one.words[c] / 1e6:.2f} million words", va="center", fontsize=12.5)
    ax.set_yticks(list(ys), [f"{SET_NAME[c]}\n{SET_KIND[c]}" for c in SETS], fontsize=12.5, color=INK)
    ax.set_xlim(0, one.hours.max() * 1.75)
    ax.set_xlabel("Hours of audio")
    xgrid(ax)
    save(fig, "01-data-overview.png")


def c02_overall_wer():
    b = bench()
    sc = [b.wer_pooled[("scotus", e)] for e in ENGINES]
    rest = [b.wer_pooled[(c, e)] for c in SETS[1:] for e in ENGINES]
    fig, axes = frame(
        f"The engines get {min(sc):.0f} to {max(sc):.0f} words in 100 wrong on the Supreme Court, "
        f"and {min(rest):.0f} to {max(rest):.0f} in 100 on the other three data sets",
        "Word error rate (WER): wrong, missing and added words as a share of the words in the human transcript. "
        "Lower is better. The best engine on each data set is marked in bold.",
        f"Counted by a Python scoring rule (the benchmark rule: capitals, punctuation and fillers such as \"uh\" ignored), over every word of "
        f"{int(sum(b.recordings[(c, 'Qwen3')] for c in SETS))} recordings; no sample and no judge. The human transcripts have errors of their own.",
        "findings/overnight-2/C-wer-switches.csv (rule: benchmark)", ncols=4, sharey=True)
    for ax, c in zip(axes[0], SETS):
        v = [b.wer_pooled[(c, e)] for e in ENGINES]
        ax.bar(range(4), v, width=0.62, color=[ENGINE_COLOUR[e] for e in ENGINES])
        for i, x in enumerate(v):
            ax.text(i, x + 0.25, f"{x:.2f}%", ha="center", fontsize=12,
                    fontweight="bold" if x == min(v) else "normal")
        set_title(ax, c)
        engine_axis(ax, small=True)
        ygrid(ax, top=18)
    axes[0, 0].set_ylabel("Word error rate (WER)")
    save(fig, "02-overall-wer.png")


def c03_wer_histograms():
    r = rd("recordings.csv")
    r = r[r.engine.isin(ENGINES)]
    cap = 40
    over = int((r.error_rate > cap).sum())
    fig, axes = frame(
        "Recording by recording: Supreme Court arguments are all alike, while the other data sets "
        "spread from very good to very bad",
        "Each small chart is one engine on one data set: the share of recordings at each word error rate (WER), "
        "in steps of one point. The black line is the middle recording (the median).",
        f"Counted by the Python scoring rule (benchmark rule), one figure per recording and engine. {over} of {len(r):,} "
        f"scores above {cap}% are drawn in the last bar. Data sets have {r.groupby('corpus').recording.nunique().min()} to "
        f"{r.groupby('corpus').recording.nunique().max()} recordings, so bars are shares, not counts.",
        "findings/recordings.csv", nrows=4, ncols=4, sharex=True, sharey=True, left=0.13, hspace=0.22, wspace=0.08)
    bins = np.arange(0, cap + 1, 1)
    for i, c in enumerate(SETS):
        for j, e in enumerate(ENGINES):
            ax = axes[i, j]
            v = r[(r.corpus == c) & (r.engine == e)].error_rate
            h, _ = np.histogram(v.clip(upper=cap - 0.01), bins=bins)
            ax.bar(bins[:-1] + 0.5, 100 * h / len(v), width=0.92, color=ENGINE_COLOUR[e])
            med = v.median()
            ax.axvline(med, color=INK, linewidth=1.3)
            ax.text(med + 1, 0.93, f"median {med:.1f}%", fontsize=10.5, transform=ax.get_xaxis_transform(), va="top")
            ax.grid(axis="y", color=GRID, linewidth=1)
            ax.set_xlim(0, cap)
            ax.yaxis.set_major_formatter(lambda y, _: f"{y:g}%")
            ax.tick_params(labelsize=10)
            if i == 0:
                ax.set_title(e, fontsize=13.5, fontweight="bold", loc="left", pad=6)
            if j == 0:
                ax.set_ylabel(f"{SET_NAME[c]}\n({len(v)} recordings)", fontsize=11.5, color=INK, rotation=0,
                              ha="right", va="center", labelpad=10)
            if i == 3:
                ax.set_xlabel("WER of the recording (%)", fontsize=10.5)
    save(fig, "03-wer-histograms.png")


def c04_wer_strips():
    r = rd("recordings.csv")
    r = r[r.engine.isin(ENGINES)]
    cap = 40
    over = int((r.error_rate > cap).sum())
    rng = np.random.default_rng(1)
    fig, axes = frame(
        "Supreme Court arguments sit in a tight band; elsewhere the same engine ranges from "
        "excellent to unusable",
        "One dot per recording, at its word error rate (WER). The black bar, and the figure under each engine's name, is the middle recording "
        "(the median). The number of recordings is in brackets.",
        f"Counted by the Python scoring rule (benchmark rule). {over} of {len(r):,} scores above {cap}% are drawn as triangles on the top edge. "
        "Dots are spread sideways only so they can be seen.",
        "findings/recordings.csv", ncols=4, sharey=True)
    for ax, c in zip(axes[0], SETS):
        meds = []
        for i, e in enumerate(ENGINES):
            v = r[(r.corpus == c) & (r.engine == e)].error_rate.to_numpy()
            x = i + rng.uniform(-0.27, 0.27, len(v))
            ok = v <= cap
            ax.scatter(x[ok], v[ok], s=11, color=ENGINE_COLOUR[e], alpha=0.5, linewidths=0)
            ax.scatter(x[~ok], np.full((~ok).sum(), cap - 0.4), s=26, marker="^", color=ENGINE_COLOUR[e])
            m = np.median(v)
            ax.plot([i - 0.36, i + 0.36], [m, m], color=INK, linewidth=2.2, solid_capstyle="butt")
            meds.append(m)
        set_title(ax, c, f"  ({int((r.corpus == c).sum() / 4)})")
        engine_axis(ax, small=True)
        ax.set_xticklabels([f"{e}\n{m:.1f}%" for e, m in zip(ENGINES, meds)])
        ygrid(ax, top=cap)
    axes[0, 0].set_ylabel("Word error rate (WER) of each recording")
    save(fig, "04-wer-per-recording.png")


def c05_as_written():
    p = rd("accuracy-bars/per-recording.csv")
    eng = ["Qwen3", "Parakeet", "Whisper"]
    p = p[(p.corpus == "scotus") & p.engine.isin(eng)]
    n = len(p)
    hit_v = int((p.verbatim >= 95).sum())
    hit_b = {e: 100 * (p[p.engine == e].benchmark >= 95).mean() for e in eng}
    rng = np.random.default_rng(2)
    fig, ax = frame(
        f"Scored exactly as the record is written, {'none' if hit_v == 0 else hit_v} of {n} Supreme Court "
        f"transcripts reaches 95% accuracy",
        "One dot per argument. Accuracy is 100 minus the word error rate (WER). Solid dots: the benchmark rule, which ignores capitals, "
        "punctuation and fillers. Hollow dots: every word, capital and punctuation mark scored as the record has it.",
        f"Counted by Python scoring rules on {n // 3} arguments, three engines. Under the benchmark rule 95% is reached on "
        + ", ".join(f"{hit_b[e]:.0f}% of arguments by {e}" for e in eng)
        + ". Nemotron is left out: this file is from 2 December, before its 8 December repair. "
        "This is not a certification test, and the engines were never asked to punctuate the way the Court's reporters do.",
        "findings/accuracy-bars/per-recording.csv", left=0.12, xlabel_room=0.06)
    for i, e in enumerate(eng[::-1]):
        d = p[p.engine == e]
        ax.scatter(d.benchmark, i + 0.2 + rng.uniform(-0.13, 0.13, len(d)), s=16, color=ENGINE_COLOUR[e], alpha=0.6, linewidths=0)
        ax.scatter(d.verbatim, i - 0.2 + rng.uniform(-0.13, 0.13, len(d)), s=16, facecolors="none",
                   edgecolors=ENGINE_COLOUR[e], alpha=0.8, linewidths=0.9)
        ax.text(d.verbatim.min() - 0.25, i - 0.2, f"as written:\nmedian {d.verbatim.median():.1f}%", ha="right", va="center", fontsize=11)
        ax.text(d.benchmark.min() - 0.25, i + 0.2, f"benchmark rule:\nmedian {d.benchmark.median():.1f}%", ha="right", va="center", fontsize=11)
    ax.axvline(95, color=INK, linewidth=1.2)
    ax.text(95.12, -0.62, "95% accuracy", fontsize=11, va="bottom")
    ax.set_yticks(range(3), eng[::-1], fontsize=13, color=INK)
    ax.set_ylim(-0.7, 2.7)
    ax.set_xlim(74, 100)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}%")
    ax.set_xlabel("Accuracy of the transcript of one argument (axis starts at 74%)")
    xgrid(ax)
    save(fig, "05-accuracy-as-written.png")


def c06_gap_raw_adjusted():
    a = rd("overnight-2/A-regression.csv")
    a = a[(a["sample"] == "all seconds") & (a.engine == "4 engines")]
    raw = a[a.model == "raw (data set + engine)"].set_index("corpus")
    adj = a[a.model == "quality + turn-taking"].set_index("corpus")
    others = SETS[1:]
    fig, ax = frame(
        f"The other data sets have {raw.rate_ratio_vs_scotus.min():.1f} to {raw.rate_ratio_vs_scotus.max():.1f} times the Supreme "
        f"Court's error rate, and still {adj.rate_ratio_vs_scotus.min():.1f} to {adj.rate_ratio_vs_scotus.max():.1f} times "
        "with measured audio quality held equal",
        "Each data set's word error rate (WER) as a multiple of the Supreme Court's, four engines together. Hollow: as measured. "
        "Solid: from a model that holds the measured audio quality and turn-taking (overlap, speaker changes) equal. Bars are 95% ranges.",
        f"Counted: word errors by the Python scoring rule in every second of {int(raw.recordings.sum() + raw.scotus_recordings.iloc[0])} recordings. "
        "Audio quality is programs' estimates (signal-to-noise, echo, speech quality scores); nobody listened to check them. A count model (Poisson), "
        "ranges clustered by recording. Looked at after the results were known. It does not show that audio quality explains or causes any part of the gap; "
        "accent, speaking style and each transcript's conventions are not held equal.",
        "findings/overnight-2/A-regression.csv (models: raw; quality + turn-taking)", left=0.27, xlabel_room=0.06)
    for i, c in enumerate(others[::-1]):
        for d, off, filled, lab in ((raw, 0.17, False, "as measured"), (adj, -0.17, True, "measured audio quality held equal")):
            v, lo, hi = d.rate_ratio_vs_scotus[c], d.ratio_lo[c], d.ratio_hi[c]
            ax.plot([lo, hi], [i + off] * 2, color=SET_COLOUR[c], linewidth=2.2)
            ax.scatter([v], [i + off], s=130, zorder=3, facecolors=SET_COLOUR[c] if filled else "white",
                       edgecolors=SET_COLOUR[c], linewidths=2.2)
            ax.text(hi + 0.05, i + off, f"{v:.2f} times  ({lo:.2f} to {hi:.2f})   {lab}", va="center", fontsize=12)
    ax.axvline(1, color=INK, linewidth=1.3)
    ax.text(1.02, 2.62, "the same as the Supreme Court", fontsize=11, va="top")
    ax.set_yticks(range(3), [f"{SET_NAME[c]}\n{SET_KIND[c]}" for c in others[::-1]], fontsize=12.5, color=INK)
    ax.set_ylim(-0.6, 2.7)
    ax.set_xlim(0, 4.6)
    ax.set_xticks([0, 1, 2, 3])
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}×")
    ax.set_xlabel("Error rate as a multiple of the Supreme Court's")
    xgrid(ax)
    save(fig, "06-gap-raw-vs-adjusted.png")


SNR_BANDS = ["under 5 dB", "5 to 10", "10 to 15", "15 to 20", "20 to 25", "25 to 30", "30 (the cap)"]


def c07_gap_by_snr():
    a = rd("overnight-2/A-matched.csv")
    a = a[(a.subset == "all seconds") & (a.measure == "snr") & (a.engine == "4 engines")]
    s = rd("overnight-2/A-support.csv")
    s = s[(s.measure == "snr") & (s.corpus == "scotus")].set_index("band").share_of_ref_tokens_pct
    low = s[["under 5 dB", "5 to 10", "10 to 15"]].sum()
    fig, ax = frame(
        "In good audio the Supreme Court is far ahead; in noisy audio (under about 15 dB) it is transcribed no better than the others",
        "Word error rate (WER) of the four engines together, for the seconds of audio in each band of signal-to-noise ratio (SNR). "
        "Higher SNR means the speech stands further above the background.",
        f"Counted: word errors by the Python scoring rule, every recording. SNR is a program's estimate (Brouhaha), capped at 30 dB; nobody listened to check it. "
        f"Only {low:.1f}% of Supreme Court words are under 15 dB, so the left of its line rests on little audio. Seconds with no SNR estimate are left out. "
        "Looked at after the results were known.",
        "findings/overnight-2/A-matched.csv (all seconds, SNR bands, 4 engines); A-support.csv", right=0.84, xlabel_room=0.07)
    ends = []
    for c in SETS:
        d = a[a.corpus == c].set_index("band").wer_pct.reindex(SNR_BANDS)
        ax.plot(range(7), d.values, color=SET_COLOUR[c], linewidth=2.6 if c == "scotus" else 2, marker="o",
                markersize=7, markeredgecolor="white", markeredgewidth=1.5)
        ends.append(d.values[-1])
    for c, y0, y in zip(SETS, ends, dodge(ends, 2.3)):
        ax.text(6.15, y, f"{SET_NAME[c]}  {y0:.1f}%", va="center", fontsize=12)
    ax.axvspan(-0.4, 2.5, color="#f3f3f3", zorder=0)
    ax.text(1.05, 37.3, "under 15 dB: the gap is gone", ha="center", fontsize=11.5, color=INK2)
    ax.set_xticks(range(7), ["under 5", "5 to 10", "10 to 15", "15 to 20", "20 to 25", "25 to 30", "30 (the cap)"])
    ax.set_xlim(-0.4, 6.1)
    ax.set_xlabel("Signal-to-noise ratio of the second of audio, in decibels (noisy on the left, clean on the right)")
    ax.set_ylabel("Word error rate (WER)")
    ygrid(ax, top=40)
    save(fig, "07-gap-by-snr-band.png")


def c08_snr_mix():
    s = rd("overnight-2/A-support.csv")
    s = s[s.measure == "snr"]
    bands = SNR_BANDS + ["no SNR (no agreed speech)"]
    cap = {c: s[(s.corpus == c) & (s.band == "30 (the cap)")].share_of_ref_tokens_pct.iloc[0] for c in SETS}
    fig, axes = frame(
        f"By signal-to-noise ratio the Supreme Court is not the cleanest audio: {cap['scotus']:.0f}% of its words are at the "
        f"top of the scale, against {cap['earnings22']:.0f}% for Earnings-22 and {cap['edacc']:.0f}% for EdAcc",
        "Share of each data set's words spoken in seconds of each signal-to-noise band (decibels). "
        "So cleaner audio, by this measure, is not why the Supreme Court has the lowest word error rate (WER).",
        "Counted: words of the human transcript, by the estimated signal-to-noise ratio of the second they fall in (a program's estimate, Brouhaha, "
        "capped at 30 dB; nobody listened to check it). \"none\": seconds where the speech detectors did not agree there was speech.",
        "findings/overnight-2/A-support.csv (measure: snr)", ncols=4, sharey=True, xlabel_room=0.07)
    for ax, c in zip(axes[0], SETS):
        d = s[s.corpus == c].set_index("band").share_of_ref_tokens_pct.reindex(bands)
        ax.bar(range(8), d.values, width=0.7, color=SET_COLOUR[c])
        ax.text(6, d.values[6] + 1.2, f"{d.values[6]:.0f}%", ha="center", fontsize=12, fontweight="bold")
        set_title(ax, c)
        ax.set_xticks(range(8), ["<5", "5-\n10", "10-\n15", "15-\n20", "20-\n25", "25-\n30", "30\ncap", "none"], fontsize=10)
        ax.set_xlabel("SNR band (dB)", fontsize=10.5)
        ygrid(ax, top=80)
    axes[0, 0].set_ylabel("Share of the data set's words")
    save(fig, "08-snr-mix-by-data-set.png")


def _turns():
    a = rd("audio-conditions/adjusted.csv")
    return a[(a.model == "data set") & (a.engine == "4 engines")]


def c09_overlap_rate():
    a = _turns()
    t = a[(a.corpus == "scotus") & (a.term == "turns")].set_index("level")
    one = t.raw_wer_without.iloc[0]
    rows = [("One speaker,\nno change", one, None),
            ("A speaker change,\nno overlap", t.raw_wer_with["speaker change only"], t.ref_tokens_with["speaker change only"]),
            ("Overlap,\nno speaker change", t.raw_wer_with["overlap only"], t.ref_tokens_with["overlap only"]),
            ("Overlap and a\nspeaker change", t.raw_wer_with["overlap and speaker change"], t.ref_tokens_with["overlap and speaker change"])]
    fig, ax = frame(
        # 14 Dec 2026: "differ from the record", not "wrong": by ear the engine was the one in error in 6 of 12 such clips.
        f"Where two people talk at once, {t.raw_wer_with['overlap only']:.0f}% of the engines' Supreme Court words differ from the record, "
        f"against {one:.1f}% where one person is speaking",
        "Word error rate (WER) of the four engines together on the Supreme Court, by what is happening in that second of audio.",
        f"Counted: word errors by the Python scoring rule in all {int(t.recordings_with.max())} arguments. Overlap and speaker changes are labelled by a program "
        "(pyannote) from the audio alone, second by second, and the errors are placed in time from the engines' word times. Raw rates, nothing held equal. "
        "Found after looking, then confirmed on two terms not looked at before (see the held-out chart).",
        "findings/audio-conditions/adjusted.csv (model: data set; Supreme Court; term: turns; raw rates)", left=0.09, right=0.95)
    ax.bar(range(4), [r[1] for r in rows], width=0.5, color=SET_COLOUR["scotus"])
    for i, (_, v, n) in enumerate(rows):
        ax.text(i, v + 0.7, f"{v:.1f}%", ha="center", fontsize=15, fontweight="bold")
    ax.set_xticks(range(4), [r[0] for r in rows], fontsize=12.5, color=INK)
    ax.set_ylabel("Word error rate (WER)")
    ygrid(ax, top=45)
    save(fig, "09-overlap-error-rate.png")


def c10_words_vs_errors():
    e = rd("audio-conditions/error-shares.csv")
    e = e[(e.corpus == "scotus") & (e.split.str.startswith("four kinds"))].set_index("seconds")
    kinds = ["clean", "other flagged", "speaker change", "overlap"]
    names = {"clean": "Clean: one speaker, nothing flagged", "other flagged": "Other flag (noise, music, poor quality)",
             "speaker change": "A speaker change", "overlap": "Overlapping speech"}
    cols = {"clean": "#dcdcdc", "other flagged": "#b3b3b3", "speaker change": "#6f6f6f", "overlap": "#191919"}
    w = e.share_of_words_pct[["speaker change", "overlap"]].sum()
    er = e.share_of_errors_pct[["speaker change", "overlap"]].sum()
    fig, ax = frame(
        f"Overlap and speaker changes are {w:.0f}% of the Supreme Court's words and {er:.0f}% of the engines' errors",
        "Two bars, each adding up to 100%: where the words of the human transcript fall, and where the engines' word errors fall, "
        "by what is happening in that second of audio.",
        f"Counted: words and word errors (Python scoring rule), four engines together, all {n_recordings()['scotus']} arguments. The seconds are labelled by programs from the audio alone. "
        f"Most errors ({e.share_of_errors_pct['clean']:.0f}%) are still in clean audio, because most audio is clean. Found after looking; confirmed on two held-out terms.",
        "findings/audio-conditions/error-shares.csv (Supreme Court; four kinds)", left=0.13, right=0.96, xlabel_room=0.1)
    for y, col in ((1, "share_of_words_pct"), (0, "share_of_errors_pct")):
        x0 = 0
        for k in kinds:
            v = e[col][k]
            ax.barh(y, v - 0.25, left=x0, height=0.5, color=cols[k])
            if v >= 4:
                ax.text(x0 + v / 2, y, f"{v:.0f}%", ha="center", va="center", fontsize=14, fontweight="bold",
                        color="white" if k in ("speaker change", "overlap") else INK)
            else:
                ax.text(x0 + v / 2, y + 0.3, f"{v:.1f}%", ha="center", va="bottom", fontsize=11)
            x0 += v
    ax.set_yticks([1, 0], ["Words", "Errors"], fontsize=15, color=INK)
    ax.set_ylim(-0.5, 1.6)
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}%")
    ax.spines["bottom"].set_visible(False)
    legend_patches(ax, [(names[k], cols[k]) for k in kinds], loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=4,
                   handlelength=1.2, columnspacing=1.6)
    save(fig, "10-overlap-words-vs-errors.png")


def c11_heldout():
    v = rd("audio-conditions/heldout/verdicts.csv").iloc[:8].copy()
    for c in ["original", "original_lo", "original_hi", "heldout", "heldout_lo", "heldout_hi"]:
        v[c] = v[c].astype(float)
    names = ["Overlap, no speaker change", "Overlap and a speaker change", "A speaker change, no overlap",
             "Low signal-to-noise ratio", "A justice speaking (against an advocate)",
             "\"Poor quality\" label", "Fast speech", "Slow speech"]
    n_ok = int((v.verdict == "confirmed").sum())
    fig, ax = frame(
        f"The Supreme Court audio findings held on two terms never looked at: all {n_ok} effects were confirmed, at close to the same size",
        "How many times higher the word error rate (WER) is when the condition is present, with the other labelled conditions held equal. "
        f"Solid: the {n_recordings()['scotus']} arguments the findings came from. Hollow: {int(v.heldout_recordings.max())} arguments from two held-out terms. Bars are 95% ranges.",
        "Counted: word errors by the Python scoring rule, four engines together; conditions labelled by programs from the audio. A count model (Poisson). "
        "The predictions were written down before the held-out terms were counted (hypothesis 15). The test was run a second time on 11 December, after a "
        "timing fault in its inputs was repaired; the first run gave the same verdicts. The axis is a ratio scale: equal distances are equal multiples.",
        "findings/audio-conditions/heldout/verdicts.csv", left=0.3, right=0.8, xlabel_room=0.06)
    col = SET_COLOUR["scotus"]
    for i, (_, r) in enumerate(v.iterrows()):
        y = 7 - i
        ax.plot([r.original_lo, r.original_hi], [y + 0.15] * 2, color=col, linewidth=2)
        ax.scatter([r.original], [y + 0.15], s=90, color=col, zorder=3)
        ax.plot([r.heldout_lo, r.heldout_hi], [y - 0.15] * 2, color=col, linewidth=2)
        ax.scatter([r.heldout], [y - 0.15], s=90, facecolors="white", edgecolors=col, linewidths=2, zorder=3)
        ax.text(1.03, y, f"{r.original:.2f}×   then   {r.heldout:.2f}×", transform=ax.get_yaxis_transform(), va="center", fontsize=12)
    ax.text(1.03, 7.75, "original   then   held out", transform=ax.get_yaxis_transform(), va="center", fontsize=11, color=INK2)
    ax.axvline(1, color=INK, linewidth=1.3)
    ax.text(1.03, -0.75, "no difference", fontsize=10.5, color=INK2, va="center")
    ax.set_xscale("log")
    ax.set_xticks([0.75, 1, 1.5, 2, 3, 4, 6, 8], ["0.75×", "1×", "1.5×", "2×", "3×", "4×", "6×", "8×"])
    ax.minorticks_off()
    ax.set_xlim(0.7, 10)
    ax.set_yticks(range(8), names[::-1], fontsize=12.5, color=INK)
    ax.set_ylim(-1, 8.1)
    ax.set_xlabel("Error rate with the condition, as a multiple of the rate without it")
    xgrid(ax)
    save(fig, "11-audio-conditions-held-out.png")


def c12_overlap_by_engine():
    a = rd("audio-conditions/adjusted.csv")
    a = a[(a.model == "engine") & (a.corpus == "scotus") & (a.term == "turns") & (a.level == "overlap only")].set_index("engine")
    fig, axes = frame(
        f"For every engine, at least {a.raw_wer_with.min():.0f}% of the words in overlapping speech differ from the record; "
        f"for {a.raw_wer_with.idxmax()} it is {a.raw_wer_with.max():.0f}%, and {a.rate_ratio.idxmin()} is set back the least",
        "Supreme Court. Left: word error rate (WER) where one person speaks (pale) and where two people overlap (solid). "
        "Right: how many times higher the error rate is in overlap, other labelled conditions held equal, with 95% ranges.",
        f"Counted: word errors by the Python scoring rule in {int(a.recordings_with.max())} arguments; overlap labelled by a program (pyannote) from the audio. "
        "\"Overlap\" here is overlap with no speaker change in the same second. Found after looking. Whisper's smaller ratio is partly because it starts from a higher error rate with one speaker.",
        "findings/audio-conditions/adjusted.csv (model: engine; Supreme Court; turns: overlap only)", ncols=2, wspace=0.22)
    ax = axes[0, 0]
    for i, e in enumerate(ENGINES):
        ax.bar(i - 0.2, a.raw_wer_without[e], width=0.36, color=tint(ENGINE_COLOUR[e]))
        ax.bar(i + 0.2, a.raw_wer_with[e], width=0.36, color=ENGINE_COLOUR[e])
        ax.text(i - 0.2, a.raw_wer_without[e] + 0.8, f"{a.raw_wer_without[e]:.1f}%", ha="center", fontsize=11.5)
        ax.text(i + 0.2, a.raw_wer_with[e] + 0.8, f"{a.raw_wer_with[e]:.0f}%", ha="center", fontsize=11.5, fontweight="bold")
    engine_axis(ax)
    ygrid(ax, top=55)
    ax.set_title("Word error rate (WER): one speaker, then overlap", fontsize=13, loc="left", fontweight="bold", pad=8)
    legend_patches(ax, [("one speaker", LIGHT), ("overlap", GREY)], loc="upper left", ncol=2, handlelength=1.2)
    ax = axes[0, 1]
    for i, e in enumerate(ENGINES):
        ax.plot([i, i], [a.ratio_lo[e], a.ratio_hi[e]], color=INK, linewidth=1.6)
        ax.scatter([i], [a.rate_ratio[e]], s=150, color=ENGINE_COLOUR[e], zorder=3, edgecolors="white", linewidths=2)
        ax.text(i + 0.14, a.rate_ratio[e], f"{a.rate_ratio[e]:.1f}×", va="center", fontsize=12.5)
    ax.axhline(1, color=INK, linewidth=1.2)
    ax.text(3.55, 1.15, "no difference", ha="right", fontsize=10.5, color=INK2)
    engine_axis(ax)
    ax.grid(axis="y", color=GRID, linewidth=1)
    ax.set_ylim(0, 11)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:g}×")
    ax.set_title("Times higher in overlap, other conditions held equal", fontsize=13, loc="left", fontweight="bold", pad=8)
    save(fig, "12-overlap-by-engine.png")


def c13_overlap_by_set():
    a = _turns()
    a = a[a.term == "turns"]
    fig, ax = frame(
        "Overlapping speech goes with more errors in every data set; the multiple is biggest on the Supreme Court, where the starting rate is lowest",
        "How many times higher the word error rate (WER) is, compared with one speaker in the same data set, other labelled conditions held equal. "
        "Solid: overlapping speech. Hollow: a speaker change with no overlap. Bars are 95% ranges.",
        "Counted: word errors by the Python scoring rule, four engines together, every recording. Overlap and speaker changes are a program's labels (pyannote). "
        "A count model (Poisson) per data set. Found after looking. A bigger multiple is not more errors in absolute terms: the share of words that differ from the reference in overlap is about the same in the three data sets that have enough of it.",
        "findings/audio-conditions/adjusted.csv (model: data set; term: turns)", left=0.2, right=0.9, xlabel_room=0.06)
    for i, c in enumerate(SETS[::-1]):
        d = a[a.corpus == c].set_index("level")
        base = d.raw_wer_without.iloc[0]
        for lev, off, filled in (("overlap only", 0.16, True), ("speaker change only", -0.16, False)):
            if lev not in d.index:
                ax.text(1.2, i + off, "overlap: too little of it to estimate", va="center", fontsize=11, color=INK2)
                continue
            r = d.loc[lev]
            ax.plot([r.ratio_lo, r.ratio_hi], [i + off] * 2, color=SET_COLOUR[c], linewidth=2.2)
            ax.scatter([r.rate_ratio], [i + off], s=130, zorder=3, facecolors=SET_COLOUR[c] if filled else "white",
                       edgecolors=SET_COLOUR[c], linewidths=2.2)
            ax.text(r.ratio_hi + 0.15, i + off, f"{r.rate_ratio:.1f}×   ({r.raw_wer_with:.0f}% wrong, against {base:.0f}% with one speaker)",
                    va="center", fontsize=11.5)
    ax.axvline(1, color=INK, linewidth=1.3)
    ax.set_yticks(range(4), [SET_NAME[c] for c in SETS[::-1]], fontsize=13, color=INK)
    ax.set_ylim(-0.6, 3.6)
    ax.set_xlim(0, 13.5)
    ax.set_xticks([0, 1, 2, 4, 6, 8])
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}×")
    ax.set_xlabel("Error rate as a multiple of the one-speaker rate in the same data set")
    xgrid(ax)
    h = [Line2D([], [], marker="o", color=GREY, markerfacecolor=GREY, markersize=10, linewidth=0, label="overlapping speech"),
         Line2D([], [], marker="o", color=GREY, markerfacecolor="white", markeredgewidth=2, markersize=10, linewidth=0, label="a speaker change, no overlap")]
    ax.legend(handles=h, loc="lower right", bbox_to_anchor=(1.1, 0.0))
    save(fig, "13-overlap-by-data-set.png")


def c14_overlap_probability():
    d = rd("audio-conditions/dose-response.csv")
    d = d[d.score.str.startswith("overlap probability")]
    bands = d[d.corpus == "scotus"][["from", "to"]].values.tolist()
    fig, ax = frame(
        "The surer the program is that two people are talking at once, the higher the error rate, step by step, in every data set",
        "Word error rate (WER) of the four engines together, by the overlap detector's score for that second of audio "
        "(0 = surely one speaker, 1 = surely two at once).",
        "Counted: word errors by the Python scoring rule, every recording. The score is a program's (pyannote), not a person's judgement. "
        "A steady rise is what a real effect looks like, but it is still an association: seconds with overlap are also the heated, fast, interrupted ones. "
        "Earnings-22 and EdAcc have too few words in the top bands to draw. Found after looking.",
        "findings/audio-conditions/dose-response.csv (score: overlap probability)", right=0.95, xlabel_room=0.07)
    ends, xs = [], []
    for c in SETS:
        g = d[d.corpus == c]
        x = [bands.index([a, b]) for a, b in zip(g["from"], g["to"])]
        ax.plot(x, g.wer, color=SET_COLOUR[c], linewidth=2.6 if c == "scotus" else 2, marker="o", markersize=7,
                markeredgecolor="white", markeredgewidth=1.5)
        ends.append(g.wer.iloc[-1])
        xs.append(x[-1])
    ax.legend(handles=[Line2D([], [], color=SET_COLOUR[c], linewidth=2.6, marker="o", markersize=7,
                              label=f"{SET_NAME[c]} (ends at {y0:.0f}%)") for c, y0 in zip(SETS, ends)],
              loc="upper left", fontsize=12)
    ax.set_xticks(range(len(bands)), [f"{a:g} to {b:g}" for a, b in bands], fontsize=10.5)
    ax.set_xlim(-0.3, len(bands) - 0.7)
    ax.set_xlabel("The overlap detector's score for the second")
    ax.set_ylabel("Word error rate (WER)")
    ygrid(ax, top=55)
    save(fig, "14-error-rate-by-overlap-score.png")


def c15_distance_from_overlap():
    t = rd("overnight-audit/01-overlap-timing-checks.csv")
    t = t[(t.check == "distance") & (t.corpus == "scotus") & (t.measure == "errors per 100 reference tokens")]
    lab = [g.split(": ")[1] for g in t.group]
    nice = {"0 (overlap)": "in the overlap", "1": "1 second away", "2": "2 seconds away", "3 to 5": "3 to 5 seconds away",
            "6 or more": "6 or more seconds away"}
    v = t.value.tolist()
    fig, ax = frame(
        f"The damage is local: the error rate falls from {v[0]:.0f}% inside overlapping speech to {v[2]:.0f}% two seconds away "
        f"and {v[-1]:.0f}% far from any overlap",
        "Supreme Court. Word error rate (WER) of the four engines together, by how far the second is from the nearest second of overlapping speech.",
        f"Counted: word errors by the Python scoring rule, all {n_recordings()['scotus']} arguments. Overlap is a program's label (pyannote). The second next to an overlap is still bad "
        "partly because word times are estimates and an interruption does not end on the second. One of the audit's checks that the overlap finding is not an artefact of timing.",
        "findings/overnight-audit/01-overlap-timing-checks.csv (check: distance; Supreme Court)", left=0.09, right=0.95)
    ax.bar(range(len(v)), v, width=0.5, color=SET_COLOUR["scotus"])
    for i, x in enumerate(v):
        ax.text(i, x + 0.7, f"{x:.1f}%", ha="center", fontsize=14, fontweight="bold")
    ax.set_xticks(range(len(v)), [nice.get(x, x) for x in lab], fontsize=12.5, color=INK)
    ax.set_ylabel("Word error rate (WER)")
    ygrid(ax, top=45)
    save(fig, "15-error-rate-by-distance-from-overlap.png")


def c16_noise_by_turn():
    t = rd("overnight-audit/01-overlap-snr-interaction.csv")
    t = t[(t.corpus == "scotus") & (t.what == "raw")].copy()
    t[["state", "snr"]] = t.term.str.split("; ", expand=True)
    states = ["one speaker, no change", "speaker change only", "overlap only", "overlap and speaker change"]
    names = ["One speaker,\nno change", "A speaker change,\nno overlap", "Overlap,\nno speaker change", "Overlap and a\nspeaker change"]
    p = t.pivot(index="state", columns="snr", values="raw_wer").reindex(states)
    low_tokens = t[t.snr == "low or very low SNR"].ref_tokens.sum()
    all_tokens = t.ref_tokens.sum()
    fig, ax = frame(
        f"Noise matters most when one person is speaking ({p['ordinary SNR'].iloc[0]:.0f}% wrong becomes "
        f"{p['low or very low SNR'].iloc[0]:.0f}%); inside overlapping speech it adds little",
        "Supreme Court. Word error rate (WER) of the four engines together in seconds with ordinary signal-to-noise ratio (pale) "
        "and with low signal-to-noise ratio, the noisiest seconds (dark), for each kind of turn-taking.",
        f"Counted: word errors by the Python scoring rule, all {n_recordings()['scotus']} arguments; raw rates. Both labels are programs' estimates from the audio. "
        f"Noisy seconds are rare here ({100 * low_tokens / all_tokens:.1f}% of words), so the dark bars rest on far fewer words than the pale ones. "
        "This is why \"noise is just a stand-in for overlap\" is wrong: on its own it goes with several times the errors. Found after looking.",
        "findings/overnight-audit/01-overlap-snr-interaction.csv (Supreme Court; raw)", left=0.09, right=0.95)
    for i, s in enumerate(states):
        a, b = p["ordinary SNR"][s], p["low or very low SNR"][s]
        ax.bar(i - 0.2, a, width=0.36, color=LIGHT)
        ax.bar(i + 0.2, b, width=0.36, color=SET_COLOUR["scotus"])
        ax.text(i - 0.2, a + 0.7, f"{a:.1f}%", ha="center", fontsize=12.5)
        ax.text(i + 0.2, b + 0.7, f"{b:.1f}%", ha="center", fontsize=12.5, fontweight="bold")
    ax.set_xticks(range(4), names, fontsize=12.5, color=INK)
    ax.set_ylabel("Word error rate (WER)")
    ygrid(ax, top=50)
    legend_patches(ax, [("ordinary signal-to-noise ratio", LIGHT), ("low signal-to-noise ratio (noisy)", SET_COLOUR["scotus"])],
                   loc="upper left", handlelength=1.2)
    save(fig, "16-noise-by-turn-taking.png")


def c17_clean_audio():
    d = rd("audio-conditions/clean-audio.csv")
    d = d[d.engine.isin(ENGINES)].set_index(["corpus", "engine"])
    best_sc = d.wer_clean["scotus"].min()
    rest = [d.wer_clean[c].min() for c in SETS[1:]]
    fig, axes = frame(
        f"Clean audio is not solved: the best engine still gets {best_sc:.1f}% of clean Supreme Court words wrong, "
        f"and {min(rest):.0f} to {max(rest):.0f}% elsewhere",
        "Bars, with the figure in percent: word error rate (WER) on clean seconds only (one speaker, no speaker change, no noise or other flag). "
        "Black line: the same engine on all of the audio.",
        f"Counted: word errors by the Python scoring rule, every recording. \"Clean\" is decided by programs' labels of the audio, not by a listener; "
        f"clean seconds hold {d.clean_share_of_words_pct.min():.0f}% to {d.clean_share_of_words_pct.max():.0f}% of the words, depending on the data set. "
        "Some of what is left is the human transcript's own errors and its conventions. Found after looking.",
        "findings/audio-conditions/clean-audio.csv", ncols=4, sharey=True)
    for ax, c in zip(axes[0], SETS):
        for i, e in enumerate(ENGINES):
            ax.bar(i, d.wer_clean[(c, e)], width=0.62, color=ENGINE_COLOUR[e])
            ax.plot([i - 0.36, i + 0.36], [d.wer_all[(c, e)]] * 2, color=INK, linewidth=2.2, solid_capstyle="butt")
            ax.text(i, d.wer_clean[(c, e)] / 2, f"{d.wer_clean[(c, e)]:.1f}", ha="center", va="center", fontsize=11.5,
                    color=INK if e in ("Nemotron", "Parakeet") else "white", fontweight="bold")
        set_title(ax, c)
        engine_axis(ax, small=True)
        ygrid(ax, top=18)
    axes[0, 0].set_ylabel("Word error rate (WER)")
    axes[0, 0].legend(handles=[Patch(facecolor=GREY, label="clean seconds only"),
                               Line2D([], [], color=INK, linewidth=2.2, label="all audio")], loc="upper left")
    save(fig, "17-clean-audio.png")


def c18_insertions():
    d = rd("audio-conditions/insertions-by-speech.csv")
    d = d[d.engine.isin(ENGINES)]
    sp = d[d.seconds.str.startswith("speech (")].set_index(["corpus", "engine"]).inserted_per_minute
    ns = d[d.seconds.str.startswith("no speech")].set_index(["corpus", "engine"]).inserted_per_minute
    hrs = d[d.seconds.str.startswith("no speech") & (d.engine == "Qwen3")].set_index("corpus").hours
    more = [(SET_NAME[c], e) for c in SETS for e in ENGINES if ns[(c, e)] > sp[(c, e)]]
    who = sorted({e for _, e in more})
    fig, axes = frame(
        "Engines do not mostly invent words in silence: nearly all add fewer words a minute where nobody is speaking"
        + (f"; {' and '.join(who)} in places the reverse" if who else ""),
        "Words an engine wrote that are not in the human transcript, per minute of audio: where a speech detector hears speech (pale) "
        "and where it hears none (solid).",
        "Counted: added words by the Python line-up of each engine against the transcript; \"speech\" is a program's label (Silero) per second. "
        f"Seconds with no speech are little of the audio ({', '.join(f'{hrs[c]:.0f} h {SET_NAME[c]}' for c in SETS)}). An added word is not always an invention: "
        "it can be a real word the transcript left out. Corrected on 11 December after a timing fault; the earlier write-ups said \"about the same\".",
        "findings/audio-conditions/insertions-by-speech.csv", ncols=4, sharey=True)
    for ax, c in zip(axes[0], SETS):
        for i, e in enumerate(ENGINES):
            ax.bar(i - 0.2, sp[(c, e)], width=0.36, color=tint(ENGINE_COLOUR[e]))
            ax.bar(i + 0.2, ns[(c, e)], width=0.36, color=ENGINE_COLOUR[e])
            ax.text(i - 0.2, sp[(c, e)] + 0.07, f"{sp[(c, e)]:.1f}", ha="center", fontsize=10.5)
            ax.text(i + 0.2, ns[(c, e)] + 0.07, f"{ns[(c, e)]:.1f}", ha="center", fontsize=10.5, fontweight="bold")
        set_title(ax, c)
        engine_axis(ax, small=True)
        ygrid(ax, pct=False, top=max(sp.max(), ns.max()) * 1.3)
    axes[0, 0].set_ylabel("Added words per minute of audio")
    legend_patches(axes[0, 0], [("someone is speaking", LIGHT), ("nobody is speaking", GREY)], loc="upper left", handlelength=1.2)
    save(fig, "18-added-words-where-nobody-speaks.png")


def c19_severity_levels():
    p = rd("severity/judged-profile-v2.csv")
    p = p[(p["sample"] == "both draws") & (p.engine == "all")].set_index("corpus")
    rows = ["all"] + SETS
    names = {"all": "All four data sets", **SET_NAME}
    ramp = ["#e6e6e6", "#c6c6c6", "#9c9c9c", "#5a5a5a", "#111111"]
    labels = ["0  nothing a reader would care about", "1  a slip a reader would read past", "2  a wrong detail",
              "3  a wrong fact", "4  reverses or loses the point"]
    a = p.loc["all"]
    fig, axes = frame(
        f"Most errors do not matter: {100 * (a.share_0 + a.share_1):.0f} in 100 error sentences are harmless or a slip "
        f"and about {100 * a.share_serious:.0f} in 100 are serious, by an AI judge's standard",
        "Left: sentences that have at least one error, by how serious the judge rated the change in meaning (level 0 to 4). "
        "Right: the share rated serious (level 3 or 4), with 95% ranges.",
        f"Counted: a random sample of {int(a.sentences):,} error sentences from {int(a.recordings)} recordings, weighted back to all error sentences. Judged by Claude Sonnet 5.5 "
        "reading the two versions of the sentence as text; it did not hear the audio. This is the judge's standard, not a court reporter's: the author, rating a small set of the "
        "same sentences, called many more serious (see the author-against-judges chart).",
        "findings/severity/judged-profile-v2.csv (both draws, all engines)", ncols=2, left=0.14, wspace=0.08,
        width_ratios=[2.2, 1], xlabel_room=0.11)
    ax = axes[0, 0]
    for i, c in enumerate(rows[::-1]):
        x0 = 0
        for k in range(5):
            v = 100 * p.loc[c, f"share_{k}"]
            ax.barh(i, max(v - 0.25, 0), left=x0, height=0.56, color=ramp[k])
            if v >= 5:
                ax.text(x0 + v / 2, i, f"{v:.0f}%", ha="center", va="center", fontsize=12.5, color="white" if k >= 3 else INK)
            x0 += v
    ax.set_yticks(range(5), [names[c] for c in rows[::-1]], fontsize=13, color=INK)
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}%")
    ax.spines["bottom"].set_visible(False)
    ax.set_title("Share of error sentences at each level", fontsize=13, loc="left", fontweight="bold", pad=8)
    legend_patches(ax, list(zip(labels, ramp)), loc="upper left", bbox_to_anchor=(-0.2, -0.08), ncol=3, handlelength=1.1,
                   columnspacing=1.2, fontsize=10.5)
    ax = axes[0, 1]
    for i, c in enumerate(rows[::-1]):
        col = GREY if c == "all" else SET_COLOUR[c]
        v, lo, hi = (100 * p.loc[c, k] for k in ("share_serious", "share_serious_lo", "share_serious_hi"))
        ax.plot([lo, hi], [i, i], color=col, linewidth=2.2)
        ax.scatter([v], [i], s=120, color=col, zorder=3)
        ax.text(hi + 0.15, i, f"{v:.1f}%", va="center", fontsize=12.5)
    ax.set_yticks(range(5), [""] * 5)
    ax.set_ylim(axes[0, 0].get_ylim())
    ax.set_xlim(0, 5)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}%")
    xgrid(ax)
    ax.set_title("Serious (level 3 or 4)", fontsize=13, loc="left", fontweight="bold", pad=8)
    save(fig, "19-severity-levels.png")


def c20_serious_per_hour():
    d = rd("followup-11dec/engine-per-hour.csv").set_index(["corpus", "engine"])
    k = "severity 3 or 4, per hour"
    sc = d[k]["scotus"]
    fig, axes = frame(
        f"By serious errors per hour, {sc.idxmin()} is lowest on the Supreme Court ({sc.min():.1f} an hour); "
        "on the other data sets the engines cannot be told apart",
        "Serious errors (level 3 or 4: a wrong fact, or the point reversed or lost) per hour of audio, for each engine, with 95% ranges. Lower is better.",
        f"Counted: about {round(d.sentences.median(), -2):,.0f} sampled error sentences per engine and data set, judged by Claude Sonnet 5.5 from text and weighted back; "
        f"multiplied by each engine's error sentences per hour. Found after looking, among {len(SETS) * 6} pairs of engines with no correction, so one or two \"differences\" "
        "are expected by chance. The ranges cover the judged share only. Whisper's low figure comes from the sample weights and has not been traced. "
        "Nemotron's error-sentence count is from before its 8 December repair. An AI judge's standard, more lenient than the author's.",
        "findings/followup-11dec/engine-per-hour.csv", ncols=4, sharey=True)
    for ax, c in zip(axes[0], SETS):
        for i, e in enumerate(ENGINES):
            v, lo, hi = d[k][(c, e)], d[k + " lo"][(c, e)], d[k + " hi"][(c, e)]
            ax.plot([i, i], [lo, hi], color=INK, linewidth=1.6)
            ax.scatter([i], [v], s=150, color=ENGINE_COLOUR[e], zorder=3, edgecolors="white", linewidths=2)
            ax.text(i + 0.16, v, f"{v:.1f}", va="center", fontsize=11.5)
        set_title(ax, c)
        engine_axis(ax, small=True)
        ygrid(ax, pct=False, top=27)
    axes[0, 0].set_ylabel("Serious errors per hour of audio")
    save(fig, "20-serious-errors-per-hour.png")


def c21_serious_by_audio():
    d = rd("audio-conditions/serious-by-audio.csv")
    d = d[d.what.str.startswith("judged") & (d.corpus == "all")].set_index("kind")
    kinds = ["clean", "speaker change", "overlap", "other flagged"]
    names = {"clean": "Clean audio, one speaker", "speaker change": "A speaker change", "overlap": "Overlapping speech",
             "other flagged": "Other flag (noise, music, quality)"}
    fig, ax = frame(
        f"Bad audio makes more errors, not worse ones: about {d.serious_pct_of_error_sentences['clean']:.0f} in 100 error sentences are serious "
        "in clean audio and in overlapping speech alike",
        "Of sentences with an error, the share an AI judge rated serious (level 3 or 4), by what the audio was like where the sentence was spoken. "
        "Bars are 95% ranges.",
        f"Counted: the first random sample of {int(d.sentences.sum()):,} error sentences, all four data sets, judged by Claude Sonnet 5.5 from text and weighted back. "
        f"Only {int(d.rated_serious.sum())} of them were rated serious, so the ranges are wide and the per-data-set figures are too thin to show. "
        f"{d.share_of_serious_errors_pct['clean']:.0f}% of the serious errors are in clean audio. Found after looking.",
        "findings/audio-conditions/serious-by-audio.csv (judged sample, all data sets)", left=0.27, right=0.88, xlabel_room=0.06)
    for i, k in enumerate(kinds[::-1]):
        r = d.loc[k]
        ax.plot([r.serious_pct_lo, r.serious_pct_hi], [i, i], color=INK, linewidth=2)
        ax.scatter([r.serious_pct_of_error_sentences], [i], s=150, color=INK, zorder=3)
        ax.text(r.serious_pct_hi + 0.2, i, f"{r.serious_pct_of_error_sentences:.1f}%   ({int(r.rated_serious)} serious of {int(r.sentences):,} judged)",
                va="center", fontsize=12)
    ax.set_yticks(range(4), [names[k] for k in kinds[::-1]], fontsize=13, color=INK)
    ax.set_ylim(-0.6, 3.6)
    ax.set_xlim(0, 12)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}%")
    ax.set_xlabel("Share of error sentences rated serious")
    xgrid(ax)
    save(fig, "21-serious-errors-by-audio.png")


def c22_author_vs_judges():
    e = rd("overnight-2/E-weighted-serious.csv")
    e = e[(e.scope == "all four data sets") & (e.weighting == "product of the two sampling steps") & e.figure.str.endswith(": serious share")]
    e = e.set_index(e.figure.str.split(":").str[0])
    who = [("Noah", "The author\n(a court reporter)"), ("Sonnet", "Claude Sonnet 5.5\n(AI judge)"), ("Qwen", "Qwen 3.8 27B\n(AI judge)")]
    n = int(e.sentences.iloc[0])
    fig, ax = frame(
        f"On the same {n} error sentences, the author rated {int(e.serious_sentences['Noah'])} as serious; the two AI judges rated "
        f"{int(e.serious_sentences['Sonnet'])} and {int(e.serious_sentences['Qwen'])}",
        "Share of all error sentences that would be serious (a wrong fact, or the point reversed or lost), by each rater's standard, "
        "weighted back from the same sentences. Bars are 95% ranges.",
        f"Counted: {n} sentences from {int(e.recordings.iloc[0])} recordings, drawn from the judged sample and rated on the same 0 to 4 scale. One human rater, who is the "
        f"study's author and a court reporter; the weighted figure was worked out after the ratings were seen. The author's range is about {100 * (e.high['Noah'] - e.low['Noah']):.0f} points wide, so "
        "quote the range, not a ratio. It is one reporter's standard, not \"the human standard\".",
        "findings/overnight-2/E-weighted-serious.csv (all four data sets; weighting: product of the two sampling steps)",
        left=0.22, right=0.82, xlabel_room=0.06)
    for i, (k, lab) in enumerate(who[::-1]):
        r = e.loc[k]
        col = INK if k == "Noah" else GREY
        ax.plot([100 * r.low, 100 * r.high], [i, i], color=col, linewidth=2.4)
        ax.scatter([100 * r.value], [i], s=190, color=col, zorder=3)
        ax.text(100 * r.high + 0.7, i, f"{100 * r.value:.1f}%   ({100 * r.low:.1f} to {100 * r.high:.1f})", va="center", fontsize=13.5,
                fontweight="bold" if k == "Noah" else "normal")
    ax.set_yticks(range(3), [w[1] for w in who[::-1]], fontsize=13, color=INK)
    ax.set_ylim(-0.6, 2.6)
    ax.set_xlim(0, 30)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}%")
    ax.set_xlabel("Share of error sentences rated serious (level 3 or 4), weighted")
    xgrid(ax)
    save(fig, "22-author-against-ai-judges.png")


def c23_wer_vs_seriousness():
    q = rd("overnight-audit/06-auc.csv")
    q = q[q["sample"].str.startswith("first draw") & (q.task == "level 3 or 4 from all others")]
    wer = "word error rate of the sentence (wrong words / reference words)"
    rows = [("The sentence's own error rate,\nall error sentences", "all judged error sentences", wer),
            ("The sentence's own error rate,\nsentences of 4 or more words", "4 or more reference words", wer),
            ("The plain count of wrong words,\nall error sentences", "all judged error sentences", "count of wrong words"),
            ("The plain count of wrong words,\nsentences of 4 or more words", "4 or more reference words", "count of wrong words")]
    vals = [q[(q.sentences == s) & (q.score == sc)].iloc[0] for _, s, sc in rows]
    fig, ax = frame(
        f"A sentence's own error rate is a weak sign of a serious error ({vals[0].auc_weighted:.2f}), "
        f"mainly because of short sentences; among longer ones it scores {vals[1].auc_weighted:.2f}",
        "How well each score picks out the serious error sentences: the chance that a serious sentence scores higher than one that is not "
        "(0.5 is a coin toss, 1.0 is perfect). Bars are 95% ranges where the file has them.",
        f"Counted: {int(vals[0].n):,} randomly sampled error sentences, {int(vals[0]['in the higher group'])} of them rated serious (level 3 or 4) by Claude Sonnet 5.5 from text, "
        "weighted. The judge's levels are taken as the truth here, and the judge is more lenient than the author. This is about single sentences; it says nothing "
        "against the word error rate (WER) of a whole recording. The split at four words was looked at after the first result.",
        "findings/overnight-audit/06-auc.csv (first draw; level 3 or 4 from all others)", left=0.3, right=0.9, xlabel_room=0.06)
    for i, ((lab, _, sc), r) in enumerate(zip(rows[::-1], vals[::-1])):
        col = INK if sc == wer else GREY
        if pd.notna(r.weighted_lo):
            ax.plot([r.weighted_lo, r.weighted_hi], [i, i], color=col, linewidth=2.2)
        ax.scatter([r.auc_weighted], [i], s=170, color=col, zorder=3)
        ax.text((r.weighted_hi if pd.notna(r.weighted_hi) else r.auc_weighted) + 0.012, i, f"{r.auc_weighted:.2f}   ({int(r.n):,} sentences)",
                va="center", fontsize=12.5)
    ax.axvline(0.5, color=INK, linewidth=1.3)
    ax.text(0.505, 3.55, "coin toss", fontsize=11, color=INK2, va="top")
    ax.set_yticks(range(4), [r[0] for r in rows[::-1]], fontsize=12.5, color=INK)
    ax.set_ylim(-0.6, 3.6)
    ax.set_xlim(0.4, 1.0)
    ax.set_xlabel("Chance of ranking a serious sentence above a non-serious one (AUC; axis starts at 0.4)")
    xgrid(ax)
    save(fig, "23-error-rate-against-seriousness.png")


def c24_auc_by_length():
    q = rd("overnight-audit/06-auc-by-length.csv")
    q = q[q["sample"].str.startswith("first draw") & (q["reference words"] != "pairs within the same bin only")]
    bins = ["1 to 3", "4 to 7", "8 to 15", "16 to 30", "31 or more"]
    wer = q[q.score.str.startswith("word error rate")].set_index("reference words").reindex(bins)
    cnt = q[q.score == "count of wrong words"].set_index("reference words").reindex(bins)
    fig, ax = frame(
        f"In sentences of one to three words the error rate points the wrong way ({wer.auc_weighted.iloc[0]:.2f}); "
        f"in longer sentences it works ({wer.auc_weighted.iloc[1]:.2f} to {wer.auc_weighted.max():.2f})",
        "How well a sentence's own error rate (black) and its count of wrong words (grey) pick out serious errors, by the length of the sentence. "
        "0.5 is a coin toss; below 0.5 the score ranks serious sentences lower.",
        "Counted: the first random sample of error sentences; serious = level 3 or 4 by Claude Sonnet 5.5 from text; weighted. In a one-word sentence a single dropped "
        "\"Yes\" is a 100% error rate, and such sentences are rarely serious. The shortest group has only "
        f"{int(wer['serious judged'].iloc[0])} serious sentences, so its figure is rough. Found after looking (the overnight audit).",
        "findings/overnight-audit/06-auc-by-length.csv (first draw)", left=0.08, right=0.95, xlabel_room=0.08)
    for d, col, lab in ((wer, INK, "the sentence's own error rate"), (cnt, GREY, "the count of wrong words")):
        ax.plot(range(5), d.auc_weighted, color=col, linewidth=2.2, marker="o", markersize=9, markeredgecolor="white", markeredgewidth=1.5)
    ax.legend(handles=[Line2D([], [], color=INK, linewidth=2.2, marker="o", markersize=9, label="the sentence's own error rate (figures shown)"),
                       Line2D([], [], color=GREY, linewidth=2.2, marker="o", markersize=9, label="the count of wrong words")],
              loc="lower right", fontsize=12)
    for i in range(5):
        ax.text(i, wer.auc_weighted.iloc[i] - 0.035, f"{wer.auc_weighted.iloc[i]:.2f}", ha="center", va="top", fontsize=11.5)
    ax.axhline(0.5, color=INK, linewidth=1.3)
    ax.text(4.4, 0.51, "coin toss", fontsize=11, color=INK2, va="bottom", ha="right")
    ax.set_xticks(range(5), [f"{b} words\n{int(wer.n[b]):,} sentences, {int(wer['serious judged'][b])} serious" for b in bins], fontsize=10.5)
    ax.set_xlim(-0.4, 4.4)
    ax.set_ylim(0.2, 1.0)
    ax.grid(axis="y", color=GRID, linewidth=1)
    ax.set_ylabel("AUC (axis runs from 0.2 to 1.0)")
    save(fig, "24-seriousness-by-sentence-length.png")


def _rules():
    c = rd("overnight-2/C-wer-switches.csv").set_index(["corpus", "engine", "rule"]).wer_pooled
    d = rd("overnight-2/D-wer-by-rule.csv").set_index(["corpus", "engine", "rule"]).wer_pooled
    return c, d


def c25_scoring_rule_scotus():
    c, d = _rules()
    rules = [("benchmark", "Benchmark rule", c), ("no_contractions", "Contractions left\nas written", c),
             ("fillers_kept", "Fillers such as\n\"uh\" counted", c), ("ncra", "Rule built from the court\nreporters' grading guide", d)]
    v = {e: [src[("scotus", e, r)] for r, _, src in rules] for e in ENGINES}
    order_b = sorted(ENGINES, key=lambda e: v[e][0])
    order_n = sorted(ENGINES, key=lambda e: v[e][3])
    fig, ax = frame(
        f"On the Supreme Court {order_b[0]} leads under every scoring rule tried, but last place depends on the rule: "
        f"{order_b[-1]} under one, {order_n[-1]} under another",
        "Word error rate (WER) of each engine on the Supreme Court when the same transcripts are scored again under four rules "
        "for what counts as the same word.",
        f"Counted: word errors by Python scoring rules over all {n_recordings()['scotus']} arguments; no sample, no judge. Parakeet writes \"it is\" where the record has \"it's\", which the "
        "benchmark rule forgives and the other rules count. The fourth rule is this project's reading of the NCRA guide \"What is an Error?\", comparing words only; "
        "it is not what an NCRA grader would give. Looked at after the results were known.",
        "findings/overnight-2/C-wer-switches.csv; findings/overnight-2/D-wer-by-rule.csv (rule: ncra)", left=0.08, right=0.95, xlabel_room=0.07)
    for e in ENGINES:
        ax.plot(range(4), v[e], color=ENGINE_COLOUR[e], linewidth=2.4, marker="o", markersize=9, markeredgecolor="white", markeredgewidth=1.5)
    l = [v[e][0] for e in ENGINES]
    r = [v[e][3] for e in ENGINES]
    for e, y0, y in zip(ENGINES, l, dodge(l, 0.42)):
        ax.text(-0.12, y, f"{e}  {y0:.2f}%", ha="right", va="center", fontsize=12.5)
    for e, y0, y in zip(ENGINES, r, dodge(r, 0.42)):
        ax.text(3.12, y, f"{y0:.2f}%  {e}", ha="left", va="center", fontsize=12.5)
    ax.set_xticks(range(4), [x[1] for x in rules], fontsize=12, color=INK)
    ax.set_xlim(-0.75, 3.75)
    ygrid(ax, top=8.5)
    ax.set_ylabel("Word error rate (WER)")
    save(fig, "25-scoring-rule-supreme-court.png")


def c26_benchmark_vs_ncra():
    _, d = _rules()
    diff = [d[(c, e, "ncra")] - d[(c, e, "benchmark")] for c in SETS for e in ENGINES]
    same = all(min(ENGINES, key=lambda e: d[(c, e, "benchmark")]) == min(ENGINES, key=lambda e: d[(c, e, "ncra")]) for c in SETS)
    fig, axes = frame(
        f"Under a rule built from the court reporters' grading guide every engine is {min(diff):.1f} to {max(diff):.1f} points worse; "
        + ("the best engine on each data set is unchanged" if same else "the best engine changes on some data sets"),
        "Word error rate (WER) under the benchmark rule (solid) and under the NCRA-style rule (pale), which counts contractions, fillers and "
        "word forms the benchmark rule forgives.",
        f"Counted: word errors by two Python scoring rules over every word of {n_recordings().sum()} recordings; no sample, no judge. The NCRA-style rule is this project's reading of the "
        "guide \"What is an Error?\", words only (no punctuation or capitals); it counts a hyphen difference as two errors where the guide counts one, so it runs a little high. "
        "It is not what an NCRA grader would give. Looked at after the results were known.",
        "findings/overnight-2/D-wer-by-rule.csv (rules: benchmark, ncra)", ncols=4, sharey=True)
    for ax, c in zip(axes[0], SETS):
        for i, e in enumerate(ENGINES):
            b, n = d[(c, e, "benchmark")], d[(c, e, "ncra")]
            ax.bar(i - 0.2, b, width=0.36, color=ENGINE_COLOUR[e])
            ax.bar(i + 0.2, n, width=0.36, color=tint(ENGINE_COLOUR[e]))
            ax.text(i - 0.22, b + 0.25, f"{b:.1f}", ha="center", fontsize=9.5)
            ax.text(i + 0.22, n + 0.25, f"{n:.1f}", ha="center", fontsize=9.5)
        set_title(ax, c)
        engine_axis(ax, small=True)
        ygrid(ax, top=20)
    axes[0, 0].set_ylabel("Word error rate (WER)")
    legend_patches(axes[0, 0], [("benchmark rule", GREY), ("NCRA-style rule", LIGHT)], loc="upper left", handlelength=1.2)
    save(fig, "26-benchmark-against-ncra-rule.png")


def c27_ninety_five_bar():
    p = rd("overnight-2/D-wer-per-recording.csv")
    p = p[p.corpus == "scotus"]
    n = p.recording.nunique()
    sh = {e: (100 * (p[p.engine == e].benchmark_errors / p[p.engine == e].benchmark_words <= 0.05).mean(),
              100 * (p[p.engine == e].ncra_errors / p[p.engine == e].ncra_words <= 0.05).mean()) for e in ENGINES}
    fig, ax = frame(
        f"How often is 95% accuracy reached? For Qwen3, on {sh['Qwen3'][0]:.0f}% of Supreme Court arguments under the benchmark rule "
        f"and {sh['Qwen3'][1]:.0f}% under the reporters' rule",
        "Share of Supreme Court arguments where the engine's transcript has a word error rate (WER) of 5% or less, "
        "under the benchmark rule (solid) and under the NCRA-style rule (pale).",
        f"Counted: {n} arguments, each scored whole by two Python rules; no judge. 95% is the accuracy court reporters are certified at, but this is not a certification test: "
        "both rules compare words only and ignore punctuation, capitals and speaker names, and the NCRA-style rule is the project's reading of the guide. "
        "Scored exactly as the record is written, no argument reaches 95% (see the as-written chart). Looked at after the results were known.",
        "findings/overnight-2/D-wer-per-recording.csv (Supreme Court; computed per argument)", left=0.09, right=0.95)
    for i, e in enumerate(ENGINES):
        b, m = sh[e]
        ax.bar(i - 0.17, b, width=0.3, color=ENGINE_COLOUR[e])
        ax.bar(i + 0.17, m, width=0.3, color=tint(ENGINE_COLOUR[e]))
        ax.text(i - 0.17, b + 1.5, f"{b:.0f}%", ha="center", fontsize=14, fontweight="bold")
        ax.text(i + 0.17, m + 1.5, f"{m:.0f}%", ha="center", fontsize=14)
    ax.set_xticks(range(4), ENGINES, fontsize=14, color=INK)
    ax.set_xlim(-0.6, 3.6)
    ygrid(ax, top=100)
    ax.set_ylabel("Share of arguments at 95% accuracy or better")
    legend_patches(ax, [("benchmark rule", GREY), ("NCRA-style rule", LIGHT)], loc="upper right", handlelength=1.2)
    save(fig, "27-arguments-reaching-95-percent.png")


def c28_two_references():
    t = rd("followup-11dec/earnings22-two-references.csv").set_index(["who", "reference"]).error_rate
    calls = int(rd("followup-11dec/earnings22-two-references.csv").calls.iloc[0])
    human = t[("Clean transcriber", "verbatim")]
    v = {e: (t[(e, "verbatim")], t[(e, "clean")]) for e in ENGINES}
    best_v = min(ENGINES, key=lambda e: v[e][0])
    best_c = min(ENGINES, key=lambda e: v[e][1])
    worst_v = max(ENGINES, key=lambda e: v[e][0])
    fig, ax = frame(
        f"Which engine looks best depends on which human transcript it is scored against: {worst_v} is last against one and first against the other",
        f"Word error rate (WER) of each engine on the same {calls} earnings calls, scored against two professional transcripts: a verbatim one "
        "(every \"uh\" and restart kept) and a clean one (tidied for reading).",
        f"Counted: word errors by the Python scoring rule (benchmark rule) on {calls} Earnings-22 calls; no ranges, and these calls are easier than the "
        f"whole set. The two human transcripts differ from each other by {human:.1f}% under the same rule (the black line), more than most engines differ from either. "
        f"Best against the verbatim transcript: {best_v}; against the clean one: {best_c}.",
        "findings/followup-11dec/earnings22-two-references.csv", left=0.2, right=0.8, xlabel_room=0.05)
    for e in ENGINES:
        ax.plot([0, 1], v[e], color=ENGINE_COLOUR[e], linewidth=2.6, marker="o", markersize=10, markeredgecolor="white", markeredgewidth=1.5)
    l = [v[e][0] for e in ENGINES]
    r = [v[e][1] for e in ENGINES]
    for e, y0, y in zip(ENGINES, l, dodge(l, 0.55)):
        ax.text(-0.06, y, f"{e}  {y0:.1f}%", ha="right", va="center", fontsize=13)
    for e, y0, y in zip(ENGINES, r, dodge(r, 0.55)):
        ax.text(1.06, y, f"{y0:.1f}%  {e}", ha="left", va="center", fontsize=13)
    ax.axhline(human, color=INK, linewidth=1.4)
    ax.text(-0.42, human + 0.2, f"the two human transcripts against each other: {human:.1f}%", ha="left", fontsize=11.5)
    ax.set_xticks([0, 1], ["Against the verbatim\nhuman transcript", "Against the clean\nhuman transcript"], fontsize=13, color=INK)
    ax.set_xlim(-0.45, 1.45)
    ygrid(ax, top=12)
    ax.set_ylabel("Word error rate (WER)")
    save(fig, "28-two-human-references.png")


def c29_flip():
    p = rd("accuracy-bars/per-recording.csv")
    p = p[(p.corpus == "scotus") & p.engine.isin(["Qwen3", "Whisper"])]
    w = p.pivot(index="recording", columns="engine", values=["benchmark", "verbatim"])
    x = w["benchmark"]["Qwen3"] - w["benchmark"]["Whisper"]
    y = w["verbatim"]["Qwen3"] - w["verbatim"]["Whisper"]
    flip = (x > 0) & (y < 0)
    n = len(x)
    fig, ax = frame(
        f"In {int(flip.sum())} of {n} Supreme Court arguments Qwen3 wins on the benchmark rule and Whisper wins "
        "when the transcript is scored as written",
        "One dot per argument. Across: Qwen3's lead over Whisper in accuracy under the benchmark rule (capitals, punctuation and fillers ignored). "
        "Up: its lead when every word, capital and punctuation mark is scored as the record has it. Dark dots change winner.",
        f"Counted: two engines on {n} arguments, by two Python scoring rules; a count of arguments, not a test. Accuracy is 100 minus the word error rate (WER). "
        "A fact-check found the flip comes almost entirely from punctuation and capitals, which Whisper writes more like the Court's reporters. "
        "Scores are from the 2 December file; the comparison of these two engines was found after looking.",
        "findings/accuracy-bars/per-recording.csv (Supreme Court; Qwen3 and Whisper)", left=0.1, right=0.6, xlabel_room=0.07)
    ax.scatter(x[~flip], y[~flip], s=26, color=LIGHT, linewidths=0)
    ax.scatter(x[flip], y[flip], s=26, color=INK, alpha=0.75, linewidths=0)
    ax.axhline(0, color=AXIS, linewidth=1.2)
    ax.axvline(0, color=AXIS, linewidth=1.2)
    lim = float(np.ceil(max(x.abs().max(), y.abs().max())))
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    q = {"Qwen3 better on both": int(((x > 0) & (y > 0)).sum()), "Whisper better on both": int(((x < 0) & (y < 0)).sum()),
         "flip": int(flip.sum()), "other": int(((x < 0) & (y > 0)).sum())}
    tr = ax.transAxes
    ax.text(1.05, 0.85, f"Upper right, pale: Qwen3 better\non both rules: {q['Qwen3 better on both']} arguments", transform=tr, fontsize=12.5, va="center")
    ax.text(1.05, 0.5, f"Lower right, dark: Qwen3 better on the\nbenchmark rule, Whisper better as\nwritten: {q['flip']} arguments", transform=tr,
            fontsize=12.5, va="center", fontweight="bold")
    ax.text(1.05, 0.15, f"Lower left, pale: Whisper better\non both rules: {q['Whisper better on both']} arguments", transform=tr, fontsize=12.5, va="center")
    ax.grid(color=GRID, linewidth=1)
    ax.spines["bottom"].set_visible(False)
    ax.set_xlabel("Qwen3's lead under the benchmark rule (points of accuracy)")
    ax.set_ylabel("Qwen3's lead scored as written (points)")
    save(fig, "29-winner-depends-on-rule.png")


def c30_reversals():
    r = rd("overnight-audit/05-reversals-recount.csv")
    s = r[r.data_set == "Supreme Court"].set_index("engine")
    others = s.opposite.drop("Parakeet")
    fig, ax = frame(
        f"Parakeet turned the meaning around most often on the Supreme Court: {int(s.opposite['Parakeet'])} times, "
        f"against {int(others.min())} to {int(others.max())} for the other engines",
        f"Places where an engine's version says the opposite of the human transcript (a lost or added \"not\", \"can\" for \"can't\"), "
        f"counted over {s.hours.max():.0f} hours of Supreme Court argument.",
        "Counted: cases found by the project's Python searches and then labelled \"opposite\" by Claude Sonnet 5.5 reading the text; the judge did not hear the audio, and in some "
        "cases it is the human transcript that is wrong. The searches find only part of what is there, so these are floors. "
        "The comparison between engines was made after the counts were seen. All figures are from after Nemotron's 8 December repair.",
        "findings/overnight-audit/05-reversals-recount.csv (Supreme Court; column: opposite)", left=0.09, right=0.95)
    for i, e in enumerate(ENGINES):
        ax.bar(i, s.opposite[e], width=0.5, color=ENGINE_COLOUR[e])
        ax.text(i, s.opposite[e] + 2.5, f"{int(s.opposite[e])}", ha="center", fontsize=16, fontweight="bold")
        ax.text(i, -0.085, f"{s.per_hour[e]:.2f} an hour", ha="center", va="top", fontsize=11, color=INK2, transform=ax.get_xaxis_transform())
    ax.set_xticks(range(4), ENGINES, fontsize=14, color=INK)
    ax.set_xlim(-0.6, 3.6)
    ygrid(ax, pct=False, top=150)
    ax.set_ylabel("Reversals of meaning found")
    save(fig, "30-meaning-reversals.png")


def c31_legal_terms():
    t = rd("overnight-audit/04-legal-term-rates.csv").set_index("engine")
    fig, ax = frame(
        f"Legal terms go wrong {t.times_as_often['pooled']:.1f} times as often as ordinary content words; "
        f"Parakeet gets {t.legal_pct['Parakeet']:.0f} in 100 of them wrong",
        "Supreme Court. Share of words the engine got wrong: ordinary content words (pale) and the words on a short list of legal terms (solid), "
        "such as Latin phrases and terms of art.",
        "Counted: reference words marked wrong by the Python line-up. The list is a few dozen legal words written in October from mishearings already seen, so it leans toward "
        "words known to be hard, and they are a tiny share of the record. Nothing is held equal: legal terms are also rarer and longer than other words. "
        "The planned test of this (hypothesis 11) was withdrawn as a prediction, so treat it as found after looking.",
        "findings/overnight-audit/04-legal-term-rates.csv", left=0.09, right=0.95)
    for i, e in enumerate(ENGINES):
        ax.bar(i - 0.17, t.content_pct[e], width=0.3, color=tint(ENGINE_COLOUR[e]))
        ax.bar(i + 0.17, t.legal_pct[e], width=0.3, color=ENGINE_COLOUR[e])
        ax.text(i - 0.17, t.content_pct[e] + 0.5, f"{t.content_pct[e]:.1f}%", ha="center", fontsize=13)
        ax.text(i + 0.17, t.legal_pct[e] + 0.5, f"{t.legal_pct[e]:.1f}%", ha="center", fontsize=13, fontweight="bold")
    ax.set_xticks(range(4), ENGINES, fontsize=14, color=INK)
    ax.set_xlim(-0.6, 3.6)
    ygrid(ax, top=37)
    ax.set_ylabel("Share of such words the engine got wrong")
    legend_patches(ax, [("ordinary content words", LIGHT), ("legal terms on the list", GREY)], loc="upper left", handlelength=1.2)
    save(fig, "31-legal-terms.png")


def c32_aae():
    a = rd("overnight-audit/08-aae-rates.csv")
    a = a[a.cut == "all places"].set_index("engine")
    hi, lo = a.standardised_pct.idxmax(), a.standardised_pct.idxmin()
    fig, ax = frame(
        f"Engines quietly rewrite African American Language grammar into standard English: {hi} in {a.standardised_pct[hi]:.0f}% "
        f"of places, {lo} in {a.standardised_pct[lo]:.0f}%",
        "CORAAL. Of places where the speaker used a grammatical feature of African American Language (such as \"he working\" or \"ain't\"), "
        "the share where the engine wrote the standard English form instead. Bars are 95% ranges.",
        f"Counted: {int(a.places.iloc[0]):,} places from {int(a.speakers.iloc[0])} speakers, found and sorted by a Python rule from the human transcript and each engine's words "
        "(kept, standardised, or other); no judge and nobody listened. A rewrite like this changes how a person is recorded as speaking, usually not the facts. "
        "CORAAL has no comparison group of other speakers, so this does not show the engines treat these speakers worse than others. Found after looking.",
        "findings/overnight-audit/08-aae-rates.csv (cut: all places)", left=0.09, right=0.95)
    for i, e in enumerate(ENGINES):
        ax.bar(i, a.standardised_pct[e], width=0.5, color=ENGINE_COLOUR[e])
        ax.plot([i, i], [a.lo[e], a.hi[e]], color=INK, linewidth=1.8)
        ax.text(i + 0.06, a.hi[e] + 0.7, f"{a.standardised_pct[e]:.1f}%", ha="center", fontsize=15, fontweight="bold")
        ax.text(i, -0.085, f"kept as spoken: {a.kept_pct[e]:.0f}%", ha="center", va="top", fontsize=11, color=INK2, transform=ax.get_xaxis_transform())
    ax.set_xticks(range(4), ENGINES, fontsize=14, color=INK)
    ax.set_xlim(-0.6, 3.6)
    ygrid(ax, top=32)
    ax.set_ylabel("Share of places rewritten to standard English")
    save(fig, "32-african-american-english-rewritten.png")


CORAAL_PART = {"ATL": "Atlanta", "DCA": "Washington DC, 1968", "DCB": "Washington DC, 2016", "DTA": "Detroit",
               "LES": "Lower East Side, New York", "PRV": "Princeville, NC", "ROC": "Rochester, NY", "VLD": "Valdosta, GA"}


def c33_coraal_parts():
    g = rd("overnight-audit/08-coraal-groups.csv")
    g = g[(g.cut == "part") & g.engine.isin(ENGINES)]
    mean = g.groupby("group").wer_pooled.mean().sort_values()
    n = g[g.engine == "Qwen3"].set_index("group")
    fig, ax = frame(
        f"Inside one data set the place and the recording matter more than the engine: CORAAL runs from about {mean.iloc[0]:.0f}% wrong "
        f"in {CORAAL_PART[mean.index[0]].split(',')[0]} to {mean.iloc[-1]:.0f}% in {CORAAL_PART[mean.index[-1]].split(',')[0]}",
        "Word error rate (WER) of each engine on each part of CORAAL, a collection of interviews with speakers of African American Language "
        "recorded in eight places and periods.",
        "Counted: word errors by the Python scoring rule (benchmark rule), every interview. The parts differ in much more than place: some are 1968 tape recordings and some "
        "modern digital ones, and interviewers, rooms and topics differ. So this is not a ranking of cities or of how people there speak. Described after the fact; no test.",
        "findings/overnight-audit/08-coraal-groups.csv (cut: part)", left=0.3, right=0.93, xlabel_room=0.06)
    for i, part in enumerate(mean.index[::-1]):
        d = g[g.group == part].set_index("engine").wer_pooled
        ax.plot([d.min(), d.max()], [i, i], color=AXIS, linewidth=2, zorder=1)
        for e in ENGINES:
            ax.scatter([d[e]], [i], s=130, color=ENGINE_COLOUR[e], zorder=3, edgecolors="white", linewidths=1.6)
    ax.set_yticks(range(len(mean)), [f"{CORAAL_PART[p]}  ({int(n.recordings[p])} interviews, {n.hours[p]:.0f} h)" for p in mean.index[::-1]],
                  fontsize=12, color=INK)
    ax.set_xlim(0, 25)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}%")
    ax.set_xlabel("Word error rate (WER)")
    xgrid(ax)
    ax.legend(handles=[Line2D([], [], marker="o", linewidth=0, markersize=11, color=ENGINE_COLOUR[e], label=e) for e in ENGINES],
              loc="upper right", ncol=1)
    save(fig, "33-coraal-by-part.png")


def c34_edacc_accents():
    a = rd("audio-conditions/accent-edacc.csv").sort_values("rate_ratio")
    base = a.raw_wer_without.iloc[0]
    hi = a[a.ratio_lo > 1]
    lo = a[a.ratio_hi < 1]
    fig, ax = frame(
        f"On EdAcc one group of second-language speakers has a reliably higher error rate than English-only "
        f"speakers: {', '.join(hi.level)} ({hi.rate_ratio.iloc[0]:.1f} times)",
        "Word error rate (WER) of the four engines for speakers grouped by first language, as a multiple of the rate for speakers whose only "
        f"language is English ({base:.1f}%), with audio conditions held equal. Bars are 95% ranges.",
        f"Counted: word errors by the Python scoring rule on EdAcc's video calls; first language is each speaker's own answer. Groups are small "
        f"({int(a.speakers.min())} to {int(a.speakers.max())} speakers), six comparisons with no correction, and the English-only speakers are varied themselves (Scottish, Irish, "
        f"American, Jamaican and others). {', '.join(lo.level)} comes out lower on {int(lo.speakers.iloc[0]) if len(lo) else 0} speakers. Found after looking. "
        "It does not show that accent makes no difference.",
        "findings/audio-conditions/accent-edacc.csv", left=0.27, right=0.85, xlabel_room=0.06)
    for i, (_, r) in enumerate(a.iterrows()):
        sure = r.ratio_lo > 1 or r.ratio_hi < 1
        ax.plot([r.ratio_lo, r.ratio_hi], [i, i], color=SET_COLOUR["edacc"], linewidth=2.4)
        ax.scatter([r.rate_ratio], [i], s=150, zorder=3, facecolors=SET_COLOUR["edacc"] if sure else "white",
                   edgecolors=SET_COLOUR["edacc"], linewidths=2.2)
        if r.ratio_hi < 1:
            ax.text(r.ratio_lo - 0.03, i, f"{r.rate_ratio:.2f}×   ({r.ratio_lo:.2f} to {r.ratio_hi:.2f})", va="center", ha="right", fontsize=12)
        else:
            ax.text(r.ratio_hi + 0.03, i, f"{r.rate_ratio:.2f}×   ({r.ratio_lo:.2f} to {r.ratio_hi:.2f})", va="center", fontsize=12)
    ax.axvline(1, color=INK, linewidth=1.3)
    ax.text(1.01, len(a) - 0.4, "same as English-only speakers", fontsize=10.5, color=INK2, va="top")
    ax.set_yticks(range(len(a)), [f"{r.level}  ({int(r.speakers)} speakers)" for _, r in a.iterrows()], fontsize=12.5, color=INK)
    ax.set_ylim(-0.6, len(a) - 0.3)
    ax.set_xlim(0, 2.3)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}×")
    ax.set_xlabel("Error rate as a multiple of English-only speakers'  (solid dot: the range does not include 1)")
    xgrid(ax)
    save(fig, "34-edacc-first-language.png")


def c35_speed():
    s = rd("overnight-audit/04-speed-ratios.csv").set_index("engine")
    fig, axes = frame(
        f"Fast speech looks {s.all_ratio.min():.1f} to {s.all_ratio.max():.1f} times worse, but on calm words speed hardly matters: "
        "the fast stretches are where people interrupt each other",
        "Supreme Court. Word error rate (WER) on words spoken at under 180 words a minute (pale) and at 260 or more (solid). "
        "Left: all words. Right: calm words only, away from interruptions and changes of speaker.",
        "Counted: word errors by the Python line-up over the four Supreme Court terms; a word's speed is the pace of the record within 3 seconds either side. "
        "180 to 260 words a minute are the speeds court reporters are tested at. \"Calm\" means no reporter's dash within two words and more than ten words from a "
        "change of speaker. The calm split was added after the first table was seen. An estimate, with no test.",
        "findings/overnight-audit/04-speed-ratios.csv", ncols=2, sharey=True, wspace=0.08)
    for ax, k, name in ((axes[0, 0], "all", "All words"), (axes[0, 1], "calm", "Calm words only")):
        for i, e in enumerate(ENGINES):
            a, b = s[f"{k}_under_180"][e], s[f"{k}_260_plus"][e]
            ax.bar(i - 0.2, a, width=0.36, color=tint(ENGINE_COLOUR[e]))
            ax.bar(i + 0.2, b, width=0.36, color=ENGINE_COLOUR[e])
            ax.text(i - 0.2, a + 0.18, f"{a:.1f}%", ha="center", fontsize=12)
            ax.text(i + 0.2, b + 0.18, f"{b:.1f}%", ha="center", fontsize=12, fontweight="bold")
        ax.set_title(name, fontsize=13.5, fontweight="bold", loc="left", pad=8)
        engine_axis(ax)
        ygrid(ax, top=12)
    axes[0, 0].set_ylabel("Word error rate (WER)")
    legend_patches(axes[0, 1], [("under 180 words a minute", LIGHT), ("260 words a minute or more", GREY)], loc="upper right", handlelength=1.2)
    save(fig, "35-speaking-speed.png")


def c36_combining():
    s = rd("overnight-audit/03-combine-today-summary.csv")
    s = s[s.version == "today's line-ups"].set_index("data set")
    names = {"scotus": "Supreme Court", "coraal": "CORAAL", "earnings22": "Earnings-22", "edacc": "EdAcc"}
    few = 100 * s["fewer errors"]
    fig, axes = frame(
        f"Combining the four engines with a trust table removes {few.min():.0f} to {few.max():.0f}% of the errors of Qwen3 alone; "
        "a plain vote does about as well",
        "Word error rate (WER) of Qwen3 alone, of a plain vote among the four engines, and of a \"trust table\" that learns which engines to believe "
        "when they disagree. Lower is better.",
        "Counted: word errors by the Python scoring rule on recordings kept aside to test on ("
        + ", ".join(f"{int(s.recordings[names[c]])} {names[c]}" for c in SETS)
        + "); the trust table was built on the other recordings. This was a planned test (hypothesis 8) and it held. The comparison is with Qwen3, which was the best "
        "single engine when the test was planned; on CORAAL and Earnings-22 Nemotron is now slightly better alone. Whether the gain holds under another scoring rule was not tested.",
        "findings/overnight-audit/03-combine-today-summary.csv (version: today's line-ups)", ncols=4, sharey=True)
    cols = [("Qwen3 alone", ENGINE_COLOUR["Qwen3"], "Qwen3\nalone"), ("plain vote", LIGHT, "Plain\nvote"), ("trust table", INK, "Trust\ntable")]
    for ax, c in zip(axes[0], SETS):
        r = s.loc[names[c]]
        for i, (k, col, _) in enumerate(cols):
            ax.bar(i, r[k], width=0.6, color=col)
            ax.text(i, r[k] + 0.2, f"{r[k]:.2f}%", ha="center", fontsize=11.5, fontweight="bold" if r[k] == min(r[x[0]] for x in cols) else "normal")
        set_title(ax, c)
        ax.set_xticks(range(3), [x[2] for x in cols], fontsize=11)
        ax.set_xlim(-0.6, 2.6)
        ygrid(ax, top=14.5)
    axes[0, 0].set_ylabel("Word error rate (WER)")
    save(fig, "36-combining-engines.png")


CHARTS = [c01_data_overview, c02_overall_wer, c03_wer_histograms, c04_wer_strips, c05_as_written, c06_gap_raw_adjusted,
          c07_gap_by_snr, c08_snr_mix, c09_overlap_rate, c10_words_vs_errors, c11_heldout, c12_overlap_by_engine,
          c13_overlap_by_set, c14_overlap_probability, c15_distance_from_overlap, c16_noise_by_turn, c17_clean_audio,
          c18_insertions, c19_severity_levels, c20_serious_per_hour, c21_serious_by_audio, c22_author_vs_judges,
          c23_wer_vs_seriousness, c24_auc_by_length, c25_scoring_rule_scotus, c26_benchmark_vs_ncra, c27_ninety_five_bar,
          c28_two_references, c29_flip, c30_reversals, c31_legal_terms, c32_aae, c33_coraal_parts, c34_edacc_accents,
          c35_speed, c36_combining]


def main(argv):
    want = set(argv)
    failed = []
    for fn in CHARTS:
        num = fn.__name__[1:3]
        if want and num not in want:
            continue
        try:
            fn()
            print("made", fn.__name__)
        except Exception as e:  # one broken chart must not stop the rest
            failed.append(fn.__name__)
            print(f"FAILED {fn.__name__}: {type(e).__name__}: {e}")
    if failed:
        print("failed:", ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
