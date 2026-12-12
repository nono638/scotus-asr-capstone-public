# Final paper: outline for Noah to mark up (7 December 2026)

Written by Claude Code from the syllabus, the midterm draft (`midterm/draft.md`) and the
results as they stand on 7 Dec. Every number below was read from a file named beside it; the
ones marked ✔ were recomputed tonight. Mark it up anywhere: keep, cut, move, "say it
differently". The questions for you are at the end.

**8 Dec: the professor's comments on the midterm are folded in** (marked *Prof.* below). His
exact words, comment by comment, are in `final-paper/professor-midterm-feedback.md`, which git
ignores; this outline gives only what they mean for the plan. The short version: open with
your years as a court reporter, move the summary paragraphs into an abstract, fold the
literature review into the introduction, write one-clause headings, define every acronym at
first use, and explain the trade-off he saw in the midterm's Figure 2 (which no longer holds;
see 4.3).

**8 Dec: Nemotron's numbers are about to change.** Its transcripts were repaired the same day
(`findings/integrity/README.md`, "The splice gap fixed"); its Supreme Court error rate drops by
about 0.3 points. Take Nemotron's figures, and its reversal count, from the files again once
`rebuild.py` has run, not from this outline.

## What the syllabus asks

- **Paper:** "no less than 15 to 20 pages", 12-point type. Quarto with a rendered PDF is
  preferred; a PDF or Word file is accepted. Plus a link to a repository with all code and
  data. Due **Sunday 13 December**.
- **Shape:** a quantitative research paper. The midterm was to be the Introduction with a
  literature review, Methods and preliminary Results; the final adds the full Results and the
  conclusions.
- **Presentation:** 10 to 15 minutes, for "peers as well as non-technical management": what
  the research is about and what the results mean, ready for questions on method. Yours is
  **Tuesday 15 December**, evening.
- **Weights:** final paper 60%, presentation 20%.
- **How it gets made:** as the midterm was. The paper is written in Markdown
  (`final-paper/paper.md`), and `tools/make_paper_pdf.py` (adapted from `midterm/make_pdf.py`, 8
  Dec) prints it to PDF through Edge, in 12-point type with page numbers. It also reports the page
  count and warns about unfinished marks, missing figures and the stale numbers listed below.
  Figures: `tools/paper_figures.py` draws them into `final-paper/figures/`. Quarto would need a system-wide install, which the project's rules forbid, and
  the syllabus accepts PDF.

## The argument in five steps (the spine; each step is a results section)

1. **Which engine is "best" depends on how you score it, and against whose transcript.**
   The same engines rank differently under the benchmark rule and as a record, and the human
   transcript's own style moves an engine's error rate by several points.
2. **Most machine errors barely matter; a few change the facts.** About 90% of error sentences
   are rated level 0 or 1, and about 2% serious. The serious ones are mostly a lost or added
   "not".
3. **The error rate does not tell you which engine makes the serious errors.** The engines
   cannot be told apart on serious errors, and a sentence's word error rate is a weak sign of
   how serious its error is.
4. **The human transcript is a judgment, not the truth.** Where the record alone disagrees
   with every engine, the record is often the one that is wrong, and on Earnings-22 the
   judges doubt the record far more than elsewhere.
5. **Where the speech is hard matters more than which engine you pick, and some "engine
   errors" were ours.** Speaker changes, interruptions, legal terms and names raise the odds
   of an error far more than the choice of engine does. Several apparent failures were our
   pipeline's, found and fixed.

Title: keep the midterm's *When the Best Score Is Not the Best Record*? It fits steps 1 to 3.

## Page budget (about 18 pages before references)

| Section | Pages | From the midterm | New |
|---|---|---|---|
| Abstract | 0.3 | the first and fourth paragraphs of 1 (*Prof.*) | the new findings |
| 1. Introduction and background | 4 | 1 and 2.1 to 2.5, merged (*Prof.*) | severity and meaning measures (HATS, MiniCheck, LLM judges), a paragraph |
| 3. Data and methods | 4 | 3.1 to 3.5, trimmed | the failure searches, the judged sample and severity scale, the two judges, checks on the judges, how hypotheses were planned before counting |
| 4. Results | 6 to 7 | 4.1 and 4.2, updated | the five steps above |
| 5. Discussion | 1.5 | 5.3 (your opinion) | what it means for courts and for evaluating engines |
| 6. Limits | 1 | 5.1 | updated |
| 7. Conclusion | 0.5 | none | new |
| AI-use statement | 0.5 | most of it | the judges, the severity model, the plans Claude proposed, the drafting |

