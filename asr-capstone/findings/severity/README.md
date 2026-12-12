# How serious are the errors? Two measures beside word error rate (4-5 Dec 2026)

Tool: `tools/severity.py` (its docstring has the steps). Notebook: `notebooks/error-severity.ipynb`
(reads only this folder). Plan, written before anything was counted: `hypothesis-tests.md`, "How
serious are the errors?". Formulas: `hypothesis-math.md`, "Severity measures".

**Noah's idea (4 Dec).** Word error rate is a drastic oversimplification. Use the numbers we have
(embeddings, a sentence or a paragraph at a time, and negations) to quantify how substantial the
errors are: a simple measure and a fuller one. The definitions, the sample and the check are
Claude's.

**Estimates, not hypothesis tests.** One prediction was written down; no p-value decides anything.

## The unit and the two measures

One sentence of the reference as one engine wrote it. 2,295,768 sentence pairs over 730
recordings; 987,291 have an error (the four main engines).

- **Measure 1, changed sentences.** The engine wrote nothing, or the embedding distance is over
  0.0917, or a negation differs and the NLI model's chance of a contradiction is over 0.5.
  Nothing fitted, no judge. Main figure: sentences of 4 or more words.
- **Measure 2, the severity profile.** A small model gives each error sentence a chance of being
  at each level of the judges' 0-4 scale, from factors that need no judge. Reported as the share
  of error sentences at each level, and serious errors (levels 3 and 4) per hour of audio.

## What it found

**From the judged sample, with no model in it** (3,008 sentences drawn at random with known
chances from all error sentences; Sonnet 5.5; `judged-profile.csv`, `judged-per-hour.csv`):

| Data set | Level 0 | Level 1 | Level 2 | Serious (3 or 4) | Serious per hour, the site's rule | The site's present figure |
|---|---|---|---|---|---|---|
| Supreme Court | 60% | 32% | 6% | 1.3% (0.6 to 2.1) | 2.9 (1.3 to 4.9) | 0.46 |
| CORAAL | 64% | 25% | 9% | 2.1% (1.2 to 3.2) | 10.1 (4.4 to 17.0) | 2.3 |
| EdAcc | 51% | 36% | 11% | 1.8% (0.9 to 2.7) | 4.7 (2.1 to 7.7) | 1.5 |
| Earnings-22 | 54% | 32% | 11% | 3.5% (2.5 to 4.7) | 8.7 (6.1 to 11.8) | 1.0 |
| **All four** | **61%** | **29%** | **8%** | **2.0% (1.4 to 2.6)** | **6.0 (4.2 to 8.1)** | **1.1** |

- **About 9 in 10 sentences with an error are level 0 or 1. About 2 in 100 are serious.**
- **Our searches find about a fifth of the serious errors.** "The site's rule" is the site's own
  definition (Sonnet says changed or opposite and rates it 3 or 4). The site's figure counts only
  the errors the searches went looking for; the same rule on a random sample of all error
  sentences gives about 6 an hour, not 1.1. Here Sonnet reads a whole sentence, so several small
  errors can add up, which pushes the new figure up a little. The searched-for count is a floor.

**Measure 1, changed sentences per 100** (`measure1-by-engine.csv`; ranges in the file):

| | Qwen3 | Whisper | Nemotron | Parakeet |
|---|---|---|---|---|
| Supreme Court (word error rate 4.1 / 5.5 / 5.1 / 5.5) | **4.8** | 4.9 | 5.6 | 6.8 |
| CORAAL (12.8 / 16.3 / 12.2 / 13.1) | **13.0** | 16.5 | 13.1 | 15.8 |
| EdAcc (10.9 / 13.2 / 12.8 / 12.6) | **15.0** | 18.7 | 17.9 | 19.5 |
| Earnings-22 (10.8 / 12.2 / 10.8 / 11.4) | **11.1** | 11.7 | 11.7 | 13.3 |

- Qwen3 is lowest everywhere (level with Nemotron on CORAAL, 13.05 each to two places). Neighbours are often inside each
  other's ranges.
- **Whisper is last on word error rate on the Supreme Court and Earnings-22 and second on changed
  sentences on both.** Its errors there change a sentence less often.
- Sentences of 1 to 3 words: 18 to 62 per 100 count as changed, nearly all left out ("Okay.",
  "Mm-hm."). The judges rate most of those 0. They are reported apart.

**Measure 2, serious errors per hour, by the model** (`profile-by-engine.csv`): Supreme Court 2.9
(Qwen3) to 4.2 (Parakeet); EdAcc 6.5 to 8.4 for the main four; Earnings-22 10.5 to 12.8; CORAAL
17.3 to 21.5. By the model Qwen3 is lowest on all four data sets, including the two where Nemotron
is ahead on word error rate. The model's ranges cover resampling of recordings only, not the
model's own error, so the engines are closer than the ranges suggest.

