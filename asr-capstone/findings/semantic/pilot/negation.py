"""Negation pilot (15 Nov 2026): do other models see a lost or added "not" better than Gemma?

Embedding models put a sentence and its negation close together (NevIR; arXiv 2504.00584).
This scores the main pilot's 760 pairs (`scores.csv`, Sonnet's meaning labels plus
hand-made "not" flips) with four more models and compares them with EmbeddingGemma:

- nli: cross-encoder/nli-deberta-v3-base. Reads both texts together and gives the chance
  of contradiction / entailment / neutral. Scores: contradiction (the larger of the two
  directions) and "not entailed" (1 - the smaller entailment of the two directions).
- mpnet-neg: dmlls/all-mpnet-base-v2-negation, all-mpnet-base-v2 fine-tuned on the CANNOT
  negation pairs.
- bge-large: BAAI/bge-large-en-v1.5; e5-instruct: intfloat/multilingual-e5-large-instruct
  (the best BERT-sized models on SemAntoNeg in arXiv 2504.00584).

Then the practical question: Gemma's 0.092 line alone, against Gemma's line OR the
contradiction model, on Sonnet's labels.

Processor only, below-normal priority. Writes negation-scores.csv and negation-summary.csv.

    python negation.py
"""
from __future__ import annotations

import os

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"     # processor only ("" would delete it on Windows)

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import psutil
import torch
from sklearn.metrics import roc_auc_score

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent.parent / "tools"))
import semantic_distance as sd  # noqa: E402

torch.set_num_threads(12)
psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
assert not torch.cuda.is_available()

GEMMA_LINE = 0.0917
E5 = "Instruct: Retrieve semantically similar text.\nQuery: "
EMBEDDERS = {"mpnet-neg": ("dmlls/all-mpnet-base-v2-negation", ""),
             "bge-large": ("BAAI/bge-large-en-v1.5", ""),
             "e5-instruct": ("intfloat/multilingual-e5-large-instruct", E5)}
NLI = "cross-encoder/nli-deberta-v3-base"


def embed(p: pd.DataFrame, speed: dict) -> None:
    from sentence_transformers import SentenceTransformer
    for key, (mid, prefix) in EMBEDDERS.items():
        model = SentenceTransformer(mid, device="cpu")
        for norm in ("light", "std"):
            texts = sorted(set(p[f"a_{norm}"]) | set(p[f"b_{norm}"]))
            t0 = time.time()
            e = model.encode([prefix + t for t in texts], batch_size=32, normalize_embeddings=True)
            speed[key] = round(len(texts) / (time.time() - t0), 1)
            idx = {t: i for i, t in enumerate(texts)}
            p[f"{key}_{norm}"] = 1 - (e[[idx[t] for t in p[f"a_{norm}"]]] * e[[idx[t] for t in p[f"b_{norm}"]]]).sum(1)
        print(key, "texts/s:", speed[key], flush=True)


def nli(p: pd.DataFrame, speed: dict) -> None:
    from sentence_transformers import CrossEncoder
    model = CrossEncoder(NLI, device="cpu")
    labels = {v.lower(): int(k) for k, v in model.config.id2label.items()}
    for norm in ("light", "std"):
        both = list(zip(p[f"a_{norm}"], p[f"b_{norm}"])) + list(zip(p[f"b_{norm}"], p[f"a_{norm}"]))
        t0 = time.time()
        probs = model.predict(both, batch_size=32, apply_softmax=True)
        speed["nli"] = round(len(both) / (time.time() - t0), 1)
        fwd, back = probs[:len(p)], probs[len(p):]
        p[f"nli-contra_{norm}"] = np.maximum(fwd[:, labels["contradiction"]], back[:, labels["contradiction"]])
        p[f"nli-notent_{norm}"] = 1 - np.minimum(fwd[:, labels["entailment"]], back[:, labels["entailment"]])
    print("nli pairs/s:", speed["nli"], flush=True)


def summarise(p: pd.DataFrame, speed: dict) -> pd.DataFrame:
    judged = p[p.group.isin(["same", "reworded", "changed", "opposite"])].copy()
    judged["y"] = judged.group.isin(["changed", "opposite"]).astype(int)
    rev = judged[judged.group.isin(["same", "reworded", "opposite"])]
    # pairs where a not/no/never word is on one side only, as the full run flags them
    judged["neg"] = [sd.flags(a, b)[0] for a, b in zip(judged.a_std, judged.b_std)]
    neg = judged[judged.neg]
    neg_rev = neg[neg.group.isin(["same", "reworded", "opposite"])]
    cols = [c for c in p.columns if c.endswith(("_light", "_std")) and not c.startswith(("a_", "b_"))
            and c.split("_")[0] in {"gemma", "mpnet", "nli-contra", "nli-notent", *EMBEDDERS}]
    rows = []
    for c in cols:
        kept = judged[judged.y == 0][c].median()
        rows.append({"score": c,
                     "AUC changed": roc_auc_score(judged.y, judged[c]),
                     "AUC reversal": roc_auc_score(rev.group == "opposite", rev[c]),
                     f"AUC reversal, flagged pairs (n={len(neg_rev)})":
                         roc_auc_score(neg_rev.group == "opposite", neg_rev[c]) if neg_rev.group.nunique() > 1 else np.nan,
                     "not flips > kept median": (p[p.group == "not flip"][c] > kept).mean(),
                     "speed": speed.get(c.split("_")[0])})
    out = pd.DataFrame(rows).set_index("score").round(3)

    # the practical rule: Gemma's line, alone and with the contradiction model as a second check
    rule = []
    for cut in (0.5, 0.7, 0.9):
        for name, hit in [("Gemma alone", judged.gemma_std > GEMMA_LINE),
                          (f"Gemma or contradiction > {cut}", (judged.gemma_std > GEMMA_LINE) | (judged["nli-contra_light"] > cut)),
                          (f"Gemma, or contradiction > {cut} where flagged",
                           (judged.gemma_std > GEMMA_LINE) | (judged.neg & (judged["nli-contra_light"] > cut)))]:
            if name == "Gemma alone" and cut != 0.5:
                continue
            rule.append({"rule": name,
                         "opposite caught": hit[judged.group == "opposite"].mean(),
                         "changed caught": hit[judged.group == "changed"].mean(),
                         "same/reworded flagged (false alarms)": hit[judged.y == 0].mean(),
                         "not flips caught": ((p[p.group == "not flip"].gemma_std > GEMMA_LINE)
                                              | (p[p.group == "not flip"]["nli-contra_light"] > cut)).mean()
                                             if name != "Gemma alone" else (p[p.group == "not flip"].gemma_std > GEMMA_LINE).mean()})
    rules = pd.DataFrame(rule).set_index("rule").round(3)
    pd.set_option("display.width", 250)
    print(f"flagged pairs among Sonnet's labels: {len(neg)} ({neg.group.value_counts().to_dict()})")
    print(out.to_string())
    print(rules.to_string())
    rules.to_csv(HERE / "negation-rules.csv")
    return out


def main() -> int:
    p = pd.read_csv(HERE / "scores.csv", keep_default_na=False, na_values={"gemma_std": [""]})
    for c in ("a_light", "b_light", "a_std", "b_std"):
        p[c] = p[c].astype(str)
    speed: dict = {}
    nli(p, speed)
    embed(p, speed)
    p.to_csv(HERE / "negation-scores.csv", index=False)
    summarise(p, speed).to_csv(HERE / "negation-summary.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
