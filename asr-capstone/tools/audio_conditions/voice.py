"""Audio-condition labels, voice and signal family: pitch, loudness, clipping, bandwidth, syllable rate.

The question: what was the voice and the signal like at each moment of the audio? How high
the voice was, how loud, whether the recording clipped, whether it was telephone-band audio,
and how fast the person talked. Made from the AUDIO ONLY - no transcript, engine output or
error rate is read - so lining these up with the engines' errors later is not circular.

The measures, one value a second:
  - pitch: median F0 (Hz) and periodicity over voiced frames inside Silero speech, from penn
    (FCNF0++, MIT), decoded with argmax rather than Viterbi (see pitch()). penn's own audio
    loader is not used; the WAV is read with soundfile.
  - loudness: short-term loudness (LUFS, ITU-R BS.1770 K-weighting, the filters of pyloudnorm)
    of the 3-second window centred on the second, ungated, as EBU R128 defines short-term
    loudness.
  - clipping: the share of samples that sit in runs of 3 or more consecutive samples at
    |x| >= 0.99 of full scale, on the file's own sampling rate. Runs, not single peaks, because
    an MP3 decoder can overshoot full scale on a lone sample without anything being clipped.
  - bandwidth: the frequency below which 99% of the speech's STFT energy lies, and how far
    the energy above 4 kHz sits below the energy under it. Plus, once for the recording, the
    effective upper band from the long-term spectrum, to tell an MP3 encoder's low-pass
    (a cliff at 11-16 kHz) from a real telephone band (a cliff near 3.4-4 kHz).
  - syllable rate: our own simple version of the syllable-nuclei idea of de Jong & Wempe
    (2009): peaks of the intensity curve that stand at least 2 dB above the dips on either
    side, are voiced by penn's periodicity and lie in Silero speech, counted per second of
    speech. Written from the idea, not from the GPL Praat script (and no parselmouth), so it
    is MIT like the rest of the repo. NOT validated against hand counts.

Spans (labels): "clipping", "narrowband", "fast speech" and "slow speech" (the top and bottom
10% of that data set's speech stretches by syllable rate), and one "recording band" span per
excerpt that states the effective upper band and what it looks like. No "high pitch" / "low
pitch" spans: pitch mostly says who is talking (men, women, children), and on telephone-band
audio, which lacks the fundamental below ~300 Hz, a pitch tracker can lock onto the second
harmonic and read an octave high; the per-second values are kept for analyses that want them.

Thresholds in short: clipping = any second with a run of >= 3 samples at >= 0.99 (uncertain
when fewer than 5 runs); narrowband = speech seconds with 99% roll-off <= 4 kHz AND energy
above 4 kHz >= 45 dB down (majority of 5 speech seconds, at least 3 s); fast/slow = above the
90th / below the 10th percentile of that data set's ~5 s speech stretches (a relative cut,
because the counter is unvalidated and its absolute rates differ with the recording chain).

How to run (from asr-capstone/, with the tagging environment, never the project's .venv):
    D:\\audio-labels-env\\venvs\\tagging\\Scripts\\python.exe tools/audio_conditions/voice.py
    ... voice.py --cpu        # never touch the GPU
The GPU is used only if nvidia-smi reports at least 3 GB free, and only while holding
D:/audio-labels-env/gpu.lock (other tool families share the card with an Ollama judge).

Writes findings/audio-conditions/pilot/frames-voice.csv (one row a second) and
spans-voice.csv (one row a labelled stretch), in the shared format of
findings/audio-conditions/README.md, plus voice-timing.csv (seconds of compute per measure).

The full run (9 Dec 2026, Noah approved the processor and card work), every recording whole:
    ...\\python.exe tools/audio_conditions/voice.py --full [--limit N]         # processor
    ...\\python.exe tools/audio_conditions/voice.py --full-pitch [--limit N]   # card, pitch only
    ...\\python.exe tools/audio_conditions/voice.py --collect [--limit N --out DIR]
--full reads D:/scotus-corpus/experiments/audio-conditions/full/ (written by prepare.py --full:
list.csv, audio/<file>_16k.wav, parts/speech/<file>.spans.csv) and the source file at its own
rate (list.csv's `audio` column), in blocks of 10 minutes so memory does not grow with the
recording, on the processor only with at most 4 threads. It waits for recordings prepare.py
has not reached yet and stops once prepare.done exists and every recording has its part.
Per recording it writes parts/voice/<file>.v2.frames.csv, .v2.rates.csv (each ~5 s stretch's
syllable count and rate), .v2.info.csv (recording-level facts) and .v2.spans.csv (recording
band, clipping, narrowband), through a temporary name and spans last, so a part that exists
is complete and the run can be stopped at will. "v2" marks version 2 (9 Dec, after a
best-practice check); parts without it are the first version and are ignored.
How the full run differs from the pilot:
  - Pitch comes from the separate card run, --full-pitch: penn (argmax, as in the pilot) on
    the 16 kHz copies, 10 minutes at a time with 1 s of overlap, inside Silero speech; it
    writes parts/pitch/<file>.frames.csv (second, voiced_s, f0_median_hz, periodicity_median).
    Before each recording it waits for 3 GB free on the card and holds gpu.lock for that
    recording only; a recording that fails on the card is logged FAILED and skipped (no
    processor fallback). Checked: 10-minute vs 1-minute blocks agree within 1 Hz on every
    frame, and per-second medians match the pilot's within 0.05 Hz.
  - Clipping: flat tops instead of "3 samples at >= 0.99" (at 44.1 kHz a natural 150 Hz peak
    stays within 1% of its top for about 13 samples): runs of >= 0.5 ms in which neighbouring
    samples differ by less than half a 16-bit step, at >= half the channel's own peak (so
    clipping at any level counts), per channel before any mixing. Plus an amplitude-histogram
    check per channel (after Aleinik et al. 2014): samples in the top 1% of the channel's range
    against what a fitted tail predicts; natural audio gives about 0.01-1.4, audio clipped on
    purpose 8-55 (pilot excerpts, 9 Dec). MP3 decoding smooths flat tops away, so in the
    Supreme Court and Earnings-22 files only the histogram and the peak triage can see clipping.
  - Loudness: K-weighted per channel and the channel powers summed (ITU-R BS.1770; 44
    Earnings-22 files are stereo, every other source is mono). Besides EBU short-term loudness,
    a speech-only level per second (K-weighted power over Silero speech samples only, a
    P.56-like active level with Silero as the activity detector) and the recording's median
    speech level, so collect can give loudness relative to the recording's own speech.
  - Syllable nuclei: the floor is local (the 99th percentile of intensity over the ~60 s of
    speech around each frame, minus 25 dB), and voicing comes from our own autocorrelation
    check (ac_voiced()), not penn. This is a custom measure: its 0.45 threshold is Praat's
    general voicing default, not de Jong & Wempe's setting (their v3 script uses 0.25 with
    Praat's path search). It lets more peaks through than penn did in the pilot (counts 6-40%
    higher on the pilot excerpts, median 5 s rate 3.6-4.7 a second instead of 3.0-3.8), so
    full-run rates are not comparable with the pilot's. Filled pauses ("um", "uh") count as
    syllables, as in any intensity-peak counter.
  - Bandwidth: the same numbers as the pilot's (checked on the pilot's 16 excerpts).
--collect joins the parts into full/spans-voice.csv.gz, frames-voice.csv.gz, rates-voice.csv.gz
and recordings-voice.csv.gz (one row a recording), and makes the labels that need more than
one recording (see collect()): fast/slow speech, narrowband with each data set's own cut,
octave-error flags on pitch, loudness relative to the recording's speech, and clipping triage.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

os.environ.setdefault("HF_HOME", "D:/audio-labels-env/cache/hf")   # penn's weights go here
if "--full" in sys.argv or "--collect" in sys.argv or "--full-pitch" in sys.argv:
    # The full runs share the processor with other jobs: at most 4 threads, 2 for the pitch run
    # (set before numpy loads).
    for _var in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"]:
        os.environ[_var] = "2" if "--full-pitch" in sys.argv else "4"

import numpy as np
import pandas as pd
import soundfile as sf
from scipy.signal import find_peaks, oaconvolve

CAPSTONE = Path(__file__).resolve().parents[2]
OUT = CAPSTONE / "findings" / "audio-conditions" / "pilot"
AUDIO = Path("D:/scotus-corpus/experiments/audio-conditions/pilot/audio")
LOCK = Path("D:/audio-labels-env/gpu.lock")
FAMILY = "voice"

HOP = 0.01                # seconds between pitch and intensity frames
FMIN, FMAX = 50.0, 550.0  # pitch range searched (Hz): adult and child speech
VOICED = 0.1625           # periodicity above this = voiced (penn README's default voicing threshold)
CLIP_LEVEL = 0.99         # share of full scale
CLIP_RUN = 3              # consecutive samples
NARROW_HZ = 4000.0        # 99% of the energy at or below this = narrowband ...
NARROW_ABOVE4K_DB = -45.0 # ... and the energy above 4 kHz at least this far below the energy under it.
#   Why both: 99% of speech energy lies below 4 kHz in much ordinary wideband speech too (the
#   pilot's CORAAL medians are 1.7-3 kHz), so the roll-off alone cannot tell telephone audio.
#   The energy above 4 kHz does: 15-24 dB below the rest in the pilot's wideband speech, 38 dB
#   in an old tape (CORAAL DCA), 53-99 dB in the three telephone-band calls. -45 sits between.
CLIFF_DB = 30.0           # a drop this steep (within ~0.5 kHz) at the band edge = a filter
DIP_DB = 2.0              # a syllable peak stands this far above the dips on both sides
SILENCE_DB = 25.0         # peaks more than this below the 99th percentile intensity are ignored
STRETCH_S = 5.0           # speech gathered into stretches of about this much speech
MAX_GAP_S = 1.0           # a longer pause ends a stretch
MIN_STRETCH_S = 2.0       # shorter stretches get no rate
FAST_Q, SLOW_Q = 0.90, 0.10
STATS = {"pitch_cpu_excerpts": 0}   # excerpts whose pitch had to run on the processor
GPU_TRIES = 15            # minutes to wait for the shared card before using the processor
#   (penn on the processor runs at about half real time; on the card about 60x real time)


# ---------------------------------------------------------------- GPU, files, speech
def gpu_free_gb() -> float:
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=30).stdout
        return float(out.split()[0]) / 1024
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        return 0.0


@contextmanager
def gpu_lock():
    """Hold D:/audio-labels-env/gpu.lock while using the card; wait while someone else has it."""
    while True:
        try:
            with open(LOCK, "x") as f:
                f.write(FAMILY)
            break
        except FileExistsError:
            time.sleep(5)
    try:
        yield
    finally:
        LOCK.unlink(missing_ok=True)


def speech_mask(spans: pd.DataFrame, start: float, n: int, step: float) -> np.ndarray:
    """True for each of n frames (step seconds apart, from the excerpt's start) inside Silero speech."""
    mask = np.zeros(n, dtype=bool)
    for a, b in zip(spans["start"] - start, spans["end"] - start):
        mask[max(0, int(np.floor(a / step))):max(0, int(np.ceil(b / step)))] = True
    return mask


# ---------------------------------------------------------------- the measures
def pitch(audio16: np.ndarray, use_gpu: bool) -> tuple[np.ndarray, np.ndarray]:
    """penn FCNF0++ pitch (Hz) and periodicity every 10 ms; frame i is centred at (i + 0.5) * HOP
    ('half-hop' padding)."""
    import penn  # noqa: PLC0415
    import torch  # noqa: PLC0415
    x = torch.from_numpy(audio16.astype("float32"))[None]

    def run(gpu):
        # Decoded with "argmax" (penn's argmax plus a local weighted average), not penn's default
        # Viterbi. The Viterbi decoder (the torbi package) has no GPU code for the RTX 5090: it
        # fails without raising, leaves every pitch value NaN, and the error surfaces at the next
        # CUDA call ("no kernel image is available for execution on the device"); on the
        # processor it took over 6 minutes for one 10-minute excerpt. Found 9 Dec 2026. Viterbi
        # mainly smooths octave jumps between frames; per-second medians need that less.
        f0, per = penn.from_audio(x, 16000, hopsize=HOP, fmin=FMIN, fmax=FMAX, batch_size=512,
                                  center="half-hop", decoder="argmax", gpu=gpu)
        return f0.cpu().numpy().ravel(), per.cpu().numpy().ravel()

    # Check the free memory again once the lock is held (at least 3 GB, the rule for this shared
    # card); on any failure wait a minute and try again, then use the processor.
    for attempt in range(GPU_TRIES if use_gpu else 0):
        with gpu_lock():
            if gpu_free_gb() >= 3.0:
                try:
                    return run(0)
                except (RuntimeError, torch.AcceleratorError) as err:
                    print(f"  GPU pitch failed ({str(err)[:60]}); retrying", flush=True)
                finally:
                    torch.cuda.empty_cache()
        time.sleep(60)
    if use_gpu:
        print("  pitch on the processor for this excerpt", flush=True)
        STATS["pitch_cpu_excerpts"] += 1
    return run(None)


def loudness(native: np.ndarray, rate: int, seconds: int) -> np.ndarray:
    """Short-term loudness (LUFS) of the 3 s window centred on each second."""
    import pyloudnorm  # noqa: PLC0415
    meter = pyloudnorm.Meter(rate)
    y = native.astype("float64")
    for filt in meter._filters.values():   # K-weighting: high shelf, then high pass
        y = filt.apply_filter(y)
    csum = np.concatenate([[0.0], np.cumsum(y * y)])
    out = np.full(seconds, np.nan)
    for s in range(seconds):
        a = max(0, int((s + 0.5 - 1.5) * rate))
        b = min(len(y), int((s + 0.5 + 1.5) * rate))
        ms = (csum[b] - csum[a]) / max(1, b - a)
        out[s] = -0.691 + 10 * np.log10(ms) if ms > 0 else -120.0
    return out


def clipping(native: np.ndarray, rate: int, seconds: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Per second: share of samples in clipped runs, number of such runs, and the peak |x|."""
    hot = np.abs(native) >= CLIP_LEVEL
    edges = np.diff(np.concatenate([[0], hot.astype(np.int8), [0]]))
    starts, ends = np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)
    long = (ends - starts) >= CLIP_RUN
    clipped = np.zeros(len(native), dtype=bool)
    for a, b in zip(starts[long], ends[long]):
        clipped[a:b] = True
    share, runs, peak = np.zeros(seconds), np.zeros(seconds, dtype=int), np.zeros(seconds)
    run_sec = (starts[long] // rate).astype(int)
    for s in range(seconds):
        seg = slice(s * rate, (s + 1) * rate)
        share[s] = clipped[seg].mean() if clipped[seg].size else 0.0
        peak[s] = np.abs(native[seg]).max() if native[seg].size else 0.0
    for s in run_sec[run_sec < seconds]:
        runs[s] += 1
    return share, runs, peak


def spectrum(native: np.ndarray, rate: int, spans: pd.DataFrame, start: float, seconds: int):
    """Per second (speech frames only): 99% roll-off (Hz) and energy above 4 kHz vs below (dB).
    Also the long-term spectrum of all speech frames, for the recording's effective band."""
    n_fft = int(2 ** round(np.log2(0.04 * rate)))   # about 40 ms
    hop = n_fft // 2
    n_frames = 1 + (len(native) - n_fft) // hop
    win = np.hanning(n_fft).astype("float32")
    power = np.empty((n_frames, n_fft // 2 + 1), dtype="float32")
    for c in range(0, n_frames, 2000):                 # in chunks, to keep memory small
        idx = np.arange(n_fft)[None, :] + hop * np.arange(c, min(n_frames, c + 2000))[:, None]
        power[c:c + len(idx)] = np.abs(np.fft.rfft(native[idx] * win, axis=1)) ** 2
    freqs = np.fft.rfftfreq(n_fft, 1 / rate)
    centres = (np.arange(n_frames) * hop + n_fft / 2) / rate
    is_speech = speech_mask(spans, start, int(np.ceil(centres[-1] / 0.01)) + 2, 0.01)[(centres / 0.01).astype(int)]
    use = freqs >= 50
    low = (freqs >= 300) & (freqs < 4000)
    high = freqs >= 4000
    roll, above4k = np.full(seconds, np.nan), np.full(seconds, np.nan)
    for s in range(seconds):
        pick = is_speech & (centres >= s) & (centres < s + 1)
        if pick.sum() < 3:
            continue
        p = power[pick].sum(axis=0)
        c = np.cumsum(p[use])
        roll[s] = freqs[use][np.searchsorted(c, 0.99 * c[-1])]
        if high.any():
            above4k[s] = 10 * np.log10((p[high].sum() + 1e-20) / (p[low].sum() + 1e-20))
    ltas = power[is_speech].mean(axis=0) if is_speech.any() else power.mean(axis=0)
    return roll, above4k, freqs, ltas


def recording_band(freqs: np.ndarray, ltas: np.ndarray, rate: int) -> tuple[float, float, str]:
    """The effective upper band of the excerpt's speech: the highest 100 Hz band whose long-term
    level is within 50 dB of the loudest band. Also the steepest drop (dB over 500 Hz) near
    that edge, and a description: a cliff well above 4 kHz looks like an encoder low-pass."""
    bands = np.arange(0, rate / 2, 100.0)
    level = np.array([ltas[(freqs >= b) & (freqs < b + 100)].mean() if ((freqs >= b) & (freqs < b + 100)).any()
                      else np.nan for b in bands])
    db = 10 * np.log10(level + 1e-20)
    top = np.nanmax(db[bands >= 80])
    within = np.flatnonzero((db >= top - 50) & (bands >= 80))
    edge = float(bands[within[-1]] + 100) if within.size else float("nan")
    i = int(edge // 100)
    drop = float(np.nanmax(db[max(0, i - 3):i + 1]) - np.nanmin(db[i:i + 6])) if i < len(db) else 0.0
    nyq = rate / 2
    if edge >= nyq - 300:
        what = f"energy up to the file's limit ({nyq / 1000:.1f} kHz): no low-pass below it"
    elif drop < CLIFF_DB:
        what = (f"no sharp cut: the level fades gradually to 50 dB below the peak by {edge / 1000:.1f} kHz "
                "(microphone or tape roll-off, or the noise floor), not a filter")
    elif edge <= 4500:
        what = f"cliff near {edge / 1000:.1f} kHz: telephone-band audio (or a source sampled at 8 kHz)"
    elif edge <= 8500 and nyq > 9000:
        what = (f"cliff near {edge / 1000:.1f} kHz: wideband-telephone or 16 kHz source, "
                "or a low-bit-rate encoder's low-pass")
    else:
        what = f"cliff near {edge / 1000:.1f} kHz: an encoder's low-pass (MP3), not a telephone band"
    return edge, drop, what


def intensity(audio16: np.ndarray, n: int) -> np.ndarray:
    """Intensity (dB) every 10 ms over a 64 ms Hann window centred on (i + 0.5) * 10 ms, like
    pitch frames (a 64 ms window is what Praat uses with a 50 Hz minimum pitch)."""
    win = np.hanning(1024)
    win /= win.sum()
    padded = np.pad(audio16.astype("float64") ** 2, (512, 512 + 160 * n))
    power = oaconvolve(padded, win, mode="valid")[80::160][:n]
    return 10 * np.log10(power + 1e-12)


def nuclei(db: np.ndarray, periodicity: np.ndarray, in_speech: np.ndarray) -> np.ndarray:
    """Frame indices of syllable nuclei: intensity peaks at least DIP_DB above the dips on
    both sides, no more than SILENCE_DB below the 99th percentile, voiced, inside speech."""
    floor = np.percentile(db[in_speech], 99) - SILENCE_DB if in_speech.any() else np.inf
    peaks, _ = find_peaks(db, prominence=DIP_DB, distance=5)   # at most one per 50 ms
    keep = (db[peaks] >= floor) & (periodicity[peaks] >= VOICED) & in_speech[peaks]
    return peaks[keep]


def stretches(spans: pd.DataFrame) -> list[tuple[float, float, float]]:
    """Group Silero speech spans into stretches of about STRETCH_S seconds of speech, never
    across a pause longer than MAX_GAP_S. Returns (start, end, seconds of speech)."""
    out, cur = [], None
    for a, b in zip(spans["start"], spans["end"]):
        if cur and (a - cur[1] > MAX_GAP_S or cur[2] >= STRETCH_S):
            out.append(tuple(cur))
            cur = None
        cur = [a, b, b - a] if cur is None else [cur[0], b, cur[2] + b - a]
    if cur:
        out.append(tuple(cur))
    return out


# ---------------------------------------------------------------- one excerpt
def measure(row: pd.Series, speech: pd.DataFrame, use_gpu: bool, timing: dict) -> tuple[pd.DataFrame, dict]:
    rec, start = row["recording"], float(row["excerpt_start"])
    spans = speech[(speech["recording"] == rec) & (speech["label"] == "speech")].sort_values("start")
    audio16, sr16 = sf.read(AUDIO / f"{row['file']}_16k.wav", dtype="float32")
    native, rate = sf.read(AUDIO / f"{row['file']}_native.wav", dtype="float32")
    assert sr16 == 16000 and rate == int(row["native_rate"])
    seconds = int(len(audio16) // 16000)

    t = time.perf_counter()
    f0, per = pitch(audio16, use_gpu)
    timing["pitch"] += time.perf_counter() - t
    n = len(f0)
    in_speech = speech_mask(spans, start, n, HOP)
    voiced = in_speech & (per >= VOICED)

    t = time.perf_counter()
    lufs = loudness(native, rate, seconds)
    timing["loudness"] += time.perf_counter() - t
    t = time.perf_counter()
    clip_share, clip_runs, peak = clipping(native, rate, seconds)
    timing["clipping"] += time.perf_counter() - t
    t = time.perf_counter()
    roll, above4k, freqs, ltas = spectrum(native, rate, spans, start, seconds)
    edge, drop, what = recording_band(freqs, ltas, rate)
    timing["bandwidth"] += time.perf_counter() - t
    t = time.perf_counter()
    db = intensity(audio16, n)
    peaks = nuclei(db, per, in_speech)
    timing["syllables"] += time.perf_counter() - t

    frame_sec = (np.arange(n) * HOP).astype(int)
    peak_sec = (peaks * HOP).astype(int)
    rows = []
    for s in range(seconds):
        here = frame_sec == s
        v = voiced & here
        sp = in_speech & here
        win_lo, win_hi = max(0, s - 2), s + 3              # 5 s window centred on the second
        sp_win = (in_speech & (frame_sec >= win_lo) & (frame_sec < win_hi)).sum() * HOP
        syl_win = ((peak_sec >= win_lo) & (peak_sec < win_hi)).sum()
        rows.append({
            "recording": rec, "second": round(start + s, 1),
            "speech_s": round(sp.sum() * HOP, 2),
            "voiced_s": round(v.sum() * HOP, 2),
            "f0_median_hz": round(float(np.median(f0[v])), 1) if v.sum() >= 5 else None,
            "periodicity_median": round(float(np.median(per[v])), 3) if v.sum() >= 5 else None,
            "loudness_lufs": round(float(lufs[s]), 1),
            "peak_abs": round(float(peak[s]), 4),
            "clipped_share": round(float(clip_share[s]), 5),
            "clip_runs": int(clip_runs[s]),
            "rolloff99_hz": None if np.isnan(roll[s]) else round(float(roll[s])),
            "above4k_db": None if np.isnan(above4k[s]) else round(float(above4k[s]), 1),
            "recording_band_hz": round(edge),
            "syllables": int((peak_sec == s).sum()),
            "syllable_rate_5s": round(syl_win / sp_win, 2) if sp_win >= 1.5 else None,
        })
    frames = pd.DataFrame(rows)

    rates = []
    for a, b, sp_s in stretches(spans):
        if sp_s < MIN_STRETCH_S:
            continue
        k = int(((peaks * HOP + start >= a) & (peaks * HOP + start < b)).sum())
        rates.append((a, b, sp_s, k, k / sp_s))
    extra = {"edge": edge, "drop": drop, "what": what, "rates": rates, "seconds": seconds,
             "f0_voiced": f0[voiced], "rate": rate}
    return frames, extra


# ---------------------------------------------------------------- spans
def merge_seconds(frames: pd.DataFrame, flag: pd.Series, max_gap: float, min_len: float,
                  consecutive: bool = False):
    """Join flagged seconds into stretches, bridging gaps up to max_gap seconds. With
    consecutive=True a stretch also ends at any unflagged row of `frames` (used when frames
    holds only the seconds that were judged, e.g. speech seconds)."""
    out, prev_flagged = [], False
    for s, fl in zip(frames["second"].to_numpy(), flag.to_numpy()):
        if fl:
            if out and s - out[-1][1] <= max_gap and (prev_flagged or not consecutive):
                out[-1][1] = s + 1
            else:
                out.append([s, s + 1])
        prev_flagged = bool(fl)
    return [(a, b) for a, b in out if b - a >= min_len]


TOOL_SIG = "own numpy code (tools/audio_conditions/voice.py)"


def rate_thresholds(rates: np.ndarray) -> tuple[float, float, float, int]:
    """(slow cut, fast cut, median, number of stretches) for one data set's stretch rates."""
    return np.quantile(rates, SLOW_Q), np.quantile(rates, FAST_Q), np.median(rates), len(rates)


def make_spans(sample: pd.DataFrame, frames: pd.DataFrame, extras: dict) -> pd.DataFrame:
    spans = []
    add = adder(spans)

    # Fast / slow speech: thresholds from each data set's own stretches.
    thresholds = {}
    for corpus, group in sample.groupby("corpus"):
        r = np.array([x[4] for rec in group["recording"] for x in extras[rec]["rates"]])
        thresholds[corpus] = rate_thresholds(r)

    for _, row in sample.iterrows():
        rec, corpus = row["recording"], row["corpus"]
        f = frames[frames["recording"] == rec]
        ex = extras[rec]
        signal_spans(add, rec, row["excerpt_start"], f, ex)
        rate_spans(add, rec, corpus, ex["rates"], thresholds[corpus], "penn FCNF0++ periodicity + " + TOOL_SIG)
    return pd.DataFrame(spans), thresholds


def adder(spans: list):
    """A small helper that appends one span (the shared format) to the list `spans`."""
    def add(rec, a, b, label, value, unit, conf, unc, reason, tool):
        spans.append(dict(recording=rec, start=round(a, 2), end=round(b, 2), family=FAMILY, label=label,
                          value=value, unit=unit, confidence=conf, uncertain=unc, reason=reason, tool=tool))
    return add


def signal_spans(add, rec: str, start: float, f: pd.DataFrame, ex: dict, whole: str = "excerpt") -> None:
    """The recording band, clipping and narrowband spans of one recording (or excerpt)."""
    tool_sig = TOOL_SIG
    nyq = ex["rate"] / 2
    add(rec, start, start + ex["seconds"], "recording band",
        round(ex["edge"]), "Hz", None, False,
        f"long-term spectrum of the {whole}'s speech is within 50 dB of its peak up to {ex['edge']:.0f} Hz "
        f"(file rate {ex['rate']} Hz, drop of {ex['drop']:.0f} dB at the edge): {ex['what']}",
        "numpy FFT, " + tool_sig)

    # Clipping: any second with a clipped run; merged across gaps of up to 2 s.
    flag = f["clip_runs"] > 0
    for a, b in merge_seconds(f, flag, 2.0, 1.0):
        g = f[(f["second"] >= a) & (f["second"] < b)]
        share = float((g["clipped_share"]).mean())
        runs = int(g["clip_runs"].sum())
        add(rec, a, b, "clipping", round(share, 5), "share of samples", None, runs < 5,
            f"{runs} runs of >= {CLIP_RUN} samples at >= {CLIP_LEVEL} of full scale "
            f"({share:.3%} of samples)" + ("; few runs, may be a loud but unclipped peak" if runs < 5 else ""),
            tool_sig)

    # Narrowband: speech seconds with 99% of energy <= 4 kHz and little above it,
    # only where the file could carry more.
    if nyq > NARROW_HZ + 1000:
        # Judged on speech seconds only; pauses (no value) do not break a stretch, wideband
        # speech or a pause over 10 s does. A majority over 5 speech seconds smooths out
        # single odd seconds. Uncertain when the excerpt as a whole is wideband (a short
        # narrow stretch may be muffled or quiet speech rather than a telephone line).
        fs = f[f["rolloff99_hz"].notna()]
        raw = (fs["rolloff99_hz"] <= NARROW_HZ) & (fs["above4k_db"] <= NARROW_ABOVE4K_DB)
        flag = raw.astype(float).rolling(5, center=True, min_periods=1).mean() >= 0.5
        phone_file = ex["edge"] <= 4500
        for a, b in merge_seconds(fs, flag, 10.0, 3.0, consecutive=True):
            g = fs[(fs["second"] >= a) & (fs["second"] < b)]
            share = float(raw[g.index].mean())
            add(rec, a, b, "narrowband", round(float(g["rolloff99_hz"].median())), "Hz",
                round(share, 2), share < 0.8 or not phone_file,
                f"{share:.0%} of its speech seconds narrowband: 99% of the speech energy below "
                f"{g['rolloff99_hz'].median():.0f} Hz (median) and {-g['above4k_db'].median():.0f} dB less "
                f"energy above 4 kHz than below, while the file could carry {nyq / 1000:.1f} kHz; "
                f"recording band {ex['edge']:.0f} Hz"
                + ("" if phone_file else " (the excerpt is otherwise wideband: muffled or quiet speech?)"),
                tool_sig)


def rate_spans(add, rec: str, corpus: str, rates: list, thresholds: tuple, tool: str) -> None:
    """The fast and slow speech spans of one recording, from its data set's thresholds."""
    slow, fast, med, n = thresholds
    for a, b, sp_s, k, rate in rates:
        if rate > fast or rate < slow:
            label = "fast speech" if rate > fast else "slow speech"
            cut = fast if rate > fast else slow
            add(rec, a, b, label, round(rate, 2), "syllables/s of speech", None, True,
                f"UNVALIDATED syllable-nuclei count: {k} nuclei in {sp_s:.1f} s of Silero speech = "
                f"{rate:.2f}/s, {'above the 90th' if rate > fast else 'below the 10th'} percentile of "
                f"{corpus}'s {n} stretches ({cut:.2f}/s; median {med:.2f}/s)",
                tool)


# ---------------------------------------------------------------- the full run (processor only)
FULL = Path(os.environ.get("AUDIO_CONDITIONS_DIR",
                           "D:/scotus-corpus/experiments/audio-conditions/full"))   # the full run (not in git)
BLOCK_S = 600             # seconds of audio held in memory at a time
AC_VOICED = 0.45          # autocorrelation voicing threshold (Praat's default for its AC pitch)
AC_LAGS = (32, 267)       # lags searched, in 16 kHz samples: 500 Hz down to 60 Hz
AC_WIN = 800              # samples (50 ms) around a syllable peak
FULL_TOOL = "own autocorrelation voicing + " + TOOL_SIG


def native_pass(path: Path, spans: pd.DataFrame, start: float) -> dict:
    """Loudness, clipping and bandwidth from the source file at its own rate, read in blocks of
    BLOCK_S seconds so memory does not grow with the recording. The loudness filters carry their
    state from block to block, so the result is what one pass over the whole file gives. A
    clipped run or an STFT frame that straddles two blocks is split or dropped (once per 10 min)."""
    import pyloudnorm  # noqa: PLC0415
    from scipy.signal import lfilter  # noqa: PLC0415
    sumsq, count, share, runs, peak, roll, above4k = [], [], [], [], [], [], []
    ltas_sum, ltas_w, freqs = 0.0, 0.0, None
    with sf.SoundFile(path) as src:
        rate = src.samplerate
        filters = list(pyloudnorm.Meter(rate)._filters.values())   # K-weighting, as in loudness()
        state = [np.zeros(max(len(f.a), len(f.b)) - 1) for f in filters]
        s0 = 0
        for block in src.blocks(blocksize=BLOCK_S * rate, dtype="float32", always_2d=True):
            x = block.mean(axis=1) if block.shape[1] > 1 else block[:, 0]   # mono, as librosa does
            secs = int(np.ceil(len(x) / rate))
            y = x.astype("float64")
            for k, filt in enumerate(filters):
                y, state[k] = lfilter(filt.b, filt.a, y, zi=state[k])
                y = filt.passband_gain * y
            y2 = y * y
            for j in range(secs):
                sumsq.append(y2[j * rate:(j + 1) * rate].sum())
                count.append(len(y2[j * rate:(j + 1) * rate]))
            sh, ru, pk = clipping(x, rate, secs)
            share += list(sh)
            runs += list(ru)
            peak += list(pk)
            n_fft = int(2 ** round(np.log2(0.04 * rate)))
            if len(x) >= 4 * n_fft:
                r, a4, freqs, lt = spectrum(x, rate, spans, start + s0, secs)
                ov = (np.minimum(spans["end"], start + s0 + secs) - np.maximum(spans["start"], start + s0)).clip(lower=0)
                ltas_sum, ltas_w = ltas_sum + lt * ov.sum(), ltas_w + ov.sum()
            else:
                r, a4 = np.full(secs, np.nan), np.full(secs, np.nan)
            roll += list(r)
            above4k += list(a4)
            s0 += secs
    sumsq, count = np.array(sumsq), np.array(count)
    lufs = np.full(len(sumsq), np.nan)
    for s in range(len(sumsq)):                    # the 3 s window centred on each second
        a, b = max(0, s - 1), min(len(sumsq), s + 2)
        ms = sumsq[a:b].sum() / max(1, count[a:b].sum())
        lufs[s] = -0.691 + 10 * np.log10(ms) if ms > 0 else -120.0
    edge, drop, what = recording_band(freqs, ltas_sum / ltas_w, rate) if ltas_w > 0 else (np.nan, 0.0, "no speech")
    return {"rate": rate, "lufs": lufs, "share": np.array(share), "runs": np.array(runs), "peak": np.array(peak),
            "roll": np.array(roll), "above4k": np.array(above4k), "edge": edge, "drop": drop, "what": what}


# ---- version 2 of the full run's measures (9 Dec 2026, after a best-practice check) ----
PART_VERSION = "v2"       # in every part's file name; parts without it are the first version
FLAT_EPS = 1.5e-5         # neighbouring samples closer than this (half a 16-bit step) are "flat"
FLAT_MIN_S = 0.0005       # a flat top must last at least 0.5 ms (22 samples at 44.1 kHz) ...
FLAT_MIN_LEVEL = 0.5      # ... and sit at >= half the channel's own peak, so silence is not "flat"
HIST_EDGES = np.linspace(0.0, 1.6, 16001)   # |x| histogram in steps of 0.0001 (MP3s overshoot 1.0)
HIST_TOP = 0.01           # the top 1% of a channel's amplitude range, where clipping piles up
FLOOR_WINDOW_S = 60.0     # syllable floor: 99th percentile intensity over this much speech, - 25 dB


def flat_runs(x: np.ndarray, rate: int) -> list[tuple[int, int, float]]:
    """Flat tops in one channel: runs of at least FLAT_MIN_S in which each sample differs from the
    next by less than FLAT_EPS, at |x| >= 0.02. Returns (first sample, length, level |x|). The
    level test against the channel's own peak is made later, once the whole file has been read.
    Why not "3 samples at >= 0.99": at 44.1 kHz a natural 150 Hz peak stays within 1% of its top
    for about 13 samples, and clipping can sit at any level (clipped, then turned down)."""
    need = max(2, int(np.ceil(FLAT_MIN_S * rate)))
    m = (np.abs(np.diff(x)) < FLAT_EPS) & (np.abs(x[:-1]) >= 0.02)
    edges = np.diff(np.concatenate([[0], m.astype(np.int8), [0]]))
    starts, ends = np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)
    keep = (ends - starts + 1) >= need                  # k flat steps = k + 1 equal samples
    return [(int(a), int(b - a + 1), float(abs(x[a]))) for a, b in zip(starts[keep], ends[keep])]


def hist_excess(counts: np.ndarray) -> float:
    """Clipping check from a channel's amplitude histogram (after Aleinik et al. 2014): clipped
    audio piles samples up at its ceiling. Fit a straight line to log(count) over 50-95% of the
    channel's range and compare the samples in the top 1% with what the line predicts there.
    Returns observed / expected (at most about 1 for natural audio; large when samples pile up).
    The expected count is floored at 10 samples, so a lone loudest sample or two (the top band
    of a natural recording often holds only its peak) cannot make a large ratio."""
    top = int(np.flatnonzero(counts)[-1]) if counts.any() else 0
    if top < 200:
        return float("nan")
    lo, hi = int(top * 0.5), int(top * 0.95)
    xs = np.arange(lo, hi)
    ok = counts[lo:hi] > 0
    if ok.sum() < 20:
        return float("nan")
    slope, icpt = np.polyfit(xs[ok], np.log(counts[lo:hi][ok]), 1)
    band = np.arange(int(top * (1 - HIST_TOP)), top + 1)
    expected = np.exp(icpt + slope * band).sum()
    return float(counts[band].sum() / max(expected, 10.0))


def local_floor(db: np.ndarray, in_speech: np.ndarray) -> np.ndarray:
    """The syllable floor at every frame: the 99th percentile of intensity over the ~60 s of
    Silero speech around it, minus SILENCE_DB (instead of one floor for the whole recording,
    which a loud stretch would raise for everyone). Infinite outside speech."""
    idx = np.flatnonzero(in_speech)
    floor = np.full(len(db), np.inf)
    if not len(idx):
        return floor
    vals, half = db[idx], int(FLOOR_WINDOW_S / HOP / 2)
    centres = np.arange(0, len(idx), 500)              # every 5 s of speech, then interpolated
    p99 = [np.percentile(vals[max(0, c - half):c + half], 99) for c in centres]
    floor[idx] = np.interp(np.arange(len(idx)), centres, p99) - SILENCE_DB
    return floor


def native_pass_v2(path: Path, spans: pd.DataFrame, start: float = 0.0) -> dict:
    """Version 2 of native_pass(): the source file at its own rate, in blocks of BLOCK_S seconds.
      - loudness: K-weighted per channel and the channel powers summed (ITU-R BS.1770; mono
        files are unchanged), EBU short-term (3 s) per second, plus a speech-only level per
        second over Silero speech samples only (a P.56-like active level, Silero as the
        activity detector) and the recording's median speech level;
      - clipping: flat tops per channel (flat_runs()), the amplitude histogram per channel
        (hist_excess()), and the peak |x| per second over all channels;
      - bandwidth: as before, on the channels' mean."""
    import pyloudnorm  # noqa: PLC0415
    from scipy.signal import lfilter  # noqa: PLC0415
    sumsq, count, sp_sumsq, sp_count, peak, roll, above4k = [], [], [], [], [], [], []
    ltas_sum, ltas_w, freqs = 0.0, 0.0, None
    runs, s0 = [], 0
    with sf.SoundFile(path) as src:
        rate, ch = src.samplerate, src.channels
        filters = list(pyloudnorm.Meter(rate)._filters.values())
        state = [[np.zeros(max(len(f.a), len(f.b)) - 1) for f in filters] for _ in range(ch)]
        hist = np.zeros((ch, len(HIST_EDGES) - 1))
        chmax = np.zeros(ch)
        for block in src.blocks(blocksize=BLOCK_S * rate, dtype="float32", always_2d=True):
            secs = int(np.ceil(len(block) / rate))
            y2 = np.zeros(len(block))
            for c in range(ch):
                xc = block[:, c]
                y = xc.astype("float64")
                for k, filt in enumerate(filters):
                    y, state[c][k] = lfilter(filt.b, filt.a, y, zi=state[c][k])
                    y = filt.passband_gain * y
                y2 += y * y                                   # BS.1770: channel powers add
                ax = np.abs(xc)
                hist[c] += np.histogram(np.minimum(ax, HIST_EDGES[-1] - 1e-9), HIST_EDGES)[0]
                chmax[c] = max(chmax[c], float(ax.max()) if len(ax) else 0.0)
                runs += [(c, s0 * rate + a, n, lvl) for a, n, lvl in flat_runs(xc, rate)]
            sp = np.zeros(len(block), dtype=bool)             # Silero speech, at this rate
            for a, b in zip(spans["start"] - start - s0, spans["end"] - start - s0):
                if b > 0 and a < secs:
                    sp[max(0, int(a * rate)):max(0, int(b * rate))] = True
            pk = np.abs(block).max(axis=1)
            for j in range(secs):
                seg = slice(j * rate, (j + 1) * rate)
                sumsq.append(y2[seg].sum())
                count.append(len(y2[seg]))
                sp_sumsq.append(y2[seg][sp[seg]].sum())
                sp_count.append(int(sp[seg].sum()))
                peak.append(float(pk[seg].max()) if len(pk[seg]) else 0.0)
            x = block.mean(axis=1)
            n_fft = int(2 ** round(np.log2(0.04 * rate)))
            if len(x) >= 4 * n_fft:
                r, a4, freqs, lt = spectrum(x, rate, spans, start + s0, secs)
                ov = (np.minimum(spans["end"], start + s0 + secs) - np.maximum(spans["start"], start + s0)).clip(lower=0)
                ltas_sum, ltas_w = ltas_sum + lt * ov.sum(), ltas_w + ov.sum()
            else:
                r, a4 = np.full(secs, np.nan), np.full(secs, np.nan)
            roll += list(r)
            above4k += list(a4)
            s0 += secs
    n_sec = len(sumsq)
    sumsq, count = np.array(sumsq), np.array(count)
    sp_sumsq, sp_count = np.array(sp_sumsq), np.array(sp_count)
    lufs = np.full(n_sec, np.nan)
    for s in range(n_sec):                                     # the 3 s window centred on each second
        a, b = max(0, s - 1), min(n_sec, s + 2)
        ms = sumsq[a:b].sum() / max(1, count[a:b].sum())
        lufs[s] = -0.691 + 10 * np.log10(ms) if ms > 0 else -120.0
    with np.errstate(divide="ignore", invalid="ignore"):
        sp_lufs = np.where(sp_count >= 0.25 * rate, -0.691 + 10 * np.log10(sp_sumsq / np.maximum(sp_count, 1)), np.nan)
    sp_lufs[np.isinf(sp_lufs)] = np.nan
    # Flat tops count only at >= half their channel's peak.
    kept = [(c, a, n) for c, a, n, lvl in runs if lvl >= FLAT_MIN_LEVEL * chmax[c]]
    share, nruns = np.zeros(n_sec), np.zeros(n_sec, dtype=int)
    for c, a, n in kept:
        s = a // rate
        if s < n_sec:
            nruns[s] += 1
            share[s] += n / (rate * ch)
    edge, drop, what = recording_band(freqs, ltas_sum / ltas_w, rate) if ltas_w > 0 else (np.nan, 0.0, "no speech")
    excess = [hist_excess(h) for h in hist]
    return {"rate": rate, "channels": ch, "lufs": lufs, "speech_lufs": sp_lufs,
            "speech_median_lufs": float(np.nanmedian(sp_lufs)) if np.isfinite(sp_lufs).any() else np.nan,
            "share": np.minimum(share, 1.0), "runs": nruns, "peak": np.array(peak), "chmax": chmax,
            "hist_excess": excess, "flat_runs": len(kept), "roll": np.array(roll), "above4k": np.array(above4k),
            "edge": edge, "drop": drop, "what": what}


def read_span(wav: sf.SoundFile, lo: int, hi: int) -> np.ndarray:
    """Samples lo..hi of an open WAV, with zeros outside the file (like the pilot's padding)."""
    a, b = max(0, lo), min(wav.frames, hi)
    wav.seek(a)
    x = wav.read(max(0, b - a), dtype="float32")
    return np.concatenate([np.zeros(a - lo, dtype="float32"), x, np.zeros(hi - b, dtype="float32")])


def intensity_blocks(wav: sf.SoundFile, n: int) -> np.ndarray:
    """intensity() for a whole recording, BLOCK_S seconds at a time; the same numbers."""
    win = np.hanning(1024)
    win /= win.sum()
    db = np.empty(n)
    step = int(BLOCK_S / HOP)
    for f0 in range(0, n, step):
        f1 = min(n, f0 + step)
        x = read_span(wav, 160 * f0 + 80 - 512, 160 * (f1 - 1) + 80 + 512).astype("float64")
        power = oaconvolve(x * x, win, mode="valid")[::160][:f1 - f0]
        db[f0:f1] = 10 * np.log10(power + 1e-12)
    return db


def ac_voiced(wav: sf.SoundFile, frames_idx: np.ndarray) -> np.ndarray:
    """Is each frame (10 ms index) voiced? Our own autocorrelation check, standing in for penn's
    periodicity until a card run: the 50 ms around the frame, Hann-windowed, its normalised
    autocorrelation (divided by the window's own, as Boersma 1993 does) peaking at >= 0.45 at a
    lag between 60 and 500 Hz."""
    out = np.zeros(len(frames_idx), dtype=bool)
    if not len(frames_idx):
        return out
    win = np.hanning(AC_WIN)
    wspec = np.abs(np.fft.rfft(win, 2048)) ** 2
    wac = np.fft.irfft(wspec)[:AC_LAGS[1] + 1]
    wac /= wac[0]
    centres = 160 * frames_idx + 80
    step = BLOCK_S * 16000
    for b0 in range(0, int(centres.max()) + 1, step):
        pick = np.flatnonzero((centres >= b0) & (centres < b0 + step))
        if not len(pick):
            continue
        x = read_span(wav, b0 - AC_WIN, b0 + step + AC_WIN).astype("float64")
        segs = np.stack([x[c - b0 + AC_WIN - AC_WIN // 2:c - b0 + AC_WIN + AC_WIN // 2] for c in centres[pick]])
        segs = (segs - segs.mean(axis=1, keepdims=True)) * win
        ac = np.fft.irfft(np.abs(np.fft.rfft(segs, 2048, axis=1)) ** 2, axis=1)[:, :AC_LAGS[1] + 1]
        ok = ac[:, 0] > 1e-12
        r = np.zeros(len(pick))
        r[ok] = (ac[ok, AC_LAGS[0]:] / ac[ok, :1] / wac[AC_LAGS[0]:]).max(axis=1)
        out[pick] = r >= AC_VOICED
    return out


def measure_full(rec: str, wav16: Path, source: Path, spans: pd.DataFrame, start: float = 0.0):
    """Every measure but pitch for one whole recording (or a pilot excerpt, for checking).
    Returns its frames (one row a second), its ~5 s stretches' syllable rates, and the extras
    signal_spans() needs."""
    nat = native_pass(source, spans, start)
    with sf.SoundFile(wav16) as wav:
        assert wav.samplerate == 16000
        seconds = wav.frames // 16000
        n = wav.frames // 160
        db = intensity_blocks(wav, n)
        in_speech = speech_mask(spans, start, n, HOP)
        floor = np.percentile(db[in_speech], 99) - SILENCE_DB if in_speech.any() else np.inf
        peaks, _ = find_peaks(db, prominence=DIP_DB, distance=5)
        peaks = peaks[(db[peaks] >= floor) & in_speech[peaks]]
        peaks = peaks[ac_voiced(wav, peaks)]

    frame_sec = (np.arange(n) * HOP).astype(int)
    speech_s = np.bincount(frame_sec, weights=in_speech, minlength=seconds + 3)[:seconds + 3] * HOP
    syl = np.bincount((peaks * HOP).astype(int), minlength=seconds + 3)[:seconds + 3]
    cs_sp, cs_syl = np.concatenate([[0], np.cumsum(speech_s)]), np.concatenate([[0], np.cumsum(syl)])

    def get(arr, s, digits=None):
        v = arr[s] if s < len(arr) else np.nan
        return None if np.isnan(v) else (round(float(v)) if digits is None else round(float(v), digits))

    rows = []
    for s in range(seconds):
        lo, hi = max(0, s - 2), s + 3                       # 5 s window centred on the second
        sp_win, syl_win = cs_sp[hi] - cs_sp[lo], cs_syl[hi] - cs_syl[lo]
        rows.append({
            "recording": rec, "second": round(start + s, 1),
            "speech_s": round(float(speech_s[s]), 2),
            "loudness_lufs": get(nat["lufs"], s, 1),
            "peak_abs": get(nat["peak"], s, 4),
            "clipped_share": get(nat["share"], s, 5),
            "clip_runs": int(nat["runs"][s]) if s < len(nat["runs"]) else 0,
            "rolloff99_hz": get(nat["roll"], s),
            "above4k_db": get(nat["above4k"], s, 1),
            "recording_band_hz": None if np.isnan(nat["edge"]) else round(nat["edge"]),
            "syllables": int(syl[s]),
            "syllable_rate_5s": round(float(syl_win / sp_win), 2) if sp_win >= 1.5 else None,
        })
    times = np.sort(peaks * HOP + start)
    rates = []
    for a, b, sp_s in stretches(spans):
        if sp_s < MIN_STRETCH_S:
            continue
        k = int(np.searchsorted(times, b, "left") - np.searchsorted(times, a, "left"))
        rates.append((a, b, sp_s, k, k / sp_s))
    extra = {"edge": nat["edge"], "drop": nat["drop"], "what": nat["what"], "rate": nat["rate"], "seconds": seconds}
    return pd.DataFrame(rows), rates, extra


def measure_full_v2(rec: str, wav16: Path, source: Path, spans: pd.DataFrame, start: float = 0.0):
    """Version 2 of measure_full(): native_pass_v2() and the local syllable floor. Returns the
    frames, the stretches' syllable rates, the extras for the spans, and one row of
    recording-level facts (channels, histogram check, median speech level...)."""
    nat = native_pass_v2(source, spans, start)
    with sf.SoundFile(wav16) as wav:
        assert wav.samplerate == 16000
        seconds = wav.frames // 16000
        n = wav.frames // 160
        db = intensity_blocks(wav, n)
        in_speech = speech_mask(spans, start, n, HOP)
        floor = local_floor(db, in_speech)
        peaks, _ = find_peaks(db, prominence=DIP_DB, distance=5)
        peaks = peaks[(db[peaks] >= floor[peaks]) & in_speech[peaks]]
        peaks = peaks[ac_voiced(wav, peaks)]

    frame_sec = (np.arange(n) * HOP).astype(int)
    speech_s = np.bincount(frame_sec, weights=in_speech, minlength=seconds + 3)[:seconds + 3] * HOP
    syl = np.bincount((peaks * HOP).astype(int), minlength=seconds + 3)[:seconds + 3]
    cs_sp, cs_syl = np.concatenate([[0], np.cumsum(speech_s)]), np.concatenate([[0], np.cumsum(syl)])

    def get(arr, s, digits=None):
        v = arr[s] if s < len(arr) else np.nan
        return None if np.isnan(v) else (round(float(v)) if digits is None else round(float(v), digits))

    rows = []
    for s in range(seconds):
        lo, hi = max(0, s - 2), s + 3                       # 5 s window centred on the second
        sp_win, syl_win = cs_sp[hi] - cs_sp[lo], cs_syl[hi] - cs_syl[lo]
        rows.append({
            "recording": rec, "second": round(start + s, 1),
            "speech_s": round(float(speech_s[s]), 2),
            "loudness_lufs": get(nat["lufs"], s, 1),
            "speech_level_lufs": get(nat["speech_lufs"], s, 1),
            "peak_abs": get(nat["peak"], s, 4),
            "clipped_share": get(nat["share"], s, 5),
            "clip_runs": int(nat["runs"][s]) if s < len(nat["runs"]) else 0,
            "rolloff99_hz": get(nat["roll"], s),
            "above4k_db": get(nat["above4k"], s, 1),
            "recording_band_hz": None if np.isnan(nat["edge"]) else round(nat["edge"]),
            "syllables": int(syl[s]),
            "syllable_rate_5s": round(float(syl_win / sp_win), 2) if sp_win >= 1.5 else None,
        })
    times = np.sort(peaks * HOP + start)
    rates = []
    for a, b, sp_s in stretches(spans):
        if sp_s < MIN_STRETCH_S:
            continue
        k = int(np.searchsorted(times, b, "left") - np.searchsorted(times, a, "left"))
        rates.append((a, b, sp_s, k, k / sp_s))
    extra = {"edge": nat["edge"], "drop": nat["drop"], "what": nat["what"], "rate": nat["rate"], "seconds": seconds}
    info = {"recording": rec, "version": PART_VERSION, "seconds": seconds, "rate": nat["rate"],
            "channels": nat["channels"], "peak_abs": round(float(nat["chmax"].max()), 4),
            "hist_excess": round(float(np.nanmax(nat["hist_excess"])), 2) if np.isfinite(nat["hist_excess"]).any() else None,
            "hist_excess_by_channel": " ".join(f"{e:.2f}" for e in nat["hist_excess"]),
            "flat_runs": nat["flat_runs"], "speech_median_lufs": round(nat["speech_median_lufs"], 1),
            "band_hz": extra["edge"], "band_drop_db": round(extra["drop"], 1), "band_what": extra["what"]}
    return pd.DataFrame(rows), rates, extra, info


def clipping_spans_v2(add, rec: str, f: pd.DataFrame, rate: int) -> None:
    """Clipping spans from flat tops (version 2): seconds with a flat run, merged across 2 s."""
    for a, b in merge_seconds(f, f["clip_runs"] > 0, 2.0, 1.0):
        g = f[(f["second"] >= a) & (f["second"] < b)]
        share, runs = float(g["clipped_share"].mean()), int(g["clip_runs"].sum())
        add(rec, a, b, "clipping", round(share, 5), "share of samples", None, runs < 3,
            f"{runs} flat top(s) of >= {FLAT_MIN_S * 1000:.1f} ms (consecutive samples within {FLAT_EPS:g}) at "
            f">= {FLAT_MIN_LEVEL:.0%} of the channel's peak ({share:.3%} of samples); file rate {rate} Hz"
            + ("; fewer than 3 flat tops" if runs < 3 else ""), TOOL_SIG)


def write_part(df: pd.DataFrame, path: Path) -> None:
    """Write through a temporary name and rename, so a part file that exists is complete."""
    tmp = path.with_name(path.name + ".tmp")
    df.to_csv(tmp, index=False)
    tmp.replace(path)


def full_run(limit: int | None) -> None:
    """Measure every recording in FULL/list.csv whose audio and speech labels are ready
    (prepare.py --full writes them one by one) and whose own part is not yet written. Loops,
    waiting a minute when there is nothing to do, until FULL/prepare.done exists and every
    recording has its part."""
    parts = FULL / "parts" / FAMILY
    parts.mkdir(parents=True, exist_ok=True)
    todo = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
    print(f"{len(todo)} recordings; part version {PART_VERSION}; processor only, at most 4 threads; "
          "no pitch (the card run adds it)", flush=True)
    done_now, failed = 0, set()
    while True:
        worked = 0
        for job in todo.to_dict("records"):
            stem = f"{job['file']}.{PART_VERSION}"
            out = parts / f"{stem}.spans.csv"
            speech_dir = FULL / "parts" / "speech"
            if out.exists() or not (speech_dir / f"{job['file']}.info.csv").exists() or job["file"] in failed:
                continue
            t = time.perf_counter()
            try:
                sp = pd.read_csv(speech_dir / f"{job['file']}.spans.csv", dtype={"recording": str})
                sp = sp[sp["label"] == "speech"].sort_values("start")
                frames, rates, ex, info = measure_full_v2(job["recording"], FULL / "audio" / f"{job['file']}_16k.wav",
                                                          Path(job["audio"]), sp)
                spans = []
                signal_spans(adder(spans), job["recording"], 0.0, frames, ex, whole="recording")
                spans = [s for s in spans if s["label"] != "clipping"]
                clipping_spans_v2(adder(spans), job["recording"], frames, ex["rate"])
                write_part(frames, parts / f"{stem}.frames.csv")
                write_part(pd.DataFrame(rates, columns=["start", "end", "speech_s", "nuclei", "rate"])
                           .assign(recording=job["recording"], corpus=job["corpus"]), parts / f"{stem}.rates.csv")
                write_part(pd.DataFrame([{**info, "corpus": job["corpus"], "part": job["part"]}]),
                           parts / f"{stem}.info.csv")
                write_part(pd.DataFrame(spans, columns=SPAN_COLUMNS), out)   # written last: marks it done
            except Exception as err:  # noqa: BLE001 - log it and go on with the others
                failed.add(job["file"])
                print(f"FAILED {job['corpus']} {job['recording']}: {err!r}", flush=True)
                continue
            took = time.perf_counter() - t
            worked += 1
            done_now += 1
            hours = ex["seconds"] / 3600
            print(f"{job['corpus']:<10} {job['recording']:<28} {hours * 60:5.1f} min audio, {ex['rate']} Hz x "
                  f"{info['channels']}, band {ex['edge']:.0f} Hz, {info['flat_runs']} flat tops, histogram x"
                  f"{info['hist_excess']}, {len(rates)} stretches, {took:6.1f} s = {took / hours:5.0f} s per audio hour",
                  flush=True)
            if limit and done_now >= limit:
                print(f"stopped after --limit {limit}", flush=True)
                return
        if worked == 0:
            missing = [f for f in todo["file"] if not (parts / f"{f}.{PART_VERSION}.spans.csv").exists()]
            if (FULL / "prepare.done").exists() and len(missing) <= len(failed):
                print(f"all done; {len(failed)} failed: {sorted(failed)}", flush=True)
                return
            time.sleep(60)


PITCH_PAD_S = 1           # seconds of audio added on each side of a pitch block, then dropped


def pitch_whole(wav: sf.SoundFile, n: int) -> tuple[np.ndarray, np.ndarray]:
    """penn pitch and periodicity for every 10 ms frame of a whole 16 kHz recording, on the card,
    BLOCK_S seconds at a time (each block read with 1 s of audio either side, so frames near a
    block edge see the same context as in one pass). Frame i is centred at (i + 0.5) * HOP."""
    import penn  # noqa: PLC0415
    import torch  # noqa: PLC0415
    f0, per = np.full(n, np.nan), np.zeros(n)
    step = BLOCK_S * 16000
    for b0 in range(0, wav.frames, step):
        b1 = min(wav.frames, b0 + step)
        lo, hi = max(0, b0 - PITCH_PAD_S * 16000), min(wav.frames, b1 + PITCH_PAD_S * 16000)
        wav.seek(lo)
        x = torch.from_numpy(wav.read(hi - lo, dtype="float32"))[None]
        # argmax, not Viterbi: see pitch()
        f, p = penn.from_audio(x, 16000, hopsize=HOP, fmin=FMIN, fmax=FMAX, batch_size=512,
                               center="half-hop", decoder="argmax", gpu=0)
        f, p = f.cpu().numpy().ravel(), p.cpu().numpy().ravel()
        first = lo // 160                                  # global index of local frame 0
        i0, i1 = b0 // 160, min(n, -(-b1 // 160), first + len(f))
        f0[i0:i1], per[i0:i1] = f[i0 - first:i1 - first], p[i0 - first:i1 - first]
    return f0, per


def full_pitch_run(limit: int | None) -> None:
    """The card part of the full run: pitch only, for every recording whose audio and speech
    labels are ready and whose parts/pitch/<file>.frames.csv is not yet written. Before each
    recording it waits until nvidia-smi shows at least 3 GB free and takes gpu.lock for that
    recording only. A recording that fails on the card is logged as FAILED and skipped (no
    processor fallback: far too slow). Same waiting and stopping rule as full_run()."""
    import torch  # noqa: PLC0415
    torch.set_num_threads(2)
    import huggingface_hub  # noqa: PLC0415
    huggingface_hub.hf_hub_download("maxrmorrison/fcnf0-plus-plus", "fcnf0++.pt")   # fetch before locking
    if not torch.cuda.is_available():
        raise SystemExit("no usable NVIDIA card: the pitch run needs one")
    parts = FULL / "parts" / "pitch"
    parts.mkdir(parents=True, exist_ok=True)
    todo = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
    print(f"{len(todo)} recordings; pitch on {torch.cuda.get_device_name(0)}, 2 processor threads", flush=True)
    done_now, failed = 0, set()
    while True:
        worked = 0
        for job in todo.to_dict("records"):
            out = parts / f"{job['file']}.frames.csv"
            speech_dir = FULL / "parts" / "speech"
            if out.exists() or not (speech_dir / f"{job['file']}.info.csv").exists() or job["file"] in failed:
                continue
            while (free := gpu_free_gb()) < 3.0:
                print(f"  only {free:.1f} GB free on the card; waiting a minute", flush=True)
                time.sleep(60)
            t = time.perf_counter()
            try:
                sp = pd.read_csv(speech_dir / f"{job['file']}.spans.csv", dtype={"recording": str})
                sp = sp[sp["label"] == "speech"].sort_values("start")
                with sf.SoundFile(FULL / "audio" / f"{job['file']}_16k.wav") as wav:
                    assert wav.samplerate == 16000
                    seconds, n = wav.frames // 16000, wav.frames // 160
                    with gpu_lock():
                        try:
                            f0, per = pitch_whole(wav, n)
                        finally:
                            torch.cuda.empty_cache()
                voiced = speech_mask(sp, 0.0, n, HOP) & (per >= VOICED) & ~np.isnan(f0)
                sec = (np.flatnonzero(voiced) * HOP).astype(int)
                g = pd.DataFrame({"s": sec, "f0": f0[voiced], "per": per[voiced]}).groupby("s")
                stats = pd.DataFrame({"k": g.size(), "f0": g["f0"].median(), "per": g["per"].median()})
                stats = stats.reindex(range(seconds))
                k = stats["k"].fillna(0).to_numpy()
                frames = pd.DataFrame({
                    "recording": job["recording"], "second": [round(0.0 + s, 1) for s in range(seconds)],
                    "voiced_s": np.round(k * HOP, 2),
                    "f0_median_hz": np.where(k >= 5, stats["f0"].round(1), np.nan),
                    "periodicity_median": np.where(k >= 5, stats["per"].round(3), np.nan)})
                write_part(frames, out)
            except Exception as err:  # noqa: BLE001 - log it and go on with the others
                failed.add(job["file"])
                print(f"FAILED {job['corpus']} {job['recording']}: {err!r}", flush=True)
                continue
            took = time.perf_counter() - t
            worked += 1
            done_now += 1
            hours = seconds / 3600
            print(f"{job['corpus']:<10} {job['recording']:<28} {hours * 60:5.1f} min audio, median f0 "
                  f"{np.nanmedian(frames['f0_median_hz']) if frames['f0_median_hz'].notna().any() else float('nan'):5.1f} Hz, "
                  f"{took:6.1f} s = {took / hours:5.0f} s per audio hour", flush=True)
            if limit and done_now >= limit:
                print(f"stopped after --limit {limit}", flush=True)
                return
        if worked == 0:
            missing = [f for f in todo["file"] if not (parts / f"{f}.frames.csv").exists()]
            if (FULL / "prepare.done").exists() and len(missing) <= len(failed):
                print(f"all done; {len(failed)} failed: {sorted(failed)}", flush=True)
                return
            time.sleep(60)


Z_CUT = 1.28              # |z| above this = fast / slow speech (about the 10% tails of a normal curve)
OCTAVE_JUMP = 0.75        # |log2(second's pitch / running 30 s median)| above this = octave error?
CEILING_PILE = 0.10       # share of loud seconds whose peak sits at the recording's ceiling ...
CEILING_MIN = 10          # ... and at least this many such seconds = "peaks pile up at a ceiling"
HIST_CLIP = 5.0           # hist_excess at or above this = the histogram says clipped


def valley_cut(above4k: np.ndarray, default: float = NARROW_ABOVE4K_DB) -> tuple[float, str]:
    """The narrowband cut for one data set, from its speech seconds' above4k_db (1 dB bins,
    smoothed over 5 dB): the lowest point of the histogram between -70 and -25 dB (the middle
    of it, if the lowest point is a flat stretch). Used only if it is a real valley: at most
    half the highest point on each side of it, with at least 5% of the seconds on each side.
    Otherwise the cut stays at -45 dB."""
    v = above4k[np.isfinite(above4k)]
    if len(v) < 200:
        return default, f"too few seconds ({len(v)}); kept {default:g} dB"
    counts, edges = np.histogram(np.clip(v, -120, 0), np.arange(-120, 1, 1.0))
    centres = edges[:-1] + 0.5
    sm = np.convolve(counts, np.ones(5) / 5, mode="same")
    zone = np.flatnonzero((centres >= -70) & (centres <= -25))
    lowest = zone[sm[zone] <= sm[zone].min() + 1e-9]
    i = int(lowest[len(lowest) // 2])
    cut = float(centres[i])
    below, above = sm[:i].max() if i else 0.0, sm[i + 1:].max()
    share_below = float((v < cut).mean())
    if sm[i] <= 0.5 * min(below, above) and 0.05 <= share_below <= 0.95:
        return cut, (f"valley at {cut:.0f} dB ({share_below:.0%} of speech seconds below it; lowest count "
                     f"{sm[i]:.1f} against peaks of {below:.0f} below and {above:.0f} above)")
    return default, (f"no clear valley (lowest point {cut:.0f} dB, {share_below:.0%} of seconds below it, "
                     f"count {sm[i]:.1f} against peaks of {below:.0f} below and {above:.0f} above); kept {default:g} dB")


def narrowband_spans_v2(add, rec: str, f: pd.DataFrame, cut: float, rate: int, edge: float) -> pd.Series:
    """Narrowband spans for one recording with its data set's cut; returns the per-second flag.
    A whole file at 8 kHz or less is narrowband throughout. Otherwise as signal_spans() does it,
    except that "uncertain" depends on the stretch itself (shorter than 10 s, or under 80% of
    its speech seconds narrowband), not on the recording-wide band."""
    flag_all = pd.Series(False, index=f.index)
    if rate <= 8000:
        add(rec, float(f["second"].min()), float(f["second"].max()) + 1, "narrowband", rate // 2, "Hz", 1.0, False,
            f"the file's own rate is {rate} Hz, so nothing above {rate // 2} Hz can be there", TOOL_SIG)
        return pd.Series(True, index=f.index)
    if rate / 2 <= NARROW_HZ + 1000:
        return flag_all
    fs = f[f["rolloff99_hz"].notna()]
    raw = (fs["rolloff99_hz"] <= NARROW_HZ) & (fs["above4k_db"] <= cut)
    flag = raw.astype(float).rolling(5, center=True, min_periods=1).mean() >= 0.5
    flag_all[fs.index] = raw
    for a, b in merge_seconds(fs, flag, 10.0, 3.0, consecutive=True):
        g = fs[(fs["second"] >= a) & (fs["second"] < b)]
        share = float(raw[g.index].mean())
        add(rec, a, b, "narrowband", round(float(g["rolloff99_hz"].median())), "Hz", round(share, 2),
            (b - a) < 10 or share < 0.8,
            f"{share:.0%} of its {len(g)} speech seconds narrowband over {b - a:.0f} s: 99% of the speech energy "
            f"below {g['rolloff99_hz'].median():.0f} Hz (median) and {-g['above4k_db'].median():.0f} dB less energy "
            f"above 4 kHz than below (this data set's cut {cut:.0f} dB), file rate {rate} Hz; recording band "
            f"{edge:.0f} Hz", TOOL_SIG)
    return flag_all


def dominant_speaker(turns: pd.DataFrame, a: float, b: float) -> str | None:
    """The speaker (pyannote turn label) who talks longest between a and b, if any."""
    if turns is None or turns.empty:
        return None
    ov = (np.minimum(turns["end"], b) - np.maximum(turns["start"], a)).clip(lower=0)
    if ov.max() <= 0:
        return None
    return str(turns.loc[ov.idxmax(), "value"])


def zscores(x: pd.Series, groups: pd.Series, min_n: int = 10) -> pd.Series:
    """z-score of each value within its group (NaN where the group has fewer than min_n)."""
    g = x.groupby(groups)
    mean, sd, n = g.transform("mean"), g.transform("std"), g.transform("size")
    return ((x - mean) / sd).where((n >= min_n) & (sd > 0))


def collect(out_dir: Path, limit: int | None) -> None:
    """Join every recording's version-2 part, add what needs more than one recording, and write
    out_dir/spans-voice.csv.gz, frames-voice.csv.gz, rates-voice.csv.gz and
    recordings-voice.csv.gz. With --limit, only the first N recordings with a part (testing).
      - Fast / slow speech: each ~5 s stretch's syllable rate as a z-score within its recording
        (labelled when |z| > 1.28, about the 10% tails) and, where parts/speakers exists, within
        its speaker (the pyannote speaker talking longest in it); also its percentile within
        data set x band class (narrowband or wideband).
      - Narrowband: each data set's above-4 kHz cut from the valley of its distribution
        (valley_cut(); -45 dB if there is no clear valley); files at 8 kHz or less are
        narrowband throughout; "uncertain" from the stretch's own length and share.
      - Pitch (where the card run has reached): the three pitch columns, and two flags per
        second: pitch_octave_jump (|log2(pitch / running 30 s median)| > 0.75; the running
        median is taken within speaker when parts/speakers exists, else over the recording,
        where a change from a man to a woman can look like a jump) and pitch_suspect (an octave
        jump, or a narrowband second, where the fundamental may be missing).
      - Loudness: speech_level_vs_recording_db, each second's speech level against the
        recording's median speech level.
      - Clipping triage, one row a recording: the histogram check (hist_excess >= 5) and the
        peaks (do the loud seconds' peaks pile up at one ceiling, or spread smoothly?). Either
        one gives a "clipped recording" span; it is uncertain unless both agree."""
    parts = FULL / "parts" / FAMILY
    todo = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
    have = todo[[(parts / f"{f}.{PART_VERSION}.spans.csv").exists() for f in todo["file"]]]
    if limit:
        have = have.head(limit)
    print(f"{len(have)} of {len(todo)} recordings have a {PART_VERSION} part", flush=True)
    read = lambda f, kind: pd.read_csv(parts / f"{f}.{PART_VERSION}.{kind}.csv", dtype={"recording": str})  # noqa: E731
    infos = pd.concat([read(f, "info") for f in have["file"]], ignore_index=True)
    infos = infos.drop(columns=[c for c in ["corpus", "part"] if c in infos]).merge(
        have[["recording", "corpus", "part", "file"]], on="recording")

    # Pass 1: frames (with pitch and speakers) and each data set's narrowband cut.
    frames, turns = {}, {}
    for job in have.to_dict("records"):
        fr = read(job["file"], "frames")
        pitch_part = FULL / "parts" / "pitch" / f"{job['file']}.frames.csv"
        if pitch_part.exists():
            fr = fr.merge(pd.read_csv(pitch_part).drop(columns="recording"), on="second", how="left")
        spk = FULL / "parts" / "speakers" / f"{job['file']}.spans.csv"
        if spk.exists():
            t = pd.read_csv(spk, dtype={"recording": str, "value": str})
            turns[job["file"]] = t[t["label"] == "turn"].reset_index(drop=True)
        frames[job["file"]] = fr
    cuts = {}
    for corpus, g in have.groupby("corpus"):
        vals = np.concatenate([frames[f].loc[frames[f]["speech_s"] >= 0.5, "above4k_db"].to_numpy(float)
                               for f in g["file"]])
        cuts[corpus] = valley_cut(vals)
        print(f"{corpus:<10} narrowband cut: {cuts[corpus][0]:.0f} dB ({cuts[corpus][1]})", flush=True)

    # Pass 2: per recording.
    spans, rates_all, rec_rows = [], [], []
    for job in have.to_dict("records"):
        f, info = frames[job["file"]], infos[infos["file"] == job["file"]].iloc[0]
        rec, rate = job["recording"], int(info["rate"])
        s = read(job["file"], "spans")
        s = s[s["label"] != "narrowband"]
        new = []
        add = adder(new)
        nb = narrowband_spans_v2(add, rec, f, cuts[job["corpus"]][0], rate, float(info["band_hz"]))
        f["narrowband"] = nb.to_numpy()
        f["speech_level_vs_recording_db"] = (f["speech_level_lufs"] - info["speech_median_lufs"]).round(1)
        tr = turns.get(job["file"])
        if tr is not None:
            f["speaker"] = [dominant_speaker(tr, sec, sec + 1) for sec in f["second"]]
        if "f0_median_hz" in f:
            grp = f["speaker"].fillna("?") if "speaker" in f else pd.Series("all", index=f.index)
            run = f["f0_median_hz"].groupby(grp).transform(
                lambda x: x.rolling(31, center=True, min_periods=5).median())
            f["pitch_octave_jump"] = (np.abs(np.log2(f["f0_median_hz"] / run)) > OCTAVE_JUMP) & f["f0_median_hz"].notna()
            f["pitch_suspect"] = f["pitch_octave_jump"] | (f["narrowband"] & f["f0_median_hz"].notna())

        # Fast / slow speech from the within-recording z-score.
        r = read(job["file"], "rates")
        if len(r):
            r["speaker"] = [dominant_speaker(tr, a, b) for a, b in zip(r["start"], r["end"])] if tr is not None else None
            nb_s = f.set_index("second")["narrowband"]
            r["band_class"] = ["narrowband" if nb_s.reindex(np.arange(int(a), int(np.ceil(b)), dtype=float)).mean() >= 0.5
                               else "wideband" for a, b in zip(r["start"], r["end"])]
            r["z_recording"] = zscores(r["rate"], pd.Series(rec, index=r.index))
            r["z_speaker"] = zscores(r["rate"], r["speaker"]) if tr is not None else np.nan
            rates_all.append(r)
        # Clipping triage.
        loud = f["peak_abs"].dropna()
        ceiling = float(loud.max()) if len(loud) else np.nan
        loud = loud[loud >= 0.5 * ceiling]
        at_ceiling = int((loud >= 0.995 * ceiling).sum())
        pile = at_ceiling / max(1, len(loud))
        by_peaks = at_ceiling >= CEILING_MIN and pile >= CEILING_PILE
        by_hist = pd.notna(info["hist_excess"]) and info["hist_excess"] >= HIST_CLIP
        if by_peaks or by_hist:
            add(rec, float(f["second"].min()), float(f["second"].max()) + 1, "clipped recording", round(ceiling, 4),
                "ceiling |x|", None, not (by_peaks and by_hist),
                f"amplitude histogram: {info['hist_excess']} x the expected samples in the top 1% "
                f"({'clipped' if by_hist else 'natural'} by the >= {HIST_CLIP:g} rule); peaks: {at_ceiling} of "
                f"{len(loud)} loud seconds ({pile:.0%}) peak within 0.5% of the ceiling {ceiling:.3f} "
                f"({'pile-up' if by_peaks else 'spread smoothly'}); {info['flat_runs']} flat tops", TOOL_SIG)
        rec_rows.append({**info.to_dict(), "narrowband_cut_db": cuts[job["corpus"]][0],
                         "narrowband_share": round(float(f.loc[f["speech_s"] >= 0.5, "narrowband"].mean()), 3),
                         "ceiling": ceiling, "seconds_at_ceiling": at_ceiling, "ceiling_pile_share": round(pile, 3),
                         "clipped_by_histogram": by_hist, "clipped_by_peaks": by_peaks,
                         "pitch_seconds": int(f["f0_median_hz"].notna().sum()) if "f0_median_hz" in f else 0,
                         "pitch_suspect_share": round(float(f.loc[f["f0_median_hz"].notna(), "pitch_suspect"].mean()), 3)
                         if "f0_median_hz" in f and f["f0_median_hz"].notna().any() else None})
        spans += [s, pd.DataFrame(new, columns=SPAN_COLUMNS)]

    rates = pd.concat(rates_all, ignore_index=True) if rates_all else pd.DataFrame()
    if len(rates):
        rates["pct_in_dataset_band"] = rates.groupby(["corpus", "band_class"])["rate"].rank(pct=True).round(3)
        extra = []
        add = adder(extra)
        for row in rates[rates["z_recording"].abs() > Z_CUT].itertuples():
            fast = row.z_recording > 0
            add(row.recording, row.start, row.end, "fast speech" if fast else "slow speech", round(row.rate, 2),
                "syllables/s of speech", None, True,
                f"UNVALIDATED syllable-nuclei count (custom measure; filled pauses count): {row.nuclei} nuclei in "
                f"{row.speech_s:.1f} s of Silero speech = {row.rate:.2f}/s, z = {row.z_recording:+.2f} within the "
                f"recording (cut {Z_CUT}), z = {row.z_speaker:+.2f} within speaker {row.speaker}; "
                f"{row.pct_in_dataset_band:.0%} percentile in {row.corpus} {row.band_class}", FULL_TOOL)
        spans.append(pd.DataFrame(extra, columns=SPAN_COLUMNS))
    out_dir.mkdir(parents=True, exist_ok=True)
    spans = pd.concat(spans, ignore_index=True)
    spans.to_csv(out_dir / f"spans-{FAMILY}.csv.gz", index=False)
    pd.concat(frames.values(), ignore_index=True).to_csv(out_dir / f"frames-{FAMILY}.csv.gz", index=False)
    rates.to_csv(out_dir / f"rates-{FAMILY}.csv.gz", index=False)
    pd.DataFrame(rec_rows).to_csv(out_dir / f"recordings-{FAMILY}.csv.gz", index=False)
    print(spans.groupby("label").size().to_string(), flush=True)
    print(f"{len(spans)} spans; pitch for {sum('f0_median_hz' in f for f in frames.values())} of {len(have)} "
          f"recordings, speakers for {len(turns)}; wrote {out_dir}", flush=True)


SPAN_COLUMNS = ["recording", "start", "end", "family", "label", "value", "unit",
                "confidence", "uncertain", "reason", "tool"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--cpu", action="store_true", help="never use the GPU")
    parser.add_argument("--full", action="store_true", help="every recording, whole, processor only, no pitch")
    parser.add_argument("--full-pitch", action="store_true", help="every recording, pitch only, on the card")
    parser.add_argument("--collect", action="store_true", help="join the full run's parts, add fast/slow spans")
    parser.add_argument("--limit", type=int, help="with --full or --collect: stop after N recordings")
    parser.add_argument("--out", type=Path, default=FULL, help="with --collect: where to write")
    args = parser.parse_args()
    if args.full:
        return full_run(args.limit)
    if args.full_pitch:
        return full_pitch_run(args.limit)
    if args.collect:
        return collect(args.out, args.limit)
    free = gpu_free_gb()
    use_gpu = (not args.cpu) and free >= 3.0
    if use_gpu:
        import torch  # noqa: PLC0415
        use_gpu = torch.cuda.is_available()
    print(f"GPU free {free:.1f} GB -> pitch on the {'GPU (with gpu.lock)' if use_gpu else 'processor'}", flush=True)
    import huggingface_hub  # noqa: PLC0415
    huggingface_hub.hf_hub_download("maxrmorrison/fcnf0-plus-plus", "fcnf0++.pt")   # fetch before locking

    sample = pd.read_csv(OUT / "sample.csv", dtype={"recording": str, "file": str})
    speech = pd.read_csv(OUT / "spans-speech.csv", dtype={"recording": str})
    timing = {k: 0.0 for k in ["pitch", "loudness", "clipping", "bandwidth", "syllables"]}
    frames, extras = [], {}
    for _, row in sample.iterrows():
        t = time.perf_counter()
        f, ex = measure(row, speech, use_gpu, timing)
        frames.append(f)
        extras[row["recording"]] = ex
        print(f"{row['corpus']:<10} {row['recording']:<22} {time.perf_counter() - t:5.1f} s  "
              f"band {ex['edge']:.0f} Hz  {ex['what']}", flush=True)
    frames = pd.concat(frames, ignore_index=True)
    spans, thresholds = make_spans(sample, frames, extras)
    frames.to_csv(OUT / "frames-voice.csv", index=False)
    spans.to_csv(OUT / "spans-voice.csv", index=False)

    hours = sum(ex["seconds"] for ex in extras.values()) / 3600
    gpu_note = f"GPU ({STATS['pitch_cpu_excerpts']} excerpts fell back to CPU)" if use_gpu else "CPU"
    pd.DataFrame([{"measure": k, "device": (gpu_note if k == "pitch" else "CPU"),
                   "seconds": round(v, 1), "seconds_per_audio_hour": round(v / hours, 1)}
                  for k, v in timing.items()]).to_csv(OUT / "voice-timing.csv", index=False)
    for corpus, (slow, fast, med, n) in thresholds.items():
        print(f"{corpus:<10} syllable rate: median {med:.2f}/s, slow < {slow:.2f}, fast > {fast:.2f} ({n} stretches)")
    print(f"{len(frames)} seconds, {len(spans)} spans; wrote {OUT}")


if __name__ == "__main__":
    main()
