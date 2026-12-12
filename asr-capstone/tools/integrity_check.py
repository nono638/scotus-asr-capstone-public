"""Integrity check: is each error the engine's, or did our pipeline cause it? (16 Nov 2026)

Noah (15 Nov): "if our Whisper ASR work was so flawed, how do we know none of the other ASR
work is flawed?" Whisper's skips came from how we called it, and Parakeet's from our
re-read of its silences; only those two engines' skips were ever re-decoded. This check
covers every engine and every kind of error, not just skips.

For a random sample of each engine's error cases (findings/judge/full-v1.csv, the cases
the judges and the site use), the engine is handed the audio around the error again, cut
fresh from the source file, with none of our piece cutting, joining or re-reading in the
way. Two clips, cut at different places so one unlucky cut cannot decide it:

    a   30 s before the error to 30 s after it
    b   45 s before to 15 s after

Each clip goes through the engine's own transcribe() with the settings of the run the
line-up uses (its config_used.yaml), as tools/probe_skips.py does. Nemotron runs on a
rented card: `nemotron-jobs` cuts its clips into a run folder for scotus_asr.remote.

The verdict compares two short strings in the new text: the engine's neighbouring words
with the engine's version in the middle, and the same neighbours with the record's
version. The neighbours are the same in both, so only the disputed words can tip it.

    same     the engine wrote its error again: the engine's own
    gone     it wrote the record's version: the error depended on our cutting, joining
             or context, so a card should not blame the engine without a look
    unclear  neither fits well, or the two versions are the same once normalised

Both clips "same" is the engine's; both "gone" points at us (or at the context the
long recording gave the engine); one of each is mixed. Errors near one of the engine's
piece joins (`near_join`) are reported apart.

Decodes and verdicts are kept apart: decodes.csv holds the text each clip gave, and
`report` works the verdicts out from it, so the comparison can be improved without
decoding again.

    python tools/integrity_check.py sample --engines Qwen3 Nemotron   # processor
    python tools/integrity_check.py selftest                          # processor: the comparison on saved transcripts
    python tools/integrity_check.py decode --engine Qwen3             # graphics card
    python tools/integrity_check.py nemotron-jobs                     # processor: clips + jobs.json for RunPod
    python tools/integrity_check.py nemotron-collect                  # read the RunPod answers into decodes.csv
    python tools/integrity_check.py report

Whisper and Parakeet are sampled after their re-runs (W1, guarded) are in the line-up and
the judge cases are rebuilt from them; sampling them now would test runs being replaced.
"""
from __future__ import annotations

import argparse
import csv
import dataclasses
import difflib
import json
import random
import re
import sys
import tempfile
import time
from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))
import audit_skips  # noqa: E402
import lineup  # noqa: E402
import piece_map  # noqa: E402

CASES = CAPSTONE / "findings" / "judge" / "full-v1.csv"
OUT = CAPSTONE / "findings" / "integrity"
SAMPLE = OUT / "sample.csv"
DECODES = OUT / "decodes.csv"
VERDICTS = OUT / "verdicts.csv"
NEMOTRON_RUN = lineup.scotus_root() / "experiments" / "integrity" / "run-integrity-nemotron"

CORPORA = ["scotus", "edacc", "coraal", "earnings22"]
PER = 50
SEED = 2026
SAMPLE_RATE = 16000
CLIPS = {"a": (30.0, 30.0), "b": (45.0, 15.0)}
#: Words of the engine's own neighbours either side of the disputed words.
SIDE = 4
#: The better of the two strings must match at least this well, and beat the other by
#: more than MARGIN, for a verdict other than "unclear".
FIT = 0.6
MARGIN = 0.02
#: A case this close to one of the engine's piece joins is reported apart.
NEAR_JOIN = 15.0
DECODE_COLUMNS = ["case", "engine", "clip", "lo", "hi", "seconds", "text"]


def tokens(text: str) -> list[str]:
    return audit_skips.tokens_of(str(text).split())


