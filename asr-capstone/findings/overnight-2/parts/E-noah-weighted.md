# E. Noah's 96 severity ratings, weighted back

## Summary

- **Holds.** Noah calls far more error sentences serious than either judge does. Unweighted: 24 of 96
  (25%) against Sonnet's 7 (7%) and Qwen's 9 (9%), as the record already says.
- **New.** Weighted back to all the error sentences the 96 stand for, Noah's serious share is **14.8%
  (95% range 6.6% to 24.9%)**. On the same 96 sentences with the same weights Sonnet's is 1.5% (0.4% to
  3.2%) and Qwen's 1.8% (0.6% to 3.5%). Noah minus Sonnet: 13.3 points (5.0 to 23.3).
- **The test.** Exact McNemar, Noah against Sonnet on serious or not: 19 sentences serious to Noah only,
  2 to Sonnet only, p = 0.0002. Against Qwen: 18 and 3, p = 0.0015.
- **Changes.** "Not weighted back" in `findings/severity/README.md` and plan 1 can now be followed by the
  weighted figure. Say it was worked out afterwards: plan 1 did not plan it.
- **Cut or soften.** Do not quote a ratio ("ten times Sonnet's"): it rests on 24 and 7 sentences. Do not
  quote a per-data-set weighted share: each rests on 22 to 25 sentences and 4 to 9 serious ones. Give the
  range every time; it is 18 points wide.
- **Check that came out well.** Sonnet's weighted share on these 96 (1.5%) sits inside its range on the
  whole judged sample (1.9%, 1.65% to 2.16%). The 96 are not an odd corner of the sample.

## Method

Script: `python tools/overnight2_raters.py noah` (processor only, a few seconds, reads the repository
only). Tables: `findings/overnight-2/E-weighted-serious.csv`, `E-crosstab-serious.csv`, `E-strata.csv`.
No table holds a sentence's rating; all are counts, shares and ranges.

**Who and what.** 100 sentences were set aside for Noah; he rated 96 (four he marked as badly lined up).
Levels 0 to 4; "serious" is 3 or 4. The judges' levels are the first severity run's (Sonnet 5.5 and the
local Qwen), read through `severity.answers()`.

**How the 100 were drawn** (`tools/severity.py`, `sample()`). Two steps.

1. The 3,008: drawn in cells of data set, engine, half and group (A to D). A sentence's weight in
   `sample-weights.csv` is its cell's pool over the number drawn there.
2. Noah's 100: drawn from the confirm half of that sample, 6, 6, 6 and 7 per group in each data set,
   with no regard to engine. Each data set and group held 88, 60, 100 or 128 sampled sentences.

**The weight used (main figure): the product of the two steps.**
weight = (cell pool / cell drawn) x (sampled in the data set and group / rated by Noah there).
Why: that is one over the chance the sentence reached Noah, so it is the design's own weight. It keeps
the engines in their true proportions even though step 2 ignored them. The four unrated sentences are
treated as missing at random inside their data set and group (the second factor uses the number rated,
not the number given). The product weights add up to 507,039; the true pool (confirm half, all four
engines) is 498,497, so they are 1.7% over by chance.

**Thin strata.** There are 64 cells of data set, engine and group but only 96 ratings, so many cells hold
one or none. The product weight does not need a rating in every engine cell, because step 2 was a plain
random draw inside each data set and group. At that level all 16 strata have ratings: 6 or 7 in fourteen
of them, 5 in one (CORAAL C) and 3 in one (Earnings-22 B, which holds 0.4% of the pool). No strata were
merged. As a second view, "collapsed over engines" gives every rated sentence in a data set and group
the same weight, that group's whole pool over the number rated. It gives nearly the same answers.

**Ranges.** 5,000 resamples of whole recordings (83 recordings hold the 96 sentences),
percentile ranges, ratio recomputed each time. This is the project's usual method.

## The figures

All four data sets, 96 sentences, 83 recordings.

