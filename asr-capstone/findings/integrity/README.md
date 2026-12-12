# Integrity check: the engine's error, or our pipeline's? (started 16 November 2026)

Noah (15 Nov): "if our Whisper ASR work was so flawed, how do we know none of the other ASR
work is flawed?" Both pipeline faults found so far were in our code around the engines
(Whisper's window stepping with word timestamps on; Parakeet's re-read of its silences), and
only those two engines' skips were ever re-decoded. This check covers every engine and every
kind of error. Tool: `tools/integrity_check.py` (method in its docstring).

## Method

- **Sample:** 50 random cases per engine and data set from `findings/judge/full-v1.csv` (the
  cases the judges and the site use), fixed seed; `chance` in `sample.csv` is each case's
  chance of being drawn, `join_seconds` its distance from one of the engine's piece joins.
- **Decode:** each case's audio cut fresh from the source file twice (30 s either side; 45 s
  before and 15 s after), through the engine's own transcribe() with the line-up run's
  settings: none of our piece cutting, joining or re-reading.
- **Verdict:** in the new text, the engine's neighbouring words with its version in the
  middle against the same neighbours with the record's version. "same" = the engine's own
  error; "gone" = it depended on our pipeline or on the long recording's context; "unclear".

## Status (counted 8 Dec 2026 from `sample.csv` and `verdicts.csv`)

| Engine | Sampled | Decoded | Where |
|---|---|---|---|
| Nemotron | 200 (50 per data set) | done 16 Nov (below) | RunPod, $0.59 |
| Qwen3 | 200 | done 16 Nov | this laptop |
| Whisper (W1 run), Parakeet (guarded run) | 200 each | done 17 Nov, after their re-runs were in the line-up and the cases rebuilt | this laptop |
| Granite (EdAcc) | 50 | done 17 Nov ("Granite", at the end) | this laptop |

850 cases in all. Until 8 Dec this table still said Qwen3, Whisper and Parakeet were waiting;
their results had not been written up here. They are in the next section.

**Self-test of the verdict on saved transcripts** (`selftest.csv`, no decoding): the
engine's own transcript of the clip comes out "same" on 396 of 400 cases; an engine the table
says got it right comes out "gone" on 302 of 341 (6 "same", 33 "unclear"). The few misreads
were messy case rows (the engine lined up against another stretch, or a garbled record such
as "in-varies"), not the comparison.

## Every engine's results (verdicts as of 17 Nov, counted 8 Dec 2026)

`verdicts.csv`, the 850 cases, not weighted by `chance`. "Engine's own" is both clips
"same", or one "same" and the other unclear; "gone" likewise; the rest is mixed or unclear.

| Engine | Cases | Engine's own | Gone | Mixed or unclear |
|---|---|---|---|---|
| Whisper | 200 | 123 (62%) | 37 (19%) | 40 |
| Qwen3 | 200 | 114 (57%) | 54 (27%) | 32 |
| Parakeet | 200 | 84 (42%) | 71 (36%) | 45 |
| Nemotron | 200 | 59 (30%) | 90 (45%) | 51 |
| Granite (EdAcc) | 50 | 23 | 13 | 14 |

- **Whisper's errors are the most its own:** given only the clip, it writes the same thing in
  six of ten cases. It has no joins of ours, so none of its cases is near one.
- **Parakeet and Nemotron lose the most errors on a clip.** Parakeet's "gone, both clips" is
  17 to 19 of 50 on the Supreme Court, EdAcc and Earnings-22, 11 on CORAAL.
- **Near a join** (`near_join`) makes no clear difference on these small numbers: Qwen3 12 of
  22 cases near a join are its own against 102 of 178 away from one; Parakeet 8 of 23
  against 76 of 177.
- **"Gone" is not shown to be our bug for Qwen3, Whisper, Parakeet or Granite.** For
  Nemotron the context check below found that most "gone" cases come from the length of the
  input, not from our joining. That check (`tools/integrity_context.py`) was run only for
  Nemotron.

## Nemotron results (16 Nov)

Run on RunPod Secure Cloud, 400 clips, 17 minutes, **$0.59** (balance about $5.60). Same
prompt as the line-up runs; the only difference is 60-second clips instead of pieces of up to
3,300 s.

