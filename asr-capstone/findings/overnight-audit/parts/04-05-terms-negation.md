# Items 4 and 5: legal terms, the word list, the flag, speed, the firms, and the reversal counts

Audit of 10-11 December 2026. Script: `tools/audit_overnight_terms_negation.py` (reads only; writes
`findings/overnight-audit/04-*.csv` and `05-reversals-recount.csv`). No GPU, no network, no judge's
or Noah's individual answers printed. Both paper drafts have the same wording in every passage below
(`paper.md` line numbers are given; `paper-claude.md` is 11 lines earlier).

## Summary

- **Every figure in these items matches its CSV.** Nothing is stale: the reversal counts 126 / 92 /
  87 / 81 were counted after Nemotron's 8 December repair, so that `[CHECK]` can go.
- **One sentence in the paper is wrong: the speed sentence** (`paper.md` 499-501). "On calm words the
  effect was only 1.13 to 1.46 times" misreads two error rates (Qwen3's 1.13% and 1.46%) as ratios.
  The right figure is 1.1 to 1.5 times, by engine (Qwen3 1.29).
- **The legal-term odds ratio of 10.0 holds as an odds ratio, with three cautions.** In plain rates
  a legal term is wrong 16.5% of the time against 3.0% for an ordinary content word: 5.6 times as
  often, not 10. It is 4,516 words (0.14% of the record) from a 42-word list made from words the
  engines were already known to get wrong. And one engine, Parakeet, carries much of it (29% wrong;
  the other three 10% to 13%).
- **The firm sentence holds with changed wording**: "all the engines" is three engines, "words" is
  places, the two figures are October Terms 2016 and 2017 (64 and 61 arguments), and firm and date
  cannot be fully separated because the firm changed once.
- **The reversal counts hold with changed wording**: they are Sonnet's "opposite" label on spots a
  Python rule had already picked, not a count of every reversal, and 18% of them did not come from
  the negation rule. The paper's "counted again ... Sonnet found" should say so.
- Hypotheses 10 and 12 are **not in the paper**. Their figures match; nothing to cut.

---

## Item 4a. Hypothesis 11: legal terms, odds ratio 10.0

**1. Where claimed.**
- `paper.md` 485-492: "A logistic regression over every word of the 258 Supreme Court arguments, for
  the four engines, asked what makes a word likely to be missed [CHECK: same model as the midterm,
  with each argument allowed its own difficulty?]. The odds of a miss were 10.0 times higher for a
  legal term ..."
