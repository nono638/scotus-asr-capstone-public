# Item 8: the scoring rule, and the accent and African American English claims

Audited 10-11 December 2026 by a Claude Code sub-agent (AI). No GPU, no network, no paid calls.
Script: `tools/audit_overnight_verbatim_accents.py` (reads only; about two minutes). Tables it wrote:
`findings/overnight-audit/08-wer-by-rule.csv`, `08-restarts-cost.csv`, `08-hm-tokens.csv`,
`08-coraal-groups.csv`, `08-coraal-contrasts.csv`, `08-coraal-clean.csv`, `08-earnings-regions.csv`,
`08-aae-rates.csv`. I also ran `tools/literature_vs_ours/litcheck4.py` (it only prints).

## Summary

- **Holds:** the two rules are coded as the paper describes them in outline, one rule is used for all four
  data sets, and every benchmark figure I recomputed matches its CSV (Table 2's three non-Nemotron rows, the
  CORAAL part, tape and men/women figures, the EdAcc and Earnings-22 group figures, the 78% and "none" for
  95% accuracy). The winner really does depend on the rule.
- **Changes (stale figures in both paper drafts):** Table 2's Nemotron row is from before the 8 December
  repair (should be 4.87 / 12.73 / 12.16 / 10.48); the African American English shares 23.8% and 11.9%
  should be 24.4% and 12.0%; Whisper against the two Earnings-22 references 13.0% and 7.1% should be 12.8%
  and 6.8%; Nemotron keeps 51.0% of restarts, not 50.8%; "76 video calls" in EdAcc is 61 calls in 76
  recordings.
- **Change the wording:** the paper's description of the benchmark rule leaves out the project's own "hm"
  filler rule, which is the only reason Nemotron leads on CORAAL (it wrote 18,373 such words, 1.12 points).
  The 74% "flip" is Qwen3 against Whisper only, on scoring from 6-7 November; on today's files it is 208 of
  258 (81%). The benchmark rule is not neutral between engines: counting restarts costs Whisper 1.0 point on
  the Supreme Court and 1.2 on Earnings-22 (others 0.2 to 0.5), and dropping fillers saves Parakeet and
  Nemotron about 2 points on the Court. Say so.
- **Cut or reword:** "the speakers the engines already handle worst, accented speakers and speakers of
  African American English" (paper.md line 557) is not something this project's data can show. There is no
  white-speaker or unaccented baseline, second-language speakers in EdAcc did not score worse than
  first-language ones, and data sets differ in everything at once. Attribute it to Koenecke et al. only.
- **Technical record:** the Earnings-22 "Asian region 2.1 times" rests on five calls with broken references
  (four with Korean speech the reference leaves out, one truncated); without them it is 1.3 to 1.7 times,
  like the Romance regions. The CORAAL men/women gap exists only in the digital parts. Neither is in the
  papers, so neither needs a paper change.
- The audio-conditions work does **not** shrink the CORAAL or EdAcc gaps: Princeville against Rochester is
  2.6 times on all words and 2.75 times on interviewees' clean seconds.

---

# Part A. The scoring rule

## A1. What the code does

**Where claimed.** `final-paper/paper.md` lines 252-260 (and `paper-claude.md` 241-249, same words):
"the **benchmark rule**: OpenAI's English normaliser (Radford et al. 2023), the one leaderboards use, plus
a few fixes for differences nobody can hear, such as "U.S." split in two, and numbers read as whole
phrases; the **verbatim rule**: punctuation, capitals, fillers and the reporter's "--" all count".
Technical record 5.2 and the terms table in section 1 (line 67).

**The code.** `pipeline/scotus_asr/scoring/normalize.py` (`_standard`, `_lowercase_nopunct`, `_verbatim`,
`normalize_tokens`) and `pipeline/scotus_asr/scoring/harmonise.py` (`fix_words`, `fix_words_verbatim`,
`respace`). I ran `normalize_tokens` on test words to confirm each line below.

