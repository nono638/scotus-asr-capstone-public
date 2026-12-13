# The severity profile retrained on every judged sentence (12 Dec 2026)

**The question.** The severity profile is a logistic regression that gives each error sentence a
chance of each of the judge's five levels of seriousness (0 to 4; "serious" means level 3 or 4).
The one in use (`findings/severity/model.joblib`, frozen 5 Dec) was trained on 1,504 sentences
rated by Claude Sonnet. Sonnet has since rated 15,893. Trained the same way on all of them, how
well does it fit, can it tell serious sentences from the rest, and does the share it calls serious
match Sonnet's?

**The answer.** The retrained profile ranks sentences well and gets the total right, but it cannot
point at the serious sentences one by one. Its AUC for serious against the rest is 0.918 (95% range
0.898 to 0.938): given one serious and one non-serious sentence, it gives the serious one the
higher chance about 92 times in 100. Its mean chance of serious is 1.91% of error sentences, beside
Sonnet's 1.90%. But the level it thinks *most likely* is 3 or 4 for only 0.38% of error sentences
(250 of the 15,893 judged), and those catch about 9% of the sentences Sonnet called serious. Read
as a yes-or-no classifier it mostly says "not serious": its accuracy on serious-or-not, 98.07%, is
the same as never saying "serious" at all (98.10%). The extra sentences helped a little, not a
lot: on sentences it had not seen, the existing profile had AUC 0.892 and a mean chance of 2.35%
against Sonnet's 1.86%, so it over-counted serious errors by about a quarter and the retrained one
does not.

## The count

15,893 is right. They are the error sentences of the judged sample with a valid Sonnet answer:
3,008 from the first draw and 12,885 from the second, from 724 recordings; 933 are serious
(802 at level 3, 131 at level 4). Everything needed is in the repository, with no transcript text:
the answers in `findings/judge/answers-claude-sonnet-5-5-sentences-v1.csv` and `-v2.csv`, and the
sentences' 24 factors in `findings/overnight-audit/10-judged-factors.csv`. The factors were built
from the sentence tables on `D:/scotus-corpus/experiments/severity/`; `--check-factors` compares
the two (largest difference 3e-08). Not counted: 100 control pairs with no error (also in the v1
answers file, so it holds 3,108 answers) and 107 "stale" second-draw sentences never sent to the
judge. `counts.csv` has every line.

## What 1.9% is a share of

Sonnet's 1.9% is a share of **all error sentences of the four main engines** (987,291 sentence
pairs where the engine's text differs from the reference: Qwen3, Whisper, Parakeet, Nemotron, four
data sets). It is a weighted figure: the sample was drawn to be rich in likely serious sentences,
and each judged sentence stands for as many as its sampling weight says. Recomputed here: 1.90%
(1.65 to 2.16). Counted plainly, 933 of the 15,893 judged sentences are serious, 5.87%. It is not a
share of all sentences or of words. Every figure is given both ways in `summary.csv`; the table
below is weighted, as the existing profile reports.

## The figures

| | Existing profile, as reported | Existing profile on the 14,389 judged sentences it never saw | Retrained, cross-validated on all 15,893 |
|---|---|---|---|
| Trained on | 1,504 (explore half, first draw) | the same 1,504 | 15,893, each fold from the other four |
| Log loss, five levels (lower is better) | 0.752 cross-validated; 0.780 on its confirm half | 0.763 | **0.709** (0.689 to 0.727) |
| Same log loss if every sentence got the average profile | 0.939 | 0.960 | 0.958 |
| Accuracy: most likely level is Sonnet's | 68.0% (confirm half) | 68.1% | **69.0%** (67.9 to 70.1) |
| Same, always saying level 0 | | 60.4% | 60.5% |
| Most likely level within one of Sonnet's | 96.3% cross-validated; 96.2% confirm half | 96.4% | 96.9% |
| AUC, serious against the rest | 0.896 (0.847 to 0.942), confirm half | 0.892 (0.864 to 0.918) | **0.918** (0.898 to 0.938) |
| Serious share, Sonnet | 1.67% (confirm half) | 1.86% | 1.90% (1.65 to 2.16) |
| Serious share, model: mean chance of serious | 2.17% (confirm half) | 2.35% (2.20 to 2.51) | **1.91%** (1.80 to 2.02) |
| Serious share, model: most likely level is 3 or 4 | not reported | 0.58% | **0.38%** (0.30 to 0.46) |
| Of Sonnet's serious sentences, share the model calls serious | not reported | 10.0% | 9.0% (6.4 to 12.1) |
| Of the sentences the model calls serious, share Sonnet agrees | not reported | 32% | 46% (35 to 55) |
| Accuracy, serious or not; and if it never said serious | not reported | 97.9%; 98.1% | 98.07%; 98.10% |

