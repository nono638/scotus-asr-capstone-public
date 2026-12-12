"""Did any engine besides Parakeet write "Trevor Burrus" or "Aaron Powell" on the Supreme Court,
and did Parakeet write them on the other three data sets?

Read-only, over the saved transcripts: every engine on the 258 Supreme Court recordings, and
every Parakeet transcript of CORAAL, EdAcc and Earnings-22 (all its runs, so a recording can be
counted more than once there). Counts the names in each segment's text and writes
names-by-engine.csv beside this file, which the site's statistics read.

    python names_by_engine.py
"""
import csv
import glob
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = "D:/scotus-corpus/runs/"
RUNS = {"Parakeet": "run-scotus250-parakeet-guarded", "Whisper": "run-scotus250-whisper-w1",
        "Qwen3": "run-scotus250-qwen3-reread", "Nemotron": "run-scotus250-nemotron-3300s-fallback-spliced"}
OTHERS = {"CORAAL": "coraal", "EdAcc": "edacc", "Earnings-22": "earnings22"}
NAMES = {"Burrus": re.compile(r"\bBurrus"), "Aaron Powell": re.compile(r"\bAaron (Ross )?Powell"),
         "Aaron Ross Powell": re.compile(r"\bAaron Ross Powell")}


def count(files: list[str]) -> dict:
    counts, with_name, hours = dict.fromkeys(NAMES, 0), dict.fromkeys(NAMES, 0), 0.0
    for path in files:
        d = json.load(open(path, encoding="utf-8"))
        hours += float(d.get("audio_seconds", 0) or 0) / 3600
        text = " ".join(str(s.get("text", "")) for s in d.get("segments", []))
        if not text.strip():
            text = " ".join(str(w.get("text", w.get("word", ""))).strip() for s in d.get("segments", []) for w in s.get("words", []))
        for name, rx in NAMES.items():
            n = len(rx.findall(text))
            counts[name] += n
            with_name[name] += bool(n)
    return {"files": len(files), "hours": round(hours, 1),
            **{f"{name}, times": counts[name] for name in NAMES},
            **{f"{name}, files with it": with_name[name] for name in NAMES}}


rows = []
for engine, run in RUNS.items():
    rows.append({"data_set": "Supreme Court", "engine": engine, "what": run,
                 **count(sorted(glob.glob(f"{ROOT}{run}/asr/*.json")))})
for name, folder in OTHERS.items():
    files = sorted(glob.glob(f"D:/asr-corpora/{folder}/runs/*/asr/*parakeet*.json"))
    rows.append({"data_set": name, "engine": "Parakeet", "what": "every Parakeet run of it", **count(files)})
for r in rows:
    print(f"{r['data_set']}, {r['engine']} ({r['what']}): {r['files']} files")
    for name in NAMES:
        print(f"    {name}: {r[name + ', times']} times in {r[name + ', files with it']} files")
out = Path(__file__).with_name("names-by-engine.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print("written:", out.name)
