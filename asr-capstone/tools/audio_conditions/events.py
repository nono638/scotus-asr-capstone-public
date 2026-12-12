"""Audio-condition labels, sound events: music, laughter, coughs, telephone tones, noise...

The question: besides speech, what else can be heard in each second of the audio? Music
(hold music on a call), laughter, applause, coughing, telephone rings and dial tones,
static, hum, an echoing room, and so on. Later analyses line these up against the places
where the engines go wrong. The labels come from the AUDIO ONLY (see
findings/audio-conditions/README.md).

The tool: PANNs (Kong et al. 2020), the Cnn14_DecisionLevelMax sound-event model trained on
Google's AudioSet (527 sound classes). It reads 32 kHz audio and gives a probability for
every class about 100 times a second. Code from the panns_inference package (MIT); weights
from Zenodo record 3987831 (CC BY 4.0). panns_inference downloads with `wget`, which Windows
lacks, so the checkpoint and AudioSet's class list were downloaded by hand into
D:/audio-labels-env/models/panns/ (URLs below and in pilot/versions/models.txt; the
checkpoint's md5 matches the one Zenodo lists).

What we keep: about forty classes that matter for speech recognition (see KEEP), among them
"Sine wave" (a steady tone) and "Whispering", added after a first look at the pilot. Some are
groups: "music" is the highest probability of AudioSet's Music class and everything under it
(instruments, genres, moods: 146 classes); "laughter" also takes giggles, chuckles, snickers
and belly laughs.

What it writes, to findings/audio-conditions/pilot/:
  frames-events.csv  one row per second of each excerpt (wide): recording, second, then one
                     column per kept class holding the HIGHEST probability PANNs gave that
                     class within the second (0 to 1).
  spans-events.csv   runs of consecutive seconds where a non-speech class reaches 0.2. Value
                     and confidence are the run's mean probability. A run whose highest second
                     stays under 0.5 is marked uncertain (see SPAN_FROM). The reason says
                     whether speech was heard in the same seconds (Silero, from
                     frames-speech.csv, and PANNs' own Speech class).

How to run (from asr-capstone/, in the `tagging` environment, never the project's .venv):
    D:\\audio-labels-env\\venvs\\tagging\\Scripts\\python.exe tools/audio_conditions/events.py
    ... events.py --cpu        # never use the graphics card

The graphics card is used only if nvidia-smi reports at least 3 GB free (an Ollama model
often holds most of it) and only while this script holds D:/audio-labels-env/gpu.lock,
which the tool families share so that only one uses the card at a time.

The full run (added 9 Dec 2026, when Noah approved the card work for all four data sets):
    ... events.py --full              # every recording of full/list.csv, on the card
    ... events.py --full --limit 1    # the same, but stop after one recording (a test)
    ... events.py --collect [--limit N] [--out FOLDER]   # join the parts (see below)
  - works through D:/scotus-corpus/experiments/audio-conditions/full/list.csv in order, taking
    a recording once prepare.py --full has written its 16 kHz copy (audio/<file>_16k.wav), so
    Silero's labels for it exist too; when a pass finds nothing to do it waits 60 s, and it
    stops once prepare.done exists and nothing more can be done;
  - decodes the ORIGINAL file (the list's `audio` column) a minute at a time and resamples it
    to 32 kHz with soxr's streaming resampler (the same "HQ" soxr that librosa used for the
    pilot), never from the 16 kHz copy, which has nothing above 8 kHz; memory does not grow
    with the length of a recording;
  - writes parts/events/<file>.frames.csv (the columns of frames-events.csv, plus
    music_parent: AudioSet's top-level "Music" class alone, index 137, beside the 146-class
    "music" maximum, which raises false alarms from weak classes such as moods, genres and
    jingles) under a temporary name and renames it, so a part that exists is complete and the
    run can be stopped and started again; a part without music_parent counts as not done;
  - shares the card with other tool families: it does NOT hold gpu.lock, but before each
    recording waits until nvidia-smi shows at least 3 GB free; if the card still runs out of
    memory, the recording is tried again a minute later. 2 processor threads; TF32 off.
  - one log line a recording (to full/events.log).
--collect joins the parts (in list order; --limit N takes only the first N parts) into
frames-events.csv.gz (where the 146-class maximum is renamed music_any) and makes
spans-events.csv.gz, in full/ or in --out. "music" spans come from music_parent alone. Each
class has its own threshold in each data set: a span starts at the higher of 0.2 and that
class's 99.5th percentile in that data set, and is confident when some second reaches 0.5;
each span's reason names its rule. Silero's per-second labels come from
parts/speech/<file>.frames.csv.
"""
from __future__ import annotations

