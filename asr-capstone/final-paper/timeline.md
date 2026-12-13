# A dated timeline of the project

Written 12 December 2026 by Claude Code, at Noah's request, from the git history
(`git log --date=iso`, 979 commits, 15 September to 12 December 2026).

**What this file is for.** It gives the order of the work: what existed when each later step
was done. It does not give results. Results are in `findings/`.

**How to read it.**

- Every dated row cites a short commit hash. The date and time are the commit's (New York
  time). A commit is made after the work, so the work itself is a little earlier, sometimes
  hours earlier for a long run.
- Where a note gives a different date from the commit, both are given (section 12).
- "Not confirmed" marks anything inferred and not checked against a file or a commit.
- Cross-checked against `WHERE-I-LEFT-OFF.md`, `hypothesis-tests.md`, `technical-record.md`,
  `findings/screening/card-model-log.md` and the READMEs in `findings/severity/`,
  `findings/whose-error/`, `findings/audio-conditions/` and `findings/judge/`.
  `WHERE-I-LEFT-OFF-archive.md` was not read in full. The run logs on `D:/scotus-corpus/` were
  not read: the commits were enough for every row below.
- The time stamps inside two answer files were read: `findings/screening/labels.csv` and
  `findings/whose-error/answers.csv` (column `at`, in UTC).

## The order in one page

| When | What | What already existed |
|---|---|---|
| 16-27 Sep | Seven engines tried on the Supreme Court's 2017 term | nothing |
| 12 Oct | First judge (Gemma) on flagged spots | the seven September runs |
| 15-27 Oct | Three engines on four data sets and ten Supreme Court terms | the pipeline from September |
| 19-25 Oct | The five rule searches | the three engines' transcripts so far |
| 23-26 Oct | Judge pilots: 40 cases, then 300 and 400 random rows | the searches' cases |
| 27-30 Oct | Sonnet reads every searched-for case (37,261) | the searches, re-run on 27 Oct |
| 28 Oct-9 Nov | Qwen reads the same cases | Sonnet's answers (they chose Qwen's order from 30 Oct) |
| 9-10 Nov | Nemotron on all four data sets | the three-engine line-up |
| 7-22 Nov | Repairs to the runs; searches and Sonnet's answers redone each time | the earlier answers, moved aside where the question changed |
| 15-20 Nov | Noah's 525 screening ratings by ear | Sonnet's and Qwen's answers on the same cases (not shown before he answered) |
| 20 Nov | Both random draws of card candidates (40 and 40), then the card-ordering model | the first 438 ratings; the model was fitted after both draws were rated, on all 525 |
| 21-23 Nov | Blind listening: sample drawn, 77 of 195 answered on 23 Nov | Sonnet's and Qwen's answers existed; the page showed none |
| 24 Nov-4 Dec | October Terms 2016 and 2018 transcribed | hypotheses 8, 9b and 14 frozen first |
| 26 Nov-4 Dec | Hypotheses 1 to 14 | plans committed first, except where section 11 says otherwise |
| 5 Dec | First random draw of error sentences (3,008 + 100 controls); Sonnet judges it the same night | the 5 Dec transcripts (before the 8 Dec Nemotron repair) |
| 5-7 Dec | Qwen judges the same 3,108 sentences | Sonnet's answers and results already written up |
| 7-8 Dec | Noah rates his 100 sentences (96 rated) | Sonnet's answers on those 100 since 5 Dec; Qwen's from 7 Dec 17:01; neither shown to him |
| 9-10 Dec | Audio labels: pilot, then the full run on 730 recordings | every transcript; the labels use the audio only |
| 10 Dec | Crosstalk clips: 60 drawn, 17 heard | the first audio model results (same commit as the draw) |
| 10 Dec | Second random draw of error sentences (12,885), Sonnet only | the first draw's results; Noah's 96 ratings |
| 10 Dec | Audio labels on the held-out terms; hypothesis 15 | plan and script committed before the labelling finished |
| 11 Dec | Code review; audio labels corrected and the analyses run again | hypothesis 15's first results (seen before the correction) |

## 1. The engines' transcription runs

"Line-up" below means the 730 recordings the site and the paper use: 258 Supreme Court
arguments (October Terms 2010, 2017, 2021, 2025), 76 EdAcc, 271 CORAAL, 125 Earnings-22.

### 1a. September: seven engines on the Supreme Court (the first stage)

| Date | Step | Inputs | Evidence |
|---|---|---|---|
| 16 Sep | Whisper large-v3, first measurements | 3 hand-checked sample cases (Kasten 2010, Braidwood 2024, Callais 2025) | af3c1767 |
| 17 Sep | Whisper, trial run | 8 arguments of the 2025 term | f91fc85c |
| 19 Sep | Whisper on October Terms 2010 and 2017 | 148 arguments, 153 hours (with the earlier ones) | 4a8e0e84 |
| 19 Sep | Parakeet TDT 0.6B added | first case 17-530, then the 61 arguments of OT2017 | 5c3d209e, 7410d588 |
| 19-20 Sep | Qwen3-ASR 1.7B added, with its forced aligner | the same 61 arguments of OT2017 | 079b5147, 11456f7d |
| 20-21 Sep | Canary-1b-v2 added (fourth engine) | OT2017; the same aligner as Qwen3 | 0a3dda17, 9918ca74 |
| 21 Sep | Qwen3 re-scored with its punctuation kept | the 20 Sep Qwen3 run | 6863102c |
| 21-22 Sep | Voxtral Mini added and run | 61 arguments of OT2017 | 542e5aa5, f3e8c82e |
| 21-23 Sep | Granite Speech 4.1 2B added; first run at 100 s pieces, sound run at 60 s | 61 arguments of OT2017 | 0ba897ef, 2e0b3815, f07b985c |
| 25 Sep | Granite Speech 4.1 2B Plus added (times its own words) | OT2017 | aa427a13 |
| 27 Sep | Loop check; 11 cases transcribed again on four engines; seven engines reported | the seven OT2017 runs | 9c412c8d |
| 6 Oct | All seven lined up word by word; tables refreshed | the seven OT2017 runs | 07993af1 |

