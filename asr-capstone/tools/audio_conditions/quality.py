"""Audio-condition labels, speech quality: how clean and how understandable is the speech?

The question: in each 10-second stretch of a recording, how good does the speech sound? A
stretch that sounds noisy, muffled or distorted is one where an engine may struggle, so later
analyses line these scores up against the engines' errors. The scores come from the AUDIO
ONLY, with no clean reference recording (see findings/audio-conditions/README.md).

Two tools, both "no-reference" estimators (a neural network guesses the score a listening
test or a reference-based measure would give):
  - DNSMOS P.835 (Microsoft, Reddy et al. 2022), through torchmetrics. Estimated listener
    opinion, 1 (bad) to 5 (excellent), of the speech signal (SIG), the background (BAK) and
    overall (OVRL), plus the older P.808 overall score. It works on 9.01-second pieces. It
    was built to judge noise suppressors on wide-band (16 kHz) audio and is untested on
    narrowband or telephone audio, so a low score on a call is not by itself "noisy".
  - TorchAudio's SQUIM objective model (Kumar et al. 2023; weights CC BY 4.0). Estimates of
    STOI (intelligibility, 0 to 1), PESQ (quality, about 1 to 4.5) and SI-SDR (how far the
    speech stands above noise and distortion, in dB). SQUIM's "subjective" model is NOT used:
    its weights are non-commercial and it needs a clean reference.

The audio is cut into back-to-back 10-second windows of the excerpt's 16 kHz WAV. A last
piece shorter than 10 s is skipped, so that every score covers the same length of audio
(torchmetrics' DNSMOS scores the first 9.01 s of a window: one piece in a 10-second window,
and also one in a 9.5-second one). Both tools were trained on speech, so in the pilot a window
with under 3 s of speech (Silero's speech spans, spans-speech.csv) is scored but marked
uncertain; the full run's --collect leaves windows with under 5 s out of the label (below).

What it writes, to findings/audio-conditions/pilot/:
  frames-quality.csv  one row per WINDOW, not per second: recording, second (the window's
                      start, seconds from the start of the recording), window_s,
                      speech_s (Silero speech inside the window), dnsmos_p808, dnsmos_sig,
                      dnsmos_bak, dnsmos_ovrl, squim_stoi, squim_pesq, squim_si_sdr.
  spans-quality.csv   runs of back-to-back windows labelled "poor quality" (see THRESHOLDS),
                      value = mean DNSMOS OVRL, with the other scores in the reason.

How to run (from asr-capstone/, in the `tagging` environment, never the project's .venv):
    D:\\audio-labels-env\\venvs\\tagging\\Scripts\\python.exe tools/audio_conditions/quality.py
    ... quality.py --cpu        # never use the graphics card
    ... quality.py --full       # the full run: DNSMOS only, processor only (see below)
    ... quality.py --full --limit 2   # the same, but stop after two recordings (a test)
    ... quality.py --collect    # once the full run is done: join its parts

The full run (--full, added 9 Dec 2026; Noah approved processor work on all four data sets,
not card work, so it runs DNSMOS only and never touches the graphics card):
  - reads D:/scotus-corpus/experiments/audio-conditions/full/list.csv (every recording;
    times are seconds from the start of the recording) and each recording's whole 16 kHz
    copy, audio/<file>_16k.wav, which prepare.py --full writes one at a time;
  - scores a recording once its WAV and its Silero speech spans (parts/speech/<file>.spans.csv)
    exist and its own part does not; reads the WAV 10 minutes at a time, so memory does not
    grow with the length of the recording;
  - writes parts/quality/<file>.frames.csv (the columns of frames-quality.csv without SQUIM's)
    under a temporary name and then renames it, so a part that exists is complete and the
    run can be stopped and started again;
  - when a pass finds nothing to do, waits 60 s and looks again, and stops once
    prepare.done exists and nothing more can be done;
  - limits onnxruntime and numpy to 6 threads (the processor is shared with other jobs);
  - logs one line a recording (pipe it to full/quality.log); a recording that fails is
    logged and skipped, and is tried again the next time the run is started.

SQUIM's full run (--full-squim, added the same day when Noah approved the card work) is
separate, so it never collides with the DNSMOS run:
    ... quality.py --full-squim [--limit 1]
  - the same list, the same waiting and stopping rule and the same 10-second windows of the
    16 kHz copy, read 10 minutes at a time; SQUIM on the card in batches of 6 windows;
  - writes parts/squim/<file>.frames.csv (recording, second, window_s, squim_stoi,
    squim_pesq, squim_si_sdr), through a temporary name and a rename;
  - shares the card with other tool families: no gpu.lock, but before each recording it waits
    until nvidia-smi shows at least 3 GB free, and retries a recording a minute later if the
    card runs out of memory; 2 processor threads; TF32 off; one log line a recording.

--collect [--limit N] [--out FOLDER] joins the parts (list order; --limit takes the first N
DNSMOS parts) into frames-quality.csv.gz and writes spans-quality.csv.gz, in full/ or --out.
The full run's "poor quality" rule (revised 9 Dec after a best-practice check):
  - a window is poor when DNSMOS OVRL < 2.5, or, where the recording has a SQUIM part, when
    SQUIM STOI < 0.8;
  - windows with under 5 s of Silero speech are left out entirely (both tools are meant for
    speech), and a label needs 2 or more back-to-back poor windows;
  - a label is certain only when SQUIM was run and both tools agree in every window of it,
    and no window overlaps narrowband audio (the voice family's "narrowband" spans, or a
    recording band of 4 kHz or less) or "not English" (the language family's spans);
    otherwise it is uncertain and the reason says why (e.g. "SQUIM has not been run").

DNSMOS runs on the processor (onnxruntime). In the pilot, SQUIM uses the card only if nvidia-smi
reports at least 3 GB free and only while this script holds D:/audio-labels-env/gpu.lock.
The model files download on first use, into D:/audio-labels-env/models/ (dnsmos/ and
torch-hub/), not the home folder; URLs are in pilot/versions/models.txt.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import time
from pathlib import Path

import numpy as np
import pandas as pd
import soundfile as sf

CAPSTONE = Path(__file__).resolve().parents[2]
OUT = CAPSTONE / "findings" / "audio-conditions" / "pilot"
AUDIO = Path("D:/scotus-corpus/experiments/audio-conditions/pilot/audio")
GPU_LOCK = Path("D:/audio-labels-env/gpu.lock")
FAMILY = "quality"
RATE = 16000
WINDOW_S = 10.0
MIN_WINDOW_S = 10.0      # whole windows only, so every score covers 10 s (see the docstring)
MIN_SPEECH_S = 3.0       # less speech than this in a window: scores are not trusted
BATCH = 6                # windows given to SQUIM at once
MODELS = Path("D:/audio-labels-env/models")
FULL = Path(os.environ.get("AUDIO_CONDITIONS_DIR",
                           "D:/scotus-corpus/experiments/audio-conditions/full"))
THREADS = 6              # full run: onnxruntime and numpy threads
BLOCK_WINDOWS = 60       # full run: windows read from the WAV at a time (10 minutes)
SQUIM_THREADS = 2        # --full-squim: processor threads (the processor is shared)
NEED_MB = 3072           # --full-squim: free card memory needed before each recording
SQUIM_COLUMNS = ["squim_stoi", "squim_pesq", "squim_si_sdr"]
FULL_MIN_SPEECH_S = 5.0  # --collect: windows with less Silero speech are not labelled
FULL_MIN_RUN = 2         # --collect: back-to-back poor windows needed for a label
NARROW_BAND_HZ = 4500.0  # --collect: a recording band at or under this is narrowband (voice.py's and noise.py's cut;
                         # 4000 until 11 Dec 2026)
DNSMOS_COLUMNS = ["dnsmos_p808", "dnsmos_sig", "dnsmos_bak", "dnsmos_ovrl"]
SPAN_COLUMNS = ["recording", "start", "end", "family", "label", "value", "unit", "confidence",
                "uncertain", "reason", "tool"]

#: Thresholds for "poor quality".
#: DNSMOS OVRL is on the 1-5 opinion scale, where 2 is "poor" and 3 "fair"; under 2.5 is
#: closer to poor than fair, and about where the DNS Challenge's unprocessed noisy test clips
#: sit. SQUIM STOI under 0.8 is where measured intelligibility of noisy speech starts to fall
#: off. A window is labelled when either is crossed; it is marked uncertain unless BOTH tools
#: agree (or when it holds under 3 s of speech).
OVRL_BELOW = 2.5
STOI_BELOW = 0.8
TOOL = "DNSMOS P.835 (torchmetrics, ONNX) + TorchAudio SQUIM_OBJECTIVE, 10 s windows"


# ---------------------------------------------------------------- the graphics card
def free_gpu_mb() -> int:
    """Free memory on the first NVIDIA card, in MB (0 if there is no card)."""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.free",
                              "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=30, check=True)
        return int(out.stdout.strip().splitlines()[0])
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        return 0


def take_gpu_lock(wait_s: int = 1200) -> bool:
    """Create the shared lock file; wait for another family to finish. False on time-out."""
    deadline = time.time() + wait_s
    while time.time() < deadline:
        try:
            with open(GPU_LOCK, "x") as f:
                f.write(FAMILY)
            return True
        except FileExistsError:
            time.sleep(10)
    return False


# ---------------------------------------------------------------- scoring
def windows(audio: np.ndarray) -> list[tuple[float, np.ndarray]]:
    """Back-to-back WINDOW_S pieces (start in seconds within the excerpt, samples)."""
    step = int(WINDOW_S * RATE)
    out = []
    for a in range(0, len(audio), step):
        piece = audio[a:a + step]
        if len(piece) >= MIN_WINDOW_S * RATE:
            out.append((a / RATE, piece))
    return out


def dnsmos(pieces: list[np.ndarray], threads: int | None = None) -> np.ndarray:
    """(windows, 4): P.808, SIG, BAK, OVRL, on the processor, 20 windows at a time.

    threads: onnxruntime's thread count (None: its own choice, as in the pilot)."""
    import torch  # noqa: PLC0415
    from torchmetrics.functional.audio import dnsmos as dm  # noqa: PLC0415
    dm.DNSMOS_DIR = str(MODELS / "dnsmos")   # keep the ONNX files out of the home folder
    rows = []
    for i in range(0, len(pieces), 20):
        x = torch.from_numpy(np.stack(pieces[i:i + 20]).astype("float32"))
        rows.append(dm.deep_noise_suppression_mean_opinion_score(
            x, fs=RATE, personalized=False, device="cpu", num_threads=threads).numpy())
    return np.vstack(rows)


