# The error model in all four terms, today's four engines (2 December 2026)

**An update of a known result, not a new finding.** `../three-engines-by-term/` fitted this
same model on every term in October with Qwen3, Whisper and Parakeet. This is that fit run
again, unchanged (`tools/error_model.py`), on word tables rebuilt with the line-up's current
runs: Nemotron added, Qwen3's -reread, Parakeet's -guarded and Whisper's W1 transcripts
(`<scotus_corpus>/word-tables/four-engines-OT<year>.csv.gz`, `tools/word_table.py`, pivot
Whisper). 258 arguments, 3.3 million record words, 13.1 million word-engine pairs. Qwen3 is
the baseline engine.

It was first planned as "hypothesis 11", a prediction for terms the model had never seen.
That was withdrawn the same day: the October fit already covered them
(`hypothesis-tests.md`, "Correction, 2 Dec 2026").

## Nothing moved much

Odds ratios over all four terms, with October's beside them:

| Condition | Against | Four engines, 2 Dec (95% interval) | Three engines, 23 Oct |
|---|---|---|---|
| Legal term | ordinary content word | **10.0** (7.9-12.6) | 12.2 |
| First word after a speaker change | 10+ words from one | **5.8** (5.6-6.1) | 5.6 |
| Reporter's dash within two words | none | **5.8** (5.6-6.0) | 6.3 |
| Name | ordinary content word | **5.6** (5.1-6.1) | 5.9 |
| 1-3 words after a speaker change | 10+ words from one | 3.6 | 3.7 |
| Filler or repeated word within two words | none | 2.8 | 2.9 |
| Whisper | Qwen3 | 1.6 | 1.6 |
| 4-10 words after a speaker change | 10+ words from one | 1.5 | 1.5 |
| Number | ordinary content word | 1.5 | 1.9 |
| Parakeet | Qwen3 | 1.4 | 1.5 |
| Each extra word per second | | 1.4 | 1.4 |
| Nemotron | Qwen3 | 1.25 | (not in it) |
| Spoken by a justice | by counsel | 1.1 | 1.1 |

By term (legal term; dash; first word after a speaker change; name):

| | OT2010 | OT2017 | OT2021 | OT2025 |
|---|---|---|---|---|
| Legal term | 11.2 | 12.1 | 9.8 | 8.0 |
| Reporter's dash | 4.7 | 6.3 | 6.6 | 5.9 |
| First word after a speaker change | 5.1 | 6.1 | 5.8 | 6.5 |
| Name | 4.4 | 5.0 | 6.2 | 6.7 |

McFadden pseudo R-squared beyond a model that knows only the recording:

| | OT2010 | OT2017 | OT2021 | OT2025 | All four |
|---|---|---|---|---|---|
| Engine only | 0.002 | 0.003 | 0.003 | 0.003 | 0.003 |
| Conditions only | 0.161 | 0.235 | 0.229 | 0.222 | 0.211 |
| Both | 0.163 | 0.238 | 0.233 | 0.226 | 0.214 |

The conditions account for about 78 times as much as the engine over all four terms
(0.2106 against 0.0027); October's figure was 71.

## Reading it

- The order is the same as in October, and every condition points the same way in every
  term. Legal terms and numbers came down a little, which may be the repaired transcripts,
  the fourth engine, or both; this fit cannot say which.
- The legal-term ratio rests on a list made from terms the engines were already known to
  mishear (`crowd.LEGAL_TERMS`), so its size is partly built in.
- **The site's "What makes a word go wrong" still shows the October three-engine figures.**
  Whether to move it to these is Noah's call.

Files: `odds-ratios-<term>.csv`, `error-rates-<term>.csv`, `variance-explained.csv`, as in
`../three-engines-by-term/`.
