# Do the record's errors change the meaning less than the engines'? (22 Nov 2026)

Noah's hypothesis: human stenographers and transcribers, though imperfect, take care not to
insert meaning or negate a sentence; for an engine that is one of several kinds of error.

Tool: `tools/error_meaning.py` (how spots are found and scored is in its docstring).
In git: `summary.txt`, `record-vs-engines.csv`, `by-side.csv`, `by-kind.csv`,
`by-source.csv`. Not in git (rebuilt): `spots-all.csv.gz` (find, about a minute) and
`scored.csv.gz` (score, about 45 minutes on the processor), `flagged.csv.gz` (clean).

## What was compared

- **Record spots:** more than half of the engines make the same one-token change against
  the record (a swap, or a token the record lacks or has extra), with the tokens either
  side matching. 75,507 after the filters.
- **Engine spots:** one engine makes a one-token change, and more than half of the other
  engines wrote exactly the record there. 178,659 after the filters.
- **Scored as minimal pairs:** the same stretch of about 12 record tokens, once with the
  lone side's token and once with the majority's, so both kinds are measured alike:
  EmbeddingGemma distance; "moved" (past the project's line, 0.0917, or a contradiction);
  a negation word on one side of the disputed token only; and for those, the NLI model's
  contradiction check. Negation and contradiction cover every spot; the distance covers a
  sample (8,000 record spots per data set, 2,000 per engine per data set), weighted back.

## Results (record against all engines pooled; 95% range from resampling recordings)

| Data set | Mean distance | Median distance | Moved | Negation word | Contradicts, per 10,000 |
|---|---|---|---|---|---|
| Supreme Court | **0.024** vs 0.030 | 0.013 vs 0.016 | **4.6%** vs 6.8% | 1.10% vs 1.21% | 76 vs 77 |
| CORAAL | **0.034** vs 0.049 | 0.019 vs 0.030 | **8.9%** vs 16.4% | **1.32%** vs 1.70% | **67** vs 97 |
| EdAcc | **0.031** vs 0.036 | 0.015 vs 0.017 | **8.3%** vs 11.7% | 1.56% vs 1.83% | 103 vs 107 |
| Earnings-22 | 0.028 vs 0.027 | 0.012 vs 0.012 | 7.0% vs 6.8% | 0.57% vs 0.64% | 38 vs 37 |

Bold: the record is lower and the range for the gap excludes zero (`record-vs-engines.csv`).

- **Size of the meaning change: partly supported.** On three of four data sets the
  record's disputed changes move the meaning less. The gap is mostly in swaps: an
  engine's lone swap moves the meaning more often than the record's (CORAAL 23% vs 12%,
  EdAcc 19% vs 12%, Supreme Court 9% vs 6%). Earnings-22 shows no difference.
- **Negation and contradiction: not supported, except on CORAAL.** Per disputed spot the
  record carries a negation change about as often as an engine does, and contradicts the
  majority about as often, on the Supreme Court, EdAcc and Earnings-22.
- Leaving out word forms and repeated changes (habits and house style) raises every
  distance; the record stays lower except on Earnings-22.

## Cleaned (`python tools/error_meaning.py clean`; `clean-summary.txt`, `clean-*.csv`)

Spots left out of **both** sides alike, where the text cannot say whose error it is:
dialect (inside a dialect feature the CORAAL record kept, from `find_edits.py`); conventions
("quote"/"unquote", which the reporter writes as quotation marks; "'em" for "them"); names
(a capitalised word mid-sentence on either side); an answer word or backchannel added or
dropped on its own ("yeah", "okay", "No,": punctuated or at a turn edge); and overlapping
speech (CORAAL and EdAcc, where turns are timed). Negation is narrowed to **clause
negation**: "not", "never", "nothing", "no" inside a clause, but not an answer "No,".

| Data set | Left out, record / engines | Mean distance | Moved | Clause negation | Contradicts, per 10,000 |
|---|---|---|---|---|---|
| Supreme Court | 13% / 15% | **0.022** vs 0.028 | **4.2%** vs 6.4% | 0.73% vs 0.86% | 58 vs 65 |
| CORAAL | 16% / 17% | **0.035** vs 0.048 | **9.0%** vs 15.6% | **0.77%** vs 1.04% | **56** vs 80 |
| EdAcc | 3% / 7% | **0.031** vs 0.037 | **8.4%** vs 12.2% | 1.40% vs 1.40% | 95 vs 91 |
| Earnings-22 | 5% / 9% | 0.027 vs 0.027 | 7.0% vs 6.7% | 0.37% vs 0.40% | 30 vs 25 |

The cleaning took out about the same share of each side, and the picture did not change:
the record's disputed changes move the meaning less on three data sets; clause negation and
contradiction are about the same except on CORAAL. (The first draft of this README said
the polluting spots pushed the record's negation rate up; they turned out to hit both
sides about equally, so that was wrong.)

## Why this does not settle it

- **What is left needs ears.** After cleaning, 347 record-side contradictions remain
  (Supreme Court 115, CORAAL 122, Earnings-22 61, EdAcc 49). A reading of 25 Supreme Court
  ones by text: a few look like the record's slips ("so you have objection" for "no
  objection"; "if you **not** to make" for "want", a likely steno slip), several look like
  the record is right and the engines missed a word ("Justice Breyer? Nothing?"), and most
  could go either way ("Congress can / can't dictate"). Text cannot sort these, and a
  language model judging from text would be guessing the same way.
- **A record spot is where the record is disputed, not where it is wrong;** the engine side
  has the mirror problem (a lone engine is sometimes right), though a lone engine against
  the record and most other engines is far more often wrong.
- Per disputed spot is not per word. The Supreme Court record has 22,697 disputed spots;
  a single engine's lone changes number 11,916 to 22,426, so per word the record is not
  disputed less often than one engine is. That too mixes real slips with style.
- **Next: Noah listens.** 40 record-side and 40 engine-side clause-negation contradictions
  were added to the blind page on 22 Nov (`tools/whose_error.py`, strata negation_record
  and negation_engine). Each answer says who was right, which turns the two rates into
  real error rates.
