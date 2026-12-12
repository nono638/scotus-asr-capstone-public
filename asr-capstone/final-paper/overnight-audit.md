# Overnight audit of the paper's figures (10 to 11 December 2026)

Asked for by Noah on the evening of 10 December: an audit only, in the order he gave. Seven subagents
each checked a group of items against the code and the result files, and recomputed what they could.
Claude (the lead session) read their reports, checked the paper lines they quote, and wrote this file.
Nothing in the paper, the site, the existing results or the technical records was edited. No graphics
card, paid call or network request was used.

Line numbers are for `final-paper/paper.md` (Noah's copy) as it stood that evening.

> **Note, 11 December 2026.** A code review later that day found a timing fault in the speech
> detector's per-second values, which the low-SNR labels use. The labels were repaired and every audio
> analysis run again, the audit's own (`audit_overnight_overlap.py`, all four steps) included. The audio
> figures in this summary and in the item 1 table below are now the corrected run's. Report 1, further
> down, is as its author wrote it and quotes the first run; what moved is listed at its start. Nothing
> else in this file is affected.

## The short version

### What holds

- **Almost every number matches its file.** Across all ten items, the audit recomputed the figures from
  the result files and they came out the same. The problems below are about wording, stale rows and
  which figure a sentence rests on, not about arithmetic.
- **About 2 in 100 error sentences are serious** (2.0% in the first sample, 1.90% in the larger one),
  and the split 61 / 29 / 8. These are the judge's ratings weighted up to all error sentences, not a
  model's estimate. No seriousness figure in the paper comes from the fitted model.
- **The searches find about a fifth of the serious errors** (1.1 an hour against 6.0, or 5.0 on the
  larger sample).
- **The reversal counts 126 / 92 / 87 / 81** are right and are from after Nemotron's repair.
- **The overlap result is not an artefact of how words are timed or lined up.** Four checks that avoid
  the estimated word times still give 7.6 to 11.3 times. It held on two terms it was not found on.
- **The scoring rule** is one rule for all four data sets, and the code does what the paper describes.
- **The legal-term odds ratio of 10.0** is what the file says (9.98), and it is clustered by recording.

### What changes (in the order a grader is likely to notice)

1. **"About 1 million transcription errors" (line 32).** The figure near a million (987,291) counts
   *sentences with at least one error*, once per engine. Word-level errors are about 2.1 million. Say
   "about a million sentences with an error" or "about 2.1 million word errors". The same sentence has
   the sampling backwards: the judges rated 3,008 sentences, and Noah then rated 100 of those.
2. **"Every test in this paper was planned before its numbers were counted" (line 311).** Not so for
   several results the paper uses: the reversal comparison, the level-by-level breakdown, the legal-term
   model (hypothesis 11 was withdrawn as a prediction), the reporting firms, and the 74% flip. Say which
   were planned and which were found after looking.
3. **"A sentence's own error rate barely predicts how serious its error is" (lines 26, 432 to 438,
   531).** The 0.58 is right, but short sentences make it. Among sentences of four or more words the
   error rate scores 0.75, the same as the count of wrong words. A defensible sentence: "The error rate
   of a single sentence is a weak sign of seriousness, mainly because one wrong word in a short sentence
   gives a high rate; the plain count of wrong words does better (0.79)."
4. **"None of the 24 pairs of engines separates" (lines 421 to 423)** is a first-sample statement. In
   the larger sample of 15,893, 4 of 24 do: Whisper has the lowest serious share on the Supreme Court.
   These four were found after looking, with no correction for 24 comparisons.
5. **Table 2's Nemotron row is from before the 8 December repair.** 5.14 / 12.79 / 12.18 / 10.77 should
   be 4.87 / 12.73 / 12.16 / 10.48. Nemotron then leads on Earnings-22.
6. **"Serious errors are mostly a lost or added 'not'" (abstract, line 24).** True of level 4 only
   (24 sentences). A negation differs in about a third of all serious sentences.
7. **"6.0 serious errors an hour" (lines 404 to 407)** uses the site's stricter rule. By the paper's own
   definition of serious (level 3 or 4) it is 7.9 (7.5 on the larger sample). Use one definition.
8. **Speed (lines 499 to 501).** "Only 1.13 to 1.46 times" misreads Qwen3's two error rates (1.13% and
   1.46%) as ratios. The ratios are 1.09 to 1.50 by engine. "Three to four times" fits only Qwen3; the
   others are 2.7 to 3.1.
9. **The record wrong "in 57%" twice (lines 461 to 463).** 34 of 60 already has the 18 unresolved spots
   in the denominator, so "crediting all 18 to the record" cannot give 57% again. Without the 18 it is
   34 of 42.
10. **"Crown different engines in 74%" (abstract)** is Qwen3 against Whisper only, on early November
    scoring. On today's files it is 208 of 258 (81%).
11. **Smaller stale figures:** African American English features rewritten 23.8% and 11.9% should be
    24.4% and 12.0%; Whisper on the two Earnings-22 references 13.0% and 7.1% should be 12.8% and 6.8%;
    Nemotron keeps 51.0% of restarts, not 50.8%; EdAcc is 61 video calls in 76 recordings.

### What to cut or attribute to someone else

- **"The difference follows the firm, not the date" (lines 480 to 481).** One firm made every transcript
  through October Term 2016 and the other every one after, so firm and date cannot be told apart. Keep
  the two counts; cut the claim about cause. "All the engines" there is three engines.
- **"How much an engine tidies follows the style of the transcripts it was trained on" (lines 506 to
  508).** The project never measured any engine's training data. Cut, or say it is a guess.
- **"The speakers the engines already handle worst, accented speakers and speakers of African American
  English" (line 557).** This project's data does not show it: CORAAL has no comparison group, and
  second-language speakers in EdAcc were not worse than English-only ones. Attribute it to Koenecke and
  colleagues, or cut.
- **"The error rate is the wrong number to buy on" and "two engines a point apart can make the same
  number of serious errors" (lines 530 to 531)** go beyond the evidence, for the reason in point 3 and
  because the larger sample now separates Whisper on the Supreme Court.
- **Do not add "0.64 to 0.92 per recording".** It is a rank correlation, not an AUC, and it is against
  the fitted model's estimate, not ratings.
- **Do not add "Qwen3 is lowest on all four data sets" from the model.** By the judge's answers on the
  larger sample Qwen3 is lowest only on EdAcc.
- **If the audio findings go into the paper, do not write "31% against 3.9%".** 31.89% (first run 31.67%) is the model's
  prediction, not a measured rate. Measured: 39.2% against 3.9%, which is 10 times raw; 8 times with the
  other conditions held equal; 7.2 on the held-out terms; 6.5 to 9.3 by engine. And do not write "noise
  is mostly a stand-in for overlap": with one speaker, low signal-to-noise goes with 4.5 times the error
  rate on the Supreme Court.

### Things asked about that are not in the paper at all

- The audio conditions (item 1), the sound-alikes 4.8 against 11.6 and the slip share 4.7% against 6.2%
  (items 2 and 3), hypotheses 8, 10 and 12, and any random forest (item 9) appear in neither paper
  draft. They are in the technical record, `hypothesis-tests.md` and the findings folders.
