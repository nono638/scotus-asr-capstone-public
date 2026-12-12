# Items 2 and 3: sound-alike words, and the record against the engines

Audited 10-11 December 2026. Scripts: `tools/audit_overnight_record_vs_engines.py` (reads the
CSVs under `findings/`) and `tools/audit_overnight_combine_today.py` (applies the frozen rules to
today's saved line-ups; writes only here). Tables: `findings/overnight-audit/02-*.csv` and
`03-*.csv`. No GPU, no paid call, no judge run, nothing existing edited.

## Summary

- **Every figure matches its CSV.** 4.8 against 11.6, 4.7% against 6.2%, and every hypothesis 8,
  9, 9b and 14 figure recompute exactly. **None of them is in `paper.md`, `paper-claude.md`,
  `outline.md` or a figure caption, and none is on a site page.** They live in
  `hypothesis-tests.md`, the two technical records, three findings READMEs, the notebooks and one
  line of `site-decisions.md`. So nothing in the paper changes; the wording below is for the
  technical record and for anything Noah adds to the paper.
- **4.8 against 11.6 holds on the Supreme Court, with changed wording.** It is a language model's
  reading of text (Qwen 3.8), not a count by a person. 11.6 is the mean of four engines' rates and
  Parakeet alone (21.4) lifts it; the other three are 6.9 to 9.1. About 30 of the record's 79
  "wrong picks" are accepted spellings ("adviser" / "advisor"), not wrong words. With those out the
  record is lower still (3.1 against 10.1).
- **4.7% is not an error rate.** It is the share of the record's 19,744 *presumed* one-word
  differences that a spelling rule labels "not a word" or "one letter off". No document calls it
  the record's error rate, but `site-decisions.md` and the technical record word it loosely. And
  "the record has fewer slips than the engines" is Parakeet's doing: against the other three
  engines pooled it is 4.7% against 4.8%, a tie.
- **Hypothesis 9's "not supported on the Supreme Court" is stale.** It failed because of three
  confirm-half arguments where Nemotron's transcript had holes. Those holes were left by the
  project's own splice gap and were repaired on 8 December. On today's line-ups the same frozen
  line passes (off by 0.56 against the average's 0.83, p 0.0001). This is a recount after the
  fact, not the planned test.
- **"The court record beat the engines" appears nowhere in those words.** The nearest is "more
  than twice as reliably" for sound-alikes. The evidence supports one narrow thing on one data set
  and the opposite on two others. Hypothesis 8 never compares anything with the record: the
  record is the yardstick, so "fewer errors" means "closer to the record".

---

## Item 2. Hypothesis 4, sound-alike words: "record 4.8, average engine 11.6 per 100,000 words"

### 1. Where it is claimed

- `hypothesis-tests.md` line 570 (results table): "wrong picks per 100,000 words: record 4.8,
  average engine 11.6; 2.4 times [1.9, 3.1]", p 0.0001, Holm 0.0003, "**Supported**". Lines
  574-580 give the controls, the two side checks and the replications. Plan: lines 367-420.
  What the explore half changed: lines 536-548.
- `technical-record-internal.md` section 3.3, row H4 (line 202), the same figures; section 2
  table (line 140): "1 of 6 supported (H4, Supreme Court only; reverses on two replications)";
  section 3.2 RQ6 (line 189); section 9 items 6 and 8. `technical-record.md` has the same rows.
- `findings/human-value/README.md`: "the court reporter's record picks the right sound-alike word
  more than twice as reliably as the average engine". `notebooks/human-value-4-sound-alikes.ipynb`
  has the same sentence.
- **Paper drafts: not there.** `paper.md`, `paper-claude.md` and `outline.md` do not mention
  sound-alikes, 4.8 or 11.6.
- **Site: not there.** Only `site/data.html` lists the files (`human-value/result-h4.csv` and so
  on). No page states the figure. `tools/site_stats.py` does not compute it.

### 2. The numerator: what was counted, and by what

Three steps, two of them rules and one a language model.

1. **Finding the spots: a Python rule.** `tools/human_value.py`, function `one()` (lines 274-303).
   A spot is a place where the record and at least one engine differ by exactly one word (a
   one-for-one swap in that engine's line-up against the record) and the two words sound alike.
2. **"Sound alike": a pronunciation dictionary, by rule.** `human_value.says()` and
   `sound_alike()` (lines 100-114). Two different words of two or more letters whose **first**
   pronunciation in the CMU Pronouncing Dictionary (the `cmudict` package) is the same, stress
   marks removed. No fixed list, no judge, no person. Because it is the dictionary's say-so, it
   also catches one word in two spellings ("til" / "till", "adviser" / "advisor", "dyke" / "dike").
3. **Who was wrong: a language model reading text.** `tools/human_value_judge.py`. Qwen 3.8
   (`qwen3.8:27b` through Ollama, thinking off, on the laptop, 1 Dec 2026 12:56 to 14:22, 1,255
   answers). It sees about 45 seconds of **one engine's** words either side, the record's own line
   (8 words either side) with the word blanked, every other use of either word shown as `[?]`,
   and the two words as A and B in a random order. It does not see which transcript wrote which.
   It answers A, B, `same_word` or `cannot_tell`. Median prompt 570 tokens.
4. **Turning answers into wrong picks: a rule.** `human_value_tests.h4_wrong()`. If the judge
   picked the other word, the record gets one wrong pick, and so does every engine that wrote the
   record's word there. If the judge picked the record's word, every engine that wrote the other
   word gets one. `same_word` and `cannot_tell` count for nobody.

**So an error is not charged to the record because the engines agree against it.** That is the
rule in hypotheses 2, 5, 6 and 7, not here. Here one engine disagreeing is enough to make a spot,
and the judge decides. **Noah did not check any of these answers, and nobody listened.** The
only check on the judge is its 200 controls (below).

Counts behind the Supreme Court figures (`02-soundalike-recomputed.csv`):

| | Wrong picks | Per 100,000 record words |
|---|---|---|
| The record | 79 | 4.85 |
| Nemotron | 112 | 6.87 |
| Qwen3 | 145 | 8.90 |
| Whisper | 149 | 9.14 |
| Parakeet | 349 | 21.42 |
| Mean of the four engines | | **11.58** |

The judge's answers on the Supreme Court's 604 spots: the record's word 453, the other word 79,
same word 12, cannot tell 59.

### 3. The denominator

- **The whole confirm half, no sample.** 361 recordings: Supreme Court 128 (1,629,552 record
  words), CORAAL 134 (834,588), EdAcc 38 (162,010), Earnings-22 61 (481,445). The halves were
  drawn at random within each part of each data set, seed 1201 (`halves.csv`).
- Every spot found was judged, except spots flagged as a name. Supreme Court: 1,519 found, 915
  left out as names, 604 judged. CORAAL 619 / 252 / 367. Earnings-22 368 / 194 / 174. EdAcc
  110 / 0 / 110.
- **Pooled, not a mean of recordings.** Each rate is all wrong picks over all record words
  (`human_value_tests.paired()`, `pooled = counts.sum() / w.sum()`). "Average engine" is the
  plain **mean of the four engines' pooled rates**, not a sum (the sum is 46.3) and not weighted.
  The p-value is from something else: the mean of per-recording differences (11.28 against 4.40),
  10,000 sign flips. The range on the ratio resamples recordings.
- For comparison: the median recording has 0 for the record and 7.6 for the average engine. 80 of
  the 128 arguments have no record wrong pick. The record is lower in 91 arguments, higher in 14.

### 4. Whether code backs it

**Matches.** `human_value_tests.h4("confirm")` run again gives record 4.8480, average engine
11.5829, ratio 2.389, p 0.0001, the same as `result-h4.csv` to every digit, on all four data
sets. The side checks match too: each pair once per recording 3.87 against 7.47; without
"counsel" / "council" 4.79 against 8.93. Controls: 175 right, 8 wrong, 10 same word, 7 cannot
tell, so 95.6% of the 183 decided (Supreme Court 97 of 101; CORAAL 38 of 40; Earnings-22 26 of
27; EdAcc 14 of 15).

**Not stale.** On today's line-ups (after the 8 Dec repair of Nemotron) the 604 spots are the
same 604, two engine cells changed, and no rate moved (`02-soundalike-today.csv`).

### 5. What the audit found beyond the match

**(a) Parakeet carries a large part of 11.6.** 130 of Parakeet's 349 wrong picks are "council"
for "counsel". Without Parakeet in the average the engines are 8.3 and the ratio 1.7 (range 1.3
to 2.3), p 0.0002. Each engine taken alone is still above the record (my own sign-flip tests, not
planned: Nemotron 1.42 times, p 0.006; Qwen3 1.84, p 0.006; Whisper 1.89, p 0.0002; Parakeet
4.42, p 0.0001). So the direction does not depend on Parakeet. The size does.

**(b) About 30 of the record's 79 wrong picks are spelling variants, not wrong words.** The
judge was told to answer `same_word` for these and often picked a side instead: "adviser" /
"advisor" and plurals (9), "combatting" / "combating" (3), "flier" / "flyer" (3), "forgo" /
"forego" (3), "empaneled" / "impaneled" (2), "benefitted" / "benefited" (2), "moneys" / "monies"
(2), and singles. `hypothesis-tests.md` line 579 says this happened but not how much. With a
hand list of 40 variant pairs left out for both sides (my list, in the script, checked by nobody
else): **record 3.1, average engine 10.1, ratio 3.3 (2.4 to 4.9)**. So the published figure
understates the record on the Supreme Court. (`02-soundalike-sensitivity.csv`)

**(c) The name filter only ever looks at the record's word.** The plan says names, "a
capitalised word mid-sentence", are left out. The code (`human_value.capital()`, used at line 299)
tests both raw words, but every engine word in the line-up starts with a space, so the test
never fires for an engine. In the file all 2,616 engine words start with a space and none is
flagged. Two effects. Spots are dropped whenever the record's word has a capital, including at
the start of a sentence ("Counsel," against "Council," 56 times, which would mostly have been
engine errors). And 242 spots are kept where only the engine wrote a capital ("counsel." against
"Council." 137 times). Leaving those 242 out: 4.7 against 9.1, ratio 1.9, p 0.0001. EdAcc's
record is all capitals, so nothing there is ever a name. This does not overturn the result. It
is a difference between the plan and the code that the record does not mention.

**(d) Both corrections together:** record 2.9, average engine 7.7, ratio 2.6 (1.9 to 3.9), p
0.0001; without Parakeet 2.9 against 6.3, ratio 2.1. The claim "the record is lower" survives
every version I tried. The numbers 4.8 and 11.6 are one reasonable version among several.

**(e) The judge's own mistakes.** It picks the wrong word in about 4.4% of decided controls. If
that holds for the disputed spots, about 18 of the record's 79 Supreme Court wrong picks are the
judge's errors and the true count is nearer 61. On the other data sets the correction is under 2.
This also points toward the record on the Supreme Court. It is rough: the controls are places
where every transcript agreed, which are easier than disputed ones.

**(f) The judge is from the same maker's family as one engine** (Qwen 3.8 judging Qwen3-ASR,
among others). On the Supreme Court the judge sided with the word Nemotron wrote in 77% of the
spots where Nemotron took a side, Qwen3 70%, Whisper 69%, Parakeet 29%. Qwen3 is not favoured
over Nemotron here. I did not test it further; the project's own plan 2 (7 Dec) covers the
severity judge, not this one.

### 6. Why it reverses off the Supreme Court

Published (all match): CORAAL record 16.4 against engines 10.6 (ratio 0.65, range 0.51 to 0.82);
Earnings-22 15.4 against 9.4 (0.61, 0.44 to 0.89); EdAcc 17.3 against 21.8 (a tie, 0.66 to 2.29).

Per engine, per 100,000 words:

| Data set | Record | Nemotron | Qwen3 | Whisper | Parakeet | Others |
|---|---|---|---|---|---|---|
| Supreme Court | 4.8 | 6.9 | 8.9 | 9.1 | 21.4 | |
| CORAAL | 16.4 | 10.2 | 9.8 | 7.4 | 15.0 | |
| Earnings-22 | 15.4 | 6.4 | 8.1 | 8.7 | 14.3 | |
| EdAcc | 17.3 | 11.1 | 21.6 | 29.6 | 30.9 | Canary 19.8, Granite 17.9 |

What the data show, most likely reason first:

1. **The typed records really do have more wrong sound-alikes.** The record's rate is three
   times higher off the Supreme Court (15 to 17 against 4.8), while the engines' rates are about
   the same everywhere except EdAcc (9 to 11). The pairs are ordinary typing confusions: on CORAAL
   "to" / "too" 21 times, "no" / "know" 13, "breaks" / "brakes" 6, "passed" / "past" 6; on
   Earnings-22 "principle" / "principal" 11, "defer" / "differ" 5, "lead" / "led" 3. At these
   spots the engines mostly agree with each other against the record: on CORAAL all four engines
   wrote the other word in 42 of the 137, on Earnings-22 in 38 of 74; on the Supreme Court in 25
   of 79. So the reversal is mostly the reference transcripts being typed by people who are not
   court reporters and not proofread to the Court's standard. **[my reading]** A stenographer
   writes "to" and "too" with different strokes on purpose and the Court's transcript is
   proofread; a typist types what comes. The data fit that. They do not prove it.
2. **Spelling variants inflate the record's count, most on CORAAL.** 122 of CORAAL's 367 spots
   are on a variant pair, 80 of them "til" / "till". The judge called "til" / "till" the same word
   46 times, picked a side 26 times and could not tell 8 times. "dyke" / "dike" is charged to the record 17 times, in four
   interviews from one town (Princeville, where a dike is the subject). With my variant list out,
   CORAAL is 11.7 against 8.7 (ratio 0.74, range 0.57 to 0.96): **still reversed, but smaller.**
   Earnings-22 barely moves: 13.9 against 8.3.
3. **The judge reads standard written English.** It is told the CORAAL speaker speaks African
   American English, but a pick such as "passed" over "past" can follow the grammar of the
   standard variety. I could not measure how much of the CORAAL count this is.
4. **EdAcc is too small to say.** 110 spots, 28 record wrong picks, range 0.66 to 2.29.

So the hypothesis-tests wording, "a finding about the Court's reporters on legal speech, not about
human transcribers in general", is right, and if anything too soft: on two of three other data
sets the human transcript does worse than the engines by this measure.

### 7. Is it a fair comparison?

Fairer than the other record-against-engine tests, with two real limits.

- **The detection rule is nearly even.** A wrong sound-alike by the record is found when at least
  one of four engines wrote the other word. A wrong one by an engine is found when the record
  wrote the other word, or when another engine did. What is missed, for everyone alike: places
  where the record and every engine wrote the same wrong word. The record gets four chances to be
  caught and each engine about four too (the record plus three engines). This is not the "only
  when the engines agree against it" problem of hypotheses 2, 5 and 6.
- **Limit 1: the referee is a language model reading text.** It leans to the common word and the
  common spelling, as the engines do. The plan says so (lines 414-416). On the Supreme Court this
  works against the record, so the result is the safer for it. Off the Supreme Court it works
  against the record too, which is part of why the reversal should be stated with less confidence
  than the Supreme Court result.
- **Limit 2: "the audio holds no information" is the dictionary's claim.** The pairs are alike in
  the dictionary's first pronunciation. Some are not alike in every accent or in careful speech
  ("defer" / "differ", "aired" / "erred"). For those, listening could settle what the text judge
  guessed.
- **The record's spelling and the judge's context.** The judge sees the record's own line around
  the blank. That line is the same whichever word is right, so it does not favour a side.

### 8. Verdict

**Holds with a changed wording.** Not in the paper now. If it goes in, or for the technical
record:

> On the 128 confirm-half Supreme Court arguments, where the record and an engine wrote
> different words that sound the same ("counsel" / "council"), a language model reading the
> passage picked the record's word far more often. Counted that way the record made 4.8 wrong
> picks per 100,000 words and the four engines 6.9 to 21.4 (mean 11.6; Parakeet is the 21.4).
> Nobody listened, and nobody checked the model's answers beyond 200 known-answer controls (96%
> right). It did not hold on the typed transcripts: on CORAAL and Earnings-22 the human
> transcript made more wrong picks than the engines (16.4 against 10.6; 15.4 against 9.4).

Do not write "the record picks the right word more than twice as reliably": "reliably" suggests a
measured accuracy, and the ratio is 1.7 without Parakeet and 3.3 without spelling variants.

---

## Item 3a. Hypothesis 2: "slip share 4.7% vs 6.2%"

### 1. Where it is claimed

- `hypothesis-tests.md` lines 159-164 (the 30 Nov correction): "Rerun: Supreme Court 4.7% vs 6.2%
  (Holm p 1.00), CORAAL 4.8% vs 3.5% (0.0004), EdAcc 5.1% vs 4.4% (0.07), Earnings-22 5.3% vs
  7.7% (1.00)."
- `findings/error-kinds/README.md`, the table "Corrected slip results (record vs engines, share of
  each side's spots)".
- `technical-record-internal.md` and `technical-record.md`, section 3.3, row H2: "slip share
  record vs engines SC 4.7% vs 6.2% (Holm p 1.00)".
- `site-decisions.md` line 1300 (6 Dec): "the record has fewer slip-like errors than the engines,
  4.7% against 6.2%".
- **Not in `paper.md`, `paper-claude.md`, `outline.md`, any figure caption, or any site page.**

### 2. The numerator

**A Python rule only; no judge, no person.** `tools/error_kinds.py`. A "slip" is a spot labelled
`not_a_word` (the lone word is not a known word, the majority's word is, and they are spelled
within 2 letters) or `one_letter` (both real words, one letter apart, not sounding alike). A
known word is in Plover's dictionary or was written by two or more transcripts three or more
times. Until 30 Nov "one steno key off" also counted; Noah took it out, after the results were
seen, and the notes say so.

Supreme Court: the record has 309 + 617 = **926** slips; the four engines together 1,311 + 2,009
= **3,320**.

### 3. The denominator

**Each side's presumed one-word errors, not its words.** The spots come from the meaning study
(`findings/error-meaning/flagged.csv.gz`, rows with `any_reason` False), over **all 258 Supreme
Court arguments**, not a sample and not the halves:

- A **record spot** is a place where more than half of the engines make the same one-word change
  against the record. 19,744 on the Supreme Court.
- An **engine spot** is a place where one engine makes a one-word change and more than half of
  the others wrote the record. 53,798 on the Supreme Court, the four engines' spots added
  together (Parakeet 18,203, Whisper 13,154, Qwen3 12,054, Nemotron 10,387).

So 4.7% = 926 / 19,744 and 6.2% = 3,320 / 53,798. Both are **pooled** over spots. The engines'
6.2% is weighted by how many spots each engine has, so Parakeet is a third of it. Nobody decided
that any spot was really an error: the side that stands alone is presumed wrong. Noah's listening
found the record right in 7 and wrong in 34 of the record spots he settled, from strata drawn to
find record errors.

### 4. Whether code backs it

**Matches.** From `counts.csv`: record 4.690%, engines 6.171%; `tests.csv` has the same and the
range -1.5 points (-2.0 to -0.9). The spot counts equal the cleaned rows of `flagged.csv.gz`
(19,744 and 53,798). I did not rerun the 10,000 shuffles; the p-values are read from `tests.csv`.

Per engine, share of its own spots (`03-slip-share-recomputed.csv`; matches
`error-kinds-by-engine/counts.csv`):

| Data set | Record | Engines pooled | Parakeet | Qwen3 | Nemotron | Whisper | Engines without Parakeet |
|---|---|---|---|---|---|---|---|
| Supreme Court | 4.7% | 6.2% | 8.8% | 5.7% | 4.8% | 4.0% | **4.8%** |
| CORAAL | 4.8% | 3.5% | 5.4% | 2.7% | 2.8% | 2.8% | 2.8% |
| EdAcc | 5.1% | 4.4% | 7.5% | 3.9% | 3.2% | 4.4% | 3.8% (Canary 3.6%, Granite 4.2%) |
| Earnings-22 | 5.3% | 7.7% | 10.5% | 7.0% | 6.4% | 5.4% | 6.2% |

The mean of the four engines' own shares on the Supreme Court is 5.8%, not 6.2%.

### 5. What the audit found

- **"The record has fewer slips than the engines" is Parakeet.** The record's 4.7% is above
  Whisper's 4.0%, level with Nemotron's 4.8% and below Qwen3's 5.7%. Against the three
  language-model engines pooled it is 4.7% against 4.8%.
- **It is a share, and the picture by count is different.** Per 100,000 record words the record
  has 28 slip-labelled spots; Parakeet 49, Qwen3 21, Whisper 16, Nemotron 15 (mean 25). So by
  count the record has more than three of the four engines. Neither is a fair count, because a
  record spot needs most engines to agree against it and an engine spot needs most of the others
  to back the record. That is why the test used shares. But it means "fewer slips" cannot be said
  without "as a share of its differences".
- **Some of the record's slips are the record being right.** The README names "Huston" (a name)
  and "benefitted" (a correct spelling) among the record's top non-words.
- The planned prediction was that the record has *more* slips. It failed (p 1.00). "The record
  has fewer" is the direction seen afterwards, with a range that excludes zero (-2.0 to -0.9), not
  a tested claim.
- **Possibly a little stale.** The spots are from 22 Nov, before Nemotron's repair. Nemotron's
  own share could move slightly. Not rechecked (the rerun writes over existing files).

### 6. Does anything present 4.7% as the court record's error rate?

**No document says so outright. Two let a reader take it that way.**

- `site-decisions.md` line 1300: "hypothesis 2: the record has fewer slip-like errors than the
  engines, 4.7% against 6.2%". Read cold, that is two error rates. It should say "a smaller share
  of the record's differences are slip-like".
- Technical records, section 3.3, row H2: "slip share record vs engines SC 4.7% vs 6.2%". "Slip
  share" is not defined in the row, and the sentence before it says "the record has *fewer* slips
  than the engines".
- `hypothesis-tests.md` line 162 and `findings/error-kinds/README.md` are safe: the README's
  table heading says "share of each side's spots".
- `paper.md`, `paper-claude.md`, `outline.md`, the five figures' captions and the site pages do
  not carry the figure at all.

One related sentence is live on the site and is contradicted by this same table.
`site/index.html` (and `tools/site_page/front.html`), under the headline "People slip. Machines
smooth.": "A person makes typos. An algorithm doesn't, but it smooths". By hypothesis 2's own
counts the engines' lone words are non-words more often than the record's (Supreme Court 2.4% of
engine spots against 1.6% of record spots; 1,311 against 309). Noah reopened that headline on 6
Dec for this reason; it is still up.

### 7. Verdict

**Holds as a number; the sentence around it changes.** Wording:

> Of the places where the Supreme Court record stands alone against most engines on one word,
> 4.7% look like a slip by a spelling rule (a non-word, or one letter off). Of the places where
> one engine stands alone, 6.2% do; by engine, Parakeet 8.8%, Qwen3 5.7%, Nemotron 4.8%, Whisper
> 4.0%. These are shares of presumed errors, not error rates, and nobody listened. The prediction
> that the record would have the larger share failed.

---

## Item 3b. Hypotheses 8, 9, 9b and 14: several engines combined, scored against the record

### 1. Where it is claimed

- `hypothesis-tests.md` lines 846-900 (confirm half), 998-1026 (October Term 2018), 1162-1194
  (hypothesis 14 on October Term 2016).
- Technical records: section 2 table ("Combining engines (H8) | 6.7% fewer errors than the best
  engine; 7.1% on a fresh term"), section 3.2 RQ4 ("Do several models together hear better than
  one? Yes, a little: a frozen trust table beat the best engine by 6.7% fewer errors ...",
  status "**Confirmed** [Tested]"), section 3.3 rows H8, H9, H9b, H14, section 6.5 "Combining
  engines", section 9 item 10 ("combining engines helps a little (5-10%)").
- `findings/combine/README.md`.
- **Not in `paper.md`, `paper-claude.md`, `outline.md` or any site page.** The paper does not
  mention combining engines.

### 2. The claim, the numerator and the denominator

- **Hypothesis 8.** A small "trust table" says whose word to take for each pattern of agreement
  among the four engines. Claim: the combined transcript has a lower error rate than Qwen3 alone.
  **Numerator:** wrong, left-out and added words against the record, by the benchmark rule
  (`crowd.score_tokens`), a Python count. **Denominator:** record words. The headline rates are
  pooled over the recordings; the test is on per-recording differences (10,000 sign flips). No
  judge and no sample: every confirm-half recording.
- **Hypothesis 9.** A straight line predicts Qwen3's error rate in a hearing from the share of
  its words another engine disputes. Test: is the line's guess closer than the explore half's
  average? **9b**, added after 9 failed: the same with "at least two engines dispute".
- **Hypothesis 14.** A learned model (a random forest with 24 features) in place of the table.
  Claim: fewer errors than the table, and at least 2% fewer to be worth it.

### 3. What was used to fit and what to test

| | Fitted on | Tested on, once | Also reported |
|---|---|---|---|
| H8 trust table | Supreme Court explore half, 130 arguments | confirm half, 128 arguments (2 Dec) | October Term 2018, 71 arguments, transcribed after the table was committed (4 Dec); October Term 2016, 64, as a description |
| H9 line | explore half | confirm half; October Term 2018 | |
| H9b line | explore half, chosen after H9 failed | October Term 2018 only | confirm half, as exploration |
| H14 forest | explore half, 5-fold cross-validation by whole arguments | October Term 2016, 64 arguments | confirm half and October Term 2018 as "already seen" |

Two cautions the documents carry in one place and drop in another. The confirm half was "held
back, not unseen": it had been opened on 1 Dec for hypotheses 4 to 7. And October Term 2016 was
"fresh for this question, not untouched": it had been used on 26 Nov for another question.

### 4. Whether code backs it

**Matches, every figure** (`03-combine-recomputed.csv`, `03-h9-recomputed.csv`):

| Set | Qwen3 alone | Trust table | Fewer errors | Better in |
|---|---|---|---|---|
| Confirm half, Supreme Court | 4.18 | 3.90 | 6.7% | 128 of 128 |
| October Term 2018 | 4.07 | 3.78 | 7.1% | 71 of 71 |
| October Term 2016 | 4.34 | 4.12 | 5.0% | 64 of 64 |
| Confirm half, CORAAL | 12.50 | 11.46 | 8.4% | 132 of 134 |
| Confirm half, Earnings-22 | 11.19 | 10.10 | 9.7% | 56 of 61 |
| Confirm half, EdAcc | 11.05 | 10.75 | 2.7% | 34 of 38 |

Plain vote 3.99, ceiling 2.67 on the confirm half: match. Hypothesis 14 on October Term 2016:
forest 4.06 against table 4.12, 1.4% fewer, better in 52 and worse in 9: match. Hypothesis 9 on
the confirm half: average off by 0.83, line off by 0.86, p 0.58 (mine 0.584); October Term 2018
0.64 against 0.76, p 0.85. Hypothesis 9b on October Term 2018: 0.64 against 0.38, p 0.0002, rank
correlation 0.71. All match.

### 5. What the audit found

**(a) Hypothesis 9's failure on the Supreme Court is stale.** The notes put the failure down to
three confirm-half arguments (20-1143, 21-439, 10-76) where "Nemotron left out 1,300 to 2,200
words", called "a known failure of Nemotron on long pieces". Those three are in the 8 December
splice log (`findings/integrity/splice-log-nemotron-2026-12-08.csv`): 1,997, 1,912 and 1,283
words were spliced back in. The integrity README says why they were missing: the first repair
(16 Nov) redid only the first minute of a hole several minutes long. That is the project's
pipeline, not the engine. Nemotron's error rate on the three is now 3.0%, 3.4% and 4.7%.

I applied the frozen table and the frozen lines to today's saved line-ups, calling
`combine.measure()` and writing nothing of the project's (`03-combine-today-summary.csv`):

| Supreme Court confirm half | As published (2 Dec) | Today's line-ups |
|---|---|---|
| H8: Qwen3 alone / table / fewer errors | 4.18 / 3.90 / 6.7% | 4.18 / 3.90 / 6.7% |
| H9 as planned: average off by / line off by | 0.83 / 0.86 | 0.83 / **0.56** |
| H9 as planned: p | 0.58 | **0.0001** |
| H9 as planned: rank correlation | 0.62 | 0.78 |
| H9b: average / line | 0.83 / 0.50 | 0.83 / 0.50 |
| Highest share of slots disputed in an argument | 24% | 13% |

Thirteen of the 128 arguments moved; hypothesis 8 did not. **Hypothesis 9 as planned now holds
on the confirm half.** This is a recount after the result was seen, on line-ups that did not
exist on 2 Dec, so it is not the planned test and cannot replace it. But "not supported on the
Supreme Court (twice)" should no longer be stated without it, and "a known failure of Nemotron"
should say whose failure it was.

The second failure, on October Term 2018 (p 0.85), has the same explanation in the notes
(17-1594: Nemotron at 13.9% errors). That term's Nemotron run was never passed through the
repair, so it probably has the same kind of hole. I could not check without a paid Nemotron run.
If so, hypothesis 9b's one supporting test is a comparison against a line that was handicapped
by an unrepaired transcript.

**(b) The circularity.** The table is taught by the record (for each pattern, which group
"matched the record" most often on the explore half) and is then marked by the record. So "6.7%
fewer errors" means "6.7% closer to the record". Where most engines agree against the record,
the judge thinks the record is the one at fault about half the time (hypothesis 7: 54% as
answered on 400 spots; 53% after correcting for the judge against Noah's 49 settled listening
spots, range 20% to 72%; recomputed, matches). The table's biggest rule (pattern "ABBB": follow
the other three against Qwen3) is right by the record in 54% of 2,986 slots and Qwen3 in 20%; in
the other 26% neither matches. Part of the gain is words Qwen3 left out and others wrote
(left-out words fall from 2.27 to 2.12 per 100), which is partly the record's style on repeats
and false starts. The plan says all this under "Limits known in advance". What it means for
wording: the result is about agreement with the record, on the benchmark rule, in lower case
with no punctuation. It is not shown that the combined transcript is closer to what was said.

