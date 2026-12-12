"""Find stretches where one engine's transcript breaks down while another engine is fine.

The Nemotron integrity check (findings/integrity/README.md, 16 Nov) found stretches of the
line-up's Nemotron transcripts that are not ordinary errors: words piled into a few seconds
(times collapsed), speech dropped, or speech that was never said. Fed the same audio as a
one-minute clip, Nemotron got them right. Errors inside such a stretch are the way we ran
the engine (whole recordings at once), not what it hears, so they should be held back like
the other suspect fingerprints.

Every recording is cut into one-minute windows by the record's word times. In each window,
each engine's errors are counted from its line-up alignment (the study's normalisation). A
window is flagged for an engine when its error rate is over BROKEN while the best other
engine's is under FINE, with at least MIN_WORDS words of record.

    python tools/broken_stretches.py
    python tools/broken_stretches.py redo-jobs [engine]        # cut each new stretch to a WAV (default Nemotron)
    python tools/broken_stretches.py redo-local Granite        # transcribe them here, 30 s pieces (graphics card)
    python tools/broken_stretches.py redo-score [engine]

Writes findings/integrity/broken-stretches.csv and prints counts by engine and data set.

After any new Nemotron run, the whole repair, in order (8 Dec 2026):
  1. python tools/broken_stretches.py                 sweep the current line-up
  2. python tools/broken_stretches.py redo-jobs        a new run-broken-nemotron-<n> folder with
                                                       only the stretches no earlier pass covers
  3. python -m scotus_asr.remote run --run <that folder> ...   (RunPod; Secure for CORAAL and
                                                       Earnings-22 audio)
  4. python tools/broken_stretches.py redo-score       did it help?
  5. python tools/nemotron_splice.py                   splice every pass's stretches the line-up's
                                                       runs do not have yet, into new -spliced runs
  6. point tools/lineup.py at them, rescore_runs.py each, then tools/rebuild.py
  7. sweep again (step 1): what is left should be minutes the repair could not mend.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lineup  # noqa: E402

CAPSTONE = Path(__file__).resolve().parents[1]
OUT = CAPSTONE / "findings" / "integrity" / "broken-stretches.csv"
CORPORA = ["scotus", "edacc", "coraal", "earnings22"]
WINDOW = 60.0
BROKEN, FINE, MIN_WORDS = 0.5, 0.25, 30


def window_errors(lined: dict, times: list[float]) -> dict:
    """{(engine, window): [record words, errors]}.

    A stretch of errors is booked word by word on the minutes its record words fall in; extra
    engine words beyond the stretch's record words are spread evenly over the same minutes,
    and a stretch of extra words alone goes on the minute where it sits.

    Until 8 Dec 2026 a whole stretch went on the minute of its first record word. jiwer
    gives a long drop as ONE stretch, so a hole several minutes long showed as one broken
    minute ("2143 errors on 199 words") and the minutes after it as error-free. Only that
    first minute was transcribed again on 16 Nov, and 21-439 kept no Nemotron word from
    2336 to 3005 s (findings/integrity/README.md, 8 Dec).
    """
    out = defaultdict(lambda: [0, 0])
    for name, (_, _, al, _) in lined.items():
        src = al.reference.source_index
        if not len(src):
            continue

        def window(k: int) -> int:
            return int(times[src[min(k, len(src) - 1)]] // WINDOW)

        for k in range(len(src)):
            out[(name, window(k))][0] += 1
        for ch in al.chunks:
            if ch.kind == "equal":
                continue
            r, h = ch.ref_end - ch.ref_start, ch.hyp_end - ch.hyp_start
            if r == 0:
                out[(name, window(ch.ref_start))][1] += h
                continue
            n = max(r, h)
            for c in range(n):
                out[(name, window(ch.ref_start + c * r // n))][1] += 1
    return out


def main() -> int:
    rows, totals = [], defaultdict(int)
    for corpus in CORPORA:
        for job in lineup.recordings(corpus):
            try:
                lined = lineup.load(job)
            except Exception as e:  # noqa: BLE001 - report and go on
                print(f"{corpus} {job['docket']}: {e}")
                continue
            times = lineup.reference_times(lined)
            counts = window_errors(lined, times)
            engines = list(lined)
            windows = {w for _, w in counts}
            for w in sorted(windows):
                rate = {e: counts[(e, w)][1] / counts[(e, w)][0]
                        for e in engines if counts[(e, w)][0] >= MIN_WORDS}
                for e in rate:
                    totals[(corpus, e)] += 1
                    others = [r for o, r in rate.items() if o != e]
                    if others and rate[e] > BROKEN and min(others) < FINE:
                        rows.append({"corpus": corpus, "recording": job["docket"], "engine": e,
                                     "start": w * WINDOW, "end": (w + 1) * WINDOW,
                                     "record_words": counts[(e, w)][0],
                                     "errors": counts[(e, w)][1], "rate": round(rate[e], 3),
                                     "best_other": round(min(others), 3)})
    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False)
    print(f"{len(out)} broken one-minute windows -> {OUT}\n")
    t = pd.Series(totals).rename("windows").rename_axis(["corpus", "engine"]).reset_index()
    n = out.groupby(["corpus", "engine"]).size().rename("broken").reset_index() if len(out) else \
        pd.DataFrame(columns=["corpus", "engine", "broken"])
    rec = out.groupby(["corpus", "engine"]).recording.nunique().rename("recordings").reset_index() \
        if len(out) else pd.DataFrame(columns=["corpus", "engine", "recordings"])
    t = t.merge(n, how="left").merge(rec, how="left").fillna(0)
    t["share"] = (t.broken / t.windows).round(4)
    print(t.to_string(index=False))
    return 0


PAD = 15.0  # seconds of run-up either side of a broken stretch
#: Piece length for stretches transcribed again on RunPod from 8 Dec 2026. The 16 Nov pass used
#: the runner's 280 s, but 280 s pieces are themselves what fails by ending early (t02071,
#: t02302), and a stretch can now be many minutes long.
REDO_PIECE_SECONDS = 120.0


def redo_run(engine: str = "Nemotron") -> Path:
    """The first folder where `engine`'s broken stretches were cut and transcribed again."""
    return lineup.scotus_root() / "experiments" / "integrity" / f"run-broken-{engine.lower()}"


