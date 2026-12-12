# Audit: is each error the engine's, or ours?

Written 12 November 2026. The site shows example "cards", each blaming one engine for one
error. Noah doubted that the engines left out as much speech as some cards implied, and
suspected our own handling of long recordings: how the audio is cut into pieces, sent to
each engine, joined again and timed. The doubt was right. This folder holds what was
checked, what was found and what was changed.

Brought up to date on 8 December 2026: points 2 to 6 say which numbers are from 12 November,
and give the files' counts of 8 December beside them where the files have been written again.

## What was found

**1. Two engines' word times were wrong, and both were our handling.** Nemotron's own times
drift on 55-minute pieces, and the forced aligner that times Qwen3, Granite and Canary
fails late in a 280-second piece. Both are repaired. See `../word-times/README.md`.

**2. Most left-out speech came back when the minute was decoded alone (12 Nov, on the runs
of then).** The skip search (`../failures/skips/`) finds stretches the reference has and an
engine does not: 1,267 on 12 Nov, 814 counted on 8 Dec 2026 (point 4). For 768 of the
12 Nov stretches on the engines that run on this laptop, `tools/probe_skips.py` cut two
fresh 60-second clips around the spot from the source audio and decoded each alone
(`probe.csv`). How much of the missing text the engine then wrote, taking the better clip:

| Engine | Over 85% (written) | 60 to 85% | 40 to 60% | Under 40% (left out again) | Probed |
|---|---|---|---|---|---|
| Parakeet | 236 | 68 | 35 | 54 | 393 |
| Whisper | 173 | 50 | 36 | 31 | 290 |
| Qwen3 | 21 | 11 | 6 | 17 | 55 |
| Granite | 12 | 3 | 4 | 1 | 20 |
| Canary | 5 | 2 | 1 | 2 | 10 |
| All | 447 (58%) | 134 | 82 | 105 (14%) | 768 |

So for more than half of these stretches the engine could hear the words. It left them out
only in the long-recording pass. Only about one in seven was left out again. This does not
make the omission unreal: the long pass is how each engine is meant to be used on long
audio, and the words are missing from the transcript a user would get. But a card must say
which kind it is, and only the last column can be shown as the engine failing on that audio.

Two cautions. `probe.csv`'s `recovered` column counts a clip only when it has about 85% of
the words, so "neither" there includes many near-misses; use `share_a` and `share_b`. And
Nemotron is not in the table: it runs on a rented card, and its 319 stretches of 12 Nov were
checked from saved text instead (next point).

