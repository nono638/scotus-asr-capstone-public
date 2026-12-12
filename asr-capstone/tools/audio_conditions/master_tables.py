"""Audio-condition labels: the two master tables that join the audio labels to the engines' errors.

The question they serve: where an engine gets words wrong, what was the audio like there?
(Overlap, noise, echo, music, another language, fast speech, telephone band...) The audio
labels came from the audio alone (findings/audio-conditions/README.md); the errors come from
the same word-by-word line-up every other finding uses (tools/lineup.py: seam repeats and
set-aside stretches dropped, the `standard` rule with the harmonise fixes, one shared
vocabulary), so a word counted wrong here is counted wrong everywhere else.

Noah, 10 Dec 2026: "Make the master tables now."

Two steps, each in its own environment (the project .venv has no pyarrow, and the audio task
keeps installs out of it; D:/audio-labels-env/venvs/tables has pandas and pyarrow only):

  1. --words, in the project .venv (it needs tools/lineup.py and the pipeline package):
         .venv\\Scripts\\python.exe tools/audio_conditions/master_tables.py --words [--workers 12]
     For every recording in full/list.csv and every engine, one row per aligned token:
     MASTER/words/<file>.csv.gz. Checks, per recording and engine, that its counts of correct,
     substituted, deleted and inserted tokens equal the alignment's own totals.
  2. --join, in the tables environment:
         D:\\audio-labels-env\\venvs\\tables\\Scripts\\python.exe tools/audio_conditions/master_tables.py --join
     Writes MASTER/words.parquet and MASTER/seconds.parquet (and seconds.csv.gz).
  3. --first-look, in the tables environment: the error rate in seconds with and without each
     condition, per data set and engine (findings/audio-conditions/first-look.csv). Descriptive
     only, with no test: seconds of one recording are not independent.

MASTER = D:/scotus-corpus/experiments/audio-conditions/full/master/ (not in git: size).

THE WORD TABLE (words.parquet), one row per engine per aligned token:
  corpus, part, recording, engine
  op        C correct, S substituted, D deleted (in the reference, the engine wrote nothing),
            I inserted (the engine wrote it, the reference has nothing)
  ref_i     the token's position among the recording's reference tokens (-1 for I)
  ref, hyp  the reference token and the engine's token (normalised, as scored)
  start, end   seconds into the recording
  time_from    where the time came from:
            "engine"       the engine's own word time (C, S, I). Whisper, Parakeet and Granite
                           time their own words; Qwen3, Canary and Nemotron's times come from a
                           forced aligner (findings/word-times/ says how far each sits off);
            "other engine" a deleted token takes the start of the same reference token in an
                           engine that got it right (C), if that falls inside the deleting
                           engine's own gap (half a second of slack either side);
            "neighbours"   otherwise spread evenly over the gap between the deleting engine's
                           words either side; also for the few engine words with no time.
            Deleted tokens have no end.
  speaker   the reference's speaker for the token (an inserted token takes the speaker of the
            reference token before it). Supreme Court names are as the transcript prints them.

THE SECOND TABLE (seconds.parquet), one row per second of every recording (2.26 million):
  corpus, part, recording, second (start of the second, in recording seconds)
  <engine>_C, _S, _D, _I   that engine's tokens whose start falls in the second (blank where the
            engine did not run on that data set: Canary and Granite ran on EdAcc only)
  ref_tokens  reference tokens timed into the second. Each token takes the earliest start among
            its rows in the words table, over every engine and over correct, substituted AND
            deleted rows, so an engine's estimated time for a word it deleted can be the one
            used; there is no check that the times run forward. (Until 11 Dec 2026 this said
            "the earliest correct engine's time, kept only where the times run forward", which
            is what lineup.reference_times does and not what join_step() does.)
  Audio values, one prefix per family (each family's frames file, unchanged):
    sp_   Silero: speech_prob_mean/max, level_dbfs, level_vs_recording_db
    pya_  pyannote's continuous scores: speech and overlap probability, expected speaker count
    spk_  pyannote's hard turns: speakers_active, speech_s, overlap_s
    nz_   Brouhaha: speech probability and share, snr_db, c50_db, snr_db_agreed (where Silero or
          pyannote also hear speech, capped at 30 dB), other_speech
    q_    DNSMOS and SQUIM per 10 s window, on the window's FIRST second only (about one
          second in ten has a value; a user who wants a value on every second must spread
          each window forward, as tools/overnight2_dataset_gap.py does)
    ev_   PANNs: 45 sound-event class probabilities
    vc_   voice: loudness, speech level, clipping, rolloff, energy above 4 kHz, band, syllables,
          syllable rate, pitch (f0, periodicity, voiced seconds), narrowband, octave flags
    lg_   language: top language, its probability, English probability
  Labels, one column per label: lab_<family>_<label> = seconds of that second covered by such a
  span (0 to 1), from all spans; lab_..._sure the same from spans not marked uncertain.
  n_speaker_changes counts pyannote's speaker changes starting in the second. Whole-recording
  labels (recording band, speakers in recording, reverberant recording, clipped recording) and
  the bare turn and speech spans are left out (the frames already carry them).
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import time
from pathlib import Path

FULL = Path(os.environ.get("AUDIO_CONDITIONS_DIR",
                           "D:/scotus-corpus/experiments/audio-conditions/full"))
MASTER = FULL / "master"
WORD_COLUMNS = ["recording", "engine", "op", "ref_i", "ref", "hyp", "start", "end", "time_from",
                "speaker"]
ENGINES = ["Whisper", "Qwen3", "Parakeet", "Nemotron", "Canary", "Granite"]
SLACK = 0.5   # seconds: how far outside the gap another engine's time may fall


# ---------------------------------------------------------------- step 1: words (.venv)
def other_engine_times(lined: dict, lineup) -> list[float | None]:
    """Per reference word: the earliest correct engine's start, None where no engine got it
    or where it breaks the forward-running order (lineup.longest_forward_run)."""
    names = list(lined)
    times: list[float | None] = [None] * len(lined[names[0]][1])
    for name in names:
        _, _, al, words = lined[name]
        rs, hs = al.reference.source_index, al.hypothesis.source_index
        for c in al.chunks:
            if c.kind != "equal":
                continue
            for i, j in zip(range(c.ref_start, c.ref_end), range(c.hyp_start, c.hyp_end)):
                w = words[hs[j]]
                if times[rs[i]] is None and w.start is not None:
                    times[rs[i]] = w.start
    keep = lineup.longest_forward_run(times)
    return [t if i in keep else None for i, t in enumerate(times)]


def recording_words(job: dict) -> tuple[list[tuple], list[str]]:
    """Every engine's aligned tokens for one recording, and any check that failed."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import lineup  # noqa: PLC0415
    lined = lineup.load(job)
    other = other_engine_times(lined, lineup)
    first = lined[next(iter(lined))]
    transcript = first[0]
    turn_of = lineup.word_turns(transcript)
    speakers = [t.speaker for t in transcript.turns]
    rec = job["docket"]
    rows, problems = [], []
    for engine, (_, _, al, words) in lined.items():
        rs, hs = al.reference.source_index, al.hypothesis.source_index
        ref_tok, hyp_tok = al.reference.tokens, al.hypothesis.tokens

        def speaker(ref_index: int) -> str:
            if ref_index < 0 or not rs:
                return ""
            w = rs[min(ref_index, len(rs) - 1)]
            return speakers[turn_of[w]] if w < len(turn_of) else ""

        def word_time(j: int):
            w = words[hs[j]]
            return w.start, w.end

        # Start of the next timed engine word from token j on (for gaps).
        next_start = [None] * (len(hyp_tok) + 1)
        for j in range(len(hyp_tok) - 1, -1, -1):
            s = words[hs[j]].start
            next_start[j] = s if s is not None else next_start[j + 1]
        last_end = 0.0
        counts = {"C": 0, "S": 0, "D": 0, "I": 0}
        start_row = len(rows)
        for c in al.chunks:
            if c.kind in ("equal", "substitute", "insert"):
                op = {"equal": "C", "substitute": "S", "insert": "I"}[c.kind]
                for k, j in enumerate(range(c.hyp_start, c.hyp_end)):
                    i = c.ref_start + k if op != "I" else -1
                    s, e = word_time(j)
                    src = "engine" if s is not None else "neighbours"
                    rows.append((rec, engine, op, i, ref_tok[i] if i >= 0 else "", hyp_tok[j], s, e,
                                 src, speaker(i if i >= 0 else c.ref_start - 1)))
                    counts[op] += 1
                    if e is not None:
                        last_end = max(last_end, e)
            else:   # delete
                n = c.ref_end - c.ref_start
                gap_end = next_start[c.hyp_start]
                if gap_end is None or gap_end < last_end:
                    gap_end = last_end + 0.3 * n
                for k, i in enumerate(range(c.ref_start, c.ref_end)):
                    t = other[rs[i]]
                    if t is not None and last_end - SLACK <= t <= gap_end + SLACK:
                        s, src = t, "other engine"
                    else:
                        s, src = last_end + (k + 0.5) / n * (gap_end - last_end), "neighbours"
                    rows.append((rec, engine, "D", i, ref_tok[i], "", s, None, src, speaker(i)))
                    counts["D"] += 1
        # Engine words with no time: take the mean of the timed rows either side.
        block = rows[start_row:]
        for k, r in enumerate(block):
            if r[6] is None:
                before = next((b[6] for b in reversed(block[:k]) if b[6] is not None), 0.0)
                after = next((a[6] for a in block[k + 1:] if a[6] is not None), before)
                block[k] = (*r[:6], (before + after) / 2, r[7], "neighbours", r[9])
        rows[start_row:] = block
        want = {"C": al.hits, "S": al.substitutions, "D": al.deletions, "I": al.insertions}
        if counts != want:
            problems.append(f"{rec} {engine}: rows {counts} vs alignment {want}")
    return rows, problems


