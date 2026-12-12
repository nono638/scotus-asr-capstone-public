# How the card-picking model is being revised

A running log of how the website picks which errors to feature as cards, what each version
tried, what Noah's ratings said, and why the next version changed. Newest last. Each
version's full write-up is linked; this file keeps the thread.

**The question.** Which error spots should the site feature? Noah rates spots 1-5 by ear on
the local rating page (`tools/screen_spots.py`); a spot rated 4-5 is "interesting". A
ranking is judged by AUC: the chance that a random 4-5 spot ranks above a random 1-3 spot
(0.5 is a coin toss).

## Before any model: the site's order

Cards are ranked by 100 x Sonnet's weight (0-3, how much rides on the passage) + Sonnet's
severity (1-4). Noah's own rating shifts a card (`RATING_SHIFT` in tools/build_site.py). At
equal weight the front page prefers the error the most other engines got right
(`othersRight`), so the error is plainly the engine's own.

## v1, 18 Nov: does a fitted model beat the order?

[card-model.md](card-model.md). 283 rated spots, logistic regression.
- The order scored 0.733; the best fitted model 0.743. Meaning distance, the negation
  score and the number of versions added nothing.
- Decision: keep the order, let Noah's ratings shift cards, and rate 150 "card spots"
  (53 shown, 57 top candidates, 40 at random) so a later fit can learn what the order misses.

## Noah's brief, 19 Nov

- A mix of **impact**, **seriousness** of the error type, and **audible ambiguity**, with
  errors that are several of these at once ranked highest.
- **Ambiguity:** "you know it when you hear it": an input that can throw off both people and
  engines (misspeaking, a stutter, a cough). It covers listeners hearing it two ways, the
  engines splitting, and the human record being the one that's wrong.
- **Worst error type:** putting words in someone's mouth, which overlaps with reversing the meaning.
- He suggested a random-forest-type model instead of a hand-made formula.

## v2, 20 Nov: three hand scores, logistic, random forest, gradient boosting

[card-model-v2.md](card-model-v2.md), `tools/card_model.py`. 432 spots rated 1-5, all 150
card spots among them. Cross-validated by recording; AUC counted **within each data set**,
because Supreme Court spots are rated 4-5 far more often than EdAcc ones and a score can
look good just by knowing the data set.

| Ranking | Card spots, within data set |
|---|---|
| The site's order | 0.51 |
| Random forest | 0.69 |
| Gradient boosting | 0.72 |
| Rule found afterwards: 100 x weight + 10 x engines wrong + severity | 0.71 |
| Front-page tie-break (others got it right) | 0.29 |

- **The strongest input: how many engines erred at the spot.** Supreme Court card spots
  with two or more engines wrong were rated 4-5 in 22 of 25, against 9 of 38 with one.
- Qwen's verdict, a Justice speaking, disfluency nearby and a keyword "sensitive topic"
  added about nothing.
- Multiplying the three hand scores did no better than adding them.
- Noah's stated order of error types does not show in his ratings: reversals were rated
  4-5 in 33 of 99 card spots, number changes in 2 of 11.
- The front page's tie-break runs against his ratings.
- Not adopted. The rule was found by looking at the same ratings, so it needs a fresh test.

## Noah's observations on v2, 20 Nov

- **Which engine erred matters, not just how many.** Parakeet's errors are mishearings, a
  sound-alike word, and dull. Qwen3's are "an llm-based opinionated error", Whisper's
  somewhat too.
  - Checked on spots where one engine erred: Qwen3 rated 4-5 in 60 of 127, Whisper 23 of
    74, Parakeet 6 of 49, Nemotron 2 of 16.
  - On the Supreme Court alone: Qwen3 51 of 107, Whisper 12 of 19, Parakeet 3 of 30.
  - v2 had only the count of engines, not which ones.
- **What the passage is about matters.** Words like "pistol" or "kill", violence, crime and
  high-stakes court moments make a spot more interesting; everyday conversation is duller.
  v2 had only a keyword list run over Sonnet's one-line topic summary.
- A caution for the write-up: if the rating page shows which engine wrote each version,
  knowing it was Qwen3 could colour a rating. Noah's point is about the kind of error, so
  v3 also measures that directly.

## The held-out test, drawn 20 Nov

40 card candidates drawn purely at random from the 1,090 not yet rated (Supreme Court 22
of 238, EdAcc 9 of 90, CORAAL 9 of 762; chance in `p_pick`), pick `card-test`, placed next
in Noah's queue (`screen_spots.py test`). No version may be tuned on them. Once Noah has
rated them, every ranking is scored on them once, as the final check.

