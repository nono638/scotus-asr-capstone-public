"""Audio-condition labels, last step: count every label and cut clips to listen to.

Reads every pilot/spans-<family>.csv the tool families wrote (findings/audio-conditions/README.md
describes them), and:
  1. counts each label per data set - how many spans, how many seconds, how many marked
     uncertain - into pilot/counts.csv;
  2. picks up to three clips per label to hear (confident ones first, spread over data sets,
     seed 2026), cuts them with a second either side from the pilot's 16 kHz excerpts, and
     lists them in pilot/clips.csv;
  3. writes a plain local page, listen.html, beside the clips on D: (not published anywhere),
     that plays each clip with its label, the tool's reason and a place to note what you hear.

Runs in the project's own .venv (only pandas and soundfile). Usage, from asr-capstone/:
    ..\\.venv\\Scripts\\python.exe tools/audio_conditions/merge.py
"""
from __future__ import annotations

import html
import random
from pathlib import Path

import pandas as pd
import soundfile as sf

CAPSTONE = Path(__file__).resolve().parents[2]
PILOT = CAPSTONE / "findings" / "audio-conditions" / "pilot"
DATA = Path("D:/scotus-corpus/experiments/audio-conditions/pilot")
PER_LABEL = 3
CONTEXT = 1.0
LONGEST = 12.0   # a clip longer than this is cut to its first 12 seconds
#: Labels too common to need hearing (they are checked by hearing the others), and labels that
#: cover a whole excerpt, where a 12-second clip shows nothing.
SKIP = {"speech", "turn", "exclusive turn", "brief gap", "recording band", "speakers in excerpt",
        "speakers in recording"}
#: Stretches the pilot's tool families asked a person to hear that no label picks out:
#: (recording, seconds after the excerpt's start, why).
FLAGGED = [
    ("4468307", 60.0, "Silero hears speech in 90 of this excerpt's 600 s; PANNs and Brouhaha hear it "
                      "in almost all of them. Is it speech, music, an interpreter feed?"),
    ("4468307", 300.0, "the same call, later: same question"),
]


def load_spans() -> pd.DataFrame:
    sample = pd.read_csv(PILOT / "sample.csv", dtype={"recording": str})
    parts = []
    for path in sorted(PILOT.glob("spans-*.csv")):
        t = pd.read_csv(path, dtype={"recording": str})
        if len(t):
            parts.append(t)
    spans = pd.concat(parts, ignore_index=True)
    spans["uncertain"] = spans["uncertain"].astype(str).str.lower().eq("true")
    spans["seconds"] = (spans["end"] - spans["start"]).clip(lower=0)
    return spans.merge(sample[["recording", "corpus", "file", "excerpt_start", "excerpt_end"]],
                       on="recording", how="left")


def count(spans: pd.DataFrame) -> pd.DataFrame:
    t = (spans.groupby(["family", "label", "corpus"])
         .agg(spans=("label", "size"), seconds=("seconds", "sum"), uncertain=("uncertain", "sum"))
         .reset_index())
    t["seconds"] = t["seconds"].round(1)
    return t.sort_values(["family", "label", "corpus"])


def pick_clips(spans: pd.DataFrame) -> pd.DataFrame:
    rng = random.Random(2026)
    picks = []
    for (family, label), group in spans[~spans["label"].isin(SKIP)].groupby(["family", "label"]):
        rows = group.to_dict("records")
        rng.shuffle(rows)
        rows.sort(key=lambda r: (r["uncertain"], -(r["confidence"] if pd.notna(r["confidence"]) else 0)))
        chosen, seen = [], set()
        for r in rows:                       # one per data set first
            if r["corpus"] not in seen:
                chosen.append(r), seen.add(r["corpus"])
        for r in rows:                       # then fill up
            if len(chosen) >= PER_LABEL:
                break
            if r not in chosen:
                chosen.append(r)
        picks += chosen[:PER_LABEL]
    flagged = []
    for recording, offset, why in FLAGGED:
        r = spans[spans["recording"] == recording].iloc[0]
        start = r["excerpt_start"] + offset
        flagged.append({"family": "flagged", "label": "listen", "corpus": r["corpus"], "recording": recording,
                      "file": r["file"], "excerpt_start": r["excerpt_start"], "excerpt_end": r["excerpt_end"],
                      "start": start, "end": start + 10.0, "confidence": float("nan"), "uncertain": True,
                      "reason": why, "tool": "picked by hand from the families' reports"})
    return pd.DataFrame(flagged + picks)      # the hand-picked ones first on the page