| Rater | Serious / rated | Unweighted | Weighted, product | Weighted, collapsed |
|---|---|---|---|---|
| Noah | 24 / 96 | 25.0% (16.5 to 34.3) | **14.8% (6.6 to 24.9)** | 15.5% (6.8 to 25.9) |
| Sonnet | 7 / 96 | 7.3% (2.2 to 13.2) | 1.5% (0.4 to 3.2) | 1.5% (0.3 to 3.3) |
| Qwen | 9 / 96 | 9.4% (4.1 to 15.5) | 1.8% (0.6 to 3.5) | 1.9% (0.6 to 3.8) |
| Noah minus Sonnet | | 17.7 points (8.9 to 26.8) | 13.3 points (5.0 to 23.3) | 14.0 points (5.2 to 24.5) |
| Noah minus Qwen | | 15.6 points (7.0 to 25.0) | 13.0 points (4.7 to 22.9) | 13.6 points (4.8 to 24.1) |

The weighted shares are lower than the unweighted ones for every rater. The sample took extra sentences
from the groups likely to be serious (A, B, C); group D, the ordinary errors, is 58% of the pool but 29%
of the 96.

**Serious or not, counts (McNemar, exact, two-sided).**

| Pair | Both serious | First only | Second only | Neither | p |
|---|---|---|---|---|---|
| Noah, Sonnet | 5 | 19 | 2 | 70 | 0.0002 |
| Noah, Qwen | 6 | 18 | 3 | 69 | 0.0015 |
| Sonnet, Qwen | 6 | 1 | 3 | 86 | 0.63 |

McNemar's test is unweighted: it asks whether the 21 disagreements split evenly, and they do not.

**Kappa with quadratic weights, levels 0 to 4.** Noah against Sonnet: 0.49 unweighted (0.37 to 0.62),
0.46 with the product weights (0.35 to 0.56). Noah against Qwen: 0.56 (0.42 to 0.68) and 0.56 (0.39 to
0.66). The unweighted values match `noah-vs-judges.csv` (0.495, 0.557); the ranges differ a little
because that file resampled sentences and this resamples recordings.

**By data set** (in `E-weighted-serious.csv`; too thin to quote). Noah's serious count is 4 of 25
(Supreme Court), 5 of 24 (CORAAL), 6 of 25 (EdAcc), 9 of 22 (Earnings-22). Weighted shares run from 11%
to 35% with ranges 22 to 57 points wide. The gap to Sonnet has a range that touches or crosses zero for
the Supreme Court and EdAcc.

## What 96 sentences can and cannot show

- **Can show:** that one court reporter, using the judges' own guide, calls several times as many error
  sentences serious as the judges do. The gap survives weighting, a paired exact test and both weightings.
- **Cannot show a precise rate.** The whole estimate rests on 24 serious sentences. The range is 6.6% to
  24.9%, a factor of almost four. Unequal weights cut the sample's worth to about 43 equally weighted
  sentences. The largest single weight is 3.5% of the total, so one sentence moves the share by up to
  3.5 points.
- **Cannot rank engines or data sets.** 96 sentences over four engines and four data sets is about six
  per cell.
- **One person.** Noah is the study's author. He rated blind to engine and judges (one sentence
  excepted, per plan 1). There is no second human on these sentences, so this is one reporter's
  standard, not "the human standard".
- **Not planned.** Plan 1 said "not weighted back". This weighting was asked for on 11 Dec, after the
  ratings were seen. Report it as an added estimate, not a test.
- **What it stands for:** error sentences from the four main engines in the confirm half of the four
  data sets. Weighted by sentence count, CORAAL is 49% of that pool, the Supreme Court 32%, Earnings-22
  13% and EdAcc 6%.

## Could not check

- Whether the four unrated sentences differ from the rest. They are treated as missing at random; one
  stratum (Earnings-22 B) lost three of its six.
- Whether Noah would give the same levels a second time. He has no repeat ratings on the laptop sheet
  that count (the eight phone answers were set aside by his own decision of 8 Dec and are not used).
- The second, larger draw (12,885 sentences) has no human ratings, so nothing here extends to it.
- The new script is not yet in `tools/README.md` and the new folder is not in `findings/README.md`, as
  the brief forbids editing existing files. `test_repo_map.py` will fail until the lead adds them.
