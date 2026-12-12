# How far each engine moves the meaning (15 November 2026; updated 4 December 2026)

Word error rate counts wrong words; it cannot tell a harmless slip from one that changes
what was said. This measures meaning instead. Every sentence of the reference is turned
into a vector by an embedding model, and so is the engine's version of the same
sentence; the distance between them (1 - cosine) says how far the meaning moved: 0 is
the same meaning, about 0.6 is two unrelated sentences.

- **Model:** EmbeddingGemma-300m, STS prompt, float32, on the processor. Chosen by the
  pilot (`pilot/`): it separated Sonnet's "meaning changed" from "meaning kept" with AUC
  0.80, and 0.77 among single-word errors, where counting words gets 0.50.
- **Unit:** the reference's own sentences (ends at . ? ! and at a change of speaker; over
  60 words cut at a comma), mapped onto each engine through the word alignment the
  error finders use. Engines' punctuation is ignored.
- **Text:** normalized as the scoring is. Where the two sides' numbers differ, the
  sentence is normalized again with numbers read as whole phrases (`standard_numbers`,
  `findings/numbers/`), so Nemotron's "sixty four percent" is not scored against "64%".
- **Contradiction check (15 Nov):** embedding models put a sentence and its negation
  close together, and once a "not" differs Gemma's distance hardly tells a reversal from
  a harmless change. So every compared sentence with the negation flag is also read by
  an NLI model that reads both texts together (cross-encoder/nli-deberta-v3-base; chosen
  over four embedding models in `pilot/negation.py`). Past a 0.5 chance of contradiction
  it counts as contradicting the reference, and as moved. Read by hand (25 EdAcc
  sentences): about half are reversals ("he cannot stop" -> "he can stop"), most of the
  rest other real changes of meaning, a few minor ("yeah" for "no"). Of the 11,115 it
  found (counted 4 Dec, Whisper included), Gemma's line had missed 1,860: Supreme Court
  30%, Earnings-22 29%, EdAcc 26%, CORAAL 7%. It misses some too ("i do not know" ->
  "i know" scored 0.002).
