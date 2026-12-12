"""Repair the word times of the engines whose times come from the forced aligner.

Written on 12 November 2026. Qwen3, Granite and Canary write text only; a separate model,
the forced aligner (asr/aligner.py), says when each word was said. On Qwen3's 280 s pieces
it goes wrong late in the piece: a hundred words land on one instant, or the rest of the
piece is squeezed into a few seconds. Measured against Parakeet's times for the same words
(Parakeet's are the model's own), the share of words more than 2 s off was 2.1% on the
Supreme Court set, 3.5% on CORAAL, 4.7% on EdAcc and 6.1% on Earnings-22, where 2.2% were
more than 10 s off. Whisper is under 1% everywhere. Granite (60 s pieces) was at 2.8% on
EdAcc and Canary (40 s) at 1.5%. findings/word-times/README.md has the tables.

The text is right and is not touched, so error rates do not change. The times decide where a
card's clip is cut, how much text a judge reads, where the skip search looks, and (on the
Supreme Court set) the time given to each word of the reference.

The repair changes as little as it can. Inside each piece:

1. tools/retime_words.py finds, for each word, the time Parakeet (then Whisper) gives the
   same word (runs of three or more matching words only), and spreads the words between.
2. A word KEEPS its own time when that is within AGREE seconds of the other engines' time
   for it. A word no other engine wrote keeps its own time when that falls between the
   trusted times of its neighbours. Any other word takes the time from step 1.
3. Starts are made to never go backwards.

The files in each run's asr/ are rewritten; the originals are kept beside them in
superseded-aligner-times-2026-11-12/, and a second run starts again from those.

    python tools/retime_aligned.py                  # all four data sets
    python tools/retime_aligned.py earnings22 --dry-run
"""

from __future__ import annotations

import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))

import lineup  # noqa: E402
import retime_words  # noqa: E402

OUT = CAPSTONE / "findings" / "word-times"
CORPORA = ["scotus", "edacc", "coraal", "earnings22"]
ENGINES = ["Qwen3", "Granite", "Canary"]
DONORS = ["Parakeet", "Whisper"]
AGREE = 2.0
KEPT = "superseded-aligner-times-2026-11-12"
NOTE = ("the forced aligner's, except where a word was more than 2 s from the time Parakeet or "
        "Whisper gives the same word; those take that time (tools/retime_aligned.py)")
DRY = "--dry-run" in sys.argv


def repair(texts: list[str], own: list[tuple[float, float]], donors: list, lo: float, hi: float):
    """New (start, end) per word, and which words changed."""
    found = retime_words.anchors(texts, donors, lo, hi)
    spread, _ = retime_words.borrow(texts, donors, lo, hi)
    at = sorted(found)
    before = after = None        # the anchors either side of the word, as times
    nxt = 0
    out, changed, last = [], [], lo
    for i, ((s0, e0), (s1, e1)) in enumerate(zip(own, spread)):
        while nxt < len(at) and at[nxt] < i:
            nxt += 1
        if i in found:
            moved = abs(s0 - s1) > AGREE
        else:                    # no donor has this word: its own time stands if it fits between its neighbours
            before = found[at[nxt - 1]][0] if nxt > 0 else lo
            after = found[at[nxt]][0] if nxt < len(at) else hi
            moved = not (before - AGREE <= s0 <= after + AGREE)
        start, end = (s1, e1) if moved else (s0, e0)
        start = max(start, last)
        out.append((round(start, 3), round(max(end, start), 3)))
        changed.append(moved)
        last = start
    return out, changed


def one(job: dict) -> list[dict]:
    rec, runs = str(job["docket"]), {m.name: m for m in job["models"]}
    read = lambda m, folder="asr": json.loads(
        (m.run_dir / folder / f"{rec}.{m.engine}.json").read_text(encoding="utf-8"))
    donors = [[(w["text"], w["start"], w["end"]) for s in read(runs[d])["segments"] for w in s.get("words", [])]
              for d in DONORS if d in runs]
    rows = []
    for name in ENGINES:
        if name not in runs:
            continue
        m = runs[name]
        path = m.run_dir / "asr" / f"{rec}.{m.engine}.json"
        kept = m.run_dir / KEPT / path.name
        data = json.loads((kept if kept.exists() else path).read_text(encoding="utf-8"))
        settings = data.get("settings") or {}
        piece, shared = float(settings["chunk_seconds"]), float(settings["overlap_seconds"])
        seconds = float(data["audio_seconds"])
        words = moved = far = 0
        for seg in data["segments"]:
            ws = seg.get("words") or []
            if not ws:
                continue
            lo = seg.get("index", 0) * (piece - shared)
            hi = min(lo + piece, seconds)
            inside = sum(lo - 1 <= w["start"] <= hi + 1 for w in ws)
            if inside < 0.9 * len(ws):   # not where its number says (a re-read half): use its own span
                lo, hi = max(0.0, ws[0]["start"] - 15), min(seconds, ws[-1]["end"] + 15)
            new, changed = repair([w["text"] for w in ws], [(w["start"], w["end"]) for w in ws], donors, lo, hi)
            for w, (start, end), was in zip(ws, new, changed):
                far += was and abs(w["start"] - start) > 5
                w["start"], w["end"] = start, end
            seg["start"], seg["end"] = ws[0]["start"], max(w["end"] for w in ws)
            words += len(ws)
            moved += sum(changed)
        rows.append({"corpus": job["corpus"], "recording": rec, "engine": name, "words": words,
                     "moved": moved, "moved_over_5s": int(far)})
        if not DRY:
            if not kept.exists():
                kept.parent.mkdir(exist_ok=True)
                shutil.copy2(path, kept)
            settings["word_times"] = NOTE
            data["settings"] = settings
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return rows


def main() -> int:
    jobs = [j for c in ([a for a in sys.argv[1:] if not a.startswith("--")] or CORPORA) for j in lineup.recordings(c)]
    with ProcessPoolExecutor(8) as pool:
        rows = [r for got in pool.map(one, jobs, chunksize=2) for r in got]
    t = pd.DataFrame(rows)
    if not DRY:
        OUT.mkdir(parents=True, exist_ok=True)
        t.to_csv(OUT / "aligner-repair.csv", index=False)
    g = t.groupby(["corpus", "engine"])[["words", "moved", "moved_over_5s"]].sum()
    g["moved_share"] = (g.moved / g.words).map("{:.2%}".format)
    print(g.to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