def cut(clips: pd.DataFrame) -> pd.DataFrame:
    out = DATA / "clips"
    out.mkdir(parents=True, exist_ok=True)
    names = []
    for i, r in enumerate(clips.to_dict("records"), 1):
        audio, rate = sf.read(DATA / "audio" / f"{r['file']}_16k.wav", dtype="float32")
        a = max(r["start"] - CONTEXT, r["excerpt_start"])
        b = min(r["end"] + CONTEXT, r["excerpt_end"], a + LONGEST + 2 * CONTEXT)
        lo, hi = int((a - r["excerpt_start"]) * rate), int((b - r["excerpt_start"]) * rate)
        name = f"{i:03d}_{r['family']}_{r['label']}_{r['file']}".replace(" ", "-")
        name = "".join(ch for ch in name if ch.isalnum() or ch in "-_")[:90] + ".wav"
        sf.write(out / name, audio[lo:hi], rate)
        names.append({"clip": name, "clip_start": round(a, 2), "clip_end": round(b, 2)})
    return pd.concat([clips.reset_index(drop=True), pd.DataFrame(names)], axis=1)


def page(clips: pd.DataFrame) -> None:
    rows = []
    for r in clips.to_dict("records"):
        conf = "" if pd.isna(r["confidence"]) else f"{r['confidence']:.2f}"
        rows.append(
            f"<tr><td>{html.escape(r['family'])}</td><td><b>{html.escape(r['label'])}</b></td>"
            f"<td>{html.escape(r['corpus'])} {html.escape(r['recording'])}<br>{r['start']:.1f}-{r['end']:.1f} s</td>"
            f"<td>{conf}{' (uncertain)' if r['uncertain'] else ''}</td>"
            f"<td>{html.escape(str(r['reason']))}</td>"
            f"<td><audio controls preload='none' src='clips/{html.escape(r['clip'])}'></audio></td>"
            "<td><input size='28' placeholder='what you hear'></td></tr>")
    (DATA / "listen.html").write_text(
        "<!doctype html><meta charset='utf-8'><title>Audio-condition pilot: clips to hear</title>"
        "<style>body{font:14px system-ui;margin:2em}td{border-top:1px solid #ccc;padding:6px;vertical-align:top}"
        "</style><h1>Audio-condition pilot: clips to hear</h1>"
        "<p>Each clip has a second of context either side. Note what you hear; the notes are not saved "
        "by this page, so write them down or tell Claude.</p><table><tr><th>family</th><th>label</th>"
        "<th>where</th><th>confidence</th><th>the tool's reason</th><th>listen</th><th>you hear</th></tr>"
        + "".join(rows) + "</table>", encoding="utf-8")


def main() -> None:
    spans = load_spans()
    counts = count(spans)
    counts.to_csv(PILOT / "counts.csv", index=False)
    clips = cut(pick_clips(spans))
    keep = ["clip", "family", "label", "corpus", "recording", "start", "end", "clip_start", "clip_end",
            "confidence", "uncertain", "reason", "tool"]
    clips[keep].to_csv(PILOT / "clips.csv", index=False)
    page(clips)
    print(f"{len(spans):,} spans in {spans['family'].nunique()} families; {len(counts)} label x data set rows; "
          f"{len(clips)} clips -> {DATA / 'listen.html'}")


if __name__ == "__main__":
    main()