**The judged sample does not confirm that ordering (corrected 7 Dec 2026).** By Sonnet's own
answers, with no model, Qwen3 has the highest serious share of the four engines on EdAcc (2.7% of
its error sentences) and the second highest on Earnings-22 (4.2%), and the lowest only on the
Supreme Court and CORAAL. Each engine has between 5 and 17 sentences rated serious in a data set
(175 in all). A separate check with ranges made for counts this small found that none of the 24
pairs of engines within a data set can be told apart
(`research_notes/Capstone research/small-sample-severity-stats.md`, pasted in by Noah on 6 Dec).
Its script is now `tools/small_sample_stats.py` (8 Dec 2026, logic unchanged), and its report is
`small-sample-stats.txt`. Re-run on 8 Dec, it gave the note's 6 Dec output exactly: 0 of 24 pairs
separate, using Jeffreys intervals per stratum combined with the sample weights. On the Supreme
Court reversals, Parakeet's 126 are 1.37 to 1.56 times each other engine's (Holm-adjusted p 0.004
to 0.032, paired by argument), and Qwen3 (92), Nemotron (87) and Whisper (81) cannot be told apart.
Both were looked at after the counts were seen, so they are a description and a check, not a
planned test. So the engines cannot be ranked by serious errors. Measure 1 is
counted on every sentence, so its ordering does not have this problem.

**What carries the severity** (`factors.csv`, the model's shares): a sentence where a negation
differs is 2 to 4% of error sentences and 10 to 35% of the serious ones; on Earnings-22 a number
that differs is 8% of error sentences and a third of the serious ones. Sentences with none of the
marked features are over half of all error sentences, and about 1 in 100 of them is serious.

**Against word error rate** (`against-wer-*.csv`, `same-wer-pairs.csv`): per recording, word error
rate's rank correlation with serious errors per hour is 0.64 to 0.92 (lowest on the Supreme
Court). Recordings within 0.2 points of each other on word error rate differ two to ten times in
serious errors per hour.

**The unit** (`units.csv`): embedding a passage at a time (a speaker turn, 150 words at most)
changes little. Qwen3 or Whisper is first either way.

## Level by level (5 Dec 2026): `levels.csv`, `levels-34-against-12.csv`, `levels-examples.csv`

Noah's question after the results: what do the errors at each level look like, and how do levels 3
and 4 differ from 1 and 2? From the judged sample, weighted, no model (`python tools/severity.py
levels`). A description, asked for after the results were seen.

| Sonnet's level | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Sentences sampled | 1,350 | 1,049 | 434 | 151 | 24 |
| % of error sentences | 60.7 | 29.0 | 8.3 | 1.9 | 0.15 |
| Per hour of audio | 239 | 114 | 33 | 7.3 | 0.6 |
| % of all wrong words | 46 | 35 | 14 | 4.7 | 0.4 |
| Words wrong, missing or added | 1.6 | 2.5 | 3.7 | 5.5 | 5.5 |
| % only one word wrong | 66 | 37 | 20 | 11 | 38 |
| % a negation differs | 1 | 5 | 6 | 28 | 91 |
| % a number differs | 1.5 | 3 | 7 | 22 | 0 |
| % a name differs | 6 | 18 | 33 | 32 | 7 |
| % left out wholly | 22 | 12 | 7 | 3 | 0 |
| % a short sentence (1 to 3 words) | 32 | 22 | 18 | 3 | 10 |
| Middle embedding distance | 0.014 | 0.065 | 0.151 | 0.171 | 0.184 |
| % Measure 1 counts it | 33 | 46 | 69 | 79 | 100 |
| Other main engines also wrong (of 3) | 2.4 | 2.4 | 2.5 | 2.6 | 2.0 |

- **81% of the wrong words are in level 0 and level 1 sentences**; 5% are in serious ones.
- **Level 4 is the negation level**: 24 sampled, 91% with a negation that differs, 93% called
  "opposite". One is from Earnings-22. Too few for anything per data set or per engine.
- **Level 3 is mixed**: negation 28%, number 22%, name 32%, garbled 26%.
- **Embedding distance separates levels 0, 1 and 2 and then stops** (0.15, 0.17, 0.18 for levels
  2, 3, 4). The negation and number checks tell 3 and 4 apart from 2.
- **Serious sentences have several wrong words**, and sit in sentences most engines get wrong.
- **Left-out sentences are rated low.** Short sentences an engine left out: 82% level 0, none
  serious. Of 74 sampled one-word answers ("yes", "no", "correct") left out, 68 are level 0 and 6
  level 1. A court's standard would not call a lost answer nothing.