| | Benchmark rule (`standard`, `harmonise=True`) | Verbatim rule |
|---|---|---|
| Case | lower-cased | counts |
| Punctuation | removed | counts: a word with a missing comma is a wrong word; "--" is a word of its own, which no engine writes |
| Numbers | to digits, a run of number words read as one number ("twenty one" = 21; since 17 Nov) | as written |
| Contractions | expanded ("don't" = "do not", "gonna" = "going to", "'cause" = "because", "y'all" = "you all", "I'ma" = "I am going to"); "ain't" becomes "aint"; "finna" and "tryna" are left alone | as written |
| Fillers | "uh", "um", "hmm", "mm", "mhm" dropped (OpenAI's list); plus the project's rule: any word made only of h's and m's ("hm", "hmmm") dropped | count |
| Backchannels | "uh-huh", "mm-hmm", "mhm" are all turned into one **counted** word ("uhhuh") by the project's alternates list. OpenAI's normaliser alone drops "mm-hmm" and "mhm" entirely | count |
| False starts, cut-off words | **count**: "it- it- it w-" is four reference words ("it it it w"); an engine that writes "it" once has three deletions | count |
| Repeated words | **count** ("we -- we" is "we we") | count, and so does the dash |
| Spelling | British to American (OpenAI's table); the project's alternates ("alright" = "all right", "OK" = "okay", "versus" = "v."); spacing and hyphens forgiven at the spot from a 1,350-pair list | only compound spacing and split digits forgiven |
| Bracketed text | "(Laughter.)" removed | counts |

The normaliser is applied **one word at a time** (so each scored word can be traced to its time), not to
the whole text as the leaderboards do. Number phrases were the one place this mattered, and they have been
handled as whole phrases since 17 November (`findings/numbers/README.md`).

**Verdict: holds with a changed wording.** The outline is accurate. Two things are missing and one is
understated:

1. The "hm" rule is not "a difference nobody can hear" in the paper's sense; it is a stated choice that
   decides a rank (A4 below). It must be named.
2. "A few fixes" is about 30 rules and a 1,350-pair spacing list. They move every engine 0.13 to 0.48
   points (A3).
3. The verbatim rule's dash: every "--" in the Court's record is a word no engine can match.

Suggested wording for the benchmark bullet: "OpenAI's English normaliser (Radford et al. 2023), the one
leaderboards use, followed by my own rules for differences that are only how a word is written ("U.S."
against "US", "v." against "versus", "red-nosed" against "red nosed"), numbers read as whole phrases, and
one choice of mine: every spelling of the closed-mouth "hm" sound is treated as a filler. Fillers ("uh",
"um") are dropped on both sides; repeated words and false starts are not."

## A2. Is the rule the same for all four data sets?

Yes: one rule, one code path, no data-set switch in `normalize.py` or `harmonise.py`. But three things make
it land differently on each data set.

1. **Each reference is cleaned first, by its own loader** (`pipeline/scotus_asr/corpora/*.py`). CORAAL:
   pause rows dropped; any row with a bleeped name or unintelligible stretch set aside whole; `/best
   guess/` slashes removed and the words kept; `<laugh>` and `(notes)` removed; overlap brackets removed;
   the hyphen of a cut-off word removed and the fragment kept as a word (as Koenecke et al. 2020 did).
   EdAcc: tags removed, read-aloud passages set aside. These are reasonable, and documented in each file's
   docstring. They are not in the paper.
2. **The project's extra rules were written from Supreme Court spots** (157 flagged spots, October;
   citations, case names, Roman numerals after "Article"). Their effect by data set, from
   `findings/normalizer/counts.csv` (matches; my recompute):

   | Data set | Change in pooled error rate, project rules against OpenAI's alone | Reference words, change |
   |---|---|---|
   | Supreme Court | -0.39 to -0.45 points | -8,517 |
   | Earnings-22 | -0.38 to -0.48 | -1,035 |
   | EdAcc | -0.13 to -0.22 | -222 |
   | CORAAL | **+0.30 to +0.40** | **+10,411** |

   CORAAL goes up because "mm-hmm" and "mhm" become a counted word under the project's rules and vanish
   under OpenAI's. That is 10,411 extra reference words, mostly the interviewer's or interviewee's
   back-channel. So on CORAAL the project counts "mm-hmm" (a yes) but not "hm" or "mm". That is defensible
   ("mm-hmm" is an answer) but it is a second unstated choice, and it interacts with the "hm" rule: an
   engine that writes "hm" for the record's "Mm-hmm" is charged a missing word, where OpenAI's alone
   charges nothing.
3. **The references follow different conventions, and the rule does not level them.** The Court's record
   has no fillers and few false starts; CORAAL and Earnings-22 keep both; EdAcc has no punctuation or
   capitals (so no verbatim score; the paper does not say this, and should in 2.3). Fillers are levelled by
   the benchmark rule. Restarts and cut-off words are not (A5).

**Verdict: holds** that one rule is applied to all four. **Add one sentence** to the paper's 2.3: "EdAcc's
reference has no capitals or punctuation, so it has no verbatim score."

## A3. How much the error rate moves between the rules

**Numerator and denominator.** Errors (substituted + dropped + added) over reference words, pooled over
every recording of a data set. Whole data sets, no sample. Benchmark figures from `findings/recordings.csv`
(`tools/build_data.py`, scored afresh). "OpenAI's alone" from `findings/normalizer/counts.csv`
(`tools/normalizer_audit.py`; note it still has the "hm" rule and whole number phrases in it, so it is not
purely OpenAI's). Lower-case and verbatim from each line-up run's stored `results/scores.csv` on `D:`
(scored without the project's second pass; their `standard_numbers` column equals the "OpenAI's alone"
column to two decimals, which is my check that I read the right runs).

Pooled word error rate, %:

| Data set | Engine | Benchmark (paper's Table 2 rule) | OpenAI's alone (+hm, +number phrases) | Lower case, no punctuation, fillers and contractions kept | Verbatim |
|---|---|---|---|---|---|
| Supreme Court | Qwen3 | 4.12 | 4.56 | 4.88 | 15.22 |
| | Nemotron | 4.87 | 5.32 | 7.39 | 17.94 |
| | Parakeet | 5.47 | 5.92 | 7.90 | 16.84 |
| | Whisper | 5.52 | 5.91 | 5.77 | 14.29 |
| CORAAL | Nemotron | 12.16 | 11.76 | 14.00 | 30.31 |
| | Qwen3 | 12.75 | 12.39 | 15.29 | 27.95 |
| | Parakeet | 13.05 | 12.73 | 14.54 | 26.53 |
| | Whisper | 16.33 | 16.03 | 19.38 | 34.26 |
| Earnings-22 | Nemotron | 10.48 | 10.93 | 16.05 | 31.31 |
| | Qwen3 | 10.78 | 11.16 | 14.77 | 25.35 |
| | Parakeet | 11.42 | 11.90 | 13.72 | 28.23 |
| | Whisper | 12.23 | 12.66 | 15.66 | 25.57 |
| EdAcc | Qwen3 | 10.85 | 10.98 | 14.25 | none (reference has no punctuation) |
| | Parakeet | 12.58 | 12.71 | 14.90 | |
| | Nemotron | 12.73 | 12.95 | 15.11 | |
| | Whisper | 13.24 | 13.41 | 16.51 | |

**Matches.** Benchmark column = `recordings.csv` = each `benchmark.csv` "all" row = technical record 6.1.
CORAAL and Earnings-22 verbatim in `findings/{coraal,earnings22}/benchmark.csv` (26.63, 28.09, 30.31, 34.29;
25.15, 25.34, 28.09, 31.31) are within 0.15 of the stored-score figures above (the CSV has the project's
spacing rules applied; the stored scores do not).

**What moves, and who wins:**

- Project rules against OpenAI's alone: 0.13 to 0.48 points. One order changes: Whisper and Parakeet swap
  on the Supreme Court (5.91 / 5.92 against 5.52 / 5.47), a tie either way. The record's "normaliser choice
  can change the order" (6.1) is true only of that tie.
- Lower case with fillers kept: the order changes on three data sets. Supreme Court: Qwen3, Whisper,
  Nemotron, Parakeet (benchmark: Qwen3, Nemotron, Parakeet, Whisper). CORAAL: Nemotron, Parakeet, Qwen3,
  Whisper. Earnings-22: Parakeet, Qwen3, Whisper, Nemotron (benchmark: Nemotron first). Caution: this rule
  also keeps contractions and does not turn number words into digits, so Nemotron's 5-point jump on
  Earnings-22 is mostly numbers written as spoken, not fillers. No file isolates fillers alone.
- Verbatim: Supreme Court Whisper, Qwen3, Parakeet, Nemotron; CORAAL Parakeet, Qwen3, Nemotron, Whisper;
  Earnings-22 Qwen3, Whisper, Parakeet, Nemotron.
- The best engine of the four differs between the benchmark and verbatim rules in 215 of 258 Supreme Court
  arguments (83%), 181 of 271 CORAAL recordings (67%) and 65 of 125 Earnings-22 calls (52%)
  (`findings/accuracy-bars/per-recording.csv`, 2 December, Nemotron before its repair; computed here).

## A4. Figures in the paper that depend on the choice

**(a) Table 2** (paper.md 344-351; paper-claude.md 333-340). Qwen3, Parakeet and Whisper rows: **match**.
Nemotron row "5.14 | 12.79 | 12.18 | 10.77" is before the 8 December repair: **changes** to
**4.87 | 12.73 | 12.16 | 10.48** (`recordings.csv`; the paper's own [CHECK] mark asks for this). After the
change Nemotron, not Qwen3, is best on Earnings-22 (10.48 against 10.78; the site calls that gap "within
chance"), and the sentence above the table ("about 11 to 12% on the other three data sets") becomes "about
10 to 12%".

Two cautions on Table 2 that come from the rule:

- **Nemotron's CORAAL lead exists only under the "hm" rule.** I counted the words each engine wrote that
  only the project's rule drops (`08-hm-tokens.csv`, from the raw transcripts): Nemotron 18,373 on CORAAL
  (the code's docstring says 18,364; matches within nine) and 1,893 on EdAcc; every other engine 0 to 13
  per data set. If each were counted as an added word, Nemotron would be up to 1.12 points higher on CORAAL
  (about 13.3, third, behind Qwen3 12.75 and Parakeet 13.05) and up to 0.62 higher on EdAcc (about 13.35,
  last of the four). The site says this on the CORAAL page ("it leads only because we count every spelling
  of 'hm' as a filler"). The paper does not. Add a table note: "Nemotron leads on CORAAL only because every
  spelling of "hm" is treated as a filler; counted as words, it would be third."
- **Qwen3's Earnings-22 figure is pulled up by five calls with broken references** (see B6). Without them
  Qwen3 is 9.44 and Nemotron 9.90 (`08-earnings-regions.csv`).

**(b) The flip** (paper.md 21, 353-361): "crowned different engines in 190 of the Court's 258 arguments
(74%)... Under the verbatim rule Whisper is better in 199 arguments and Qwen3 in 58, with one tie."
Numerator: arguments where Qwen3's benchmark rate is below Whisper's and Whisper's verbatim rate is below
Qwen3's. Denominator: all 258. Code: `tools/flip.py`, `findings/flip/per-argument.csv`. Recomputed: 249,
199, 58, 1 tie, 190 (73.6%). **Matches.** The paper already says these are the 6-7 November scores. On
today's files (`accuracy-bars/per-recording.csv`: today's benchmark scores, verbatim from the current
line-up's runs) I get Qwen3 better on the benchmark rule in 248, Whisper better verbatim in 218, Qwen3 in
40, both at once in **208 of 258 (81%)**. "The pattern is the same" **holds**; it is a little stronger.
**Changed wording for the abstract:** "the benchmark rule and a verbatim rule disagree about which of two
leading engines is better in about three quarters of the Court's arguments". "Crown different engines"
reads as all four engines; that figure is 83% and is not what was counted.

"Most of that difference is punctuation and capitals: on the words alone, Qwen3 is closer to the record in
most arguments" (line 359): on the lower-case rule (fillers kept) Qwen3 is better than Whisper in 219 of
258 arguments on the current runs' stored scores (the flip README says "about 238", from older runs).
**Holds.**

**(c) Two references** (paper.md 367-369): "Whisper scores 13.0% against the verbatim one and 7.1% against
the clean one: the same engine, the same audio, nearly half the error rate." These are the 1-10 November
runs (`findings/smoothing/README.md`). Rerunning `litcheck4.py` on today's line-up: **12.83% and 6.80%**
on the lower-case rule (fillers kept), and **9.59% and 6.50%** on the benchmark rule. **Changes** to
"12.8% ... and 6.8%", and the sentence should name the rule ("with capitals and punctuation ignored and
fillers kept"). Under the benchmark rule the drop is a third, not a half. Worth adding, because it is the
paper's point in one line: under the benchmark rule Whisper is the **worst** of the four against the
verbatim reference (9.6; others 7.1 to 8.1) and the **best** against the clean one (6.5; others 9.1 to
10.6).

**(d) 95% accuracy** (paper.md 370-371): "Qwen3 reaches "95% accuracy"... on 78% of the Supreme Court
arguments under the benchmark rule, and on none scored as written." Recomputed from
`accuracy-bars/per-recording.csv`: 77.5% and 0. **Matches; holds.**

**(e) Restarts kept** (paper.md 503-505): Qwen3 69.6%, Nemotron 50.8% [CHECK], Parakeet 44.0%, Whisper
5.4%. `findings/failures/edits/restart-rates.csv`: 69.6, **51.0**, 44.0, 5.4. Nemotron **changes** to
51.0%. Numerator: restarts (a 1-to-3-word repeat inside one turn, found by a rule in `tools/find_edits.py`)
that the engine wrote in full; denominator: all 31,468 in the Court's record.

## A5. Does any engine gain or lose unfairly?

Three effects, in different directions. None is in the paper.

1. **Restarts count, and Whisper drops them by design.** From `restarts-dropped.csv.gz` I counted the words
   each engine lost by writing a restart once (`08-restarts-cost.csv`; each lost word taken as one error):

   | Data set | Qwen3 | Nemotron | Parakeet | Whisper |
   |---|---|---|---|---|
   | Supreme Court, points of error rate | 0.23 | 0.42 | 0.46 | **1.03** |
   | Earnings-22 | 0.31 | 0.31 | 0.25 | **1.19** |
   | EdAcc | 0.28 | 0.15 | 0.47 | 0.79 |
   | CORAAL | 0.16 | 0.07 | 0.09 | 0.41 |

   Without those words the Supreme Court column of Table 2 would read Qwen3 3.89, Nemotron 4.45, Whisper
   4.49, Parakeet 5.01: Whisper moves from last to level with second. On Earnings-22 Whisper would be 11.04
   and pass Parakeet (11.17). So more than half of Whisper's 1.40-point gap to Qwen3 on the Court (0.80
   of it: Whisper's 1.03 less Qwen3's 0.23) is restarts written once. Whether that is "unfair" depends on the
   question: a court record keeps restarts, so for the paper's question it is a real loss. But the paper
   should say that the benchmark rule forgives a dropped "uh" and charges a dropped "we -- we".
2. **Fillers are dropped, which helps the engines that write them.** On the Supreme Court, whose record has
   no fillers, keeping fillers (the lower-case rule) raises Parakeet from 5.9 to 7.9 and Nemotron from 5.3
   to 7.4 (their added words double, 1.2-1.4% to 2.5-2.7% of reference words), and leaves Whisper where it
   was (5.9 to 5.8) and Qwen3 near it (4.6 to 4.9). The benchmark rule spares Parakeet and Nemotron about
   2 points there.
3. **The "hm" rule helps Nemotron alone** (A4a): up to 1.12 points on CORAAL, 0.62 on EdAcc.

OpenAI's own caution, which the paper quotes (line 117), is that the normaliser may be fitted to Whisper's
style. On these data the opposite shows too: the rule's one un-normalised disfluency (restarts) is the one
Whisper removes.

**Verdict:** no figure changes. **Add two sentences** after Table 2, for example: "The benchmark rule is
not neutral between engines. It drops fillers, which spares the engines that write them (about 2 points
for Parakeet and Nemotron on the Court), but it counts a restart written once as missing words, which
costs Whisper about 1 point on the Court and on Earnings-22 and the others 0.2 to 0.5."

## A6. Is the rule compared with a standard one, and do the figures agree with published ones?

- **Against OpenAI's normaliser alone:** yes, `tools/normalizer_audit.py` and the site's "How errors are
  counted" page. 84,183 of 2,284,099 errors under OpenAI's rule are the same words written two ways (3.7%;
  Supreme Court 7.5%; CORAAL 1.6%, Earnings-22 3.0%, EdAcc 1.3%). **Matches** (record 5.2 says "4%" and
  "8%"). Not in the paper; it could be one sentence.
- **Against the Open ASR Leaderboard's:** the README says its copy of the normaliser was read on 22 November
  and credited. No number in the project is scored with the leaderboard's own code. **Could not check**
  beyond that.
- **Against published error rates** (`findings/literature-vs-ours/claims.csv`; ours recomputed here):

  | Published | Ours | Reasonable? |
  |---|---|---|
  | Whisper large-v2 long-form, Earnings-22 12.6%, CORAAL 19.6% (Radford et al. 2022) | large-v3: 12.23%, 16.33% | Yes: newer model; their CORAAL is 231 interviews with snippet preprocessing, ours 271 whole recordings with the interviewer |
  | Whisper on EdAcc 16.4% dev, 19.7% test (Sanabria et al. 2023) | large-v3: 12.58% dev, 13.86% test | Plausible, 4 to 6 points lower: newer model, longer context. Not explained further |
  | OpenAI API 13.1% against verbatim, 6.4% against clean, Earnings-22 Subset 10 (McNamara et al. 2024) | 12.83%, 6.80% | Yes, within 0.4 |
  | Open ASR Leaderboard, short-form average: Qwen3 5.76, Parakeet v3 6.32, Whisper large-v3 7.44; long-form average: Parakeet v3 10.7, Whisper large-v3 11.2 (Srivastav et al. 2025, read from the PDF in `literature/pdfs/`) | Same order on EdAcc and the Court (Qwen3, Parakeet, Whisper); Parakeet ahead of Whisper on CORAAL and Earnings-22 | Order agrees. The paper gives only averages over several data sets, so no figure can be matched one to one |
  | Qwen3 through its maker's own inference code, 12 recordings (`findings/qwen3-official-check.csv`) | Ours 7.36% mean, official 6.92% | Our pipeline is 0.1 to 0.8 points worse per data set (Court 4.70 against 4.59; CORAAL 10.19 against 9.42) |

  Nothing here suggests the scoring is off. The paper's "At its release the best engine scored 19.7%"
  (line 215) follows Sanabria et al.'s own abstract; their Table 1 shows an unnamed commercial engine at
  18.7% on the test set, so "the best open engine" would be safer. **Holds with that one word.**

---

# Part B. Accent and African American English claims

## B0. The list, sorted

| # | Claim | Where | Verdict |
|---|---|---|---|
| 1 | "interviews in African American English, accented conversations" (description of the data) | paper.md 17, 204, 214-218 | Defensible; fix "76 video calls" (B1) |
| 2 | Table 2's CORAAL and EdAcc columns | paper.md 344-351 | Defensible as numbers; Nemotron row stale; add the "hm" note (A4a) |
| 3 | "On CORAAL, Whisper rewrites 23.8% of the African American English grammar features counted into standard English, down to 11.9% for Nemotron" | paper.md 505-506 | Changes: 24.4% and 12.0% (B2) |
| 4 | "that burden would fall hardest on the speakers the engines already handle worst, accented speakers and speakers of African American English (Koenecke et al. 2020)" | paper.md 555-558 | Not defensible as the project's own finding; reword (B3) |
| 5 | "Koenecke et al. (2020) found commercial engines made almost twice as many errors for Black speakers... but before scoring they changed "aks" to "ask" and removed fillers" | paper.md 124-127 | Defensible; checked against the PDF (B4) |
| 6 | Serious share "CORAAL at 2.1% and EdAcc at 1.8%" | paper.md 387-388 | Another agent's item (severity); not audited here |
| 7 | CORAAL by part: "PRV 17-23%, DC 9-18%, ROC 6-10%; gaps beyond chance"; "tape parts 5.6-6.3 points worse" | site `finding-other-studies.html`; `claims.csv`; record 6.1 | Defensible as description, with the confound stated (it is) (B5) |
| 8 | "Men 1.7-2.6 points higher (15-18% higher...); beyond chance for all four engines" | same; record 6.5 | Defensible with a changed wording: the gap is only in the digital parts (B5) |
| 9 | CORAAL interviewee men 1.30 times women; interviewers 1.70 times | record 6.9; audio-conditions README | Defensible as description (B5) |
| 10 | Earnings-22 "Asian (28 calls) 16.3% ... 2.07 (1.57-2.74)"; "Asian-region calls 2.1x English-region" | record section 2 (line 147), 6.9; audio-conditions README | Not defensible as an accent figure; reword (B6) |
| 11 | EdAcc "East and Southeast Asian (24) 16.5% 1.42 (1.13-1.78)... which matches Earnings-22's Asian-region calls"; "other groups not distinguishable" | record line 147, 6.10 item 8 | Defensible with a changed wording (B7) |
| 12 | EdAcc first language: another language 1.05 (0.87-1.27) against English only | record 6.9 | Defensible as written (B7) |
| 13 | EdAcc: conversations with a Jamaican, Nigerian, Kenyan or Indonesian speaker "2.4-3.2 points worse, all engines, beyond chance; L2 speakers as a group are not worse" | site `finding-other-studies.html`; `claims.csv` | Defensible as written; 8 conversations (B7) |
| 14 | "The best engine's word error rate is 4.1% on Supreme Court speech, 10.8% on accented speech and 12.2% on African American Language" | site `finding-speech-types.html`, `finding-best-engine.html` | Defensible as description; the 12.2% rests on the "hm" rule (A4a) |
| 15 | "Engines get 83.7-87.8% of CORAAL words right" beside Jones et al.'s court reporters' 82.9% | site; `claims.csv` (verdict "not comparable") | Defensible only with its "not comparable" verdict, which the site shows. Keep it out of the paper |
| 16 | "Nemotron standardises least on all six common features"; zero copula 37 / 26 / 26 / 17% etc. | record 6.2 | Matches (B2) |

No sentence I found on the site, in the papers or in the technical record says the engines "are biased
against" a group. The wording is descriptive throughout, with one exception (claim 4).

## B1. The data-set descriptions

**Where.** paper.md 214-218: "EdAcc...: 76 video calls, about 36 hours"; "CORAAL: 271 interviews in African
American English, about 161 hours."

**Recomputed** from `recordings.csv`: EdAcc has 76 recordings, 35.6 hours, from **61 conversations** (the
recording names share a conversation number; 122 speakers, two a call). CORAAL has 271 recordings, 160.9
hours, of **221 interviewees** (some interviews are split into two or more files).

**Verdict: changes** to "61 video calls (76 recordings), about 36 hours". CORAAL: "271 recordings of
interviews with 221 speakers" is more exact; "271 interviews" is tolerable.

## B2. African American English grammar rewritten (claims 3 and 16)

**Where.** paper.md 505-506 and paper-claude.md 494-495 (quoted above, with a [CHECK]); record 6.2;
`findings/smoothing/README.md`; site `finding-tidying.html` (examples only, no share).

**Numerator.** Places where the engine wrote the standard-English form. Counted by a Python rule, not a
judge: `tools/find_edits.py`, nine features (zero copula, habitual "be", "ain't", third-person -s, "we
was", double negatives, existential "it", completive "done", "finna"), each with a strict pattern, sorted
into kept / standardised / other. "Other" means misheard or the stretch lost.

**Denominator.** All 6,870 places in the CORAAL references where a rule finds a feature. The whole data
set, no sample. They come from 250 of the 271 recordings and 222 speakers (633 places, 9%, are an
interviewer's). The rule's precision was checked by hand on 30 random places in October (all real), on two
of the eight parts and three engines; not since.

**Recomputed** from `findings/failures/edits/dialect-rates.csv` (component "all") and
`dialect-instances.csv`; ranges resampled by speaker, 2,000 draws (`08-aae-rates.csv`):

| | Whisper | Parakeet | Qwen3 | Nemotron |
|---|---|---|---|---|
| Standardised, of 6,870 | **24.4%** (23.1-26.0) | 19.9% (18.6-21.3) | 18.2% (16.5-19.9) | **12.0%** (10.7-13.4) |
| Kept | 49.9% | 58.3% | 61.0% | 71.8% |
| Standardised, interviewees only (6,237) | 24.4% | 19.7% | 17.7% | 11.8% |
| Standardised, where the words either side were right | 28.8% | 22.0% | 20.1% | 12.8% |
| Standardised, tape parts / digital parts | 27.3 / 22.7% | 22.5 / 18.2% | 19.4 / 17.4% | 14.0 / 10.8% |

Whisper minus Nemotron, same speakers: 12.4 points (11.3 to 13.6). Whisper minus Qwen3 6.3 (5.0 to 7.5).
Parakeet minus Qwen3 1.7 (0.5 to 2.9). The order holds in tape and digital parts and with interviewers
left out. Per-feature shares in record 6.2 (37 / 26 / 26 / 17 and so on) **match**.

**Verdict: changes.** 23.8% and 11.9% are the 11 November count (6,907 places). Today's file gives
**24.4% and 12.0%** of 6,870. This is the "stale AAE figure" that `WHERE-I-LEFT-OFF.md` (line 220) and
record section 10 (row 13) name. Suggested sentence: "On CORAAL, a rule found 6,870 places where the
transcript has one of nine African American English grammar features. Whisper wrote the standard-English
form at 24.4% of them and Nemotron at 12.0%, with Parakeet (19.9%) and Qwen3 (18.2%) between." Keep "a
rule found": nobody has listened, and at about a quarter of the places for Whisper the engine wrote
something else again.

## B3. "The speakers the engines already handle worst" (claim 4)

**Where.** paper.md 555-558, paper-claude.md 544-547: "But that burden would fall hardest on the speakers
the engines already handle worst, accented speakers and speakers of African American English (Koenecke et
al. 2020)."

**What the project's data can and cannot show.**

- CORAAL has only speakers of African American English. `claims.csv` itself says of Koenecke's gap: "we
  have no white-speaker baseline... not comparable".
- Comparing CORAAL (12 to 16%) with the Supreme Court (4 to 5.5%) compares interviews with courtroom
  speech, tape with a courtroom microphone, and a verbatim reference with a cleaned one.
- In EdAcc, speakers whose first language is not English were **not** measurably worse than English-only
  speakers (1.05 times, 0.87 to 1.27; record 6.9), and conversations of two second-language speakers were
  0.6 to 2.0 points *better* than two first-language speakers, within chance (`claims.csv`). Only some
  groups were worse (B7).
- Koenecke et al. (2020) support the African American English half (five commercial engines of 2019). They
  did not study accented or second-language speakers.

**Verdict: holds with a changed wording.** "But that burden would fall hardest on speakers whom earlier
studies found engines serve worst: Koenecke et al. (2020) measured almost twice the error rate for Black
speakers as for white speakers on five commercial engines. My data cannot test that gap, because CORAAL
has no comparison group." Drop "accented speakers" or support it with Sanabria et al. (2023), not with
this project's EdAcc figures.

## B4. The account of Koenecke et al. (claim 5)

Checked against `literature/pdfs/koenecke-2020-racial-disparities-asr.pdf`: average error rate 0.35 for
Black speakers and 0.19 for white (1.84 times: "almost twice" **holds**); "we changed occurrences of the
word 'aks' to 'ask'"; "we removed both filler words ('um', 'uh', 'mm', 'hm', ...) and expletives".
**Holds.** One thing to keep in mind when writing about it: they scored interviewee-only snippets of 5 to
50 seconds; this project scores whole recordings with the interviewer in.

## B5. CORAAL by part, tape, and men against women (claims 7, 8, 9)

**Numerator and denominator.** Errors over reference words on the benchmark rule, pooled within a group of
recordings; every recording, no sample. Groups from the file name (part; `_m_` / `_f_` for the
interviewee's sex) and the CORAAL user guide (tape: DCA, DTA, PRV). Code: `tools/literature_vs_ours/
litcheck.py`; ranges by resampling recordings, 4,000 draws. Differences are tested (a range that leaves
out zero), eight contrasts and four engines, with no correction for the number of comparisons.

**Recomputed** (`08-coraal-groups.csv`, `08-coraal-contrasts.csv`):

| Part | Recordings | Speakers | Hours | Nemotron | Qwen3 | Parakeet | Whisper |
|---|---|---|---|---|---|---|---|
| ROC (2016, digital) | 19 | 14 | 13.2 | 6.41 | 6.84 | 7.07 | 9.64 |
| DCB (2016, digital) | 63 | 48 | 46.1 | 9.41 | 9.77 | 10.16 | 13.19 |
| VLD (digital) | 14 | 12 | 11.5 | 9.44 | 9.60 | 10.11 | 13.63 |
| ATL (digital) | 14 | 13 | 8.6 | 12.67 | 13.41 | 13.78 | 17.75 |
| LES (digital) | 15 | 10 | 8.4 | 13.51 | 12.91 | 13.32 | 18.22 |
| DCA (1968, tape) | 74 | 68 | 34.0 | 14.28 | 15.26 | 15.14 | 18.41 |
| DTA (1966, tape) | 40 | 40 | 25.1 | 15.62 | 16.40 | 17.10 | 19.52 |
| PRV (2004, cassette) | 32 | 16 | 14.0 | 17.45 | 18.82 | 18.95 | 23.33 |

- PRV minus ROC: +11.0 to +13.7 points. Tape minus digital: +5.6 to +6.3. Men minus women: +1.7 to +2.6
  (15.4 to 17.5% higher). **All match** `claims.csv`, the site and the record.
- **Clustering.** The published ranges resample recordings. Several speakers have more than one recording
  (PRV: 32 recordings, 16 speakers). I resampled speakers instead: every range still leaves out zero, a
  little wider (PRV minus ROC, Whisper: 10.7 to 16.5 by speaker, 11.2 to 16.2 by recording; men minus
  women, Nemotron: 0.19 to 3.29 by speaker, 0.27 to 3.20 by recording). So "beyond chance" **holds**, but
  note that Princeville's figure rests on **16 speakers** and Rochester's on 14.

**Confounds, and whether the audio-conditions work changes the story.** Using
`findings/audio-conditions/model-cells.csv.gz` (word counts by recording, engine, who is speaking and the
audio labels), four engines together, ranges resampled by speaker (`08-coraal-clean.csv`):

| Contrast (ratio of error rates) | All words | Interviewee only | Interviewee, clean seconds only | Interviewer only |
|---|---|---|---|---|
| PRV / ROC | 2.62 (2.20-3.12) | 2.67 (2.07-3.41) | **2.75 (2.07-3.59)** | 1.66 |
| DCB / ROC | 1.42 (1.18-1.70) | 1.57 | 1.48 (1.20-1.81) | 0.80 |
| Tape / digital | 1.55 (1.41-1.72) | 1.50 | **1.60 (1.41-1.81)** | 1.41 |
| Men / women | 1.16 (1.04-1.31) | 1.29 | 1.34 (1.18-1.54) | 1.04 |

("Clean" = one speaker, no speaker change, none of the noise, music, speed or quality labels.)

- **The gaps do not shrink when the noisy seconds and the interviewer are taken out.** Princeville has more
  low-noise-ratio words (17.0% against Rochester's 7.8%) and fewer clean ones (55% against 72%), but on
  clean interviewee seconds the ratio is the same or larger. So the labelled audio conditions do not
  explain the site gaps. That is not proof that recording quality is innocent: the README says the noise
  tools are "relative indicators, not calibrated" on tape, and tape bandwidth is not a label. Part, year,
  equipment, town and dialect density still go together. The site says exactly this ("dialect density and
  recording quality cannot be separated here"). **Claim 7 holds as written.**
- **Interviewer speech is counted in every pooled CORAAL figure**, including Table 2. Interviewers speak
  21.4% of CORAAL's reference words (10.5% in ROC, 32.4% in DTA) at about twice the interviewees' error
  rate (20.85% against 10.0% for women and 12.9% for men interviewees; record 6.9's adjusted 1.70
  matches the direction). So "the error rate on African American English speech" is lower than Table 2's
  CORAAL column: on interviewees alone the four engines pool to 11.5%, against 13.6% on all
  words (Nemotron 10.3, Qwen3 10.7, Parakeet 11.1, Whisper 13.9; from `model-cells.csv.gz`). Table 2's header or a note should say "whole recordings, interviewer included". `claims.csv`
  says so; the paper does not.
- **Men against women (claim 8) is a digital-parts result.** In the five digital parts men are 1.8 to 3.5
  points worse (every range leaves out zero). In the three tape parts the gap is 0.3 to 0.8 points and
  every range includes zero. The parts also differ in their mix (DCA has 46 men's recordings and 28
  women's; PRV 12 and 20). **Changed wording** for the site and record: "Men's recordings score 1.7 to 2.6
  points worse than women's overall; the gap is in the five digitally recorded parts (1.8 to 3.5 points)
  and absent in the three tape parts."

No part of 7, 8 or 9 is in either paper draft, so the paper needs no change for them.

## B6. Earnings-22 "Asian region 2.1 times" (claim 10)

**Where.** Record section 2 (line 147): "Earnings-22 Asian-region calls 2.1x English-region"; 6.9's table;
`findings/audio-conditions/README.md`; `adjusted.csv` (Asian 2.074, 1.569-2.740, 28 calls; raw 2.094).
Record 6.1: "Asian-region (Qwen3 18.02, driven by Korean calls where Qwen3 writes Hangul)".

**Numerator, denominator.** A Poisson model's adjusted error rate for calls of companies based in Asia over
that for English-region calls, four engines, interval clustered by call. "Region" is the company's country,
per call; nobody labelled a speaker's accent.

**Recomputed** from `recordings.csv` (`08-earnings-regions.csv`). Five of the 28 Asian-region calls are
ones the record itself lists as broken references (section 4.4): four with Korean speech and an English
interpretation the reference leaves out (4430051, 4463693, 4481766, 4481967) and one truncated reference
(4453076). Their Qwen3 error rates are 61%, 51%, 77%, 27% and 61%.

| Engine | Asian / English, all 28 calls | Without the five (23 calls) |
|---|---|---|
| Qwen3 | 18.02 / 6.77 = 2.66 | 10.82 / 6.77 = **1.60** |
| Nemotron | 2.01 | 1.59 |
| Parakeet | 2.25 | 1.73 |
| Whisper | 1.68 | 1.30 |

Raw rates match the model's raw column. Without the five calls the Asian region sits with Other Romance
(1.5 to 1.8) and Spanish/Portuguese (1.4 to 1.6).

**Verdict: holds only with a changed wording.** "Asian-region calls score about twice English-region ones,
but five of the 28 have references that leave out Korean speech or stop early; without them the ratio is
1.3 to 1.7, the same as the Romance-language regions. Region is the company's country, not a speaker's
accent." The record's sentence that EdAcc's East and Southeast Asian result "matches Earnings-22's
Asian-region calls (2.1 times)" should lose the "2.1 times". Not in the paper.

## B7. EdAcc by first language and accent (claims 11, 12, 13)

**Where.** Record line 147, 6.9 and 6.10 item 8; `findings/audio-conditions/accent-edacc.csv`; site
`finding-other-studies.html` (claim 13 only; the first-language-group table is not on the site's audio
page: `tools/audio_page.py` has no accent section).

**Numerator, denominator.** Adjusted error rate of words spoken by speakers in a first-language group over
that of English-only speakers, from the Poisson model with the audio conditions held fixed; four engines;
all 76 recordings; interval from 300 resamples of recordings (so clustered by recording, which here is the
right unit: two speakers share each call). Groups were made by the project from each speaker's own survey
answer (EdAcc's `linguistic_background.csv`); EdAcc's own standardised accent labels were not released.

**Recomputed.** `accent-edacc.csv` matches the record's table to the digit. I could not refit the model
(not attempted; the notebook asserts its 60 ratios), but the raw rates recompute from `model-cells.csv.gz`:

| Group | Speakers | Recordings | Raw rate | Raw ratio to English-only (11.27%) | Clean seconds only | Adjusted (file) |
|---|---|---|---|---|---|---|
| East and Southeast Asian | 24 | 15 | 16.36% | 1.45 | 1.47 | 1.42 (1.13-1.78), p 0.002 |
| African | 12 | 13 | 13.98% | 1.24 | 1.16 | 1.17 (0.97-1.41) |
| Caribbean | too few | 3 | 14.34% | 1.27 | 1.33 | not estimated |
| Romance | 27 | 20 | 11.71% | 1.04 | 0.99 | 1.02 |
| South Asian | 13 | 12 | 11.07% | 0.98 | 0.98 | 0.96 |
| Slavic and Baltic | 15 | 10 | 10.93% | 0.97 | 0.89 | 0.93 |
| Arabic and Hebrew | 3 | 5 | 9.34% | 0.83 | 0.81 | 0.77 (0.62-0.96), p 0.017 |
| English only | 20 | 15 | 11.27% | 1 | 1 | 1 |

- **Noise is not the story here either:** raw 1.45, adjusted 1.42, clean seconds 1.47.
- Six groups were tested with no correction. East and Southeast Asian survives one (0.002 x 6 = 0.014).
  Arabic and Hebrew does not, and rests on 3 speakers.
- "Other groups not distinguishable" (record line 147) is not quite what the table shows: Arabic and
  Hebrew's interval leaves out 1, on the low side.
- The comparison group is 20 "English only" speakers who themselves include Scottish, Irish, American,
  Jamaican and Indian English. The record says so.
- Claim 13 (conversations with a Jamaican, Nigerian, Kenyan or Indonesian speaker): recomputed from
  `recordings.csv` and EdAcc's survey file: 11 speakers, 8 conversations, 11 recordings, against 65
  recordings (53 conversations). Qwen3 +2.43, Whisper +3.23, Parakeet +3.05, Nemotron +3.21 points.
  **Matches** (+2.4, +3.2, +3.0, +3.2). Resampling conversations instead of recordings, every range still
  leaves out zero (Qwen3 +0.6 to +4.7). Eight conversations, four varieties pooled, chosen because
  Sanabria et al. named them: fine as "we see it", thin as a finding of its own.

**Verdict.** Claim 12 **holds as written**. Claim 13 **holds as written** (the site states "only 8
conversations"). Claim 11 **holds with a changed wording:** "Speakers whose first language is East or
Southeast Asian (24 speakers, 15 recordings) had about 1.4 times the error rate of English-only speakers
(1.13 to 1.78), with or without the audio conditions held fixed. No other group was reliably higher. The
groups are the project's own, made from each speaker's survey answer, and six were compared with no
correction." Descriptive only: this says nothing about why.

None of this is in either paper draft. If Noah adds an accent sentence to the paper, the one above is the
one the data support.

## B8. What is stale, in one place

| Figure | In the drafts | Now | Source |
|---|---|---|---|
| African American English features standardised, Whisper / Nemotron | 23.8% / 11.9% | 24.4% / 12.0% | `failures/edits/dialect-rates.csv` |
| Table 2, Nemotron | 5.14 / 12.79 / 12.18 / 10.77 | 4.87 / 12.73 / 12.16 / 10.48 | `recordings.csv` |
| Restarts kept, Nemotron, Supreme Court | 50.8% | 51.0% | `failures/edits/restart-rates.csv` |
| Whisper against the two Earnings-22 references | 13.0% / 7.1% | 12.8% / 6.8% | `litcheck4.py`, rerun here |
| The flip | 190 of 258 (74%); 199 / 58 / 1 | matches its file; on today's files 208 (81%); 218 / 40 | `flip/per-argument.csv`; `accuracy-bars/per-recording.csv` |

The audio-conditions work did not make any accent or African American English figure stale. It added the
interviewee and interviewer split (B5) and the first-language groups (B7), and it shows the gaps are not
the labelled noise.

---

## Corrections to the technical record

1. **Section 1, terms table, "Benchmark rule"** (line 67). Old: "WER after OpenAI's Whisper English text
   normaliser (lower case, no punctuation, contractions and spellings standardised, "um"/"uh" removed). How
   leaderboards score." New: add "followed by the project's own rules (5.2), including treating every
   spelling of "hm" as a filler. Leaderboards use OpenAI's normaliser without these."
2. **5.2, table, Benchmark row.** Add: ""mm-hmm", "mhm" and "uh-huh" are turned into one counted word by
   the alternates list (OpenAI's alone drops "mm-hmm" and "mhm"); this adds 10,411 reference words on CORAAL
   and is why CORAAL's rates are 0.30 to 0.40 points higher under the project's rules than under OpenAI's
   alone. Restarts and cut-off words are counted."
3. **5.2, `wer_leaderboard` row and 6.1 "Normaliser choice can change the order".** Old: "Under OpenAI's
   normaliser alone CORAAL WERs are lower than under ours (Nemotron 11.76 vs 12.16) and Supreme Court ones
   higher (Qwen3 4.56 vs 4.12)". New: add "("OpenAI's alone" in `normalizer/counts.csv` still has the "hm"
   rule and whole number phrases.) The only order that changes is Whisper and Parakeet on the Supreme Court
   (5.91 / 5.92 against 5.52 / 5.47), a tie either way. Without the "hm" rule Nemotron would be up to 1.12
   points higher on CORAAL (18,373 such words) and 0.62 on EdAcc (1,893), third on CORAAL and last of four
   on EdAcc."
4. **6.1, "Every engine is 2.4-2.9 times worse as a record than on the benchmark rule (`WHERE-I-LEFT-OFF.md`,
   October terms)".** New: "On the four main terms, pooled, from the current runs' stored scores: Whisper
   14.29 against 5.52 (2.6 times), Parakeet 16.84 against 5.47 (3.1), Qwen3 15.22 against 4.12 (3.7),
   Nemotron 17.94 against 4.87 (3.7, after the repair)."
5. **6.1, "Supreme Court has no current pooled verbatim table"** and section 10 row 6 and "Not pinned
   down". New: "Pooled verbatim from the line-up runs' stored `results/scores.csv` (Nemotron's written 8
   December, after the repair): Whisper 14.29, Qwen3 15.22, Parakeet 16.84, Nemotron 17.94 (means 14.26,
   15.27, 16.89, 17.92). `findings/overnight-audit/08-wer-by-rule.csv`."
6. **6.1, "The winner flips"**. Add: "On today's benchmark scores and the current runs' verbatim scores
   (`accuracy-bars/per-recording.csv`): Qwen3 better on the benchmark rule in 248, Whisper better verbatim
   in 218, both in 208 of 258 (81%). The best of the four engines differs between the rules in 215 of 258
   arguments."
7. **6.1, new paragraph after the table.** "What the benchmark rule charges for: restarts written once cost
   Whisper 1.03 points on the Supreme Court and 1.19 on Earnings-22 (Qwen3 0.23 and 0.31, Nemotron 0.42 and
   0.31, Parakeet 0.46 and 0.25); dropping fillers spares Parakeet and Nemotron about 2 points on the
   Supreme Court (lower-case rule 7.90 and 7.39 against 5.92 and 5.32 under OpenAI's alone)
   (`findings/overnight-audit/08-restarts-cost.csv`, `08-wer-by-rule.csv`)."
8. **6.1, "Two human references"**. Add the benchmark-rule figures already in `claims.csv`: "On the
   benchmark rule Whisper is 9.6% against the verbatim reference (worst of four; others 7.1 to 8.1) and
   6.5% against the clean one (best; others 9.1 to 10.6)."
9. **Section 2, line 147, and 6.9, Earnings-22 region.** Old: "Earnings-22 Asian-region calls 2.1x
   English-region". New: "Earnings-22 Asian-region calls 2.1x English-region, 1.3-1.7x without the five
   calls whose references are broken (four Korean-interpretation calls and 4453076)". In 6.10 item 8, drop
   "which matches Earnings-22's Asian-region calls (2.1 times)" or give the 1.3-1.7.
10. **Section 2, line 147.** Old: "other groups not distinguishable". New: "no other group reliably higher
    (Arabic and Hebrew, 3 speakers, lower: 0.77, 0.62-0.96); six groups, no correction".
11. **6.5, "CORAAL men 1.7-2.6 points worse than women"**, and 6.9. Add: "the gap is in the five digital
    parts (1.8 to 3.5 points) and absent in the three tape parts (0.3 to 0.8, ranges include zero);
    resampling the 221 speakers instead of the 271 recordings, every overall range still leaves out zero."
12. **6.9, limits paragraph.** Add: "Taking out the interviewer and every labelled condition does not
    shrink the CORAAL gaps: Princeville against Rochester is 2.62 times on all words and 2.75 on
    interviewees' clean seconds; tape against digital 1.55 and 1.60. Interviewers speak 21.4% of CORAAL's
    reference words (10.5% in ROC to 32.4% in DTA), so every pooled CORAAL figure includes them."
13. **4.1, EdAcc row.** "76 (dev 36, test 40)" recordings: add "from 61 conversations". CORAAL row: add
    "221 interviewees".
14. **Section 10, row 13.** Still right (24.4 / 12.0); add that both paper drafts still print 23.8 / 11.9.

## Could not check

- The Poisson model behind `adjusted.csv` and `accent-edacc.csv` was not refitted (it needs the audio
  work's environment; the notebook asserts its ratios). I checked its raw rates only.
- The rule that finds African American English features was not re-read case by case; its only hand check
  is 30 places from October on two parts and three engines.
- Fillers alone: no stored score keeps fillers and still expands contractions and numbers, so the filler
  effect cannot be separated from those in the lower-case column. Rescoring would settle it; I did not
  rescore 2,920 transcripts.
- The "up to 1.12 points" for Nemotron's "hm" words assumes each would be an added word; some would line
  up against a reference "Mm". A rescoring with the rule off would give the exact figure.
- The restart cost assumes each lost word is one error under the benchmark rule.
- Published per-data-set figures from the Open ASR Leaderboard: the paper on disk gives averages only, and
  I made no network request.
- Whether the Open ASR Leaderboard's normaliser differs from OpenAI's in ways that matter here: only the
  README's note that it was read on 22 November.
- The serious-error shares for CORAAL (2.1%) and EdAcc (1.8%) at paper.md 387-388 belong to the severity
  item and were not audited here.
- Whether tape bandwidth or dialect density explains the Princeville gap: no data in the project can
  separate them.