import argparse
import gzip
import importlib.util
import os
import subprocess
import sys
import time
import types
from pathlib import Path

import numpy as np
import pandas as pd
import soundfile as sf

CAPSTONE = Path(__file__).resolve().parents[2]
OUT = CAPSTONE / "findings" / "audio-conditions" / "pilot"
AUDIO = Path("D:/scotus-corpus/experiments/audio-conditions/pilot/audio")
MODELS = Path("D:/audio-labels-env/models/panns")
CHECKPOINT = MODELS / "Cnn14_DecisionLevelMax_mAP=0.385.pth"
LABELS_CSV = MODELS / "class_labels_indices.csv"
CHECKPOINT_URL = ("https://zenodo.org/record/3987831/files/"
                  "Cnn14_DecisionLevelMax_mAP%3D0.385.pth?download=1")
LABELS_URL = ("http://storage.googleapis.com/us_audioset/youtube_corpus/v1/csv/"
              "class_labels_indices.csv")
GPU_LOCK = Path("D:/audio-labels-env/gpu.lock")
FAMILY = "events"
RATE = 32000
CHUNK_S = 60            # seconds of audio given to the model at once
FPS = 100               # PANNs frames a second (hop of 320 samples at 32 kHz)

#: Column name -> the AudioSet classes it takes the maximum of. "music" is filled in from
#: the class list (Music and everything after it up to, not including, "Wind").
KEEP = {
    "speech": ["Speech"],
    "conversation": ["Conversation"],
    "narration": ["Narration, monologue"],
    "whispering": ["Whispering"],
    "music": [],
    "laughter": ["Laughter", "Giggle", "Snicker", "Belly laugh", "Chuckle, chortle"],
    "applause": ["Applause"],
    "cheering": ["Cheering"],
    "crowd": ["Crowd"],
    "chatter": ["Chatter"],
    "cough": ["Cough"],
    "throat_clearing": ["Throat clearing"],
    "sneeze": ["Sneeze"],
    "breathing": ["Breathing"],
    "typing": ["Typing"],
    "telephone": ["Telephone"],
    "telephone_bell_ringing": ["Telephone bell ringing"],
    "ringtone": ["Ringtone"],
    "dial_tone": ["Dial tone"],
    "busy_signal": ["Busy signal"],
    "dtmf": ["Telephone dialing, DTMF"],
    "static": ["Static"],
    "hum": ["Hum"],
    "mains_hum": ["Mains hum"],
    "buzz": ["Buzz"],
    "white_noise": ["White noise"],
    "pink_noise": ["Pink noise"],
    "noise": ["Noise"],
    "environmental_noise": ["Environmental noise"],
    "echo": ["Echo"],
    "reverberation": ["Reverberation"],
    "inside_small_room": ["Inside, small room"],
    "inside_large_room": ["Inside, large room or hall"],
    "silence": ["Silence"],
    "beep": ["Beep, bleep"],
    "sine_wave": ["Sine wave"],
    "tick": ["Tick"],
    "clicking": ["Clicking"],
    "door": ["Door"],
    "knock": ["Knock"],
    "vehicle": ["Vehicle"],
    "wind": ["Wind"],
    "wind_noise_mic": ["Wind noise (microphone)"],
    "rain": ["Rain"],
}
#: Classes that are speech itself, so they get no spans of their own.
SPEECH_COLUMNS = {"speech", "conversation", "narration"}

#: Thresholds for spans. PANNs' probabilities are not calibrated, and this decision-level model
#: gives low numbers: in the pilot, Speech itself tops out near 0.85, a test of pure synthetic
#: white noise scored only 0.19 for "White noise", and outside speech only "clicking" (EdAcc)
#: ever passed 0.5. With the usual AudioSet cut of 0.5 almost nothing would be labelled, and
#: with 0.3 only 34 seconds in 2.4 hours. So a run starts at 0.2 (about the white-noise test's
#: score), and it is marked uncertain unless some second in it reaches 0.5: such spans are
#: places to listen, not facts.
SPAN_FROM = 0.2
SURE_FROM = 0.5
TOOL = "PANNs Cnn14_DecisionLevelMax (panns_inference, AudioSet 527 classes, max a second)"
SPAN_COLUMNS = ["recording", "start", "end", "family", "label", "value", "unit", "confidence",
                "uncertain", "reason", "tool"]
