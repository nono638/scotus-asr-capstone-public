"""Look at Parakeet's saved output around the two card moments, in each version of the run.

Read-only. Versions: the first run, the run with blank stretches read again (4 s), and the
guarded re-read (2 s). Also says where the chunk seams are and counts a name over all outputs.
"""
import glob
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = "D:/scotus-corpus/runs/"
RUNS = ["run-scotus250-parakeet", "run-scotus250-parakeet-reread", "run-scotus250-parakeet-capped", "run-scotus250-parakeet-guarded"]
SPOTS = [("20-1114", 2321.6), ("21-511", 1214.16)]


def words_of(path):
    d = json.load(open(path, encoding="utf-8"))
    out = []
    for s in d["segments"]:
        for w in s.get("words", []):
            out.append((w["start"], w["end"], w.get("text", w.get("word", "")), s["index"]))
    return d, sorted(out)


for docket, t in SPOTS:
    print(f"\n===== {docket} at {t:.1f} s ({int(t // 60)}:{t % 60:04.1f})")
    for run in RUNS:
        path = f"{ROOT}{run}/asr/{docket}.parakeet-tdt-0.6b-v3.json"
        try:
            d, ws = words_of(path)
        except FileNotFoundError:
            print(f"  {run}: no file")
            continue
        s = d.get("settings", {})
        near = [w for w in ws if t - 9 <= w[0] <= t + 6]
        print(f"\n  {run}: chunk {s.get('chunk_seconds')} s, overlap {s.get('overlap_seconds')} s, "
              f"gap re-read {s.get('gap_reread_seconds')}, guarded {'yes' if s.get('guarded_reread') else 'no'}, "
              f"cap {s.get('max_pieces_per_frame')}; top-level keys {sorted(k for k in d if k not in ('segments', 'settings'))[:12]}")
        print("   ", " ".join(f"{w[2].strip()}[{w[0]:.2f}|seg{w[3]}]" for w in near))
        segs = [(x["index"], round(x["start"], 1), round(x["end"], 1)) for x in d["segments"] if x["start"] - 320 < t < x["end"] + 320]
        print("    segments near:", segs)
    chunk, overlap = 300.0, 8.0
    step = chunk - overlap
    seams = [round(k * step + overlap / 2, 1) for k in range(1, 40)]
    nearest = min(seams, key=lambda x: abs(x - t))
    print(f"\n  seams (where one chunk's words stop and the next one's start): nearest to this spot is {nearest} s, {t - nearest:+.1f} s away")

print("\n===== the name over every Parakeet output on disk")
hits = {}
for path in glob.glob(ROOT + "*parakeet*/asr/*.json") + glob.glob("D:/asr-corpora/**/asr/*parakeet*.json", recursive=True):
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        continue
    n = len(re.findall(r"Burrus", text))
    if n:
        hits[path.replace("\\", "/").replace(ROOT, "")] = n
for k, v in sorted(hits.items()):
    print(f"  {v:4d}  {k}")
print("  files with the name:", len(hits))