- **3 and 4 against 1 and 2**, clear differences (range does not cross zero): negation +27 points,
  number +16, contradiction +16, past the embedding line +34, garbled +15, only one word wrong
  -20, short -18, left out wholly -8, words wrong +2.7. Not clear: a name that differs (+9, -3 to
  23), other engines also wrong.

## A fact-checking model as another factor: MiniCheck (5 Dec 2026)

`python tools/severity.py minicheck` scores the sample with `lytang/MiniCheck-RoBERTa-large`
(0 to 1: is one text supported by the other), both ways, on the processor in about 12 minutes.
Files: `minicheck-sample.csv` (the scores), `minicheck-levels.csv`, `minicheck-auc.csv`,
`minicheck-cv.csv`. Plan and prediction in `hypothesis-tests.md`, written first.

| Sonnet's level | 0 | 1 | 2 | 3 | 4 | no-error controls |
|---|---|---|---|---|---|---|
| MiniCheck, the lower of the two directions (middle) | 0.85 | 0.44 | 0.09 | 0.06 | 0.10 | 0.98 |
| Embedding distance (middle) | 0.014 | 0.065 | 0.151 | 0.171 | 0.184 | 0 |
| % with the MiniCheck score under 0.5 | 18 | 54 | 88 | 95 | 100 | 4 |

- **It separates levels 0, 1 and 2 and then flattens, like embedding distance.** Serious from
  level 2: 0.59 (0.50 to 0.68) against 0.57 (0.47 to 0.67) for embedding distance, area under the
  curve. The prediction that it would do this better is **not supported**.
- **A little better elsewhere:** serious from everything else 0.87 against 0.83; level 2 and up
  from levels 0 and 1, 0.86 against 0.82. Ranges overlap.
- **In the model it helps (predicted):** cross-validated log loss on the explore half 0.775 to
  0.731; same level as Sonnet 66% to 69%; ranking of serious sentences 0.75 to 0.86. It can
  replace the two embedding distances (0.732 without them). No ranges on these. The frozen model
  is unchanged and the confirm part was not scored again.
- **Not done:** refitting and freezing a second model with MiniCheck in it, which would mean a
  second look at the confirm part; the 7B version (`bespoke-minicheck` in Ollama), which needs the
  graphics card Qwen is using.

## MiniCheck's three small models side by side (5 Dec 2026): `minicheck-models-*.csv`

`python tools/severity.py minicheck-models` scores the same sentences with all three small
MiniCheck models on the processor (25 minutes): RoBERTa again, DeBERTa-v3-large and Flan-T5-large.
The texts are joined the way the authors' own code joins them; the run above passed them as a
pair, which gave RoBERTa one separator token too many. Files: `minicheck-sample-<model>.csv` (the
scores), `minicheck-models-levels.csv`, `-auc.csv`, `-cv.csv`, `-agree.csv`, `-differences.csv`,
`-controls.csv`. Plan and predictions in `hypothesis-tests.md`, written first.

| Lower of the two directions | RoBERTa, first run | RoBERTa | DeBERTa | Flan-T5 |
|---|---|---|---|---|
| Serious from level 2 (area under the curve) | 0.59 (0.50 to 0.68) | 0.63 (0.55 to 0.71) | 0.61 (0.53 to 0.69) | 0.68 (0.60 to 0.76) |
| Serious from everything else | 0.87 | 0.89 | 0.88 | 0.91 |
| Level 2 and up from levels 0 and 1 | 0.86 | 0.87 | 0.85 | 0.85 |
| Log loss with the scores added (0.775 without) | 0.731 | 0.728 | 0.766 | 0.762 |
| No-error controls scored under 0.5, of 100 | 4 | 2 | 46 | 26 |
| The same, of the 40 with identical texts | 0 | 0 | 10 | 9 |

- **Flan-T5 is the best at the hardest task**, telling serious sentences from level 2: 0.68, and
  0.70 for its "reference supported by the engine's text" direction. Its lead over embedding
  distance (0.57) is clear: +0.11 (0.01 to 0.22). Its lead over RoBERTa and over the NLI
  contradiction chance is not clear. 0.68 is still weak.
- **RoBERTa is the best factor for the model**, and the only one of the three that leaves
  error-free sentences alone. The siblings score short fragments low even when the two texts are
  identical, so they add little (log loss 0.766 and 0.762 against 0.728).
- **Joining the texts the authors' way lifts RoBERTa a little everywhere**, most on the hardest
  task (0.59 to 0.63). The figures in the section above were not redone; use
  `minicheck-sample-roberta.csv` for any later work.
- **Predictions:** one of three held in part. The format mattered more than I said, Flan-T5 did
  reach 0.68 on the hardest task, and Flan-T5 was not the best addition to the model.