FULL = Path(os.environ.get("AUDIO_CONDITIONS_DIR",
                           "D:/scotus-corpus/experiments/audio-conditions/full"))
THREADS = 2              # full run: processor threads (the processor is shared)
NEED_MB = 3072           # full run: free card memory needed before each recording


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


# ---------------------------------------------------------------- the model
def class_table() -> pd.DataFrame:
    return pd.read_csv(LABELS_CSV)   # index, mid, display_name


def column_indices(table: pd.DataFrame, music_parent: bool = False) -> dict[str, list[int]]:
    """Kept column -> AudioSet class indices. music_parent=True (the full run) adds, right after
    "music", a column for AudioSet's top-level "Music" class alone (index 137)."""
    names = list(table["display_name"])
    groups = {}
    for col, classes in KEEP.items():
        groups[col] = classes
        if col == "music":
            groups["music"] = list(names[names.index("Music"):names.index("Wind")])
            if music_parent:
                groups["music_parent"] = ["Music"]
    out = {}
    for col, classes in groups.items():
        missing = [c for c in classes if c not in names]
        if missing:
            raise SystemExit(f"not in AudioSet's class list: {missing}")
        out[col] = [names.index(c) for c in classes]
    return out


def load_model(device: str):
    """Cnn14_DecisionLevelMax from panns_inference's models.py, without the package's __init__.

    Importing the panns_inference package runs its config.py, which tries to `wget` the class
    list into the home folder. So an empty stand-in for the package is registered first, and
    only its models.py (and the pytorch_utils.py that it imports) is loaded.
    """
    import torch  # noqa: PLC0415
    # Full 32-bit arithmetic on the card. With PyTorch's default (TF32 for convolutions) a few
    # seconds came out up to 0.12 away from the processor's answer.
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cuda.matmul.allow_tf32 = False
    spec = importlib.util.find_spec("panns_inference")
    package = types.ModuleType("panns_inference")
    package.__path__ = [str(Path(spec.origin).parent)]
    sys.modules.setdefault("panns_inference", package)
    from panns_inference import models  # noqa: PLC0415
    model = models.Cnn14_DecisionLevelMax(sample_rate=RATE, window_size=1024, hop_size=320,
                                          mel_bins=64, fmin=50, fmax=14000, classes_num=527)
    state = torch.load(CHECKPOINT, map_location="cpu", weights_only=False)
    model.load_state_dict(state["model"])
    return model.to(device).eval()


def second_max(model, audio: np.ndarray, device: str) -> np.ndarray:
    """Highest probability of each of the 527 classes in each whole second: (seconds, 527).

    The model runs CHUNK_S seconds at a time and each chunk is cut down to one row a second at
    once, so a long recording never holds 100 rows a second (an 80-minute recording would
    need about 1 GB) in memory. A last part-second is dropped, as in frames-speech.csv.
    """
    import torch  # noqa: PLC0415
    step = CHUNK_S * RATE
    parts = []
    with torch.no_grad():
        for a in range(0, len(audio), step):
            piece = audio[a:a + step]
            seconds = len(piece) // RATE
            if seconds == 0:
                break
            x = torch.from_numpy(piece[None].astype("float32")).to(device)
            out = model(x, None)["framewise_output"][0].float().cpu().numpy()
            out = out[:seconds * FPS]
            parts.append(out.reshape(seconds, FPS, -1).max(axis=1))
    return np.concatenate(parts)


# ---------------------------------------------------------------- per recording
def per_second(seconds_527: np.ndarray, cols: dict[str, list[int]]) -> np.ndarray:
    """Each kept column's value a second: the highest of its AudioSet classes. (seconds, cols)."""
    return np.stack([seconds_527[:, idx].max(axis=1) for idx in cols.values()], axis=1)


