# Breakdowns: where the engine stopped working, rather than misheard (25 October 2026)

The other four kinds are mistakes a listener could make. This one is the engine, or our
pipeline around it, not working for a while. Found by `tools/find_breakdowns.py` on
every data set; processor only, about 10 minutes for all 2,342 engine transcripts of
October (3,072 on 8 December, with Nemotron).

Three kinds:

- **blackout**: 30 seconds or more with (almost) nothing written, while the reference
  has words there, another engine wrote most of them, and Silero VAD hears some speech.
  A chunk that came back empty, or Parakeet's decoder stuck after a full stop
  (`../../parakeet-stall/`).
- **loop**: a 2-6 word phrase written 4 or more times in a row (a single word 8 times),
  or a passage of 60 words or more made of 8-word stretches written 3 or more times
  within five minutes, where neither the reference nor any other engine repeats itself
  like that at the same moment.
- **artifact**: text that isn't speech: another alphabet than the reference's (Hangul,
  Cyrillic, Chinese), the replacement character `�` left by a broken text encoding,
  tags like `(Laughter)` or `[BLANK_AUDIO]`, `____`, a stray backslash, markdown
  `*emphasis*`, stock subtitle lines the reference doesn't have ("Thanks for
  watching!"), and "words" of 25 letters or more with no hyphen. Artifact words within a
  minute of each other are one case.

Files:

- `candidates.csv`: the shared columns (`../README.md`) plus `what` (for example
  `"okay" x169`, `Hangul x181`), `seconds`, `ref_words`, `others_repeat`,
  `speech_share`, `at_seam`.
- `counts.csv`: per data set, part and engine: hours, cases, minutes in each kind, and
  how many stretches each rule threw out.
- `per-recording.csv`: per recording and engine, the seconds in each kind and
  `broken_share`, the share of the recording they cover. This is what tells "the engine
  misheard" from "the engine broke" when reading an error rate.

## Counts

Counted from `counts.csv`, `candidates.csv` and `per-recording.csv` on 8 December 2026, on
the runs `tools/lineup.py` uses now (Whisper W1, Parakeet `-guarded`, Qwen3 `-reread`,
Nemotron spliced, Granite spliced on EdAcc):

| Data set | Engine | Hours | Blackouts (minutes) | Loops (minutes) | Artifacts |
|---|---|---|---|---|---|
| Supreme Court | Nemotron | 310 | 4 (9.2) | 1 (0.3) | 2 |
| | Qwen3 | 310 | 2 (2.3) | 5 (2.1) | 5 |
| | Whisper | 310 | 0 | 2 (0.3) | 9 |
| | Parakeet | 310 | 0 | 0 | 0 |
| EdAcc | Granite | 36 | 2 (1.6) | **14 (4.8)** | 0 |
| | Nemotron | 36 | 1 (0.6) | 0 | 7 |
| | Canary | 36 | 0 | 4 (0.4) | 0 |
| | Qwen3 | 36 | 0 | 0 | 6 |
| | Whisper | 36 | 0 | 1 (0.0) | 0 |
| | Parakeet | 36 | 0 | 0 | 1 |
| CORAAL | Whisper | 161 | 2 (1.1) | **32 (4.6)** | 4 |
| | Qwen3 | 161 | 0 | 2 (0.0) | 5 |
| | Parakeet | 161 | 0 | 0 | 7 |
| | Nemotron | 161 | 0 | 3 (0.8) | 1 |
| Earnings-22 | Nemotron | 120 | **24 (38.9)** | 0 | 12 |
| | Qwen3 | 120 | 12 (10.2) | 6 (5.2) | 32 |
| | Whisper | 120 | 2 (1.3) | 5 (11.8) | 35 |
| | Parakeet | 120 | 0 | 0 | 3 |

253 cases in all: 49 blackouts, 75 loops, 129 artifacts. 130 of the 3,072 engine
transcripts have any.

What stands out now:

- **Nemotron has most of the blackouts**: 29 of the 49, 24 of them on Earnings-22 (38.9
  minutes), 21 of those on the four calls with Korean speech (4481967, 4430051, 4463693,
  4481766). Two on the Supreme Court are long: 25-332 at 43:23 (296 s, 859 reference
  words) and at 48:50 (187 s, 693). These are what is left after its runs were repaired
  by splicing (16 November and 8 December, `findings/integrity/README.md`). 36 of the 43
  stretches left out as "timed elsewhere" (below) are Nemotron's too.
- **Whisper loops on CORAAL**: 32 of its 40 loops, short phrases written over and over in
  about 8 seconds ("i do not know" x8, "yeah" x13, "east side" x13). On the October runs it
  had 5 there. The W1 runs (16 November) decode with word timestamps off; whether that is
  why was not checked.