def split_context(context: str) -> tuple[list[str], list[str], list[str]]:
    """'left [middle] right' -> normalised tokens of each part."""
    m = re.match(r"^(.*?)\[(.*?)\](.*)$", str(context), flags=re.S)
    if not m:
        return [], [], []
    return tokens(m.group(1)), tokens(m.group(2)), tokens(m.group(3))


def best_fit(needle: list[str], hay: list[str]) -> float:
    """How well `needle` matches its best window of `hay` (0-1)."""
    if not needle or not hay:
        return 0.0
    n, best = len(needle), 0.0
    for size in {max(1, n - 2), n, n + 2}:
        for i in range(0, max(1, len(hay) - size + 1)):
            r = difflib.SequenceMatcher(None, needle, hay[i:i + size], autojunk=False).ratio()
            if r > best:
                best = r
    return best


def verdict(case: pd.Series, text: str) -> tuple[str, float, float]:
    """('same' | 'gone' | 'unclear' | 'untestable', fit of the engine's version, of the record's)."""
    left, eng_mid, right = split_context(case.engine_context)
    _, rec_mid, _ = split_context(case.record_context)
    if not eng_mid and str(case.engine_wrote).strip():
        eng_mid = tokens(case.engine_wrote)
    if not rec_mid and str(case.record).strip():
        rec_mid = tokens(case.record)
    if eng_mid == rec_mid:
        return "untestable", 0.0, 0.0
    hay = tokens(text)
    engine_version = left[-SIDE:] + eng_mid + right[:SIDE]
    record_version = left[-SIDE:] + rec_mid + right[:SIDE]
    fe, fr = best_fit(engine_version, hay), best_fit(record_version, hay)
    if max(fe, fr) < FIT or abs(fe - fr) <= MARGIN:
        return "unclear", round(fe, 3), round(fr, 3)
    return ("same" if fe > fr else "gone"), round(fe, 3), round(fr, 3)


def cases(counted_only: bool = True) -> pd.DataFrame:
    t = pd.read_csv(CASES, dtype=str, keep_default_na=False)
    # The report reads every case: one sampled while counted may be set aside later (a
    # scoring change), and its re-decode is still evidence about the engine.
    return t[((t.not_counted == "") | (not counted_only)) & t.corpus.isin(CORPORA)]


def jobs_of(corpus: str) -> dict:
    return {str(j["docket"]): j for j in lineup.recordings(corpus)}


def run_of(job: dict, engine: str):
    return next((m for m in job["models"] if m.name == engine), None)


def saved_words(run, recording: str) -> list[tuple[float, str]]:
    data = json.loads(Path(run.asr_file(recording)).read_text(encoding="utf-8"))
    return [(w["start"], w["text"]) for s in data["segments"] for w in s.get("words", [])
            if w.get("start") is not None]


def clip_bounds(case, name: str) -> tuple[float, float]:
    before, after = CLIPS[name]
    return max(0.0, float(case.start) - before), float(case.end) + after


# --- sample -------------------------------------------------------------------

def sample(engines: list[str]) -> int:
    t = cases()
    old = pd.read_csv(SAMPLE, dtype=str, keep_default_na=False) if SAMPLE.exists() else pd.DataFrame()
    have = set(old.engine) if len(old) else set()
    rows = []
    for engine in engines:
        if engine in have:
            print(f"{engine}: already sampled; delete its rows from {SAMPLE.name} to draw again")
            continue
        for corpus in CORPORA:
            pool = t[(t.engine == engine) & (t.corpus == corpus)]
            if not len(pool):
                continue
            ids = sorted(pool.case)
            drawn = random.Random(f"{SEED}-{engine}-{corpus}").sample(ids, min(PER, len(ids)))
            jobs = jobs_of(corpus)
            for c in pool.set_index("case").loc[drawn].reset_index().itertuples():
                job = jobs.get(c.recording)
                run = run_of(job, engine) if job else None
                near = ""
                if run is not None:
                    try:
                        seconds = float(json.loads(Path(run.asr_file(c.recording)).read_text(
                            encoding="utf-8")).get("audio_seconds") or 0.0)
                        d, _ = piece_map.nearest(piece_map.joins(run, c.recording, seconds),
                                                 float(c.start), float(c.end))
                        near = "" if d is None else round(d, 1)
                    except Exception as error:  # noqa: BLE001
                        near = f"? {type(error).__name__}"
                rows.append({"case": c.case, "engine": engine, "corpus": corpus, "part": c.part,
                             "recording": c.recording, "kind": c.kind, "subkind": c.subkind,
                             "start": c.start, "end": c.end, "record": c.record,
                             "engine_wrote": c.engine_wrote, "others_right": c.others_right,
                             "join_seconds": near, "chance": round(len(drawn) / len(pool), 5),
                             "run": run.run_dir.name if run else "", "pool": len(pool)})
            print(f"{engine} {corpus}: {len(drawn)} of {len(pool)} cases")
    if rows:
        OUT.mkdir(parents=True, exist_ok=True)
        pd.concat([old, pd.DataFrame(rows)]).to_csv(SAMPLE, index=False)
    print(f"{SAMPLE}: {len(old) + len(rows)} cases")
    return 0


