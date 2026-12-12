# Part D: OpenAI's normalizer against the NCRA rule (the notebook)

Made 11 December 2026 by a Claude Code sub-agent (AI). No GPU, no network, no paid calls, nothing
transcribed again.

- Notebook: `notebooks/overnight2-normalizers.ipynb`, executed with `nbconvert --execute` in the project
  `.venv` (30 cells, no errors, outputs and one chart embedded). It reads only `findings/overnight-2/`.
  It also loads the two normalizers to check the saved probe answers live (181 of 181 the same); that
  needs `pipeline/` and the `whisper_normalizer` package, not `D:`, and it falls back to the saved
  answers if they cannot be loaded. It is not a site page and the site was not touched.
- Tables the notebook reads, written by `tools/overnight2_normalizer_quirks.py`: `D-probes.csv`,
  `D-probe-pairs.csv`, `D-real-pairs.csv`, `D-wer-by-rule.csv`, `D-disagreements.csv`. Also written:
  `D-wer-per-recording.csv` (errors and reference words for each of the 2,920 recording-and-engine pairs
  under six rules).
- `notebooks/README.md` was not edited; the index line is for the assembling agent. Suggested line:
  "`overnight2-normalizers.ipynb`: OpenAI's normalizer and the project's NCRA rule side by side: test
  sentences, real stretches where they score differently, and each engine's error rate under both
  (`findings/overnight-2/D-*.csv`)."

## Summary

- **What "NCRA normalizer" means here.** It exists in code: `pipeline/scotus_asr/scoring/ncra.py`,
  written on 10 November 2026 from the NCRA's grading guide "What is an Error?" (the PDF is in
  `literature/pdfs/`), with the guide's examples as its tests (`pipeline/tests/test_ncra.py`, all
  passing). It is the project's reading of that guide, not an NCRA program, and several of its choices
  are the author's (fillers dropped, British spellings evened, all punctuation and capitals ignored). It
  had never been used to score a recording: the technical record says "Built, not used in any figure".
  So **no stored NCRA scores existed**; the figures here are new, from rescoring all 730 recordings (no
  sample, so no seed for the scores; seed 2026 is only for the draw of example stretches).
- **Holds:** the best engine on each data set is the same under the NCRA rule as under the benchmark
  rule (Qwen3 on the Supreme Court and EdAcc, Nemotron on CORAAL and Earnings-22).
- **Changes:** every engine is 0.6 to 2.0 points worse under the NCRA rule. On the Supreme Court the
  order behind Qwen3 changes: Whisper goes from last to second (5.52 to 6.14) and Parakeet from third to
  last (5.47 to 7.52), because Parakeet spells out contractions and the NCRA rule counts that.
- **For the paper:** the paper says (lines 262-268) that the NCRA guide and the normalizer "agree on the
  basic count but part on everything about how a transcript is written". That can now carry a number if
  wanted: "Scored by a rule built from that guide, words only, every engine's error rate is about a
  point higher and the best engine on each data set is unchanged." Qwen3's "95% on 78% of arguments"
  becomes 50% under the NCRA rule even with punctuation and capitals ignored.
- **Nothing to cut.** The NCRA figures should not be called "what an NCRA grader would give": the rule
  compares words only and counts a hyphen difference as two errors where the guide counts one.

---

## 1. Each engine's error rate under the two rules

Numerator: substituted, dropped and added words. Denominator: the reference's words after that rule's
normalizer. Pooled over every recording of a data set. Whole data sets, four engines. Benchmark figures
are the published ones (identical to `findings/recordings.csv` for 2,920 of 2,920). "OpenAI alone" is
OpenAI's normalizer on each whole text, with none of the project's rules (not even the "hm" rule), as a
leaderboard would run it. The NCRA rule is `ncra_tokens` with its defaults (no punctuation, fillers
dropped, yes and no sounds kept apart by spelling), on each whole text, lined up with `jiwer`.

| Data set | Engine | Benchmark rule | OpenAI alone | NCRA rule | NCRA minus benchmark |
|---|---|---|---|---|---|
| Supreme Court | Qwen3 | 4.12 | 4.54 | 5.18 | +1.06 |
| | Nemotron | 4.87 | 5.32 | 6.21 | +1.34 |
| | Parakeet | 5.47 | 5.91 | 7.52 | +2.04 |
| | Whisper | 5.52 | 5.90 | 6.14 | +0.62 |
| CORAAL | Nemotron | 12.16 | 12.53 | 12.99 | +0.83 |
| | Qwen3 | 12.75 | 13.17 | 13.97 | +1.22 |
| | Parakeet | 13.05 | 13.51 | 14.18 | +1.13 |
| | Whisper | 16.33 | 16.76 | 17.83 | +1.50 |
| EdAcc | Qwen3 | 10.85 | 10.95 | 12.28 | +1.43 |
| | Parakeet | 12.58 | 12.70 | 13.99 | +1.41 |
| | Nemotron | 12.73 | 13.43 | 13.93 | +1.20 |
| | Whisper | 13.24 | 13.42 | 14.62 | +1.38 |
| Earnings-22 | Nemotron | 10.48 | 10.95 | 11.84 | +1.36 |
| | Qwen3 | 10.78 | 11.13 | 11.97 | +1.19 |
| | Parakeet | 11.42 | 11.82 | 12.57 | +1.15 |
| | Whisper | 12.23 | 12.65 | 13.60 | +1.37 |