def squim(model, pieces: list[np.ndarray], device: str) -> np.ndarray:
    """(windows, 3): STOI, PESQ, SI-SDR estimates."""
    import torch  # noqa: PLC0415
    rows = []
    with torch.no_grad():
        for i in range(0, len(pieces), BATCH):
            batch = pieces[i:i + BATCH]
            n = max(len(p) for p in batch)
            x = np.stack([np.pad(p, (0, n - len(p))) for p in batch]).astype("float32")
            stoi, pesq, sisdr = model(torch.from_numpy(x).to(device))
            rows.append(torch.stack([stoi, pesq, sisdr], dim=1).float().cpu().numpy())
    return np.vstack(rows)


def speech_inside(spans: pd.DataFrame, a: float, b: float) -> float:
    """Seconds of Silero speech between a and b (recording time)."""
    lo = np.clip(spans["start"].to_numpy(), a, b)
    hi = np.clip(spans["end"].to_numpy(), a, b)
    return float((hi - lo).sum())


def label_windows(frames: pd.DataFrame) -> list[dict]:
    """Back-to-back poor-quality windows, merged when their certainty is the same."""
    rows = []
    for rec, f in frames.groupby("recording", sort=False):
        f = f.sort_values("second")
        flagged = []
        for w in f.itertuples():
            low_ovrl = w.dnsmos_ovrl < OVRL_BELOW
            low_stoi = w.squim_stoi < STOI_BELOW
            if not (low_ovrl or low_stoi):
                flagged.append(None)
                continue
            why = []
            if not (low_ovrl and low_stoi):
                why.append("only " + ("DNSMOS" if low_ovrl else "SQUIM") + " says so")
            if w.speech_s < MIN_SPEECH_S:
                why.append(f"under {MIN_SPEECH_S:.0f} s of speech")
            flagged.append((w, tuple(why)))
        i = 0
        while i < len(flagged):
            if flagged[i] is None:
                i += 1
                continue
            j, why = i, flagged[i][1]
            group = []
            while (j < len(flagged) and flagged[j] is not None and flagged[j][1] == why
                   and (not group or abs(flagged[j][0].second - group[-1].second
                                         - WINDOW_S) < 0.5)):
                group.append(flagged[j][0])
                j += 1
            g = pd.DataFrame(group)
            reason = (f"{len(g)} window(s) of 10 s: DNSMOS OVRL {g.dnsmos_ovrl.mean():.2f} "
                      f"(SIG {g.dnsmos_sig.mean():.2f}, BAK {g.dnsmos_bak.mean():.2f}; "
                      f"poor under {OVRL_BELOW}), SQUIM STOI {g.squim_stoi.mean():.2f} "
                      f"(poor under {STOI_BELOW}), PESQ {g.squim_pesq.mean():.2f}, SI-SDR "
                      f"{g.squim_si_sdr.mean():.1f} dB; speech {g.speech_s.sum():.0f} of "
                      f"{g.window_s.sum():.0f} s")
            if why:
                reason += "; uncertain: " + ", ".join(why)
            reason += ("; DNSMOS is untested on narrowband or telephone audio, so "
                       "a low DNSMOS score alone is not proof of noise")
            both = sum((r.dnsmos_ovrl < OVRL_BELOW) and (r.squim_stoi < STOI_BELOW)
                       for r in group)
            rows.append(dict(recording=rec, start=round(group[0].second, 2),
                             end=round(group[-1].second + group[-1].window_s, 2),
                             family="quality", label="poor quality",
                             value=round(float(g.dnsmos_ovrl.mean()), 2),
                             unit="DNSMOS OVRL (1-5)", confidence=round(both / len(g), 2),
                             uncertain=bool(why), reason=reason, tool=TOOL))
            i = j
    return rows