- Technical record 3.3 (H11 row): "legal term odds ratio 10.0 (7.9-12.6)"; 6.1 ("Where errors
  happen"): the same.
- `hypothesis-tests.md` 723-734 (plan), 904-929 (the correction: withdrawn as a prediction).
- `findings/error-model/four-engines-by-term/README.md` and `odds-ratios-all-four.csv`
  (`word_type=legal, 9.98, 7.933, 12.555`).
- Site: the Supreme Court page still shows October's three-engine figure (12.2), as that README says.

**2. Numerator: what is a "legal term", and what is "wrong".**
- A legal term is a record word whose scored form is in `crowd.LEGAL_TERMS` (`tools/crowd.py` line
  402), tested one word at a time by `word_table.word_type()`. The list has 44 words: Latin and law
  words (en, banc, certiorari, cert, amicus, amici, habeas, mens, rea, novo, curiam, res, judicata,
  voir, dire, sua, sponte, qui, tam, rem, personam, nunc, tunc, stare, decisis, vires, ex, parte,
  facto, prima, facie, mandamus, estoppel, laches, comity, tolled, tolling, vacatur, preemption) and
  five case names (printz, chevron, auer, cronic, schor).
- **The list was written after seeing errors.** Its own comment says "Legal terms and case names the
  models are known to mishear (see the review)". It was added on 12 October 2026 (commit 3113be7),
  from a review of October Term 2017. Four of the five case names (Printz, Chevron, Cronic, Schor)
  occur in that term's arguments, and Cronic occurs nowhere else. The plan and the README both say
  the list was made this way.
- A word is "wrong" for an engine when that engine did not write it at that place (`ok_<engine>` = 0
  in the word table): a wrong word or a left-out word. Added words are not in it. No judge.

**3. Denominator.** Every record word of the 258 arguments, each counted once per engine: 3,272,196
words, 13,088,784 word-engine pairs. Not a sample. Legal terms are 4,516 of the words (18,064
pairs), in 238 of the 258 arguments. The comparison group is "ordinary content word" (1,355,701
words): not a number, name, legal term or one of about 100 small function words. It is not "all other
words", and the paper does not say which.

**4. The model, and whether code backs it.** `tools/error_model.py`: a logistic regression of wrong
or right on engine, word type, distance to a speaker change, reporter's dash within two words, a
filler or repeat nearby, local speaking rate, justice or advocate, and **one term per recording**
(so yes to the paper's `[CHECK]`: each argument has its own difficulty). Standard errors are
clustered by recording. It is **not adjusted for how common or how long the word is**, and it has
**no engine-by-word-type term**: one legal-term ratio is fitted for all four engines together.

Recomputed from `D:/scotus-corpus/word-tables/four-engines-all-four.csv.gz`
(`04-legal-term-rates.csv`):

| Engine | Legal terms wrong | Content words wrong | Times as often | Plain odds ratio |
|---|---|---|---|---|
| Qwen3 | 13.09% | 2.43% | 5.4 | 6.1 |
| Whisper | 13.04% | 3.03% | 4.3 | 4.8 |
| Parakeet | 29.19% | 3.34% | 8.7 | 11.9 |
| Nemotron | 10.47% | 3.01% | 3.5 | 3.8 |
| All four | 16.45% | 2.95% | 5.6 | 6.5 |

- The pooled 16.45% and 2.95% **match** `error-rates-all-four.csv`. The CSV's 9.98 **matches** the
  paper's 10.0. I could not refit the model itself; see "Could not check".
- The model's 10.0 is larger than the plain odds ratio of 6.5 because legal terms sit in easier
  places than ordinary words (6% near a dash against 8%; 10% within three words of a speaker change
  against 12%), so holding those fixed raises it. That is a fair adjustment.
- **Is "10 times more likely" a fair reading?** No. At a 3% base rate an odds ratio and a ratio of
  rates are close, but the legal rate is 16%, where they part: odds of 10 against a 3% base is a rate
  of about 24%, or 8 times, and the plain rates give 5.6 times. The paper says "the odds of a miss
  were 10.0 times higher", which is correct as written. It must not become "10 times more likely".
- **Rare words, not legal words?** Checked (`04-legal-term-by-frequency.csv`). Content words that
  occur as seldom as the legal ones are wrong 2.2% of the time, so rarity does not explain it: 7.4
  times as often on that comparison.
- **It is a property of this list.** 42 of the 44 words occur. The five commonest (habeas,
  preemption, amicus, ex, tolling) hold 45% of the legal words and are wrong 0% to 17% of the time;
  the damage is in words like comity (66% to 99%), en banc, vacatur, amici, laches and the case names
  (`04-legal-term-by-word.csv`). Resampling the 42 words instead of the recordings, "times as often"
  runs from 3.6 to 8.7. The published interval (7.9 to 12.6) resamples recordings only, so it says
  the figure is stable across arguments, not across choices of list.
- **Parakeet carries much of it**: stare 94%, amici 99%, certiorari 97%, voir 100% wrong, against
  3% to 37% for the others on the same words. One ratio for all four engines hides that.
- **Stale?** The word tables were built on 2 December, before Nemotron's 8 December repair. The
  repair fixed missing stretches, which is unlikely to move a word-type ratio, but it was not refitted.

**5. Verdict: holds with a changed wording.** Suggested: "The odds of a miss were 10 times higher
for a word from a short list of legal terms (16% missed against 3% for an ordinary word; the list
was made from terms the engines were already known to mishear, so its size is partly built in)".
Drop the `[CHECK]`: it is the midterm's model, with each argument given its own term. Do not call
hypothesis 11 a prediction anywhere; it was withdrawn on 2 December.

---

## Item 4b. Hypothesis 12: the case word list

**1. Where claimed.** Not in either paper draft. `hypothesis-tests.md` 736-741 (plan), 894-900
(result); technical record 3.3 (H12 row) and 6.5; `findings/combine/README.md`.

**2-3. What it is.** No word list was built and no engine was given one. The name is the use it
points to: a reporter builds a list of a case's names and terms before a hearing. The count is, of
Qwen3's one-for-one wrong words (the record has one word, the engine wrote one different word), the
share where the same record word was written as the same wrong word **three or more times in that
recording**. A Python count from the line-ups (`tools/combine.py`, `tools/combine_tests.h12`), split
by `crowd.looks_like_a_name` (a capitalised record word never seen in lower case in that argument).
Denominator: all such wrong words on the confirm half, 128 Supreme Court arguments (18,855 for
Qwen3). Not a sample; no judge. An estimate, planned before counting; no test.

**4. Recomputed** from `wordlist-confirm.csv`: Qwen3 23.5% (names 52% of 4,471, other words 15% of
14,384); Whisper 20.6%, Parakeet 20.0%, Nemotron 18.9%; CORAAL 15.5%, Earnings-22 12.4%, EdAcc 8.3%.
Top pairs Gingles/jingles 74, Bruen/bruin 69, IEEPA/aipa 68. **Matches** on every figure. October
Term 2018, never used for this: 24.0% (names 53%), so it holds on a fresh term.

**5. Verdict: holds, as the upper bound it is labelled.** Two things to keep beside it if it is ever
quoted. The 23.5% is of one-for-one wrong words only: of **all** Qwen3's errors on those arguments
(68,042, with left-out and added words) the repeated pairs are 4,422, or 6.5%. And the fourth
commonest pair is "except" written "accept" (60 times), a mishearing no name list would fix, beside
the "ii"/"2" convention the README already names.

---

## Item 4c. Hypothesis 10: the disagreement flag

**1. Where claimed.** Not in either paper draft. `hypothesis-tests.md` 709-721 (plan), 887-893
(result); technical record 3.2 (RQ4 row), 3.3 (H10 row); `findings/combine/README.md`.

**2. Numerator.** Qwen3's errors against the record (wrong, left-out and added words, benchmark
rule) that fall on a flagged slot. Flag A: any other engine wrote something different from Qwen3
there. Flag B: at least two did. A Python count (`tools/combine.py apply`, `combine_tests.h10`); no
judge, by design (the plan explains why a judged figure would be circular).

**3. Denominator.** The work: flagged word slots over all Qwen3's words. The catch: errors on
flagged slots over all Qwen3's errors, including the ones no engine wrote, which no flag can catch.
Confirm half, 128 Supreme Court arguments (the half the tables were not learned on, but the flags
were fixed in the plan and learn nothing, so there is nothing to overfit). Not a sample.

**4. Recomputed** from `recordings-confirm.csv`: flag A marks 6.50% of the words and holds 59.5% of
the errors (40,504 of 68,042), leaving 1.84 errors per 100 unflagged words against 4.24 overall;
flag B 2.39%, 37.3%, 2.72. Other data sets 11.1% to 13.0% and 55.1% to 60.2%. **Matches.**
Held-out check: October Term 2018 (71 arguments, in `recordings-ot2018.csv`, not quoted anywhere)
gives 6.55% and 59.3% for flag A, 2.42% and 35.9% for flag B. The explore half gives 5.9% and 61%.

No AUC was computed and none is needed: this is one yes/no flag. In the usual terms, flag A's recall
is 59.5%. Its precision is about 0.31 errors per flagged place (0.54 for flag B).

**5. Verdict: holds, with one thing the wording leaves out.** "Marks 6.5% of Qwen3's words" counts
flagged words only. The catch also counts errors at flagged **gaps** (places between two of Qwen3's
words where another engine wrote something). With the gaps, a proofreader looks at 8.2 places per 100
words for flag A, not 6.5 (3.0 for flag B, not 2.4). Suggested: "checking 8 places in every 100
words finds 60% of the best engine's errors". Also: the yardstick is the record, which is itself
wrong at some of these places, and Nemotron's transcripts were the pre-repair ones (2 December), so
flag A is a little larger than it would be now. Flag B cannot be moved by one engine.

---

## Item 4d. Hypothesis 13: speed

**1. Where claimed.**
- `paper.md` 499-501: "Speed matters less than it seems. Words spoken at 260 or more words a minute
  had three to four times as many errors, but most fast stretches are crosstalk; on calm words the
  effect was only 1.13 to 1.46 times."
- Technical record 3.3 (H13 row): "On calm words only ... the rise nearly vanishes (Qwen3 1.13 to
  1.46)"; 6.1: "On calm words the speed effect nearly vanishes (H13)".