With the literature folded into section 1, the later sections move up one number (Data and
methods becomes 2, Results 3, and so on). This outline keeps the old numbers so its
cross-references still work; renumber in `paper.md`.

The midterm draft is about 6,750 words with references; the final needs roughly 8,000 to 9,000
words of text plus six figures.

## How it should read (*Prof.*, for every section)

- **Headings:** one clause each, and say what the section finds ("Reference texts are
  transcripts", not "The reference is a judgment"; "Benchmarks hide differences between
  transcription styles", not "Transcription styles differ, and benchmarks hide it").
  Subheadings are optional; use them where they help a reader find things.
- **Acronyms:** spell each out at first use, then the short form in brackets: automatic speech
  recognition (ASR), word error rate (WER), CORAAL, ESB, HATS, AUC and so on. He was thrown by
  "ESB" appearing undefined.
- **Transitions:** each section's last sentence should lead into the next (he flagged the jump
  from 2.3 to 2.4).
- **Particular, not general:** where a sentence says "in predictable places", name the places
  in one sentence.
- **Small things:** no sentence starting with "So"; the midterm's "played and read" may have
  been marked for cutting (unclear).

## Section by section

### Abstract (new; *Prof.*)
- He marked two midterm paragraphs as abstract material: "This paper looks at how people and
  machines transcribe ..." (the three questions) and "So far I have transcribed 730
  recordings ..." (data and findings). Rewrite both with the final findings (the five steps),
  about 200 words. The second paragraph's findings (Qwen3's 146 reversals) must not carry over.