**What came of it (14-17 Nov).** For Whisper and Parakeet, "the long pass" turned out to be
partly ours. The implementation check (`../failures/skips/implementation-check-2026-11-14.md`)
traced most of their carded skips to two of our decoding choices: Whisper run with word
timestamps on, which moves where each 30 s window starts and can step past speech; and
Parakeet's stall re-read, which skipped blanks under 4 s and started with no lead-in. Both
were run again with fixes (Whisper W1 with word timestamps off; Parakeet's guarded re-read),
in the line-up since 16 Nov (`../failures/skips/README.md`). The probe has not been run on
the new runs: only 37 of the 814 stretches of 8 Dec have a probe row at the same times.

**3. Nemotron's omissions often depend on the piece length.** `audit_skips.py` compares
Nemotron's saved replies at 3,300 s and at 280 s. On 12 Nov, of its 319 stretches, 180 were
written at one length and not the other, 101 of them on the Supreme Court set. Counted
8 Dec 2026, after the splices and the fixed audit: of 265, 132 (Supreme Court 73 of 107,
Earnings-22 45 of 105, CORAAL 12 of 48, EdAcc 2 of 5), and 15 more were in a raw reply but
lost when the pieces were joined. From 16 Nov to 8 Dec this check was skipped for the
Supreme Court and CORAAL, whose runs were spliced copies the audit did not recognise
(`../integrity/README.md`, "A blind spot found by the rebuild").

**4. Signs of our handling in the rest** (`skips.csv`, one row per stretch, `verdict`;
counted 8 Dec 2026, beside the first audit of 12 Nov):

| Verdict | 12 Nov | 8 Dec |
|---|---|---|
| no sign of our handling | 937 | 571 |
| depends on piece length (Nemotron) | 180 | 132 |
| near a join | 103 | 63 |
| went quiet (Nemotron) | 19 | 12 |
| ours: written elsewhere in the engine's text | 16 | 13 |
| ours: lost joining pieces (Nemotron) | 9 | 15 |
| piece stopped early (Nemotron on 8 Dec) | 3 | 8 |
| All | 1,267 | 814 |

The 814 by engine: Nemotron 265, Whisper 261, Parakeet 162, Qwen3 88, Granite 29, Canary 9.
Parakeet's and Whisper's fell most (471 and 347 rows in `probe.csv`, 12 Nov), after the
fixes in point 2; Nemotron's fell from 319 to 265.

"No sign" is weaker than it sounds: on 12 Nov, 378 of the 690 probed stretches with that
verdict were written in full in at least one clip when decoded alone. The 571 of 8 Dec are
mostly not probed (29 have a probe row).

**5. Canary and Granite lost words where their pieces join (fixed 13 Nov; see below).** `tools/check_join_errors.py`
counts each engine's errors by distance from its nearest join (`join-errors.csv`). Whisper
has no joins of ours, so it is measured at Parakeet's joins as a control. Extra errors within
4 s of a join, over the engine's rate further away, in points of word error rate:

| Data set | Engine | Extra words left out | Extra words added | Points |
|---|---|---|---|---|
| EdAcc | Canary (a join every 32 s) | 1,491 | 0 | 0.48 |
| EdAcc | Granite (every 52 s) | 1,243 | 53 | 0.42 |
| EdAcc | Qwen3 | 117 | 318 | 0.14 |
| EdAcc | Parakeet | 74 | 5 | 0.03 |
| EdAcc | Whisper (control) | 69 | 0 | 0.02 |
| Supreme Court | Qwen3 | 370 | 1,407 | 0.05 |
| Supreme Court | Parakeet | 609 | 83 | 0.02 |
| Supreme Court | Whisper (control) | 471 | 18 | 0.02 |
| CORAAL | Qwen3 | 672 | 901 | 0.10 |
| CORAAL | Whisper (control) | 818 | 7 | 0.05 |
| Earnings-22 | Qwen3 | 339 | 759 | 0.11 |
| Earnings-22 | Whisper (control) | 234 | 38 | 0.03 |

Parakeet's joins cost nothing measurable. Qwen3's cost about a tenth of a point, mostly
repeated words left in the overlap. Nemotron's rows are in the file; its joins are where a
3,300 s piece meets text from the 280 s run, and they are the piece-length problem of point 3.

**Fixed, and smaller than the table says (13 November 2026).** Canary and Granite now join
pieces by matching the overlapping words, as NVIDIA's NeMo does (`asr/stitch.py`; 99% of
Canary's joins and 96% of Granite's were decided by a run of matching words, typically 13).
Both EdAcc runs were decoded again (`run-edacc-{canary,granite}-joined`). The real gain:
Canary 15.68% → 15.46% on the benchmark rule the site uses (`findings/edacc/benchmark.csv`;
better on 69 of 76 conversations); Granite 16.16% → 16.00% on the 55 conversations where
neither run kept a looping piece (from the runs' own score files, which count a little
differently; 15.83% → 15.62% for Canary on that count). So the old join cost about 0.2
points, not the 0.42-0.48 above.

The table overstated it because a deletion's gap covers a stretch of time, and any point in
time, join or not, catches more deletions than words do; Canary has a join every 32 s, so a
long deletion almost always covers one. `check_join_errors.py` now counts again at placebo
joins (each real one moved by half the usual gap, where nothing is stitched), and only the
difference is the join's doing. Within 0.5 s, deletions per 100 reference words, real against
placebo: Canary 15.99 / 16.05, Granite 21.31 / 21.75, so no loss is left at their joins.
Nemotron is the exception (EdAcc 20.05 / 5.79, Earnings-22 49.52 / 28.28, Supreme Court
57.51 / 48.12): few words fall that close to its rare joins, but it fits point 3. The table
above is the 12 November method and is kept for the record.

`join-errors.csv` as it is now was written on 17 Nov, on the switched line-up: Canary
15.64 / 15.80 and Granite 20.76 / 21.16, so still no loss at their joins; Nemotron EdAcc
19.63 / 5.43, Earnings-22 50.36 / 41.54, Supreme Court 71.21 / 80.51. The Supreme Court and
CORAAL Nemotron rows there were counted at the 3,300 s seams only, because of the blind spot
in `piece_map.py` (point 3), so they say nothing about its run joins. `check_join_errors.py`
is not a step of `rebuild.py` and has not been run since the 8 Dec fix.

