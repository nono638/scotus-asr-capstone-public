# Ranking the website's cards, second try (20 Nov 2026)

Script: `tools/card_model.py`; the inputs for every spot are saved in `findings/screening/card-features-v2.csv`, who is speaking in `spot-speakers.csv`. First try: `card-model.md` (18 Nov). Nothing here changes the site, and no model was asked anything.

## In short

- Within one data set (how each data set's page ranks its cards), the site's order, 100 x weight + severity, is close to a coin toss on the card spots: AUC 0.51, and 0.30 on the 38 drawn at random.
- The best fitted model, gradient boosting, does clearly better on the card spots: 0.72 (+0.22 over the order, 95% interval +0.09 to +0.34), and 0.67 against 0.62 on all rated spots. On the 38 random card spots it is 0.62, but the interval (-0.23 to +0.87) is too wide to tell.
- Most of that gain comes from one input: **how many engines made an error at the spot** (`n_engines`). On the Supreme Court card spots, 22 of 25 with two or more engines wrong were rated 4-5, against 9 of 38 with one. That is Noah's "throws off people and engines" (interstate / intrastate, can / can't). Keeping the order but breaking its ties by it (100 x weight + 10 x engines + severity) scores 0.71 on the card spots, close to the model.
- The front page's tie-break runs the other way: it prefers the error the most other engines got right, and that ranks the card spots at 0.29 (below a coin toss).
- Noah's stated order of error types does not show in his ratings of card spots: reversed meaning is not rated above other changed words, and changed numbers are rated low (see below).

## What was done

