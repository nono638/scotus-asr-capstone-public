# Numbers compared as numbers: `standard_numbers` (9 November 2026)

**Why.** The `standard` rule is Whisper's normaliser, the one the leaderboards use, but
the pipeline applies it one word at a time, so that each scored word can be traced back
to its time in the audio. Whisper's number rules only work on whole phrases, so "six oh
two" became "6 0 2" against the record's "602", "twenty twenty one" became "20 20 one",
and "sixteen percent" became "16 percent" against "16%". The leaderboards normalise the
whole text at once and never see this. An engine that writes numbers as spoken
(Nemotron does, whatever the prompt asks) was charged for formatting, not hearing.

**What.** `standard_numbers` (`pipeline/scotus_asr/scoring/normalize.py`) is `standard`
except that each run of number words ("six oh two", "one point five million dollars",
"four and a half percent") is normalised as one phrase. A run is number words, with
"and", "point", "a", "half" or "quarter" only between them, an optional unit
("percent", "dollars", "cents") at the end, and it stops at a comma or full stop. A lone
number word ("one of them", "no one") is left as it was. Every engine gets the same
rule; `standard` is unchanged, so every figure already published still reproduces. The
score stage now writes it as a fourth rule for anything scored from here on.

**Results** (`by-dataset.csv`; per recording in `per-recording.csv`; made by
`tools/rescore_numbers.py`, which re-reads every engine's saved transcription):

| Mean WER | standard | standard_numbers | change |
|---|---|---|---|
| Supreme Court, Qwen3 / Whisper / Parakeet | 4.88 / 6.26 / 6.16 | 4.67 / 6.24 / 6.15 | -0.21 / -0.02 / -0.01 |
| Supreme Court, Nemotron (280 s pieces) | 9.70 | 8.91 | -0.79 |
| Earnings-22, Qwen3 / Whisper / Parakeet | 12.60 / 13.52 / 13.39 | 12.05 / 13.39 / 12.71 | -0.55 / -0.13 / -0.68 |
| Earnings-22, Nemotron (280 s pieces) | 18.06 | 14.33 | -3.73 |
| CORAAL and EdAcc, every engine | | | within 0.15 |

On the 10 recordings per data set of the whole-recording test, Nemotron with 55-minute
pieces goes from 14.82 to 9.97 on Earnings-22 and from 6.38 to 5.23 on the Supreme Court.

**Check.** The script's `standard` figure matches each run's own `results/scores.csv`
exactly for every engine except Whisper: Whisper's stored scores date from 22 October,
before the 7 November seam clean-up (`a5c5a8f`), and were never rewritten. Freshly
scored, Whisper is 6.26 on the Supreme Court (stored 6.31), 13.52 on Earnings-22
(stored 14.73), 17.93 on CORAAL (17.97) and 14.00 on EdAcc (13.99).

**Fixed the same evening** with `tools/rescore_runs.py --stale`: 50 of the 51 scored run
folders were out of date. Some had only the missing `standard_numbers` rule; Whisper's,
and the September seven-model runs, also predated the October harmonise fixes and the
seam clean-up. Each was scored again in place with today's code. The old tables are
kept in each run's `superseded-scores-2026-11-09/`. Afterwards this script's check
reads 3,197 recordings, worst difference 0.0000. The paper's own figures come from
`findings/recordings.csv` (`tools/build_data.py`), which scores the transcripts afresh
each time, so they were never affected. The summary tables built from stored scores
(`findings/<data set>/engines*.csv`, `per-recording.csv`, `tools/summarise_runs.py`; and
the long-skip search, which reads each run's `omissions.csv`) still need rebuilding.
That is planned for after the whole-recording Nemotron runs, with the failure searches.

## Adopted as the headline rule (17 November 2026)

Noah: "we should adopt numbers how other ASR evaluation happens." `standard` itself now
reads a run of number words as one phrase (`WHOLE_NUMBER_PHRASES` in
`pipeline/scotus_asr/scoring/normalize.py`), so the line-up, the five searches, the judge's
cases, the spots and the site all use it; `standard_numbers` remains as a name for the same
rule. Figures labelled `standard` from before this date read numbers one word at a time.
It came up in Noah's screening: 5 of the 10 spots he marked as our bug were numbers
("nineteen thousand" against "19,000", "twenty six" against "2006").

Checked against the conventions: Whisper's `EnglishTextNormalizer`, given whole phrases,
turns "in twenty oh six" into "in 2006" and "three oh one ten" into "30110"; the Open ASR
Leaderboard applies a Whisper-style normalizer, number conversion included, to whole texts;
Rev's Earnings-21 tags numbers in the record so spoken forms match. The word-at-a-time
version matched none of them.

At the same time "etc." and "etcetera" became "et cetera" in harmonise's `ALTERNATES`. That
one is our own addition: OpenAI's normalizer keeps the two apart.