- **Whisper's subtitle credits are on Earnings-22 only now**: "Thanks for watching!" on
  4482383, 4483296 and 4469528, "Thank you for watching." on 4481766, 4483506 and 4466607.
  The October "Subtitles by the Amara.org" on 17-432 is not in the W1 transcript ("Amara"
  is there only in case names), and neither is "JUSTICE SCALIER." (both counted in the W1
  run's text on 8 December). Its OT2010 transcripts still end lines with a stray `\` (8
  cases). One Earnings-22 call has "you" 15 times over 421 seconds
  (2020-Annual-Results-Call-Recording).
- **Granite breaks down less since its splice (17 November)** but still most for its
  hours on EdAcc: 2 blackouts and 14 loops, against 10 and 18 in October. The loops left
  include "inver" x121 on EDACC-C24, "yeah" x94 on EDACC-C09, "it is a very popular
  flower" x49 on EDACC-C60 and "frog" x31 on EDACC-C62.
- **Qwen3's empty chunks from October are gone** (4426736, 287 s; DCB_se2_ag4_f_05_1,
  273 s): its chunks were decoded again on 6-7 November. 09-479 (101 s) is still there,
  and 09-1159 (38 s) with a 576-word passage written four times. Ten of its 14 blackouts
  are on the Korean calls. Its Korean loops are still there: 4481766 (a 1,550-word passage,
  16 copies), 4463693 (11 copies), and MP3-A's "okay" x169 followed by 37 seconds with
  nothing.
- **Parakeet** still slips into Cyrillic (7 on CORAAL, 3 on Earnings-22, 1 on EdAcc) and
  has no blackout or loop.
- **Hangul** is almost all on the same four Korean calls, now from Qwen3, Whisper and
  Nemotron; there it is real Korean speech the English-only reference leaves out. A few
  stray Hangul words are also on 4420696 (Whisper), 4474229 (Qwen3) and 4481952
  (Nemotron); those were not read.

The worst recordings by `broken_share`: Qwen3 on 4481766 (0.75), 4430051 (0.70), 4463693
(0.43) and 4481967 (0.29); Nemotron on 4481967 (0.21) and 4481766 (0.14); Whisper on
4430051 (0.13); Nemotron on 4430051 (0.12); Whisper on 2020-Annual-Results-Call-Recording
(0.10, the "you" loop). All but the last are the Korean calls.

### As first found (25 October 2026, on the runs of the time)

Whisper's first runs (word timestamps on), Parakeet's `-reread` runs, Qwen3 before its
chunks were decoded again, Granite before its splice, no Nemotron. The bullets and the
worst-recordings list under the table are from the same day.

| Data set | Engine | Hours | Blackouts (minutes) | Loops (minutes) | Artifacts |
|---|---|---|---|---|---|
| Supreme Court | Qwen3 | 310 | 2 (2.3) | 2 (1.5) | 3 |
| | Whisper | 310 | 0 | 1 (0.1) | 7 |
| | Parakeet | 310 | 0 | 0 | 0 |
| EdAcc | Granite | 36 | **10 (8.5)** | **18 (5.6)** | 0 |
| | Canary | 36 | 0 | 3 (0.2) | 0 |
| | Qwen3 | 36 | 0 | 0 | 4 |
| | Whisper | 36 | 0 | 1 (0.1) | 0 |
| | Parakeet | 36 | 0 | 0 | 0 |
| CORAAL | Qwen3 | 161 | 2 (6.0) | 2 (0.1) | 5 |
| | Whisper | 161 | 1 (0.6) | 5 (1.0) | 2 |
| | Parakeet | 161 | 0 | 2 (0.0) | 5 |
| Earnings-22 | Qwen3 | 120 | 4 (7.0) | 6 (4.9) | 29 |
| | Whisper | 120 | 1 (0.6) | 2 (10.2) | 32 |
| | Parakeet | 120 | 3 (2.8) | 0 | 3 |

155 cases in all: 23 blackouts, 42 loops, 90 artifacts. 83 of the 2,342 engine
transcripts have any.

What stood out then:

- **Granite breaks down most, on EdAcc**: ten chunks that came back empty (each exactly
  one of its 60-second chunks, between two chunk cuts) and 18 loops, such as "yeah" 107
  times on EDACC-C64, "like" 95 times on EDACC-C50 and "she doesn't have much time" 25
  times on EDACC-C24.
- **Qwen3's chunks sometimes come back empty**: 4426736 (287 s), DCB_se2_ag4_f_05_1
  (273 s), 09-479 (101 s), DCB_se1_ag2_f_02_1 (87 s), and shorter ones. Two are in the
  Supreme Court, where nobody had looked for them.
- **Qwen3 loops on the Korean calls**: whole answers repeated (4481766: 1,602 words, 16
  copies; 4463693: "it won't be easy to give that much price discount..." 11 times), and
  MP3-A's "Okay." 169 times followed by 37 seconds with nothing.
