# Hypotheses 4 to 7: what a person adds that an engine does not (1 Dec 2026)

Plan, guards, what the explore half changed, and the results table: `hypothesis-tests.md`,
"Hypotheses 4 to 7". Formulas: `hypothesis-math.md`, "Hypotheses 4 to 6". The plan was committed
before anything was counted (commit d09922e), the code before the confirm half was extracted
(def3444).

**In one paragraph.** Three tests and one estimate, half the recordings held back. On the
Supreme Court the court reporter's record picks the right sound-alike word more than twice as
reliably as the average engine (hypothesis 4, supported, Holm p 0.0003), though the typed
records of CORAAL and Earnings-22 do worse than the engines. The record does not have fewer
long error runs (5) and is not more even across speakers (6), except on EdAcc's accented
speech. Engines share about half of their differences from the record word for word (7), and
where most of them agree against the record it is the record's error roughly half the time.

## Notebooks (`notebooks/`, each reads only this folder)

- `human-value-4-sound-alikes.ipynb`
- `human-value-5-long-runs.ipynb`
- `human-value-6-speakers.ipynb`
- `human-value-7-shared-errors.ipynb` (also reads `findings/whose-error/`)

## Tools

- `tools/human_value.py`: the halves, and per half the runs, sound-alike spots, per-speaker
  words and overlap counts. Processor only, half a minute a half.
- `tools/human_value_judge.py`: Qwen 3.8 through Ollama, thinking off, about 4 seconds a
  question. Sets: `controls`, `sound-confirm`, `shared-noah`, `shared-confirm`.
- `tools/human_value_tests.py`: the tests the notebooks call.

## Files

| File | What |
|---|---|
| `halves.csv` | each recording's half (seed 1201) |
| `runs-<half>.csv.gz` | every error run, with its flags and `keep` |
| `overlap-<half>.csv` | per recording and engine: differing words and how many another engine shares |
| `speakers-<half>.csv` | record words per speaker per recording |
| `soundalike-<half>.csv` | disputed sound-alike spots and which transcript wrote which word |
| `controls.csv`, `answers-controls.csv` | the judge's 200 known-answer controls |
| `answers-sound-confirm.csv` | the judge on the 1,255 confirm-half sound-alike spots |
| `shared-sample.csv`, `answers-shared-confirm.csv` | 400 one-word spots where the record stands alone, and the judge's answers |
| `answers-shared-noah.csv` | the judge on the 195 listening spots, to set beside Noah's ear |
| `result-h4.csv`, `result-h5.csv`, `result-h6.csv` | the main tables |

`agreed-explore.csv.gz` (the pool the controls were drawn from) is not in git; `extract explore`
rebuilds it.

## Limits

- The side that stands apart is presumed wrong. Nobody listened to the runs.
- Where most engines agree against the record, the record is charged with the run. That works
  against the record in hypotheses 5 and 6.
- The judge is a language model: right on about 96% of the controls, four in five against
  Noah's ear, and it takes sides on spelling variants and names.
- OT2016 is in neither half and is still unused, as a fresh set.
