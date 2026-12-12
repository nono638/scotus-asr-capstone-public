# Part 11: suspected overstatements (wording audit)

Audited 10-11 December 2026. Line numbers are for `final-paper/paper.md` (Noah's copy) as it stood
that night. Nothing was edited. No GPU, no network, no paid calls. Everything recomputed here came from
`findings/recordings.csv` and the CSVs in `findings/severity/`.

## Summary

- **"About 1 million transcription errors" (line 32) changes.** The only figure near a million is
  987,291, and it counts *sentences with at least one error, one per engine*, not errors. The count of
  wrong, missing and added words is 2,133,715 (2.13 million). Neither is "errors found": both are
  differences from the reference, and the paper's own argument is that some of those are the
  reference's.
- **"Barely predicts" (lines 26 and 531) holds with a changed wording.** It fits the sentence-level
  word error rate (AUC 0.58) and nothing else. The plain count of wrong words reaches 0.79, and per
  recording the error rate tracks the model's estimate of serious errors closely (rank correlation
  0.64 to 0.92, which is not an AUC). The claim must say "a sentence's error *rate*".
- **"The record beat the engines" is not in Noah's paper.** The paper says the reverse ("it is often
  the record that is wrong", lines 27-28). That reverse claim is the one that overstates: it rests on
  a text-only judge with a range of 20 to 72% and on a listening sample drawn to find record errors.
- **Three new problems a grader is likely to catch:** the abstract says serious errors are "mostly a
  lost or added not" (true of level 4 only: a negation differs in 33% of serious sentences); section
  2.6 says "every test in this paper was planned before its numbers were counted" (several results in
  the paper are labelled after-the-fact in the project's own files); and "none of the 24 pairs of
  engines separates" (line 422) is out of date since the larger sample of 10 December (4 of 24 do).
- **Stale:** Table 2's Nemotron row is from before the 8 December repair (5.14 and 10.77; the
  repaired runs give 4.87 and 10.48). Another agent owns that figure; it is listed here because three
  sentences lean on it.
