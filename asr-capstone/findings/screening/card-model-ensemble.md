# The card score: an ensemble of four fitted models (20 Nov 2026)

Script: `tools/card_scores.py` (builds on `tools/card_model_v3.py` and `tools/card_model.py`). The scores the site reads: `findings/screening/card-scores.csv`. The thread: `card-model-log.md`. Nothing here changes the site or a rating, and no paid model was asked anything.

## What it is

Four fitted models, each configured as in `card_model_v3.py`: v2 gradient boosting (v2's inputs), v3 logistic regression, v3 random forest and v3 gradient boosting (v3's inputs). Each scores every spot; each model's scores become percentile ranks within the spot's data set; the **ensemble score is the mean of the four percentile ranks**. Averaging ranks rather than chances keeps one model's scale (the forest's chances bunch together, the logistic's spread out) from outweighing the others.

**Training data.** Every spot Noah rated 1-5 (`screen_spots.labels()`), now including the random held-out batches: **525 spots, 179 rated 4-5** (target: rated 4-5). For the 30 spots he re-rated blind, the re-rate replaces the first answer (9 of them crossed the 4-5 line). **Sample weights:** answers given on 16 Nov 2026 (UTC) count 0.5, since the re-rates showed his taste moved most after those first answers (253 spots); every other answer, and every re-rate, counts 1. The weights go into every model's fit; the AUCs below count every spot the same. Forest and boosting average five seeds in the final fit.

## Cross-validation

5 folds grouped by recording, 20 repeats (one seed per repeat, as in v3), on the 525 spots with the weights above. AUC within data set: the chance a 4-5 spot outranks a 1-3 spot of the same data set. The ensemble's percentile ranks are computed inside each fold's held-out part. The members are shown on their chances (as in earlier reports) and on in-fold percentile ranks (what the ensemble averages); the two differ only because ranks from different folds are pooled. Mean ± spread over repeats. *Card spots* are card-shown, card-top and card-explore (145); *random draws* are card-explore, card-test and blind-random (112), weighted by 1/p_pick. The site's order needs no fitting, so it has no spread.

| ranking | all rated | card spots | random draws |
|---|---|---|---|
| site's order: 100 x weight + severity | 0.621 | 0.509 | 0.390 |
| v2 gradient boosting | 0.654 ± 0.010 | 0.668 ± 0.020 | 0.611 ± 0.046 |
| v3 logistic | 0.707 ± 0.012 | 0.654 ± 0.019 | 0.630 ± 0.055 |
| v3 random forest | 0.686 ± 0.010 | 0.700 ± 0.024 | 0.630 ± 0.062 |
| v3 gradient boosting | 0.638 ± 0.012 | 0.668 ± 0.025 | 0.684 ± 0.057 |
| v2 gradient boosting, ranked in fold | 0.660 ± 0.013 | 0.675 ± 0.020 | 0.632 ± 0.052 |
| v3 logistic, ranked in fold | 0.711 ± 0.012 | 0.661 ± 0.019 | 0.623 ± 0.054 |
| v3 random forest, ranked in fold | 0.689 ± 0.011 | 0.709 ± 0.023 | 0.632 ± 0.061 |
| v3 gradient boosting, ranked in fold | 0.641 ± 0.012 | 0.671 ± 0.023 | 0.672 ± 0.063 |
| ensemble (mean of the four percentile ranks) | 0.696 ± 0.010 | 0.696 ± 0.018 | 0.664 ± 0.052 |

The ensemble against each member, all rated spots, per repeat:

| member | repeats where the ensemble is higher | mean difference | range |
|---|---|---|---|
| v2 gradient boosting | 20 of 20 | +0.042 | +0.030 to +0.059 |
| v3 logistic | 1 of 20 | -0.011 | -0.028 to +0.003 |
| v3 random forest | 20 of 20 | +0.011 | +0.001 to +0.026 |
| v3 gradient boosting | 20 of 20 | +0.058 | +0.042 to +0.079 |

