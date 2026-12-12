"""Decode again, on its own, the audio around each left-out stretch: does the engine write it then?

Written on 11 November 2026 for the audit of left-out speech (findings/audit/). A card that
says "the engine left out these words" blames the engine. The fair test is to hand the
engine that stretch of audio again, cut fresh from the source file, with none of our piece
cutting or joining in the way:

- If the engine writes the words now, the skip came from how the long recording was cut,
  joined or timed (ours), or it depends on what else was in the piece. Either way it is
  not a plain "this engine cannot hear this".
- If it leaves them out again, in two clips cut at different places, the skip is the
  engine's own.

Two clips per stretch, so one unlucky cut cannot decide it:

    A   30 s before the stretch to 30 s after it
    B   45 s before to 15 s after

Each clip goes through the engine's own transcribe(), with the settings of the run the
line-up uses (its config_used.yaml), so fallbacks and loop checks are the same. The words
are then looked for in what comes back, with the same test as tools/audit_skips.py.

    python tools/probe_skips.py --engine Parakeet            # one engine at a time (one model in memory)
    python tools/probe_skips.py --engine Whisper --limit 20

Reads findings/audit/skips.csv; adds rows to findings/audit/probe.csv (a stretch already
there is skipped, so a stopped run carries on). Nemotron runs on a rented card and is not
probed here. Needs the graphics card: stop the Qwen judge and `ollama stop` first.
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import sys
import tempfile
import time
from pathlib import Path

import pandas as pd
import yaml

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))

import audit_skips  # noqa: E402
import lineup  # noqa: E402
from scotus_asr.asr.registry import build_engine  # noqa: E402
from scotus_asr.config import AsrSettings  # noqa: E402

OUT = CAPSTONE / "findings" / "audit" / "probe.csv"
SAMPLE_RATE = 16000
CLIPS = {"a": (30.0, 30.0), "b": (45.0, 15.0)}
COLUMNS = ["corpus", "recording", "engine", "start", "end", "tokens", "verdict_before",
           "share_a", "share_b", "words_a", "words_b", "clip_a", "clip_b", "recovered", "text_a", "text_b"]


def decode(engine, audio_path: str, lo: float, hi: float, docket: str) -> str:
    import librosa
    import soundfile as sf
    audio, _ = librosa.load(audio_path, sr=SAMPLE_RATE, mono=True, offset=lo, duration=hi - lo)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "clip.wav"
        sf.write(str(path), audio, SAMPLE_RATE, subtype="FLOAT")
        result = engine.transcribe(path, docket)
    return " ".join(w.text.strip() for s in result.segments for w in s.words) or \
        " ".join(s.text.strip() for s in result.segments)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--engine", required=True)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--corpus")
    args = parser.parse_args()

    t = pd.read_csv(audit_skips.OUT / "skips.csv", keep_default_na=False, dtype={"recording": str})
    t = t[t.engine == args.engine]
    if args.corpus:
        t = t[t.corpus == args.corpus]
    done = set()
    if OUT.exists():
        d = pd.read_csv(OUT, keep_default_na=False, dtype={"recording": str})
        done = {(r.corpus, r.recording, r.engine, round(float(r.start), 2)) for r in d.itertuples()}
    t = t[[(r.corpus, r.recording, r.engine, round(float(r.start), 2)) not in done for r in t.itertuples()]]
    if args.limit:
        t = t.head(args.limit)
    print(f"{args.engine}: {len(t)} stretches to probe", flush=True)
    if not len(t):
        return 0

    fresh = not OUT.exists()
    began, engines = time.time(), {}
    with OUT.open("a", encoding="utf-8", newline="") as handle:
        out = csv.DictWriter(handle, fieldnames=COLUMNS)
        if fresh:
            out.writeheader()
        for corpus, rows in t.groupby("corpus", sort=False):
            jobs = {str(j["docket"]): j for j in lineup.recordings(corpus)}
            for n, r in enumerate(rows.sort_values(["recording", "start"]).itertuples(), 1):
                job = jobs[r.recording]
                run = next(m for m in job["models"] if m.name == args.engine)
                if run.run_dir not in engines:   # one model per run's settings; they are the same engine
                    used = yaml.safe_load((run.run_dir / "config_used.yaml").read_text(encoding="utf-8"))
                    known = {f.name for f in dataclasses.fields(AsrSettings)}
                    key = yaml.safe_dump({k: v for k, v in used["asr"].items() if k in known}, sort_keys=True)
                    if key not in engines:
                        engines[key] = build_engine(AsrSettings(**yaml.safe_load(key)))
                    engines[run.run_dir] = engines[key]
                engine = engines[run.run_dir]
                gone = audit_skips.tokens_of(str(r.record).split())
                row = {"corpus": corpus, "recording": r.recording, "engine": args.engine, "start": r.start,
                       "end": r.end, "tokens": len(gone), "verdict_before": r.verdict}
                shares = {}
                for name, (before, after) in CLIPS.items():
                    lo, hi = max(0.0, float(r.start) - before), float(r.end) + after
                    try:
                        text = decode(engine, job["audio"], lo, hi, r.recording)
                    except Exception as error:  # noqa: BLE001  (one bad clip must not stop the run)
                        text = f"ERROR {type(error).__name__}: {error}"
                    share = audit_skips.find(gone, audit_skips.tokens_of(text.split()))[0]
                    shares[name] = share
                    row |= {f"share_{name}": round(share, 2), f"words_{name}": len(text.split()),
                            f"clip_{name}": f"{lo:.1f}-{hi:.1f}", f"text_{name}": text[:1500]}
                hits = [audit_skips.there(s, len(gone)) for s in shares.values()]
                row["recovered"] = "both" if all(hits) else "one" if any(hits) else "neither"
                out.writerow(row)
                handle.flush()
                if n % 10 == 0 or n == len(rows):
                    print(f"  {corpus} {n}/{len(rows)}  {(time.time() - began) / 60:.1f} min", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
