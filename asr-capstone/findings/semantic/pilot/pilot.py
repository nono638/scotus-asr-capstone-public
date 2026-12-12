"""Embedding pilot: which model, which normalization, and can it see meaning changes?

Pairs are the judge cases' ~10-word reference stretch against the engine's version
(brackets removed). Sonnet's full-v1 meaning label is the target. Whisper cases are left
out (being redone) and so are skips (nothing to embed). Plus hand-made pairs: "not"
flips and number swaps of reference stretches, floor (fillers added) and ceiling
(random other stretch).

    python pilot.py            # writes pairs.csv, scores.csv, summary.csv, prints the summary
"""
from __future__ import annotations

import difflib
import json
import random
import re
import sys
import time
from pathlib import Path

import pandas as pd
import torch
from sklearn.metrics import roc_auc_score

CAP = Path(r"C:\Users\noahc\code\Fall-2026\asr-capstone")
sys.path.insert(0, str(CAP / "pipeline"))
from scotus_asr.scoring.normalize import normalize_tokens  # noqa: E402

HERE = Path(__file__).parent
torch.set_num_threads(12)
rng = random.Random(698)
MODELS = {"gemma": ("google/embeddinggemma-300m", "STS"),
          "mpnet": ("sentence-transformers/all-mpnet-base-v2", None),
          "bge-small": ("BAAI/bge-small-en-v1.5", None)}


def light(t: str) -> str:
    t = t.replace("[", " ").replace("]", " ").lower()
    t = re.sub(r"[^\w' ]", " ", t)
    return " ".join(t.split())


def standard(t: str) -> str:
    return " ".join(normalize_tokens(light(t).split(), "standard", harmonise=True).tokens)


AUX = "is was are were will would can could should do does did have has had".split()
NEG = {"won't": "will", "can't": "can", "don't": "do", "doesn't": "does", "didn't": "did", "isn't": "is",
       "wasn't": "was", "aren't": "are", "weren't": "were", "wouldn't": "would", "couldn't": "could",
       "shouldn't": "should", "haven't": "have", "hasn't": "has", "hadn't": "had"}


def flip_not(t: str) -> str | None:
    w = t.split()
    for i, x in enumerate(w):
        if x in NEG:
            return " ".join(w[:i] + [NEG[x]] + w[i + 1:])
        if x == "not":
            return " ".join(w[:i] + w[i + 1:])
    for i, x in enumerate(w[:-1]):
        if x in AUX:
            return " ".join(w[:i + 1] + ["not"] + w[i + 1:])
    return None


SWAP = {"two": "twenty", "three": "thirty", "four": "forty", "five": "fifty", "six": "sixty", "ten": "two",
        "hundred": "thousand", "thousand": "million", "million": "billion", "billion": "million",
        "first": "third", "second": "fourth", "percent": "times"}


def swap_number(t: str) -> str | None:
    w = t.split()
    for i, x in enumerate(w):
        if x in SWAP:
            return " ".join(w[:i] + [SWAP[x]] + w[i + 1:])
        if x.isdigit():
            return " ".join(w[:i] + [str(int(x) * 10 + 3)] + w[i + 1:])
    return None


def build() -> pd.DataFrame:
    c = pd.read_csv(CAP / "findings/judge/full-v1.csv")
    a = pd.read_csv(CAP / "findings/judge/answers-claude-sonnet-5-5-full-v1.csv")
    a = a[(a.ask == "meaning") & a.valid].copy()
    a["label"] = a.answer.map(lambda s: json.loads(s).get("meaning"))
    m = a[["case", "label"]].merge(c, on="case")
    m = m[(m.engine != "Whisper") & (m.kind != "skips")].dropna(subset=["record_context", "engine_context"])
    m["single"] = ((m.record.astype(str).str.split().str.len() == 1)
                   & (m.engine_wrote.astype(str).str.split().str.len() == 1))
    n = {"same": 120, "reworded": 120, "changed": 120, "opposite": 120, "garbled": 60}
    parts = [m[m.label == k].sample(v, random_state=698) for k, v in n.items()]
    pairs = pd.concat(parts)[["case", "corpus", "engine", "label", "subkind", "single",
                              "record_context", "engine_context"]]
    pairs = pairs.rename(columns={"record_context": "a", "engine_context": "b"})
    pairs["group"] = pairs.label
    # hand-made, from reference stretches of other cases the judge called "same"
    pool = [light(t) for t in m[m.label == "same"].record_context.sample(3000, random_state=1)]
    pool = [t for t in pool if len(t.split()) >= 6]
    made = []
    for t in pool:
        f = flip_not(t)
        if f and sum(r["group"] == "not flip" for r in made) < 60:
            made.append({"group": "not flip", "a": t, "b": f})
        s = swap_number(t)
        if s and sum(r["group"] == "number swap" for r in made) < 40:
            made.append({"group": "number swap", "a": t, "b": s})
    fill = ["uh", "um", "you know", "like", "i mean"]
    for t in pool[:60]:
        w = t.split()
        k = rng.randrange(1, len(w))
        made.append({"group": "floor (fillers added)", "a": t,
                     "b": " ".join(w[:k] + [rng.choice(fill)] + w[k:])})
    for t in pool[:60]:
        made.append({"group": "ceiling (random)", "a": t, "b": rng.choice(pool[100:])})
    return pd.concat([pairs, pd.DataFrame(made)], ignore_index=True)