- "The court record beat the engines" appears nowhere. The paper says the reverse ("it is often the
  record that is wrong"), and that is the claim at risk: it rests on a text-only judge and a listening
  sample chosen to find record errors, and the record's own error rate was never measured.
- Nothing presents 4.7% as the record's error rate, though two internal lines could be read that way.

### Item 10: today's Sonnet batch

It was back, so it was done. The second draw is exactly what the code says (12,992 drawn with seed
1202, 107 stale left out, 12,885 judged, no sentence in both draws, weights add up in every cell). The
fitted severity model ranks sentences as well as claimed on sentences it never saw (0.89), but it calls
2.4% serious where the judge says 1.9%, about a quarter too high. Refitting on both draws fixes the
level. None of this touches the paper, which uses no model figure.

## Each figure: what was counted, out of what, and whether code backs it

"Matches" means the audit recomputed the figure from the result file and got the same number.

### 1. Overlapping speech and the audio conditions (not in the paper; technical record 6.9 to 6.11)

| Figure | Numerator (what was counted, and by what) | Denominator | Code |
|---|---|---|---|
| 8.09x overlap only; 7.89x with a speaker change; 3.98x speaker change only (first run: 8.03x, 7.85x, 3.97x) | Word errors from the word-by-word line-up of each engine against the reference (a Python rule), in seconds a diarization model (pyannote) marked as overlap or a speaker change. A Poisson model, four engines pooled, clustered by recording. No judge. | All reference words of the 258 Supreme Court arguments, against seconds with one speaker and no change | `condition_model.py`, `adjusted.csv`. Matches on refit. |
| "31% against 3.9%" | 31.89% is the model's prediction (first run 31.67%) with overlap switched on; 3.9% is measured | Same | Matches the file, but the measured rate in overlap is 39.2% |
| 1.62x low signal-to-noise, adjusted (first run 1.65x); 6.18 raw | As above, with a noise model's (Brouhaha) per-second estimate under a cut | Same | Matches. The model has no interaction terms |
| 6% of words, 26% of errors | Shares in overlap or speaker-change seconds | All Supreme Court words and errors, four engines | `error-shares.csv`. Matches (5.99%, 26.24%) |
| Per engine | Whisper 6.47x, Nemotron 8.06x, Parakeet 8.98x, Qwen3 9.34x (first run 6.42x, 8.00x, 8.93x, 9.28x) | Same | `01-overlap-refit.csv` (new) |
| Held-out test, all twelve confirmed, overlap 7.22x (first run 7.20x) | The same model, unchanged | The 135 arguments of October Terms 2016 and 2018 | `heldout_test.py`, `heldout/verdicts.csv`. Matches; plan committed first |

Line-up or timing artefact? No: `01-overlap-timing-checks.csv`. But the errors are disagreements with a
record that is itself unsure in overlap; Noah's 17 clips are too few to give a share. Everything except
the held-out test was found after looking, and every place that states it says so.

### 2. Sound-alikes, hypothesis 4 (not in the paper)

| Figure | Numerator | Denominator | Code |
|---|---|---|---|
| Record 4.8 against engines 11.6 per 100,000 words | Places where the record and an engine wrote different words with the same first pronunciation in the CMU dictionary (a Python rule), and the local Qwen 3.8 judge, reading text only, said which side was wrong. No person checked. | Words of the 128 confirm-half Supreme Court arguments, pooled. 11.6 is the mean of four engines' rates: Nemotron 6.9, Qwen3 8.9, Whisper 9.1, Parakeet 21.4 | `human_value.py`. Matches |

Holds on the Supreme Court in direction under every version tried (3.1 against 10.1 without spelling
variants). Off the Supreme Court it reverses, and that looks mostly real: those typed transcripts carry
ordinary homophone typos.

### 3. The record against the engines (not in the paper)

| Figure | Numerator | Denominator | Code |
|---|---|---|---|
| Slip share 4.7% against 6.2% | Differences a spelling rule labels slip-like (a Python rule; no judge): 926 for the record | The record's 19,744 presumed one-word differences, pooled over 258 arguments. Not an error rate | Matches. Against the three engines other than Parakeet (8.8%) it is 4.7% against 4.8%, a tie |
| Hypothesis 8: combined engines 6.7% fewer errors | Word errors of a vote among engines, scored against the record | The 128 confirm-half Supreme Court arguments (4.18 against 3.90 errors per 100 words). "Fewer errors" means "closer to the record", by a table the record itself taught | `combine_model.py`. Matches |
| Hypothesis 9 "not supported on the Supreme Court" | As planned | Confirm half | Matches, but it failed on three arguments with holes in Nemotron's transcript, since repaired. A recount today passes; that recount is after the fact |

### 4. Legal terms, the case word list, the disagreement flag, speed, the reporting firms

| Figure | Numerator | Denominator | Code |
|---|---|---|---|
| Legal terms, odds ratio 10.0 (hypothesis 11, withdrawn as a prediction) | A reference word being wrong in the line-up (Python rule), for words on a 44-word list written on 12 October from mishearings already seen | 4,516 such words (0.14% of the record) against ordinary content words; recording fixed effects, clustered by recording; no adjustment for word frequency or length | `error_model.py`. File says 9.98. Plain rates match (16.45% against 2.95%, 5.6 times as often). The refit ran out of memory and was not finished |
| Case word list, 23.5% (hypothesis 12; not in the paper) | One-for-one wrong words repeated three or more times in an argument. No list was built | Qwen3's one-for-one wrong words | Matches; October Term 2018 gives 24.0% |
| Disagreement flag, 6.5% of words and 59.5% of errors (hypothesis 10; not in the paper) | Places where engines disagree with each other (Python rule) | All words and all errors | Matches; October Term 2018 gives 6.6% and 59.3% |
| Speed, "three to four times", "1.13 to 1.46 times" | Word errors by speaking-rate band (words a minute, bands fixed beforehand, timed from Whisper's word times) | Words in each band, per engine | Matches the file, but the paper's second figure is two error rates, not ratios |
| Reporting firms, 155 against 43 per 100,000 | Places (not words) where three engines agree against the record on a left-out word; nothing was heard | October Term 2016 (64 arguments) and October Term 2017 (61) | Matches. Not predicted; firm and date coincide |

### 5. Reversals, 126 / 92 / 87 / 81

| Figure | Numerator | Denominator | Code |
|---|---|---|---|
| Parakeet 126, Qwen3 92, Nemotron 87, Whisper 81 | Both: candidates picked by Python rules (315 from the negation rule, 71 from the word-swap rule), then labelled "opposite" by Sonnet reading text with a minute of context, and only where another engine wrote the record's word. None heard. | Counts over all four data sets, not rates. Per 10,000 of its own errors Parakeet 7.0 and Qwen3 6.8 are level | Matches `judge/full-v1.csv`; from after the repair |

"Negation reversals" is 18% wrong as a name: negation-only counts are 103 / 81 / 72 / 59.

### 6. Word error rate against seriousness

| Figure | Unit and predictor | Label and sample | Weighted? | Code |
|---|---|---|---|---|
| 0.58 | Sentence; its own error rate | Sonnet level 3 or 4; first draw, 3,008 error sentences | Yes (0.52 unweighted) | Matches |
| 0.79 | Sentence; the number of wrong words | Same | Yes (0.69 unweighted) | Matches |
| 0.64 to 0.92 | Recording; its error rate | The fitted model's serious errors an hour, all 730 recordings | No. A rank correlation, not an AUC | Matches |

Sentence length: among sentences of four or more words the rate scores 0.75; for one to three words
(a quarter of error sentences) it scores 0.44. All of these are among sentences with an error only.

### 7. Seriousness

Every seriousness figure in the paper and on the site's severity page is a Sonnet rating on the random
sample, weighted up (stratified by data set, engine, half and group; the judge read a minute of context).
None is a model estimate. The one model: a multinomial logistic regression with 24 inputs and no engine
name, trained on the 1,504 explore-half sentences, checked by 5 folds grouped by recording and once on
the other half. Calibration on the 12,885 fresh sentences is in `07-calibration.csv`: above the judge in
13 of 16 cells, clearly off in 4, and it misses Whisper on the Supreme Court. Nemotron's sentences and
weights rest on transcripts from before its repair. Kappa with Noah 0.50 (totals only): matches.

### 8. The scoring rule, and the accent claims

One rule for all four data sets; every benchmark figure recomputed matches except the stale ones listed
above. The rule is not neutral between engines (counting restarts costs Whisper about a point; the
project's own "hm" rule helps Nemotron on CORAAL, which the site says and the paper does not).
Defensible accent wording is descriptive only: "the error rate was higher on". The audio work does not
change the accent story. Interviewers speak 21% of CORAAL's words at about twice the error rate, so
every pooled CORAAL figure includes them.

### 9. Random forest against logistic regression

The severity model was never compared with a forest. Run now under one grouped cross-validation, the
forest is slightly better (0.925 against 0.918). The two real comparisons hold: hypothesis 14's
combining model (3.68 against 3.74 errors per 100 words) and the card-picking models (no winner
claimed).

### 10. Today's batch

See the short version above; tables `10-*.csv`.

## Could not check

- The legal-term model's refit (it ran out of memory); the ratio after Nemotron's repair.
- Whether the audio labels are right on this audio, and whether the 386 reversals or the firms' left-out
  words are real to the ear. Nothing new was listened to.
- Whether Nemotron's 8 December repair reached the held-out terms' transcripts (its error rate there is
  6.22% against 4.87% on the original four).
- The count of error sentences after Nemotron's repair ("about 990,000" stays safe).
- A second judge on the second draw; the judge's own inconsistency is in no range.

## Where the rest is

- The seven full reports follow below, unchanged. They carry the line-by-line detail, replacement
  wording, and 26 further sentences from a read-through of `paper.md`, ranked.
- New tables: `findings/overnight-audit/`. New scripts: `tools/audit_overnight_*.py`.
- Corrections to the technical record are applied in `technical-record-internal-audit-copy.md` only,
  each one marked; the list is `findings/overnight-audit/record-corrections.md`. The original is
  untouched. The copy is kept out of git, as the original is.
- The paper's AI-use statement needs five small updates (in the overstatements report).

---


# Report 1: overlapping speech and the audio conditions

*Unchanged from `findings/overnight-audit/parts/01-overlap-audio.md`, with headings moved down one level.*

> **Read with this in hand (11 December 2026).** After this report was written, a timing fault in the
> speech detector's per-second values was repaired and every step was run again, this report's script
> included. What moved, Supreme Court unless said: overlap only 8.09x (was 8.03x); overlap and a speaker
> change 7.89x (7.85x); speaker change only 3.98x (3.97x); low SNR adjusted 1.62x (1.65x); the model's
> predicted rate in overlap 31.89% (31.67%); per engine Whisper 6.47x, Nemotron 8.06x, Parakeet 8.98x,
> Qwen3 9.34x (6.42x, 8.00x, 8.93x, 9.28x); low SNR with one speaker 4.5 times (4.6); held-out overlap
> only 7.22x (7.20x), still twelve of twelve. Unchanged: the raw rates (39.2% against 3.9%), the four
> timing checks (`01-overlap-timing-checks.csv`, identical) and the held-out raw rates by engine. The
> `01-*.csv` files beside this report are the second run's. The text below is the first run's.


## Audit part 1: overlapping speech and the audio conditions

Audited 10-11 December 2026 by a Claude Code agent (audit only: nothing outside
`findings/overnight-audit/` and `tools/audit_overnight_overlap.py` was written). No GPU, no network.

### Summary

- **Every figure I recomputed matches its CSV.** The model refitted from `model-cells.csv.gz` gives
  8.03x, 7.85x, 3.97x, 1.65x and 6.18 raw exactly; the shares (6% of words, 26% of errors), the
  clean-audio rates and the twelve held-out verdicts all match.
- **"31% against 3.9%" must be reworded.** 31.7% is a model's prediction, not a measured rate. The
  measured rate in overlap is 38% to 39% (10 times the one-speaker rate). 8.0x is the adjusted figure.
- **"About 8 times" is a pooled figure and depends on the model's form.** By engine it runs from 6.4x
  (Whisper) to 9.3x (Qwen3). Raw it is 10x; in a model that lets noise act differently inside overlap
  it is 9.3x; on the held-out terms 7.2x. The honest phrase is "about 7 to 10 times, 6 to 9 by engine".
- **The 8x is not a timing or line-up artefact**, on four checks that do not use estimated word times.
  It measures engine-against-record disagreement; at least 55% of the missed words were written by
  another engine, so they were said.
- **Change the noise claim.** "Noise falls from 6.2x to 1.65x" comes from a model that forces noise to
  multiply the same everywhere. With one speaker, low-SNR seconds on the Supreme Court have 4.6 times
  the error rate; inside overlap noise adds almost nothing (1.09x). "Noise is mostly a stand-in for
  overlap" overstates it.
- **None of this is in `final-paper/paper.md` or `paper-claude.md` yet.** It is in the technical
  record, the findings READMEs, `hypothesis-tests.md` and the preview site page only. Everything except
  hypothesis 15 is post hoc, and every place that states it says so.

Files I wrote: `tools/audit_overnight_overlap.py` (four steps: `refit`, `timing`, `interaction`,
`heldout`), and under `findings/overnight-audit/`: `01-overlap-refit.csv`,
`01-overlap-timing-checks.csv`, `01-overlap-snr-interaction.csv`, `01-overlap-heldout-by-engine.csv`.

---

### Where the figures are claimed

| Place | Wording |
|---|---|
| `final-paper/paper.md`, `paper-claude.md` | **Nothing.** Neither has an audio-conditions passage. The only crosstalk sentences are section 3.5, from the older error model (paper.md lines 488-492 and 499-500: "5.8 times higher for the first word after a speaker change ... part of it is crosstalk"). Those are another agent's items. |
| `technical-record-internal.md` section 2, line 143 | "Overlapping speech, other audio conditions held fixed (6.9) \| Supreme Court 31% errors vs 3.9% with one speaker (8x); CORAAL 2.6x, EdAcc 3.0x; a speaker change alone 1.5-4x \| [Post hoc]" |
| same, 5.12 (lines 688-765) | the tools, thresholds, master tables and the model |
| same, 6.9 (lines 1363-1444) | the adjusted table, "Overlap is the largest effect and survives the controls", the error-type table, the 17 clips |
| same, 6.10 (lines 1446-1594) | clean audio, error shares, engine robustness |
| same, 6.11 (lines 1596-1645) | hypothesis 15: twelve predictions, all confirmed |
| `findings/audio-conditions/README.md`, `heldout/README.md` | the same tables (the record copies them) |
| `hypothesis-tests.md` lines 1978-2082 | hypothesis 15's plan and results |
| `site/audio.html` (preview only, built by `tools/audio_page.py` and `tools/site_page/audio.html`) | "Seconds where two people talk at once, or where one speaker hands over to another, hold 7% of the spoken words in the four data sets and 20% of the speech engines' errors. In ordinary audio ... about 7 words in 100 wrong. Where two people talk at once, it is about 38 in 100." "With everything else held equal, talking at once multiplies the error rate by 2.6x to 8.0x, depending on the data set." "... seconds where the speech is not much louder than the background have 6.2x the error rate of other seconds. Once talking at once and speaker changes are held equal, that falls to 1.7x." |

Note the site's headline (7% of words, 20% of errors, 7 and 38 in 100) pools **all four data sets**;
the record's "6% and 26%" is the **Supreme Court alone**. Both are right; they are different figures.

---

### Noah's questions

#### (a) How overlap, signal-to-noise and speaker change were detected

All labels come from the audio alone (a 16 kHz copy of each whole recording). No transcript or engine
output is read. **No label has been checked by ear** (the record says so in 5.12 and 8.5), so how
often pyannote's "overlap" is really two voices on this audio is unknown.

| Label | Tool and version | How the label is made | Code |
|---|---|---|---|
| Overlap | pyannote.audio 4.2.0, pipeline `pyannote/speaker-diarization-community-1`, its own default settings | The pipeline gives speaker turns. The turns are laid on a 10 ms grid; an overlap span is any stretch with two or more speakers active. The model marks at most two at once. Spans under 0.3 s are flagged "uncertain" **but still counted**. No threshold of ours on a score. | `tools/audio_conditions/speakers.py` (`STEP = 0.01`, `OVERLAP_MIN = 0.3`) |
| Speaker change | the same pipeline's "exclusive" diarization (one speaker per moment) | The moment the main speaker changes. Changes next to a turn under 0.3 s are flagged uncertain but still counted. | same |
| Signal-to-noise ratio (SNR: how far the speech stands above the background, in decibels) | Brouhaha (Lavechin et al. 2023), the MIT checkpoint from its GitHub repo, in pyannote.audio 3.3; 6 s windows stepped 0.6 s; one value every ~17 ms | A frame counts when Brouhaha's speech probability is 0.78 or more **and** Silero or pyannote hears speech in that second. Frames are capped at 30 dB. A second is "low SNR" when its mean is under 10 dB, "very low" under 5 dB. Low seconds are joined into runs that may bridge up to 2 seconds with no speech. | `tools/audio_conditions/noise.py` (`SNR_LOW = 10`, `SNR_VERY_LOW = 5`, `SPEECH_FRAME = 0.78`, `SNR_CAP = 30`, `MAX_GAP_S = 2`) |
| Speech (used only to gate the SNR) | Silero VAD v6.0 as shipped in faster-whisper 1.2.1 | threshold 0.5, 250 ms minimum speech, 100 ms minimum silence | `prepare.py` |

**From label to second** (`master_tables.py`, `CONDITIONS` and `label_coverage`): the unit is one
whole second of the recording. A second is "overlap" when overlap spans cover at least 0.5 s of it;
"speaker change" when at least one change starts in it; "low SNR" when low-SNR runs cover at least
0.5 s of it. So an overlap second can hold up to half a second of one-speaker speech, and an overlap
shorter than 0.5 s usually labels nothing.

**From word to second** (`master_tables.py`, `recording_words` and `join_step`): each engine token
goes in the second its start time falls in (`floor(start)`). The error rate of a kind of second is
that engine's substituted + deleted + inserted tokens over its correct + substituted + deleted tokens
there.

- Correct, substituted and inserted words carry the engine's own word time. Whisper and Parakeet time
  their own words; Qwen3's and Nemotron's times come from a separate forced aligner.
- A deleted word has no engine time. It takes the time of the same reference word in an engine that
  got it right, if that falls inside the deleting engine's gap (half a second of slack). Otherwise the
  deleted words are spread evenly over the gap between the engine's neighbouring words.
- Over everything, 40% of deleted tokens get a real time and 60% are spread (README). **In Supreme
  Court overlap seconds I count 34% and 66%**, so 18.5 of the 38.3 errors per 100 tokens there (48%)
  sit in their second by estimate (`01-overlap-timing-checks.csv`, check "types").

#### (b) How much of the 8x could be a line-up or timing artefact

Short answer: very little of it. Four checks, all on the Supreme Court, four engines pooled
(`tools/audit_overnight_overlap.py timing`; the other data sets are in the CSV and agree).

| Check | Overlap seconds | One speaker, no change | Ratio |
|---|---|---|---|
| As the paper counts it (all errors per 100 reference tokens) | 38.3 | 3.92 | 9.8x raw |
| 1. Leave out every deletion whose time was spread (numerator and denominator) | 24.3 | 2.95 | 8.2x |
| 2. Substitutions and insertions only (the engine's own word times; no deleted word at all) | 14.2 | 1.86 | 7.6x |
| 3. Only reference words at least one engine got right, each put in the second where that engine heard it: share the engines missed or changed | 23.3% | 2.06% | 11.3x |
| 4. Missed or changed reference words that **another engine wrote as the record has it** | 19.3 per 100 | 2.05 per 100 | 9.4x |

What each rules out:

- **Words put in the wrong second.** Checks 1 to 3 use no estimated time and the ratio stays between
  7.6x and 11.3x. Also, the spread is short: 98.7% of deleted tokens in overlap seconds belong to a
  run of deleted words spanning 2 seconds or less, so a spread word is at most a second or so out.
  A wrong second can move an error next door; it cannot make one. The seconds next door are high too:
  21.9% errors one second from an overlap second, 8.4% at two, 4.1% six or more away. Overlap seconds
  hold 9.7% of all Supreme Court errors above the far-away rate, and the seconds one and two away
  another 7.6%. (Many of those neighbours are speaker-change seconds, so this is not all spill.)
- **The record only writing one speaker.** That would show as insertions (the engine wrote the second
  voice, the record did not). Insertions are 3.1 of the 38.3 errors per 100 (8%). Deletions are 28.1.
  The engines write fewer words than the record, not more. Half the deleted tokens in overlap are in
  runs of 4 to 10 words: the engines drop a whole phrase, usually one speaker's.
- **The record being wrong about what was said.** Check 4: 55% of the reference words an engine
  missed or changed in overlap were written correctly by at least one other engine (64% with one
  speaker). An engine does not write the record's word by accident, so those words were said. Counting
  only those, overlap still has 9.4 times the rate.
- **The line-up putting a heard word in the wrong place.** Where two people talk at once the record
  writes them one after the other, and an engine may write them in another order. Then a word shows as
  deleted here and inserted there. Of deleted words of four or more letters in overlap seconds, 3.0%
  were inserted by the same engine within 5 seconds (1.4% with one speaker). Small.

What is left uncertain:

- The other 45% of missed or changed words in overlap, which **no** engine wrote. They may be the
  engines' shared failure, words nobody can hear, or the record's own guess. Noah's 17 clips are the
  only evidence: engine wrong 6, record wrong 3, both said by different voices 2, something else 1,
  cannot tell 5 (`overlap-listening-totals.csv`; I read the totals only). 17 is too few for a share,
  and some answers may predate the page fix of 12:07.
- Whether pyannote's overlap label is right. Unheard. Mislabelled seconds pull the ratio toward 1,
  so this cuts against the finding, not for it.
- The check-3 and check-4 figures leave out words no engine got right, so they are checks, not
  replacements for the headline.

**What the paper can claim:** in seconds a diarization program labels as two people talking at once,
the four engines disagree with the human record about 38 times in 100 words on the Supreme Court,
against about 4 with one speaker; most of the difference is words the engines left out; and at least
half of those words were said, because another engine wrote them. The size does not depend on the
estimated word times.

**What it cannot claim:** that the engines are *wrong* 38 times in 100 there; that a listener would
have caught the missing words; that overlap *causes* the errors (a heated exchange brings fast,
clipped, interrupted speech with it); or any share of "the record's fault" from 17 clips.

#### (c) Per engine

`adjusted.csv` (model "engine": the same model fitted to one engine at a time), `clean-audio.csv`,
`engine-robustness.csv`. My refit matches every row (`01-overlap-refit.csv`).

**Supreme Court, overlap only, against one speaker and no change:**

| Engine | Error rate in overlap (raw) | One speaker (raw) | Adjusted ratio (95%) | Overlap with a speaker change |
|---|---|---|---|---|
| Whisper | 35.6% | 4.52% | **6.42x** (6.16-6.69) | 6.17x |
| Nemotron | 38.3% | 3.80% | **8.00x** (7.50-8.53) | 7.50x |
| Parakeet | 47.2% | 4.23% | **8.93x** (8.59-9.28) | 9.15x |
| Qwen3 | 36.3% | 3.12% | **9.28x** (8.91-9.67) | 9.10x |
| Four engines pooled | 39.2% | 3.92% | **8.03x** (7.75-8.32) | 7.85x |

- **Yes, 8.03x is a pooled figure**: one model over the four engines' tokens together, with a term per
  engine. It is not a mean of four ratios (that would be 8.16).
- **It does not hold per engine as "8".** Every engine's interval is far above 1, but the size runs
  from 6.4x to 9.3x. Whisper's lower ratio is partly a higher starting rate: its rate *in* overlap
  (35.6%) is about the same as Qwen3's (36.3%).
- It is not driven by a few recordings: per recording, the raw ratio's median is 9.8x over 243
  arguments with 200 or more overlap tokens (10th to 90th percentile 7.3x to 12.9x).

**Other data sets** (adjusted ratio, overlap only; EdAcc per engine has too few "overlap only" tokens,
so its per-engine figures are "overlap and speaker change"):

| | Pooled | Whisper | Qwen3 | Parakeet | Nemotron |
|---|---|---|---|---|---|
| CORAAL | 2.62x (2.45-2.81) | 2.15x | 2.45x | 2.69x | 3.50x |
| EdAcc | 2.97x (2.72-3.24); with a change 3.16x | 2.61x | 2.76x | 2.74x | 3.27x |
| Earnings-22 | no estimate: 5,944 overlap tokens. Raw 33.7% against 11.1% (3.0x), unmodelled | | | | |

The ratio is smaller off the Supreme Court because the one-speaker rate is higher there (10% to 12%),
not because overlap is easier: the rate in overlap is 38% to 39% raw in all three.

**Clean audio** (`clean-audio.csv`; "clean" = one speaker, no change, no low SNR, poor quality, music,
laughter, other language or reverberant speaker). Matches the CSV:

| | Words in clean seconds | Qwen3 | Nemotron | Parakeet | Whisper |
|---|---|---|---|---|---|
| Supreme Court | 91% | 3.05 | 3.72 | 4.14 | 4.43 |
| CORAAL | 74% | 10.54 | 9.70 | 10.74 | 13.65 |
| Earnings-22 | 89% | 9.37 | 9.62 | 10.21 | 11.21 |
| EdAcc | 79% | 8.69 | 9.67 | 10.14 | 10.45 |

These are pooled rates (all errors over all tokens in clean seconds), not means of recordings.

**Extra loss in overlap against Whisper** (`engine-robustness.csv`): Supreme Court Qwen3 1.50,
Parakeet 1.49, Nemotron 1.28; CORAAL Nemotron 1.50, Parakeet 1.24, Qwen3 1.14; EdAcc Nemotron 1.31,
the other two not different from Whisper. Matches.

#### (d) The model

`tools/audio_conditions/condition_model.py`.

- **Kind:** Poisson regression with a log link. Outcome: errors (substituted + deleted + inserted).
  Offset: log of reference tokens (correct + substituted + deleted). So it models errors per reference
  token.
- **Unit:** seconds added up into cells of recording x engine x set of conditions x speaker group.
- **Terms:** one four-way turn-taking term (one speaker and no change is the comparison; speaker change
  only; overlap only; overlap and speaker change); a yes/no term for each of low or very low SNR,
  reverberant speaker, music, laughter, not English, fast speech, slow speech, narrowband, poor
  quality (dropped in a data set with under 5,000 tokens or 5 recordings); engine (Whisper the
  comparison); the speaker's group (Supreme Court: justice against advocate). **No interaction terms.**
- **Clustering:** standard errors are cluster-robust by recording. **The rate ratios' 95% intervals
  are from these standard errors, not from the bootstrap.**
- **Bootstrap:** 300 resamples of whole recordings, seed 20261210, refitted each time. Used **only**
  for the intervals of the adjusted error rates ("with the condition everywhere" and "nowhere").
- **Is 8x raw or adjusted?** Adjusted. 8.03x is exp(coefficient) for "overlap only".
- **Comparison group:** seconds with one speaker and no speaker change (not "all other audio"). They
  still include noisy or flagged seconds; the other terms handle those.
- **Do raw and adjusted tell the same story?** For overlap, yes in direction, no in size:

| Supreme Court, overlap only | Figure |
|---|---|
| Raw, against one speaker and no change: 39.2% against 3.92% | **10.0x** |
| Raw, any overlap against all other audio (`first-look.csv`): 38.3% against 4.52% | 8.5x |
| Model with turn-taking and engine only (my refit) | 10.0x |
| The paper's model, all conditions (adjusted) | **8.03x** (7.75-8.32) |
| The paper's model plus a term per recording | 7.89x |
| Model with a separate noise term for each turn-taking state (my refit), at ordinary SNR | 9.35x (9.06-9.65) |
| Held-out terms, the paper's model | 7.20x (6.86-7.56) |

  **"31% against 3.9%" is not a raw pair.** 31.67% is the model's prediction for every second with
  overlap switched on and everything else as it is; 3.94% is the same with it switched off.
  31.67 / 3.94 = 8.03. The measured rate in overlap-only seconds is 39.2%. A reader will take "31%
  errors" as something counted. It was not.

- **A flaw in the model's form, which matters for the noise claim.** The model makes low SNR multiply
  the error rate by one number (1.65) whether one person is talking or two. The data do not behave
  that way (`01-overlap-snr-interaction.csv`, Supreme Court):

| Turn-taking | Error rate, ordinary SNR | Error rate, low SNR | Low-SNR ratio in a model with a term per state |
|---|---|---|---|
| One speaker, no change | 3.86% | 19.07% (45,407 tokens, 0.4% of the group) | **4.62x** (4.30-4.96) |
| Speaker change only | 16.41% | 29.61% | 1.75x |
| Overlap only | 38.27% | 41.75% | 1.09x |
| Overlap and a change | 36.90% | 41.11% | 1.11x |

  Noise goes with 4.6 times the error rate when one person talks, and adds almost nothing inside
  overlap, where the rate is already near 40%. 1.65 is an average of those. The same pattern, weaker,
  holds on CORAAL (1.35x with one speaker, 1.07x in overlap) and EdAcc (2.29x and 1.03x). The
  README's own dose-response table shows it too (22.3% at 0-5 dB against 2.8% at 30 dB, with no
  overlap or change). So:
  - "Noise is mostly a stand-in for overlap" (hypothesis 15e's label) and the site's "Noise looks
    worse than it is" overstate it. 44% of low-SNR tokens on the Supreme Court are in one-speaker
    seconds, 40% in overlap, 16% at a speaker change.
  - The overlap figure moves from 8.0x to 9.3x when noise is allowed to differ. Part of the drop from
    10x to 8x is also that Brouhaha reads a second voice as noise (27% of overlap-only tokens are
    flagged low SNR, against 0.4% with one speaker), so holding SNR fixed takes away some of
    overlap's own effect.
  - One caution on my own check: low-SNR one-speaker seconds are rare on the Supreme Court and may
    include overlap that pyannote missed. Nobody has listened.

#### (e) Post hoc

Yes. Everything in 6.9 and 6.10 was found by looking at the 730 recordings, with the model's form
chosen after a first version gave 3.1x for overlap and was replaced. The record says so: 6.9 "None of
this was pre-registered: it is [Post hoc] throughout"; 6.10 "none pre-registered [Post hoc]"; the
section 2 table tags each row [Post hoc]; the site page says "These results were found by looking at
the data, not predicted beforehand."

Hypothesis 15 is the one planned test. I checked the order in git: the plan was committed at 14:42 on
10 December (4d694ce), the test script at 14:44 (fd9bfa6), the results at 18:54 (0727b22); none of
`condition_model.py`, `condition_followups.py`, `master_tables.py` or `heldout_test.py` changed after
14:44. The labelling had started at 14:39, but no word table existed, so no error had been set against
a label.

`paper.md` has none of this, so there is nothing there to tag. If it goes in, it needs the words
"found by looking" for everything but the held-out test.

---

### Figure by figure

#### 1. Overlap only 8.03x; overlap with a speaker change 7.85x; speaker change only 3.97x (Supreme Court)

1. **Claimed:** record 6.9 table ("8.0x (7.7-8.3)", "7.8x (7.6-8.1)", "4.0x (3.9-4.1)"), 6.11 and
   `hypothesis-tests.md` (8.03x, 7.85x, 3.97x), section 2 ("8x"), site chart.
2. **Numerator:** each engine's substituted + deleted + inserted tokens in seconds of that kind. A
   Python rule: the line-up (`tools/lineup.py`, `standard` rule) and `master_tables.py`. No judge.
3. **Denominator:** that engine's reference tokens (correct + substituted + deleted) in those seconds.
   The whole data set: 258 arguments, four engines; 69,871 engine-tokens in overlap-only seconds,
   115,549 in overlap-and-change, 598,784 in speaker-change-only, 12.3 million in the comparison.
4. **Code:** `condition_model.py` -> `adjusted.csv`. Refit from `model-cells.csv.gz`: 8.029
   (7.748-8.321), 7.849 (7.605-8.101), 3.972 (3.882-4.065). **Matches.**
5. **Verdict: holds with a changed wording.** "In seconds labelled as two people talking at once, the
   engines disagreed with the record about 10 times as often as with one speaker (39% of words against
   4%); 8 times with noise and the other labelled conditions held equal (7.7 to 8.3); 7.2 times on two
   terms held out as a test. By engine, 6 to 9 times." Do not write "8.03".

#### 2. "31% against 3.9%"

1. **Claimed:** record section 2 line 143 ("Supreme Court 31% errors vs 3.9% with one speaker (8x)");
   6.9 table ("31.7%, 8.0x" beside "comparison ... 3.9%") and its first bullet ("Overlapped seconds
   sit near 31% errors in all three data sets").
2. **Numerator and denominator:** a model's prediction over all 13.1 million Supreme Court
   engine-tokens with the overlap term switched on, then off (`adjusted()` in `condition_model.py`).
3. **Code:** `adjusted.csv`, columns `adj_wer_with` 31.67 and `adj_wer_without` 3.94. **Matches.**
   Bootstrap ranges 30.66-32.56 and 3.85-4.04 are in the file but not in the record.
4. **Verdict: changes.** It is "a model's estimate presented as a rate". Write the measured pair,
   39.2% against 3.92% (or 38.3% for any overlap), and give 8.0x as the adjusted ratio. If the 31.7%
   is kept, call it "the model's estimate with the other conditions held as they are".

#### 3. Low SNR 1.65x adjusted, 6.18 raw

1. **Claimed:** 6.9 ("8.1% vs 4.9%, 1.65x (1.60-1.71)"; "29.7% vs 4.8% (6.2x)"), 6.11 (15d, 15e),
   site ("6.2x ... falls to 1.7x").
2. **Counted:** as figure 1; 103,280 engine-tokens in low-SNR seconds; comparison is all seconds
   without the label.
3. **Code:** `adjusted.csv`: rate ratio 1.653 (1.598-1.709), raw 29.65 / 4.80 = 6.177. **Matches.**
   (The record's "29.7% vs 4.8%" is `first-look.csv`'s 29.73, which counts a few more tokens; same
   thing.)
4. **Verdict: holds as a number, changes as a claim.** See (d): with one speaker the ratio is 4.6x;
   in overlap 1.09x. Wording: "Noise adds little where people already talk over each other. With one
   speaker, the few low-SNR seconds on the Supreme Court had about 4 to 5 times the error rate." Drop
   "noise is mostly a stand-in for overlap" and soften the site's "Noise looks worse than it is".

#### 4. The shares: 6% of words, 26% of errors

1. **Claimed:** 6.10 item 3 table (4.6% + 1.4% of words; 15.4% + 10.9% of errors), 6.11 ("6% and
   26%"), site headline (all four data sets: 7% and 20%).
2. **Counted:** four engines' reference tokens and errors by kind of second, where overlap wins over
   speaker change (`condition_followups.py`, `shares`). Whole data set.
3. **Code:** `error-shares.csv`: Supreme Court 4.57 + 1.42 = 5.99% of words, 15.38 + 10.86 = 26.24% of
   errors. All four: 7.16% and 20.20%. **Matches.**
4. **Verdict: holds.** Say which: "on the Supreme Court" (6% and 26%) or "in the four data sets" (7%
   and 20%). "Words" means engine-tokens of the record, pooled over four engines. The pooled
   four-data-set figure is weighted by size: 53% of the tokens are Supreme Court.

#### 5. Clean-audio error rates

See the table under (c). **Matches** `clean-audio.csv`. **Verdict: holds.** "Clean" depends on labels
nobody has heard, and includes the "poor quality" flag the README marks "do not use" (a second is not
clean if that flag is on). Say "seconds with one speaker and no flag", as the site does.

#### 6. The held-out test: all twelve confirmed, overlap 7.2x

1. **Claimed:** 6.11, `heldout/README.md`, `hypothesis-tests.md` lines 2035-2082, site section.
2. **Counted:** the same model on 135 arguments (October Terms 2016 and 2018), four engines; 33,902
   engine-tokens in overlap-only seconds.
3. **Code:** `heldout_test.py` -> `heldout/verdicts.csv`. All twelve rows read "confirmed"; 7.200
   (6.856-7.563), 7.125, 3.757, 1.654, 3.90, 1.258, 1.196, 1.046, 0.833, 6.0% and 25.8% (4.45 + 1.57;
   14.38 + 11.46), 3.17 (Qwen3), Whisper least. **Matches.** I did not rerun it (it would overwrite
   the results); I recomputed raw rates from the held-out second table
   (`01-overlap-heldout-by-engine.csv`).
4. **Verdict: holds, with three cautions to add.**
   - The rule is loose (within a factor of 1.5, interval off 1). 15a and 15b fall outside the
     originals' intervals. "Confirmed, a little smaller" is the right phrase; the READMEs say so.
   - **Nemotron is different on the held-out terms.** Its error rate there is 6.22% against 4.87% on
     the four terms (one-speaker 4.93% against 3.81%); the other three engines are within 0.2 points
     of their originals. The raw pooled overlap ratio is 9.27x held out against 9.77x; without
     Nemotron 9.56x against 9.80x. So about half of the fall in the raw ratio is Nemotron's higher
     base rate, not overlap. I could not find whether the 8 December repair was applied to the
     held-out terms' Nemotron transcripts.
   - 15d and 15e are confirmed as written, but they test the same no-interaction model, so they
     repeat its blind spot (see (d)).
   - The plan lists **five** main predictions (15a to 15e) and `verdicts.csv` marks five "main"; the
     READMEs and the record say "Four of the twelve predictions are the plan's main ratios". Four
     ratios plus 15e. The site counts five.

---

### Corrections to the technical record

1. **Section 2, line 143.** Old: "Supreme Court 31% errors vs 3.9% with one speaker (8x)". New:
   "Supreme Court 39% errors in overlap against 3.9% with one speaker (10x raw; 8.0x with the other
   labelled conditions held fixed; 6.4x to 9.3x by engine; 7.2x on two held-out terms)".
2. **Section 2, line 144.** Old: "1.3-2.0x at low SNR; fast speech no effect". New: add "(an average:
   on the Supreme Court 4.6x with one speaker and 1.1x inside overlap)".
3. **6.9, first bullet.** Old: "Overlapped seconds sit near 31% errors in all three data sets that have
   enough of them". New: "The model's adjusted rate for overlapped seconds is near 31% in all three
   data sets that have enough of them (measured, unadjusted: 38% to 39%)".
4. **6.9, "By engine".** Old: "Whisper is least hurt by overlap (Supreme Court 6.4x, against 7.5-9.3x
   for the others)". New: "(Supreme Court, overlap only: 6.4x, against 8.0x for Nemotron, 8.9x for
   Parakeet and 9.3x for Qwen3)". 7.5 is Nemotron's overlap-with-a-change figure; the README says
   8.0 to 9.3.
5. **6.9, "Controlling matters".** Old: "adjusted 1.65x, because noisy seconds there are mostly overlap
   and turn changes." New: "adjusted 1.65x in a model with one noise term. 56% of low-SNR tokens are in
   overlap or at a speaker change. The one term hides a difference: with one speaker low SNR goes with
   4.6x the error rate (19.1% against 3.9%), inside overlap 1.1x."
6. **6.9 and 5.12, intervals.** Add: "The rate ratios' intervals are from cluster-robust standard
   errors; the 300-resample bootstrap gives only the adjusted rates' intervals."
7. **5.12, master tables.** After "(60% of deleted tokens)" add: "In Supreme Court overlap seconds 66%
   of deleted tokens are placed this way, which is 48% of the errors counted there. Leaving them out
   leaves the ratio at 8.2x raw; substitutions and insertions alone give 7.6x."
8. **5.12, last line of the master-tables paragraph.** Old: "**Nothing from this work feeds the
   site.**" New: "It feeds `site/audio.html`, in the preview only (10 Dec)." The same stale line is in
   8.5 ("nothing from it is on the site") and at the top of `findings/audio-conditions/README.md`
   ("**Pilot only so far**; nothing here feeds the site, the counts or any other finding yet").
9. **5.12, speakers row.** Add: "uncertain spans are still counted in the model's labels; a second is
   'overlap' when overlap spans cover half of it".
10. **6.9, "Whose errors".** Add: "55% of the reference words an engine missed or changed in overlap
    were written correctly by another engine (64% with one speaker), so at least that share were
    said. 3.0% of deleted words there were inserted by the same engine within 5 s (1.4% with one
    speaker)."
11. **6.11, "Read with care", third bullet** (also `heldout/README.md` and `hypothesis-tests.md`).
    Old: "Four of the twelve predictions are the plan's 'main' ratios". New: "Five of the twelve are
    the plan's main predictions (four ratios and 15e)".
12. **6.11.** Add: "Nemotron's error rate on the held-out terms is 6.22% against 4.87% on the four
    terms; without Nemotron the raw overlap ratio is 9.56x held out against 9.80x."

Site page (`tools/site_page/audio.html`), for whoever edits it later; I changed nothing:

- "Each range is a 95% range from drawing the recordings again at random, many times." The ranges
  shown on the ratios are from clustered standard errors, not resampling.
- "Fast and slow speech are the fastest and slowest tenth of each data set." The full run cuts within
  each recording (`voice.py`, z-score beyond 1.28). The hypothesis 15 plan has the same loose wording.
- "Each word of the human transcript, and each error, was then placed in the second it was spoken
  in." A left-out word's second is estimated.
- "Noise looks worse than it is" and "Background noise matters much less than it first appears": see
  correction 5.
- The lede's 7% and 20% are all four data sets pooled; fine, but different from the record's 6% and
  26%.

### Could not check

- Whether pyannote's overlap, Brouhaha's SNR or the speaker changes are right on this audio. No label
  has been heard; the listening page's "no overlap here" box is not in the totals file.
- Whether the missing words in overlap can be heard, beyond Noah's 17 clips (totals only read).
- Whether the held-out terms' Nemotron transcripts had the 8 December repair.
- The bootstrap intervals of the adjusted rates (30.66-32.56 and so on): I did not rerun 300 refits on
  the D: tables. The point estimates and the ratios' intervals are refitted and match.
- The label runs themselves (pyannote, Brouhaha): not rerun; I read the code and used the saved
  tables.
- The forced aligner's accuracy for Qwen3's and Nemotron's word times in overlap. Check 2 in (b)
  leans on those times for two of four engines; check 3 does not lean on the erring engine's time.

---

# Report 2 and 3: sound-alikes, and the record against the engines

*Unchanged from `findings/overnight-audit/parts/02-03-soundalikes-record.md`, with headings moved down one level.*

## Items 2 and 3: sound-alike words, and the record against the engines

Audited 10-11 December 2026. Scripts: `tools/audit_overnight_record_vs_engines.py` (reads the
CSVs under `findings/`) and `tools/audit_overnight_combine_today.py` (applies the frozen rules to
today's saved line-ups; writes only here). Tables: `findings/overnight-audit/02-*.csv` and
`03-*.csv`. No GPU, no paid call, no judge run, nothing existing edited.

### Summary

- **Every figure matches its CSV.** 4.8 against 11.6, 4.7% against 6.2%, and every hypothesis 8,
  9, 9b and 14 figure recompute exactly. **None of them is in `paper.md`, `paper-claude.md`,
  `outline.md` or a figure caption, and none is on a site page.** They live in
  `hypothesis-tests.md`, the two technical records, three findings READMEs, the notebooks and one
  line of `site-decisions.md`. So nothing in the paper changes; the wording below is for the
  technical record and for anything Noah adds to the paper.
- **4.8 against 11.6 holds on the Supreme Court, with changed wording.** It is a language model's
  reading of text (Qwen 3.8), not a count by a person. 11.6 is the mean of four engines' rates and
  Parakeet alone (21.4) lifts it; the other three are 6.9 to 9.1. About 30 of the record's 79
  "wrong picks" are accepted spellings ("adviser" / "advisor"), not wrong words. With those out the
  record is lower still (3.1 against 10.1).
- **4.7% is not an error rate.** It is the share of the record's 19,744 *presumed* one-word
  differences that a spelling rule labels "not a word" or "one letter off". No document calls it
  the record's error rate, but `site-decisions.md` and the technical record word it loosely. And
  "the record has fewer slips than the engines" is Parakeet's doing: against the other three
  engines pooled it is 4.7% against 4.8%, a tie.
- **Hypothesis 9's "not supported on the Supreme Court" is stale.** It failed because of three
  confirm-half arguments where Nemotron's transcript had holes. Those holes were left by the
  project's own splice gap and were repaired on 8 December. On today's line-ups the same frozen
  line passes (off by 0.56 against the average's 0.83, p 0.0001). This is a recount after the
  fact, not the planned test.
- **"The court record beat the engines" appears nowhere in those words.** The nearest is "more
  than twice as reliably" for sound-alikes. The evidence supports one narrow thing on one data set
  and the opposite on two others. Hypothesis 8 never compares anything with the record: the
  record is the yardstick, so "fewer errors" means "closer to the record".

---

### Item 2. Hypothesis 4, sound-alike words: "record 4.8, average engine 11.6 per 100,000 words"

#### 1. Where it is claimed

- `hypothesis-tests.md` line 570 (results table): "wrong picks per 100,000 words: record 4.8,
  average engine 11.6; 2.4 times [1.9, 3.1]", p 0.0001, Holm 0.0003, "**Supported**". Lines
  574-580 give the controls, the two side checks and the replications. Plan: lines 367-420.
  What the explore half changed: lines 536-548.
- `technical-record-internal.md` section 3.3, row H4 (line 202), the same figures; section 2
  table (line 140): "1 of 6 supported (H4, Supreme Court only; reverses on two replications)";
  section 3.2 RQ6 (line 189); section 9 items 6 and 8. `technical-record.md` has the same rows.
- `findings/human-value/README.md`: "the court reporter's record picks the right sound-alike word
  more than twice as reliably as the average engine". `notebooks/human-value-4-sound-alikes.ipynb`
  has the same sentence.
- **Paper drafts: not there.** `paper.md`, `paper-claude.md` and `outline.md` do not mention
  sound-alikes, 4.8 or 11.6.
- **Site: not there.** Only `site/data.html` lists the files (`human-value/result-h4.csv` and so
  on). No page states the figure. `tools/site_stats.py` does not compute it.

#### 2. The numerator: what was counted, and by what

Three steps, two of them rules and one a language model.

1. **Finding the spots: a Python rule.** `tools/human_value.py`, function `one()` (lines 274-303).
   A spot is a place where the record and at least one engine differ by exactly one word (a
   one-for-one swap in that engine's line-up against the record) and the two words sound alike.
2. **"Sound alike": a pronunciation dictionary, by rule.** `human_value.says()` and
   `sound_alike()` (lines 100-114). Two different words of two or more letters whose **first**
   pronunciation in the CMU Pronouncing Dictionary (the `cmudict` package) is the same, stress
   marks removed. No fixed list, no judge, no person. Because it is the dictionary's say-so, it
   also catches one word in two spellings ("til" / "till", "adviser" / "advisor", "dyke" / "dike").
3. **Who was wrong: a language model reading text.** `tools/human_value_judge.py`. Qwen 3.8
   (`qwen3.8:27b` through Ollama, thinking off, on the laptop, 1 Dec 2026 12:56 to 14:22, 1,255
   answers). It sees about 45 seconds of **one engine's** words either side, the record's own line
   (8 words either side) with the word blanked, every other use of either word shown as `[?]`,
   and the two words as A and B in a random order. It does not see which transcript wrote which.
   It answers A, B, `same_word` or `cannot_tell`. Median prompt 570 tokens.
4. **Turning answers into wrong picks: a rule.** `human_value_tests.h4_wrong()`. If the judge
   picked the other word, the record gets one wrong pick, and so does every engine that wrote the
   record's word there. If the judge picked the record's word, every engine that wrote the other
   word gets one. `same_word` and `cannot_tell` count for nobody.

**So an error is not charged to the record because the engines agree against it.** That is the
rule in hypotheses 2, 5, 6 and 7, not here. Here one engine disagreeing is enough to make a spot,
and the judge decides. **Noah did not check any of these answers, and nobody listened.** The
only check on the judge is its 200 controls (below).

Counts behind the Supreme Court figures (`02-soundalike-recomputed.csv`):

| | Wrong picks | Per 100,000 record words |
|---|---|---|
| The record | 79 | 4.85 |
| Nemotron | 112 | 6.87 |
| Qwen3 | 145 | 8.90 |
| Whisper | 149 | 9.14 |
| Parakeet | 349 | 21.42 |
| Mean of the four engines | | **11.58** |

The judge's answers on the Supreme Court's 604 spots: the record's word 453, the other word 79,
same word 12, cannot tell 59.

#### 3. The denominator

- **The whole confirm half, no sample.** 361 recordings: Supreme Court 128 (1,629,552 record
  words), CORAAL 134 (834,588), EdAcc 38 (162,010), Earnings-22 61 (481,445). The halves were
  drawn at random within each part of each data set, seed 1201 (`halves.csv`).
- Every spot found was judged, except spots flagged as a name. Supreme Court: 1,519 found, 915
  left out as names, 604 judged. CORAAL 619 / 252 / 367. Earnings-22 368 / 194 / 174. EdAcc
  110 / 0 / 110.
- **Pooled, not a mean of recordings.** Each rate is all wrong picks over all record words
  (`human_value_tests.paired()`, `pooled = counts.sum() / w.sum()`). "Average engine" is the
  plain **mean of the four engines' pooled rates**, not a sum (the sum is 46.3) and not weighted.
  The p-value is from something else: the mean of per-recording differences (11.28 against 4.40),
  10,000 sign flips. The range on the ratio resamples recordings.
- For comparison: the median recording has 0 for the record and 7.6 for the average engine. 80 of
  the 128 arguments have no record wrong pick. The record is lower in 91 arguments, higher in 14.

#### 4. Whether code backs it

**Matches.** `human_value_tests.h4("confirm")` run again gives record 4.8480, average engine
11.5829, ratio 2.389, p 0.0001, the same as `result-h4.csv` to every digit, on all four data
sets. The side checks match too: each pair once per recording 3.87 against 7.47; without
"counsel" / "council" 4.79 against 8.93. Controls: 175 right, 8 wrong, 10 same word, 7 cannot
tell, so 95.6% of the 183 decided (Supreme Court 97 of 101; CORAAL 38 of 40; Earnings-22 26 of
27; EdAcc 14 of 15).

**Not stale.** On today's line-ups (after the 8 Dec repair of Nemotron) the 604 spots are the
same 604, two engine cells changed, and no rate moved (`02-soundalike-today.csv`).

#### 5. What the audit found beyond the match

**(a) Parakeet carries a large part of 11.6.** 130 of Parakeet's 349 wrong picks are "council"
for "counsel". Without Parakeet in the average the engines are 8.3 and the ratio 1.7 (range 1.3
to 2.3), p 0.0002. Each engine taken alone is still above the record (my own sign-flip tests, not
planned: Nemotron 1.42 times, p 0.006; Qwen3 1.84, p 0.006; Whisper 1.89, p 0.0002; Parakeet
4.42, p 0.0001). So the direction does not depend on Parakeet. The size does.

**(b) About 30 of the record's 79 wrong picks are spelling variants, not wrong words.** The
judge was told to answer `same_word` for these and often picked a side instead: "adviser" /
"advisor" and plurals (9), "combatting" / "combating" (3), "flier" / "flyer" (3), "forgo" /
"forego" (3), "empaneled" / "impaneled" (2), "benefitted" / "benefited" (2), "moneys" / "monies"
(2), and singles. `hypothesis-tests.md` line 579 says this happened but not how much. With a
hand list of 40 variant pairs left out for both sides (my list, in the script, checked by nobody
else): **record 3.1, average engine 10.1, ratio 3.3 (2.4 to 4.9)**. So the published figure
understates the record on the Supreme Court. (`02-soundalike-sensitivity.csv`)

**(c) The name filter only ever looks at the record's word.** The plan says names, "a
capitalised word mid-sentence", are left out. The code (`human_value.capital()`, used at line 299)
tests both raw words, but every engine word in the line-up starts with a space, so the test
never fires for an engine. In the file all 2,616 engine words start with a space and none is
flagged. Two effects. Spots are dropped whenever the record's word has a capital, including at
the start of a sentence ("Counsel," against "Council," 56 times, which would mostly have been
engine errors). And 242 spots are kept where only the engine wrote a capital ("counsel." against
"Council." 137 times). Leaving those 242 out: 4.7 against 9.1, ratio 1.9, p 0.0001. EdAcc's
record is all capitals, so nothing there is ever a name. This does not overturn the result. It
is a difference between the plan and the code that the record does not mention.

**(d) Both corrections together:** record 2.9, average engine 7.7, ratio 2.6 (1.9 to 3.9), p
0.0001; without Parakeet 2.9 against 6.3, ratio 2.1. The claim "the record is lower" survives
every version I tried. The numbers 4.8 and 11.6 are one reasonable version among several.

**(e) The judge's own mistakes.** It picks the wrong word in about 4.4% of decided controls. If
that holds for the disputed spots, about 18 of the record's 79 Supreme Court wrong picks are the
judge's errors and the true count is nearer 61. On the other data sets the correction is under 2.
This also points toward the record on the Supreme Court. It is rough: the controls are places
where every transcript agreed, which are easier than disputed ones.

**(f) The judge is from the same maker's family as one engine** (Qwen 3.8 judging Qwen3-ASR,
among others). On the Supreme Court the judge sided with the word Nemotron wrote in 77% of the
spots where Nemotron took a side, Qwen3 70%, Whisper 69%, Parakeet 29%. Qwen3 is not favoured
over Nemotron here. I did not test it further; the project's own plan 2 (7 Dec) covers the
severity judge, not this one.

#### 6. Why it reverses off the Supreme Court

Published (all match): CORAAL record 16.4 against engines 10.6 (ratio 0.65, range 0.51 to 0.82);
Earnings-22 15.4 against 9.4 (0.61, 0.44 to 0.89); EdAcc 17.3 against 21.8 (a tie, 0.66 to 2.29).

Per engine, per 100,000 words:

| Data set | Record | Nemotron | Qwen3 | Whisper | Parakeet | Others |
|---|---|---|---|---|---|---|
| Supreme Court | 4.8 | 6.9 | 8.9 | 9.1 | 21.4 | |
| CORAAL | 16.4 | 10.2 | 9.8 | 7.4 | 15.0 | |
| Earnings-22 | 15.4 | 6.4 | 8.1 | 8.7 | 14.3 | |
| EdAcc | 17.3 | 11.1 | 21.6 | 29.6 | 30.9 | Canary 19.8, Granite 17.9 |

What the data show, most likely reason first:

1. **The typed records really do have more wrong sound-alikes.** The record's rate is three
   times higher off the Supreme Court (15 to 17 against 4.8), while the engines' rates are about
   the same everywhere except EdAcc (9 to 11). The pairs are ordinary typing confusions: on CORAAL
   "to" / "too" 21 times, "no" / "know" 13, "breaks" / "brakes" 6, "passed" / "past" 6; on
   Earnings-22 "principle" / "principal" 11, "defer" / "differ" 5, "lead" / "led" 3. At these
   spots the engines mostly agree with each other against the record: on CORAAL all four engines
   wrote the other word in 42 of the 137, on Earnings-22 in 38 of 74; on the Supreme Court in 25
   of 79. So the reversal is mostly the reference transcripts being typed by people who are not
   court reporters and not proofread to the Court's standard. **[my reading]** A stenographer
   writes "to" and "too" with different strokes on purpose and the Court's transcript is
   proofread; a typist types what comes. The data fit that. They do not prove it.
2. **Spelling variants inflate the record's count, most on CORAAL.** 122 of CORAAL's 367 spots
   are on a variant pair, 80 of them "til" / "till". The judge called "til" / "till" the same word
   46 times, picked a side 26 times and could not tell 8 times. "dyke" / "dike" is charged to the record 17 times, in four
   interviews from one town (Princeville, where a dike is the subject). With my variant list out,
   CORAAL is 11.7 against 8.7 (ratio 0.74, range 0.57 to 0.96): **still reversed, but smaller.**
   Earnings-22 barely moves: 13.9 against 8.3.
3. **The judge reads standard written English.** It is told the CORAAL speaker speaks African
   American English, but a pick such as "passed" over "past" can follow the grammar of the
   standard variety. I could not measure how much of the CORAAL count this is.
4. **EdAcc is too small to say.** 110 spots, 28 record wrong picks, range 0.66 to 2.29.

So the hypothesis-tests wording, "a finding about the Court's reporters on legal speech, not about
human transcribers in general", is right, and if anything too soft: on two of three other data
sets the human transcript does worse than the engines by this measure.

#### 7. Is it a fair comparison?

Fairer than the other record-against-engine tests, with two real limits.

- **The detection rule is nearly even.** A wrong sound-alike by the record is found when at least
  one of four engines wrote the other word. A wrong one by an engine is found when the record
  wrote the other word, or when another engine did. What is missed, for everyone alike: places
  where the record and every engine wrote the same wrong word. The record gets four chances to be
  caught and each engine about four too (the record plus three engines). This is not the "only
  when the engines agree against it" problem of hypotheses 2, 5 and 6.
- **Limit 1: the referee is a language model reading text.** It leans to the common word and the
  common spelling, as the engines do. The plan says so (lines 414-416). On the Supreme Court this
  works against the record, so the result is the safer for it. Off the Supreme Court it works
  against the record too, which is part of why the reversal should be stated with less confidence
  than the Supreme Court result.
- **Limit 2: "the audio holds no information" is the dictionary's claim.** The pairs are alike in
  the dictionary's first pronunciation. Some are not alike in every accent or in careful speech
  ("defer" / "differ", "aired" / "erred"). For those, listening could settle what the text judge
  guessed.
- **The record's spelling and the judge's context.** The judge sees the record's own line around
  the blank. That line is the same whichever word is right, so it does not favour a side.

#### 8. Verdict

**Holds with a changed wording.** Not in the paper now. If it goes in, or for the technical
record:

> On the 128 confirm-half Supreme Court arguments, where the record and an engine wrote
> different words that sound the same ("counsel" / "council"), a language model reading the
> passage picked the record's word far more often. Counted that way the record made 4.8 wrong
> picks per 100,000 words and the four engines 6.9 to 21.4 (mean 11.6; Parakeet is the 21.4).
> Nobody listened, and nobody checked the model's answers beyond 200 known-answer controls (96%
> right). It did not hold on the typed transcripts: on CORAAL and Earnings-22 the human
> transcript made more wrong picks than the engines (16.4 against 10.6; 15.4 against 9.4).

Do not write "the record picks the right word more than twice as reliably": "reliably" suggests a
measured accuracy, and the ratio is 1.7 without Parakeet and 3.3 without spelling variants.

---

### Item 3a. Hypothesis 2: "slip share 4.7% vs 6.2%"

#### 1. Where it is claimed

- `hypothesis-tests.md` lines 159-164 (the 30 Nov correction): "Rerun: Supreme Court 4.7% vs 6.2%
  (Holm p 1.00), CORAAL 4.8% vs 3.5% (0.0004), EdAcc 5.1% vs 4.4% (0.07), Earnings-22 5.3% vs
  7.7% (1.00)."
- `findings/error-kinds/README.md`, the table "Corrected slip results (record vs engines, share of
  each side's spots)".
- `technical-record-internal.md` and `technical-record.md`, section 3.3, row H2: "slip share
  record vs engines SC 4.7% vs 6.2% (Holm p 1.00)".
- `site-decisions.md` line 1300 (6 Dec): "the record has fewer slip-like errors than the engines,
  4.7% against 6.2%".
- **Not in `paper.md`, `paper-claude.md`, `outline.md`, any figure caption, or any site page.**

#### 2. The numerator

**A Python rule only; no judge, no person.** `tools/error_kinds.py`. A "slip" is a spot labelled
`not_a_word` (the lone word is not a known word, the majority's word is, and they are spelled
within 2 letters) or `one_letter` (both real words, one letter apart, not sounding alike). A
known word is in Plover's dictionary or was written by two or more transcripts three or more
times. Until 30 Nov "one steno key off" also counted; Noah took it out, after the results were
seen, and the notes say so.

Supreme Court: the record has 309 + 617 = **926** slips; the four engines together 1,311 + 2,009
= **3,320**.

#### 3. The denominator

**Each side's presumed one-word errors, not its words.** The spots come from the meaning study
(`findings/error-meaning/flagged.csv.gz`, rows with `any_reason` False), over **all 258 Supreme
Court arguments**, not a sample and not the halves:

- A **record spot** is a place where more than half of the engines make the same one-word change
  against the record. 19,744 on the Supreme Court.
- An **engine spot** is a place where one engine makes a one-word change and more than half of
  the others wrote the record. 53,798 on the Supreme Court, the four engines' spots added
  together (Parakeet 18,203, Whisper 13,154, Qwen3 12,054, Nemotron 10,387).

So 4.7% = 926 / 19,744 and 6.2% = 3,320 / 53,798. Both are **pooled** over spots. The engines'
6.2% is weighted by how many spots each engine has, so Parakeet is a third of it. Nobody decided
that any spot was really an error: the side that stands alone is presumed wrong. Noah's listening
found the record right in 7 and wrong in 34 of the record spots he settled, from strata drawn to
find record errors.

#### 4. Whether code backs it

**Matches.** From `counts.csv`: record 4.690%, engines 6.171%; `tests.csv` has the same and the
range -1.5 points (-2.0 to -0.9). The spot counts equal the cleaned rows of `flagged.csv.gz`
(19,744 and 53,798). I did not rerun the 10,000 shuffles; the p-values are read from `tests.csv`.

Per engine, share of its own spots (`03-slip-share-recomputed.csv`; matches
`error-kinds-by-engine/counts.csv`):

| Data set | Record | Engines pooled | Parakeet | Qwen3 | Nemotron | Whisper | Engines without Parakeet |
|---|---|---|---|---|---|---|---|
| Supreme Court | 4.7% | 6.2% | 8.8% | 5.7% | 4.8% | 4.0% | **4.8%** |
| CORAAL | 4.8% | 3.5% | 5.4% | 2.7% | 2.8% | 2.8% | 2.8% |
| EdAcc | 5.1% | 4.4% | 7.5% | 3.9% | 3.2% | 4.4% | 3.8% (Canary 3.6%, Granite 4.2%) |
| Earnings-22 | 5.3% | 7.7% | 10.5% | 7.0% | 6.4% | 5.4% | 6.2% |

The mean of the four engines' own shares on the Supreme Court is 5.8%, not 6.2%.

#### 5. What the audit found

- **"The record has fewer slips than the engines" is Parakeet.** The record's 4.7% is above
  Whisper's 4.0%, level with Nemotron's 4.8% and below Qwen3's 5.7%. Against the three
  language-model engines pooled it is 4.7% against 4.8%.
- **It is a share, and the picture by count is different.** Per 100,000 record words the record
  has 28 slip-labelled spots; Parakeet 49, Qwen3 21, Whisper 16, Nemotron 15 (mean 25). So by
  count the record has more than three of the four engines. Neither is a fair count, because a
  record spot needs most engines to agree against it and an engine spot needs most of the others
  to back the record. That is why the test used shares. But it means "fewer slips" cannot be said
  without "as a share of its differences".
- **Some of the record's slips are the record being right.** The README names "Huston" (a name)
  and "benefitted" (a correct spelling) among the record's top non-words.
- The planned prediction was that the record has *more* slips. It failed (p 1.00). "The record
  has fewer" is the direction seen afterwards, with a range that excludes zero (-2.0 to -0.9), not
  a tested claim.
- **Possibly a little stale.** The spots are from 22 Nov, before Nemotron's repair. Nemotron's
  own share could move slightly. Not rechecked (the rerun writes over existing files).

#### 6. Does anything present 4.7% as the court record's error rate?

**No document says so outright. Two let a reader take it that way.**

- `site-decisions.md` line 1300: "hypothesis 2: the record has fewer slip-like errors than the
  engines, 4.7% against 6.2%". Read cold, that is two error rates. It should say "a smaller share
  of the record's differences are slip-like".
- Technical records, section 3.3, row H2: "slip share record vs engines SC 4.7% vs 6.2%". "Slip
  share" is not defined in the row, and the sentence before it says "the record has *fewer* slips
  than the engines".
- `hypothesis-tests.md` line 162 and `findings/error-kinds/README.md` are safe: the README's
  table heading says "share of each side's spots".
- `paper.md`, `paper-claude.md`, `outline.md`, the five figures' captions and the site pages do
  not carry the figure at all.

One related sentence is live on the site and is contradicted by this same table.
`site/index.html` (and `tools/site_page/front.html`), under the headline "People slip. Machines
smooth.": "A person makes typos. An algorithm doesn't, but it smooths". By hypothesis 2's own
counts the engines' lone words are non-words more often than the record's (Supreme Court 2.4% of
engine spots against 1.6% of record spots; 1,311 against 309). Noah reopened that headline on 6
Dec for this reason; it is still up.

#### 7. Verdict

**Holds as a number; the sentence around it changes.** Wording:

> Of the places where the Supreme Court record stands alone against most engines on one word,
> 4.7% look like a slip by a spelling rule (a non-word, or one letter off). Of the places where
> one engine stands alone, 6.2% do; by engine, Parakeet 8.8%, Qwen3 5.7%, Nemotron 4.8%, Whisper
> 4.0%. These are shares of presumed errors, not error rates, and nobody listened. The prediction
> that the record would have the larger share failed.

---

### Item 3b. Hypotheses 8, 9, 9b and 14: several engines combined, scored against the record

#### 1. Where it is claimed

- `hypothesis-tests.md` lines 846-900 (confirm half), 998-1026 (October Term 2018), 1162-1194
  (hypothesis 14 on October Term 2016).
- Technical records: section 2 table ("Combining engines (H8) | 6.7% fewer errors than the best
  engine; 7.1% on a fresh term"), section 3.2 RQ4 ("Do several models together hear better than
  one? Yes, a little: a frozen trust table beat the best engine by 6.7% fewer errors ...",
  status "**Confirmed** [Tested]"), section 3.3 rows H8, H9, H9b, H14, section 6.5 "Combining
  engines", section 9 item 10 ("combining engines helps a little (5-10%)").
- `findings/combine/README.md`.
- **Not in `paper.md`, `paper-claude.md`, `outline.md` or any site page.** The paper does not
  mention combining engines.

#### 2. The claim, the numerator and the denominator

- **Hypothesis 8.** A small "trust table" says whose word to take for each pattern of agreement
  among the four engines. Claim: the combined transcript has a lower error rate than Qwen3 alone.
  **Numerator:** wrong, left-out and added words against the record, by the benchmark rule
  (`crowd.score_tokens`), a Python count. **Denominator:** record words. The headline rates are
  pooled over the recordings; the test is on per-recording differences (10,000 sign flips). No
  judge and no sample: every confirm-half recording.
- **Hypothesis 9.** A straight line predicts Qwen3's error rate in a hearing from the share of
  its words another engine disputes. Test: is the line's guess closer than the explore half's
  average? **9b**, added after 9 failed: the same with "at least two engines dispute".
- **Hypothesis 14.** A learned model (a random forest with 24 features) in place of the table.
  Claim: fewer errors than the table, and at least 2% fewer to be worth it.

#### 3. What was used to fit and what to test

| | Fitted on | Tested on, once | Also reported |
|---|---|---|---|
| H8 trust table | Supreme Court explore half, 130 arguments | confirm half, 128 arguments (2 Dec) | October Term 2018, 71 arguments, transcribed after the table was committed (4 Dec); October Term 2016, 64, as a description |
| H9 line | explore half | confirm half; October Term 2018 | |
| H9b line | explore half, chosen after H9 failed | October Term 2018 only | confirm half, as exploration |
| H14 forest | explore half, 5-fold cross-validation by whole arguments | October Term 2016, 64 arguments | confirm half and October Term 2018 as "already seen" |

Two cautions the documents carry in one place and drop in another. The confirm half was "held
back, not unseen": it had been opened on 1 Dec for hypotheses 4 to 7. And October Term 2016 was
"fresh for this question, not untouched": it had been used on 26 Nov for another question.

#### 4. Whether code backs it

**Matches, every figure** (`03-combine-recomputed.csv`, `03-h9-recomputed.csv`):

| Set | Qwen3 alone | Trust table | Fewer errors | Better in |
|---|---|---|---|---|
| Confirm half, Supreme Court | 4.18 | 3.90 | 6.7% | 128 of 128 |
| October Term 2018 | 4.07 | 3.78 | 7.1% | 71 of 71 |
| October Term 2016 | 4.34 | 4.12 | 5.0% | 64 of 64 |
| Confirm half, CORAAL | 12.50 | 11.46 | 8.4% | 132 of 134 |
| Confirm half, Earnings-22 | 11.19 | 10.10 | 9.7% | 56 of 61 |
| Confirm half, EdAcc | 11.05 | 10.75 | 2.7% | 34 of 38 |

Plain vote 3.99, ceiling 2.67 on the confirm half: match. Hypothesis 14 on October Term 2016:
forest 4.06 against table 4.12, 1.4% fewer, better in 52 and worse in 9: match. Hypothesis 9 on
the confirm half: average off by 0.83, line off by 0.86, p 0.58 (mine 0.584); October Term 2018
0.64 against 0.76, p 0.85. Hypothesis 9b on October Term 2018: 0.64 against 0.38, p 0.0002, rank
correlation 0.71. All match.

#### 5. What the audit found

**(a) Hypothesis 9's failure on the Supreme Court is stale.** The notes put the failure down to
three confirm-half arguments (20-1143, 21-439, 10-76) where "Nemotron left out 1,300 to 2,200
words", called "a known failure of Nemotron on long pieces". Those three are in the 8 December
splice log (`findings/integrity/splice-log-nemotron-2026-12-08.csv`): 1,997, 1,912 and 1,283
words were spliced back in. The integrity README says why they were missing: the first repair
(16 Nov) redid only the first minute of a hole several minutes long. That is the project's
pipeline, not the engine. Nemotron's error rate on the three is now 3.0%, 3.4% and 4.7%.

I applied the frozen table and the frozen lines to today's saved line-ups, calling
`combine.measure()` and writing nothing of the project's (`03-combine-today-summary.csv`):

| Supreme Court confirm half | As published (2 Dec) | Today's line-ups |
|---|---|---|
| H8: Qwen3 alone / table / fewer errors | 4.18 / 3.90 / 6.7% | 4.18 / 3.90 / 6.7% |
| H9 as planned: average off by / line off by | 0.83 / 0.86 | 0.83 / **0.56** |
| H9 as planned: p | 0.58 | **0.0001** |
| H9 as planned: rank correlation | 0.62 | 0.78 |
| H9b: average / line | 0.83 / 0.50 | 0.83 / 0.50 |
| Highest share of slots disputed in an argument | 24% | 13% |

Thirteen of the 128 arguments moved; hypothesis 8 did not. **Hypothesis 9 as planned now holds
on the confirm half.** This is a recount after the result was seen, on line-ups that did not
exist on 2 Dec, so it is not the planned test and cannot replace it. But "not supported on the
Supreme Court (twice)" should no longer be stated without it, and "a known failure of Nemotron"
should say whose failure it was.

The second failure, on October Term 2018 (p 0.85), has the same explanation in the notes
(17-1594: Nemotron at 13.9% errors). That term's Nemotron run was never passed through the
repair, so it probably has the same kind of hole. I could not check without a paid Nemotron run.
If so, hypothesis 9b's one supporting test is a comparison against a line that was handicapped
by an unrepaired transcript.

**(b) The circularity.** The table is taught by the record (for each pattern, which group
"matched the record" most often on the explore half) and is then marked by the record. So "6.7%
fewer errors" means "6.7% closer to the record". Where most engines agree against the record,
the judge thinks the record is the one at fault about half the time (hypothesis 7: 54% as
answered on 400 spots; 53% after correcting for the judge against Noah's 49 settled listening
spots, range 20% to 72%; recomputed, matches). The table's biggest rule (pattern "ABBB": follow
the other three against Qwen3) is right by the record in 54% of 2,986 slots and Qwen3 in 20%; in
the other 26% neither matches. Part of the gain is words Qwen3 left out and others wrote
(left-out words fall from 2.27 to 2.12 per 100), which is partly the record's style on repeats
and false starts. The plan says all this under "Limits known in advance". What it means for
wording: the result is about agreement with the record, on the benchmark rule, in lower case
with no punctuation. It is not shown that the combined transcript is closer to what was said.

**(c) Nothing says the combination beats the record, and nothing could.** The record is the
yardstick; its own error rate by this measure is zero by construction. I found no sentence in the
paper, the technical records, `hypothesis-tests.md`, the READMEs or the site that says or
implies the combination is better than the record.

**(d) "The court record beat the engines."** Those words, and "the record beat" or "outperformed",
appear in no file I searched (the paper drafts, the outline, the technical records,
`hypothesis-tests.md`, the findings READMEs, the notebooks, `site-decisions.md`,
`WHERE-I-LEFT-OFF.md`, the site pages). The nearest:

- `findings/human-value/README.md` and the hypothesis 4 notebook: "the court reporter's record
  picks the right sound-alike word more than twice as reliably as the average engine". Too
  strong: see item 2.
- Technical records, section 9 item 6: 'most "human beats machine" hypotheses failed: H1, H2, H3,
  H5, H6'. This is a label for the hypotheses, in quotation marks, and says they failed. Fine.
- `paper.md` line 27 (abstract): "where the record alone disagrees with the engines, it is often
  the record that is wrong", and section 3.4. This goes the other way and is sourced to
  hypothesis 7 and the listening. Its 53% (20 to 72%) recomputes. One nit: 53% is the *corrected*
  figure; "the judge calls it the record's error" is 54% as answered. And "the record alone
  differs from the engines" means more than half of the engines wrote the same other word, not
  all of them.

**What the evidence supports instead.** Of the six tests that set the record against the
engines (H1 to H6), one came out for the record: wrong sound-alike words on Supreme Court
argument, as read by a language model. Three came out the other way on the Supreme Court (H2 on
slips and likely words, H5 on long runs, H6 on evenness across speakers), and H1 and H3 could not
tell. On CORAAL and Earnings-22 the human transcript did worse than the engines on sound-alikes.
None of these measures the record's accuracy, because the record's errors are only seen through
the engines (H2, H5, H6) or through a language model's reading (H4). A fair sentence: "On one
narrow kind of error, on one data set, the court reporters' transcript did better than every
engine; the other comparisons did not favour it or could not tell."

**(e) Smaller points.**

- Technical record section 3.2, RQ4: "Do several models together hear better than one? Yes, a
  little", status "Confirmed". "Hear better" is more than was measured; see the correction below.
- Hypothesis 14's verdict, "works, not worth it", is honestly stated everywhere I looked.
- Hypothesis 9b is labelled as chosen after 9 failed and proposed by Claude wherever it appears.
- The plain vote beat the table on EdAcc and Earnings-22. The technical record's row H8 does not
  say so; section 6.5 gives the numbers.

#### 6. Verdict

- **H8: holds with a changed wording.** "A rule learned from the record, applied to four engines'
  words, came 6.7% closer to the record than the best single engine on held-out arguments (4.18
  to 3.90 errors per 100 words), and 7.1% closer on a term transcribed afterwards. It was not
  checked by ear, and where engines agree against the record the record is itself often wrong."
- **H9: changes.** Keep the planned result (p 0.58) and add the recount: on the transcripts as
  repaired on 8 Dec the same line is off by 0.56 against 0.83.
- **H9b and H14: hold as stated**, with the caution in (a) for 9b.
- **Not in the paper; nothing to cut.**

---

### Corrections to the technical record

Both `technical-record-internal.md` and `technical-record.md` carry these rows.

1. **Section 3.3, row H2.**
   Old: "On the Supreme Court the record has *fewer* slips than the engines and its lone words are
   *more* often the likely word. After the 30 Nov correction (steno one-key errors no longer
   counted as slips): slip share record vs engines SC 4.7% vs 6.2% (Holm p 1.00), ..."
   New: "On the Supreme Court a *smaller share* of the record's presumed one-word errors are
   slip-like than of the engines', and its lone words are *more* often the likely word. After the
   30 Nov correction: slips as a share of each side's spots (926 of 19,744 record spots; 3,320 of
   53,798 engine spots), SC 4.7% vs 6.2% (Holm p 1.00 for the predicted direction; difference
   -1.5 points [-2.0, -0.9]). By engine: Parakeet 8.8%, Qwen3 5.7%, Nemotron 4.8%, Whisper 4.0%;
   without Parakeet the engines are 4.8%, a tie with the record. A share of presumed errors by a
   spelling rule, not an error rate. ..."

2. **Section 3.3, row H4.**
   Old: "Wrong picks per 100,000 words: record **4.8**, average engine **11.6**, ratio 2.4 [1.9,
   3.1], p = 0.0001, Holm (3 tests) 0.0003. Judge passed its controls (175 of 183 decided, 95.6%).
   Holds counting each pair once per recording (3.9 vs 7.5) and without "counsel/council" (4.8 vs
   8.9)."
   New: add after it: "Who was wrong at each spot is the Qwen 3.8 judge's reading of the text;
   nobody listened or checked its answers. Rates are pooled over the 128 confirm-half arguments;
   11.6 is the mean of four engines' rates (Nemotron 6.9, Qwen3 8.9, Whisper 9.1, Parakeet 21.4;
   8.3 without Parakeet). About 30 of the record's 79 wrong picks are accepted spelling variants
   the judge should have called the same word; without variant pairs 3.1 vs 10.1 (audit, 11 Dec,
   hand list). The name filter tested only the record's word, because engine words carry a
   leading space (audit, 11 Dec); with it applied to both, 4.7 vs 9.1."
   And the replications: "CORAAL 16.4 vs 10.6" should add "(11.7 vs 8.7 without spelling variants,
   80 of its spots being 'til' / 'till')".

