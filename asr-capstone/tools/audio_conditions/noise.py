"""Audio-condition labels, noise and room: how loud is the noise, and how echoey is the room?

The question: in each second of a recording, how far does the speech stand above the
background noise (signal-to-noise ratio, SNR, in dB), and how much echo is there (C50, in
dB)? Stretches with low SNR or strong echo are places where an engine may struggle, so later
analyses line these labels up against the engines' errors. The labels come from the AUDIO
ONLY (see findings/audio-conditions/README.md).

The tool is Brouhaha (Lavechin et al. 2023, ASRU), the MIT checkpoint in its GitHub repo
(models/best/checkpoints/best.ckpt), not the gated copy on Hugging Face. For every ~17 ms
frame it gives three things at once:
  - a speech probability (a second speech detector, to compare with Silero);
  - SNR in dB: how much louder the speech is than the noise (higher = cleaner);
  - C50 in dB: the energy of the first 50 ms of sound against the echo that follows
    (higher = drier, less echo; 0 dB means as much echo as direct sound).
Brouhaha was trained on clean speech mixed with noise and room echo by computer, so on real
recordings (telephone calls, old tape) its SNR and C50 are RELATIVE indicators - good for
"this stretch is noisier than that one", not calibrated measurements.

SNR and C50 only mean something where someone is talking, so each second's SNR and C50 are
averaged over the frames Brouhaha is fairly sure are speech (probability >= 0.78, the
cut-off Brouhaha's own pipeline uses, tuned on its development set); a second with no such
frame gets NaN. A lower cut-off lets pauses in: in the pilot Brouhaha's probability was
above 0.9 in most seconds Silero called silent.

Labels (see THRESHOLDS below for why these numbers):
  "low SNR"        seconds with mean SNR under 10 dB, merged into runs;
  "very low SNR"   the same under 5 dB (these runs sit inside "low SNR" runs);
  "reverberant"    seconds with mean C50 under 10 dB.
A run may bridge up to 2 seconds with no speech. value = mean dB over the run;
confidence = Brouhaha's mean speech probability over the run (SNR and C50 are only
trustworthy on speech); uncertain = the run is under 3 s or that probability is under 0.7.

It also prints how often Brouhaha's speech detector agrees with Silero's, second by second
(each says "speech" when its mean probability over the second is above 0.5;
frames-speech.csv holds Silero's), per data set, with Cohen's kappa.

What it writes, to findings/audio-conditions/pilot/:
  frames-noise.csv  one row per second: recording, second (seconds from the start of the
                    recording), bh_speech_prob_mean, bh_speech_share (share of frames with
                    probability >= 0.78), snr_db, c50_db (means over those speech frames,
                    NaN where there are none).
  spans-noise.csv   the labelled runs, in the shared format.

How to run (from asr-capstone/, in the `brouhaha` environment, never the project's .venv):
    D:\\audio-labels-env\\venvs\\brouhaha\\Scripts\\python.exe tools/audio_conditions/noise.py
    ... noise.py --cpu        # never use the graphics card
    ... noise.py --full       # every recording (see "The full run" below)
    ... noise.py --full --limit 1                  # a test on the first recording to do
    ... noise.py --collect [--limit N] [--out DIR] # join the full run's parts

In the pilot, the graphics card is used only if nvidia-smi reports at least 3 GB free, and
only while this script holds D:/audio-labels-env/gpu.lock.

The full run (--full) reads D:/scotus-corpus/experiments/audio-conditions/full/list.csv (all
recordings; written by prepare.py --full) and works on each recording whose whole-recording
16 kHz WAV (full/audio/<file>_16k.wav) exists and whose part does not. It writes
full/parts/noise/<file>.frames.csv and .spans.csv, through a temporary name and a rename, so
a stopped run can simply be started again. When a pass finds nothing to do it waits 60 s and
looks again, and stops once full/prepare.done exists and nothing is left. A recording that
fails is logged as FAILED and skipped. The settings are the pilot's (Brouhaha's 6 s window,
moved 0.6 s at a time): on the first recording, with the card free, it took 21 s per audio
hour, about 4 hours for the ~630 hours, so the cheaper 3 s step was not needed. (With other
families on the card at once, 60-70 s per audio hour.) Other families share the
card, so the full run does not hold gpu.lock; before each recording it waits until at least
3 GB is free. It uses two processor threads, as other runs share the processor.

Each full-run part also keeps Brouhaha's own frame-level output, as the repo's `apply` does:
full/parts/noise/<file>.frames.npz (compressed; time in seconds from the start of the
recording as float32, speech_prob, snr_db and c50_db as float16, one value every ~16.9 ms).
A recording counts as done only when its .spans.csv AND .npz exist, so parts written before
the .npz was added (9 Dec) are done again.

--collect joins the parts into full/spans-noise.csv.gz and full/frames-noise.csv.gz (or into
--out), and there re-judges the labels from the .npz frames, because Brouhaha's own speech
detector over-calls (in the pilot a third of its low-SNR seconds were seconds Silero called
non-speech):
  - A frame's SNR and C50 count only when Brouhaha's speech probability is >= 0.78 AND
    Silero (parts/speech/<file>.frames.csv, speech_prob_mean >= 0.5) or pyannote
    (parts/speakers/<file>.frames.csv, speech_s >= 0.5, when that part exists) hears speech
    in that second. SNR frames are capped at 30 dB, the top of Brouhaha's training range, so
    a very clean stretch cannot pull an average up without limit.
  - "low SNR" / "very low SNR" are rebuilt from those agreed seconds (column snr_db_agreed in
    the frames; also other_speech). confidence = the mean of Silero's probability and
    pyannote's speech share over the run; "speech doubtful" (uncertain) when that is under 0.7.
  - "reverberant" is judged per recording ("reverberant recording": mean C50 over all agreed
    speech frames under 10 dB) and per speaker where speaker turns exist ("reverberant
    speaker": one span per turn of a speaker whose mean C50 over agreed, non-overlapped speech
    is under 10 dB), not per second, because Brouhaha's C50 was trained and checked per
    utterance or room. The per-second c50_db stays in the frames. Uncertain under 60 s of
    agreed speech (recording) or 10 s (speaker).
  - A "reverberant" span is also marked uncertain when it falls on narrowband (telephone-band)
    audio - a span of the voice family's "narrowband" label, or a recording whose whole band
    is 4.5 kHz or less (full/parts/voice/<file>.spans.csv) - because in the pilot the low C50
    values all came from tape or telephone audio, where cutting the band seems to pull C50
    down as well as echo does.
It also prints Brouhaha's agreement with Silero per data set, and medians per data set.
"""
from __future__ import annotations

