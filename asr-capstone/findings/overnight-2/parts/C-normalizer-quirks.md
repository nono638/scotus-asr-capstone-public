# Part C: where the normalizer changes what is scored

Checked 11 December 2026 by a Claude Code sub-agent (AI). No GPU, no network, no paid calls, nothing
transcribed again. Script: `tools/overnight2_normalizer_quirks.py` (about 20 minutes on 16 processes;
reads the stored transcripts on `D:`; writes only new files). Every recording of the four data sets and
all four engines was scored again: 730 recordings, 2,920 engine transcripts, not a sample. Its benchmark
scores are identical to `findings/recordings.csv` for 2,920 of 2,920, which the script checks each run.

Tables, all in `findings/overnight-2/`: `C-probes.csv`, `C-probe-pairs.csv`, `C-contractions.csv`,
`C-contraction-pairs.csv`, `C-other-rules.csv`, `C-other-pairs.csv`, `C-word-forms.csv`,
`C-wer-switches.csv`.

## Summary

- **Holds:** the leader in each column of the paper's Table 2 (Qwen3 on the Supreme Court and EdAcc,
  Nemotron on CORAAL and Earnings-22 once its row is updated) stays the leader when contraction
  expansion, the filler rule or the "hm" rule is switched off, one at a time, and the scores counted
  again. Apart from the choice to drop fillers (worth 0.9 to 2.2 points to the leader on CORAAL,
  Earnings-22 and EdAcc), no quirk found here moves the best engine's figure on a data set by more than
  about a point.
- **Changes:** on the Supreme Court, Parakeet is ahead of Whisper (5.47 against 5.52) only because
  contractions are expanded. Parakeet spells contractions out: the record has "it's", "that's" and the
  like 41,448 times and Parakeet wrote them 29,312 times. With contractions left as written, Parakeet is
  6.79 and last; Whisper is 5.62.
- **Changes to last night's audit (item 8):** with the "hm" rule switched off and everything rescored,
  Nemotron is 12.76 on CORAAL and still first (Qwen3 12.85), not "about 13.3, third". That estimate was
  an upper bound; the exact cost is 0.60 points, not 1.12. And dropping fillers spares Parakeet and
  Nemotron 0.9 points on the Court, not "about 2": the rest of that gap was contractions and numbers.
- **Faults in the project's own rules** (small; none changes an order): on Earnings-22 every word the
  reference ends with an ellipsis character ("uh…", "the…") leaves a scored token ".." that no engine can
  match (2,273 of them, 0.23 points on every engine); "$12.3 million" against the same amount in words is two errors (0.08 to 0.10 points on
  Earnings-22 for three engines, 0.02 for Whisper); a possessive in EdAcc's all-capitals reference
  ("PEOPLE'S") never matches the engine's "people's" (0.08 to 0.09 points); "mm-mm" (a no) is deleted;
  "under standing" against "understanding" is forgiven as a spacing difference.
- **Paper wording:** the benchmark rule does more than fix "differences nobody can hear". It also
  treats "gonna" as "going to", "'cause" as "because" and "it's" as "it is", which can be heard. On
  CORAAL that hides 0.25 points of difference for Nemotron and 0.42 to 0.58 for the other three. This
  supports the paper's point that engines tidy speech by different amounts, and that Nemotron tidies
  least; it is worth one sentence in section 2.3 or 3.5.
- **Nothing to cut.** No figure in the paper changes because of anything here.

---

## 1. What the scoring does to a contraction

The benchmark rule is OpenAI's English normalizer (package `whisper_normalizer` 0.1.15), applied one
word at a time, with the project's rules before and after it (`normalize.py`, `harmonise.py`). I ran
181 test sentences through it (`C-probes.csv`: OpenAI's on the whole sentence, OpenAI's word by word,
the benchmark rule, lower case only, and the NCRA rule) and 68 test pairs (`C-probe-pairs.csv`: errors
counted between a made-up reference and engine line under each rule).