# ---------------------------------------------------------------- the full run (DNSMOS only)
def score_recording(row, speech_spans: pd.DataFrame | None) -> pd.DataFrame:
    """DNSMOS for every whole 10-second window of one recording, read BLOCK_WINDOWS at a time."""
    step = int(WINDOW_S * RATE)
    rows, scores = [], []
    with sf.SoundFile(FULL / "audio" / f"{row.file}_16k.wav") as f:
        assert f.samplerate == RATE, f.samplerate
        offset = 0
        while True:
            block = f.read(step * BLOCK_WINDOWS, dtype="float32", always_2d=True).mean(axis=1)
            if len(block) < step:
                break
            pieces = [block[a:a + step] for a in range(0, len(block) - step + 1, step)]
            for k, piece in enumerate(pieces):
                start = round(float(row.excerpt_start) + (offset + k * step) / RATE, 1)
                speech_s = (None if speech_spans is None else
                            round(speech_inside(speech_spans, start, start + WINDOW_S), 1))
                rows.append(dict(recording=row.recording, second=start, window_s=WINDOW_S,
                                 speech_s=speech_s))
            scores.append(dnsmos(pieces, threads=THREADS))
            offset += len(block)
            if len(block) < step * BLOCK_WINDOWS:
                break
    frames = pd.DataFrame(rows, columns=["recording", "second", "window_s", "speech_s"])
    d = np.vstack(scores) if scores else np.zeros((0, 4))
    for k, name in enumerate(DNSMOS_COLUMNS):
        frames[name] = d[:, k].round(3)
    return frames