Granite's EdAcc rate went up overall (17.71% → 17.87% on the benchmark rule) for another reason: on 26 pieces every
attempt looped ("I guess it's unchained" over and over). Since the retry fix of 12 November
(`asr/base.py`) an empty attempt cannot win, so the least repetitive loop is kept; before,
9 such pieces came out empty and were read again in halves (`redecode_chunks.py`). The loops
are counted as Granite's own errors, as 21 of its 30 were in the old run.

**6. Smaller checks that came back clean (12 Nov, on the runs of then; these files have not
been written again).** Output cut off at a token limit: one Qwen3 piece
in 8,669, a known loop; none for Granite or Canary. A piece coming back empty and being
accepted: never happened in any run (the code path is fixed anyway, `asr/base.py`). Pieces
that stop early (`thin-pieces.csv`): Qwen3's 405 were squeezed word times, 3 remain.
Repeated words left at joins after the clean-up (`seam-repeats.csv`): Qwen3 at 36 of 3,976
Supreme Court joins, Whisper 50 at plain five-minute marks.

**7. Best practice** for each engine's long-audio method against our code:
`best-practice.md`.

## The card fact-check

`tools/card_evidence.py` writes, for every card the site would show with all holds off,
the title, caption, judges' answers, the reference and every engine's words for 20 s either
side with each engine's joins marked, and the audit and probe rows. Four Claude sub-agents
(AI), one per data set, read all of it and gave each card a verdict. Nobody listened to
audio. `cards.csv` had the 192 rows; `cards-auto.csv` has the flags a script could set.
Later rounds were merged into `cards.csv`: counted 8 Dec 2026 it has 323 rows, the 192
below, the 67 of 18 November and 64 from later rounds up to 22 November (58 of them also in
`cards-*-new2.csv` and `cards-new3.csv` to `cards-new5.csv`; six, coraal-p05, coraal-q01 to
q03, edacc-q01 and q02, only in `cards.csv`); `keep` is yes 95, fix 114, no 114.

| Data set | Cards | Shown as they were | Shown with a corrected caption | Not shown |
|---|---|---|---|---|
| Supreme Court | 47 | 30 | 3 | 14 |
| EdAcc | 44 | 27 | 2 | 15 |
| CORAAL | 60 | 32 | 10 | 18 |
| Earnings-22 | 41 | 15 | 6 | 20 |
| All | 192 | 104 | 21 | 67 |

By verdict: the engine's own error 123; our implementation 45; the reference is doubtful
14; cannot tell from text 10. Three more were held because the card's title, which is made
from the kind of error, would be wrong.

What failed, by kind:

- **Left-out speech.** No CORAAL card and few others could stand as written. Most were
  written when decoded alone, or depended on Nemotron's piece length. The ones kept say so
  in the caption.
- **Words lost exactly at a join**: Canary's "not" and Granite's "don't remember" on EdAcc,
  Parakeet's "Yes, sir." on the Supreme Court set.
- **The words were there**, a few seconds away in the engine's text (CORAAL, Qwen3), or the
  "invented" words were in the reference and the other engines.
- **The reference looks wrong**: all four engines wrote "can't apply" against it; all four
  wrote "3 billion" against its "million"; all six wrote "two" against its "three".
- **Captions that claimed too much**: the wrong Justice (Ginsburg, not Sotomayor), "11
  seconds" of speech that lasts 1.2 s, "decoding alone did not bring it back" when it did.
- **"Invented" text that was probably real speech** in another language or a faint second
  voice.

`tools/build_site.py` now shows a card only when `cards.csv` says `keep` is `yes`, or `fix`
with a caption to use. A card with no row is not shown.

### The cards the weight order brings up (18 November 2026)

Cards are now ranked first by the judge's weight score (how much rides on what was said:
`findings/judge/README.md`, prompt 0.7). That brought 67 cards with no verdict into the top
12 of their sections (Earnings-22 has no cards). `tools/card_evidence.py --new` wrote their
evidence (ids `<data set>-n01`...) and three Claude sub-agents checked them the same way,
text only (`cards-<data set>-new.csv`, merged into `cards.csv`):

| Data set | Cards | Shown with a plain caption | Not shown |
|---|---|---|---|
| Supreme Court | 16 | 9 | 7 |
| EdAcc | 18 | 13 | 5 |
| CORAAL | 33 | 23 | 10 |
| All | 67 | 45 | 22 |

Every kept card got a new caption: they were the AI judge's words, and several named a
speaker the text does not show or added something not said. New this time:

- **Two EdAcc "near join" cards were ours**, settled by the pieces Canary and Granite wrote
  before joining (`*.pieces.jsonl`): one piece had the right word ("don't", "loved") and the
  join kept the other.
- **Four were the same moment as a card already shown** (scotus-10, scotus-19, edacc-16,
  edacc-19) and are not shown twice.
- **Titles.** A word the engine added where the reference has none read 'substituted "not"
  for ""'; it now reads 'inserted "not"' (`card_title`), and edacc-n07 is shown. Still held
  for the title: scotus-n14 (a substitution plus words the reference left out), coraal-n23
  (a loop over real speech, titled "in a pause"), coraal-n25 ("sex" for "pet", titled an
  insertion), coraal-n32 (the change is "he" for "she", titled a grammar edit).
- **To listen to:** edacc-n01, an undocumented worker who "can't go to the police" (five of
  six engines wrote "gotta"; EDACC-C35_P2, 1140-1143 s), the weightiest EdAcc case;
  coraal-n29, "I done seen it" where all four engines wrote a negative (221-224 s).
- Also on the way, `build_site.py` stopped showing eight hand-read cards whose error a repair
  had taken away (the Supreme Court "$200,000", several "invented" cards from before Whisper
  was run again): the searches no longer find them, so they were our pipeline's.

## The claims fact-check (14 November 2026)

Noah found claims on the site that the data did not back, or that overstated. He asked
for every claim to be checked, "neither overstated nor understated", without making the
writing "neutral, conservative, and boring", and for general claims to carry their
number, in the sentence or as hover text.

**How.** `tools/site_text.py` opens every public page in a headless browser and saves each
sentence a visitor can read (2,206 on 17 pages, `site-text.csv`), with a stable id: a hash
of the sentence with its digits blanked, so a sentence keeps its id when only its numbers
change. Four AI sub-agents (Claude) checked the 1,066 that might claim something, one group
of pages each, against the files in `findings/`, on a two-sided scale: holds, overstated,
understated, wrong number, unbacked (nothing measured it), vague (true, but should carry
its number). Two fresh sub-agents then checked every flagged sentence and one in ten of
those that held, without seeing the first verdicts. They agreed on 147 of 199. Claude
settled the rest from the data; the `settled` column says how.

**What was found** (`claims-2026-11-14.csv`, column `final`): 511 hold, 404 are not claims,
86 overstated, 33 vague, 15 wrong (numbers or facts), 10 understated, 6 unbacked, 1 that
only Noah can confirm. The patterns:

- **Many fixes from the 12-13 Nov fact-check were never applied** (the front page's "Most
  of what they get wrong is harmless", the compare page's stale "not a random sample").
- **"Where nobody spoke", "what the speaker said".** The evidence is a voice detector, the
  reference and the other engines; nobody has listened. Now "in a pause, where the voice
  detector hears no speech", "the record has nothing there". On Earnings-22 the judge thinks
  the reference may have left out real speech for 81% of the insertions.
- **A pooled figure shown as each page's own** (the re-decode probe: 55% overall, 46-66% by
  data set), and the Supreme Court's error rate shown as a mean per argument under a hint
  that says pooled over words (Qwen3 4.5% against 4.35%).
- **Understated:** "many" EdAcc speakers learned English as a second language (77 of 122);
  "many" skipped stretches come back when decoded alone (more than half); "several bugs"
  (9 that changed numbers); the empty restart sections said "nothing clear enough to show"
  when the cases were simply never judged.
- **Wrong facts:** EdAcc's reference "has no capitals" (it is all capitals); "three sources
  of training text" followed by four; the rating terms' "CC BY 4.0, the licence of the
  recording" for public-domain audio; two insertion cards labelled "a word substitution".

**What changed.** Numbers in sentences now come from `tools/site_stats.py`, worked out at
build time; each writes the rows it counted to `site/data/stat-<id>.csv`. A sentence names
a statistic as `{stat:id}`, and the page shows it with a dotted underline that opens a box
with the count, what it is out of, where it was counted and a link to the rows
(`rich()` in `tools/site_page/site.js`). The section headlines carry each data set's own
numbers. Every deletion card now says what the engine wrote when given its minute alone.
`tools/check_public.py` warns before each deploy about any sentence no fact-check has seen
and any "most", "often" or "many" with no number behind it.

