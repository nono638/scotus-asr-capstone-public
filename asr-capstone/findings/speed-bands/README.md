# Hypothesis 13: the engines at the speeds court reporters certify at (2 Dec 2026)

An estimate with no test: `hypothesis-tests.md`, "Hypotheses 8 to 13". The bands were fixed
before anything was counted, from NCRA's skills-test speeds: 180, 200 and 225 words a minute
(Registered Professional Reporter) and 200, 240 and 260 (Registered Merit Reporter).

**In one paragraph.** Each of 3.3 million record words in the four Supreme Court terms gets a
speed, from the record words within 3 seconds either side of it. 61% of the words are at 180
words a minute or faster, 24% at 225 or faster, 10% at 260 or more. Every engine's error rate
climbs with speed (Qwen3: 2.2% under 180, 8.2% at 260 and over). **But on calm words, away
from interruptions and speaker changes, it hardly moves** (Qwen3 1.1% to 1.5%; every engine
under 2% in every band). Fast stretches are where people talk over each other, so the climb
is mostly crosstalk, not speed.

- Notebook: `notebooks/speed-13-certification-speeds.ipynb` (reads only this folder).
- Tool: `tools/speed_bands.py`, from the four-engine word tables on the 5090 laptop
  (`<scotus_corpus>/word-tables/four-engines-OT<year>.csv.gz`, built 2 Dec with
  `tools/word_table.py`, pivot Whisper, the line-up's runs).

| File | What |
|---|---|
| `counts.csv` | per recording and band: record words, calm words, words near a dash, each engine's wrong words (all, and calm only) |
| `bands.csv` | per band and engine: error rate with a 95% range from resampling recordings, and the band's share of the words; all four terms, each term, and calm words only |

A calm word has no reporter's dash within two words and is more than 10 words from a change
of speaker. About 64% of the words are calm.

## Limits

- **The calm-words figures were added after the first table was seen**, to check whether
  "fast" meant crosstalk. They explain the result; they were not planned.
- The direction was already known: the October error model has speaking rate in it (odds 1.4
  times higher for each extra word per second).
- Only the engines are measured. Nothing here compares an engine with a reporter at a speed.
- Six-second bursts, not the five minutes of sustained dictation a skills test asks for.
- The speeds come from state associations and study guides; NCRA's own page was not found.
- Wrong and left-out words are counted; added words are not. Benchmark rule.