- **Added after seeing the first results:** the differences with ranges and the identical-text
  count.

## Context and the judge (5 Dec 2026): `context-*.csv`

Noah's question: does Sonnet's level depend on how much of the transcript it sees? 304 judged
sentences (`context-sample.csv`) were read again three ways as one batch (912 answers, none
invalid, $8.45 by the token counts; `findings/judge/answers-claude-sonnet-5-5-sentences-context-v1.csv`):
6 words either side, a minute again, and the minute with the whole reference transcript first.
`python tools/severity.py context` counts it. Plan and predictions in `hypothesis-tests.md`.

| 264 sentences drawn by level | 6 words either side | A minute, read again | A minute and the whole transcript |
|---|---|---|---|
| Mean level | 1.67 | 1.70 | 1.52 |
| Serious (3 or 4), of 264 | 73 | 81 | 69 |
| Serious share of all error sentences, weighted back | 2.7% (1.5 to 4.3) | 2.6% (1.6 to 3.9) | 2.1% (1.2 to 3.3) |
| Level 2 or more, weighted back | 13% | 12% | 8% |
| Level differs from the second minute reading | 29% | (12.5% from the first reading) | 27% |

- **Sonnet's own wobble:** the same question twice gives a different level for 12.5%, never by
  more than one step.
- **Context moves the level for about a sixth more** (16 points above the wobble with 6 words,
  range 10 to 22; 15 with the whole transcript, 9 to 21), almost always by one step.
- **More context lowers the level:** with the whole transcript 60 went down and 12 up.
- **The serious share does not clearly change.** All 24 level 4 sentences stay serious at every
  size (7 become level 3 with the whole transcript).
- **Short sentences an engine left out stay at the bottom** at every size (none of 40 serious).
- **The Supreme Court is like the rest** (1.69 at a minute, 1.51 with the whole transcript).
- **Predictions:** more movement between sizes than between two readings, by one step: held.
  Mean level moves by less than 0.2: held. Short left-out sentences move most, upwards: wrong.
- **Limits:** Sonnet's reasons at a minute and with the whole transcript read nearly alike, so the
  lower levels may come from the context or from the much longer prompt; this cannot tell which.
  The second minute reading puts the serious share at 2.6% where the first gave 2.0% on the same
  sentences, so the judge's wobble adds to the uncertainty of the 2.0% figure.
- **What it means for "everything in court is serious":** more of the hearing does not make the
  judge stricter. That standard needs its own question (the `weight` request, or a scale written
  for a verbatim record), not more context.

## Noah against the judges (plan 1, 8 Dec 2026): `noah-vs-judges.csv`, `noah-vs-judges-tables.csv`

`python tools/severity_checks.py noah`. Noah, a court reporter and the study's author, rated 96 of
his 100 held-out sentences on the judges' own 0 to 4 guide, blind to the engine and the judges'
answers (sentence 9 excepted; see the plan). Four he could not rate (30, 35, 87, 93: "looks like a
bug, not synched").

| Comparison | Sentences | Same level | Within one | Quadratic kappa (95%) |
|---|---|---|---|---|
| Noah against Sonnet | 96 | 42% | 79% | 0.50 (0.36 to 0.61) |
| Noah against Qwen | 96 | 46% | 80% | 0.56 (0.42 to 0.67) |
| Sonnet against Qwen, same 96 | 96 | 69% | 98% | 0.81 (0.72 to 0.87) |
| Sonnet against itself (context sample) | 264 | 88% | 100% | 0.96 (0.95 to 0.97) |

He rates higher than Sonnet by 0.74 of a level on average (higher on 51, lower on 5) and calls 24
serious where Sonnet calls 7 (5 in common). Within one level of Sonnet: 88% on the Supreme Court and
EdAcc, 83% on CORAAL, 55% on Earnings-22. Two of Claude's three predictions fail (within one for 85%;
kappa 0.5 to 0.75 for Sonnet); the third (higher on sentences left out wholly) holds only as worded,
since he is higher everywhere and less so there. So the judges' serious share is a language model's
standard, lower than a court reporter's; the judges agreeing with each other does not show that they
match a human. Not weighted back: the 100 were drawn evenly over the sample's groups. Full result
under plan 1 in `hypothesis-tests.md`.

## Three more checks (7 Dec 2026): `baselines-auc.csv`, `weighted-error-rate.csv`, `hats-en-*.csv`

Run before Noah rated his 100, on the processor, from plans committed first (`hypothesis-tests.md`,
"Five more checks on the severity work"; the plans' details are Claude's). The tool is
`tools/severity_checks.py`. Nothing here changes the frozen model.

