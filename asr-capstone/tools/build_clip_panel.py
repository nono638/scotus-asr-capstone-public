"""The clip panel: one fixed set of short clips that every engine transcribes.

Written on 13 November 2026. The idea (WHERE-I-LEFT-OFF.md, "New engines to test the
architecture hypothesis"): take the spots we already find interesting, cut a short clip
around each, and hand exactly the same clips to every engine, ours and the new ones
(Gemini 3.5 Transcribe, AssemblyAI Universal-2 and Universal-3.5 Pro, Reverb, MAI,
Scribe). Same audio in, so no engine's result depends on how we cut a long recording.

Where the spots come from (pools; a clip can belong to several):

    smoothing   the smoothing judge sample where Sonnet said the meaning changed (confidence
                4+) or the reference looks tidied or wrong (findings/smoothing/)
    card        every card the audit fact-checked (findings/audit/cards.csv)
    skip        left-out stretches with no sign of our own handling (findings/audit/skips.csv)
    flip        the Supreme Court windows where Qwen3 and Whisper split (findings/flip/)
    dialect     CORAAL places where an engine standardized an AAE feature
    restart     places where an engine dropped a restart the reference kept

Each spot gets 8 seconds on each side (skips 15). Windows that overlap in one recording
are merged. Clips are 16 kHz mono FLAC with 2 seconds of silence at the end, because
Gemini 3.5 Transcribe drops the last words of audio that ends mid-speech (Google forum,
31 Oct 2026).

    python tools/build_clip_panel.py            # choose, cut, write the manifest
    python tools/build_clip_panel.py --dry-run  # choose and count only

Writes findings/panel/manifest.csv (one row per clip: where it is from, why, the
reference's words in it and what each of our engines wrote there in the full run) and the
audio to D:/scotus-corpus/experiments/clip-panel/audio/. Processor only.

Licences (findings/models/commercial-architectures.md): Supreme Court clips may go to a
free tier; EdAcc, CORAAL and Earnings-22 clips only to paid tiers with training off.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))

import lineup  # noqa: E402

OUT = CAPSTONE / "findings" / "panel"
AUDIO = Path("D:/scotus-corpus/experiments/clip-panel/audio")
SEED = 2026
RATE = 16000
SIDE, SKIP_SIDE, MAX_CLIP, TAIL = 8.0, 15.0, 120.0, 2.0
SMOOTHING_PER_CORPUS, SKIPS_PER_CORPUS, DIALECT, RESTARTS_PER_CORPUS = 150, 40, 120, 30


def spot(corpus, recording, start, end, pool, why, side=SIDE):
    start, end = float(start), float(end)
    return {"corpus": corpus, "recording": str(recording), "lo": max(0.0, start - side),
            "hi": end + side, "spot_start": start, "spot_end": end, "pool": pool, "why": why}


def smoothing_spots() -> list[dict]:
    sample = pd.read_csv(OUT.parent / "smoothing" / "judge-sample-v1.csv", dtype={"recording": str})
    answers = pd.read_csv(OUT.parent / "smoothing" / "answers-claude-sonnet-5-5-smoothing-v1.csv")
    parsed = answers.answer.apply(lambda a: json.loads(a) if isinstance(a, str) and a.startswith("{") else {})
    answers = pd.concat([answers[["case"]], pd.json_normalize(parsed)], axis=1)
    t = sample.merge(answers, on="case")
    keep = (t.reference_looks_tidied_or_wrong == "yes") | ((t.meaning_changed == "yes") & (t.confidence >= 4))
    t = t[keep]
    picked = []
    for corpus, rows in t.groupby("corpus"):
        n = min(SMOOTHING_PER_CORPUS, len(rows))
        # Keep each direction's share, so the rare one (Parakeet alone) is not crowded out.
        for _, g in rows.groupby("direction"):
            picked.append(g.sample(min(len(g), max(1, round(n * len(g) / len(rows)))), random_state=SEED))
    t = pd.concat(picked)
    return [spot(r.corpus, r.recording, r.start, r.end, "smoothing",
                 f"{r.direction}; {r.smoothing_type}; meaning changed {r.meaning_changed}; "
                 f"reference doubtful {r.reference_looks_tidied_or_wrong}") for r in t.itertuples()]


def card_spots() -> list[dict]:
    t = pd.read_csv(OUT.parent / "audit" / "cards.csv", dtype={"recording": str}, keep_default_na=False)
    return [spot(r.corpus, r.recording, r.start, r.start, "card", f"{r.engine}; audit says {r.verdict}; {r.card}")
            for r in t.itertuples()]


def skip_spots() -> list[dict]:
    t = pd.read_csv(OUT.parent / "audit" / "skips.csv", dtype={"recording": str}, keep_default_na=False)
    t = t[t.verdict == "no sign of our handling"]
    t = pd.concat([g.sample(min(SKIPS_PER_CORPUS, len(g)), random_state=SEED) for _, g in t.groupby("corpus")])
    return [spot(r.corpus, r.recording, r.start, r.end, "skip", f"{r.engine} left out {r.words} words",
                 side=SKIP_SIDE) for r in t.itertuples()]


def flip_spots() -> list[dict]:
    t = pd.read_csv(OUT.parent / "flip" / "listen-windows.csv", dtype={"docket": str})
    return [spot("scotus", f"{r.docket}@{r.term}", r.clip_start, r.clip_start + r.clip_seconds, "flip",
                 f"verbatim winner {r.verbatim_winner}; Qwen3 wrong {r.qwen3_wrong}, Whisper wrong {r.whisper_wrong}",
                 side=4.0) for r in t.itertuples()]


def edit_spots(name: str, pool: str, per: dict) -> list[dict]:
    t = pd.read_csv(OUT.parent / "failures" / "edits" / name, dtype={"recording": str}, keep_default_na=False)
    if pool == "restart":
        t = t[t.outcome == "dropped"]
    # One row per place: several engines can share it.
    t = t.groupby(["corpus", "recording", "start"], as_index=False).agg(
        end=("end", "max"), subkind=("subkind", "first"), record=("record", "first"),
        engines=("engine", lambda e: " ".join(sorted(set(e)))))
    out = []
    for corpus, rows in t.groupby("corpus"):
        n = per.get(corpus, per.get("*", 0))
        for r in rows.sample(min(n, len(rows)), random_state=SEED).itertuples():
            out.append(spot(corpus, r.recording, r.start, r.end, pool,
                            f"{r.subkind} '{r.record}' changed by {r.engines}"))
    return out


def merge(spots: list[dict]) -> list[dict]:
    """Join windows that overlap in one recording; a joined clip keeps every reason."""
    clips = []
    for (corpus, recording), rows in pd.DataFrame(spots).groupby(["corpus", "recording"]):
        current = None
        for r in rows.sort_values("lo").to_dict("records"):
            if current and r["lo"] <= current["hi"] and max(r["hi"], current["hi"]) - current["lo"] <= MAX_CLIP:
                current["hi"] = max(current["hi"], r["hi"])
                current["spots"].append(r)
            else:
                current = {"corpus": corpus, "recording": recording, "lo": r["lo"], "hi": r["hi"], "spots": [r]}
                clips.append(current)
    for c in clips:
        c["hi"] = min(c["hi"], c["lo"] + MAX_CLIP)
    return clips


def jobs_by_recording() -> dict:
    """(corpus, recording) -> job. A Supreme Court recording is found as docket@term too."""
    jobs = {}
    for corpus in lineup.PARTS:
        for job in lineup.recordings(corpus):
            jobs[(corpus, str(job["docket"]))] = job
            if corpus == "scotus":
                jobs[(corpus, f"{str(job['docket']).split('_')[0]}@{job['term']}")] = job
                jobs[(corpus, f"{job['docket']}@{job['term']}")] = job
    return jobs


def texts_in(lined: dict, times: list[float], lo: float, hi: float) -> dict:
    """The reference's words and each engine's words between lo and hi seconds."""
    names = list(lined)
    reference = lined[names[0]][1]
    out = {"reference": " ".join(w for w, t in zip(reference, times) if lo <= t < hi)}
    for name in names:
        words = lined[name][3]
        out[f"text_{name}"] = " ".join(w.text.strip() for w in words
                                       if w.start is not None and lo <= w.start < hi)
    return out


def cut(audio_path: str, lo: float, hi: float, out: Path) -> float:
    import librosa
    import soundfile as sf
    info = sf.info(audio_path)
    hi = min(hi, info.duration)
    data, sr = sf.read(audio_path, start=int(lo * info.samplerate), stop=int(hi * info.samplerate), always_2d=True)
    mono = data.mean(axis=1).astype(np.float32)
    if sr != RATE:
        mono = librosa.resample(mono, orig_sr=sr, target_sr=RATE)
    mono = np.concatenate([mono, np.zeros(int(TAIL * RATE), dtype=np.float32)])
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out, mono, RATE, format="FLAC", subtype="PCM_16")
    return hi


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    spots = (smoothing_spots() + card_spots() + skip_spots() + flip_spots()
             + edit_spots("dialect-instances.csv", "dialect", {"coraal": DIALECT})
             + edit_spots("restarts-dropped.csv.gz", "restart", {"*": RESTARTS_PER_CORPUS}))
    print("spots by pool:", pd.Series([s["pool"] for s in spots]).value_counts().to_dict())

    jobs = jobs_by_recording()
    missing = {(s["corpus"], s["recording"]) for s in spots} - set(jobs)
    if missing:
        print(f"{len(missing)} recordings not in the line-up, left out: {sorted(missing)[:8]}")
        spots = [s for s in spots if (s["corpus"], s["recording"]) not in missing]
    # Name every recording the way the line-up does, so merging sees one recording once.
    for s in spots:
        s["recording"] = str(jobs[(s["corpus"], s["recording"])]["docket"])
    clips = merge(spots)
    seconds = sum(c["hi"] - c["lo"] for c in clips)
    print(f"{len(clips)} clips, {seconds / 3600:.1f} hours "
          f"({pd.Series([c['corpus'] for c in clips]).value_counts().to_dict()})")
    if args.dry_run:
        return 0

    rows, began = [], time.time()
    by_recording = {}
    for c in clips:
        by_recording.setdefault((c["corpus"], c["recording"]), []).append(c)
    for n, ((corpus, recording), group) in enumerate(sorted(by_recording.items()), 1):
        job = jobs[(corpus, recording)]
        lined = lineup.load(job)
        times = lineup.reference_times(lined)
        for c in group:
            number = len(rows) + 1
            clip_id = f"P{number:04d}"
            out = AUDIO / f"{clip_id}.flac"
            hi = cut(str(job["audio"]), c["lo"], c["hi"], out)
            pools = sorted({s["pool"] for s in c["spots"]})
            rows.append({
                "clip": clip_id, "corpus": corpus, "term": job["term"], "recording": recording,
                "start": round(c["lo"], 2), "end": round(hi, 2), "seconds": round(hi - c["lo"], 2),
                "pools": " ".join(pools),
                "free_tier_ok": corpus == "scotus",
                "spots": " | ".join(f"{s['spot_start']:.2f}-{s['spot_end']:.2f}" for s in c["spots"]),
                "why": " | ".join(f"{s['pool']}: {s['why']}" for s in c["spots"]),
                "file": out.name,
                **texts_in(lined, times, c["lo"], hi),
            })
        if n % 25 == 0 or n == len(by_recording):
            print(f"  {n}/{len(by_recording)} recordings, {len(rows)} clips, "
                  f"{(time.time() - began) / 60:.1f} min", flush=True)

    OUT.mkdir(parents=True, exist_ok=True)
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "manifest.csv", index=False)
    print(f"wrote {OUT / 'manifest.csv'}: {len(table)} clips, {table.seconds.sum() / 3600:.2f} hours")
    print(table.groupby("corpus").seconds.agg(["count", "sum"]).assign(hours=lambda d: d["sum"] / 3600))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
