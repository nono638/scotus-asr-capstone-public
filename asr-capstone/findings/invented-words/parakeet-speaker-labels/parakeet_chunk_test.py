"""One whole recording through Parakeet at several piece lengths: how often is a name written?

transformers' own ParakeetForTDT and ParakeetProcessor, on the processor, float32. Pieces
overlap by 8 seconds and a word is kept from the piece where it is further from the edge, as in
the project's run, so each word is counted once. No re-reading of blank stretches.

    python parakeet_chunk_test.py <audio> <out.json>
"""
import json
import re
import sys
import time

import librosa
import torch
from transformers import ParakeetForTDT, ParakeetProcessor

sys.stdout.reconfigure(encoding="utf-8")
audio_path, out_path = sys.argv[1], sys.argv[2]
MODEL = "nvidia/parakeet-tdt-0.6b-v3"
OVERLAP = 8.0
SETTINGS = [("300 s, as the project ran it", 300.0, 0.0), ("300 s, starting 100 s later", 300.0, 100.0),
            ("120 s", 120.0, 0.0), ("60 s", 60.0, 0.0)]
NAMES = re.compile(r"Burrus|Trevor|Powell|Aaron")

processor = ParakeetProcessor.from_pretrained(MODEL)
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
model = ParakeetForTDT.from_pretrained(MODEL, dtype=torch.float32).to(DEVICE).eval()
audio, _ = librosa.load(audio_path, sr=16000, mono=True)
total = len(audio) / 16000
print(f"{audio_path}: {total / 60:.1f} minutes, on {DEVICE}, float32", flush=True)


def decode(a, b):
    piece = audio[int(a * 16000):int(b * 16000)]
    inputs = processor(piece, sampling_rate=16000, return_tensors="pt")
    inputs = {k: v.to(DEVICE) for k, v in inputs.items()}
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=max(64, int((b - a) * 12)))
    _, stamped = processor.decode(out.sequences, durations=out.durations, skip_special_tokens=True)
    words = []
    for p in stamped[0]:
        t = str(p.get("token", ""))
        if words and not t.startswith(" "):
            words[-1] = (words[-1][0] + t, words[-1][1])
        else:
            words.append((t.strip(), float(p["start"]) + a))
    return words


results = {}
for label, chunk, first in SETTINGS:
    t0, words, offset, index = time.time(), [], 0.0, 0
    # A first piece that ends at `first` shifts every later seam by that much.
    starts = [0.0] if not first else [0.0, first]
    while starts[-1] + chunk < total:
        starts.append(starts[-1] + chunk - OVERLAP)
    for i, a in enumerate(starts):
        b = min(a + chunk, total) if not (first and i == 0) else min(first + OVERLAP, total)
        keep_from = a + (OVERLAP / 2 if i else 0.0)
        keep_to = b - (0.0 if b >= total else OVERLAP / 2)
        if b - a < 1:
            continue
        words += [w for w in decode(a, b) if keep_from <= w[1] < keep_to]
    names = [(w[0], round(w[1], 1)) for w in words if NAMES.search(w[0])]
    burrus = sum(1 for w in words if w[0].startswith("Burrus"))
    results[label] = {"pieces": len(starts), "words": len(words), "burrus": burrus, "names": names, "minutes": round((time.time() - t0) / 60, 1)}
    print(f"{label}: {len(starts)} pieces, {len(words)} words, 'Burrus' {burrus} times; all names: {names}", flush=True)
    json.dump(results, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("done", flush=True)