**Tried and dropped.**

- Canary-Qwen-2.5B: researched, never run. It needs NeMo, which will not install on Python
  3.14 (079b5147, aa427a13).
- Granite Speech 3.3 8B: not wired up; it cannot punctuate (0ba897ef).
- Voxtral and Granite Plus: run on OT2017 only; dropped from the EdAcc queue on 16 Oct. New
  data sets got Qwen3, Whisper and Parakeet (e2148dff).
- Canary and Granite 4.1: kept on EdAcc only (rows in 1b and 1d).

### 1b. October: three engines on four data sets

| Date | Step | Inputs | Evidence |
|---|---|---|---|
| 15-16 Oct | EdAcc test split: Qwen3 first, then five engines (Qwen3, Whisper, Parakeet, Canary, Granite) | EdAcc test recordings; a new adapter for other data sets | f5433552, 20d3a7bf, e2148dff |
| 16-17 Oct | OT2010: Qwen3 and Parakeet run; September's Whisper runs re-scored | OT2010 arguments | 9af064c3, f358e1b3, 5cadaa66 |
| 17-18 Oct | OT2021: Parakeet, Whisper, then Qwen3 | 62 arguments | 38dd52c0, 1a2aede3, cbfc6130 |
| 18 Oct | OT2025: Parakeet, Whisper, then Qwen3 | 58 arguments | 4a1e5f73, 4da8d363, 903e2c46 |
| 18 Oct | Three engines on four terms finished (258 arguments) | OT2010, OT2017, OT2021, OT2025 | bc6276be |
| 19 Oct | EdAcc dev split: Parakeet, Whisper, Qwen3, Canary, Granite | 36 recordings (76 with the test split) | e0c25619, 0da64806, d152d272, f27aad7f, ac6639a8 |
| 19 Oct | CORAAL, first 51 interviews (Rochester and Princeville, by `datasets/coraal.md`): Parakeet, Whisper, Qwen3 | 51 interviews | ba1abb66, 10c35fd2, ee3ae4ba |
| 19-20 Oct | OT2020, three engines | 57 arguments; not in the line-up | 62bd8194, a91da93c, 7254c1bc |
| 20-21 Oct | OT2013, three engines; records rebuilt after an extractor fix | 70 arguments; not in the line-up | d1791223, c4670574, 4ea1da44, 380bb17f |
| 21 Oct | OT2023, three engines | 60 arguments; not in the line-up | 8bca6ac2, dc4549eb, 34dac341 |
| 21-22 Oct | CORAAL Washington DC (DCB): Parakeet, Whisper, Qwen3 | 63 interviews | 12715b34, deec59a2, cf1d7b87 |
| 22-23 Oct | Earnings-22: Parakeet, Whisper, then Qwen3 | 125 calls | 80c779c4, 3f6ba1d2, 319b495f |
| 23 Oct | Parakeet re-read on every recording (the full-stop stall); new `-reread` runs | every Parakeet transcript so far | 80e2dcb5, c5f0427d |
| 23-25 Oct | CORAAL's other five parts: Parakeet (re-read), Whisper, Qwen3; CORAAL complete at 271 | 208 more interviews | 474ef0a5, bda588dd, 3517a50f |
| 26 Oct | OT2015, three engines | 69 arguments; not in the line-up | fed67988, 947ddb77, 582c277a |
| 26-27 Oct | OT2019, three engines | 58 arguments; not in the line-up | 8b9d44d0, 0709e74b, 8b4a3d09 |
| 27 Oct | OT2022, three engines | 57 arguments; not in the line-up | 1982ba7c, 9b29cf29, e7538e6c |
| 27 Oct | Parakeet "capped" re-runs of 67 recordings | recordings that still looped; they stand in for `-reread` | 3392e300, dc241521, 201052cf, 3ffb1973 |
| 1 Nov | Earnings-22 Subset 10: each engine against two references | 10 calls with a verbatim and a cleaned-up reference | c8d9f720 |

### 1c. November: Nemotron, and the repairs to the other engines

| Date | Step | Inputs | Evidence |
|---|---|---|---|
| 6-7 Nov | Repair tools; rebuild on the repaired runs | the October runs (aligner punctuation, given-up chunks, seams) | c87907d7, a5c5a8f6, 9c0ff4d5 |
| 8-9 Nov | Nemotron 3.5 Transcribe on RunPod, all four data sets, 280 s pieces | the 730 line-up recordings | aaca30ae, aa539b19 |
| 9 Nov | Every stale run re-scored in place; a fourth scoring rule for numbers | Whisper's and September's runs | e28c83cb, 2d72b1b0 |
| 9-10 Nov | Nemotron again on whole recordings (55-minute pieces), with a fallback to the 280 s run for failed pieces | the 730 recordings; the 9 Nov run | 443ad491, 3ccfd0c4 |
| 11-12 Nov | Set-aside lines fixed; Nemotron's word times borrowed from other engines; aligner times repaired | the line-up's transcripts | 01840e5b, 7eccb133, 726d4bc0 |
| 12-13 Nov | Canary and Granite on EdAcc joined by matching words, and re-decoded | the EdAcc runs of 16 and 19 Oct | ad333bd7, 8e1c3c2c |
| 14-16 Nov | Whisper "W1" re-run (word times from the aligner): EdAcc, CORAAL, Earnings-22, Supreme Court | all 730 recordings | da89da5c, b10e6f68, ffa9af6e, e6409b11, 2c2b7761, 695274e5 |
| 15-16 Nov | Parakeet "guarded" re-read of blank stretches | the Parakeet files the line-up used (capped and re-read), 730 transcripts | 29d0802c, a64257f0 |
| 16 Nov | Nemotron's broken stretches transcribed again on RunPod and spliced (Supreme Court and CORAAL) | the 10 Nov Nemotron runs; an integrity sweep | ee0292c7, 408c5867, 1e842ba7 |
| 16 Nov | **Line-up switched** to Whisper W1, Parakeet guarded, Nemotron spliced | the three re-runs above | 30c261bb |
| 17 Nov | Granite on EdAcc: looping minutes read again in 30 s pieces and spliced | the re-decoded Granite EdAcc run | 9974eec7 |
| 21-22 Nov | Scoring in two passes (OpenAI's normaliser, then the project's rules); rebuild | every transcript; no new decoding | 157ba34f, 1ba36c51 |

