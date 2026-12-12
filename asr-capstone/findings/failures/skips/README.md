# Silent skips

**14 Nov 2026: many of these were our own decoding set-up, not the engines** (Whisper's long-form
windows with word timestamps on; Parakeet's re-read of blanks). See `implementation-check-2026-11-14.md`.
Both were fixed and the fixed runs switched in on 16 November (below). The counts below are
today's (8 December), on those runs; the October table they replace is kept under it. The site
shows deletion rates again since 17 November, except for four engine and data set pairs still held
back because the skip audit finds most of their left-out stretches at our joins or depending on
piece length: Nemotron on the Supreme Court and Earnings-22, Canary and Granite on EdAcc
(`DELETIONS_HELD` in `tools/site_stats.py`).

A stretch of clear speech that an engine left out, with nothing in its transcript to
show the gap. The sentences on either side join up and read as if nothing was said.

Made by `tools/find_skips.py` (processor only, about half a minute once the speech
measurements are cached; the first run over the Supreme Court took about 15 minutes).

## The rules

Each engine is lined up against the reference with `tools/lineup.py`. Every run of
reference words the engine did not write is a "left-out stretch". Runs split by one or two
words the engine wrote anyway are joined (the scoring stage's omitted spans use the same
merge gap of 2). A stretch counts as a skip when all of these hold:

| check | threshold | why |
|---|---|---|
| words missing | 5 or more | shorter ones are mostly small words |
| not at the start or end of the recording | | nothing to measure against |
| one speaker | every word from one speaker's turns; Supreme Court: no reporter's dash within two words; EdAcc and CORAAL: no other speaker's turn overlaps it in time (0.1 s slack) | overlapping talk and fast back-and-forth are a different, known story, left out on purpose |
| not a restart | under 70% of the missing words said again, in order, just before or after | a false start the engine wrote once belongs to the edits finder |
| says something | 2 or more different content words | "it's it's the the the" or "yeah yeah mm-hm" is tidying, not losing content |
| clear speech | another engine wrote 80% or more of the missing words | shows the speech could be transcribed |
| engine silent there | the skipping engine's own words inside that time are at most a fifth of the word count | otherwise it wrote something else there |
| usable times | the stretch lasts at least 0.1 s a word | an aligner sometimes stamps a run of words at one instant |
| not in the raw output | under 70% of the missing words, in order and close together, in the engine's own file within a minute | see "pipeline losses" below |
| speech present | Silero VAD hears speech in 60% or more of it | |

Where the speech is in time comes from the engines that wrote the words (the median of
their first and last word times), not from the skipping engine. Whisper stretches the word
before or after a skip over the gap, so its own timeline often shows no gap at all.

Subkinds: `whole-turn` (the stretch is one or more complete turns), `long` (15 words or
more), `short` (5 to 14).

**Seams.** A skip within 2 s of the point where the transcript switches from one chunk's
words to the next (the middle of the 8 s overlap) is marked `at_seam`, counted on its own
and kept out of the shortlist. Until 11 November chunk lengths came from each run's
`config_used.yaml`: Canary 40 s, Granite 60 s, Qwen3 280 s, Parakeet 300 s (plus its
half-splits of runaway chunks, read from `run.log`). Since then the joins come from
`tools/piece_map.py`, which reads the piece length from the saved transcript and also knows
Nemotron's 3,300 s pieces, the stretches filled from its 280 s run and the spliced stretches
(fixed for the spliced runs on 8 December). Whisper decodes the whole file itself and has no
pipeline seams. The 2 s window is right (checked in October): Canary had 19 of 64 early skips
within 2 s of a seam against about 8 by chance, Granite 18 against about 7, and there was no
excess 2-6 s out.

## Counts

Skips not at a seam, per engine and data set (`counts.csv` has them by part and the
reasons stretches were turned down). Counted from `counts.csv` on 8 December 2026, on the
runs `tools/lineup.py` uses now: Whisper W1, Parakeet `-guarded`, Qwen3 `-reread`,
Nemotron spliced, Granite spliced. CORAAL is all eight parts (271 interviews), Earnings-22
all 125 calls.

| data set | engine | hours | skips | per hour | words skipped | 25+ words | at seam |
|---|---|---|---|---|---|---|---|
| Supreme Court | Nemotron | 310 | 104 | 0.34 | 1,464 | 14 | 3 |
|  | Parakeet | 310 | 75 | 0.24 | 575 | 0 | 0 |
|  | Whisper | 310 | 9 | 0.03 | 66 | 0 | 0 |
|  | Qwen3 | 310 | 5 | 0.02 | 29 | 0 | 1 |
| EdAcc | Granite | 36 | 26 | 0.73 | 239 | 0 | 3 |
|  | Canary | 36 | 8 | 0.22 | 69 | 0 | 1 |
|  | Whisper | 36 | 6 | 0.17 | 38 | 0 | 0 |
|  | Nemotron | 36 | 5 | 0.14 | 132 | 1 | 0 |
|  | Parakeet | 36 | 3 | 0.08 | 19 | 0 | 0 |
|  | Qwen3 | 36 | 0 | 0 | 0 | 0 | 0 |
| CORAAL | Whisper | 161 | 206 | 1.28 | 2,043 | 9 | 0 |
|  | Qwen3 | 161 | 68 | 0.42 | 760 | 2 | 3 |
|  | Parakeet | 161 | 62 | 0.39 | 443 | 0 | 3 |
|  | Nemotron | 161 | 48 | 0.30 | 542 | 3 | 0 |
| Earnings-22 | Nemotron | 120 | 99 | 0.82 | 1,833 | 16 | 6 |
|  | Whisper | 120 | 40 | 0.33 | 505 | 6 | 0 |
|  | Parakeet | 120 | 19 | 0.16 | 244 | 3 | 0 |
|  | Qwen3 | 120 | 11 | 0.09 | 130 | 1 | 0 |

What it shows now:

- **Whisper on CORAAL skips the most**: 206, 1.28 an hour, nearly all short (median 8
  words) and 109 of them a whole turn. This is what the 14 November check said would be
  left once its window fault was fixed: the other speaker's short turn, such as the
  interviewer's question, which is the engine. Before the fix `candidates.csv` had 257 on
  CORAAL's eight parts (`implementation-check-2026-11-14.md`). On the Supreme Court
  Whisper went from 23 skips to 9 (0.03 an hour; the check had estimated about 0.01).
- **Nemotron has the most on the Supreme Court (104) and Earnings-22 (99), and the
  longest** (up to 64 words on the Supreme Court and 108 on Earnings-22). 46 of the 99 on
  Earnings-22 are on the four calls with Korean speech (4481967, 4481766, 4430051,
  4463693). Its deletion rates on those two data sets are held back from the site: the
  skip audit finds most of its left-out stretches depend on piece length
  (`findings/integrity/README.md`). Treat these two counts as partly ours.
- **Parakeet skips far less than it did**: 75 on the Supreme Court (157 before), 3 on
  EdAcc (20), 19 on Earnings-22 (67). All are short: at most 22 words on the Supreme Court,
  median 7. Most of the drop came with the guarded re-read (16 November: blanks of 2 s or
  more, read with a lead-in). 16-1161, where Justice Kagan's whole question was gone, is no longer a
  Parakeet skip.
- **Qwen3 still hardly skips on the Supreme Court (5) or EdAcc (0), but on CORAAL it now
  skips about as often as Parakeet**: 68, 50 of them whole turns. In October it had 4 on
  CORAAL's first three parts; 52 of the 68 are in two parts added since, DCA (29) and DTA
  (23).
- **Canary and Granite at seams**: in October they lost about as many words at their
  chunk seams as everywhere else put together (Canary 5 at seams against 4 elsewhere).
  That no longer holds: Canary has 1 at a seam against 8 elsewhere, Granite 3 against 26.
  The seams have been read from `piece_map.py` since 11 November and Granite's run was
  spliced on 17 November; which change did it was not looked into.

### The October table (23 October 2026, before the 16 November switch)

Whisper with word timestamps on, Parakeet's `-reread` runs, no Nemotron, CORAAL's first
three parts (73 hours). The bullets under it are from the same day.

| data set | engine | hours | skips | per hour | words skipped | 25+ words | at seam |
|---|---|---|---|---|---|---|---|
| Supreme Court | Parakeet | 310 | 157 | 0.51 | 1,338 | 0 | 4 |
| | Whisper | 310 | 23 | 0.07 | 206 | 0 | 0 |
| | Qwen3 | 310 | 7 | 0.02 | 41 | 0 | 0 |
| EdAcc | Parakeet | 36 | 20 | 0.56 | 160 | 0 | 0 |
| | Whisper | 36 | 16 | 0.45 | 126 | 0 | 0 |
| | Granite | 36 | 11 | 0.31 | 88 | 0 | 9 |
| | Canary | 36 | 4 | 0.11 | 24 | 0 | 5 |
| | Qwen3 | 36 | 0 | 0 | 0 | 0 | 0 |
| CORAAL | Whisper | 73 | 65 | 0.89 | 593 | 0 | 0 |
| | Parakeet | 73 | 48 | 0.65 | 406 | 0 | 1 |
| | Qwen3 | 73 | 4 | 0.05 | 43 | 0 | 0 |
| Earnings-22 | Parakeet | 120 | 67 | 0.56 | 665 | 3 | 4 |
| | Whisper | 120 | 38 | 0.32 | 446 | 2 | 0 |
| | Qwen3 | 120 | 6 | 0.05 | 50 | 0 | 0 |

What it showed then:

- **Parakeet still skips the most, but far less, and only short stretches.** Before
  its full-stop fix it dropped one person's clear speech about one and a half times an
  hour on every data set: 474 skips on the Supreme Court, 114 of them 25 words or more,
  up to 186 words (75 s). Nearly all were a decoder stall: Parakeet's decoder sometimes
  gets stuck after writing a full stop and writes nothing until it is reset. Decoding
  every blank stretch of 4 s or more again on its own gets the words back
  (`findings/parakeet-stall/`). Since then it is about half a skip an hour, and the
  longest on the Supreme Court is 22 words.
- **What is left of Parakeet's** is mostly short: a median of 7-8 words over a blank of
  about 3 s, under the 4 s that triggers a re-read. 31 sit in a longer blank that was
  decoded again and still came back empty (15 Supreme Court, 12 Earnings-22, 2 each
  EdAcc and CORAAL), most right after a full stop as before; for example 16-1161, where
  Justice Kagan's whole question is gone.
- **Whisper's** one-speaker skips are short (5-15 words). On CORAAL and EdAcc they are
  often a whole short turn by the other person, such as the interviewer's question. Its
  long 25-55 word skips are all in back-and-forth talk, which these rules leave out (see
  below). On CORAAL it now skips more often than Parakeet.
- **Qwen3** hardly ever skips one speaker's speech.
- **Canary and Granite** lose about as many words at their chunk seams as everywhere else
  put together (Canary 5 at seams against 4 elsewhere).

## Cross-check with the scoring stage's omitted spans

The scoring stage flags every run of 25 or more missing words as an omitted span
(`results/omissions.csv` in each run; a run without the file had none).
`omissions-check.csv` says what this finder made of each one. Counted from it on
8 December 2026 (663 spans; an engine with no row had no omitted span):

| | omitted spans | kept here as skips | at seam | crosses speakers or a dash | other |
|---|---|---|---|---|---|
| Supreme Court, Nemotron | 152 | 13 | 1 | 134 | 4 |
| Supreme Court, Parakeet | 10 | 0 | 0 | 7 | 3 |
| Supreme Court, Whisper | 7 | 0 | 0 | 4 | 3 |
| Supreme Court, Qwen3 | 4 | 0 | 0 | 1 | 3 |
| EdAcc, Granite | 26 | 0 | 1 | 22 | 3 |
| EdAcc, Whisper | 7 | 0 | 0 | 6 | 1 |
| EdAcc, Nemotron | 5 | 1 | 0 | 3 | 1 |
| EdAcc, Canary | 3 | 0 | 0 | 3 | 0 |
| CORAAL, Whisper | 239 | 10 | 0 | 210 | 19 |
| CORAAL, Qwen3 | 88 | 3 | 0 | 73 | 12 |
| CORAAL, Nemotron | 41 | 1 | 0 | 31 | 9 |
| CORAAL, Parakeet | 13 | 0 | 0 | 10 | 3 |
| Earnings-22, Nemotron | 46 | 22 | 1 | 11 | 12 |
| Earnings-22, Whisper | 10 | 6 | 0 | 1 | 3 |
| Earnings-22, Parakeet | 7 | 3 | 0 | 1 | 3 |
| Earnings-22, Qwen3 | 5 | 2 | 0 | 1 | 2 |

The big difference is still the one-speaker rule. Almost every omitted span on CORAAL and
EdAcc crosses from one speaker to another (210 of Whisper's 239 on CORAAL): in fast
back-and-forth Whisper drops a whole exchange. Earnings-22 is the exception: there most
omitted spans are kept as skips or fall under "other", and Nemotron's 22 kept there are
nearly half its 46. In October none of Whisper's CORAAL spans was kept as a skip; now 10
are.

The October table (23 October, the runs of the October skips table above; CORAAL's first
three parts):

| | omitted spans | kept here as skips | at seam | crosses speakers or a dash | other |
|---|---|---|---|---|---|
| Supreme Court, Parakeet | 24 (610 before its fix) | 0 | 0 | 20 | 4 |
| Supreme Court, Whisper / Qwen3 | 9 / 4 | 0 / 0 | | 6 / 1 | 3 / 3 |
| CORAAL, Whisper | 116 | 0 | | 108 | 8 |
| CORAAL, Qwen3 | 40 | 0 | | 35 | 5 |
| CORAAL, Parakeet | 8 | 0 | | 7 | 1 |
| EdAcc, Whisper, Granite, Canary | 44 | 1 | 1 | 41 | 1 |
| Earnings-22, Parakeet / Whisper / Qwen3 | 9 / 10 / 5 | 3 / 3 / 0 | 1 / 0 / 0 | 1 / 2 / 2 | 4 / 5 / 3 |

The skips here are the narrower case of one person's clear speech, gone. "Other" means
the span is at the very start or end of a recording, overlaps another speaker, has little
speech, is in the engine's own output, or no other engine wrote it.

## Pipeline losses, not engine skips

Two checks exist because the first spot checks found "skips" that were our doing:

- **Words in the raw output that the line-up drops.** Qwen3's forced aligner sometimes
  squeezes the last 20-30 words of a chunk onto one instant. On CORAAL
  `ROC_se0_ag1_m_02_1` at 13:35 the chunk-2 copy of "I didn't know who he was at that
  time, so I'm just sweating in the corner" was stamped at 815.0 s, inside a stretch the
  reference does not score, so the line-up dropped it. The chunk-3 copy at 820 s was then
  removed as a seam repeat. Both copies were lost, so Qwen3 is charged with words it wrote.
  23 stretches were caught this way in October (8 of them Qwen3 on CORAAL). On 8 December
  the count is 67 over every engine (Qwen3 on CORAAL 5; `not_in_raw_output` in
  `counts.csv`). **This probably inflates Qwen3's deletions in the scoring too.**
- **Seams** for every engine but Whisper, above.

### The fixes switched in on 16 November 2026

The line-up (`tools/lineup.py`) now uses Whisper's W1 runs and Parakeet's guarded runs,
the two fixes the smoke test chose (`smoke-test-2026-11-14.md`). Two faults of our own
turned up in them and were fixed before the switch:

- **W1 word times out of order.** The forced aligner reads each Whisper segment with
  half a second of audio either side, so a segment's first word could start before the
  word before it: 171,469 times across the four runs, by 0.2 s typically and 5 s at
  most, never inside a segment. Words and error rates are unaffected, but a clip cut by
  time or a gap measured between words would read them out of order. Each word now
  starts no earlier than the word before it ends (293,348 words moved;
  `tools/order_w1_word_times.py`, and `put_words_in_order` in the engine for new runs).
- **Guarded re-read words piled on one moment.** The guarded re-read starts each reading
  a little before the gap and throws the lead-in away by finding the words already
  written. When those read differently (CORAAL `DCB_se1_ag3_m_02_2` at 338.8 s: "can't
  stand it" against "can't stand them") it falls back to cutting by time, and Parakeet
  had stamped the whole repeated sentence at the gap's first moment, so "We understand.
  I'm a cowboy fan..." was added a second time. Two readings did the same, so the
  agreement guard passed it. 130 added stretches had four or more words on one moment;
  every one read as a copy or garble of the words before the gap. Those 1,275 words were
  dropped (`tools/drop_guarded_piles.py`, listed in `guarded-piles-dropped.csv`), and the
  engine now drops them as it reads (`GUARD_PILE_WORDS`). Repeats with ordinary timing
  were kept: they read like real echoes ("Put it in the bank. Put it in the bank."), and
  the record decides whether the speaker said them twice.

Parakeet before and after the guarded re-read (standard rule, the same recordings;
measured on 16 November, at the switch):

| Data set | Before | After | Deletions | Insertions |
|---|---|---|---|---|
| Supreme Court | 6.07% | 5.93% | 3.07 → 2.85 | 1.17 → 1.23 |
| EdAcc | 12.90% | 12.82% | 6.31 → 5.90 | 1.76 → 1.97 |
| CORAAL | 13.14% | 12.84% | 6.68 → 6.09 | 1.24 → 1.39 |
| Earnings-22 | 12.56% | 12.60% | 2.75 → 2.57 | 4.10 → 4.29 |

Deletions fall everywhere. On Earnings-22 the extra insertions outweigh them, as the
smoke test warned: Rev's record there leaves out some speech (interpreting, asides), so
words read back into those stretches count against the engine.

## What it misses

- Skips in overlapping talk or quick exchanges, left out on purpose. Those are most of the
  long Whisper skips on CORAAL and EdAcc.
- A skip where only the skipping engine heard the speech clearly. Without another engine
  at 80%, it is turned down as unclear.
- A skip the engine covered with a few invented words (more than a fifth of the length).
- On the Supreme Court the reporter's dash rule is strict: any dash within two words of
  the stretch rules it out, which removes a lot: on 8 December 1,952 Whisper, 1,111
  Nemotron, 921 Parakeet and 758 Qwen3 stretches (`not_interruption` in `counts.csv`; in
  October 1,869 Whisper, 1,098 Parakeet and 750 Qwen3).
- Times come from other engines' word times, so a stretch is only as well placed as they
  are. The speech share is Silero's opinion, not a listener's.

## Files

- `candidates.csv` - every skip found, at seams included (`at_seam`).
- `shortlist.csv` - 22 picked by reading, spread over data sets and engines, at most two
  a recording, none at a seam. Each was checked against the engine's own output file and
  the reference. None has been listened to (`heard` = no). On 23 October the 21 Parakeet
  picks all stopped being skips (the re-read brought their words back) and came out; two
  that survive the re-read went in (16-1161 and Earnings-22 4471809). **On today's runs 19
  of the 22 are no longer skips** (checked 8 December: same recording and engine within
  5 s in `candidates.csv`): every Whisper, Qwen3 and Canary pick, and 16-1161. The three
  left are Granite's EDACC-C49 and EDACC-C40_P3 and Parakeet's 4471809. The shortlist has
  not been picked again, and has no Nemotron case.
- `counts.csv` - by data set, part and engine: hours, skips, skipped words, subkinds,
  at-seam counts, and how many stretches each rule turned down.
- `omissions-check.csv` - the cross-check with the scoring stage's omitted spans, one row per omitted span.
- `cache/` - Silero speech shares, one small file a recording.