**(c) Nothing says the combination beats the record, and nothing could.** The record is the
yardstick; its own error rate by this measure is zero by construction. I found no sentence in the
paper, the technical records, `hypothesis-tests.md`, the READMEs or the site that says or
implies the combination is better than the record.

**(d) "The court record beat the engines."** Those words, and "the record beat" or "outperformed",
appear in no file I searched (the paper drafts, the outline, the technical records,
`hypothesis-tests.md`, the findings READMEs, the notebooks, `site-decisions.md`,
`WHERE-I-LEFT-OFF.md`, the site pages). The nearest:

- `findings/human-value/README.md` and the hypothesis 4 notebook: "the court reporter's record
  picks the right sound-alike word more than twice as reliably as the average engine". Too
  strong: see item 2.
- Technical records, section 9 item 6: 'most "human beats machine" hypotheses failed: H1, H2, H3,
  H5, H6'. This is a label for the hypotheses, in quotation marks, and says they failed. Fine.
- `paper.md` line 27 (abstract): "where the record alone disagrees with the engines, it is often
  the record that is wrong", and section 3.4. This goes the other way and is sourced to
  hypothesis 7 and the listening. Its 53% (20 to 72%) recomputes. One nit: 53% is the *corrected*
  figure; "the judge calls it the record's error" is 54% as answered. And "the record alone
  differs from the engines" means more than half of the engines wrote the same other word, not
  all of them.

