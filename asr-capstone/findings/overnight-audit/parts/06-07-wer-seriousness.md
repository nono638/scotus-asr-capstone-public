# Items 6 and 7: word error rate against seriousness, and the seriousness figures

Overnight audit, 10-11 December 2026. Script: `tools/audit_overnight_wer_seriousness.py` (processor
only, about three minutes, no GPU used, nothing sent). Tables: `findings/overnight-audit/06-auc.csv`,
`06-auc-by-length.csv`, `06-per-recording.csv`, `07-calibration.csv`, `07-reliability.csv`. Nothing
existing was edited, and the severity model was loaded, never refitted.

## Summary

- **Changes.** "A sentence's own error rate barely predicts how serious its error is: AUC 0.58" is
  an overstatement. The 0.58 comes out again exactly, but it is made by short sentences. Among
  sentences of four or more words the error rate scores 0.75, the same as the count of wrong words,
  and when only sentences of like length are compared the two are level (0.75 and 0.75). The paper
  needs the reworded sentence in section 6.5 below, in four places.
- **Holds.** Every seriousness figure in the paper and on the site's severity page is Sonnet's rating
  on the judged sample, weighted back (kind A). Neither presents the fitted model's estimates as
  ratings. 2.0% serious, 61/29/8, kappa 0.50, 1.1 an hour and 6.0 an hour all come out again.
- **Holds with a changed wording.** "6.0 serious errors an hour" uses a stricter rule (level 3 or 4
  *and* called changed or opposite) than the paper's own definition of serious (level 3 or 4), which
  gives 7.9. On the larger sample these are 5.0 and 7.5. The paper should say which rule, and should
  give the larger sample's figures or say it has not.
- **The "0.64 to 0.92 per recording" is not an AUC and not a rating.** It is a rank correlation
  between a recording's error rate and the *model's* estimate of serious errors an hour (kind B). It
  is not in the paper; keep it out, or label it.
- **The model, on 12,885 sentences it has never seen:** it ranks well (AUC 0.89, as claimed) but
  overstates the serious share: 2.37% against Sonnet's 1.88% (0.49 points too high, range 0.26 to
  0.74). It gives 9.5 serious errors an hour where Sonnet's ratings give 7.5. The model-based figures
  in the README and the technical record (2.9 to 4.2, 17.3 to 21.5 and so on) run about a quarter high
  outside the Supreme Court.
- **Stale or weak, to fix or flag:** "none of the 24 pairs of engines separates" (4 of 24 do on the
  larger sample); Figure 3's Jeffreys middle values (all 16 sit above the larger sample's shares, on
  average 3.7% against 2.1%, not "a little above"); Nemotron's figures rest on its 5 December
  transcripts, which the paper says only in passing and the site not at all.

Terms used below. **AUC** (area under the curve): take one serious sentence and one that is not, at
random; the AUC is the chance that the serious one has the higher score. 0.5 is a coin toss.
**Weighted**: the judged sample over-draws rare kinds of sentence on purpose, so each sentence carries
a weight (how many error sentences it stands for: pool / number drawn) and a weighted figure describes
all error sentences, not the sample. **First draw**: the 3,008 sentences judged on 5 December.
**Second draw**: 12,885 more, judged on 10 December. **Kind A**: Sonnet's ratings on the judged sample,
weighted up. **Kind B**: a fitted model's estimates for sentences nobody judged. **Kind C**: a count
made by a rule.

---

# ITEM 6. Word error rate and seriousness

## 6.1 "The word error rate picks serious sentences out from the rest at 0.58"

1. **Where claimed.**
   - `final-paper/paper.md` 432-434: "a sentence's own error rate is a poor sign of how serious its
     error is. Measured as the area under the curve (AUC) ... the word error rate picks serious
     sentences out from the rest at 0.58." Also the abstract, 26-27 ("A sentence's own error rate
     barely predicts how serious its error is") and the discussion, 531-532 ("a sentence's error rate
     barely predicts whether its error matters").
   - `final-paper/paper-claude.md` 421-423, 24-25, 520-521: the same words.
   - `technical-record-internal.md` 6.4 (line 1095-1096): "A sentence's own WER separates serious
     sentences from the rest at only AUC 0.58 (CER 0.58)". Section 9, critique 9 (line 1992-1993):
     "a sentence's WER separates serious sentences at AUC 0.58".
   - `findings/severity/README.md` 266 and 277; `hypothesis-tests.md` 1895-1896 (plan 4's result).
   - Not on the site.
2. **What was counted.**
   - *Unit*: one sentence of the reference as one engine wrote it.
   - *Predictor*: the sentence's own word error rate: (words swapped + missing + added) / reference
     words, from the line-up (`n_sub`, `n_del`, `n_ins`, `ref_words` in the 5 December sentence
     tables). A sentence the engine left out wholly is set to 1.0
     (`tools/severity_checks.py`, `baselines()`, line 140).
   - *Label*: Sonnet 5.5's level 3 or 4 (not the site's stricter rule), one reading, a minute of
     context. A language model's rating, not a count.
   - *Weighted*: yes, by the sampling weights (`sv.weighted_auc`, sklearn's `roc_auc_score` with
     `sample_weight`). The range is from resampling whole recordings.
3. **Denominator.** The first draw: 3,008 judged sentences, 175 of them serious. A stratified random
   sample (seed 1201; 4 data sets x 4 engines x 2 halves, four groups in each) of the 987,291
   sentences that have at least one error. Sentences with no error are not in it.
4. **Code backs it.** `python tools/severity_checks.py baselines` writes
   `findings/severity/baselines-auc.csv` (0.5803, 0.5213 to 0.6336). I did not rerun it (it would
   overwrite the file); my script recomputes from the tables. **Matches**: 0.580 (0.526 to 0.632 with
   my 400 resamples).

   | Sample | Weighted | Unweighted |
   |---|---|---|
   | First draw (3,008; 175 serious) | **0.580** | 0.520 |
   | Second draw (12,885; 758 serious), fresh | 0.603 (0.57 to 0.63) | 0.516 |
   | Both draws (15,893; 933 serious) | 0.598 (0.57 to 0.63) | 0.517 |
   | Both draws, the site's rule as the label (731) | 0.564 (0.53 to 0.60) | 0.483 |

   The weighted figure is the right one to report (the unweighted one describes the sample's mix,
   which is built to over-draw odd sentences). The paper does report the weighted one, without saying so.