def words_one(job: dict) -> str:
    """Worker: write MASTER/words/<file>.csv.gz for one recording (skips one already there)."""
    import pandas as pd  # noqa: PLC0415
    out = MASTER / "words" / f"{job['file']}.csv.gz"
    if out.exists():
        return f"{job['docket']}: already there"
    rows, problems = recording_words(job)
    if problems:
        return "PROBLEM " + "; ".join(problems)
    tmp = out.with_name(f"{out.name}.{os.getpid()}.tmp")
    pd.DataFrame(rows, columns=WORD_COLUMNS).to_csv(tmp, index=False, compression="gzip")
    os.replace(tmp, out)
    return f"{job['docket']}: {len(rows)} rows"


def words_step(workers: int, limit: int | None) -> None:
    import csv  # noqa: PLC0415
    from concurrent.futures import ProcessPoolExecutor  # noqa: PLC0415
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import lineup  # noqa: PLC0415
    (MASTER / "words").mkdir(parents=True, exist_ok=True)
    with open(FULL / "list.csv", newline="", encoding="utf-8") as fh:
        wanted = {r["recording"]: r["file"] for r in csv.DictReader(fh)}
    jobs = []
    if os.environ.get("AUDIO_CONDITIONS_SET") == "heldout":
        # October Terms 2016 and 2018 are outside lineup.PARTS (hypothesis 15, 10 Dec 2026).
        import combine_model  # noqa: PLC0415
        sources = [combine_model.jobs_for(which) for which in combine_model.FRESH]
    else:
        sources = [lineup.recordings(corpus) for corpus in lineup.PARTS]
    for source in sources:
        for job in source:
            if job["docket"] in wanted:
                jobs.append({**job, "file": wanted[job["docket"]]})
    missing = set(wanted) - {j["docket"] for j in jobs}
    if missing:
        raise SystemExit(f"{len(missing)} recordings of list.csv are not in the line-up: {sorted(missing)[:5]}")
    jobs = jobs[:limit] if limit else jobs
    print(f"{len(jobs)} recordings, {workers} workers", flush=True)
    t0, bad = time.time(), 0
    with ProcessPoolExecutor(workers) as pool:
        for n, msg in enumerate(pool.map(words_one, jobs, chunksize=2), 1):
            bad += msg.startswith("PROBLEM")
            if n % 25 == 0 or msg.startswith("PROBLEM"):
                print(f"{n}/{len(jobs)} {msg} ({(time.time() - t0) / 60:.1f} min)", flush=True)
    print(f"done; {bad} recordings failed the count check", flush=True)


