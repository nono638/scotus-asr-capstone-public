# Ranking the website's cards, third try (20 Nov 2026)

Script: `tools/card_model_v3.py` (builds on `tools/card_model.py`, v2). Inputs for every spot: `findings/screening/card-features-v3.csv` (not in git, rebuilt by the script); the passage-topic similarities: `findings/screening/spot-topics.csv`. Earlier tries: `card-model-v2.md`, `card-model.md`; the thread: `card-model-log.md`. Nothing here changes the site, and no paid model was asked anything.

**The held-out test.** The 40 `card-test` spots are left out of everything below (fitting, choosing inputs, every table, the lists at the end), rated or not (37 of 40 were rated when this ran; Noah was rating them at the time). They are **not scored here**. Once all are rated, `python tools/card_model_v3.py --test` scores every ranking here on them once, fitted on all the other rated spots, and writes `card-model-v3-test.md`.

## In short

- **AUC on the card spots, within data set:** site's order 0.51, v2 rule 0.71, v2 gradient boosting 0.71; v3 logistic 0.62, v3 random forest 0.70, v3 gradient boosting 0.67. On all rated spots: order 0.62, v2 gradient boosting 0.67, best v3 (v3 random forest) 0.69.
- **The new inputs add little to a fitted model.** v3 random forest minus v2's gradient boosting: -0.013 (-0.108 to +0.074) on the card spots, +0.024 (-0.019 to +0.072) on all rated spots. Input groups by importance (v3 random forest): impact +0.052, topic +0.047, engines +0.045, ambiguity +0.045, error type +0.008, data set +0.006, Qwen -0.002, mishearing/opinion -0.002.
- **Which engine: partly yes, but the clear part is Parakeet, not Qwen3.** Where Parakeet alone erred, 6 of 49 rated spots were rated 4-5 against 20 expected from their data sets (1 of 28 card spots against 11). Where Qwen3 alone erred the rating matches its data sets; it looked high in v2's count because most Qwen3-only spots are Supreme Court spots.
- **Mishearing or opinion: not as measured.** Swaps that sound alike were rated 4-5 in 95 of 224 (expected 91), swaps that don't in 41 of 136 (expected 45): if anything the sound-alike ones rate higher, because can / can't and is / isn't, the classic reversals, sound alike. And Parakeet's sound-alike swaps rate far below Qwen3's sound-alike swaps, so the kind of swap does not explain the engine difference.
- **Topic: no.** The topic group looks useful in the forest's importance (+0.047), but taking it out costs nothing, and within a data set no description ranks the spots on its own (AUC 0.46-0.55; violence 0.49). It mostly re-tells the data set (court talk against conversation).
- **A rule the results suggest** (after the fact, so flattered): v2's rule, but a spot where Parakeet alone erred counts no engines. Card spots 0.75 (v2 rule 0.71), all rated 0.71 (v2 rule 0.65).

## What was done

- **Ratings** as in v2, through `screen_spots.labels()`: **438 spots rated 1-5, 164 of them 4-5**; 145 card spots (card-shown, card-top, card-explore). Same target (rated 4-5), same cross-validation (5 folds grouped by recording, 20 repeats), AUC counted within each data set, card-explore weighted by 1/p_pick.
- **v2's inputs, unchanged**, plus three new groups:
  - *Engines:* one 0/1 input per engine with a counted case at the spot (Qwen3, Whisper, Parakeet, Nemotron; Canary and Granite pooled as one), and "a language-model engine erred and Parakeet didn't". Every engine but Parakeet has a language model in its decoder.
  - *Mishearing or opinion:* for each case where the engine wrote other words in place of the record's (a swap, not dropped or added words), the words that differ are compared by sound (Metaphone codes of the words run together, as in `tools/find_typos.py`; digits read out as words) and by spelling, each as a share of the longer code. A swap is **sound-alike** (a mishearing) when at most half the sound code and half the letters differ: can / can't, intrastate / interstate, was / wasn't, fifteen / fifty. A swap that fails this is the "opinion" kind: nearly / not, about / not, gonna / won't, original / appellate. The line was set by reading examples of candidate cases, before looking at any rating. Per spot: whether there is a swap at all, the share of swaps that sound alike, whether any does not, whether a language-model engine wrote one that does not (`lm_opinion`), and the largest sound distance.
  - *Topic:* the record's passage, 60 words around the spot's middle from the line-ups, embedded with EmbeddingGemma-300m (the meaning-distance model, `tools/semantic_distance.py`, its STS prompt, on the processor), and its cosine similarity to six descriptions: "violence, weapons or crime"; "a court's ruling or legal stakes"; "police, arrest or prison"; "medical or personal hardship"; "money and business results"; "everyday small talk". Each is taken relative to the passage's average over the six ("more about this than the others"). Six numbers, not the raw 768, which would overfit about 430 ratings. Spot checks by eye: the passages most like "violence" are about fights, guns and riots; most like "small talk", friends chatting.
