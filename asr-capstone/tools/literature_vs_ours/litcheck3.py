"""Insertions in silence per hour: Whisper against each other engine, paired bootstrap over recordings."""
import re
import numpy as np, pandas as pd
ROOT = r"C:/Users/noahc/code/Fall-2026/asr-capstone"
rng = np.random.default_rng(11)
rec = pd.read_csv(ROOT + "/site/data/recordings.csv")
cand = pd.read_csv(ROOT + "/findings/failures/invented/candidates.csv")
w = lambda t: re.findall(r"[a-z']+", str(t).lower())
cand = cand[~cand.engine_wrote.map(lambda t: set(w(t)) <= {"hm"} and len(w(t)) > 0)]
for sub in [None, "phrase"]:
    c = cand if sub is None else cand[cand.subkind == sub]
    k = c.groupby(["recording", "engine"]).size().rename("k")
    d = rec[rec.engine.isin(["Qwen3", "Whisper", "Parakeet", "Nemotron"])].set_index(["recording", "engine"]).join(k).fillna({"k": 0}).reset_index()
    p = d.pivot_table(index="recording", columns="engine", values=["k", "minutes"])
    hrs = p["minutes"]["Whisper"].to_numpy() / 60
    i = rng.integers(0, len(p), (4000, len(p)))
    for e in ["Qwen3", "Parakeet", "Nemotron"]:
        x, y = p["k"][e].to_numpy(), p["k"]["Whisper"].to_numpy()
        diff = x[i].sum(1) / hrs[i].sum(1) - y[i].sum(1) / hrs[i].sum(1)
        print(sub or "all", f"{e} - Whisper per hour: {x.sum()/hrs.sum()-y.sum()/hrs.sum():+.3f} ({np.percentile(diff,2.5):+.3f} to {np.percentile(diff,97.5):+.3f})")
print("hours", hrs.sum())