# ---------------------------------------------------------------- step 2: join (tables env)
SKIP_LABELS = {"turn", "exclusive turn", "speech", "speakers in recording", "speakers in excerpt",
               "recording band", "reverberant recording", "clipped recording", "speaker change"}
FRAME_FILES = [("pya", "frames-speaker-scores.csv.gz"), ("spk", "frames-speakers.csv.gz"),
               ("nz", "frames-noise.csv.gz"), ("q", "frames-quality.csv.gz"),
               ("ev", "frames-events.csv.gz"), ("vc", "frames-voice.csv.gz"),
               ("lg", "frames-language.csv.gz")]
SPAN_FILES = ["spans-voice.csv.gz", "spans-speakers.csv.gz", "spans-noise.csv.gz",
              "spans-quality.csv.gz", "spans-events.csv.gz", "spans-language.csv.gz"]


def col_name(family: str, label: str) -> str:
    return "lab_" + "".join(ch if ch.isalnum() else "_" for ch in f"{family}_{label}").strip("_").lower()


def label_coverage(spans, seconds_index):
    """Seconds of each second covered by each label (all spans, and sure ones only)."""
    import numpy as np  # noqa: PLC0415
    import pandas as pd  # noqa: PLC0415
    out = {}
    spans = spans[~spans["label"].isin(SKIP_LABELS) & (spans["end"] > spans["start"])]
    for (family, label), g in spans.groupby(["family", "label"]):
        name = col_name(family, label)
        st, en = g["start"].to_numpy(float), g["end"].to_numpy(float)
        first = np.floor(st).astype(np.int64)
        last = np.ceil(en).astype(np.int64) - 1
        n = np.maximum(last - first + 1, 1)
        rep = np.repeat(np.arange(len(g)), n)
        sec = first[rep] + (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n))
        cover = np.minimum(en[rep], sec + 1) - np.maximum(st[rep], sec)
        df = pd.DataFrame({"recording": g["recording"].to_numpy()[rep], "second": sec.astype(float),
                           "cover": cover, "sure": ~g["uncertain"].astype(bool).to_numpy()[rep]})
        df = df[df["cover"] > 0]
        allc = df.groupby(["recording", "second"])["cover"].sum().clip(upper=1.0)
        surec = df[df["sure"]].groupby(["recording", "second"])["cover"].sum().clip(upper=1.0)
        out[name] = allc.reindex(seconds_index, fill_value=0.0).to_numpy("float32")
        out[name + "_sure"] = surec.reindex(seconds_index, fill_value=0.0).to_numpy("float32")
        print(f"  {name}: {len(g)} spans", flush=True)
    return out


