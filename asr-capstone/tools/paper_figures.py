"""The final paper's figures, as still images for the PDF (8 Dec 2026).

The website's charts are interactive and do not print, so the paper gets PNGs drawn from the
same files with matplotlib. Every number is read from findings/; nothing is typed in.

    python asr-capstone/tools/paper_figures.py

Writes final-paper/figures/:
    figure-1.png   which engine is better depends on the scoring rule (copied from findings/flip/)
    figure-2.png   share of error sentences at each level, by data set (Sonnet, weighted)
    figure-3.png   serious share per engine, Jeffreys 95% intervals, one panel per data set (Sonnet;
                   findings/severity/small-sample-serious.csv, from tools/small_sample_stats.py)
    figure-4.png   how often each judge says the record itself looks wrong, by data set
    figure-5.png   the error model's odds ratios: conditions against engines (four engines, 258 arguments)

Reads findings/severity/judged-profile.csv (tools/severity.py summary), findings/flip/figure-1.png
(tools/flip.py) and findings/error-model/four-engines-by-term/odds-ratios-all-four.csv
(tools/error_model.py). Run it again after any of those changes.
"""
import shutil
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from build_error_profile import ABOUT, level_names  # noqa: E402

CAPSTONE = Path(__file__).resolve().parent.parent
FINDINGS = CAPSTONE / "findings"
OUT = CAPSTONE / "final-paper" / "figures"

# Colours from the charts guide's reference palette (checked with its validator, 8 Dec 2026).
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE, ORANGE = "#257de0", "#f47230"
#: Levels 0 to 4: one hue, light to dark, since the levels are ordered.
LEVELS = ["#84b9f3", "#519ced", "#2370cd", "#1757ac", "#0e3d7e"]
CORPORA = ["scotus", "coraal", "edacc", "earnings22"]
NAMES = {"scotus": "Supreme Court", "coraal": "CORAAL", "edacc": "EdAcc", "earnings22": "Earnings-22",
         "all": "All four"}
ENGINES = ["Qwen3", "Nemotron", "Parakeet", "Whisper"]
JUDGES = {"sonnet": "Claude Sonnet 5.5", "qwen": "Qwen 3.8 27B"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "text.color": INK, "axes.labelcolor": INK2,
    "axes.edgecolor": AXIS, "xtick.color": INK2, "ytick.color": INK, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.axisbelow": True, "savefig.dpi": 200, "savefig.bbox": "tight", "savefig.facecolor": "white",
})


def label(corpus: str) -> str:
    """'CORAAL\nAfrican American English': the data set's name and its short line."""
    return NAMES[corpus] if corpus == "all" else f"{NAMES[corpus]}\n{ABOUT[corpus][0]}"


def profile() -> pd.DataFrame:
    return pd.read_csv(FINDINGS / "severity" / "judged-profile.csv")


def figure_2(p: pd.DataFrame) -> None:
    """Stacked bars: each data set's error sentences split by Sonnet's level."""
    rows = p[(p.judge == "sonnet") & (p.engine == "all")].set_index("corpus").loc[["all"] + CORPORA]
    names = level_names()
    fig, ax = plt.subplots(figsize=(6.5, 3.3))
    ys = range(len(rows))[::-1]
    for y, (corpus, r) in zip(ys, rows.iterrows()):
        left = 0.0
        for k in range(5):
            w = 100 * r[f"share_{k}"]
            ax.barh(y, w, left=left, color=LEVELS[k], edgecolor="white", linewidth=1, height=0.62,
                    label=f"{k}  {names[k]}" if corpus == "all" else None)
            if w >= 6:
                ax.text(left + w / 2, y, f"{w:.0f}%", ha="center", va="center", fontsize=8,
                        color=INK if k < 2 else "white")
            left += w
        ax.text(101, y, f"serious {100 * r.share_serious:.1f}%", va="center", fontsize=8, color=INK)
    ax.set_yticks(list(ys), [label(c) for c in rows.index], fontsize=8)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of error sentences (%), weighted back to all of them")
    ax.grid(axis="y", visible=False)
    ax.legend(title="Level (the judge's words)", loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3,
              frameon=False, fontsize=7.5, title_fontsize=8)
    fig.savefig(OUT / "figure-2.png")
    plt.close(fig)


def figure_3() -> None:
    """Serious share (levels 3 and 4) per engine, one panel per data set: the Jeffreys middle value
    and 95% interval from tools/small_sample_stats.py. Not the resampling ranges of judged-profile.csv:
    with 0 serious in some strata those come out too narrow (Supreme Court Qwen3: 0.1 to 0.7%, against
    Jeffreys 0.6 to 5.2%), and this is the figure that says the engines cannot be told apart."""
    rows = pd.read_csv(FINDINGS / "severity" / "small-sample-serious.csv")
    fig, axes = plt.subplots(1, 4, figsize=(6.5, 2.4), sharex=True, sharey=True)
    top = rows.jeffreys_hi_pct.max() * 1.05   # every range whole, the same scale in each panel
    for ax, corpus in zip(axes, CORPORA):
        sub = rows[rows.corpus == corpus].set_index("engine").loc[ENGINES]
        ys = range(len(ENGINES))[::-1]
        for y, (engine, r) in zip(ys, sub.iterrows()):
            ax.plot([r.jeffreys_lo_pct, r.jeffreys_hi_pct], [y, y], color=BLUE, linewidth=2,
                    solid_capstyle="round")
            ax.plot(r.jeffreys_median_pct, y, "o", color=BLUE, markersize=5, markeredgecolor="white",
                    markeredgewidth=1)
        ax.set_title(NAMES[corpus], fontsize=9)
        ax.set_yticks(list(ys), ENGINES)
        ax.grid(axis="y", visible=False)
        ax.set_xlim(0, top)
    fig.supxlabel("Serious share of the engine's error sentences (%): Jeffreys middle value and 95% interval",
                  fontsize=8.5, color=INK2, y=-0.04)
    fig.tight_layout()
    fig.savefig(OUT / "figure-3.png")
    plt.close(fig)


