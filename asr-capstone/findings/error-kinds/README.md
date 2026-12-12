# Hypothesis 2: do people and engines make different kinds of errors? (26 Nov 2026)

Tool: `tools/error_kinds.py` (its docstring has every rule). Plan: `hypothesis-tests.md`.
Formulas: `hypothesis-math.md`, hypothesis 2. Free: it ran on the processor, about 30 minutes
for GPT-2 to score 237,252 passages and 18 minutes for the permutations.

**Noah's hypothesis.** A person's transcription errors are mostly slips (a mis-stroke, a typo).
An engine's are more often a language model's guess: a fluent, likely word in place of what was
said.

**The answer, on the planned tests.** The two sides' errors do differ in kind on every data set,
but on the Supreme Court, the main test, not in the predicted way. The court reporter's record has
*fewer* slips than the engines, and its lone words are *more* often the likely word, not less. On
the three typed data sets the "likely word" part goes the predicted way, and on CORAAL the slip
part does too.

## Correction, 30 Nov 2026: "one steno key off" is no longer a slip

Noah: "plover is just one dictionary. Stenographers use many dictionaries. That's not a reference
dictionary. Each dictionary for each court reporter is unique. And some steno is spelled by sound,
but some are psuedo random short forms." Being one key apart in Plover's dictionary says little
about what was one key apart on a given reporter's machine. It misses slips on a reporter's own
briefs (short forms), and it catches sound-alikes ("counsel"/"council"), since much of steno is
written by sound. Only the reporter's raw steno notes, which we don't have, could show a real
mis-stroke.

So **slips are now "not a word" and "one letter off" only**: neither depends on anyone's steno
dictionary. The label is renamed **"close in Plover"** and kept only as a description. A pair that
is both one letter off and close in Plover now counts as one letter off. The tool was rerun the
same way (same shuffles, same GPT-2 scores). The first run's files are in
`superseded-plover-slips-2026-11-30/`; `counts.csv`, `tests.csv` and `summary.txt` here are the
corrected run. **The tables further down are the first run's**, kept for the record.