**What the evidence supports instead.** Of the six tests that set the record against the
engines (H1 to H6), one came out for the record: wrong sound-alike words on Supreme Court
argument, as read by a language model. Three came out the other way on the Supreme Court (H2 on
slips and likely words, H5 on long runs, H6 on evenness across speakers), and H1 and H3 could not
tell. On CORAAL and Earnings-22 the human transcript did worse than the engines on sound-alikes.
None of these measures the record's accuracy, because the record's errors are only seen through
the engines (H2, H5, H6) or through a language model's reading (H4). A fair sentence: "On one
narrow kind of error, on one data set, the court reporters' transcript did better than every
engine; the other comparisons did not favour it or could not tell."

**(e) Smaller points.**

- Technical record section 3.2, RQ4: "Do several models together hear better than one? Yes, a
  little", status "Confirmed". "Hear better" is more than was measured; see the correction below.
- Hypothesis 14's verdict, "works, not worth it", is honestly stated everywhere I looked.
- Hypothesis 9b is labelled as chosen after 9 failed and proposed by Claude wherever it appears.
- The plain vote beat the table on EdAcc and Earnings-22. The technical record's row H8 does not
  say so; section 6.5 gives the numbers.

### 6. Verdict

- **H8: holds with a changed wording.** "A rule learned from the record, applied to four engines'
  words, came 6.7% closer to the record than the best single engine on held-out arguments (4.18
  to 3.90 errors per 100 words), and 7.1% closer on a term transcribed afterwards. It was not
  checked by ear, and where engines agree against the record the record is itself often wrong."