def join_step() -> None:
    import numpy as np  # noqa: PLC0415
    import pandas as pd  # noqa: PLC0415
    t0 = time.time()
    lst = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str})
    # Words.
    parts = []
    for r in lst.itertuples():
        w = pd.read_csv(MASTER / "words" / f"{r.file}.csv.gz", dtype={"recording": str, "ref": str, "hyp": str,
                                                                        "speaker": str}, keep_default_na=False,
                        na_values={"start": [""], "end": [""]})
        w.insert(0, "part", r.part)
        w.insert(0, "corpus", r.corpus)
        parts.append(w)
    words = pd.concat(parts, ignore_index=True)
    for c in ["corpus", "part", "recording", "engine", "op", "time_from", "speaker"]:
        words[c] = words[c].astype("category")
    words["start"] = pd.to_numeric(words["start"], errors="coerce").astype("float32")
    words["end"] = pd.to_numeric(words["end"], errors="coerce").astype("float32")
    words["ref_i"] = words["ref_i"].astype("int32")
    words.to_parquet(MASTER / "words.parquet", index=False, compression="zstd")
    print(f"words.parquet: {len(words):,} rows ({(time.time() - t0) / 60:.1f} min)", flush=True)

    # The seconds: Silero's per-second frames give every second of every recording.
    sp = pd.concat([pd.read_csv(FULL / "parts" / "speech" / f"{f}.frames.csv", dtype={"recording": str})
                    for f in lst["file"]], ignore_index=True)
    sp = sp.rename(columns={c: f"sp_{c}" for c in sp.columns if c not in ("recording", "second")})
    sec = lst[["recording", "corpus", "part"]].merge(sp, on="recording", how="right")
    key = pd.MultiIndex.from_frame(sec[["recording", "second"]])
    print(f"{len(sec):,} seconds", flush=True)

    # Engine counts per second.
    w = words[["recording", "engine", "op", "start"]].copy()
    w["second"] = np.floor(w["start"].astype("float64"))
    counts = (w.groupby(["recording", "second", "engine", "op"], observed=True).size()
              .unstack(["engine", "op"], fill_value=0))
    counts.columns = [f"{e}_{o}" for e, o in counts.columns]
    sec = sec.merge(counts.reset_index().astype({"recording": str}), on=["recording", "second"], how="left")
    ran = words.groupby(["recording", "engine"], observed=True).size().reset_index()[["recording", "engine"]]
    for e in ENGINES:
        cols = [f"{e}_{o}" for o in "CSDI"]
        for c in cols:
            if c not in sec:
                sec[c] = np.nan
        has = sec["recording"].isin(set(ran.loc[ran["engine"] == e, "recording"].astype(str)))
        sec.loc[has, cols] = sec.loc[has, cols].fillna(0)
        sec.loc[~has, cols] = np.nan
    # Reference tokens per second: each token's time from the C rows of any engine, earliest.
    ref = words[words["op"].isin(["C", "S", "D"])].groupby(["recording", "ref_i"], observed=True)["start"].min()
    ref = ref.reset_index()
    ref["second"] = np.floor(ref["start"].astype("float64"))
    rc = ref.groupby(["recording", "second"], observed=True).size().rename("ref_tokens").reset_index()
    sec = sec.merge(rc.astype({"recording": str}), on=["recording", "second"], how="left")
    sec["ref_tokens"] = sec["ref_tokens"].fillna(0).astype("int32")
    print(f"engine counts joined ({(time.time() - t0) / 60:.1f} min)", flush=True)

    # Audio values.
    for prefix, name in FRAME_FILES:
        f = pd.read_csv(FULL / name, dtype={"recording": str}, low_memory=False)
        f = f.drop_duplicates(["recording", "second"])
        f = f.rename(columns={c: f"{prefix}_{c}" for c in f.columns if c not in ("recording", "second")})
        sec = sec.merge(f, on=["recording", "second"], how="left")
        print(f"  joined {name}: {f.shape[1] - 2} columns", flush=True)
    # Labels.
    spans = pd.concat([pd.read_csv(FULL / s, dtype={"recording": str}, low_memory=False) for s in SPAN_FILES]
                      + [pd.concat([pd.read_csv(FULL / "parts" / "speech" / f"{f}.spans.csv",
                                                dtype={"recording": str}) for f in lst["file"]])],
                      ignore_index=True)
    key = pd.MultiIndex.from_frame(sec[["recording", "second"]])
    cover = label_coverage(spans, key)
    sec = pd.concat([sec, pd.DataFrame(cover, index=sec.index)], axis=1)
    ch = spans[spans["label"] == "speaker change"].copy()
    ch["second"] = np.floor(ch["start"])
    n_ch = ch.groupby(["recording", "second"]).size()
    sec["n_speaker_changes"] = n_ch.reindex(key, fill_value=0).to_numpy("int16")
    for c in ["corpus", "part", "recording"]:
        sec[c] = sec[c].astype("category")
    sec.to_parquet(MASTER / "seconds.parquet", index=False, compression="zstd")
    sec.to_csv(MASTER / "seconds.csv.gz", index=False, compression="gzip")
    print(f"seconds.parquet and seconds.csv.gz: {len(sec):,} rows, {sec.shape[1]} columns "
          f"({(time.time() - t0) / 60:.1f} min)", flush=True)