- **AI-use statement:** mostly accurate, with one overstatement ("checked each number against the
  project's data") and four gaps listed at the end.

---

## 1. "About 1 million transcription errors"

**1. Where it is claimed.** Only in Noah's copy, `final-paper/paper.md` lines 32-34:

> "This project found about 1 million transcription errors, and a sample of them were scrutinized by
> me, a professional stenographer, and a larger sample was then evaluated with two LLMs as judges and
> checked against my evaluations."

It is not in `paper-claude.md`, `outline.md`, the site (`site/*.html`, `tools/site_page/*.html`,
`tools/build_site.py`, `tools/site_stats.py`), either technical record or `heilmeier-summary.md`. The
only "million" figures elsewhere are reference words (6.2 million), sentence pairs (2.30 million) and
token counts. The number it comes from is at line 275: "2,295,768 sentence pairs over the 730
recordings, of which 987,291 contain at least one error".

**2. The numerator.** Two candidate counts exist, and they are different units:

| What | Count | Counted by | State |
|---|---|---|---|
| Sentence pairs with at least one error (one reference sentence as one engine wrote it) | **987,291** | Python: `tools/semantic_distance.py` (sentence split and line-up), pooled in `tools/severity.py sample` | The 5 December sentence table, **before** Nemotron's 8 December repair |
| Wrong + missing + added words, benchmark rule | **2,133,715** (715,681 wrong, 1,054,723 missing, 363,311 added) | Python: `tools/build_data.py` writes `findings/recordings.csv` | **After** the repair (Nemotron's Supreme Court rate is 4.87% in this file) |
| The same, with Canary and Granite on EdAcc | 2,233,095 | as above | after |

No language model is in either count. Both cover the four main engines on the 730 recordings. Neither
includes the two extra EdAcc engines (the 987,291) or the held-out terms OT2016 and OT2018.

**3. The denominator.** 2,295,768 sentence pairs (573,942 reference sentences times four engines) for
the first; 6,195,386 reference words times four engines for the second. Whole data, not a sample.

**4. Whether code backs it. Matches, for both figures.**
- The `pool` column of `findings/severity/sample-counts.csv` sums to 987,291 (Supreme Court 319,897;
  CORAAL 482,371; EdAcc 51,831; Earnings-22 133,192; by engine Whisper 267,300, Parakeet 253,576,
  Nemotron 233,529, Qwen3 232,886).
- `substituted + dropped + added` in `findings/recordings.csv` for the four engines sums to 2,133,715,
  the figure in `technical-record-internal.md` section 7's site-statistics table (line 1685). By engine: Whisper
  608,146; Parakeet 543,189; Nemotron 500,165; Qwen3 482,215. By data set: CORAAL 888,397; Supreme
  Court 653,659; Earnings-22 441,001; EdAcc 150,658.

**5. Verdict: changes.** "About 1 million errors" is wrong in four ways.

1. *Unit.* 987,291 is sentences, not errors. Counted as words it is 2.13 million.
2. *Counted four times over.* It is one count per engine. There are only 573,942 reference sentences
   in the whole study, so fewer than that many distinct spoken sentences have an error. In the judged
   sample, about 7 in 10 error sentences were also wrong in all three other engines
   (`levels-34-against-12.csv`).
3. *"Found ... transcription errors".* These are differences from the reference under the benchmark
   rule. By the paper's own figures 61% are level 0 (nothing a reader would care about) and Sonnet
   doubts the reference in 2.7%. Calling all of them errors contradicts section 3.4.
4. *"A sample ... scrutinized by me ... a larger sample then evaluated with two LLMs".* The order and
   sizes are the other way round. Two judges rated 3,008 sentences first; Noah then rated 100 of those
   same sentences (96 usable), blind. Noah's listening sample (77 of 195 answered) is of disputed
   spots, not of these sentences. The second draw of 12,885 was judged by Sonnet only and is not in
   the paper.

It is also a pre-repair figure. The post-repair count of error sentences is not in `findings/`
(see "Could not check").

**Wording the evidence supports:**

> "Across the four engines, the transcripts differ from the reference in about 2.1 million words, spread
> over about 990,000 sentences (each sentence counted once for each engine that got it wrong). Two
> language models rated a random sample of 3,008 of those sentences, and I rated 100 of the same
> sentences myself, without seeing their answers, as a check on them."

**6. Corrections to the technical record.** None for this figure: sections 5.7 and 7 state both counts
correctly and say what each is.

---

## 2. "WER barely predicts" seriousness

**1. Where it is claimed.**

| Place | Wording | Number given beside it |
|---|---|---|
| `paper.md` 25-27 (abstract) | "Third, the error rate does not tell us which engine makes the serious errors. A sentence's own error rate barely predicts how serious its error is." | none |
| `paper.md` 409 (heading) | "The error rate does not pick out the serious errors" | none |
| `paper.md` 418-419 | "There is no trade-off between a low error rate and reversals. ... a lower error rate does not buy fewer serious errors, in either direction." | reversal counts 126 / 92 / 87 / 81 |
| `paper.md` 432-438 | "a sentence's own error rate is a poor sign of how serious its error is ... picks serious sentences out from the rest at 0.58 ... The plain count of wrong words does better (0.79) ... MiniCheck reaches 0.89. Nothing tells a serious error from a level-2 one well: the best score is 0.63." | 0.58, 0.79, 0.89, 0.63 |
| `paper.md` 530-532 | "For a court, the error rate is the wrong number to buy on. Two engines a point apart on word error rate can make the same number of serious errors, and a sentence's error rate barely predicts whether its error matters." | none |
| `paper-claude.md` 25, 520 | the same two "barely predicts" sentences | none |
| `outline.md` 47-49 | "a sentence's word error rate is a weak sign of how serious its error is" | none |
| `technical-record-internal.md` 6.4 (line 1093-1099) | "per recording, WER's rank correlation with serious errors per hour is 0.64-0.92 ... A sentence's own WER separates serious sentences from the rest at only AUC 0.58" | both |
| Site | Not claimed. The severity page's title is "Most machine errors barely matter, and a few change the facts"; it makes no statement about the error rate predicting seriousness. | |

**2 and 3. What each number is.**

- **0.58** (0.52 to 0.63): area under the curve for *one sentence's* word error rate at telling Sonnet's
  level 3 or 4 from levels 0 to 2. 3,008 judged sentences, 175 of them serious, weighted back, range
  from resampling recordings. `findings/severity/baselines-auc.csv`, made by
  `tools/severity_checks.py`. The level is an LLM judge's rating; the score is Python.
- **0.79** (0.72 to 0.85): the same task, scored by the plain *count* of wrong words in the sentence.
- **0.69**: sentence error rate again, once the 407 sentences an engine left out wholly are dropped
  (2,601 left). So a good part of the 0.58 is one mechanical thing: a short sentence left out whole
  has a rate of 100% and is mostly rated harmless.
- **0.48** (0.39 to 0.57): sentence error rate at telling serious from level 2. A coin toss.
- **0.64 to 0.92**: **not an AUC.** It is the Spearman rank correlation, across the recordings of one
  data set for one engine, between the recording's word error rate and its serious errors per hour.
  And "serious errors per hour" here is **the fitted model's estimate** (Measure 2: the summed chance
  of level 3 or 4 over the recording's error sentences, `profile-by-recording.csv`), not the judge's
  ratings. `tools/severity.py summary` writes `against-wer-correlation.csv`. Lowest: Whisper on the
  Supreme Court 0.643. Highest: Nemotron on Earnings-22 0.918. Because the estimate sums over error
  sentences, a recording with more errors gets more estimated serious errors almost by construction,
  so this correlation is partly built in.
- **"Recordings within 0.2 points of WER differ two to ten times in serious errors per hour"** (record
  6.4 and `findings/severity/README.md`): from `same-wer-pairs.csv`, which holds 12 pairs, the three
  most extreme per data set, on the model's estimate. It shows the spread at its widest, not the
  typical spread.

**4. Whether code backs it. Matches.** `baselines-auc.csv` gives 0.5803, 0.7940, 0.4837 and 0.6876;
`against-wer-correlation.csv` gives a range of 0.643 to 0.918 for `serious_per_hour`.

**5. Verdict: holds with a changed wording.** Lines 432-438 are accurate and carry their numbers.
"Barely predicts" at lines 26 and 531 fits only the least favourable of the figures, and three things
it leaves out pull the other way:

- The simplest alternative to a rate, a count of wrong words, does fairly well (0.79). The weakness is
  dividing by sentence length, not error counting as such.
- Per recording, a higher error rate goes with more (estimated) serious errors: 0.64 to 0.92. A court
  choosing between two *hearings'* transcripts by error rate would mostly choose right. The paper
  never mentions this figure, and "the error rate is the wrong number to buy on" (line 530) reads as
  though it did not exist.
- "Two engines a point apart on word error rate can make the same number of serious errors" (line
  531) is not shown. What is shown is that the sample could not separate the engines. Since 10
  December the larger sample does separate some (see sweep item 3).

**The sentence the evidence supports:**

> "Within a sentence, the error rate is close to useless for telling a serious error from a harmless
> one (AUC 0.58, where 0.5 is a coin toss), largely because a short sentence left out whole scores 100%
> and is usually harmless. The plain count of wrong words does better (0.79). Across whole recordings
> the error rate does track serious errors: a recording with a higher error rate has more of them by
> the model's estimate (rank correlation 0.64 to 0.92). What the error rate cannot do is say which of
> a transcript's errors are the serious ones, or how many there are."

For line 530: "For a court, the error rate alone is not enough to buy on."

**6. Corrections to the technical record.** See the list at the end (6.4, on what 0.64-0.92 is).

---

## 3. "The court record beat the engines" (and the reverse)

**1. Where it is claimed.** No sentence in `paper.md`, `paper-claude.md` or `outline.md` says the record
beats the engines. Hypothesis 4 (sound-alikes), the slip share and hypothesis 8 are not in Noah's
paper at all. What the paper does say is the reverse:

| Place | Wording |
|---|---|
| `paper.md` 27-28 (abstract) | "the human transcript is a judgment, not the truth: where the record alone disagrees with the engines, it is often the record that is wrong." |
| `paper.md` 456-457 | "Where the record alone differs from the engines by one word, the judge calls it the record's error about half the time (53%, range 20 to 72%)." |
| `paper.md` 461-467 | "where the record stood alone it was wrong in 34 of 60 disagreements (57%, range 44 to 68%), right in 7, neither in 1, and unresolved in 18. Crediting all 18 to the record ... the record is still wrong in 57%. In 1983 ... the stenographic one was wrong in 58% of their differences" |
| `paper.md` 478-481 | "one reporting firm, Alderson, leaves out 155 words per 100,000, and another, Heritage, 43 ... The difference follows the firm, not the date." |
| `paper.md` 553-554 | "in my own listening, the record was wrong more often than I expected" |
| `outline.md` 50-52 | "Where the record alone disagrees with every engine, the record is often the one that is wrong" |
| `technical-record-internal.md` 3.3, H4 | "Where two words sound alike, the record picks the right one more often than an engine ... record 4.8, average engine 11.6 ... Supported on SC only" |
| `technical-record-internal.md` 3.3, H2 | "On the Supreme Court the record has *fewer* slips than the engines ... SC 4.7% vs 6.2% (Holm p 1.00)" |
| `technical-record-internal.md` 3.2, RQ4 | "a frozen trust table beat the best engine by 6.7% fewer errors" (engines against an engine, scored against the record) |
| `heilmeier-summary.md` Q1 | "Find out whether AI transcripts of court hearings are as good as the official ones" |
| Site | No "record beats engines" statement found in `tools/site_page/*.html`, `tools/build_site.py` or `tools/site_stats.py`. |

**2 and 3. What the three known figures are.**

- **4.8 against 11.6 per 100,000 words** (hypothesis 4, `findings/human-value/`). Spots where the
  record and at least one engine differ by one word and the two words are pronounced the same. The
  local Qwen 3.8 judge read the passage as text with the word blanked and chose. A "wrong pick" is the
  word the judge turned down. Supreme Court confirm half; the judge got 175 of 183 controls right. On
  CORAAL (16.4 against 10.6) and Earnings-22 (15.4 against 9.4) it goes the other way; EdAcc is a tie.
  This is an LLM's choice on text, counted per 100,000 words: not a count of errors heard.
- **4.7% against 6.2%** (hypothesis 2, `findings/error-kinds/`). The share of each side's *lone
  disagreements* that are a non-word or one letter off. It is the make-up of presumed errors, not a
  rate of errors. "Holm p 1.00" is the p-value for the prediction that the record has *more* slips;
  it failed. The difference of -1.5 points (-2.0 to -0.9) was seen after the fact, following a
  correction made on 30 November after the first results.
- **Hypothesis 8.** The four engines combined make 6.7% fewer errors than Qwen3 alone, *counted
  against the record*, with a table learned *from the record*. It says nothing about the record
  against the engines.

**4. Whether code backs it.** Not recomputed (other agents have these figures). The wording in
`hypothesis-tests.md` and the technical record agrees with the numbers quoted above.

**5. Verdict.** No "record beat the engines" claim to cut from the paper. The trap in the brief is
real and applies in both directions:

- The record is the yardstick. Every error rate in Table 2 gives it zero errors by construction. Its
  own error rate was never measured. The only places it can lose are the spots where it stands alone
  against engines that agree, and those are found *because* engines agree, so shared engine mistakes
  count against it and record errors that an engine copies never show.
- Nobody has two independent human transcripts of court audio (the record's own RQ5: "Unanswered").
  So neither "the record is better" nor "the record is worse" than an engine can be said as a rate.
- The paper's reverse claim is the one at risk. "Often the record that is wrong" rests on (a) a
  text-only judge, 53% with a range of 20 to 72%, which the project found leans against the record on
  names; and (b) a listening sample of which the paper itself says "most of the sample was drawn to
  find record errors" (line 465). The abstract carries neither caveat.
- Line 461-463 gives 57% twice. 34 of 60 is 57% *with* the 18 unresolved already in the denominator.
  "Crediting all 18 to the record ... still wrong in 57%" is the same sum, not a second, more
  cautious one. Of the 42 spots actually settled, the record was wrong in 34 (81%).
- The comparison with 1983 (57% against 58%) is not like for like. The Federal Judicial Center
  compared two transcripts against the tape over differences as they came; this sample was built to
  find record errors, is 60 spots, and has one listener who is also the author.

**What the evidence supports:**

> (abstract) "Fourth, the human transcript is a judgment, not the truth: in a sample of spots where the
> record stood alone against every engine, I listened and found the record wrong in 34 of the 42 I
> could settle. The sample was drawn to find such spots, so this shows the record's errors are real and
> findable, not how common they are."

> (if hypothesis 4 is ever used) "On the Supreme Court, where two words sound the same, a language
> model reading the text sided with the record more often than with the engines (4.8 against 11.6
> disputed picks per 100,000 words). On CORAAL and Earnings-22 it was the other way round. The record's
> own error rate was not measured in this study: it is the text everything else is scored against."

**6. Corrections to the technical record.** See the list at the end (3.3, H2 and H4 wording).

---

## 4. Sweep of `paper.md`: other sentences of the same kind

Ranked by how likely a grader is to catch each one. "Fix" is a replacement sentence; none was applied.

### Very likely to be caught

**S1. Lines 24 and 395. "the serious ones are mostly a lost or added 'not'."**
Why: true of level 4 only. Level 4 is 24 sampled sentences, 0.15% of error sentences; level 3 is 151
sentences and 1.9%. Across all serious sentences a negation differs in **33%** (weighted;
`levels-34-against-12.csv`, row "a negation differs": 0.3257). A name differs in 30% and a number in
20%. The body (lines 395-397) has it right for each level; the abstract generalises level 4 to both.
Line 395's "91%" also has no denominator: it is about 22 of 24.
Fix (abstract): "about 2 in 100 are serious; about a third of those have a lost or added 'not', and
the rare outright reversals are nearly all of that kind."
Fix (395): "Level 4 is almost all negations: a 'not' is lost or added in 91% of the 24 sampled
level-4 sentences."

**S2. Line 311. "Every test in this paper was planned before its numbers were counted."**
Why: an absolute that the paper contradicts four lines later and in sections 3.3 and 5. By the
project's own files these results in the paper were *not* planned first: the reversal comparison
(3.3, the paper says so); the level-by-level description behind "91%" and "81% of wrong words"
(`findings/severity/README.md`: "A description, asked for after the results were seen"); the error
model in 3.5 (hypothesis 11 was "withdrawn as a prediction" because the result already existed); the
74% flip in 3.1 (a description); the reporting-firm difference in 3.4; the restart and grammar
figures in 3.5.
Fix: "The main tests in this paper were planned before their numbers were counted. ... Descriptions
and checks added after a result was seen are labelled as such; they include the reversal comparison
in 3.3, the level-by-level breakdown in 3.2, the error model in 3.5 and the reporting-firm
comparison in 3.4."

**S3. Lines 421-423 (and 25, 565-566). "no engine can be told apart from another on serious errors ...
none of the 24 pairs of engines within a data set separates."**
Why: true of the first draw of 3,008 and out of date. On 10 December the sample was raised to 15,893
(`findings/severity/README.md`, "The larger sample"): 4 of 24 pairs now have a range that excludes
zero, where about 1 would by chance. On the Supreme Court Whisper's serious share (0.56%) is below
Parakeet's (1.70%), Nemotron's (1.79%) and narrowly Qwen3's (1.39%). That finding was not predicted,
and it is a share of each engine's own error sentences, not a rate per hour. If the paper stays with
the first draw it must say a larger one exists and what it found.
Fix: "In the first sample of 3,008, none of the 24 pairs of engines within a data set separates. A
larger sample of 15,893, judged by Sonnet alone on 10 December, separates 4 of the 24, where about 1
would by chance; the clearest is that Whisper, which has the highest error rate on the Supreme Court,
has the lowest serious share there. That was not predicted. Either way the engine with the lowest
error rate is not the one with the fewest serious errors."

**S4. Line 32. "about 1 million transcription errors".** Item 1 above.

**S5. Lines 20-22 and 353-356. "the benchmark rule and a verbatim rule crown different engines in 74% of
the Court's arguments."**
Why: the comparison is between two engines, Qwen3 and Whisper, not four. The abstract does not say
so. The counts are from the scoring of 6-7 November, before a scoring change and before Nemotron's
repair (line 357 admits the first). "The two rules disagree about which engine is best" (353) is
shown only for that pair.
Fix (abstract): "comparing the two engines that lead under each rule, Qwen3 and Whisper, the
benchmark rule and a verbatim rule pick different winners in 74% of the Court's arguments."

**S6. Table 2, line 349, and lines 340-342, 328-329. Nemotron's row.**
Why: stale. The table has 5.14 / 12.79 / 12.18 / 10.77. `findings/recordings.csv` after the repair
gives **4.87 / 12.73 / 12.16 / 10.48** (recomputed here, pooled). Line 329 says the repair lowered
the Supreme Court figure "by about 0.3 points" while the table still shows the figure from before
it. "About 11 to 12% on the other three data sets" (341) becomes 10.5 to 12.2%. The other three
engines' rows match the file exactly.
Fix: put 4.87 / 12.73 / 12.16 / 10.48 in the row and "about 10.5 to 12%" in line 341.

### Likely to be caught

**S7. Lines 404-407. "the searches ... find only about a fifth of the serious errors: by the random
sample there are about 6.0 serious errors an hour of audio (4.2 to 8.1), against 1.1".**
Why: the paper defines "serious" as levels 3 and 4 (line 289). By that definition the sample gives
**7.9** an hour (5.7 to 10.3). The 6.0 is a different rule, the site's ("changed or opposite":
`judged-per-hour.csv`, columns "serious, the site's rule": 5.96, 4.16 to 8.13). The 1.1 is on the
site's rule too, so the ratio is like for like, but the paper never says a second definition is in
use. Both figures are per engine per hour (1.10 is 2,747 in 2,507 engine-hours), and they count
sentences, not errors. With both draws the site-rule figure is 5.0 (4.3 to 5.9).
Fix: "Counted by the rule the searches use (the judge calls the meaning changed or reversed), the
random sample gives about 6.0 such sentences for each engine in an hour of audio (4.2 to 8.1),
against 1.1 among the cases the searches found: about a fifth."

**S8. Lines 480-481. "The difference follows the firm, not the date. Style is set below the level of the
court."**
Why: a cause read off a comparison where firm and date cannot be separated. Alderson made every
transcript from OT2010 to OT2016 and Heritage every one from OT2017 on
(`findings/scotus-transcript-firms.csv`: no term has both). The 155 is OT2016, a held-out term that
is not among the 258 arguments the paper says it studies; the text does not say so. "Leaves out"
assumes the engines are right wherever they agree. What the data show is a sharp step at the change
of firm (OT2010 183, OT2016 155, then 35 to 43), which fits the firm better than a slow drift but
cannot rule out anything else that changed in 2017.
Fix: "On the Supreme Court, where all the engines agree on words the record does not have, the
records made by Alderson (through the 2016 term) lack 155 to 183 such words per 100,000 and those
made by Heritage (from 2017) 35 to 43. The drop comes at the change of firm, not gradually, which
points to the firm's style, though the two firms never transcribed the same term."

**S9. Lines 506-508. "how much an engine tidies follows the style of the transcripts it was trained on
more than the size of its language model."**
Why: a causal claim about training data that the project never examined. There are four engines, and
section 5 itself says "Engine design and training style cannot be separated". The first half ("I
found no sign that a bigger language model means more editing") is what the numbers show.
Fix: "I found no sign that a bigger language model means more editing: Whisper, with the mid-sized
language model, tidies most, and Qwen3, with the largest, least. One explanation is the style of the
transcripts each was trained on, which this study did not measure."

**S10. Lines 418-419. "There is no trade-off between a low error rate and reversals. ... a lower error rate
does not buy fewer serious errors, in either direction."**
Why: absence of a difference among three engines, in an after-the-fact check on the Supreme Court,
stated as a general fact. Per recording a lower error rate *does* go with fewer estimated serious
errors (item 2).
Fix: "Among these four engines, I found no trade-off between a low error rate and reversals, and no
sign that the engine with the lower error rate makes fewer serious errors."

**S11. Lines 27-28, 456-467. "it is often the record that is wrong"; 57% twice; 57% against 58%.** Item 3.
Line 456 also gives "53%" with no count and no judge named: it is 400 Supreme Court spots read as
text by the local Qwen judge, corrected for the judge's own mistakes.

**S12. Lines 29 and 483-492. "where the speech is hard matters far more than which engine is used"; "The
conditions explained about 78 times as much of the variation as the choice of engine did."**
Why: (a) Supreme Court only, stated in the abstract for the whole study. (b) "78 times" is a ratio of
two small numbers: McFadden's R-squared 0.2106 against 0.0027 (record 6.1), so the conditions explain
about a fifth and the engine almost nothing. (c) The model is a description, not a test (hypothesis
11 was withdrawn). (d) The four engines were picked from the best available, so little spread between
them is partly a result of the choice. Line 491's "It is an association, not a cause" is right and
should stay.
Fix (abstract): "Fifth, on the Supreme Court, where a word falls (after a speaker change, at an
interruption, in a legal term or a name) is a far better guide to whether it is missed than which of
these four engines wrote it".

**S13. Line 594. "[Claude Code] checked each number against the project's data".**
Why: the copy still has 19 `[CHECK]` marks, a stale Nemotron row and reversal counts marked
"[CHECK: after the 8 Dec repair]". A grader who finds one wrong number will read this as a false
assurance. See the AI-use section below.

### Could be caught

**S14. Lines 512-516. "The two judges agree closely"; "The self-preference ... does not show here."**
Why: "agree closely" is the kappa of 0.81 on the 96 sentences Noah rated; on the whole sample they
gave the same level to 74% (line 306) and Qwen calls 70% more sentences serious (2.9% against 1.7%).
The self-preference range (-0.004 to +0.09) only just reaches zero, and it tests one judge and one
engine.
Fix: "The two judges mostly agree (the same level on 74% of sentences, within one level on 98%) ...
I found no clear sign of the self-preference Panickssery et al. warn about: Qwen rated the Qwen3
engine's errors 0.04 of a level lower, with a range that just includes zero."

**S15. Lines 174-176. "a search of case law for this project found no reported appeal that turned on a
reporter correcting grammar."**
Why: the search was an AI-assisted reading of open sources, and its own note says "A wider search
(Westlaw/Lexis ...) may turn one up" (`literature/true-and-accurate-transcripts/notes/legal_authorities.md`,
line 127). "A search of case law" suggests a legal database.
Fix: "I found no reported appeal that turned on a reporter correcting grammar, though I did not
search Westlaw or Lexis."

**S16. Line 52-53. "The downside of modern LLM based ASR algorithms is that the model can confidently
write something that is linguistically sensible but unfaithful to what was said, and perhaps even its
inversion."**
Why: the introduction asserts as fact what the paper then fails to find. Parakeet, the engine with
almost no language model, made the most reversals (line 414-416), and line 506 finds no sign that a
bigger language model means more editing.
Fix: "A worry about modern engines built on language models is that ..." and let section 3 answer it.

**S17. Lines 56-58. "How does the word error rate ... overlook the errors that matter most?"**
Why: the research question assumes its answer. Fix: "Does the word error rate ... tell us which
errors matter most?"

**S18. Lines 222-225 and 340. "All the engines are open models that can run on a laptop"; "Open engines
running on a laptop are much more accurate than I had assumed."**
Why: "all", then an exception in the next sentence. Nemotron, which is best on two of four data sets
after the repair, did not run on the laptop. Fix: "Three of the four engines run on a laptop ..." and
"Open engines, three of them running on a laptop, are ...".

**S19. Lines 367-369. "The reference matters as much as the rule ... nearly half the error rate."**
Why: ten calls, one engine; no figure compares the size of the two effects. 7.1 against 13.0 is 45%
lower. Fix: "The reference matters too. On the ten Earnings-22 calls ... 45% lower."

**S20. Lines 369-373. "Vendors' accuracy claims depend on the same choices."**
Why: nothing in the study scored a vendor's product or audio; `vendor-claims.md` has the vendors'
words only. Read strictly this is an inference, and "Qwen3 reaches 95% on 78% of arguments" is one
open engine on one data set. Fix: "Vendors' accuracy claims are open to the same choices: ..."

**S21. Lines 446-452. "These results agree with what people choose."**
Why: HATS is read speech judged by three people on pairs of faulty transcripts; it tests the measures,
not this study's severity levels. The paragraph's own last sentence says no meaning measure beat a
plain character count there. Fix: "A separate check on other people's data points the same way, in
part."

**S22. Lines 86-89. "Much of the field assumes otherwise."** One study is cited. Fix: "Studies in the field
often assume otherwise; Atwany et al. (2025), the closest to mine, ..."

**S23. Lines 322-323 and 540-541. "when one engine's transcript breaks down in a stretch where the others
are fine, the fault is usually ours"; "several of this project's most striking failures were ours."**
Why: "usually" has no count behind it in the paper, and the same paragraph gives a counter-example
(the 724 "Trevor Burrus"). Fix: "... the fault was often ours: three cases are named below."

**S24. Lines 553-558. "the record was wrong more often than I expected"; "the speakers the engines
already handle worst, accented speakers and speakers of African American English (Koenecke et al.
2020)."**
Why: the first comes from a sample built to find record errors. The second cites a 2020 study of
other engines; this study's own Table 2 has Earnings-22 (business calls) about as hard as EdAcc, and
it compares data sets, not speakers. Fix: "... on speakers whom earlier engines handled worst
(Koenecke et al. 2020); in this study the two data sets of accented and African American English
speech had error rates two to three times the Court's, though so did the earnings calls."

**S25. Line 384-388 and Figure 2.** Sound as written for the first draw. If the larger sample is brought
in, the figures are 1.90% (1.65 to 2.16) overall; Supreme Court 1.35%, CORAAL 1.96%, EdAcc 1.92%,
Earnings-22 3.00%. The ordering "lowest on the Supreme Court, highest on Earnings-22" holds.

**S26. Line 297. "38,937 in all [CHECK: today's count]"** against "39,369 live cases" in the technical
record's summary. Another agent's figure; flagged because it is still marked.

### Checked and found sound

Lines 15-16 (730 recordings, 627 hours: the file gives 626.5); 274-275 (sentence counts); Table 2's
Qwen3, Parakeet and Whisper rows (match `recordings.csv` to two decimals); 384-386 (level shares);
432-438 (AUC figures); 440-444 (weighted error rate); 491 ("an association, not a cause"); 465-467
("This is not a rate for all disagreements"); 518-526 (Noah against the judges, failed predictions
reported); section 5 as a whole.

---

## The AI-use statement (lines 587-606)

Accurate: Claude Code wrote nearly all the code and drafted the paper; Sonnet 5.5 and the local Qwen
3.8 27B are the judges; EmbeddingGemma, an NLI model and MiniCheck are named; Claude ran the GPU jobs
and started the RunPod runs after approval; NotebookLM for the literature.

Needs changing:

1. **"checked each number against the project's data"** overstates. Fix: "and checked the draft's
   numbers against the project's data on 8 December; an audit by Claude agents on 10-11 December found
   several that had gone stale, which I corrected [if he does]."
2. **"Claude proposed hypotheses 4 to 14, 9b and the design of the severity measure"** is not quite
   what the project's notes say. `hypothesis-tests.md` line 1192: "Noah proposed a decision tree and
   stronger models; Claude designed the features, the cross-validation and the test" (hypothesis 14).
   Line 1391: "Noah proposed measuring how substantial errors are with embeddings and negations ...
   Claude proposed the two definitions, the factors, the sample and the check". The paper also never
   names a hypothesis by number, so a reader cannot tell what "4 to 14" are. Fix: "Claude proposed
   most of the planned tests and their details; I chose which to run. I proposed measuring severity
   with embeddings and negations, and Claude designed the measure, the sample and the checks."
3. **Missing:** the 0-4 scale was "written for this study" (line 281), and its wording and the judge's
   prompt were drafted by Claude; if so, say so. The figures are drawn by code Claude wrote
   (`tools/paper_figures.py`). The small-sample statistics behind Figure 3 came from a research note
   Noah pasted in on 6 December (`research_notes/Capstone research/small-sample-severity-stats.md`);
   whichever tool wrote that note should be named. I could not tell which it was.
4. **Missing if used:** the second draw of 12,885 sentences (Sonnet only), and this audit.
5. Two `[CHECK Noah]` marks are still open in the statement itself (lines 589 and 595).

---

## Other copies (not Noah's paper)

- `paper-claude.md` lines 21-26 and 520 carry the same "barely predicts" sentences and line 410-411
  the same "none of the 24 pairs". It has no "1 million".
- `outline.md` lines 45-52: "The serious ones are mostly a lost or added 'not'" (the source of S1) and
  "The engines cannot be told apart on serious errors" (S3).
- Site: the severity page still shows the first draw only, which its README states. No instance of the
  three suspected phrases. Its title, "Most machine errors barely matter", is the judges' standard,
  not Noah's (he rated 24 of 96 serious against Sonnet's 7); the page says so lower down.
