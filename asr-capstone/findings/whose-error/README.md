# Whose error is it? A blind listening sample (21 Nov 2026)

Where the engines and the human record disagree, who is right? Text alone cannot say, so
Noah listens. Tool: `tools/whose_error.py` (page: `tools/whose_error_page.html`, on this
laptop only at http://127.0.0.1:8767/).

**Blind.** Each spot shows two versions of the line, A and B, in a random order. They share
every word but the disputed ones. Which is the human record shows only after an answer, so a
court reporter judging it cannot be said to have leaned toward the record.

**Answers:** A or B is what was said (saved as `record` or `engines`); legitimately
ambiguous (the audio fits either; Noah, 21 Nov: "that happens too"); both right (spelling or
style only); neither; can't make out the audio; our bug. When the record is wrong, an optional
follow-up asks what kind: a slip of the fingers (typo or mis-stroke), a mishearing, or other.

**Two answers since 24 Nov 2026** (Noah: more context than the clip might settle some). The 118
spots still unanswered that day are answered by ear, then again after reading about 45 seconds of
text either side: Qwen3's words, the disputed ones blank, and "[?]" where Qwen3 differs from the
record in the very same way again (`tools/spot_context.py`; the text is on D:, not in git). Which
version is the record's shows only after the second answer. Second answers are in
`context-answers.csv`, with a tick for "they said it, but meant the other". "Both right" and "our
bug" need no second answer. The 77 answered before keep one: their record version was already
shown. `tools/context_judge.py` asks an LLM the same (`findings/context-judge/`).

## The sample: 195 spots in seven strata

Each is drawn at random from its pool, so a stratum's counts are rates for the pool
(`p_pick` = drawn / pool).

| Stratum | Drawn | Pool | What it is |
|---|---|---|---|
| steno_scotus | 30 | 176 | Supreme Court: a real word one steno key or less from what every engine wrote |
| steno_typed | 15 | 417 | the same test on the typed data sets: the control |
| misspelt_typed | 30 | 174 | typed data sets: the record's word is not a word, lower case, not cut off |
| disputed_cards | 20 | 20 | cards taken off the site on 20 Nov: most other engines wrote what the card's engine wrote |
| baseline | 20 | 6,414 | any other clean one-word swap every engine agrees on, all four data sets |
| negation_record | 40 | 347 | the record alone has or lacks a clause negation ("not", "never", "no" in a clause) and the NLI model says the two versions contradict; most engines wrote the other version |
| negation_engine | 40 | 1,023 | the same, but one engine stands alone and most other engines wrote the record's words |

The first, second, third and fifth come from `findings/typos/candidates.csv`
(`tools/find_typos.py`).

**Rebuilt 21 Nov 2026, before any answers.** The first draw had spots that were not real
disagreements but artefacts of how the texts were lined up: "the country's doing"
against the engines' "the country is doing" shown as "country's" against "is"; "the Re
test" read by the comparison as "there test"; the engines' "mark-to-market" shown whole
against the record's "market", so Version B read "the mark-to-market to market". The
typo finder now requires a swap to be clean on both sides (see its docstring), and the
sample was drawn again from the corrected list.

**The negation strata (added 22 Nov 2026, before any answers)** test Noah's hypothesis that
human transcribers rarely negate a sentence, where engines do it as one error among several
(`findings/error-meaning/README.md`). They come from the cleaned spots of
`tools/error_meaning.py` (dialect, conventions, names, answer words and overlapping speech
left out). Both versions are built from the record's words; the disputed word is shown in
the scoring's lower-case form on both sides ("did not" / "did"), so the style gives neither
away. In answers, "record" always means the record was right and "engines" the other
version (for negation_engine, the one engine's). Comparing the share of "engines" answers in
negation_record with the share of "record" answers in negation_engine, each times its pool,
gives how many real negation errors each side makes.

**Clips fixed 23 Nov 2026, after one answer.** The clips for w001-w115 had been cut for the
first draw and were served unchanged after the redraw, since a clip was saved under its item
id alone; the audio had nothing to do with the lines shown (Noah's first answer, w009, was
"our bug"). Clip names now carry the recording and times; the old clips and that answer are in
`D:/scotus-corpus/experiments/whose-error-clips-stale-2026-11-21/`. Four new clips (w005,
w009, w040, w120) were checked against their lines with a quick Whisper transcription.

**On the public rating page too (23 Nov 2026).** The 155 spots whose audio the site may play
(Earnings-22's 40 left out) are rating-page spots with the same two lines, blind, so raters'
answers can be set beside Noah's: `tools/listening_spots.py`, `findings/spots/listening.csv`
(`item` is this sample's id, `record_v` the record's row). Raters answer each line Right /
Small slip / Wrong / Can't make out, and may tick "the audio fits more than one version"; the
slip-or-mishearing follow-up stays Noah's.

## The tally, laid out as the Federal Judicial Center's (8 Dec 2026): `tally.csv`

`python tools/whose_error.py tally`. The FJC's 1983 comparison of steno and audiotape transcripts
sorted each disagreement into: the audio transcript matched the tape (56%), the steno one did
(36%), neither (3%), or unresolved; counting the unresolved for steno gave 58% against 42%
(`research_notes/Capstone research/legal-asr-vs-court-reporters.md`). The same layout here, from
the last answer for each spot. "Both right" (spelling or style only) is not a disagreement and is
left out of the shares. "Conservative" credits every unresolved spot (ambiguous or can't make
out) to the record. A description: the answers were seen before this layout was chosen.

Still 77 of 195 answered on 8 Dec (none since 23 Nov; no second answers yet).

| Stratum | Heard | Both right | Record wrong | Record right | Neither | Unresolved | Record wrong (95% range) | Conservative: record right or unresolved |
|---|---|---|---|---|---|---|---|---|
| steno_scotus | 15 | 1 | 10 | 1 | 0 | 3 | 71% (45 to 88) | 29% |
| steno_typed | 7 | 0 | 5 | 0 | 0 | 2 | 71% (36 to 92) | 29% |
| misspelt_typed | 12 | 3 | 6 | 0 | 0 | 3 | 67% (35 to 88) | 33% |
| baseline | 5 | 1 | 2 | 0 | 1 | 1 | 50% (15 to 85) | 25% |
| disputed_cards | 9 | 0 | 1 | 4 | 0 | 4 | 11% (2 to 43) | 89% |
| negation_record | 18 | 1 | 10 | 2 | 0 | 5 | 59% (36 to 78) | 41% |
| **record alone, six together (unweighted)** | 66 | 6 | 34 | 7 | 1 | 18 | 57% (44 to 68) | 42% |
| negation_engine (one engine alone) | 11 | 0 | 1 | 7 | 0 | 3 | 9% (2 to 38) | 91% |

Ranges are Wilson 95% intervals on the share of disagreements where the record was wrong.

- **Where the record stands alone, it was wrong in 34 of 60 disagreements and right in 7**; 18
  could not be settled. Even crediting all 18 to the record, it was wrong in 57%. The FJC found
  the steno transcript wrong in 58% of disagreements on its conservative count. The two are not
  the same measure: there it was steno against an audio typist, both checked against the tape;
  here it is the record against several engines that agree, checked by one listener.
- **Not a rate for all disagreements.** Four of the six strata were drawn to find likely record
  errors (one key apart, not a word, a lone negation), and the six are counted together without
  weights. The baseline, the only plain random draw, has 5 answers.
- **The 20 cards taken off the site on 20 Nov** (9 heard): the record was right in 4, wrong in 1.
  On these, the engines that agreed were mostly wrong together, which supports keeping them off
  or captioning them as shared engine errors.
- **Where one engine alone has or lacks a "not"** (11 heard): the engine was wrong in 7, the record
  in 1.
- Of the 34 record errors, the follow-up kind (slip of the fingers, mishearing, other) is in
  `tally.csv`.
- Earlier notes said "34 of 64, 5 both right". The 34 and the 7 are unchanged. The difference is
  one "both right" and one "neither", which the earlier count seems to have handled differently.

## Files

- `queue.csv`: the sample, with which side the record is shown on (`record_is_a`).
- `answers.csv`: one line per answer; the last one for a spot counts.
- `tally.csv`: the tally above, with the kind of each record error (`tools/whose_error.py tally`).
- Clips are cut on first use into `D:/scotus-corpus/experiments/whose-error-clips/` (not in git).

    python tools/whose_error.py serve      # open the page
    python tools/whose_error.py summary    # answers so far, by stratum
