# How often does an engine reach the accuracy vendors advertise? (2 Dec 2026)

A description with no test: `hypothesis-tests.md`, "Hypotheses 8 to 13", "Two descriptions".
The bars are the vendors' own (`vendor-claims.md`): FTR's "up to 95%" and "98%", and about 90%
for Verbit's AI before a person reviews it. Neither says how it is measured.

**In one paragraph.** Each of the 730 recordings is scored for each engine two ways: the
benchmark rule (capitals and punctuation ignored) and as written. Accuracy is 100 minus the
word error rate. On the benchmark rule, 98% is reached by 1 of the four main engines' 2,920
transcripts (Nemotron, one Supreme Court argument). On the Supreme Court 95% is reached on
78% of arguments by Qwen3, 57% by Nemotron, 34% by Parakeet and 30% by Whisper; on CORAAL by
at most 6% of interviews. Scored as written, 90% is reached on 4 of 2,616 transcripts, and
the typical Supreme Court argument is 82% to 86% accurate.

These are the open engines this project ran, not any vendor's product.

- Notebook: `notebooks/accuracy-bars.ipynb` (reads only this folder).
- Tool: `tools/accuracy_bars.py`. Benchmark rule from `findings/recordings.csv`; verbatim rule
  from each line-up run's `results/scores.csv`, so it needs the 5090 laptop's drive.

| File | What |
|---|---|
| `per-recording.csv` | each recording and engine: accuracy on both rules |
| `bars.csv` | per data set, engine and rule: share of recordings at or above 90%, 95% and 98%, with 95% ranges from resampling recordings |

## Limits

- EdAcc's record has no capitals or punctuation, so it has no verbatim figure.
- The record has errors of its own. Where every engine agrees against it that is 0.2 to 0.5
  words per 100 on the Supreme Court (`findings/only-one-right/`), too few to carry any engine
  to 98%.
- Much of the gap between the two rules is punctuation and capitals, where people can
  reasonably disagree (`findings/flip/`).
- Every word counts alike: a dropped "the" costs what a dropped "not" does.
