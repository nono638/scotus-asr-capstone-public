# Screening spots before others rate them (15 November 2026)

Noah's idea (15 Nov): many ASR errors are dull, and it is hard to ask people to rate dull
errors. So the scores already computed pick the spots most likely to be interesting, Noah
listens to them first and says interesting / boring / looks like our bug, and only what he
passes goes to other raters. Spots that may show our pipeline instead of the engine are held
back by rule before he sees them.

- Research behind the design: `committee-research.md` (query by committee, sampling with known
  chances, rater agreement; written by a Claude Code research agent, sources listed there).
- Features and score: `tools/build_spots.py` (columns in `findings/spots/spots.csv`).
- Queue and page: `tools/screen_spots.py` and `tools/screen_page.html`.

## What makes a spot interesting (the score)

The rating page's "worth asking" score (10 Nov, `hosting/EVALUATION-DESIGN.md`) already counted
dialect edits, smoothing, negation flips, Sonnet doubting the record, all engines against the
record, and Sonnet against Qwen. Added 15 Nov:

| signal | points | from |
|---|---|---|
| the NLI model says an engine's sentence contradicts the record | 3 (with the negation points) | `findings/semantic/` |
| an engine's sentence is far in meaning (distance 0.2 or more) | 1 | `findings/semantic/` |
| the embedding and Sonnet disagree (harmless but far, or "changed" but close) | 1.5 | both |
| all four engines write four different things | 1 | the line-up |

Each spot also carries `distance` and `contradiction` (the largest among the differing engines'
sentences that overlap it). Whisper has no meaning scores yet (being re-run).

## What looks like our bug (the `suspect` column)

A spot is held back, never screened as a candidate and never sent to raters, when:

| fingerprint | why it points at us | spots (15 Nov) |
|---|---|---|
| only Whisper differs, and the line-up still uses Whisper's runs from before the window-jump fix | only half of those errors survive the fix (`failures/skips/smoke-test-2026-11-14.md`) | 220 |
| a differing engine is within 2 s of one of its piece joins, and no engine away from a join made the same error | chunking and joining are ours | 28 |
| the versions differ only in spelling or spacing | a difference in writing, not hearing | 23 |
| the sources' times for the spot are more than 3 s apart | a timing fault: the clip may play the wrong speech | 11 |
| an engine's word times run backwards | the W1 seam fault | 1 |
| an engine has no words there; markup in the record | (none at present) | 0 |

(Counts above are from the first build, before spots came from every recording; the 15 Nov
rebuild holds 723 of 6,337: Whisper-only 587, near a join 89, sources' times 26, spelling 24,
times out of order 6.) 277 of the 2,125 spots that pass the older set-asides (crosstalk, garbled, skips,
breakdowns, CORAAL bleeps, long rewrites). The Whisper rule switches itself off when the
line-up moves to the `-whisper-w1` runs.

Not yet: re-decoding the clip alone to see whether the engine makes the same error on just
that audio (needs the GPU, after the Whisper and Parakeet queue); comparing old and new runs
of the same engine; a second, looser normalization.

## The queue (`queue.csv`)

Spots from the Supreme Court, EdAcc and CORAAL (Earnings-22 audio may not be played to
others). Every draw is split by data set: **55% Supreme Court, 22.5% EdAcc, 22.5% CORAAL**
(Noah, 15 Nov: "majority supreme court, but a narrow majority"; `SHARE`), and the data sets
are interleaved so any stretch of the queue keeps the split. In each block of ten, shuffled
within the block:

- **7 top**: highest score within the data set, at most 2 per recording (219);
- **2 explore**: drawn at random from the eligible spots below the data set's top (64), so
  Noah's labels can show what the score misses;
- **1 suspect**: drawn at random from the data set's held-back spots (31), not marked as
  such, so his "our bug" answers measure whether the bug check works.

