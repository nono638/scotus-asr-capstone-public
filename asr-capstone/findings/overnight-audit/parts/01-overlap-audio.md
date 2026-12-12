# Audit part 1: overlapping speech and the audio conditions

> **Read with this in hand (11 December 2026).** After this report was written, a timing fault in the
> speech detector's per-second values was repaired and every step was run again, this report's script
> included. What moved, Supreme Court unless said: overlap only 8.09x (was 8.03x); overlap and a speaker
> change 7.89x (7.85x); speaker change only 3.98x (3.97x); low SNR adjusted 1.62x (1.65x); the model's
> predicted rate in overlap 31.89% (31.67%); per engine Whisper 6.47x, Nemotron 8.06x, Parakeet 8.98x,
> Qwen3 9.34x (6.42x, 8.00x, 8.93x, 9.28x); low SNR with one speaker 4.5 times (4.6); held-out overlap
> only 7.22x (7.20x), still twelve of twelve. Unchanged: the raw rates (39.2% against 3.9%), the four
> timing checks (`01-overlap-timing-checks.csv`, identical) and the held-out raw rates by engine. The
> `01-*.csv` files beside this report are the second run's. The text below is the first run's.

Audited 10-11 December 2026 by a Claude Code agent (audit only: nothing outside
`findings/overnight-audit/` and `tools/audit_overnight_overlap.py` was written). No GPU, no network.

## Summary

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

## Where the figures are claimed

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

## Noah's questions

### (a) How overlap, signal-to-noise and speaker change were detected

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

### (b) How much of the 8x could be a line-up or timing artefact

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

### (c) Per engine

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

### (d) The model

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

### (e) Post hoc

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

## Figure by figure

### 1. Overlap only 8.03x; overlap with a speaker change 7.85x; speaker change only 3.97x (Supreme Court)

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

### 2. "31% against 3.9%"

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

### 3. Low SNR 1.65x adjusted, 6.18 raw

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

### 4. The shares: 6% of words, 26% of errors

1. **Claimed:** 6.10 item 3 table (4.6% + 1.4% of words; 15.4% + 10.9% of errors), 6.11 ("6% and
   26%"), site headline (all four data sets: 7% and 20%).
2. **Counted:** four engines' reference tokens and errors by kind of second, where overlap wins over
   speaker change (`condition_followups.py`, `shares`). Whole data set.
3. **Code:** `error-shares.csv`: Supreme Court 4.57 + 1.42 = 5.99% of words, 15.38 + 10.86 = 26.24% of
   errors. All four: 7.16% and 20.20%. **Matches.**
4. **Verdict: holds.** Say which: "on the Supreme Court" (6% and 26%) or "in the four data sets" (7%
   and 20%). "Words" means engine-tokens of the record, pooled over four engines. The pooled
   four-data-set figure is weighted by size: 53% of the tokens are Supreme Court.

### 5. Clean-audio error rates

See the table under (c). **Matches** `clean-audio.csv`. **Verdict: holds.** "Clean" depends on labels
nobody has heard, and includes the "poor quality" flag the README marks "do not use" (a second is not
clean if that flag is on). Say "seconds with one speaker and no flag", as the site does.

### 6. The held-out test: all twelve confirmed, overlap 7.2x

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

## Corrections to the technical record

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

## Could not check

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