def figure_4(p: pd.DataFrame) -> None:
    """How often each judge answers "yes, the record looks wrong here", by data set, with ranges."""
    rows = p[p.engine == "all"]
    order = ["all"] + CORPORA
    fig, ax = plt.subplots(figsize=(6.5, 3.0))
    for judge, colour, marker, dy in [("sonnet", BLUE, "o", 0.14), ("qwen", ORANGE, "s", -0.14)]:
        sub = rows[rows.judge == judge].set_index("corpus").loc[order]
        for y, (corpus, r) in zip(range(len(order))[::-1], sub.iterrows()):
            ax.plot([100 * r.share_doubt_yes_lo, 100 * r.share_doubt_yes_hi], [y + dy] * 2, color=colour,
                    linewidth=2, solid_capstyle="round")
            ax.plot(100 * r.share_doubt_yes, y + dy, marker, color=colour, markersize=5,
                    markeredgecolor="white", markeredgewidth=1,
                    label=JUDGES[judge] if corpus == "all" else None)
            ax.text(100 * r.share_doubt_yes_hi + 0.5, y + dy, f"{100 * r.share_doubt_yes:.1f}%", va="center",
                    fontsize=7.5, color=INK)
    ax.set_yticks(list(range(len(order)))[::-1], [label(c) for c in order], fontsize=8)
    ax.set_xlim(left=0)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Error sentences where the judge says the record itself looks wrong (%), with 95% range")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    fig.savefig(OUT / "figure-4.png")
    plt.close(fig)


#: The model's terms in plain words, as in findings/error-model/four-engines-by-term/README.md.
TERMS = {
    "word_type=legal": "Legal term (against an ordinary word)",
    "turn=0": "First word after a speaker change",
    "near_dash": "Reporter's dash within two words",
    "word_type=name": "Name (against an ordinary word)",
    "turn=1-3": "1-3 words after a speaker change",
    "disfluency_near": "Filler or repeated word within two words",
    "engine=Whisper": "Engine: Whisper (against Qwen3)",
    "turn=4-10": "4-10 words after a speaker change",
    "word_type=number": "Number (against an ordinary word)",
    "engine=Parakeet": "Engine: Parakeet (against Qwen3)",
    "rate": "Each extra word per second",
    "engine=Nemotron": "Engine: Nemotron (against Qwen3)",
    "word_type=function": "Function word (against an ordinary word)",
    "role=justice": "Spoken by a justice (against counsel)",
}


def figure_5() -> None:
    """Odds ratios of a word being wrong, on a log scale; the engines in grey, the conditions in blue."""
    t = pd.read_csv(FINDINGS / "error-model" / "four-engines-by-term" / "odds-ratios-all-four.csv")
    missing = set(t.term) - set(TERMS)
    if missing:
        raise SystemExit(f"STOP: the error model has terms with no plain name here: {sorted(missing)}")
    t = t.sort_values("odds_ratio")
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    for y, r in enumerate(t.itertuples()):
        engine = r.term.startswith("engine=")
        colour = INK2 if engine else BLUE
        ax.plot([r.ci_low, r.ci_high], [y, y], color=colour, linewidth=2, solid_capstyle="round")
        ax.plot(r.odds_ratio, y, "D" if engine else "o", color=colour, markersize=5, markeredgecolor="white",
                markeredgewidth=1)
        ax.text(r.ci_high * 1.06, y, f"{r.odds_ratio:.1f}", va="center", fontsize=7.5, color=INK)
    ax.set_yticks(range(len(t)), [TERMS[x] for x in t.term], fontsize=8)
    ax.set_xscale("log")
    ax.set_xticks([1, 2, 5, 10, 15], ["1", "2", "5", "10", "15"])
    ax.axvline(1, color=AXIS, linewidth=1)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Odds ratio of a word being wrong (log scale), with 95% range; 1 = no difference")
    ax.plot([], [], "o", color=BLUE, label="a condition of the speech")
    ax.plot([], [], "D", color=INK2, label="the choice of engine")
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    fig.savefig(OUT / "figure-5.png")
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(FINDINGS / "flip" / "figure-1.png", OUT / "figure-1.png")
    p = profile()
    figure_2(p)
    figure_3()
    figure_4(p)
    figure_5()
    for f in sorted(OUT.glob("figure-*.png")):
        print("wrote", f)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
