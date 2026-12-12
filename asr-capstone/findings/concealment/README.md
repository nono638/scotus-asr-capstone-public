# Do machines hide their errors better than people? Pilot (26 Nov 2026)

Tool and method: `tools/conceal_judge.py` (docstring); the math: `hypothesis-math.md`,
hypothesis 3. Sonnet 5.5, half-price batch, 800 questions, $0.87.

## Result, as run

| | Record "errors" | Engine errors |
|---|---|---|
| Hidden (judge did not point at it) | 78% (156 of 200) | 56% (112 of 200) |
| False alarms on the corrected passage | 15% | 8% |
| d' | 0.24 | 1.23 |

One-sided p for "engines hide more": 1.00 (z = -4.70). Taken at face value, the opposite of the
hypothesis. **It should not be taken at face value.**

## Why: the record's "errors" were often not errors

A record spot is where most engines disagree with the record. The pilot treated the record's
word as the error, but on the Supreme Court the judge flagged the *engines'* version, the
"corrected" passage, 32% of the time, against 6% for the record's. Reading those cases, the
record is plainly right in many: "comity" (engines "comedy"), "wholly" (engines "holy"),
"omission" (engines "admission"), "IEEPA" (engines "aipa"). Those are the engines' shared
errors, counted as record errors. A correct passage is, of course, "hidden": nothing is wrong
with it. So the record's hidden share is inflated by spots where the record was right.

Noah's listening agrees: in the negation strata the record alone was right about as often as
wrong.

## What the pilot does show

- The method works: the passages read naturally, the answers parse, and the judge points at real
  errors with sound reasons (e.g. "'comedy' makes no sense in the legal context").
- Reading text only, where the record and most engines disagree on the Supreme Court, the judge
  more often finds the engines' version wrong. That is a hint, not a test, and it fits the
  context-judge study (`findings/context-judge/`).

## What a valid test needs

Errors whose side is known, not presumed. The listening answers give that (`findings/whose-error/`):
a spot counts as a record error only where the listening says the record was wrong, and as an
engine error only where it says the engine was wrong. The pilot's design otherwise stands. The
$15-18 run on presumed errors was not sent.

## Confirmed errors only (26 Nov 2026, later)

`python tools/conceal_judge.py --set confirmed confirmed`, then `run --send`: the 49 spots Noah's
listening settled (35 record errors, 14 engine errors), each with its corrected twin, the
passage being the 45 seconds he reads for his second answer. 98 questions, $0.13. One-sided
Fisher's exact test (`hypothesis-math.md`), engines hide more:

| Which spots | Engine hidden | Record hidden | False alarms, engine / record | p |
|---|---|---|---|---|
| All confirmed | 10 of 14 (71%) | 19 of 35 (54%) | 7% / 0% | 0.22 |
| Without the non-words | 10 of 14 (71%) | 16 of 29 (55%) | 7% / 0% | 0.25 |
| Also without the steno strata | 10 of 13 (77%) | 11 of 14 (79%) | 8% / 0% | 0.71 |
| Negation strata only | 7 of 9 (78%) | 9 of 11 (82%) | 11% / 0% | 0.78 |

- **In the predicted direction, not significant.** The gap comes from the record's slip-like
  errors, which a reader catches: "statue" for "statute", "principal" for "principle", "once
  against", "sold cash position". Take those strata out and the two sides are level.
- **Negation errors are hidden whoever makes them:** about four in five of the confirmed negation
  errors went unnoticed, record and engine alike. A dropped or added "not" reads as fluent text.
- **Size.** To detect 70% against 55% (one-sided 5%, 80% power) takes about 130 confirmed errors
  per side. The strata were drawn for other questions, so the mix of kinds differs by side; a
  proper test draws both sides the same way.