### Plain error rates against the judge's levels

How well a score picks one group of sentences out from another (area under the curve; 0.5 is a
coin toss), on the judged sentences, weighted back, ranges from resampling recordings.

| Score of the sentence | Serious from level 2 | Serious from all others | Level 2 and up from 0 and 1 |
|---|---|---|---|
| *All 3,008 judged sentences* | | | |
| Word error rate | 0.48 (0.39 to 0.57) | 0.58 (0.52 to 0.63) | 0.59 (0.55 to 0.64) |
| Character error rate | 0.51 (0.42 to 0.60) | 0.58 (0.53 to 0.63) | 0.58 (0.54 to 0.62) |
| Count of wrong words | 0.62 (0.53 to 0.71) | 0.79 (0.72 to 0.85) | 0.75 (0.71 to 0.79) |
| Embedding distance | 0.54 (0.45 to 0.64) | 0.69 (0.64 to 0.72) | 0.68 (0.65 to 0.71) |
| *The 2,601 not left out wholly* | | | |
| Word error rate | 0.51 | 0.69 | 0.69 |
| Character error rate | 0.54 | 0.69 | 0.68 |
| Count of wrong words | 0.62 | 0.78 | 0.74 |
| Embedding distance | 0.57 | 0.83 | 0.82 |
| MiniCheck (RoBERTa, joined, lower of two) | 0.63 | 0.89 | 0.87 |

- **A sentence's own error rate says little about how serious its error is:** 0.58 at picking
  serious sentences out from the rest. A short sentence with one wrong word, or one left out
  wholly, has a high rate and is mostly harmless.
- **Character error rate is no better than word error rate here** (within 0.03 everywhere). Our
  errors are mostly whole words.
- **The plain count of wrong words does better than either rate** (0.79), and better than
  embedding distance once sentences left out wholly are counted in (0.69). Among sentences the
  engine did write something for, embedding distance (0.83) and MiniCheck (0.89) are ahead.
- **Nothing separates serious from level 2** (best 0.63). As before.
- All three predictions held: no plain rate passes 0.65 at serious against level 2; the count of
  wrong words reaches 0.75 at serious against the rest; character error rate does not beat word
  error rate.

### A weighted error rate

Each wrong, missing or added word counts for the weight of its sentence's level, over the
reference words. With every weight at 1 this is the word error rate. Three sets of weights for
levels 0 to 4 were fixed in the plan. Below, the level is Sonnet's on the judged sample, weighted
back, the four engines together; the range is for the share.

| Data set | Word error rate | Caption-style (0, 0.25, 0.5, 1, 1) | LASER-style (0, 0.5, 1, 1, 1) | Serious only (0, 0, 0, 1, 1) |
|---|---|---|---|---|
| Supreme Court | 5.06 | 0.90: 18% of it (14 to 21) | 1.59: 31% (27 to 36) | 0.21: 4% (1 to 8) |
| CORAAL | 13.58 | 2.70: 20% (17 to 23) | 4.78: 35% (31 to 39) | 0.61: 4% (2 to 7) |
| EdAcc | 12.36 | 3.06: 25% (21 to 28) | 5.51: 45% (40 to 50) | 0.60: 5% (2 to 9) |
| Earnings-22 | 11.30 | 2.98: 26% (22 to 32) | 5.06: 45% (38 to 52) | 0.90: 8% (5 to 13) |
| All four | 8.66 | 1.81: 21% (19 to 23) | 3.17: 37% (34 to 39) | 0.44: 5% (3 to 7) |

- **About a fifth of the word error rate is left under the caption standard's weights,** a
  third under LASER's, and a twentieth if only serious sentences count. The prediction (15% to
  30% under caption-style weights) held.
- **A point of word error rate is not worth the same everywhere.** On the Supreme Court 18% of
  it survives the caption-style weights, on EdAcc 25% and on Earnings-22 26%; the Supreme
  Court's range (14 to 21) sits below Earnings-22's (22 to 32).
- **Per engine, by the model** (in the file): the shares run 15% to 23% on the Supreme Court, 19%
  to 21% on CORAAL, 23% to 27% on EdAcc and 28% to 31% on Earnings-22. The model's ranges leave
  out its own error, so these do not rank the engines.
- **What this number is not.** The weight goes on a whole sentence, so one serious error makes
  every wrong word in its sentence count in full. The levels are a language model's. The
  caption standard's 98% pass mark does not carry over. The matching of our levels to those
  scales' classes is Claude's reading.

### HATS-en: do the measures pick the transcript people picked?

1,000 comparisons from read audiobooks: a reference, two faulty transcripts, three people's
votes (`datasets/hats-en.md`). A measure scores both transcripts and picks the better; agreement
is how often it picks the one people picked. On the 481 comparisons where all three people
agreed:

| Measure | Agrees with people (a tie counts as wrong) | Ties | With ties left out |
|---|---|---|---|
| Word error rate | 75.5% (71.5 to 79.2) | 72 | 88.8% |
| Character error rate | 86.3% (83.4 to 89.2) | 15 | 89.1% |
| Embedding distance (EmbeddingGemma) | 83.2% (79.6 to 86.3) | 0 | 83.2% |
| MiniCheck RoBERTa | 82.7% (79.4 to 86.1) | 0 | 82.7% |
| MiniCheck DeBERTa | 78.6% (74.8 to 82.1) | 0 | 78.6% |
| MiniCheck Flan-T5 | 83.4% (80.0 to 86.5) | 0 | 83.4% |

- **The paper's two figures come out exactly** (75.5% and 86.3%) when a tie counts as wrong, so
  that is the paper's rule and the main one here.
- **Our embedding distance beats word error rate** by 7.7 points (4.6 to 11.0) **and is behind
  character error rate** by 3.1 (0.2 to 6.0). MiniCheck's best (Flan-T5) is 7.9 ahead of word
  error rate (4.0 to 11.9) and 2.9 behind character error rate (0 to 5.8). Both predictions
  held. On all 1,000 (majority vote) every figure is about ten points lower and the order is
  the same, with embedding distance level with character error rate (73.5% and 74.0%).
- **Most of word error rate's deficit is ties.** It cannot choose in 72 of the 481, where both
  transcripts have as many wrong words. Where it does choose it agrees with people 88.8% of the
  time, as often as character error rate (89.1%). Those are easier comparisons than the full
  set, so this is not a fair race against the meaning measures, which never tie; but it does
  mean "meaning measures beat word error rate" on this data is largely "they break its ties".
- **So on people's choices, neither of our meaning scores beats a plain character count.** That
  matches what the paper found for its own embedding measure.
- **Limits.** A choice between two, not a level; read audiobooks and small or old engines, so
  mostly misspelled and misheard words, not the lost negations that matter in court; people
  were asked about meaning, fluency and ease of reading together. Sonnet and Qwen as judges
  were not run (cost, and the graphics card), and the severity model cannot be (its factors come
  from our pipeline). The per-comparison scores are not kept in the repository, because the
  data's licence is unclear.

## The larger sample: both draws together (10 Dec 2026)

**The larger sample (10 Dec 2026): `judged-profile-v2.csv`, `judged-per-hour-v2.csv`, `engine-pairs-v2.csv`.**
Noah asked whether 3,008 judged sentences were enough and had the sample raised to about 1,000 per
engine in each data set. A second draw of 12,885 error sentences (`../judge/sentences-v2.csv`; same
tables, cells and groups; never a sentence already drawn; 107 left out as stale, 94 of them Nemotron's
repaired stretches) was judged by Sonnet 5.5 with the first run's settings (one batch, none invalid,
$38.61 by token count, estimate $36.85). Both draws together are 15,893 sentences from 724 of the 730
recordings; weights in `sample-weights-v2.csv` (pool over the number judged in both draws). The plan was
committed before any new answer existed (hypothesis-tests.md, "A larger judged sample"). Script:
`python tools/severity.py larger`. The first draw's files are unchanged. Since 11 Dec 2026 the site's severity page
shows both draws for the Sonnet judge (Noah: "The website should have the latest verified correct
figures"); the Qwen judge's rows there are still the first draw, the only one it read.

| Serious share (level 3 or 4), Sonnet | First draw (3,008) | Both draws (15,893) |
|---|---|---|
| All four data sets | 2.00% (1.45 to 2.61) | 1.90% (1.65 to 2.16) |
| Supreme Court | 1.27% (0.61 to 2.08) | 1.35% (1.04 to 1.73) |
| CORAAL | 2.09% (1.20 to 3.18) | 1.96% (1.53 to 2.38) |
| EdAcc | 1.75% (0.95 to 2.66) | 1.92% (1.46 to 2.42) |
| Earnings-22 | 3.50% (2.41 to 4.70) | 3.00% (2.41 to 3.62) |

- **The one check written in advance held:** the combined share for all data, 1.90%, is inside the first
  draw's range (1.4% to 2.6%). Every data set's combined figure is inside its first-draw range too. The
  ranges are a little under half as wide. 933 serious sentences were judged in all (175 in the first draw).
- **Per hour of audio:** level 3 or 4, 7.5 an hour for each engine (6.5 to 8.5; first draw 7.9, 5.7 to
  10.3); by the site's rule (also called changed or opposite), 5.0 (4.3 to 5.9; first draw 6.0, 4.2 to 8.0).
- **Engines, described as found, not predicted** (`engine-pairs-v2.csv`: the difference in serious share
  for each pair within a data set, range from the same resamples). Of 24 pairs, 4 have a range that
  excludes zero, where about 1 would by chance alone. On the Supreme Court, Whisper's share (0.56%, 0.36
  to 0.80) is below Parakeet's (1.70%), Nemotron's (1.79%) and, narrowly, Qwen3's (1.39%; difference
  0.83 points, 0.06 to 1.74). On Earnings-22, Parakeet's (3.81%) is narrowly above Nemotron's (2.26%;
  difference 1.55 points, 0.06 to 2.98). No pair separates on CORAAL or EdAcc.