| Form | What the benchmark rule makes of it | Surprise |
|---|---|---|
| I'd, he'd | "i would", always | "I'd seen it" becomes "i would seen it". Against "I had seen it" the project's `settle_contractions` forgives it (0 errors; OpenAI's alone counts 1). |
| he's, it's, that's (a pronoun) | "he is"; "he has" only before "been", "got", "gotten" | "He's finished" (has) becomes "he is finished"; forgiven against "he has finished" by the same fix. |
| the court's (any other word) | OpenAI's: "the court is". The project: "the courts" (possessive = plural) | "the court's going to rule" against "the court is going to rule" is **2 errors**, made by the project's plural rule; OpenAI's alone counts none. |
| Respondents' | apostrophe dropped | same as the plural, by design. |
| 'cause, cause | "because", both | The noun too: "probable cause" becomes "probable because", on both sides. |
| gonna, wanna, gotta, kinda, sorta, dunno, woulda | "going to", "want to", ... | An engine that writes "going to" for a spoken "gonna" is scored as correct. |
| I'ma, imma | "i am going to" | "I'mma" becomes "i mma"; CORAAL's own spelling "I'm'a" is not known either. |
| finna, tryna, lemme, gimme, 'em, goin' | left as written | "tryna" against "trying to" is 2 errors; "gonna" against "going to" is none. |
| y'all | "you all" | "ya'll" becomes "ya will". |
| ain't | "aint", one word | against "isn't" ("is not") it is 2 errors for one changed word. |
| can't | "cannot" (OpenAI's "can not", joined by the project) | none. |
| it's / its, who's / whose, they're / their, we're / were | "it is" against "its" | a one-word sound-alike costs **2 errors**, not 1. |
| don’t with a curly apostrophe | "don t" | 2 errors against "don't". Almost never happens: one such word in the four references, none from the engines. |

## 2. Contractions: how often, and what the rule hides or creates

`C-contractions.csv` has one row per data set, engine and rule (27 rules), with:

- how often the form is written in the reference and by the engine;
- **hidden**: places the benchmark rule scores as the same words although the written words differ
  ("gonna" against "going to", "it's" against "it is", "court's" against "courts");
- **charged**: errors in short stretches (eight words or fewer a side) that contain the form;
- **created, written the same**: errors charged although both sides wrote the same words;
- **extra errors, one-word swap**: one written word against one written word that costs more than one
  error ("it's" / "its");
- **errors made by the plural rule**: "court's" against "court is".

`C-contraction-pairs.csv` lists the ten commonest written pairs behind each count.

**How often the forms are written** (reference; then Qwen3 / Whisper / Parakeet / Nemotron):

| Data set | Form | Reference | Engines |
|---|---|---|---|
| Supreme Court | 's on a pronoun | 41,448 | 41,052 / 39,181 / **29,312** / 41,569 |
| | 're | 13,058 | 12,984 / 12,693 / **8,415** / 13,325 |
| | 'm | 6,503 | 6,110 / 5,867 / **3,744** / 6,308 |
| | 've | 3,289 | 3,305 / 3,359 / **1,530** / 3,344 |
| | n't (other than can't, won't) | 25,774 | 25,336 / 24,585 / 25,013 / 24,852 |
| | cause (the noun) | 1,563 | 1,592 / 1,543 / 1,549 / 1,618 |
| | gonna | 0 | 23 / 4 / 361 / 428 |
| CORAAL | cause | 4,263 | 718 / 111 / 448 / **3,525** |
| | gonna | 3,129 | 2,233 / 1,107 / 3,411 / 3,345 |
| | wanna | 1,908 | 47 / 15 / 515 / **1,542** |
| | ain't | 1,076 | 867 / 836 / 878 / 1,050 |
| | tryna, finna, lemme, gimme | 367 | under 25 each engine |
| Earnings-22 | gonna | 533 | 30 / 11 / 476 / 360 |
| EdAcc | wanna | 178 | 20 / 1 / 18 / 204 |

Parakeet un-contracts the Supreme Court's speakers (it keeps "n't" but spells out "'s", "'re", "'m",
"'ve"). Nemotron keeps CORAAL's informal forms; Qwen3 and Whisper write the standard ones.

**Hidden: scored the same, written differently** (places; Qwen3 / Whisper / Parakeet / Nemotron):

| Data set | Rule | Places | Commonest pair (reference > engine) |
|---|---|---|---|
| Supreme Court | 's on a pronoun | 2,113 / 2,012 / **12,115** / 1,989 | it's > it is; that's > that is; there's > there is |
| | 're | 1,092 / 826 / **4,754** / 858 | you're > you are |
| | 'm | 556 / 436 / **2,443** / 420 | |
| | 've | 255 / 290 / **1,637** / 276 | |
| | 's on any other word | 694 / 697 / 908 / 627 | respondent's > respondents'; humphrey's > humphreys |
| | s' | 557 / 631 / 580 / 638 | |
| | gonna | 22 / 4 / 349 / 422 | going to > gonna |
| CORAAL | cause | 3,171 / 3,542 / 3,113 / **698** | cause > because (9,720 of the 9,810 are this way round) |
| | wanna | 1,707 / 1,697 / 1,407 / **579** | wanna > want to |
| | gonna | 1,090 / 1,879 / 178 / 216 | gonna > going to (3,089); going to > gonna (269) |
| | kinda, sorta | 16 / 16 / 454 / 635 | kind of > kinda |
| | gotta | 282 / 325 / 136 / 158 | |
| Earnings-22 | gonna | 499 / 498 / 251 / 314 | |
| | 're | 405 / 441 / 385 / 408 | |
| EdAcc | cause | 28 / 12 / 12 / 220 | because > cause (Nemotron) |
| | wanna | 140 / 143 / 137 / 55 | |