| verdict (both clips) | Supreme Court | EdAcc | CORAAL | Earnings-22 | all |
|---|---|---|---|---|---|
| engine's own error, both clips | 11 | 11 | 15 | 15 | 52 |
| engine's, one clip (other unclear) | 4 | 2 | 4 | 3 | 13 |
| gone, both clips | 19 | 20 | 17 | 21 | 77 |
| gone, one clip | 3 | 3 | 2 | 2 | 10 |
| mixed / unclear | 13 | 14 | 12 | 9 | 48 |

This table is the first report, 16 Nov. `verdicts.csv` as it is now comes from the report run
again on 17 Nov. The decoded text is the same, but `report` works each verdict out again
from the current case list and line-up, which had changed in between (the 16 Nov switch,
numbers read whole). 11 of these 200 verdicts changed, 9 on Earnings-22 and 2 on the Supreme
Court; all four data sets together the file now gives 44 / 15 / 79 / 11 / 51 for the five
rows. The reading below is unchanged.

**"Gone" here mostly does not mean our bug.** `tools/integrity_context.py` scores the line-up
transcript and the clip's transcript against the same stretch of record in each clip, away
from the sampled error (lined up by text, so no transcript's word times decide what counts):
error rates are close (median per window: Supreme Court 7% line-up vs 5% clip, EdAcc 15 vs
13, Earnings-22 14 vs 12, CORAAL 14 vs 19, clips worse). On a short clip Nemotron gets some
spots right it got wrong on the long piece and makes new mistakes elsewhere; the two clips
agree with each other on 84% of the cases where both are decisive, so it is the length of
input, not chance. A Nemotron error on a card is what Nemotron wrote given the whole
recording; about half of them it would not make on a one-minute clip.

**Broken stretches are our problem.** In 13 of the 100 Supreme Court windows the line-up
transcript has collapsed: words piled into a few seconds (25-332: ~1,700 words stamped into
50 s), speech dropped (25-332 at 41 min: 25 words in 50 s), or stretches that do not match
the record at all, while the clip of the same audio comes out at 2-8% errors.
`tools/nemotron_fallback.py` swapped in the 280 s run only when a whole piece lost many words
or hit the token limit, so a piece with about the right number of words could hide a broken
stretch (16-980: 22% more words than the 280 s run; 20-1143, 21-439: 20% fewer).

`tools/broken_stretches.py` sweeps every recording, one minute at a time: a minute is broken
for an engine when its error rate is over 50% while another engine is under 25%
(`broken-stretches.csv`, 498 minutes):

| data set | engine | broken minutes | recordings | error rate | without them | share of its errors |
|---|---|---|---|---|---|---|
| Supreme Court | Nemotron | 110 of 18,686 | 53 | 6.63% | 5.74% | 14% |
| Supreme Court | Qwen3 / Whisper / Parakeet | 4 / 1 / 0 | | 4.35 / 5.85 / 5.65% | unchanged | under 1% |
| EdAcc | Granite | 25 of 2,101 | 15 | 17.9% | 17.2% | 5% |
| Earnings-22 | Qwen3 | 126 of 7,174 | 11 | 11.0% | 10.2% | 9% |
| Earnings-22 | Nemotron / Parakeet / Whisper | 68 / 67 / 42 | 25 / 11 / 6 | | | 4 / 3 / 2% |
| CORAAL | every engine | 2-21 | | | | under 2% |

(Rates here are this tool's count, by minute, with the study's normalisation; they can differ
a little from the site's. This is the 16 Nov sweep. `broken-stretches.csv` was written again
on 8 Dec with the fixed minute count, on the runs as they were before that day's repair:
411 minutes, Nemotron 150 (Supreme Court 69, Earnings-22 70, CORAAL 6, EdAcc 5), Qwen3 130,
Parakeet 66, Whisper 58, Granite 6, Canary 1.) Judged error cases inside a broken minute: Supreme Court Nemotron
78 of 1,008; Earnings-22 Nemotron 45, Qwen3 24, Parakeet 13; CORAAL Nemotron 23, Whisper 21;
EdAcc Granite 12. The Earnings-22 minutes are not looked at yet: there a gap in the record
(speech the transcript leaves out) would look the same.

## Already known (no new work)

- **Qwen3 against Qwen's own official settings** (`../qwen3-official-check.csv`, 12
  recordings): our word totals within about 2%, a little higher on 11 of 12, so our set-up
  does not drop words in bulk (`../audit/best-practice.md`).
- **Nemotron against NVIDIA's published figures** (`../nemotron/README.md`): the gap is
  mostly number form ("six oh two"; NVIDIA scores with number-equivalent normalisation) and
  our 280 s pieces, which the whole-recording runs fixed.