def spans_for(rec: str, start: float, table: pd.DataFrame, silero: dict,
              thresholds: dict[str, float] | None = None, labels: dict[str, str] | None = None,
              rules: dict[str, str] | None = None, skip: set[str] = frozenset()) -> list[dict]:
    """Runs of seconds where a non-speech column reaches its threshold (SPAN_FROM by default).

    The full run's --collect passes per-class thresholds, a label for a renamed column
    (music_parent -> "music"), a note naming the rule, and columns to leave out (music_any).
    """
    rows = []
    for col in table.columns:
        if col in SPEECH_COLUMNS or col in ("recording", "second") or col in skip:
            continue
        name = (labels or {}).get(col, col.replace("_", " "))
        p = table[col].to_numpy()
        on = p >= (thresholds or {}).get(col, SPAN_FROM)
        s = 0
        while s < len(on):
            if not on[s]:
                s += 1
                continue
            e = s
            while e < len(on) and on[e]:
                e += 1
            run = p[s:e]
            secs = [round(start + k, 1) for k in range(s, e)]
            heard = sum(1 for k in secs if silero.get((rec, k), 0.0) >= 0.5)
            panns_speech = float(table["speech"].to_numpy()[s:e].mean())
            if heard == 0:
                speech_note = "no speech by Silero in these seconds"
            elif heard == e - s:
                speech_note = f"speech by Silero in all {e - s} s"
            else:
                speech_note = f"speech by Silero in {heard} of {e - s} s"
            speech_note += f" (PANNs Speech mean {panns_speech:.2f})"
            sure = run.max() >= SURE_FROM
            reason = (f"PANNs {name} mean {run.mean():.2f}, peak "
                      f"{run.max():.2f} over {e - s} s; {speech_note}")
            if not sure:
                reason += f"; peak under {SURE_FROM}, so uncertain"
            if rules and col in rules:
                reason += "; " + rules[col]
            rows.append(dict(recording=rec, start=round(start + s, 2),
                             end=round(start + e, 2), family="events",
                             label=name, value=round(float(run.mean()), 3),
                             unit="probability", confidence=round(float(run.mean()), 3),
                             uncertain=not sure, reason=reason, tool=TOOL))
            s = e
    return rows


# ---------------------------------------------------------------- the full run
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


def native_32k_blocks(path: str):
    """The original recording as mono 32 kHz float blocks of CHUNK_S seconds (last may be short).

    Decoded with soundfile (libsndfile, which reads MP3 and WAV) a minute at a time and
    resampled with soxr's streaming resampler, so blocks join without seams.
    """
    import soxr  # noqa: PLC0415
    with sf.SoundFile(path) as f:
        stream = soxr.ResampleStream(f.samplerate, RATE, 1, dtype="float32", quality="HQ")
        buffer = np.zeros(0, dtype="float32")
        step = CHUNK_S * RATE
        while True:
            block = f.read(CHUNK_S * f.samplerate, dtype="float32", always_2d=True)
            last = len(block) < CHUNK_S * f.samplerate
            out = stream.resample_chunk(block.mean(axis=1), last=last)
            buffer = np.concatenate([buffer, out])
            while len(buffer) >= step:
                yield buffer[:step]
                buffer = buffer[step:]
            if last:
                break
        if len(buffer):
            yield buffer


def events_one(model, row, cols: dict[str, list[int]]) -> tuple[pd.DataFrame, float]:
    """Per-second table for one whole recording, and its length in seconds at 32 kHz."""
    rows, samples = [], 0
    for chunk in native_32k_blocks(row.audio):
        samples += len(chunk)
        if len(chunk) >= RATE:
            rows.append(per_second(second_max(model, chunk, "cuda"), cols))
    values = np.concatenate(rows) if rows else np.zeros((0, len(cols)))
    table = pd.DataFrame(values.round(3), columns=list(cols))
    table.insert(0, "second", [round(float(row.excerpt_start) + s, 1) for s in range(len(table))])
    table.insert(0, "recording", row.recording)
    return table, samples / RATE


def has_parent(part: Path) -> bool:
    """True when a part has the music_parent column (parts written before it are redone)."""
    with open(part, encoding="utf-8") as f:
        return "music_parent" in f.readline().split(",")