Corrected slip results (record vs engines, share of each side's spots):

| Data set | Slips, record vs engines | p (Holm) | Before the correction |
|---|---|---|---|
| **Supreme Court** | 4.7% vs 6.2% | 1.00 | 6.7% vs 9.4%, 1.00 |
| CORAAL | 4.8% vs 3.5% | **0.0004** | 6.4% vs 5.2%, 0.0004 |
| EdAcc | 5.1% vs 4.4% | 0.07 | 6.9% vs 6.3%, 0.31 |
| Earnings-22 | 5.3% vs 7.7% | 1.00 | 7.3% vs 9.3%, 1.00 |

Supreme Court range: -1.5 points [-2.0, -0.9]. The mix of kinds barely moves (V 0.156, 0.267,
0.238, 0.094), and the more-likely-word test doesn't use these labels, so it is unchanged. **The
conclusions stand:** not supported on the Supreme Court; on the typed data sets the likely-word
part holds on all three and the slip part on CORAAL. EdAcc's slip result moves closer (raw p 0.02)
but still misses after Holm.

In the listening check, the 12 heard record errors labelled "close in Plover" split 5 slips, 5
mishearings and 2 other: the label can't tell a slip from a mishearing, which agrees with the
correction.

## What was tested

221,338 spots from the meaning study (`findings/error-meaning/`), after its cleaning: places where
one side, the record or a single engine, has a different word from the rest. The lone side's
word is taken as the error. **That is presumed, not heard** (see "The bias" below).

Every spot gets one kind, by the same rules for both sides:

| Kind | What it means |
|---|---|
| not a word | the lone word is not a known word; the right one is, spelled within 2 letters |
| one steno key off | both real words, 4+ letters, one key apart in Plover's steno dictionary |
| one letter off | both real words, one letter apart, not sounding alike |
| word form | the same word in another form ("say"/"said", "cost"/"costs") |
| other swap | any other swap of one real word for another |
| omitted / added | a word missing or extra |

The first three are the **slips**. A *known word* is in Plover's dictionary or was written by at
least two different transcripts three or more times. Every transcript counts, the record and each
engine, so neither side vouches for its own spellings.

## The results (first run, 26 Nov; slips then included "one steno key off")

Share of each side's spots, Supreme Court:

| | Spots | Not a word | One key off | One letter | Word form | Other swap | Omitted | Added |
|---|---|---|---|---|---|---|---|---|
| Record | 19,744 | 1.6% | 2.2% | 2.9% | 18.4% | 25.5% | 18.2% | 31.2% |
| Engines | 53,798 | 2.4% | 3.5% | 3.4% | 12.9% | 26.0% | 30.2% | 21.5% |

All four data sets are in `counts.csv` and `summary.txt`. Each p-value comes from 10,000
shuffles of the side labels within each recording, so the smallest possible p is 0.0001. "Holm"
is the p-value corrected for testing four data sets.

| Data set | Mix of kinds: p (Holm), V | Slips, record vs engines | p (Holm) | Engine's word the likelier, engines vs record | p (Holm) |
|---|---|---|---|---|---|
| **Supreme Court** | 0.0004, V = 0.16 | 6.7% vs 9.4% | 1.00 | 38.3% vs 45.3% | 1.00 |
| CORAAL | 0.0004, V = 0.27 | 6.4% vs 5.2% | **0.0004** | 42.8% vs 33.7% | **0.0004** |
| EdAcc | 0.0004, V = 0.24 | 6.9% vs 6.3% | 0.31 | 43.6% vs 40.5% | **0.006** |
| Earnings-22 | 0.0004, V = 0.09 | 7.3% vs 9.3% | 1.00 | 39.8% vs 36.3% | **0.0004** |

Ranges, from resampling whole recordings 2,000 times (95%): on the Supreme Court the slip
difference is -2.7 points [-3.4, -2.0] and the likely-word difference -7.1 points [-8.6, -5.5].
Both ranges sit wholly on the wrong side of zero.

- **The mixes differ everywhere.** V, Cramér's measure of size, is small to medium (0.09-0.27).
  Most of it is omitted against added words: the record has more words the engines all left out,
  mostly small words such as "a", "and", "the", "it". Without the swaps that recur in 3+
  recordings, V falls to 0.09-0.16.
- **Slips.** Predicted to lean toward the record. They do only on CORAAL (and on EdAcc without
  the recurring swaps, p = 0.02 before correction). On the Supreme Court and Earnings-22 the
  engines have more.
- **The more likely word.** For each swap, GPT-2 scored the whole passage once with each word.
  The prediction is that an engine's wrong word more often makes the passage more likely. It
  does on the three typed data sets, significant after Holm on all three. On the Supreme Court
  it is the other way round.
- **Stenographer against typists.** The Supreme Court record's mix differs from the other three
  records' (p = 0.0001, whole recordings shuffled), but barely: V = 0.05. Its share of
  one-key-off swaps is the same as the typists' (2.2%). Steno slips don't stand out in the text.

## Why the Supreme Court goes the other way: what the word pairs show

Exploratory, read after the planned tests had run.

- **"One key off" catches homophones.** The engines' top one-key-off pair is "council" for
  "counsel" (467 times); then come "precedence"/"precedents", "semen"/"seamen" and
  "holy"/"wholly". Those are an engine choosing the wrong word that sounds the same: Noah's
  language-model guess, counted as a slip. With sound-alike pairs (Metaphone codes match) taken
  out, the Supreme Court record still has fewer slips (4.5% vs 6.3%), so this doesn't reverse
  the result.
- **Many record "errors" are the engines' shared errors.** The record's top one-key-off pair is
  "comity", where the engines wrote "comedy" (64 times). Its top non-words include "Huston" (a
  name) and "benefitted" (a correct spelling). And among the record's "more likely" swaps is
  "except", where the engines wrote "accept". In each of these the record is right. The record
  is blamed because the engines agree with each other.

## The bias, and what it means for the answer

A record spot is one where most engines disagree with the record, and some of those are the
engines' shared errors. How many isn't known for the whole set. In the record strata Noah has
finished, the record was clearly wrong in 34 of 64 and clearly right in 7, with 5 both right
and 18 that couldn't be told. Those strata were drawn to find likely record errors, so the
share of shared engine errors among all record spots is probably higher. The plan expected
this to blur the difference and so work against finding one. On the Supreme Court it does more
than blur. Where
the engines share a mishearing of a legal word ("comity", "except", "wholly"), the record's
correct word is labelled its error. That makes the record look less slip-prone and more fluent
than its real errors are. The text alone can't separate the two; only listening can.

So, stated plainly: **on the presumed errors, hypothesis 2 is not supported on the Supreme Court
and partly supported on the typed data sets.** The likely-word direction holds on all three and
the slip direction on CORAAL. A test of the record's *real* errors needs heard spots.

## The listening check

The same labels on the 49 spots Noah's listening settled (`listened.csv`): 35 record errors and
14 engine errors. Of the record errors he called a slip or a mishearing, the labels agree like
this:

| Label | He heard a slip | He heard a mishearing | Other |
|---|---|---|---|
| not a word | 3 | 0 | 0 |
| one letter off | 1 | 0 | 0 |
| one steno key off | 6 | 5 | 2 |
| other swap | 1 | 4 | 0 |
| more than one word | 2 | 3 | 0 |

"Not a word" is reliable. "One steno key off" is a coin toss between a slip and a mishearing.
The spots were drawn from strata chosen for other questions (several of them from the typo
groups, for the record only), so the two sides' mixes here can't be compared with each other.

## Files

- `counts.csv`: spots by data set, side and kind.
- `tests.csv`: every statistic and p-value, with Holm's correction.
- `summary.txt`: the tool's own report.
- `listened.csv`: the labels on the 49 heard spots.
- `cache/` (not in git): word counts and the GPT-2 scores (`gpt2-scores.csv.gz`). Remade by
  running the tool.