def full_run(limit: int | None) -> None:
    """Score every recording of full/list.csv as its audio appears (see the docstring)."""
    os.environ["CUDA_VISIBLE_DEVICES"] = ""      # processor only, whatever torch would like
    from threadpoolctl import threadpool_limits  # noqa: PLC0415
    threadpool_limits(THREADS)
    import torch  # noqa: PLC0415
    torch.set_num_threads(THREADS)
    parts = FULL / "parts" / "quality"
    parts.mkdir(parents=True, exist_ok=True)
    jobs = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
    done_now, audio_s_all, took_all = 0, 0.0, 0.0
    failed: set[str] = set()                         # tried this session and failed: skip
    print(f"{time.strftime('%d %b %H:%M:%S')} quality --full: {len(jobs)} recordings, DNSMOS "
          f"only, processor only, {THREADS} threads", flush=True)
    while True:
        prepared = (FULL / "prepare.done").exists()   # read before the pass, not after
        worked = False
        for row in jobs.itertuples():
            out = parts / f"{row.file}.frames.csv"
            wav = FULL / "audio" / f"{row.file}_16k.wav"
            spans_file = FULL / "parts" / "speech" / f"{row.file}.spans.csv"
            if out.exists() or not wav.exists() or row.file in failed:
                continue
            if not spans_file.exists() and not prepared:
                continue                              # Silero's labels are still to come
            if spans_file.exists():
                sp = pd.read_csv(spans_file, dtype={"recording": str})
                sp = sp[sp["family"] == "speech"]
            else:
                sp = None                             # no labels at all: speech_s left empty
            t = time.time()
            try:
                frames = score_recording(row, sp)
            except Exception as err:  # noqa: BLE001 - log it, go on with the others
                failed.add(row.file)
                print(f"{time.strftime('%d %b %H:%M:%S')} FAILED {row.recording}: "
                      f"{type(err).__name__}: {err}", flush=True)
                continue
            took = time.time() - t
            tmp = parts / f"{row.file}.frames.tmp.csv"
            frames.to_csv(tmp, index=False)
            os.replace(tmp, out)
            audio_s = len(frames) * WINDOW_S
            done_now += 1
            audio_s_all += audio_s
            took_all += took
            worked = True
            print(f"{time.strftime('%d %b %H:%M:%S')} {row.corpus:<10} {row.recording:<28} "
                  f"{audio_s / 60:5.0f} min in {took:5.0f} s ({took / max(audio_s, 1) * 3600:4.0f}"
                  f" s an audio hour; run so far {took_all / max(audio_s_all, 1) * 3600:4.0f})"
                  + ("" if sp is not None else "; no Silero spans, speech_s empty"), flush=True)
            if limit is not None and done_now >= limit:
                print(f"stopped after --limit {limit}", flush=True)
                return
        if worked:
            continue
        have = sum((parts / f"{f}.frames.csv").exists() for f in jobs["file"])
        if prepared:
            missing = [f for f in jobs["file"] if not (parts / f"{f}.frames.csv").exists()]
            print(f"{time.strftime('%d %b %H:%M:%S')} prepare.done is there and nothing is left "
                  f"to do: {have} of {len(jobs)} recordings have a part"
                  + (f"; none for {len(missing)}: {', '.join(missing[:20])}" if missing
                     else "") + (f"; {len(failed)} failed" if failed else ""), flush=True)
            return
        time.sleep(60)