- `hypothesis-tests.md` 743-754 (plan), 934-955 (result); `findings/speed-bands/README.md`.

**2-3. What was measured.** The **speaker's** rate, not the engine's speed. Each record word's speed
is the number of record words within 3 seconds either side of it (`local_rate` in the word table,
timed from Whisper's word times), in words a minute. Bands fixed beforehand at NCRA's test speeds:
under 180, 180-200, 200-225, 225-260, 260 and over. Numerator: an engine's wrong and left-out words
in the band. Denominator: all record words in the band, all 258 arguments (3,271,939 of 3,272,196
words; 257 have no time). Python only (`tools/speed_bands.py`). Ranges resample recordings. "Calm"
(no dash within two words, more than 10 words from a speaker change; 64% of the words) was added
after the first table was seen, and the files say so.

**4. Recomputed** from `counts.csv` (`04-speed-ratios.csv`):

| Engine | All words: under 180 | 260 and over | Ratio | Calm words: under 180 | 260 and over | Ratio |
|---|---|---|---|---|---|---|
| Qwen3 | 2.17% | 8.23% | 3.80 | 1.13% | 1.46% | **1.29** |
| Whisper | 3.81% | 10.16% | 2.67 | 1.20% | 1.79% | **1.50** |
| Parakeet | 3.26% | 9.99% | 3.06 | 1.54% | 1.67% | **1.09** |
| Nemotron | 3.02% | 8.64% | 2.86 | 1.56% | 1.83% | **1.17** |

Shares of words 39 / 16 / 21 / 13 / 10%, calm share 68% under 180 and 47% at 260 and over. Every
figure in `hypothesis-tests.md` and the README **matches**.

**The paper's sentence differs.** "1.13 to 1.46 times" are Qwen3's two error **rates** in percent
(1.13% in the slowest band, 1.46% in the fastest), not ratios. The ratios are 1.09 to 1.50, and
Qwen3's is 1.29. "Three to four times" also fits only Qwen3 (3.8); the others are 2.7 to 3.1.

**Against the audio work's "fast speech 1.09x".** They measure related but different things, and
they agree on the conclusion.

| | Hypothesis 13 | Audio conditions (`findings/audio-conditions/`) |
|---|---|---|
| Speed from | record words in 6 seconds (a transcript) | syllables counted from the sound (unvalidated counter) |
| "Fast" means | 260 words a minute or more, the same line for everyone | the fastest tenth of seconds **within that recording** |
| Crosstalk removed by | keeping calm words only | a regression holding overlap, speaker change and the rest fixed |
| Result | 1.09 to 1.50 times, by engine | 1.09 times (1.07-1.12); 1.05 on the held-out terms |

Both say: once crosstalk is taken out, speed alone raises the error rate by about a tenth to a half,
not three or four times. They are not the same number and should not be presented as one confirming
the other to the decimal. A third figure does not sit as easily: the error model's own rate term is
1.375 per extra word a second with speaker change and dash already held fixed, which is about 1.9
times from 150 to 270 words a minute. That model counts crowded record words as speed, which is the
problem the calm-words check was added to show.

**5. Verdict: changes.** Replace the last clause with: "on calm words, away from interruptions and
speaker changes, the fastest band had only 1.1 to 1.5 times the error rate of the slowest (Qwen3:
1.13% against 1.46%)". And "about three to four times" should be "about three to four times (2.7 to
3.8 by engine)" or simply "about three times". Say that the calm-words check was added after the
first table was seen.

---

## Item 4e. The reporting firms: 155 against 43

**1. Where claimed.**
- `paper.md` 478-481: "On the Supreme Court, where all the engines agree on words the record does
  not have, one reporting firm, Alderson, leaves out 155 words per 100,000, and another, Heritage,
  43 [CHECK: which terms each firm covered]. The difference follows the firm, not the date. Style is
  set below the level of the court." Also 112-113 (the pointer from the literature section).
- Technical record 4.4: "Alderson's records leave out about four times as many words (OT2010 183,
  OT2016 155 per 100,000) as Heritage's (35-43)". `hypothesis-tests.md` 1120-1123 repeats 155
  against about 40.
