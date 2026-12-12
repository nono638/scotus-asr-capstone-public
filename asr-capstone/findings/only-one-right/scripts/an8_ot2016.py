"""Firm or date? OT2016 (Alderson's last term) against OT2017 (Heritage's first), 26 Nov 2026.

Section 1 of ../README.md found the OT2010 record (Alderson) leaving out about 5 times as many
words as the Heritage terms, where every engine agrees against it. Firm and date were the same
thing there. OT2016 is still Alderson and next door in time to OT2017.

Every term here is lined up with the same three engines, the only ones run on OT2016: Qwen3,
Whisper (W1) and Parakeet. So "every engine agrees" means three engines in every row, and the
2010/2017-25 figures differ from the README's four-engine ones. The counting is explore3.py's
one() and an7.py's rates. Writes an8_ot2016.csv beside this file (rates per 100,000 record words
with 95% ranges from resampling recordings) and prints it.

Run from this folder:  python an8_ot2016.py
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
sys.path.insert(0, r"C:\Users\noahc\code\Fall-2026\asr-capstone\tools")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lineup  # noqa: E402
from explore3 import one  # noqa: E402

ENGINES = ["Qwen3", "Whisper", "Parakeet"]
OT2016 = {"Qwen3": "run-scotus-ot2016-qwen3-reread", "Whisper": "run-scotus-ot2016-whisper-w1",
          "Parakeet": "run-scotus-ot2016-parakeet-guarded"}
TERMS = ["OT2010", "OT2016", "OT2017", "OT2021", "OT2025"]
FIRM = {"OT2010": "Alderson", "OT2016": "Alderson", "OT2017": "Heritage", "OT2021": "Heritage",
        "OT2025": "Heritage"}
QUOTE = ("quote", "unquote")


def jobs() -> list[dict]:
    root = lineup.scotus_root()
    runs = root / "runs"
    manifest = json.loads((root / "cases" / "manifest.json").read_text(encoding="utf-8"))
    out = []
    for term in TERMS:
        if term == "OT2016":
            models = [lineup.model_run(e, runs / OT2016[e]) for e in ENGINES]
        else:
            models = [m for m in lineup.scotus_models(term) if m.name in ENGINES]
        assert [m.name for m in models] == ENGINES, (term, [m.name for m in models])
        have = set.intersection(*(m.recordings() for m in models))
        for e in sorted(manifest, key=lambda e: e["case_id"]):
            if f"OT{e['term']}" == term and e["case_id"] in have:
                out.append({"corpus": "scotus", "term": term, "docket": e["case_id"], "models": models,
                            "not_cached": True})
    return out


def main() -> None:
    js = jobs()
    print({t: sum(j["term"] == t for j in js) for t in TERMS}, flush=True)
    rows = []
    with ProcessPoolExecutor(10) as pool:
        for r in pool.map(one, js, chunksize=2):
            om = [(x, v) for (_, x), v in r["om"].items() if not any(q in x.split() for q in QUOTE)]
            rows.append({"term": r["part"], "rec": r["rec"], "w": sum(r["w"].values()),
                         "om": sum(v for _, v in om), "om3": sum(v for x, v in om if len(x.split()) >= 3),
                         "sw": len(r["swaps"])})
    T = pd.DataFrame(rows)
    rng = np.random.default_rng(1)
    out = []
    for term, d in T.groupby("term"):
        row = {"term": term, "firm": FIRM[term], "recordings": len(d), "record_words": int(d.w.sum())}
        for c, name in (("om", "left_out"), ("sw", "swaps"), ("om3", "left_out_3plus")):
            rate = d[c].sum() / d.w.sum() * 1e5
            b = [(s := d.iloc[rng.integers(0, len(d), len(d))])[c].sum() / s.w.sum() * 1e5 for _ in range(2000)]
            lo, hi = np.percentile(b, [2.5, 97.5])
            row.update({name: round(rate, 1), f"{name}_lo": round(lo, 1), f"{name}_hi": round(hi, 1),
                        f"{name}_n": int(d[c].sum())})
        out.append(row)
    R = pd.DataFrame(out)
    R.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "an8_ot2016.csv"), index=False)
    print(R.to_string(index=False))
    T.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "an8_ot2016_per_recording.csv"), index=False)


if __name__ == "__main__":
    main()