- **H9: changes.** Keep the planned result (p 0.58) and add the recount: on the transcripts as
  repaired on 8 Dec the same line is off by 0.56 against 0.83.
- **H9b and H14: hold as stated**, with the caution in (a) for 9b.
- **Not in the paper; nothing to cut.**

---

## Corrections to the technical record

Both `technical-record-internal.md` and `technical-record.md` carry these rows.

1. **Section 3.3, row H2.**
   Old: "On the Supreme Court the record has *fewer* slips than the engines and its lone words are
   *more* often the likely word. After the 30 Nov correction (steno one-key errors no longer
   counted as slips): slip share record vs engines SC 4.7% vs 6.2% (Holm p 1.00), ..."
   New: "On the Supreme Court a *smaller share* of the record's presumed one-word errors are
   slip-like than of the engines', and its lone words are *more* often the likely word. After the
   30 Nov correction: slips as a share of each side's spots (926 of 19,744 record spots; 3,320 of
   53,798 engine spots), SC 4.7% vs 6.2% (Holm p 1.00 for the predicted direction; difference
   -1.5 points [-2.0, -0.9]). By engine: Parakeet 8.8%, Qwen3 5.7%, Nemotron 4.8%, Whisper 4.0%;
   without Parakeet the engines are 4.8%, a tie with the record. A share of presumed errors by a
   spelling rule, not an error rate. ..."