- **A first-draw figure that did not last:** Qwen3 on the Supreme Court was 0.33% (0.07 to 0.64) on 188
  sentences and is 1.39% (0.67 to 2.24) on 1,000, outside its first range. The first draw had 5 serious
  sentences in that cell; a range from resampling so few is too narrow.
- **Read with care.** These are shares of each engine's own error sentences, not rates: Whisper makes
  more error sentences on the Supreme Court than Qwen3 does, so a lower share is not yet fewer serious
  errors an hour (not worked out per engine). The ranges leave out the judge's own inconsistency (about
  one sentence in eight changes level when asked again) and its moderate agreement with Noah (kappa
  0.50). Only Sonnet judged the second draw. Nemotron's pools are of its 5 Dec transcripts.

## The check (`check-confirm.csv`, `check-profile.csv`, `controls.csv`, `cv.csv`)

- **Controls.** 100 sentences with no error: Sonnet called all 100 "same", severity 0.
- **The model** was chosen by 5-fold cross-validation over whole recordings on the explore half:
  a logistic regression trained on the sample's explore part (1,504 sentences). Adding 16,713
  sentences from the old searched-for cases made it worse and its serious share too high (3.0 to
  3.9% against 2.3% judged): the old cases are a tilted draw. Frozen and committed (767213d)
  before the confirm part was scored.
- **On the confirm part (1,504 sentences), scored once:** within one level of Sonnet for 96% (95
  to 97); calling everything level 0 gets 89%. Serious or not: area under the curve 0.90 (0.85 to
  0.94). Serious share: model 2.2% (1.9 to 2.5), Sonnet 1.7% (1.1 to 2.3).
- **Measure 1 against Sonnet's labels:** it counts 68% of the sentences Sonnet calls changed,
  opposite or garbled, and 30% of those Sonnet calls the same or reworded. Of what it counts,
  Sonnet calls 46% changed. It is "sentences worth a second look", about twice too many.
- **Per engine the judged sample is thin** (188 sentences a cell). The model's serious share is
  inside the judged range in 13 of 16 cells, and above it in three: Qwen3 on the Supreme Court
  (judged 0.3%, model 1.2%), Parakeet on EdAcc, Nemotron on Earnings-22. The model evens the
  engines out.
- **The tree** (`tree.txt`, drawn in the notebook): no swapped word and no content word missing
  means level 0; with swapped words the embedding distance decides. Only one leaf's most likely
  level is 3 and none is 4. A single reversed word looks to it like any other one-word swap.

## The prediction, written before counting

1. *Qwen3 is best in every data set on both measures.* Holds by the model's figures (level with
   Nemotron on CORAAL for Measure 1). **Added 7 Dec:** for Measure 2 the judged sample alone does
   not confirm it (see "The judged sample does not confirm that ordering" above). The words "as it is on word error rate" were wrong: Nemotron is ahead of Qwen3 on
   word error rate on CORAAL and, by a hair, on Earnings-22.
2. *The gap from worst to best is wider on serious errors per hour than on word error rate.*
   Holds on three of four (Supreme Court 1.47 against 1.34, EdAcc 1.28 against 1.22, Earnings-22
   1.22 against 1.14); fails on CORAAL (1.24 against 1.34).

## Limits

- **Nothing was heard.** Every severity label is Sonnet reading text.
- **Two judges, both language models.** Qwen 3.8 finished the sample at 17:01 on 7 Dec; `score`
  and `summary` were run again that evening. The model is frozen, so only the Qwen rows and
  columns are new; Sonnet's figures did not move (checked). On the check half Qwen and Sonnet
  give the same level to 74% of sentences and are within one level on 98%; Qwen calls more
  sentences serious (2.9% against 1.7%). Plan 2: Qwen does not go easier on the Qwen3 engine
  (+0.04 of a level, range -0.004 to +0.09; `judge-own-family.csv`, `hypothesis-tests.md`).