## Broken Nemotron stretches transcribed again on their own (16 Nov)

Noah: "do the Run Pod work with the API now." `tools/broken_stretches.py redo-jobs` cut each
broken stretch (neighbouring broken minutes joined, 15 s either side; 136 stretches, 4.4 h)
and RunPod transcribed them with the line-up's prompt, as one or a few 280 s pieces. A first
card sat on a slow network for 33 minutes installing software and was stopped ($1.38 for
nothing); the second ran with `--setup-minutes 25 --max-spend 2.0` ($1.24). Balance about
$2.78. Scored inside the broken minutes only (`redo-score`, `broken-redo-nemotron.csv`):

| data set | minutes | record words | line-up Nemotron | on its own | best other engine |
|---|---|---|---|---|---|
| Supreme Court | 109 | 19,459 | 78.5% | 13.4% | 4.0% |
| CORAAL | 19 | 3,352 | 77.6% | 17.7% | 9.0% |
| Earnings-22 | 66 | 6,444 | 78.3% | 43.4% | 19.1% |
| EdAcc | 2 | 219 | 87.2% | 71.2% | 14.2% |

The breakdowns came from giving Nemotron long input: on its own the same audio comes out at a
sixth of the error. It is still worse than the best other engine there ("best" is the lowest
of the others in each minute, which flatters them, and these minutes were picked because
Nemotron did badly in them). Earnings-22's minutes stay high and are not looked at yet.

## Spliced into the line-up runs (16 Nov)

Noah: "Do your suggestion." `tools/nemotron_splice.py` writes `<run>-spliced` copies of the
Supreme Court and CORAAL Nemotron runs with each broken stretch replaced by its own-clip
transcript; the originals are untouched. What comes out is every old word the line-up's
alignment ties to the broken minutes, word by word (cutting by the old words' own times
missed 16-980's ~2,900 extra words, stamped in minute 45 but sitting beside minute 49 in
the text; taking whole aligned runs pulled good text out of 15-1485). Words go back into
the pieces they came from, so the loader's clean-up of piece overlaps is unchanged.
Log: `splice-log.csv`. Rescored with `tools/rescore_runs.py`:

| standard rule | before | after | recordings better / worse |
|---|---|---|---|
| Supreme Court | 7.10% | 6.58% | 53 / 0 |
| CORAAL | 11.94% | 11.83% | 6 / 2 (by 0.15 and 0.38) |

On the Supreme Court Nemotron stays last (Qwen3 4.77%, Whisper with its fix 5.93%, Parakeet
6.07% before its guarded re-read). The line-up switches to these runs at the rebuild.

(That was 16 Nov. It no longer holds: after the other engines' re-runs, numbers read whole,
the two-pass scoring and the 8 Dec repair below, Nemotron is second on the Supreme Court on
the benchmark rule the site uses: Qwen3 4.12%, Nemotron 4.87%, Parakeet 5.47%, Whisper 5.52%,
pooled, `../recordings.csv`, counted 8 Dec 2026. It was already second, at 5.14%, before the
repair.)

## "Not synched": holes in an engine's transcript, and a gap in the splice (8 Dec)

**Why.** Noah could not rate 4 of his 100 held-out severity sentences (30, 35, 87, 93): "looks
like a bug, not synched". In three, the engine's words either side of the sentence share
nothing with the record's. Noah: "if there's no overlap ... it's possible that there's a desynch
in what's being compared. Please do a deep investigation with sub agents." Three Claude
subagents, CPU only, nothing in the repository changed; their scripts, outputs and full
reports' data are in `D:/scotus-corpus/experiments/desync-2026-12-08/` (A: the four cases;
B: a per-sentence score; C: broken regions per recording). Not yet a tool in `tools/`.

**No bug in how sentences are matched to engine words** (A, verified): `severity.extras()`
recomputed on the cached line-ups gives the same w0/w1/e0/e1 as the sentence tables on all
224,916 Earnings-22 and 1,196,032 CORAAL rows, and away from errors the words either side
match equally well at the start and the end of a recording (no drift).