2. **Section 3.3, row H4.**
   Old: "Wrong picks per 100,000 words: record **4.8**, average engine **11.6**, ratio 2.4 [1.9,
   3.1], p = 0.0001, Holm (3 tests) 0.0003. Judge passed its controls (175 of 183 decided, 95.6%).
   Holds counting each pair once per recording (3.9 vs 7.5) and without "counsel/council" (4.8 vs
   8.9)."
   New: add after it: "Who was wrong at each spot is the Qwen 3.8 judge's reading of the text;
   nobody listened or checked its answers. Rates are pooled over the 128 confirm-half arguments;
   11.6 is the mean of four engines' rates (Nemotron 6.9, Qwen3 8.9, Whisper 9.1, Parakeet 21.4;
   8.3 without Parakeet). About 30 of the record's 79 wrong picks are accepted spelling variants
   the judge should have called the same word; without variant pairs 3.1 vs 10.1 (audit, 11 Dec,
   hand list). The name filter tested only the record's word, because engine words carry a
   leading space (audit, 11 Dec); with it applied to both, 4.7 vs 9.1."
   And the replications: "CORAAL 16.4 vs 10.6" should add "(11.7 vs 8.7 without spelling variants,
   80 of its spots being 'til' / 'till')".

3. **Section 3.3, row H9.**
   Old: "Failure explained post hoc by Nemotron breakdowns counting as disputes." Verdict: "**Not
   supported on SC** (twice); supported on the three others".
   New: "Failure explained post hoc by holes in Nemotron's transcript counting as disputes. On the
   confirm half the three arguments concerned (20-1143, 21-439, 10-76) had holes left by the
   project's own 16 Nov splice, repaired on 8 Dec. On the repaired line-ups the same frozen line
   is off by 0.56 against the average's 0.83 (p 0.0001, rank correlation 0.78): a recount after
   the fact, not the planned test (audit, 11 Dec, `findings/overnight-audit/03-combine-today-summary.csv`).
   October Term 2018's Nemotron run was never repaired and was not rechecked." Verdict: "**Not
   supported on SC as tested** (twice); holds on the confirm half once Nemotron's holes are
   repaired (recount); supported on the three others".

