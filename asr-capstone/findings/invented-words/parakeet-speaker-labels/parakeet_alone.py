"""Run Parakeet on short stretches of the original recordings with none of the project's code.

Only transformers' own ParakeetForTDT and ParakeetProcessor, on the processor, at full
precision. No chunking, no overlap, no re-reading, no per-frame cap. Each spot is cut at
several different places, so a result cannot depend on where the cut falls.

    python parakeet_alone.py
"""
import sys

import librosa
import torch
from transformers import ParakeetForTDT, ParakeetProcessor

sys.stdout.reconfigure(encoding="utf-8")
MODEL = "nvidia/parakeet-tdt-0.6b-v3"
SPOTS = [
    ("21-511, 'Trevor Burrus' at 1214 s", "D:/scotus-corpus/cases/OT2021_21-511_Shoop_v_Twyford/21-511_audio.mp3", 1214.2,
     [(1195, 1235), (1202, 1226), (1180, 1260), (1150, 1250), (1208.0, 1220.0)]),
    ("20-1114, 'the United States' at 2321 s", "D:/scotus-corpus/cases/OT2021_20-1114_American_Hospital_Assn_v_Becerra/20-1114_audio.mp3", 2321.6,
     [(2305, 2335), (2312, 2330), (2290, 2350), (2250, 2345), (2316.0, 2326.0)]),
]

processor = ParakeetProcessor.from_pretrained(MODEL)
model = ParakeetForTDT.from_pretrained(MODEL, dtype=torch.float32).eval()
print("loaded", MODEL, "on the processor, float32, transformers' own class")

for name, path, at, cuts in SPOTS:
    print(f"\n===== {name}")
    for a, b in cuts:
        audio, _ = librosa.load(path, sr=16000, mono=True, offset=a, duration=b - a)
        inputs = processor(audio, sampling_rate=16000, return_tensors="pt")
        with torch.no_grad():
            out = model.generate(**inputs, max_new_tokens=int((b - a) * 12))
        _, stamped = processor.decode(out.sequences, durations=out.durations, skip_special_tokens=True)
        words = []
        for piece in stamped[0]:
            t = str(piece.get("token", ""))
            if words and not t.startswith(" "):
                words[-1] = (words[-1][0] + t, words[-1][1], float(piece["end"]))
            else:
                words.append((t.strip(), float(piece["start"]), float(piece["end"])))
        near = [w for w in words if at - a - 6 <= w[1] <= at - a + 5]
        print(f"  cut {a}-{b} s ({b - a:.0f} s):", " ".join(f"{w[0]}" + ("|0" if w[2] - w[1] < 0.01 else "") for w in near))