`p_pick` is each spot's chance of being drawn within its data set and draw (explore: Supreme
Court 0.017 of 1,887, EdAcc 0.017 of 823, CORAAL 0.005 of 2,682; suspect 0.070, 0.049,
0.020), so rates can be weighted back by 1 / `p_pick`.

**Redrawn 15 Nov.** The first queue (`queue-2026-11-15-v1.csv`, 300 spots) was only 14%
Supreme Court: spots were drawn only from recordings in the claude.ai artifacts' 245 MB audio
set (23 of 258 Supreme Court arguments, 46 of 271 CORAAL tapes). `build_spots.py` now takes
every recording the public site plays: 10,127 spots (Supreme Court 4,001, CORAAL 4,469,
EdAcc 1,657), of which 6,337 pass the set-asides and 723 are held as suspect. Noah's 13
answers to the first queue stay at the front of the new one (314 in all) with their old
`pick` and `p_pick`.

## Using it

On the live site (15 Nov, Noah: "put it on the admin page"): the admin page's first panel,
"Screen spots", works on a phone or any computer. The queue, with who wrote each version and
the judges' verdicts, is in admin-only Firestore documents (`screening/`, uploaded from
`screening.json`), and so are the answers (`screen_answers/`); `hosting/firestore.rules`
lets only the admin read or write either, and `tools/check_rules.py` checks a stranger
can't. The clips are ordinary site files, `clips/screen/<spot>-short|long.mp3`, which give
nothing away. `screening.json` and `findings/spots/details.json` never go into `public/`
(`build_public.py` refuses to build if they do).

    python tools/screen_spots.py export      # cut every clip; write screening.json
    python tools/rebuild.py --from public --deploy   # copies the clips in, checks, publishes
    # admin page: "Upload a new screening queue" -> screening.json
    # admin page: "Download my answers (CSV)", then:
    python tools/screen_spots.py pull        # newest screening-answers-*.csv in Downloads -> labels.csv
    python tools/rebuild.py --deploy         # labels.csv changed: spots, cards, queue and site follow

The laptop's own page still works and writes `labels.csv` directly; `export` carries those
answers up with the queue (added where the site has none). Answer times are UTC in both
places, and the latest answer for a spot counts.

    python tools/screen_spots.py serve       # http://127.0.0.1:8766/, this laptop only
    python tools/screen_spots.py summary     # counts by how drawn and by answer

Space plays a clip of the spot (1 s either side), L a longer one (6 s either side). Clips
are cut on first use and their speech brought to -20 dBFS, as the website's cards (Noah,
15 Nov: the first clip was too faint); at most +24 dB, so a very faint tape stays a little
under. Cached in `D:/scotus-corpus/experiments/screening-clips/`. The engines were given the
recordings as they are; only what is played here is levelled.

Answers (Noah asked for more than two levels, 15 Nov): interest 1-5 (1 dull, 2 minor, 3 some,
4 interesting, 5 must share), or B "looks like our bug", or 0 "can't make out the audio"; N
for a note; arrows move. "Why this spot was picked" (score parts, meaning scores, the judges'
verdicts) is folded away so it does not steer the ear. Answers are written to `labels.csv`
as given (`interest`, and `label`: interesting 4-5, maybe 3, boring 1-2, bug, inaudible);
the last answer for a spot counts.

`tools/build_spots.py` reads `labels.csv`: 4-5 go first in the rating page's targeted pool,
then 3; 1-2, "our bug" and "can't make out" are never targeted, and the last two are never in
the ordinary pool either.

## Next

- After about 100 answers: fit a small logistic regression on Noah's interesting / not, with
  the signals as inputs, and reweight the score (`committee-research.md`, point 6); check the
  bug rule against his "our bug" answers on the suspect draws.
- From the research, not yet applied (a change to the rating page's design, Noah's call):
  fill the top by quota per reason instead of one summed score, and make the rating page's
  "ordinary" pool a true random draw from all spots with recorded chances (now it is drawn
  from the lower half of the scores, which cannot give an honest overall agreement rate).