3. **Section 3.3, row H9.**
   Old: "Failure explained post hoc by Nemotron breakdowns counting as disputes." Verdict: "**Not
   supported on SC** (twice); supported on the three others".
   New: "Failure explained post hoc by holes in Nemotron's transcript counting as disputes. On the
   confirm half the three arguments concerned (20-1143, 21-439, 10-76) had holes left by the
   project's own 16 Nov splice, repaired on 8 Dec. On the repaired line-ups the same frozen line
   is off by 0.56 against the average's 0.83 (p 0.0001, rank correlation 0.78): a recount after
   the fact, not the planned test (audit, 11 Dec, `findings/overnight-audit/03-combine-today-summary.csv`).
   October Term 2018's Nemotron run was never repaired and was not rechecked." Verdict: "**Not
   supported on SC as tested** (twice); holds on the confirm half once Nemotron's holes are
   repaired (recount); supported on the three others".

4. **Section 3.3, row H9b.** Add: "The comparison line (H9 as planned) was run on an unrepaired
   Nemotron transcript for this term."

5. **Section 3.2, RQ4.**
   Old: "Do several models together hear better than one? | Yes, a little: a frozen trust table
   beat the best engine by 6.7% fewer errors on the confirm half and 7.1% on OT2018 (H8)." Status
   "**Confirmed** [Tested]".
   New: "Yes, a little, measured as agreement with the record: a frozen trust table, learned from
   the record on the explore half, was 6.7% closer to the record than the best engine on the
   confirm half and 7.1% on OT2018 (H8). Not checked by ear; the record is itself wrong at many of
   the places where engines agree against it (H7)." Status "**Supported** [Tested], against the
   record only".

6. **Section 3.1, "Fresh terms".**
   Old: "October Terms 2016 (64 arguments) and 2018 (71 arguments) were kept out of the main
   line-up and used once each as untouched test sets".
   New: "... kept out of the main line-up. October Term 2018 was transcribed after the trust table
   was committed and was the fresh test for H8, H9 and H9b. October Term 2016 was the one test for
   H14; it had been transcribed on 24-27 Nov and used once before (26 Nov, the firm-or-date
   question), so it was fresh for that question, not untouched. Both were used again for
   hypothesis 15 (10 Dec)."

7. **Section 3.1, the caution paragraph.**
   Old: "A 'record error' is a spot where most engines agree against the record".
   New: add "(hypotheses 2, 5, 6 and 7). Hypothesis 4 is different: any one engine disagreeing
   makes a spot, and a language model decides who was wrong."

8. **Section 9, item 1.**
   Old: "where all engines agree against the record the record is wrong about half the time".
   New: "where more than half of the engines agree against the record on one word, a language
   model reading the text calls it the record's error about half the time (54% of 390 decided;
   53% corrected against 49 listened spots, range 20% to 72%)".

9. **Section 10, row 21 ("Analyses on older line-ups").**
   Old: "Nemotron figures there may differ slightly **[untested]**."
   New: "Tested on 11 Dec for human-value (H4: no change) and combine (H8: no change; H9 on the
   Supreme Court confirm half changes from p 0.58 to p 0.0001). Still untested: error-meaning,
   negation-errors, error-kinds, typos, semantic, smoothing."

Outside the technical record, for whoever edits them (I edited nothing):

- `hypothesis-tests.md` lines 876-886 and `findings/combine/README.md` "Limits": "These are a
  known failure of Nemotron on long pieces" should add that the holes were left by the 16 Nov
  splice and repaired on 8 Dec, with the recount.
- `hypothesis-tests.md` line 379 and `findings/human-value/README.md`: the name filter as coded
  (item 2, point c), and "more than twice as reliably".
- `site-decisions.md` line 1300: "fewer slip-like errors ... 4.7% against 6.2%" should read "a
  smaller share of its differences are slip-like".
- `site/index.html`: "A person makes typos. An algorithm doesn't" is contradicted by hypothesis
  2's counts.

### Could not check

- **The sound-alike judge's answers one by one.** I counted them; I did not read the 1,255
  reasons or re-judge anything. Whether a given pick is right is unchecked by any person.
- **My spelling-variant list** (40 pairs) is one agent's judgment. "forgo" / "forego" and "blond"
  / "blonde" could be argued either way.
- **The permutation p-values of hypothesis 2** (10,000 shuffles within recordings). Read from
  `tests.csv`, not rerun: the tool writes over its own results.
- **Hypothesis 2 on today's line-ups.** Its spots are from 22 Nov. Rerunning `error_meaning.py`
  and `error_kinds.py` would overwrite existing files, so I did not.
- **October Term 2018 with a repaired Nemotron.** Needs a paid run. So I cannot say whether
  hypothesis 9 would pass there too, or what that does to 9b.
- **Hypothesis 14's forest.** I recomputed its results from the per-recording CSVs. I did not
  rebuild the 34 MB model from the seed to confirm the hash.
- **How much of CORAAL's reversal is the judge preferring standard English grammar.** Not
  separable from the files.
- **The explore-half lines and tables on repaired line-ups.** Six explore-half Supreme Court
  arguments were also repaired on 8 Dec. The frozen table and lines were learned before that. I
  applied them as frozen and did not relearn them.

---

# Report 4 and 5: legal terms, word list, disagreement flag, speed, firms, reversals

*Unchanged from `findings/overnight-audit/parts/04-05-terms-negation.md`, with headings moved down one level.*

## Items 4 and 5: legal terms, the word list, the flag, speed, the firms, and the reversal counts

Audit of 10-11 December 2026. Script: `tools/audit_overnight_terms_negation.py` (reads only; writes
`findings/overnight-audit/04-*.csv` and `05-reversals-recount.csv`). No GPU, no network, no judge's
or Noah's individual answers printed. Both paper drafts have the same wording in every passage below
(`paper.md` line numbers are given; `paper-claude.md` is 11 lines earlier).

### Summary

- **Every figure in these items matches its CSV.** Nothing is stale: the reversal counts 126 / 92 /
  87 / 81 were counted after Nemotron's 8 December repair, so that `[CHECK]` can go.
- **One sentence in the paper is wrong: the speed sentence** (`paper.md` 499-501). "On calm words the
  effect was only 1.13 to 1.46 times" misreads two error rates (Qwen3's 1.13% and 1.46%) as ratios.
  The right figure is 1.1 to 1.5 times, by engine (Qwen3 1.29).
- **The legal-term odds ratio of 10.0 holds as an odds ratio, with three cautions.** In plain rates
  a legal term is wrong 16.5% of the time against 3.0% for an ordinary content word: 5.6 times as
  often, not 10. It is 4,516 words (0.14% of the record) from a 42-word list made from words the
  engines were already known to get wrong. And one engine, Parakeet, carries much of it (29% wrong;
  the other three 10% to 13%).
- **The firm sentence holds with changed wording**: "all the engines" is three engines, "words" is
  places, the two figures are October Terms 2016 and 2017 (64 and 61 arguments), and firm and date
  cannot be fully separated because the firm changed once.
- **The reversal counts hold with changed wording**: they are Sonnet's "opposite" label on spots a
  Python rule had already picked, not a count of every reversal, and 18% of them did not come from
  the negation rule. The paper's "counted again ... Sonnet found" should say so.
- Hypotheses 10 and 12 are **not in the paper**. Their figures match; nothing to cut.

---

### Item 4a. Hypothesis 11: legal terms, odds ratio 10.0

**1. Where claimed.**
- `paper.md` 485-492: "A logistic regression over every word of the 258 Supreme Court arguments, for
  the four engines, asked what makes a word likely to be missed [CHECK: same model as the midterm,
  with each argument allowed its own difficulty?]. The odds of a miss were 10.0 times higher for a
  legal term ..."
- Technical record 3.3 (H11 row): "legal term odds ratio 10.0 (7.9-12.6)"; 6.1 ("Where errors
  happen"): the same.
- `hypothesis-tests.md` 723-734 (plan), 904-929 (the correction: withdrawn as a prediction).
- `findings/error-model/four-engines-by-term/README.md` and `odds-ratios-all-four.csv`
  (`word_type=legal, 9.98, 7.933, 12.555`).
- Site: the Supreme Court page still shows October's three-engine figure (12.2), as that README says.

**2. Numerator: what is a "legal term", and what is "wrong".**
- A legal term is a record word whose scored form is in `crowd.LEGAL_TERMS` (`tools/crowd.py` line
  402), tested one word at a time by `word_table.word_type()`. The list has 44 words: Latin and law
  words (en, banc, certiorari, cert, amicus, amici, habeas, mens, rea, novo, curiam, res, judicata,
  voir, dire, sua, sponte, qui, tam, rem, personam, nunc, tunc, stare, decisis, vires, ex, parte,
  facto, prima, facie, mandamus, estoppel, laches, comity, tolled, tolling, vacatur, preemption) and
  five case names (printz, chevron, auer, cronic, schor).
- **The list was written after seeing errors.** Its own comment says "Legal terms and case names the
  models are known to mishear (see the review)". It was added on 12 October 2026 (commit 3113be7),
  from a review of October Term 2017. Four of the five case names (Printz, Chevron, Cronic, Schor)
  occur in that term's arguments, and Cronic occurs nowhere else. The plan and the README both say
  the list was made this way.
- A word is "wrong" for an engine when that engine did not write it at that place (`ok_<engine>` = 0
  in the word table): a wrong word or a left-out word. Added words are not in it. No judge.

**3. Denominator.** Every record word of the 258 arguments, each counted once per engine: 3,272,196
words, 13,088,784 word-engine pairs. Not a sample. Legal terms are 4,516 of the words (18,064
pairs), in 238 of the 258 arguments. The comparison group is "ordinary content word" (1,355,701
words): not a number, name, legal term or one of about 100 small function words. It is not "all other
words", and the paper does not say which.

**4. The model, and whether code backs it.** `tools/error_model.py`: a logistic regression of wrong
or right on engine, word type, distance to a speaker change, reporter's dash within two words, a
filler or repeat nearby, local speaking rate, justice or advocate, and **one term per recording**
(so yes to the paper's `[CHECK]`: each argument has its own difficulty). Standard errors are
clustered by recording. It is **not adjusted for how common or how long the word is**, and it has
**no engine-by-word-type term**: one legal-term ratio is fitted for all four engines together.

Recomputed from `D:/scotus-corpus/word-tables/four-engines-all-four.csv.gz`
(`04-legal-term-rates.csv`):

| Engine | Legal terms wrong | Content words wrong | Times as often | Plain odds ratio |
|---|---|---|---|---|
| Qwen3 | 13.09% | 2.43% | 5.4 | 6.1 |
| Whisper | 13.04% | 3.03% | 4.3 | 4.8 |
| Parakeet | 29.19% | 3.34% | 8.7 | 11.9 |
| Nemotron | 10.47% | 3.01% | 3.5 | 3.8 |
| All four | 16.45% | 2.95% | 5.6 | 6.5 |

- The pooled 16.45% and 2.95% **match** `error-rates-all-four.csv`. The CSV's 9.98 **matches** the
  paper's 10.0. I could not refit the model itself; see "Could not check".
- The model's 10.0 is larger than the plain odds ratio of 6.5 because legal terms sit in easier
  places than ordinary words (6% near a dash against 8%; 10% within three words of a speaker change
  against 12%), so holding those fixed raises it. That is a fair adjustment.
- **Is "10 times more likely" a fair reading?** No. At a 3% base rate an odds ratio and a ratio of
  rates are close, but the legal rate is 16%, where they part: odds of 10 against a 3% base is a rate
  of about 24%, or 8 times, and the plain rates give 5.6 times. The paper says "the odds of a miss
  were 10.0 times higher", which is correct as written. It must not become "10 times more likely".
- **Rare words, not legal words?** Checked (`04-legal-term-by-frequency.csv`). Content words that
  occur as seldom as the legal ones are wrong 2.2% of the time, so rarity does not explain it: 7.4
  times as often on that comparison.
- **It is a property of this list.** 42 of the 44 words occur. The five commonest (habeas,
  preemption, amicus, ex, tolling) hold 45% of the legal words and are wrong 0% to 17% of the time;
  the damage is in words like comity (66% to 99%), en banc, vacatur, amici, laches and the case names
  (`04-legal-term-by-word.csv`). Resampling the 42 words instead of the recordings, "times as often"
  runs from 3.6 to 8.7. The published interval (7.9 to 12.6) resamples recordings only, so it says
  the figure is stable across arguments, not across choices of list.
- **Parakeet carries much of it**: stare 94%, amici 99%, certiorari 97%, voir 100% wrong, against
  3% to 37% for the others on the same words. One ratio for all four engines hides that.
- **Stale?** The word tables were built on 2 December, before Nemotron's 8 December repair. The
  repair fixed missing stretches, which is unlikely to move a word-type ratio, but it was not refitted.

**5. Verdict: holds with a changed wording.** Suggested: "The odds of a miss were 10 times higher
for a word from a short list of legal terms (16% missed against 3% for an ordinary word; the list
was made from terms the engines were already known to mishear, so its size is partly built in)".
Drop the `[CHECK]`: it is the midterm's model, with each argument given its own term. Do not call
hypothesis 11 a prediction anywhere; it was withdrawn on 2 December.

---

### Item 4b. Hypothesis 12: the case word list

**1. Where claimed.** Not in either paper draft. `hypothesis-tests.md` 736-741 (plan), 894-900
(result); technical record 3.3 (H12 row) and 6.5; `findings/combine/README.md`.

**2-3. What it is.** No word list was built and no engine was given one. The name is the use it
points to: a reporter builds a list of a case's names and terms before a hearing. The count is, of
Qwen3's one-for-one wrong words (the record has one word, the engine wrote one different word), the
share where the same record word was written as the same wrong word **three or more times in that
recording**. A Python count from the line-ups (`tools/combine.py`, `tools/combine_tests.h12`), split
by `crowd.looks_like_a_name` (a capitalised record word never seen in lower case in that argument).
Denominator: all such wrong words on the confirm half, 128 Supreme Court arguments (18,855 for
Qwen3). Not a sample; no judge. An estimate, planned before counting; no test.

**4. Recomputed** from `wordlist-confirm.csv`: Qwen3 23.5% (names 52% of 4,471, other words 15% of
14,384); Whisper 20.6%, Parakeet 20.0%, Nemotron 18.9%; CORAAL 15.5%, Earnings-22 12.4%, EdAcc 8.3%.
Top pairs Gingles/jingles 74, Bruen/bruin 69, IEEPA/aipa 68. **Matches** on every figure. October
Term 2018, never used for this: 24.0% (names 53%), so it holds on a fresh term.

**5. Verdict: holds, as the upper bound it is labelled.** Two things to keep beside it if it is ever
quoted. The 23.5% is of one-for-one wrong words only: of **all** Qwen3's errors on those arguments
(68,042, with left-out and added words) the repeated pairs are 4,422, or 6.5%. And the fourth
commonest pair is "except" written "accept" (60 times), a mishearing no name list would fix, beside
the "ii"/"2" convention the README already names.

---

### Item 4c. Hypothesis 10: the disagreement flag

**1. Where claimed.** Not in either paper draft. `hypothesis-tests.md` 709-721 (plan), 887-893
(result); technical record 3.2 (RQ4 row), 3.3 (H10 row); `findings/combine/README.md`.

**2. Numerator.** Qwen3's errors against the record (wrong, left-out and added words, benchmark
rule) that fall on a flagged slot. Flag A: any other engine wrote something different from Qwen3
there. Flag B: at least two did. A Python count (`tools/combine.py apply`, `combine_tests.h10`); no
judge, by design (the plan explains why a judged figure would be circular).

**3. Denominator.** The work: flagged word slots over all Qwen3's words. The catch: errors on
flagged slots over all Qwen3's errors, including the ones no engine wrote, which no flag can catch.
Confirm half, 128 Supreme Court arguments (the half the tables were not learned on, but the flags
were fixed in the plan and learn nothing, so there is nothing to overfit). Not a sample.

**4. Recomputed** from `recordings-confirm.csv`: flag A marks 6.50% of the words and holds 59.5% of
the errors (40,504 of 68,042), leaving 1.84 errors per 100 unflagged words against 4.24 overall;
flag B 2.39%, 37.3%, 2.72. Other data sets 11.1% to 13.0% and 55.1% to 60.2%. **Matches.**
Held-out check: October Term 2018 (71 arguments, in `recordings-ot2018.csv`, not quoted anywhere)
gives 6.55% and 59.3% for flag A, 2.42% and 35.9% for flag B. The explore half gives 5.9% and 61%.

No AUC was computed and none is needed: this is one yes/no flag. In the usual terms, flag A's recall
is 59.5%. Its precision is about 0.31 errors per flagged place (0.54 for flag B).

**5. Verdict: holds, with one thing the wording leaves out.** "Marks 6.5% of Qwen3's words" counts
flagged words only. The catch also counts errors at flagged **gaps** (places between two of Qwen3's
words where another engine wrote something). With the gaps, a proofreader looks at 8.2 places per 100
words for flag A, not 6.5 (3.0 for flag B, not 2.4). Suggested: "checking 8 places in every 100
words finds 60% of the best engine's errors". Also: the yardstick is the record, which is itself
wrong at some of these places, and Nemotron's transcripts were the pre-repair ones (2 December), so
flag A is a little larger than it would be now. Flag B cannot be moved by one engine.

---

### Item 4d. Hypothesis 13: speed

**1. Where claimed.**
- `paper.md` 499-501: "Speed matters less than it seems. Words spoken at 260 or more words a minute
  had three to four times as many errors, but most fast stretches are crosstalk; on calm words the
  effect was only 1.13 to 1.46 times."
- Technical record 3.3 (H13 row): "On calm words only ... the rise nearly vanishes (Qwen3 1.13 to
  1.46)"; 6.1: "On calm words the speed effect nearly vanishes (H13)".
- `hypothesis-tests.md` 743-754 (plan), 934-955 (result); `findings/speed-bands/README.md`.

**2-3. What was measured.** The **speaker's** rate, not the engine's speed. Each record word's speed
is the number of record words within 3 seconds either side of it (`local_rate` in the word table,
timed from Whisper's word times), in words a minute. Bands fixed beforehand at NCRA's test speeds:
under 180, 180-200, 200-225, 225-260, 260 and over. Numerator: an engine's wrong and left-out words
in the band. Denominator: all record words in the band, all 258 arguments (3,271,939 of 3,272,196
words; 257 have no time). Python only (`tools/speed_bands.py`). Ranges resample recordings. "Calm"
(no dash within two words, more than 10 words from a speaker change; 64% of the words) was added
after the first table was seen, and the files say so.

**4. Recomputed** from `counts.csv` (`04-speed-ratios.csv`):

| Engine | All words: under 180 | 260 and over | Ratio | Calm words: under 180 | 260 and over | Ratio |
|---|---|---|---|---|---|---|
| Qwen3 | 2.17% | 8.23% | 3.80 | 1.13% | 1.46% | **1.29** |
| Whisper | 3.81% | 10.16% | 2.67 | 1.20% | 1.79% | **1.50** |
| Parakeet | 3.26% | 9.99% | 3.06 | 1.54% | 1.67% | **1.09** |
| Nemotron | 3.02% | 8.64% | 2.86 | 1.56% | 1.83% | **1.17** |

Shares of words 39 / 16 / 21 / 13 / 10%, calm share 68% under 180 and 47% at 260 and over. Every
figure in `hypothesis-tests.md` and the README **matches**.

**The paper's sentence differs.** "1.13 to 1.46 times" are Qwen3's two error **rates** in percent
(1.13% in the slowest band, 1.46% in the fastest), not ratios. The ratios are 1.09 to 1.50, and
Qwen3's is 1.29. "Three to four times" also fits only Qwen3 (3.8); the others are 2.7 to 3.1.

**Against the audio work's "fast speech 1.09x".** They measure related but different things, and
they agree on the conclusion.

| | Hypothesis 13 | Audio conditions (`findings/audio-conditions/`) |
|---|---|---|
| Speed from | record words in 6 seconds (a transcript) | syllables counted from the sound (unvalidated counter) |
| "Fast" means | 260 words a minute or more, the same line for everyone | the fastest tenth of seconds **within that recording** |
| Crosstalk removed by | keeping calm words only | a regression holding overlap, speaker change and the rest fixed |
| Result | 1.09 to 1.50 times, by engine | 1.09 times (1.07-1.12); 1.05 on the held-out terms |

Both say: once crosstalk is taken out, speed alone raises the error rate by about a tenth to a half,
not three or four times. They are not the same number and should not be presented as one confirming
the other to the decimal. A third figure does not sit as easily: the error model's own rate term is
1.375 per extra word a second with speaker change and dash already held fixed, which is about 1.9
times from 150 to 270 words a minute. That model counts crowded record words as speed, which is the
problem the calm-words check was added to show.

**5. Verdict: changes.** Replace the last clause with: "on calm words, away from interruptions and
speaker changes, the fastest band had only 1.1 to 1.5 times the error rate of the slowest (Qwen3:
1.13% against 1.46%)". And "about three to four times" should be "about three to four times (2.7 to
3.8 by engine)" or simply "about three times". Say that the calm-words check was added after the
first table was seen.

---

### Item 4e. The reporting firms: 155 against 43

**1. Where claimed.**
- `paper.md` 478-481: "On the Supreme Court, where all the engines agree on words the record does
  not have, one reporting firm, Alderson, leaves out 155 words per 100,000, and another, Heritage,
  43 [CHECK: which terms each firm covered]. The difference follows the firm, not the date. Style is
  set below the level of the court." Also 112-113 (the pointer from the literature section).
- Technical record 4.4: "Alderson's records leave out about four times as many words (OT2010 183,
  OT2016 155 per 100,000) as Heritage's (35-43)". `hypothesis-tests.md` 1120-1123 repeats 155
  against about 40.
- Source: `findings/only-one-right/README.md` section 1; `scripts/an8_ot2016.py`, `an8_ot2016.csv`,
  `an8_ot2016_per_recording.csv`. Not on the site (the site only names the firm on each card).

**2. Numerator.** A Python rule (`scripts/explore3.py`, function `one`): a place inside one
speaker's turn where **all three** engines (Qwen3, Whisper, Parakeet: the only ones run on October
Term 2016 then) inserted the identical word or words, with the record words on both sides written
correctly by all three. Places whose words include "quote" or "unquote" are dropped. **It counts
places, not words**: a place where three words are missing counts once. No judge, nothing heard.
That the record "left out" the words is an inference from three engines agreeing.

**3. Denominator.** All record words of the term, per 100,000. Whole terms, not a sample.

**4. How the firm is known, and recomputed.** `tools/transcript_firms.py` reads the firm's name off
each transcript PDF's own cover and footers (`findings/scotus-transcript-firms.csv`, 1,037
arguments): every argument of October Terms 2010 to 2016 is Alderson, every one of 2017 to 2025 is
Heritage. No term has both.

| Term | Firm | Arguments | Places | Per 100,000 words | Per argument: median (lowest to highest) |
|---|---|---|---|---|---|
| OT2010 | Alderson | 77 | 1,424 | 182.6 | 153 (40 to 506) |
| **OT2016** | **Alderson** | **64** | **1,043** | **154.8** | 141 (39 to 566) |
| **OT2017** | **Heritage** | **61** | **281** | **42.7** | 37 (0 to 301) |
| OT2021 | Heritage | 62 | 316 | 35.0 | 31 (0 to 108) |
| OT2025 | Heritage | 58 | 398 | 42.7 | 41 (6 to 74) |