import argparse
import math
import os
import subprocess
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
import soundfile as sf

CAPSTONE = Path(__file__).resolve().parents[2]
OUT = CAPSTONE / "findings" / "audio-conditions" / "pilot"
AUDIO = Path("D:/scotus-corpus/experiments/audio-conditions/pilot/audio")
CHECKPOINT = Path("D:/audio-labels-env/download/brouhaha-vad/models/best/checkpoints/best.ckpt")
GPU_LOCK = Path("D:/audio-labels-env/gpu.lock")
FULL = Path(os.environ.get("AUDIO_CONDITIONS_DIR",
                           "D:/scotus-corpus/experiments/audio-conditions/full"))
FAMILY = "noise"
RATE = 16000
MIN_FREE_MB = 3072       # free card memory needed before a recording starts
NARROW_BAND_HZ = 4500    # a recording band this low is telephone-band (voice.py's rule)
SNR_CAP = 30.0           # --collect: SNR frames capped here (the top of the training range)
MIN_RECORDING_S = 60.0   # --collect: less agreed speech than this, a recording's C50 is uncertain
MIN_SPEAKER_S = 10.0     # --collect: ... and a speaker's
SPAN_COLUMNS = ["recording", "start", "end", "family", "label", "value", "unit", "confidence",
                "uncertain", "reason", "tool"]

#: THRESHOLDS.
#: SNR: the classic noisy-speech recognition test (Aurora-2) mixes speech and noise at 20,
#: 15, 10, 5, 0 and -5 dB, and recognisers' accuracy falls off steeply below 10 dB; at 5 dB
#: the noise is within a few dB of the speech. So under 10 dB is "low", under 5 dB "very low".
#: C50: 0 dB means as much late echo as early sound, which is poor clarity for speech; a
#: close microphone in an ordinary room gives C50 well above 20 dB. Under 10 dB is taken as
#: clearly echoey for recorded speech. All three are judged against Brouhaha's own numbers,
#: which on real audio are relative, not calibrated.
SNR_LOW = 10.0
SNR_VERY_LOW = 5.0
C50_LOW = 10.0
SPEECH_FRAME = 0.78      # a frame counts as speech at this probability (Brouhaha's onset)
MAX_GAP_S = 2            # seconds with no speech a run may bridge
MIN_SURE_S = 3           # runs shorter than this are uncertain
MIN_SURE_PROB = 0.7      # ... and so are runs where speech is doubtful
TOOL = "Brouhaha (brouhaha-vad, MIT checkpoint models/best) on pyannote.audio 3.3"
CAVEAT = ("Brouhaha was trained on synthetic mixtures, so on real audio this is a relative "
          "indicator, not a calibrated measurement")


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