def full_run(limit: int | None) -> None:
    """PANNs on every recording of full/list.csv, one part a recording (see the docstring)."""
    from threadpoolctl import threadpool_limits  # noqa: PLC0415
    threadpool_limits(THREADS)
    import torch  # noqa: PLC0415
    torch.set_num_threads(THREADS)
    if not torch.cuda.is_available():
        raise SystemExit("no usable NVIDIA card: the full events run is meant for the card")
    cols = column_indices(class_table(), music_parent=True)
    model = load_model("cuda")
    parts = FULL / "parts" / "events"
    parts.mkdir(parents=True, exist_ok=True)
    jobs = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
    failed: set[str] = set()
    out_of_memory: dict[str, int] = {}
    good: set[str] = set()       # parts already checked to have the music_parent column
    done_now, audio_all, took_all = 0, 0.0, 0.0
    print(f"{now()} events --full: {len(jobs)} recordings, PANNs on "
          f"{torch.cuda.get_device_name(0)}, {THREADS} processor threads", flush=True)
    while True:
        prepared = (FULL / "prepare.done").exists()
        worked, retry = False, False
        for row in jobs.itertuples():
            out = parts / f"{row.file}.frames.csv"
            if row.file in failed or row.file in good:
                continue
            if out.exists() and has_parent(out):
                good.add(row.file)
                continue
            if not (FULL / "audio" / f"{row.file}_16k.wav").exists():
                continue
            free = wait_for_card()
            t = time.time()
            try:
                table, audio_s = events_one(model, row, cols)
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
            table.to_csv(tmp, index=False)
            os.replace(tmp, out)
            good.add(row.file)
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
            missing = [f for f in jobs["file"] if f not in good]
            print(f"{now()} prepare.done is there and nothing is left to do: "
                  f"{len(jobs) - len(missing)} of {len(jobs)} recordings have a part"
                  + (f"; none for {len(missing)}: {', '.join(missing[:20])}" if missing else "")
                  + (f"; {len(failed)} failed" if failed else ""), flush=True)
            return
        time.sleep(60)