# --- self-test on saved transcripts --------------------------------------------

def selftest() -> int:
    """The comparison, run on transcripts we already have, before any decoding.

    The engine's own saved words around each case should come out "same"; another engine
    that the case table says got it right should come out "gone".
    """
    s = pd.read_csv(SAMPLE, dtype=str, keep_default_na=False)
    full = cases().set_index("case")
    out = []
    for corpus, rows in s.groupby("corpus"):
        jobs = jobs_of(corpus)
        for r in rows.itertuples():
            case, job = full.loc[r.case], jobs.get(r.recording)
            if job is None:
                continue
            lo, hi = clip_bounds(case, "a")
            own = run_of(job, r.engine)
            text = " ".join(w for t, w in saved_words(own, r.recording) if lo <= t <= hi)
            v_own = verdict(case, text)[0]
            other = next((e for e in str(r.others_right).split() if run_of(job, e)), "")
            v_other = ""
            if other:
                text = " ".join(w for t, w in saved_words(run_of(job, other), r.recording) if lo <= t <= hi)
                v_other = verdict(case, text)[0]
            out.append({"case": r.case, "engine": r.engine, "corpus": corpus, "kind": r.kind,
                        "own": v_own, "other": other, "other_verdict": v_other})
    t = pd.DataFrame(out)
    t.to_csv(OUT / "selftest.csv", index=False)
    print("the engine's own saved transcript (should be 'same'):")
    print(pd.crosstab([t.engine, t.kind], t.own, margins=True).to_string())
    o = t[t.other != ""]
    print("\nan engine the table says got it right (should be 'gone'):")
    print(pd.crosstab([o.engine, o.kind], o.other_verdict, margins=True).to_string())
    return 0


# --- decoding on this laptop's card ----------------------------------------------

