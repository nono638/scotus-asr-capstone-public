# The second overnight job: six parts (10 to 11 December 2026)

Six questions Noah asked on the night of 10 to 11 December 2026. The answers, with a plain summary first
(what holds, what changes, what to cut, what Noah needs to do), are in `final-paper/overnight-2.md`.

**How it was done.** Subagents took the parts, wrote new scripts and new tables only, and wrote one
report each in `parts/`. Nothing that already existed was edited. No graphics card, paid call or network
request was used. Everything here was looked at after the results were known; none of it is a planned
test.

## The six questions

| Part | The question | How it was done |
|---|---|---|
| A | Do CORAAL, Earnings-22 and EdAcc stay worse than the Supreme Court once measured audio quality is held equal? | Every second of all 730 recordings, four engines. The gap compared inside the same band of each quality measure, on seconds good by every measure, with each data set re-weighted to the Supreme Court's mix, and in a regression with quality and turn-taking terms. |
| B | What does a set of cards drawn at random look like, so that ratings on cards can speak for a typical error? | 300 sentences with an error (100 each for the Supreme Court, CORAAL and EdAcc) drawn in five equal bands of the severity model's score, seed 20261211, and laid out as the site lays out a card, on a local page. |
| C | Where does the scoring's text normalizer change what is scored in a way a reader would not expect, and how far can each rule move an error rate? | 181 test sentences and 68 test pairs through each rule; every recording scored again with one rule switched off at a time (contractions, fillers, "hm"); counts of what each rule hides or creates. |
| D | How does each engine score under a rule built from the court reporters' (NCRA) grading guide, next to the benchmark rule? | The same rescoring under the NCRA rule and under OpenAI's normalizer alone; a notebook that shows both side by side. |
| E | Weighted back to all the error sentences they stand for, what share of error sentences does Noah call serious, against the two judges on the same sentences? | Noah's 96 ratings, each weighted by one over its chance of reaching him; ranges from resampling recordings; a paired exact test. |
| F | How many answers did each other rater give on the site, and how well do two raters agree? | **Not done.** The site's ratings are only in the online database. The script is written and tested on made-up data; `parts/F-other-raters.md` gives the two steps Noah needs to take. |

## How to run each script again

All from `asr-capstone`. Each script's docstring says more.

| Part | Command | Needs |
|---|---|---|
| A | `D:\audio-labels-env\venvs\tables\Scripts\python.exe tools/overnight2_dataset_gap.py` (`--regression-only` for the last table alone) | The master tables on `D:/scotus-corpus/`; about 15 minutes |
| B | `..\.venv\Scripts\python.exe tools\overnight2_random_cards.py build` (draw, cut the clips, write everything); `page` (the page again, no audio cut); `serve` (the page at `http://127.0.0.1:8811/`) | The severity tables and the recordings on `D:`; `build` takes about 25 minutes |
| C, D | `..\.venv\Scripts\python.exe tools\overnight2_normalizer_quirks.py` (`--probes-only` needs no `D:`; `--limit 3` is a quick test) | The stored transcripts on `D:`; about 20 minutes |
| D, the notebook | `..\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace notebooks\overnight2-normalizers.ipynb` | Only this folder |
| E | `..\.venv\Scripts\python.exe tools\overnight2_raters.py noah` | Only the repository; a few seconds |
| F | `..\.venv\Scripts\python.exe tools\overnight2_raters.py site <answers-all-DATE.csv> --noah-uid <id>` | The file the site's admin page downloads, which only Noah can make. Keep that file out of git |

## Files