- **Canary and Granite.** The rating page shows only the four main engines, so Noah never saw Canary's or Granite's version. In v2 the case a card would show was Canary's or Granite's in 31 rated spots. v3 picks the shown case from the four main engines whenever the spot has one, which leaves **12 rated spots** (edacc 12) whose only counted cases are Canary's or Granite's. They stay in, flagged by `eng_other`, so the models can treat them apart; 0 of them were rated 4-5.

## Results

### All rated spots (models fitted on all of them)

| ranking | all rated, overall | all rated | card spots | card-explore (random) | card-top |
|---|---|---|---|---|---|
| site's order: 100 x weight + severity | 0.680 ± 0.029 | 0.621 ± 0.030 | 0.509 ± 0.049 | 0.298 ± 0.166 | 0.500 ± 0.037 |
| v2 rule: 100 x weight + 10 x engines + severity | 0.695 ± 0.029 | 0.654 ± 0.029 | 0.711 ± 0.055 | 0.446 ± 0.222 | 0.745 ± 0.061 |
| engines that erred here (alone) | 0.553 ± 0.024 | 0.612 ± 0.024 | 0.754 ± 0.043 | 0.625 ± 0.171 | 0.759 ± 0.057 |
| v2 gradient boosting | 0.706 ± 0.012 | 0.668 ± 0.015 | 0.715 ± 0.026 | 0.595 ± 0.081 | 0.759 ± 0.034 |
| v3 logistic | 0.720 ± 0.011 | 0.687 ± 0.012 | 0.616 ± 0.019 | 0.311 ± 0.106 | 0.648 ± 0.029 |
| v3 random forest | 0.737 ± 0.008 | 0.695 ± 0.010 | 0.703 ± 0.018 | 0.522 ± 0.072 | 0.669 ± 0.029 |
| v3 gradient boosting | 0.696 ± 0.013 | 0.648 ± 0.017 | 0.666 ± 0.028 | 0.593 ± 0.116 | 0.611 ± 0.044 |
| tried first: v2 rule + 5 if a language-model engine wrote a non-sound-alike word | 0.687 ± 0.030 | 0.640 ± 0.029 | 0.711 ± 0.053 | 0.444 ± 0.221 | 0.743 ± 0.063 |
| v3 rule (after the fact): v2 rule, but Parakeet alone counts no engines | 0.719 ± 0.029 | 0.711 ± 0.028 | 0.748 ± 0.056 | 0.448 ± 0.223 | 0.842 ± 0.056 |

