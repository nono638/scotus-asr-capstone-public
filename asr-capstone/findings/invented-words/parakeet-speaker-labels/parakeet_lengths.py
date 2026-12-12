"""Does the length of the piece Parakeet is given bring out the inserted words?

transformers' own ParakeetForTDT and ParakeetProcessor only, on the processor, float32. The
first window of each spot is the exact 300-second piece the project's run gave the model.
"""
import re
import sys
import time

import librosa
import torch
from transformers import ParakeetForTDT, ParakeetProcessor

sys.stdout.reconfigure(encoding="utf-8")
MODEL = "nvidia/parakeet-tdt-0.6b-v3"
SPOTS = [
    ("21-511 (name at 1209.5 and 1214.2 s)", "D:/scotus-corpus/cases/OT2021_21-511_Shoop_v_Twyford/21-511_audio.mp3", 1214.2,
     [(1168, 1468), (1094, 1394), (1000, 1300), (1168, 1348), (1108, 1288), (1168, 1288), (1154, 1274), (1168, 1228)]),
    ("20-1114 ('the United States' at 2321.6 s)", "D:/scotus-corpus/cases/OT2021_20-1114_American_Hospital_Assn_v_Becerra/20-1114_audio.mp3", 2321.6,
     [(2044, 2344), (2194, 2494), (2100, 2400), (2164, 2344), (2224, 2344), (2260, 2380), (2284, 2344)]),
]
NAMES = re.compile(r"Burrus|Trevor|Powell|Aaron")

processor = ParakeetProcessor.from_pretrained(MODEL)
model = ParakeetForTDT.from_pretrained(MODEL, dtype=torch.float32).eval()

for name, path, at, cuts in SPOTS:
    print(f"\n===== {name}")
    for a, b in cuts:
        t0 = time.time()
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
        names = [(w[0], round(w[1] + a, 1)) for w in words if NAMES.search(w[0])]
        near = [w for w in words if at - a - 5.5 <= w[1] <= at - a + 2.5]
        print(f"  {b - a:4.0f} s piece, {a}-{b} ({time.time() - t0:.0f} s to run): {len(words)} words; "
              f"names in the whole piece: {len(names)} {names[:8]}")
        print("        near the spot:", " ".join(w[0] for w in near))
