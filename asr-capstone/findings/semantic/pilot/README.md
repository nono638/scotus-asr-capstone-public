# Embedding pilot, 14 November 2026

Can a sentence-embedding model tell when an engine's error changed the meaning? 640 judged
pairs plus 220 made by hand, three models, two normalizations, on the processor
(12 threads, while the Whisper re-run used the GPU). Script: `pilot.py`; every pair and
score: `scores.csv`; the table: `summary.csv`.

**Pairs.** The judge cases' ~10-word reference stretch against the engine's version.
Target: Sonnet's full-v1 meaning label. 120 each of "same", "reworded" (meaning kept),
"changed" and "opposite" (meaning changed), and 60 "garbled". Whisper cases are left out
(being re-run, 14 Nov) and so are skips (nothing to embed). Made by hand from reference
stretches: 60 "not" flips, 40 number swaps, 60 floor pairs (a filler added) and 60
ceiling pairs (a random other stretch). Distance = 1 - cosine.

| score (standard normalization) | AUC meaning changed | AUC reversals | AUC single-word errors (n=223) | "not" flips above typical harmless error | number swaps above it |
|---|---|---|---|---|---|
| **EmbeddingGemma-300m** (STS prompt) | **0.80** | **0.82** | **0.77** | **87%** | 63% |
| bge-small-en-v1.5 | 0.72 | 0.70 | 0.66 | 68% | 38% |
| all-mpnet-base-v2 | 0.66 | 0.59 | 0.62 | 18% | 18% |
| share of words that differ (the WER view) | 0.57 | 0.54 | 0.50 | 0% | 0% |

AUC: the chance that a random meaning-changed pair scores further apart than a random
meaning-kept one (0.5 = coin flip). Among single-word errors, counting words cannot tell
the pairs apart (0.50); EmbeddingGemma can (0.77).

**Gemma's scale** (median distance): floor 0.005, meaning kept 0.051, changed 0.126,
reversal 0.145, garbled 0.132, ceiling 0.589. No saturation. The light normalization
(lower case, punctuation off) was slightly worse on every row (`summary.csv`).

**Speed:** Gemma 45 stretches a second, mpnet 117, bge-small 432 (12 threads, sharing
the processor with the Whisper re-run).

**Where Gemma misses, and what covers it:**
- A dropped "not" inside a long stretch: "they are not actually born here" -> "they are
  actually born there" scores 0.03, under the median harmless error. Most reversals are
  caught (AUC 0.82), not all.
- Changed digits: "a 1000000 different" -> "a 1000000000 different" scores 0.003. And the
  project's normalizer turns "171 million" into "171 1000000" but "one hundred seventy
  one million dollars" into "one 100 70 one 1000000 dollars", so the same number written
  two ways scores 0.27.
- So the measure is EmbeddingGemma plus two word-level flags that can be checked by
  hand: a negation on one side only, and a number that differs. Not NegMPNet: a second
  model would be harder to explain and check.
- Some disagreements are the stretch, not the model: a 10-word stretch can hold other
  errors besides the one the judge was asked about. The full run uses reference
  sentences mapped through the alignment instead (research report, section 3).

**Decision:** EmbeddingGemma-300m, float32, STS prompt, standard normalization, with the
negation and number flags, reported beside the LLM judges, not instead of them.

## Negation pilot (15 Nov 2026): `negation.py`

Asked after the full run: is the missed "not" Gemma's weakness, or every embedding
model's? Research (NevIR, arXiv 2305.07614 and its reproduction; arXiv 2504.00584,
2507.12782): every model that turns a sentence into one vector on its own is weak on
negation, some much more than others; models that read the two texts together, trained
on contradiction (NLI), do best. Four more models on the same 760 pairs:

| score | AUC changed | AUC reversal | AUC reversal, flagged pairs (124) | not flips past kept median | per second |
|---|---|---|---|---|---|
| **NLI contradiction** (cross-encoder/nli-deberta-v3-base) | **0.86** | **0.95** | **0.87** | 97% | 28 pairs |
| EmbeddingGemma (chosen) | 0.80 | 0.82 | 0.55 | 87% | 45 texts |
| e5-large-instruct | 0.76 | 0.75 | 0.54 | 70% | 22 texts |
| bge-large-en-v1.5 | 0.74 | 0.73 | 0.46 | 68% | 36 texts |
| all-mpnet-base-v2-negation (CANNOT) | 0.71 | 0.69 | 0.45 | 50% | 104 texts |
| all-mpnet-base-v2 | 0.66 | 0.59 | 0.39 | 18% | 117 texts |

(standard normalization; `negation-summary.csv`. "Flagged pairs": a not/no/never word on
one side only, as in the full run; 104 of Sonnet's 120 "opposite" pairs are flagged.)

- No embedding model beats Gemma; the negation-trained mpnet beats plain mpnet but not
  Gemma. Among flagged pairs Gemma is near a coin flip (0.55): once a "not" differs, its
  distance hardly tells a real reversal from a harmless one. The NLI model does (0.87).
- As a second check (`negation-rules.csv`, NLI on the light text):

| rule | Sonnet's "opposite" caught | "changed" caught | "same"/"reworded" flagged | not flips caught |
|---|---|---|---|---|
| Gemma's 0.092 line alone | 82.5% | 71.7% | 28.8% | 55% |
| Gemma, or contradiction > 0.5 on flagged sentences only | 93.3% | 71.7% | 28.8% | 87% |
| Gemma, or contradiction > 0.5 on every sentence | 96.7% | 77.5% | 30.0% | 87% |

  On flagged sentences only, it catches 11 more of every 100 reversals with no extra
  false alarms, at about 11 minutes of processor time for the full run's ~17,600 flagged
  sentences. On every sentence it catches a few more, for about 17 hours.
- Cautions: the labels are Sonnet's, not people's; 120 reversal pairs; the NLI model
  was trained on written English (MNLI/SNLI), not transcripts.