4. **Section 3.3, row H9b.** Add: "The comparison line (H9 as planned) was run on an unrepaired
   Nemotron transcript for this term."

5. **Section 3.2, RQ4.**
   Old: "Do several models together hear better than one? | Yes, a little: a frozen trust table
   beat the best engine by 6.7% fewer errors on the confirm half and 7.1% on OT2018 (H8)." Status
   "**Confirmed** [Tested]".
   New: "Yes, a little, measured as agreement with the record: a frozen trust table, learned from
   the record on the explore half, was 6.7% closer to the record than the best engine on the
   confirm half and 7.1% on OT2018 (H8). Not checked by ear; the record is itself wrong at many of
   the places where engines agree against it (H7)." Status "**Supported** [Tested], against the
   record only".

6. **Section 3.1, "Fresh terms".**
   Old: "October Terms 2016 (64 arguments) and 2018 (71 arguments) were kept out of the main
   line-up and used once each as untouched test sets".
   New: "... kept out of the main line-up. October Term 2018 was transcribed after the trust table
   was committed and was the fresh test for H8, H9 and H9b. October Term 2016 was the one test for
   H14; it had been transcribed on 24-27 Nov and used once before (26 Nov, the firm-or-date
   question), so it was fresh for that question, not untouched. Both were used again for
   hypothesis 15 (10 Dec)."

