"""The data sets and engines the website shows: one list, read by every site tool (23 Nov 2026).

Before this, the data sets' names were typed in four tools, the list of data sets in three, which
of them may play audio in three, and the engines every data set has in two. Adding a data set
meant finding them all. Now:

- **A new data set:** add it to tools/lineup.py's PARTS (where its recordings are), to DATASETS
  here (its name and whether its audio may be played), and write its page's own text in
  tools/build_site.py's DATASETS (what it is, its licence and citation: words only a person can
  write). tools/rebuild.py checks the three agree before it starts.
- **A new engine:** run it; tools/lineup.py finds its runs. When it has run on every data set it
  becomes one of the main engines by itself (main_engines(), from findings/recordings.csv), and
  every rate on the site that is "for each engine" includes it. Give it a display name in
  ENGINE_NAMES. The rating page's four (tools/build_spots.py ENGINES) and the card model's inputs
  (tools/card_model_v3.py MAIN) stay as they are until the author decides, since raters' answers
  and a fitted model depend on them.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parents[1]

#: In the site's order. `audio`: whether its recordings may be played on the site (Earnings-22:
#: Rev states no licence for its audio, so none of it is played; Noah, 14 Nov 2026).
DATASETS = {
    "scotus": {"name": "Supreme Court", "audio": True},
    "edacc": {"name": "EdAcc", "audio": True},
    "coraal": {"name": "CORAAL", "audio": True},
    "earnings22": {"name": "Earnings-22", "audio": False},
}
CORPORA = list(DATASETS)
NAMES = {c: d["name"] for c, d in DATASETS.items()}
WITH_AUDIO = [c for c, d in DATASETS.items() if d["audio"]]

#: Each engine's full name, as the pages print it.
ENGINE_NAMES = {"Qwen3": "Qwen3-ASR 1.7B", "Whisper": "Whisper large-v3", "Voxtral": "Voxtral Mini 3B",
                "Canary": "Canary 1B v2", "Parakeet": "Parakeet TDT 0.6B", "Granite": "Granite 4.1 2B",
                "Granite Plus": "Granite 4.1 2B Plus", "Nemotron": "Nemotron 3.5 Transcribe"}
#: The order engines are listed in; an engine not here comes after, alphabetically.
ENGINE_ORDER = ["Qwen3", "Whisper", "Parakeet", "Nemotron", "Canary", "Granite"]


def engine_sort(names) -> list[str]:
    return sorted(names, key=lambda e: (ENGINE_ORDER.index(e) if e in ENGINE_ORDER else len(ENGINE_ORDER), e))


def main_engines() -> list[str]:
    """The engines that ran on every data set, from findings/recordings.csv (tools/build_data.py
    writes it from the current line-ups). These are the ones the site's per-engine rates cover."""
    t = pd.read_csv(CAPSTONE / "findings" / "recordings.csv", usecols=["corpus", "engine"])
    t = t[t.corpus.isin(CORPORA)]
    every = set.intersection(*(set(g.engine) for _, g in t.groupby("corpus"))) if len(t) else set()
    return engine_sort(every)


def problems() -> list[str]:
    """Whether the lists that must agree do: the data sets here, in lineup.PARTS and in
    build_site.DATASETS, and a display name for every engine in the line-ups."""
    import lineup
    out = []
    if list(lineup.PARTS) != CORPORA:
        out.append(f"tools/lineup.py PARTS has {list(lineup.PARTS)}, tools/catalog.py DATASETS has {CORPORA}: "
                   "the same data sets, in the same order, in both")
    import build_site
    if list(build_site.DATASETS) != CORPORA:
        out.append(f"tools/build_site.py DATASETS has {list(build_site.DATASETS)}: write a page text for each data set "
                   f"in {CORPORA}")
    return out