## v3, 20 Nov: which engines, what kind of error, what the passage is about

Planned inputs, added to v2's:
1. **Which engines erred:** one input per engine, and "language-model engines erred,
   Parakeet didn't".
2. **Mishearing or opinion:** whether the engine's word sounds like the record's (sound
   codes and spelling distance, as in tools/find_typos.py). A sound-alike swap is a
   mishearing; a fluent word that sounds different is the opinionated kind.
3. **What the passage is about:** the passage's similarity, in the sentence-embedding model
   already used for meaning distance, to a few plain descriptions such as "violence,
   weapons or crime", "a court's ruling or legal stakes", "medical or personal hardship" and
   "everyday small talk". A handful of numbers rather than raw embeddings, which would
   overfit about 430 ratings.

Results are added below when v3 is done.

## v3 results, 20 Nov

[card-model-v3.md](card-model-v3.md), `tools/card_model_v3.py`. 438 spots rated 1-5 (145 card
spots); the 40 card-test spots left out of everything. AUC within data set:

| Ranking | Card spots | All rated |
|---|---|---|
| The site's order | 0.51 | 0.62 |
| v2 rule: 100 x weight + 10 x engines + severity | 0.71 | 0.65 |
| v2 gradient boosting | 0.71 | 0.67 |
| v3 random forest (the best v3 model) | 0.70 | 0.69 |
| v3 gradient boosting | 0.67 | 0.65 |
| Rule found afterwards: v2 rule, but a spot where only Parakeet erred counts no engines | 0.75 | 0.71 |

- **Which engine: true for Parakeet, not for Qwen3.** Where Parakeet alone erred, 6 of 49 rated
  spots were rated 4-5 against 20 expected from their data sets (card spots: 1 of 28 against 11).
  Where Qwen3 alone erred, 60 of 128 against 60 expected: its high share in the v2 note came from
  the Supreme Court, and 73% of those spots came from the first (`top`) queue.
- **Mishearing or opinion: does not show as measured.** Sound-alike swaps (Metaphone codes) were
  rated 4-5 in 95 of 224 (91 expected), other swaps in 41 of 136 (45 expected); can / can't counts
  as sound-alike. Parakeet's lone sound-alike swaps rated 2 of 24, Qwen3's 38 of 72, so the kind of
  swap does not explain the engine gap. Either Parakeet's lone errors differ in a way the sound codes
  miss, or the engine name on the rating page colours the rating.
- **Topic: no.** The passage's closeness to "violence, weapons or crime" and the other five
  descriptions ranks nothing within a data set (AUC 0.46 to 0.55 each); the forest's importance for
  topic is the data set again, and taking the group out costs nothing.
- **Fitted models: no gain over v2 on the card spots** (v3 forest minus v2 gradient boosting -0.01,
  interval -0.11 to +0.07); a little on all rated spots (+0.02), from the engine inputs.
- **A slip:** while checking that `--test` said "not yet rated", it was run once when 37 of 40
  card-test spots were already rated (Noah was rating them at the time), so its numbers were seen
  by the agent. Nothing in v3 changed after that: the rule and the recommendation were set before.
  The numbers were not written to any file; the formal scoring is still to come.