### 1. Introduction and background (the midterm's 1 and 2, merged; *Prof.*)
- **Open with your 15 years as a court reporter** (*Prof.*: he would start with it). Then the
  stakes paragraph ("In some settings none of this matters ..."). (His note "great start
  paragraph" may point at either; worth asking him.)
- Then the literature, woven in rather than a separate section. In this order, each leading
  into the next:
  1. Reference texts are transcripts (the midterm's 2.1): listeners fill gaps; the law treats
     the record as the best account, not the sound. "Reference monism" goes here.
  2. Benchmarks hide differences between transcription styles (2.2). *Prof.* asked whether
     style is set by the organisation or differs between individual stenographers: answer it
     from your experience, and cite the reporting-firm finding in 4.4 (Alderson leaves out 155
     words per 100,000 where the engines agree, Heritage 43) as evidence that it differs below
     the level of the court.
  3. Machines, like people, hear what they expect (2.3). Make "the cost shows up in
     predictable places" particular (*Prof.*): name them in one sentence.
  4. Not every error matters equally (2.4), **with Atwany et al. merged in** (2.5; *Prof.*:
     their study shows your idea is sound, that the error rate misses the catastrophic
     errors). The four ways your study differs stay, shorter.
  5. New: measuring how much an error matters: HATS (people's judgments of transcripts),
     MiniCheck (fact checking), language models as judges and their known bias toward their
     own family. Sources are in `research_notes/Capstone research/`.
- End with the public website as the other deliverable, and a sentence on what each later
  section does.
- **Change the headline findings.** The midterm's "Qwen3 reverses the meaning most often
  (146)" was a miscount and must not reappear. The new headline is the five steps above.
- Data now: 730 recordings, four data sets, four main engines (two more on EdAcc). ✔
- Check that every new citation is one you have read the passage of. Before calling the judge
  plus fact-checker idea new, a 10-minute check of arXiv 2611.37415 (open item).

### 3. Data and methods
- 3.1 Data, 3.2 Engines, 3.3 Scoring: from the midterm, with the numbers rule ("numbers read
  as whole phrases", from 17 Nov) and the normalizer findings (`findings/normalizer/`).
  - 3.1 (*Prof.*): don't apologise for four data sets ("a limit set by time"); say why they are
    enough: a court, two kinds of conversational and accented English, and business calls,
    each with a human transcript in a different style.
  - 3.2 (*Prof.*): frame the hardware as a strength: open models that run on a laptop with a
    consumer graphics card, here an NVIDIA RTX 5090 (24 GB). Nemotron, run on rented cards,
    is the exception; say so.
- 3.4 Finding the errors that matter (*Prof.* suggested the heading "Catastrophic error
  identification"; the paper's scale calls them "serious", levels 3 and 4, so pick one word and
  keep to it): the five searches (meaning, invented words, skips, edits, breakdowns), then the
  judge.
- **3.5 New: the severity measure.** A random sample of 3,008 error sentences, weighted back
  to all of them; the 0 to 4 scale with its words; Sonnet 5.5 and Qwen 3.8 as two judges; 95%
  ranges by resampling whole recordings (`findings/severity/README.md`).
- 3.6 How the judges were checked: error-free controls, a re-read, a second judge, Noah's
  ratings (plan 1).
- 3.7 Plans written before counting (`hypothesis-tests.md`), and what "held" and "failed" mean.
- 3.8 Problems along the way (the midterm's 3.5, updated): the Parakeet stall, Nemotron's
  long input, the joins. One paragraph; details go in an appendix or the repository.

### 4. Results

**4.1 The scoring rule and the reference pick the winner.**
- Error rates, pooled over every word ✔ (`site/data/finding-error-rates.csv`):

  | | Supreme Court | EdAcc | CORAAL | Earnings-22 |
  |---|---|---|---|---|
  | Qwen3 | 4.12 | 10.85 | 12.75 | 10.78 |
  | Nemotron | 5.14 | 12.79 | 12.18 | 10.77 |
  | Parakeet | 5.47 | 12.58 | 13.05 | 11.42 |
  | Whisper | 5.52 | 13.24 | 16.33 | 12.23 |

- Benchmark rule against verbatim rule: different winners in 190 of 258 arguments (74%)
  (`findings/flip/README.md`). The README's figure note is fixed (8 Dec): on the verbatim rule
  Whisper is better on 199, Qwen3 on 58, one tie. These counts use the 6-7 Nov scores, before the
  22 Nov two-pass scoring the table above uses; say so in the text.
- Two human references of the same ten calls: Whisper 13.0% against the verbatim one, 7.1%
  against the clean one (`findings/smoothing/README.md` §5).
- Vendor accuracy claims: 95% accuracy is reached by Qwen3 on 78% of Supreme Court arguments
  under the benchmark rule, by none scored as written (`findings/accuracy-bars/`). Say clearly
  that this is not the same as a reporter's 95% certification.
- Figure 1: the flip per argument (the midterm's Figure 1, redrawn with today's data).

**4.2 Most errors barely matter.**
- Level shares of the judged sample (Sonnet): 61% level 0, 29% level 1, 8% level 2, 2.0%
  serious (1.4 to 2.6). By data set: Supreme Court 1.3%, CORAAL 2.1%, EdAcc 1.8%,
  Earnings-22 3.5% (`findings/severity/`).
- Level 4 is almost all negations (91%).
- One-word answers an engine left out: 68 of 74 rated 0. As a court reporter you'd rate these
  higher (state the verbatim standard here, or in the Discussion).
- The searches find only about a fifth of the serious errors: about 6.0 an hour in the random
  sample against 1.1 an hour among the searched-for cases.
- Figure 2: the stacked bar of levels by data set (from `findings/severity/error-profile.html`).

**4.3 The error rate does not pick out the serious errors.**
- **This answers the professor's favourite question** (*Prof.*: the midterm's Figure 2, "the
  engine with the lowest error rate reverses the meaning most often", was the result he most
  wanted explained, as a trade-off). Say plainly that the midterm's count was wrong and that
  there is no such trade-off. The real finding is the one below: a lower error rate does not
  buy fewer serious errors, in either direction. That is still an answer to his question, and
  probably a more useful one for a court.
- No pair of engines separates on serious errors (0 of 24 comparisons); only 5 to 17 serious
  sentences per engine per data set.
- Reversals on the Supreme Court ✔: Parakeet 126, Qwen3 92, Nemotron 87, Whisper 81. Parakeet
  makes more than each of the others (1.37 to 1.56 times, Holm-adjusted p 0.004 to 0.032, paired
  by argument); the other three cannot be told apart (`site/data/finding-reversals.csv`;
  `tools/small_sample_stats.py`, run 8 Dec, `findings/severity/small-sample-stats.txt`). Looked at
  after the counts were seen: a check, not a planned test.
- A sentence's word error rate picks out serious sentences at AUC 0.58 (0.5 is chance); the
  count of wrong words does better (0.79); nothing tells serious from level 2 well (plan 4).
- Weighted by seriousness, only about a fifth of the word error rate is left (21%; plan 5).
- HATS-en replication: WER agrees with people 75.5%, character error rate 86.3%, embedding
  distance 83.2%, MiniCheck 83.4% (plan 3).
- Figure 3: serious share by engine and data set (`final-paper/figures/figure-3.png`, drawn 8 Dec).
  Its ranges are the Jeffreys intervals of `small_sample_stats.py`, not the resampling ranges of the
  website's chart, which come out too narrow where a group has no serious sentences (Supreme Court
  Qwen3: 0.1 to 0.7% by resampling, 0.6 to 5.2% Jeffreys). The caption must say the Jeffreys middle
  values run a little above the plain weighted shares.

**4.4 The human transcript is a judgment.**
- H7 part B: where the record alone differs by one word, the judge calls it the record's error
  about half the time (53%, range 20% to 72%).
- Your listening, laid out as the Federal Judicial Center's 1983 study (`findings/whose-error/`,
  `tally.csv`, 8 Dec; still 77 of 195 answered): where the record stands alone, it was wrong in 34
  of 60 disagreements (57%, range 44 to 68%), right in 7, neither in 1, unresolved in 18; crediting
  all 18 to the record, as the FJC's conservative count did, it is still wrong in 57% (the FJC: steno
  wrong in 58%). Not a rate for all disagreements: most strata were drawn to find record errors.
  On the 20 cards taken off the site, the record was right in 4 of 9 heard and wrong in 1.
- The judges doubt the record in 2.7% of error sentences (Sonnet, "yes"), 16 to 20% on
  Earnings-22, under 1% on the Supreme Court.
- Reporting firm, not date: Alderson leaves out 155 words per 100,000 where the engines agree,
  Heritage 43 (`findings/only-one-right/`).
- Figure 4: record-doubt share by data set (the interactive page's third chart).
- Say plainly what that doubt figure is: a side question in the severity prompt, with the record and
  **one** engine's text. The judge never saw whether the other engines agreed. Future work (Noah,
  8 Dec: "Not now"): show a judge the record and all four engines at once and ask whether the record
  is fair, tidied or wrong, with the engines' agreement as a separate signal and Noah's listening
  answers as the check (about $20 to $30 of Sonnet for the 2,956 sampled sentences).

**4.5 Where errors happen, and whose they are.**
- Error model, four engines: legal term odds 10.0, speaker change 5.8, reporter's dash 5.8,
  name 5.6; conditions explain about 78 times as much as the engine. (The midterm's 15.8 and
  "41 times" were the seven-engine 2017 fit; replace them.)
- Speaking speed (H13): errors 3 to 4 times higher at 260+ words a minute, but mostly
  crosstalk; on calm words only 1.13 to 1.46.
- Our own pipeline's errors: Parakeet stalling after a full stop (111,036 words restored);
  Nemotron on long input; Parakeet writing "Trevor Burrus" 724 times (the model's own).
  Lesson: check a surprising failure before blaming the engine.
- Figure 5: odds ratios of the error model.

**4.6 Engines edit the speaker (short; or fold into 4.2).**
- Restarts kept on the Supreme Court: Qwen3 69.6%, Nemotron 50.8%, Parakeet 44.0%, Whisper
  5.4%. African American English grammar standardised: Whisper 23.8% down to Nemotron 11.9%.
- No "rare word in, common word out" signature; how much an engine tidies follows its training
  style more than the size of its language model.

**4.7 The judges themselves.**
- Sonnet against Qwen: same level 74%, within one 98%; Qwen calls more serious (2.9% against
  1.7%). Qwen does not go easier on the Qwen3 engine (+0.04 of a level; plan 2).
- Sonnet against itself: 12.5% of levels change on a re-read, about as big as the gaps between
  engines.
- Your ratings against the judges (plan 1, run 8 Dec on 96 sentences; four you could not rate are
  left out): within one level of Sonnet on 79%, quadratic kappa 0.50 (0.36 to 0.61); of Qwen 80%,
  0.56. You rate higher (+0.74 of a level against Sonnet; higher on 51, lower on 5) and call 24
  serious where Sonnet calls 7 (both: 5). The judges agree with each other at kappa 0.81 and Sonnet
  with itself at 0.96. Predictions 1 and 2 (Sonnet) fail; 3 holds only as worded. This belongs in
  4.2 too: the 2.0% serious share is the judges' standard, not a court reporter's.

### 5. Discussion
- For a court: the error rate is the wrong number to buy on. What matters is how often a
  serious error happens and whether a reader would notice it; a fluent wrong sentence is the
  danger.
- For evaluating engines: score against more than one reference, or at least know the
  reference's style; check the pipeline before blaming the engine.
- A severity standard for a verbatim record: the judge rated lost one-word answers 0; a
  reporter would not.
- The midterm's 5.3 (your opinion), updated.

### 6. Limits
- Nothing was heard except your listening sample; every severity label is a language model
  reading text.
- The record is the yardstick and is sometimes wrong.
- Serious counts are small; the searches' counts are a floor.
- Some checks were added after results were seen (each is labelled in `hypothesis-tests.md`).
- Engine design and training style cannot be separated; Parakeet is the only engine with
  almost no language model.
- You have a stake in the answer as a court reporter.

### 7. Conclusion (half a page, new)

### AI-use statement
- Update the midterm's: Claude proposed hypotheses 4 to 14, 9b and the severity design; Sonnet
  5.5 and Qwen 3.8 are the judges; Claude drafted the paper from your outline and answers.

## Numbers that must not appear (out of date or wrong)

- The reversal counts 146/121/80 (miscount) and 124/93/89/81 (midterm; now 126/92/87/81 ✔).
- "4 serious of 188": a weighted share times 188, not a count.
- The flip README's 234 (against 199).
- The midterm's "8 to 13% judged serious": that was searched-for cases, not comparable.
- The midterm's error-model figures (15.8, "41 times").
- The error-rate tables in `findings/nemotron/README.md` and `findings/numbers/README.md`
  (before the Nemotron splice and the Whisper re-run).
- The invented-words table in `findings/invented-words/README.md` (before the Whisper re-run).

## Work still to do for the paper (Claude, no GPU)

1. Plan 1 when you stop rating.
2. ~~The small-sample statistics script into `tools/` and run~~ (done 8 Dec: same output as the note).
3. ~~The whose-error tally~~ (done 8 Dec, FJC layout; no new answers since 23 Nov).
4. ~~Figures as stills for the PDF~~ (done 8 Dec: figures 1 to 5 in `final-paper/figures/`; captions
   to write with the text).
5. ~~Fix the flip README's 234/199~~ (done 8 Dec).
6. The repository link: nothing was sent to the public repository on 6 or 7 Dec, so it lacks at
   least those days' work; bringing it up to date is done with the publish-public skill, when
   you ask.

## A schedule

| Day | You | Claude |
|---|---|---|
| Mon 7 | — | this outline |
| Tue 8 | mark up the outline; rate more of the 100 | items 2, 3, 5 above |
| Wed 9 | answer questions as they come | draft sections 3 and 4 |
| Thu 10 | read sections 3 and 4 | draft 1, 2.6, 5, 6, 7; figures |
| Fri 11 | stop rating; read the whole draft | plan 1 into 4.7; full PDF |
| Sat 12 | revise in your own words | check every number again |
| Sun 13 | submit PDF and repository link | — |
| Mon 14 | — | slides from the paper's figures |
| Tue 15 | rehearse; present | — |

## Presentation sketch (12 to 14 minutes, about 10 slides)

1. The question, with one clip: a fluent machine sentence that says the opposite.
2. Who I am and why it matters (court reporting, the stakes).
3. Data and engines, one picture.
4. The scoring rule picks the winner (Figure 1).
5. Most errors don't matter, a few change the facts (Figure 2).
6. The error rate can't tell you who makes the serious ones (Figure 3).
7. The human transcript is a judgment (Figure 4, and one clip).
8. Where errors happen (Figure 5).
9. What a court should ask a vendor.
10. Limits, and the website.

## Questions for you

1. ~~Did Professor Hagstrom give feedback on the midterm?~~ Yes; folded in 8 Dec (*Prof.*
   above; his words in `professor-midterm-feedback.md`). Still open from it: (a) merge the
   literature review into the introduction completely, as above, or keep a short separate
   background section? (b) "Catastrophic" or "serious" for levels 3 and 4? (c) his "great start
   paragraph" note and the mark on "played and read" are unclear; ask him if it matters.
2. Is the five-step argument the story you want to tell? Which step leads?
3. Keep the title?
4. How much of the website goes in the paper: a section, or a paragraph and a link?
5. Keep section 5.3, your opinion?
6. The repository link: the public one (bring it up to date first), or the private one shared
   with the professor?
