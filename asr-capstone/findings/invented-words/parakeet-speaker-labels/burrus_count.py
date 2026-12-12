"""How often Parakeet wrote "Trevor Burrus", where, and what else it writes the same way.

Read-only, over the Parakeet transcripts the site uses (the guarded runs) and the first run.
"""
import collections
import glob
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = "D:/scotus-corpus/runs/"


def load(path):
    d = json.load(open(path, encoding="utf-8"))
    ws = sorted((w["start"], w["end"], w.get("text", w.get("word", "")).strip(), s["index"]) for s in d["segments"] for w in s.get("words", []))
    return d, ws


def survey(run):
    files = sorted(glob.glob(f"{ROOT}{run}/asr/*.parakeet-tdt-0.6b-v3.json"))
    total, with_name, hours = 0, 0, 0.0
    after_stop, near_seam, forms, per_file, zero_len = 0, 0, collections.Counter(), [], 0
    before_word = collections.Counter()
    for path in files:
        d, ws = load(path)
        hours += d.get("audio_seconds", 0) / 3600
        n = 0
        for i, w in enumerate(ws):
            if not re.match(r"Burrus", w[2]):
                continue
            n += 1
            first = ws[i - 1] if i and re.match(r"Trevor", ws[i - 1][2]) else None
            form = " ".join(x[2] for x in ws[max(0, i - 1):i + 2] if re.match(r"(Trevor|Burrus|Jr\.?|Junior)", x[2]))
            forms[form] += 1
            prev = ws[i - 2][2] if first and i >= 2 else (ws[i - 1][2] if i else "")
            after_stop += bool(re.search(r"[.?!]$", prev))
            before_word[prev[-1:] if prev else ""] += 0
            t = w[0]
            seam = min((k * 292 + 4 for k in range(1, 60)), key=lambda x: abs(x - t))
            near_seam += abs(seam - t) <= 4
            zero_len += (w[1] - w[0]) < 0.01
        total += n
        with_name += n > 0
        per_file.append((n, path.split("/")[-1].split("\\")[-1].split(".parakeet")[0]))
    print(f"\n{run}: {len(files)} recordings, {hours:.0f} hours")
    if not files:
        return
    print(f"  the name was written {total} times, in {with_name} of the recordings ({total / hours:.1f} an hour)")
    if total:
        print(f"  right after a word ending in . ? or !: {after_stop} ({100 * after_stop / total:.0f}%)")
        print(f"  within 4 s of a seam between chunks: {near_seam} ({100 * near_seam / total:.0f}%); by chance about {100 * 8 / 292:.0f}%")
        print(f"  'Burrus' stamped with no length: {zero_len} ({100 * zero_len / total:.0f}%)")
        print("  forms:", forms.most_common(6))
        print("  most in one recording:", sorted(per_file, reverse=True)[:5])


for run in ("run-scotus250-parakeet", "run-scotus250-parakeet-guarded", "run-scotus-ot2016-parakeet-guarded", "run-scotus-ot2018-parakeet-guarded"):
    survey(run)

# Other names written the same way: capitalised pairs right after a full stop that are frequent across recordings.
print("\nOther capitalised pairs Parakeet writes right after a sentence end, by how many recordings have them (guarded run):")
pairs, docs = collections.Counter(), collections.defaultdict(set)
for path in sorted(glob.glob(f"{ROOT}run-scotus250-parakeet-guarded/asr/*.parakeet-tdt-0.6b-v3.json")):
    _, ws = load(path)
    for i in range(1, len(ws) - 1):
        a, b = ws[i][2], ws[i + 1][2]
        if re.search(r"[.?!]$", ws[i - 1][2]) and re.match(r"^[A-Z][a-z]+$", a) and re.match(r"^[A-Z][a-z]+[,.]?$", b) and (ws[i + 1][1] - ws[i][0]) < 0.35:
            key = f"{a} {b.rstrip(',.')}"
            pairs[key] += 1
            docs[key].add(path)
for key, n in sorted(pairs.items(), key=lambda kv: -len(docs[kv[0]]))[:25]:
    print(f"  {len(docs[key]):4d} recordings, {n:5d} times  {key}")

print("\nOther data sets (any Parakeet output under D:/asr-corpora):")
found = 0
for path in glob.glob("D:/asr-corpora/**/*arakeet*.json", recursive=True):
    try:
        text = open(path, encoding="utf-8").read()
    except OSError:
        continue
    found += 1
    if "Burrus" in text:
        print("  has the name:", path)
print("  files looked at:", found)