REDO_RUN = redo_run("Nemotron")  # the name nemotron_splice.py used before 17 Nov 2026


def redo_runs(engine: str = "Nemotron") -> list[Path]:
    """Every pass of `engine`'s stretches transcribed again, oldest first: run-broken-nemotron
    (16 Nov), run-broken-nemotron-2 (8 Dec), ... Each folder's clip-bounds.json gives, per
    stretch, [corpus, recording, clip from, clip to, broken from, broken to] in seconds."""
    first = redo_run(engine)
    found = [first] if (first / "clip-bounds.json").exists() else []
    k = 2
    while (first.parent / f"{first.name}-{k}" / "clip-bounds.json").exists():
        found.append(first.parent / f"{first.name}-{k}")
        k += 1
    return found


def redo_score_file(engine: str, k: int) -> Path:
    """Pass k's (1, 2, ...) redo-score table: broken-redo-<engine>.csv, then -2, -3, ..."""
    return OUT.parent / f"broken-redo-{engine.lower()}{'' if k == 1 else f'-{k}'}.csv"


def done_stretches(engine: str = "Nemotron") -> list[dict]:
    """Every stretch already transcribed again, from every pass, with where its answer is and
    where redo-score put its scores ("score": that table, or None before redo-score runs)."""
    out = []
    for k, run_dir in enumerate(redo_runs(engine), start=1):
        score = redo_score_file(engine, k)
        bounds = json.loads((run_dir / "clip-bounds.json").read_text(encoding="utf-8"))
        for docket, v in bounds.items():
            if len(v) < 6:
                raise SystemExit(f"{run_dir}/clip-bounds.json: {docket} has no broken from/to; "
                                 "every entry needs [corpus, recording, lo, hi, s, e]")
            out.append({"docket": docket, "corpus": v[0], "recording": str(v[1]), "lo": v[2], "hi": v[3],
                        "s": v[4], "e": v[5], "run": run_dir, "score": score if score.exists() else None})
    return out