- **Next:** the candidate change to the order is the after-the-fact rule (Noah's call). Score it
  with `python tools/card_model_v3.py --test` once all 40 card-test spots are rated. Consider hiding
  the engine names on the rating page for a batch, to tell a real Parakeet effect from a label effect.

## The held-out test, scored 20 Nov

All 40 card-test spots answered: 37 rated 1-5 (10 of them 4-5), 2 marked "our bug", 1 "can't
make out the audio". Fitted models were fitted on the other 438 rated spots.
[card-model-v3-test.md](card-model-v3-test.md). AUC within data set, weighted by 1/p_pick:

| Ranking | AUC | 95% interval |
|---|---|---|
| The site's order | 0.31 | 0.08 to 0.75 |
| v2 rule | 0.30 | 0.06 to 0.74 |
| v3 rule (Parakeet alone counts no engines) | 0.30 | 0.07 to 0.76 |
| Engines that erred (alone) | 0.61 | 0.29 to 0.83 |
| v2 gradient boosting | 0.81 | 0.32 to 0.98 |
| v3 logistic | 0.96 | 0.62 to 1.00 |
| v3 random forest | 0.62 | 0.28 to 0.89 |
| v3 gradient boosting | 0.71 | 0.29 to 0.95 |

- **The rules that put Sonnet's weight first fail on fresh spots.** On both random samples of
  card candidates (card-explore, 38 spots, and card-test, 37) the order scores about 0.30: below
  a coin toss. The rules built on it (v2, v3) do no better. Their good scores on the card spots
  came from the card-top and card-shown spots, which the order itself chose.
- **The fitted models do better on fresh spots,** but 37 spots with 10 rated 4-5 cannot rank
  them: the intervals overlap widely, and v3 logistic's 0.96 sits beside 0.62 in cross-validation.
- So the honest reading: **don't adopt any of the rules**; weight-first ranking runs against
  Noah's ear on unselected candidates. A fitted model is the better direction; which one needs
  more random spots (the two random samples together give 75).

## Noah's caution, 20 Nov: his taste may have moved

"It's possible that my preferences for interestingness have changed as I've listened to more
clips." The card block was shuffled before rating, so its early and late parts are comparable:

| Card spots, in the order rated | Rated 4-5 | Average |
|---|---|---|
| First 49 (night of 18-19 Nov) | 47% | 2.98 |
| Middle 48 | 27% | 2.42 |
| Last 48 | 29% | 2.73 |

The mix of picks is about the same in each third. Rank correlation of order with rating -0.13
(p = 0.12): suggestive, not conclusive. He seems to have grown pickier after the first fifty.
His three accidental repeats on 20 Nov (a stale second tab) moved by at most one point.
Options: re-rate about 30 early spots blind to measure the drift; weight recent ratings more.
The test spots, rated last, reflect his current taste.

## The blind batch, drawn 20 Nov

Noah agreed to one rating session that answers three questions at once. 70 spots, shuffled
together, next in his queue (`screen_spots.py blind`):
- **40 new random card candidates** (pick `blind-random`; Supreme Court 22 of 216, EdAcc 9 of 80,
  CORAAL 9 of 753 unrated; chance in `p_pick`). With card-explore and card-test this makes about
  115 spots drawn at random from the candidates: the only unbiased way to compare rankings, since
  the other rated spots were chosen by earlier scores. Held out like card-test
  (`TEST_PICKS` in tools/card_model_v3.py).
- **30 re-rates** of the 100 spots he rated first (all on 16 Nov; pick `blind-rerate`, in
  `rerate.csv`), with his old answers hidden: a test-retest measure of how far his taste moved.
  A re-rate never replaces the original answer (`labels()` leaves them out; `rerates()` has them).
- **Blind:** for all 70 the page shows the engines as "Engine A" to "Engine D", shuffled per spot,
  and hides the panel with the judges' verdicts. If Parakeet-only spots still rate low when he
  can't see the name, the effect is in the errors; if the gap shrinks, part of it was the label.

(While setting this up: the rating server started on 18 Nov had kept running beside the one
started on 19 Nov, both on port 8766, and requests went to the old one. The old one is stopped.)

## The blind batch, scored 20 Nov

All 70 answered.

**Rankings on random spots** (AUC within data set; the first batch is card-test, the second
blind-random; fitted models trained on every other rated spot;
[card-model-v3-test.md](card-model-v3-test.md), [blind 40 alone](card-model-v3-test-blind40.md)):

| Ranking | First 40 (37 rated, 10 at 4-5) | New 40, blind (37 rated, 7 at 4-5) | All 74 |
|---|---|---|---|
| The site's order | 0.31 | 0.69 | 0.47 |
| v2 rule | 0.30 | 0.76 | 0.47 |
| Engines that erred (alone) | 0.61 | 0.69 | 0.72 |
| v2 gradient boosting | 0.81 | 0.82 | 0.86 |
| v3 logistic | 0.96 | 0.81 | 0.95 |
| v3 random forest | 0.62 | 0.95 | 0.72 |
| v3 gradient boosting | 0.71 | 0.83 | 0.82 |

- Every fitted model beats the order on both batches. Which fitted model is best changes from
  batch to batch (logistic on the first, the forest on the second): with 17 spots rated 4-5 in
  all, the data can't pick one. The weight-first rules sit at or near chance on the pooled 74.
- In the new batch v3 logistic scored 0.81: lower than its 0.96 on the first, still above the
  order. It was not changed after the first batch, so the drop is the honest variation.

**Drift (30 blind re-rates of his first 100 spots, all from 16 Nov):** average 2.77 then, 2.17
now (Wilcoxon p = 0.013); 10 rated 4-5 then, 5 now, and only 3 spots 4-5 both times; same
answer 27%, within one point 70%; rank correlation 0.45 (p = 0.013). His taste has moved, mostly
towards pickier, and his ordering is only moderately stable. **Confounded:** the first answers
were given with the engine names visible, the re-rates with them hidden, so hiding the names and
drift can't be separated here. The judges' panel is not part of it: at the first answers it was
already collapsed and labelled to open after answering, so both times he answered without seeing Sonnet's verdict.

**Parakeet, blind:** only 6 Parakeet-only spots came up, rated 4-5 in 0 of 6 against 1.0
expected from their data sets. Too few to tell a label effect from a real one.

**Next:** use a fitted model rather than a weight-first rule; with no clear winner, an average
of the fitted models is the steady choice. Give the 16 Nov ratings less weight, or replace the
30 re-rated ones with their re-rates.

## The ensemble, 20 Nov

Decided with Noah: the site's weight-first order is replaced by an **average of the four fitted
models** that beat it on the random spots. [card-model-ensemble.md](card-model-ensemble.md),
`tools/card_scores.py`; the scores the site reads: `card-scores.csv`.

- **What it is.** v2 gradient boosting (v2's inputs), v3 logistic, v3 random forest and v3
  gradient boosting, configured as in `card_model_v3.py`. Each scores every spot; each model's
  scores become percentile ranks within the spot's data set; the ensemble is the mean of the four.
  Ranks rather than chances, so no model's scale outweighs the others.
- **Training data: everything.** All 525 spots rated 1-5 (179 at 4-5), the 74 random held-out
  spots included. The 30 blind re-rates replace the first answers (9 of them crossed the 4-5 line).
  Answers given on 16 Nov (UTC; his first sessions) count half, 253 spots; every later answer and
  every re-rate counts in full. Five seeds averaged for the forest and the boosting.
- **`card-scores.csv`:** 1,323 candidate spots (Supreme Court 334, EdAcc 142, CORAAL 847: the pool
  the random batches were drawn from, rated or not, which holds the 58 spots matched to the 76
  cards on the site now). Columns: spot, corpus, cases, v2_boosting, v3_logistic, v3_forest,
  v3_boosting, ensemble, ensemble_rank (1 = best in its data set). About 90 KB.

Cross-validation (5 folds by recording, 20 repeats, same data and weights; the ensemble's ranks
computed inside each fold's held-out part), AUC within data set:

| Ranking | All rated (525) | Card spots (145) | Random draws (112, weighted) |
|---|---|---|---|
| The site's order | 0.62 | 0.51 | 0.39 |
| v2 gradient boosting | 0.65 | 0.67 | 0.61 |
| v3 logistic | 0.71 | 0.65 | 0.63 |
| v3 random forest | 0.69 | 0.70 | 0.63 |
| v3 gradient boosting | 0.64 | 0.67 | 0.68 |
| **Ensemble** | **0.70** | **0.70** | **0.66** |

On the 74 random held-out spots, fitted on the other 451: ensemble 0.80 (interval 0.58 to 0.93),
the order 0.47, members 0.66 to 0.94. **Not a clean test:** these spots had been looked at, and
the ensemble was chosen because of how its members did on them.

- **The ensemble is never the best, never the worst.** On all rated spots it beats three members
  in every repeat (by 0.01 to 0.06) and trails v3 logistic in 19 of 20 (by 0.01); on the card spots
  it ties the forest; on the random draws it trails v3 gradient boosting. That is the trade asked
  for: no bet on one model that the two batches could not pick.
- **It beats the order everywhere,** most of all where it matters, the random draws (0.66 against
  0.39).
- **The members disagree more than expected** on the candidates (rank correlation 0.55 to 0.88), so
  the ensemble's list is not any one member's.
- **What it puts first:** spots where two or more engines erred, mostly negations (can / can't,
  didn't / did). In the top tenth of each data set the average count of engines that erred is 2.3
  to 3.5, against 1.2 to 1.7 for the rest. In EdAcc and CORAAL it lifts spots Sonnet weighted 1 that
  the order put far down (CORAAL #2 and #3 sit at 602 and 480 in the order).
- **Caveats.** About 525 ratings and 179 at 4-5; the cross-validation spread on the random draws is
  ±0.05. The 0.5 weight is a judgement, not fitted. The pool includes spots marked bug or inaudible;
  the site should keep leaving those out. The 76 cards on the site matched only 58 spots by
  `screen_spots`' rule (data set, recording, engine, within 1 s), so the site should map cards
  through `cases`.
- **Next:** the site reads `card-scores.csv` in place of 100 x weight + severity (a site decision,
  to log in `site-decisions.md`). The fair check is a fresh random batch, rated blind, scored once.