5. **Verdict: the number holds; the sentence built on it changes.** See 6.4 and 6.5.

## 6.2 "The plain count of wrong words does better (0.79)"

1. **Where claimed.** `paper.md` 435-436, `paper-claude.md` 424-425; technical record 6.4 (line 1096);
   README 268, 282; `hypothesis-tests.md` 1896.
2. **What it is.** The brief asked whether 0.79 is the number of wrong words or the sentence's
   length. **It is the number of wrong words**: `n_sub + n_del + n_ins` for the sentence
   (`severity_checks.py` line 143). Same unit, same label (Sonnet level 3 or 4), same sample, weighted.
   Sentence length on its own scores 0.61 on the first draw (0.58 on both).
3. **Denominator.** As 6.1.
4. **Code backs it.** `baselines-auc.csv`: 0.794 (0.719 to 0.852). **Matches**: mine 0.794.

   | Sample | Weighted | Unweighted |
   |---|---|---|
   | First draw | **0.794** | 0.687 |
   | Second draw, fresh | 0.765 (0.73 to 0.80) | 0.693 |
   | Both draws | 0.771 (0.74 to 0.80) | 0.692 |
   | Both draws, the site's rule | 0.738 | 0.664 |

5. **Verdict: holds** as a number (0.79 on the first draw; 0.77 on the larger sample, which is the
   better figure now). Its meaning changes: see 6.4. The gap between 0.58 and 0.79 is not "a count
   beats a rate"; it is sentence length.

## 6.3 "Per recording, 0.64 to 0.92"

1. **Where claimed.** `findings/severity/README.md` 89-92: "per recording, word error rate's rank
   correlation with serious errors per hour is 0.64 to 0.92 (lowest on the Supreme Court)".
   Technical record 6.4 (line 1093-1094), the same. **Not in either paper draft and not on the site.**
2. **What it is.** Not an AUC. A **Spearman rank correlation**, worked out inside each engine and
   data set (16 figures; 76 to 271 recordings each), between a recording's word error rate and its
   serious errors per hour. And the serious errors per hour are **the fitted model's** (kind B): the
   sum of the frozen model's chance of level 3 or 4 over every error sentence in the recording, divided
   by the hours (`tools/severity.py`, `summary()`, lines 1100-1105, reading `profile-by-recording.csv`).
   No judge rated these sentences. Not weighted (each recording counts once).
3. **Denominator.** Every recording (730) and every error sentence, by the model.
4. **Code backs it.** `findings/severity/against-wer-correlation.csv`. **Matches**: mine 0.643
   (Whisper, Supreme Court) to 0.918 (Nemotron, Earnings-22), from `by-recording.csv`.
5. **Why it cannot be set beside the 0.58.** It answers a different question (do recordings with a
   high error rate hold more serious errors an hour?) and the answer is half built in:
   - More errors mean more error sentences, and each error sentence adds a little to the model's
     total. A recording's error rate has a rank correlation of 0.48 to 0.88 with its plain count of
     error sentences an hour (`06-per-recording.csv`).
   - The model's inputs include the numbers of wrong words, so its output rises with the error rate
     by construction. With the volume taken out (the model's serious *share* of a recording's error
     sentences) the correlation is 0.31 to 0.88.
   - With Sonnet's own ratings in place of the model's (weighted, both draws) it is -0.09 to 0.48.
     That is not a fair test either: a recording and engine has 4 to 13 judged sentences, so the
     figure is mostly noise. **Could not check** the 0.64 to 0.92 against ratings.
