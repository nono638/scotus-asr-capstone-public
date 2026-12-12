"""Audio-condition labels, the "speakers" family: who talks when, and when two talk at once.

The question: in each recording, how many people speak, where does one speaker hand over to
another, and where do two or more people talk at the same time (overlapped speech)? Overlap
and quick hand-overs are places where speech-to-text engines often skip or mix up words, so
these labels are lined up later against the engines' errors. Like every audio-condition
label, they come from the AUDIO ONLY: no transcript, reference or engine output is read.

Tool: pyannote.audio 4.2.0 with the free, gated model pyannote/speaker-diarization-community-1
(MIT code, CC-BY-4.0 weights). It finds speaker turns with its own speech detector,
segmentation model and voice embeddings, and can put two or more speakers on the same moment
(overlap). It gives no confidence score for a turn, so `confidence` is left blank.

How to run (from asr-capstone/, in the family's own environment, never the project .venv):
    D:\\audio-labels-env\\venvs\\diarize\\Scripts\\python.exe tools/audio_conditions/speakers.py
    ... speakers.py --cpu            # the pilot, without the GPU even if it is free
    ... speakers.py --full [--limit N] [--batch 32]
    ... speakers.py --collect [--limit N --out DIR]
    ... speakers.py --full-scores [--check] [--limit N]   # continuous scores (see below)
    ... speakers.py --collect-scores [--out DIR]
    ... speakers.py --full --reverse                      # a second worker, from the end
The first run downloads the model to D:/audio-labels-env/models/pyannote/ (needs the Hugging
Face login already on the machine, and the model's terms accepted on that account); later runs
load it from there. The GPU is used only if nvidia-smi shows at least 3 GB free. On the
pilot (9 Dec 2026, RTX 5090 Laptop, shared with an Ollama model) it took about 26 s per
10-minute excerpt, about 160 s per hour of audio, and peaked at 2.7 GB of video memory.

THE PILOT (no option) reads findings/audio-conditions/pilot/sample.csv and the 16 kHz WAV
excerpts on D:/scotus-corpus/experiments/audio-conditions/pilot/audio/<file>_16k.wav, holds
D:/audio-labels-env/gpu.lock (shared with the other families) while it uses the GPU, and writes
to findings/audio-conditions/pilot/ (below).

THE FULL RUN (--full; Noah approved the card work, 9 Dec 2026) labels every recording WHOLE, so
a speaker keeps one id through the recording. It reads D:/scotus-corpus/experiments/
audio-conditions/full/list.csv and audio/<file>_16k.wav (written one by one by prepare.py
--full), and writes parts/speakers/<file>.frames.csv and .spans.csv (through a temporary name),
then a one-line marker file <file>.format-2 last: a part counts as done only when that marker is
there, so stop and restart at will. (Parts written before 9 Dec ~10 am had no exclusive turns
and no marker; the run redoes them.) It waits for
recordings prepare.py has not reached yet and stops once full/prepare.done exists and every
recording has its part; a recording that fails is logged as FAILED and skipped. Other families
share the card, so it does not hold gpu.lock: before each recording it waits until at least
3 GB of video memory is free, and it empties its memory cache after each one. It uses only two
processor threads (the processor is shared). On a whole 58-minute argument with the card to
itself it took 108 s per audio hour at batch size 32 and peaked at 2.7 GB; at batch size 128
it was slower (152 s per hour, peak 10.8 GB) with the same output, so 32 stays. With the other
card families running it took about 250 s per audio hour. --collect joins the parts into
full/spans-speakers.csv.gz and full/frames-speakers.csv.gz.

THE SCORES PASS (--full-scores; Noah, 9 Dec 2026: "save the pyannote scores too") keeps what the
pipeline throws away. Its segmentation model gives, for every ~17 ms frame of every 10 s window,
a probability for each of seven classes (nobody, one of three local speakers, or one of three
pairs), but the pipeline turns these into a hard 0/1 choice straight away (its Inference
converts powerset to multilabel), so no continuous score reaches its output. This pass runs the
same model with the same windows and step without that conversion, and saves per frame, averaged
over the overlapping windows as the pipeline averages its own count: p_speech (1 - P(nobody)),
p_overlap (P(two speakers)) and count (expected number of speakers, not capped at the number of
speakers found, as the pipeline's count is). Files: parts/speaker-scores/<file>.npz (float16,
every frame) and <file>.frames.csv (per-second pya_speech_prob_mean, pya_overlap_prob_mean,
pya_overlap_prob_max, pya_count_mean). It needs only the segmentation model, not the voice
embeddings, so it takes ~11 s per audio hour. --check runs the whole pipeline on the first
recording too: on 08-1314 the hard count made from the saved scores equalled the pipeline's own
(pre-cap) count on 100% of 205,631 frames. Speaker embeddings are not saved.

Writes, in the shared format of findings/audio-conditions/README.md (times in seconds from the
start of the RECORDING, i.e. the excerpt's start is added):
  spans, one row per
    - "turn": one speaker talking; value = speaker id (S1, S2, ... numbered by first appearance,
      so S1 in one recording has nothing to do with S1 in another);
    - "overlap": a stretch where two or more speakers are active; value = the most speakers
      active at once in that stretch (in practice always 2: the model's segmentation step
      marks at most two speakers at the same moment);
    - "speaker change": the moment the main speaker changes (from pyannote's "exclusive"
      diarization, which keeps one speaker per moment); start = end of the old speaker's turn,
      end = start of the new one (zero length if they touch or overlap); value = "S1>S2";
    - "exclusive turn" (full run only): pyannote's exclusive diarization itself, one speaker per
      moment (an overlap is given to one of the two); value = speaker id. pyannote made it to
      simplify lining up speech-to-text word times with speaker labels, which the later table
      joining engine words to these labels needs; it cannot be rebuilt from the "turn" rows.
      Marked uncertain by the same short-turn and few-seconds rules as turns;
    - "speakers in excerpt" (pilot) or "speakers in recording" (full run): one row covering it
      all; value = how many speakers.
  frames, one row per second: speakers_active (how many different speakers talk at some point
    in that second), speech_s (seconds with at least one speaker), overlap_s (seconds with two
    or more).
  pilot/versions/diarize.txt, a copy of the environment's package list.

When a label is marked uncertain (`uncertain` = True, with the reason in words):
  - a turn shorter than 0.5 s (TURN_MIN): very short turns are often a backchannel ("mm-hm"),
    a cough or a piece of a longer turn given to the wrong speaker;
  - an overlap shorter than 0.3 s (OVERLAP_MIN): at a hand-over the model's turn edges blur
    by a few tenths of a second, so a very short overlap is often just that blur;
  - a speaker change next to a very short turn: shorter than 0.5 s in the pilot; shorter than
    0.3 s in the full run (CHANGE_TURN_MIN_FULL), because in the pilot the 0.5 s rule flagged
    three in four of EdAcc's changes, most of them real hand-overs next to a short "yeah";
  - any turn of a speaker with too little speech in total, who may be one real speaker split
    in two, or a noise: less than 5 s in a 10-minute pilot excerpt (SPEAKER_MIN); less than
    10 s in a whole recording (SPEAKER_MIN_FULL; a real participant in an hour-long argument,
    call or interview almost always says more than that, and a stray cluster rarely does);
  - anything cut by the excerpt's start or end, since it may go on outside it (pilot only:
    the full run has whole recordings);
  - the speaker count, when some speaker has less than that minimum.
These cut-offs are rules of thumb chosen for the pilot, to be checked by listening.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("PYANNOTE_METRICS_ENABLED", "0")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
if "--full" in sys.argv or "--full-scores" in sys.argv:
    # The processor is shared with other runs: few threads, and never the network.
    for var in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ.setdefault(var, "2")
    os.environ["HF_HUB_OFFLINE"] = "1"

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import soundfile as sf  # noqa: E402

CAPSTONE = Path(__file__).resolve().parents[2]
OUT = CAPSTONE / "findings" / "audio-conditions" / "pilot"
AUDIO = Path("D:/scotus-corpus/experiments/audio-conditions/pilot/audio")
FULL = Path(os.environ.get("AUDIO_CONDITIONS_DIR",
                           "D:/scotus-corpus/experiments/audio-conditions/full"))
ENV = Path("D:/audio-labels-env")
MODEL_ID = "pyannote/speaker-diarization-community-1"
MODEL_DIR = ENV / "models" / "pyannote" / "speaker-diarization-community-1"
LOCK = ENV / "gpu.lock"
FAMILY = "speakers"
TOOL = "pyannote.audio 4.2.0, speaker-diarization-community-1"

TURN_MIN = 0.5      # seconds; shorter turns are marked uncertain
OVERLAP_MIN = 0.3   # seconds; shorter overlaps are marked uncertain
SPEAKER_MIN = 5.0   # seconds of speech in a pilot excerpt; less and the "speaker" is doubtful
CHANGE_TURN_MIN_FULL = 0.3   # full run: a change next to a turn shorter than this is doubtful
SPEAKER_MIN_FULL = 10.0      # full run: seconds of speech in the whole recording
EDGE = 0.05         # seconds; a span this close to the excerpt's edge counts as cut
STEP = 0.01         # seconds; grid used to count speakers active at each moment
GPU_FREE_MIN = 3072  # MiB of free video memory needed before using the GPU
FULL_THREADS = 2
PART_FORMAT = 2     # full-run parts: 2 = with "exclusive turn" spans (marker file written last)


def gpu_free_mib() -> int | None:
    """Free video memory reported by nvidia-smi, or None if there is no usable card."""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.free",
                              "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=30, check=True).stdout
        return int(out.strip().splitlines()[0])
    except Exception:  # noqa: BLE001
        return None


def take_lock() -> None:
    """Create the shared GPU lock file; wait while another family holds it."""
    while True:
        try:
            with open(LOCK, "x") as f:
                f.write(FAMILY)
            return
        except FileExistsError:
            print("GPU lock is held by another family; waiting 30 s", flush=True)
            time.sleep(30)


def load_pipeline():
    from pyannote.audio import Pipeline  # noqa: PLC0415
    if not (MODEL_DIR / "config.yaml").exists():
        from huggingface_hub import snapshot_download  # noqa: PLC0415
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        snapshot_download(MODEL_ID, local_dir=str(MODEL_DIR))
    return Pipeline.from_pretrained(str(MODEL_DIR))


def name_speakers(annotation) -> dict[str, str]:
    """SPEAKER_03 -> S1 etc., numbered by first appearance."""
    names: dict[str, str] = {}
    for seg, _, spk in sorted(annotation.itertracks(yield_label=True), key=lambda t: t[0].start):
        names.setdefault(spk, f"S{len(names) + 1}")
    return names


def span(rec, start, end, label, value, unit, uncertain, reasons):
    return dict(recording=rec, start=round(start, 2), end=round(end, 2), family=FAMILY,
                label=label, value=value, unit=unit, confidence=None,
                uncertain=bool(uncertain), reason="; ".join(reasons), tool=TOOL)


def label_excerpt(rec: str, off: float, length: float, output,
                  full: bool = False) -> tuple[list[dict], list[dict], dict]:
    """Turn pyannote's output for one excerpt (pilot) or whole recording (full) into spans,
    frames and a one-line summary. `off` is added to every time."""
    speaker_min = SPEAKER_MIN_FULL if full else SPEAKER_MIN
    change_min = CHANGE_TURN_MIN_FULL if full else TURN_MIN
    diar = getattr(output, "speaker_diarization", output)
    excl = getattr(output, "exclusive_speaker_diarization", diar)
    names = name_speakers(diar)
    turns = [(seg.start, seg.end, names[spk])
             for seg, _, spk in diar.itertracks(yield_label=True)]
    talk = {s: 0.0 for s in names.values()}
    for a, b, s in turns:
        talk[s] += b - a
    spans = []

    def cut(a, b):
        return (not full) and (a <= EDGE or b >= length - EDGE)

    for a, b, s in sorted(turns):
        reasons, unsure = [f"{b - a:.2f} s turn"], False
        if b - a < TURN_MIN:
            unsure = True
            reasons.append(f"shorter than {TURN_MIN} s: may be a backchannel, cough or mislabelled piece")
        if talk[s] < speaker_min:
            unsure = True
            where = "recording" if full else "excerpt"
            reasons.append(f"{s} has only {talk[s]:.1f} s of speech in the {where}: may be a split speaker or noise")
        if cut(a, b):
            unsure = True
            reasons.append("cut by the excerpt's edge")
        spans.append(span(rec, off + a, off + b, "turn", s, "speaker", unsure, reasons))

    # Count the speakers active at each 10 ms step.
    n = int(round(length / STEP))
    count = np.zeros(n, dtype=np.int16)
    per_spk = {s: np.zeros(n, dtype=bool) for s in names.values()}
    for a, b, s in turns:
        i, j = int(round(a / STEP)), min(n, int(round(b / STEP)))
        per_spk[s][i:j] = True
    for mask in per_spk.values():
        count += mask

    # Overlap: stretches with two or more speakers.
    over = np.concatenate([[False], count >= 2, [False]])
    edges = np.flatnonzero(np.diff(over.astype(np.int8)))
    for i, j in zip(edges[::2], edges[1::2]):
        a, b = i * STEP, j * STEP
        most = int(count[i:j].max())
        who = sorted({s for s, m in per_spk.items() if m[i:j].any()}, key=lambda x: int(x[1:]))
        reasons, unsure = [f"{most} speakers at once ({', '.join(who)}) for {b - a:.2f} s"], False
        if b - a < OVERLAP_MIN:
            unsure = True
            reasons.append(f"shorter than {OVERLAP_MIN} s: may be blur at a hand-over")
        if cut(a, b):
            unsure = True
            reasons.append("cut by the excerpt's edge")
        spans.append(span(rec, off + a, off + b, "overlap", most, "speakers", unsure, reasons))

    # Speaker changes, from the exclusive diarization (one speaker per moment).
    ex = sorted((seg.start, seg.end, names.get(spk, spk))
                for seg, _, spk in excl.itertracks(yield_label=True))
    for (a0, b0, s0), (a1, b1, s1) in zip(ex, ex[1:]):
        if s0 == s1:
            continue
        gap = a1 - b0
        start, end = (b0, a1) if gap > 0 else (a1, a1)
        reasons = [f"{s0} to {s1}, gap {max(gap, 0):.2f} s"]
        short = [f"{s} turn {b - a:.2f} s" for a, b, s in [(a0, b0, s0), (a1, b1, s1)]
                 if b - a < change_min]
        if short:
            reasons.append("next to a very short turn (" + ", ".join(short) + ")")
        spans.append(span(rec, off + start, off + end, "speaker change", f"{s0}>{s1}", "",
                          bool(short), reasons))

    # Full run only: the exclusive turns themselves (one speaker per moment), which is what
    # pyannote made them for: lining speech-to-text word times up with speaker labels.
    if full:
        for a, b, s in ex:
            reasons, unsure = [f"{b - a:.2f} s, one speaker per moment (overlap given to one of them)"], False
            if b - a < TURN_MIN:
                unsure = True
                reasons.append(f"shorter than {TURN_MIN} s: may be a backchannel, cough or mislabelled piece")
            if talk.get(s, 0.0) < speaker_min:
                unsure = True
                reasons.append(f"{s} has only {talk.get(s, 0.0):.1f} s of speech in the recording: "
                               "may be a split speaker or noise")
            spans.append(span(rec, off + a, off + b, "exclusive turn", s, "speaker", unsure, reasons))

    # The speaker count.
    few = {s: t for s, t in talk.items() if t < speaker_min}
    reasons = ["speech per speaker: " + ", ".join(f"{s} {t:.0f} s" for s, t in talk.items())]
    if few:
        reasons.append(f"{len(few)} speaker(s) with less than {speaker_min:.0f} s: the count may be too high")
    spans.append(span(rec, off, off + length, "speakers in recording" if full else "speakers in excerpt",
                      len(names), "speakers", bool(few), reasons))

    # Frames: one row a second.
    per_sec = int(round(1 / STEP))
    frames = []
    for s in range(int(length)):
        sl = slice(s * per_sec, (s + 1) * per_sec)
        frames.append({"recording": rec, "second": round(off + s, 1),
                       "speakers_active": int(sum(m[sl].any() for m in per_spk.values())),
                       "speech_s": round(float((count[sl] >= 1).sum()) * STEP, 2),
                       "overlap_s": round(float((count[sl] >= 2).sum()) * STEP, 2)})
    summary = {"recording": rec, "speakers": len(names),
               "turns": len(turns), "overlaps": int(len(edges) // 2),
               "overlap_s": round(float((count >= 2).sum()) * STEP, 1),
               "speech_s": round(float((count >= 1).sum()) * STEP, 1)}
    return spans, frames, summary


def save_versions() -> None:
    dest = OUT / "versions" / "diarize.txt"
    dest.parent.mkdir(parents=True, exist_ok=True)
    freeze = ENV / "logs" / "diarize.freeze.txt"
    if freeze.exists():
        shutil.copyfile(freeze, dest)


def read_wave(path: Path):
    import torch  # noqa: PLC0415
    samples, rate = sf.read(path, dtype="float32")
    if samples.ndim > 1:
        samples = samples.mean(axis=1)
    return {"waveform": torch.from_numpy(samples).unsqueeze(0), "sample_rate": rate}, len(samples) / rate


# ---------------------------------------------------------------- the pilot
def pilot(cpu: bool) -> None:
    import torch  # noqa: PLC0415

    sample = pd.read_csv(OUT / "sample.csv")
    pipeline = load_pipeline()
    free = None if cpu else gpu_free_mib()
    use_gpu = (not cpu) and torch.cuda.is_available() and free is not None and free >= GPU_FREE_MIN
    print(f"GPU free: {free} MiB; using {'GPU' if use_gpu else 'CPU'}", flush=True)

    spans, frames, summary = [], [], []
    compute = audio = 0.0
    locked = False
    try:
        if use_gpu:
            take_lock()
            locked = True
            pipeline.to(torch.device("cuda"))
        for _, row in sample.iterrows():
            wave, seconds = read_wave(AUDIO / f"{row['file']}_16k.wav")
            t0 = time.perf_counter()
            output = pipeline(wave)
            took = time.perf_counter() - t0
            compute += took
            audio += seconds
            off = float(row["excerpt_start"])
            s, f, info = label_excerpt(row["recording"], off, float(row["excerpt_end"]) - off, output)
            spans += s
            frames += f
            summary.append({**info, "corpus": row["corpus"], "compute_s": round(took, 1)})
            print(f"{row['corpus']:<10} {row['recording']:<22} {info['speakers']} speakers, "
                  f"{info['turns']} turns, {info['overlaps']} overlaps "
                  f"({info['overlap_s']} s), {took:.1f} s", flush=True)
    finally:
        if locked:
            del pipeline
            torch.cuda.empty_cache()
            LOCK.unlink(missing_ok=True)

    pd.DataFrame(spans).to_csv(OUT / "spans-speakers.csv", index=False)
    pd.DataFrame(frames).to_csv(OUT / "frames-speakers.csv", index=False)
    save_versions()
    print(pd.DataFrame(summary).to_string(index=False))
    print(f"{'GPU' if use_gpu else 'CPU'}: {compute:.0f} s of compute for {audio / 3600:.2f} h "
          f"of audio = {compute / (audio / 3600):.0f} s per hour")


# ---------------------------------------------------------------- the full run (card, shared)
def write_part(df: pd.DataFrame, path: Path) -> None:
    """Write through a temporary name and rename, so a part file that exists is complete."""
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")   # own name: two workers may meet
    df.to_csv(tmp, index=False)
    tmp.replace(path)


def part_done(parts: Path, file: str) -> bool:
    """A part counts as done only when its format marker (written last) is there; parts made
    before the exclusive turns were added (format 1, no marker) are redone."""
    return (parts / f"{file}.format-{PART_FORMAT}").exists()


def wait_for_card() -> int:
    """Wait until the card has at least GPU_FREE_MIN MiB free; return what is free."""
    while True:
        free = gpu_free_mib()
        if free is None:
            raise RuntimeError("nvidia-smi gives no answer: no usable card")
        if free >= GPU_FREE_MIN:
            return free
        print(f"only {free} MiB free on the card; waiting 60 s", flush=True)
        time.sleep(60)


def full_run(limit: int | None, batch: int, reverse: bool = False) -> None:
    """Label every recording in FULL/list.csv whose audio is ready and whose part is not yet
    written. Loops, waiting a minute when there is nothing to do, until FULL/prepare.done exists
    and every recording has its part (or failed). --reverse walks the list from the end, so a
    second worker can run beside the first (9 Dec 2026, overnight); they meet in the middle,
    where at worst one recording is done twice, each worker writing through its own temporary
    names."""
    import torch  # noqa: PLC0415
    torch.set_num_threads(FULL_THREADS)
    if not torch.cuda.is_available():
        raise SystemExit("no CUDA card: the full run is meant for the card")
    parts = FULL / "parts" / FAMILY
    parts.mkdir(parents=True, exist_ok=True)
    pipeline = load_pipeline()
    pipeline.segmentation_batch_size = batch
    pipeline.embedding_batch_size = batch
    pipeline.to(torch.device("cuda"))
    print(f"{TOOL}; batch size {batch}; {FULL_THREADS} processor threads; "
          f"{torch.cuda.get_device_name(0)}", flush=True)
    failed: set[str] = set()
    done_now = 0
    while True:
        todo = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
        worked = 0
        for job in todo.to_dict("records")[::-1 if reverse else 1]:
            wav = FULL / "audio" / f"{job['file']}_16k.wav"
            out = parts / f"{job['file']}.spans.csv"
            if part_done(parts, job["file"]) or job["file"] in failed or not wav.exists():
                continue
            worked += 1
            try:
                free = wait_for_card()
                wave, seconds = read_wave(wav)
                torch.cuda.reset_peak_memory_stats()
                t0 = time.perf_counter()
                output = pipeline(wave)
                took = time.perf_counter() - t0
                peak = torch.cuda.max_memory_allocated() / 2**20
                s, f, info = label_excerpt(job["recording"], float(job["excerpt_start"]), seconds,
                                           output, full=True)
                write_part(pd.DataFrame(f), parts / f"{job['file']}.frames.csv")
                write_part(pd.DataFrame(s), out)
                (parts / f"{job['file']}.format-{PART_FORMAT}").write_text("frames, spans with exclusive turns\n")
            except Exception as exc:  # noqa: BLE001
                failed.add(job["file"])
                print(f"FAILED {job['corpus']} {job['recording']}: {type(exc).__name__}: {exc}", flush=True)
                continue
            finally:
                torch.cuda.empty_cache()
            done_now += 1
            print(f"{job['corpus']:<10} {job['recording']:<28} {seconds / 60:6.1f} min audio, "
                  f"{info['speakers']:2d} speakers, {info['turns']:5d} turns, {info['overlap_s']:6.1f} s overlap, "
                  f"{took:6.1f} s = {took / (seconds / 3600):4.0f} s per audio hour, "
                  f"peak {peak:5.0f} MiB (card had {free} MiB free)", flush=True)
            if limit and done_now >= limit:
                print(f"stopped after --limit {limit}", flush=True)
                return
        if worked == 0:
            missing = [f for f in todo["file"] if not part_done(parts, f)]
            if (FULL / "prepare.done").exists() and len(missing) <= len(failed):
                print(f"all done; {len(failed)} failed: {sorted(failed)}", flush=True)
                return
            time.sleep(60)


def score_model(pipeline, batch: int):
    """The pipeline's own segmentation model, windows and step, but WITHOUT the powerset ->
    multilabel conversion: the pipeline's Inference (skip_conversion=False) turns each frame's
    seven class probabilities into a hard 0/1 choice of speakers before anything is kept, so
    the continuous scores never reach its output. Returns (inference, mapping), mapping being
    the (classes x local speakers) 0/1 matrix saying who speaks in each powerset class."""
    from pyannote.audio import Inference  # noqa: PLC0415
    from pyannote.audio.utils.powerset import Powerset  # noqa: PLC0415
    seg = pipeline._segmentation  # noqa: SLF001
    spec = seg.model.specifications
    inference = Inference(seg.model, duration=seg.duration, step=seg.step, skip_aggregation=True,
                          skip_conversion=True, batch_size=batch, device=seg.device)
    mapping = Powerset(len(spec.classes), spec.powerset_max_classes).mapping.cpu().numpy()
    return inference, mapping


def frame_scores(inference, mapping, wave) -> tuple[dict, np.ndarray]:
    """Per-frame continuous scores, averaged over the overlapping 10 s windows exactly as the
    pipeline averages its speaker count (Inference.aggregate, no Hamming window):
    p_speech = 1 - P(nobody), p_overlap = P(two or more), count = expected number of speakers.
    Also returns the hard count the pipeline itself would get (argmax class, aggregated and
    rounded), used to check that the windows match the pipeline's. The pipeline later caps its
    count at the number of speakers it finds in the recording; `count` here is not capped."""
    from pyannote.audio import Inference  # noqa: PLC0415
    from pyannote.core import SlidingWindowFeature  # noqa: PLC0415
    logp = inference(wave)                      # (chunks, frames, classes) log-probabilities
    p = np.exp(logp.data.astype("float64"))
    size = mapping.sum(axis=1)                  # speakers in each class
    per_chunk = np.stack([1.0 - p[..., size == 0].sum(-1), p[..., size >= 2].sum(-1),
                          (p * size).sum(-1)], axis=-1)
    hard = size[p.argmax(-1)][..., None].astype("float64")
    frames = inference.model.receptive_field
    out = {}
    for name, data in [("scores", per_chunk), ("hard", hard)]:
        agg = Inference.aggregate(SlidingWindowFeature(data, logp.sliding_window), frames,
                                  hamming=False, warm_up=(0.0, 0.0))
        out[name] = agg
    sw = out["scores"].sliding_window
    data = out["scores"].data
    result = {"p_speech": data[:, 0], "p_overlap": data[:, 1], "count": data[:, 2],
              "frame_start": np.float64(sw.start), "frame_step": np.float64(sw.step),
              "frame_duration": np.float64(sw.duration)}
    return result, np.rint(np.nan_to_num(out["hard"].data[:, 0])).astype(int)


def full_scores(limit: int | None, batch: int, check: bool) -> None:
    """Saves pyannote's continuous segmentation scores for every recording in FULL/list.csv:
    FULL/parts/speaker-scores/<file>.npz (p_speech, p_overlap, count as float16, one value per
    model frame of about 17 ms, plus frame_start/frame_step/frame_duration in seconds) and
    <file>.frames.csv (their per-second means and maxima, in the shared frames format).
    Skips a recording whose .frames.csv exists (written last), waits for audio prepare.py has
    not written yet, and writes FULL/speaker-scores.done only when every recording has its part.
    With --check, the first recording is also run through the whole pipeline to confirm that
    the hard count made from these scores equals the pipeline's own speaker count."""
    import torch  # noqa: PLC0415
    torch.set_num_threads(FULL_THREADS)
    if not torch.cuda.is_available():
        raise SystemExit("no CUDA card: the scores pass is meant for the card")
    parts = FULL / "parts" / "speaker-scores"
    parts.mkdir(parents=True, exist_ok=True)
    pipeline = load_pipeline()
    pipeline.to(torch.device("cuda"))
    inference, mapping = score_model(pipeline, batch)
    print(f"{TOOL}, segmentation scores (no powerset conversion); classes x speakers "
          f"{mapping.tolist()}", flush=True)
    done_now = 0
    # Loops like full_run(): a recording whose 16 kHz copy prepare.py has not written yet is
    # skipped and tried again a minute later, until prepare.done exists (11 Dec 2026; before
    # that this walked the list once and stopped with an error at the first missing file).
    while True:
        todo = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
        worked = 0
        for job in todo.to_dict("records"):
            out = parts / f"{job['file']}.frames.csv"
            wav = FULL / "audio" / f"{job['file']}_16k.wav"
            if out.exists() or not wav.exists():
                continue
            worked += 1
            free = wait_for_card()
            wave, seconds = read_wave(wav)
            t0 = time.perf_counter()
            with torch.inference_mode():
                sc, hard = frame_scores(inference, mapping, wave)
            took = time.perf_counter() - t0
            if check and done_now == 0:
                from pyannote.audio.pipelines.utils import SpeakerDiarizationMixin  # noqa: PLC0415
                seen = {}
                pipeline(wave, hook=lambda name, art, **_: seen.setdefault(name, art) if art is not None else None)
                # The pipeline's own count, before it is capped at the number of speakers found
                # (it caps by replacing count.data, so the hooked artefact holds the capped one).
                theirs = SpeakerDiarizationMixin.speaker_count(
                    seen["segmentation"], inference.model.receptive_field, warm_up=(0.0, 0.0)).data[:, 0].astype(int)
                n = min(len(theirs), len(hard))
                agree = float((theirs[:n] == hard[:n]).mean())
                print(f"check on {job['recording']}: {n} frames, hard count from the scores equals "
                      f"the pipeline's speaker count (before its cap) on {agree:.4%} of them", flush=True)
                if agree < 0.9999:
                    raise SystemExit("the scores' windows do not match the pipeline's; stopping")
            tmp = parts / f"{job['file']}.tmp.npz"
            np.savez_compressed(tmp, **{k: (v.astype("float16") if isinstance(v, np.ndarray) and v.ndim else v)
                                        for k, v in sc.items()})
            tmp.replace(parts / f"{job['file']}.npz")
            t = sc["frame_start"] + sc["frame_step"] * np.arange(len(sc["p_speech"])) + sc["frame_duration"] / 2
            df = pd.DataFrame({"second": np.floor(t).astype(int), "p_speech": sc["p_speech"],
                               "p_overlap": sc["p_overlap"], "count": sc["count"]})
            df = df[df["second"] < int(seconds)]
            g = df.groupby("second")
            frames = pd.DataFrame({"recording": job["recording"],
                                   "second": (g.size().index + float(job["excerpt_start"])).astype(float),
                                   "pya_speech_prob_mean": g["p_speech"].mean().round(3).to_numpy(),
                                   "pya_overlap_prob_mean": g["p_overlap"].mean().round(3).to_numpy(),
                                   "pya_overlap_prob_max": g["p_overlap"].max().round(3).to_numpy(),
                                   "pya_count_mean": g["count"].mean().round(3).to_numpy()})
            write_part(frames, out)
            done_now += 1
            print(f"{job['corpus']:<10} {job['recording']:<28} {seconds / 60:6.1f} min audio, "
                  f"{len(sc['p_speech'])} frames, mean overlap prob {np.nanmean(sc['p_overlap']):.3f}, "
                  f"{took:5.1f} s = {took / (seconds / 3600):4.0f} s per audio hour (card had {free} MiB free)",
                  flush=True)
            torch.cuda.empty_cache()
            if limit and done_now >= limit:
                print(f"stopped after --limit {limit}", flush=True)
                return
        if worked == 0:
            missing = [f for f in todo["file"] if not (parts / f"{f}.frames.csv").exists()]
            if not missing:
                break
            if (FULL / "prepare.done").exists():
                raise SystemExit(f"{len(missing)} recordings have no 16 kHz copy though prepare.py has finished "
                                 f"({missing[:5]}); speaker-scores.done is not written")
            time.sleep(60)
    (FULL / "speaker-scores.done").write_text("done\n")
    print("all recordings done", flush=True)