| Files | What they hold |
|---|---|
| `parts/*.md` | The six reports, one per part. |
| `A-support.csv` | A: how much of each data set's speech falls in each band of each quality measure. |
| `A-matched.csv` | A: error rates per band, engine and data set, and the ratio to the Supreme Court's rate in the same band; the "clean" and "good by every measure" subsets. |
| `A-standardised.csv` | A: each data set's error rate re-weighted to the Supreme Court's mix of quality. |
| `A-regression.csv` | A: the data-set ratios from the regression, raw and with quality and turn-taking held equal, four engines together and each alone. |
| `B-random-cards-sample.csv` | B: the 300 cards: recording, engine, sentence, times, band, weight, seed. No ratings. |
| `B-random-cards-bands.csv`, `B-random-cards-skipped.csv` | B: each band's score range, pool and weight; the one drawn sentence skipped as stale. |
| `random-cards/index.html` | B: the local page. Open it in a browser; it reads the clips from `D:`. Not published. |
| `random-cards/cards-data.js` | B: the cards' words, times and waveforms (2.3 MB). **Not in git**; `overnight2_random_cards.py build` remakes it. Without it the page shows no cards. |
| `C-probes.csv`, `C-probe-pairs.csv` | C: the test sentences through each normalizer, and the errors each rule counts on the test pairs. |
| `C-contractions.csv`, `C-contraction-pairs.csv` | C: per data set, engine and contraction rule, how often the form is written and what the rule hides or creates; the commonest written pairs. |
| `C-other-rules.csv`, `C-other-pairs.csv`, `C-word-forms.csv` | C: the same for the other rules (yes and no sounds, fillers, numbers, titles, spelling, hyphens, brackets); how often each filler spelling is written. |
| `C-wer-switches.csv` | C: every engine's error rate with one rule switched off at a time. |
| `D-probes.csv`, `D-probe-pairs.csv` | D: the test sentences and pairs, as the notebook reads them. |
| `D-wer-by-rule.csv`, `D-wer-per-recording.csv` | D: error rates under the benchmark rule, OpenAI's normalizer alone and the NCRA rule, pooled and per recording. |
| `D-disagreements.csv` | D: errors one rule counts and the other does not, by kind. |
| `D-real-pairs.csv` | D: 48 real stretches where the two rules score differently. Twelve are short Earnings-22 text excerpts; Noah decides before this goes anywhere public. |
| `E-weighted-serious.csv` | E: each rater's serious share, unweighted and weighted, with ranges. Totals only. |
| `E-crosstab-serious.csv`, `E-strata.csv` | E: the 2 by 2 counts behind the paired test; how many rated sentences each data set and group holds. Totals only. |
| `F-*.csv` | F: not made yet. `overnight2_raters.py site` writes them, as totals with no ids. |

The clips for the random cards (115.8 MB) are at `D:/scotus-corpus/experiments/overnight-2/random-cards/`,
outside git.

## A miscount in one column, corrected (11 December 2026)

In `C-other-rules.csv`, the `charged_stretches` figure in the rows for "a scored token with no
letter or digit" counted such tokens, not stretches. A code review found it;
`tools/overnight2_normalizer_quirks.py` now adds 1 per stretch, and the whole script was run again the
same day. Only that column changed (Earnings-22: 2,250, 2,242, 2,257 and 2,248 stretches for Qwen3,
Whisper, Parakeet and Nemotron, where it said 2,273, 2,298, 2,273 and 2,271). Every other part C and
part D table came out identical. No figure quoted from part C used that column.

## Part A run again on 11 December 2026

A code review found a timing fault in the speech detector's per-second values, which the SNR
measure uses (`findings/audio-conditions/README.md`, "Corrections after a code review"). The labels
were repaired and `overnight2_dataset_gap.py` was run again; the `A-*.csv` files here are the second
run's. **Part A's answer holds.** With quality and turn-taking held equal the ratios to the Supreme
Court are 1.67 (1.57 to 1.78) for CORAAL, 1.97 (1.81 to 2.15) for Earnings-22 and 1.69 (1.57 to
1.82) for EdAcc; they were 1.66, 2.00 and 1.73. Raw ratios are unchanged. On seconds good by every
measure with one speaker: 3.1% on the Supreme Court against 8.2%, 7.9% and 6.8% (was 3.2% against
8.4%, 7.9% and 6.9%). The gap is still gone below about 15 dB. The largest change is in how many words have no SNR at all (no second detector agreed there was speech): 2.8% of the Supreme Court's words, was 0.6%; 11.1%, 5.2% and 8.3% on the other three, was 7.5%, 2.5% and 3.7%. That is the repair working, not a new fault (see the corrections in `findings/audio-conditions/README.md`). The largest move in any regression
row is 0.06. `parts/A-dataset-gap-audio-quality.md` and `final-paper/overnight-2.md` were brought up to the second
run's figures the same day.

## Part F run on 11 December 2026

Noah downloaded every answer from the admin page that afternoon (the file is kept on `D:`, outside
git) and the script was run on it: `F-rater-counts.csv` and `F-agreement.csv` (`F-crosstab.csv` is
empty, see below).

- **Two raters, 62 answers.** One account has 51 answers (44 Supreme Court, 4 CORAAL, 3 EdAcc), all
  given on 26 November. The other has 11 (9 Supreme Court, 2 CORAAL), given from 24 to 26 November.
  Both say they are court reporters. No test or robot account is in the file.
- **Which account is Noah's is not certain.** Nothing in the file said. Noah thought "probably the
  one with 11 answers", so the tables call that one "Noah" and the other "rater A". If it is the other
  way round, swap the two names; no figure changes.
- **No agreement figure.** The two rated 9 clips in common. The script gives agreement and a
  cross-table only from 10 shared clips up, so that a table of totals cannot be read back into one
  person's answers. So there is nothing to report on agreement yet.
- **Still true:** the rating queue was not random, so nothing here is a rate for errors in general.
- **So this does not happen again,** the admin page's export now has a `mine` column that marks the
  signed-in admin's own rows (`site-decisions.md`, 11 Dec), and the script reads it. It takes effect
  once the site is next deployed.
