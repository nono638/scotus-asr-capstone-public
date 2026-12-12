"""Does each card on the site show the engine's error, or a fault of our own pipeline?

Noah (16 Nov): "many of them seemingly point out errors in code more than errors that are
attributable to the ASR models themselves." For every card shown (findings/audit/
card-quality.csv), this looks the card's error up in the judged cases and checks it against
every pipeline fault found so far:

- broken: inside a minute where the engine's transcript broke down while another engine was
  fine (findings/integrity/broken-stretches.csv);
- join: within 2 s of one of the engine's piece joins;
- suspect: the spot's set-aside reason in findings/spots/spots.csv;
- Whisper: whether the run with the window-jump fix (-whisper-w1) still makes the error;
- Parakeet / Qwen3: whether the run from before our re-read of its gaps / re-decode of its
  stripped chunks made the error, or our second pass put it there; for the Supreme Court,
  whether Parakeet's guarded re-read still has it;
- Nemotron: the integrity check's verdict, when the case was sampled.

    python tools/card_pipeline_check.py

Writes findings/audit/card-pipeline-check.csv.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import integrity_check as ic  # noqa: E402
import piece_map  # noqa: E402

CAPSTONE = Path(__file__).resolve().parents[1]
AUDIT = CAPSTONE / "findings" / "audit"
OUT = AUDIT / "card-pipeline-check.csv"
REACH = 30.0


def words_near(asr: Path, t: float) -> str | None:
    if not asr or not asr.exists():
        return None
    d = json.loads(asr.read_text(encoding="utf-8"))
    ws = [w["text"] for s in d["segments"] for w in s.get("words", [])
          if w.get("start") is not None and t - REACH <= float(w["start"]) <= t + REACH]
    return " ".join(ws)


def sibling(run_dir: Path, name: str, docket: str) -> Path | None:
    d = run_dir.parent / name / "asr"
    return next(d.glob(f"{docket}.*.json"), None) if d.exists() else None


def main() -> int:
    q = pd.read_csv(AUDIT / "card-quality.csv", dtype=str, keep_default_na=False)
    q = q[q.shown == "yes"]
    cards = pd.read_csv(AUDIT / "cards.csv", dtype=str, keep_default_na=False)
    q = q.merge(cards[["card", "corpus", "section", "recording", "engine", "start"]],
                on=["corpus", "section", "recording", "engine"], how="left")
    full = pd.read_csv(ic.CASES, dtype=str, keep_default_na=False)
    full["t"] = pd.to_numeric(full.start, errors="coerce")
    broken = pd.read_csv(ic.OUT / "broken-stretches.csv")
    spots = pd.read_csv(CAPSTONE / "findings" / "spots" / "spots.csv", dtype=str, keep_default_na=False)
    spots["s"], spots["e"] = pd.to_numeric(spots.start), pd.to_numeric(spots.end)
    integ = pd.read_csv(ic.OUT / "verdicts.csv", dtype=str, keep_default_na=False) \
        if (ic.OUT / "verdicts.csv").exists() else pd.DataFrame(columns=["case", "overall"])
    rows, done = [], set()
    q = q[[(r.title.split(" ")[0] == r.engine) for r in q.itertuples()]]
    for c in q.itertuples():
        t = float(c.start)
        if c.card in done:
            continue
        done.add(c.card)
        hit = full[(full.corpus == c.corpus) & (full.recording == c.recording) & (full.engine == c.engine)
                   & ((full.t - t).abs() < 0.05)]
        case = hit.iloc[0] if len(hit) else None
        job = ic.jobs_of(c.corpus).get(c.recording)
        run = ic.run_of(job, c.engine) if job else None
        out = {"card": c.card, "corpus": c.corpus, "section": c.section, "recording": c.recording,
               "engine": c.engine, "start": t, "title": c.title,
               "case": case.case if case is not None else ""}
        b = broken[(broken.corpus == c.corpus) & (broken.recording.astype(str) == c.recording)
                   & (broken.engine == c.engine) & (broken.start <= t) & (t < broken.end)]
        out["broken"] = "yes" if len(b) else ""
        try:
            seconds = float(json.loads(Path(run.asr_file(c.recording)).read_text(encoding="utf-8"))
                            .get("audio_seconds") or 0)
            d, _ = piece_map.nearest(piece_map.joins(run, c.recording, seconds), t, t)
            out["join_seconds"] = "" if d is None else round(d, 1)
        except Exception as e:  # noqa: BLE001
            out["join_seconds"] = f"? {type(e).__name__}"
        sp = spots[(spots.corpus == c.corpus) & (spots.recording == c.recording)
                   & (spots.s - 1 <= t) & (t <= spots.e + 1)]
        out["spot_suspect"] = "; ".join(x for x in sp.suspect if x)
        out["spot_left_out"] = "; ".join(x for x in sp.left_out if x)
        # Second runs of the same engine: does the error survive our fix, or predate our pass?
        checks = {}
        if run is not None and case is not None:
            rd = Path(run.asr_file(c.recording)).parent.parent
            if c.engine == "Whisper":
                checks["w1_fixed_run"] = (sibling(rd, rd.name + "-w1", c.recording)
                                          or sibling(rd, "run-scotus250-whisper-w1", c.recording))
            if c.engine == "Parakeet":
                checks["before_reread"] = sibling(rd, rd.name.replace("-reread", ""), c.recording)
                if c.corpus == "scotus":
                    checks["guarded_reread"] = sibling(rd, "run-scotus250-parakeet-guarded", c.recording)
            if c.engine == "Qwen3" and rd.name.endswith("-reread"):
                checks["before_redecode"] = sibling(rd, rd.name.replace("-reread", ""), c.recording)
        for name, path in checks.items():
            text = words_near(path, t) if path else None
            out[name] = "no run" if text is None else ic.verdict(case, text)[0]
        if c.engine == "Nemotron" and case is not None:
            v = integ[integ.case == case.case]
            out["nemotron_clips"] = v.overall.iloc[0] if len(v) else "not sampled"
        rows.append(out)
    t = pd.DataFrame(rows).drop_duplicates(["card"])
    t.to_csv(OUT, index=False)
    print(t.drop(columns=["title"]).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