## The random held-out spots

The 74 rated spots of the two random batches (card-test 37 rated, 10 at 4-5; blind-random 37, 7 at 4-5), scored by models fitted on the other 451 rated spots with the same re-rates and weights (five seeds averaged). Percentile ranks within data set among these spots. AUC within data set, weighted 1/p_pick; 95% interval from resampling recordings.

**This is not a clean test.** These spots have been looked at already: their scores for each member are in `card-model-v3-test.md` and the log, and the ensemble was chosen *because* every member beat the order on them and no member won on both batches. The number below says the ensemble does not lose what its members had there; it is not fresh evidence that it ranks new spots well.

| ranking | AUC, all 74 | 95% interval | card-test | blind-random |
|---|---|---|---|---|
| site's order: 100 x weight + severity | 0.469 | 0.304 to 0.746 | 0.310 | 0.690 |
| v2 gradient boosting | 0.771 | 0.466 to 0.908 | 0.702 | 0.762 |
| v3 logistic | 0.935 | 0.627 to 0.988 | 0.959 | 0.714 |
| v3 random forest | 0.661 | 0.472 to 0.849 | 0.612 | 0.845 |
| v3 gradient boosting | 0.769 | 0.476 to 0.909 | 0.707 | 0.726 |
| ensemble (mean of the four percentile ranks) | 0.796 | 0.577 to 0.929 | 0.722 | 0.798 |

The member numbers differ a little from `card-model-v3-test.md`: the fits here use the re-rates and the half weight on 16 Nov answers.

## What the ensemble puts first

The candidate pool: 1323 spots (card candidates as `screen_spots` draws them, including the 58 spots matched to the 76 cards on the site now), CORAAL 847, Supreme Court 334, EdAcc 142. Fitted on all 525 rated spots. Top 10 per data set by ensemble rank, rated spots included. *Record / engine wrote* and *kind* are the case a card would show (from the four main engines when the spot has one); *weight* is Sonnet's (0-3, ? when not asked); *site's order rank* is the spot's rank in the pool by 100 x weight + severity (ties share a rank); *Noah's rating* is his answer, with a blind re-rate if there is one, or his label (bug, inaudible) if not rated 1-5.

### Supreme Court

| # | spot | on site now | record | engine wrote | engines that erred | kind | weight | site's order rank | ensemble | Noah's rating |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | s1f570faa7 |  | not | (nothing) | Nemotron, Qwen3 | dropped or added words | 3 | 1 | 0.988 | 4 |
| 2 | s627c08cd6 |  | wasn't | was an | Nemotron, Parakeet, Qwen3 | sound-alike swap | 3 | 1 | 0.987 | - |
| 3 | s85e291551 |  | have it | haven't | Nemotron, Qwen3, Whisper | sound-alike swap | 3 | 111 | 0.984 | - |
| 4 | s84408eb2b | yes | can't | can | Nemotron, Qwen3 | sound-alike swap | 3 | 1 | 0.964 | 5 |
| 5 | s5d04a7ff3 |  | warrant | weren't | Nemotron, Parakeet, Whisper | sound-alike swap | 3 | 111 | 0.960 | 5 |
| 6 | s02612e4e3 | yes | can't enjoin | can enjoy | Nemotron, Parakeet, Qwen3 | sound-alike swap | 3 | 1 | 0.958 | 4 |
| 7 | s092c19202 |  | didn't | did | Nemotron, Qwen3, Whisper | sound-alike swap | 3 | 1 | 0.956 | 4 |
| 8 | s53e88a173 |  | can | can't | Nemotron, Qwen3, Whisper | sound-alike swap | 3 | 1 | 0.956 | - |
| 9 | sdf8eac880 |  | can't | can | Nemotron, Parakeet, Qwen3 | sound-alike swap | 3 | 1 | 0.955 | - |
| 10 | s21522ce9b | yes | can't | can | Nemotron, Qwen3 | sound-alike swap | 3 | 1 | 0.954 | 4 |