- **Noah's 100** (`noah-100.csv`): 100 confirm-part sentences, 25 per data set, for Noah to rate
  0 to 4 from the two texts (the scale is at the top of the notebook). The key is
  `sample-weights.csv`, column `noah`. Rated by 8 Dec: 96 of 100 (results above, "Noah against the
  judges"). On 6 Dec, before any rating, three optional
  columns were added: would a reader notice (for level 2 and up), the record looks wrong, and
  notes. How the ratings will be compared with the judges is plan 1 of "Five more checks on the
  severity work" in `hypothesis-tests.md`, written before any rating was read.
- The record is the yardstick: Sonnet doubted the record ("yes" or "maybe") at 34 of the 175
  serious sentences. Over all error sentences, weighted (`judged-profile.csv`, columns
  `share_doubt_*`, added 7 Dec as a description): Sonnet says "yes, the record looks wrong" for
  2.7% and "yes or maybe" for 8.7%; Qwen 4.2% and 14.8%. Earnings-22 is the outlier: 16% "yes"
  by Sonnet and 20% by Qwen, against under 1% on the Supreme Court. A judge reading text cannot
  tell; only listening settles it (`findings/whose-error/`).
- Severity rates the change in what was said, not what rides on it.
- The name factor is rough (capital letters; EdAcc's reference is all capitals).
- October Terms 2016 and 2018 are not in the line-up and not scored.
- Seen while testing the tool, before the sample was drawn: Measure 1 and mean distances on EdAcc.

## Costs

Sonnet batch: 3,108 requests, about $9.31 by token count (estimate $8.89). The second draw (10 Dec): 12,885 requests, $38.61 (estimate $36.85). Qwen: free, two to three
days of the graphics card on USB-C power. Everything else ran on this laptop in minutes, except
the Whisper refresh of the sentence files (1 h 54 min on the processor, `findings/semantic/`).

## Files

| File | What it holds |
|---|---|
| `sample-weights-v2.csv`, `sample-counts-v2.csv`, `judged-profile-v2.csv`, `judged-per-hour-v2.csv`, `engine-pairs-v2.csv` | the larger sample (10 Dec): both draws' weights, the profile for the first draw and for both, per hour, and each pair of engines |
| `measure1-by-engine.csv`, `measure1-by-recording.csv` | Measure 1 beside word error rate |
| `profile-by-engine.csv`, `profile-by-recording.csv`, `by-recording.csv` | Measure 2 by the frozen model |
| `judged-profile.csv`, `judged-per-hour.csv` | the judged sample, weighted, with no model; both judges; also how often each judge doubts the record |
| `error-profile.html` | the judged profile as an interactive page: filter by judge, data set and engine (`tools/build_error_profile.py`; opens in any browser) |
| `judge-own-family.csv` | plan 2: does the Qwen judge go easier on the Qwen3 engine? (`severity.py own-family`) |
| `factors.csv` | what carries the severity |
| `against-wer-ranks.csv`, `against-wer-correlation.csv`, `same-wer-pairs.csv` | against word error rate |
| `units.csv` | sentence against passage distance |
| `cv.csv`, `chosen.json`, `model.joblib`, `tree.joblib`, `tree.txt` | the model and how it was chosen |
| `check-confirm.csv`, `check-profile.csv`, `controls.csv`, `examples.csv` | the check |
| `sample-weights.csv`, `sample-counts.csv`, `noah-100.csv`, `noah-100-phone.csv` | the sample. `noah-100-phone.csv`: the 8 answers Noah gave on the phone page (28 to 35, 7 Dec), kept apart because he rated the same sentences again on the laptop and chose the laptop's to count (plan 1, 8 Dec). Noah rates his 100 in a page on this laptop, `python tools/rate_100.py` (since 7 Dec), which saves into `noah-100.csv` |
| `baselines-auc.csv`, `weighted-error-rate.csv`, `hats-en-agreement.csv`, `hats-en-differences.csv` | the three checks of 7 Dec (`tools/severity_checks.py`) |
| `noah-vs-judges.csv`, `noah-vs-judges-tables.csv` | plan 1: Noah's levels against both judges, with the bars, and the 5 by 5 tables (`severity_checks.py noah`) |
| `small-sample-stats.txt`, `small-sample-serious.csv` | statistics for small counts (the CSV: each engine's serious share and Jeffreys interval, unrounded, for the paper's figure 3): each engine's serious share with Jeffreys intervals, the 24 pairs, what a bigger run could detect, and the Supreme Court reversals by engine with a Holm correction (`tools/small_sample_stats.py`, 8 Dec) |
| `../judge/sentences-v1.csv`, `../judge/answers-*-sentences-v1.csv` | the cases and the judges' answers |

Big tables (not in git): `D:/scotus-corpus/experiments/severity/sentences-<data set>.csv.gz` and
`passages-<data set>.csv.gz`.