**Checked again after the rewrite.** A third sub-agent read the 519 sentences the rebuilt
site showed that no check had seen (`claims-2026-11-14b.csv`; 113 hover texts worked out
by `site_stats.py` recorded as computed). It found 18 to fix (an insertion rate set beside
the general definition; the normalizer hover's "hm" rule, which Whisper's normalizer
already covers for "hmm" and "mm"; "still reads as if nothing were wrong" said of every
semantic error, true of 38 of 89; "read all cases" though the 291 breakdowns were not
judged; the Play-button share true only for the three data sets with audio; the front
page's "often" for 74%; the Supreme Court table still saying "per argument"). Those were
fixed and the new wording recorded as reviewed (`claims-2026-11-14c.csv`). After that,
`check_public.py` reports every sentence on the site fact-checked.

**Kept true after the data changes (23 November).** A sentence whose number is shown as a word
(`{stat:id=often}`) now has a range for that word in `site_stats.WORDS`; a rebuild that moves
the number out of it stops the build, so the word cannot quietly go false. The few results
still typed into sentences were made statistics or dated. `tools/rebuild.py` remakes every
file the statistics read, and `check_public.py` fails when they came from older data than the
current. A fact-check stays needed for new wording; the numbers no longer need one each time.

## The design audit and redesign (14 November 2026)

`design-audit-2026-11-14.md` is the merged, ranked audit of 15 pages (four Claude
sub-agents applying the `design` plugin's critique, UX-copy and accessibility frameworks to
176 screenshots and their own browser checks); `design-audit-2026-11-14-reviewers.md` holds
the four reviewers' full reports, unedited. The plain bugs it found were fixed and deployed
the same day. The redesign that followed (Noah's pick: an audio-first front page, proof marks
on the cards, cards as written by default, data-set names with what they are beneath, an
About page) reworded a few sentences; they were checked as the earlier rounds were and
recorded in `claims-2026-11-14d.csv`. One was rewritten in the check: the proof-mark key
first said "the engine's words are struck through", which is not so for an omission.

Later the same day Noah asked for card quality control and for a red circle in place of the
strike-through and red words. `card-quality.csv` lists every card with its speech level (dBFS),
its share of other differences and whether it is shown; the rules are in `site-decisions.md`
(14 Nov). The sentences that changed, and three card captions that moved into view when cards
above them were held back, are in `claims-2026-11-14e.csv`.

## To listen to

Text could not settle these. `cards.csv` has what to listen for in its `listen` column:
the ten "cannot tell" cards, and the Supreme Court "opposite meaning" cards 05, 06, 08 and
11, where the engines may be right and the reference wrong.

## Limits

- The fact-check was done by an AI reading text, not by a person listening.
- The probe decodes 60 s clips. It shows the engine can write the words from that audio,
  not why the long pass dropped them.
- On 12 Nov the 499 stretches without a probe row were Nemotron's 319 and 180 that were new
  or had moved since the probe ran. Counted 8 Dec 2026, 777 of the 814 have none: Nemotron's
  265 and 512 that are new or moved, most of them Whisper's (250) and Parakeet's (148), whose
  runs were replaced on 16 Nov.
- The skip search still reports some stretches the engine did write nearby.

## Files

| File | What it is | Made by |
|---|---|---|
| `skips.csv` | every left-out stretch with a verdict | `tools/audit_skips.py` |
| `probe.csv` | the stretches decoded alone (12 Nov, on the runs of then) | `tools/probe_skips.py` |
| `thin-pieces.csv` | pieces with far fewer words than the other engines wrote | `tools/check_thin_pieces.py` |
| `seam-repeats.csv`, `seam-repeats-raw.csv` | repeated words at joins, after and before clean-up | `tools/check_seam_repeats.py` |
| `join-errors.csv` | errors by distance from a join (17 Nov) | `tools/check_join_errors.py` |
| `cards-auto.csv` | every card with its automatic flags | `tools/card_evidence.py` |
| `cards.csv` | the verdict on every card | sub-agents, merged from `cards-<data set>.csv` |
| `best-practice.md` | each engine's documented long-audio method against ours | sub-agent, web research |
| `site-text.csv` | every sentence a visitor can read on the public site | `tools/site_text.py` |
| `claims-2026-11-14.csv` | the verdict on every claim, both passes and how disagreements were settled | sub-agents, merged by Claude |
| `claims-site.csv`, `claims-new-pages.csv`, `claims-paper.csv` | the earlier claims fact-checks (12-13 Nov) | sub-agents |
| `claims-2026-11-21-normalizer.csv` | the fact-check of the "How errors are counted" page: 95 claims, with what was done about each (`settled`) | sub-agent; settled by Claude, 22 Nov |
