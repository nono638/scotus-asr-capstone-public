"""Audio-condition labels, language family: stretches of speech that are confidently not English.

The question: where in a recording is someone speaking another language (an interpreter's
Korean on an earnings call, a speaker switching language)? Made from the AUDIO ONLY - no
transcript, engine output or error rate is read - and not with Whisper's language detection,
because Whisper is one of the engines under test.

How it works: Silero's speech spans (spans-speech.csv) are joined across gaps of up to 0.5 s
into speech blocks. Blocks shorter than 3 s are skipped (too short for a language decision);
longer ones are cut into equal windows of 3 to 6 s. Each window goes through SpeechBrain's
VoxLingua107 ECAPA language identifier (speechbrain/lang-id-voxlingua107-ecapa, Apache-2.0),
which gives a probability for each of 107 languages.

Labels:
  - "not English": English is not the top language and the top language has probability
    >= 0.9 (THRESHOLD). The model card warns that the model "doesn't work well on speech with
    a foreign accent", and it also misfires on old tape and plain native English (the Supreme
    Court comes out "Welsh" now and then). Chosen on the pilot (9 Dec 2026): at 0.7 the share
    of judged speech wrongly labelled was 2.3% on the Supreme Court, 5.4% on CORAAL and 4.3%
    on EdAcc; at 0.9 it is 0.4%, 0.2% and 0.9%, while the Korean in Earnings-22 call 4463693
    is found the same (36% of its judged speech, every Korean window at probability ~1.0).
  - "uncertain language": English is not the top language but the top one is below 0.9.
    This is mostly the model failing on accented English, tape or noise, not another
    language: treat it as "the language model could not place this", nothing more.
Neighbouring windows with the same label (gap up to 1.5 s) are merged into one span.

How to run (from asr-capstone/, with the tagging environment, never the project's .venv):
    D:\\audio-labels-env\\venvs\\tagging\\Scripts\\python.exe tools/audio_conditions/language.py
    ... language.py --cpu      # never touch the GPU
The model is downloaded once into D:/audio-labels-env/models/speechbrain-lid/ (copied, not
symlinked: Windows). The GPU is used only if nvidia-smi reports at least 3 GB free, and only
while holding D:/audio-labels-env/gpu.lock.

Writes findings/audio-conditions/pilot/frames-language.csv (one row a second: the window that
covers it, its top language, that language's probability and English's probability; blank
where no window covers the second) and spans-language.csv, in the shared format of
findings/audio-conditions/README.md, plus language-timing.csv.

The full run (9 Dec 2026, Noah approved the processor work; no card), every recording whole:
    ...\\python.exe tools/audio_conditions/language.py --full [--limit N]
    ...\\python.exe tools/audio_conditions/language.py --collect [--limit N --out DIR]
--full reads D:/scotus-corpus/experiments/audio-conditions/full/ (written by prepare.py --full:
list.csv, audio/<file>_16k.wav, parts/speech/<file>.spans.csv) and writes, per recording,
parts/language/<file>.frames.csv and .spans.csv (through a temporary name, spans last, so a
part that exists is complete; stop and restart at will). It reads each window from the WAV
rather than the whole recording, runs on the processor only with 6 threads, and waits for
recordings prepare.py has not reached yet, stopping once prepare.done exists and every
recording has its part. Same 0.9 threshold as the pilot in the parts.
--collect joins the parts' frames into full/frames-language.csv.gz and labels the spans again
with a stricter rule (relabel(), 9 Dec 2026, after a best-practice check): "not English" needs
English under 0.05 and the top language at 0.9 or more (0.95 in Earnings-22's African region)
in at least 2 neighbouring windows, or in a single window when English is under 0.001 and the
top language at 0.99 or more (short code-switches matter for ASR errors; such spans say
"single window"); span confidence comes from the windows' summed log-probabilities. On the
pilot this removed every false "not English" (Supreme Court Welsh and Maori, African-region
Shona and Hausa, CORAAL, EdAcc, 4468307's Tagalog) and kept all of the Korean call's Korean:
19 spans, 161.7 s, 10 of them single windows.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path

os.environ.setdefault("HF_HOME", "D:/audio-labels-env/cache/hf")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

import numpy as np
import pandas as pd
import soundfile as sf

CAPSTONE = Path(__file__).resolve().parents[2]
OUT = CAPSTONE / "findings" / "audio-conditions" / "pilot"
AUDIO = Path("D:/scotus-corpus/experiments/audio-conditions/pilot/audio")
MODEL_DIR = Path("D:/audio-labels-env/models/speechbrain-lid")
LOCK = Path("D:/audio-labels-env/gpu.lock")
FAMILY = "language"
MODEL = "speechbrain/lang-id-voxlingua107-ecapa"

JOIN_GAP = 0.5     # seconds: Silero spans closer than this form one speech block
MIN_WIN = 3.0      # seconds: shortest window judged
MAX_WIN = 6.0      # seconds: longer blocks are cut into equal windows no longer than this
THRESHOLD = 0.9    # top-language probability needed for "not English" (see the docstring)
MERGE_GAP = 1.5    # seconds: neighbouring windows with the same label are merged

FULL = Path(os.environ.get("AUDIO_CONDITIONS_DIR",
                           "D:/scotus-corpus/experiments/audio-conditions/full"))   # the full run (not in git)
FULL_THREADS = 6   # processor threads in the full run: the processor is shared with other jobs
SPAN_COLUMNS = ["recording", "start", "end", "family", "label", "value", "unit",
                "confidence", "uncertain", "reason", "tool"]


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


def windows(spans: pd.DataFrame) -> list[tuple[float, float]]:
    """Speech blocks of at least MIN_WIN seconds, cut into equal windows of 3-6 s (recording time)."""
    blocks = []
    for a, b in zip(spans["start"], spans["end"]):
        if blocks and a - blocks[-1][1] <= JOIN_GAP:
            blocks[-1][1] = b
        else:
            blocks.append([a, b])
    out = []
    for a, b in blocks:
        if b - a < MIN_WIN:
            continue
        n = int(np.ceil((b - a) / MAX_WIN))
        step = (b - a) / n
        out += [(a + i * step, a + (i + 1) * step) for i in range(n)]
    return out


def load_model(device: str):
    from speechbrain.inference.classifiers import EncoderClassifier  # noqa: PLC0415
    from speechbrain.utils.fetching import LocalStrategy  # noqa: PLC0415
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    return EncoderClassifier.from_hparams(source=MODEL, savedir=str(MODEL_DIR), run_opts={"device": device},
                                          local_strategy=LocalStrategy.COPY)


def cut(audio, a: float, b: float, offset: float) -> np.ndarray:
    """The samples from a to b (recording seconds). `audio` is either the whole excerpt in memory
    (the pilot) or an open 16 kHz WAV, read window by window so memory does not grow with the
    length of the recording (the full run)."""
    i, j = int((a - offset) * 16000), int((b - offset) * 16000)
    if isinstance(audio, np.ndarray):
        return audio[i:j]
    audio.seek(i)
    return audio.read(j - i, dtype="float32")


def classify(model, audio, wins: list[tuple[float, float]], offset: float, device: str) -> np.ndarray:
    """Probabilities (windows x 107 languages) for each window, in batches of 32."""
    import torch  # noqa: PLC0415
    probs = []
    for i in range(0, len(wins), 32):
        chunk = [cut(audio, a, b, offset) for a, b in wins[i:i + 32]]
        longest = max(len(c) for c in chunk)
        batch = np.zeros((len(chunk), longest), dtype="float32")
        for j, c in enumerate(chunk):
            batch[j, :len(c)] = c
        lens = torch.tensor([len(c) / longest for c in chunk])
        with torch.no_grad():
            out = model.classify_batch(torch.from_numpy(batch).to(device), lens.to(device))[0]
        probs.append(out.exp().cpu().numpy())   # the model returns log-probabilities
    return np.concatenate(probs) if probs else np.zeros((0, 107))


def label_recording(rec: str, start: float, n_sec: int, wins: list, probs: np.ndarray, names: list,
                    en: int) -> tuple[list, list, int]:
    """Frames (one per second) and spans for one recording or excerpt, from its windows'
    probabilities. Returns (frames, spans, number of "not English" windows)."""
    frames, spans = [], []
    top = probs.argmax(axis=1) if len(probs) else np.array([], dtype=int)

    # Frames: each second takes the window that overlaps it most.
    cover = np.full(n_sec, -1)
    best = np.zeros(n_sec)
    for w, (a, b) in enumerate(wins):
        for s in range(int(a - start), min(n_sec, int(np.ceil(b - start)))):
            ov = min(b, start + s + 1) - max(a, start + s)
            if ov > best[s]:
                best[s], cover[s] = ov, w
    for s in range(n_sec):
        w = cover[s]
        frames.append({"recording": rec, "second": round(start + s, 1),
                       "window_start": round(wins[w][0], 2) if w >= 0 else None,
                       "window_end": round(wins[w][1], 2) if w >= 0 else None,
                       "top_language": names[top[w]] if w >= 0 else None,
                       "top_prob": round(float(probs[w, top[w]]), 3) if w >= 0 else None,
                       "english_prob": round(float(probs[w, en]), 3) if w >= 0 else None})

    # Spans: label each window, then merge neighbours with the same label.
    lab = []
    for w, (a, b) in enumerate(wins):
        if top[w] == en:
            lab.append(None)
        else:
            lab.append("not English" if probs[w, top[w]] >= THRESHOLD else "uncertain language")
    group = []
    for w in range(len(wins) + 1):
        if group and (w == len(wins) or lab[w] != lab[group[-1]] or wins[w][0] - wins[group[-1]][1] > MERGE_GAP):
            if lab[group[0]] is not None:
                langs = pd.Series({w2: names[top[w2]] for w2 in group})
                dur = pd.Series({w2: wins[w2][1] - wins[w2][0] for w2 in group})
                main_lang = dur.groupby(langs).sum().idxmax()
                conf = float(np.mean([probs[w2, top[w2]] for w2 in group]))
                en_p = float(np.mean([probs[w2, en] for w2 in group]))
                counts = langs.value_counts()
                listed = ", ".join(f"{k} x{v}" for k, v in counts.items())
                spans.append(dict(
                    recording=rec, start=round(wins[group[0]][0], 2), end=round(wins[group[-1]][1], 2),
                    family=FAMILY, label=lab[group[0]], value=main_lang, unit="language",
                    # one 3-6 s window alone is too little to trust without a listen
                    confidence=round(conf, 3), uncertain=lab[group[0]] != "not English" or len(group) < 2,
                    reason=(f"{len(group)} window(s) of 3-6 s: top language {listed}; mean top probability "
                            f"{conf:.2f}, mean English probability {en_p:.2f} (threshold {THRESHOLD}); "
                            "VoxLingua107 is unreliable on accented English"),
                    tool=f"SpeechBrain {MODEL}"))
            group = []
        if w < len(wins):
            group.append(w)
    return frames, spans, sum(1 for x in lab if x == "not English")


# ---------------------------------------------------------------- the full run (processor only)
def write_part(df: pd.DataFrame, path: Path) -> None:
    """Write through a temporary name and rename, so a part file that exists is complete."""
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")   # own name: two workers may meet
    df.to_csv(tmp, index=False)
    tmp.replace(path)


def full_run(limit: int | None, reverse: bool = False) -> None:
    """Label every recording in FULL/list.csv whose audio and speech labels are ready (prepare.py
    --full writes them one by one) and whose own part is not yet written. Loops, waiting a
    minute when there is nothing to do, until FULL/prepare.done exists and every recording has
    its part. Processor only, 6 threads (the processor is shared). --reverse walks the list from
    the end, so a second worker can run beside the first (9 Dec 2026, overnight); they meet in
    the middle, where at worst one recording is done twice."""
    import torch  # noqa: PLC0415
    torch.set_num_threads(FULL_THREADS)
    parts = FULL / "parts" / FAMILY
    parts.mkdir(parents=True, exist_ok=True)
    todo = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
    model = load_model("cpu")
    labels = [model.hparams.label_encoder.ind2lab[i] for i in range(len(model.hparams.label_encoder.ind2lab))]
    en = next(i for i, lab in enumerate(labels) if lab.startswith("en:"))
    names = [lab.split(": ", 1)[-1] for lab in labels]
    print(f"{len(todo)} recordings; processor only, {FULL_THREADS} threads", flush=True)
    done_now, failed = 0, set()
    while True:
        worked = 0
        for job in todo.to_dict("records")[::-1 if reverse else 1]:
            out = parts / f"{job['file']}.spans.csv"
            info = FULL / "parts" / "speech" / f"{job['file']}.info.csv"
            if out.exists() or not info.exists() or job["file"] in failed:
                continue
            t = time.perf_counter()
            try:
                wav = FULL / "audio" / f"{job['file']}_16k.wav"
                sp = pd.read_csv(FULL / "parts" / "speech" / f"{job['file']}.spans.csv", dtype={"recording": str})
                sp = sp[sp["label"] == "speech"].sort_values("start")
                wins = windows(sp)
                with sf.SoundFile(wav) as audio:
                    assert audio.samplerate == 16000
                    n_sec = audio.frames // 16000
                    probs = classify(model, audio, wins, 0.0, "cpu")
                frames, spans, n_not = label_recording(job["recording"], 0.0, n_sec, wins, probs, names, en)
                write_part(pd.DataFrame(frames), parts / f"{job['file']}.frames.csv")
                write_part(pd.DataFrame(spans, columns=SPAN_COLUMNS), out)   # written last: marks it done
            except Exception as err:  # noqa: BLE001 - log it and go on with the others
                failed.add(job["file"])
                print(f"FAILED {job['corpus']} {job['recording']}: {err!r}", flush=True)
                continue
            took = time.perf_counter() - t
            worked += 1
            done_now += 1
            print(f"{job['corpus']:<10} {job['recording']:<28} {n_sec / 60:5.1f} min audio, {len(wins):4d} windows, "
                  f"{n_not:3d} not English, {took:6.1f} s = {took / (n_sec / 3600):5.0f} s per audio hour", flush=True)
            if limit and done_now >= limit:
                print(f"stopped after --limit {limit}", flush=True)
                return
        if worked == 0:
            missing = [f for f in todo["file"] if not (parts / f"{f}.spans.csv").exists()]
            if (FULL / "prepare.done").exists() and len(missing) <= len(failed):
                print(f"all done; {len(failed)} failed: {sorted(failed)}", flush=True)
                return
            time.sleep(60)


# ---- the collect step's stricter rule (9 Dec 2026, after a best-practice check) ----
EN_MAX = 0.05             # a window counts towards "not English" only if English is below this ...
MIN_RUN = 2               # ... in at least this many neighbouring windows (gap <= MERGE_GAP)
AFRICAN_BAR = 0.95        # top-language bar for Earnings-22's African region (accented English
#                           there came out Shona / Hausa at 0.9-0.95 in the pilot); 0.9 elsewhere
P_FLOOR = 1e-4            # probabilities are stored to 3 decimals: floor them before taking logs
LONE_EN_MAX = 0.001       # a single window is enough when English is below this (stored as 0.000)
LONE_TOP_MIN = 0.99       # ... and the top language is at least this


def relabel(frames: pd.DataFrame, corpus: str, part: str) -> list[dict]:
    """The collect step's spans for one recording, from its per-second frames (each window's top
    language, its probability and English's). A window is a "not English" candidate when English
    is not top, the top language has at least 0.9 (0.95 for Earnings-22's African region) and
    English has under 0.05; "not English" needs at least 2 neighbouring candidates. Every other
    window where English is not top goes to "uncertain language". A span's confidence combines
    its windows' English probabilities as independent evidence: summed log-probabilities,
    1 / (1 + exp(sum log p_English - sum log (1 - p_English)))."""
    bar = AFRICAN_BAR if (corpus == "earnings22" and part == "African") else THRESHOLD
    w = (frames.dropna(subset=["window_start"]).drop_duplicates("window_start")
         .sort_values("window_start").reset_index(drop=True))
    if w.empty:
        return []
    cand = ((w["top_language"] != "English") & (w["top_prob"] >= bar) & (w["english_prob"] < EN_MAX)).to_numpy()
    other = (w["top_language"] != "English").to_numpy()
    near = np.r_[False, (w["window_start"].to_numpy()[1:] - w["window_end"].to_numpy()[:-1]) <= MERGE_GAP]
    label = np.array([None] * len(w), dtype=object)
    i = 0
    while i < len(w):                          # runs of neighbouring candidates
        j = i
        while cand[i] and j + 1 < len(w) and cand[j + 1] and near[j + 1]:
            j += 1
        if cand[i] and j - i + 1 >= MIN_RUN:
            label[i:j + 1] = "not English"
        i = j + 1
    # A lone window counts too when it is near certain: short code-switches matter for ASR errors.
    lone = (cand & (label == None) & (w["english_prob"] < LONE_EN_MAX).to_numpy()  # noqa: E711
            & (w["top_prob"] >= LONE_TOP_MIN).to_numpy())
    label[lone] = "not English"
    label[other & (label == None)] = "uncertain language"  # noqa: E711
    spans, i = [], 0
    while i < len(w):
        j = i
        while label[i] is not None and j + 1 < len(w) and label[j + 1] == label[i] and near[j + 1]:
            j += 1
        if label[i] is not None:
            g = w.iloc[i:j + 1]
            dur = (g["window_end"] - g["window_start"]).groupby(g["top_language"]).sum()
            p_en = g["english_prob"].clip(P_FLOOR, 1 - P_FLOOR)
            s_en, s_not = float(np.log(p_en).sum()), float(np.log(1 - p_en).sum())
            conf = 1 / (1 + np.exp(np.clip(s_en - s_not, -50, 50)))
            listed = ", ".join(f"{k} x{v}" for k, v in g["top_language"].value_counts().items())
            spans.append(dict(
                recording=g["recording"].iloc[0], start=round(float(g["window_start"].iloc[0]), 2),
                end=round(float(g["window_end"].iloc[-1]), 2), family=FAMILY, label=label[i],
                value=dur.idxmax(), unit="language", confidence=round(float(conf), 4),
                uncertain=label[i] != "not English" or g["top_language"].nunique() > 1,
                reason=((f"single window of 3-6 s: top language {listed} at {g['top_prob'].iloc[0]:.3f}, English "
                         f"{g['english_prob'].iloc[0]:.3f}; rule for a lone window: English < {LONE_EN_MAX} and top "
                         f">= {LONE_TOP_MIN}" if label[i] == "not English" and len(g) == 1 else
                         f"{len(g)} window(s) of 3-6 s: top language {listed}; mean top probability "
                         f"{g['top_prob'].mean():.2f}; summed log P(English) {s_en:.1f} against summed log "
                         f"P(not English) {s_not:.1f}; rule: English < {EN_MAX} and top >= {bar} in >= {MIN_RUN} "
                         f"neighbouring windows, or one window at English < {LONE_EN_MAX} and top >= {LONE_TOP_MIN}")
                        + ". VoxLingua107 is unreliable on accented English"),
                tool=f"SpeechBrain {MODEL}"))
        i = j + 1
    return spans


def collect(out_dir: Path, limit: int | None) -> None:
    """Join every recording's part into out_dir/frames-language.csv.gz and write
    out_dir/spans-language.csv.gz with relabel()'s stricter rule (the parts' own spans, made
    with the pilot's rule, are not used). With --limit, only the first N recordings that have a
    part (for testing)."""
    parts = FULL / "parts" / FAMILY
    todo = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
    have = todo[[(parts / f"{f}.spans.csv").exists() for f in todo["file"]]]
    if limit:
        have = have.head(limit)
    print(f"{len(have)} of {len(todo)} recordings have a part", flush=True)
    frames, spans = [], []
    for job in have.to_dict("records"):
        fr = pd.read_csv(parts / f"{job['file']}.frames.csv", dtype={"recording": str})
        frames.append(fr)
        spans += relabel(fr, job["corpus"], job["part"])
    spans = pd.DataFrame(spans, columns=SPAN_COLUMNS)
    frames = pd.concat(frames, ignore_index=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    spans.to_csv(out_dir / f"spans-{FAMILY}.csv.gz", index=False)
    frames.to_csv(out_dir / f"frames-{FAMILY}.csv.gz", index=False)
    print(spans.groupby("label").size().to_string(), flush=True)
    print(f"{len(spans)} spans, {len(frames)} seconds; wrote {out_dir}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--cpu", action="store_true", help="never use the GPU")
    parser.add_argument("--full", action="store_true", help="every recording, whole, processor only")
    parser.add_argument("--collect", action="store_true", help="join the full run's parts")
    parser.add_argument("--limit", type=int, help="with --full or --collect: stop after N recordings")
    parser.add_argument("--out", type=Path, default=FULL, help="with --collect: where to write")
    parser.add_argument("--reverse", action="store_true",
                        help="with --full: start from the end of the list (a second worker)")
    args = parser.parse_args()
    if args.full:
        return full_run(args.limit, args.reverse)
    if args.collect:
        return collect(args.out, args.limit)
    import torch  # noqa: PLC0415
    free = gpu_free_gb()
    use_gpu = (not args.cpu) and free >= 3.0 and torch.cuda.is_available()
    device = "cuda:0" if use_gpu else "cpu"
    print(f"GPU free {free:.1f} GB -> language ID on the {'GPU (with gpu.lock)' if use_gpu else 'processor'}",
          flush=True)

    sample = pd.read_csv(OUT / "sample.csv", dtype={"recording": str, "file": str})
    speech = pd.read_csv(OUT / "spans-speech.csv", dtype={"recording": str})
    model = load_model("cpu")   # loaded on the processor; moved to the card only while locked
    labels = [model.hparams.label_encoder.ind2lab[i] for i in range(len(model.hparams.label_encoder.ind2lab))]
    en = next(i for i, lab in enumerate(labels) if lab.startswith("en:"))
    names = [lab.split(": ", 1)[-1] for lab in labels]

    frames, spans, seconds_used, total_audio, cpu_fallbacks = [], [], 0.0, 0.0, 0
    for _, row in sample.iterrows():
        rec, start = row["recording"], float(row["excerpt_start"])
        sp = speech[(speech["recording"] == rec) & (speech["label"] == "speech")].sort_values("start")
        audio, sr = sf.read(AUDIO / f"{row['file']}_16k.wav", dtype="float32")
        assert sr == 16000
        n_sec = len(audio) // 16000
        total_audio += n_sec
        wins = windows(sp)
        t = time.perf_counter()
        probs = None
        # On the card only while holding the lock and with 3 GB free; on any failure wait a
        # minute and retry, then fall back to the processor (as voice.py does).
        for attempt in range(5 if use_gpu else 0):
            with gpu_lock():
                if gpu_free_gb() >= 3.0:
                    try:
                        model.mods.to(device)
                        model.device = device
                        probs = classify(model, audio, wins, start, device)
                    except (RuntimeError, torch.AcceleratorError) as err:
                        print(f"  GPU failed ({str(err)[:60]}); retrying", flush=True)
                    finally:
                        model.mods.to("cpu")
                        model.device = "cpu"
                        torch.cuda.empty_cache()
            if probs is not None:
                break
            time.sleep(60)
        if probs is None:
            if use_gpu:
                print("  on the processor for this excerpt", flush=True)
                cpu_fallbacks += 1
            probs = classify(model, audio, wins, start, "cpu")
        seconds_used += time.perf_counter() - t
        f, s, n_not = label_recording(rec, start, n_sec, wins, probs, names, en)
        frames += f
        spans += s
        print(f"{row['corpus']:<10} {rec:<22} {len(wins):4d} windows, {n_not:3d} not English, "
              f"{time.perf_counter() - t:5.1f} s", flush=True)

    pd.DataFrame(frames).to_csv(OUT / "frames-language.csv", index=False)
    spans = pd.DataFrame(spans, columns=SPAN_COLUMNS)
    spans.to_csv(OUT / "spans-language.csv", index=False)
    pd.DataFrame([{"measure": "language ID",
                   "device": f"GPU ({cpu_fallbacks} excerpts fell back to CPU)" if use_gpu else "CPU",
                   "seconds": round(seconds_used, 1),
                   "seconds_per_audio_hour": round(seconds_used / (total_audio / 3600), 1)}]
                 ).to_csv(OUT / "language-timing.csv", index=False)
    print(f"{len(spans)} spans; wrote {OUT}")


if __name__ == "__main__":
    main()
