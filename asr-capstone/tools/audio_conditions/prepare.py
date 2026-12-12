"""Audio-condition labels, step 1: pick the pilot sample, cut the audio, label speech and pauses.

The question the audio-condition labels serve: where in the audio do the engines go wrong,
and what was the audio like there (silence, overlap, noise, music, telephone band, another
language...)? The labels are made from the AUDIO ONLY - never from a transcript, an engine's
output or an error rate - so relating them to the engines' errors later is not circular.

This step runs in the project's own .venv (it reuses the repo's rules) and:
  1. picks a stratified pilot sample: 16 recordings, four per data set, a 10-minute excerpt
     of each starting 30% of the way in (seed 2026);
  2. decodes each excerpt to WAV under D:/scotus-corpus/experiments/audio-conditions/pilot/audio/
     at 16 kHz (Silero, pyannote, Brouhaha, DNSMOS, SQUIM, SpeechBrain), 32 kHz (PANNs) and the
     file's own rate (clipping and bandwidth), so the other tool families, each in its own
     environment, read plain WAV files;
  3. labels speech and pauses with the repo's Silero rule (pipeline/scotus_asr/scoring/speech.py:
     threshold 0.5, 250 ms minimum speech, 100 ms minimum silence, no padding) and measures the
     level of every second against the whole recording (level_dbfs; the 15 dB rule of
     tools/find_invented_words.py).

Usage (from asr-capstone/):
    ..\\.venv\\Scripts\\python.exe tools/audio_conditions/prepare.py            # the pilot
    ..\\.venv\\Scripts\\python.exe tools/audio_conditions/prepare.py --redo     # cut and label again
    ..\\.venv\\Scripts\\python.exe tools/audio_conditions/prepare.py --full     # every recording, whole
    ..\\.venv\\Scripts\\python.exe tools/audio_conditions/prepare.py --full-probs   # then: 32 ms probabilities

--full (9 Dec 2026, Noah: "Start the processor work now") labels all 730 recordings whole and
writes a 16-bit 16 kHz copy of each for the other families, all under
D:/scotus-corpus/experiments/audio-conditions/full/ (not in git; see full_run below).

Writes findings/audio-conditions/pilot/sample.csv, frames-speech.csv and spans-speech.csv, in the
shared format described in findings/audio-conditions/README.md.
"""
from __future__ import annotations

import argparse
import os
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import soundfile as sf

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))
import lineup  # noqa: E402

from scotus_asr.scoring import speech  # noqa: E402

OUT = lineup.CAPSTONE / "findings" / "audio-conditions" / "pilot"
DATA = Path("D:/scotus-corpus/experiments/audio-conditions/pilot")
SEED = 2026
EXCERPT = 600.0          # seconds
START_AT = 0.30          # share of the recording before the excerpt starts
QUIET_DB = 15.0          # find_invented_words.MIN_DB_BELOW
#: Pause lengths, in seconds, and what each is called.
PAUSES = [(0.0, 0.5, "brief gap"), (0.5, 2.0, "pause"), (2.0, 5.0, "long pause"),
          (5.0, 1e9, "long silence")]
#: Earnings-22's call with the most Korean speech (findings/failures/breakdown/README.md),
#: so the language label has something to find. Every other pick is random.
KOREAN_CALL = "4463693"
CORAAL_PICKS = {"PRV": "tape", "DCA": "tape", "ROC": "digital", "ATL": "digital"}


def pick() -> list[dict]:
    rng = random.Random(SEED)
    chosen = []
    for term in lineup.PARTS["scotus"]:
        job = rng.choice(lineup.recordings("scotus", [term]))
        chosen.append({**job, "why": f"random, term {term}"})
    for part, kind in CORAAL_PICKS.items():
        job = rng.choice(lineup.recordings("coraal", [part]))
        chosen.append({**job, "why": f"random, CORAAL {part} ({kind} recording)"})
    calls = lineup.recordings("earnings22")
    chosen.append({**next(j for j in calls if j["docket"] == KOREAN_CALL),
                   "why": "chosen: the call with the most Korean speech"})
    for region in ["English", "Spanish/Portuguese", "African"]:
        job = rng.choice([j for j in calls if j["term"] == region and j["docket"] != KOREAN_CALL])
        chosen.append({**job, "why": f"random, region {region}"})
    for split in ["test", "test", "dev", "dev"]:
        pool = [j for j in lineup.recordings("edacc", [split])
                if j["docket"] not in {c["docket"] for c in chosen}]
        chosen.append({**rng.choice(pool), "why": f"random, EdAcc {split}"})
    return chosen


def safe(name: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in name)