def decode(engine_name: str, limit: int | None) -> int:
    import librosa
    import soundfile as sf
    import yaml
    from scotus_asr.asr.registry import build_engine
    from scotus_asr.config import AsrSettings

    s = pd.read_csv(SAMPLE, dtype=str, keep_default_na=False)
    s = s[s.engine == engine_name]
    done = set()
    if DECODES.exists():
        d = pd.read_csv(DECODES, dtype=str, keep_default_na=False)
        done = {(r.case, r.clip) for r in d.itertuples() if not r.text.startswith("ERROR")}
    full = cases().set_index("case")
    todo = [(r, name) for r in s.itertuples() for name in CLIPS if (r.case, name) not in done]
    if limit:
        todo = todo[:limit]
    print(f"{engine_name}: {len(todo)} clips to decode", flush=True)
    if not todo:
        return 0
    fresh = not DECODES.exists()
    engines, began = {}, time.time()
    jobs = {c: jobs_of(c) for c in {r.corpus for r, _ in todo}}
    with DECODES.open("a", encoding="utf-8", newline="") as handle:
        out = csv.DictWriter(handle, fieldnames=DECODE_COLUMNS)
        if fresh:
            out.writeheader()
        for n, (r, name) in enumerate(todo, 1):
            job = jobs[r.corpus][r.recording]
            run = run_of(job, engine_name)
            if run.run_dir not in engines:   # one model per distinct setting
                used = yaml.safe_load((run.run_dir / "config_used.yaml").read_text(encoding="utf-8"))
                known = {f.name for f in dataclasses.fields(AsrSettings)}
                key = yaml.safe_dump({k: v for k, v in used["asr"].items() if k in known}, sort_keys=True)
                if key not in engines:
                    engines[key] = build_engine(AsrSettings(**yaml.safe_load(key)))
                engines[run.run_dir] = engines[key]
            lo, hi = clip_bounds(full.loc[r.case], name)
            started = time.time()
            try:
                audio, _ = librosa.load(str(job["audio"]), sr=SAMPLE_RATE, mono=True, offset=lo, duration=hi - lo)
                with tempfile.TemporaryDirectory() as folder:
                    path = Path(folder) / "clip.wav"
                    sf.write(str(path), audio, SAMPLE_RATE, subtype="FLOAT")
                    result = engines[run.run_dir].transcribe(path, r.recording)
                text = (" ".join(w.text.strip() for seg in result.segments for w in seg.words)
                        or " ".join(seg.text.strip() for seg in result.segments))
            except Exception as error:  # noqa: BLE001  (one bad clip must not stop the run)
                text = f"ERROR {type(error).__name__}: {error}"
            out.writerow({"case": r.case, "engine": engine_name, "clip": name, "lo": round(lo, 2),
                          "hi": round(hi, 2), "seconds": round(time.time() - started, 1), "text": text})
            handle.flush()
            if n % 20 == 0 or n == len(todo):
                print(f"  {n}/{len(todo)}  {(time.time() - began) / 60:.1f} min", flush=True)
    return 0


# --- Nemotron on a rented card ----------------------------------------------------

def nemotron_jobs() -> int:
    """Cut each sampled Nemotron case's two clips to WAV files and write a run folder
    (jobs.json) for `python -m scotus_asr.remote prepare/run --run <folder>`."""
    import librosa
    import soundfile as sf

    s = pd.read_csv(SAMPLE, dtype=str, keep_default_na=False)
    s = s[s.engine == "Nemotron"]
    full = cases().set_index("case")
    clips_dir = NEMOTRON_RUN / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)
    out = []
    # A Supreme Court clip first: the runner's smoke test wants 50 words in its first minute.
    s = s.assign(first=(s.corpus != "scotus")).sort_values(["first", "case"])
    for corpus, rows in s.groupby("corpus", sort=False):
        jobs = jobs_of(corpus)
        for r in rows.itertuples():
            for name in CLIPS:
                lo, hi = clip_bounds(full.loc[r.case], name)
                path = clips_dir / f"{r.case}-{name}.wav"
                if not path.exists():
                    audio, _ = librosa.load(str(jobs[r.recording]["audio"]), sr=SAMPLE_RATE, mono=True,
                                            offset=lo, duration=hi - lo)
                    sf.write(str(path), audio, SAMPLE_RATE, subtype="PCM_16")
                out.append({"docket": f"{r.case}-{name}", "audio": str(path), "corpus": corpus,
                            "part": r.part, "lo": round(lo, 2), "hi": round(hi, 2)})
    order = {"scotus": 0}
    out.sort(key=lambda j: order.get(j["corpus"], 1))
    (NEMOTRON_RUN / "jobs.json").write_text(json.dumps(
        [{k: j[k] for k in ("docket", "audio", "corpus", "part")} for j in out], indent=1), encoding="utf-8")
    (NEMOTRON_RUN / "clip-bounds.json").write_text(json.dumps(
        {j["docket"]: [j["lo"], j["hi"]] for j in out}, indent=1), encoding="utf-8")
    seconds = sum(j["hi"] - j["lo"] for j in out)
    print(f"{NEMOTRON_RUN}: {len(out)} clips, {seconds / 3600:.2f} hours of audio")
    print("Next (Noah's OK first; it rents a card):\n"
          f"  python -m scotus_asr.remote check   --run {NEMOTRON_RUN}\n"
          f"  python -m scotus_asr.remote prepare --run {NEMOTRON_RUN}\n"
          f"  python -m scotus_asr.remote run --cloud SECURE --run {NEMOTRON_RUN}")
    return 0