**What it is instead: the engine has a hole, and the aligner fills it with stray words.**
- t02071 (Earnings-22 4430051, Nemotron): its 280 s piece from 3264 s looped ("fourthly,
  fifthly, sixthly") and stopped; nothing real from about 3330 to 3540 s. The other three
  engines have the sentence at 3363 s.
- t02302 (4463693, Nemotron): the 280 s piece from 544 s stopped at "Please go ahead with your
  question. Thank you." (731 s); the next words are at 837 s. About 105 s missing.
- t03035 (4481552, Whisper W1): one 30 s window (3007-3037 s) decoded to a single short
  sentence; nothing from 3010 to 3037 s. Not the window-edge skip W1 was made to fix.
- t02740 (CORAAL DCA, Parakeet): not a hole. All four engines heard about the same thing
  ("I thought you said ... kids do") and differ from the record over 2 s of overlapping talk.
- jiwer's alignment counts only the cost, so when a long stretch of the record faces a few
  engine words, it pairs them with whichever record words come first and grabs one-word
  matches ("the", "your") as anchors. The sentence then shows words from tens of seconds
  away, from opposite sides of the hole. The engine really did leave the sentence out; only
  the context shown around it is misleading.

**How much** (B). A sentence pair is flagged when the content words within 15 words either side
overlap by 40% or less *and* the engine's own word times are over 2 s from where the other
engines put the sentence. It flags exactly Noah's three, none of the other 96 of his 100 and
none of the 100 controls. 13 of the 3,008 judged sentences (weighted 0.14%); 1,152 of 987,291
sentence pairs with an error (0.12%); 96 of 1.27 million "same" pairs, mostly one-word
sentences. Most: Nemotron on Earnings-22 (238, 0.74% of its error pairs) and the Supreme Court
(163), Whisper on CORAAL (448, 0.33%). In runs, 88% involve one engine only. The 13 are rated
far more serious than the rest (weighted share at level 3+: Sonnet 48% against 1.9%; Qwen 48%
against 3.1%), so leaving them out moves Sonnet's 2.0% serious share to 1.9%.

**Broken regions** (C: stretches where under 20% of a 30-column window are runs of 2+ matched
words). 1,731 regions, 63,779 record words: Nemotron 0.61% of the Supreme Court's record words
and 0.85% of Earnings-22's, Whisper 0.81% of CORAAL's, everything else 0.3% or less. 1,008 are
one engine's (mostly drops: Nemotron 30k words, Whisper 12k); 439 are shared by most engines,
mostly speech the record leaves out: on four Earnings-22 calls (4430051, 4463693, 4481766,
4481967) Korean interpretation the record omits (13-27% of Qwen3's words there are Hangul), and
4453076, where every engine is near 62% error. No reordering found.

**A gap in the 16 Nov splice (verified).** `broken_stretches.py window_errors()` puts a whole
non-equal stretch's error count on the minute of its first record word, so a drop several
minutes long shows as one broken minute and only that minute was transcribed again. 21-439:
the splice covered 2280-2340 s; the spliced run still has no Nemotron word from 2336 to 3005 s,
where the other engines have about 1,900 each. 53 such regions on the Supreme Court hold 12,480
of Nemotron's 20,036 region words there; 10 more on CORAAL. And Earnings-22's and EdAcc's
Nemotron runs were never spliced (`lineup.py` `OTHER_RUNS`), by the 16 Nov reasoning that a
gap in Rev's record would look the same. Region C's check (other engines have the speech)
now separates the two. Total word error rate does not depend on which words get paired, but
it does count these holes: Nemotron's Supreme Court and Earnings-22 rates are a little too
high by the project's own rule of repairing its long-input breakdowns. Noah chose the same
day to fix it and run it again (next section).

## The splice gap fixed, and Nemotron run again on RunPod (8 Dec)

Noah: "Fix and re run, choice one. Also, note somewhere the issue and how we had to correct
it. Fix the code so that if we used nemotron with Run Pod again in the future, this wouldn't
recurr."

**The issue, in one paragraph.** Nemotron is run on rented cards in 55-minute pieces. Where a
piece breaks down, its words come from a 280 s run (`nemotron_fallback.py`), and where that
breaks down too, the minutes are found by comparing engines (`broken_stretches.py`) and
transcribed again on their own. On 16 Nov the minute count booked a whole run of missing
words on its first minute, so for a hole ten minutes long only the first minute was redone,
and the other nine stayed empty. Earnings-22 and EdAcc were never spliced at all. Nothing
warned that a hole was left.

**What was changed in the code** (each with a test in `pipeline/tests/`):
- `broken_stretches.window_errors` spreads a stretch's errors over every minute it covers
  (`test_broken_stretches.py`; the old code fails two of its three tests).
- `broken_stretches.py redo-jobs` works in passes. Each pass writes a new folder
  (`run-broken-nemotron-2`, `-3`, ...), skips minutes an earlier pass already redid, records
  each stretch's broken minutes in `clip-bounds.json`, and sets the RunPod run to 120 s pieces
  (`remote-run.json`), short enough that a piece cannot drift for minutes. The 16 Nov
  `clip-bounds.json` files were filled in with their broken minutes from the 16 Nov table
  (backups `clip-bounds.before-2026-12-08.json`).
- `nemotron_splice.py` starts from the run `lineup.py` uses, puts in only stretches the
  transcript does not list yet, and works on all four data sets. Three guards came out of
  running it:
  - A stretch goes in only if its second transcript scored fewer errors in the broken minutes
    than the old one (`redo-score`). The whole-recording alignment can call a minute broken
    when Nemotron repeated a passage and the record's words were tied to the copy; in those
    minutes the old words were right. EDACC-C59 at 120 s is the clearest case: the 16 Nov
    redo drifted into Chinese and kept no word in the minute.
  - A stretch where the old transcript kept no word at all is placed by the alignment, not by
    the old words' times, which a hole scrambles (Earnings-22 4430051 stopped the splice:
    a word timed at 120.6 s belonged, by the alignment, to the first minute).
  - A data set that fails half way leaves no half-written run folder.
- `nemotron_fallback.py` now counts, after combining, each minute's Nemotron words against the
  median of the other engines and writes `holes.csv` with a warning (`--holes RUN` checks an
  existing run). On the four fallback runs it flagged 245 minutes, 208 of which the
  engine-comparison search also found; it misses minutes with the right number of wrong words,
  so it is an early warning and the search stays the final check.
- `broken_stretches.py`'s docstring gives the whole repair in seven steps, so a future RunPod
  run of Nemotron follows them in order.

**The run.** The new search found 150 broken Nemotron minutes. 57 sat inside 16 Nov stretches
(Earnings-22 42 and EdAcc 2 redone then but never spliced; Supreme Court 10 and CORAAL 3 left
over inside stretches already spliced) and were not redone. The other 93 made 49 stretches
(1.9 h of audio), transcribed on RunPod Secure Cloud in 120 s pieces with the verbatim prompt:
about $0.91, balance $17.43 to $16.52, no pod left. In the broken minutes Nemotron's error rate
went from 88% to 5.7% on the Supreme Court (best other engine 4.0%), 72% to 28% on CORAAL, 46%
to 8% on EdAcc and 60% to 35% on Earnings-22, where much of what is left is the Korean
interpretation the record omits (`broken-redo-nemotron-2.csv`).

**Spliced** (`splice-log-nemotron-2026-12-08.csv`): 78 stretches into 46 recordings (Supreme
Court 19, CORAAL 2, Earnings-22 23, EdAcc 2): 4,953 old words out, 18,144 in. 24 held back
because the redo was no better (22) or never scored (2). 21-439 now has 1,912 Nemotron words
from 2340 to 3000 s, where it had none. The runs: `run-scotus250-…-spliced-2`,
`run-coraal-…-spliced-2`, `run-earnings22-…-spliced`, `run-edacc-…-spliced` (`…` is
`nemotron-3300s-fallback`), now in `lineup.py`.

**Before and after**, the whole data set, both scored with today's code, standard normalizer
(the old runs' stored tables were older than today's scoring, so the old transcripts of the
spliced recordings were scored again for this):

| Data set | Recordings changed | Before | After |
|---|---|---|---|
| Supreme Court | 19 | 5.59% | 5.32% |
| Earnings-22 | 23 | 11.22% | 10.93% |
| CORAAL | 2 | 11.77% | 11.76% |
| EdAcc | 2 | 13.01% | 12.95% |

**Left as they are.** Two 16 Nov Supreme Court stretches went in although their redo was no
better (17-43 at 540 s: 0 errors became 34; 24-1234 at 4440 s: 8 became 60); taking them out is
a separate change. The Korean interpretation on four Earnings-22 calls, and the 120 Qwen3 and
63 Parakeet broken minutes there (probably the same interpretation; not checked minute by
minute), look like a gap in the record rather than the engines' fault, and are not acted on.

**A blind spot found by the rebuild (8 Dec, evening).** The first rebuild stopped at the site
step: the sentence about Earnings-22 says "most of them" depend on piece length, and the count
had fallen from 54 to 0. Nothing had been fixed. `piece_map.py` and `audit_skips.py` recognised
a Nemotron fallback run only by a folder name ending in `-3300s-fallback`, and a spliced copy
ends in `-spliced` or `-spliced-2`. For such a run the audit skipped its check of the raw
replies at both piece lengths, and `piece_map.joins` gave only the 3,300 s seams: no run joins,
no 280 s seams inside a fallback piece, and no ends of spliced stretches. The Supreme Court and
CORAAL runs have been spliced copies since 16 Nov, so their audit has been blind since then,
including when `DELETIONS_HELD` was set on 17 Nov. Fixed: `piece_map.fallback_name()` sees
through the suffix, `piece_map.spliced()` adds each spliced stretch's two ends as joins (from
the splice logs; a run spliced n times takes the first n logs naming its data set), a skip
inside a spliced stretch is marked "run again" and not compared with either reply, and
`rebuild.py` now lists `piece_map.py` for the steps that use it (it had not noticed the change).
Test: `pipeline/tests/test_piece_map.py`. The audit on the same skip list, before the rebuild
from the skip search:

| Nemotron's left-out stretches | Check skipped | Fixed |
|---|---|---|
| Supreme Court: depends on piece length / lost joining pieces / no sign | 0 / 0 / 100 of 107 | 73 / 10 / 20 |
| Earnings-22: depends on piece length / no sign | 0 / 80 of 105 | 45 / 29 |
| CORAAL: depends on piece length / no sign | 0 / 48 of 48 | 12 / 36 |

So most of Nemotron's left-out stretches on the Supreme Court, which the site shows as rates,
are words Nemotron wrote at the other piece length. Under the 14 Nov rule (a result even partly
caused by our pipeline is held back) that is a case for adding it to `DELETIONS_HELD`; Noah
decides (WHERE-I-LEFT-OFF.md, open work).

## Granite: repetition loops, read again and spliced (17 Nov)

**Why.** Noah: Granite's errors "are unlike the others... warrants an investigation" (17 Nov;
Granite was unchecked by default on the whole-recording pages meanwhile).

**What it was.** Granite's EdAcc run reads 60 s pieces. When a piece comes back as a loop
(compression ratio over 4, 250+ words a minute, or a short phrase 30 times) it is decoded
again at temperatures 0.2 to 1.0, and if all six loop the least repetitive is kept and logged
as untrustworthy (`decode_with_fallback`, `scotus_asr/asr/base.py`). **In 26 pieces all six
looped**, and they are its broken minutes almost one for one: 25 minutes on EdAcc, where every
other engine has 1 to 3 (`broken-stretches.csv`). Examples: "Frog." about 200 times (said four
times), "I guess it's unchained." about 20 times, "Inver" 41 times; where the least repetitive
attempt was a short one, speech was dropped instead (EDACC-C60, 60-180 s: 35 words, Qwen3 137).
Canary, through the same code, had none. `granite_engine.py` already noted Granite loops past
60-80 s; 60 s was picked on Supreme Court audio, and EdAcc's casual, overlapping talk tips it.