def speech_probs(audio16: np.ndarray) -> np.ndarray:
    """Silero's speech probability for every 32 ms (512 samples at 16 kHz)."""
    from faster_whisper.vad import get_vad_model  # noqa: PLC0415
    pad = (-len(audio16)) % 512
    padded = np.pad(audio16.astype("float32"), (0, pad))
    return np.asarray(get_vad_model()(padded)).reshape(-1)


def label(job: dict, redo: bool) -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    import librosa  # noqa: PLC0415
    rec = job["docket"]
    stem = safe(rec)
    whole16 = speech.load_audio(job["audio"])
    duration = len(whole16) / speech.SAMPLE_RATE
    start = round(max(0.0, min(duration * START_AT, duration - EXCERPT)), 1)
    end = round(min(duration, start + EXCERPT), 1)
    recording_db = speech.level_dbfs(whole16)

    audio_dir = DATA / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    native, native_sr = librosa.load(str(job["audio"]), sr=None, mono=True,
                                     offset=start, duration=end - start)
    excerpt16 = whole16[int(start * 16000):int(end * 16000)]
    for rate, samples in [(16000, excerpt16), (native_sr, native)]:
        path = audio_dir / f"{stem}_{'16k' if rate == 16000 and samples is excerpt16 else 'native'}.wav"
        if redo or not path.exists():
            sf.write(path, samples, rate, subtype="FLOAT")
    path32 = audio_dir / f"{stem}_32k.wav"
    if redo or not path32.exists():
        sf.write(path32, librosa.resample(native, orig_sr=native_sr, target_sr=32000), 32000,
                 subtype="FLOAT")

    frames, spans = speech_labels(rec, excerpt16, start, end, recording_db)
    row = {"recording": rec, "corpus": job["corpus"], "part": job["term"], "file": stem,
           "audio": str(job["audio"]), "duration_s": round(duration, 1),
           "excerpt_start": start, "excerpt_end": end, "native_rate": native_sr,
           "recording_dbfs": round(recording_db, 1), "why": job["why"]}
    return row, frames, spans


PER_SEC = 16000 / 512   # Silero gives 31.25 probabilities a second
LEGACY_PER_SEC = 16000 // 512   # 31: what the code used until 11 Dec 2026, which drifted (see fix_frames)