def nemotron_collect() -> int:
    """Add the rented card's answers (the run's asr/*.json) to decodes.csv."""
    bounds = json.loads((NEMOTRON_RUN / "clip-bounds.json").read_text(encoding="utf-8"))
    done = set()
    if DECODES.exists():
        d = pd.read_csv(DECODES, dtype=str, keep_default_na=False)
        done = {(r.case, r.clip) for r in d.itertuples() if r.engine == "Nemotron"}
    fresh = not DECODES.exists()
    added = 0
    with DECODES.open("a", encoding="utf-8", newline="") as handle:
        out = csv.DictWriter(handle, fieldnames=DECODE_COLUMNS)
        if fresh:
            out.writeheader()
        for path in sorted((NEMOTRON_RUN / "asr").glob("*.json")):
            docket = path.name.split(".")[0]
            case, name = docket.rsplit("-", 1)
            if (case, name) in done or docket not in bounds:
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            text = (" ".join(w["text"].strip() for s in data["segments"] for w in s.get("words", []))
                    or " ".join(s.get("text", "").strip() for s in data["segments"]))
            lo, hi = bounds[docket]
            out.writerow({"case": case, "engine": "Nemotron", "clip": name, "lo": lo, "hi": hi,
                          "seconds": "", "text": text})
            added += 1
    print(f"{added} Nemotron clips added to {DECODES}")
    return 0


# --- report -----------------------------------------------------------------------

def report() -> int:
    s = pd.read_csv(SAMPLE, dtype=str, keep_default_na=False).set_index("case")
    d = pd.read_csv(DECODES, dtype=str, keep_default_na=False)
    full = cases(counted_only=False).set_index("case")
    rows = []
    for (case, engine), g in d.groupby(["case", "engine"]):
        r = {"case": case, "engine": engine}
        for c in g.itertuples():
            v, fe, fr = ("error", 0, 0) if c.text.startswith("ERROR") else verdict(full.loc[case], c.text)
            r |= {f"verdict_{c.clip}": v, f"fit_engine_{c.clip}": fe, f"fit_record_{c.clip}": fr}
        rows.append(r)
    t = pd.DataFrame(rows).join(s[["corpus", "kind", "subkind", "join_seconds", "chance", "record",
                                   "engine_wrote"]], on="case")

    def overall(r):
        vs = {r.get("verdict_a"), r.get("verdict_b")}
        if vs == {"same"}:
            return "engine (both clips)"
        if vs == {"gone"}:
            return "gone (both clips)"
        if "same" in vs and "gone" in vs:
            return "mixed"
        if "same" in vs:
            return "engine (one clip, other unclear)"
        if "gone" in vs:
            return "gone (one clip, other unclear)"
        return "unclear"
    t["overall"] = t.apply(overall, axis=1)
    near = pd.to_numeric(t.join_seconds, errors="coerce")
    t["near_join"] = near.le(NEAR_JOIN)
    t.to_csv(VERDICTS, index=False)
    print(pd.crosstab([t.engine, t.corpus], t.overall, margins=True).to_string())
    print()
    print(pd.crosstab([t.engine, t.kind], t.overall).to_string())
    print()
    print(pd.crosstab([t.engine, t.near_join], t.overall).to_string())
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="action", required=True)
    a = sub.add_parser("sample")
    a.add_argument("--engines", nargs="+", required=True)
    sub.add_parser("selftest")
    a = sub.add_parser("decode")
    a.add_argument("--engine", required=True)
    a.add_argument("--limit", type=int)
    sub.add_parser("nemotron-jobs")
    sub.add_parser("nemotron-collect")
    sub.add_parser("report")
    args = p.parse_args()
    if args.action == "sample":
        return sample(args.engines)
    if args.action == "selftest":
        return selftest()
    if args.action == "decode":
        return decode(args.engine, args.limit)
    if args.action == "nemotron-jobs":
        return nemotron_jobs()
    if args.action == "nemotron-collect":
        return nemotron_collect()
    return report()


if __name__ == "__main__":
    raise SystemExit(main())
