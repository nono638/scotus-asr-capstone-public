"""For every left-out stretch the skip search found: did the engine leave it out, or did we lose it?

Written on 11 November 2026. The site's cards said "X left out N words of clear speech".
That blames the engine. This script looks for signs that our own handling of long audio is
to blame instead, using only files already saved (no audio is decoded again; that is
tools/probe_skips.py). It reads findings/failures/skips/candidates.csv and, for each row:

1. **Is it in the engine's own output somewhere else?** The whole saved transcript is
   searched for the missing words, not just a minute either side as find_skips.py does. A
   hit means the engine wrote them and its word times put them somewhere else.
2. **Nemotron only: is it in the raw text the model sent back?** Each piece's full reply is
   kept (pieces-out/). The words are looked for in the 3,300 s piece and in the 280 s
   pieces that cover the spot. In a reply but not in the transcript means our joining of
   the pieces lost it. In one piece length but not the other means the skip depends on how
   we cut the audio.
   A spliced copy of the run is read the same way (8 Dec 2026; before, the check was skipped
   for it). A stretch inside a splice is marked `nemotron_used` "run again" and not compared.
3. **How far is it from a join between pieces?** tools/piece_map.py: seams, Parakeet's
   half-cuts, where a stretch taken from Nemotron's 280 s run meets a 3,300 s piece, and
   either end of a spliced stretch.
   Kept words are chosen by their start times, so a word timed a few seconds wrong near a
   join can be dropped from both sides.
4. **Did the piece stop early or go quiet?** The engine's words from the end of the stretch
   to the end of its piece, and its words in the two minutes around the stretch against
   the other engines' (from the same saved transcripts).
5. **Whisper only:** the gap between its segments at the stretch, and whether the segments
   either side were second tries (temperature above 0).

Each row then gets a `verdict`:

    ours: written elsewhere       the engine wrote the words; they are in its output
    ours: lost joining pieces     in the raw reply the transcript was built from, but not in it
    depends on piece length       Nemotron wrote it at one piece length and not the other
    near a join                   within NEAR_JOIN seconds of a join: needs a re-decode
    piece stopped early           no words from the stretch to the end of the piece
    went quiet                    the engine wrote under a third of the others' words nearby
    no sign of our handling       none of the above; a re-decode can still confirm it

    python tools/audit_skips.py          # writes findings/audit/skips.csv, prints a summary
"""

from __future__ import annotations

import bisect
import difflib
import functools
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))

import lineup  # noqa: E402
import piece_map  # noqa: E402
from scotus_asr.scoring.normalize import normalize_tokens  # noqa: E402

SKIPS = CAPSTONE / "findings" / "failures" / "skips" / "candidates.csv"
OUT = CAPSTONE / "findings" / "audit"
#: Share of the missing words, in order and close together, that counts as "it is there".
#: A short stretch of common words ("if you look at the statute") turns up again by chance
#: somewhere in an hour of talk, so under LONG_ENOUGH words nearly all of them must match.
FOUND_SHARE = 0.8
LONG_ENOUGH = 8
SHORT_SHARE = 0.99


def there(share: float | None, gone: int) -> bool:
    return share is not None and share >= (FOUND_SHARE if gone >= LONG_ENOUGH else SHORT_SHARE)
#: A stretch this close to a join between pieces needs a re-decode before the engine is blamed.
NEAR_JOIN = 15.0
#: Seconds either side of the stretch for comparing how much each engine wrote.
AROUND = 60.0
QUIET_SHARE = 1 / 3


def tokens_of(words: list[str]) -> list[str]:
    return normalize_tokens(words, "standard", harmonise=True).tokens