**Its ordinary errors are its own.** 50 sampled Granite cases decoded again on their own clips
(`integrity_check.py`): 23 came back (engine's own), 13 went away, 14 mixed or unclear; Qwen3 on
EdAcc 23 / 18 / 9, Whisper 36 / 3 / 11. Being near a piece join made no difference.

**The fix, as for Nemotron.** `broken_stretches.py redo-jobs Granite` cut the 25 minutes into 20
stretches (15 s run-up each side, 0.57 h); `redo-local Granite` read them with the run's own
settings but 30 s pieces (`D:/scotus-corpus/experiments/integrity/run-broken-granite`): 1 piece
still looped (EDACC-C62 at 420 s, the "Frog" passage; kept, it is Granite's), against 26.
In the broken minutes Granite's errors go from 1.05 to 0.38 a record word (best other engine
0.22; `broken-redo-granite.csv`). `nemotron_splice.py Granite edacc` wrote
`run-edacc-granite-joined-spliced` (log `splice-log-granite.csv`: 2,647 words out, 2,298 in).
For Granite a word comes out only if the alignment ties it to the stretch **and** its own time is
within 5 s of it: where Granite dropped speech the alignment pairs the record with Granite words
from minutes later (C60: words at 397-411 s for the stretch 300-360 s). Word-time order checked:
24 backward jumps of over 2 s before and after, none added. Rescored: about 18.0% to 17.4%
(standard rule; substitutions 5.4 to 5.1, deletions 10.8 to 10.7, insertions 1.8 to 1.7).
Granite stays last on EdAcc; its high deletion rate is its own.
