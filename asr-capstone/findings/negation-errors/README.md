# Hypothesis 1: do people make fewer negation errors than engines? (26 Nov 2026)

Tool: `tools/negation_test.py` (its docstring has every rule). Plan: `hypothesis-tests.md`.
Formulas: `hypothesis-math.md`, hypothesis 1. Free: it ran on the processor in under half a
minute.

**Noah's hypothesis.** A human transcript adds or drops a negation ("not", "never", "no" inside
a clause) that changes what was said less often than an engine's transcript of the same audio.

- Null: the record's rate of real negation errors is the same as or higher than an engine's.
- Alternative: the record's rate is lower.

**The answer: the null is not rejected.** On the listening answers so far, the average engine
makes about as many real negation errors as the record: 0.96 times as many, 95% range 0.50 to
1.83. The one-sided p-value is 0.55 (bootstrap 0.56). With the unclear answers dropped, the
ratio is 0.89 [0.52, 1.52], p = 0.66 (bootstrap 0.73). No single engine comes close either.
Both ways, the conclusion is the same: **no evidence that the record makes fewer negation
errors than an engine.** It is not evidence of the opposite either. The range is wide and also
fits engines making well under, or nearly twice, the record's count.

## What was counted

**Spots, from the text** (`findings/error-meaning/flagged.csv.gz`, cleaned spots only): places
where one side stands alone against the rest with a clause negation the other lacks, and the
NLI model says the two versions contradict.

| | Spots |
|---|---|
| The record alone, $N_R$ | 347 |
| Nemotron alone, $M_e$ | 217 |
| Parakeet alone | 279 |
| Qwen3 alone | 232 |
| Whisper alone | 222 |
| Canary, Granite alone (EdAcc only) | 41, 32 |
| All engine spots (the engine stratum's pool) | 1,023 |

All of these match the plan's numbers. $S_e$, the record spots where engine $e$ was one of the
majority against the record, was worked out again from the line-ups (the file holds only how
many engines backed each spot, not which) and checked spot by spot against that count:
Nemotron 292, Parakeet 308, Qwen3 314, Whisper 295, so $\bar S$ = 302.25 for the average of
the four. That list is `backers.csv`.

**Answers, from listening** (`findings/whose-error/`). The latest answer for each spot counts.

| Stratum | n heard | The lone side was wrong | It was right | Ambiguous | Both right | Can't make out |
|---|---|---|---|---|---|---|
| negation_record (record alone) | 18 | 10 | 2 | 5 | 1 | 0 |
| negation_engine (one engine alone) | 11 | 7 | 1 | 2 | 0 | 1 |

No spot was answered "neither" or "our bug".

**Is the heard part still a random sample? Yes.** The two negation strata were drawn at random
from their pools and shuffled in among the other strata on 22 Nov, before any spot was answered
(the commit that added them says "none answered"; the first answer is from 23 Nov). The page
serves spots in that shuffled order, and the answered spots are exactly the first ones in it,
with none skipped (the script checks this). So within each stratum the heard spots are a simple
random sample of the pool, just smaller than the 40 planned.

## The results

Real negation errors, on the same audio: the record's $\hat R = N_R \hat p_R$, and an engine's
$\hat E = M\hat q + S\hat r_R$, where the second part counts the engines' shared errors (a
record spot where the record was right is an error for every engine in the majority). The
ratio is $\hat E / \hat R$; above 1 means the engine makes more.

**Run 1: ambiguous, both right and can't make out count as "not an error"** (n = 18 and 11).

| | Record's errors | Engine's errors | Ratio | 95% range | z | p | p, bootstrap | p (Holm) |
|---|---|---|---|---|---|---|---|---|
| **Average engine** | 192.8 | 184.7 | **0.96** | 0.50 to 1.83 | -0.13 | **0.55** | 0.56 | |
| Nemotron | 192.8 | 170.5 | 0.88 | 0.46 to 1.70 | -0.37 | 0.64 | 0.66 | 1.00 |
| Parakeet | 192.8 | 211.8 | 1.10 | 0.58 to 2.08 | 0.29 | 0.39 | 0.39 | 1.00 |
| Qwen3 | 192.8 | 182.5 | 0.95 | 0.49 to 1.82 | -0.16 | 0.56 | 0.57 | 1.00 |
| Whisper | 192.8 | 174.1 | 0.90 | 0.47 to 1.73 | -0.31 | 0.62 | 0.62 | 1.00 |

**Run 2: those answers dropped** (n = 12 and 8).