def overlap_count(windows: pd.DataFrame, spans: pd.DataFrame) -> int:
    """How many of the 10-second windows overlap any of the spans."""
    if spans is None or not len(spans):
        return 0
    a, b = spans["start"].to_numpy(), spans["end"].to_numpy()
    return int(sum(((a < w + WINDOW_S) & (b > w)).any() for w in windows["second"]))


def collected_spans(family: str, full: Path) -> dict | None:
    """Another family's collected spans, by recording, or None if it has not been collected.
    voice.py and language.py settle their labels at their own collect step (narrowband is decided
    there, and language's pilot-rule spans are replaced), and voice's current parts are named
    <file>.v2.spans.csv, so the per-file parts are the wrong thing to read in the full run. Until
    11 Dec 2026 this read the parts: stale version-1 voice parts, and "not English" spans by the
    replaced rule (code review; noise.py was fixed for the same thing on 10 Dec)."""
    path = full / f"spans-{family}.csv.gz"
    if not path.exists():
        return None
    table = pd.read_csv(path, dtype={"recording": str}, low_memory=False)
    return dict(tuple(table.groupby("recording")))


def other_family_spans(family: str, f: str, full: Path, collected: dict | None = None,
                       recording: str | None = None) -> pd.DataFrame | None:
    """Another family's spans for one recording: from its collected file when there is one (a
    recording with no span there gets an empty table), else from its part (the pilot)."""
    if collected is not None:
        return collected.get(recording, pd.DataFrame(columns=["start", "end", "label", "value"]))
    path = full / "parts" / family / f"{f}.spans.csv"
    return pd.read_csv(path, dtype={"recording": str}) if path.exists() else None


def full_quality_spans(d: pd.DataFrame, has_squim: bool, voice: pd.DataFrame | None,
                       language: pd.DataFrame | None) -> pd.DataFrame:
    """The full run's "poor quality" spans for one recording (rule in the docstring)."""
    rows = []
    narrow = voice[voice["label"] == "narrowband"] if voice is not None else None
    band = voice[voice["label"] == "recording band"] if voice is not None else None
    whole_narrow = band is not None and len(band) and float(band["value"].iloc[0]) <= \
        NARROW_BAND_HZ
    other_lang = language[language["label"] == "not English"] if language is not None else None
    tool = ("DNSMOS P.835 (torchmetrics, ONNX) + TorchAudio SQUIM_OBJECTIVE, 10 s windows"
            if has_squim else "DNSMOS P.835 (torchmetrics, ONNX), 10 s windows; SQUIM not run")
    poor = []
    for w in d.sort_values("second").itertuples():
        low = w.dnsmos_ovrl < OVRL_BELOW or (has_squim and w.squim_stoi < STOI_BELOW)
        enough = pd.isna(w.speech_s) or w.speech_s >= FULL_MIN_SPEECH_S
        poor.append(w if low and enough else None)
    i = 0
    while i < len(poor):
        if poor[i] is None:
            i += 1
            continue
        group = [poor[i]]
        i += 1
        while (i < len(poor) and poor[i] is not None
               and abs(poor[i].second - group[-1].second - WINDOW_S) < 0.5):
            group.append(poor[i])
            i += 1
        if len(group) < FULL_MIN_RUN:
            continue
        g = pd.DataFrame(group)
        n = len(g)
        reason = (f"{n} windows of 10 s: DNSMOS OVRL {g.dnsmos_ovrl.mean():.2f} "
                  f"(SIG {g.dnsmos_sig.mean():.2f}, BAK {g.dnsmos_bak.mean():.2f}; "
                  f"poor under {OVRL_BELOW})")
        why = []
        if has_squim:
            both = int(((g.dnsmos_ovrl < OVRL_BELOW) & (g.squim_stoi < STOI_BELOW)).sum())
            reason += (f", SQUIM STOI {g.squim_stoi.mean():.2f} (poor under {STOI_BELOW}), "
                       f"PESQ {g.squim_pesq.mean():.2f}, SI-SDR {g.squim_si_sdr.mean():.1f} dB")
            if both < n:
                why.append(f"DNSMOS and SQUIM agree in only {both} of {n} windows")
        else:
            why.append("SQUIM has not been run, so DNSMOS alone says so")
        if g["speech_s"].notna().all():
            reason += f"; speech {g.speech_s.sum():.0f} of {g.window_s.sum():.0f} s"
        else:
            why.append("Silero speech unknown")
        if whole_narrow:
            why.append(f"the recording is narrowband (band {float(band['value'].iloc[0]):.0f} "
                       f"Hz, voice family)")
        else:
            k = overlap_count(g, narrow)
            if k:
                why.append(f"narrowband audio in {k} of {n} windows (voice family)")
        k = overlap_count(g, other_lang)
        if k:
            why.append(f"not English in {k} of {n} windows (language family)")
        if why:
            reason += "; uncertain: " + "; ".join(why)
        reason += ("; rule: OVRL < 2.5" + (" or STOI < 0.8" if has_squim else "")
                   + f", windows with {FULL_MIN_SPEECH_S:.0f} s of speech or more, "
                   f"{FULL_MIN_RUN} or more in a row; DNSMOS is untested on narrowband or "
                   "telephone audio, so a low DNSMOS score alone is not proof of noise")
        rows.append(dict(recording=g.recording.iloc[0], start=round(group[0].second, 2),
                         end=round(group[-1].second + group[-1].window_s, 2),
                         family="quality", label="poor quality",
                         value=round(float(g.dnsmos_ovrl.mean()), 2), unit="DNSMOS OVRL (1-5)",
                         confidence=round(both / n, 2) if has_squim else None,
                         uncertain=bool(why), reason=reason, tool=tool))
    return pd.DataFrame(rows, columns=SPAN_COLUMNS)