- **Whisper invents subtitle credits**: "Thanks for watching!" on two Earnings-22 calls,
  "Thank you for watching." on another and "Subtitles by the Amara.org" on Supreme Court
  argument 17-432. Its 2010 Supreme Court transcripts also end lines with a stray `\`
  and make up speaker labels ("JUSTICE SCALIER." eight times on 09-115).
- **Parakeet slips into Cyrillic** on CORAAL and Earnings-22 ("Спасибо", "Да ладно"),
  writing English speech as Russian-looking words.
- **Hangul**: four Earnings-22 calls have Korean speech with English interpretation, not
  three: Samsung (4481967) is the fourth, in its question-and-answer session. Qwen3 writes
  the Korean in Hangul (0.28 of that call), and the English-only reference has none of it.
  So these artifacts are real Korean speech the reference leaves out, not garbage.

The worst recordings by `broken_share`: Qwen3 on 4481766 (0.80), 4430051 (0.69),
4463693 (0.41) and 4481967 (0.28), all Korean calls; then Whisper on 4430051 (0.12),
Granite on EDACC-C60 (0.12, four empty chunks) and Qwen3 on 4426736 (0.11, the empty
chunk).

## Checked against what was already known

On 25 October every breakdown noted in `overnight-log.md` was found:

| Known | Found |
|---|---|
| 4426736, Qwen3, empty chunk 1621-1908 s | blackout 1621-1908 s, 555 reference words |
| DCB_se2_ag4_f_05_1, Qwen3, empty chunk 4084-4356 s | blackout 4084-4356 s, 711 reference words |
| MP3-A chunk 11, Qwen3 loop | loop "okay" x169 at 3228 s, then a blackout 3231-3268 s |
| 4481766 chunk 8, Qwen3 loop | loop of a 1,602-word passage, 2194-2377 s |
| Hangul on 4430051, 4463693, 4481766 | artifacts on all three (and on 4481967, new) |
| Parakeet's old stall, Earnings-22 4482311 (the non-reread run) | blackout 158-296 s, 214 reference words (checked by hand; the line-up cache uses the reread run) |

On today's runs (8 December) the first two are no longer found: Qwen3's chunks were decoded
again on 6-7 November. The MP3-A loop and blackout, the 4481766 loop (now a 1,550-word
passage, 2246-2456 s) and the Hangul on all four calls are still found.

One known case turned out different: **DCB_se1_ag2_f_02_1 at 11-134 s is not an empty
chunk.** Qwen3 wrote 180 of the 205 reference words there but timed them two minutes
late ("Langston Place" at 133.7 s rather than about 12 s), so the line-up shows them
as written and the rule "words there, timed elsewhere" leaves it out. It is a timing
breakdown, not a blackout. 178 stretches were left out for this reason on 25 October,
nearly all Qwen3 (its aligner bunches words); they are counted in `counts.csv` but not
listed. On 8 December there are 43, and 36 of them are Nemotron's (Qwen3 2).

## What I read, and what that changed

On 25 October I read all the blackouts and all the artifacts other than Hangul, and over
four rounds about 100 of the loops (all 42 that are left among them). The cases new since
(Nemotron's, Whisper's W1 loops on CORAAL) have not been read one by one.

- **Loops were mostly people repeating themselves.** The first rules kept 402 loops.
  In a sample of them most were real speech: "no, no, no, no", "the the the the" (a
  lawyer's stammer the reporter wrote "the -- the"), a sentence said three times, a
  finance officer reading "X million in the third quarter of 2020, primarily due to..."
  for each line of the accounts. So: another engine repeating itself at the same moment
  means the speaker did (even with different words: Qwen3's "we're we're we're we're"
  was the lawyer's "where -- where -- where -- where -- where"); a single word needs 8
  copies; a passage needs 60 words; and passages are compared without their numbers,
  since engines write figures differently. 442 were thrown out because the reference
  repeats there too, 44 because another engine does (on 8 December: 643 and 41).
- **The speech detector was too strict for blackouts.** Qwen3 wrote 17 words where
  Parakeet wrote 324 on DCB_se1_ag2_f_02_1 at 37:34, but Silero heard speech in only
  39% of that noisy, laughing stretch. The reference and another engine already show
  somebody spoke, so the detector is only a guard now (25%).
- **"(eVTOL)" is an acronym, not a tag.** Round brackets count only for a sound
  ("(laughs)", "(Laughter)").

What still looked doubtful in the 155 of 25 October: a few short loops may be speech
written more times than said ("boop" x12 against the reference's 5, "whew" x10), and
Qwen3's "in the interests of patient health and safety" x5 on 21A240 may be a lawyer
quoting. On 8 December the "boop" and "whew" loops are no longer found; the 21A240 one
is. Nothing here has been heard.

## What it misses

- A blackout under 30 seconds (the skips search covers 5+ words from one speaker).
- Speech written in the wrong place (the "timed elsewhere" stretches, 43 on 8 December): the words
  are there, so the text is fine, but a clip cut by its times would play the wrong audio.
- A loop shorter than the thresholds, and a loop where another engine loops too.
- Artifacts in the Latin alphabet: accented Vietnamese place names are correct and are
  not flagged, but neither would be made-up accented words.
- Stock subtitle lines are matched only from a short list.