def find(gone: list[str], tokens: list[str]) -> tuple[float, int]:
    """(share of `gone` found in order within a window of `tokens`, where the window starts)."""
    if len(gone) < 2 or not tokens:
        return 0.0, -1
    longest = difflib.SequenceMatcher(None, gone, tokens, autojunk=False).find_longest_match()
    if longest.size < 2:
        return 0.0, -1
    first = max(0, longest.b - longest.a - 2)
    window = tokens[first:first + len(gone) + 4]
    same = difflib.SequenceMatcher(None, gone, window, autojunk=False)
    return sum(b.size for b in same.get_matching_blocks()) / len(gone), first


@functools.lru_cache(maxsize=8)
def raw(run_dir: str, engine: str, recording: str) -> dict:
    data = json.loads((Path(run_dir) / "asr" / f"{recording}.{engine}.json").read_text(encoding="utf-8"))
    words = [(w["start"], w["text"]) for s in data["segments"] for w in s.get("words", [])]
    norm = normalize_tokens([t for _, t in words], "standard", harmonise=True)
    return {"segments": [{k: v for k, v in s.items() if k != "words"} | {"n": len(s.get("words", []))}
                         for s in data["segments"]],
            "starts": [s for s, _ in words], "tokens": norm.tokens,
            "token_times": [words[i][0] for i in norm.source_index],
            "seconds": float(data.get("audio_seconds") or 0.0)}


def piece_texts(pieces_dir: Path, recording: str, start: float, end: float) -> list[dict]:
    """The saved replies for the pieces of one Nemotron run that cover start..end."""
    out = []
    for path in sorted((pieces_dir / recording).glob("[0-9]*.json")):
        p = json.loads(path.read_text(encoding="utf-8"))
        if p["offset"] <= end and start <= p["offset"] + p["seconds"]:
            out.append(p)
    return out


def nemotron(run, recording: str, gone: list[str], start: float, end: float) -> dict:
    out = {}
    base = piece_map.fallback_name(run.run_dir)[: -len(piece_map.FALLBACK_SUFFIX)]
    for label, name in (("long", base + "-3300s"), ("short", base)):
        pieces = piece_texts(run.run_dir.with_name(name) / "pieces-out", recording, start, end)
        best = 0.0
        for p in pieces:
            best = max(best, find(gone, tokens_of(p.get("text", "").split()))[0])
        out[f"in_{label}_reply"] = round(best, 2) if pieces else None
        if label == "long" and pieces:
            p = pieces[0]
            out["long_piece_filled_share"] = round(
                (p.get("interpolated_words") or 0) / max(1, len(p.get("words", []))), 2)
    return out


