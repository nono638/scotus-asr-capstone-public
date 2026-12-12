# The notebooks

Each notebook is a short write-up of one question, with its tables and charts already in
the file, so it reads on GitHub without running anything. They read only `../findings/`,
so they also run on a laptop with no graphics card and no corpus:

```powershell
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace asr-capstone\notebooks\<name>.ipynb
```

A new notebook gets a line here (`pipeline/tests/test_repo_map.py` fails when one is
missing).

## Read these first

| Notebook | What it is |
|---|---|
| `findings.ipynb` | The main write-up: what the speech engines get wrong on four data sets, and how much it matters. Last revised 6 November, with three engines on every data set; Nemotron joined later, and the website carries the current numbers. |
| `error-severity.ipynb` | How serious are the errors? Two measures beside word error rate (December). |
| `audio-conditions.ipynb` | What the audio is like where engines get words wrong: refits the all-conditions model from `findings/audio-conditions/model-cells.csv.gz` and checks it against the saved results; adjusted error rates, speakers and accent, serious errors, clean audio, the overlap listening sample (December). |
| `first-look.ipynb` | The first write-up, from 13 October: seven engines against the Supreme Court transcript. Kept as a record of where the work started. |

## One hypothesis each

The plan for each was written in `../hypothesis-tests.md` before anything was counted.
The number in the file name is the hypothesis's number there.

| Notebook | Question |
|---|---|
| `human-value-4-sound-alikes.ipynb` | Hypothesis 4: sound-alike words ("counsel" / "council"). |
| `human-value-5-long-runs.ipynb` | Hypothesis 5: do engines fail in longer runs than people? |
| `human-value-6-speakers.ipynb` | Hypothesis 6: is the record more even across speakers than the engines? |
| `human-value-7-shared-errors.ipynb` | Hypothesis 7: engines make the same errors (an estimate). |
| `combine-8-trust-rule.ipynb` | Hypothesis 8: do several engines combined beat the best one? |
| `combine-9-hard-hearings.ipynb` | Hypothesis 9: can you tell which hearings will go badly, with no human transcript? |
| `combine-10-proofreading-flag.ipynb` | Hypothesis 10: where should a proofreader look? (an estimate) |
| `combine-12-word-list.ipynb` | Hypothesis 12: how much would a word list for the case fix? (an estimate) |
| `combine-14-learned-model.ipynb` | Hypothesis 14: can a learned model beat the trust table? |
| `speed-13-certification-speeds.ipynb` | Hypothesis 13: the engines at the speeds court reporters certify at (an estimate). |
| `accuracy-bars.ipynb` | How often an engine reaches the accuracy vendors advertise (a description, no test). |
| `overnight2-normalizers.ipynb` | OpenAI's normalizer and the project's NCRA rule side by side: test sentences, real stretches where they score differently, and each engine's error rate under both (`findings/overnight-2/D-*.csv`). |

## Language models as helpers

| Notebook | Question |
|---|---|
| `llm-judge.ipynb` | Can a language model judge the failure cases? |
| `llm-formatting.ipynb` | Can a local language model fix the formatting? |