Orders, best first:

| Data set | Benchmark rule | NCRA rule |
|---|---|---|
| Supreme Court | Qwen3, Nemotron, Parakeet, Whisper | Qwen3, **Whisper, Nemotron, Parakeet** |
| CORAAL | Nemotron, Qwen3, Parakeet, Whisper | the same |
| EdAcc | Qwen3, Parakeet, Nemotron, Whisper | Qwen3, **Nemotron, Parakeet**, Whisper (0.15 and 0.06 points apart) |
| Earnings-22 | Nemotron, Qwen3, Parakeet, Whisper | the same |

Three things about the gap:

- **Part of it is the denominator.** The NCRA rule keeps "don't" as one word and joins number runs, so
  its reference has 2.3% to 4.1% fewer words. Counting only the extra errors over the benchmark's word
  count, the rise is 0.88 / 0.40 / 1.78 / 1.12 points on the Court (Qwen3 / Whisper / Parakeet /
  Nemotron), 0.65 / 0.77 / 0.55 / 0.30 on CORAAL, 0.93 / 0.79 / 0.85 / 0.64 on EdAcc and 0.92 / 1.05 /
  0.85 / 1.08 on Earnings-22.
- **Recording by recording** (`D-wer-per-recording.csv`): the best of the four engines differs between
  the two rules in 35 of 258 Supreme Court arguments, 33 of 271 CORAAL recordings, 3 of 76 EdAcc
  recordings and 21 of 125 Earnings-22 calls. Parakeet beats Whisper in 122 of the 258 arguments under
  the benchmark rule and in 16 under the NCRA rule.
- **The 95% bar.** Share of Supreme Court arguments at 5% error or less: Qwen3 77.5% under the benchmark
  rule and 50.4% under the NCRA rule; Nemotron 59.3% and 21.3%; Parakeet 34.1% and 1.9%; Whisper 29.5%
  and 15.9%.

A guard in the script: a whole-text normalizer deletes from an opening bracket to the next closing one,
so one stray bracket could delete a long stretch. I compared each text's NCRA token count with the same
text read 200 words at a time: the largest gap in any of the 5,840 texts is 10 tokens.

## 2. Where the two rules part (`D-disagreements.csv`)

Counted on short stretches (eight words or fewer a side) lined up under the benchmark rule. Errors as
points of word error rate, Qwen3 / Whisper / Parakeet / Nemotron.

| | Supreme Court | CORAAL | EdAcc | Earnings-22 |
|---|---|---|---|---|
| Benchmark counts nothing, NCRA counts an error | 1.02 / 0.64 / 1.96 / 1.31 | 1.14 / 1.41 / 0.97 / 0.74 | 1.07 / 1.18 / 1.04 / 0.97 | 1.45 / 1.63 / 1.39 / 1.61 |
| Benchmark counts an error, NCRA counts nothing | 0.02 / 0.00 / 0.01 / 0.01 | 0.01 | 0.00 | 0.09 / 0.03 / 0.10 / 0.11 |

The larger kinds in the first row:

| Kind | Supreme Court | CORAAL | EdAcc | Earnings-22 |
|---|---|---|---|---|
| Hyphens and compounds ("long term" / "long-term") | 0.40 / 0.23 / 0.30 / 0.50 | 0.11 / 0.20 / 0.12 / 0.08 | 0.07 / 0.15 / 0.10 / 0.02 | 0.63 / 0.75 / 0.57 / 0.62 |
| Same letters, joined or split ("healthcare" / "health care") | 0.06 / 0.04 / 0.06 / 0.09 | 0.19 / 0.17 / 0.17 / 0.17 | 0.13 / 0.10 / 0.12 / 0.20 | 0.17 / 0.15 / 0.25 / 0.26 |
| "it's" / "it is" and the other pronoun contractions | 0.11 / 0.10 / **0.73** / 0.10 | 0.04 / 0.04 / 0.03 / 0.03 | 0.11 / 0.12 / 0.11 / 0.12 | 0.05 / 0.05 / 0.04 / 0.05 |
| "'re", "'m", "'ve" | 0.10 / 0.08 / **0.53** / 0.08 | 0.05 / 0.05 / 0.04 / 0.04 | 0.18 / 0.16 / 0.16 / 0.20 | 0.11 each |
| "cause" / "because" | 0.00 | 0.19 / 0.22 / 0.16 / 0.04 | 0.00 to 0.11 | 0.00 |
| "gonna", "wanna" | 0.00 / 0.00 / 0.02 / 0.03 | 0.34 / 0.44 / 0.19 / 0.10 | 0.15 / 0.15 / 0.12 / 0.06 | 0.13 / 0.12 / 0.08 / 0.09 |
| Numbers | 0.06 / 0.03 / 0.04 / 0.11 | 0.03 / 0.08 / 0.05 / 0.04 | 0.16 / 0.24 / 0.18 / 0.06 | 0.18 / 0.24 / 0.20 / 0.29 |
| Section letters in parentheses | 0.13 / 0.08 / 0.14 / 0.25 | 0.00 | 0.00 | 0.00 |

The second row is almost all numbers and money on Earnings-22 ("$1.6 billion" against "1.6 billion
dollars", a fault of the benchmark rule described in part C) and the ".." tokens.

## 3. What is in the notebook

1. **The same test sentences through each normalizer** (181 sentences in 16 groups): OpenAI alone, the
   benchmark rule and the NCRA rule side by side, with a short note after each group. Then 68 test pairs
   with the errors each rule counts: the NCRA rule counts more on 20, fewer on 22, the same on 26.
2. **Real stretches** (24 printed of the 48 in `D-real-pairs.csv`): for each data set, three where the
   benchmark rule counts nothing and the NCRA rule counts an error, and three the other way, each with
   the reference, what the engine wrote, and both alignments. Then the disagreement tables above.
3. **Each engine's error rate under both rules**: the table in section 1, one chart (four panels, a
   solid bar for the benchmark rule and a hatched bar for the NCRA rule), the orders, and cautions.

## 4. Where the NCRA rule itself is weak (so its figures are read rightly)

- **Hyphens count double.** The guide (rule 15) counts "drop out" for "dropout" as one error. A word
  line-up counts one changed word and one missing word. "section-by-section" against "section by
  section" is 3 errors here. Hyphens and joined or split words together are the largest single part of the
  gap (0.2 to 0.9 points by data set and engine), so the NCRA figures are too high by up to about half
  of that.
- **Numbers it does not know.** "seventy two oh seven" is not read as 7207, "twenty six eighty a" is not
  "2680(a)", "fifty eight ninety" is not 5890, "six-hour" is not "6-hour". This charges the engines
  that write numbers in words (Nemotron most: 0.11 points on the Court against Whisper's 0.03).
- **Section letters.** "3553(e)" becomes "3553e" and an engine's "3553 e" stays two words: 0.08 to 0.25
  points on the Court.
- **Words only.** The guide also counts capitals "clearly needed" and required punctuation. The rule can
  keep sentence marks (`punctuation="sentence"`) but that was not run.
- **Fillers, false starts, "mm-hmm".** The guide is for dictated tests and is silent on them. The rule
  drops "uh", "um", "er", "hmm", "hm", "mm" and keeps each yes and no sound apart by spelling; those are
  the author's choices.
- **It reads the pronoun "one" as "1"** on both sides. Harmless, but it shows in the alignments.

## Could not check

- **Against a human grader.** Nobody has graded any of these transcripts by the NCRA guide, so how close
  the rule comes to a grader's count is unknown. The guide's own examples pass as tests; that is all.
- **The NCRA rule with punctuation counted** (`punctuation="sentence"` or `"all"`), or with fillers kept:
  not run. EdAcc's reference has no punctuation, so it could not have a figure.
- **Ranges.** The table is pooled rates with no resampling. I did not test whether the Supreme Court
  order under the NCRA rule (Whisper 6.14, Nemotron 6.21) is beyond chance; 0.07 points is surely not.
- **The short-stretch counts do not add up to the whole-recording gap** exactly: each rule lines a
  recording up its own way, and stretches over eight words a side are left out.
- **The real examples include Earnings-22 text** (twelve short stretches of reference and engine words).
  The project keeps Earnings-22 audio off the public site; whether short text excerpts in a notebook
  need the same care is for Noah to decide before the notebook goes anywhere public.
- **Whether the paper's sentence that the guide "counts a wrong acronym as three errors"** matches the
  guide: not re-read; `ncra.py` keeps an acronym against its expansion as written (rule 14) and the word
  line-up counts whatever number of words differ.