"As reported" is from `findings/severity/cv.csv` (cross-validation on the 1,504) and
`check-confirm.csv` (the other 1,504 of the first draw); its 0.780 is from
`findings/overnight-audit/10-retrain-metrics.csv`. Unweighted, the retrained profile's AUC is
0.891 (0.881 to 0.900), its log loss 0.916, its accuracy 60.2%, its mean chance 5.66% against
Sonnet's 5.87%, and its most likely level is 3 or 4 for 1.57% of the judged sentences.

Fold by fold (`folds.csv`) the retrained AUC runs from 0.890 to 0.937 and the log loss from 0.690
to 0.737. The chances are well calibrated (`serious-bins.csv`): where the profile says about 29%,
Sonnet called 29% serious; where it says 14%, 13%. Only 436 judged sentences get a chance over
40%, and Sonnet called 178 of them serious.

## How it was done

`tools/severity_profile_all.py`, on the processor, about a minute. The recipe is imported from
`tools/severity.py`, not copied: the same 24 factors (distances in meaning, a negation or number or
name on one side only, counts of swapped, missing and added words, length, whether the engine left
the sentence out, the four failure flags, the data set), Sonnet's level 0 to 4 as the target,
inputs scaled, multinomial logistic regression with C = 1.0 and max_iter 5000, sampling weights
scaled to average 1. Cross-validation is the original's scheme: recordings shuffled once with seed
1201 and dealt into five folds, so all sentences of a recording are in one fold; the tool stops if
a recording is on both sides. Ranges are 95%, from resampling whole recordings 2,000 times.

Two checks that the recipe is the same one: refitted on the original 1,504 sentences it gives the
frozen model's chances back (largest difference 0.0014), and with the original's own deal of
recordings into folds it gives `cv.csv`'s log loss of 0.7524 exactly (checked by hand; it needs
`D:/`).

## Files

| File | What it holds |
|---|---|
| `counts.csv` | Where the 15,893 come from, counted from the answers files, the list of drawn sentences and the factor table. |
| `summary.csv` | Every figure, weighted and unweighted, with 95% ranges, for three things: the existing recipe cross-validated on its own 1,504 sentences, the frozen profile on the 14,389 it never saw, and the retrained profile cross-validated on all 15,893. |
| `folds.csv` | The retrained profile fold by fold: recordings, sentences, log loss, accuracy, AUC, serious shares. |
| `confusion.csv` | Sonnet's level against the retrained profile's most likely level, in counts and as weighted shares. |
| `profile.csv` | Share of error sentences at each level, all and per data set: Sonnet, the profile's mean chance, the profile's most likely level. |
| `serious-bins.csv` | The profile's serious chance in bins, against how often Sonnet said serious. |
| `coefficients.csv` | The retrained profile's weights, on inputs scaled to unit spread. |
| `model-all.joblib` | The retrained profile fitted on all 15,893 (3 KB). Nothing uses it yet; the website and `findings/severity/` still use the frozen one. |

## Limits

- **The target is one AI judge's ratings, not ground truth.** Every figure says how well the
  profile predicts Claude Sonnet reading a sentence with a minute of context, once. The second
  judge (Qwen) and Noah's own ratings disagree with Sonnet on some sentences
  (`findings/severity/noah-vs-judges.csv`); the profile was not scored against them here.
- **The existing profile's "confirm half" and this cross-validation are not the same test.** Its
  confirm half also shares no recordings with its training half, but it is 1,504 sentences with
  88 serious, so its ranges are wide. The fairest like-for-like is the middle column: the frozen profile on
  the 14,389 sentences it never saw. About half of those come from recordings it did train on
  (the second draw's explore half), which flatters it slightly.
- **Cross-validation on 1,504 sentences is noisy.** With this tool's deal of recordings the
  existing recipe scores 0.775 on its own training half, not the 0.752 in `cv.csv`; the weighted
  AUC there is 0.75 with a range of 0.60 to 0.90. That column is in `summary.csv` but not in the
  table above for this reason.
- **Weighted figures lean on a few heavy sentences.** A sentence from the large "nothing flagged"
  group stands for hundreds; the unweighted figures are steadier and a little lower.
- **One deal of the folds.** The overnight audit ran the same refit with five other deals and
  stratified folds and got AUC 0.917 (0.896 to 0.936) and log loss 0.708
  (`findings/overnight-audit/10-retrain-metrics.csv`, last row), so the result does not hang on
  the deal.
- **Not applied to the corpus.** The retrained profile was not run over all 987,291 error
  sentences, so serious errors per hour by engine are not recomputed here; the audit's
  `10-per-hour.csv` has that for the same refit. Nothing on the site or in the paper is changed.