# ---------------------------------------------------------------- Brouhaha
def load_model(device: str):
    import torch  # noqa: PLC0415
    from pyannote.audio import Model  # noqa: PLC0415
    from pyannote.audio.core.model import Introspection  # noqa: PLC0415
    from pyannote.audio.core.task import Problem, Resolution, Specifications  # noqa: PLC0415
    from brouhaha.inference import BrouhahaInference  # noqa: PLC0415
    # Torch 2.6+ loads only plain tensors unless told otherwise. The checkpoint also holds
    # these five small pyannote/torch objects (torch.serialization.
    # get_unsafe_globals_in_checkpoint lists them), so exactly these are allowed - not
    # weights_only=False, which would allow anything.
    allowed = [Problem, Introspection, torch.torch_version.TorchVersion, Resolution,
               Specifications]
    with torch.serialization.safe_globals(allowed):
        model = Model.from_pretrained(CHECKPOINT, strict=False)
    return BrouhahaInference(model, device=torch.device(device))


def run_brouhaha(inference, audio: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Frame times (centre, seconds into the excerpt) and a (frames, 3) array: speech
    probability, SNR dB, C50 dB."""
    import torch  # noqa: PLC0415
    out = inference({"waveform": torch.from_numpy(audio[None, :].astype("float32")),
                     "sample_rate": RATE, "uri": "excerpt"})
    sw = out.sliding_window
    times = sw.start + sw.step * np.arange(len(out.data)) + sw.duration / 2
    return times, np.asarray(out.data, dtype="float64")


def per_second(rec: str, start: float, n_seconds: int, times: np.ndarray,
               data: np.ndarray) -> pd.DataFrame:
    rows = []
    sec = np.floor(times).astype(int)
    for s in range(n_seconds):
        d = data[sec == s]
        if not len(d):
            rows.append(dict(recording=rec, second=round(start + s, 1)))
            continue
        speech = d[:, 0] >= SPEECH_FRAME
        rows.append(dict(recording=rec, second=round(start + s, 1),
                         bh_speech_prob_mean=round(float(d[:, 0].mean()), 3),
                         bh_speech_share=round(float(speech.mean()), 3),
                         snr_db=round(float(d[speech, 1].mean()), 2) if speech.any() else np.nan,
                         c50_db=round(float(d[speech, 2].mean()), 2) if speech.any() else np.nan))
    return pd.DataFrame(rows, columns=["recording", "second", "bh_speech_prob_mean",
                                       "bh_speech_share", "snr_db", "c50_db"])


# ---------------------------------------------------------------- labels
def runs(f: pd.DataFrame, column: str, below: float) -> list[pd.DataFrame]:
    """Runs of seconds with `column` under `below`, bridging up to MAX_GAP_S seconds that
    have no speech (NaN). A measured second at or above the threshold ends a run."""
    out, current, gap = [], [], 0
    for _, r in f.iterrows():
        v = r[column]
        if pd.notna(v) and v < below:
            current.append(r)
            gap = 0
        elif pd.isna(v) and current and gap < MAX_GAP_S:
            gap += 1
        else:
            if current:
                out.append(pd.DataFrame(current))
            current, gap = [], 0
    if current:
        out.append(pd.DataFrame(current))
    return out


def label(frames: pd.DataFrame) -> list[dict]:
    rows = []
    tiers = [("very low SNR", "snr_db", SNR_VERY_LOW, "SNR"),
             ("low SNR", "snr_db", SNR_LOW, "SNR"),
             ("reverberant", "c50_db", C50_LOW, "C50")]
    for rec, f in frames.groupby("recording", sort=False):
        f = f.sort_values("second")
        for name, column, below, what in tiers:
            for g in runs(f, column, below):
                start, end = float(g["second"].min()), float(g["second"].max()) + 1.0
                value = float(g[column].mean())
                prob = float(g["bh_speech_prob_mean"].mean())
                why = []
                if end - start < MIN_SURE_S:
                    why.append(f"under {MIN_SURE_S} s long")
                if prob < MIN_SURE_PROB:
                    why.append(f"speech doubtful (Brouhaha probability {prob:.2f})")
                reason = (f"{len(g)} speech second(s) with Brouhaha {what} under {below:.0f} dB, "
                          f"mean {value:.1f} dB (range {g[column].min():.1f} to "
                          f"{g[column].max():.1f}); {CAVEAT}")
                if why:
                    reason += "; uncertain: " + ", ".join(why)
                rows.append(dict(recording=rec, start=round(start, 2), end=round(end, 2),
                                 family=FAMILY, label=name, value=round(value, 1),
                                 unit=f"dB ({what})", confidence=round(prob, 3),
                                 uncertain=bool(why), reason=reason, tool=TOOL))
    return rows


def agreement(frames: pd.DataFrame, sample: pd.DataFrame,
              silero: pd.DataFrame | None = None) -> pd.DataFrame:
    """Second-by-second agreement of Brouhaha's and Silero's speech detectors."""
    if silero is None:
        silero = pd.read_csv(OUT / "frames-speech.csv", dtype={"recording": str})
    both = frames.merge(silero[["recording", "second", "speech_prob_mean"]],
                        on=["recording", "second"], how="inner")
    both = both.merge(sample[["recording", "corpus"]], on="recording")
    both = both.dropna(subset=["bh_speech_prob_mean", "speech_prob_mean"])
    rows = []
    for corpus, g in list(both.groupby("corpus")) + [("all", both)]:
        b = g["bh_speech_prob_mean"].to_numpy() > 0.5
        s = g["speech_prob_mean"].to_numpy() > 0.5
        agree = float((b == s).mean())
        chance = b.mean() * s.mean() + (1 - b.mean()) * (1 - s.mean())
        kappa = (agree - chance) / (1 - chance) if chance < 1 else np.nan
        rows.append(dict(corpus=corpus, seconds=len(g), brouhaha_speech=round(b.mean(), 3),
                         silero_speech=round(s.mean(), 3), agree=round(agree, 3),
                         kappa=round(kappa, 3), only_brouhaha=int((b & ~s).sum()),
                         only_silero=int((s & ~b).sum())))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- the full run
def write_part(table: pd.DataFrame, path: Path) -> None:
    """Write through a temporary name and a rename, so a part on disk is always complete."""
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")   # own name: two workers may meet
    table.to_csv(tmp, index=False)
    os.replace(tmp, path)


def part_done(parts: Path, file: str) -> bool:
    """A recording is done when its spans AND its frame-level .npz are there (parts written
    before 9 Dec's change have no .npz, so they are done again)."""
    return (parts / f"{file}.spans.csv").exists() and (parts / f"{file}.frames.npz").exists()


def wait_for_card() -> int:
    """Wait until the card has MIN_FREE_MB free (other families share it); return free MB."""
    while True:
        free = free_gpu_mb()
        if free >= MIN_FREE_MB:
            return free
        print(f"  card has {free} MB free, under {MIN_FREE_MB}; waiting 30 s", flush=True)
        time.sleep(30)


def full_run(limit: int | None, cpu: bool, reverse: bool = False) -> None:
    """--reverse walks the list from the end, so a second worker can run beside the first
    (9 Dec 2026, for the overnight run); they meet in the middle, where at worst one recording
    is done twice, each worker writing through its own temporary names."""
    import torch  # noqa: PLC0415
    torch.set_num_threads(2)
    parts = FULL / "parts" / FAMILY
    parts.mkdir(parents=True, exist_ok=True)
    device = "cuda" if (not cpu and torch.cuda.is_available()) else "cpu"
    inference = load_model(device)
    print(f"Brouhaha on {device}; parts in {parts}", flush=True)
    failed: set[str] = set()
    done_now, audio_s, compute_s = 0, 0.0, 0.0
    while True:
        jobs = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
        prepared = (FULL / "prepare.done").exists()   # read before the pass, so nothing is missed
        did = 0
        for row in (list(jobs.itertuples())[::-1] if reverse else jobs.itertuples()):
            wav = FULL / "audio" / f"{row.file}_16k.wav"
            spans_path = parts / f"{row.file}.spans.csv"
            if row.file in failed or part_done(parts, row.file) or not wav.exists():
                continue
            if limit is not None and done_now >= limit:
                break
            try:
                free = wait_for_card() if device == "cuda" else 0
                audio, rate = sf.read(wav, dtype="float32")
                assert rate == RATE, rate
                if audio.ndim > 1:
                    audio = audio.mean(axis=1)
                if device == "cuda":
                    torch.cuda.reset_peak_memory_stats()
                t = time.time()
                times, data = run_brouhaha(inference, audio)
                took = time.time() - t
                start = float(row.excerpt_start)
                frames = per_second(row.recording, start, math.ceil(len(audio) / RATE),
                                    times, data)
                spans = pd.DataFrame(label(frames), columns=SPAN_COLUMNS)
                write_part(frames, parts / f"{row.file}.frames.csv")
                npz_tmp = parts / f"{row.file}.frames.npz.{os.getpid()}.tmp"
                with open(npz_tmp, "wb") as fh:   # Brouhaha's own frames, for --collect
                    np.savez_compressed(fh, time=(start + times).astype("float32"),
                                        speech_prob=data[:, 0].astype("float16"),
                                        snr_db=data[:, 1].astype("float16"),
                                        c50_db=data[:, 2].astype("float16"))
                os.replace(npz_tmp, parts / f"{row.file}.frames.npz")
                write_part(spans, spans_path)     # written last: it marks the part done
                peak = torch.cuda.max_memory_allocated() / 2**20 if device == "cuda" else 0
                hours = len(audio) / RATE / 3600
                audio_s += len(audio) / RATE
                compute_s += took
                done_now += 1
                did += 1
                print(f"{row.corpus:<10} {row.recording:<28} {hours * 60:6.1f} min, {took:6.1f} s "
                      f"= {took / hours:4.0f} s per audio hour; card {free} MB free before, "
                      f"peak {peak:.0f} MB; {len(spans)} spans", flush=True)
            except Exception:  # noqa: BLE001 - log it and go on
                failed.add(row.file)
                print(f"FAILED {row.recording} ({row.file}):\n{traceback.format_exc()}", flush=True)
                if device == "cuda":
                    torch.cuda.empty_cache()
        if limit is not None and done_now >= limit:
            break
        if did == 0:
            left = [r.file for r in jobs.itertuples()
                    if r.file not in failed and not part_done(parts, r.file)]
            if prepared:
                if left:
                    print(f"prepare.done is there but {len(left)} recording(s) have no WAV: "
                          f"{', '.join(left[:10])}", flush=True)
                break
            time.sleep(60)
    hours = audio_s / 3600
    rate_txt = f"{compute_s / hours:.0f} s of compute an audio hour" if hours else "nothing done"
    print(f"\nThis run: {done_now} recordings, {hours:.2f} h of audio, {compute_s:.0f} s "
          f"({rate_txt}); {len(failed)} failed{': ' + ', '.join(sorted(failed)) if failed else ''}",
          flush=True)


def narrowband_mask(spans: pd.DataFrame, voice_dir: Path) -> pd.Series:
    """True for each span lying on narrowband audio by the voice family.

    Reads the voice family's COLLECTED spans (full/spans-voice.csv.gz) when they exist: the
    full run decides "narrowband" only at voice's collect step, and its parts are named
    <file>.v2.spans.csv, so the old per-file lookup below found stale version-1 parts for 174
    recordings and no narrowband at all (fixed 10 Dec 2026). The per-file lookup is kept for
    the pilot."""
    out = pd.Series(False, index=spans.index)
    collected = FULL / "spans-voice.csv.gz"
    voice_all = (pd.read_csv(collected, dtype={"recording": str}, low_memory=False)
                 if collected.exists() else None)
    by_rec = dict(tuple(voice_all.groupby("recording"))) if voice_all is not None else {}
    for (file, rec), idx in spans.groupby(["file", "recording"]).groups.items():
        if voice_all is not None:
            if rec not in by_rec:
                continue
            v = by_rec[rec]
        else:
            path = voice_dir / f"{file}.spans.csv"
            if not path.exists():
                continue
            v = pd.read_csv(path, dtype={"recording": str})
        band = v[v["label"] == "recording band"]
        if len(band) and float(band["value"].iloc[0]) <= NARROW_BAND_HZ:
            out[idx] = True
            continue
        narrow = v[v["label"] == "narrowband"]
        for i in idx:
            a, b = spans.at[i, "start"], spans.at[i, "end"]
            out[i] = bool(((narrow["start"] < b) & (narrow["end"] > a)).any())
    return out


def per_second_column(path: Path, column: str, start: float, n: int) -> np.ndarray:
    """One family's per-second column as an array over the recording's n seconds (NaN where
    the part or the second is missing)."""
    out = np.full(n, np.nan)
    if path.exists():
        t = pd.read_csv(path)
        idx = np.round(t["second"].to_numpy(float) - start).astype(int)
        ok = (idx >= 0) & (idx < n)
        out[idx[ok]] = t[column].to_numpy(float)[ok]
    return out


def inside(t: np.ndarray, spans: pd.DataFrame) -> np.ndarray:
    """True for each time in t that falls inside any of the spans."""
    if not len(spans):
        return np.zeros(len(t), dtype=bool)
    s = spans.sort_values("start")
    a = s["start"].to_numpy(float)
    b = np.maximum.accumulate(s["end"].to_numpy(float))   # union of overlapping spans
    i = np.searchsorted(a, t, side="right") - 1
    return (i >= 0) & (t < b[np.clip(i, 0, None)])


def collect_one(row, parts: Path) -> tuple[pd.DataFrame, list[dict], float]:
    """Per-second frames (with the agreed-speech SNR) and SNR + reverberant spans of one
    recording, from its Brouhaha frames masked by Silero's and pyannote's speech."""
    rec, file, start = row.recording, row.file, float(row.excerpt_start)
    z = np.load(parts / f"{file}.frames.npz")
    t = z["time"].astype(float)
    prob, snr, c50 = (z[k].astype(float) for k in ("speech_prob", "snr_db", "c50_db"))
    frames = pd.read_csv(parts / f"{file}.frames.csv", dtype={"recording": str})
    n = len(frames)
    step = float(np.median(np.diff(t))) if len(t) > 1 else 0.0
    sec = np.clip(np.floor(t - start).astype(int), 0, max(n - 1, 0))

    # Another detector's word on each second: Silero (probability >= 0.5) or pyannote
    # (at least half the second in a speaker turn), whichever parts exist.
    silero = per_second_column(FULL / "parts" / "speech" / f"{file}.frames.csv",
                               "speech_prob_mean", start, n)
    pyan_path = FULL / "parts" / "speakers" / f"{file}.frames.csv"
    pyan = per_second_column(pyan_path, "speech_s", start, n)
    have_other = not (np.isnan(silero).all() and np.isnan(pyan).all())
    if have_other:
        other = (np.nan_to_num(silero) >= 0.5) | (np.nan_to_num(pyan) >= 0.5)
        both = np.vstack([silero, pyan])
        counted = (~np.isnan(both)).sum(0)
        support = np.where(counted > 0, np.nansum(both, 0) / np.maximum(counted, 1), np.nan)
    else:
        other, support = np.ones(n, dtype=bool), np.full(n, np.nan)
    keep = (prob >= SPEECH_FRAME) & other[sec]

    count = np.bincount(sec[keep], minlength=n)
    total = np.bincount(sec[keep], weights=np.minimum(snr[keep], SNR_CAP), minlength=n)
    frames["other_speech"] = other
    frames["snr_db_agreed"] = np.where(count > 0, np.round(total / np.maximum(count, 1), 2),
                                       np.nan)
    f = frames.assign(support=support)

    rows = []
    for name, below in [("very low SNR", SNR_VERY_LOW), ("low SNR", SNR_LOW)]:
        for g in runs(f, "snr_db_agreed", below):
            a, b = float(g["second"].min()), float(g["second"].max()) + 1.0
            value = float(g["snr_db_agreed"].mean())
            sup = float(np.nanmean(g["support"])) if g["support"].notna().any() else np.nan
            why = []
            if b - a < MIN_SURE_S:
                why.append(f"under {MIN_SURE_S} s long")
            if not have_other:
                why.append("no Silero or pyannote part to confirm the speech")
            elif sup < MIN_SURE_PROB:
                why.append(f"speech doubtful (Silero/pyannote support {sup:.2f})")
            reason = (f"{len(g)} second(s) where Brouhaha and Silero or pyannote hear speech, "
                      f"with Brouhaha SNR under {below:.0f} dB: mean {value:.1f} dB (frames capped "
                      f"at {SNR_CAP:.0f} dB, the top of the training range); {CAVEAT}")
            if why:
                reason += "; uncertain: " + ", ".join(why)
            rows.append(dict(recording=rec, start=round(a, 2), end=round(b, 2), family=FAMILY,
                             label=name, value=round(value, 1), unit="dB (SNR)",
                             confidence=None if np.isnan(sup) else round(sup, 3),
                             uncertain=bool(why), reason=reason, tool=TOOL))

    # Reverberation: C50 was trained per utterance/room, so it is judged per recording and
    # per speaker, over agreed speech frames, not second by second.
    rec_s = keep.sum() * step
    rec_c50 = float(c50[keep].mean()) if keep.any() else np.nan
    if rec_c50 < C50_LOW:
        why = [] if rec_s >= MIN_RECORDING_S else [f"only {rec_s:.0f} s of agreed speech"]
        rows.append(dict(recording=rec, start=round(start, 2), end=round(start + n, 2),
                         family=FAMILY, label="reverberant recording", value=round(rec_c50, 1),
                         unit="dB (C50)", confidence=None, uncertain=bool(why),
                         reason=(f"mean Brouhaha C50 {rec_c50:.1f} dB over the recording's "
                                 f"{rec_s:.0f} s of agreed speech (under {C50_LOW:.0f} dB); "
                                 f"{CAVEAT}" + ("; uncertain: " + ", ".join(why) if why else "")),
                         tool=TOOL))
    turns_path = FULL / "parts" / "speakers" / f"{file}.spans.csv"
    if turns_path.exists():
        sp = pd.read_csv(turns_path, dtype={"recording": str, "value": str})
        overlap = inside(t, sp[sp["label"] == "overlap"])
        for speaker, turns in sp[sp["label"] == "turn"].groupby("value"):
            m = keep & inside(t, turns) & ~overlap
            spk_s = m.sum() * step
            if not m.any():
                continue
            c = float(c50[m].mean())
            if c >= C50_LOW:
                continue
            why = [] if spk_s >= MIN_SPEAKER_S else [f"only {spk_s:.0f} s of agreed speech"]
            for tr in turns.itertuples():
                rows.append(dict(
                    recording=rec, start=round(tr.start, 2), end=round(tr.end, 2),
                    family=FAMILY, label="reverberant speaker", value=round(c, 1),
                    unit="dB (C50)", confidence=None, uncertain=bool(why),
                    reason=(f"a turn of speaker {speaker}, whose mean Brouhaha C50 over "
                            f"{spk_s:.0f} s of agreed, non-overlapped speech is {c:.1f} dB "
                            f"(under {C50_LOW:.0f} dB); {CAVEAT}"
                            + ("; uncertain: " + ", ".join(why) if why else "")),
                    tool=TOOL))
    return frames, rows, rec_c50


def collect(limit: int | None, out_dir: Path) -> None:
    jobs = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
    parts = FULL / "parts" / FAMILY
    jobs = jobs[[part_done(parts, f) for f in jobs["file"]]]
    if limit is not None:
        jobs = jobs.head(limit)
    frames, rows, rec_c50 = [], [], {}
    for row in jobs.itertuples():
        f, r, c = collect_one(row, parts)
        frames.append(f)
        rows += r
        rec_c50[row.recording] = c
    frames = pd.concat(frames, ignore_index=True)
    spans = pd.DataFrame(rows, columns=SPAN_COLUMNS)
    spans = spans.merge(jobs[["recording", "file", "corpus"]], on="recording", how="left")
    voice_dir = FULL / "parts" / "voice"
    have_voice = ({str(r) for r in pd.read_csv(FULL / "spans-voice.csv.gz", usecols=["recording"],
                                               dtype={"recording": str})["recording"]}
                  if (FULL / "spans-voice.csv.gz").exists()
                  else {f for f in jobs["file"] if (voice_dir / f"{f}.spans.csv").exists()})
    narrow = narrowband_mask(spans, voice_dir) & spans["label"].str.startswith("reverberant")
    spans["uncertain"] = spans["uncertain"].astype(str).str.lower().eq("true")
    for i in spans.index[narrow]:
        if not spans.at[i, "uncertain"]:
            spans.at[i, "reason"] += "; uncertain: narrowband audio"
        else:
            spans.at[i, "reason"] += ", narrowband audio"
        spans.at[i, "reason"] += (" (by the voice family), where cutting the band can pull C50 "
                                  "down as well as echo does")
        spans.at[i, "uncertain"] = True
    out_dir.mkdir(parents=True, exist_ok=True)
    spans[SPAN_COLUMNS].to_csv(out_dir / "spans-noise.csv.gz", index=False)
    frames.to_csv(out_dir / "frames-noise.csv.gz", index=False)
    print(f"{len(jobs)} recordings ({len(have_voice)} with voice parts); {len(spans)} spans, "
          f"{len(frames)} seconds; {int(narrow.sum())} reverberant spans marked narrowband; "
          f"wrote {out_dir}")
    s = spans.assign(seconds=spans["end"] - spans["start"])
    print(s.groupby(["label", "corpus"]).agg(spans=("label", "size"), seconds=("seconds", "sum"),
                                             uncertain=("uncertain", "sum")).to_string())
    fc = frames.merge(jobs[["recording", "corpus"]], on="recording")
    rc = jobs.assign(c50=jobs["recording"].map(rec_c50))
    print("\nMedians per data set: SNR over agreed speech seconds (capped at "
          f"{SNR_CAP:.0f} dB); C50 per recording:")
    print(pd.concat([fc.groupby("corpus")["snr_db_agreed"].median(),
                     rc.groupby("corpus")["c50"].median()], axis=1).round(1).to_string())
    speech_dir = FULL / "parts" / "speech"
    silero = [pd.read_csv(speech_dir / f"{f}.frames.csv", dtype={"recording": str})
              for f in jobs["file"] if (speech_dir / f"{f}.frames.csv").exists()]
    if silero:
        print("\nBrouhaha's speech detector against Silero's, second by second:")
        print(agreement(frames, jobs, pd.concat(silero, ignore_index=True)).to_string(index=False))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--cpu", action="store_true", help="never use the graphics card")
    parser.add_argument("--full", action="store_true", help="every recording in full/list.csv")
    parser.add_argument("--collect", action="store_true", help="join the full run's parts")
    parser.add_argument("--limit", type=int, help="--full: stop after this many recordings; "
                        "--collect: join only the first this many parts")
    parser.add_argument("--out", type=Path, default=FULL, help="--collect: where to write")
    parser.add_argument("--reverse", action="store_true",
                        help="--full: start from the end of the list (a second worker)")
    args = parser.parse_args()
    if args.full:
        return full_run(args.limit, args.cpu, args.reverse)
    if args.collect:
        return collect(args.limit, args.out)
    import torch  # noqa: PLC0415

    sample = pd.read_csv(OUT / "sample.csv", dtype={"recording": str})
    device, locked = "cpu", False
    if not args.cpu and torch.cuda.is_available():
        free = free_gpu_mb()
        if free >= 3072 and take_gpu_lock():
            device, locked = "cuda", True
        print(f"graphics card: {free} MB free; Brouhaha on {device}", flush=True)
    frames, audio_s, compute_s = [], 0.0, 0.0
    try:
        inference = load_model(device)
        for row in sample.itertuples():
            audio, rate = sf.read(AUDIO / f"{row.file}_16k.wav", dtype="float32")
            assert rate == RATE, rate
            if audio.ndim > 1:
                audio = audio.mean(axis=1)
            t = time.time()
            times, data = run_brouhaha(inference, audio)
            compute_s += time.time() - t
            audio_s += len(audio) / RATE
            n_seconds = int(row.excerpt_end - row.excerpt_start)
            frames.append(per_second(str(row.recording), row.excerpt_start, n_seconds,
                                     times, data))
            print(f"{row.corpus:<10} {row.recording:<20} {len(audio) / RATE:6.0f} s audio, "
                  f"{len(data)} frames", flush=True)
    finally:
        if locked:
            GPU_LOCK.unlink(missing_ok=True)

    frames = pd.concat(frames, ignore_index=True)
    frames.to_csv(OUT / "frames-noise.csv", index=False)
    spans = pd.DataFrame(label(frames),
                         columns=["recording", "start", "end", "family", "label", "value",
                                  "unit", "confidence", "uncertain", "reason", "tool"])
    spans.to_csv(OUT / "spans-noise.csv", index=False)

    hours = audio_s / 3600
    print(f"\n{hours:.2f} h of audio in {compute_s:.0f} s on {device} "
          f"({compute_s / hours:.0f} s of compute an hour of audio); {len(spans)} spans")
    f = frames.merge(sample[["recording", "corpus"]], on="recording")
    print("\nMedian over speech seconds, per data set:")
    print(f.groupby("corpus")[["snr_db", "c50_db"]].median().round(1).to_string())
    print("\nSpans per label and data set (count, seconds, uncertain):")
    s = spans.merge(sample[["recording", "corpus"]], on="recording")
    s["seconds"] = s["end"] - s["start"]
    print(s.groupby(["label", "corpus"]).agg(spans=("label", "size"), seconds=("seconds", "sum"),
                                             uncertain=("uncertain", "sum")).to_string())
    print("\nBrouhaha's speech detector against Silero's, second by second:")
    print(agreement(frames, sample).to_string(index=False))


if __name__ == "__main__":
    main()
