# Hypothesis 16: a combining model that can also hear the audio (13 Dec 2026)

Plan and results: `hypothesis-tests.md`, "Hypothesis 16". Tool: `tools/combine_audio.py`.
The combining models it builds on: `findings/combine/README.md` (hypotheses 8 and 14). The
audio measurements: `findings/audio-conditions/README.md`.

**The question.** The models that combine the four engines' transcripts (hypothesis 14) saw
only the engines' words. Does the same model choose better between engines when it also sees
what the audio was like at that moment: overlapping speech, speaker changes, noise, echo,
loudness, speaking rate and the rest?

**The answer: no.** On the 135 Supreme Court arguments of October Terms 2016 and 2018, which
neither model was trained on, the text-only model makes 3.864 errors per 100 words and the
model with audio makes 3.866. That is 0.05% more errors with the audio, with a range from
0.32% more to 0.20% fewer (p 0.70, one test). The bar set beforehand was 2% fewer. Verdict by
the plan's rule: **no gain shown**.

Noah asked for this (12 and 13 Dec 2026). On 12 Dec Claude had answered with a table of each
engine's error rate under each audio condition and advised against building the model; that
table fitted nothing. This is the model, fitted and tested.

## How it was done

Two models were built by hypothesis 14's recipe on the same 130 explore-half arguments
(122,587 disputed slots, 260,396 candidates), with the same settings, folds and seed. At
every slot where the four engines disagree, a model gives each thing written there a chance
of being what the record has, and the combined transcript takes the likeliest.

- **Text only** sees hypothesis 14's 24 features: who wrote the candidate, how many engines
  agree, how common the word is, how the engines are doing nearby, and so on.
- **Text and audio** sees those and 28 values measured from the audio alone, read at the time
  of Qwen3's word: the chance of overlapping speech, the number of speakers, speaker changes,
  the chance of speech, loudness, signal-to-noise ratio, echo, syllable rate, pitch, energy
  above 4 kHz, three quality scores, laughter, cough, music and the chance the language is
  English. Five of them are also averaged over the five seconds around the word.

Neither reads the record. The candidates were rebuilt for both, not taken from hypothesis
14's cache, because Nemotron's transcripts were repaired on 8 Dec and 5 of the 130 training
arguments give different candidates now.

The plan and the tool were committed before anything was fitted (7361062c), and the two
models were frozen and committed before any test recording was scored (c7a26aa7).

## The training half (cross-validation, `cv.csv`)

Errors per 100 words of the combined transcript. Qwen3 alone makes 4.057.

| | Text only | Text and audio |
|---|---|---|
| Shallow tree (4 levels) | 3.764 | 3.764 |
| Logistic regression | 3.743 | 3.742 |
| Random forest | **3.679** | 3.667 |
| Boosted trees | 3.683 | **3.655** |

By the plan's rule the text-only model is the forest and the audio model is the boosted
trees, each with margin 0. In cross-validation the audio model makes 0.65% fewer errors.

- The text-only forest's 3.679 matches hypothesis 14's 3.680, so the rebuilt candidates
  reproduce the earlier work.
- The shallow tree is the same tree with and without the audio: it never picks an audio
  feature.
- A forest given both lists puts 9% of its importance on the 28 audio features and 91% on the
  24 text ones (`importances.csv`). The most used audio feature is SQUIM's distortion
  estimate, at 0.6%.

## The test (`result.csv`, `recordings-<set>.csv`)

Errors per 100 words of the record.

| Set | Arguments | Qwen3 alone | Trust table | Text only | Text and audio | Audio against text only |
|---|---|---|---|---|---|---|
| **October Terms 2016 and 2018 (the test)** | 135 | 4.195 | 3.941 | 3.864 | 3.866 | **0.05% more errors [0.32% more, 0.20% fewer], p 0.70; better in 68, worse in 58** |
| October Term 2016 alone | 64 | 4.339 | 4.120 | 4.063 | 4.081 | 0.45% more [0.85% more, 0.08% more]; better in 27, worse in 32 |
| October Term 2018 alone | 71 | 4.067 | 3.780 | 3.686 | 3.674 | 0.33% fewer [0.00%, 0.69%]; better in 41, worse in 26 |
| Confirm half (already seen, not a test) | 128 | 4.176 | 3.895 | 3.792 | 3.762 | 0.78% fewer [0.50%, 1.06%]; better in 83, worse in 38 |

