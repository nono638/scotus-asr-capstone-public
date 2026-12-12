"""How much each judged smoothing pair changes the meaning, to pick the page's examples by interest.

The smoothing page's first examples were picked by rules about how clear a case was, so many
were small ("will" for "would") and all 16 "recovered" ones were non-words (Noah, 25 Nov 2026:
rank them by how much the meaning changes). This scores every pair that may be shown
(smoothing_page.eligible) with the two models the project already uses for meaning
(tools/semantic_distance.py), on the processor:

    distance       EmbeddingGemma, 1 - cosine, between the reference's passage and the same
                   passage with the differing engine's words put in at the spot
    contradiction  the NLI model's chance that the two contradict, the larger direction

Only the spot is swapped, so the engine's other errors nearby do not count. The differing
engine is Parakeet for A and C, the language-model engine for B.

Both models read text only, and a non-word can move a sentence far without changing what a
reader would take from it, so `type` (non_word and so on) is kept beside the scores.
The scores order the pairs for reading. They do not choose the examples.

    python tools/smoothing_interest.py        # writes findings/smoothing/interest-v2.csv
"""

from __future__ import annotations

import sys

import pandas as pd

import smoothing_page as page
from semantic_distance import PROMPT, load_model

OUT = page.SMOOTHING / "interest-v2.csv"
WORDS = 12      # reference words kept either side of the spot


def passages(row: dict) -> tuple[str, str]:
    """The reference's passage, and the same with the differing engine's words at the spot."""
    p = "1" if str(row["parakeet_is"]) == "1" else "2"
    o = "2" if p == "1" else "1"
    wrong = row[f"text_{o}" if row["letter"] == "B" else f"text_{p}"]
    c = page.around(row["reference_context"], WORDS)
    join = lambda mark: " ".join(f"{c['before']} {mark} {c['after']}".replace("…", "").split()).lower()  # noqa: E731
    return join(c["mark"]), join(wrong)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    t = page.judged()
    rows = pd.concat([page.eligible(t, letter) for letter in "ABC"]).to_dict("records")
    pairs = [passages(r) for r in rows]
    model, nli = load_model()
    texts = sorted({x for pair in pairs for x in pair})
    print(f"{len(rows)} pairs, {len(texts)} passages", flush=True)
    vectors = dict(zip(texts, model.encode(texts, prompt_name=PROMPT, batch_size=64, normalize_embeddings=True)))
    labels = {str(v).lower(): int(k) for k, v in nli.model.config.id2label.items()}["contradiction"]
    both = nli.predict([*pairs, *[(b, a) for a, b in pairs]], apply_softmax=True, batch_size=32)[:, labels]
    out = []
    for i, (r, (a, b)) in enumerate(zip(rows, pairs)):
        out.append({"case": r["case"], "letter": r["letter"], "corpus": r["corpus"], "type": r["type"],
                    "distance": round(1 - float(vectors[a] @ vectors[b]), 4),
                    "contradiction": round(float(max(both[i], both[i + len(rows)])), 4)})
    df = pd.DataFrame(out)
    df.to_csv(OUT, index=False)
    print(df.groupby("letter")[["distance", "contradiction"]].describe().T.to_string())
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