- **Left out:** sentences of under 4 reference words ("yeah", "uh-huh"). Sentences an
  engine wrote nothing for have no distance and are counted as "deleted" (some deletions
  are our pipeline's, 72bea02). Whisper was left out from 14 Nov, while it was re-run
  with the window-jump fix, until 4 Dec 2026; it is in every figure here now.
- **Parakeet:** its figures are from the guarded gap re-read
  (`failures/skips/smoke-test-2026-11-14.md`), which has been in the line-up since
  16 Nov. The summary here was not rebuilt from it until 4 Dec 2026 (below).

Made by `tools/semantic_distance.py` (730 recordings, 2.30 million sentence-engine pairs)
and `tools/semantic_summary.py`. The first run, without Whisper, was 1.73 million pairs in
4 h 43 min on 12 processor threads beside the GPU re-run; the number fix then re-embedded
28,000 changed texts in 22 min; the 4 Dec refresh that added Whisper embedded 268,000
texts in 1 h 54 min. Per-sentence files: `D:/scotus-corpus/experiments/semantic/` (not
in git).

## Update, 4 Dec 2026

`semantic_distance.py --refresh` was run over all 730 recordings with Whisper no longer
skipped, then `semantic_summary.py`, so the three CSVs here come from the current
line-up and the current scoring rules. Before this they were the 15 Nov figures. A
refresh keeps the distance of every sentence pair whose text is the same as before; of
the 1.73 million pairs already there, 82,000 (4.7%) had new text, 3-6% by engine on
three data sets and 11-16% on Earnings-22, where the number rules bite most. How far
the figures moved against the 15 Nov table, and why:

- **Whisper** is new: 564,000 sentence-engine pairs.
- **Qwen3 and Canary** have the same transcripts as before, so only the scoring changes
  of 17 and 21 Nov reach them (numbers read as whole figures, contractions, "can not",
  spacing pairs): distance within 0.0002 and the moved share within 0.13 points.
- **Parakeet** now has its guarded re-read. Its deleted share fell on every data set
  (Supreme Court 1.3% to 1.1%, CORAAL 1.9% to 1.3%, Earnings-22 0.4% to 0.2%, EdAcc 1.5%
  to 1.3%); its distance moved by 0.0003 at most and its moved share by 0.1 points.
- **Nemotron** on the Supreme Court went from 0.0159 to 0.0145 (moved 4.4% to 4.1%,
  deleted 1.8% to 1.5%): about half with the spliced runs of the 16 Nov line-up (to
  0.0151) and half with the scoring changes. Elsewhere it moved by 0.0003 at most.
- **Granite** on EdAcc went from 0.0574 to 0.0555 (moved 19.1% to 18.8%) with its
  replaced run of 17 Nov, where the looping pieces were read again. The scoring changes
  came in the same step and cannot be split off exactly, but they moved the other EdAcc
  engines up by 0.0001 to 0.0002, so the fall is the new run's.
- **Number flags** moved more than anything else, with the scoring changes: on
  Earnings-22 Qwen3 went from 48.5 to 56.0 per 1,000, Parakeet from 55.9 to 63.0 and
  Nemotron from 64.7 to 59.1; on the Supreme Court Nemotron went from 15.8 to 11.5. The
  rules now join a spoken figure into one number ("139 million" becomes 139000000), so
  the flag compares whole figures.
- A handful of sentences of one to three words came or went with the new rules (per
  engine: Supreme Court +9, CORAAL +6, Earnings-22 +2, EdAcc -10). All but two were
  under 4 words, so they were never in the summary.

The counts dated 15 Nov under Cautions were not counted again.

## Results (`by-engine.csv`)

Mean distance over recordings, with a 95% range from resampling recordings. "Moved" is
the share of sentences past 0.092, the distance that best separated changed from kept
meaning in the pilot, or that contradict the reference (below). "Contradicts": flagged
for negation and called a contradiction by the NLI model.

| data set | engine | distance (95% range) | moved | deleted | negation flags / 1,000 | contradicts / 1,000 | number flags / 1,000 |
|---|---|---|---|---|---|---|---|
| Supreme Court (258) | **Qwen3** | **0.0133** (0.0128-0.0138) | 4.0% | 0.8% | 8.1 | 4.0 | 8.9 |
|  | **Whisper** | **0.0133** (0.0128-0.0138) | 3.8% | 1.1% | 8.3 | 3.8 | 7.4 |
|  | Nemotron | 0.0145 (0.0139-0.0152) | 4.1% | 1.5% | 9.1 | 4.4 | 11.5 |
|  | Parakeet | 0.0189 (0.0183-0.0195) | 5.8% | 1.1% | 11.0 | 5.2 | 9.1 |
| CORAAL (271) | **Qwen3** | **0.0331** (0.0311-0.0352) | 12.0% | 1.9% | 15.5 | 8.3 | 6.6 |
|  | Nemotron | 0.0354 (0.0331-0.0377) | 12.8% | 0.8% | 16.6 | 8.7 | 9.6 |
|  | Whisper | 0.0402 (0.0381-0.0425) | 14.7% | 2.9% | 18.4 | 9.5 | 7.8 |
|  | Parakeet | 0.0409 (0.0383-0.0435) | 15.3% | 1.3% | 18.2 | 10.4 | 7.8 |
| Earnings-22 (125) | **Qwen3** | **0.0325** (0.0288-0.0364) | 11.4% | 0.2% | 9.1 | 3.7 | 56.0 |
|  | Nemotron | 0.0341 (0.0304-0.0382) | 11.6% | 0.9% | 9.9 | 4.3 | 59.1 |
|  | Whisper | 0.0341 (0.0306-0.0384) | 11.9% | 0.3% | 8.5 | 3.7 | 58.6 |
|  | Parakeet | 0.0379 (0.0343-0.0422) | 13.6% | 0.2% | 11.7 | 4.7 | 63.0 |
| EdAcc (76) | **Qwen3** | **0.0375** (0.0342-0.0412) | 12.9% | 1.1% | 34.5 | 13.7 | 15.2 |
|  | Whisper | 0.0432 (0.0393-0.0473) | 15.4% | 2.1% | 38.2 | 14.2 | 16.4 |
|  | Nemotron | 0.0464 (0.0420-0.0508) | 15.8% | 0.6% | 42.2 | 15.3 | 27.3 |
|  | Canary | 0.0476 (0.0432-0.0525) | 16.6% | 1.5% | 42.7 | 16.3 | 20.3 |
|  | Parakeet | 0.0478 (0.0431-0.0530) | 17.0% | 1.3% | 39.2 | 16.0 | 19.8 |
|  | Granite | 0.0555 (0.0500-0.0621) | 18.8% | 2.2% | 46.9 | 18.2 | 23.5 |

Ceilings (median distance of two random sentences from the same data set): 0.58-0.60
(`calibration.csv`). Every engine's mean is under a tenth of that.

**What it shows.**
- Qwen3 moves meaning least on CORAAL, Earnings-22 and EdAcc. On the Supreme Court it
  ties with Whisper: 0.0133 each with the same range, and Whisper is the lower of the
  two in 128 of the 258 recordings. Whisper has the smaller moved share there (3.8%
  against 4.0%) but writes nothing for more sentences (1.1% against 0.8%).
- Qwen3's range overlaps Whisper's on the Supreme Court and EdAcc, Nemotron's on CORAAL,
  and all three others' on Earnings-22, where the four are within chance of each other.
- Whisper is second on EdAcc, level with Nemotron on Earnings-22 and third on CORAAL,
  just ahead of Parakeet. It has the largest deleted share on CORAAL (2.9%).
- Parakeet is last of the four on the Supreme Court, CORAAL and Earnings-22. Its gap
  re-read lowered its deleted share but hardly its distance (update above).
- Contradictions follow much the same order: Qwen3 has the fewest on CORAAL and EdAcc,
  Whisper on the Supreme Court (3.8 against 4.0), and the two are level on Earnings-22
  (counts only; no ranges worked out for them, and the gaps are small). On the Supreme
  Court about 4-5 sentences in 1,000 contradict the record, 1 in 200-250.
- The Supreme Court is the easiest by far: 4-6% of sentences moved, against 11-19% on
  the conversational and accented data sets.
- These are averages over every sentence, most of them right; the "moved" share is the
  readable number.

**Cautions.**
- The model under-sees a lost "not" in a long sentence and nearly misses changed digits
  (pilot); the two flags are there for that, and they point at sentences to read, not
  counts of errors. The number flag still fires when a number is written two ways
  ("28" / "20 8" where a phrase is cut), most on Earnings-22.
- EdAcc's negation flags are high on every engine, and most are not stray "no"s: of its
  2,944 flagged sentences, 62% differ in not, n't or never ("I have never understood" ->
  "I would have understood"), 37% only in "no" (dropped interjections, "now" heard as
  "no"). Counted 15 Nov from the per-sentence files.
- The flag earns its place. Where not, n't or never differs, the model's distance is
  large (median 0.13-0.22, against 0.01-0.05 for all sentences), yet 16-37% of those
  sentences fall under the 0.092 line by data set (CORAAL 16%, Supreme Court 30%,
  Earnings-22 35%, EdAcc 37%): the model alone would score them as meaning kept. Not
  every flagged sentence is a reversal (a "not" can move, or sit at a sentence edge), so
  this bounds the misses rather than counting them.
- The pilot's AUC was measured against Sonnet's labels, not people's.
- The ranges are over recordings, and every engine is scored on the same recordings, so
  overlapping ranges understate how often one engine beats another recording by
  recording; a paired comparison is the next step if this goes in the paper.