def now() -> str:
    return time.strftime("%d %b %H:%M:%S")


def wait_for_card(need_mb: int = NEED_MB) -> int:
    """Wait until the card has need_mb free (other tool families share it). Returns MB free."""
    told = False
    while True:
        free = free_gpu_mb()
        if free >= need_mb:
            return free
        if not told:
            print(f"{now()} waiting: only {free} MB free on the card", flush=True)
            told = True
        time.sleep(30)


def squim_recording(model, row) -> pd.DataFrame:
    """SQUIM for every whole 10-second window of one recording, read BLOCK_WINDOWS at a time."""
    step = int(WINDOW_S * RATE)
    rows, scores = [], []
    with sf.SoundFile(FULL / "audio" / f"{row.file}_16k.wav") as f:
        assert f.samplerate == RATE, f.samplerate
        offset = 0
        while True:
            block = f.read(step * BLOCK_WINDOWS, dtype="float32", always_2d=True).mean(axis=1)
            if len(block) < step:
                break
            pieces = [block[a:a + step] for a in range(0, len(block) - step + 1, step)]
            for k in range(len(pieces)):
                rows.append(dict(recording=row.recording, window_s=WINDOW_S,
                                 second=round(float(row.excerpt_start)
                                              + (offset + k * step) / RATE, 1)))
            scores.append(squim(model, pieces, "cuda"))
            offset += len(block)
            if len(block) < step * BLOCK_WINDOWS:
                break
    frames = pd.DataFrame(rows, columns=["recording", "second", "window_s"])
    q = np.vstack(scores) if scores else np.zeros((0, 3))
    for k, name in enumerate(SQUIM_COLUMNS):
        frames[name] = q[:, k].round(3)
    return frames


