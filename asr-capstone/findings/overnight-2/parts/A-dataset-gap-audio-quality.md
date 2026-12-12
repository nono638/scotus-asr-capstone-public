# A. Does the gap between data sets hold once measured audio quality is held equal?

Overnight 2, 11 December 2026. Written by Claude Code (Claude Fable 5.2). Post hoc: nothing here
was planned before the results were seen. No GPU, no network, no paid call. No existing file was
changed. Script: `tools/overnight2_dataset_gap.py`. Tables: `findings/overnight-2/A-*.csv`.

## Summary

Figures here are the corrected run's (11 Dec 2026): the script was run again after a timing fault
in the speech labels was repaired, and every figure that moved was replaced from the new
`A-*.csv` files. The first run's three headline ratios were 1.66, 2.00 and 1.73 (now 1.67, 1.97
and 1.69); `findings/overnight-2/README.md`, "Part A run again", says what moved. The first run's
files are in git at commit ed96445.

- **What holds.** The gap holds after controlling for measured audio quality. Raw, the four
  engines together make 2.7 (CORAAL), 2.2 (Earnings-22) and 2.5 (EdAcc) times the Supreme Court's
  errors per reference word. With the quality measures held equal the ratios are 1.5, 1.8 and 1.7.
  With quality and turn-taking held equal they are 1.7 (1.57 to 1.78), 2.0 (1.81 to 2.15) and 1.7
  (1.57 to 1.82). No interval comes near 1. It holds for each engine alone (lowest: Parakeet on
  CORAAL, 1.42, 1.33 to 1.51).
- **The plainest check.** On seconds that are good by every measure, with one speaker, the error
  rate is 3.1% on the Supreme Court against 8.2%, 7.9% and 6.8%: still 2.2 to 2.6 times.
- **What changes.** The gap is not the same size everywhere. It is largest in the best audio
  (2.5 to 3.4 times at the 30 dB cap) and it is gone below about 15 dB of SNR, where the Supreme
  Court is as bad as the others. Those seconds hold only 2.5% of the Supreme Court's words. So
  "the gap holds" is true of ordinary audio, not of the worst audio.
- **What to cut or not write.** Do not write that audio quality "explains" any share of the gap
  (the fall from 2.7 to about 1.7 invites it). Do not write that audio quality does or does not
  cause the gap. Do not use the "poor quality" label; I did not.