| | Record's errors | Engine's errors | Ratio | 95% range | z | p | p, bootstrap | p (Holm) |
|---|---|---|---|---|---|---|---|---|
| **Average engine** | 289.2 | 258.2 | **0.89** | 0.52 to 1.52 | -0.42 | **0.66** | 0.73 | |
| Nemotron | 289.2 | 238.5 | 0.82 | 0.48 to 1.42 | -0.69 | 0.76 | 0.73 | 1.00 |
| Parakeet | 289.2 | 295.5 | 1.02 | 0.61 to 1.71 | 0.08 | 0.47 | 0.47 | 1.00 |
| Qwen3 | 289.2 | 255.3 | 0.88 | 0.51 to 1.52 | -0.45 | 0.67 | 0.73 | 1.00 |
| Whisper | 289.2 | 243.4 | 0.84 | 0.49 to 1.45 | -0.62 | 0.73 | 0.73 | 1.00 |

The p-values are one-sided, $1 - \Phi(z)$, with the standard error from the delta method
(finite-population correction and the covariance between the record stratum's two shares). The
bootstrap resamples each stratum's answers 20,000 times. The two agree closely, so the delta
method is not misleading here. Holm's correction is across the four engines. Every number is in
`results.csv`.

- **Per engine, the counts are close.** Only Parakeet comes out above the record, and not by
  much. The early reading that "engines make about three times the record's negation errors"
  (23 Nov) added all the engines together. One transcript against one transcript, they are even.
- **The shared errors matter.** Without the second term of $\hat E$, the average engine's
  count in run 1 would be 151, a ratio of 0.78. The record spots where the record was right
  are the engines' errors too, and they add about a fifth to each engine's count.

## Per data set: description only, no test

Too few heard spots per data set (1 to 9) to test. Heard: spots answered in each stratum; then
how many the lone side was wrong and right.

| Data set | $N_R$ | Nemotron | Parakeet | Qwen3 | Whisper | $\bar S$ | Record alone: heard, record wrong, right | Engine alone: heard, engine wrong, right |
|---|---|---|---|---|---|---|---|---|
| Supreme Court | 115 | 82 | 104 | 94 | 70 | 101.0 | 5, 1, 1 | 3, 3, 0 |
| CORAAL | 122 | 103 | 122 | 109 | 104 | 104.8 | 9, 6, 1 | 3, 2, 0 |
| EdAcc | 49 | 23 | 26 | 18 | 27 | 40.0 | 1, 0, 0 | 4, 1, 1 |
| Earnings-22 | 61 | 9 | 27 | 11 | 21 | 56.5 | 3, 3, 0 | 1, 1, 0 |

EdAcc also has Canary (41) and Granite (32). On EdAcc, $\bar S$ counts only the four engines
above among each spot's majority. In `by-data-set.csv`.

## Caveats

- **Small samples.** The plan was 40 heard spots a stratum; these results use 18 and 11 (12 and
  8 in run 2). With these, engines would need about 1.6 to 1.7 times the record's negation
  errors to reach p < 0.05, not the 1.4 to 1.5 the plan worked out for 40. The ratios found
  (0.82 to 1.10) are far from that, so more answers would have to move them a long way.
- **One share for every engine.** The engine stratum is one pool of 1,023 spots across all
  engines, so every engine gets the same share $\hat q$ of real errors; only its counts
  $M_e$ and $S_e$ differ. Whether one engine's lone negations are more often real than
  another's isn't known. Canary's and Granite's spots are in that pool, but they ran on EdAcc
  only, so they are not in the average or the per-engine tests.
- **Record errors at engine spots are not counted.** One engine-stratum answer found the
  engine right and the record wrong (the other engines had sided with the record). The plan
  counts the record's errors only at record-alone spots, so this one is not in $\hat R$.
- **Unclear answers.** Run 2 keeps each stratum's pool size for the finite-population factor,
  though the pool of spots that would get a clear answer is smaller. The factor is close to 1
  either way (0.95 and 0.99), so this changes little. "Neither" would have counted with the
  unclear answers; there were none.
- **Spots in one recording.** Two heard engine-stratum spots share a recording; the others are
  all from different recordings, so treating them as independent is close enough.
- **What was already seen.** The pool counts and the first listening shares were seen before
  this plan was written (see `hypothesis-tests.md`, "New and old"). The per-engine comparison
  with shared errors added is new.

## Files

- `results.csv`: every estimate, standard error, range, z, p and bootstrap p, both runs.
- `by-data-set.csv`: the per-data-set counts above.
- `backers.csv`: for each of the 347 spots where the reference transcript stands alone, which engines were in the majority. Lets
  the test run without the line-ups; `--rebuild-backers` works it out again from them.
- `summary.txt`: the tool's own report.

    CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python.exe -X utf8 asr-capstone/tools/negation_test.py