### 1d. The later terms, and the last repair

| Date | Step | Inputs | Evidence |
|---|---|---|---|
| 24 Nov | OT2016: Parakeet | 64 arguments, in new folders, outside the line-up | 66542242, e9cff969 |
| 24-25 Nov | OT2016: Whisper W1 | 64 arguments | c08e1f89 |
| 25-26 Nov | OT2016: Qwen3 (one missing chunk re-decoded) | 64 arguments | 68b1d3bb, 2d6c368b |
| 2-3 Dec | OT2018 queued; Parakeet, then Whisper W1 | 71 arguments; queued after hypotheses 8 to 13 were frozen | 5c7d62b7, 6520ecc4, 84673894 |
| 3-4 Dec | OT2018: Qwen3 | 71 arguments | a0bd93c2 |
| 4 Dec | OT2018: Nemotron on RunPod, committed before the frozen trust table was applied | 71 arguments | 7ce0c9f7, f0bbf467 |
| 4 Dec | OT2016: Nemotron on RunPod, committed before hypothesis 14's test | 64 arguments | f05dcd78, 1b428b76 |
| 8 Dec | Nemotron's splice gap fixed; 49 stretches redone on RunPod, 78 spliced | the 16 Nov spliced runs; found through Noah's unrated sentences (section 7) | 0430c336, 882670cc |
| 8 Dec | Site and tables rebuilt on the repaired Nemotron runs | the 8 Dec repair | 78117672, fe5f4d7e |

## 2. The rule searches

| Date | Step | Inputs | Evidence |
|---|---|---|---|
| 19-21 Sep | Omitted spans and silences (a detector on quiet audio) | the September OT2017 runs | faaecfae, ae83aca3, 11c955e7 |
| 12 Oct | Flagged spots sorted by rule checks (`crowd.py`), after a hand review of 157 spots | seven engines on OT2017 | 3113be78 |
| 19 Oct | Invented words (engine words on quiet audio) | four terms and EdAcc, three engines | 7e755091 |
| 19 Oct | Invented words on EdAcc dev and CORAAL; 23 shortlisted | the 19 Oct runs | 89661de8 |
| 19 Oct | Meaning changes: lost "not", wrong numbers, other words; 36 shortlisted | Supreme Court, EdAcc, CORAAL | be8e794a |
| 19 Oct | Edits to the speaker: grammar rewritten, restarts tidied | CORAAL and the others | 092a6361 |
| 19 Oct | Silent skips | the same three data sets | 3edb38ad |
| 22-23 Oct | Searches extended to CORAAL DC and Earnings-22; re-run on Parakeet's re-read runs | all 125 calls, re-read Parakeet | 49f727cf, 8d52a9fc, 651c14fe |
| 25 Oct | Fifth search: breakdowns (blackouts, loops, artifacts); all re-run on 271 CORAAL interviews | the three engines' line-up | a122a580, f97ff90e |
| 27 Oct | Searches re-run with Parakeet's capped runs; the case list `full-v1` made (37,261 cases) | four searches plus "all engines agree against the record" | 4b2baf42, 20db706f |
| 30 Oct | Reversals inside a word (illegal/legal) shown beside lost "not"s | Sonnet's answers on all cases | 0ec84905 |
| 7 Nov | Searches re-run on the repaired runs; 5,874 cases changed | the 6-7 Nov repairs | 9c0ff4d5 |
| 10 Nov | Searches with Nemotron added (5,773 Nemotron cases) | Nemotron's whole-recording runs | e03e79c1, f4fc81da |
| 11-13 Nov | Searches re-run after the set-aside fix, the re-timing, the aligner repair and the Canary/Granite re-decode; smoothing pairs drawn | the repaired line-up | 1f19d03f, 5dad5bd1, 537930e7, fdd1d43f |
| 17 Nov | Searches on the switched line-up, then again after numbers were read whole | Whisper W1, Parakeet guarded, Nemotron spliced | d2a380fe, fbaf1e40 |
| 19 Nov | Typo finder (the record alone against every engine) | the line-ups; Plover's dictionary | 6408bcc2 |
| 22 Nov | Searches re-run under two-pass scoring (794 cases gone, 658 new) | the 21 Nov scoring | 1ba36c51 |
| 22 Nov | Record's errors against the engines', by meaning (`error_meaning.py`), then cleaned | one-word changes where one side stands alone | 081bd38e, 5318b6b8 |
| 24-26 Nov | "Only one can be right" spots and the two reporting firms | OT2016 and OT2017 | 367cb283, 440a035d |
| 6 Dec | Parakeet's stray name "Trevor Burrus" (724 times) | Supreme Court Parakeet runs | 6af8a157 |
| 8 Dec | Searches rebuilt on the repaired Nemotron runs | the 8 Dec repair | 78117672 |

## 3. Each round of judging by a language model

Sonnet is Claude Sonnet 5.5 through Anthropic's Batch API. Qwen is Qwen 3.8 27B on the laptop.
Prompt versions are those named in the commits.

### 3a. Before the two main judges