**Matches** the CSV and the paper: 155 is October Term 2016 and 43 is October Term 2017. (43 is also
2025's figure.) The ratio is 3.6. No test was run in the project; the README rests on ranges that do
not touch. I shuffled the term label over the 125 arguments of 2016 and 2017 (20,000 times): p below
0.0001. Every one of the 64 arguments of 2016 is above 2017's median.

**Confounded with date?** Firm and date are the same thing in the first four terms, which is why
October Term 2016 was transcribed (26 November). It sits with 2010, six years earlier, and not with
2017, one year later. That is good evidence that the change happened at the handover. It cannot rule
out something else changing in the same summer (the Court's contract terms or style instructions,
the people, the equipment), and there is one switch, so "the firm" is one before-and-after.
**Predicted beforehand?** No. The whole folder is headed "Exploratory, not a result". The step of
transcribing 2016 to separate firm from date was written down on 24 November before it was run on
26 November, but no figure or direction was committed as a prediction, and it is not in
`hypothesis-tests.md` as a hypothesis.

**5. Verdict: holds with a changed wording.** Suggested: "On the Supreme Court, counting places
where three engines wrote the same words and the record has none, the record of October Term 2016
(Alderson Reporting, 64 arguments) has 155 such places per 100,000 words and that of October Term
2017 (Heritage Reporting, 61 arguments) has 43. The 2010 term, also Alderson's, has 183; 2021 and
2025, Heritage's, 35 and 43. The drop comes at the change of firm, between two neighbouring terms.
This was found while exploring, not predicted." Answer to the `[CHECK]`: Alderson made every
transcript from October Term 2010 to 2016, Heritage every one from 2017 to 2025. "Style is set below
the level of the court" is an interpretation; "the Court's record changed with its contractor" is
what the count shows.

---

### Item 5. Reversals: 126 / 92 / 87 / 81

**1. Where claimed.**
- `paper.md` 411-419: "Counted again, on the Supreme Court, Sonnet found 126 reversals for Parakeet,
  92 for Qwen3, 87 for Nemotron [CHECK: after the 8 Dec repair] and 81 for Whisper. Parakeet makes
  more than each of the others (1.37 to 1.56 times, Holm-adjusted p 0.004 to 0.032, paired by
  argument); the other three cannot be told apart. This comparison was made after the counts were
  seen, so it is a check, not a planned test."
- Technical record section 2 (headline table): "Parakeet 125-126 vs 81-92 for the others; 1.37-1.54x,
  Holm p 0.006-0.032"; 6.3 (the table, 126 / 92 / 87 / 81, and the test on 125 / 91); 8.2; 10 (row 2).
- `findings/severity/README.md` 78-81; `findings/severity/small-sample-stats.txt` (125 / 91 / 87 / 81).
- Site: `finding-opposite.html` ("126 reversals in 310 hours of audio", headline "Parakeet reverses
  the meaning most often, or within chance of the most, on all four data sets"); `findings/recordings.csv`,
  column `judged_opposite`.

**2. Numerator: what a "reversal" is.** Two steps, a rule and then a judge.
- *The rule* (`tools/find_meaning_changes.py`) picks candidate spots from the line-up: small edits
  (at most 3 words a side) of four kinds. The "negation" kind is a negator on one side only (not,
  never, no, nothing, nobody, none, neither, nor, cannot, ain't; the set `NEGATORS`, line 94). It leaves out names,
  spelling variants, restarts, double negatives, "no/know", and **overlapping talk** (turn crossings
  and anything within two words of a reporter's dash). For a negation, **at least one other engine
  must have written the record's word**. Where every other engine wrote the same as this engine, the
  spot goes to a separate "all-agree" list and is in no engine's count.
- *The judge*: Claude Sonnet 5.5, prompt 0.4, reading a minute of the record and the engine's text
  (text only, nothing heard), labels each case same / reworded / changed / opposite / garbled.
- A **reversal** is a live case that is the engine's own (not all-agree, not dropped by a later
  rebuild) and that Sonnet labelled "opposite". So it is a judge's label on a rule's candidates, not
  a count of every reversal in the transcripts.
- **They are not all negations.** Of the 386, 315 came from the negation rule and 71 from the
  "word" rule (a content word swapped that Sonnet read as the opposite). By engine: Parakeet 103 +
  23, Qwen3 81 + 11, Nemotron 72 + 15, Whisper 59 + 22. Calling the four counts "negation reversals"
  is 18% wrong; "reversals" is right. The negation-only counts are **103 / 81 / 72 / 59**.

**3. Denominator.** The Supreme Court only, all 258 arguments of the four terms (310.1 hours,
3,272,196 record words), not a sample, and not one search only: every live case from the five
searches is judged, though every "opposite" here came from the meaning search. The paper gives raw
counts; on the same audio for every engine that is a fair comparison. Other bases
(`05-reversals-recount.csv`):

| | Parakeet | Qwen3 | Nemotron | Whisper |
|---|---|---|---|---|
| Reversals | 126 | 92 | 87 | 81 |
| Per hour of audio | 0.41 | 0.30 | 0.28 | 0.26 |
| Per million record words | 38.5 | 28.1 | 26.6 | 24.8 |
| All errors (wrong, left out, added) | 179,072 | 134,691 | 159,405 | 180,491 |
| Reversals per 10,000 of its own errors | 7.0 | 6.8 | 5.5 | 4.5 |
| Negation candidates the rule found | 169 | 136 | 133 | 97 |
| Share of those Sonnet calls opposite | 61% | 60% | 54% | 61% |

There is no "per negation in the record" figure anywhere; nobody counted the record's negations.

**4. Recomputed.** From `findings/judge/full-v1.csv` and `answers-claude-sonnet-5-5-full-v1.csv`, by
the rule in `tools/small_sample_stats.reversals()`: **Parakeet 126, Qwen3 92, Nemotron 87, Whisper
81. Matches** the paper, `recordings.csv` (`judged_opposite`, all four data sets, all 16 cells) and
the site. All 5,198 live Supreme Court own cases have a Sonnet answer; none is unjudged.
- **Sign-flip test, mine** (paired by argument, 20,000 flips): Parakeet against Qwen3 1.37 times, p
  0.0072, Holm 0.029; against Nemotron 1.45, 0.0022, 0.011; against Whisper 1.56, 0.0007, 0.004. The
  other three pairs p 0.42 to 0.75. **Matches** the paper's "1.37 to 1.56 times, Holm-adjusted p
  0.004 to 0.032" within the noise of a random test (0.029 against 0.032).
- **125 / 91 against 126 / 92.** `small-sample-stats.txt` was written at 18:46 on 8 December and the
  Sonnet answer file was last changed at 21:38. The CSVs now give 126 / 92. The paper uses 126 / 92
  with ratios that fit them (126/81 = 1.56). The technical record's headline table still has the
  older "1.37-1.54x, p 0.006-0.032".
- **Nemotron's repair.** The meaning candidates were rebuilt at 14:59 on 8 December, after the
  repaired transcripts, `full-v1.csv` at 17:39, the answers at 21:38, `recordings.csv` at 21:50. So
  Nemotron's 87 is a post-repair count and **the `[CHECK]` can be removed**. Cases that an earlier
  list held and a later rebuild did not are marked `not_counted` and left out: 6 of Nemotron's old
  "opposite" cases, 36 of Whisper's, 12 of Parakeet's and 5 of Qwen3's. So no stale case is counted.

**Are the four counts comparable?**
- Yes for "how many of these on the same 310 hours". Each engine's total errors differ by up to a
  third, and per 10,000 of its own errors Parakeet (7.0) and Qwen3 (6.8) are level, with Whisper
  lowest (4.5). So "Parakeet makes more reversals" is true per hour and **not** true per error. The
  paper's next sentence ("a lower error rate does not buy fewer serious errors") is consistent with
  that, but the per-error figures would make the point better than the claim that Parakeet stands out.
- A reversal counts only where **another engine got the word right**. An engine that fails alone
  where the others succeed is counted; a reversal all four share is not. 52 all-agree spots on the
  Supreme Court were labelled "opposite" and sit in nobody's count. This is why the midterm miscount
  happened, and it means the counts measure "reversals an engine made that at least one other engine
  avoided".
- Spots in overlapping talk are excluded by the rule, so reversals there are not counted for anyone.
- 386 reversals are 341 distinct places: 301 with one engine, 35 with two, 5 with three.

**Confirmed by a judge or by ear?**
- By a judge: the label **is** Sonnet's. The second judge (Qwen 3.8, same prompt) also says
  "opposite" on 325 of the 386 (84%: Parakeet 101 of 126, Qwen3 78 of 92, Nemotron 77 of 87, Whisper
  69 of 81). Counting only where both judges agree gives 101 / 78 / 77 / 69: Parakeet still first,
  by less. Sonnet rated 346 of the 386 at severity 3 or 4, and said the record itself looks wrong
  ("yes") on 13.
- Against a hand-made key: on 400 sampled cases in October, Sonnet found 24 of the key's 25
  "opposite" cases and added 3 (`findings/judge/README.md`). The key was Claude's, read from text.
- By ear: **not for these counts.** Noah's blind listening covers 29 negation spots from the rating
  page (`findings/only-one-right/README.md`, section 4, totals only): of the 11 where one engine
  stood alone, the engine was wrong in 7, right in 1, the audio fit both in 2 and 1 was inaudible.
  That is 7 of 11, far too few to put a rate on 386, and those 29 were not drawn from the 386.

**5. Verdict: holds with a changed wording.** The counts, the ratios and the p-values all match.
Suggested: "Counted again on the Supreme Court: among the spots a rule flagged as a small change
where at least one other engine wrote the record's words, Sonnet read 126 as saying the opposite for
Parakeet, 92 for Qwen3, 87 for Nemotron and 81 for Whisper (about four in five are a lost or added
'not'). Parakeet has more than each of the others (1.37 to 1.56 times, Holm-adjusted p 0.004 to
0.03, paired by argument); the other three cannot be told apart. Per error made, Parakeet and Qwen3
are level (7.0 and 6.8 in every 10,000). None of these was checked by ear, and a reversal that every
engine shared is not in any engine's count." Keep "a check, not a planned test".

---

### Corrections to the technical record

| Section | As it stands | Should be |
|---|---|---|
| 2 (headline table, reversals row) | "Parakeet 125-126 vs 81-92 for the others; 1.37-1.54x, Holm p 0.006-0.032" | "Parakeet 126 vs 81-92 for the others; 1.37-1.56x, Holm p 0.004-0.03 (recounted from the 8 Dec 21:38 answers; `small-sample-stats.txt` predates them and has 125 / 91)" |
| 6.3 (table "Which reversal differences are significant") | counts 125 / 91, ratios 1.37 / 1.44 / 1.54, Holm 0.032 / 0.013 / 0.006 | either rerun `small_sample_stats.py` (it rewrites `small-sample-stats.txt`, so that is Noah's call) or add: "on today's files: 126 / 92, ratios 1.37 / 1.45 / 1.56, Holm about 0.03 / 0.01 / 0.004" |
| 6.3 (heading "Reversals ('opposite') on each engine's own cases") | no statement of what kind of case | add: "Of the Supreme Court's 386, 315 came from the negation rule and 71 from the word rule; 52 more 'opposite' labels are on all-agree spots and are in no engine's count. Per 10,000 of its own errors: Parakeet 7.0, Qwen3 6.8, Nemotron 5.5, Whisper 4.5. Qwen 3.8 also says opposite on 325 of the 386." |
| 8.2 (midterm chart row) | "(now 125-126 / 91-92 / 87 / 81)" | "(now 126 / 92 / 87 / 81)" |
| 10, row 2 | "The CSVs are newest (126/92); the significance test was run on 125/91." | add: "Recomputed on 126/92 on 11 Dec (`tools/audit_overnight_terms_negation.py`): same conclusions, Holm p 0.004 to 0.03." |
| 3.3, H13 row | "On calm words only ... the rise nearly vanishes (Qwen3 1.13 to 1.46)" | "... the rise nearly vanishes (Qwen3's error rate 1.13% in the slowest band, 1.46% in the fastest, 1.29 times; the four engines 1.09 to 1.50 times)" |
| 3.3, H10 row | "Flag A (any engine differs) marks 6.5% of Qwen3's words and holds 59.5% of its errors" | add: "(8.2 places per 100 words when flagged gaps are counted as work too; on OT2018, 6.6% and 59.3%)" |
| 3.3, H12 row | "23.5% ... of Qwen3's one-for-one wrong words" | add: "(6.5% of all its errors; OT2018 24.0%)" |
| 3.3, H11 row and 6.1 "Where errors happen" | "legal term 10.0 (7.9-12.6)" | add: "in plain rates 16.5% against 3.0% for an ordinary content word (5.6 times; by engine 3.5 to 8.7 times, Parakeet highest); 4,516 words from a 44-word list made from known mishearings; one ratio for all engines; fitted on the 2 Dec word tables, before Nemotron's 8 Dec repair" |
| 4.4 (firms row) | "leave out about four times as many words (OT2010 183, OT2016 155 per 100,000)" | "have about four times as many places where three engines (Qwen3, Whisper, Parakeet) wrote the same words and the record has none (OT2010 183, OT2016 155 per 100,000 record words) ... Firm and term group coincide exactly: Alderson OT2010-16, Heritage OT2017-25." |

### Could not check

- **The refit of the error model.** I started `tools/error_model.py` again on the same word table,
  writing to a scratch folder, to see 9.98 come out. After about 25 minutes it was holding 34 GB of
  memory with other audit jobs running, and I stopped it. So the odds ratio itself is **not
  refitted**: the CSV's 9.98 matches the paper, and the plain rates in the same folder's
  `error-rates-all-four.csv` I did reproduce exactly from the word table. The refit wants a run on
  its own, with nothing else on the machine.
- **Whether the "left out" words were said.** The firm figures rest on three engines agreeing. Nobody
  listened to a sample of these places for October Terms 2016 and 2017.
- **Whether the 386 reversals are reversals to the ear.** No listening sample was drawn from them.
- **The legal-term ratio after Nemotron's repair**, and per engine inside the model (it would need a
  new fit with an engine-by-word-type term; the plain per-engine rates above stand in for it).
- **How the legal list was chosen, word by word.** The code comment points to "the review" of
  October Term 2017; I did not find a record of which words came from which errors.

---

# Report 6 and 7: word error rate against seriousness, and the seriousness figures

*Unchanged from `findings/overnight-audit/parts/06-07-wer-seriousness.md`, with headings moved down one level.*

## Items 6 and 7: word error rate against seriousness, and the seriousness figures

Overnight audit, 10-11 December 2026. Script: `tools/audit_overnight_wer_seriousness.py` (processor
only, about three minutes, no GPU used, nothing sent). Tables: `findings/overnight-audit/06-auc.csv`,
`06-auc-by-length.csv`, `06-per-recording.csv`, `07-calibration.csv`, `07-reliability.csv`. Nothing
existing was edited, and the severity model was loaded, never refitted.

### Summary

- **Changes.** "A sentence's own error rate barely predicts how serious its error is: AUC 0.58" is
  an overstatement. The 0.58 comes out again exactly, but it is made by short sentences. Among
  sentences of four or more words the error rate scores 0.75, the same as the count of wrong words,
  and when only sentences of like length are compared the two are level (0.75 and 0.75). The paper
  needs the reworded sentence in section 6.5 below, in four places.
- **Holds.** Every seriousness figure in the paper and on the site's severity page is Sonnet's rating
  on the judged sample, weighted back (kind A). Neither presents the fitted model's estimates as
  ratings. 2.0% serious, 61/29/8, kappa 0.50, 1.1 an hour and 6.0 an hour all come out again.
- **Holds with a changed wording.** "6.0 serious errors an hour" uses a stricter rule (level 3 or 4
  *and* called changed or opposite) than the paper's own definition of serious (level 3 or 4), which
  gives 7.9. On the larger sample these are 5.0 and 7.5. The paper should say which rule, and should
  give the larger sample's figures or say it has not.
- **The "0.64 to 0.92 per recording" is not an AUC and not a rating.** It is a rank correlation
  between a recording's error rate and the *model's* estimate of serious errors an hour (kind B). It
  is not in the paper; keep it out, or label it.
- **The model, on 12,885 sentences it has never seen:** it ranks well (AUC 0.89, as claimed) but
  overstates the serious share: 2.37% against Sonnet's 1.88% (0.49 points too high, range 0.26 to
  0.74). It gives 9.5 serious errors an hour where Sonnet's ratings give 7.5. The model-based figures
  in the README and the technical record (2.9 to 4.2, 17.3 to 21.5 and so on) run about a quarter high
  outside the Supreme Court.
- **Stale or weak, to fix or flag:** "none of the 24 pairs of engines separates" (4 of 24 do on the
  larger sample); Figure 3's Jeffreys middle values (all 16 sit above the larger sample's shares, on
  average 3.7% against 2.1%, not "a little above"); Nemotron's figures rest on its 5 December
  transcripts, which the paper says only in passing and the site not at all.

Terms used below. **AUC** (area under the curve): take one serious sentence and one that is not, at
random; the AUC is the chance that the serious one has the higher score. 0.5 is a coin toss.
**Weighted**: the judged sample over-draws rare kinds of sentence on purpose, so each sentence carries
a weight (how many error sentences it stands for: pool / number drawn) and a weighted figure describes
all error sentences, not the sample. **First draw**: the 3,008 sentences judged on 5 December.
**Second draw**: 12,885 more, judged on 10 December. **Kind A**: Sonnet's ratings on the judged sample,
weighted up. **Kind B**: a fitted model's estimates for sentences nobody judged. **Kind C**: a count
made by a rule.

---

## ITEM 6. Word error rate and seriousness

### 6.1 "The word error rate picks serious sentences out from the rest at 0.58"

1. **Where claimed.**
   - `final-paper/paper.md` 432-434: "a sentence's own error rate is a poor sign of how serious its
     error is. Measured as the area under the curve (AUC) ... the word error rate picks serious
     sentences out from the rest at 0.58." Also the abstract, 26-27 ("A sentence's own error rate
     barely predicts how serious its error is") and the discussion, 531-532 ("a sentence's error rate
     barely predicts whether its error matters").
   - `final-paper/paper-claude.md` 421-423, 24-25, 520-521: the same words.
   - `technical-record-internal.md` 6.4 (line 1095-1096): "A sentence's own WER separates serious
     sentences from the rest at only AUC 0.58 (CER 0.58)". Section 9, critique 9 (line 1992-1993):
     "a sentence's WER separates serious sentences at AUC 0.58".
   - `findings/severity/README.md` 266 and 277; `hypothesis-tests.md` 1895-1896 (plan 4's result).
   - Not on the site.
2. **What was counted.**
   - *Unit*: one sentence of the reference as one engine wrote it.
   - *Predictor*: the sentence's own word error rate: (words swapped + missing + added) / reference
     words, from the line-up (`n_sub`, `n_del`, `n_ins`, `ref_words` in the 5 December sentence
     tables). A sentence the engine left out wholly is set to 1.0
     (`tools/severity_checks.py`, `baselines()`, line 140).
   - *Label*: Sonnet 5.5's level 3 or 4 (not the site's stricter rule), one reading, a minute of
     context. A language model's rating, not a count.
   - *Weighted*: yes, by the sampling weights (`sv.weighted_auc`, sklearn's `roc_auc_score` with
     `sample_weight`). The range is from resampling whole recordings.
3. **Denominator.** The first draw: 3,008 judged sentences, 175 of them serious. A stratified random
   sample (seed 1201; 4 data sets x 4 engines x 2 halves, four groups in each) of the 987,291
   sentences that have at least one error. Sentences with no error are not in it.
4. **Code backs it.** `python tools/severity_checks.py baselines` writes
   `findings/severity/baselines-auc.csv` (0.5803, 0.5213 to 0.6336). I did not rerun it (it would
   overwrite the file); my script recomputes from the tables. **Matches**: 0.580 (0.526 to 0.632 with
   my 400 resamples).

   | Sample | Weighted | Unweighted |
   |---|---|---|
   | First draw (3,008; 175 serious) | **0.580** | 0.520 |
   | Second draw (12,885; 758 serious), fresh | 0.603 (0.57 to 0.63) | 0.516 |
   | Both draws (15,893; 933 serious) | 0.598 (0.57 to 0.63) | 0.517 |
   | Both draws, the site's rule as the label (731) | 0.564 (0.53 to 0.60) | 0.483 |

   The weighted figure is the right one to report (the unweighted one describes the sample's mix,
   which is built to over-draw odd sentences). The paper does report the weighted one, without saying so.
5. **Verdict: the number holds; the sentence built on it changes.** See 6.4 and 6.5.

### 6.2 "The plain count of wrong words does better (0.79)"

1. **Where claimed.** `paper.md` 435-436, `paper-claude.md` 424-425; technical record 6.4 (line 1096);
   README 268, 282; `hypothesis-tests.md` 1896.
2. **What it is.** The brief asked whether 0.79 is the number of wrong words or the sentence's
   length. **It is the number of wrong words**: `n_sub + n_del + n_ins` for the sentence
   (`severity_checks.py` line 143). Same unit, same label (Sonnet level 3 or 4), same sample, weighted.
   Sentence length on its own scores 0.61 on the first draw (0.58 on both).
3. **Denominator.** As 6.1.
4. **Code backs it.** `baselines-auc.csv`: 0.794 (0.719 to 0.852). **Matches**: mine 0.794.

   | Sample | Weighted | Unweighted |
   |---|---|---|
   | First draw | **0.794** | 0.687 |
   | Second draw, fresh | 0.765 (0.73 to 0.80) | 0.693 |
   | Both draws | 0.771 (0.74 to 0.80) | 0.692 |
   | Both draws, the site's rule | 0.738 | 0.664 |

5. **Verdict: holds** as a number (0.79 on the first draw; 0.77 on the larger sample, which is the
   better figure now). Its meaning changes: see 6.4. The gap between 0.58 and 0.79 is not "a count
   beats a rate"; it is sentence length.

### 6.3 "Per recording, 0.64 to 0.92"

1. **Where claimed.** `findings/severity/README.md` 89-92: "per recording, word error rate's rank
   correlation with serious errors per hour is 0.64 to 0.92 (lowest on the Supreme Court)".
   Technical record 6.4 (line 1093-1094), the same. **Not in either paper draft and not on the site.**
2. **What it is.** Not an AUC. A **Spearman rank correlation**, worked out inside each engine and
   data set (16 figures; 76 to 271 recordings each), between a recording's word error rate and its
   serious errors per hour. And the serious errors per hour are **the fitted model's** (kind B): the
   sum of the frozen model's chance of level 3 or 4 over every error sentence in the recording, divided
   by the hours (`tools/severity.py`, `summary()`, lines 1100-1105, reading `profile-by-recording.csv`).
   No judge rated these sentences. Not weighted (each recording counts once).
3. **Denominator.** Every recording (730) and every error sentence, by the model.
4. **Code backs it.** `findings/severity/against-wer-correlation.csv`. **Matches**: mine 0.643
   (Whisper, Supreme Court) to 0.918 (Nemotron, Earnings-22), from `by-recording.csv`.
5. **Why it cannot be set beside the 0.58.** It answers a different question (do recordings with a
   high error rate hold more serious errors an hour?) and the answer is half built in:
   - More errors mean more error sentences, and each error sentence adds a little to the model's
     total. A recording's error rate has a rank correlation of 0.48 to 0.88 with its plain count of
     error sentences an hour (`06-per-recording.csv`).
   - The model's inputs include the numbers of wrong words, so its output rises with the error rate
     by construction. With the volume taken out (the model's serious *share* of a recording's error
     sentences) the correlation is 0.31 to 0.88.
   - With Sonnet's own ratings in place of the model's (weighted, both draws) it is -0.09 to 0.48.
     That is not a fair test either: a recording and engine has 4 to 13 judged sentences, so the
     figure is mostly noise. **Could not check** the 0.64 to 0.92 against ratings.
6. **Verdict: keep it out of the paper.** If it is used, the wording is: "By the severity model's
   estimates (not the judge's ratings), a recording's error rate and its serious errors an hour have a
   rank correlation of 0.64 to 0.92; much of that is that more errors mean more of every kind."

### 6.4 The sentence-length effect

A sentence's error rate is errors over reference words, so one wrong word in a three-word sentence is
a rate of 0.33, and a short sentence left out wholly ("Okay.", "Mm-hm.") is a rate of 1.0. Sonnet
rates almost all of those 0. That alone pulls the rate's AUC down.

**(i) The count in place of the rate.** 0.58 becomes 0.79 (first draw), 0.60 becomes 0.77 (both draws).

**(ii) Holding length equal** (both draws, weighted; `06-auc-by-length.csv`):

| Reference words | Share of error sentences | Serious share | Left out wholly | AUC, error rate | AUC, count of wrong words |
|---|---|---|---|---|---|
| 1 to 3 | 26% | 0.4% (45 judged serious) | 60% | 0.44 | 0.57 |
| 4 to 7 | 19% | 2.3% | 8% | 0.69 | 0.70 |
| 8 to 15 | 23% | 2.9% | 1% | 0.80 | 0.78 |
| 16 to 30 | 19% | 2.6% | 0% | 0.81 | 0.80 |
| 31 or more | 13% | 1.5% | 0% | 0.79 | 0.79 |
| **Pairs within the same bin only** | | | | **0.75** | **0.75** |

| Which sentences (weighted AUC, serious from the rest) | Error rate | Count of wrong words | Length alone |
|---|---|---|---|
| All, first draw | 0.58 | 0.79 | 0.61 |
| All, both draws | 0.60 | 0.77 | 0.58 |
| Not left out wholly, first draw (the README's 0.69 and 0.78) | 0.69 | 0.78 | 0.53 |
| Four or more reference words, both draws | **0.75** | **0.76** | 0.46 |
| Four or more words and not left out wholly, both draws | 0.76 | 0.76 | 0.45 |
| Four or more words, first draw | 0.75 | 0.77 | 0.48 |

A small logistic regression, scored on recordings it was not fitted on (both draws, weighted): length
alone 0.57; length and the error rate 0.68; length, the rate and "left out wholly" 0.73; length and
the count 0.77; the count and "left out wholly" 0.79.

What this shows:

- **Once sentences of like length are compared, the error rate and the count of wrong words are the
  same predictor** (0.75 each). The whole of the 0.58-against-0.79 gap is short sentences.
- **Among sentences of four or more words, the error rate is a fair predictor, not a poor one.** The
  serious share climbs steadily with it (both draws, four or more words): 0.6% of sentences with a
  rate up to 0.1, 1.5% from 0.1 to 0.2, 4.2% from 0.2 to 0.4, and 7.9% above 0.4. That is a
  fourteen-fold rise.
- **The 0.58 is the right answer to one narrow question** (rank every error sentence, short ones and
  left-out ones included, by its own rate) and the paper states it as if it were the general one.
- By count: sentences with one wrong word are 53% of error sentences and 0.5% of them are serious;
  sentences with four or more wrong words are 14% and 6.7% are serious (8.8% on the first draw). Half
  of all serious sentences have four or more wrong words; 14% have exactly one.
- **None of these scores tells a serious sentence from a level-2 one.** On the larger sample the rate
  scores 0.51 and the count 0.58 at that (first draw 0.48 and 0.62). The paper's "the best score is
  0.63" is MiniCheck's on the first draw; I did not rescore MiniCheck on the second draw.

**What limits every figure here.** The sample holds only sentences with at least one error. So none of
these AUCs says whether the error rate finds the sentences that have a serious error among *all*
sentences (it trivially does better there: a sentence with a rate of zero has no error at all, and 57%
of sentences have none). They say only how well it sorts error sentences among themselves. The label
is one language model's reading, which agrees with Noah at kappa 0.50 and with itself on 88% of
second readings. And a "serious" sentence is rated as a whole, so a sentence with more wrong words has
more chances to hold one that matters: the count's 0.77 is partly that arithmetic.

### 6.5 Verdict on "word error rate barely predicts seriousness", and the wording to use

**It is an overstatement, and one the paper's own second half-sentence already hints at** ("A short
sentence with one wrong word, or one left out wholly, has a high rate and is mostly harmless").
What the data supports is narrower and still useful:

> Second, a sentence's own error rate is a blunt sign of how serious its error is. Measured as the
> area under the curve (AUC), where 0.5 is a coin toss and 1 is perfect, it picks serious sentences
> out from the other error sentences at 0.58 (0.60 on the larger sample). Most of that weakness is
> short sentences: a one- to three-word sentence with a word wrong or left out has a high rate and is
> almost never serious. Among sentences of four or more words the rate scores 0.75, no better and no
> worse than the plain count of wrong words (0.76; 0.77 over all sentences). So more wrong words do
> mean a greater chance of a serious error, but weakly: half of the serious sentences have fewer than
> four wrong words, and no score here tells a serious error from a level-2 one (best 0.63). These
> figures compare sentences that have an error with each other; they say nothing about sentences
> with none.

For the abstract (`paper.md` 26-27) and the discussion (531-532), replace "barely predicts" with:

> A sentence's own error rate is only a rough guide to how serious its error is.

`paper.md` section 3.3's heading, "The error rate does not pick out the serious errors", can stand
for the engine-level finding, but its "second" leg should be the paragraph above.

---

## ITEM 7. Seriousness: ratings, model estimates and rule counts

### 7.1 Every seriousness figure, sorted

**Kind A: Sonnet's ratings on the judged sample, weighted up to all error sentences.**

| Figure | Where | Source file | Recomputed |
|---|---|---|---|
| 61% / 29% / 8% / 2.0% (1.4 to 2.6) | `paper.md` 384-385; `paper-claude.md` 373-374; site severity page headline; technical record 6.4 table | `judged-profile.csv` | Matches: 60.7 / 29.0 / 8.3 / 2.00 (1.5 to 2.6) |
| By data set 1.3 / 2.1 / 1.8 / 3.5% | `paper.md` 386-388; technical record 6.4 | `judged-profile.csv` | Matches: 1.27 / 2.09 / 1.75 / 3.50 |
| "about 6.0 serious errors an hour (4.2 to 8.1)" | `paper.md` 405; site severity page ("about 6 in an hour"); technical record 6.4, 6.8 | `judged-per-hour.csv`, the site's-rule column | Matches: 5.96. See 7.5 |
| Level 4: 91% a negation; level 3: 28 / 22 / 32% | `paper.md` 395-397 | `levels.csv` | Matches: 90.7; 27.9 / 21.6 / 31.8. The "negation", "number" and "name" flags are Python rules laid over Sonnet's levels |
| 81% of wrong words in level 0-1 sentences, 5% in serious | `paper.md` 397-398 | `levels.csv` | Matches: 80.6 and 5.1 |
| 68 of 74 lost one-word answers rated 0 | `paper.md` 400-402 | `levels.csv` | Not recomputed (unweighted count; another item) |
| "5 to 17 serious sentences" per engine and data set; "none of the 24 pairs separates" | `paper.md` 421-423 | `small-sample-stats.txt` | Counts match (5 to 17). **Stale**: see 7.6 |
| Figure 3, Jeffreys intervals | `paper.md` 423-430 | `small-sample-serious.csv` | See 7.6 |
| AUCs 0.58, 0.79, 0.89, 0.63 | `paper.md` 432-438 | `baselines-auc.csv` | Item 6 |
| Weighted error rate: 21% (19 to 23), 18% and 26% | `paper.md` 440-444 | `weighted-error-rate.csv`, the "Sonnet, the judged sample" rows | Not recomputed here; they are kind A. The same file's per-engine rows are kind B and the paper does not use them |
| Qwen 2.9% against Sonnet 1.7% | `paper.md` 513-514 | `check-confirm.csv` | Kind A, the confirm half only (1,504). Sonnet 1.67% matches |
| Kappa 0.50, 79%, 24 / 7 / 5 | `paper.md` 519-521 | `noah-vs-judges.csv` | Matches. See 7.7 |
| Serious 2.0% to 1.9% without 13 sentences | `paper.md` 572-574 | technical record 8.2 | Not recomputed |
| The larger sample: 1.90% (1.65 to 2.16); 7.5 and 5.0 an hour | README; technical record 6.4; `hypothesis-tests.md`. **Not in the paper, not on the site** | `judged-profile-v2.csv`, `judged-per-hour-v2.csv` | Matches: 1.90% (1.65 to 2.17); 7.49; 5.05 |

**Kind B: the fitted model's estimates for sentences nobody judged.**

| Figure | Where | Labelled as the model's? |
|---|---|---|
| "Measure 2, serious errors per hour, by the model": Supreme Court 2.9 to 4.2; EdAcc 6.5 to 8.4; Earnings-22 10.5 to 12.8; CORAAL 17.3 to 21.5 | README 62-66; technical record 6.4 (1086-1087), 6.8 (line 1351, "Serious by the frozen model") | Yes |
| "By the model Qwen3 is lowest on all four data sets" | README 64; prediction 1 at README 421 | Yes, and corrected on 7 Dec |
| "What carries the severity": a negation is 2 to 4% of error sentences and 10 to 35% of the serious ones; a number is a third of the serious ones on Earnings-22 | README 84-87 ("the model's shares") | Yes in the README |
| Rank correlation 0.64 to 0.92; "recordings within 0.2 points ... differ two to ten times in serious errors per hour" | README 89-92; technical record 6.4 (1093-1095) | **No.** Neither place says these are the model's. See 6.3 and the corrections |
| The worst-to-best gap, wider on serious errors than on error rate (prediction 2) | README 425-427 | Says "by the model" only by context |
| Per-engine weighted error rates (15 to 23% and so on) | README 311-313 | Yes |

**Kind C: a rule's count** (with a judge confirming, where said).

| Figure | Where | What it is |
|---|---|---|
| Measure 1, changed sentences per 100 | README; technical record 6.4. Not in the paper | A Python rule on every sentence: left out, or embedding distance over 0.0917, or a negation plus an NLI model's contradiction. No judge |
| "1.1 an hour among the cases the searches found" | `paper.md` 406; site home page ("at least once an hour"); `judged-per-hour.csv` | Rules find the cases; Sonnet then rates each; the count is of those Sonnet calls changed or opposite and rates 3 or 4, over every engine-hour. A full count, not a sample, and a floor |
| Reversals 126 / 92 / 87 / 81 | `paper.md` 413-415 | Rule-found cases Sonnet called "opposite" (another agent's item) |
| 38,937 searched-for cases | `paper.md` 297 | Rule counts (another agent's item) |

**Is any B presented as A?**

- **In the paper drafts: no.** Neither draft uses a model-based severity figure. The only "logistic
  regression" in the paper (`paper.md` 485) is the word-level model of where errors happen, which is
  not about severity.
- **On the site's severity page: no.** `tools/severity_page.py` reads only `judged-profile.csv` and
  `judged-per-hour.csv`. No site tool reads `profile-by-engine.csv`, `by-recording.csv` or
  `factors.csv`.
- **In the README and the technical record: one place.** The "Against WER" paragraph (README 89-92,
  technical record 1093-1095) gives the per-recording correlation and the "two to ten times" without
  saying they are the model's estimates. The sentences straight after it (the 0.58 and 0.79) are
  Sonnet's ratings, so a reader takes all of it as ratings.
- **One place where a figure's middle value is neither A nor B:** Figure 3 and the technical record's
  per-engine table use Jeffreys medians. See 7.6.
- **A wording point, not a mix-up:** `paper.md` 404-407 sets a kind A rate (6.0) against a kind C
  count (1.1). It says so ("by the random sample" against "the cases the searches found"). One is
  sentences and the other is searched-for spots, as the README notes. Fine as worded.

The other tools the brief names are not severity models: `tools/error_model.py` is the word-level
logistic regression for hypothesis 2 (is this word wrong?); `tools/card_model.py` and
`card_model_v3.py` rank the site's clip cards from Noah's 1-to-5 ratings of spots;
`tools/models_page.py` lays out the engines' fact sheets. None gives a seriousness figure.

### 7.2 The severity model: inputs, label, sample, method, checks

One model exists: `findings/severity/model.joblib`, made by `tools/severity.py fit`, frozen on 5 Dec
2026 at 00:39 (`chosen.json`; commit 767213d). My script loads it through `sv.frozen()`, which checks
it against the stored hash. It passed.

- **Inputs (24)**, per error sentence, none needing a judge (`FACTORS`, `factors()`, line 746-780):
  embedding distance of the sentence (set to 1.0 if the engine wrote nothing); embedding distance of
  the passage; a negation word on one side only; an NLI model's chance of a contradiction; a number
  on one side only; a name differs; words swapped, missing, added; content words swapped, missing,
  added; the sentence's length in reference words; the engine wrote nothing; under half the words
  written; a sentence of 1 to 3 words; four flags for what the rule-based searches found in the
  sentence's time span (invented words, a silent skip, a dialect edit, a breakdown); four flags for
  the data set. **Not the engine's name.**
- **Label**: Sonnet 5.5's level, 0 to 4, five classes (one reading, a minute of context).
- **Training sample**: the explore half of the first draw, 1,504 sentences (87 serious, 13 at level
  4), weighted by the sampling weights scaled to average 1. The 16,713 searched-for cases were tried
  as extra training rows and rejected (worse log loss, serious share too high).
- **Method**: multinomial logistic regression, scikit-learn defaults with C = 1.0, inputs
  standardised. The other candidates were C = 0.1 and decision trees of depth 3 and 4.
- **How it was chosen**: 5-fold cross-validation **grouped by recording** (each recording, with all
  its engines' sentences, falls in one fold; folds dealt by a seeded shuffle of the recordings), on
  the explore half only, by weighted log loss (`cv.csv`: 0.752 against 0.939 for giving every
  sentence the same profile).
- **How it was checked**: once, on the first draw's confirm half (1,504 sentences from *other*
  recordings; the halves split recordings, `findings/human-value/halves.csv`). `check-confirm.csv`:
  within one level 96% (always guessing 0 gets 89%), serious-or-not AUC 0.90 (0.85 to 0.94), serious
  share 2.2% against Sonnet's 1.7%. **Matches** (mine: 0.961, 0.896, 2.17% against 1.67%).
- **What the checks did not cover**: the ranges on the model's per-engine and per-hour figures come
  from resampling recordings and leave out the model's own error (the README says so).

### 7.3 Calibration: the model's share against Sonnet's

`07-calibration.csv` has, for five samples (the explore half it was trained on; the confirm half; the
first draw whole; the second draw; both), every engine and data set (16 cells), each data set and all
data, and each level 0 to 4 and "serious": Sonnet's weighted share with its range, the model's share
on the same sentences, the difference with its range (resampling recordings, 400 times), and the
model's share on every error sentence (from `profile-by-engine.csv`). Second-draw weights are pool /
number judged in that draw.

**All data, level by level (shares in %; "clear" = the difference's range excludes zero):**

| Level | Explore half (trained on): Sonnet / model | Confirm half: Sonnet / model | **Second draw, fresh: Sonnet / model** | Difference on the fresh draw |
|---|---|---|---|---|
| 0 | 61.4 / 61.4 | 60.1 / 60.5 | 60.5 / 60.1 | -0.4 |
| 1 | 29.2 / 29.2 | 28.9 / 30.5 | 28.6 / 30.3 | **+1.7, clear** |
| 2 | 7.1 / 7.1 | 9.4 / 6.9 | 9.1 / 7.2 | **-1.9, clear** |
| 3 | 2.21 / 2.21 | 1.49 / 2.01 | 1.73 / 2.22 | **+0.49, clear** |
| 4 | 0.12 / 0.13 | 0.17 / 0.16 | 0.15 / 0.15 | 0.00 |
| Serious | 2.34 / 2.34 | 1.67 / 2.17 | **1.88 / 2.37** | **+0.49 (0.26 to 0.74), clear** |

- On its training half the model matches to the second decimal, as a logistic regression must. That
  column says nothing about how good it is.
- **On sentences it has never seen, the model puts too few at level 2 and too many at levels 1 and
  3.** Its serious share is 2.37% where Sonnet's is 1.88%: about a quarter too high. The confirm half
  showed the same lean (2.2 against 1.7) but could not settle it; the second draw does.
- Part of the reason: the model learned from a half where 2.34% were serious, and the larger sample
  says the true figure is about 1.9%. The training half ran high by chance.

**Serious share per data set, second draw (fresh):**

| Data set | Sonnet | Model | Difference |
|---|---|---|---|
| Supreme Court | 1.37 (1.02 to 1.78) | 1.38 | +0.01 |
| CORAAL | 1.93 (1.52 to 2.41) | 2.62 | **+0.69 (0.28 to 1.07)** |
| EdAcc | 1.96 (1.56 to 2.49) | 2.14 | +0.18 |
| Earnings-22 | 2.89 (2.32 to 3.49) | 3.95 | **+1.06 (0.47 to 1.62)** |

**Serious share per engine and data set, second draw (fresh), %:**

| Data set | Engine | Judged | Serious judged | Sonnet (range) | Model | Model minus Sonnet |
|---|---|---|---|---|---|---|
| Supreme Court | Qwen3 | 812 | 32 | 1.63 (0.73 to 2.65) | 1.26 | -0.37 |
| | Whisper | 811 | 28 | 0.45 (0.26 to 0.65) | 1.03 | **+0.58, clear** |
| | Parakeet | 812 | 50 | 1.63 (1.11 to 2.34) | 1.39 | -0.24 |
| | Nemotron | 781 | 36 | 1.84 (1.03 to 2.83) | 1.86 | +0.02 |
| CORAAL | Qwen3 | 810 | 72 | 1.76 (1.16 to 2.56) | 2.40 | +0.64 |
| | Whisper | 807 | 54 | 1.90 (1.15 to 2.80) | 2.58 | +0.67 |
| | Parakeet | 809 | 58 | 2.28 (1.45 to 3.26) | 2.76 | +0.48 |
| | Nemotron | 803 | 44 | 1.76 (1.10 to 2.64) | 2.74 | **+0.97, clear** |
| EdAcc | Qwen3 | 812 | 42 | 1.40 (0.81 to 2.09) | 1.72 | +0.32 |
| | Whisper | 810 | 51 | 1.57 (0.88 to 2.47) | 2.25 | +0.68 |
| | Parakeet | 812 | 49 | 2.76 (1.85 to 4.02) | 2.38 | -0.38 |
| | Nemotron | 803 | 42 | 2.06 (1.41 to 2.94) | 2.17 | +0.11 |
| Earnings-22 | Qwen3 | 812 | 53 | 3.22 (2.19 to 4.52) | 3.53 | +0.31 |
| | Whisper | 812 | 46 | 2.50 (1.67 to 3.48) | 3.81 | **+1.31, clear** |
| | Parakeet | 812 | 59 | 3.61 (2.56 to 4.87) | 4.50 | +0.90 |
| | Nemotron | 767 | 42 | 2.22 (1.36 to 3.43) | 3.94 | **+1.72, clear** |

- The model is above Sonnet in 13 of 16 cells; inside Sonnet's range in 12; clearly off in 4. Mean
  gap 0.61 points on shares of about 2. Across the 16 cells the two correlate at 0.82: the model does
  follow which cells are worse, mostly because it knows the data set.
- **The model misses what is particular to an engine.** Whisper on the Supreme Court is the clearest
  engine finding in the larger sample (0.45%, well under the others); the model gives it 1.03%, close
  to the rest. The README's own line holds: "the model evens the engines out". It has no engine input.
- The other levels per cell: level 2 is clearly off in 8 of 16 cells (mean 1.05 points too low);
  level 1 in 4; level 0 in 2; level 4 in 2 (tiny shares).
- **First draw, as used.** On the first draw whole (half of it training data) the model is inside
  Sonnet's range in 13 of 16 cells, as the README says, and above in three: Qwen3 on the Supreme
  Court, Parakeet on EdAcc, Nemotron on Earnings-22. Those three are right in the README. But two of
  the three first-draw "judged" shares the model was faulted against were themselves chance lows:
  Qwen3 on the Supreme Court was 0.33% and is 1.39% on 1,000 sentences (model 1.29%); Parakeet on EdAcc
  was 0.88% and is 2.41% (model 2.33%). Only Nemotron on Earnings-22 is a lasting miss.

**Sentence by sentence, on the fresh draw:** serious-or-not AUC 0.891 weighted (0.874 unweighted),
so the README's 0.90 holds up. Within one level 96.4%, same level 68.1%, log loss 0.762 (0.780 on
the confirm half). The model's likeliest level is 3 or 4 for only 247 of 12,885 sentences; 78 of
those are among the 758 Sonnet rated serious. So it ranks sentences well and names almost none: it is
a way to estimate a profile, never a verdict on a sentence. The README says this too.

**Reliability on the fresh draw** (`07-reliability.csv`): where the model gives a chance of 5 to 10%,
Sonnet's share is 5.8% (model's mean 7.0%); 10 to 20%, 10.7% (14.0%); 20 to 40%, 25.0% (27.4%); over
40%, 34.5% (57.4%). It is too sure at the top and slightly too high all the way up. At the bottom it
is slightly too low: under 0.5%, Sonnet finds 0.26% serious against the model's 0.16%.

### 7.4 What that means for the model-based figures (kind B)

- By the model, on every error sentence: 2.42% serious, **9.5 an hour** for each engine. By Sonnet's
  ratings on both draws: 1.90%, **7.5 an hour**. The model's rate is 27% higher.
- Per data set, model against Sonnet (both draws), serious errors an hour: Supreme Court 3.6 against
  3.5; EdAcc 7.9 against 7.0; Earnings-22 11.7 against 8.3; CORAAL 19.7 against 14.7.
- So the README's and the technical record's "by the model" ranges (2.9 to 4.2; 6.5 to 8.4; 10.5 to
  12.8; 17.3 to 21.5) are about right on the Supreme Court and about 13%, 40% and 34% high on the
  other three (EdAcc, Earnings-22, CORAAL). They are labelled as the model's, but nothing beside them says they run high.
- "What carries the severity" (negation 10 to 35% of serious sentences, a number a third on
  Earnings-22) is the model's, and the model's inputs include those same flags. On Sonnet's ratings
  (both draws) a negation differs in 29% of level-3 and 88% of level-4 sentences and a number in 19%
  of level-3. If the paper wants this, it should quote the judged figures, not `factors.csv`.
- **Verdict on kind B: keep every model figure out of the paper**, as both drafts now do. With
  15,893 rated sentences the ratings answer every question the model was built to answer, except
  per-recording figures, where the model is the only source and is not checked.

### 7.5 "1.10 serious errors an hour" against 7.5 and 5.0

Four different things have been called "serious errors an hour":

| Figure | Kind | What it counts | Sample | Now |
|---|---|---|---|---|
| **1.10** (site home page "at least once an hour"; `paper.md` 406 "1.1") | C, judge-confirmed | Rule-found cases that Sonnet calls changed or opposite and rates 3 or 4, per engine-hour | Every searched-for case, all 2,506 engine-hours | 2,747 cases today = **1.096**. The 7 Dec file says 1.1026 |
| **6.0** (4.2 to 8.1) (`paper.md` 405; site severity page "about 6") | A | Error sentences Sonnet rates 3 or 4 **and** calls changed or opposite ("the site's rule"), per engine-hour | First draw | Matches (5.96) |
| **5.0** (4.3 to 5.9) | A | The same rule | Both draws | Matches (5.05). Not in the paper or on the site |
| **7.9** (5.7 to 10.3) and **7.5** (6.5 to 8.5) | A | Error sentences Sonnet rates 3 or 4, whatever it calls them (garbled ones included) | First draw; both draws | Match (7.87, 7.49) |
| 9.5 | B | The model's | Every error sentence | In no paper sentence |

Each A rate is the weighted share times 393.99 error sentences per engine-hour (987,291 error
sentences over 2,506.2 engine-hours; mine 393.95, the hours rounded). "For each engine" means the
average over the four engines, not a figure per engine.

- **1.10 is not stale.** Recounted from today's `site/data/stat-serious-hour-*.csv` it is 1.096
  (Supreme Court 0.46, CORAAL 2.30, EdAcc 1.55, Earnings-22 0.99). The 7 December file has EdAcc at
  1.54 and Earnings-22 at 1.02; the differences come from rebuilds since (the Nemotron repair among
  them). To one decimal the paper's 1.1 and the technical record's 0.46 / 2.3 / 1.5 / 1.0 still hold.
- **6.0 holds for the first draw, and is the stricter rule.** The paper defines serious as "levels 3
  and 4" (`paper.md` 289) and then quotes a per-hour figure that also demands the label changed or
  opposite. By the paper's own definition the first-draw figure is 7.9. The stricter rule is the
  right one to set against the 1.1 (like for like), so keep it and say so.
- **"About a fifth" holds.** 1.10 / 5.96 = 18%; on the larger sample 1.096 / 5.05 = 22%.
- **Which to print.** The larger sample is five times bigger and its plan was written first. The paper
  still quotes only the first draw. That is defensible (the site shows the first draw, and all the
  follow-up checks were on it), but the paper should say the larger sample exists and agrees.
  Suggested wording for `paper.md` 404-407:

  > Second, the searches of section 2.4 find only about a fifth of the serious errors. Counting, as
  > the searches do, only errors the judge rates 3 or 4 and also calls a change or reversal of
  > meaning, the random sample gives about 6.0 an hour of audio for each engine (4.2 to 8.1; 5.0, 4.3
  > to 5.9, on the larger sample of 15,893 sentences), against 1.1 an hour among the cases the
  > searches found. Counting every sentence rated 3 or 4, it is 7.5 an hour (6.5 to 8.5).

  And at `paper.md` 384-386, after "2.0% serious (1.4 to 2.6%)", add: "A second draw of 12,885
  sentences, judged on 10 December, gives 1.9% (1.65 to 2.16) for both draws together."

### 7.6 Two engine-level statements the larger sample has overtaken

These are seriousness figures in the paper, so I note them; another agent may hold the engine items.

- **"None of the 24 pairs of engines within a data set separates"** (`paper.md` 421-423, abstract
  25-26 "does not tell us which engine", `paper-claude.md` 24-25 "no pair of engines can be told
  apart on them"). True of the first draw. On both draws 4 of 24 ranges exclude zero
  (`engine-pairs-v2.csv`): Whisper below Parakeet, Nemotron and (narrowly) Qwen3 on the Supreme
  Court; Parakeet above Nemotron on Earnings-22. No correction for 24 looks was made, and it was not
  predicted. Wording the paper can defend: "On the first 3,008 sentences no pair of engines separates.
  On the larger sample 4 of 24 do, where about 1 would by chance; the clearest is that Whisper's
  errors on the Supreme Court are serious less often (0.56% of its error sentences) than the other
  engines' (1.4 to 1.8%). That is a share of each engine's own errors, not yet a rate per hour."
- **Figure 3 and "their middle values run a little above the plain weighted shares"** (`paper.md`
  423-425). The Jeffreys middle values average 3.7% over the 16 cells; the plain weighted shares of
  the same draw average 2.1%, and so do the larger sample's. **All 16 Jeffreys middle values are above
  the larger sample's share for that cell, and 3 of the larger sample's shares fall below the Jeffreys
  lower limit** (Whisper on the Supreme Court 0.56 against a limit of 1.14; Whisper on CORAAL 2.13
  against 2.47; Qwen3 on EdAcc 1.64 against 2.12). The method adds half a sentence to every group, and
  the biggest group (D, 58% of error sentences) has very few serious sentences, so the added half is
  multiplied by a large weight. "A little above" should be "well above (about 3.7% against 2.1% on
  average)", or Figure 3 should be redrawn from `judged-profile-v2.csv` with the resampling ranges.
  The same applies to the technical record's per-engine table and its "12.0 / 17.6 / 17.0 / 12.6
  serious errors per hour" line, which sit about twice as high as the 7.9 the same draw gives by plain
  weighting.

### 7.7 Kappa 0.50 between Sonnet and Noah

1. **Where claimed.** `paper.md` 519 ("kappa 0.50, 0.36 to 0.61"); `paper-claude.md` 508; technical
   record 6.6 (0.495) and 6.4 (line 1162); README 238.
2. **What it is.** Cohen's kappa with quadratic weights on the five levels (a miss by two levels costs
   four times a miss by one), Noah against Sonnet. Range from resampling the 96 sentences 2,000 times.
3. **Denominator.** 96 of the 100 sentences held out for Noah (25 per data set, spread evenly over
   the four sampling groups, from the confirm half, any engine). Not weighted back, so it over-counts
   the rare kinds. Four could not be rated.
4. **Code backs it.** `python tools/severity_checks.py noah` writes `noah-vs-judges.csv` (0.495, 0.361
   to 0.613). Recomputed from `noah-100.csv` and Sonnet's answers, totals only: **matches**, 0.495;
   same level 41.7%; within one 79.2%; serious by Noah 24, by Sonnet 7, both 5.
5. **Verdict: holds.** Two notes. It is 0.495, so "0.50" is a rounding up to the edge of the plan's
   0.5 to 0.75 band; the paper already says that prediction failed, which is the honest reading.
   And on the question the paper leans on (serious or not), agreement is weaker than 0.50 suggests:
   plain kappa on serious-or-not is 0.24 (my figure, not in any file; 5 in common of 26 called
   serious by either). The paper's "I called 24 serious where Sonnet called 7, with 5 in common"
   carries that already.

### 7.8 Nemotron's figures rest on its transcripts from before the repair

- **The pools, weights and denominators** (987,291 error sentences, 393.99 an hour, every stratum's
  pool) come from the sentence tables on `D:/scotus-corpus/experiments/severity/`, dated 4-5
  December. Nemotron's long gaps were repaired on 8 December. The tables were not rebuilt.
  `sample_more()` checks that each pool is the size it was at the first draw, so both draws weight to
  the 5 December population.
- **First draw:** all 752 Nemotron sentences were shown to Sonnet as the 5 December transcripts had
  them. 13 of the 752 were marked as a breakdown by the 5 December searches.
- **Second draw:** the case texts were cut from today's transcripts. 107 drawn sentences no longer
  matched the table and were left out as stale: Nemotron 94, Whisper 8, Parakeet 3, Qwen3 2. The rest
  of each group stands in for them. That is not quite neutral: the stale Nemotron sentences are the
  repaired stretches, which were the long gaps, so the second draw's Nemotron sample leans away from
  them while its weights still count them.
- **How much it matters for the headline: very little.** Without Nemotron the serious share is 1.92%
  on both draws (1.90% with it) and 2.11% on the first (2.00%).
- **Where it matters:** any Nemotron cell (for instance "Parakeet above Nemotron on Earnings-22"), and
  the per-hour rate's 393.99, which would fall a little after the repair because the repaired
  stretches were dense with error sentences. **Could not check** the size: it needs the sentence
  tables rebuilt, which the brief does not allow.
- **Where it is said:** README line 395 and technical record line 1163 ("Nemotron's pools are of its 5
  Dec transcripts"); technical record 1165, an internal note that the published page does not say it.
  `paper.md` 572-574 mentions the holes and the repair but not that the judged Nemotron sentences are
  from before it. The site's severity page says nothing.
- **Wording for the paper's limits:** "The judged sample was drawn from the transcripts as they stood
  on 5 December. Nemotron's were repaired on 8 December; its sentences in the first draw were judged
  as they stood before the repair. Leaving Nemotron out moves the serious share from 1.90% to 1.92%."

### 7.9 The site's severity page

All kind A, first draw, from `judged-profile.csv` and `judged-per-hour.csv`. Nothing on it is a
model's estimate. Three things are behind the findings folder (Noah chose on 10 Dec not to update it):

- "about 6 in an hour of audio for each engine (95% range 4.2 to 8.1)": 5.0 (4.3 to 5.9) on the larger
  sample. "about one serious error in 5" stays 5 (5.05 / 1.10 = 4.6).
- "Each engine has 188 rated sentences in each data set ... so the engines can't be ranked on serious
  errors": about 1,000 now, and 4 of 24 pairs separate.
- No note that Nemotron's sentences are from before the repair.

---

### Corrections to the technical record

1. **6.4, "Against WER" (lines 1093-1095).** Old: "per recording, WER's rank correlation with serious
   errors per hour is 0.64-0.92 (lowest on the Supreme Court); recordings within 0.2 points of WER
   differ two to ten times in serious errors per hour." New: "per recording, WER's Spearman rank
   correlation with **the frozen model's estimate** of serious errors per hour is 0.64-0.92 within an
   engine and data set (lowest for Whisper on the Supreme Court); by the same estimates, recordings
   within 0.2 points of WER differ two to ten times. These are model estimates, not ratings, and the
   model's inputs include the counts of wrong words. WER's rank correlation with plain error sentences
   per hour is already 0.48-0.88 (`findings/overnight-audit/06-per-recording.csv`)."
2. **6.4, same paragraph (lines 1095-1099).** Old: "A sentence's own WER separates serious sentences
   from the rest at only AUC 0.58 (CER 0.58); the plain count of wrong words 0.79". New: "Among all
   judged error sentences (first draw, weighted; unweighted 0.52 and 0.69), a sentence's own WER
   separates serious sentences from the rest at AUC 0.58 (CER 0.58) and the plain count of wrong words
   at 0.79; on both draws 0.60 and 0.77. The gap is sentence length: among sentences of four or more
   reference words WER scores 0.75 and the count 0.76, and comparing only sentences of like length
   both score 0.75 (`findings/overnight-audit/06-auc.csv`, `06-auc-by-length.csv`). The sample holds
   only sentences with an error."
3. **Section 9, critique 9 (lines 1992-1993).** Old: "WER mixes harmless and serious errors (a
   sentence's WER separates serious sentences at AUC 0.58)". New: "WER mixes harmless and serious
   errors (a sentence's WER separates serious error sentences from other error sentences at AUC 0.58
   over all of them, 0.75 among sentences of four or more words)".
4. **6.4, "Measure 2, the frozen model" (lines 1083-1091).** Add after "serious share 2.2% (1.9-2.5) vs
   Sonnet's 1.7% (1.1-2.3)": "On the second draw (12,885 sentences no model had seen) the model's
   serious share is 2.37% against Sonnet's 1.88% (difference 0.49 points, 0.26 to 0.74); it puts too
   few sentences at level 2 (7.2% against 9.1%) and too many at levels 1 and 3. Serious-or-not AUC
   0.89. It is clearly high on CORAAL (+0.69) and Earnings-22 (+1.06) and level on the Supreme Court.
   By the model there are 9.5 serious errors an hour over all data; by Sonnet's ratings 7.5. The
   per-hour ranges that follow therefore run about a quarter high outside the Supreme Court
   (`findings/overnight-audit/07-calibration.csv`)." And: of the three cells the model was "above the
   judged range" in, the judged shares for Qwen3 on the Supreme Court and Parakeet on EdAcc were
   first-draw lows (1.39% and 2.41% on the larger sample, against the model's 1.29% and 2.33%).
5. **6.8, the row "Serious by the frozen model".** Add a note: "runs high against the ratings: the
   larger sample gives 3.5 / 14.7 / 7.0 / 8.3 an hour (Supreme Court / CORAAL / EdAcc / Earnings-22,
   `judged-per-hour-v2.csv`) against the model's 3.6 / 19.7 / 7.9 / 11.7."
6. **6.8, the row "Serious, site's rule, random sample".** Add the larger sample's figures: 2.6 (1.9-3.5)
   / 8.1 (5.9-10.5) / 5.0 (3.7-6.4) / 7.2 (5.8-8.8).
7. **6.4, the per-engine Jeffreys table and "Over all four data sets, serious errors per hour: Qwen3
   12.0 ... Nemotron 12.6" (lines 1019-1034).** Add: "The Jeffreys middle values run well above the
   plain weighted shares (3.7% against 2.1% averaged over the 16 cells; 12 to 18 an hour against 7.9),
   because the method adds half a sentence to each sampling group and the largest group has a large
   weight. On the larger sample all 16 cells' shares are below their Jeffreys middle value and 3 are
   below the Jeffreys lower limit. Use `judged-profile-v2.csv` for per-engine shares." And at "0 of 24
   engine pairs within a data set separate": "(first draw; 4 of 24 on both draws, see below)".
8. **6.4, table header "Serious per hour, the site's rule" (line 1006) and line 1015-1016.** No change
   to figures. Add in the bullet: "(level 3 or 4 without the label rule: 7.9 an hour, 5.7 to 10.3)".
9. **6.6 (a), line 1252.** No change (0.495 is right). Optional addition: "plain kappa on
   serious-or-not 0.24".
10. **6.4, the "Read with care" bullet (line 1163).** Old: "Nemotron's pools are of its 5 Dec
    transcripts." New: "Nemotron's pools and its 752 first-draw sentences are of its 5 Dec transcripts,
    before the 8 Dec repair; 94 of its second-draw sentences were left out as stale and the rest of
    their groups stand in for them. Leaving Nemotron out moves the serious share from 1.90% to 1.92%."

The same corrections 1 and 2 apply to `findings/severity/README.md` lines 89-92 and 277-279, which I
did not edit.

### Could not check

- Whether the per-recording 0.64 to 0.92 would hold with ratings in place of the model's estimates:
  a recording and engine has only 4 to 13 judged sentences.
- The MiniCheck figures (0.89, and 0.63 for serious against level 2) on the second draw: the second
  draw has no MiniCheck scores, and scoring them was outside this item. They stand as first-draw
  figures only. On the larger sample the two plain scores do no better at serious against level 2
  (0.51 and 0.58).
- How much the 8 December repair of Nemotron would change the pools, the 393.99 error sentences an
  hour and the Nemotron cells: it needs the sentence tables rebuilt.
- The "13 of the 3,008" hole sentences and the "68 of 74" lost one-word answers: not recomputed here.
- The weighted error rate's 21% (19 to 23): read as kind A from the code, not recomputed.
- Whether the second draw's cases, cut from today's transcripts while the weights and the model's
  inputs come from the 5 December tables, differ in wording from the table rows beyond the 107 marked
  stale. The tool's own check passed sentences sharing half their words or more.
- The first-draw AUC ranges in my tables use 400 resamples where the project's use 2,000; the middle
  values are exact and the ranges differ in the third decimal.

---

# Report 8: the scoring rule and the accent claims

*Unchanged from `findings/overnight-audit/parts/08-verbatim-accents.md`, with headings moved down one level.*

## Item 8: the scoring rule, and the accent and African American English claims

Audited 10-11 December 2026 by a Claude Code sub-agent (AI). No GPU, no network, no paid calls.
Script: `tools/audit_overnight_verbatim_accents.py` (reads only; about two minutes). Tables it wrote:
`findings/overnight-audit/08-wer-by-rule.csv`, `08-restarts-cost.csv`, `08-hm-tokens.csv`,
`08-coraal-groups.csv`, `08-coraal-contrasts.csv`, `08-coraal-clean.csv`, `08-earnings-regions.csv`,
`08-aae-rates.csv`. I also ran `tools/literature_vs_ours/litcheck4.py` (it only prints).

### Summary

- **Holds:** the two rules are coded as the paper describes them in outline, one rule is used for all four
  data sets, and every benchmark figure I recomputed matches its CSV (Table 2's three non-Nemotron rows, the
  CORAAL part, tape and men/women figures, the EdAcc and Earnings-22 group figures, the 78% and "none" for
  95% accuracy). The winner really does depend on the rule.
- **Changes (stale figures in both paper drafts):** Table 2's Nemotron row is from before the 8 December
  repair (should be 4.87 / 12.73 / 12.16 / 10.48); the African American English shares 23.8% and 11.9%
  should be 24.4% and 12.0%; Whisper against the two Earnings-22 references 13.0% and 7.1% should be 12.8%
  and 6.8%; Nemotron keeps 51.0% of restarts, not 50.8%; "76 video calls" in EdAcc is 61 calls in 76
  recordings.
- **Change the wording:** the paper's description of the benchmark rule leaves out the project's own "hm"
  filler rule, which is the only reason Nemotron leads on CORAAL (it wrote 18,373 such words, 1.12 points).
  The 74% "flip" is Qwen3 against Whisper only, on scoring from 6-7 November; on today's files it is 208 of
  258 (81%). The benchmark rule is not neutral between engines: counting restarts costs Whisper 1.0 point on
  the Supreme Court and 1.2 on Earnings-22 (others 0.2 to 0.5), and dropping fillers saves Parakeet and
  Nemotron about 2 points on the Court. Say so.
- **Cut or reword:** "the speakers the engines already handle worst, accented speakers and speakers of
  African American English" (paper.md line 557) is not something this project's data can show. There is no
  white-speaker or unaccented baseline, second-language speakers in EdAcc did not score worse than
  first-language ones, and data sets differ in everything at once. Attribute it to Koenecke et al. only.
- **Technical record:** the Earnings-22 "Asian region 2.1 times" rests on five calls with broken references
  (four with Korean speech the reference leaves out, one truncated); without them it is 1.3 to 1.7 times,
  like the Romance regions. The CORAAL men/women gap exists only in the digital parts. Neither is in the
  papers, so neither needs a paper change.
- The audio-conditions work does **not** shrink the CORAAL or EdAcc gaps: Princeville against Rochester is
  2.6 times on all words and 2.75 times on interviewees' clean seconds.

---

## Part A. The scoring rule

### A1. What the code does

**Where claimed.** `final-paper/paper.md` lines 252-260 (and `paper-claude.md` 241-249, same words):
"the **benchmark rule**: OpenAI's English normaliser (Radford et al. 2023), the one leaderboards use, plus
a few fixes for differences nobody can hear, such as "U.S." split in two, and numbers read as whole
phrases; the **verbatim rule**: punctuation, capitals, fillers and the reporter's "--" all count".
Technical record 5.2 and the terms table in section 1 (line 67).

**The code.** `pipeline/scotus_asr/scoring/normalize.py` (`_standard`, `_lowercase_nopunct`, `_verbatim`,
`normalize_tokens`) and `pipeline/scotus_asr/scoring/harmonise.py` (`fix_words`, `fix_words_verbatim`,
`respace`). I ran `normalize_tokens` on test words to confirm each line below.

| | Benchmark rule (`standard`, `harmonise=True`) | Verbatim rule |
|---|---|---|
| Case | lower-cased | counts |
| Punctuation | removed | counts: a word with a missing comma is a wrong word; "--" is a word of its own, which no engine writes |
| Numbers | to digits, a run of number words read as one number ("twenty one" = 21; since 17 Nov) | as written |
| Contractions | expanded ("don't" = "do not", "gonna" = "going to", "'cause" = "because", "y'all" = "you all", "I'ma" = "I am going to"); "ain't" becomes "aint"; "finna" and "tryna" are left alone | as written |
| Fillers | "uh", "um", "hmm", "mm", "mhm" dropped (OpenAI's list); plus the project's rule: any word made only of h's and m's ("hm", "hmmm") dropped | count |
| Backchannels | "uh-huh", "mm-hmm", "mhm" are all turned into one **counted** word ("uhhuh") by the project's alternates list. OpenAI's normaliser alone drops "mm-hmm" and "mhm" entirely | count |
| False starts, cut-off words | **count**: "it- it- it w-" is four reference words ("it it it w"); an engine that writes "it" once has three deletions | count |
| Repeated words | **count** ("we -- we" is "we we") | count, and so does the dash |
| Spelling | British to American (OpenAI's table); the project's alternates ("alright" = "all right", "OK" = "okay", "versus" = "v."); spacing and hyphens forgiven at the spot from a 1,350-pair list | only compound spacing and split digits forgiven |
| Bracketed text | "(Laughter.)" removed | counts |

The normaliser is applied **one word at a time** (so each scored word can be traced to its time), not to
the whole text as the leaderboards do. Number phrases were the one place this mattered, and they have been
handled as whole phrases since 17 November (`findings/numbers/README.md`).

**Verdict: holds with a changed wording.** The outline is accurate. Two things are missing and one is
understated:

1. The "hm" rule is not "a difference nobody can hear" in the paper's sense; it is a stated choice that
   decides a rank (A4 below). It must be named.
2. "A few fixes" is about 30 rules and a 1,350-pair spacing list. They move every engine 0.13 to 0.48
   points (A3).
3. The verbatim rule's dash: every "--" in the Court's record is a word no engine can match.

Suggested wording for the benchmark bullet: "OpenAI's English normaliser (Radford et al. 2023), the one
leaderboards use, followed by my own rules for differences that are only how a word is written ("U.S."
against "US", "v." against "versus", "red-nosed" against "red nosed"), numbers read as whole phrases, and
one choice of mine: every spelling of the closed-mouth "hm" sound is treated as a filler. Fillers ("uh",
"um") are dropped on both sides; repeated words and false starts are not."

### A2. Is the rule the same for all four data sets?

Yes: one rule, one code path, no data-set switch in `normalize.py` or `harmonise.py`. But three things make
it land differently on each data set.

1. **Each reference is cleaned first, by its own loader** (`pipeline/scotus_asr/corpora/*.py`). CORAAL:
   pause rows dropped; any row with a bleeped name or unintelligible stretch set aside whole; `/best
   guess/` slashes removed and the words kept; `<laugh>` and `(notes)` removed; overlap brackets removed;
   the hyphen of a cut-off word removed and the fragment kept as a word (as Koenecke et al. 2020 did).
   EdAcc: tags removed, read-aloud passages set aside. These are reasonable, and documented in each file's
   docstring. They are not in the paper.
2. **The project's extra rules were written from Supreme Court spots** (157 flagged spots, October;
   citations, case names, Roman numerals after "Article"). Their effect by data set, from
   `findings/normalizer/counts.csv` (matches; my recompute):

   | Data set | Change in pooled error rate, project rules against OpenAI's alone | Reference words, change |
   |---|---|---|
   | Supreme Court | -0.39 to -0.45 points | -8,517 |
   | Earnings-22 | -0.38 to -0.48 | -1,035 |
   | EdAcc | -0.13 to -0.22 | -222 |
   | CORAAL | **+0.30 to +0.40** | **+10,411** |

   CORAAL goes up because "mm-hmm" and "mhm" become a counted word under the project's rules and vanish
   under OpenAI's. That is 10,411 extra reference words, mostly the interviewer's or interviewee's
   back-channel. So on CORAAL the project counts "mm-hmm" (a yes) but not "hm" or "mm". That is defensible
   ("mm-hmm" is an answer) but it is a second unstated choice, and it interacts with the "hm" rule: an
   engine that writes "hm" for the record's "Mm-hmm" is charged a missing word, where OpenAI's alone
   charges nothing.
3. **The references follow different conventions, and the rule does not level them.** The Court's record
   has no fillers and few false starts; CORAAL and Earnings-22 keep both; EdAcc has no punctuation or
   capitals (so no verbatim score; the paper does not say this, and should in 2.3). Fillers are levelled by
   the benchmark rule. Restarts and cut-off words are not (A5).

**Verdict: holds** that one rule is applied to all four. **Add one sentence** to the paper's 2.3: "EdAcc's
reference has no capitals or punctuation, so it has no verbatim score."

### A3. How much the error rate moves between the rules

**Numerator and denominator.** Errors (substituted + dropped + added) over reference words, pooled over
every recording of a data set. Whole data sets, no sample. Benchmark figures from `findings/recordings.csv`
(`tools/build_data.py`, scored afresh). "OpenAI's alone" from `findings/normalizer/counts.csv`
(`tools/normalizer_audit.py`; note it still has the "hm" rule and whole number phrases in it, so it is not
purely OpenAI's). Lower-case and verbatim from each line-up run's stored `results/scores.csv` on `D:`
(scored without the project's second pass; their `standard_numbers` column equals the "OpenAI's alone"
column to two decimals, which is my check that I read the right runs).

Pooled word error rate, %:

| Data set | Engine | Benchmark (paper's Table 2 rule) | OpenAI's alone (+hm, +number phrases) | Lower case, no punctuation, fillers and contractions kept | Verbatim |
|---|---|---|---|---|---|
| Supreme Court | Qwen3 | 4.12 | 4.56 | 4.88 | 15.22 |
| | Nemotron | 4.87 | 5.32 | 7.39 | 17.94 |
| | Parakeet | 5.47 | 5.92 | 7.90 | 16.84 |
| | Whisper | 5.52 | 5.91 | 5.77 | 14.29 |
| CORAAL | Nemotron | 12.16 | 11.76 | 14.00 | 30.31 |
| | Qwen3 | 12.75 | 12.39 | 15.29 | 27.95 |
| | Parakeet | 13.05 | 12.73 | 14.54 | 26.53 |
| | Whisper | 16.33 | 16.03 | 19.38 | 34.26 |
| Earnings-22 | Nemotron | 10.48 | 10.93 | 16.05 | 31.31 |
| | Qwen3 | 10.78 | 11.16 | 14.77 | 25.35 |
| | Parakeet | 11.42 | 11.90 | 13.72 | 28.23 |
| | Whisper | 12.23 | 12.66 | 15.66 | 25.57 |
| EdAcc | Qwen3 | 10.85 | 10.98 | 14.25 | none (reference has no punctuation) |
| | Parakeet | 12.58 | 12.71 | 14.90 | |
| | Nemotron | 12.73 | 12.95 | 15.11 | |
| | Whisper | 13.24 | 13.41 | 16.51 | |

**Matches.** Benchmark column = `recordings.csv` = each `benchmark.csv` "all" row = technical record 6.1.
CORAAL and Earnings-22 verbatim in `findings/{coraal,earnings22}/benchmark.csv` (26.63, 28.09, 30.31, 34.29;
25.15, 25.34, 28.09, 31.31) are within 0.15 of the stored-score figures above (the CSV has the project's
spacing rules applied; the stored scores do not).

**What moves, and who wins:**

- Project rules against OpenAI's alone: 0.13 to 0.48 points. One order changes: Whisper and Parakeet swap
  on the Supreme Court (5.91 / 5.92 against 5.52 / 5.47), a tie either way. The record's "normaliser choice
  can change the order" (6.1) is true only of that tie.
- Lower case with fillers kept: the order changes on three data sets. Supreme Court: Qwen3, Whisper,
  Nemotron, Parakeet (benchmark: Qwen3, Nemotron, Parakeet, Whisper). CORAAL: Nemotron, Parakeet, Qwen3,
  Whisper. Earnings-22: Parakeet, Qwen3, Whisper, Nemotron (benchmark: Nemotron first). Caution: this rule
  also keeps contractions and does not turn number words into digits, so Nemotron's 5-point jump on
  Earnings-22 is mostly numbers written as spoken, not fillers. No file isolates fillers alone.
- Verbatim: Supreme Court Whisper, Qwen3, Parakeet, Nemotron; CORAAL Parakeet, Qwen3, Nemotron, Whisper;
  Earnings-22 Qwen3, Whisper, Parakeet, Nemotron.
- The best engine of the four differs between the benchmark and verbatim rules in 215 of 258 Supreme Court
  arguments (83%), 181 of 271 CORAAL recordings (67%) and 65 of 125 Earnings-22 calls (52%)
  (`findings/accuracy-bars/per-recording.csv`, 2 December, Nemotron before its repair; computed here).

### A4. Figures in the paper that depend on the choice

**(a) Table 2** (paper.md 344-351; paper-claude.md 333-340). Qwen3, Parakeet and Whisper rows: **match**.
Nemotron row "5.14 | 12.79 | 12.18 | 10.77" is before the 8 December repair: **changes** to
**4.87 | 12.73 | 12.16 | 10.48** (`recordings.csv`; the paper's own [CHECK] mark asks for this). After the
change Nemotron, not Qwen3, is best on Earnings-22 (10.48 against 10.78; the site calls that gap "within
chance"), and the sentence above the table ("about 11 to 12% on the other three data sets") becomes "about
10 to 12%".

Two cautions on Table 2 that come from the rule:

- **Nemotron's CORAAL lead exists only under the "hm" rule.** I counted the words each engine wrote that
  only the project's rule drops (`08-hm-tokens.csv`, from the raw transcripts): Nemotron 18,373 on CORAAL
  (the code's docstring says 18,364; matches within nine) and 1,893 on EdAcc; every other engine 0 to 13
  per data set. If each were counted as an added word, Nemotron would be up to 1.12 points higher on CORAAL
  (about 13.3, third, behind Qwen3 12.75 and Parakeet 13.05) and up to 0.62 higher on EdAcc (about 13.35,
  last of the four). The site says this on the CORAAL page ("it leads only because we count every spelling
  of 'hm' as a filler"). The paper does not. Add a table note: "Nemotron leads on CORAAL only because every
  spelling of "hm" is treated as a filler; counted as words, it would be third."
- **Qwen3's Earnings-22 figure is pulled up by five calls with broken references** (see B6). Without them
  Qwen3 is 9.44 and Nemotron 9.90 (`08-earnings-regions.csv`).

**(b) The flip** (paper.md 21, 353-361): "crowned different engines in 190 of the Court's 258 arguments
(74%)... Under the verbatim rule Whisper is better in 199 arguments and Qwen3 in 58, with one tie."
Numerator: arguments where Qwen3's benchmark rate is below Whisper's and Whisper's verbatim rate is below
Qwen3's. Denominator: all 258. Code: `tools/flip.py`, `findings/flip/per-argument.csv`. Recomputed: 249,
199, 58, 1 tie, 190 (73.6%). **Matches.** The paper already says these are the 6-7 November scores. On
today's files (`accuracy-bars/per-recording.csv`: today's benchmark scores, verbatim from the current
line-up's runs) I get Qwen3 better on the benchmark rule in 248, Whisper better verbatim in 218, Qwen3 in
40, both at once in **208 of 258 (81%)**. "The pattern is the same" **holds**; it is a little stronger.
**Changed wording for the abstract:** "the benchmark rule and a verbatim rule disagree about which of two
leading engines is better in about three quarters of the Court's arguments". "Crown different engines"
reads as all four engines; that figure is 83% and is not what was counted.

"Most of that difference is punctuation and capitals: on the words alone, Qwen3 is closer to the record in
most arguments" (line 359): on the lower-case rule (fillers kept) Qwen3 is better than Whisper in 219 of
258 arguments on the current runs' stored scores (the flip README says "about 238", from older runs).
**Holds.**

**(c) Two references** (paper.md 367-369): "Whisper scores 13.0% against the verbatim one and 7.1% against
the clean one: the same engine, the same audio, nearly half the error rate." These are the 1-10 November
runs (`findings/smoothing/README.md`). Rerunning `litcheck4.py` on today's line-up: **12.83% and 6.80%**
on the lower-case rule (fillers kept), and **9.59% and 6.50%** on the benchmark rule. **Changes** to
"12.8% ... and 6.8%", and the sentence should name the rule ("with capitals and punctuation ignored and
fillers kept"). Under the benchmark rule the drop is a third, not a half. Worth adding, because it is the
paper's point in one line: under the benchmark rule Whisper is the **worst** of the four against the
verbatim reference (9.6; others 7.1 to 8.1) and the **best** against the clean one (6.5; others 9.1 to
10.6).

**(d) 95% accuracy** (paper.md 370-371): "Qwen3 reaches "95% accuracy"... on 78% of the Supreme Court
arguments under the benchmark rule, and on none scored as written." Recomputed from
`accuracy-bars/per-recording.csv`: 77.5% and 0. **Matches; holds.**

**(e) Restarts kept** (paper.md 503-505): Qwen3 69.6%, Nemotron 50.8% [CHECK], Parakeet 44.0%, Whisper
5.4%. `findings/failures/edits/restart-rates.csv`: 69.6, **51.0**, 44.0, 5.4. Nemotron **changes** to
51.0%. Numerator: restarts (a 1-to-3-word repeat inside one turn, found by a rule in `tools/find_edits.py`)
that the engine wrote in full; denominator: all 31,468 in the Court's record.

### A5. Does any engine gain or lose unfairly?

Three effects, in different directions. None is in the paper.

1. **Restarts count, and Whisper drops them by design.** From `restarts-dropped.csv.gz` I counted the words
   each engine lost by writing a restart once (`08-restarts-cost.csv`; each lost word taken as one error):

   | Data set | Qwen3 | Nemotron | Parakeet | Whisper |
   |---|---|---|---|---|
   | Supreme Court, points of error rate | 0.23 | 0.42 | 0.46 | **1.03** |
   | Earnings-22 | 0.31 | 0.31 | 0.25 | **1.19** |
   | EdAcc | 0.28 | 0.15 | 0.47 | 0.79 |
   | CORAAL | 0.16 | 0.07 | 0.09 | 0.41 |

   Without those words the Supreme Court column of Table 2 would read Qwen3 3.89, Nemotron 4.45, Whisper
   4.49, Parakeet 5.01: Whisper moves from last to level with second. On Earnings-22 Whisper would be 11.04
   and pass Parakeet (11.17). So more than half of Whisper's 1.40-point gap to Qwen3 on the Court (0.80
   of it: Whisper's 1.03 less Qwen3's 0.23) is restarts written once. Whether that is "unfair" depends on the
   question: a court record keeps restarts, so for the paper's question it is a real loss. But the paper
   should say that the benchmark rule forgives a dropped "uh" and charges a dropped "we -- we".
2. **Fillers are dropped, which helps the engines that write them.** On the Supreme Court, whose record has
   no fillers, keeping fillers (the lower-case rule) raises Parakeet from 5.9 to 7.9 and Nemotron from 5.3
   to 7.4 (their added words double, 1.2-1.4% to 2.5-2.7% of reference words), and leaves Whisper where it
   was (5.9 to 5.8) and Qwen3 near it (4.6 to 4.9). The benchmark rule spares Parakeet and Nemotron about
   2 points there.
3. **The "hm" rule helps Nemotron alone** (A4a): up to 1.12 points on CORAAL, 0.62 on EdAcc.

OpenAI's own caution, which the paper quotes (line 117), is that the normaliser may be fitted to Whisper's
style. On these data the opposite shows too: the rule's one un-normalised disfluency (restarts) is the one
Whisper removes.

**Verdict:** no figure changes. **Add two sentences** after Table 2, for example: "The benchmark rule is
not neutral between engines. It drops fillers, which spares the engines that write them (about 2 points
for Parakeet and Nemotron on the Court), but it counts a restart written once as missing words, which
costs Whisper about 1 point on the Court and on Earnings-22 and the others 0.2 to 0.5."

### A6. Is the rule compared with a standard one, and do the figures agree with published ones?

- **Against OpenAI's normaliser alone:** yes, `tools/normalizer_audit.py` and the site's "How errors are
  counted" page. 84,183 of 2,284,099 errors under OpenAI's rule are the same words written two ways (3.7%;
  Supreme Court 7.5%; CORAAL 1.6%, Earnings-22 3.0%, EdAcc 1.3%). **Matches** (record 5.2 says "4%" and
  "8%"). Not in the paper; it could be one sentence.
- **Against the Open ASR Leaderboard's:** the README says its copy of the normaliser was read on 22 November
  and credited. No number in the project is scored with the leaderboard's own code. **Could not check**
  beyond that.
- **Against published error rates** (`findings/literature-vs-ours/claims.csv`; ours recomputed here):

  | Published | Ours | Reasonable? |
  |---|---|---|
  | Whisper large-v2 long-form, Earnings-22 12.6%, CORAAL 19.6% (Radford et al. 2022) | large-v3: 12.23%, 16.33% | Yes: newer model; their CORAAL is 231 interviews with snippet preprocessing, ours 271 whole recordings with the interviewer |
  | Whisper on EdAcc 16.4% dev, 19.7% test (Sanabria et al. 2023) | large-v3: 12.58% dev, 13.86% test | Plausible, 4 to 6 points lower: newer model, longer context. Not explained further |
  | OpenAI API 13.1% against verbatim, 6.4% against clean, Earnings-22 Subset 10 (McNamara et al. 2024) | 12.83%, 6.80% | Yes, within 0.4 |
  | Open ASR Leaderboard, short-form average: Qwen3 5.76, Parakeet v3 6.32, Whisper large-v3 7.44; long-form average: Parakeet v3 10.7, Whisper large-v3 11.2 (Srivastav et al. 2025, read from the PDF in `literature/pdfs/`) | Same order on EdAcc and the Court (Qwen3, Parakeet, Whisper); Parakeet ahead of Whisper on CORAAL and Earnings-22 | Order agrees. The paper gives only averages over several data sets, so no figure can be matched one to one |
  | Qwen3 through its maker's own inference code, 12 recordings (`findings/qwen3-official-check.csv`) | Ours 7.36% mean, official 6.92% | Our pipeline is 0.1 to 0.8 points worse per data set (Court 4.70 against 4.59; CORAAL 10.19 against 9.42) |

  Nothing here suggests the scoring is off. The paper's "At its release the best engine scored 19.7%"
  (line 215) follows Sanabria et al.'s own abstract; their Table 1 shows an unnamed commercial engine at
  18.7% on the test set, so "the best open engine" would be safer. **Holds with that one word.**

---

## Part B. Accent and African American English claims

### B0. The list, sorted

| # | Claim | Where | Verdict |
|---|---|---|---|
| 1 | "interviews in African American English, accented conversations" (description of the data) | paper.md 17, 204, 214-218 | Defensible; fix "76 video calls" (B1) |
| 2 | Table 2's CORAAL and EdAcc columns | paper.md 344-351 | Defensible as numbers; Nemotron row stale; add the "hm" note (A4a) |
| 3 | "On CORAAL, Whisper rewrites 23.8% of the African American English grammar features counted into standard English, down to 11.9% for Nemotron" | paper.md 505-506 | Changes: 24.4% and 12.0% (B2) |
| 4 | "that burden would fall hardest on the speakers the engines already handle worst, accented speakers and speakers of African American English (Koenecke et al. 2020)" | paper.md 555-558 | Not defensible as the project's own finding; reword (B3) |
| 5 | "Koenecke et al. (2020) found commercial engines made almost twice as many errors for Black speakers... but before scoring they changed "aks" to "ask" and removed fillers" | paper.md 124-127 | Defensible; checked against the PDF (B4) |
| 6 | Serious share "CORAAL at 2.1% and EdAcc at 1.8%" | paper.md 387-388 | Another agent's item (severity); not audited here |
| 7 | CORAAL by part: "PRV 17-23%, DC 9-18%, ROC 6-10%; gaps beyond chance"; "tape parts 5.6-6.3 points worse" | site `finding-other-studies.html`; `claims.csv`; record 6.1 | Defensible as description, with the confound stated (it is) (B5) |
| 8 | "Men 1.7-2.6 points higher (15-18% higher...); beyond chance for all four engines" | same; record 6.5 | Defensible with a changed wording: the gap is only in the digital parts (B5) |
| 9 | CORAAL interviewee men 1.30 times women; interviewers 1.70 times | record 6.9; audio-conditions README | Defensible as description (B5) |
| 10 | Earnings-22 "Asian (28 calls) 16.3% ... 2.07 (1.57-2.74)"; "Asian-region calls 2.1x English-region" | record section 2 (line 147), 6.9; audio-conditions README | Not defensible as an accent figure; reword (B6) |
| 11 | EdAcc "East and Southeast Asian (24) 16.5% 1.42 (1.13-1.78)... which matches Earnings-22's Asian-region calls"; "other groups not distinguishable" | record line 147, 6.10 item 8 | Defensible with a changed wording (B7) |
| 12 | EdAcc first language: another language 1.05 (0.87-1.27) against English only | record 6.9 | Defensible as written (B7) |
| 13 | EdAcc: conversations with a Jamaican, Nigerian, Kenyan or Indonesian speaker "2.4-3.2 points worse, all engines, beyond chance; L2 speakers as a group are not worse" | site `finding-other-studies.html`; `claims.csv` | Defensible as written; 8 conversations (B7) |
| 14 | "The best engine's word error rate is 4.1% on Supreme Court speech, 10.8% on accented speech and 12.2% on African American Language" | site `finding-speech-types.html`, `finding-best-engine.html` | Defensible as description; the 12.2% rests on the "hm" rule (A4a) |
| 15 | "Engines get 83.7-87.8% of CORAAL words right" beside Jones et al.'s court reporters' 82.9% | site; `claims.csv` (verdict "not comparable") | Defensible only with its "not comparable" verdict, which the site shows. Keep it out of the paper |
| 16 | "Nemotron standardises least on all six common features"; zero copula 37 / 26 / 26 / 17% etc. | record 6.2 | Matches (B2) |

No sentence I found on the site, in the papers or in the technical record says the engines "are biased
against" a group. The wording is descriptive throughout, with one exception (claim 4).

### B1. The data-set descriptions

**Where.** paper.md 214-218: "EdAcc...: 76 video calls, about 36 hours"; "CORAAL: 271 interviews in African
American English, about 161 hours."

**Recomputed** from `recordings.csv`: EdAcc has 76 recordings, 35.6 hours, from **61 conversations** (the
recording names share a conversation number; 122 speakers, two a call). CORAAL has 271 recordings, 160.9
hours, of **221 interviewees** (some interviews are split into two or more files).

**Verdict: changes** to "61 video calls (76 recordings), about 36 hours". CORAAL: "271 recordings of
interviews with 221 speakers" is more exact; "271 interviews" is tolerable.

### B2. African American English grammar rewritten (claims 3 and 16)

**Where.** paper.md 505-506 and paper-claude.md 494-495 (quoted above, with a [CHECK]); record 6.2;
`findings/smoothing/README.md`; site `finding-tidying.html` (examples only, no share).

**Numerator.** Places where the engine wrote the standard-English form. Counted by a Python rule, not a
judge: `tools/find_edits.py`, nine features (zero copula, habitual "be", "ain't", third-person -s, "we
was", double negatives, existential "it", completive "done", "finna"), each with a strict pattern, sorted
into kept / standardised / other. "Other" means misheard or the stretch lost.

**Denominator.** All 6,870 places in the CORAAL references where a rule finds a feature. The whole data
set, no sample. They come from 250 of the 271 recordings and 222 speakers (633 places, 9%, are an
interviewer's). The rule's precision was checked by hand on 30 random places in October (all real), on two
of the eight parts and three engines; not since.

**Recomputed** from `findings/failures/edits/dialect-rates.csv` (component "all") and
`dialect-instances.csv`; ranges resampled by speaker, 2,000 draws (`08-aae-rates.csv`):

| | Whisper | Parakeet | Qwen3 | Nemotron |
|---|---|---|---|---|
| Standardised, of 6,870 | **24.4%** (23.1-26.0) | 19.9% (18.6-21.3) | 18.2% (16.5-19.9) | **12.0%** (10.7-13.4) |
| Kept | 49.9% | 58.3% | 61.0% | 71.8% |
| Standardised, interviewees only (6,237) | 24.4% | 19.7% | 17.7% | 11.8% |
| Standardised, where the words either side were right | 28.8% | 22.0% | 20.1% | 12.8% |
| Standardised, tape parts / digital parts | 27.3 / 22.7% | 22.5 / 18.2% | 19.4 / 17.4% | 14.0 / 10.8% |

Whisper minus Nemotron, same speakers: 12.4 points (11.3 to 13.6). Whisper minus Qwen3 6.3 (5.0 to 7.5).
Parakeet minus Qwen3 1.7 (0.5 to 2.9). The order holds in tape and digital parts and with interviewers
left out. Per-feature shares in record 6.2 (37 / 26 / 26 / 17 and so on) **match**.

**Verdict: changes.** 23.8% and 11.9% are the 11 November count (6,907 places). Today's file gives
**24.4% and 12.0%** of 6,870. This is the "stale AAE figure" that `WHERE-I-LEFT-OFF.md` (line 220) and
record section 10 (row 13) name. Suggested sentence: "On CORAAL, a rule found 6,870 places where the
transcript has one of nine African American English grammar features. Whisper wrote the standard-English
form at 24.4% of them and Nemotron at 12.0%, with Parakeet (19.9%) and Qwen3 (18.2%) between." Keep "a
rule found": nobody has listened, and at about a quarter of the places for Whisper the engine wrote
something else again.

### B3. "The speakers the engines already handle worst" (claim 4)

**Where.** paper.md 555-558, paper-claude.md 544-547: "But that burden would fall hardest on the speakers
the engines already handle worst, accented speakers and speakers of African American English (Koenecke et
al. 2020)."

**What the project's data can and cannot show.**

- CORAAL has only speakers of African American English. `claims.csv` itself says of Koenecke's gap: "we
  have no white-speaker baseline... not comparable".
- Comparing CORAAL (12 to 16%) with the Supreme Court (4 to 5.5%) compares interviews with courtroom
  speech, tape with a courtroom microphone, and a verbatim reference with a cleaned one.
- In EdAcc, speakers whose first language is not English were **not** measurably worse than English-only
  speakers (1.05 times, 0.87 to 1.27; record 6.9), and conversations of two second-language speakers were
  0.6 to 2.0 points *better* than two first-language speakers, within chance (`claims.csv`). Only some
  groups were worse (B7).
- Koenecke et al. (2020) support the African American English half (five commercial engines of 2019). They
  did not study accented or second-language speakers.

**Verdict: holds with a changed wording.** "But that burden would fall hardest on speakers whom earlier
studies found engines serve worst: Koenecke et al. (2020) measured almost twice the error rate for Black
speakers as for white speakers on five commercial engines. My data cannot test that gap, because CORAAL
has no comparison group." Drop "accented speakers" or support it with Sanabria et al. (2023), not with
this project's EdAcc figures.

### B4. The account of Koenecke et al. (claim 5)

Checked against `literature/pdfs/koenecke-2020-racial-disparities-asr.pdf`: average error rate 0.35 for
Black speakers and 0.19 for white (1.84 times: "almost twice" **holds**); "we changed occurrences of the
word 'aks' to 'ask'"; "we removed both filler words ('um', 'uh', 'mm', 'hm', ...) and expletives".
**Holds.** One thing to keep in mind when writing about it: they scored interviewee-only snippets of 5 to
50 seconds; this project scores whole recordings with the interviewer in.

### B5. CORAAL by part, tape, and men against women (claims 7, 8, 9)

**Numerator and denominator.** Errors over reference words on the benchmark rule, pooled within a group of
recordings; every recording, no sample. Groups from the file name (part; `_m_` / `_f_` for the
interviewee's sex) and the CORAAL user guide (tape: DCA, DTA, PRV). Code: `tools/literature_vs_ours/
litcheck.py`; ranges by resampling recordings, 4,000 draws. Differences are tested (a range that leaves
out zero), eight contrasts and four engines, with no correction for the number of comparisons.

**Recomputed** (`08-coraal-groups.csv`, `08-coraal-contrasts.csv`):

| Part | Recordings | Speakers | Hours | Nemotron | Qwen3 | Parakeet | Whisper |
|---|---|---|---|---|---|---|---|
| ROC (2016, digital) | 19 | 14 | 13.2 | 6.41 | 6.84 | 7.07 | 9.64 |
| DCB (2016, digital) | 63 | 48 | 46.1 | 9.41 | 9.77 | 10.16 | 13.19 |
| VLD (digital) | 14 | 12 | 11.5 | 9.44 | 9.60 | 10.11 | 13.63 |
| ATL (digital) | 14 | 13 | 8.6 | 12.67 | 13.41 | 13.78 | 17.75 |
| LES (digital) | 15 | 10 | 8.4 | 13.51 | 12.91 | 13.32 | 18.22 |
| DCA (1968, tape) | 74 | 68 | 34.0 | 14.28 | 15.26 | 15.14 | 18.41 |
| DTA (1966, tape) | 40 | 40 | 25.1 | 15.62 | 16.40 | 17.10 | 19.52 |
| PRV (2004, cassette) | 32 | 16 | 14.0 | 17.45 | 18.82 | 18.95 | 23.33 |

- PRV minus ROC: +11.0 to +13.7 points. Tape minus digital: +5.6 to +6.3. Men minus women: +1.7 to +2.6
  (15.4 to 17.5% higher). **All match** `claims.csv`, the site and the record.
- **Clustering.** The published ranges resample recordings. Several speakers have more than one recording
  (PRV: 32 recordings, 16 speakers). I resampled speakers instead: every range still leaves out zero, a
  little wider (PRV minus ROC, Whisper: 10.7 to 16.5 by speaker, 11.2 to 16.2 by recording; men minus
  women, Nemotron: 0.19 to 3.29 by speaker, 0.27 to 3.20 by recording). So "beyond chance" **holds**, but
  note that Princeville's figure rests on **16 speakers** and Rochester's on 14.

**Confounds, and whether the audio-conditions work changes the story.** Using
`findings/audio-conditions/model-cells.csv.gz` (word counts by recording, engine, who is speaking and the
audio labels), four engines together, ranges resampled by speaker (`08-coraal-clean.csv`):

| Contrast (ratio of error rates) | All words | Interviewee only | Interviewee, clean seconds only | Interviewer only |
|---|---|---|---|---|
| PRV / ROC | 2.62 (2.20-3.12) | 2.67 (2.07-3.41) | **2.75 (2.07-3.59)** | 1.66 |
| DCB / ROC | 1.42 (1.18-1.70) | 1.57 | 1.48 (1.20-1.81) | 0.80 |
| Tape / digital | 1.55 (1.41-1.72) | 1.50 | **1.60 (1.41-1.81)** | 1.41 |
| Men / women | 1.16 (1.04-1.31) | 1.29 | 1.34 (1.18-1.54) | 1.04 |

("Clean" = one speaker, no speaker change, none of the noise, music, speed or quality labels.)

- **The gaps do not shrink when the noisy seconds and the interviewer are taken out.** Princeville has more
  low-noise-ratio words (17.0% against Rochester's 7.8%) and fewer clean ones (55% against 72%), but on
  clean interviewee seconds the ratio is the same or larger. So the labelled audio conditions do not
  explain the site gaps. That is not proof that recording quality is innocent: the README says the noise
  tools are "relative indicators, not calibrated" on tape, and tape bandwidth is not a label. Part, year,
  equipment, town and dialect density still go together. The site says exactly this ("dialect density and
  recording quality cannot be separated here"). **Claim 7 holds as written.**
- **Interviewer speech is counted in every pooled CORAAL figure**, including Table 2. Interviewers speak
  21.4% of CORAAL's reference words (10.5% in ROC, 32.4% in DTA) at about twice the interviewees' error
  rate (20.85% against 10.0% for women and 12.9% for men interviewees; record 6.9's adjusted 1.70
  matches the direction). So "the error rate on African American English speech" is lower than Table 2's
  CORAAL column: on interviewees alone the four engines pool to 11.5%, against 13.6% on all
  words (Nemotron 10.3, Qwen3 10.7, Parakeet 11.1, Whisper 13.9; from `model-cells.csv.gz`). Table 2's header or a note should say "whole recordings, interviewer included". `claims.csv`
  says so; the paper does not.
- **Men against women (claim 8) is a digital-parts result.** In the five digital parts men are 1.8 to 3.5
  points worse (every range leaves out zero). In the three tape parts the gap is 0.3 to 0.8 points and
  every range includes zero. The parts also differ in their mix (DCA has 46 men's recordings and 28
  women's; PRV 12 and 20). **Changed wording** for the site and record: "Men's recordings score 1.7 to 2.6
  points worse than women's overall; the gap is in the five digitally recorded parts (1.8 to 3.5 points)
  and absent in the three tape parts."

No part of 7, 8 or 9 is in either paper draft, so the paper needs no change for them.

### B6. Earnings-22 "Asian region 2.1 times" (claim 10)

**Where.** Record section 2 (line 147): "Earnings-22 Asian-region calls 2.1x English-region"; 6.9's table;
`findings/audio-conditions/README.md`; `adjusted.csv` (Asian 2.074, 1.569-2.740, 28 calls; raw 2.094).
Record 6.1: "Asian-region (Qwen3 18.02, driven by Korean calls where Qwen3 writes Hangul)".

**Numerator, denominator.** A Poisson model's adjusted error rate for calls of companies based in Asia over
that for English-region calls, four engines, interval clustered by call. "Region" is the company's country,
per call; nobody labelled a speaker's accent.

**Recomputed** from `recordings.csv` (`08-earnings-regions.csv`). Five of the 28 Asian-region calls are
ones the record itself lists as broken references (section 4.4): four with Korean speech and an English
interpretation the reference leaves out (4430051, 4463693, 4481766, 4481967) and one truncated reference
(4453076). Their Qwen3 error rates are 61%, 51%, 77%, 27% and 61%.

| Engine | Asian / English, all 28 calls | Without the five (23 calls) |
|---|---|---|
| Qwen3 | 18.02 / 6.77 = 2.66 | 10.82 / 6.77 = **1.60** |
| Nemotron | 2.01 | 1.59 |
| Parakeet | 2.25 | 1.73 |
| Whisper | 1.68 | 1.30 |

Raw rates match the model's raw column. Without the five calls the Asian region sits with Other Romance
(1.5 to 1.8) and Spanish/Portuguese (1.4 to 1.6).

**Verdict: holds only with a changed wording.** "Asian-region calls score about twice English-region ones,
but five of the 28 have references that leave out Korean speech or stop early; without them the ratio is
1.3 to 1.7, the same as the Romance-language regions. Region is the company's country, not a speaker's
accent." The record's sentence that EdAcc's East and Southeast Asian result "matches Earnings-22's
Asian-region calls (2.1 times)" should lose the "2.1 times". Not in the paper.

### B7. EdAcc by first language and accent (claims 11, 12, 13)

**Where.** Record line 147, 6.9 and 6.10 item 8; `findings/audio-conditions/accent-edacc.csv`; site
`finding-other-studies.html` (claim 13 only; the first-language-group table is not on the site's audio
page: `tools/audio_page.py` has no accent section).

**Numerator, denominator.** Adjusted error rate of words spoken by speakers in a first-language group over
that of English-only speakers, from the Poisson model with the audio conditions held fixed; four engines;
all 76 recordings; interval from 300 resamples of recordings (so clustered by recording, which here is the
right unit: two speakers share each call). Groups were made by the project from each speaker's own survey
answer (EdAcc's `linguistic_background.csv`); EdAcc's own standardised accent labels were not released.

**Recomputed.** `accent-edacc.csv` matches the record's table to the digit. I could not refit the model
(not attempted; the notebook asserts its 60 ratios), but the raw rates recompute from `model-cells.csv.gz`:

| Group | Speakers | Recordings | Raw rate | Raw ratio to English-only (11.27%) | Clean seconds only | Adjusted (file) |
|---|---|---|---|---|---|---|
| East and Southeast Asian | 24 | 15 | 16.36% | 1.45 | 1.47 | 1.42 (1.13-1.78), p 0.002 |
| African | 12 | 13 | 13.98% | 1.24 | 1.16 | 1.17 (0.97-1.41) |
| Caribbean | too few | 3 | 14.34% | 1.27 | 1.33 | not estimated |
| Romance | 27 | 20 | 11.71% | 1.04 | 0.99 | 1.02 |
| South Asian | 13 | 12 | 11.07% | 0.98 | 0.98 | 0.96 |
| Slavic and Baltic | 15 | 10 | 10.93% | 0.97 | 0.89 | 0.93 |
| Arabic and Hebrew | 3 | 5 | 9.34% | 0.83 | 0.81 | 0.77 (0.62-0.96), p 0.017 |
| English only | 20 | 15 | 11.27% | 1 | 1 | 1 |

- **Noise is not the story here either:** raw 1.45, adjusted 1.42, clean seconds 1.47.
- Six groups were tested with no correction. East and Southeast Asian survives one (0.002 x 6 = 0.014).
  Arabic and Hebrew does not, and rests on 3 speakers.
- "Other groups not distinguishable" (record line 147) is not quite what the table shows: Arabic and
  Hebrew's interval leaves out 1, on the low side.
- The comparison group is 20 "English only" speakers who themselves include Scottish, Irish, American,
  Jamaican and Indian English. The record says so.
- Claim 13 (conversations with a Jamaican, Nigerian, Kenyan or Indonesian speaker): recomputed from
  `recordings.csv` and EdAcc's survey file: 11 speakers, 8 conversations, 11 recordings, against 65
  recordings (53 conversations). Qwen3 +2.43, Whisper +3.23, Parakeet +3.05, Nemotron +3.21 points.
  **Matches** (+2.4, +3.2, +3.0, +3.2). Resampling conversations instead of recordings, every range still
  leaves out zero (Qwen3 +0.6 to +4.7). Eight conversations, four varieties pooled, chosen because
  Sanabria et al. named them: fine as "we see it", thin as a finding of its own.

**Verdict.** Claim 12 **holds as written**. Claim 13 **holds as written** (the site states "only 8
conversations"). Claim 11 **holds with a changed wording:** "Speakers whose first language is East or
Southeast Asian (24 speakers, 15 recordings) had about 1.4 times the error rate of English-only speakers
(1.13 to 1.78), with or without the audio conditions held fixed. No other group was reliably higher. The
groups are the project's own, made from each speaker's survey answer, and six were compared with no
correction." Descriptive only: this says nothing about why.

None of this is in either paper draft. If Noah adds an accent sentence to the paper, the one above is the
one the data support.

### B8. What is stale, in one place

| Figure | In the drafts | Now | Source |
|---|---|---|---|
| African American English features standardised, Whisper / Nemotron | 23.8% / 11.9% | 24.4% / 12.0% | `failures/edits/dialect-rates.csv` |
| Table 2, Nemotron | 5.14 / 12.79 / 12.18 / 10.77 | 4.87 / 12.73 / 12.16 / 10.48 | `recordings.csv` |
| Restarts kept, Nemotron, Supreme Court | 50.8% | 51.0% | `failures/edits/restart-rates.csv` |
| Whisper against the two Earnings-22 references | 13.0% / 7.1% | 12.8% / 6.8% | `litcheck4.py`, rerun here |
| The flip | 190 of 258 (74%); 199 / 58 / 1 | matches its file; on today's files 208 (81%); 218 / 40 | `flip/per-argument.csv`; `accuracy-bars/per-recording.csv` |

The audio-conditions work did not make any accent or African American English figure stale. It added the
interviewee and interviewer split (B5) and the first-language groups (B7), and it shows the gaps are not
the labelled noise.

---

### Corrections to the technical record

1. **Section 1, terms table, "Benchmark rule"** (line 67). Old: "WER after OpenAI's Whisper English text
   normaliser (lower case, no punctuation, contractions and spellings standardised, "um"/"uh" removed). How
   leaderboards score." New: add "followed by the project's own rules (5.2), including treating every
   spelling of "hm" as a filler. Leaderboards use OpenAI's normaliser without these."
2. **5.2, table, Benchmark row.** Add: ""mm-hmm", "mhm" and "uh-huh" are turned into one counted word by
   the alternates list (OpenAI's alone drops "mm-hmm" and "mhm"); this adds 10,411 reference words on CORAAL
   and is why CORAAL's rates are 0.30 to 0.40 points higher under the project's rules than under OpenAI's
   alone. Restarts and cut-off words are counted."
3. **5.2, `wer_leaderboard` row and 6.1 "Normaliser choice can change the order".** Old: "Under OpenAI's
   normaliser alone CORAAL WERs are lower than under ours (Nemotron 11.76 vs 12.16) and Supreme Court ones
   higher (Qwen3 4.56 vs 4.12)". New: add "("OpenAI's alone" in `normalizer/counts.csv` still has the "hm"
   rule and whole number phrases.) The only order that changes is Whisper and Parakeet on the Supreme Court
   (5.91 / 5.92 against 5.52 / 5.47), a tie either way. Without the "hm" rule Nemotron would be up to 1.12
   points higher on CORAAL (18,373 such words) and 0.62 on EdAcc (1,893), third on CORAAL and last of four
   on EdAcc."
4. **6.1, "Every engine is 2.4-2.9 times worse as a record than on the benchmark rule (`WHERE-I-LEFT-OFF.md`,
   October terms)".** New: "On the four main terms, pooled, from the current runs' stored scores: Whisper
   14.29 against 5.52 (2.6 times), Parakeet 16.84 against 5.47 (3.1), Qwen3 15.22 against 4.12 (3.7),
   Nemotron 17.94 against 4.87 (3.7, after the repair)."
5. **6.1, "Supreme Court has no current pooled verbatim table"** and section 10 row 6 and "Not pinned
   down". New: "Pooled verbatim from the line-up runs' stored `results/scores.csv` (Nemotron's written 8
   December, after the repair): Whisper 14.29, Qwen3 15.22, Parakeet 16.84, Nemotron 17.94 (means 14.26,
   15.27, 16.89, 17.92). `findings/overnight-audit/08-wer-by-rule.csv`."
6. **6.1, "The winner flips"**. Add: "On today's benchmark scores and the current runs' verbatim scores
   (`accuracy-bars/per-recording.csv`): Qwen3 better on the benchmark rule in 248, Whisper better verbatim
   in 218, both in 208 of 258 (81%). The best of the four engines differs between the rules in 215 of 258
   arguments."
7. **6.1, new paragraph after the table.** "What the benchmark rule charges for: restarts written once cost
   Whisper 1.03 points on the Supreme Court and 1.19 on Earnings-22 (Qwen3 0.23 and 0.31, Nemotron 0.42 and
   0.31, Parakeet 0.46 and 0.25); dropping fillers spares Parakeet and Nemotron about 2 points on the
   Supreme Court (lower-case rule 7.90 and 7.39 against 5.92 and 5.32 under OpenAI's alone)
   (`findings/overnight-audit/08-restarts-cost.csv`, `08-wer-by-rule.csv`)."
8. **6.1, "Two human references"**. Add the benchmark-rule figures already in `claims.csv`: "On the
   benchmark rule Whisper is 9.6% against the verbatim reference (worst of four; others 7.1 to 8.1) and
   6.5% against the clean one (best; others 9.1 to 10.6)."
9. **Section 2, line 147, and 6.9, Earnings-22 region.** Old: "Earnings-22 Asian-region calls 2.1x
   English-region". New: "Earnings-22 Asian-region calls 2.1x English-region, 1.3-1.7x without the five
   calls whose references are broken (four Korean-interpretation calls and 4453076)". In 6.10 item 8, drop
   "which matches Earnings-22's Asian-region calls (2.1 times)" or give the 1.3-1.7.
10. **Section 2, line 147.** Old: "other groups not distinguishable". New: "no other group reliably higher
    (Arabic and Hebrew, 3 speakers, lower: 0.77, 0.62-0.96); six groups, no correction".
11. **6.5, "CORAAL men 1.7-2.6 points worse than women"**, and 6.9. Add: "the gap is in the five digital
    parts (1.8 to 3.5 points) and absent in the three tape parts (0.3 to 0.8, ranges include zero);
    resampling the 221 speakers instead of the 271 recordings, every overall range still leaves out zero."
12. **6.9, limits paragraph.** Add: "Taking out the interviewer and every labelled condition does not
    shrink the CORAAL gaps: Princeville against Rochester is 2.62 times on all words and 2.75 on
    interviewees' clean seconds; tape against digital 1.55 and 1.60. Interviewers speak 21.4% of CORAAL's
    reference words (10.5% in ROC to 32.4% in DTA), so every pooled CORAAL figure includes them."
13. **4.1, EdAcc row.** "76 (dev 36, test 40)" recordings: add "from 61 conversations". CORAAL row: add
    "221 interviewees".
14. **Section 10, row 13.** Still right (24.4 / 12.0); add that both paper drafts still print 23.8 / 11.9.

### Could not check

- The Poisson model behind `adjusted.csv` and `accent-edacc.csv` was not refitted (it needs the audio
  work's environment; the notebook asserts its ratios). I checked its raw rates only.
- The rule that finds African American English features was not re-read case by case; its only hand check
  is 30 places from October on two parts and three engines.
- Fillers alone: no stored score keeps fillers and still expands contractions and numbers, so the filler
  effect cannot be separated from those in the lower-case column. Rescoring would settle it; I did not
  rescore 2,920 transcripts.
- The "up to 1.12 points" for Nemotron's "hm" words assumes each would be an added word; some would line
  up against a reference "Mm". A rescoring with the rule off would give the exact figure.
- The restart cost assumes each lost word is one error under the benchmark rule.
- Published per-data-set figures from the Open ASR Leaderboard: the paper on disk gives averages only, and
  I made no network request.
- Whether the Open ASR Leaderboard's normaliser differs from OpenAI's in ways that matter here: only the
  README's note that it was read on 22 November.
- The serious-error shares for CORAAL (2.1%) and EdAcc (1.8%) at paper.md 387-388 belong to the severity
  item and were not audited here.
- Whether tape bandwidth or dialect density explains the Princeville gap: no data in the project can
  separate them.

---

# Report 9 and 10: the model comparison, and today's batch

*Unchanged from `findings/overnight-audit/parts/09-10-models-retrain.md`, with headings moved down one level.*

## Items 9 and 10: the fitted models, and the severity model after the larger sample

Audit of 10-11 December 2026. Script: `tools/audit_overnight_models.py` (steps `data`, `draw`, `item9`,
`item10`, `pairs`, `h14`, `card`). Tables: `findings/overnight-audit/09-*.csv` and `10-*.csv`. Processor
only; no graphics card, no network, no paid call. Nothing existing was changed.

### Summary

- **The paper (`final-paper/paper.md`) makes no claim from the severity model and none about a random
  forest.** Its severity figures are all the judge's own answers on the sample. So nothing in the paper
  has to change because of items 9 or 10b-c. The model-based claims live in `findings/severity/README.md`
  and the technical record (5.9, 6.4, 6.8, the S1 row in section 3).
- **Item 9.** The severity model was never set against a random forest: the candidates were a depth-4
  tree and a logistic regression. The project's two real forest-against-logistic comparisons (hypothesis
  14's combining model, and the card-picking models) were fair, and both orders survive my own grouped
  cross-validation. On the severity sample a forest, run here for the first time, is a little better than
  the logistic regression (both draws: area under the curve 0.925 against 0.918; log loss 0.65 against
  0.71), so "logistic regression was chosen" should read "the better of the two tried".
- **Item 10a.** The second draw is exactly what the code says. Every check passes (counts per cell, no
  sentence in both draws, weights add up to the 987,291 error sentences).
- **Item 10b.** I reproduce the reported check exactly (area under the curve 0.896, 0.847 to 0.941). On
  the second draw, which the frozen model never saw, it scores 0.89 (0.86 to 0.92); on the part from
  recordings it never trained on, 0.87 (0.82 to 0.92). **The "0.90" holds.**
- **Item 10c: what does not hold.** The frozen model says too many errors are serious (2.4% of all error
  sentences; the judge says 1.9%), so its **per-hour figures are too high** on CORAAL (17.3 to 21.5; judged
  11.9 to 17.9) and Earnings-22 (10.5 to 12.8; judged 6.1 to 10.9). **"By the model Qwen3 is lowest on all
  four data sets" should be cut**: on 15,893 judged sentences Qwen3 is lowest only on EdAcc, and on the
  Supreme Court Whisper is lower (1.5 against 3.2 an hour). Refitting on both draws fixes the level but
  not the ordering: the model still cannot see the one engine difference the judge's answers show.

Carried caveats: Nemotron's pools and factors are of its 5 December transcripts; only Sonnet judged the
second draw; no range here includes the judge's own inconsistency (about one sentence in eight changes
level when asked again).

---

### Which model is "the severity model"

Worked out before computing anything.

| | |
|---|---|
| Code | `tools/severity.py`: `factors`, `make`, `train`, `fit`, `check`, `score`, `summary` |
| Algorithm | Multinomial logistic regression on standardised inputs (`StandardScaler` then `LogisticRegression(max_iter=5000, C=1.0)`), five classes (levels 0 to 4). "Serious chance" = P(level 3) + P(level 4) |
| Features (24) | sentence distance, passage distance, negation on one side, contradiction chance, number on one side, name differs, words swapped / missing / added, content words swapped / missing / added, sentence length, engine wrote nothing, under half written, 1-to-3-word sentence, four failure-search flags, four data-set flags. Not the engine's name (`chosen.json`) |
| Label | Sonnet 5.5's level, prompt 0.4, a minute of context, thinking on |
| Training rows | The explore half of the first draw: 1,504 sentences, with sample weights scaled to average 1 |
| Selection | 5 folds over whole recordings on the explore half, weighted log loss, grid of four (tree depth 3 and 4; logistic C 0.1 and 1.0) times two training sets (`cv.csv`). Logistic C=1.0 on the sample alone won: 0.7524 against 0.8491 for the best tree |
| Validation | Frozen (commit 767213d), then scored once on the confirm half of the first draw (1,504 sentences, other recordings): `check-confirm.csv` |
| Used for | `profile-by-engine.csv` (serious errors per hour by the model), `factors.csv`, the per-engine rows of `weighted-error-rate.csv` |

Where it is reported: `findings/severity/README.md` lines 62-66 and 397-417; `hypothesis-tests.md` lines
1257-1261 (plan) and 1412-1417 (result); technical record 5.9 (lines 630-639), 6.4 (lines 1083-1091), 6.8
(line 1351) and the S1 row (line 219). **Not in `paper.md` or `paper-claude.md`** (searched for "model",
"logistic", "forest", "0.90", "by the model": the only logistic regression in the paper is the word-level
error model of section 3.5, which is another agent's). Not on the site's severity page.

---

### Item 9. Random forest against logistic regression

#### 9.1 The severity model: no forest was ever tried

1. **Where claimed.** Technical record 5.9: "Candidates: a depth-4 decision tree (>= 50 per leaf) and a
   multinomial logistic regression; chosen by 5-fold cross-validation over whole recordings on the explore
   half by weighted log loss. **Chosen: logistic regression on the sample alone**". Same in
   `findings/severity/README.md` ("The check") and `hypothesis-tests.md` line 1412. No file compares the
   severity model with a random forest. Not in the paper.
2. **Numerator.** Weighted log loss of the model's five level chances against Sonnet's level, on held-out
   sentences (`severity.py`, `log_loss`).
3. **Denominator.** The 1,504 explore-half sentences of the first draw, a stratified sample (see 10a),
   weighted by pool over drawn.
4. **Was the tree-against-logistic comparison fair?** Yes, read from `fit()`:
   same rows; same 24 inputs; the same five folds, made by shuffling whole recordings (a recording is
   never on both sides); same measure; both fitted with the sample weights and scored with them. The one
   soft spot: the setting (two per model) was picked on the same folds that give the reported score, so
   0.7524 is the best of eight and a touch optimistic. That does not reach the headline, because the
   frozen model was then scored once on the confirm half. `cv.csv` itself I did not rerun (see "Could not
   check").
5. **The new comparison** (`item9`; `09-severity-cv-summary.csv`, every fold in `09-severity-cv-folds.csv`).
   One cross-validation for both models: `StratifiedGroupKFold`, 5 folds grouped by recording (data set
   plus recording), stratified on serious or not, seeds 11, 22, 33, 44, 55, so 25 folds. Same rows, same 24
   inputs, same folds, same sample weights in fitting. Logistic: the reported recipe, C=1.0. Forest: 500
   trees, at least 5 sentences in a leaf, square-root of the inputs per split. "Pooled difference" is on
   each sentence's out-of-fold chance averaged over the five seeds, with a 95% range from resampling
   recordings.

   **The reported recipe (five levels, weighted fit), scored with the sample weights:**

   | | Forest (mean ± SD over 25 folds) | Logistic | Forest minus logistic, pooled (95%) | Folds forest better |
   |---|---|---|---|---|
   | *First draw: 3,008 sentences, 674 recordings, 175 serious* | | | | |
   | Area under the curve | 0.928 ± 0.022 | 0.905 ± 0.041 | +0.024 (0.004 to 0.043) | 21 of 25 |
   | Average precision | 0.228 ± 0.073 | 0.232 ± 0.088 | -0.019 (-0.103 to 0.056) | 14 |
   | Brier score | 0.0178 ± 0.0059 | 0.0182 ± 0.0062 | -0.0002 (-0.0013 to 0.0011) | 16 |
   | Log loss, five levels | 0.692 ± 0.043 | 0.741 ± 0.045 | -0.049 (fold mean) | 25 |
   | *Both draws: 15,893 sentences, 724 recordings, 933 serious* | | | | |
   | Area under the curve | 0.925 ± 0.021 | 0.918 ± 0.023 | +0.007 (-0.000 to 0.014) | 19 |
   | Average precision | 0.305 ± 0.046 | 0.268 ± 0.044 | +0.034 (0.005 to 0.064) | 22 |
   | Brier score | 0.0157 ± 0.0020 | 0.0159 ± 0.0021 | -0.0002 (-0.0004 to 0.0001) | 20 |
   | Log loss, five levels | 0.653 ± 0.015 | 0.709 ± 0.016 | -0.056 (fold mean) | 25 |

   **The same, scored with every sentence counting once (unweighted):**

   | | Forest | Logistic | Pooled difference (95%) | Folds forest better |
   |---|---|---|---|---|
   | First draw: area under the curve | 0.881 ± 0.021 | 0.859 ± 0.021 | +0.021 (0.008 to 0.035) | 24 |
   | First draw: average precision | 0.332 ± 0.066 | 0.294 ± 0.051 | +0.023 (-0.029 to 0.081) | 17 |
   | First draw: Brier | 0.0483 ± 0.0010 | 0.0487 ± 0.0027 | +0.0003 (-0.0022 to 0.0031) | 16 |
   | Both draws: area under the curve | 0.905 ± 0.012 | 0.889 ± 0.012 | +0.015 (0.011 to 0.020) | 24 |
   | Both draws: average precision | 0.412 ± 0.032 | 0.326 ± 0.031 | +0.085 (0.059 to 0.112) | 25 |
   | Both draws: Brier | 0.0444 ± 0.0010 | 0.0459 ± 0.0015 | -0.0014 (-0.0024 to -0.0005) | 23 |

   **Fitted to "serious or not" directly, each model's setting picked inside the training folds** (a
   3-fold grouped split of the training rows only; C from 0.01, 0.1, 1, 10; leaf size from 1, 5, 20, 50),
   scored with the weights:

   | | Forest | Logistic | Pooled difference (95%) | Folds forest better |
   |---|---|---|---|---|
   | First draw: area under the curve | 0.928 ± 0.036 | 0.883 ± 0.067 | +0.044 (0.020 to 0.075) | 24 |
   | First draw: average precision | 0.301 ± 0.083 | 0.243 ± 0.091 | +0.047 (-0.015 to 0.115) | 21 |
   | First draw: Brier | 0.0170 | 0.0182 | -0.0011 (-0.0021 to -0.0000) | 22 |
   | Both draws: area under the curve | 0.920 ± 0.024 | 0.907 ± 0.031 | +0.013 (0.002 to 0.027) | 20 |
   | Both draws: average precision | 0.332 ± 0.049 | 0.256 ± 0.040 | +0.070 (0.037 to 0.101) | 25 |
   | Both draws: Brier | 0.0153 | 0.0166 | -0.0013 (-0.0017 to -0.0008) | 25 |

   Fitting without the sample weights gives the same order (in the file). The spread across the five
   seeds is small beside the spread across folds (for the both-draws area under the curve, the seed means
   of the difference run +0.004 to +0.011).
6. **Verdict: there is no forest claim to survive; the new finding is that a forest is a little better.**
   On every measure in every arrangement the forest is level with or ahead of the logistic regression,
   and on the plan's own measure (weighted log loss) it wins all 25 folds. Had a forest been a candidate,
   the plan's rule would have picked it. The gain at ranking serious sentences is small: about 0.01 to
   0.02 of area under the curve once both draws are in, and the calibration (Brier) is the same. I would
   **not** refit and refreeze for the paper: the paper does not use the model, and (10c below) a better
   ranker would not fix what is wrong with the model's engine figures. **Wording for the record:** "the
   better of the two models tried (a shallow tree and a logistic regression); a random forest, tried on
   11 Dec in the overnight audit, does slightly better (area under the curve 0.925 against 0.918 on both
   draws) and was not adopted."

#### 9.2 Hypothesis 14's combining model: forest 3.68 against logistic 3.74

1. **Where claimed.** `hypothesis-tests.md` lines 1142-1147: "Cross-validation (5 folds of whole
   arguments; errors per 100 words of the combined transcript): ... logistic regression 3.74; boosted
   trees 3.69; **random forest 3.68**. The forest (300 trees, at least 50 candidates in a leaf, margin 0)
   is 'the model' by the plan's rule". Technical record line 213 (H14 row) and 5.11. Not in the paper.
2. **Numerator.** Wrong, left-out and added words of the combined transcript, counted by the project's
   own alignment (`combine_model.py`, `score`), when each disputed slot takes the candidate the model
   gives the highest chance.
3. **Denominator.** Reference words of the 130 explore-half Supreme Court arguments, all of them, no
   sample: 123,084 disputed slots, 261,399 candidates, 43.0% right (I count the same).
4. **Fair?** Yes. Read from `cross_validate()`: both models get the same 261,399 rows, the same 24 inputs,
   the same folds (whole recordings shuffled once, seed 1201), the same measure, no weights for either.
   Two settings per model and four margins were written in the tool before the run. **The reported score
   is the best of the grid on the same folds, not a nested choice**, for both models alike; it hardly
   matters (logistic 3.7432 or 3.7435; forest 3.680 or 3.691). The forest was then frozen and tested on
   October Term 2016, where the logistic regression was not scored, so "forest beats logistic" rests on
   the cross-validation only.
   **Recomputed** (`h14`; `09-h14-summary.csv`):
   - From `findings/combine/model/cv-recordings.csv`: forest 3.680, logistic 3.743. **Matches.** Recording
     by recording, the forest makes 1.7% fewer errors than the logistic regression (1.2% to 2.4%, resampling
     recordings) and is better in 102 of 130 arguments, worse in 26.
   - The project's saved out-of-fold chances, per candidate ("is this the record's word?"), on its own
     folds: area under the curve 0.892 against 0.879; average precision 0.862 against 0.841; Brier 0.130
     against 0.137. Forest ahead in 5 of 5 folds on each.
   - My own grouped cross-validation (5 folds by recording, 3 seeds, the project's chosen settings): area
     under the curve 0.892 ± 0.007 against 0.879 ± 0.006, difference +0.0125 (SD 0.003 over folds, seed
     means +0.012 to +0.013), 15 of 15 folds; average precision +0.020, 15 of 15; Brier -0.006, 15 of 15.
     No sample weights exist here, so there is no weighted version.
5. **Verdict: holds.** The forest is better than the logistic regression, by a small, steady margin (about
   1.7% fewer errors; 0.012 of area under the curve). The project's own conclusion already says the whole
   learned model is "not worth it" against the trust table.
6. **Record.** One clarification (see the list at the end).

#### 9.3 The card-picking models: forest against logistic

1. **Where claimed.** `findings/screening/card-model-v3.md` line 9: "v3 logistic 0.62, v3 random forest
   0.70 ... On all rated spots: ... best v3 (v3 random forest) 0.69", with the table at lines 35-36 (all
   rated, within data set: logistic 0.687 ± 0.012, forest 0.695 ± 0.010; overall 0.720 and 0.737).
   `card-model-ensemble.md` (525 spots): logistic 0.707, forest 0.686 on all rated; 0.654 and 0.700 on the
   card spots. The site (`site/ai.html` and the data-set pages, through `tools/site_stats.py` line 628)
   says only that four models were "averaged". `site-decisions.md`, 20 Nov: "which one won changed between
   batches, so the site averages four of them". Not in the paper.
2. **Numerator.** Noah's own 1-to-5 rating by ear, "rated 4 or 5" as the target. A human rating, read
   here in totals only.
3. **Denominator.** The spots Noah rated, not a random sample of anything (most were picked by the old
   ordering). In `card-features-v3.csv` today: 451 rated spots outside the held-out picks, 167 rated 4 or
   5, 276 recordings (the v3 report says 438 and 164; it was written earlier).
4. **Fair?** Yes: `card_model_v3.cross_validate` gives both the same rows, the same 53 inputs, the same
   `StratifiedGroupKFold` folds grouped by recording, 20 seeds, fixed settings (nothing tuned on the test
   folds), no weights in the fit. The area under the curve is counted within each data set on the pooled
   out-of-fold scores of one repeat.
   **Rerun** (`card`; `09-card-summary.csv`; my own folds, 5 by recording, 20 seeds, per-fold scores,
   unweighted): area under the curve 0.745 ± 0.047 (forest) against 0.705 ± 0.051 (logistic), difference
   +0.040 (SD 0.038), forest ahead in 87 of 100 folds; within data set 0.720 against 0.683 (+0.038, 79 of
   100); average precision 0.674 against 0.618 (86 of 100); Brier 0.194 against 0.208 (87 of 100). Same
   direction as reported, somewhat wider than the report's +0.008 (13 more rated spots; per-fold scoring).
5. **Verdict: holds in cross-validation, and the project already does not lean on it.** On the two
   held-out batches the order flipped (`card-model-v3-test.md`: logistic 0.947, forest 0.716 on 74 spots;
   `card-model-v3-test-blind40.md`: logistic 0.810, forest 0.952 on 37 spots), with 17 and 7 spots rated
   4 or 5. With 451 hand-picked rated spots, "the forest is the best model" is not a result; "the fitted
   models beat the old order and none clearly beats another" is. That is what the site decision says.
6. **Record.** No change needed.

---

### Item 10. The larger judged sample and the severity model

#### 10a. How the second sample was drawn, and whether the draw is what the code says

1. **Where claimed.** `hypothesis-tests.md` lines 1908-1935 (plan) and 1937-1976 (results);
   `findings/severity/README.md` "The larger sample"; technical record 6.4 (lines 1126-1165). Not in the
   paper, which reports the first draw only ("a random sample of 3,008 error sentences").
2. **How it was drawn** (`tools/severity.py`, `sample_more`, read line by line):
   - **Pool.** Every sentence pair with an error (status not "same") of the four main engines on the four
     data sets, in the explore or confirm half: 987,291, from the sentence tables of 5 December on
     `D:/scotus-corpus/experiments/severity/`. The tool stops if any pool size differs from the first
     draw's; none did.
   - **Strata.** 4 data sets x 4 engines x 2 halves x 4 groups = 128 cells. Groups are made from the
     factors alone (`group_of`): B the engine left it out wholly or mostly; A a negation with a
     contradiction, or a number on one side; C past the 0.0917 embedding line; D the rest; first match in
     the order B, A, C.
   - **Size.** 1,000 per data set and engine with both draws together, so 500 a half, in the first
     draw's shares 22:15:25:32: A 117, B 80, C 133, D 170. The first draw had 22, 15, 25, 32, so the second
     adds 95, 65, 108, 138 a cell: 812 per data set and engine, 12,992 in all. No pool ran out.
   - **Seed and method.** `np.random.default_rng(1202)` (the first draw's 1201 plus 1); within each cell,
     `rng.choice` without replacement from the pool **less the sentences already drawn**. Case numbers
     follow on from the first draw in a shuffled order. No new controls, none for Noah.
   - **Stale cases.** 107 drawn sentences whose words in today's transcripts share under half their
     tokens with the 5 December table's text were left out of the case list and marked "stale" in the
     weights file: 94 Nemotron (45 on Earnings-22, 31 on the Supreme Court, 9 each on CORAAL and EdAcc), 13
     others. 12,885 cases were sent.
   - **What the judge saw.** The case list carries 6 words either side of the sentence, but the request
     shows the judge the reference for 30 seconds either side with speaker names and the engine's text for
     the same minute, the sentence marked (`judge_failures.py`, `WINDOW = 30.0`, variant "minute"). Prompt
     0.4, the meaning question, thinking on at "medium", 16,384 output tokens allowed: identical in the
     request logs of both draws. Mean input 2,316 tokens a request in the first draw and 2,320 in the second.
   - **Weights.** Two draws without replacement from one pool are one draw of both sizes, so each judged
     sentence's weight is its cell's pool over the cell's judged sentences in both draws (stale ones not
     counted): `sample-weights-v2.csv`.
3. **Checks** (`draw`; `10-draw-checks.csv`, `10-draw-cells.csv`). All pass:
   - 3,008 first-draw sentences and 100 controls carried over unchanged; 12,992 drawn now; 107 stale, 94
     of them Nemotron's; 12,885 in `sentences-v2.csv`, the same case ids as the weights file's.
   - No sentence (data set, recording, engine, sentence number) appears twice; none of the second draw is
     a first-draw sentence or a first-draw control; no case id is shared.
   - All 128 cells: the rows' own counts equal `sample-counts-v2.csv`; one pool and one weight per cell;
     weight = pool / judged rows; pools and first-draw counts equal `sample-counts.csv`.
   - Every data set, engine and half has exactly 500 in the list before the stale ones are taken out; no
     group is over or under its target.
   - The weights of the judged rows add up to the pool in every cell, and to 987,291 in all (the first
     draw's own weights also add up to 987,291).
   - 12,885 valid answers, none invalid, one per case sent.
4. **Verdict: holds.** The draw is what the plan and the code say. Three things to say beside it:
   - **Stale sentences are treated as missing at random within their cell.** They are not: they are the
     stretches where Nemotron had broken down. Nemotron's second-draw figures therefore describe its 5
     December transcripts less those stretches (the plan says so). It touches 94 of about 4,000 Nemotron
     sentences, most on Earnings-22 (45 of 1,000).
   - **The two draws treat Nemotron differently.** First-draw Nemotron sentences were judged on 5 December
     on the unrepaired transcripts and are all kept; second-draw ones were checked against the repaired
     transcripts, and the minute of context the judge read is from the repaired ones.
   - **The model's factors are of 5 December for every sentence**, both draws.
5. **Recomputed shares** from the answers with the v2 weights (in `10-per-hour.csv`): all data 1.90%,
   Supreme Court 1.35%, CORAAL 1.96%, EdAcc 1.92%, Earnings-22 3.00%. **Matches** the README's table.

#### 10b. The severity model three ways

Same 24 factors, same algorithm (multinomial logistic regression, C=1.0, weighted fit). Ranges are 95%
from resampling whole recordings (1,000 resamples; the project uses 2,000). "Weighted" figures use the
sample weights, so they stand for all error sentences; "unweighted" counts each judged sentence once.
`10-retrain-metrics.csv`.

**First draw only: do I match the reported figures?** Yes. My refit of the explore half gives the frozen
`model.joblib`'s chances to within 0.0007 (solver noise), and on the confirm half:

| | Reported (`check-confirm.csv`) | Mine |
|---|---|---|
| Area under the curve, serious or not | 0.8963 (0.8466 to 0.9419) | 0.8963 (0.8466 to 0.9409) |
| Within one level of Sonnet | 0.9615 | 0.9615 |
| Same level | 0.6796 | 0.6796 |
| Serious share, model | 2.17% | 2.17% |
| Serious share, judged | 1.67% | 1.67% |
| Serious per hour, 16 cells (`profile-by-engine.csv`) | 2.8777 ... 21.4958 | the same to four places, all 16 |

**Every arrangement:**

| Model | Trained on | Tested on | Sentences (serious) | Area under the curve | Average precision | Brier | AUC, unweighted |
|---|---|---|---|---|---|---|---|
| Frozen | first draw, explore half (1,504) | first draw, confirm half (**the reported check**) | 1,504 (88) | 0.896 (0.847-0.941) | 0.168 (0.111-0.285) | 0.0157 | 0.839 |
| Frozen | same | **second draw, confirm half: new sentences from recordings it never trained on** | 6,435 (392) | **0.871 (0.823-0.915)** | 0.203 (0.158-0.259) | 0.0183 | 0.867 |
| Frozen | same | second draw, explore half: new sentences, same recordings | 6,450 (366) | 0.917 (0.878-0.946) | 0.269 (0.186-0.367) | 0.0145 | 0.881 |
| Frozen | same | **second draw, all** | 12,885 (758) | **0.891 (0.860-0.923)** | 0.233 (0.187-0.294) | 0.0164 | 0.874 |
| Same recipe | first draw, both halves (3,008) | second draw, all (same recordings) | 12,885 (758) | 0.907 (0.882-0.932) | 0.268 (0.228-0.319) | 0.0157 | 0.891 |
| Same recipe | both draws, explore half (7,954) | both draws, confirm half | 7,939 (480) | 0.901 (0.872-0.930) | 0.246 (0.200-0.303) | 0.0169 | 0.883 |
| Same recipe | first draw, grouped cross-validation | each fold in turn | 3,008 (175) | 0.902 (0.869-0.935); folds 0.906 ± 0.041 | 0.210; folds 0.232 ± 0.089 | 0.0178 | 0.863 |
| Same recipe | **both draws, grouped cross-validation** | each fold in turn | 15,893 (933) | **0.917 (0.896-0.936)**; folds 0.918 ± 0.023 | 0.266 (0.229-0.305); folds 0.268 ± 0.044 | 0.0159 | 0.890 |

Grouped cross-validation is 5 folds by recording, seeds 11 to 55; the pooled figure is on each sentence's
out-of-fold chances averaged over the seeds. The two halves share no recording (checked: 0). The second
draw's weights for a test on the second draw alone are pool over the cell's second-draw judged sentences.

#### 10c. What changes

**Discrimination: holds.** The clean test gives 0.87 to 0.89 against the reported 0.90; every range
overlaps. More data lifts it a little (0.90 to 0.92). **The reported 0.90 (0.85 to 0.94) stands**, and can
now be given a tighter and more honest companion: "0.89 (0.86 to 0.92) on 12,885 sentences drawn and
judged after the model was frozen".

**But the average precision is low: about 0.2 to 0.27** where 0.019 would be chance. In plain terms: the
model ranks well, yet of the sentences it is most sure about (chance of serious 0.4 or more) the judge
calls only 35% to 43% serious. It is a profile, not a detector. The record already says so ("a profile,
not a verdict on any sentence"); the figure belongs beside the 0.90.

**Calibration: the frozen model says too many are serious.** `10-calibration-bins.csv`.

| | Model's serious share | Judged | Model minus judged (95%) | Slope (1 is right) |
|---|---|---|---|---|
| Frozen, first-draw confirm (reported: 2.2% against 1.7%) | 2.17% | 1.67% | -0.15 to +1.05 points | 0.86 |
| Frozen, second draw, all | 2.37% (2.20-2.54) | 1.88% (1.61-2.19) | **+0.22 to +0.75 points** | 0.89 |
| Frozen, on all 987,291 error sentences | 2.42% | 1.90% (both draws) | | |
| Refit on both draws, cross-validated | 1.90% | 1.90% | -0.23 to +0.22 points | 1.00 |

On the first draw the excess could have been chance (its range crossed zero); on the second draw it is
not. The frozen model is about a quarter too high overall, and most where it is most confident (mean
chance 0.57 in its top bin, judged 0.35). Refitting on both draws removes the excess.

**The most important factors.** Drop in weighted area under the curve when a factor is shuffled in the
held-out half (`10-importance.csv`), and the weights (`10-coefficients.csv`):

| Factor | Frozen model, first-draw confirm | Both-draw model, both-draw confirm |
|---|---|---|
| the engine wrote nothing (lowers the chance) | 0.084 | **0.139** |
| sentence embedding distance | 0.030 | **0.135** |
| a negation on one side only | 0.059 | 0.041 |
| a sentence of 1 to 3 words (lowers) | 0.057 | 0.037 |
| words swapped | 0.045 | 0.036 |
| a number on one side only | 0.032 | 0.026 |
| content words missing | **0.090** | 0.012 |
| passage embedding distance | 0.047 | 0.005 |

The story is the same (a serious sentence is one the engine did write, far from the reference in meaning,
with a negation or a number changed and several words swapped), but the first model's split of the credit
was unstable: with five times the data the weight moves from passage distance and missing content words
to the sentence's own embedding distance (its weight on the serious levels goes from 0.5 to 1.9; passage
distance from 0.55 to 0.04). The failure-search flags, the name flag and the data set add nothing in
either. Anything written about "which factors the model leans on" from the first fit should be redone
from the second or dropped.

**The headline estimates the model feeds: serious errors per hour by engine and data set**
(`10-per-hour.csv`; judged = both draws' weighted share times the engine's error sentences per hour, no
model; pairs with ranges in `10-per-hour-pairs.csv`).

| Data set | Engine | Frozen model (as reported) | Refit on both draws | Judged, both draws (95%) | Frozen share outside the judged range? |
|---|---|---|---|---|---|
| Supreme Court | Qwen3 | 2.9 | 2.8 | 3.2 (1.6-5.4) | |
| | Whisper | 3.2 | 2.9 | **1.5 (1.0-2.1)** | above |
| | Parakeet | 4.2 | 4.3 | 4.8 (3.1-6.8) | |
| | Nemotron | 4.1 | 4.7 | 4.4 (2.7-6.3) | |
| CORAAL | Qwen3 | 17.3 | 12.8 | 12.1 (7.6-17.3) | above (at the edge) |
| | Whisper | 21.5 | 15.5 | 17.9 (11.5-25.8) | |
| | Parakeet | 20.8 | 16.1 | 16.8 (11.1-23.0) | |
| | Nemotron | 19.3 | 15.4 | 11.9 (7.3-16.9) | above |
| EdAcc | Qwen3 | 6.5 | 5.9 | 5.6 (3.4-8.1) | |
| | Whisper | 8.3 | 7.2 | 6.0 (3.2-9.8) | |
| | Parakeet | 8.3 | 7.8 | 9.0 (5.7-13.0) | |
| | Nemotron | 8.4 | 8.3 | 7.3 (4.6-10.2) | |
| Earnings-22 | Qwen3 | 10.5 | 8.0 | 9.0 (6.2-12.3) | |
| | Whisper | 11.9 | 8.6 | 7.4 (5.0-10.1) | above |
| | Parakeet | 12.8 | 9.5 | 10.9 (7.6-14.4) | |
| | Nemotron | 11.4 | 9.2 | 6.1 (3.9-8.9) | above |
| **All four, per engine** | | **9.5** | 7.8 | **7.5** (6.5-8.5, README) | |

Verdicts on the model-based claims:

1. **"Serious errors per hour by the model: Supreme Court 2.9 to 4.2; EdAcc 6.5 to 8.4; Earnings-22 10.5 to
   12.8; CORAAL 17.3 to 21.5"** (README line 62; record 6.4 line 1086 and 6.8 line 1351). Reproduced
   exactly from the frozen model. **Changes.** The Supreme Court and EdAcc ranges are about right. CORAAL's
   and Earnings-22's are too high: the judged figures are 11.9 to 17.9 and 6.1 to 10.9, and the refit model
   gives 12.8 to 16.1 and 8.0 to 9.5. Either replace with the refit model's ranges (Supreme Court 2.8 to
   4.7, EdAcc 5.9 to 8.3, Earnings-22 8.0 to 9.5, CORAAL 12.8 to 16.1) or, better, give the judged figures
   and drop the model's.
2. **"By the model Qwen3 is lowest on all four data sets"** (README line 64; S1 row, record line 219;
   prediction 1). **Cut it.** The refit model still says so, but the judge's own answers on 15,893
   sentences do not: lowest per hour is Whisper on the Supreme Court, Nemotron on CORAAL and Earnings-22,
   and Qwen3 only on EdAcc. On the Supreme Court Whisper is below Qwen3 by 1.7 an hour (0.01 to 3.9), below
   Parakeet by 3.3 (1.6 to 5.3) and below Nemotron by 2.9 (1.1 to 5.0). Within a data set, the model's
   order of the four engines agrees only weakly with the judged order (mean rank correlation 0.65 frozen,
   0.45 refit, four engines at a time). The README's own 7 December correction ("the judged sample does
   not confirm that ordering") is now stronger: on the Supreme Court the judged sample contradicts it.
3. **"The model evens the engines out: its serious share is inside the judged range in 13 of 16 cells, and
   above it in three"** (README line 411; record line 1087). **Changes: against the both-draw ranges it is
   outside in 5 of 16, all above** (Supreme Court Whisper; CORAAL Qwen3, at the edge, and Nemotron;
   Earnings-22 Whisper and Nemotron). Two of the three first-draw cells (Qwen3 on the Supreme Court,
   Parakeet on EdAcc) were the judged sample's small-count noise, not the model's error: both are inside
   the range now. The refit model is outside in 2 of 16: Whisper on the Supreme Court (1.09% against
   0.56%) and Nemotron on Earnings-22 (3.42% against 2.26%). So "evens the engines out" holds, and matters
   more than it did: the 24 factors do not carry whatever makes Whisper's Supreme Court errors milder.
4. **"The gap from worst to best is wider on serious errors per hour than on word error rate" (prediction
   2: holds on three of four).** Model-based. By the judged per-hour figures the worst-to-best ratios are
   3.2 (Supreme Court), 1.5 (CORAAL), 1.6 (EdAcc), 1.8 (Earnings-22), all above the word error rate's 1.14
   to 1.34, but a ratio of the highest to the lowest of four noisy figures is biased upwards, so this does
   not confirm it. Leave it as "by the model" or drop it.
5. **The paper.** No change from 10b or 10c. Two paper sentences rest on the first draw and are touched
   by the second draw itself (the README already has the figures; another item may own them): "2.0%
   serious (1.4 to 2.6%)" is 1.90% (1.65 to 2.16) on both draws, and "about 6.0 serious errors an hour (4.2
   to 8.1)" is 5.0 (4.3 to 5.9): both hold. **"None of the 24 pairs of engines within a data set separates"
   (section 3.3) is a first-draw statement.** On both draws 4 of 24 pairs have a range that excludes zero
   for the serious share (`engine-pairs-v2.csv`), and I find the same 4 of 24 per hour of audio (the three
   Whisper pairs on the Supreme Court; Nemotron below Parakeet on Earnings-22 by 4.8 an hour, 1.0 to 8.8).
   These were looked at after the fact, with no correction for 24 comparisons and no allowance for the
   judge's inconsistency, so "the engines cannot be ranked" still stands as a ranking, but the flat "none
   separates" needs "in the first draw" or the larger sample's four.

**Plainly:** the model's claim to rank sentences holds. Its level was too high and is fixed by refitting.
Its engine-by-engine figures should not be used: the judged sample is now large enough (about 1,000 a
cell) to give those directly, and it disagrees with the model where it matters.

---

### Corrections to the technical record

| Section | Text as it stands | Text it should be |
|---|---|---|
| 5.9, Measure 2 (line 634) | "Candidates: a depth-4 decision tree (>= 50 per leaf) and a multinomial logistic regression ... **Chosen: logistic regression on the sample alone**" | Add: "No other model was tried at the time. In the overnight audit (11 Dec) a random forest under the same grouped cross-validation did slightly better (both draws: area under the curve 0.925 against 0.918, weighted log loss 0.65 against 0.71; `findings/overnight-audit/09-severity-cv-summary.csv`) and was not adopted." |
| 6.4, "Measure 2, the frozen model" (line 1085) | "serious-or-not AUC 0.90 (0.85-0.94); serious share 2.2% (1.9-2.5) vs Sonnet's 1.7% (1.1-2.3)." | Add: "On the second draw, judged after the freeze (12,885 sentences): AUC 0.89 (0.86-0.92), and 0.87 (0.82-0.92) on its confirm half, whose recordings the model never trained on; average precision 0.23; serious share 2.4% by the model against 1.9% judged (excess 0.2 to 0.75 points). The model is about a quarter too high." |
| 6.4, same paragraph (line 1086) | "Serious per hour by the model: Supreme Court 2.9 (Qwen3) to 4.2 (Parakeet); EdAcc 6.5-8.4; Earnings-22 10.5-12.8; CORAAL 17.3-21.5." | Add: "Judged on both draws, with no model: Supreme Court 1.5 (Whisper) to 4.8 (Parakeet); EdAcc 5.6-9.0; Earnings-22 6.1-10.9; CORAAL 11.9-17.9 (`findings/overnight-audit/10-per-hour.csv`). The frozen model's CORAAL and Earnings-22 figures are too high; refit on both draws it gives 12.8-16.1 and 8.0-9.5." |
| 6.4, same paragraph (line 1087) | "its serious share is above the judged range in 3 of 16 cells (Qwen3 on SC: judged 0.3%, model 1.2%; Parakeet on EdAcc; Nemotron on Earnings-22)." | "against the first draw's ranges it is above in 3 of 16 cells; against both draws' ranges in 5 of 16 (Whisper on the Supreme Court, 1.2% against a judged 0.56%; Qwen3 and Nemotron on CORAAL; Whisper and Nemotron on Earnings-22). Qwen3 on the Supreme Court and Parakeet on EdAcc are inside the range now: those two were the first draw's small counts." |
| 6.8 table (line 1351) | "Serious by the frozen model \| 2.9-4.2 \| 17.3-21.5 \| 6.5-8.4 \| 10.5-12.8" | Add a row: "Serious (level 3 or 4), judged, both draws, by engine \| 1.5-4.8 \| 11.9-17.9 \| 5.6-9.0 \| 6.1-10.9 \| `overnight-audit/10-per-hour.csv`", and mark the model row "too high on CORAAL and Earnings-22". |
| 3, row S1 (line 219) | "Holds by Measure 1 (tied with Nemotron on CORAAL) and by the frozen model. **Not confirmed by the judged sample alone** ..." | Add: "On both draws (15,893 sentences) the judged sample contradicts it on the Supreme Court: Whisper has fewer serious errors an hour than Qwen3 (1.5 against 3.2; difference 1.7, 0.01 to 3.9, found after looking). Qwen3 is lowest by the judged figures only on EdAcc." |
| 6.4, first-draw bullet (line 1029) | "**0 of 24 engine pairs within a data set separate** ... **The engines cannot be ranked by serious errors.**" | Add "(first draw)" and a pointer to the larger sample below it, where 4 of 24 separate. The two statements sit a page apart and read as a conflict; it belongs in section 10's list. |
| 3, row H14 (line 213) and 5.11 | "A learned model (random forest) ..." | Optional: "The forest was chosen over a logistic regression in cross-validation (3.68 against 3.74 errors per 100 words; 1.7% fewer, 1.2% to 2.4%; better in 102 of 130 arguments); only the forest was scored on OT2016." |

The same four changes apply to `findings/severity/README.md` (lines 62-66 and 411-414), which the record
quotes.

### Could not check

- **`cv.csv` itself** (logistic 0.7524 against tree 0.8491 on the explore half). `severity.py fit` refuses
  to run once `chosen.json` exists, and its folds depend on the old searched-for cases' recordings. I read
  the code and reran the same recipe under my own folds instead (first draw, both halves: logistic 0.741).
- **Hypothesis 14 in errors per 100 words under my own folds.** That needs the project's alignment scorer
  over 130 arguments for every fold. I used its saved per-recording results for that measure and my own
  folds for the per-candidate measures.
- **The model's other outputs**: `factors.csv` ("what carries the severity") and the per-engine rows of
  `weighted-error-rate.csv` (15% to 23% and so on) come from the frozen model and were not recomputed.
  Since the frozen model is about a quarter too high on serious sentences, treat both as approximate.
- **A second judge on the second draw.** Only Sonnet judged it. On the first draw Qwen called more
  sentences serious (2.9% against 1.7%); nothing here says what it would do with the new 12,885.
- **The judge's own inconsistency** (12.5% of sentences change level on a second asking) is in no range
  above, mine included. Per-cell ranges are therefore too narrow by an unknown amount.
- **Nemotron after its 8 December repair.** Pools, factors and first-draw labels are of the 5 December
  transcripts. Rebuilding the sentence tables would be needed to say what Nemotron's figures are today.
- **The card models on today's ratings.** I used `card-features-v3.csv` as it stands (written 8 Dec, 451
  rated spots), not a fresh build, and read Noah's ratings in totals only.

### Housekeeping for the lead agent

- `10-judged-factors.csv` is 3.7 MB (16,100 rows: keys, weights, 24 factors, Sonnet's level, no text). It
  lets `item9`, `item10` and `pairs` run without D:/ except for the per-hour part. It can be rebuilt with
  the `data` step on the 5090 laptop, so it could be left out of git if size matters.
- New tool and folder are not yet in `tools/README.md` or `findings/README.md` (I was told to edit no
  existing file). `tests/test_repo_map.py` passes as things stand.

---

# Report on the three overstatements, and a read-through of the paper

*Unchanged from `findings/overnight-audit/parts/11-overstatements.md`, with headings moved down one level.*

## Part 11: suspected overstatements (wording audit)

Audited 10-11 December 2026. Line numbers are for `final-paper/paper.md` (Noah's copy) as it stood
that night. Nothing was edited. No GPU, no network, no paid calls. Everything recomputed here came from
`findings/recordings.csv` and the CSVs in `findings/severity/`.

### Summary

- **"About 1 million transcription errors" (line 32) changes.** The only figure near a million is
  987,291, and it counts *sentences with at least one error, one per engine*, not errors. The count of
  wrong, missing and added words is 2,133,715 (2.13 million). Neither is "errors found": both are
  differences from the reference, and the paper's own argument is that some of those are the
  reference's.
- **"Barely predicts" (lines 26 and 531) holds with a changed wording.** It fits the sentence-level
  word error rate (AUC 0.58) and nothing else. The plain count of wrong words reaches 0.79, and per
  recording the error rate tracks the model's estimate of serious errors closely (rank correlation
  0.64 to 0.92, which is not an AUC). The claim must say "a sentence's error *rate*".
- **"The record beat the engines" is not in Noah's paper.** The paper says the reverse ("it is often
  the record that is wrong", lines 27-28). That reverse claim is the one that overstates: it rests on
  a text-only judge with a range of 20 to 72% and on a listening sample drawn to find record errors.
- **Three new problems a grader is likely to catch:** the abstract says serious errors are "mostly a
  lost or added not" (true of level 4 only: a negation differs in 33% of serious sentences); section
  2.6 says "every test in this paper was planned before its numbers were counted" (several results in
  the paper are labelled after-the-fact in the project's own files); and "none of the 24 pairs of
  engines separates" (line 422) is out of date since the larger sample of 10 December (4 of 24 do).
- **Stale:** Table 2's Nemotron row is from before the 8 December repair (5.14 and 10.77; the
  repaired runs give 4.87 and 10.48). Another agent owns that figure; it is listed here because three
  sentences lean on it.
- **AI-use statement:** mostly accurate, with one overstatement ("checked each number against the
  project's data") and four gaps listed at the end.

---

### 1. "About 1 million transcription errors"

**1. Where it is claimed.** Only in Noah's copy, `final-paper/paper.md` lines 32-34:

> "This project found about 1 million transcription errors, and a sample of them were scrutinized by
> me, a professional stenographer, and a larger sample was then evaluated with two LLMs as judges and
> checked against my evaluations."

It is not in `paper-claude.md`, `outline.md`, the site (`site/*.html`, `tools/site_page/*.html`,
`tools/build_site.py`, `tools/site_stats.py`), either technical record or `heilmeier-summary.md`. The
only "million" figures elsewhere are reference words (6.2 million), sentence pairs (2.30 million) and
token counts. The number it comes from is at line 275: "2,295,768 sentence pairs over the 730
recordings, of which 987,291 contain at least one error".

**2. The numerator.** Two candidate counts exist, and they are different units:

| What | Count | Counted by | State |
|---|---|---|---|
| Sentence pairs with at least one error (one reference sentence as one engine wrote it) | **987,291** | Python: `tools/semantic_distance.py` (sentence split and line-up), pooled in `tools/severity.py sample` | The 5 December sentence table, **before** Nemotron's 8 December repair |
| Wrong + missing + added words, benchmark rule | **2,133,715** (715,681 wrong, 1,054,723 missing, 363,311 added) | Python: `tools/build_data.py` writes `findings/recordings.csv` | **After** the repair (Nemotron's Supreme Court rate is 4.87% in this file) |
| The same, with Canary and Granite on EdAcc | 2,233,095 | as above | after |

No language model is in either count. Both cover the four main engines on the 730 recordings. Neither
includes the two extra EdAcc engines (the 987,291) or the held-out terms OT2016 and OT2018.

**3. The denominator.** 2,295,768 sentence pairs (573,942 reference sentences times four engines) for
the first; 6,195,386 reference words times four engines for the second. Whole data, not a sample.

**4. Whether code backs it. Matches, for both figures.**
- The `pool` column of `findings/severity/sample-counts.csv` sums to 987,291 (Supreme Court 319,897;
  CORAAL 482,371; EdAcc 51,831; Earnings-22 133,192; by engine Whisper 267,300, Parakeet 253,576,
  Nemotron 233,529, Qwen3 232,886).
- `substituted + dropped + added` in `findings/recordings.csv` for the four engines sums to 2,133,715,
  the figure in `technical-record-internal.md` section 7's site-statistics table (line 1685). By engine: Whisper
  608,146; Parakeet 543,189; Nemotron 500,165; Qwen3 482,215. By data set: CORAAL 888,397; Supreme
  Court 653,659; Earnings-22 441,001; EdAcc 150,658.

**5. Verdict: changes.** "About 1 million errors" is wrong in four ways.

1. *Unit.* 987,291 is sentences, not errors. Counted as words it is 2.13 million.
2. *Counted four times over.* It is one count per engine. There are only 573,942 reference sentences
   in the whole study, so fewer than that many distinct spoken sentences have an error. In the judged
   sample, about 7 in 10 error sentences were also wrong in all three other engines
   (`levels-34-against-12.csv`).
3. *"Found ... transcription errors".* These are differences from the reference under the benchmark
   rule. By the paper's own figures 61% are level 0 (nothing a reader would care about) and Sonnet
   doubts the reference in 2.7%. Calling all of them errors contradicts section 3.4.
4. *"A sample ... scrutinized by me ... a larger sample then evaluated with two LLMs".* The order and
   sizes are the other way round. Two judges rated 3,008 sentences first; Noah then rated 100 of those
   same sentences (96 usable), blind. Noah's listening sample (77 of 195 answered) is of disputed
   spots, not of these sentences. The second draw of 12,885 was judged by Sonnet only and is not in
   the paper.

It is also a pre-repair figure. The post-repair count of error sentences is not in `findings/`
(see "Could not check").

**Wording the evidence supports:**

> "Across the four engines, the transcripts differ from the reference in about 2.1 million words, spread
> over about 990,000 sentences (each sentence counted once for each engine that got it wrong). Two
> language models rated a random sample of 3,008 of those sentences, and I rated 100 of the same
> sentences myself, without seeing their answers, as a check on them."

**6. Corrections to the technical record.** None for this figure: sections 5.7 and 7 state both counts
correctly and say what each is.

---

### 2. "WER barely predicts" seriousness

**1. Where it is claimed.**

| Place | Wording | Number given beside it |
|---|---|---|
| `paper.md` 25-27 (abstract) | "Third, the error rate does not tell us which engine makes the serious errors. A sentence's own error rate barely predicts how serious its error is." | none |
| `paper.md` 409 (heading) | "The error rate does not pick out the serious errors" | none |
| `paper.md` 418-419 | "There is no trade-off between a low error rate and reversals. ... a lower error rate does not buy fewer serious errors, in either direction." | reversal counts 126 / 92 / 87 / 81 |
| `paper.md` 432-438 | "a sentence's own error rate is a poor sign of how serious its error is ... picks serious sentences out from the rest at 0.58 ... The plain count of wrong words does better (0.79) ... MiniCheck reaches 0.89. Nothing tells a serious error from a level-2 one well: the best score is 0.63." | 0.58, 0.79, 0.89, 0.63 |
| `paper.md` 530-532 | "For a court, the error rate is the wrong number to buy on. Two engines a point apart on word error rate can make the same number of serious errors, and a sentence's error rate barely predicts whether its error matters." | none |
| `paper-claude.md` 25, 520 | the same two "barely predicts" sentences | none |
| `outline.md` 47-49 | "a sentence's word error rate is a weak sign of how serious its error is" | none |
| `technical-record-internal.md` 6.4 (line 1093-1099) | "per recording, WER's rank correlation with serious errors per hour is 0.64-0.92 ... A sentence's own WER separates serious sentences from the rest at only AUC 0.58" | both |
| Site | Not claimed. The severity page's title is "Most machine errors barely matter, and a few change the facts"; it makes no statement about the error rate predicting seriousness. | |

**2 and 3. What each number is.**

- **0.58** (0.52 to 0.63): area under the curve for *one sentence's* word error rate at telling Sonnet's
  level 3 or 4 from levels 0 to 2. 3,008 judged sentences, 175 of them serious, weighted back, range
  from resampling recordings. `findings/severity/baselines-auc.csv`, made by
  `tools/severity_checks.py`. The level is an LLM judge's rating; the score is Python.
- **0.79** (0.72 to 0.85): the same task, scored by the plain *count* of wrong words in the sentence.
- **0.69**: sentence error rate again, once the 407 sentences an engine left out wholly are dropped
  (2,601 left). So a good part of the 0.58 is one mechanical thing: a short sentence left out whole
  has a rate of 100% and is mostly rated harmless.
- **0.48** (0.39 to 0.57): sentence error rate at telling serious from level 2. A coin toss.
- **0.64 to 0.92**: **not an AUC.** It is the Spearman rank correlation, across the recordings of one
  data set for one engine, between the recording's word error rate and its serious errors per hour.
  And "serious errors per hour" here is **the fitted model's estimate** (Measure 2: the summed chance
  of level 3 or 4 over the recording's error sentences, `profile-by-recording.csv`), not the judge's
  ratings. `tools/severity.py summary` writes `against-wer-correlation.csv`. Lowest: Whisper on the
  Supreme Court 0.643. Highest: Nemotron on Earnings-22 0.918. Because the estimate sums over error
  sentences, a recording with more errors gets more estimated serious errors almost by construction,
  so this correlation is partly built in.
- **"Recordings within 0.2 points of WER differ two to ten times in serious errors per hour"** (record
  6.4 and `findings/severity/README.md`): from `same-wer-pairs.csv`, which holds 12 pairs, the three
  most extreme per data set, on the model's estimate. It shows the spread at its widest, not the
  typical spread.

**4. Whether code backs it. Matches.** `baselines-auc.csv` gives 0.5803, 0.7940, 0.4837 and 0.6876;
`against-wer-correlation.csv` gives a range of 0.643 to 0.918 for `serious_per_hour`.

**5. Verdict: holds with a changed wording.** Lines 432-438 are accurate and carry their numbers.
"Barely predicts" at lines 26 and 531 fits only the least favourable of the figures, and three things
it leaves out pull the other way:

- The simplest alternative to a rate, a count of wrong words, does fairly well (0.79). The weakness is
  dividing by sentence length, not error counting as such.
- Per recording, a higher error rate goes with more (estimated) serious errors: 0.64 to 0.92. A court
  choosing between two *hearings'* transcripts by error rate would mostly choose right. The paper
  never mentions this figure, and "the error rate is the wrong number to buy on" (line 530) reads as
  though it did not exist.
- "Two engines a point apart on word error rate can make the same number of serious errors" (line
  531) is not shown. What is shown is that the sample could not separate the engines. Since 10
  December the larger sample does separate some (see sweep item 3).

**The sentence the evidence supports:**

> "Within a sentence, the error rate is close to useless for telling a serious error from a harmless
> one (AUC 0.58, where 0.5 is a coin toss), largely because a short sentence left out whole scores 100%
> and is usually harmless. The plain count of wrong words does better (0.79). Across whole recordings
> the error rate does track serious errors: a recording with a higher error rate has more of them by
> the model's estimate (rank correlation 0.64 to 0.92). What the error rate cannot do is say which of
> a transcript's errors are the serious ones, or how many there are."

For line 530: "For a court, the error rate alone is not enough to buy on."

**6. Corrections to the technical record.** See the list at the end (6.4, on what 0.64-0.92 is).

---

### 3. "The court record beat the engines" (and the reverse)

**1. Where it is claimed.** No sentence in `paper.md`, `paper-claude.md` or `outline.md` says the record
beats the engines. Hypothesis 4 (sound-alikes), the slip share and hypothesis 8 are not in Noah's
paper at all. What the paper does say is the reverse:

| Place | Wording |
|---|---|
| `paper.md` 27-28 (abstract) | "the human transcript is a judgment, not the truth: where the record alone disagrees with the engines, it is often the record that is wrong." |
| `paper.md` 456-457 | "Where the record alone differs from the engines by one word, the judge calls it the record's error about half the time (53%, range 20 to 72%)." |
| `paper.md` 461-467 | "where the record stood alone it was wrong in 34 of 60 disagreements (57%, range 44 to 68%), right in 7, neither in 1, and unresolved in 18. Crediting all 18 to the record ... the record is still wrong in 57%. In 1983 ... the stenographic one was wrong in 58% of their differences" |
| `paper.md` 478-481 | "one reporting firm, Alderson, leaves out 155 words per 100,000, and another, Heritage, 43 ... The difference follows the firm, not the date." |
| `paper.md` 553-554 | "in my own listening, the record was wrong more often than I expected" |
| `outline.md` 50-52 | "Where the record alone disagrees with every engine, the record is often the one that is wrong" |
| `technical-record-internal.md` 3.3, H4 | "Where two words sound alike, the record picks the right one more often than an engine ... record 4.8, average engine 11.6 ... Supported on SC only" |
| `technical-record-internal.md` 3.3, H2 | "On the Supreme Court the record has *fewer* slips than the engines ... SC 4.7% vs 6.2% (Holm p 1.00)" |
| `technical-record-internal.md` 3.2, RQ4 | "a frozen trust table beat the best engine by 6.7% fewer errors" (engines against an engine, scored against the record) |
| `heilmeier-summary.md` Q1 | "Find out whether AI transcripts of court hearings are as good as the official ones" |
| Site | No "record beats engines" statement found in `tools/site_page/*.html`, `tools/build_site.py` or `tools/site_stats.py`. |

**2 and 3. What the three known figures are.**

- **4.8 against 11.6 per 100,000 words** (hypothesis 4, `findings/human-value/`). Spots where the
  record and at least one engine differ by one word and the two words are pronounced the same. The
  local Qwen 3.8 judge read the passage as text with the word blanked and chose. A "wrong pick" is the
  word the judge turned down. Supreme Court confirm half; the judge got 175 of 183 controls right. On
  CORAAL (16.4 against 10.6) and Earnings-22 (15.4 against 9.4) it goes the other way; EdAcc is a tie.
  This is an LLM's choice on text, counted per 100,000 words: not a count of errors heard.
- **4.7% against 6.2%** (hypothesis 2, `findings/error-kinds/`). The share of each side's *lone
  disagreements* that are a non-word or one letter off. It is the make-up of presumed errors, not a
  rate of errors. "Holm p 1.00" is the p-value for the prediction that the record has *more* slips;
  it failed. The difference of -1.5 points (-2.0 to -0.9) was seen after the fact, following a
  correction made on 30 November after the first results.
- **Hypothesis 8.** The four engines combined make 6.7% fewer errors than Qwen3 alone, *counted
  against the record*, with a table learned *from the record*. It says nothing about the record
  against the engines.

**4. Whether code backs it.** Not recomputed (other agents have these figures). The wording in
`hypothesis-tests.md` and the technical record agrees with the numbers quoted above.

**5. Verdict.** No "record beat the engines" claim to cut from the paper. The trap in the brief is
real and applies in both directions:

- The record is the yardstick. Every error rate in Table 2 gives it zero errors by construction. Its
  own error rate was never measured. The only places it can lose are the spots where it stands alone
  against engines that agree, and those are found *because* engines agree, so shared engine mistakes
  count against it and record errors that an engine copies never show.
- Nobody has two independent human transcripts of court audio (the record's own RQ5: "Unanswered").
  So neither "the record is better" nor "the record is worse" than an engine can be said as a rate.
- The paper's reverse claim is the one at risk. "Often the record that is wrong" rests on (a) a
  text-only judge, 53% with a range of 20 to 72%, which the project found leans against the record on
  names; and (b) a listening sample of which the paper itself says "most of the sample was drawn to
  find record errors" (line 465). The abstract carries neither caveat.
- Line 461-463 gives 57% twice. 34 of 60 is 57% *with* the 18 unresolved already in the denominator.
  "Crediting all 18 to the record ... still wrong in 57%" is the same sum, not a second, more
  cautious one. Of the 42 spots actually settled, the record was wrong in 34 (81%).
- The comparison with 1983 (57% against 58%) is not like for like. The Federal Judicial Center
  compared two transcripts against the tape over differences as they came; this sample was built to
  find record errors, is 60 spots, and has one listener who is also the author.

**What the evidence supports:**

> (abstract) "Fourth, the human transcript is a judgment, not the truth: in a sample of spots where the
> record stood alone against every engine, I listened and found the record wrong in 34 of the 42 I
> could settle. The sample was drawn to find such spots, so this shows the record's errors are real and
> findable, not how common they are."

> (if hypothesis 4 is ever used) "On the Supreme Court, where two words sound the same, a language
> model reading the text sided with the record more often than with the engines (4.8 against 11.6
> disputed picks per 100,000 words). On CORAAL and Earnings-22 it was the other way round. The record's
> own error rate was not measured in this study: it is the text everything else is scored against."

**6. Corrections to the technical record.** See the list at the end (3.3, H2 and H4 wording).

---

### 4. Sweep of `paper.md`: other sentences of the same kind

Ranked by how likely a grader is to catch each one. "Fix" is a replacement sentence; none was applied.

#### Very likely to be caught

**S1. Lines 24 and 395. "the serious ones are mostly a lost or added 'not'."**
Why: true of level 4 only. Level 4 is 24 sampled sentences, 0.15% of error sentences; level 3 is 151
sentences and 1.9%. Across all serious sentences a negation differs in **33%** (weighted;
`levels-34-against-12.csv`, row "a negation differs": 0.3257). A name differs in 30% and a number in
20%. The body (lines 395-397) has it right for each level; the abstract generalises level 4 to both.
Line 395's "91%" also has no denominator: it is about 22 of 24.
Fix (abstract): "about 2 in 100 are serious; about a third of those have a lost or added 'not', and
the rare outright reversals are nearly all of that kind."
Fix (395): "Level 4 is almost all negations: a 'not' is lost or added in 91% of the 24 sampled
level-4 sentences."

**S2. Line 311. "Every test in this paper was planned before its numbers were counted."**
Why: an absolute that the paper contradicts four lines later and in sections 3.3 and 5. By the
project's own files these results in the paper were *not* planned first: the reversal comparison
(3.3, the paper says so); the level-by-level description behind "91%" and "81% of wrong words"
(`findings/severity/README.md`: "A description, asked for after the results were seen"); the error
model in 3.5 (hypothesis 11 was "withdrawn as a prediction" because the result already existed); the
74% flip in 3.1 (a description); the reporting-firm difference in 3.4; the restart and grammar
figures in 3.5.
Fix: "The main tests in this paper were planned before their numbers were counted. ... Descriptions
and checks added after a result was seen are labelled as such; they include the reversal comparison
in 3.3, the level-by-level breakdown in 3.2, the error model in 3.5 and the reporting-firm
comparison in 3.4."

**S3. Lines 421-423 (and 25, 565-566). "no engine can be told apart from another on serious errors ...
none of the 24 pairs of engines within a data set separates."**
Why: true of the first draw of 3,008 and out of date. On 10 December the sample was raised to 15,893
(`findings/severity/README.md`, "The larger sample"): 4 of 24 pairs now have a range that excludes
zero, where about 1 would by chance. On the Supreme Court Whisper's serious share (0.56%) is below
Parakeet's (1.70%), Nemotron's (1.79%) and narrowly Qwen3's (1.39%). That finding was not predicted,
and it is a share of each engine's own error sentences, not a rate per hour. If the paper stays with
the first draw it must say a larger one exists and what it found.
Fix: "In the first sample of 3,008, none of the 24 pairs of engines within a data set separates. A
larger sample of 15,893, judged by Sonnet alone on 10 December, separates 4 of the 24, where about 1
would by chance; the clearest is that Whisper, which has the highest error rate on the Supreme Court,
has the lowest serious share there. That was not predicted. Either way the engine with the lowest
error rate is not the one with the fewest serious errors."

**S4. Line 32. "about 1 million transcription errors".** Item 1 above.

**S5. Lines 20-22 and 353-356. "the benchmark rule and a verbatim rule crown different engines in 74% of
the Court's arguments."**
Why: the comparison is between two engines, Qwen3 and Whisper, not four. The abstract does not say
so. The counts are from the scoring of 6-7 November, before a scoring change and before Nemotron's
repair (line 357 admits the first). "The two rules disagree about which engine is best" (353) is
shown only for that pair.
Fix (abstract): "comparing the two engines that lead under each rule, Qwen3 and Whisper, the
benchmark rule and a verbatim rule pick different winners in 74% of the Court's arguments."

**S6. Table 2, line 349, and lines 340-342, 328-329. Nemotron's row.**
Why: stale. The table has 5.14 / 12.79 / 12.18 / 10.77. `findings/recordings.csv` after the repair
gives **4.87 / 12.73 / 12.16 / 10.48** (recomputed here, pooled). Line 329 says the repair lowered
the Supreme Court figure "by about 0.3 points" while the table still shows the figure from before
it. "About 11 to 12% on the other three data sets" (341) becomes 10.5 to 12.2%. The other three
engines' rows match the file exactly.
Fix: put 4.87 / 12.73 / 12.16 / 10.48 in the row and "about 10.5 to 12%" in line 341.

#### Likely to be caught

**S7. Lines 404-407. "the searches ... find only about a fifth of the serious errors: by the random
sample there are about 6.0 serious errors an hour of audio (4.2 to 8.1), against 1.1".**
Why: the paper defines "serious" as levels 3 and 4 (line 289). By that definition the sample gives
**7.9** an hour (5.7 to 10.3). The 6.0 is a different rule, the site's ("changed or opposite":
`judged-per-hour.csv`, columns "serious, the site's rule": 5.96, 4.16 to 8.13). The 1.1 is on the
site's rule too, so the ratio is like for like, but the paper never says a second definition is in
use. Both figures are per engine per hour (1.10 is 2,747 in 2,507 engine-hours), and they count
sentences, not errors. With both draws the site-rule figure is 5.0 (4.3 to 5.9).
Fix: "Counted by the rule the searches use (the judge calls the meaning changed or reversed), the
random sample gives about 6.0 such sentences for each engine in an hour of audio (4.2 to 8.1),
against 1.1 among the cases the searches found: about a fifth."

**S8. Lines 480-481. "The difference follows the firm, not the date. Style is set below the level of the
court."**
Why: a cause read off a comparison where firm and date cannot be separated. Alderson made every
transcript from OT2010 to OT2016 and Heritage every one from OT2017 on
(`findings/scotus-transcript-firms.csv`: no term has both). The 155 is OT2016, a held-out term that
is not among the 258 arguments the paper says it studies; the text does not say so. "Leaves out"
assumes the engines are right wherever they agree. What the data show is a sharp step at the change
of firm (OT2010 183, OT2016 155, then 35 to 43), which fits the firm better than a slow drift but
cannot rule out anything else that changed in 2017.
Fix: "On the Supreme Court, where all the engines agree on words the record does not have, the
records made by Alderson (through the 2016 term) lack 155 to 183 such words per 100,000 and those
made by Heritage (from 2017) 35 to 43. The drop comes at the change of firm, not gradually, which
points to the firm's style, though the two firms never transcribed the same term."

**S9. Lines 506-508. "how much an engine tidies follows the style of the transcripts it was trained on
more than the size of its language model."**
Why: a causal claim about training data that the project never examined. There are four engines, and
section 5 itself says "Engine design and training style cannot be separated". The first half ("I
found no sign that a bigger language model means more editing") is what the numbers show.
Fix: "I found no sign that a bigger language model means more editing: Whisper, with the mid-sized
language model, tidies most, and Qwen3, with the largest, least. One explanation is the style of the
transcripts each was trained on, which this study did not measure."

**S10. Lines 418-419. "There is no trade-off between a low error rate and reversals. ... a lower error rate
does not buy fewer serious errors, in either direction."**
Why: absence of a difference among three engines, in an after-the-fact check on the Supreme Court,
stated as a general fact. Per recording a lower error rate *does* go with fewer estimated serious
errors (item 2).
Fix: "Among these four engines, I found no trade-off between a low error rate and reversals, and no
sign that the engine with the lower error rate makes fewer serious errors."

**S11. Lines 27-28, 456-467. "it is often the record that is wrong"; 57% twice; 57% against 58%.** Item 3.
Line 456 also gives "53%" with no count and no judge named: it is 400 Supreme Court spots read as
text by the local Qwen judge, corrected for the judge's own mistakes.

**S12. Lines 29 and 483-492. "where the speech is hard matters far more than which engine is used"; "The
conditions explained about 78 times as much of the variation as the choice of engine did."**
Why: (a) Supreme Court only, stated in the abstract for the whole study. (b) "78 times" is a ratio of
two small numbers: McFadden's R-squared 0.2106 against 0.0027 (record 6.1), so the conditions explain
about a fifth and the engine almost nothing. (c) The model is a description, not a test (hypothesis
11 was withdrawn). (d) The four engines were picked from the best available, so little spread between
them is partly a result of the choice. Line 491's "It is an association, not a cause" is right and
should stay.
Fix (abstract): "Fifth, on the Supreme Court, where a word falls (after a speaker change, at an
interruption, in a legal term or a name) is a far better guide to whether it is missed than which of
these four engines wrote it".

**S13. Line 594. "[Claude Code] checked each number against the project's data".**
Why: the copy still has 19 `[CHECK]` marks, a stale Nemotron row and reversal counts marked
"[CHECK: after the 8 Dec repair]". A grader who finds one wrong number will read this as a false
assurance. See the AI-use section below.

#### Could be caught

**S14. Lines 512-516. "The two judges agree closely"; "The self-preference ... does not show here."**
Why: "agree closely" is the kappa of 0.81 on the 96 sentences Noah rated; on the whole sample they
gave the same level to 74% (line 306) and Qwen calls 70% more sentences serious (2.9% against 1.7%).
The self-preference range (-0.004 to +0.09) only just reaches zero, and it tests one judge and one
engine.
Fix: "The two judges mostly agree (the same level on 74% of sentences, within one level on 98%) ...
I found no clear sign of the self-preference Panickssery et al. warn about: Qwen rated the Qwen3
engine's errors 0.04 of a level lower, with a range that just includes zero."

**S15. Lines 174-176. "a search of case law for this project found no reported appeal that turned on a
reporter correcting grammar."**
Why: the search was an AI-assisted reading of open sources, and its own note says "A wider search
(Westlaw/Lexis ...) may turn one up" (`literature/true-and-accurate-transcripts/notes/legal_authorities.md`,
line 127). "A search of case law" suggests a legal database.
Fix: "I found no reported appeal that turned on a reporter correcting grammar, though I did not
search Westlaw or Lexis."

**S16. Line 52-53. "The downside of modern LLM based ASR algorithms is that the model can confidently
write something that is linguistically sensible but unfaithful to what was said, and perhaps even its
inversion."**
Why: the introduction asserts as fact what the paper then fails to find. Parakeet, the engine with
almost no language model, made the most reversals (line 414-416), and line 506 finds no sign that a
bigger language model means more editing.
Fix: "A worry about modern engines built on language models is that ..." and let section 3 answer it.

**S17. Lines 56-58. "How does the word error rate ... overlook the errors that matter most?"**
Why: the research question assumes its answer. Fix: "Does the word error rate ... tell us which
errors matter most?"

**S18. Lines 222-225 and 340. "All the engines are open models that can run on a laptop"; "Open engines
running on a laptop are much more accurate than I had assumed."**
Why: "all", then an exception in the next sentence. Nemotron, which is best on two of four data sets
after the repair, did not run on the laptop. Fix: "Three of the four engines run on a laptop ..." and
"Open engines, three of them running on a laptop, are ...".

**S19. Lines 367-369. "The reference matters as much as the rule ... nearly half the error rate."**
Why: ten calls, one engine; no figure compares the size of the two effects. 7.1 against 13.0 is 45%
lower. Fix: "The reference matters too. On the ten Earnings-22 calls ... 45% lower."

**S20. Lines 369-373. "Vendors' accuracy claims depend on the same choices."**
Why: nothing in the study scored a vendor's product or audio; `vendor-claims.md` has the vendors'
words only. Read strictly this is an inference, and "Qwen3 reaches 95% on 78% of arguments" is one
open engine on one data set. Fix: "Vendors' accuracy claims are open to the same choices: ..."

**S21. Lines 446-452. "These results agree with what people choose."**
Why: HATS is read speech judged by three people on pairs of faulty transcripts; it tests the measures,
not this study's severity levels. The paragraph's own last sentence says no meaning measure beat a
plain character count there. Fix: "A separate check on other people's data points the same way, in
part."

**S22. Lines 86-89. "Much of the field assumes otherwise."** One study is cited. Fix: "Studies in the field
often assume otherwise; Atwany et al. (2025), the closest to mine, ..."

**S23. Lines 322-323 and 540-541. "when one engine's transcript breaks down in a stretch where the others
are fine, the fault is usually ours"; "several of this project's most striking failures were ours."**
Why: "usually" has no count behind it in the paper, and the same paragraph gives a counter-example
(the 724 "Trevor Burrus"). Fix: "... the fault was often ours: three cases are named below."

**S24. Lines 553-558. "the record was wrong more often than I expected"; "the speakers the engines
already handle worst, accented speakers and speakers of African American English (Koenecke et al.
2020)."**
Why: the first comes from a sample built to find record errors. The second cites a 2020 study of
other engines; this study's own Table 2 has Earnings-22 (business calls) about as hard as EdAcc, and
it compares data sets, not speakers. Fix: "... on speakers whom earlier engines handled worst
(Koenecke et al. 2020); in this study the two data sets of accented and African American English
speech had error rates two to three times the Court's, though so did the earnings calls."

**S25. Line 384-388 and Figure 2.** Sound as written for the first draw. If the larger sample is brought
in, the figures are 1.90% (1.65 to 2.16) overall; Supreme Court 1.35%, CORAAL 1.96%, EdAcc 1.92%,
Earnings-22 3.00%. The ordering "lowest on the Supreme Court, highest on Earnings-22" holds.

**S26. Line 297. "38,937 in all [CHECK: today's count]"** against "39,369 live cases" in the technical
record's summary. Another agent's figure; flagged because it is still marked.

#### Checked and found sound

Lines 15-16 (730 recordings, 627 hours: the file gives 626.5); 274-275 (sentence counts); Table 2's
Qwen3, Parakeet and Whisper rows (match `recordings.csv` to two decimals); 384-386 (level shares);
432-438 (AUC figures); 440-444 (weighted error rate); 491 ("an association, not a cause"); 465-467
("This is not a rate for all disagreements"); 518-526 (Noah against the judges, failed predictions
reported); section 5 as a whole.

---

### The AI-use statement (lines 587-606)

Accurate: Claude Code wrote nearly all the code and drafted the paper; Sonnet 5.5 and the local Qwen
3.8 27B are the judges; EmbeddingGemma, an NLI model and MiniCheck are named; Claude ran the GPU jobs
and started the RunPod runs after approval; NotebookLM for the literature.

Needs changing:

1. **"checked each number against the project's data"** overstates. Fix: "and checked the draft's
   numbers against the project's data on 8 December; an audit by Claude agents on 10-11 December found
   several that had gone stale, which I corrected [if he does]."
2. **"Claude proposed hypotheses 4 to 14, 9b and the design of the severity measure"** is not quite
   what the project's notes say. `hypothesis-tests.md` line 1192: "Noah proposed a decision tree and
   stronger models; Claude designed the features, the cross-validation and the test" (hypothesis 14).
   Line 1391: "Noah proposed measuring how substantial errors are with embeddings and negations ...
   Claude proposed the two definitions, the factors, the sample and the check". The paper also never
   names a hypothesis by number, so a reader cannot tell what "4 to 14" are. Fix: "Claude proposed
   most of the planned tests and their details; I chose which to run. I proposed measuring severity
   with embeddings and negations, and Claude designed the measure, the sample and the checks."
3. **Missing:** the 0-4 scale was "written for this study" (line 281), and its wording and the judge's
   prompt were drafted by Claude; if so, say so. The figures are drawn by code Claude wrote
   (`tools/paper_figures.py`). The small-sample statistics behind Figure 3 came from a research note
   Noah pasted in on 6 December (`research_notes/Capstone research/small-sample-severity-stats.md`);
   whichever tool wrote that note should be named. I could not tell which it was.
4. **Missing if used:** the second draw of 12,885 sentences (Sonnet only), and this audit.
5. Two `[CHECK Noah]` marks are still open in the statement itself (lines 589 and 595).

---

### Other copies (not Noah's paper)

- `paper-claude.md` lines 21-26 and 520 carry the same "barely predicts" sentences and line 410-411
  the same "none of the 24 pairs". It has no "1 million".
- `outline.md` lines 45-52: "The serious ones are mostly a lost or added 'not'" (the source of S1) and
  "The engines cannot be told apart on serious errors" (S3).
- Site: the severity page still shows the first draw only, which its README states. No instance of the
  three suspected phrases. Its title, "Most machine errors barely matter", is the judges' standard,
  not Noah's (he rated 24 of 96 serious against Sonnet's 7); the page says so lower down.
- `heilmeier-summary.md` (last updated 12 October, not reused in the paper): "Nobody publishes accuracy
  on real court audio scored as a record" (an absolute no search can prove); "Every model scored 2-4
  times worse as a record"; "Cost? Close to nothing" (since then: RunPod, and Sonnet batches of
  $38.61 for the second draw alone). Out of date, but only matters if it is handed in again.
- Midterm: the one reused claim, that Qwen3 reversed the meaning most often, is withdrawn in the paper
  at lines 411-413. Good.

---

### Corrections to the technical record

| Section | Text as it stands | Text it should be |
|---|---|---|
| Summary table (line 137) | "Can engines be ranked by serious errors? \| No: 0 of 24 pairs separate" | "No in the first draw (0 of 24 pairs separate); in both draws together (15,893 sentences, Sonnet only, 10 Dec) 4 of 24 separate, about 1 expected by chance, not predicted (6.4)" |
| 3.3, S1 row (line 219) | "0 of 24 engine pairs within a data set separate" | add "in the first draw; 4 of 24 in both draws together (10 Dec)" |
| 6.4, "Against WER" (line 1093-1094) | "per recording, WER's rank correlation with serious errors per hour is 0.64-0.92 (lowest on the Supreme Court); recordings within 0.2 points of WER differ two to ten times in serious errors per hour." | "per recording, WER's rank correlation with **the model's estimate of** serious errors per hour (Measure 2, not the judge's ratings) is 0.64-0.92 (lowest on the Supreme Court). The estimate sums over a recording's error sentences, so some of this correlation is built in. **The twelve most extreme pairs of** recordings within 0.2 points of WER (`same-wer-pairs.csv`, three per data set) differ two to ten times in estimated serious errors per hour." |
| 3.3, H2 row (line 199) | "On the Supreme Court the record has *fewer* slips than the engines" | "On the Supreme Court a *smaller share of the record's lone disagreements* are slips than of the engines' (4.7% vs 6.2%; a share of presumed errors, not a rate; the direction was seen after the test failed)" |
| 3.3, H4 row (line 202) | "Where two words sound alike, the record picks the right one more often than an engine." | Keep as the claim, and add to the result: "'Wrong pick' is the word a text-only judge (Qwen 3.8) turned down; nothing was heard." |
| Summary table (line 136) | "Serious errors per engine-hour, random sample, site's rule \| about 6 (4.2-8.1)" | Add: "by levels 3-4, the definition the paper uses, 7.9 (5.7-10.3); both draws 7.5 and 5.0" |

The same six apply to `technical-record.md`, whose text at these points is the same.

### Could not check

- **The number of error sentences after Nemotron's repair.** 987,291 is the 5 December table. The
  sentence table itself is not under `findings/`, and I did not rerun `tools/semantic_distance.py`.
  The repair changed 107 of 12,992 sentences in the second draw (0.8%), so the total will move by a
  fraction of a percent: "about 990,000" stays safe.
- **Word errors on the held-out terms** (OT2016, OT2018): not in `findings/recordings.csv`.
- **The 74%, the 53% (20 to 72%), 34 of 60, the firms' 155 and 43, the 78 times, the restart and grammar
  percentages, the reversal counts after the repair:** read in the project's files, not recomputed.
  Other agents have them.
- **Whether Claude drafted the 0-4 scale and the judge's prompt**, and **which tool wrote the
  small-sample research note**: not recorded where I looked.
- **`final-paper.pdf`**: not opened. If it was printed before Noah's last edits it may differ from
  `paper.md`.
- **Figure captions in the PNG files themselves**: I read the labels in `tools/paper_figures.py`
  (plain axis labels, no claims) and the captions in `paper.md`, not the images.

---
