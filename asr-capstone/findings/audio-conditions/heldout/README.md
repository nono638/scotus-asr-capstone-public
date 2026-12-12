# Hypothesis 15: the audio-condition findings on two terms they were not found on

**The question.** Every audio-condition result in the folder above was found by looking at the 730
recordings. Do the Supreme Court ones hold on October Terms 2016 and 2018 (64 and 71 arguments), which
had never been labelled? The plan, with each prediction and the rule for "confirmed", is in
`hypothesis-tests.md` under "Hypothesis 15", committed on 10 December 2026 before anything was counted.

**The answer.** (Figures here are the corrected run's, 11 Dec 2026; the last section says what moved.)
All twelve predictions are confirmed by that rule: the held-out 95% interval excludes 1
on the same side as the original and the estimate is within a factor of 1.5 of it.

| Prediction | Original (258 arguments) | Held out (135 arguments) | Verdict |
|---|---|---|---|
| 15a. Overlap only | 8.09x (7.80 to 8.38) | 7.22x (6.88 to 7.59) | confirmed |
| 15b. Overlap and a speaker change | 7.89x (7.65 to 8.14) | 7.14x (6.84 to 7.46) | confirmed |
| 15c. Speaker change only | 3.98x (3.89 to 4.07) | 3.76x (3.59 to 3.94) | confirmed |
| 15d. Low or very low signal-to-noise, adjusted | 1.62x (1.57 to 1.68) | 1.64x (1.57 to 1.72) | confirmed |
| 15e. Raw low-SNR ratio over the adjusted one, 2 or more | 3.81 (6.18 over 1.62) | 3.94 (6.48 over 1.64) | confirmed |
| Justice against advocate | 1.26x (1.23 to 1.30) | 1.26x (1.21 to 1.31) | confirmed |
| Poor quality | 1.20x (1.12 to 1.30) | 1.20x (1.035 to 1.385), 36 recordings | confirmed |
| Fast speech | 1.09x (1.07 to 1.12) | 1.05x (1.01 to 1.08) | confirmed |
| Slow speech | 0.87x (0.83 to 0.90) | 0.83x (0.80 to 0.87) | confirmed |
| Overlap and speaker changes: under 10% of words, over 20% of errors | 6% and 26% | 6.0% and 25.8% | confirmed |
| Best engine on clean seconds between 2.5% and 3.7% | 3.05% (Qwen3) | 3.17% (Qwen3) | confirmed |
| Whisper's error rate rises least in overlap | every other engine above 1 | Qwen3 1.44 (1.38 to 1.515), Parakeet 1.51 (1.44 to 1.58), Nemotron 1.17 (1.07 to 1.28) | confirmed |

**What was run, and what differed from the plan.** The labelling tools ran on the 135 arguments
(134.2 hours of audio) from 14:39 to 18:41 on 10 December, every family reaching 135 of 135 with no
failures. `master_tables.py` built the word and second tables (483,017 seconds; no recording failed the
count check), and `heldout_test.py`, committed in fd9bfa6 before any held-out result existed, wrote the
verdicts. No tool was changed after the results of that first run were seen, and none of the analysis
code was changed to run on these terms. The figures in the table are the second run's, made on
11 December after a timing fault in the speech labels was repaired (below). Three things to know: the speaker-score worker gave up at 19 of 135 because it had
caught up with the step that prepares the audio, and was restarted by hand (same code, same settings);
"reverberant speaker" and "narrowband" were found nowhere in these terms, so those two columns are
absent (the original run found no reverberant speaker on the Supreme Court either); and fast and slow speech are cut
within the 135 arguments, as the plan said.

**Read with care.**

- *The overlap ratios are a little smaller on the held-out terms.* 15a and 15b came out near 7.2x
  and 7.1x against 8.1x and 7.9x, and the two intervals do not overlap. That is well inside the factor of 1.5 the
  plan allowed, so the verdict is "confirmed", but the honest figure for overlap is "about 7 to 8 times",
  not 8.09.
- *Two of the secondary results only just pass.* Fast speech (lower end 1.01) and poor quality (lower end
  1.035, from 36 recordings and 78 labelled spans, none of them "certain") clear 1 narrowly. "Poor quality"
  is still marked "do not use" in this folder's README, and this result does not change that.
- *Four of the twelve predictions are the plan's "main" ratios; nothing was corrected for making twelve.*
  The main ones are nowhere near the line, so a correction would not change them.
- *What the plan said it could not test still stands.* Only the Supreme Court has held-out audio. The
  two terms share justices and a courtroom with the original four. The labels are a program's, and in
  overlap the reference transcript is itself unsure (17 clips heard), so 15a and 15b say engine and
  record disagree there as often as before, not that the engine is wrong that often.

## How to run it

With `AUDIO_CONDITIONS_SET=heldout` and
`AUDIO_CONDITIONS_DIR=D:/scotus-corpus/experiments/audio-conditions/heldout` set: every label family
with `--full` and `--collect` (`tools/audio_conditions/supervise.py` runs them; `events.py --collect`
and a second `quality.py --collect` by hand), `master_tables.py --words` (project environment) and
`--join` (tables environment), then `tools/audio_conditions/heldout_test.py` (tables environment). The
labels and tables stay on D:, not in git.

## Files

| File | What it holds |
|---|---|
| `verdicts.csv` | One row per prediction: the original figure, the held-out figure and interval, the verdict. |
| `adjusted.csv` | The Supreme Court model on the held-out terms: each term's rate ratio, interval, and raw and adjusted error rates. |
| `clean-audio.csv` | Each engine's error rate on ordinary seconds and on the rest. |
| `error-shares.csv` | The share of words and of errors in each kind of second. |
| `engine-robustness.csv` | Each engine's extra rise in overlap, at speaker changes and in noise, against Whisper. |

## Run again on 11 December 2026, after a timing fault was repaired

A code review found that Silero's per-second speech values were out of time in both runs (see
"Corrections after a code review" in the folder above). The noise labels use them, so the labels,
the joined table and this test were made again, and the original model was refitted. **All twelve
predictions are still confirmed.** The files here and the table at the top are the second run's. The
first run's files are in git at commit 0727b22, and its figures for the five main predictions were:

| Prediction | Original, first run | Held out, first run | Original, refit (above) | Held out, run again (above) |
|---|---|---|---|---|
| Overlap only | 8.03x (7.75 to 8.32) | 7.20x (6.86 to 7.56) | 8.09x | 7.22x |
| Overlap and a speaker change | 7.85x (7.61 to 8.10) | 7.13x (6.82 to 7.44) | 7.89x | 7.14x |
| Speaker change only | 3.97x (3.88 to 4.07) | 3.76x (3.59 to 3.94) | 3.98x | 3.76x |
| Low or very low SNR, adjusted | 1.65x (1.60 to 1.71) | 1.65x (1.58 to 1.73) | 1.62x | 1.64x |
| Raw low-SNR ratio over the adjusted one | 3.74 (6.18 over 1.65) | 3.90 (6.46 over 1.65) | 3.81 | 3.94 |

The other seven (justices, poor quality, fast and slow speech, the share of words and errors, the
best engine on clean seconds, Whisper in overlap) moved by 0.002 or not at all; where a figure sits
on a rounding edge the table gives three decimals (poor quality's interval was 1.034 to 1.383 and is
1.035 to 1.385). This is a second run after the results were seen, made only because the inputs were
wrong. `heldout_test.py` also changed in one way that cannot touch these terms: a missing label
column is now taken as zero, not as a reason to switch the whole condition off (both low-SNR columns
exist here).