def collect_scores(out_dir: Path) -> None:
    """Join the scores pass's per-second files (parts/speaker-scores/<file>.frames.csv, list
    order) into out_dir/frames-speaker-scores.csv.gz. The ~17 ms .npz files stay as parts."""
    parts = FULL / "parts" / "speaker-scores"
    todo = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
    have = [f for f in todo["file"] if (parts / f"{f}.frames.csv").exists()]
    print(f"{len(todo) - len(have)} of {len(todo)} recordings have no scores yet")
    df = pd.concat([pd.read_csv(parts / f"{f}.frames.csv", dtype={"recording": str}) for f in have],
                   ignore_index=True)
    df.to_csv(out_dir / "frames-speaker-scores.csv.gz", index=False)
    print(f"frames: {len(df)} rows from {len(have)} recordings -> {out_dir / 'frames-speaker-scores.csv.gz'}")


def collect(out_dir: Path, limit: int | None) -> None:
    """Join every recording's part into out_dir/spans-speakers.csv.gz and frames-speakers.csv.gz
    (in list order). With --limit, only the first N recordings that have a part (for testing)."""
    parts = FULL / "parts" / FAMILY
    todo = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
    have = [f for f in todo["file"] if part_done(parts, f)]
    print(f"{len(todo) - len(have)} of {len(todo)} recordings have no finished part yet")
    if limit:
        have = have[:limit]
    out_dir.mkdir(parents=True, exist_ok=True)
    for kind in ("spans", "frames"):
        df = pd.concat([pd.read_csv(parts / f"{f}.{kind}.csv", dtype={"recording": str})
                        for f in have], ignore_index=True)
        df.to_csv(out_dir / f"{kind}-{FAMILY}.csv.gz", index=False)
        print(f"{kind}: {len(df)} rows from {len(have)} recordings -> {out_dir / f'{kind}-{FAMILY}.csv.gz'}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--cpu", action="store_true", help="pilot: never use the GPU")
    parser.add_argument("--full", action="store_true", help="every recording, whole, on the card")
    parser.add_argument("--collect", action="store_true", help="join the full run's parts")
    parser.add_argument("--limit", type=int, help="with --full or --collect: stop after N recordings")
    parser.add_argument("--batch", type=int, default=32, help="with --full: pyannote batch sizes")
    parser.add_argument("--out", type=Path, default=FULL, help="with --collect: where to write")
    parser.add_argument("--full-scores", action="store_true",
                        help="every recording: pyannote's continuous segmentation scores, on the card")
    parser.add_argument("--check", action="store_true",
                        help="with --full-scores: check the first recording against the whole pipeline")
    parser.add_argument("--reverse", action="store_true",
                        help="with --full: start from the end of the list (a second worker)")
    parser.add_argument("--collect-scores", action="store_true",
                        help="join the scores pass's per-second files")
    args = parser.parse_args()
    if args.collect_scores:
        return collect_scores(args.out)
    if args.full_scores:
        return full_scores(args.limit, args.batch, args.check)
    if args.full:
        return full_run(args.limit, args.batch, args.reverse)
    if args.collect:
        return collect(args.out, args.limit)
    return pilot(args.cpu)


if __name__ == "__main__":
    sys.exit(main())
