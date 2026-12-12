"""Drop the words the guarded re-read stamped at one moment, from the finished runs.

The guarded re-read (`reread_parakeet_guarded.py`, 15-16 Nov 2026) cut each reading's
lead-in by finding the words already written in it. When they read differently
("can't stand it" against "can't stand them") it cut by time instead, and Parakeet
sometimes stamps the whole lead-in at its last moment, so a copy of the words before
the stretch was added as new: 1,275 words in 130 stretches (16 Nov 2026). `parakeet_engine.drop_piles`
now drops them as a run is made (`GUARD_PILE_WORDS`); this applies the same rule to the
four runs already made, in place.

A word is dropped when it is one the re-read added (not in the transcript the re-read
started from) and four or more added words in the same unbroken stretch of added words
share its start. Only those words go; properly timed new words beside them stay. Each
file records how many went (`guarded_reread.piles_dropped`) and is skipped next time.
Every dropped word is listed in `findings/failures/skips/guarded-piles-dropped.csv`.

    python tools/drop_guarded_piles.py
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))

from reread_parakeet_guarded import CORPORA, target_run  # noqa: E402
from scotus_asr.asr.parakeet_engine import GUARD_PILE_WORDS  # noqa: E402
from scotus_asr.store import atomic_write_text  # noqa: E402

LOG = CAPSTONE / "findings" / "failures" / "skips" / "guarded-piles-dropped.csv"


def added_flags(words: list[dict], source: list[dict]) -> list[bool]:
    """For each word, in order of start, whether the re-read added it."""
    old = Counter((w["text"], w["start"]) for w in source)
    flags = []
    for w in words:
        key = (w["text"], w["start"])
        flags.append(old[key] == 0)
        if old[key]:
            old[key] -= 1
    return flags


def piled(words: list[dict], flags: list[bool]) -> set[int]:
    """Positions of added words that share a start with GUARD_PILE_WORDS or more in their stretch."""
    drop, i = set(), 0
    while i < len(words):
        if not flags[i]:
            i += 1
            continue
        j = i
        while j < len(words) and flags[j]:
            j += 1
        count = Counter(round(words[k]["start"], 2) for k in range(i, j))
        drop |= {k for k in range(i, j) if count[round(words[k]["start"], 2)] >= GUARD_PILE_WORDS}
        i = j
    return drop


def main() -> int:
    rows = []
    for corpus in CORPORA:
        run = target_run(corpus)
        files = dropped = skipped = 0
        for path in sorted((run / "asr").glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            if "piles_dropped" in data["guarded_reread"]:
                skipped += 1
                continue
            source = json.loads((run.parent / data["guarded_reread"]["from_run"] / "asr" / path.name)
                                .read_text(encoding="utf-8"))
            # Each word with the segment it sits in; ordered by start as the re-read placed them.
            placed = sorted(((w["start"], si, wi) for si, s in enumerate(data["segments"])
                             for wi, w in enumerate(s["words"])))
            words = [data["segments"][si]["words"][wi] for _, si, wi in placed]
            flags = added_flags(words, [w for s in source["segments"] for w in s["words"]])
            drop = piled(words, flags)
            gone = {(placed[k][1], placed[k][2]) for k in drop}
            for k in sorted(drop):
                rows.append({"corpus": corpus, "recording": data["docket"], "start": words[k]["start"],
                             "word": words[k]["text"].strip()})
            for si, segment in enumerate(data["segments"]):
                kept = [w for wi, w in enumerate(segment["words"]) if (si, wi) not in gone]
                if len(kept) != len(segment["words"]):
                    segment["words"] = kept
                    segment["text"] = "".join(w["text"] for w in kept).strip()
            data["word_count"] = sum(len(s["words"]) for s in data["segments"])
            data["guarded_reread"]["piles_dropped"] = len(drop)
            data["guarded_reread"]["words_added"] -= len(drop)
            atomic_write_text(path, json.dumps(data, ensure_ascii=False))
            files += 1
            dropped += len(drop)
        print(f"{run.name}: {files} files, {dropped} words dropped, {skipped} already done", flush=True)
    if rows:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        new = not LOG.exists()
        with LOG.open("a", newline="", encoding="utf-8") as f:
            out = csv.DictWriter(f, fieldnames=list(rows[0]))
            if new:
                out.writeheader()
            out.writerows(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