#: --first-look: each condition as a mask on the second table (a label covering at least half
#: the second, or a speaker change starting in it).
CONDITIONS = {
    "overlap": lambda s: s["lab_speakers_overlap"] >= 0.5,
    "speaker change": lambda s: s["n_speaker_changes"] > 0,
    "low or very low SNR": lambda s: (s["lab_noise_low_snr"] + s["lab_noise_very_low_snr"]) >= 0.5,
    "reverberant speaker": lambda s: s["lab_noise_reverberant_speaker"] >= 0.5,
    "music": lambda s: s["lab_events_music"] >= 0.5,
    "laughter": lambda s: s["lab_events_laughter"] >= 0.5,
    "not English": lambda s: s["lab_language_not_english"] >= 0.5,
    "fast speech": lambda s: s["lab_voice_fast_speech"] >= 0.5,
    "slow speech": lambda s: s["lab_voice_slow_speech"] >= 0.5,
    "narrowband": lambda s: s["lab_voice_narrowband"] >= 0.5,
    "poor quality": lambda s: s["lab_quality_poor_quality"] >= 0.5,
}
FIRST_LOOK = Path(__file__).resolve().parents[2] / "findings" / "audio-conditions" / "first-look.csv"


def first_look() -> None:
    """Error rate in seconds with and without each condition, per data set and engine, and
    pooled over the four engines every data set has. Descriptive only: no test, and seconds of
    one recording are not independent. Writes findings/audio-conditions/first-look.csv."""
    import pandas as pd  # noqa: PLC0415
    s = pd.read_parquet(MASTER / "seconds.parquet")
    rows = []
    for name, rule in CONDITIONS.items():
        mask = rule(s)
        for corpus, g in s.groupby("corpus", observed=True):
            m = mask.loc[g.index]
            for engine in ["4 engines pooled", *ENGINES]:
                es = ["Whisper", "Qwen3", "Parakeet", "Nemotron"] if engine == "4 engines pooled" else [engine]
                if g[f"{es[0]}_C"].isna().all():
                    continue
                err = sum(g[f"{e}_S"] + g[f"{e}_D"] + g[f"{e}_I"] for e in es)
                n = sum(g[f"{e}_C"] + g[f"{e}_S"] + g[f"{e}_D"] for e in es)
                ew, nw, eo, no = err[m].sum(), n[m].sum(), err[~m].sum(), n[~m].sum()
                rows.append({"condition": name, "corpus": corpus, "engine": engine,
                             "seconds_with": int(m.sum()), "ref_tokens_with": int(nw),
                             "err_pct_with": round(100 * ew / nw, 2) if nw else None,
                             "err_pct_without": round(100 * eo / no, 2) if no else None,
                             "ratio": round((ew / nw) / (eo / no), 2) if nw and no and eo else None})
    out = pd.DataFrame(rows)
    out.to_csv(FIRST_LOOK, index=False)
    print(out[out["engine"] == "4 engines pooled"].to_string(index=False))
    print(f"wrote {FIRST_LOOK} ({len(out)} rows)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--words", action="store_true", help="step 1, in the project .venv")
    parser.add_argument("--join", action="store_true", help="step 2, in the tables environment")
    parser.add_argument("--workers", type=int, default=12)
    parser.add_argument("--limit", type=int, help="--words: only the first N recordings (a test)")
    parser.add_argument("--first-look", action="store_true",
                        help="error rate with and without each condition (tables environment)")
    args = parser.parse_args()
    if args.first_look:
        return first_look()
    if args.words:
        return words_step(args.workers, args.limit)
    if args.join:
        return join_step()
    parser.print_help()


if __name__ == "__main__":
    main()