def redo_jobs(engine: str = "Nemotron") -> int:
    """Cut each broken stretch of `engine` that no earlier pass covers (neighbouring broken
    minutes joined, PAD either side) to a WAV, in a new RunPod run folder, so the stretch can
    be transcribed again on its own in REDO_PIECE_SECONDS pieces.

    A broken minute inside a stretch an earlier pass already did is not done again: the same
    audio would give the same answer. Those are counted and printed."""
    import librosa
    import soundfile as sf
    b = pd.read_csv(OUT)
    b = b[b.engine == engine].sort_values(["corpus", "recording", "start"])
    done = done_stretches(engine)
    covered = {(d["corpus"], d["recording"]): [] for d in done}
    for d in done:
        covered[(d["corpus"], d["recording"])].append((d["s"], d["e"]))
    inside = b.apply(lambda r: any(s <= r.start < e for s, e in covered.get((r.corpus, str(r.recording)), [])),
                     axis=1) if len(b) else pd.Series(dtype=bool)
    if len(b):
        print(f"{int(inside.sum())} of {len(b)} broken minutes are inside stretches already transcribed again; "
              "they are left as they are")
        b = b[~inside]
    if not len(b):
        print("No broken minutes left to transcribe again.")
        return 0
    first = redo_run(engine)
    run_dir = first if not done else first.parent / f"{first.name}-{len(redo_runs(engine)) + 1}"
    if (run_dir / "jobs.json").exists():
        raise SystemExit(f"{run_dir} already has jobs.json; finish or remove it first")
    clips = run_dir / "clips"
    clips.mkdir(parents=True, exist_ok=True)
    out, bounds = [], {}
    for (corpus, recording), g in b.groupby(["corpus", "recording"], sort=False):
        job = next(j for j in lineup.recordings(corpus) if str(j["docket"]) == str(recording))
        stretches = []
        for s, e in zip(g.start, g.end):
            if stretches and s <= stretches[-1][1]:
                stretches[-1][1] = e
            else:
                stretches.append([s, e])
        for s, e in stretches:
            lo, hi = max(0.0, s - PAD), e + PAD
            docket = f"{recording}_at_{int(s)}"
            path = clips / f"{docket}.wav"
            audio, _ = librosa.load(str(job["audio"]), sr=16000, mono=True, offset=lo, duration=hi - lo)
            sf.write(str(path), audio, 16000, subtype="PCM_16")
            hi = lo + len(audio) / 16000
            out.append({"docket": docket, "audio": str(path), "corpus": corpus, "part": job["term"]})
            bounds[docket] = [corpus, str(recording), round(lo, 2), round(hi, 2), float(s), float(e)]
    out.sort(key=lambda j: j["corpus"] != "scotus")
    (run_dir / "jobs.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    (run_dir / "clip-bounds.json").write_text(json.dumps(bounds, indent=1), encoding="utf-8")
    if engine == "Nemotron":
        # The runner reads these (scotus_asr/remote/__main__.py, _run_config); the pieces get
        # their own folder so nothing cut for an earlier pass is picked up.
        (run_dir / "remote-run.json").write_text(json.dumps(
            {"prompt": "verbatim", "chunk_seconds": REDO_PIECE_SECONDS, "overlap_seconds": 8.0,
             "pieces": str(run_dir / "pieces")}, indent=1), encoding="utf-8")
    hours = sum(v[3] - v[2] for v in bounds.values()) / 3600
    by = pd.Series([v[0] for v in bounds.values()]).value_counts().to_dict()
    print(f"{run_dir}: {len(out)} stretches {by}, {hours:.2f} hours of audio")
    return 0


def redo_score(engine: str = "Nemotron") -> int:
    """Inside each broken minute: the record's words, the line-up transcript's errors, the
    stretch transcribed again on its own, and the best other engine's errors. For the latest
    pass; the first pass's table is broken-redo-<engine>.csv, later ones add -<pass>."""
    passes = redo_runs(engine)
    run_dir = passes[-1]
    from integrity_context import scored_errors
    b = pd.read_csv(OUT)
    b = b[b.engine == engine]
    bounds = json.loads((run_dir / "clip-bounds.json").read_text(encoding="utf-8"))
    rows = []
    by_rec: dict = defaultdict(list)
    for docket, v in bounds.items():
        corpus, recording, lo, hi = v[:4]
        by_rec[(corpus, recording)].append((docket, lo, hi))
    for (corpus, recording), clips in by_rec.items():
        job = next(j for j in lineup.recordings(corpus) if str(j["docket"]) == recording)
        lined = lineup.load(job)
        times = lineup.reference_times(lined)
        ref = lined[engine][1]
        for docket, lo, hi in clips:
            path = next((run_dir / "asr").glob(f"{docket}.*.json"), None)
            if path is None:
                continue
            d = json.loads(path.read_text(encoding="utf-8"))
            new = [w["text"] for s in d["segments"] for w in s.get("words", [])]
            mins = b[(b.corpus == corpus) & (b.recording.astype(str) == recording)
                     & (b.start >= lo) & (b.start < hi)]
            idx = [i for i, t in enumerate(times) if lo - 2 <= t < hi + 2]
            if not idx or not len(mins):
                continue
            i0, i1 = idx[0], idx[-1] + 1
            scored = {i - i0 for i in range(i0, i1)
                      if any(s <= times[i] < e for s, e in zip(mins.start, mins.end))}
            row = {"corpus": corpus, "recording": recording, "stretch": docket,
                   "minutes": len(mins)}
            n, row["new_errors"] = scored_errors(ref[i0:i1], new, scored)
            row["record_words"] = n
            for name, (_, _, _, words) in lined.items():
                hyp = [w.text for w in words if w.start is not None and lo - 30 <= w.start < hi + 30]
                row[f"{name}_errors"] = scored_errors(ref[i0:i1], hyp, scored)[1]
            rows.append(row)
    t = pd.DataFrame(rows)
    t.to_csv(redo_score_file(engine, len(passes)), index=False)
    others = [c for c in t.columns if c.endswith("_errors") and c not in ("new_errors", f"{engine}_errors")]
    t["best_other_errors"] = t[others].min(axis=1)
    g = t.groupby("corpus")[["minutes", "record_words", f"{engine}_errors", "new_errors", "best_other_errors"]].sum()
    g.loc["All"] = g.sum()
    for c in (f"{engine}_errors", "new_errors", "best_other_errors"):
        g[c.replace("_errors", "_rate")] = (g[c] / g.record_words).round(3)
    print(g.to_string())
    return 0


def redo_local(engine: str, chunk_seconds: float = 30.0) -> int:
    """Transcribe `engine`'s cut stretches on this machine, with the settings of the run the
    line-up uses except the piece length (17 Nov 2026, Granite).

    Granite loops on pieces somewhere past 60 s (granite_engine.CHUNK_SECONDS). The EdAcc run
    used 60 s, and in 26 pieces every temperature looped; those are its broken stretches.
    Shorter pieces are the fix its own notes give, so the stretches are read again at 30 s."""
    import dataclasses
    import logging
    import yaml
    from scotus_asr.asr.registry import build_engine
    from scotus_asr.config import AsrSettings
    run_dir = redo_runs(engine)[-1] if redo_runs(engine) else redo_run(engine)
    jobs = json.loads((run_dir / "jobs.json").read_text(encoding="utf-8"))
    (run_dir / "asr").mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=run_dir / "run.log", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    if engine == "Granite":
        from scotus_asr.asr import granite_engine
        granite_engine.CHUNK_SECONDS = chunk_seconds  # read at call time by transcribe()
    built, name = None, None
    for n, j in enumerate(jobs, 1):
        rec = next(r for r in lineup.recordings(j["corpus"]) if j["docket"].startswith(f"{r['docket']}_at_"))
        run = next(m for m in rec["models"] if m.name == engine)
        if built is None:
            used = yaml.safe_load((run.run_dir / "config_used.yaml").read_text(encoding="utf-8"))
            known = {f.name for f in dataclasses.fields(AsrSettings)}
            settings = AsrSettings(**{k: v for k, v in used["asr"].items() if k in known})
            built = build_engine(settings)
            name = used["asr"]["engine_name"]
            (run_dir / "settings.json").write_text(json.dumps(
                {"from_run": str(run.run_dir), "chunk_seconds": chunk_seconds}, indent=1), encoding="utf-8")
        out = run_dir / "asr" / f"{j['docket']}.{name}.json"
        if out.exists():
            continue
        result = built.transcribe(Path(j["audio"]), j["docket"])
        out.write_text(json.dumps(result.to_dict(), indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"  {n}/{len(jobs)} {j['docket']}", flush=True)
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "redo-local":
        sys.exit(redo_local(args[1]))
    if args and args[0] == "redo-score":
        sys.exit(redo_score(*args[1:2]))
    if args and args[0] == "redo-jobs":
        sys.exit(redo_jobs(*args[1:2]))
    sys.exit(main())
