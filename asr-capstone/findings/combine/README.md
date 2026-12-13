# Hypotheses 8 to 12: several engines combined, and what their disagreement shows (2 Dec 2026)

Plan, guards, what the explore half settled, and the results: `hypothesis-tests.md`,
"Hypotheses 8 to 13". Formulas: `hypothesis-math.md`, "Hypotheses 8 to 13". The plan was
committed before anything was counted (8c3e4ac), the code and the trust tables before the
confirm half was run (f99f024).

**In one paragraph.** Two tests and three estimates, on the halves hypotheses 4 to 7 used. A
small table that says whose word to take, for each pattern of agreement among four engines,
beats the best single engine on every data set (hypothesis 8, supported: 4.18 to 3.90 errors
per 100 words on the Supreme Court, 6.7% fewer, Holm p 0.0002). A plain vote gets most of
that, and the most any combination could reach is 36% fewer. How much the engines dispute
each other did not predict which Supreme Court arguments go badly (hypothesis 9, not
supported, p 0.58), because one engine breaking down looks like a hard hearing; it did on the
other three data sets. Checking only where engines disagree covers 6.5% of the words and 60%
of the errors (10), so four in ten errors sit where no engine disagrees. About a quarter of
the best engine's wrong words, and half its wrong names, are one mistake repeated through the
argument (12).

**The fresh term (4 Dec 2026).** October Term 2018, 71 arguments, was transcribed after the
table and the lines were committed, and scored once (`recordings-ot2018.csv`). Hypothesis 8
holds: 4.07 to 3.78 errors per 100 words, 7.1% fewer [6.4%, 7.7%], p 0.0001, better in all
71. Hypothesis 9 as planned fails again (p 0.85). Hypothesis 9b, which counts a slot as
disputed only when at least two engines differ, is supported on its one test: the line is
off by 0.38 points where the average is off by 0.64 (p 0.0002), and 7 of the 8 worst
arguments are in the most-disputed fifth. Detail in `hypothesis-tests.md`, "Results on
October Term 2018".

**A learned model in place of the table (hypothesis 14, 4 Dec 2026; `model/`).** Noah asked
for a decision tree and stronger models. Trained on the explore half with cross-validation by
whole recordings, frozen, then tested once on October Term 2016 (64 arguments, a term no
combination had been scored on). A random forest with 24 features makes 4.06 errors per 100
words where the table makes 4.12: 1.4% fewer [1.1%, 1.7%], p 0.0001, but under the 2% set
beforehand as worth the complexity. A 4-level decision tree ties with the table. The table
itself makes 5.0% fewer errors than Qwen3 alone on that term. Tool:
`tools/combine_model.py`; notebook: `combine-14-learned-model.ipynb`, with the tree drawn.

**The same model with the audio measurements added (hypothesis 16, 13 Dec 2026;
`findings/combine-audio/`).** Noah asked whether a model that also sees the audio quality
would choose better. Two models were rebuilt by hypothesis 14's recipe, one with 28 audio
values added, and tested once on October Terms 2016 and 2018 together (135 arguments): 3.864
errors per 100 words without the audio, 3.866 with it; 0.05% more errors [0.32% more, 0.20%
fewer], p 0.70. No gain shown. Tool: `tools/combine_audio.py`.

## Notebooks (`notebooks/`, each reads only this folder)

- `combine-8-trust-rule.ipynb` (with 8a, the ceiling)
- `combine-9-hard-hearings.ipynb` (with 9b)
- `combine-10-proofreading-flag.ipynb`
- `combine-12-word-list.ipynb`
- `combine-14-learned-model.ipynb` (the decision tree, the forest, and the test on OT2016)

## Tools

- `tools/combine.py`: lays the four engines on Qwen3's words (`crowd.columns`), learns the
  tables on the explore half, applies them. Processor only, under a minute a half.
  `patterns`, `table`, `apply explore|confirm|ot2018`, `line`.
- `tools/combine_tests.py`: the tests and estimates the notebooks call.

## Files

| File | What |
|---|---|
| `patterns-explore.csv` | explore half only: per recording and pattern, how often each group matched the reference transcript |
| `table-<data set>.csv` | the trust table: per pattern, which group to take, and why |
| `lines.csv` | hypothesis 9's line per data set (flag "any"), and 9b's (flag "two"), from the explore half |
| `recordings-<half>.csv` | per recording: errors of Qwen3, the combination, the plain vote and the ceiling; the flags' words, gaps and errors |
| `wordlist-<half>.csv` | per recording and engine: one-for-one wrong words and how many are a repeated pair, names apart |
| `pairs-<half>.csv` | Qwen3's repeated pairs themselves |

A pattern is four characters, one per engine in the order Qwen3, Whisper, Parakeet, Nemotron:
engines that wrote the identical thing share a letter, and "-" is nothing written.

## Limits

- The record is the yardstick. Where engines agree against it, it is sometimes the one at
  fault (hypothesis 7), so a rule that follows the engines is marked down for being right.
- Scored on the benchmark rule: lower-case words, no punctuation. Not a usable transcript.
- The confirm half is held back, not unseen: it was opened on 1 Dec for hypotheses 4 to 7.
- Hypothesis 9b was chosen after hypothesis 9's result. Only its OT2018 figure is a test.
- Three confirm-half arguments (20-1143, 21-439, 10-76) have Nemotron leaving out 1,300 to
  2,200 words. That is a known failure of Nemotron on long pieces
  (`findings/nemotron/README.md`, "Some failures stay below both thresholds"), not a new one.
  All four Supreme Court arguments where Nemotron leaves out 5 points more of the record than
  the other engines' median fell in the confirm half (25-332 is the fourth), and none in the
  explore half, so hypothesis 9's line was fitted without one.
- Hypothesis 12 counts conventions ("ii" / "2") among its repeated pairs, so it is an upper
  bound on what a word list would fix. No engine was given a word list.
- October Term 2018 is one more Supreme Court term, heard by the same engines. It shows the
  table and the lines carry to a term they never saw, not to another court or another kind
  of recording.