6. **Verdict: keep it out of the paper.** If it is used, the wording is: "By the severity model's
   estimates (not the judge's ratings), a recording's error rate and its serious errors an hour have a
   rank correlation of 0.64 to 0.92; much of that is that more errors mean more of every kind."

## 6.4 The sentence-length effect

A sentence's error rate is errors over reference words, so one wrong word in a three-word sentence is
a rate of 0.33, and a short sentence left out wholly ("Okay.", "Mm-hm.") is a rate of 1.0. Sonnet
rates almost all of those 0. That alone pulls the rate's AUC down.

**(i) The count in place of the rate.** 0.58 becomes 0.79 (first draw), 0.60 becomes 0.77 (both draws).

**(ii) Holding length equal** (both draws, weighted; `06-auc-by-length.csv`):

| Reference words | Share of error sentences | Serious share | Left out wholly | AUC, error rate | AUC, count of wrong words |
|---|---|---|---|---|---|
| 1 to 3 | 26% | 0.4% (45 judged serious) | 60% | 0.44 | 0.57 |
| 4 to 7 | 19% | 2.3% | 8% | 0.69 | 0.70 |
| 8 to 15 | 23% | 2.9% | 1% | 0.80 | 0.78 |
| 16 to 30 | 19% | 2.6% | 0% | 0.81 | 0.80 |
| 31 or more | 13% | 1.5% | 0% | 0.79 | 0.79 |
| **Pairs within the same bin only** | | | | **0.75** | **0.75** |

| Which sentences (weighted AUC, serious from the rest) | Error rate | Count of wrong words | Length alone |
|---|---|---|---|
| All, first draw | 0.58 | 0.79 | 0.61 |
| All, both draws | 0.60 | 0.77 | 0.58 |
| Not left out wholly, first draw (the README's 0.69 and 0.78) | 0.69 | 0.78 | 0.53 |
| Four or more reference words, both draws | **0.75** | **0.76** | 0.46 |
| Four or more words and not left out wholly, both draws | 0.76 | 0.76 | 0.45 |
| Four or more words, first draw | 0.75 | 0.77 | 0.48 |

A small logistic regression, scored on recordings it was not fitted on (both draws, weighted): length
alone 0.57; length and the error rate 0.68; length, the rate and "left out wholly" 0.73; length and
the count 0.77; the count and "left out wholly" 0.79.

What this shows:

- **Once sentences of like length are compared, the error rate and the count of wrong words are the
  same predictor** (0.75 each). The whole of the 0.58-against-0.79 gap is short sentences.
- **Among sentences of four or more words, the error rate is a fair predictor, not a poor one.** The
  serious share climbs steadily with it (both draws, four or more words): 0.6% of sentences with a
  rate up to 0.1, 1.5% from 0.1 to 0.2, 4.2% from 0.2 to 0.4, and 7.9% above 0.4. That is a
  fourteen-fold rise.
- **The 0.58 is the right answer to one narrow question** (rank every error sentence, short ones and
  left-out ones included, by its own rate) and the paper states it as if it were the general one.
- By count: sentences with one wrong word are 53% of error sentences and 0.5% of them are serious;
  sentences with four or more wrong words are 14% and 6.7% are serious (8.8% on the first draw). Half
  of all serious sentences have four or more wrong words; 14% have exactly one.
- **None of these scores tells a serious sentence from a level-2 one.** On the larger sample the rate
  scores 0.51 and the count 0.58 at that (first draw 0.48 and 0.62). The paper's "the best score is
  0.63" is MiniCheck's on the first draw; I did not rescore MiniCheck on the second draw.

**What limits every figure here.** The sample holds only sentences with at least one error. So none of
these AUCs says whether the error rate finds the sentences that have a serious error among *all*
sentences (it trivially does better there: a sentence with a rate of zero has no error at all, and 57%
of sentences have none). They say only how well it sorts error sentences among themselves. The label
is one language model's reading, which agrees with Noah at kappa 0.50 and with itself on 88% of
second readings. And a "serious" sentence is rated as a whole, so a sentence with more wrong words has
more chances to hold one that matters: the count's 0.77 is partly that arithmetic.

## 6.5 Verdict on "word error rate barely predicts seriousness", and the wording to use

**It is an overstatement, and one the paper's own second half-sentence already hints at** ("A short
sentence with one wrong word, or one left out wholly, has a high rate and is mostly harmless").
What the data supports is narrower and still useful:

> Second, a sentence's own error rate is a blunt sign of how serious its error is. Measured as the
> area under the curve (AUC), where 0.5 is a coin toss and 1 is perfect, it picks serious sentences
> out from the other error sentences at 0.58 (0.60 on the larger sample). Most of that weakness is
> short sentences: a one- to three-word sentence with a word wrong or left out has a high rate and is
> almost never serious. Among sentences of four or more words the rate scores 0.75, no better and no
> worse than the plain count of wrong words (0.76; 0.77 over all sentences). So more wrong words do
> mean a greater chance of a serious error, but weakly: half of the serious sentences have fewer than
> four wrong words, and no score here tells a serious error from a level-2 one (best 0.63). These
> figures compare sentences that have an error with each other; they say nothing about sentences
> with none.

For the abstract (`paper.md` 26-27) and the discussion (531-532), replace "barely predicts" with:

> A sentence's own error rate is only a rough guide to how serious its error is.

`paper.md` section 3.3's heading, "The error rate does not pick out the serious errors", can stand
for the engine-level finding, but its "second" leg should be the paragraph above.

---

# ITEM 7. Seriousness: ratings, model estimates and rule counts

## 7.1 Every seriousness figure, sorted

**Kind A: Sonnet's ratings on the judged sample, weighted up to all error sentences.**

| Figure | Where | Source file | Recomputed |
|---|---|---|---|
| 61% / 29% / 8% / 2.0% (1.4 to 2.6) | `paper.md` 384-385; `paper-claude.md` 373-374; site severity page headline; technical record 6.4 table | `judged-profile.csv` | Matches: 60.7 / 29.0 / 8.3 / 2.00 (1.5 to 2.6) |
| By data set 1.3 / 2.1 / 1.8 / 3.5% | `paper.md` 386-388; technical record 6.4 | `judged-profile.csv` | Matches: 1.27 / 2.09 / 1.75 / 3.50 |
| "about 6.0 serious errors an hour (4.2 to 8.1)" | `paper.md` 405; site severity page ("about 6 in an hour"); technical record 6.4, 6.8 | `judged-per-hour.csv`, the site's-rule column | Matches: 5.96. See 7.5 |
| Level 4: 91% a negation; level 3: 28 / 22 / 32% | `paper.md` 395-397 | `levels.csv` | Matches: 90.7; 27.9 / 21.6 / 31.8. The "negation", "number" and "name" flags are Python rules laid over Sonnet's levels |
| 81% of wrong words in level 0-1 sentences, 5% in serious | `paper.md` 397-398 | `levels.csv` | Matches: 80.6 and 5.1 |
| 68 of 74 lost one-word answers rated 0 | `paper.md` 400-402 | `levels.csv` | Not recomputed (unweighted count; another item) |
| "5 to 17 serious sentences" per engine and data set; "none of the 24 pairs separates" | `paper.md` 421-423 | `small-sample-stats.txt` | Counts match (5 to 17). **Stale**: see 7.6 |
| Figure 3, Jeffreys intervals | `paper.md` 423-430 | `small-sample-serious.csv` | See 7.6 |
| AUCs 0.58, 0.79, 0.89, 0.63 | `paper.md` 432-438 | `baselines-auc.csv` | Item 6 |
| Weighted error rate: 21% (19 to 23), 18% and 26% | `paper.md` 440-444 | `weighted-error-rate.csv`, the "Sonnet, the judged sample" rows | Not recomputed here; they are kind A. The same file's per-engine rows are kind B and the paper does not use them |
| Qwen 2.9% against Sonnet 1.7% | `paper.md` 513-514 | `check-confirm.csv` | Kind A, the confirm half only (1,504). Sonnet 1.67% matches |
| Kappa 0.50, 79%, 24 / 7 / 5 | `paper.md` 519-521 | `noah-vs-judges.csv` | Matches. See 7.7 |
| Serious 2.0% to 1.9% without 13 sentences | `paper.md` 572-574 | technical record 8.2 | Not recomputed |
| The larger sample: 1.90% (1.65 to 2.16); 7.5 and 5.0 an hour | README; technical record 6.4; `hypothesis-tests.md`. **Not in the paper, not on the site** | `judged-profile-v2.csv`, `judged-per-hour-v2.csv` | Matches: 1.90% (1.65 to 2.17); 7.49; 5.05 |

**Kind B: the fitted model's estimates for sentences nobody judged.**

| Figure | Where | Labelled as the model's? |
|---|---|---|
| "Measure 2, serious errors per hour, by the model": Supreme Court 2.9 to 4.2; EdAcc 6.5 to 8.4; Earnings-22 10.5 to 12.8; CORAAL 17.3 to 21.5 | README 62-66; technical record 6.4 (1086-1087), 6.8 (line 1351, "Serious by the frozen model") | Yes |
| "By the model Qwen3 is lowest on all four data sets" | README 64; prediction 1 at README 421 | Yes, and corrected on 7 Dec |
| "What carries the severity": a negation is 2 to 4% of error sentences and 10 to 35% of the serious ones; a number is a third of the serious ones on Earnings-22 | README 84-87 ("the model's shares") | Yes in the README |
| Rank correlation 0.64 to 0.92; "recordings within 0.2 points ... differ two to ten times in serious errors per hour" | README 89-92; technical record 6.4 (1093-1095) | **No.** Neither place says these are the model's. See 6.3 and the corrections |
| The worst-to-best gap, wider on serious errors than on error rate (prediction 2) | README 425-427 | Says "by the model" only by context |
| Per-engine weighted error rates (15 to 23% and so on) | README 311-313 | Yes |

**Kind C: a rule's count** (with a judge confirming, where said).

| Figure | Where | What it is |
|---|---|---|
| Measure 1, changed sentences per 100 | README; technical record 6.4. Not in the paper | A Python rule on every sentence: left out, or embedding distance over 0.0917, or a negation plus an NLI model's contradiction. No judge |
| "1.1 an hour among the cases the searches found" | `paper.md` 406; site home page ("at least once an hour"); `judged-per-hour.csv` | Rules find the cases; Sonnet then rates each; the count is of those Sonnet calls changed or opposite and rates 3 or 4, over every engine-hour. A full count, not a sample, and a floor |
| Reversals 126 / 92 / 87 / 81 | `paper.md` 413-415 | Rule-found cases Sonnet called "opposite" (another agent's item) |
| 38,937 searched-for cases | `paper.md` 297 | Rule counts (another agent's item) |

**Is any B presented as A?**

- **In the paper drafts: no.** Neither draft uses a model-based severity figure. The only "logistic
  regression" in the paper (`paper.md` 485) is the word-level model of where errors happen, which is
  not about severity.
- **On the site's severity page: no.** `tools/severity_page.py` reads only `judged-profile.csv` and
  `judged-per-hour.csv`. No site tool reads `profile-by-engine.csv`, `by-recording.csv` or
  `factors.csv`.
- **In the README and the technical record: one place.** The "Against WER" paragraph (README 89-92,
  technical record 1093-1095) gives the per-recording correlation and the "two to ten times" without
  saying they are the model's estimates. The sentences straight after it (the 0.58 and 0.79) are
  Sonnet's ratings, so a reader takes all of it as ratings.
- **One place where a figure's middle value is neither A nor B:** Figure 3 and the technical record's
  per-engine table use Jeffreys medians. See 7.6.
- **A wording point, not a mix-up:** `paper.md` 404-407 sets a kind A rate (6.0) against a kind C
  count (1.1). It says so ("by the random sample" against "the cases the searches found"). One is
  sentences and the other is searched-for spots, as the README notes. Fine as worded.

The other tools the brief names are not severity models: `tools/error_model.py` is the word-level
logistic regression for hypothesis 2 (is this word wrong?); `tools/card_model.py` and
`card_model_v3.py` rank the site's clip cards from Noah's 1-to-5 ratings of spots;
`tools/models_page.py` lays out the engines' fact sheets. None gives a seriousness figure.

## 7.2 The severity model: inputs, label, sample, method, checks

One model exists: `findings/severity/model.joblib`, made by `tools/severity.py fit`, frozen on 5 Dec
2026 at 00:39 (`chosen.json`; commit 767213d). My script loads it through `sv.frozen()`, which checks
it against the stored hash. It passed.

- **Inputs (24)**, per error sentence, none needing a judge (`FACTORS`, `factors()`, line 746-780):
  embedding distance of the sentence (set to 1.0 if the engine wrote nothing); embedding distance of
  the passage; a negation word on one side only; an NLI model's chance of a contradiction; a number
  on one side only; a name differs; words swapped, missing, added; content words swapped, missing,
  added; the sentence's length in reference words; the engine wrote nothing; under half the words
  written; a sentence of 1 to 3 words; four flags for what the rule-based searches found in the
  sentence's time span (invented words, a silent skip, a dialect edit, a breakdown); four flags for
  the data set. **Not the engine's name.**
- **Label**: Sonnet 5.5's level, 0 to 4, five classes (one reading, a minute of context).
- **Training sample**: the explore half of the first draw, 1,504 sentences (87 serious, 13 at level
  4), weighted by the sampling weights scaled to average 1. The 16,713 searched-for cases were tried
  as extra training rows and rejected (worse log loss, serious share too high).
- **Method**: multinomial logistic regression, scikit-learn defaults with C = 1.0, inputs
  standardised. The other candidates were C = 0.1 and decision trees of depth 3 and 4.
- **How it was chosen**: 5-fold cross-validation **grouped by recording** (each recording, with all
  its engines' sentences, falls in one fold; folds dealt by a seeded shuffle of the recordings), on
  the explore half only, by weighted log loss (`cv.csv`: 0.752 against 0.939 for giving every
  sentence the same profile).
- **How it was checked**: once, on the first draw's confirm half (1,504 sentences from *other*
  recordings; the halves split recordings, `findings/human-value/halves.csv`). `check-confirm.csv`:
  within one level 96% (always guessing 0 gets 89%), serious-or-not AUC 0.90 (0.85 to 0.94), serious
  share 2.2% against Sonnet's 1.7%. **Matches** (mine: 0.961, 0.896, 2.17% against 1.67%).
- **What the checks did not cover**: the ranges on the model's per-engine and per-hour figures come
  from resampling recordings and leave out the model's own error (the README says so).

## 7.3 Calibration: the model's share against Sonnet's

`07-calibration.csv` has, for five samples (the explore half it was trained on; the confirm half; the
first draw whole; the second draw; both), every engine and data set (16 cells), each data set and all
data, and each level 0 to 4 and "serious": Sonnet's weighted share with its range, the model's share
on the same sentences, the difference with its range (resampling recordings, 400 times), and the
model's share on every error sentence (from `profile-by-engine.csv`). Second-draw weights are pool /
number judged in that draw.

**All data, level by level (shares in %; "clear" = the difference's range excludes zero):**

| Level | Explore half (trained on): Sonnet / model | Confirm half: Sonnet / model | **Second draw, fresh: Sonnet / model** | Difference on the fresh draw |
|---|---|---|---|---|
| 0 | 61.4 / 61.4 | 60.1 / 60.5 | 60.5 / 60.1 | -0.4 |
| 1 | 29.2 / 29.2 | 28.9 / 30.5 | 28.6 / 30.3 | **+1.7, clear** |
| 2 | 7.1 / 7.1 | 9.4 / 6.9 | 9.1 / 7.2 | **-1.9, clear** |
| 3 | 2.21 / 2.21 | 1.49 / 2.01 | 1.73 / 2.22 | **+0.49, clear** |
| 4 | 0.12 / 0.13 | 0.17 / 0.16 | 0.15 / 0.15 | 0.00 |
| Serious | 2.34 / 2.34 | 1.67 / 2.17 | **1.88 / 2.37** | **+0.49 (0.26 to 0.74), clear** |

- On its training half the model matches to the second decimal, as a logistic regression must. That
  column says nothing about how good it is.
- **On sentences it has never seen, the model puts too few at level 2 and too many at levels 1 and
  3.** Its serious share is 2.37% where Sonnet's is 1.88%: about a quarter too high. The confirm half
  showed the same lean (2.2 against 1.7) but could not settle it; the second draw does.
- Part of the reason: the model learned from a half where 2.34% were serious, and the larger sample
  says the true figure is about 1.9%. The training half ran high by chance.

**Serious share per data set, second draw (fresh):**

| Data set | Sonnet | Model | Difference |
|---|---|---|---|
| Supreme Court | 1.37 (1.02 to 1.78) | 1.38 | +0.01 |
| CORAAL | 1.93 (1.52 to 2.41) | 2.62 | **+0.69 (0.28 to 1.07)** |
| EdAcc | 1.96 (1.56 to 2.49) | 2.14 | +0.18 |
| Earnings-22 | 2.89 (2.32 to 3.49) | 3.95 | **+1.06 (0.47 to 1.62)** |

**Serious share per engine and data set, second draw (fresh), %:**

| Data set | Engine | Judged | Serious judged | Sonnet (range) | Model | Model minus Sonnet |
|---|---|---|---|---|---|---|
| Supreme Court | Qwen3 | 812 | 32 | 1.63 (0.73 to 2.65) | 1.26 | -0.37 |
| | Whisper | 811 | 28 | 0.45 (0.26 to 0.65) | 1.03 | **+0.58, clear** |
| | Parakeet | 812 | 50 | 1.63 (1.11 to 2.34) | 1.39 | -0.24 |
| | Nemotron | 781 | 36 | 1.84 (1.03 to 2.83) | 1.86 | +0.02 |
| CORAAL | Qwen3 | 810 | 72 | 1.76 (1.16 to 2.56) | 2.40 | +0.64 |
| | Whisper | 807 | 54 | 1.90 (1.15 to 2.80) | 2.58 | +0.67 |
| | Parakeet | 809 | 58 | 2.28 (1.45 to 3.26) | 2.76 | +0.48 |
| | Nemotron | 803 | 44 | 1.76 (1.10 to 2.64) | 2.74 | **+0.97, clear** |
| EdAcc | Qwen3 | 812 | 42 | 1.40 (0.81 to 2.09) | 1.72 | +0.32 |
| | Whisper | 810 | 51 | 1.57 (0.88 to 2.47) | 2.25 | +0.68 |
| | Parakeet | 812 | 49 | 2.76 (1.85 to 4.02) | 2.38 | -0.38 |
| | Nemotron | 803 | 42 | 2.06 (1.41 to 2.94) | 2.17 | +0.11 |
| Earnings-22 | Qwen3 | 812 | 53 | 3.22 (2.19 to 4.52) | 3.53 | +0.31 |
| | Whisper | 812 | 46 | 2.50 (1.67 to 3.48) | 3.81 | **+1.31, clear** |
| | Parakeet | 812 | 59 | 3.61 (2.56 to 4.87) | 4.50 | +0.90 |
| | Nemotron | 767 | 42 | 2.22 (1.36 to 3.43) | 3.94 | **+1.72, clear** |

- The model is above Sonnet in 13 of 16 cells; inside Sonnet's range in 12; clearly off in 4. Mean
  gap 0.61 points on shares of about 2. Across the 16 cells the two correlate at 0.82: the model does
  follow which cells are worse, mostly because it knows the data set.
- **The model misses what is particular to an engine.** Whisper on the Supreme Court is the clearest
  engine finding in the larger sample (0.45%, well under the others); the model gives it 1.03%, close
  to the rest. The README's own line holds: "the model evens the engines out". It has no engine input.
- The other levels per cell: level 2 is clearly off in 8 of 16 cells (mean 1.05 points too low);
  level 1 in 4; level 0 in 2; level 4 in 2 (tiny shares).
- **First draw, as used.** On the first draw whole (half of it training data) the model is inside
  Sonnet's range in 13 of 16 cells, as the README says, and above in three: Qwen3 on the Supreme
  Court, Parakeet on EdAcc, Nemotron on Earnings-22. Those three are right in the README. But two of
  the three first-draw "judged" shares the model was faulted against were themselves chance lows:
  Qwen3 on the Supreme Court was 0.33% and is 1.39% on 1,000 sentences (model 1.29%); Parakeet on EdAcc
  was 0.88% and is 2.41% (model 2.33%). Only Nemotron on Earnings-22 is a lasting miss.

**Sentence by sentence, on the fresh draw:** serious-or-not AUC 0.891 weighted (0.874 unweighted),
so the README's 0.90 holds up. Within one level 96.4%, same level 68.1%, log loss 0.762 (0.780 on
the confirm half). The model's likeliest level is 3 or 4 for only 247 of 12,885 sentences; 78 of
those are among the 758 Sonnet rated serious. So it ranks sentences well and names almost none: it is
a way to estimate a profile, never a verdict on a sentence. The README says this too.

**Reliability on the fresh draw** (`07-reliability.csv`): where the model gives a chance of 5 to 10%,
Sonnet's share is 5.8% (model's mean 7.0%); 10 to 20%, 10.7% (14.0%); 20 to 40%, 25.0% (27.4%); over
40%, 34.5% (57.4%). It is too sure at the top and slightly too high all the way up. At the bottom it
is slightly too low: under 0.5%, Sonnet finds 0.26% serious against the model's 0.16%.

## 7.4 What that means for the model-based figures (kind B)

- By the model, on every error sentence: 2.42% serious, **9.5 an hour** for each engine. By Sonnet's
  ratings on both draws: 1.90%, **7.5 an hour**. The model's rate is 27% higher.
- Per data set, model against Sonnet (both draws), serious errors an hour: Supreme Court 3.6 against
  3.5; EdAcc 7.9 against 7.0; Earnings-22 11.7 against 8.3; CORAAL 19.7 against 14.7.
- So the README's and the technical record's "by the model" ranges (2.9 to 4.2; 6.5 to 8.4; 10.5 to
  12.8; 17.3 to 21.5) are about right on the Supreme Court and about 13%, 40% and 34% high on the
  other three (EdAcc, Earnings-22, CORAAL). They are labelled as the model's, but nothing beside them says they run high.
- "What carries the severity" (negation 10 to 35% of serious sentences, a number a third on
  Earnings-22) is the model's, and the model's inputs include those same flags. On Sonnet's ratings
  (both draws) a negation differs in 29% of level-3 and 88% of level-4 sentences and a number in 19%
  of level-3. If the paper wants this, it should quote the judged figures, not `factors.csv`.
- **Verdict on kind B: keep every model figure out of the paper**, as both drafts now do. With
  15,893 rated sentences the ratings answer every question the model was built to answer, except
  per-recording figures, where the model is the only source and is not checked.

## 7.5 "1.10 serious errors an hour" against 7.5 and 5.0

Four different things have been called "serious errors an hour":

| Figure | Kind | What it counts | Sample | Now |
|---|---|---|---|---|
| **1.10** (site home page "at least once an hour"; `paper.md` 406 "1.1") | C, judge-confirmed | Rule-found cases that Sonnet calls changed or opposite and rates 3 or 4, per engine-hour | Every searched-for case, all 2,506 engine-hours | 2,747 cases today = **1.096**. The 7 Dec file says 1.1026 |
| **6.0** (4.2 to 8.1) (`paper.md` 405; site severity page "about 6") | A | Error sentences Sonnet rates 3 or 4 **and** calls changed or opposite ("the site's rule"), per engine-hour | First draw | Matches (5.96) |
| **5.0** (4.3 to 5.9) | A | The same rule | Both draws | Matches (5.05). Not in the paper or on the site |
| **7.9** (5.7 to 10.3) and **7.5** (6.5 to 8.5) | A | Error sentences Sonnet rates 3 or 4, whatever it calls them (garbled ones included) | First draw; both draws | Match (7.87, 7.49) |
| 9.5 | B | The model's | Every error sentence | In no paper sentence |

Each A rate is the weighted share times 393.99 error sentences per engine-hour (987,291 error
sentences over 2,506.2 engine-hours; mine 393.95, the hours rounded). "For each engine" means the
average over the four engines, not a figure per engine.

- **1.10 is not stale.** Recounted from today's `site/data/stat-serious-hour-*.csv` it is 1.096
  (Supreme Court 0.46, CORAAL 2.30, EdAcc 1.55, Earnings-22 0.99). The 7 December file has EdAcc at
  1.54 and Earnings-22 at 1.02; the differences come from rebuilds since (the Nemotron repair among
  them). To one decimal the paper's 1.1 and the technical record's 0.46 / 2.3 / 1.5 / 1.0 still hold.
- **6.0 holds for the first draw, and is the stricter rule.** The paper defines serious as "levels 3
  and 4" (`paper.md` 289) and then quotes a per-hour figure that also demands the label changed or
  opposite. By the paper's own definition the first-draw figure is 7.9. The stricter rule is the
  right one to set against the 1.1 (like for like), so keep it and say so.
- **"About a fifth" holds.** 1.10 / 5.96 = 18%; on the larger sample 1.096 / 5.05 = 22%.
- **Which to print.** The larger sample is five times bigger and its plan was written first. The paper
  still quotes only the first draw. That is defensible (the site shows the first draw, and all the
  follow-up checks were on it), but the paper should say the larger sample exists and agrees.
  Suggested wording for `paper.md` 404-407:

  > Second, the searches of section 2.4 find only about a fifth of the serious errors. Counting, as
  > the searches do, only errors the judge rates 3 or 4 and also calls a change or reversal of
  > meaning, the random sample gives about 6.0 an hour of audio for each engine (4.2 to 8.1; 5.0, 4.3
  > to 5.9, on the larger sample of 15,893 sentences), against 1.1 an hour among the cases the
  > searches found. Counting every sentence rated 3 or 4, it is 7.5 an hour (6.5 to 8.5).

  And at `paper.md` 384-386, after "2.0% serious (1.4 to 2.6%)", add: "A second draw of 12,885
  sentences, judged on 10 December, gives 1.9% (1.65 to 2.16) for both draws together."

## 7.6 Two engine-level statements the larger sample has overtaken

These are seriousness figures in the paper, so I note them; another agent may hold the engine items.

- **"None of the 24 pairs of engines within a data set separates"** (`paper.md` 421-423, abstract
  25-26 "does not tell us which engine", `paper-claude.md` 24-25 "no pair of engines can be told
  apart on them"). True of the first draw. On both draws 4 of 24 ranges exclude zero
  (`engine-pairs-v2.csv`): Whisper below Parakeet, Nemotron and (narrowly) Qwen3 on the Supreme
  Court; Parakeet above Nemotron on Earnings-22. No correction for 24 looks was made, and it was not
  predicted. Wording the paper can defend: "On the first 3,008 sentences no pair of engines separates.
  On the larger sample 4 of 24 do, where about 1 would by chance; the clearest is that Whisper's
  errors on the Supreme Court are serious less often (0.56% of its error sentences) than the other
  engines' (1.4 to 1.8%). That is a share of each engine's own errors, not yet a rate per hour."
- **Figure 3 and "their middle values run a little above the plain weighted shares"** (`paper.md`
  423-425). The Jeffreys middle values average 3.7% over the 16 cells; the plain weighted shares of
  the same draw average 2.1%, and so do the larger sample's. **All 16 Jeffreys middle values are above
  the larger sample's share for that cell, and 3 of the larger sample's shares fall below the Jeffreys
  lower limit** (Whisper on the Supreme Court 0.56 against a limit of 1.14; Whisper on CORAAL 2.13
  against 2.47; Qwen3 on EdAcc 1.64 against 2.12). The method adds half a sentence to every group, and
  the biggest group (D, 58% of error sentences) has very few serious sentences, so the added half is
  multiplied by a large weight. "A little above" should be "well above (about 3.7% against 2.1% on
  average)", or Figure 3 should be redrawn from `judged-profile-v2.csv` with the resampling ranges.
  The same applies to the technical record's per-engine table and its "12.0 / 17.6 / 17.0 / 12.6
  serious errors per hour" line, which sit about twice as high as the 7.9 the same draw gives by plain
  weighting.

## 7.7 Kappa 0.50 between Sonnet and Noah

1. **Where claimed.** `paper.md` 519 ("kappa 0.50, 0.36 to 0.61"); `paper-claude.md` 508; technical
   record 6.6 (0.495) and 6.4 (line 1162); README 238.
2. **What it is.** Cohen's kappa with quadratic weights on the five levels (a miss by two levels costs
   four times a miss by one), Noah against Sonnet. Range from resampling the 96 sentences 2,000 times.
3. **Denominator.** 96 of the 100 sentences held out for Noah (25 per data set, spread evenly over
   the four sampling groups, from the confirm half, any engine). Not weighted back, so it over-counts
   the rare kinds. Four could not be rated.
4. **Code backs it.** `python tools/severity_checks.py noah` writes `noah-vs-judges.csv` (0.495, 0.361
   to 0.613). Recomputed from `noah-100.csv` and Sonnet's answers, totals only: **matches**, 0.495;
   same level 41.7%; within one 79.2%; serious by Noah 24, by Sonnet 7, both 5.
5. **Verdict: holds.** Two notes. It is 0.495, so "0.50" is a rounding up to the edge of the plan's
   0.5 to 0.75 band; the paper already says that prediction failed, which is the honest reading.
   And on the question the paper leans on (serious or not), agreement is weaker than 0.50 suggests:
   plain kappa on serious-or-not is 0.24 (my figure, not in any file; 5 in common of 26 called
   serious by either). The paper's "I called 24 serious where Sonnet called 7, with 5 in common"
   carries that already.

## 7.8 Nemotron's figures rest on its transcripts from before the repair

- **The pools, weights and denominators** (987,291 error sentences, 393.99 an hour, every stratum's
  pool) come from the sentence tables on `D:/scotus-corpus/experiments/severity/`, dated 4-5
  December. Nemotron's long gaps were repaired on 8 December. The tables were not rebuilt.
  `sample_more()` checks that each pool is the size it was at the first draw, so both draws weight to
  the 5 December population.
- **First draw:** all 752 Nemotron sentences were shown to Sonnet as the 5 December transcripts had
  them. 13 of the 752 were marked as a breakdown by the 5 December searches.
- **Second draw:** the case texts were cut from today's transcripts. 107 drawn sentences no longer
  matched the table and were left out as stale: Nemotron 94, Whisper 8, Parakeet 3, Qwen3 2. The rest
  of each group stands in for them. That is not quite neutral: the stale Nemotron sentences are the
  repaired stretches, which were the long gaps, so the second draw's Nemotron sample leans away from
  them while its weights still count them.
- **How much it matters for the headline: very little.** Without Nemotron the serious share is 1.92%
  on both draws (1.90% with it) and 2.11% on the first (2.00%).
- **Where it matters:** any Nemotron cell (for instance "Parakeet above Nemotron on Earnings-22"), and
  the per-hour rate's 393.99, which would fall a little after the repair because the repaired
  stretches were dense with error sentences. **Could not check** the size: it needs the sentence
  tables rebuilt, which the brief does not allow.
- **Where it is said:** README line 395 and technical record line 1163 ("Nemotron's pools are of its 5
  Dec transcripts"); technical record 1165, an internal note that the published page does not say it.
  `paper.md` 572-574 mentions the holes and the repair but not that the judged Nemotron sentences are
  from before it. The site's severity page says nothing.
- **Wording for the paper's limits:** "The judged sample was drawn from the transcripts as they stood
  on 5 December. Nemotron's were repaired on 8 December; its sentences in the first draw were judged
  as they stood before the repair. Leaving Nemotron out moves the serious share from 1.90% to 1.92%."

## 7.9 The site's severity page

All kind A, first draw, from `judged-profile.csv` and `judged-per-hour.csv`. Nothing on it is a
model's estimate. Three things are behind the findings folder (Noah chose on 10 Dec not to update it):

- "about 6 in an hour of audio for each engine (95% range 4.2 to 8.1)": 5.0 (4.3 to 5.9) on the larger
  sample. "about one serious error in 5" stays 5 (5.05 / 1.10 = 4.6).
- "Each engine has 188 rated sentences in each data set ... so the engines can't be ranked on serious
  errors": about 1,000 now, and 4 of 24 pairs separate.
- No note that Nemotron's sentences are from before the repair.

---

## Corrections to the technical record

1. **6.4, "Against WER" (lines 1093-1095).** Old: "per recording, WER's rank correlation with serious
   errors per hour is 0.64-0.92 (lowest on the Supreme Court); recordings within 0.2 points of WER
   differ two to ten times in serious errors per hour." New: "per recording, WER's Spearman rank
   correlation with **the frozen model's estimate** of serious errors per hour is 0.64-0.92 within an
   engine and data set (lowest for Whisper on the Supreme Court); by the same estimates, recordings
   within 0.2 points of WER differ two to ten times. These are model estimates, not ratings, and the
   model's inputs include the counts of wrong words. WER's rank correlation with plain error sentences
   per hour is already 0.48-0.88 (`findings/overnight-audit/06-per-recording.csv`)."
2. **6.4, same paragraph (lines 1095-1099).** Old: "A sentence's own WER separates serious sentences
   from the rest at only AUC 0.58 (CER 0.58); the plain count of wrong words 0.79". New: "Among all
   judged error sentences (first draw, weighted; unweighted 0.52 and 0.69), a sentence's own WER
   separates serious sentences from the rest at AUC 0.58 (CER 0.58) and the plain count of wrong words
   at 0.79; on both draws 0.60 and 0.77. The gap is sentence length: among sentences of four or more
   reference words WER scores 0.75 and the count 0.76, and comparing only sentences of like length
   both score 0.75 (`findings/overnight-audit/06-auc.csv`, `06-auc-by-length.csv`). The sample holds
   only sentences with an error."
3. **Section 9, critique 9 (lines 1992-1993).** Old: "WER mixes harmless and serious errors (a
   sentence's WER separates serious sentences at AUC 0.58)". New: "WER mixes harmless and serious
   errors (a sentence's WER separates serious error sentences from other error sentences at AUC 0.58
   over all of them, 0.75 among sentences of four or more words)".
4. **6.4, "Measure 2, the frozen model" (lines 1083-1091).** Add after "serious share 2.2% (1.9-2.5) vs
   Sonnet's 1.7% (1.1-2.3)": "On the second draw (12,885 sentences no model had seen) the model's
   serious share is 2.37% against Sonnet's 1.88% (difference 0.49 points, 0.26 to 0.74); it puts too
   few sentences at level 2 (7.2% against 9.1%) and too many at levels 1 and 3. Serious-or-not AUC
   0.89. It is clearly high on CORAAL (+0.69) and Earnings-22 (+1.06) and level on the Supreme Court.
   By the model there are 9.5 serious errors an hour over all data; by Sonnet's ratings 7.5. The
   per-hour ranges that follow therefore run about a quarter high outside the Supreme Court
   (`findings/overnight-audit/07-calibration.csv`)." And: of the three cells the model was "above the
   judged range" in, the judged shares for Qwen3 on the Supreme Court and Parakeet on EdAcc were
   first-draw lows (1.39% and 2.41% on the larger sample, against the model's 1.29% and 2.33%).
5. **6.8, the row "Serious by the frozen model".** Add a note: "runs high against the ratings: the
   larger sample gives 3.5 / 14.7 / 7.0 / 8.3 an hour (Supreme Court / CORAAL / EdAcc / Earnings-22,
   `judged-per-hour-v2.csv`) against the model's 3.6 / 19.7 / 7.9 / 11.7."
6. **6.8, the row "Serious, site's rule, random sample".** Add the larger sample's figures: 2.6 (1.9-3.5)
   / 8.1 (5.9-10.5) / 5.0 (3.7-6.4) / 7.2 (5.8-8.8).
7. **6.4, the per-engine Jeffreys table and "Over all four data sets, serious errors per hour: Qwen3
   12.0 ... Nemotron 12.6" (lines 1019-1034).** Add: "The Jeffreys middle values run well above the
   plain weighted shares (3.7% against 2.1% averaged over the 16 cells; 12 to 18 an hour against 7.9),
   because the method adds half a sentence to each sampling group and the largest group has a large
   weight. On the larger sample all 16 cells' shares are below their Jeffreys middle value and 3 are
   below the Jeffreys lower limit. Use `judged-profile-v2.csv` for per-engine shares." And at "0 of 24
   engine pairs within a data set separate": "(first draw; 4 of 24 on both draws, see below)".
8. **6.4, table header "Serious per hour, the site's rule" (line 1006) and line 1015-1016.** No change
   to figures. Add in the bullet: "(level 3 or 4 without the label rule: 7.9 an hour, 5.7 to 10.3)".
9. **6.6 (a), line 1252.** No change (0.495 is right). Optional addition: "plain kappa on
   serious-or-not 0.24".
10. **6.4, the "Read with care" bullet (line 1163).** Old: "Nemotron's pools are of its 5 Dec
    transcripts." New: "Nemotron's pools and its 752 first-draw sentences are of its 5 Dec transcripts,
    before the 8 Dec repair; 94 of its second-draw sentences were left out as stale and the rest of
    their groups stand in for them. Leaving Nemotron out moves the serious share from 1.90% to 1.92%."

The same corrections 1 and 2 apply to `findings/severity/README.md` lines 89-92 and 277-279, which I
did not edit.

## Could not check

- Whether the per-recording 0.64 to 0.92 would hold with ratings in place of the model's estimates:
  a recording and engine has only 4 to 13 judged sentences.
- The MiniCheck figures (0.89, and 0.63 for serious against level 2) on the second draw: the second
  draw has no MiniCheck scores, and scoring them was outside this item. They stand as first-draw
  figures only. On the larger sample the two plain scores do no better at serious against level 2
  (0.51 and 0.58).
- How much the 8 December repair of Nemotron would change the pools, the 393.99 error sentences an
  hour and the Nemotron cells: it needs the sentence tables rebuilt.
- The "13 of the 3,008" hole sentences and the "68 of 74" lost one-word answers: not recomputed here.
- The weighted error rate's 21% (19 to 23): read as kind A from the code, not recomputed.
- Whether the second draw's cases, cut from today's transcripts while the weights and the model's
  inputs come from the 5 December tables, differ in wording from the table rows beyond the 107 marked
  stale. The tool's own check passed sentences sharing half their words or more.
- The first-draw AUC ranges in my tables use 400 resamples where the project's use 2,000; the middle
  values are exact and the ranges differ in the third decimal.