- Source: `findings/only-one-right/README.md` section 1; `scripts/an8_ot2016.py`, `an8_ot2016.csv`,
  `an8_ot2016_per_recording.csv`. Not on the site (the site only names the firm on each card).

**2. Numerator.** A Python rule (`scripts/explore3.py`, function `one`): a place inside one
speaker's turn where **all three** engines (Qwen3, Whisper, Parakeet: the only ones run on October
Term 2016 then) inserted the identical word or words, with the record words on both sides written
correctly by all three. Places whose words include "quote" or "unquote" are dropped. **It counts
places, not words**: a place where three words are missing counts once. No judge, nothing heard.
That the record "left out" the words is an inference from three engines agreeing.

**3. Denominator.** All record words of the term, per 100,000. Whole terms, not a sample.

**4. How the firm is known, and recomputed.** `tools/transcript_firms.py` reads the firm's name off
each transcript PDF's own cover and footers (`findings/scotus-transcript-firms.csv`, 1,037
arguments): every argument of October Terms 2010 to 2016 is Alderson, every one of 2017 to 2025 is
Heritage. No term has both.

| Term | Firm | Arguments | Places | Per 100,000 words | Per argument: median (lowest to highest) |
|---|---|---|---|---|---|
| OT2010 | Alderson | 77 | 1,424 | 182.6 | 153 (40 to 506) |
| **OT2016** | **Alderson** | **64** | **1,043** | **154.8** | 141 (39 to 566) |
| **OT2017** | **Heritage** | **61** | **281** | **42.7** | 37 (0 to 301) |
| OT2021 | Heritage | 62 | 316 | 35.0 | 31 (0 to 108) |
| OT2025 | Heritage | 58 | 398 | 42.7 | 41 (6 to 74) |