def one(job: dict, rows: list[dict]) -> list[dict]:
    runs = {m.name: m for m in job["models"]}
    out = []
    for row in rows:
        run = runs[row["engine"]]
        rec, start, end = str(row["recording"]), float(row["start"]), float(row["end"])
        mine = raw(str(run.run_dir), run.engine, rec)
        gone = tokens_of(str(row["record"]).split())
        got = {"corpus": row["corpus"], "recording": rec, "engine": row["engine"], "start": start, "end": end,
               "words": row["words"], "subkind": row["subkind"], "others_right": row["others_right"],
               "record": row["record"]}

        # 1. Anywhere in the engine's own transcript.
        share, at = find(gone, mine["tokens"])
        got["found_share"] = round(share, 2)
        got["tokens"] = len(gone)
        got["found_at"] = round(mine["token_times"][at], 1) if at >= 0 and there(share, len(gone)) else None
        got["found_seconds_away"] = (round(got["found_at"] - start, 1) if got["found_at"] is not None else None)

        # 2. Nemotron's raw replies.
        # A spliced copy counts too (piece_map.fallback_name; until 8 Dec 2026 it was skipped).
        if row["engine"] == "Nemotron" and piece_map.fallback_name(run.run_dir):
            got |= nemotron(run, rec, gone, start, end)
            piece, shared = piece_map.piece_settings(run.run_dir, run.engine)
            index = sum(1 for t in piece_map.grid(piece, shared, mine["seconds"]) if t <= start)
            got["nemotron_used"] = piece_map.fallback_pieces(run.run_dir).get(rec, {}).get(index, "3300 s")
            if any(a < end and start < b for a, b in piece_map.spliced(run.run_dir, run.engine).get(rec, ())):
                got["nemotron_used"] = "run again"   # its words came from neither reply

        # 3. Joins between pieces.
        joins = piece_map.joins(run, rec, mine["seconds"])
        got["join_distance"], got["join_kind"] = piece_map.nearest(joins, start, end)
        got["from_start"] = round(start, 1)
        got["from_end"] = round(mine["seconds"] - end, 1)

        # 4. Did the piece stop early, or the engine go quiet around it?
        later = [t for t, _ in joins if t > end]
        piece_end = min(later) if later else mine["seconds"]
        lo, hi = bisect.bisect_left(mine["starts"], end), bisect.bisect_left(mine["starts"], piece_end)
        got["piece_end"] = round(piece_end, 1)
        got["words_to_piece_end"] = hi - lo
        got["seconds_to_piece_end"] = round(piece_end - end, 1)
        around = lambda r: (bisect.bisect_right(r["starts"], end + AROUND)
                            - bisect.bisect_left(r["starts"], start - AROUND))
        others = [around(raw(str(m.run_dir), m.engine, rec)) for n, m in runs.items() if n != row["engine"]]
        got["words_around"] = around(mine)
        got["others_words_around"] = int(sorted(others)[len(others) // 2]) if others else None

        # 5. Whisper's segments either side.
        if row["engine"] == "Whisper":
            segs = mine["segments"]
            before = [s for s in segs if s["end"] <= start + 0.5]
            after = [s for s in segs if s["start"] >= end - 0.5]
            if before and after:
                got["whisper_segment_gap"] = round(after[0]["start"] - before[-1]["end"], 1)
                got["whisper_temperatures"] = f"{before[-1].get('temperature')} / {after[0].get('temperature')}"
                got["whisper_no_speech"] = f"{before[-1].get('no_speech_prob')} / {after[0].get('no_speech_prob')}"

        got["verdict"] = verdict(got)
        out.append(got)
    return out


def verdict(g: dict) -> str:
    if g.get("found_at") is not None:
        return "ours: written elsewhere"
    if g["engine"] == "Nemotron" and g.get("nemotron_used") in ("3300 s", "280 s"):
        used_long = g["nemotron_used"] == "3300 s"
        in_used = g.get("in_long_reply") if used_long else g.get("in_short_reply")
        in_other = g.get("in_short_reply") if used_long else g.get("in_long_reply")
        if there(in_used, g["tokens"]):
            return "ours: lost joining pieces"      # in the reply we used, missing from the transcript
        if there(in_other, g["tokens"]):
            return "depends on piece length"
    if g["join_distance"] is not None and g["join_distance"] <= NEAR_JOIN:
        return "near a join"
    if g["seconds_to_piece_end"] > 10 and g["words_to_piece_end"] == 0:
        return "piece stopped early"
    if g["others_words_around"] and g["words_around"] < QUIET_SHARE * g["others_words_around"]:
        return "went quiet"
    return "no sign of our handling"


def main() -> int:
    t = pd.read_csv(SKIPS, keep_default_na=False, dtype={"recording": str})
    jobs = {(j["corpus"], str(j["docket"])): j for c in t.corpus.unique() for j in lineup.recordings(c)}
    groups = [(jobs[key], g.to_dict("records")) for key, g in t.groupby(["corpus", "recording"], sort=False)]
    with ProcessPoolExecutor(10) as pool:
        rows = [r for got in pool.map(one, *zip(*groups), chunksize=4) for r in got]
    a = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    a.to_csv(OUT / "skips.csv", index=False)
    pd.set_option("display.width", 220)
    print(pd.crosstab([a.corpus, a.engine], a.verdict, margins=True).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