def full_squim(limit: int | None) -> None:
    """SQUIM on the card for every recording of full/list.csv (see the docstring)."""
    from threadpoolctl import threadpool_limits  # noqa: PLC0415
    threadpool_limits(SQUIM_THREADS)
    import torch  # noqa: PLC0415
    import torchaudio  # noqa: PLC0415
    torch.set_num_threads(SQUIM_THREADS)
    if not torch.cuda.is_available():
        raise SystemExit("no usable NVIDIA card: the SQUIM full run is meant for the card")
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.hub.set_dir(str(MODELS / "torch-hub"))
    model = torchaudio.pipelines.SQUIM_OBJECTIVE.get_model().eval().to("cuda")
    parts = FULL / "parts" / "squim"
    parts.mkdir(parents=True, exist_ok=True)
    jobs = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
    failed: set[str] = set()
    out_of_memory: dict[str, int] = {}
    done_now, audio_all, took_all = 0, 0.0, 0.0
    print(f"{now()} quality --full-squim: {len(jobs)} recordings, SQUIM on "
          f"{torch.cuda.get_device_name(0)}, {SQUIM_THREADS} processor threads", flush=True)
    while True:
        prepared = (FULL / "prepare.done").exists()
        worked, retry = False, False
        for row in jobs.itertuples():
            out = parts / f"{row.file}.frames.csv"
            if out.exists() or row.file in failed:
                continue
            if not (FULL / "audio" / f"{row.file}_16k.wav").exists():
                continue
            free = wait_for_card()
            t = time.time()
            try:
                frames = squim_recording(model, row)
            except torch.cuda.OutOfMemoryError:
                torch.cuda.empty_cache()
                out_of_memory[row.file] = out_of_memory.get(row.file, 0) + 1
                if out_of_memory[row.file] >= 5:   # not for ever (code review, 11 Dec 2026)
                    failed.add(row.file)
                    print(f"{now()} FAILED {row.recording}: out of card memory five times", flush=True)
                    continue
                print(f"{now()} out of card memory on {row.recording} ({free} MB were free); "
                      f"trying again later", flush=True)
                retry = True
                time.sleep(60)
                continue
            except Exception as err:  # noqa: BLE001 - log it, go on with the others
                failed.add(row.file)
                print(f"{now()} FAILED {row.recording}: {type(err).__name__}: {err}", flush=True)
                continue
            took = time.time() - t
            tmp = parts / f"{row.file}.frames.tmp.csv"
            frames.to_csv(tmp, index=False)
            os.replace(tmp, out)
            audio_s = len(frames) * WINDOW_S
            done_now += 1
            audio_all += audio_s
            took_all += took
            worked = True
            print(f"{now()} {row.corpus:<10} {row.recording:<28} {audio_s / 60:5.0f} min in "
                  f"{took:5.0f} s ({took / max(audio_s, 1) * 3600:4.0f} s an audio hour; run so "
                  f"far {took_all / max(audio_all, 1) * 3600:4.0f})", flush=True)
            if limit is not None and done_now >= limit:
                print(f"stopped after --limit {limit}", flush=True)
                return
        if worked or retry:
            continue
        if prepared:
            missing = [f for f in jobs["file"] if not (parts / f"{f}.frames.csv").exists()]
            print(f"{now()} prepare.done is there and nothing is left to do: "
                  f"{len(jobs) - len(missing)} of {len(jobs)} recordings have a part"
                  + (f"; none for {len(missing)}: {', '.join(missing[:20])}" if missing else "")
                  + (f"; {len(failed)} failed" if failed else ""), flush=True)
            return
        time.sleep(60)