All contraction rules together, hidden places as points of word error rate (one place taken as one
error; Qwen3 / Whisper / Parakeet / Nemotron):

| | Supreme Court | CORAAL | EdAcc | Earnings-22 |
|---|---|---|---|---|
| Hidden, all contraction rules | 0.18 / 0.17 / **0.73** / 0.19 | 0.49 / 0.58 / 0.42 / **0.25** | 0.33 / 0.33 / 0.30 / 0.37 | 0.21 / 0.23 / 0.18 / 0.20 |
| of which "'s", "'re", "'m", "'ve", "'d", "'ll", "n't" | 0.14 / 0.13 / 0.68 / 0.14 | 0.07 / 0.08 / 0.06 / 0.06 | 0.19 / 0.19 / 0.18 / 0.21 | 0.12 / 0.13 / 0.11 / 0.12 |
| of which "cause" | 0.00 | 0.19 / 0.22 / 0.19 / 0.04 | 0.01 / 0.00 / 0.00 / 0.07 | 0.00 |
| of which gonna, wanna, gotta, kinda | 0.00 / 0.00 / 0.01 / 0.01 | 0.20 / 0.25 / 0.15 / 0.11 | 0.12 / 0.12 / 0.10 / 0.08 | 0.07 / 0.07 / 0.04 / 0.05 |
| of which possessive against plural | 0.04 / 0.04 / 0.05 / 0.04 | 0.03 / 0.02 / 0.03 / 0.02 | 0.01 | 0.03 |

**Created: errors the rule makes.**

| What | Supreme Court | CORAAL | EdAcc | Earnings-22 |
|---|---|---|---|---|
| Extra errors when one word is swapped for one word ("it's" / "its", "you're" / "your", "ain't" / "didn't") | 379 to 469 errors (0.01 points) | 1,224 to 1,604 (0.07 to 0.10) | 333 to 369 (0.11 to 0.12) | 280 to 360 (0.03 to 0.04) |
| "court's" against "court is" (the plural rule) | 423 to 597 (0.01 to 0.02) | 231 to 294 (0.01 to 0.02) | 19 to 30 (0.01) | 66 to 82 (0.01) |
| Same words on both sides, still charged | 2 to 10 | 0 | **238 to 274 (0.08 to 0.09)** | 0 to 5 |

The EdAcc row is a fault. `harmonise.py`'s possessive pattern (`_POSSESSIVE`) matches a lower-case "'s"
only. EdAcc's reference is all capitals, so "PEOPLE'S" is not seen as a possessive, goes to OpenAI's
normalizer as it is and becomes "people is"; the engine's "people's" becomes "peoples". Two errors each
time the engine was right: "children's", "people's", "master's", "friend's", "dad's", "mom's" are the
commonest. About 130 places an engine, the same for all four.

**Counted exactly: the benchmark rule with contractions left as written.** The script scored everything
again with OpenAI's contraction list emptied (titles kept) and an apostrophe inside a word kept, so
"don't" matches only "don't" (`C-wer-switches.csv`, rule `no_contractions`).