def collect(limit: int | None = None, out: Path = FULL) -> None:
    """Join parts/events/*.frames.csv (list order) and make the spans, into `out`.

    In the joined frames the 146-class music maximum is called music_any and AudioSet's
    top-level "Music" class is music_parent; "music" spans come from music_parent alone. Each
    class gets its own threshold in each data set: a span starts at the higher of SPAN_FROM
    (0.2) and that class's 99.5th percentile in that data set, and is confident when some
    second reaches SURE_FROM (0.5). Parts written before music_parent existed are left out.
    """
    jobs = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
    parts = FULL / "parts" / "events"
    have = [r for r in jobs.itertuples() if (parts / f"{r.file}.frames.csv").exists()]
    old = [r for r in have if not has_parent(parts / f"{r.file}.frames.csv")]
    have = [r for r in have if r not in old]
    if limit is not None:
        have = have[:limit]
    tables = []
    for r in have:
        t = pd.read_csv(parts / f"{r.file}.frames.csv", dtype={"recording": str})
        value_cols = [c for c in t.columns if c not in ("recording", "second")]
        t[value_cols] = t[value_cols].astype("float32")
        tables.append(t.rename(columns={"music": "music_any"}))
    frames = pd.concat(tables, ignore_index=True)
    corpus_of = dict(zip(jobs["recording"], jobs["corpus"]))
    corpora = frames["recording"].map(corpus_of)
    label_cols = [c for c in frames.columns if c not in ("recording", "second", "music_any")
                  and c not in SPEECH_COLUMNS]
    thresholds: dict[str, dict[str, float]] = {}
    rules: dict[str, dict[str, str]] = {}
    for corpus in corpora.unique():
        q = frames.loc[corpora == corpus, label_cols].quantile(0.995)
        thresholds[corpus], rules[corpus] = {}, {}
        for col in label_cols:
            thr = max(SPAN_FROM, float(q[col]))
            thresholds[corpus][col] = thr
            name = "music (AudioSet's top-level Music class)" if col == "music_parent" else                 col.replace("_", " ")
            rules[corpus][col] = (f"rule: span from the higher of {SPAN_FROM} and the 99.5th "
                                  f"percentile of {name} in {corpus} ({float(q[col]):.3f}), "
                                  f"so {thr:.3f}; confident at {SURE_FROM}")
    spans = []
    for r in have:
        speech_file = FULL / "parts" / "speech" / f"{r.file}.frames.csv"
        silero = {}
        if speech_file.exists():
            sp = pd.read_csv(speech_file, dtype={"recording": str})
            silero = {(r.recording, round(s, 1)): p
                      for s, p in zip(sp["second"], sp["speech_prob_mean"])}
        table = frames[frames["recording"] == r.recording].reset_index(drop=True)
        spans.extend(spans_for(r.recording, float(r.excerpt_start), table, silero,
                               thresholds=thresholds[r.corpus], rules=rules[r.corpus],
                               labels={"music_parent": "music"}, skip={"music_any"}))
    out.mkdir(parents=True, exist_ok=True)
    with gzip.open(out / "frames-events.csv.gz", "wt", encoding="utf-8", newline="") as fh:
        for i, (_, t) in enumerate(frames.groupby("recording", sort=False)):
            value_cols = [c for c in t.columns if c not in ("recording", "second")]
            t = t.astype({c: "float64" for c in value_cols}).round({c: 3 for c in value_cols})
            t.to_csv(fh, header=(i == 0), index=False)
    spans = pd.DataFrame(spans, columns=SPAN_COLUMNS)
    spans.to_csv(out / "spans-events.csv.gz", index=False)
    print(f"{len(have)} of {len(jobs)} recordings ({len(old)} older parts without music_parent "
          f"left out), {len(frames)} seconds, {len(spans)} spans "
          f"({int((~spans['uncertain']).sum())} confident); wrote {out}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--cpu", action="store_true", help="never use the graphics card")
    parser.add_argument("--full", action="store_true", help="the full run, on the card")
    parser.add_argument("--limit", type=int, default=None,
                        help="--full: stop after N recordings; --collect: take N parts")
    parser.add_argument("--collect", action="store_true", help="join the full run's parts")
    parser.add_argument("--out", type=Path, default=FULL, help="--collect: where to write")
    args = parser.parse_args()
    if args.full:
        full_run(args.limit)
        return
    if args.collect:
        collect(args.limit, args.out)
        return
    for path, url in [(CHECKPOINT, CHECKPOINT_URL), (LABELS_CSV, LABELS_URL)]:
        if not path.exists():
            raise SystemExit(f"missing {path}; download it by hand from {url}")

    import torch  # noqa: PLC0415
    sample = pd.read_csv(OUT / "sample.csv")
    speech = pd.read_csv(OUT / "frames-speech.csv")
    silero = {(r, round(s, 1)): p for r, s, p in
              zip(speech["recording"].astype(str), speech["second"], speech["speech_prob_mean"])}
    cols = column_indices(class_table())

    device, locked = "cpu", False
    if not args.cpu and torch.cuda.is_available():
        free = free_gpu_mb()
        if free >= 3072 and take_gpu_lock():
            device, locked = "cuda", True
        print(f"graphics card: {free} MB free; using {device}", flush=True)
    try:
        model = load_model(device)
        frames_all, spans_all = [], []
        t0, audio_s = time.time(), 0.0
        for row in sample.itertuples():
            rec = str(row.recording)
            audio, rate = sf.read(AUDIO / f"{row.file}_32k.wav", dtype="float32")
            assert rate == RATE, rate
            if audio.ndim > 1:
                audio = audio.mean(axis=1)
            t = time.time()
            values = per_second(second_max(model, audio, device), cols)
            seconds = len(values)
            table = pd.DataFrame(values.round(3), columns=list(cols))
            table.insert(0, "second", [round(row.excerpt_start + s, 1) for s in range(seconds)])
            table.insert(0, "recording", rec)
            frames_all.append(table)
            spans_all.extend(spans_for(rec, row.excerpt_start, table, silero))
            audio_s += len(audio) / RATE
            print(f"{rec:<22} {len(audio) / RATE:6.0f} s audio in {time.time() - t:5.1f} s",
                  flush=True)
        took = time.time() - t0
    finally:
        if locked:
            GPU_LOCK.unlink(missing_ok=True)
    pd.concat(frames_all).to_csv(OUT / "frames-events.csv", index=False)
    spans = pd.DataFrame(spans_all, columns=["recording", "start", "end", "family", "label",
                                             "value", "unit", "confidence", "uncertain",
                                             "reason", "tool"])
    spans.sort_values(["recording", "start", "label"]).to_csv(OUT / "spans-events.csv",
                                                              index=False)
    print(f"{audio_s / 3600:.2f} h of audio in {took:.0f} s on {device}: "
          f"{took / (audio_s / 3600):.0f} s of compute an hour of audio; "
          f"{len(spans)} spans; wrote {OUT}")


if __name__ == "__main__":
    main()