- `heilmeier-summary.md` (last updated 12 October, not reused in the paper): "Nobody publishes accuracy
  on real court audio scored as a record" (an absolute no search can prove); "Every model scored 2-4
  times worse as a record"; "Cost? Close to nothing" (since then: RunPod, and Sonnet batches of
  $38.61 for the second draw alone). Out of date, but only matters if it is handed in again.
- Midterm: the one reused claim, that Qwen3 reversed the meaning most often, is withdrawn in the paper
  at lines 411-413. Good.

---

## Corrections to the technical record

| Section | Text as it stands | Text it should be |
|---|---|---|
| Summary table (line 137) | "Can engines be ranked by serious errors? \| No: 0 of 24 pairs separate" | "No in the first draw (0 of 24 pairs separate); in both draws together (15,893 sentences, Sonnet only, 10 Dec) 4 of 24 separate, about 1 expected by chance, not predicted (6.4)" |
| 3.3, S1 row (line 219) | "0 of 24 engine pairs within a data set separate" | add "in the first draw; 4 of 24 in both draws together (10 Dec)" |
| 6.4, "Against WER" (line 1093-1094) | "per recording, WER's rank correlation with serious errors per hour is 0.64-0.92 (lowest on the Supreme Court); recordings within 0.2 points of WER differ two to ten times in serious errors per hour." | "per recording, WER's rank correlation with **the model's estimate of** serious errors per hour (Measure 2, not the judge's ratings) is 0.64-0.92 (lowest on the Supreme Court). The estimate sums over a recording's error sentences, so some of this correlation is built in. **The twelve most extreme pairs of** recordings within 0.2 points of WER (`same-wer-pairs.csv`, three per data set) differ two to ten times in estimated serious errors per hour." |
| 3.3, H2 row (line 199) | "On the Supreme Court the record has *fewer* slips than the engines" | "On the Supreme Court a *smaller share of the record's lone disagreements* are slips than of the engines' (4.7% vs 6.2%; a share of presumed errors, not a rate; the direction was seen after the test failed)" |
| 3.3, H4 row (line 202) | "Where two words sound alike, the record picks the right one more often than an engine." | Keep as the claim, and add to the result: "'Wrong pick' is the word a text-only judge (Qwen 3.8) turned down; nothing was heard." |
| Summary table (line 136) | "Serious errors per engine-hour, random sample, site's rule \| about 6 (4.2-8.1)" | Add: "by levels 3-4, the definition the paper uses, 7.9 (5.7-10.3); both draws 7.5 and 5.0" |

The same six apply to `technical-record.md`, whose text at these points is the same.

## Could not check

- **The number of error sentences after Nemotron's repair.** 987,291 is the 5 December table. The
  sentence table itself is not under `findings/`, and I did not rerun `tools/semantic_distance.py`.
  The repair changed 107 of 12,992 sentences in the second draw (0.8%), so the total will move by a
  fraction of a percent: "about 990,000" stays safe.
- **Word errors on the held-out terms** (OT2016, OT2018): not in `findings/recordings.csv`.
- **The 74%, the 53% (20 to 72%), 34 of 60, the firms' 155 and 43, the 78 times, the restart and grammar
  percentages, the reversal counts after the repair:** read in the project's files, not recomputed.
  Other agents have them.
- **Whether Claude drafted the 0-4 scale and the judge's prompt**, and **which tool wrote the
  small-sample research note**: not recorded where I looked.
- **`final-paper.pdf`**: not opened. If it was printed before Noah's last edits it may differ from
  `paper.md`.
- **Figure captions in the PNG files themselves**: I read the labels in `tools/paper_figures.py`
  (plain axis labels, no claims) and the captions in `paper.md`, not the images.