### EdAcc

| # | spot | on site now | record | engine wrote | engines that erred | kind | weight | site's order rank | ensemble | Noah's rating |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | s1c43bf8f0 |  | CAN'T | gotta | Parakeet, Qwen3, Whisper, Granite | swap, not sound-alike | 3 | 1 | 0.975 | 3 |
| 2 | s5ab2d8a73 |  | CAN'T | can | Parakeet, Qwen3, Whisper, Canary, Granite | sound-alike swap | 1 | 25 | 0.970 | - |
| 3 | sd0c31fc70 |  | WANTED | was not | Nemotron, Qwen3 | swap, not sound-alike | 1 | 25 | 0.951 | 4 |
| 4 | s76596b6a0 |  | MIGHTN'T | might | Qwen3, Whisper, Canary, Granite | sound-alike swap | 1 | 71 | 0.938 | 4 (blind re-rate 4) |
| 5 | s92259379d |  | CAN | can't | Nemotron, Parakeet, Qwen3, Whisper, Granite | sound-alike swap | 1 | 25 | 0.938 | 4 |
| 6 | s625468060 |  | CAN'T | can | Nemotron, Parakeet, Qwen3, Granite | sound-alike swap | 1 | 25 | 0.931 | 4 (blind re-rate 2) |
| 7 | sc92cd974c | yes | KILL | cure | Parakeet, Qwen3 | swap, not sound-alike | 1 | 71 | 0.926 | 4 |
| 8 | s3abe03e2c |  | NOW | not | Nemotron | sound-alike swap | 1 | 71 | 0.919 | - |
| 9 | s93f534c71 |  | WANNA | will no | Parakeet, Granite | swap, not sound-alike | 1 | 25 | 0.908 | 4 |
| 10 | s0afea7fdf |  | WANNA | will not | Parakeet, Qwen3, Granite | swap, not sound-alike | 1 | 25 | 0.905 | 4 |

### CORAAL

| # | spot | on site now | record | engine wrote | engines that erred | kind | weight | site's order rank | ensemble | Noah's rating |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | s7b53b98f6 |  | ain't | didn't | Nemotron, Qwen3 | sound-alike swap | 3 | 11 | 0.994 | 4 |
| 2 | sdc31c9862 |  | you don't | (nothing) | Nemotron, Qwen3 | dropped or added words | 1 | 602 | 0.991 | - |
| 3 | s929749569 |  | done | don't | Nemotron, Parakeet, Qwen3 | sound-alike swap | 1 | 480 | 0.986 | - |
| 4 | s29ae0f87d |  | had him | haven't | Nemotron, Parakeet, Qwen3 | swap, not sound-alike | 3 | 1 | 0.985 | 4 |
| 5 | s4df1dc9ce | yes | kill you | keep | Parakeet, Qwen3, Whisper | swap, not sound-alike | 3 | 11 | 0.984 | 5 |
| 6 | s8326097d6 |  | won't | want to | Nemotron, Qwen3, Whisper | sound-alike swap | 2 | 40 | 0.983 | - |
| 7 | saedf8c1cf |  | had done | hadn't | Nemotron, Qwen3, Whisper | sound-alike swap | 2 | 40 | 0.975 | 4 |
| 8 | sa4b7f5912 |  | not | (nothing) | Nemotron, Qwen3, Whisper | dropped or added words | 2 | 240 | 0.968 | - |
| 9 | s83172d681 |  | They didn't | You | Nemotron, Parakeet | swap, not sound-alike | 2 | 240 | 0.963 | - |
| 10 | s9992979a1 |  | they won't | want to | Qwen3, Whisper | swap, not sound-alike | 1 | 480 | 0.963 | 4 |