**Matches** the CSV and the paper: 155 is October Term 2016 and 43 is October Term 2017. (43 is also
2025's figure.) The ratio is 3.6. No test was run in the project; the README rests on ranges that do
not touch. I shuffled the term label over the 125 arguments of 2016 and 2017 (20,000 times): p below
0.0001. Every one of the 64 arguments of 2016 is above 2017's median.

**Confounded with date?** Firm and date are the same thing in the first four terms, which is why
October Term 2016 was transcribed (26 November). It sits with 2010, six years earlier, and not with
2017, one year later. That is good evidence that the change happened at the handover. It cannot rule
out something else changing in the same summer (the Court's contract terms or style instructions,
the people, the equipment), and there is one switch, so "the firm" is one before-and-after.
**Predicted beforehand?** No. The whole folder is headed "Exploratory, not a result". The step of
transcribing 2016 to separate firm from date was written down on 24 November before it was run on
26 November, but no figure or direction was committed as a prediction, and it is not in
`hypothesis-tests.md` as a hypothesis.

**5. Verdict: holds with a changed wording.** Suggested: "On the Supreme Court, counting places
where three engines wrote the same words and the record has none, the record of October Term 2016
(Alderson Reporting, 64 arguments) has 155 such places per 100,000 words and that of October Term
2017 (Heritage Reporting, 61 arguments) has 43. The 2010 term, also Alderson's, has 183; 2021 and
2025, Heritage's, 35 and 43. The drop comes at the change of firm, between two neighbouring terms.
This was found while exploring, not predicted." Answer to the `[CHECK]`: Alderson made every
transcript from October Term 2010 to 2016, Heritage every one from 2017 to 2025. "Style is set below
the level of the court" is an interpretation; "the Court's record changed with its contractor" is
what the count shows.

---

## Item 5. Reversals: 126 / 92 / 87 / 81

**1. Where claimed.**
- `paper.md` 411-419: "Counted again, on the Supreme Court, Sonnet found 126 reversals for Parakeet,
  92 for Qwen3, 87 for Nemotron [CHECK: after the 8 Dec repair] and 81 for Whisper. Parakeet makes
  more than each of the others (1.37 to 1.56 times, Holm-adjusted p 0.004 to 0.032, paired by
  argument); the other three cannot be told apart. This comparison was made after the counts were
  seen, so it is a check, not a planned test."
- Technical record section 2 (headline table): "Parakeet 125-126 vs 81-92 for the others; 1.37-1.54x,
  Holm p 0.006-0.032"; 6.3 (the table, 126 / 92 / 87 / 81, and the test on 125 / 91); 8.2; 10 (row 2).
- `findings/severity/README.md` 78-81; `findings/severity/small-sample-stats.txt` (125 / 91 / 87 / 81).
- Site: `finding-opposite.html` ("126 reversals in 310 hours of audio", headline "Parakeet reverses
  the meaning most often, or within chance of the most, on all four data sets"); `findings/recordings.csv`,
  column `judged_opposite`.

**2. Numerator: what a "reversal" is.** Two steps, a rule and then a judge.
- *The rule* (`tools/find_meaning_changes.py`) picks candidate spots from the line-up: small edits
  (at most 3 words a side) of four kinds. The "negation" kind is a negator on one side only (not,
  never, no, nothing, nobody, none, neither, nor, cannot, ain't; the set `NEGATORS`, line 94). It leaves out names,
  spelling variants, restarts, double negatives, "no/know", and **overlapping talk** (turn crossings
  and anything within two words of a reporter's dash). For a negation, **at least one other engine
  must have written the record's word**. Where every other engine wrote the same as this engine, the
  spot goes to a separate "all-agree" list and is in no engine's count.
- *The judge*: Claude Sonnet 5.5, prompt 0.4, reading a minute of the record and the engine's text
  (text only, nothing heard), labels each case same / reworded / changed / opposite / garbled.
- A **reversal** is a live case that is the engine's own (not all-agree, not dropped by a later
  rebuild) and that Sonnet labelled "opposite". So it is a judge's label on a rule's candidates, not
  a count of every reversal in the transcripts.
- **They are not all negations.** Of the 386, 315 came from the negation rule and 71 from the
  "word" rule (a content word swapped that Sonnet read as the opposite). By engine: Parakeet 103 +
  23, Qwen3 81 + 11, Nemotron 72 + 15, Whisper 59 + 22. Calling the four counts "negation reversals"
  is 18% wrong; "reversals" is right. The negation-only counts are **103 / 81 / 72 / 59**.

**3. Denominator.** The Supreme Court only, all 258 arguments of the four terms (310.1 hours,
3,272,196 record words), not a sample, and not one search only: every live case from the five
searches is judged, though every "opposite" here came from the meaning search. The paper gives raw
counts; on the same audio for every engine that is a fair comparison. Other bases
(`05-reversals-recount.csv`):

| | Parakeet | Qwen3 | Nemotron | Whisper |
|---|---|---|---|---|
| Reversals | 126 | 92 | 87 | 81 |
| Per hour of audio | 0.41 | 0.30 | 0.28 | 0.26 |
| Per million record words | 38.5 | 28.1 | 26.6 | 24.8 |
| All errors (wrong, left out, added) | 179,072 | 134,691 | 159,405 | 180,491 |
| Reversals per 10,000 of its own errors | 7.0 | 6.8 | 5.5 | 4.5 |
| Negation candidates the rule found | 169 | 136 | 133 | 97 |
| Share of those Sonnet calls opposite | 61% | 60% | 54% | 61% |

There is no "per negation in the record" figure anywhere; nobody counted the record's negations.

**4. Recomputed.** From `findings/judge/full-v1.csv` and `answers-claude-sonnet-5-5-full-v1.csv`, by
the rule in `tools/small_sample_stats.reversals()`: **Parakeet 126, Qwen3 92, Nemotron 87, Whisper
81. Matches** the paper, `recordings.csv` (`judged_opposite`, all four data sets, all 16 cells) and
the site. All 5,198 live Supreme Court own cases have a Sonnet answer; none is unjudged.
- **Sign-flip test, mine** (paired by argument, 20,000 flips): Parakeet against Qwen3 1.37 times, p
  0.0072, Holm 0.029; against Nemotron 1.45, 0.0022, 0.011; against Whisper 1.56, 0.0007, 0.004. The
  other three pairs p 0.42 to 0.75. **Matches** the paper's "1.37 to 1.56 times, Holm-adjusted p
  0.004 to 0.032" within the noise of a random test (0.029 against 0.032).
- **125 / 91 against 126 / 92.** `small-sample-stats.txt` was written at 18:46 on 8 December and the
  Sonnet answer file was last changed at 21:38. The CSVs now give 126 / 92. The paper uses 126 / 92
  with ratios that fit them (126/81 = 1.56). The technical record's headline table still has the
  older "1.37-1.54x, p 0.006-0.032".
- **Nemotron's repair.** The meaning candidates were rebuilt at 14:59 on 8 December, after the
  repaired transcripts, `full-v1.csv` at 17:39, the answers at 21:38, `recordings.csv` at 21:50. So
  Nemotron's 87 is a post-repair count and **the `[CHECK]` can be removed**. Cases that an earlier
  list held and a later rebuild did not are marked `not_counted` and left out: 6 of Nemotron's old
  "opposite" cases, 36 of Whisper's, 12 of Parakeet's and 5 of Qwen3's. So no stale case is counted.

**Are the four counts comparable?**
- Yes for "how many of these on the same 310 hours". Each engine's total errors differ by up to a
  third, and per 10,000 of its own errors Parakeet (7.0) and Qwen3 (6.8) are level, with Whisper
  lowest (4.5). So "Parakeet makes more reversals" is true per hour and **not** true per error. The
  paper's next sentence ("a lower error rate does not buy fewer serious errors") is consistent with
  that, but the per-error figures would make the point better than the claim that Parakeet stands out.
- A reversal counts only where **another engine got the word right**. An engine that fails alone
  where the others succeed is counted; a reversal all four share is not. 52 all-agree spots on the
  Supreme Court were labelled "opposite" and sit in nobody's count. This is why the midterm miscount
  happened, and it means the counts measure "reversals an engine made that at least one other engine
  avoided".
- Spots in overlapping talk are excluded by the rule, so reversals there are not counted for anyone.
- 386 reversals are 341 distinct places: 301 with one engine, 35 with two, 5 with three.

**Confirmed by a judge or by ear?**
- By a judge: the label **is** Sonnet's. The second judge (Qwen 3.8, same prompt) also says
  "opposite" on 325 of the 386 (84%: Parakeet 101 of 126, Qwen3 78 of 92, Nemotron 77 of 87, Whisper
  69 of 81). Counting only where both judges agree gives 101 / 78 / 77 / 69: Parakeet still first,
  by less. Sonnet rated 346 of the 386 at severity 3 or 4, and said the record itself looks wrong
  ("yes") on 13.
- Against a hand-made key: on 400 sampled cases in October, Sonnet found 24 of the key's 25
  "opposite" cases and added 3 (`findings/judge/README.md`). The key was Claude's, read from text.
- By ear: **not for these counts.** Noah's blind listening covers 29 negation spots from the rating
  page (`findings/only-one-right/README.md`, section 4, totals only): of the 11 where one engine
  stood alone, the engine was wrong in 7, right in 1, the audio fit both in 2 and 1 was inaudible.
  That is 7 of 11, far too few to put a rate on 386, and those 29 were not drawn from the 386.

**5. Verdict: holds with a changed wording.** The counts, the ratios and the p-values all match.
Suggested: "Counted again on the Supreme Court: among the spots a rule flagged as a small change
where at least one other engine wrote the record's words, Sonnet read 126 as saying the opposite for
Parakeet, 92 for Qwen3, 87 for Nemotron and 81 for Whisper (about four in five are a lost or added
'not'). Parakeet has more than each of the others (1.37 to 1.56 times, Holm-adjusted p 0.004 to
0.03, paired by argument); the other three cannot be told apart. Per error made, Parakeet and Qwen3
are level (7.0 and 6.8 in every 10,000). None of these was checked by ear, and a reversal that every
engine shared is not in any engine's count." Keep "a check, not a planned test".

---

## Corrections to the technical record

| Section | As it stands | Should be |
|---|---|---|
| 2 (headline table, reversals row) | "Parakeet 125-126 vs 81-92 for the others; 1.37-1.54x, Holm p 0.006-0.032" | "Parakeet 126 vs 81-92 for the others; 1.37-1.56x, Holm p 0.004-0.03 (recounted from the 8 Dec 21:38 answers; `small-sample-stats.txt` predates them and has 125 / 91)" |
| 6.3 (table "Which reversal differences are significant") | counts 125 / 91, ratios 1.37 / 1.44 / 1.54, Holm 0.032 / 0.013 / 0.006 | either rerun `small_sample_stats.py` (it rewrites `small-sample-stats.txt`, so that is Noah's call) or add: "on today's files: 126 / 92, ratios 1.37 / 1.45 / 1.56, Holm about 0.03 / 0.01 / 0.004" |
| 6.3 (heading "Reversals ('opposite') on each engine's own cases") | no statement of what kind of case | add: "Of the Supreme Court's 386, 315 came from the negation rule and 71 from the word rule; 52 more 'opposite' labels are on all-agree spots and are in no engine's count. Per 10,000 of its own errors: Parakeet 7.0, Qwen3 6.8, Nemotron 5.5, Whisper 4.5. Qwen 3.8 also says opposite on 325 of the 386." |
| 8.2 (midterm chart row) | "(now 125-126 / 91-92 / 87 / 81)" | "(now 126 / 92 / 87 / 81)" |
| 10, row 2 | "The CSVs are newest (126/92); the significance test was run on 125/91." | add: "Recomputed on 126/92 on 11 Dec (`tools/audit_overnight_terms_negation.py`): same conclusions, Holm p 0.004 to 0.03." |
| 3.3, H13 row | "On calm words only ... the rise nearly vanishes (Qwen3 1.13 to 1.46)" | "... the rise nearly vanishes (Qwen3's error rate 1.13% in the slowest band, 1.46% in the fastest, 1.29 times; the four engines 1.09 to 1.50 times)" |
| 3.3, H10 row | "Flag A (any engine differs) marks 6.5% of Qwen3's words and holds 59.5% of its errors" | add: "(8.2 places per 100 words when flagged gaps are counted as work too; on OT2018, 6.6% and 59.3%)" |
| 3.3, H12 row | "23.5% ... of Qwen3's one-for-one wrong words" | add: "(6.5% of all its errors; OT2018 24.0%)" |
| 3.3, H11 row and 6.1 "Where errors happen" | "legal term 10.0 (7.9-12.6)" | add: "in plain rates 16.5% against 3.0% for an ordinary content word (5.6 times; by engine 3.5 to 8.7 times, Parakeet highest); 4,516 words from a 44-word list made from known mishearings; one ratio for all engines; fitted on the 2 Dec word tables, before Nemotron's 8 Dec repair" |
| 4.4 (firms row) | "leave out about four times as many words (OT2010 183, OT2016 155 per 100,000)" | "have about four times as many places where three engines (Qwen3, Whisper, Parakeet) wrote the same words and the record has none (OT2010 183, OT2016 155 per 100,000 record words) ... Firm and term group coincide exactly: Alderson OT2010-16, Heritage OT2017-25." |

## Could not check

- **The refit of the error model.** I started `tools/error_model.py` again on the same word table,
  writing to a scratch folder, to see 9.98 come out. After about 25 minutes it was holding 34 GB of
  memory with other audit jobs running, and I stopped it. So the odds ratio itself is **not
  refitted**: the CSV's 9.98 matches the paper, and the plain rates in the same folder's
  `error-rates-all-four.csv` I did reproduce exactly from the word table. The refit wants a run on
  its own, with nothing else on the machine.
- **Whether the "left out" words were said.** The firm figures rest on three engines agreeing. Nobody
  listened to a sample of these places for October Terms 2016 and 2017.
- **Whether the 386 reversals are reversals to the ear.** No listening sample was drawn from them.
- **The legal-term ratio after Nemotron's repair**, and per engine inside the model (it would need a
  new fit with an engine-by-word-type term; the plain per-engine rates above stand in for it).
- **How the legal list was chosen, word by word.** The code comment points to "the review" of
  October Term 2017; I did not find a record of which words came from which errors.