- **Weak spots.** The data sets overlap well on SNR, C50 and DNSMOS. They overlap badly on STOI and
  SI-SDR (98% of Supreme Court words score 0.95 or more on STOI; 37% of EdAcc's do), not at all on
  recording bandwidth for Earnings-22, and not at all on speech level for CORAAL. The adjusted
  ratios lean on thin Supreme Court data in the low bands.

Suggested wording, if the paper wants one sentence: "The gap holds after controlling for measured
audio quality: with signal-to-noise ratio, reverberation, two quality scores, narrowband audio and
turn-taking held equal, the other three data sets still have about 1.7 to 2.0 times the Supreme
Court's error rate (raw: 2.2 to 2.7 times). This was looked at after the results were known, and
the quality measures are programs' estimates."

## What was counted

- **Error rate**: (substituted + deleted + inserted tokens) over (correct + substituted + deleted
  tokens), added up over the seconds in a group. Pooled, never a mean of recordings.
- **Source**: `D:/scotus-corpus/experiments/audio-conditions/full/master/seconds.parquet`
  (2,255,319 seconds, 730 recordings: Supreme Court 258, CORAAL 271, Earnings-22 125, EdAcc 76).
  The four engines every data set has: Qwen3, Nemotron, Parakeet, Whisper.
- **Whole data sets, not samples.** Every second of every recording is in.
- **Check against the existing figures.** My whole-data-set rates match the README's master-table
  figures to 0.01 (for example Qwen3 4.12 / 12.74 / 10.77 / 10.85; README 4.12 / 12.75 / 10.78 /
  10.85, which is from the word table and includes the 0.005% of tokens past the last second).
  My "clean" rates differ a little from `clean-audio.csv` (Qwen3 Supreme Court 3.07 against 3.05)
  because I did not remove "poor quality" seconds. **Matches.**

Whole data sets, four engines added together (each reference word counts four times):

| | Errors | Reference tokens | Error rate | Ratio to Supreme Court |
|---|---|---|---|---|
| Supreme Court | 653,618 | 13,088,567 | 4.99% | |
| CORAAL | 887,718 | 6,544,065 | 13.57% | 2.72 |
| Earnings-22 | 440,965 | 3,927,746 | 11.23% | 2.25 |
| EdAcc | 150,636 | 1,219,944 | 12.35% | 2.47 |

**The quality measures used**, per second: Brouhaha SNR read where Silero or pyannote also hear
speech (`nz_snr_db_agreed`, capped at 30 dB); Brouhaha C50 (reverberation); DNSMOS overall; SQUIM
STOI, SI-SDR and PESQ; the narrowband flag; the "reverberant speaker" label. DNSMOS and SQUIM score
10-second windows; each second takes its window's score. A window with under 5 s of speech is its
own band. The low and very-low SNR labels are the SNR bands under 10 dB and under 5 dB (I checked:
they coincide but for 136 seconds), so the bands replace them.

**"Poor quality": not used anywhere.** The README marks it "do not use" because DNSMOS and SQUIM
never agreed on a poor window. I used the two tools' continuous scores as separate bands instead.
This also means my "clean" is not quite the follow-ups' "clean", which removed those seconds.

**Turn-taking** is kept apart from quality: the four-way term from `condition_model.py` (one
speaker and no change / speaker change only / overlap only / both).

## 1. Do the data sets overlap in quality? (`A-support.csv`)

Share of each data set's reference tokens in each band. The file also has seconds and counts.

| SNR band | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| under 5 dB | 0.15% (4,961 tokens) | 2.9% | 0.2% (2,304) | 1.7% (5,124) |
| 5 to 10 | 0.6% | 6.5% | 0.6% | 2.6% |
| 10 to 15 | 1.7% | 11.8% | 1.5% | 3.4% |
| 15 to 20 | 5.1% | 15.6% | 3.3% | 4.0% |
| 20 to 25 | 17.4% | 16.1% | 6.4% | 4.7% |
| 25 to 30 | 35.9% | 16.7% | 14.9% | 9.7% |
| 30 (the cap) | 36.4% | 19.3% | 67.9% | 65.6% |
| no SNR (no agreed speech) | 2.8% | 11.1% | 5.2% | 8.3% |

| SQUIM STOI band | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| under 0.8 | 0.02% (734 tokens) | 3.1% | 4.8% | 4.3% |
| 0.8 to 0.9 | 0.2% (5,342) | 9.0% | 14.8% | 20.0% |
| 0.9 to 0.95 | 1.7% (54,045) | 15.6% | 23.2% | 34.1% |
| 0.95 to 0.98 | 28.5% | 26.9% | 24.3% | 28.5% |
| 0.98 or more | 69.1% | 28.8% | 21.2% | 8.1% |
| window under 5 s speech | 0.6% | 16.6% | 11.7% | 5.1% |

| DNSMOS overall | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| under 2.5 | 7.7% | 15.5% | 7.0% | 9.5% |
| 2.5 to 2.75 | 26.7% | 17.8% | 12.6% | 13.7% |
| 2.75 to 3.0 | 42.6% | 25.6% | 24.0% | 25.5% |
| 3.0 to 3.25 | 20.3% | 19.5% | 29.9% | 29.1% |
| 3.25 or more | 2.2% | 5.1% | 14.8% | 17.1% |

Reading it:

- **SNR: good overlap, and the Supreme Court is not the cleanest.** Earnings-22 and EdAcc have 68%
  and 66% of their words at the 30 dB cap; the Supreme Court has 36%. Only CORAAL is noisier than the
  Supreme Court by this measure. So SNR cannot be why Earnings-22 and EdAcc do worse, whatever
  else is true. The cap hides any difference above 30 dB.
- **C50 and DNSMOS: good overlap.** Every band has tens of thousands of tokens on every side,
  except C50 under 10 dB (65 Supreme Court tokens).
- **STOI, SI-SDR, PESQ: poor overlap at the low end.** 97.6% of Supreme Court words are at STOI
  0.95 or more; 55.8% of CORAAL's, 45.5% of Earnings-22's and 36.6% of EdAcc's are. The Supreme
  Court's few low-STOI seconds are mostly overlap and turn changes, not ordinary speech.
- **Recording bandwidth: no overlap with Earnings-22.** 95% of Earnings-22 words are in recordings
  that stop below 8 kHz; no Supreme Court recording does (91% are 12 to 16 kHz). The narrowband
  flag covers 23% of Earnings-22 words and 0.09% of the Supreme Court's (3,068 tokens). Bandwidth
  cannot be held equal between these two. It is in the model only as the narrowband flag.
- **Speech level: no overlap with CORAAL.** 83% of CORAAL words are quieter than -30 LUFS; 1.2% of
  the Supreme Court's are. Level is recording gain more than quality, so it is only in a
  side model.
- **Good by every measure** (defined below): 41.0% of Supreme Court words, 25.8% of CORAAL's,
  25.3% of Earnings-22's, 18.7% of EdAcc's.

## 2. Matched comparison (`A-matched.csv`, `A-standardised.csv`)

### 2a. Inside the same band

Four engines together, all seconds. Error rate, and in brackets the ratio to the Supreme Court's
rate in the same band. Every cell has at least 5,000 tokens on both sides.

| SNR band | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| under 5 dB | 32.8% | 24.1% (0.74) | 30.1% (0.92) | 33.7% (1.03) |
| 5 to 10 | 29.0% | 19.9% (0.69) | 23.3% (0.80) | 28.3% (0.97) |
| 10 to 15 | 20.9% | 16.5% (0.79) | 17.8% (0.85) | 24.7% (1.18) |
| 15 to 20 | 11.3% | 13.7% (1.21) | 14.0% (1.24) | 19.5% (1.72) |
| 20 to 25 | 5.9% | 11.4% (1.92) | 12.1% (2.04) | 15.9% (2.68) |
| 25 to 30 | 4.0% | 9.7% (2.43) | 11.3% (2.82) | 12.8% (3.21) |
| 30 (the cap) | 3.1% | 7.6% (2.48) | 10.3% (3.36) | 8.8% (2.88) |

Single-speaker seconds only (no overlap, no speaker change), same bands:

| SNR band | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| under 5 dB | 21.5% (7,793 tokens x 4) | 20.1% (0.93) | 29.3% (1.36) | 25.6% (1.19) |
| 5 to 10 | 18.1% | 15.8% (0.87) | 22.5% (1.24) | 20.5% (1.13) |
| 10 to 15 | 13.5% | 13.7% (1.01) | 17.2% (1.27) | 18.1% (1.34) |
| 15 to 20 | 7.8% | 12.0% (1.54) | 13.7% (1.75) | 15.8% (2.02) |
| 20 to 25 | 4.8% | 10.5% (2.21) | 11.9% (2.50) | 12.8% (2.70) |
| 25 to 30 | 3.5% | 9.3% (2.68) | 11.2% (3.23) | 11.1% (3.22) |
| 30 (the cap) | 2.8% | 7.4% (2.62) | 10.3% (3.64) | 8.2% (2.91) |

**The gap shrinks as the audio gets worse and is gone below about 15 dB.** The Supreme Court's
error rate climbs tenfold from the cap to under 5 dB; CORAAL's climbs threefold. Bad seconds are
bad everywhere; good seconds are much better on the Supreme Court. The bands under 15 dB hold 2.5%
of the Supreme Court's words, 21% of CORAAL's, 2.4% of Earnings-22's and 7.7% of EdAcc's.

Other measures, all seconds, range of the ratio across bands (thin cells left out):

| Measure | CORAAL | Earnings-22 | EdAcc | Note |
|---|---|---|---|---|
| DNSMOS overall (6 bands) | 2.07 to 2.60 | 2.25 to 2.74 | 2.24 to 2.69 | flat: the gap is the same in every band |
| C50 (5 bands, 10 dB and up) | 2.34 to 3.46 | 1.84 to 2.70 | 2.31 to 3.24 | |
| STOI (4 bands, 0.8 and up) | 1.18 to 2.33 | 0.82 to 2.11 | 0.95 to 1.79 | no gap at 0.9 to 0.95, where the Supreme Court has 1.7% of its words at 12.8% errors |
| SI-SDR (5 bands) | 1.13 to 2.82 | 0.94 to 2.62 | 0.96 to 2.02 | no gap at 0 to 15 dB (10% of Supreme Court words) |
| PESQ (5 bands) | 1.67 to 3.05 | 1.33 to 2.85 | 1.59 to 2.50 | |
| not narrowband | 2.72 | 2.11 | 2.46 | |

In single-speaker seconds every one of these cells is above 1.2 (STOI 0.9 to 0.95: 1.54, 1.25,
1.21; SI-SDR 10 to 15: 1.70, 1.51, 1.34). So the bands with no gap in the "all seconds" table are
mostly the Supreme Court's overlap and turn-change seconds sitting in its low-score bands.

Per engine the pattern is the same (the file has every engine). In single-speaker seconds at SNR
20 dB or more, every engine's ratio is between 1.95 and 4.61.

### 2b. The stricter version: clean, and good by every measure

- **Single speaker**: one speaker, no speaker change.
- **Clean**: single speaker, and none of low SNR, music, laughter, not English, reverberant speaker.
- **Good by every measure**: clean, and SNR 20 dB or more, STOI 0.95 or more, SI-SDR 15 dB or
  more, DNSMOS 2.75 or more, C50 30 dB or more, not narrowband.

Four engines together: errors / reference tokens = error rate (ratio to the Supreme Court).

| Subset | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| all seconds | 4.99% | 13.57% (2.72) | 11.23% (2.25) | 12.35% (2.47) |
| single speaker | 482,110 / 12,304,363 = 3.92% | 685,181 / 5,791,399 = 11.83% (3.02) | 426,252 / 3,849,237 = 11.07% (2.82) | 108,542 / 1,060,243 = 10.24% (2.61) |
| clean | 473,361 / 12,250,016 = 3.86% | 591,213 / 5,259,496 = 11.24% (2.91) | 393,718 / 3,728,074 = 10.56% (2.74) | 101,989 / 1,027,312 = 9.93% (2.57) |
| good by every measure | 168,846 / 5,382,272 = 3.14% | 139,233 / 1,696,551 = 8.21% (2.61) | 78,472 / 997,453 = 7.87% (2.51) | 15,655 / 229,604 = 6.82% (2.17) |

Good by every measure, each engine (error rate; ratio with a 95% interval clustered by recording):

| Engine | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| Qwen3 | 2.44% | 7.75%, 3.18 (2.89-3.49) | 7.29%, 2.99 (2.62-3.41) | 6.18%, 2.53 (2.19-2.93) |
| Nemotron | 3.03% | 6.99%, 2.31 (2.08-2.57) | 7.33%, 2.42 (2.15-2.72) | 6.71%, 2.22 (1.88-2.61) |
| Parakeet | 3.35% | 7.90%, 2.36 (2.15-2.59) | 7.75%, 2.31 (2.09-2.56) | 7.20%, 2.15 (1.86-2.48) |
| Whisper | 3.73% | 10.15%, 2.72 (2.50-2.96) | 9.09%, 2.44 (2.23-2.67) | 7.19%, 1.93 (1.67-2.22) |

Recordings with any such second: 258, 249, 108, 72. Taking out the bad seconds lowers every data
set's error rate by about the same proportion, so the ratio hardly moves. Removing turn-taking
alone makes the gap wider (2.7 to 3.0 for CORAAL), because overlap and speaker changes hurt the
Supreme Court proportionally more.

### 2c. Each data set re-weighted to the Supreme Court's mix of quality

Direct standardisation: split the seconds into strata by their bands; keep the strata where both
data sets have at least 500 reference tokens per engine; give each stratum the Supreme Court's
share of tokens; compare. Four engines together; interval from resampling recordings 300 times.

| Strata | Data set | Supreme Court tokens covered | Its own tokens covered | Its rate at the Supreme Court's mix | Supreme Court, same strata | Ratio (95%) | Raw ratio |
|---|---|---|---|---|---|---|---|
| SNR (8 bands) | CORAAL | 100% | 100% | 10.00% | 4.99% | 2.00 (1.89-2.14) | 2.72 |
| | Earnings-22 | 100% | 100% | 11.56% | 4.99% | 2.31 (2.06-2.58) | 2.25 |
| | EdAcc | 100% | 100% | 12.78% | 4.99% | 2.56 (2.42-2.72) | 2.47 |
| SNR x STOI x SI-SDR | CORAAL | 99.7% | 83.0% | 9.28% | 4.96% | 1.87 (1.76-2.03) | 2.72 |
| | Earnings-22 | 97.4% | 84.9% | 8.29% | 4.64% | 1.79 (1.60-1.97) | 2.25 |
| | EdAcc | 79.1% | 82.8% | 8.50% | 4.45% | 1.91 (1.63-2.18) | 2.47 |
| all eight quality measures | CORAAL | 46.7% | 39.3% | 8.79% | 4.18% | 2.10 (1.94-2.29) | 2.72 |
| | Earnings-22 | 27.5% | 26.3% | 7.72% | 2.98% | 2.59 (2.24-3.02) | 2.25 |
| | EdAcc | 2.1% | 10.1% | 7.67% | 3.54% | 2.17 (1.85-2.59) | 2.47 |
| all eight x turn-taking | CORAAL | 44.0% | 35.1% | 8.40% | 3.43% | 2.45 (2.25-2.67) | 2.72 |
| | Earnings-22 | 26.7% | 25.4% | 7.69% | 2.74% | 2.80 (2.43-3.23) | 2.25 |
| | EdAcc | 2.0% | 8.7% | 7.23% | 3.12% | 2.32 (2.01-2.80) | 2.47 |

The last two rows cut the data into thousands of strata and too few are shared (2% of the Supreme
Court's words for EdAcc). Trust the first two schemes; read the last two as "nothing reverses when
the match is made very fine". Per engine (no interval computed) the ratios run from 1.63 to 3.51.

## 3. Regression (`A-regression.csv`)

Poisson regression of errors with log(reference tokens) as the offset, as `condition_model.py`
does. One term per data set (Supreme Court the comparison), one per engine, one per band of each
measure (so no straight-line assumption). Seconds are added into cells (recording x engine x
bands), which loses nothing. Standard errors clustered by recording (730 clusters). A band with
under 2,000 tokens or 5 recordings gets no term of its own. Every model converged.

Rate ratio against the Supreme Court (95% interval), four engines:

| Model | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|
| raw (data set + engine) | 2.72 (2.56-2.89) | 2.25 (2.02-2.50) | 2.47 (2.29-2.67) |
| + SNR bands only | 1.87 (1.75-1.99) | 2.39 (2.16-2.64) | 2.33 (2.18-2.50) |
| + turn-taking only | 2.49 (2.35-2.63) | 2.45 (2.21-2.72) | 2.18 (2.02-2.34) |
| **+ quality** (SNR, C50, DNSMOS, STOI, SI-SDR, PESQ, narrowband, reverberant speaker) | **1.54 (1.44-1.66)** | **1.78 (1.63-1.95)** | **1.71 (1.58-1.84)** |
| **+ quality + turn-taking** | **1.67 (1.57-1.78)** | **1.97 (1.81-2.15)** | **1.69 (1.57-1.82)** |
| + quality + turn-taking + music, laughter, not English, fast, slow | 1.66 (1.56-1.77) | 1.92 (1.77-2.09) | 1.68 (1.55-1.81) |
| + quality + turn-taking + energy above 4 kHz + speech level | 1.79 (1.63-1.96) | 1.83 (1.63-2.05) | 1.71 (1.58-1.85) |

Numerators and denominators of the main rows are the whole-data-set counts in the first table.

Each engine alone:

| Engine | Model | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| Qwen3 | raw | 3.10 (2.90-3.30) | 2.62 (2.27-3.01) | 2.64 (2.43-2.85) |
| | quality | 1.75 (1.62-1.89) | 2.02 (1.78-2.28) | 1.80 (1.66-1.96) |
| | quality + turn-taking | 1.90 (1.78-2.04) | 2.24 (1.99-2.53) | 1.79 (1.65-1.95) |
| Nemotron | raw | 2.50 (2.32-2.69) | 2.15 (1.93-2.40) | 2.61 (2.39-2.85) |
| | quality | 1.35 (1.25-1.46) | 1.68 (1.53-1.86) | 1.70 (1.56-1.86) |
| | quality + turn-taking | 1.48 (1.38-1.58) | 1.88 (1.71-2.07) | 1.68 (1.54-1.83) |
| Parakeet | raw | 2.38 (2.24-2.54) | 2.09 (1.88-2.32) | 2.30 (2.13-2.48) |
| | quality | 1.30 (1.21-1.40) | 1.63 (1.49-1.78) | 1.55 (1.44-1.67) |
| | quality + turn-taking | 1.42 (1.33-1.51) | 1.81 (1.66-1.97) | 1.54 (1.43-1.65) |
| Whisper | raw | 2.96 (2.80-3.13) | 2.22 (2.03-2.42) | 2.40 (2.21-2.61) |
| | quality | 1.80 (1.69-1.93) | 1.85 (1.71-2.00) | 1.78 (1.64-1.93) |
| | quality + turn-taking | 1.92 (1.81-2.05) | 2.01 (1.86-2.18) | 1.76 (1.63-1.91) |

Checks on subsets (four engines):

| Sample | Model | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| single speaker | raw | 3.02 (2.83-3.22) | 2.83 (2.54-3.14) | 2.61 (2.39-2.86) |
| single speaker | quality | 1.96 (1.82-2.11) | 2.25 (2.05-2.46) | 2.00 (1.83-2.19) |
| clean | quality | 2.01 (1.87-2.16) | 2.21 (2.04-2.40) | 2.02 (1.84-2.21) |
| good by every measure | raw | 2.62 (2.39-2.86) | 2.51 (2.28-2.76) | 2.17 (1.88-2.51) |
| all seconds, CORAAL's interviewers left out | raw | 2.31 (2.15-2.48) | | |
| all seconds, CORAAL's interviewers left out | quality + turn-taking | 1.63 (1.52-1.75) | 1.96 (1.79-2.14) | 1.66 (1.54-1.80) |

Leaving out CORAAL's interviewers (seconds whose main speaker is not an interviewee, by
`condition_model.py`'s rule) lowers CORAAL's raw ratio from 2.72 to 2.31. The adjusted ratio
hardly moves (1.67 to 1.63).

**How to read the regression, and its limit.** The model gives every data set the same quality
effects. Section 2a shows they are not the same: quality matters far more on the Supreme Court. So
the regression's single ratio is an average of a gap that is about 2.5 to 3.5 in good audio and
about 1 in the worst audio. It is a fair one-number summary, not a constant. The number also
depends on how the match is made: 1.5 to 2.0 from the regression, 1.8 to 2.6 from re-weighting,
2.2 to 2.6 on seconds good by every measure. Every version is well above 1. "About 1.5 to 2.6
times, depending on the method" is the honest range; "about 1.7 to 2.0" is the main model's.

Why the ratio falls for Earnings-22 and EdAcc though their SNR is better than the Supreme Court's:
the fall comes from STOI, SI-SDR and PESQ, on which the Supreme Court scores much higher. Those are
the measures with the poorest overlap (section 1), so that part of the adjustment rests on the
Supreme Court's few low-scoring seconds.

## 4. What holds, plainly

1. **Holds:** "The gap holds after controlling for measured audio quality." Raw 2.2 to 2.7 times;
   adjusted 1.7 to 2.0 times (quality and turn-taking), each engine between 1.4 and 2.2, every
   interval clear of 1. On audio that is good by every measure, 2.2 to 2.6 times.
2. **Holds, and worth a clause:** the gap is in ordinary audio. Below about 15 dB of SNR there is
   no gap; that is 2.5% of the Supreme Court's words.
3. **Holds:** the Supreme Court is not the cleanest data set by SNR. Earnings-22 and EdAcc sit at
   the 30 dB cap for 68% and 66% of their words, the Supreme Court for 36%.
4. **Do not say:** that audio quality explains a share of the gap, causes it, or does not cause
   it. The ratio moving from 2.7 to 1.7 is what a model with these terms gives. It is not a
   measured share. That is the limit Noah set, and the data support nothing stronger.
5. **Do not say** "with audio held equal" without "measured". Bandwidth for Earnings-22 and speech
   level for CORAAL could not be held equal at all.

**Not controlled.** Any of these may be part of what remains, or of what the quality terms took:

- The speakers: accent and dialect. CORAAL is all African American English. EdAcc is accented and
  second-language English. Earnings-22 has many non-native speakers.
- Speaking style: sociolinguistic interview, video or phone call between two people, earnings
  call, formal argument from prepared notes.
- Reference transcript conventions. CORAAL's is verbatim. Each data set has its own rules for
  fillers, false starts and numbers. An "error" is a difference from the reference.
- CORAAL's interviewers are counted (one check above leaves them out).
- Topic and vocabulary: legal argument against everyday talk and company finance.
- What the engines were trained on. Supreme Court audio and transcripts are public; I did not
  check any engine's training data.
- The quality labels are models' estimates. Nobody has listened to check them. Brouhaha's SNR and
  C50 were trained on synthetic mixtures and are relative on tape and telephone audio. DNSMOS and
  SQUIM were trained on simulated audio and are untested on narrowband audio.
- SNR is capped at 30 dB, so audio at 35 dB and at 60 dB look the same.
- Mislabelled seconds leave quality differences inside each band (residual confounding).
- Microphone distance, codec and compression, beyond what the scores pick up.
- All of it is post hoc. No prediction was written down first. No held-out data.

## Could not check

- Whether any quality label is right. No listening was done.
- Bandwidth held equal between the Supreme Court and Earnings-22: there is no shared range.
- Speech level held equal between the Supreme Court and CORAAL: there is no shared range.
- A within-recording version. A recording belongs to one data set, so the data-set term cannot be
  estimated inside recordings.
- Speaker held equal. The data sets share no speakers.
- Intervals for the per-engine re-weighted ratios (only the four-engine rows were resampled).
- A few seconds carry very many reference tokens (up to 936 in one Supreme Court second), where a
  long run of deleted words was placed in time from its neighbours. I did not look into them.
  They move tokens between bands, not between data sets.
- The paper and the technical record were not searched for sentences on this gap; this part was
  the analysis only.

## Files

- `tools/overnight2_dataset_gap.py`: the script. Run with
  `D:\audio-labels-env\venvs\tables\Scripts\python.exe tools/overnight2_dataset_gap.py`
  (about 15 minutes; `--regression-only` for the last table alone).
- `findings/overnight-2/A-support.csv`: section 1 (280 rows).
- `findings/overnight-2/A-matched.csv`: sections 2a and 2b, every engine and band.
- `findings/overnight-2/A-standardised.csv`: section 2c (60 rows).
- `findings/overnight-2/A-regression.csv`: section 3 (90 rows).
