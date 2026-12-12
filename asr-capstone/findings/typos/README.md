# Typos in the human records (19 Nov 2026)

Noah asked whether human transcripts have typos that the engines do not, and suggested
the test: where the engines agree on a word and the record has a different word, it is
likely a typo. He added that the Supreme Court's records are written in steno, where a
slip gives the wrong *real* word from the steno dictionary, one key off, not a
misspelling. His example, found here: 16-1495 (City of Hays v. Vogt) has "grand
injuries" (37:27) and "grand injures" (56:02) where every engine wrote "grand juries".
In Plover's dictionary "juries" is SKWREURS and "injuries" SKWR*EURS.

Script: `tools/find_typos.py` (how spots are found and sorted is in its docstring).
Output: `summary.txt` (in git) and `candidates.csv` (ignored; rebuilt in about a minute).
Plover's dictionary is downloaded to `cache/` on first run.

## What it found

A candidate is a clean one-word swap: every engine wrote the same single word in place
of the record's, the words on either side match, no engine has an extra word next to
it, and neither side's word was joined to or split from a neighbour by the comparison.
20,748 across the four data sets. Most are not typos: 7,148 are the same word in another
form (an ending, a tense swap) and 5,603 are the same swap repeated in 3+ recordings (a
habit, e.g. "comity" heard as "comedy", where the record is right).

**Fixed 21 Nov 2026.** The first run (26,129 candidates) checked only that the words on
either side matched. About a fifth of its spots were artefacts of how the texts were
lined up, not swaps: "the country's doing" against the engines' "the country is doing"
was counted as "country's" written "is"; "all four of 'em" against "of them" as "of"
written "them"; the comparison's rule that joins "cash flow" into "cashflow" had read
the record's "the Re test" as "there test"; and the engines' "mark-to-market", split
into three words for comparing, was shown whole against the record's one word "market".
Noah's listening sample (`findings/whose-error/`) turned these up before any answers.

**Misspellings (not a known word, spelled within 2 of the engines' word, lower case so
not a name, not a cut-off word):**

| Data set | How the record was made | Count | Per 10,000 record words | Examples |
|---|---|---|---|---|
| Earnings-22 | typed | 68 | 0.69 | particpate, semicondutor, martket, bugdet, grwoth, megawats |
| CORAAL | typed | 106 | 0.65 | luxtury, familiy, ecstablishing, monoboly (some are cut-off words or dialect: buildi, heighth, worser) |
| Supreme Court | steno | 36 | 0.11 | mostly accepted variant spellings (empaneled, protestor, miniscule, forgoing); a few slips (leaches; "wide-boded" for wide-bodied is one too, but a hyphenated word is not a clean one-word swap since the 21 Nov fix) |
| EdAcc | typed | 0 | 0 | its 39 are all names |

So the typed records carry ordinary misspellings and the steno records almost none, as
Noah expected: steno output is made of dictionary words.

**Steno slips (real words, both 4+ letters, 0-1 steno keys apart, not another form of
the same word, not a repeated pair):** Supreme Court 176 (0.54 per 10,000 words). In a
reading of 20 drawn at random from the first run, about 8 look like genuine slips in the record ("the
[statue] itself" for statute, "a [different] between" for difference, "severs the
[length]" for link, "the important [think]", "the [stork] market", "independently of
[residents]"); the rest are the engines' mistakes (case names lower-cased: Moore, Katz,
Bryan), accepted variant spellings (flier, premiere) or unclear.

The steno distance alone does not pick out steno slips: after the same filters, pairs
one key apart are as common or more common in the typed data sets (CORAAL 0.80,
EdAcc 0.92, Earnings-22 2.64 per 10,000 words), because many ordinary word pairs are
close on the steno keyboard. It narrows the search; it does not decide.

## Limits

- Counts are floors. Only clean one-word swaps that every engine agrees on are seen; a
  typo next to another difference, or one an engine also got wrong, is missed.
- Plover's dictionary is one steno theory; a reporter's own dictionary differs.
- Nothing here has been checked by ear yet. The next step is a sample of each group for
  Noah to listen to, which turns these into rates with a known error.