| Date | Judge | What was judged, how many | Prompt | Evidence |
|---|---|---|---|---|
| 12 Oct | Gemma 4 31B (local) | 819 flagged spots the rule checks left as "other"; 265 hard spots re-judged the same night with every engine's version shown | `judge_spots.py`, no version number | e99af095, cb166ee4 |
| 23 Oct | Gemma 4 26B | a fixed sample of 40 searched-for cases, 316 answers | 0.1, then 0.2 (the rule's verdict in its own request) | d40f9628, 1c243a99, fe971808 |
| 23 Oct | Claude (as reviewer) | the same 40 cases, answered blind, then 276 Gemma answers marked | - | dfb3edff |
| 23-24 Oct | Gemma 4 26B | the 40 cases again, prompt 0.3 against 0.2, reviewed blind by Claude agents | 0.3 | 68d96850, 2043c247 |
| 24 Oct | Haiku 5.5; Gemma 26B with thinking; Qwen 3.8 27B with thinking; Sonnet 5.5 | the same 40 cases, seven judges compared | 0.3 | b1db9f36, cdc366c2, cbfff14c |
| 25 Oct | Haiku and Sonnet | `sample-v2`: 300 rows drawn at random from the searches' cases, each kind in proportion (seed 2027); key made blind by Claude | 0.3 (not confirmed) | a982d05b, d964c634 |
| 26 Oct | Haiku and Sonnet | `sample-v3`: the 300, 50 more random, 50 where every engine agrees against the record (400 rows) | 0.4 | f5f3e091 |
| 26 Oct | Sonnet, high effort | the same 400 rows | 0.4 | 600cd4a3 |
| 28 Oct | Qwen | `sample-v3`, 400 rows | 0.4 (not confirmed) | 6ee70ccb |

### 3b. The searched-for cases (`full-v1` and what followed)

| Date | Judge | What was judged, how many | Prompt | Evidence |
|---|---|---|---|---|
| 27 Oct | Sonnet | `full-v1` part 1: the first 2,000 of 37,261 cases, shuffled | 0.4, medium effort | 20db706f, 95fa7d02 |
| 28 Oct | Sonnet | the 3,078 negation cases part 1 had not reached | 0.4 | d8054d70, 9bc77cfe |
| 28 Oct | Sonnet | `combo-v1`: 300 cases, all nine questions (2,423 requests) | 0.5 (adds a story question) | d8054d70, 9bc77cfe |
| 30 Oct | Sonnet | `full-v1` part 2: 32,160 answers; every case now read once | 0.4; effort not confirmed (26 Oct said the full run would use high) | 4685e11d, c6fd220f |
| 28 Oct-3 Nov | Qwen | `full-v1`: negation and number cases first (3,804 by 28 Oct); from 30 Oct only a target list of 19,111 (every case Sonnet called changed or opposite, plus a random 10% of the rest); finished 3 Nov | 0.4 | 142df242, dc58c583, 943a2430 |
| 31 Oct | Sonnet | 700 cases asked a second time (same label 87%) | 0.4 | 433a06db |
| 31 Oct | Sonnet | 2,829 cases it had called reversed or serious: repair, cause, dialect feature, question-and-answer | 0.6 | 433a06db, 4b39340e |
| 3-9 Nov | Qwen | the rest of `full-v1`: 37,351 cases in all | 0.4 | c226877d |
| 7 Nov | Sonnet | 5,874 cases the rebuild changed, asked again | 0.4 | 8f93a6aa |
| 10 Nov | Sonnet | Nemotron's 5,773 cases (`nemotron-v1`) | 0.4 | 19441829 |
| 11 Nov | Qwen | 39,206 of 44,021 cases answered when the laptop restarted | 0.4 | 75cd5e25 |
| 12 Nov | Sonnet | 13,432 cases changed or added by the set-aside fix; 7,012 after Nemotron's re-timing; 2,840 after the aligner repair | 0.4 | 7b2b4f3b, 5dad5bd1, 148233a1 |
| 12 Nov | Sonnet | smoothing pairs, 3,146 answers (sample v1) | smoothing question, version not recorded | 0c6d9edd |
| 13 Nov | Sonnet | 1,393 changed and new cases after the Canary/Granite re-decode | 0.4 | fdd1d43f |
| 17 Nov | Sonnet | 19,032 re-asks on the switched line-up; then 1,998 new and changed cases | 0.4 | e2fbf334, 4a87342d |
| 18 Nov | Sonnet | "weight" (what rides on the passage, 0 to 3) for 3,282 cases that could become cards; then for Noah's rated spots | 0.7 | e050eae6, f517beec |
| 18 Nov | Sonnet | 166 cases the CORAAL speaker fix found; smoothing sample v2, 3,200 | 0.4; smoothing | 0e001a0e |
| 19-20 Nov | Qwen | target list `qwen-targets-v1` finished: 18,731 of 19,111 | 0.4 | 19b9cb83, dcf29d69, 22dab5be |
| 22 Nov | Sonnet | 1,000 new and changed cases after two-pass scoring; weight for 75 card candidates | 0.4; 0.7 | d6df9e1f, 1c907ffb |
| 27 Nov-9 Dec | Qwen | target list `qwen-targets-v2`: 3,702 of the 7,714 live cases it had not read; 2,325 new answers, finished 9 Dec 05:47; 47,608 answers in all | 0.4 | 2b1fc7f8, b26a4e76 |
| 8 Dec | Sonnet | 129 cases left unjudged after the Nemotron repair | 0.4 | fe5f4d7e, d2b41d72 |
| 11 Dec | Qwen | its 41 set-aside cases asked again | 0.4 | e3827e88 |

### 3c. Judging for the side tests and the severity sample

| Date | Judge | What was judged, how many | Prompt | Evidence |
|---|---|---|---|---|
| 24 Nov | Sonnet | context test: Noah's 77 answered listening spots at four context sizes, 1,560 answers | `context_judge.py` | 2cfa3443 |
| 26 Nov | Sonnet | concealment pilot: 400 spots and controls (1,600 answers); then 49 confirmed errors | `conceal_judge.py` | 61c91063, 6e98cdf9, 6064e4a5 |
| 1 Dec | Qwen, thinking off | hypothesis 4: the confirm half's sound-alike spots (1,255 answers) and 200 controls; hypothesis 7: 400 spots where the record stands alone, and Noah's listening spots (195 rows) | `context_judge.py`'s question | d4e078d2, 596c9b2f |
| 5 Dec | Sonnet | **severity sample, first draw**: 3,008 error sentences and 100 controls, one batch | 0.4's meaning request with a follow-up worded for a whole sentence; a minute of context | 767213de |
| 5 Dec | Sonnet | context experiment: 304 sentences, three context sizes (912 answers); 264 of them are the "read twice" check | same, three contexts | 1915be0a, ecbfc6d0 |
| 5-7 Dec | Qwen | the same 3,108 sentences; finished 7 Dec 17:01 | same as Sonnet's | 19b42249, 6d31cd00, 7e619523 |
| 10 Dec | Sonnet | **severity sample, second draw**: 12,885 error sentences; Qwen did not read them | same as the first draw | e06548fa, 24a8b2b7 |

## 4. The 525 screening ratings

These are Noah's ratings of interest, 1 to 5, by ear. They pick and order the site's cards.
They are not severity ratings.

| Date | Step | Inputs | Evidence |
|---|---|---|---|
| 15 Nov | Screening queue of 300 spots drawn (top by score, random "explore", hidden "suspect" draws); local page | rating-page spots built from the line-up before the 16 Nov switch; Sonnet's answers feed the spot features | 2292f9fd |
| 15 Nov | 1 to 5 scale, "our bug", "can't make out"; moved to the live admin page | the same queue | cd8eb40e, e0440e23 |
| 15 Nov | Queue redrawn from every recording the site plays; Noah's first 13 answers kept | spots from all 258 arguments | 1f940ce5 |
| 15 Nov | 169 answers merged | the redrawn queue | 82ab688f |
| 17 Nov | The other 150 answers read from the database (319 answers on 314 spots). The file's time stamps put all 320 on 16 Nov UTC, that is the evening of 15 Nov and 16 Nov in New York | the same queue | b7181144 |
| 18 Nov | First fitted model (v1) on 283 rated spots: no better than the weight order. 150 "card spots" queued: 53 shown, 57 top candidates, 40 at random ("card-explore") | the 283 ratings; Sonnet's weight | f517beec |
| 18-20 Nov | The 150 card spots rated (162 answers stamped 19 Nov UTC, 137 on 20 Nov UTC, the 20 Nov ones including the two batches below) | the 18 Nov queue | 6408bcc2 (ratings so far), 22dab5be |
| 20 Nov | Total: 525 spots rated 1 to 5, 179 of them 4 or 5 | all batches, section 5 | 4b936710 |

**What Noah could see while rating.** Until the blind batch of 20 Nov the page showed which
engine wrote each version. The panel with the judges' verdicts was collapsed and labelled to
open after answering (`card-model-log.md`, "The blind batch, scored"). So Sonnet's and Qwen's
answers existed for these spots before every rating, but were not in view when he answered.

## 5. Both random draws of card candidates, and the card-ordering model

| Date | Step | Inputs | Evidence |
|---|---|---|---|
| 18 Nov | Model v1 (logistic regression) | 283 rated spots | f517beec |
| 20 Nov 10:28 | Model v2 (three hand scores, logistic, forest, boosting) | 432 rated spots, the 150 card spots among them | 22dab5be |
| 20 Nov 11:42 | **Random draw 1 ("card-test"): 40 card candidates** drawn purely at random from the 1,090 not yet rated (Supreme Court 22 of 238, EdAcc 9 of 90, CORAAL 9 of 762). Rated by Noah the same morning: 37 rated, 2 "our bug", 1 inaudible | the unrated card candidates; engine names shown | 398dadbf |
| 20 Nov 12:08 | Model v3 (which engines erred, sound-alike, topic), fitted on 438 spots with the 40 left out | 438 ratings | 2c7aca7d |
| 20 Nov 12:22 | **Random draw 2 ("blind-random"): 40 more card candidates** drawn at random from those still unrated (22 of 216, 9 of 80, 9 of 753), mixed with 30 re-rates of his first 100 spots. Engine names hidden as "Engine A" to "D"; judges' panel hidden | the unrated card candidates after draw 1 | 34c81d66 |
| 20 Nov 12:53 | Both draws scored: 74 rated random candidates; every fitted model beats the site's order | models fitted on the other rated spots | 45458710 |
| 20 Nov 13:27 | **The card-ordering model (ensemble)**: the average of four fitted models' percentile ranks. Trained on all 525 ratings, the 74 random ones included; 16 Nov answers at half weight; re-rates in place of first answers | all 525 ratings; Sonnet's weight and severity as inputs | 4b936710 |
| 22 Nov | Ensemble refitted after the two-pass scoring rebuild | the same ratings, rebuilt spots | 1ba36c51 |
| 11 Dec | 300 "random cards" built on a local page (100 each for the Supreme Court, CORAAL and EdAcc), drawn in bands of the severity model's score. Not rated, not published | the severity model of 5 Dec | ed964453 |

**The order that matters.** The model that orders the site's cards was fitted after both
random draws had been rated, and on them. So the 74 random spots are not a clean test of it;
`card-model-log.md` says so ("Not a clean test"). The models compared on each draw were
fitted before that draw was scored, on the other rated spots. One slip is logged: the test
script was run once when 37 of the 40 card-test spots were already rated.

## 6. The blind listening (`findings/whose-error/`)

| Date | Step | Inputs | Evidence |
|---|---|---|---|
| 21 Nov 14:05 | Page built; first draw of 115 spots in five strata | the typo finder's candidates (19 Nov); the 20 cards taken off the site on 20 Nov | e48ee358 |
| 21 Nov 15:31 | Typo finder tightened; sample drawn again, before any answer | the corrected candidate list | 1b473b74 |
| 22 Nov | Two negation strata added (40 where the record stands alone, of 347; 40 where one engine does, of 1,023): 195 spots, none answered | `error_meaning.py`'s cleaned spots (22 Nov) | 6bd826c7 |
| 23 Nov 11:29 | Clip fault fixed: the redrawn spots were playing the first draw's clips. One answer (w009, "our bug") was given before the fix and set aside | - | bf136318 |
| 23 Nov 12:56 | Noah's first 58 answers | the 195 spots | b7b20cdf |
| 23 Nov 14:25 | 77 of 195 answered. Every answer in the file is stamped 23 Nov | the 195 spots | 39244b53 |
| 23 Nov | The 155 playable spots put on the public rating page for other raters | the same sample | c483326f |
| 24 Nov | A second answer after reading context, for the 118 spots still unanswered. None given yet | Qwen3's text around the spot | 87743d29 |
| 24 Nov | Sonnet's context test on the 77 (section 3c) | Noah's 77 answers | 2cfa3443 |
| 26 Nov | Hypothesis 1 (negation) run on the 18 and 11 negation spots already heard | the 23 Nov answers; plan written 26 Nov | d23d649a, b9d0b1ae |
| 8 Dec | Tally laid out as the Federal Judicial Center's 1983 study; still 77 of 195 | the 23 Nov answers | aaa7924b |

Blind here means the page did not say which version was the record until after the answer.
Sonnet's and Qwen's verdicts on many of these spots existed by then; the page did not show them.

## 7. The first random draw of sentences, and Noah's 100 severity ratings

| Date | Step | Inputs | Evidence |
|---|---|---|---|
| 4 Dec 22:16 | Plan for the severity measures committed | - | ef10ad53 |
| 4 Dec 22:36 | The tool and its details settled, before the sample is drawn | - | c807555e |
| 5 Dec 00:27 | **Random draw 1 of sentences**: 3,008 sentence pairs with an error, drawn with known chances from the 987,291 error sentences of the 730 recordings and four engines (16 cells by 2 halves by 4 groups); 100 controls with no error; 100 of the confirm part set aside as Noah's 100 (25 per data set). "Drawn before any judge has answered" | the 5 Dec sentence table (line-up as of 16 Nov, two-pass scoring, before the 8 Dec Nemotron repair) | 6425f274 |
| 5 Dec 00:40 | Sonnet's answers on all 3,108, Noah's 100 among them; model frozen on the explore half | the draw | 767213de |
| 5 Dec 00:53 | Results written up: about 2 in 100 serious | Sonnet's answers | 3136577f |
| 5 Dec | Level-by-level description; context experiment; MiniCheck | Sonnet's answers | 1915be0a, ecbfc6d0, f322452e, 15cfd68b |
| 6 Dec 22:11 | Noah's sheet gets three optional columns, before any rating | `noah-100.csv` | 14cfd94f |
| 7 Dec 00:37 | Plan 1 (Noah's 100 against the judges) and its three predictions written | Sonnet's answers on the 100 already existed; Claude had seen their totals, not the answers one by one | 847c8419 |
| 7 Dec 10:17 | Rating page on the laptop. It shows the two texts, the judge's guide to the levels and the differing words; no engine name, no judge's answer | `noah-100.csv` | 916c3c51 |
| 7 Dec 10:25 | 8 rated. Sentence 9 is not blind as to the engine: Claude named it in answering a question | - | b0158e2d |
| 7 Dec 17:01 | Qwen finishes the 3,108 sentences (scored 17:15) | the same draw | 7e619523 |
| 7 Dec 17:05 | Phone page for the 100 | texts only | 36cf3421 |
| 7 Dec 22:41 | 27 rated; rule for stopping early written | - | 517538cf |
| 8 Dec 10:51 | The site's severity page published, with the judges' shares (Noah asked) | Sonnet's and Qwen's answers | b38cbeac |
| 8 Dec 12:54 | **Noah finished: 96 of 100 rated**; 30, 35, 87 and 93 could not be rated. Laptop answers count for 28 to 35 | - | b3ac066f |
| 8 Dec 12:56 | Plan 1 run once | Noah's 96; both judges' answers | 4deed53f |
| 8 Dec 13:27 | The four unrated sentences traced to holes in Nemotron's and Whisper's transcripts; this led to the Nemotron repair | - | 0430c336, 882670cc |

**The order that matters.** Both judges' answers on Noah's 100 existed before he finished:
Sonnet's from 5 Dec, before he started; Qwen's from 7 Dec 17:01, when he had rated fewer than
28. He was not shown any of them. None of the 100 appears in the example tables published on
5 Dec (checked against `examples.csv`, `levels-examples.csv` and `context-examples.csv`). He
had seen the sample's overall results (5 Dec) before rating.

## 8. The second random draw of sentences

| Date | Step | Inputs | Evidence |
|---|---|---|---|
| 10 Dec 16:47 | **Random draw 2 of sentences**: 12,992 more error sentences from the same tables, cells, halves and groups as draw 1, never one already drawn, up to 1,000 per engine and data set. 107 left out as stale (94 are Nemotron's repaired stretches); 12,885 sent. Plan committed with the draw, before any new answer | the 5 Dec sentence table; today's transcripts used only to drop stale ones | e06548fa |
| 10 Dec 17:20 | Sonnet's answers; both draws together are 15,893 sentences | the draw | 24a8b2b7 |
| 11 Dec 21:40 | Site's severity page moved to both draws for Sonnet; Qwen's rows stay the first draw | both draws | 389b0cf5 |

Other random draws in the history, so they are not mistaken for these: the judge's
`sample-v2` of 300 rows (25 Oct, a982d05b); the 10% of cases in each Qwen target list (30 Oct,
27 Nov); the "explore" and "card-explore" parts of the screening queues (15 and 18 Nov); the
whose-error strata (21-22 Nov); the 400 spots for hypothesis 7 (1 Dec); the 60 overlap clips
(10 Dec).

## 9. The audio labels (`findings/audio-conditions/`)

| Date | Step | Inputs | Evidence |
|---|---|---|---|
| 9 Dec 03:09 | **Pilot**: seven tool families on 16 excerpts (146 minutes), 10,840 spans | the audio alone; no transcript, engine output or error rate | d6539372 |
| 9 Dec 09:32 | **Full run** started: processor families first, card families once the Qwen judge had finished (05:47) | all 730 recordings, whole | b29e7ad0 |
| 9 Dec 10:26 | Tools checked against their authors' usage; several readings fixed; affected runs restarted | the pilot's outputs | b2849e1f |
| 9 Dec 16:45 | Continuous scores saved; first full-run results | the full run so far | bb8888b6 |
| 9 Dec 16:54 | Unattended overnight run | - | 70dd91e5 |
| 10 Dec 10:07 | Full run finished; master tables join the labels to every engine's aligned words (25.8 million rows); first look | the labels; the same line-up as every finding | 322e82f5 |
| 10 Dec 10:46 | All conditions in one model, clustered by recording | the master tables | eea5610e |
| 10 Dec 11:09 | Nine follow-up analyses, all after looking | the master tables; Sonnet's 3,008 judged sentences | a8331e5e |
| 10 Dec 14:42 | Hypothesis 15's plan committed while the **held-out terms** were being labelled (started 14:39) | OT2016 and OT2018, 135 arguments, four engines already run | 4d694ce6 |
| 10 Dec 14:44 | The test script committed; no held-out word table existed yet | - | fd9bfa6d |
| 10 Dec 18:54 | Held-out labelling finished 18:41; hypothesis 15 run as committed: twelve of twelve | 135 arguments | 0727b227 |
| 11 Dec 11:22 | **Correction after a code review**: Silero's per-second values were 0.8% early. Rebuilt for both runs; model, follow-ups and hypothesis 15 run again (still twelve of twelve; the second run is after the results were seen) | the 32 ms values saved on 9 Dec | 5b8a399d |
| 11 Dec 13:27 | Every analysis that depended on the labels run again; quoted figures brought up to date | the corrected labels | 056a1559 |
| 11 Dec 22:56 | Audio page published | the corrected results | 1f8ad94e |

## 10. The crosstalk clips

| Date | Step | Inputs | Evidence |
|---|---|---|---|
| 10 Dec 10:46 | 60 errors drawn at random from seconds labelled as overlapping speech, 15 per data set (seed 20261210); a local listening page | the master tables of the same morning. The first model results on overlap are in the same commit | eea5610e |
| 10 Dec 11:36 | Page changed: answers name the drawn word; words light up as the clip plays. Same 60 | - | da24691d |
| 10 Dec 12:07 | Page fixed: lines had been in clock order, which scrambled the reference (found at clip 13) | - | cf1b6758 |
| 10 Dec 12:39 | **17 of 60 heard**: engine wrong 6, reference wrong 3, both 2, other 1, **cannot tell 5** | the 60 clips | b65cc4db |

The 17 were heard before hypothesis 15's plan was written (14:42 the same day), and the
plan cites them. How many of the 17 were answered before the 12:07 fix to the page is not
confirmed; at least clips up to 13 were seen with the scrambled lines.

## 11. Where the record or the draft tells the order differently

Checked: `paper.md` in full for sections 2.2 to 3.6 and section 5, the abstract, and the same
passages of `paper-claude.md`; `hypothesis-tests.md` at each plan's "new and old" and result
notes; the "state of it now" section of `WHERE-I-LEFT-OFF.md`; `technical-record.md` at its
update log and sections 5.7, 6.4, 6.9 and the screening paragraph.

**1. The abstract puts Noah's reading before the judges'.**
- Says: `paper.md` lines 32-34, "a sample of them were scrutinized by me, a professional
  stenographer, and a larger sample was then evaluated with two LLMs as judges and checked
  against my evaluations." (`paper-claude.md` has no such sentence.)
- Git shows: the judges came first at every stage. Sonnet read every searched-for case by 30
  Oct (c6fd220f) and the random sample on 5 Dec (767213de). Noah's first ratings of any kind
  are 15 Nov (82ab688f), his listening 23 Nov (39244b53), his 100 sentences 7-8 Dec
  (b3ac066f). The only larger sample judged after his 100 is the second draw of 10 Dec
  (24a8b2b7), and one model read it, not two.
- Why it matters: a reader takes "then" as the design. It suggests the judges were tuned or
  checked against ratings that already existed. They were not; his 96 ratings were compared
  with answers the judges had already given.

**2. Section 3.4 puts the judge's "53%" before the listening.**
- Says: `paper.md` lines 456-458, "the judge calls it the record's error about half the time
  (53%, range 20 to 72%). Reading text, the judge cannot be sure; only listening settles it.
  So I listened."
- Git shows: the listening was 23 Nov (39244b53). The 53% is hypothesis 7, run on 1 Dec
  (596c9b2f), by the Qwen judge, and corrected for its mistakes using Noah's listening
  answers ("agrees with Noah's ear on 40 of 49", `hypothesis-tests.md` line 596).
- Why it matters: the 53% depends on the listening, so it cannot be the reason for it. "The
  judge" elsewhere in the paper is Sonnet; this one is Qwen.

**3. "Every test in this paper was planned before its numbers were counted."**
- Says: `paper.md` line 311. `WHERE-I-LEFT-OFF.md` line 22 says the same of "hypotheses 1 to
  14", and the map (`README.md` line 95) says a plan "is committed here before anything is
  counted".
- Git shows: `hypothesis-tests.md` begins on 26 Nov (d23d649a). Results in the paper that
  were counted before any plan, or with none:
  - the flip between scoring rules (section 3.1): found 20 Sep (11456f7d), counted on 258
    arguments 18 Oct (c8a9e377);
  - the error model (section 3.5): fitted 16-18 Oct (0c717d6e, c8a9e377), refitted 2 Dec "as
    an update of a known result" (bf215e19);
  - the listening tally (section 3.4): answers 23 Nov, layout chosen 8 Dec; its README says
    "the answers were seen before this layout was chosen" (aaa7924b);
  - the reporting-firm comparison (section 3.4): exploratory, 24-26 Nov (367cb283, 440a035d);
  - hypothesis 1: planned 26 Nov on listening answers given 23 Nov; the plan says the early
    shares "have been seen";
  - hypothesis 3's pilot batch was sent at 08:18 on 26 Nov (61c91063), four minutes before
    the plan file was committed (d23d649a).
- Why it matters: the sentence is true of hypotheses 4 to 15 and the severity work, not of
  everything in the paper. Section 5 of the draft already says some checks came after;
  section 2.6's first sentence should match it.

**4. "100 held-out sentences" and "written before I rated".**
- Says: `paper.md` lines 289-291, "I rated 100 held-out sentences myself on the same scale
  without seeing either judge's answer"; line 522, "the three predictions written before I
  rated ... I expected to be within one level".
- Git shows: the 100 are part of the 3,008 that both judges read (6425f274, 767213de). They
  were held out of the model's fitting, not from the judges. The predictions were written on
  7 Dec 00:37 (847c8419), before rating began but after Sonnet's answers on those sentences
  existed and after Claude had seen their totals; the plan calls them "Predictions
  (Claude's)" and says Noah had not gone through them. One sentence (number 9) was not blind
  as to the engine (b0158e2d). "Without seeing either judge's answer" is supported.
- Why it matters: "held-out" reads as if the judges never saw them, and "I expected" as if
  the predictions were Noah's.

**5. The draft tells of one random sample; there are two.**
- Says: `paper.md` lines 22-23, 277 and 384-385 give 3,008 sentences, 2.0% serious and "none
  of the 24 pairs of engines within a data set separates" (line 422).
- Git shows: a second draw of 12,885 on 10 Dec (e06548fa, 24a8b2b7); both together are 15,893
  sentences, 1.9% serious, and 4 of 24 pairs separate (found after looking). The site moved
  to both draws on 11 Dec (389b0cf5).
- Why it matters: the paper and the site now give different figures for the same thing, and
  the draft's "no pair separates" is true of the first draw only.

**6. "He has seen no judge's answer and no result."**
- Says: `hypothesis-tests.md` line 1681, written 7 Dec (517538cf), about Noah part-way
  through his 100.
- Git shows: the sample's overall results were written up on 5 Dec (3136577f), and Noah asked
  a question "after the results" that day (`findings/severity/README.md`, "Level by level").
  The severity page with the judges' shares was published at his request at 10:51 on 8 Dec
  (b38cbeac), two hours before he finished (b3ac066f).
- Why it matters: he had not seen any judge's answer on his sentences, nor any comparison with
  his ratings. He had seen that the judges call about 2 in 100 serious. The sentence is right
  only if "result" means the comparison.

**7. The card-ordering model and the random card draws (the record agrees; noted for the paper).**
- Says: `technical-record.md` line 1422, "0.796 on 74 held-out spots, not a clean test".
- Git shows: the same. Draws 11:42 and 12:22, model 13:27, all on 20 Nov, and the model was
  trained on the 74 (4b936710).
- Why it matters: no disagreement. If the paper mentions the card order, "held-out" must
  carry the caveat. `paper.md` does not mention screening or the card model at all.

Nothing else was found. The record's accounts of the audio labels (pilot, full run, held-out
terms, correction), the crosstalk clips, the blind listening and the two sentence draws match
the commits.

## 12. Dates that differ between a note and its commit

| What | The note says | The commit says |
|---|---|---|
| Noah's 100 drawn | "drawn on 4 Dec" (`hypothesis-tests.md` line 1659) | 5 Dec 00:27 (6425f274); the plan is 4 Dec 22:16 (ef10ad53) |
| Screening answers | time stamps of 16 Nov UTC for the first 320 | merged in commits of 15 Nov 23:28 (82ab688f) and 17 Nov 14:50 (b7181144) |
| First 49 card spots | "night of 18-19 Nov" (`card-model-log.md`) | queued 18 Nov 14:51 (f517beec); stamps of 19 Nov UTC |
| Technical record | "compiled on 9 December"; the map calls it "a dated snapshot (10 Dec 2026)"; the file says snapshot 11 Dec, last updated 12 Dec | first committed 10 Dec 11:09 (a8331e5e) |
| Whose-error sample | README titled 21 Nov | first draw 21 Nov (e48ee358); the 195-spot sample is 22 Nov 23:02 (6bd826c7) |
| Hypothesis 15 labelling | "started 14:39", "finished at 18:41" | plan 14:42 (4d694ce6); results 18:54 (0727b227) |

## 13. Not confirmed

- Which prompt version Haiku and Sonnet used on `sample-v2` (25 Oct), and Qwen on `sample-v3`.
- The effort setting of Sonnet's `full-v1` part 2 (30 Oct).
- The version of the smoothing question, and whether an earlier smoothing run preceded the
  3,146 answers of 12 Nov.
- How many of the 17 crosstalk clips were heard before the 12:07 page fix.
- The exact hours of Noah's rating sessions on 7 and 8 Dec; only the commit times bound them.
- The run logs on `D:/scotus-corpus/` were not read, so run start times are the commits'.
- `WHERE-I-LEFT-OFF-archive.md` and `technical-record.md` were searched, not read in full.
