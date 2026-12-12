# HATS-en: scouting notes

Written 6 December 2026. Noah asked whether HATS-en can be downloaded and what its licence
allows. The data files were downloaded and opened. Of the paper, a sub agent read the arXiv
abstract page and the full text (version 2) and reported back; Claude did not read it
directly, and its Figure 3 (the per-metric scores) was not read by either. "My count" means
worked out from the downloaded files. Sources are at the bottom, cited like [1].

**In short:** 1,000 English sentences, each with two faulty machine transcripts and three
people's votes on which of the two is better. It can be downloaded and used for analysis. It
is **not in this repository**: the data's own repository has no licence, so passing the file
on is not clearly allowed. It tests whether a measure prefers the transcript people preferred.
It does not hold severity ratings, and it is read audiobook speech, not a courtroom.

## 1. What it is

| | Value | Source |
|--|--|--|
| Comparisons | 1,000, in 50 batches of 20 | [1], my count |
| Each comparison | a reference sentence, hypothesis 1, hypothesis 2, votes for each, and which engine wrote each | my count from [2] |
| Votes | 3 per comparison, 3,000 in all; no ties are possible | my count |
| Agreement | 481 unanimous (48.1%), 519 split two to one; Fleiss' kappa 0.31 | my count; kappa from [1] |
| Annotators | 119 volunteers; a second round had a one-in-six chance of 20 Canadian dollars | [1] |
| The task | shown the reference and two hypotheses, "choose the one that better preserves meaning, reads more fluently, and is easier to understand"; no audio | [1] |
| Speech | LibriSpeech test-clean: read audiobooks | [1] |
| Sentence length | 4 to 39 words, median 12 | my count |
| Engines | whisper-base, GoogleSR, wav2vec2-base-960h, SpeechBrain CRDNN with RNN language model | [1], my count |
| Audio | not included; the `triplet_id` column names the LibriSpeech segment | my count |

In 12 comparisons one hypothesis is identical to the reference (my count).

**What the paper found**, on the 481 unanimous comparisons: word error rate picks the
hypothesis people picked 75.5% of the time, character error rate 86.3%. The embedding measure
SemDist beats word error rate; its lead over character error rate is within chance [1]. The
paper tests no LLM judge.

## 2. Licences

This is a reading of the stated terms, not legal advice.

| Thing | Stated licence | What that means here |
|--|--|--|
| The paper | CC BY 4.0 [1] | Quote and cite freely |
| The data, in its own repository `thibault-roux/HATS-en` | **None.** No licence file; the paper names none [1] [2] | Public to read and download. With no licence, copying it onward is not granted |
| The same data in `thibault-roux/metric-evaluator` (`datasets/hats-en.csv`, without the engine names) | MIT, "Copyright (c) 2023 Thibault Bañeras-Roux" [3] | MIT allows use, copying and passing on with the notice kept. But the notice dates from 2023, is worded for software, and names one of seven authors, so whether it was meant to cover this data is not certain |
| The reference sentences | LibriSpeech, CC BY 4.0 [4] | Credit LibriSpeech |
| The votes | Collected under approval from Algoma University's Research Ethics Board [1] | Only vote counts are released: no annotator ids, no ages, nothing personal (my count). The paper states no limit on use |
| GoogleSR's output | Not checked | Google's terms for its speech service were not looked up |

**So:** analysing it and reporting results, with the paper cited, is what the authors published
it for. Committing the file to this repository (which goes to GitHub and from there to the
public copy) is the step the licences do not clearly cover. If that is ever wanted, the clean
way is to ask the authors; any message is a draft for Noah to send.

## 3. How it fits this project, and how it does not

- **Fits:** a check against people that needs no listening by Noah. For each comparison, ask a
  measure which hypothesis is worse and count how often people agree. That can be run for
  embedding distance, MiniCheck, the severity model's serious chance, and Sonnet or Qwen as
  judges, beside the paper's figures for word and character error rate.
- **Does not fit:** it is a choice between two transcripts, not a level from 0 to 4, so it
  cannot check a severity scale directly. Three votes per comparison is thin. The speech is
  read audiobooks and the engines are small or old, so the errors are mostly misspelled and
  misheard words, not the dropped negations and left-out answers that matter in court.
- The French original, HATS (1,000 comparisons, 143 people, 7,150 choices [3]), is in the same
  repository and was not downloaded.

## 4. Where the files are, and how to get them again

On the 5090 laptop: `D:/scotus-corpus/hats-en/` (six files, about 0.7 MB), with a `SOURCE.md`
holding the checksums. To fetch them again, at the same commits:

```
https://raw.githubusercontent.com/thibault-roux/HATS-en/37dd0df3265186c3344eb0d269f117d076a4491e/hats-en-systems.csv
https://raw.githubusercontent.com/thibault-roux/HATS-en/37dd0df3265186c3344eb0d269f117d076a4491e/README.md
https://raw.githubusercontent.com/thibault-roux/metric-evaluator/044c593effe59fcf979df9efbdf90840fddec574/datasets/hats-en.csv
https://raw.githubusercontent.com/thibault-roux/metric-evaluator/044c593effe59fcf979df9efbdf90840fddec574/datasets/hats-en.txt
https://raw.githubusercontent.com/thibault-roux/metric-evaluator/044c593effe59fcf979df9efbdf90840fddec574/LICENSE
https://raw.githubusercontent.com/thibault-roux/metric-evaluator/044c593effe59fcf979df9efbdf90840fddec574/README.md
```

The two CSV files hold the same 1,000 comparisons and votes (my count); the first also names
the engines.

## Sources

1. Sharma, Bañeras-Roux, Pinto, Motlicek, Jung, Villatoro-Tello and Nam, "Rethinking
   Human-Aligned Evaluation: An Analysis of Semantic Metrics Beyond WER", arXiv 2609.21663,
   version 2 of 25 September 2026. https://arxiv.org/abs/2609.21663
2. https://github.com/thibault-roux/HATS-en (commit 37dd0df, 29 September 2026)
3. https://github.com/thibault-roux/metric-evaluator (commit 044c593, 13 October 2026)
4. LibriSpeech, https://www.openslr.org/12 ("License: CC BY 4.0", read 6 December 2026)
