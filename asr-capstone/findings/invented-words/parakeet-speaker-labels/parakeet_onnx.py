"""The same pieces of audio through an independent Parakeet: onnx-asr, not transformers.

onnx-asr runs an ONNX export made from NVIDIA's own NeMo checkpoint and has its own TDT
decoder, so it shares no decoding code with the transformers port the project uses.
On the processor.
"""
import re
import sys
import time

import librosa
import onnx_asr

sys.stdout.reconfigure(encoding="utf-8")
NAMES = re.compile(r"Burrus|Trevor|Powell|Aaron")
SPOTS = [
    ("21-511", "D:/scotus-corpus/cases/OT2021_21-511_Shoop_v_Twyford/21-511_audio.mp3", "discovery order",
     [(1168, 1468), (1094, 1394), (1168, 1288)]),
    ("20-1114", "D:/scotus-corpus/cases/OT2021_20-1114_American_Hospital_Assn_v_Becerra/20-1114_audio.mp3", "hospital in",
     [(2044, 2344), (2100, 2400), (2224, 2344)]),
]
model = onnx_asr.load_model("nemo-parakeet-tdt-0.6b-v3", providers=["CPUExecutionProvider"])
print("onnx-asr", onnx_asr.__version__ if hasattr(onnx_asr, "__version__") else "", "loaded nemo-parakeet-tdt-0.6b-v3 on the processor")
for name, path, phrase, cuts in SPOTS:
    print(f"\n===== {name}")
    for a, b in cuts:
        t0 = time.time()
        audio, _ = librosa.load(path, sr=16000, mono=True, offset=a, duration=b - a)
        text = model.recognize(audio, sample_rate=16000)
        text = text if isinstance(text, str) else getattr(text, "text", str(text))
        words = text.split()
        names = [w for w in words if NAMES.search(w)]
        i = text.find(phrase)
        print(f"  {b - a:4.0f} s piece, {a}-{b} ({time.time() - t0:.0f} s): {len(words)} words; names in the whole piece: {names}")
        for m in re.finditer(re.escape(phrase), text):
            print("        ...", text[max(0, m.start() - 150):m.end() + 90].replace("\n", " "), "...")