def collect(limit: int | None = None, out: Path = FULL, full: Path = FULL) -> None:
    """Join the DNSMOS parts (and SQUIM's where they exist) in list order; make the spans."""
    jobs = pd.read_csv(full / "list.csv", dtype={"recording": str, "file": str})
    dn_parts, sq_parts = full / "parts" / "quality", full / "parts" / "squim"
    have = [f for f in jobs["file"] if (dn_parts / f"{f}.frames.csv").exists()]
    if limit is not None:
        have = have[:limit]
    frames, spans, with_squim = [], [], 0
    voice_all, language_all = collected_spans("voice", full), collected_spans("language", full)
    recording_of = dict(zip(jobs["file"], jobs["recording"]))
    print(f"voice spans: {'collected file' if voice_all is not None else 'parts'}; language spans: "
          f"{'collected file' if language_all is not None else 'parts'}", flush=True)
    for f in have:
        d = pd.read_csv(dn_parts / f"{f}.frames.csv", dtype={"recording": str})
        sq_file = sq_parts / f"{f}.frames.csv"
        if sq_file.exists():
            q = pd.read_csv(sq_file, dtype={"recording": str}).drop(columns="window_s")
            d = d.merge(q, on=["recording", "second"], how="left")
        else:
            for name in SQUIM_COLUMNS:
                d[name] = np.nan
        has_squim = bool(len(d)) and bool(d[SQUIM_COLUMNS].notna().all().all())
        with_squim += has_squim
        spans.append(full_quality_spans(
            d, has_squim, other_family_spans("voice", f, full, voice_all, recording_of[f]),
            other_family_spans("language", f, full, language_all, recording_of[f])))
        frames.append(d)
    out.mkdir(parents=True, exist_ok=True)
    frames = pd.concat(frames, ignore_index=True)
    frames.to_csv(out / "frames-quality.csv.gz", index=False)
    spans = pd.concat(spans, ignore_index=True)
    spans.to_csv(out / "spans-quality.csv.gz", index=False)
    print(f"{len(have)} of {len(jobs)} recordings ({with_squim} with SQUIM), {len(frames)} "
          f"windows, {len(spans)} spans ({int((~spans['uncertain'].astype(bool)).sum())} "
          f"certain); wrote {out}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--cpu", action="store_true", help="never use the graphics card")
    parser.add_argument("--full", action="store_true",
                        help="the full run: DNSMOS only, on the processor, part by part")
    parser.add_argument("--full-squim", action="store_true",
                        help="the full run of SQUIM, on the card, part by part")
    parser.add_argument("--limit", type=int, default=None,
                        help="--full / --full-squim: stop after N recordings; "
                             "--collect: take the first N parts")
    parser.add_argument("--collect", action="store_true",
                        help="join the full run's parts and make the spans")
    parser.add_argument("--out", type=Path, default=FULL, help="--collect: where to write")
    args = parser.parse_args()
    if args.full:
        full_run(args.limit)
        return
    if args.full_squim:
        full_squim(args.limit)
        return
    if args.collect:
        collect(args.limit, args.out)
        return
    import torch  # noqa: PLC0415
    import torchaudio  # noqa: PLC0415

    sample = pd.read_csv(OUT / "sample.csv")
    sp = pd.read_csv(OUT / "spans-speech.csv")
    sp = sp[sp["family"] == "speech"]
    sp["recording"] = sp["recording"].astype(str)

    # Read every window first; DNSMOS (processor) runs before SQUIM, so the card is held only
    # while SQUIM runs.
    meta, pieces = [], []
    for row in sample.itertuples():
        rec = str(row.recording)
        audio, rate = sf.read(AUDIO / f"{row.file}_16k.wav", dtype="float32")
        assert rate == RATE, rate
        if audio.ndim > 1:
            audio = audio.mean(axis=1)
        rec_spans = sp[sp["recording"] == rec]
        for a, piece in windows(audio):
            start = round(row.excerpt_start + a, 1)
            meta.append(dict(recording=rec, second=start, window_s=round(len(piece) / RATE, 2),
                             speech_s=round(speech_inside(rec_spans, start,
                                                          start + len(piece) / RATE), 1)))
            pieces.append(piece)
    audio_h = sum(len(p) for p in pieces) / RATE / 3600

    t = time.time()
    d = dnsmos(pieces)
    t_dnsmos = time.time() - t
    print(f"DNSMOS: {len(pieces)} windows in {t_dnsmos:.0f} s on the processor", flush=True)

    # Load (and on first use download) SQUIM before taking the card, so the lock is not held
    # while waiting on the network.
    torch.hub.set_dir(str(MODELS / "torch-hub"))   # where SQUIM's weights are kept
    # Full 32-bit arithmetic on the card (PyTorch's TF32 default moved PANNs' answers by up to
    # 0.12 against the processor's; see events.py).
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cuda.matmul.allow_tf32 = False
    model = torchaudio.pipelines.SQUIM_OBJECTIVE.get_model().eval()
    device, locked = "cpu", False
    if not args.cpu and torch.cuda.is_available():
        free = free_gpu_mb()
        if free >= 3072 and take_gpu_lock():
            device, locked = "cuda", True
        print(f"graphics card: {free} MB free; SQUIM on {device}", flush=True)
    try:
        model = model.to(device)
        t = time.time()
        q = squim(model, pieces, device)
        t_squim = time.time() - t
    finally:
        if locked:
            GPU_LOCK.unlink(missing_ok=True)
    print(f"SQUIM: {len(pieces)} windows in {t_squim:.0f} s on {device}", flush=True)

    frames = pd.DataFrame(meta)
    for k, name in enumerate(["dnsmos_p808", "dnsmos_sig", "dnsmos_bak", "dnsmos_ovrl"]):
        frames[name] = d[:, k].round(3)
    for k, name in enumerate(["squim_stoi", "squim_pesq", "squim_si_sdr"]):
        frames[name] = q[:, k].round(3)
    frames.to_csv(OUT / "frames-quality.csv", index=False)
    spans = pd.DataFrame(label_windows(frames),
                         columns=["recording", "start", "end", "family", "label", "value",
                                  "unit", "confidence", "uncertain", "reason", "tool"])
    spans.to_csv(OUT / "spans-quality.csv", index=False)
    print(f"{audio_h:.2f} h of audio. DNSMOS {t_dnsmos / audio_h:.0f} s an hour (processor), "
          f"SQUIM {t_squim / audio_h:.0f} s an hour ({device}); {len(spans)} spans; "
          f"wrote {OUT}")


if __name__ == "__main__":
    main()