7. **Section 3.1, the caution paragraph.**
   Old: "A 'record error' is a spot where most engines agree against the record".
   New: add "(hypotheses 2, 5, 6 and 7). Hypothesis 4 is different: any one engine disagreeing
   makes a spot, and a language model decides who was wrong."

8. **Section 9, item 1.**
   Old: "where all engines agree against the record the record is wrong about half the time".
   New: "where more than half of the engines agree against the record on one word, a language
   model reading the text calls it the record's error about half the time (54% of 390 decided;
   53% corrected against 49 listened spots, range 20% to 72%)".

9. **Section 10, row 21 ("Analyses on older line-ups").**
   Old: "Nemotron figures there may differ slightly **[untested]**."
   New: "Tested on 11 Dec for human-value (H4: no change) and combine (H8: no change; H9 on the
   Supreme Court confirm half changes from p 0.58 to p 0.0001). Still untested: error-meaning,
   negation-errors, error-kinds, typos, semantic, smoothing."

Outside the technical record, for whoever edits them (I edited nothing):

- `hypothesis-tests.md` lines 876-886 and `findings/combine/README.md` "Limits": "These are a
  known failure of Nemotron on long pieces" should add that the holes were left by the 16 Nov
  splice and repaired on 8 Dec, with the recount.
- `hypothesis-tests.md` line 379 and `findings/human-value/README.md`: the name filter as coded
  (item 2, point c), and "more than twice as reliably".