- **Ratings** through `screen_spots.labels()`: 473 spots. Not interest ratings, left out of the target: bug 11, inaudible 4. 27 rated spots no longer exist in `spots.csv`: the 18 Nov rebuild of the spots recorded no move for them (suspect 12, top 9, explore 6; none are card spots), so they are left out too. That leaves **432 spots rated 1-5, 163 of them 4-5** (38%).
- **Target:** rated 4 or 5.
- **Card spots** (rated 4-5 / rated): card-explore 14/38, card-shown 14/51, card-top 22/56. The other rated spots came from the screening queue (top by the worth-asking score, explore, suspect).
- **Inputs, one row per spot.** A spot can hold several cases (one per engine and error). Each input takes the most serious case (the maximum); the record and engine text shown are the case a card would show (highest weight, then severity). Only cases the searches still count are used, as on the site.
  - *Impact:* Sonnet's weight (0-3, empty when never asked) and whether it was asked; Sonnet's severity (max and mean); Qwen's severity; a Justice speaking (Supreme Court) or the interviewer (CORAAL), from the record's speaker turns; a sensitive setting (medical, death, violence, police: words in Sonnet's own description of the topic).
  - *Error type* in Noah's order: words inserted in a pause and reversed meaning 5, a changed number 4, other changed meaning 3, dropped words 2.5, garbled 2, smoothing 1 (`type_rank`, the maximum), and a 0/1 flag for each type.
  - *Ambiguity:* how many engines erred at the spot (`n_engines`) and how many others got the shown case right; the number of different versions; the share of engines whose words differ from the record; all engines agreeing against the record; a filler, repeated word, dash or cut-off word in the record near the case; Sonnet doubting the record or saying the speaker misspoke; Sonnet's repair and cause passes saying the record looks wrong; the judges disagreeing; the meaning distance and contradiction scores. Noah's own "maybe" is a rating of 3, part of the target, so it cannot be an input.
  - *Qwen 3.8:* whether it answered, whether it called the case changed or opposite, whether it gave Sonnet's verdict.
  - *Data set.*
- **Comparison:** 5-fold cross-validation grouped by recording (StratifiedGroupKFold: no recording is in both training and test), repeated 20 times with different seeds. AUC is the chance a random 4-5 spot scores above a random 1-3 spot (0.5 is a coin toss). **Within data set** counts only pairs from the same data set: the site ranks cards on each data set's page, and Supreme Court spots are rated 4-5 far more often than EdAcc ones (50% against 15%), so a score can look good overall just by knowing the data set. The card-explore column weights each spot by 1/p_pick. The ± is the spread over CV repeats for fitted models, and from resampling recordings for fixed rankings (larger, because it also counts the luck of which spots were rated).

## Coverage of the inputs

| input | rated (1-5) | card spots rated | unrated candidates | all spots |
|---|---|---|---|---|
| Sonnet's weight | 99% | 100% | 100% | 10% |
| Qwen answered | 90% | 81% | 64% | 67% |
| speaker known | 100% | 100% | 100% | 100% |
| contradiction score | 39% | 48% | 56% | 12% |
| meaning distance | 94% | 92% | 92% | 92% |
| Qwen verdict known | 90% | 81% | 64% | 67% |

Unrated card candidates (a case passes the site's own filter, `build_site.candidates`, weight 1 or more or unknown, spot not held back as suspect): **1031**. Of these, **0** have no weight answer on any case, and **0** candidate cases lack one, so no weight requests are needed. Sonnet's weight covers only 10% of all spots, but every card candidate (stakes-v1 asked exactly those). Qwen has answered 64% of the unrated candidates (its target list); the contradiction score exists for about half. Missing values are filled with the median in the models.

## Results

### All rated spots (models fitted on all of them)

| ranking | all rated, overall | all rated | card spots | card-explore (random) | card-top |
|---|---|---|---|---|---|
| current order: 100 x weight + severity | 0.678 ± 0.028 | 0.617 ± 0.029 | 0.509 ± 0.047 | 0.298 ± 0.168 | 0.500 ± 0.036 |
| Sonnet's weight alone (1 when unknown) | 0.640 ± 0.026 | 0.527 ± 0.015 | 0.490 ± 0.030 | 0.458 ± 0.158 | 0.484 ± 0.018 |
| worth-asking score (build_spots) | 0.562 ± 0.029 | 0.536 ± 0.031 | 0.577 ± 0.060 | 0.736 ± 0.200 | 0.495 ± 0.098 |
| hand: error-type rank alone | 0.593 ± 0.025 | 0.609 ± 0.027 | 0.470 ± 0.046 | 0.212 ± 0.143 | 0.484 ± 0.023 |
| hand: how many of the three at once | 0.590 ± 0.024 | 0.560 ± 0.027 | 0.508 ± 0.044 | 0.168 ± 0.106 | 0.526 ± 0.055 |
| after the fact: engines that erred here | 0.558 ± 0.022 | 0.617 ± 0.023 | 0.754 ± 0.043 | 0.625 ± 0.171 | 0.759 ± 0.058 |
| after the fact: weight, then engines that erred, then severity | 0.694 ± 0.028 | 0.651 ± 0.028 | 0.711 ± 0.056 | 0.446 ± 0.220 | 0.745 ± 0.062 |
| front page tie-break: other engines right | 0.459 ± 0.027 | 0.501 ± 0.032 | 0.290 ± 0.046 | 0.537 ± 0.189 | 0.326 ± 0.081 |
| logistic (small, 10 inputs) | 0.685 ± 0.005 | 0.596 ± 0.007 | 0.499 ± 0.017 | 0.146 ± 0.056 | 0.549 ± 0.037 |
| logistic (all inputs) | 0.693 ± 0.011 | 0.642 ± 0.014 | 0.614 ± 0.024 | 0.305 ± 0.051 | 0.634 ± 0.038 |
| random forest | 0.705 ± 0.012 | 0.661 ± 0.014 | 0.688 ± 0.023 | 0.446 ± 0.078 | 0.706 ± 0.028 |
| gradient boosting | 0.705 ± 0.011 | 0.668 ± 0.014 | 0.719 ± 0.025 | 0.625 ± 0.096 | 0.755 ± 0.021 |

"After the fact" rows were chosen after looking at these ratings, so their numbers flatter them. The fitted models are honest: they learn inside each training fold. The card-explore column has only 38 spots (14 rated 4-5): a rough check, not a verdict. In card-top the order has almost nothing left to sort (those spots were picked because it ranked them high; most are weight 3 with severity 3 or 4), so its 0.5 there says it cannot break its own ties.

Model minus the current order, within data set, on the averaged held-out scores, with a 95% interval from resampling recordings:

| model | all rated | card spots | card-explore |
|---|---|---|---|
| logistic (small, 10 inputs) | -0.018 (-0.052 to +0.019) | -0.000 (-0.089 to +0.094) | -0.172 (-0.555 to +0.281) |
| logistic (all inputs) | +0.030 (-0.020 to +0.081) | +0.114 (-0.015 to +0.236) | -0.006 (-0.492 to +0.610) |
| random forest | +0.045 (-0.005 to +0.093) | +0.177 (+0.037 to +0.308) | +0.140 (-0.335 to +0.675) |
| gradient boosting | +0.062 (+0.004 to +0.115) | +0.221 (+0.089 to +0.342) | +0.373 (-0.234 to +0.869) |

### Card spots only (models fitted on the card spots alone)

| ranking | card spots, overall | card spots | card-explore (random) | card-top |
|---|---|---|---|---|
| current order: 100 x weight + severity | 0.631 ± 0.051 | 0.509 ± 0.051 | 0.298 ± 0.160 | 0.500 ± 0.036 |
| logistic (small, 10 inputs) | 0.649 ± 0.023 | 0.568 ± 0.033 | 0.379 ± 0.158 | 0.577 ± 0.050 |
| logistic (all inputs) | 0.645 ± 0.020 | 0.608 ± 0.023 | 0.271 ± 0.071 | 0.612 ± 0.042 |
| random forest | 0.737 ± 0.018 | 0.704 ± 0.019 | 0.426 ± 0.088 | 0.763 ± 0.034 |
| gradient boosting | 0.735 ± 0.019 | 0.711 ± 0.024 | 0.551 ± 0.077 | 0.812 ± 0.028 |


### Does "several at once" add anything?

Three hand-made scores: impact = Sonnet's weight (1 when unknown); seriousness = `type_rank`; ambiguity = how many of these hold: 3+ versions, 3 of 4 engines off the record, disfluency nearby, Sonnet doubts the record, Sonnet says misspoke, the judges disagree. "At once" counts how many of weight 2+, type rank 4+ and ambiguity 2+ hold (0-3).

| ranking | all rated, overall | all rated | card spots | card-explore (random) | card-top |
|---|---|---|---|---|---|
| hand: how many of the three at once | 0.590 ± 0.024 | 0.560 ± 0.027 | 0.508 ± 0.044 | 0.168 ± 0.106 | 0.526 ± 0.055 |
| current order: 100 x weight + severity | 0.678 ± 0.028 | 0.617 ± 0.029 | 0.509 ± 0.047 | 0.298 ± 0.168 | 0.500 ± 0.036 |
| 3 scores, added (logistic) | 0.663 ± 0.007 | 0.600 ± 0.009 | 0.433 ± 0.020 | 0.173 ± 0.040 | 0.406 ± 0.072 |
| 3 scores + products (logistic) | 0.650 ± 0.009 | 0.585 ± 0.013 | 0.406 ± 0.026 | 0.158 ± 0.051 | 0.386 ± 0.067 |
| 3 scores, random forest | 0.654 ± 0.010 | 0.595 ± 0.013 | 0.400 ± 0.032 | 0.132 ± 0.070 | 0.349 ± 0.047 |

Multiplying the three scores, or letting a forest combine them, does no better than adding them, and none of these beats the order. As built here, "several at once" adds nothing. The fitted models do better than these three scores because they use the engine count, which the hand-made ambiguity score left out.

## Which inputs matter

Permutation importance on the held-out folds: how much the within-data-set AUC drops when one input (or one group) is shuffled, averaged over 5 folds and 3 repeats. Drops under about 0.01 are noise. The data set matters a little even within a data set, because the models use it to read the other inputs differently for each.

By group:

| group | gradient boosting | random forest | logistic (all) |
|---|---|---|---|
| ambiguity | +0.103 | +0.079 | +0.074 |
| impact | +0.045 | +0.081 | +0.022 |
| data set | +0.029 | +0.019 | +0.017 |
| error type | +0.027 | +0.013 | +0.049 |
| Qwen | -0.003 | -0.000 | -0.010 |

Single inputs (top 15 by gradient boosting):

| input | gradient boosting | random forest | logistic (all) |
|---|---|---|---|
| n_engines | +0.050 | +0.031 | +0.024 |
| scotus | +0.035 | +0.023 | +0.032 |
| distance | +0.019 | +0.011 | -0.004 |
| severity_mean | +0.018 | +0.011 | +0.003 |
| contradiction | +0.016 | +0.008 | +0.007 |
| others_right | +0.016 | +0.022 | +0.015 |
| misspoke | +0.012 | +0.005 | +0.021 |
| type_rank | +0.011 | +0.007 | +0.021 |
| q_severity | +0.008 | +0.006 | -0.005 |
| added_word | +0.006 | +0.001 | +0.011 |
| number_or_name | +0.005 | +0.001 | +0.004 |
| fact | +0.004 | +0.001 | +0.006 |
| weight | +0.004 | +0.012 | +0.004 |
| severity | +0.003 | +0.009 | +0.017 |
| garbled | +0.002 | +0.000 | +0.008 |

Rated 4-5 by error type, card spots (the shown case's type): changed 13/28, fact 2/11, garbled 1/2, invented 1/2, opposite 33/99, smoothing 0/3. Reversed meaning is not rated above other changed words, and number changes ("Section 111" heard as "11") are mostly rated 1-2, against Noah's stated order. The error-type rank alone ranks the card spots at 0.47.

## Recommendation

The fitted model beats the order by a clear margin on the card spots (+0.22, interval +0.09 to +0.34) and a small one on all rated spots (+0.06, +0.00 to +0.12). But almost all of its gain comes from one input, how many engines erred at the spot, and a plain rule using it does as well. So:

1. **Don't switch to the fitted model.** It is harder to explain than what it adds over the rule, and on the 38 random card spots, the fairest test, nothing can be told apart yet.
2. **Consider one change to the order (Noah's call; not made):** keep weight first, but break its ties by how many engines erred at the spot before severity: 100 x weight + 10 x engines (up to 4) + severity. And the front page's tie-break (the error the most other engines got right) should probably flip, or go.
3. **Test it before trusting it.** The rule was found by looking at these ratings. Draw another 40 or so card candidates at random (as card-explore was drawn), have Noah rate them, and check the rule on those alone. If it holds there, use it.
4. Sonnet's weight still matters (it is the order's main input and the models use it), so keep it. The error-type rank and the "several at once" count do not help as built.

## What each would put forward next (unrated card candidates)

At most 2 per recording. The order ties a lot: 55 unrated candidates share its top score (weight 3, severity 4), so its list is broken by spot id within a tie, which is as good as random. Record and engine text are the case a card would show. `engines` is how many engines erred at the spot.

### (a) Current order: 100 x weight + severity

| # | spot | data set | recording | at (s) | engine | kind | weight | sev. | engines | score | record | engine wrote |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | s4d9568c57 | scotus | 20-915 | 642.8 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 1 | 304 | is an | isn't |
| 2 | s4e411105a | scotus | 20-1088 | 606.1 | Whisper | meaning/negation (opposite) | 3 | 4 | 1 | 304 | isn't a | is an |
| 3 | s4fea546fb | scotus | 24-724 | 970.0 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 3 | 304 | would have | wouldn't |
| 4 | s53e88a173 | scotus | 25-365 | 1510.4 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 3 | 304 | can | can't |
| 5 | s5ea07dba8 | scotus | 17-530 | 2115.0 | Whisper | meaning/negation (opposite) | 3 | 4 | 1 | 304 | can it | can't |
| 6 | s627c08cd6 | scotus | 24-872 | 547.7 | Parakeet | meaning/negation (opposite) | 3 | 4 | 3 | 304 | wasn't | was an |
| 7 | s62d3c7f52 | scotus | 17-269 | 1273.0 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 1 | 304 | never | ever |
| 8 | s66f3d1eae | scotus | 16-980 | 2950.3 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 1 | 304 | isn't | is a |
| 9 | s69c0a86aa | scotus | 09-804 | 1536.1 | Parakeet | meaning/negation (opposite) | 3 | 4 | 1 | 304 | can't | can |
| 10 | s6a34baafb | scotus | 20-322 | 383.7 | Parakeet | meaning/negation (opposite) | 3 | 4 | 2 | 304 | isn't | is in |
| 11 | s6e901a080 | scotus | 24-351 | 1479.4 | Nemotron | meaning/negation (opposite) | 3 | 4 | 1 | 304 | can't | can |
| 12 | s6f6cce159 | scotus | 20-1410 | 5068.3 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 2 | 304 | is in | isn't |
| 13 | s704fecfe7 | scotus | 21-954 | 454.7 | Parakeet | meaning/negation (opposite) | 3 | 4 | 1 | 304 | weren't | were |
| 14 | s75c37fd44 | scotus | 20-1088 | 1691.0 | Whisper | meaning/negation (opposite) | 3 | 4 | 1 | 304 | they start | that's not |
| 15 | s779eda8fb | scotus | 21-463 | 2822.2 | Nemotron | meaning/negation (opposite) | 3 | 4 | 1 | 304 | aren't | are |
| 16 | s78402100e | scotus | 24-983 | 4675.9 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 1 | 304 | now | not |
| 17 | s7cba2288d | scotus | 20-659 | 4777.5 | Parakeet | meaning/negation (opposite) | 3 | 4 | 1 | 304 | haven't | have |
| 18 | s82f252890 | scotus | 09-987 | 406.7 | Parakeet | meaning/word (opposite) | 3 | 4 | 1 | 304 | like | unlike |
| 19 | s89936edb3 | scotus | 09-804 | 48.0 | Whisper | meaning/negation (opposite) | 3 | 4 | 1 | 304 | not |  |
| 20 | sa53dfccb5 | scotus | 16-499 | 1611.4 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 1 | 304 | aren't | are |

### (b) gradient boosting, fitted on all 432 rated spots (score = its chance of a 4-5)

| # | spot | data set | recording | at (s) | engine | kind | weight | sev. | engines | score | record | engine wrote |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | s85e291551 | scotus | 24-1260 | 4556.4 | Qwen3 | meaning/negation (opposite) | 3 | 3 | 3 | 0.92 | have it | haven't |
| 2 | sa902e6857 | scotus | 24-1287 | 4246.4 | Whisper | meaning/negation (opposite) | 3 | 4 | 2 | 0.88 | imposed | didn't post |
| 3 | se214cc6e1 | scotus | 24-5774 | 3610.7 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 3 | 0.87 | can't | can |
| 4 | s7c704c57f | scotus | 20-1263 | 3222.6 | Whisper | meaning/number (changed) | 3 | 3 | 2 | 0.86 | 1396a(25)(I), | 1396, 825i, |
| 5 | s3aaf5701f | scotus | 09-1476 | 1866.7 | Nemotron | meaning/negation (opposite) | 3 | 3 | 2 | 0.86 | was on the | wasn't a |
| 6 | see0fe1a93 | scotus | 16-1348 | 2623.2 | Parakeet | meaning/negation (opposite) | 3 | 4 | 2 | 0.86 | could | couldn't |
| 7 | se1be736fd | scotus | 23-1197 | 284.8 | Parakeet | meaning/negation (opposite) | 3 | 4 | 2 | 0.86 | can't | can |
| 8 | sb027b2371 | scotus | 20-807 | 453.6 | Parakeet | meaning/negation (opposite) | 3 | 4 | 2 | 0.85 | can't | can |
| 9 | s87ce68404 | coraal | VLD_se0_ag3_m_01_1 | 367.1 | Nemotron | meaning/negation (opposite) | 2 | 4 | 2 | 0.85 | I didn't |  |
| 10 | s932636cfb | scotus | 20-1088 | 2757.3 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 2 | 0.84 | can't. | can, |
| 11 | s9b82fd948 | coraal | VLD_se0_ag2_m_01_1 | 3110.9 | Parakeet | meaning/negation (opposite) | 1 | 4 | 2 | 0.84 |  | don't |
| 12 | s83172d681 | coraal | DCA_se2_ag2_m_01_1 | 1304.6 | Nemotron | meaning/negation (opposite) | 2 | 3 | 2 | 0.84 | They didn't | You |
| 13 | sacb962a5b | scotus | 19-896 | 1096.2 | Whisper | meaning/negation (opposite) | 3 | 4 | 3 | 0.84 | wouldn't | would |
| 14 | s37d1843df | coraal | PRV_se0_ag3_m_02_1 | 645.2 | Whisper | meaning/negation (opposite) | 1 | 3 | 2 | 0.83 | want to | won't |
| 15 | s627c08cd6 | scotus | 24-872 | 547.7 | Parakeet | meaning/negation (opposite) | 3 | 4 | 3 | 0.83 | wasn't | was an |
| 16 | scd4f1e5a0 | scotus | 21-588 | 3589.7 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 2 | 0.83 | hasn't | has |
| 17 | s6a34baafb | scotus | 20-322 | 383.7 | Parakeet | meaning/negation (opposite) | 3 | 4 | 2 | 0.83 | isn't | is in |
| 18 | sc014c639c | scotus | 10-5400 | 3118.5 | Nemotron | meaning/word (opposite) | 3 | 3 | 2 | 0.83 | unclarity | some clarity |
| 19 | sf6ff4beee | scotus | 24-993 | 2863.3 | Whisper | meaning/word (opposite) | 3 | 4 | 2 | 0.83 | lawfully | unlawfully |
| 20 | s53e88a173 | scotus | 25-365 | 1510.4 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 3 | 0.83 | can | can't |

### (c) The rule: 100 x weight + 10 x engines that erred (up to 4) + severity

| # | spot | data set | recording | at (s) | engine | kind | weight | sev. | engines | score | record | engine wrote |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | s4fea546fb | scotus | 24-724 | 970.0 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 3 | 334 | would have | wouldn't |
| 2 | s53e88a173 | scotus | 25-365 | 1510.4 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 3 | 334 | can | can't |
| 3 | s627c08cd6 | scotus | 24-872 | 547.7 | Parakeet | meaning/negation (opposite) | 3 | 4 | 3 | 334 | wasn't | was an |
| 4 | sacb962a5b | scotus | 19-896 | 1096.2 | Whisper | meaning/negation (opposite) | 3 | 4 | 3 | 334 | wouldn't | would |
| 5 | sba6f68dfa | scotus | 16-1027 | 813.9 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 3 | 334 | hadn't. | had. |
| 6 | sce8b8031c | scotus | 24-5438 | 2818.6 | Parakeet | meaning/negation (opposite) | 3 | 4 | 3 | 334 | not | now |
| 7 | sdf8eac880 | scotus | 16-1495 | 198.1 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 3 | 334 | can't | can |
| 8 | se214cc6e1 | scotus | 24-5774 | 3610.7 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 3 | 334 | can't | can |
| 9 | s09c5fdc37 | scotus | 10-174 | 894.9 | Parakeet | meaning/number (changed) | 3 | 3 | 3 | 333 | 111. | 11. |
| 10 | s15e7084e6 | scotus | 16-1150 | 1694.6 | Qwen3 | meaning/number (changed) | 3 | 3 | 3 | 333 | 20 | twenty-eight |
| 11 | s3e1084bff | scotus | 21-401 | 5300.8 | Parakeet | meaning/number (changed) | 3 | 3 | 3 | 333 | 1782 | 72 |
| 12 | s3f54f184b | coraal | DTA_se2_ag4_f_02_1 | 2583.3 | Nemotron | meaning/negation (opposite) | 3 | 3 | 3 | 333 | had him | hadn't |
| 13 | s5d04a7ff3 | scotus | 19-1392 | 5695.3 | Parakeet | meaning/negation (opposite) | 3 | 3 | 3 | 333 | warrant | weren't |
| 14 | s69640f10c | scotus | 24-935 | 3991.1 | Nemotron | meaning/word (changed) | 3 | 3 | 3 | 333 | intrastate-like | interstate like |
| 15 | s846ddc5e9 | scotus | 24-1287 | 2930.2 | Whisper | meaning/number (changed) | 3 | 3 | 3 | 333 | 1702(b). | 7202B. |
| 16 | s85e291551 | scotus | 24-1260 | 4556.4 | Qwen3 | meaning/negation (opposite) | 3 | 3 | 3 | 333 | have it | haven't |
| 17 | scff91c0db | scotus | 20-1410 | 1115.4 | Whisper | meaning/number (changed) | 3 | 3 | 3 | 333 | 885, | 85, |
| 18 | s5a1c4fd3d | coraal | PRV_se0_ag3_f_03_1 | 558.9 | Whisper | edits/negative-concord (changed) | 3 | 2 | 3 | 332 | didn't tell us nothing. | tell us nothing |
| 19 | s6a34baafb | scotus | 20-322 | 383.7 | Parakeet | meaning/negation (opposite) | 3 | 4 | 2 | 324 | isn't | is in |
| 20 | s6f6cce159 | scotus | 20-1410 | 5068.3 | Qwen3 | meaning/negation (opposite) | 3 | 4 | 2 | 324 | is in | isn't |

Shared spots: (a) and (b) 3, (b) and (c) 6, (a) and (c) 5.

## Data problems noticed

- 27 rated spots disappeared in the 18 Nov rebuild with no entry in `spot-moves.csv` (all from the first, 15 Nov queue; none are card spots). Their answers can't be used until they are matched to today's spots.
- In some spots (mostly EdAcc) the case taken as the spot's main one is Granite's or Canary's, but the screening page shows only Nemotron, Qwen3, Whisper and Parakeet, so Noah never saw that engine's version (often another engine made a similar error, so the rating still fits) (31 rated spots, 13 card spots).
- An "all-agree" spot (every engine wrote the same thing against the record) is filed as one case, so `n_engines` counts it as one engine. Counting it as four made the ranking worse, so it is left as is; only 3 card spots are all-agree.