"Engines alone" and the rules were found by looking at these ratings (the v3 rule after this run's tables), so their numbers flatter them until the card-test check. The fitted models are honest: they learn inside each training fold. The card-explore column has only 38 spots: a rough check, not a verdict. "Tried first" is the rule written before looking, the direct form of Noah's mishearing-or-opinion idea.

Differences within data set, on the averaged held-out scores, with a 95% interval from resampling recordings:

| comparison | all rated | card spots | card-explore |
|---|---|---|---|
| v3 logistic minus site's order: 100 x weight + severity | +0.074 (+0.021 to +0.132) | +0.114 (-0.019 to +0.231) | -0.059 (-0.542 to +0.515) |
| v3 logistic minus v2 rule: 100 x weight + 10 x engines + severity | +0.041 (-0.014 to +0.097) | -0.088 (-0.222 to +0.038) | -0.207 (-0.822 to +0.427) |
| v3 logistic minus v2 gradient boosting | +0.018 (-0.033 to +0.070) | -0.103 (-0.229 to +0.008) | -0.430 (-0.717 to -0.123) |
| v3 random forest minus site's order: 100 x weight + severity | +0.081 (+0.031 to +0.128) | +0.204 (+0.068 to +0.336) | +0.274 (-0.297 to +0.848) |
| v3 random forest minus v2 rule: 100 x weight + 10 x engines + severity | +0.048 (-0.008 to +0.098) | +0.001 (-0.123 to +0.133) | +0.127 (-0.642 to +0.800) |
| v3 random forest minus v2 gradient boosting | +0.024 (-0.019 to +0.072) | -0.013 (-0.108 to +0.074) | -0.096 (-0.309 to +0.013) |
| v3 gradient boosting minus site's order: 100 x weight + severity | +0.042 (-0.014 to +0.097) | +0.181 (+0.045 to +0.315) | +0.274 (-0.271 to +0.797) |
| v3 gradient boosting minus v2 rule: 100 x weight + 10 x engines + severity | +0.009 (-0.049 to +0.063) | -0.022 (-0.149 to +0.112) | +0.127 (-0.577 to +0.762) |
| v3 gradient boosting minus v2 gradient boosting | -0.015 (-0.062 to +0.032) | -0.036 (-0.134 to +0.055) | -0.096 (-0.393 to +0.163) |
| v3 rule (after the fact): v2 rule, but Parakeet alone counts no engines minus v2 rule: 100 x weight + 10 x engines + severity | +0.057 (+0.030 to +0.090) | +0.037 (+0.011 to +0.078) | +0.002 (+0.000 to +0.019) |
| v2 gradient boosting minus site's order: 100 x weight + severity | +0.057 (-0.001 to +0.108) | +0.217 (+0.088 to +0.343) | +0.370 (-0.274 to +0.873) |

### Card spots only (models fitted on the 145 rated card spots alone)

| ranking | card spots, overall | card spots | card-explore (random) | card-top |
|---|---|---|---|---|
| site's order: 100 x weight + severity | 0.631 ± 0.051 | 0.509 ± 0.051 | 0.298 ± 0.160 | 0.500 ± 0.036 |
| v2 rule: 100 x weight + 10 x engines + severity | 0.735 ± 0.051 | 0.711 ± 0.054 | 0.446 ± 0.212 | 0.745 ± 0.067 |
| v2 gradient boosting | 0.735 ± 0.019 | 0.711 ± 0.024 | 0.551 ± 0.077 | 0.812 ± 0.028 |
| v3 logistic | 0.685 ± 0.016 | 0.659 ± 0.016 | 0.398 ± 0.070 | 0.654 ± 0.038 |
| v3 random forest | 0.766 ± 0.024 | 0.741 ± 0.028 | 0.633 ± 0.090 | 0.755 ± 0.042 |
| v3 gradient boosting | 0.721 ± 0.025 | 0.691 ± 0.032 | 0.704 ± 0.091 | 0.677 ± 0.046 |


## Which inputs matter

Permutation importance on the held-out folds: the drop in within-data-set AUC when one input (or group) is shuffled, averaged over 5 folds x 3 repeats x 3 shuffles. Drops under about 0.01 are noise. Inputs that carry the same thing share the credit (shuffling one leaves the other), so a group can matter more than any of its inputs.

By group:

| group | v3 gradient boosting | v3 random forest | v3 logistic |
|---|---|---|---|
| impact | +0.041 | +0.052 | +0.016 |
| topic | +0.032 | +0.047 | +0.010 |
| engines | +0.040 | +0.045 | +0.079 |
| ambiguity | +0.053 | +0.045 | +0.089 |
| error type | +0.003 | +0.008 | +0.046 |
| data set | +0.002 | +0.006 | +0.014 |
| Qwen | +0.000 | -0.002 | +0.008 |
| mishearing/opinion | -0.006 | -0.002 | -0.004 |

Single inputs (top 15 by v3 random forest, and every new input):

| input | v3 gradient boosting | v3 random forest | v3 logistic |
|---|---|---|---|
| n_engines | +0.022 | +0.018 | +0.012 |
| eng_Qwen3 (new) | +0.032 | +0.018 | +0.037 |
| others_right | +0.003 | +0.012 | +0.014 |
| severity_mean | +0.027 | +0.009 | +0.012 |
| scotus | +0.004 | +0.009 | +0.024 |
| topic_hardship (new) | +0.009 | +0.008 | -0.002 |
| topic_money (new) | +0.000 | +0.007 | +0.005 |
| eng_Parakeet (new) | +0.002 | +0.006 | +0.011 |
| eng_Whisper (new) | +0.005 | +0.005 | +0.002 |
| contradiction | +0.011 | +0.005 | +0.004 |
| topic_violence (new) | -0.008 | +0.005 | +0.002 |
| severity | +0.006 | +0.005 | +0.017 |
| lm_not_parakeet (new) | +0.000 | +0.005 | +0.008 |
| topic_ruling (new) | +0.004 | +0.005 | +0.001 |
| topic_small_talk (new) | -0.004 | +0.003 | +0.008 |
| topic_police (new) | +0.000 | +0.003 | +0.003 |
| eng_Nemotron (new) | +0.000 | +0.001 | +0.011 |
| eng_other (new) | -0.000 | +0.001 | +0.007 |
| sub_any (new) | -0.000 | +0.000 | +0.003 |
| sound_dist_max (new) | +0.001 | -0.000 | +0.000 |
| not_soundalike_any (new) | -0.001 | -0.001 | -0.002 |
| lm_opinion (new) | -0.002 | -0.001 | +0.002 |
| soundalike_share (new) | -0.001 | -0.002 | -0.001 |

**Taking groups out.** Permutation importance can credit a group that only stands in for another input: the topic group mostly separates court talk from conversation, which is the data set over again. So the v3 random forest was also cross-validated with groups removed (8 repeats, AUC within data set):

| v3 random forest | inputs | all rated | card spots |
|---|---|---|---|
| v3 random forest, all inputs | 53 | 0.696 ± 0.008 | 0.696 ± 0.022 |
| without topic | 47 | 0.703 ± 0.012 | 0.690 ± 0.017 |
| without topic and mishearing/opinion (= v2 inputs + engines) | 42 | 0.704 ± 0.009 | 0.676 ± 0.014 |
| v2's inputs only | 36 | 0.661 ± 0.014 | 0.672 ± 0.016 |

Taking the topic and mishearing groups out costs nothing on all rated spots; the engines group is what adds over v2's inputs there. On the card spots the differences are inside the spread.

## Noah's observations, checked directly

Rated 4-5 out of rated, per data set. *Expected* is what the data sets' own 4-5 rates predict for the same spots (Supreme Court spots are rated 4-5 far more often), so a row well above its expectation is rated higher than its data sets explain, and well below, lower.

### Which engine erred

All rated spots:

| | Supreme Court | EdAcc | CORAAL | all | expected from data sets |
|---|---|---|---|---|---|
| Qwen3 only | 51/108 | 1/4 | 8/16 | 60/128 (47%) | 60.0 (47%) |
| Whisper only | 13/21 | 2/27 | 9/28 | 24/76 (32%) | 24.0 (32%) |
| Nemotron only | 1/6 | 0/6 | 1/4 | 2/16 (12%) | 5.3 (33%) |
| Parakeet only | 3/30 | 0/6 | 3/13 | 6/49 (12%) | 20.3 (41%) |
| Canary/Granite only | - | 0/12 | - | 0/12 (0%) | 1.8 (15%) |
| two or more engines | 39/49 | 12/45 | 21/63 | 72/157 (46%) | 52.6 (33%) |

Card spots only (expected from the card spots' own rates):

| | Supreme Court | EdAcc | CORAAL | all | expected from data sets |
|---|---|---|---|---|---|
| Qwen3 only | 3/11 | 0/1 | 2/9 | 5/21 (24%) | 8.3 (39%) |
| Whisper only | 5/7 | 0/3 | 3/13 | 8/23 (35%) | 7.8 (34%) |
| Nemotron only | 1/2 | 0/2 | 1/2 | 2/6 (33%) | 1.8 (31%) |
| Parakeet only | 0/18 | 0/4 | 1/6 | 1/28 (4%) | 11.2 (40%) |
| Canary/Granite only | - | 0/4 | - | 0/4 (0%) | 0.5 (12%) |
| two or more engines | 22/25 | 4/19 | 8/19 | 34/63 (54%) | 20.4 (32%) |

A caution on the Qwen3 row: 73% of the rated spots where Qwen3 alone erred came from the first screening queue (`top`, picked by the worth-asking score), against 12% of Parakeet's, and many of those are spots where Noah noted the record itself looks wrong. On the card spots, where all engines were picked the same way, Qwen3 alone is not rated above its data sets.

Each engine's flag (it erred here, alone or with others), and a language-model engine without Parakeet, all rated spots:

| | Supreme Court | EdAcc | CORAAL | all | expected from data sets | AUC within data set, alone |
|---|---|---|---|---|---|---|
| Qwen3 | 73/135 | 9/24 | 25/59 | 107/218 (49%) | 91.1 (42%) | 0.57 |
| Whisper | 32/43 | 7/56 | 21/73 | 60/172 (35%) | 54.6 (32%) | 0.55 |
| Parakeet | 21/53 | 7/31 | 17/62 | 45/146 (31%) | 52.2 (36%) | 0.46 |
| Nemotron | 27/40 | 7/25 | 12/33 | 46/98 (47%) | 34.9 (36%) | 0.56 |
| Canary/Granite | - | 8/46 | - | 8/46 (17%) | 6.9 (15%) | 0.50 |
| LM engine erred, Parakeet didn't | 86/161 | 8/69 | 25/62 | 119/292 (41%) | 111.8 (38%) | 0.54 |

### Mishearing or opinion

The case a card would show, all rated spots:

| | Supreme Court | EdAcc | CORAAL | all | expected from data sets |
|---|---|---|---|---|---|
| sound-alike swap | 80/140 | 5/37 | 10/47 | 95/224 (42%) | 91.5 (41%) |
| swap, not sound-alike | 16/43 | 8/43 | 17/50 | 41/136 (30%) | 44.9 (33%) |
| dropped or added words | 11/31 | 2/20 | 15/27 | 28/78 (36%) | 27.6 (35%) |

Card spots only:

| | Supreme Court | EdAcc | CORAAL | all | expected from data sets |
|---|---|---|---|---|---|
| sound-alike swap | 25/47 | 0/8 | 4/13 | 29/68 (43%) | 28.1 (41%) |
| swap, not sound-alike | 2/8 | 4/18 | 5/28 | 11/54 (20%) | 14.7 (27%) |
| dropped or added words | 4/8 | 0/7 | 6/8 | 10/23 (43%) | 7.2 (31%) |

By the engine of the case a card would show (swaps only, all rated spots):

| | Supreme Court | EdAcc | CORAAL | all | expected from data sets |
|---|---|---|---|---|---|
| Qwen3, sound-alike | 51/81 | 1/5 | 4/12 | 56/98 (57%) | 45.3 (46%) |
| Qwen3, not sound-alike | 9/25 | 3/4 | 7/17 | 19/46 (41%) | 18.9 (41%) |
| Whisper, sound-alike | 15/22 | 2/19 | 5/17 | 22/58 (38%) | 19.6 (34%) |
| Whisper, not sound-alike | 4/6 | 2/21 | 4/14 | 10/41 (24%) | 10.9 (27%) |
| Parakeet, sound-alike | 9/28 | 1/8 | 0/13 | 10/49 (20%) | 19.6 (40%) |
| Parakeet, not sound-alike | 3/11 | 3/9 | 4/14 | 10/34 (29%) | 11.6 (34%) |
| Nemotron, sound-alike | 5/9 | 1/2 | 1/5 | 7/16 (44%) | 6.5 (41%) |
| Nemotron, not sound-alike | 0/1 | 0/3 | 2/5 | 2/9 (22%) | 2.6 (29%) |
| Canary/Granite, sound-alike | - | 0/3 | - | 0/3 (0%) | 0.4 (15%) |
| Canary/Granite, not sound-alike | - | 0/6 | - | 0/6 (0%) | 0.9 (15%) |

Spots where one engine alone erred (swaps only), so the count of engines is the same in every row:

| | Supreme Court | EdAcc | CORAAL | all | expected from data sets |
|---|---|---|---|---|---|
| Qwen3 alone, sound-alike | 37/67 | 0/2 | 1/3 | 38/72 (53%) | 34.8 (48%) |
| Qwen3 alone, not sound-alike | 9/25 | 0/1 | 4/9 | 13/35 (37%) | 15.7 (45%) |
| Whisper alone, sound-alike | 11/16 | 0/13 | 4/14 | 15/43 (35%) | 14.7 (34%) |
| Whisper alone, not sound-alike | 2/4 | 1/11 | 4/11 | 7/26 (27%) | 7.4 (28%) |
| Parakeet alone, sound-alike | 2/18 | 0/3 | 0/3 | 2/24 (8%) | 10.5 (44%) |
| Parakeet alone, not sound-alike | 0/7 | 0/2 | 1/7 | 1/16 (6%) | 6.2 (39%) |
| Nemotron alone, sound-alike | 1/4 | - | 0/2 | 1/6 (17%) | 2.7 (45%) |
| Nemotron alone, not sound-alike | 0/1 | 0/2 | 1/2 | 1/5 (20%) | 1.5 (30%) |

Spot level, all rated spots:

| | Supreme Court | EdAcc | CORAAL | all | expected from data sets | AUC within data set, alone |
|---|---|---|---|---|---|---|
| some swap not sound-alike | 16/45 | 10/49 | 22/56 | 48/150 (32%) | 48.8 (33%) | 0.48 |
| an LM engine's swap, not sound-alike | 16/36 | 10/47 | 18/45 | 44/128 (34%) | 40.3 (31%) | 0.51 |

Share of swaps that sound alike, lowest first, as a ranking on its own: AUC 0.47 within data set.

### What the passage is about

By the description the passage is closest to, all rated spots:

| | Supreme Court | EdAcc | CORAAL | all | expected from data sets |
|---|---|---|---|---|---|
| violence | 1/2 | 2/3 | 6/15 | 9/20 (45%) | 6.5 (33%) |
| ruling | 96/188 | 0/4 | 1/5 | 97/197 (49%) | 96.3 (49%) |
| police | 1/3 | 0/1 | 3/6 | 4/10 (40%) | 3.7 (37%) |
| hardship | 3/10 | 2/27 | 11/35 | 16/72 (22%) | 20.9 (29%) |
| money | 4/7 | 1/9 | 2/8 | 7/24 (29%) | 7.6 (31%) |
| small_talk | 2/4 | 10/56 | 19/55 | 31/115 (27%) | 29.0 (25%) |

By the passage's similarity to each description (relative to its average over the six), the top quarter of rated spots against the rest, and each similarity as a ranking on its own:

| description | top quarter: 4-5 / rated | expected | the rest | expected | AUC within data set, alone |
|---|---|---|---|---|---|
| violence, weapons or crime | 40/110 (36%) | 35% | 124/328 (38%) | 38% | 0.49 |
| a court's ruling or legal stakes | 55/110 (50%) | 50% | 109/328 (33%) | 33% | 0.49 |
| police, arrest or prison | 44/110 (40%) | 43% | 120/328 (37%) | 36% | 0.47 |
| medical or personal hardship | 33/110 (30%) | 33% | 131/328 (40%) | 39% | 0.52 |
| money and business results | 41/110 (37%) | 34% | 123/328 (38%) | 39% | 0.55 |
| everyday small talk | 29/110 (26%) | 25% | 135/328 (41%) | 42% | 0.46 |

Passages for the rated spots: 438 from the passage.

## Recommendation

1. **Don't switch to a v3 model.** The new inputs do not lift a fitted model over v2's on the card spots (v3 random forest minus v2 gradient boosting: -0.013 (-0.108 to +0.074)), and a fitted model is harder to explain than a rule.
2. **If the order changes, the candidate is the v3 rule:** 100 x weight + 10 x engines that erred + severity, where a spot that only Parakeet got wrong counts no engines. Over the v2 rule: +0.037 (+0.011 to +0.078) on the card spots, +0.057 (+0.030 to +0.090) on all rated spots. It is one plain sentence on the site ("errors several engines share rank higher; Parakeet's lone slips rank lower"), but it was found on these ratings, so it is flattered. **Decide on the card-test spots:** once Noah has rated them, `python tools/card_model_v3.py --test` scores the order, both rules and the models on them once. If the v3 rule beats the order there, use it (Noah's call).
3. **Drop the sound-alike and topic inputs** from further versions as built: neither shows in the ratings within a data set. The mishearing idea may still be right in a form the sound codes miss (Parakeet's lone errors are dull whatever their sound), but nothing here measures it.
4. **Mind the engine name on the rating page.** The page names the engine on each version. The same kind of swap rates far lower from Parakeet than from Qwen3, which a real difference could explain or knowing the engine could. For the card-test spots or any later batch, hiding the engine names would settle it.

## What v3 would put forward next (v3 random forest)

Unrated card candidates as in v2 (the site's own filter, not held back as suspect), **leaving out the 40 card-test spots**: 992. At most 2 per recording. Fitted on all 438 rated spots (5 seeds averaged); score = its chance of a 4-5. *Why*: the input groups that lift it most (how much its chance falls if that group is set to a typical rated spot's values; the data set itself left out). Record and engine text are the case a card would show, and *kind* is that case's.

### Top 20, all data sets

| # | spot | data set | recording | at (s) | engines that erred | shown | kind | weight | sev. | score | record | engine wrote | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | sce8b8031c | scotus | 24-5438 | 2818.6 | Nemotron, Parakeet, Qwen3 | Parakeet | sound-alike swap | 3 | 4 | 0.80 | not | now | passage topic (closest: ruling) +0.12; 3 engines erred +0.11; which engines (Nemotron, Parakeet, Qwen3) +0.09 |
| 2 | s627c08cd6 | scotus | 24-872 | 547.7 | Nemotron, Parakeet, Qwen3 | Parakeet | sound-alike swap | 3 | 4 | 0.79 | wasn't | was an | 3 engines erred +0.13; passage topic (closest: ruling) +0.11; which engines (Nemotron, Parakeet, Qwen3) +0.08 |
| 3 | sdf8eac880 | scotus | 16-1495 | 198.1 | Nemotron, Parakeet, Qwen3 | Qwen3 | sound-alike swap | 3 | 4 | 0.78 | can't | can | 3 engines erred +0.13; passage topic (closest: ruling) +0.12; which engines (Nemotron, Parakeet, Qwen3) +0.10 |
| 4 | s85e291551 | scotus | 24-1260 | 4556.4 | Nemotron, Qwen3, Whisper | Qwen3 | sound-alike swap | 3 | 3 | 0.77 | have it | haven't | which engines (Nemotron, Qwen3, Whisper) +0.12; 3 engines erred +0.08; passage topic (closest: ruling) +0.07 |
| 5 | s53e88a173 | scotus | 25-365 | 1510.4 | Nemotron, Qwen3, Whisper | Qwen3 | sound-alike swap | 3 | 4 | 0.77 | can | can't | which engines (Nemotron, Qwen3, Whisper) +0.14; passage topic (closest: ruling) +0.10; 3 engines erred +0.06 |
| 6 | sacd7969f1 | scotus | 24-624 | 1519.4 | Nemotron, Qwen3 | Qwen3 | sound-alike swap | 3 | 3 | 0.76 | objective? | subjective? | which engines (Nemotron, Qwen3) +0.10; 2 engines erred +0.10; passage topic (closest: ruling) +0.08 |
| 7 | sacb962a5b | scotus | 19-896 | 1096.2 | Nemotron, Qwen3, Whisper | Whisper | sound-alike swap | 3 | 4 | 0.76 | wouldn't | would | which engines (Nemotron, Qwen3, Whisper) +0.11; passage topic (closest: ruling) +0.10; 3 engines erred +0.08 |
| 8 | scd30362cb | scotus | 16-1220 | 825.4 | Nemotron, Qwen3 | Qwen3 | sound-alike swap | 3 | 4 | 0.75 | was | wasn't | which engines (Nemotron, Qwen3) +0.12; 2 engines erred +0.09; passage topic (closest: ruling) +0.09 |
| 9 | s32b15c3e5 | scotus | 09-1156 | 2200.2 | Nemotron, Parakeet | Nemotron | sound-alike swap | 3 | 3 | 0.74 | irrational | a rational | passage topic (closest: ruling) +0.20; 2 engines erred +0.11; error type (opposite) +0.02 |
| 10 | s5d04a7ff3 | scotus | 19-1392 | 5695.3 | Nemotron, Parakeet, Whisper | Parakeet | sound-alike swap | 3 | 3 | 0.74 | warrant | weren't | passage topic (closest: ruling) +0.18; 3 engines erred +0.09; which engines (Nemotron, Parakeet, Whisper) +0.04 |
| 11 | seb2127422 | scotus | 24-1238 | 657.9 | Qwen3 | Qwen3 | sound-alike swap | 3 | 3 | 0.74 | intrastate | interstate | passage topic (closest: ruling) +0.20; kind of swap +0.10; which engines (Qwen3) +0.07 |
| 12 | sa5426c2dc | scotus | 09-1403 | 524.4 | Nemotron, Whisper | Whisper | sound-alike swap | 3 | 4 | 0.74 | can't | can, | passage topic (closest: ruling) +0.14; which engines (Nemotron, Whisper) +0.07; 2 engines erred +0.06 |
| 13 | s2da4c73f8 | scotus | 09-11121 | 2159.1 | Nemotron, Qwen3 | Qwen3 | sound-alike swap | 3 | 3 | 0.73 | involuntary | voluntary | passage topic (closest: ruling) +0.11; which engines (Nemotron, Qwen3) +0.08; 2 engines erred +0.05 |
| 14 | s622b38605 | scotus | 21-234 | 1324.4 | Nemotron, Parakeet | Parakeet | sound-alike swap | 3 | 3 | 0.73 | a clear | an unclear | passage topic (closest: ruling) +0.18; 2 engines erred +0.12; error type (opposite) +0.04 |
| 15 | se214cc6e1 | scotus | 24-5774 | 3610.7 | Nemotron, Parakeet, Qwen3 | Qwen3 | sound-alike swap | 3 | 4 | 0.73 | can't | can | 3 engines erred +0.14; which engines (Nemotron, Parakeet, Qwen3) +0.09; passage topic (closest: ruling) +0.08 |
| 16 | se3f267c36 | scotus | 09-1476 | 3276.3 | Nemotron, Qwen3 | Qwen3 | sound-alike swap | 3 | 3 | 0.72 | gripes | bribes | 2 engines erred +0.11; passage topic (closest: ruling) +0.10; which engines (Nemotron, Qwen3) +0.09 |
| 17 | s3457b6869 | scotus | 24-813 | 4639.5 | Parakeet, Whisper | Parakeet | sound-alike swap | 3 | 3 | 0.72 | is enjoined, | isn't joined, | passage topic (closest: ruling) +0.20; 2 engines erred +0.08 |
| 18 | s6132d2587 | scotus | 09-9000 | 2464.9 | Qwen3, Whisper | Qwen3 | sound-alike swap | 3 | 3 | 0.71 | Wouldn't | would | passage topic (closest: ruling) +0.13; which engines (Qwen3, Whisper) +0.09; error type (opposite) +0.05 |
| 19 | see0fe1a93 | scotus | 16-1348 | 2623.2 | Nemotron, Parakeet | Parakeet | sound-alike swap | 3 | 4 | 0.70 | could | couldn't | passage topic (closest: ruling) +0.14; 2 engines erred +0.13; error type (opposite) +0.02 |
| 20 | se1be736fd | scotus | 23-1197 | 284.8 | Nemotron, Parakeet | Parakeet | sound-alike swap | 3 | 4 | 0.70 | can't | can | passage topic (closest: ruling) +0.15; 2 engines erred +0.14; error type (opposite) +0.04 |

Shared with the top 20 of the site's order: 3; of the v2 rule: 9; of the v3 rule: 9. All 20 are Supreme Court spots, because the model's chance includes the data set and the Supreme Court is rated 4-5 most often; each data set's page ranks only its own, so the top 5 of the other two follow.

### Top 5, EdAcc

| # | spot | data set | recording | at (s) | engines that erred | shown | kind | weight | sev. | score | record | engine wrote | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | s5ab2d8a73 | edacc | EDACC-C29_P1 | 1324.8 | Parakeet, Qwen3, Whisper, Canary, Granite | Qwen3 | sound-alike swap | 1 | 4 | 0.48 | CAN'T | can | which engines (Parakeet, Qwen3, Whisper, Canary, Granite) +0.06; passage topic (closest: ruling) +0.06; 5 engines erred +0.05 |
| 2 | s3abe03e2c | edacc | EDACC-C29_P2 | 909.9 | Nemotron | Nemotron | sound-alike swap | 1 | 3 | 0.41 | NOW | not | ambiguity inputs +0.09 |
| 3 | s88e9ad8a5 | edacc | EDACC-C52 | 476.2 | Nemotron, Parakeet, Qwen3, Whisper, Canary | Nemotron | sound-alike swap | 1 | 4 | 0.38 | CAN'T | can | which engines (Nemotron, Parakeet, Qwen3, Whisper, Canary) +0.11; 5 engines erred +0.03 |
| 4 | s92b54dd4f | edacc | EDACC-C39 | 1382.6 | Parakeet, Canary | Parakeet | swap, not sound-alike | 1 | 3 | 0.38 | BUT UH I | I didn't | 2 engines erred +0.08; passage topic (closest: small talk) +0.08 |
| 5 | sac8ba7a1b | edacc | EDACC-C59 | 944.1 | Parakeet, Canary | Parakeet | swap, not sound-alike | 1 | 4 | 0.36 | WANNA | wouldn't | 2 engines erred +0.14 |

### Top 5, CORAAL

| # | spot | data set | recording | at (s) | engines that erred | shown | kind | weight | sev. | score | record | engine wrote | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | s929749569 | coraal | DCA_se1_ag4_m_01_1 | 89.2 | Nemotron, Parakeet, Qwen3 | Qwen3 | sound-alike swap | 1 | 4 | 0.67 | done | don't | 3 engines erred +0.14; which engines (Nemotron, Parakeet, Qwen3) +0.12; passage topic (closest: ruling) +0.09 |
| 2 | s50087c6e8 | coraal | DCA_se2_ag1_m_05_1 | 1821.6 | Nemotron, Qwen3 | Qwen3 | sound-alike swap | 2 | 4 | 0.66 | wouldn't | would | which engines (Nemotron, Qwen3) +0.15; passage topic (closest: violence) +0.11; 2 engines erred +0.10 |
| 3 | sdc31c9862 | coraal | DTA_se2_ag1_f_01_1 | 1710.5 | Nemotron, Qwen3 | Qwen3 | dropped or added words | 1 | 3 | 0.64 | you don't |  | 2 engines erred +0.16; which engines (Nemotron, Qwen3) +0.14; passage topic (closest: small talk) +0.05 |
| 4 | s8326097d6 | coraal | PRV_se0_ag3_m_02_1 | 628.6 | Nemotron, Qwen3, Whisper | Qwen3 | sound-alike swap | 2 | 4 | 0.59 | won't | want to | which engines (Nemotron, Qwen3, Whisper) +0.10; 3 engines erred +0.10; passage topic (closest: ruling) +0.05 |
| 5 | s44ba6bf89 | coraal | DCA_se3_ag4_m_01_2 | 188.4 | Nemotron, Qwen3 | Qwen3 | sound-alike swap | 2 | 4 | 0.59 | wasn't | was | 2 engines erred +0.11; which engines (Nemotron, Qwen3) +0.10; passage topic (closest: ruling) +0.03 |

## Data problems noticed

- 12 rated spots have only Canary or Granite cases, so Noah rated a spot whose counted error he never saw (the page shows the four main engines); 0 were rated 4-5.
- The first screening queue (`top`) leans heavily to Qwen3-only spots, many with the record itself in doubt; engine comparisons on all rated spots mix the engine with how the spot was picked. The card spots are the fairer view.
- The meaning searches look for negation and number changes, so most candidate swaps are short function words (can / can't). The sound codes treat those as sound-alike by design; the "opinion" kind is mostly longer words, which are rarer among cards.