| Pooled word error rate, % | Supreme Court | CORAAL | EdAcc | Earnings-22 |
|---|---|---|---|---|
| Benchmark, Qwen3 / Whisper / Parakeet / Nemotron | 4.12 / 5.52 / 5.47 / 4.87 | 12.75 / 16.33 / 13.05 / 12.16 | 10.85 / 13.24 / 12.58 / 12.73 | 10.78 / 12.23 / 11.42 / 10.48 |
| Contractions left as written | 4.34 / 5.62 / **6.79** / 5.10 | 13.73 / 17.37 / 13.90 / 12.82 | 11.62 / 13.94 / 13.31 / 13.53 | 11.15 / 12.53 / 11.73 / 10.83 |
| Change, points | +0.22 / +0.10 / **+1.32** / +0.23 | +0.98 / +1.04 / +0.84 / +0.65 | +0.77 / +0.70 / +0.74 / +0.80 | +0.38 / +0.30 / +0.31 / +0.35 |
| of it, more errors (as points of the benchmark's word count) | +0.10 / -0.06 / +1.12 / +0.08 | +0.41 / +0.33 / +0.27 / +0.13 | +0.25 / +0.08 / +0.14 / +0.20 | +0.20 / +0.10 / +0.12 / +0.17 |

Most of the change outside Parakeet's Supreme Court figure is arithmetic: "don't" is one word instead
of two, so the reference has 1.6% to 4.5% fewer words to divide by. The real movement is in the last
row. It is smaller than the "hidden" count because an unexpanded contraction also turns some two-error
swaps ("it's" / "its") back into one.

Orders with contractions left as written: Supreme Court Qwen3, Nemotron, Whisper, Parakeet (benchmark:
Qwen3, Nemotron, Parakeet, Whisper). CORAAL Nemotron, Qwen3, Parakeet, Whisper (same). EdAcc Qwen3,
Parakeet, Nemotron, Whisper (same). Earnings-22 Nemotron, Qwen3, Parakeet, Whisper (same).

## 3. The other rules

`C-other-rules.csv` has the same columns for 17 other kinds of word; `C-other-pairs.csv` the commonest
written pairs; `C-word-forms.csv` how often each filler and back-channel spelling is written.

**"mm-hmm", "uh-huh", "mhm" (yes sounds).** The project's alternates list turns all of them into one
counted word, "uhhuh". OpenAI's alone deletes "mm-hmm" and "mhm" and turns "uh-huh" into "huh".

- CORAAL's reference has 16,917 of them (14,007 "Mm-hm", 2,898 "Uh-huh"). The engines wrote 1,942
  (Qwen3), 1,259 (Whisper), 3,845 (Parakeet) and 2,511 (Nemotron). So at least 13,072 to 15,658 of the
  reference's are unmatched for each engine: **0.80 to 0.96 points of every engine's CORAAL error rate
  is a missing "mm-hmm"**, mostly the interviewer's. The spread between engines is 0.16 points.
- "Mm-hmm" against "mm hmm" written as two words is 1 error: each half alone is a filler and is dropped.
- "Mm-hmm" against "Mm" or "hm" is 1 error: the hum is dropped, the yes is counted. Nemotron writes "hm"
  17,809 times on CORAAL, where the reference mostly has "Mm-hm".
- "uh-huh" against "mm-hmm" is 0 errors, by design. Two yes sounds or two spellings of one ("Mm-hm" /
  "Mm-hmm") were scored as the same at 697 to 2,512 places an engine on CORAAL.

**"uh-uh", "mm-mm", "huh-uh" (no sounds).** "uh-uh" becomes "uhuh" and counts. **"mm-mm" is deleted:**
the alternates list turns it into "mmmm" and the "hm" rule then drops it. CORAAL's reference has 474
"Mm-mm"; an engine that writes "no" there is charged an added word. "huh-uh" (no) becomes "huh", the
same token as the question "huh?". At most 0.03 points on CORAAL.

**"hm" (the project's own filler rule).** Counted exactly by rescoring with the rule off (rule `no_hm`):
Nemotron +0.60 on CORAAL and +0.56 on EdAcc; every other engine +0.09 to +0.10 on CORAAL and +0.01 on
EdAcc; nothing on the other two data sets. See section 5 for what that does to last night's figures.

**"uh", "um" (fillers OpenAI drops).** Counted exactly by rescoring with fillers kept (rule
`fillers_kept`; "uh", "um", "hmm", "mm", "mhm", "hm" all count as words):

| Pooled word error rate, % | Supreme Court | CORAAL | EdAcc | Earnings-22 |
|---|---|---|---|---|
| Fillers kept, Qwen3 / Whisper / Parakeet / Nemotron | 4.13 / 5.54 / 6.38 / 5.74 | 14.11 / 17.84 / 13.39 / 13.01 | 13.07 / 15.20 / 13.68 / 14.07 | 14.13 / 15.46 / 12.82 / 11.78 |
| Change, points | +0.01 / +0.02 / **+0.91 / +0.87** | +1.36 / +1.51 / +0.34 / +0.85 | +2.22 / +1.97 / +1.10 / +1.34 | **+3.36 / +3.23** / +1.40 / +1.30 |

The record at the Court has no fillers and Parakeet and Nemotron write them (26,461 and 21,678 "uh"),
so they gain 0.9 points from the rule there. Earnings-22's reference keeps fillers (31,973 "uh") and
Qwen3 and Whisper leave them out (75 and 1,154), so they gain 3.2 to 3.4 points there. With fillers
kept, Earnings-22 reads Nemotron, Parakeet, Qwen3, Whisper and CORAAL reads Nemotron, Parakeet, Qwen3,
Whisper.

**Fillers nobody drops: "er", "ah", "eh", "huh", "uhh", "umm", "uhm", "erm".** They are not on OpenAI's
list, so each one written on one side only is an error. Errors in stretches that contain one: 0.10 to
0.12 points on CORAAL and Earnings-22, 0.19 to 0.27 on EdAcc, nothing on the Court. "oh" is a word too
(and becomes "0"): CORAAL's reference has 6,560 and Whisper wrote 4,074.

**A scored token with no letters: "..".** OpenAI's normalizer, given one word that ends in the single
ellipsis character, leaves ".." as a token of its own ("wait…" becomes "wait ..", "uh…" becomes "..").
Earnings-22's reference marks trailing-off speech that way on 2,264 words ("uh…" 186 times, "the…" 150,
"um…" 98, "to…" 68); the other three references never do. That makes 2,273 such tokens. No engine
writes one, so each is a missing word: **0.23 points on every engine on Earnings-22**. Whisper's own
"..." leaves about 500 such tokens on the Court and on CORAAL (0.02 and 0.03 points, Whisper only).

**Numbers.** Mostly they work: from a few hundred places (EdAcc) to 18,065 (Nemotron on Earnings-22)
where a number in words and the same number in digits score as the same ("twenty twenty one" = "2021", 886 times on Earnings-22).
The surprises, from the probes and the commonest charged pairs:

| Input | Benchmark rule | What happens |
|---|---|---|
| "$12.3 million" against "twelve point three million dollars" | "$12.3 1000000" against "$12300000" | **2 errors.** The project's "$" rule turns "$12.3" into "12.3 dollars" before the scale word is read. OpenAI's alone counts none. Earnings-22: 787 / 227 / 895 / 975 errors (0.08 / 0.02 / 0.09 / 0.10 points); the Court 30 to 438. Whisper writes "$742 million" like the reference, so it is charged least. |
| "one and a half" against "1.5" or "1 1/2" | "one and a half" | 4 and 3 errors. |
| "five dollars and twenty-five cents" against "$5.25" | "$5 and 25 cents" | 4 errors. |
| "twenty-four thousand" against "24,000" | "24 1000" | 2 errors: the hyphen stops the number being read whole. CORAAL writes years as "two-thousand fifteen". |
| "ninth" against "9th" | "ninth" | 1 error. It is the only ordinal OpenAI's table misses ("eighth" is "8th"). CORAAL: 103 across the four engines ("ninth grade"). |
| "count one, two" against "count one two" | "one 2" against "12" | 2 errors for a comma: a number run stops at punctuation. 0.01 points at most. |
| "wait one second" | "wait 12nd" | Both sides get the same, so no error; "second" is read as an ordinal. |
| "oh" | "0" | "Oh, I see" is "0 i see" on both sides. Harmless unless an engine writes a real "0". |
| "five o'clock" against "5:00" | "5 oclock" against "5 00" | 1 error (OpenAI's alone: "50 clock", 2). |
| "a hundred dollars" against "$100" | "a $100" | 1 error. |
| "the nineties" against "the 1990s" | "90s" / "1990s" | 1 error. |
| "2/3", "50/50" | "2 3", "50 50" | "two thirds" is "2 thirds": 1 error. |

All errors in short stretches that contain a number: 0.10 to 0.15 points on the Court, 0.26 to 0.44 on
CORAAL, 0.25 to 0.47 on EdAcc, 0.74 to 0.87 on Earnings-22. That is a ceiling for every number quirk
together; most of those errors are real (a wrong figure). The part that is only how the number was
written (the NCRA rule reads both sides as the same) is 0.01 points or less everywhere but Earnings-22,
where it is 0.07 / 0.01 / 0.08 / 0.09.

**Titles and abbreviations.** OpenAI's list expands "mr", "mrs", "dr", "st", "prof", "gen", "sen",
"rep", "gov", "pres", "rev", "hon", "col", "lt", "jr", "sr", "esq", "asst", "assoc", "capt", "ald"
wherever they stand. "Main St." is "main saint"; "the sales rep" is "the sales representative"; "next
gen" is "next general". Both sides get the same, so the only effect is to hide "Mr." against "Mister"
(555 across the four engines at the Court) and "rep" against "representative". Hidden places: 0.01
points at most. "Ms." against "Miss" is **not** evened out and is charged (it turned up five times in
the random draw for the notebook; at most 133 errors an engine at the Court).

**Spelling.** British to American, from OpenAI's table: 274 to 522 hidden places on Earnings-22 for
three engines ("colour", "tonnes", "aluminium", "labour"), 0.01 to 0.05 points. Nothing surprising.

**Hyphens, compounds and spacing.** OpenAI's splits at a hyphen; the project then forgives a stretch
whose letters are the same when a hyphen was written, or the pair is on its 1,350-pair list
(`spacing-pairs.csv`). Hidden places: 0.16 to 0.30 points on the Court, 0.12 to 0.19 on CORAAL, 0.11 to
0.13 on EdAcc, **0.40 to 0.46 on Earnings-22** ("long term" / "long-term", "year on year" /
"year-on-year"). Two things to know:

- **Nobody has marked the list.** All 1,350 rows have an empty `verdict`; every pair is decided by
  Claude's suggestion (1,150 "same", 109 "your call" forgiven, 91 "different").
- One "same" pair is wrong: **"under standing" / "understanding"** (nine places, all at the Court, all
  the record's "under standing", the legal term). An engine that writes "sufficient understanding" for
  "sufficient under standing" is scored as correct. "on to" / "onto", "in to" / "into", "may be" /
  "maybe" are marked different and charged (about 60 to 90 each way across the engines at the Court).

**Brackets and parentheses.** OpenAI's deletes anything in parentheses; the project keeps section
letters ("3553(e)" = "3553 e"; 3,380 to 3,503 hidden places an engine at the Court, by design). Because
the scoring normalizes one word at a time, a note of several words is **not** deleted: "(Laughter and
applause.)" becomes "laughter and applause", three scored words. The references hold almost none (six
such notes in the Court's 258 transcripts, nine broken tags in CORAAL's, none in the other two), so it
does not show in the counts.

**Symbols.** "&" is deleted: "you & me" against "you and me" is 1 error; "R&D" is "r d"; "AT&T" is "at
t" (forgiven against "ATT", 128 places at the Court).

**Roman numerals, "versus", "OK", "alright", "etc."** work as `harmonise.py` says. "II" against "two"
is forgiven 104 times and charged 165 times at the Court, across the four engines. The rule turns a Roman
numeral into a number only after "Article", "Title", "Chapter" or "Part"; I did not check what the
charged ones follow.

**What deletes whole words:** "uh", "um", "hmm", "mm", "mmm"; "hm" and any word of only h's and m's;
"mm-mm"; a one-word note in brackets or parentheses; "&"; "subsection" inside a citation. Nothing else.
Repeated words and cut-off words are kept.

## 4. How far each quirk can move a word error rate, and what depends on it

Points of pooled word error rate, Qwen3 / Whisper / Parakeet / Nemotron. "Exact" rows are from rescoring
with the rule off. The others are upper bounds: every place counted as one error.

| Quirk | Supreme Court | CORAAL | EdAcc | Earnings-22 |
|---|---|---|---|---|
| Fillers dropped (exact) | 0.01 / 0.02 / 0.91 / 0.87 | 1.36 / 1.51 / 0.34 / 0.85 | 2.22 / 1.97 / 1.10 / 1.34 | 3.36 / 3.23 / 1.40 / 1.30 |
| Contractions expanded (exact, change in rate) | 0.22 / 0.10 / 1.32 / 0.23 | 0.98 / 1.04 / 0.84 / 0.65 | 0.77 / 0.70 / 0.74 / 0.80 | 0.38 / 0.30 / 0.31 / 0.35 |
| Contractions expanded (hidden places, bound) | 0.18 / 0.17 / 0.73 / 0.19 | 0.49 / 0.58 / 0.42 / 0.25 | 0.33 / 0.33 / 0.30 / 0.37 | 0.21 / 0.23 / 0.18 / 0.20 |
| "hm" rule (exact) | 0.00 | 0.10 / 0.09 / 0.09 / 0.60 | 0.01 / 0.01 / 0.01 / 0.56 | 0.00 |
| "mm-hmm" counted as a word (bound: errors in stretches with one) | 0.01 | 1.27 / 1.40 / 1.18 / 1.26 | 0.00 to 0.04 | 0.01 |
| Hyphens and spacing forgiven (bound) | 0.24 / 0.16 / 0.20 / 0.30 | 0.17 / 0.19 / 0.15 / 0.12 | 0.11 / 0.13 / 0.12 / 0.11 | 0.40 / 0.46 / 0.41 / 0.45 |
| Numbers in words = digits (hidden places, bound) | 0.23 / 0.09 / 0.12 / 0.47 | 0.15 / 0.32 / 0.21 / 0.23 | 0.15 / 0.28 / 0.28 / 0.12 | 0.47 / 0.35 / 0.57 / 1.84 |
| Number formats still charged (same under the NCRA rule) | 0.01 / 0.00 / 0.01 / 0.01 | 0.01 | 0.00 to 0.01 | 0.07 / 0.01 / 0.08 / 0.09 |
| Section letters in parentheses kept (bound) | 0.11 / 0.10 / 0.11 / 0.11 | 0.00 | 0.00 | 0.00 |
| One-word sound-alike costs two ("it's" / "its") | 0.01 | 0.09 / 0.07 / 0.10 / 0.09 | 0.11 / 0.11 / 0.12 / 0.11 | 0.03 / 0.03 / 0.04 / 0.03 |
| ".." left from "uh…" | 0.00 / 0.02 / 0.00 / 0.00 | 0.00 / 0.03 / 0.00 / 0.00 | 0.00 / 0.01 / 0.00 / 0.00 | 0.23 / 0.23 / 0.23 / 0.23 |
| Capitals and "'S" (EdAcc) | 0.00 | 0.00 | 0.09 / 0.08 / 0.08 / 0.09 | 0.00 |
| "er", "ah", "huh", "uhh" not on the filler list (bound) | 0.00 | 0.12 / 0.10 / 0.10 / 0.12 | 0.27 / 0.20 / 0.19 / 0.25 | 0.10 |
| "court's" = "courts" but not "court is" | 0.01 / 0.01 / 0.02 / 0.02 | 0.02 / 0.02 / 0.01 / 0.02 | 0.01 | 0.01 |
| Titles, spelling, alternates, Roman numerals, initialisms (hidden, bound, together) | 0.07 / 0.03 / 0.02 / 0.07 | 0.04 / 0.06 / 0.02 / 0.02 | 0.05 / 0.04 / 0.03 / 0.06 | 0.10 / 0.10 / 0.06 / 0.06 |

**Paper claims that touch these.**

1. **Table 2** (`final-paper/paper.md` 344-351). The leaders hold under every switch. Two orders behind
   the leader depend on a rule:
   - Supreme Court, Parakeet 5.47 against Whisper 5.52: holds only with contractions expanded (6.79
     against 5.62 without). Parakeet beats Whisper in 122 of the 258 arguments under the benchmark rule.
     The paper does not lean on this order, but if a sentence ever says "Whisper is last on the Court",
     it should say "level with Parakeet".
   - Earnings-22, Qwen3 second (10.78) ahead of Parakeet (11.42): holds only with fillers dropped (14.13
     against 12.82 with them kept).
   - CORAAL, Nemotron first: holds under every switch, by 0.59 points as published, 0.08 with the "hm"
     rule off (12.76 against Qwen3's 12.85), 0.38 with fillers kept (13.01 against Parakeet's 13.39).
2. **"about 4% on the Supreme Court and about 11 to 12% on the other three data sets"** (line 341).
   Holds. The Earnings-22 and CORAAL figures carry two things a reader would not guess: about 0.2 points
   of ".." tokens on Earnings-22 and about 0.8 to 1.0 points of unmatched "mm-hmm" on CORAAL, on every
   engine.
3. **The description of the benchmark rule** (lines 256-258: "plus a few fixes for differences nobody
   can hear"). True of the project's fixes; not true of OpenAI's part, which evens out "gonna" / "going
   to", "'cause" / "because" and "it's" / "it is". Suggested addition: "It also treats a contraction
   and its full form, and "gonna" and "going to", as the same words, so it cannot see an engine
   tidying those."
4. **"Engines also edit the speaker, each in its own way"** (section 3.5, lines 503-508). The counts here
   agree and could be cited. On CORAAL the reference writes "cause" 4,263 times; where the engine wrote
   the other form and was scored as correct, Qwen3 did so 3,171 times, Whisper 3,542, Parakeet 3,113,
   Nemotron 698. For "gonna" (3,129): 1,090 / 1,879 / 178 / 216. For "wanna" (1,908): 1,707 / 1,697 /
   1,407 / 579. At the Court, Parakeet spelled out about 12,100 of the record's 41,448 "it's"-type
   contractions; the others about 2,000 each. (A few of each count run the other way, engine informal
   and reference formal: 90 of 9,810 for "cause", 269 of 3,363 for "gonna", across the four engines.)
5. **"Qwen3 reaches 95% accuracy on 78% of the Supreme Court arguments under the benchmark rule"** (line
   370). Matches (77.5%). It is sensitive to the rule even with punctuation ignored: 74.4% with
   contractions left as written, 68.2% under OpenAI's normalizer alone on whole texts, 50.4% under the
   NCRA rule (part D). Parakeet goes from 34.1% to 8.5% with contractions left as written.
6. **The restart, African American English and severity figures** do not use the normalizer's contraction
   or number rules in a way these quirks reach. Not affected. (The grammar-feature counts come from
   `tools/find_edits.py`'s own patterns; "ain't" becoming "aint" does not touch them.)

## 5. Corrections to last night's audit (`findings/overnight-audit/parts/08-verbatim-accents.md`)

1. **A4(a), "Nemotron's CORAAL lead exists only under the 'hm' rule ... would be up to 1.12 points
   higher (about 13.3, third)".** That was each "hm" taken as an added word. Rescored with the rule off:
   Nemotron 12.76 (+0.60), Qwen3 12.85, Parakeet 13.15, Whisper 16.42. Nemotron is still first, by 0.08
   points instead of 0.59. About half of Nemotron's "hm" words sit where the reference has "Mm-hm", which
   is an error with or without the rule. On EdAcc the exact figure is 13.29 (+0.56), last of the four by
   0.04 (Whisper 13.25); last night's "about 13.35, last" holds. Suggested table note for the paper:
   "Nemotron's lead on CORAAL is 0.6 points with every spelling of "hm" treated as a filler and 0.1
   without." The site's "it leads only because we count every spelling of "hm" as a filler"
   (`tools/findings_page.py` line 187) should become "almost all of its lead comes from counting ...".
   I did not edit it.
2. **A5 item 2, "The benchmark rule spares Parakeet and Nemotron about 2 points there" (fillers, the
   Court).** With fillers kept and nothing else changed: Parakeet +0.91, Nemotron +0.87. The lower-case
   column used last night also leaves contractions unexpanded (Parakeet +1.32 on its own) and numbers
   as words (Nemotron). Suggested sentence for the paper: "It drops fillers, which spares the engines
   that write them (about 0.9 points for Parakeet and Nemotron on the Court, and 3.2 to 3.4 points for
   Qwen3 and Whisper on Earnings-22, whose reference keeps fillers and whose text they leave them out
   of)". The second half was not in last night's report: on Earnings-22 the filler rule favours Qwen3
   and Whisper.
3. **"Could not check: fillers alone"** and **"the 'up to 1.12 points' ... a rescoring with the rule off
   would give the exact figure"**: both are now done (`C-wer-switches.csv`).

## 6. Faults worth fixing later (not fixed: no existing file was edited)

| Fault | Where | Size |
|---|---|---|
| A word ending in "…" leaves a scored ".." | OpenAI's normalizer applied to one word ending in the ellipsis character; could be stripped in `normalize._standard` | 2,273 reference tokens on Earnings-22, 0.23 points on every engine |
| "$12.3 million" against the amount in words | `harmonise._fix_glued`, the "$" branch, runs before the number phrase is read | Earnings-22 0.02 to 0.10 points; uneven between engines (Whisper least) |
| "PEOPLE'S" in an all-capitals reference | `harmonise._POSSESSIVE` is case-sensitive | EdAcc 0.08 to 0.09 points, even |
| "mm-mm" (no) deleted | `ALTERNATES["mm-mm"] = "mmmm"`, then the "hm" rule | 474 in CORAAL's reference |
| "under standing" = "understanding" | `spacing-pairs.csv` row 335, suggested "same" | 9 places at the Court; a meaning change scored as correct |
| "twenty-four thousand" not read whole | `normalize._number_kind` does not know a hyphenated number word | CORAAL's "two-thousand fifteen" style; tens of places |
| "ninth" not turned into "9th" | OpenAI's table | about 25 an engine on CORAAL |
| "I'm'a" (CORAAL's spelling) | not in OpenAI's list ("i'ma" and "imma" are) | about 230 an engine on CORAAL, charged against "gonna" or "I'ma" |

Fixing any of them changes published figures by the amounts shown, so each would need
`python asr-capstone/tools/rebuild.py` and a line in the record.

## Could not check

- **The yes-sound figure is a range, not a count.** I did not count how many of CORAAL's 16,917
  "mm-hmm" tokens each engine matched; 0.80 to 0.96 points is "reference count less everything the
  engine wrote of that kind" over the word count, a lower bound on the misses.
- **"Hidden" places are counted on the benchmark alignment**, one place as one error. The exact effect of
  a rule needs a rescoring with it off; I did that for three (contractions, fillers, "hm") and not for
  hyphens, numbers, titles or spelling.
- **"Charged" columns for wide kinds (numbers, titles, "oh") are ceilings**: every error in a short
  stretch that contains such a word, most of them real errors. Stretches longer than eight words a side
  (3% to 15% of an engine's errors) are not sorted at all.
- **Whether a speaker said "it's" or "it is"** where Parakeet and the record differ: nobody listened. The
  record and three engines agree on the contraction in most of those places.
- **The exact count of "Ms." against "Miss"** as its own kind; it is inside "other".
- **Ranges.** Everything here is a pooled count over whole data sets, with no resampling. Differences of
  under about 0.3 points between two engines were "within chance" in the project's own tests.
- **The Open ASR Leaderboard's copy of the normalizer** may differ from the package used here (version
  0.1.15); no network request was made.
- **The loaders' cleaning of each reference** (what they strip before any of this) was not re-read.