def wdiff(x: str, y: str) -> float:
    """Share of words that differ: the word-error view of the same pair."""
    x, y = x.split(), y.split()
    s = difflib.SequenceMatcher(None, x, y, autojunk=False)
    return 1 - sum(b.size for b in s.get_matching_blocks()) / max(len(x), len(y), 1)


def main() -> int:
    pairs = build()
    pairs["a_light"], pairs["b_light"] = pairs.a.map(light), pairs.b.map(light)
    pairs["a_std"], pairs["b_std"] = pairs.a.map(standard), pairs.b.map(standard)
    pairs.to_csv(HERE / "pairs.csv", index=False)
    from sentence_transformers import SentenceTransformer
    speed = {}
    for key, (mid, prompt) in MODELS.items():
        model = SentenceTransformer(mid, device="cpu")
        kw = {"prompt_name": prompt} if prompt else {}
        for norm in ("light", "std"):
            texts = sorted(set(pairs[f"a_{norm}"]) | set(pairs[f"b_{norm}"]))
            t0 = time.time()
            e = model.encode(texts, batch_size=64, normalize_embeddings=True, **kw)
            speed[key] = round(len(texts) / (time.time() - t0), 1)
            idx = {t: i for i, t in enumerate(texts)}
            ea = e[[idx[t] for t in pairs[f"a_{norm}"]]]
            eb = e[[idx[t] for t in pairs[f"b_{norm}"]]]
            pairs[f"{key}_{norm}"] = 1 - (ea * eb).sum(1)
        print(key, "sentences/s:", speed[key], flush=True)
    pairs["words_std"] = [wdiff(x, y) for x, y in zip(pairs.a_std, pairs.b_std)]
    pairs.to_csv(HERE / "scores.csv", index=False)
    summarise(pairs, speed)
    return 0


def summarise(p: pd.DataFrame, speed: dict) -> None:
    cols = [c for c in p.columns if c.endswith(("_light", "_std")) and not c.startswith(("a_", "b_"))]
    judged = p[p.group.isin(["same", "reworded", "changed", "opposite"])].copy()
    judged["y"] = judged.group.isin(["changed", "opposite"]).astype(int)
    rev = judged[judged.group.isin(["same", "reworded", "opposite"])]
    one = judged[judged.single == True]  # noqa: E712
    rows = []
    for c in cols:
        kept = judged[judged.y == 0][c]
        rows.append({"score": c,
                     "AUC changed": roc_auc_score(judged.y, judged[c]),
                     "AUC reversal": roc_auc_score(rev.group == "opposite", rev[c]),
                     f"AUC 1-word (n={len(one)})": roc_auc_score(one.y, one[c]),
                     "floor": p[p.group.str.startswith("floor")][c].median(),
                     "kept": kept.median(),
                     "changed": judged[judged.group == "changed"][c].median(),
                     "reversal": judged[judged.group == "opposite"][c].median(),
                     "garbled": p[p.group == "garbled"][c].median(),
                     "ceiling": p[p.group.str.startswith("ceiling")][c].median(),
                     "not flips > kept median": (p[p.group == "not flip"][c] > kept.median()).mean(),
                     "number swaps > kept median": (p[p.group == "number swap"][c] > kept.median()).mean()})
    out = pd.DataFrame(rows).set_index("score").round(3)
    out.to_csv(HERE / "summary.csv")
    pd.set_option("display.width", 250)
    print(p.group.value_counts().to_dict())
    print(out.to_string())
    print("speed (sentences/s, 12 threads):", speed)


if __name__ == "__main__":
    raise SystemExit(main())
