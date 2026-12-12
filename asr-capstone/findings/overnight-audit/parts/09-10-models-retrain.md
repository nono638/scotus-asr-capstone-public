# Items 9 and 10: the fitted models, and the severity model after the larger sample

Audit of 10-11 December 2026. Script: `tools/audit_overnight_models.py` (steps `data`, `draw`, `item9`,
`item10`, `pairs`, `h14`, `card`). Tables: `findings/overnight-audit/09-*.csv` and `10-*.csv`. Processor
only; no graphics card, no network, no paid call. Nothing existing was changed.

## Summary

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

## Which model is "the severity model"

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

## Item 9. Random forest against logistic regression

### 9.1 The severity model: no forest was ever tried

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

### 9.2 Hypothesis 14's combining model: forest 3.68 against logistic 3.74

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

### 9.3 The card-picking models: forest against logistic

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

## Item 10. The larger judged sample and the severity model

### 10a. How the second sample was drawn, and whether the draw is what the code says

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

### 10b. The severity model three ways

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

### 10c. What changes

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

## Corrections to the technical record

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

## Could not check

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

## Housekeeping for the lead agent

- `10-judged-factors.csv` is 3.7 MB (16,100 rows: keys, weights, 24 factors, Sonnet's level, no text). It
  lets `item9`, `item10` and `pairs` run without D:/ except for the per-hour part. It can be rebuilt with
  the `data` step on the 5090 laptop, so it could be left out of git if size matters.
- New tool and folder are not yet in `tools/README.md` or `findings/README.md` (I was told to edit no
  existing file). `tests/test_repo_map.py` passes as things stand.