def speech_labels(rec: str, excerpt16: np.ndarray, start: float, end: float,
                  recording_db: float, whole: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Silero speech and pause labels for one stretch of 16 kHz audio (the pilot's excerpt or,
    in the full run, the whole recording: whole=True). Times are written in recording seconds."""
    # Frames: one row a second.
    probs = speech_probs(excerpt16)
    per_sec = PER_SEC
    frames = []
    for s in range(int(end - start)):
        chunk = excerpt16[s * 16000:(s + 1) * 16000]
        p = probs[int(s * per_sec):int((s + 1) * per_sec)]
        level = speech.level_dbfs(chunk)
        frames.append({"recording": rec, "second": round(start + s, 1),
                       "speech_prob_mean": round(float(p.mean()), 3) if p.size else None,
                       "speech_prob_max": round(float(p.max()), 3) if p.size else None,
                       "level_dbfs": round(level, 1),
                       "level_vs_recording_db": round(level - recording_db, 1)})

    # Spans: speech, and the gaps between speech.
    spans = []
    regions = speech.speech_regions(excerpt16)
    tool = "Silero VAD v6 (faster-whisper 1.2.1 ONNX), repo rule"
    for a, b in regions:
        p = probs[int(a * per_sec):max(int(a * per_sec) + 1, int(b * per_sec))]
        conf = float(p.mean())
        spans.append(dict(recording=rec, start=round(start + a, 2), end=round(start + b, 2),
                          family="speech", label="speech", value=round(b - a, 2), unit="s",
                          confidence=round(conf, 3), uncertain=conf < 0.7,
                          reason=f"Silero mean probability {conf:.2f} (threshold 0.5)", tool=tool))
    edges = [0.0] + [x for r in regions for x in r] + [end - start]
    for i in range(0, len(edges), 2):
        a, b = edges[i], edges[i + 1]
        if b - a <= 0.05:
            continue
        gap = excerpt16[int(a * 16000):int(b * 16000)]
        rel = speech.level_dbfs(gap) - recording_db
        name = next(n for lo, hi, n in PAUSES if lo <= b - a < hi)
        cut = (not whole) and (a == 0.0 or b == end - start)   # a whole recording has no cut edge
        quiet = rel <= -QUIET_DB
        reasons = [f"no speech by Silero for {b - a:.1f} s, {-rel:.0f} dB below the recording"]
        if not quiet:
            reasons.append("but less than 15 dB below it: a sound, music or speech Silero missed")
        if cut:
            reasons.append("cut by the excerpt's edge, so it may be longer")
        spans.append(dict(recording=rec, start=round(start + a, 2), end=round(start + b, 2),
                          family="pause", label=name if quiet else f"{name} (not quiet)",
                          value=round(b - a, 2), unit="s", confidence=None,
                          uncertain=(not quiet) or cut, reason="; ".join(reasons),
                          tool=tool + " + level_dbfs, 15 dB rule"))
    return pd.DataFrame(frames), pd.DataFrame(spans)


# ---- The full run: every recording, whole (processor only) ----------------------------------
FULL = Path(os.environ.get("AUDIO_CONDITIONS_DIR",
                           "D:/scotus-corpus/experiments/audio-conditions/full"))


def heldout_list() -> pd.DataFrame:
    """The two Supreme Court terms kept out of lineup.PARTS (October Terms 2016 and 2018,
    combine_model.FRESH): every argument all four engines transcribed. Used when
    AUDIO_CONDITIONS_SET=heldout (10 Dec 2026), with AUDIO_CONDITIONS_DIR pointing at a folder
    of its own, so the audio findings can be tested on recordings they were not found on."""
    import json  # noqa: PLC0415

    import combine_model  # noqa: PLC0415
    root = lineup.scotus_root()
    manifest = json.loads((root / "cases" / "manifest.json").read_text(encoding="utf-8"))
    rows = []
    for term, runs in combine_model.FRESH.values():
        models = [lineup.model_run(e, root / "runs" / run) for e, run in runs.items()]
        have = set.intersection(*(m.recordings() for m in models))
        for entry in sorted(manifest, key=lambda e: e["case_id"]):
            if f"OT{entry['term']}" == term and entry["case_id"] in have:
                audio = root / "cases" / entry["folder"] / f"{entry['docket']}_audio.mp3"
                rows.append({"recording": entry["case_id"], "corpus": "scotus", "part": term,
                             "file": safe(entry["case_id"]), "audio": str(audio),
                             "excerpt_start": 0.0})
    return pd.DataFrame(rows)


def full_list() -> pd.DataFrame:
    """Every recording of the four data sets, as the line-up has it (lineup.recordings)."""
    if os.environ.get("AUDIO_CONDITIONS_SET") == "heldout":
        if "AUDIO_CONDITIONS_DIR" not in os.environ:
            raise SystemExit("AUDIO_CONDITIONS_SET=heldout needs AUDIO_CONDITIONS_DIR: its own folder")
        return heldout_list()
    rows = []
    for corpus in ["scotus", "coraal", "earnings22", "edacc"]:
        for job in lineup.recordings(corpus):
            rows.append({"recording": job["docket"], "corpus": corpus, "part": job["term"],
                         "file": safe(job["docket"]), "audio": str(job["audio"]),
                         "excerpt_start": 0.0})
    return pd.DataFrame(rows)


def full_run() -> None:
    """Writes FULL/list.csv first, then for each recording: FULL/audio/<file>_16k.wav (16-bit;
    written under a temporary name and renamed, so a file that exists is complete) and
    FULL/parts/speech/<file>.{frames,spans,info}.csv. A recording whose info file exists is
    skipped, so the run can be stopped and started again. Writes FULL/prepare.done at the end,
    which tells the other families' full runs that no more audio is coming."""
    (FULL / "audio").mkdir(parents=True, exist_ok=True)
    parts = FULL / "parts" / "speech"
    parts.mkdir(parents=True, exist_ok=True)
    (FULL / "prepare.done").unlink(missing_ok=True)
    todo = full_list()
    todo.to_csv(FULL / "list.csv", index=False)
    print(f"{len(todo)} recordings", flush=True)
    for i, job in enumerate(todo.to_dict("records"), 1):
        info = parts / f"{job['file']}.info.csv"
        if info.exists():
            continue
        audio16 = speech.load_audio(Path(job["audio"]))
        wav = FULL / "audio" / f"{job['file']}_16k.wav"
        if not wav.exists():
            tmp = wav.with_suffix(".tmp.wav")
            sf.write(tmp, audio16, 16000, subtype="PCM_16")
            tmp.replace(wav)
        duration = len(audio16) / 16000
        recording_db = speech.level_dbfs(audio16)
        frames, spans = speech_labels(job["recording"], audio16, 0.0, round(duration, 2), recording_db, whole=True)
        frames.to_csv(parts / f"{job['file']}.frames.csv", index=False)
        spans.to_csv(parts / f"{job['file']}.spans.csv", index=False)
        pd.DataFrame([{**job, "duration_s": round(duration, 1), "excerpt_end": round(duration, 2),
                       "recording_dbfs": round(recording_db, 1)}]).to_csv(info, index=False)
        print(f"{i}/{len(todo)} {job['corpus']} {job['recording']} {duration / 60:.0f} min", flush=True)
    (FULL / "prepare.done").write_text("done\n")
    print("all recordings done", flush=True)


def full_probs() -> None:
    """Saves Silero's raw speech probability for every 32 ms of every recording, which the
    per-second frames average away (short pauses between words need the finer grain).
    Writes FULL/parts/speech/<file>.probs.npz: `prob` (float16, one value per 512 samples at
    16 kHz) and `hop_s` (0.032). The audio is decoded exactly as full_run decoded it, so the
    values are the ones the speech spans were made from; each file is checked against that
    recording's speech_prob_mean before it is kept. Changes no existing file; skips a
    recording whose .probs.npz exists. Writes FULL/probs.done at the end."""
    parts = FULL / "parts" / "speech"
    todo = pd.read_csv(FULL / "list.csv")
    for i, job in enumerate(todo.to_dict("records"), 1):
        out = parts / f"{job['file']}.probs.npz"
        if out.exists():
            continue
        audio16 = speech.load_audio(Path(job["audio"]))
        probs = speech_probs(audio16)
        per_sec = PER_SEC
        frames = pd.read_csv(parts / f"{job['file']}.frames.csv")
        means = np.array([probs[int(s * per_sec):int((s + 1) * per_sec)].mean()
                          for s in range(len(frames))])
        worst = float(np.nanmax(np.abs(means.round(3) - frames["speech_prob_mean"].to_numpy())))
        if worst > 0.0015:
            raise SystemExit(f"{job['recording']}: probabilities differ from the frames by {worst:.4f}")
        tmp = out.with_suffix(".tmp.npz")
        np.savez_compressed(tmp, prob=probs.astype("float16"), hop_s=np.float32(0.032))
        tmp.replace(out)
        print(f"{i}/{len(todo)} {job['corpus']} {job['recording']} {len(probs)} values, "
              f"largest difference from frames {worst:.4f}", flush=True)
    (FULL / "probs.done").write_text("done\n")
    print("all recordings done", flush=True)


def second_values(probs: np.ndarray, n: int, per_sec: float) -> tuple[np.ndarray, np.ndarray]:
    """Mean and largest probability in each of n seconds (NaN where a second has no value)."""
    mean, top = np.full(n, np.nan), np.full(n, np.nan)
    for s in range(n):
        p = probs[int(s * per_sec):int((s + 1) * per_sec)]
        if p.size:
            mean[s], top[s] = p.mean(), p.max()
    return mean, top


def fix_frames() -> None:
    """Repairs a timing fault found in code review on 11 Dec 2026. speech_labels() cut Silero's
    probabilities into seconds 31 at a time, but there are 31.25 a second, so each second's
    speech_prob_mean and speech_prob_max described audio 0.8% earlier than its time: 24 seconds
    early by second 3,000. A speech span's confidence had the same fault. The spans' own start
    and end times come from Silero's regions and were always right.

    For every recording in FULL/list.csv this rewrites, in FULL/parts/speech/:
      <file>.frames.csv  speech_prob_mean and speech_prob_max, from the saved 32 ms probabilities
                         (<file>.probs.npz; worked out from the audio and saved if it is missing,
                         and then checked against the old frames with the old cut, to show the
                         audio decodes as it did)
      <file>.spans.csv   each speech span's confidence, uncertain flag and reason; and no pause is
                         marked "cut by the excerpt's edge" any more, because the full run reads
                         whole recordings (the same review)
    The files as they were are kept beside them as <file>.frames.v1.csv and <file>.spans.v1.csv;
    a recording that has both is skipped. Writes FULL/fix-frames.csv (per recording: the share of
    seconds whose speech/no-speech side at 0.5 changed) and FULL/fix-frames.done. After it:
    noise.py --collect, events.py --collect, quality.py --collect, master_tables.py --join."""
    parts = FULL / "parts" / "speech"
    todo = pd.read_csv(FULL / "list.csv", dtype={"recording": str})
    report = []
    for i, job in enumerate(todo.to_dict("records"), 1):
        stem = parts / job["file"]
        frames_file, spans_file = Path(f"{stem}.frames.csv"), Path(f"{stem}.spans.csv")
        old_frames, old_spans = Path(f"{stem}.frames.v1.csv"), Path(f"{stem}.spans.v1.csv")
        if old_frames.exists() and old_spans.exists():
            continue
        frames = pd.read_csv(old_frames if old_frames.exists() else frames_file, dtype={"recording": str})
        spans = pd.read_csv(old_spans if old_spans.exists() else spans_file, dtype={"recording": str})
        npz = Path(f"{stem}.probs.npz")
        if npz.exists():
            probs = np.load(npz)["prob"].astype("float32")
        else:
            probs = speech_probs(speech.load_audio(Path(job["audio"])))
            tmp = Path(f"{stem}.probs.tmp.npz")
            np.savez_compressed(tmp, prob=probs.astype("float16"), hop_s=np.float32(0.032))
            tmp.replace(npz)
        was = frames["speech_prob_mean"].to_numpy(float)
        legacy, _ = second_values(probs, len(frames), LEGACY_PER_SEC)
        worst = float(np.nanmax(np.abs(legacy.round(3) - was)))
        if worst > 0.0015:
            raise SystemExit(f"{job['recording']}: probabilities differ from the old frames by {worst:.4f}")
        mean, top = second_values(probs, len(frames), PER_SEC)
        frames["speech_prob_mean"], frames["speech_prob_max"] = mean.round(3), top.round(3)
        start = float(job.get("excerpt_start", 0.0) or 0.0)
        for j in spans.index:
            if spans.at[j, "family"] == "speech":
                a, b = spans.at[j, "start"] - start, spans.at[j, "end"] - start
                conf = float(probs[int(a * PER_SEC):max(int(a * PER_SEC) + 1, int(b * PER_SEC))].mean())
                spans.at[j, "confidence"] = round(conf, 3)
                spans.at[j, "uncertain"] = conf < 0.7
                spans.at[j, "reason"] = f"Silero mean probability {conf:.2f} (threshold 0.5)"
            elif spans.at[j, "family"] == "pause":
                reason = str(spans.at[j, "reason"]).replace("; cut by the excerpt's edge, so it may be longer", "")
                spans.at[j, "reason"] = reason
                spans.at[j, "uncertain"] = str(spans.at[j, "label"]).endswith("(not quiet)")
        both = ~np.isnan(was) & ~np.isnan(mean)
        report.append({"corpus": job["corpus"], "recording": job["recording"], "seconds": int(both.sum()),
                       "side_changed": int(((was >= 0.5) != (mean >= 0.5))[both].sum()),
                       "largest_difference_old_cut": round(worst, 4)})
        if not old_frames.exists():
            frames_file.replace(old_frames)
        if not old_spans.exists():
            spans_file.replace(old_spans)
        frames.to_csv(frames_file, index=False)
        spans.to_csv(spans_file, index=False)
        print(f"{i}/{len(todo)} {job['corpus']} {job['recording']} "
              f"{report[-1]['side_changed']}/{report[-1]['seconds']} seconds changed side", flush=True)
    out = FULL / "fix-frames.csv"
    if report:
        table = pd.DataFrame(report)
        if out.exists():
            table = pd.concat([pd.read_csv(out, dtype={"recording": str}), table])
        table.to_csv(out, index=False)
    (FULL / "fix-frames.done").write_text("done\n")
    if out.exists():
        t = pd.read_csv(out)
        g = t.groupby("corpus")[["seconds", "side_changed"]].sum()
        print((100 * g.side_changed / g.seconds).round(1).to_string(), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--redo", action="store_true", help="cut the audio again")
    parser.add_argument("--full", action="store_true",
                        help="every recording, whole, to D:/scotus-corpus/experiments/audio-conditions/full")
    parser.add_argument("--full-probs", action="store_true",
                        help="after --full: save Silero's probability for every 32 ms of every recording")
    parser.add_argument("--fix-frames", action="store_true",
                        help="repair the per-second speech values' timing (11 Dec 2026); see fix_frames")
    args = parser.parse_args()
    if args.fix_frames:
        fix_frames()
        return
    if args.full_probs:
        full_probs()
        return
    if args.full:
        full_run()
        return
    OUT.mkdir(parents=True, exist_ok=True)
    rows, frames, spans = [], [], []
    for job in pick():
        print(f"{job['corpus']:<10} {job['docket']:<28} {job['why']}", flush=True)
        row, f, s = label(job, args.redo)
        rows.append(row), frames.append(f), spans.append(s)
    pd.DataFrame(rows).to_csv(OUT / "sample.csv", index=False)
    pd.concat(frames).to_csv(OUT / "frames-speech.csv", index=False)
    pd.concat(spans).to_csv(OUT / "spans-speech.csv", index=False)
    print(f"{len(rows)} excerpts; wrote {OUT}")


if __name__ == "__main__":
    main()