Only the first row is a test. The two terms on their own and the confirm half are
descriptions, with no correction for looking at several.

- **The gain shrank and then vanished as the recordings moved away from the training ones.**
  0.65% in cross-validation, 0.78% on the confirm half (the same four terms as the training
  half), 0.33% on October Term 2018, and 0.45% the wrong way on October Term 2016.
- **Both learned models still beat the trust table and Qwen3 alone on the test,** by about
  the same amount: against the table, text only 1.94% fewer errors and audio 1.89% fewer;
  against Qwen3 alone, 7.89% and 7.84%. The table makes 6.07% fewer errors than Qwen3 alone.
- The audio model changes 7.4 of every 1,000 words, the text-only model 6.8, the table 5.3.

## A check added after the result (`same-family.csv`)

The two chosen models are different kinds, a forest and boosted trees, so the test alone
cannot say whether it measured the audio or the kind of model. After seeing the result, each
kind was fitted with and without the audio and scored on the same sets. This is a description,
not a test.

| Set | Forest: audio against text only | Boosted trees: audio against text only |
|---|---|---|
| October Terms 2016 and 2018 | 0.03% more errors [0.23% more, 0.18% fewer] | 0.11% fewer [0.13% more, 0.36% fewer] |
| October Term 2016 alone | 0.27% more | 0.25% more |
| October Term 2018 alone | 0.20% fewer | 0.47% fewer |
| Confirm half | 0.23% fewer | 0.99% fewer |

With the kind of model held the same, the audio still shows no gain on the two test terms,
and the same pattern by term.

## What it means, and what it does not

- On Supreme Court audio, knowing what the audio was like does not help a model pick between
  these four engines. This agrees with the 12 Dec table: bad audio hurts the four engines
  together, and the conditions where they differ (overlapping speech) cover 1.4% of the words.
- Claude's reading, not tested: the audio model learned something about the recordings of the
  training terms that does not carry to other terms. That would explain a gain on the confirm
  half and none on October Term 2016.
- **Supreme Court only.** The other three data sets have no held-out recordings. The 12 Dec
  table showed a bigger swing on CORAAL (Nemotron ahead in ordinary speech, Qwen3 in overlap),
  so the answer could differ on noisier audio. This does not test that.
- The model saw 28 summary numbers a second, not the audio itself. A model that listens
  directly might do better.
- Qwen3's word times come from a forced aligner, so a slot can be matched to the second
  beside the right one. That works against the audio model.
- The two test terms were fresh for this question, not untouched: hypotheses 8, 9b, 14 and 15
  used them.
- October Term 2016's record was made by a different firm (Alderson), and its audio may differ
  too. Whether that is why the audio model does worse there was not looked into.

## Files

| File | What |
|---|---|
| `cv.csv` | every setting and margin for each feature list: cross-validated error rate, slots changed, log loss |
| `cv-recordings.csv` | the same per recording |
| `chosen.json` | the two chosen models, their settings, features and hashes |
| `fill.json` | the explore half's median of each audio feature (used for missing values) and the share missing |
| `importances.csv` | a forest's importances over the 52 features (description only) |
| `word-counts.json` | how often each word appears in Qwen3's explore-half transcripts (a feature's input) |
| `recordings-ot2016.csv`, `recordings-ot2018.csv`, `recordings-confirm.csv` | per recording: wrong, left-out and added words and slots changed, for Qwen3 alone, the trust table and the two models |
| `result.csv` | the test and every description beside it: rates, the paired difference, its range and p |
| `same-family.csv` | the check added after the result |

The fitted models and the candidates are outside the repository
(`D:/scotus-corpus/experiments/combine-audio/`): the candidates hold the record, and the
forest is 34 MB. `python tools/combine_audio.py fit` rebuilds the models from the seed.