- `site-decisions.md` line 1300: "fewer slip-like errors ... 4.7% against 6.2%" should read "a
  smaller share of its differences are slip-like".
- `site/index.html`: "A person makes typos. An algorithm doesn't" is contradicted by hypothesis
  2's counts.

## Could not check

- **The sound-alike judge's answers one by one.** I counted them; I did not read the 1,255
  reasons or re-judge anything. Whether a given pick is right is unchecked by any person.
- **My spelling-variant list** (40 pairs) is one agent's judgment. "forgo" / "forego" and "blond"
  / "blonde" could be argued either way.
- **The permutation p-values of hypothesis 2** (10,000 shuffles within recordings). Read from
  `tests.csv`, not rerun: the tool writes over its own results.
- **Hypothesis 2 on today's line-ups.** Its spots are from 22 Nov. Rerunning `error_meaning.py`
  and `error_kinds.py` would overwrite existing files, so I did not.
- **October Term 2018 with a repaired Nemotron.** Needs a paid run. So I cannot say whether
  hypothesis 9 would pass there too, or what that does to 9b.
- **Hypothesis 14's forest.** I recomputed its results from the per-recording CSVs. I did not
  rebuild the 34 MB model from the seed to confirm the hash.
- **How much of CORAAL's reversal is the judge preferring standard English grammar.** Not
  separable from the files.
- **The explore-half lines and tables on repaired line-ups.** Six explore-half Supreme Court
  arguments were also repaired on 8 Dec. The frozen table and lines were learned before that. I
  applied them as frozen and did not relearn them.
