# The engine edits the speaker

Places where an engine writes down *how* someone spoke differently from how they
said it, rather than mishearing them. Two kinds:

1. **African American English grammar written as standard English (CORAAL).**
   CORAAL's transcribers write the speaker's own grammar: "he be working", "we was",
   "it ain't no jobs". This counts how often each engine keeps that grammar and how
   often it writes the textbook form instead ("he's working", "we were", "there
   aren't any jobs").
2. **Restarts tidied away (all four data sets).** The record keeps "I -- I think"
   or "the the"; the engine writes the word once.

Made by `tools/find_edits.py` (processor only, under a minute once
`../cache/` is full). Now all 271 CORAAL recordings (eight parts, 160.9 h),
76 EdAcc, 258 Supreme Court arguments and 125 Earnings-22 calls. When this file was first
written (19 October) CORAAL was 51 recordings: Rochester (ROC, 19, 13.2 h) and Princeville
(PRV, 32, 14.0 h). Nemotron has been one of the engines since 10 November.

## Files

| file | what |
|---|---|
| `dialect-rates.csv` | **the headline**: per component (each of the eight, `ROC+PRV`, and `all`), feature and engine, how many times the reference transcript has the feature and the share kept, standardised and other. `clear_` columns repeat it for the places where the engine wrote the words just before and after correctly |
| `candidates.csv` | every dialect feature an engine standardised or left out (5,572 rows on 8 December; 650 in October), shared columns plus `outcome`, `how`, `sides_right`, `speaker`, `interviewer` |
| `restarts-dropped.csv.gz` | every restart an engine wrote once, same columns. 96,064 rows on 8 December (58,000 in October), compressed and not in git: `python tools/find_edits.py` rebuilds it in under a minute |
| `dialect-instances.csv` | every dialect feature found, with every engine's outcome, kept or not, to check the rates by hand |
| `restart-rates.csv` | per data set and engine: restarts in the reference transcript and the share kept |
| `counts.csv` | per data set, part and engine: hours, candidates (dialect changes plus dropped restarts), candidates per hour |
| `shortlist.csv` | 24 hand-picked cases: 19 dialect, 5 restarts. None heard yet |

## How it works

Everything uses the lined-up transcripts from `tools/lineup.py`, under the `standard`
rule, so contractions are already spelt out: "he's" is "he is", "don't" is "do not",
"ain't" is "aint", "gonna" is "going to". A feature is a short stretch of reference
words. For each engine, the tool takes what it wrote over that stretch (including
any words it added inside it) and sorts it:

- **kept**: the same words as the record;
- **standardised**: the standard-English form (the `how` column says which);
- **other**: misheard, or the stretch lost (often overlapping talk). For ain't,
  habitual be, completive done and finna, "other" includes **dropped**: the word
  left out with nothing in its place (`of_which_dropped`).

No feature may cross a comma, a full stop or a change of speaker. Rows CORAAL marks
as unclear or bleeped are already out of the reference.

### The features, and how each is held to a sure reading

| feature | example | rule | standardised means |
|---|---|---|---|
| `habitual-be` | "they be working" | "be" right after a subject (adverbs like *just*, *always* allowed between); not after a modal, "to", "do", "let", "whether", or in a question ("would you be") | be turned into is/are/was/has been, or a modal added ("they'd be", "they'll be") |
| `zero-copula` | "they working", "you serious", "he in jail" | he/she/we/they/you, then an -ing verb, a place word, or one of ~60 adjectives; "you" only at the start of a clause, never after a verb ("I saw you walking") | is/are/am/was/were added |
| `aint` | "I ain't got" | every "ain't" | written as isn't/didn't/not..., or left out right before *never/nothing/nobody* (the double negative undone) |
| `third-person-s` | "she go", "he don't" | he/she/it then a bare verb from a list of 60; "it" only at the start of a clause; verbs also used as a past tense in African American English (*come, run, see, give, eat*) and "like" left out | "-s added" (*she goes*) or "made past tense" (*she went*) |
| `was-levelling` | "we was", "they was" | we/they/you (you all) + was | were |
| `negative-concord` | "didn't do nothing" | not/never/ain't, then no/nothing/nobody/none/nowhere within three words, with no "and/but/so" between; "no" at the end of a phrase is an answer, not counted | any-word in place (*anything*), or one negative dropped |
| `existential-it` | "it's a lot of people" | it is/was/ain't + no / plenty / many / a lot of + a plural / some + a plural; not "it's no joke/use/problem" | it -> there |
| `completive-done` | "I done told you" | subject + done + a past-tense verb | have/had in place of done |
| `finna` | "I'm finna go" | every "finna" | going to / about to |

### Precision checks

Done in October, on the runs and the three engines of the time (the dialect checks on ROC
and PRV only); not done again since.

- **30 random places, read by hand** (seed 2026, one row per place with all three
  engines' outcomes): all 30 were real features. 29 of 30 had every engine
  sorted right; the one miss was a repeated "I ain't I ain't" where an engine wrote
  it once, counted as "ain't left out". That case now counts as other. An earlier
  sample of 30 (seed 7) found the same kind of miss and "I ain't n- had never
  seen", both since fixed.
- **Every habitual be and existential it was read**, plus 14 random places for
  each of the other features. This found and removed "whether it be music", "let
  these kids be kids", "keeping it clean", "It's no. I ain't with it", "I'm not and
  I'm neither", "I don't No.", and "she like," (the quotative "like").
- **10 shortlist rows checked against the raw engine files** (`asr/*.json` in
  each run) and CORAAL's own `.txt` transcripts at the same times: all 10 match.
- **Restarts**: 30 CORAAL, 15 EdAcc and 14 Supreme Court read; one false repeat
  ("2254(a), a") led to the rule that the two copies must be spelt the same.

## The rate table (CORAAL, all eight parts)

Percent of the places where the record has the feature. Kept / standardised / other.
Counted from `dialect-rates.csv` (component `all`) on 8 December 2026, on the runs
`tools/lineup.py` uses now.

| feature | in record | Whisper kept / std / other | Qwen3 kept / std / other | Parakeet kept / std / other | Nemotron kept / std / other |
|---|---|---|---|---|---|
| zero-copula | 2,114 | 32 / 37 / 31 | 50 / 26 / 24 | 47 / 26 / 27 | 63 / 17 / 20 |
| negative-concord | 1,112 | 71 / 10 / 20 | 71 / 9 / 19 | 72 / 8 / 20 | 79 / 6 / 15 |
| was-levelling | 923 | 62 / 12 / 26 | 71 / 8 / 20 | 72 / 9 / 18 | 81 / 6 / 13 |
| aint | 1,076 | 71 / 11 / 18 | 75 / 6 / 19 | 76 / 7 / 17 | 85 / 4 / 12 |
| third-person-s | 918 | 39 / 35 / 27 | 54 / 30 / 16 | 38 / 41 / 20 | 63 / 21 / 16 |
| habitual-be | 469 | 34 / 42 / 24 | 54 / 28 / 18 | 46 / 35 / 19 | 66 / 20 / 14 |
| completive-done | 76 | 30 / 9 / 60 | 21 / 12 / 67 | 34 / 4 / 62 | 68 / 1 / 30 |
| existential-it | 145 | 46 / 23 / 32 | 63 / 14 / 23 | 67 / 10 / 23 | 68 / 12 / 20 |
| finna | 37 | 43 / 30 / 27 | 38 / 32 / 30 | 60 / 19 / 22 | 70 / 11 / 19 |

Until 8 December this section held the October tables: ROC and PRV together (51
recordings), three engines, on the runs of the time (git has them). The same component on
today's runs is the `ROC+PRV` rows of `dialect-rates.csv`.

**Rochester and Princeville apart** (percent standardised, ROC / PRV; 8 December):

| feature | Whisper | Qwen3 | Parakeet | Nemotron |
|---|---|---|---|---|
| zero-copula | 34 / 35 | 34 / 24 | 20 / 27 | 17 / 19 |
| negative-concord | 6 / 12 | 3 / 10 | 6 / 8 | 3 / 5 |
| was-levelling | 0 / 21 | 0 / 14 | 0 / 16 | 0 / 6 |
| aint | 0 / 11 | 10 / 6 | 10 / 9 | 0 / 1 |
| third-person-s | 37 / 42 | 44 / 30 | 63 / 48 | 33 / 20 |
| habitual-be | 35 / 38 | 19 / 26 | 23 / 38 | 15 / 21 |

**Only where the engine wrote the words either side correctly** (percent
standardised, and how many such places; all eight parts, 8 December). Here the engine
was plainly following the speaker, so the rewrite was its own choice:

| feature | Whisper | Qwen3 | Parakeet | Nemotron |
|---|---|---|---|---|
| zero-copula | 49 (of 1,436) | 32 (of 1,545) | 32 (of 1,556) | 20 (of 1,660) |
| negative-concord | 5 (of 791) | 6 (of 843) | 5 (of 834) | 4 (of 887) |
| was-levelling | 13 (of 676) | 8 (of 732) | 10 (of 721) | 6 (of 754) |
| aint | 11 (of 681) | 7 (of 749) | 7 (of 742) | 4 (of 799) |
| third-person-s | 38 (of 615) | 32 (of 664) | 43 (of 651) | 21 (of 685) |
| habitual-be | 50 (of 311) | 33 (of 337) | 42 (of 331) | 23 (of 364) |

What it says (8 December; where October said something different, it is noted):

- **Whisper standardises most, Nemotron least.** Where it clearly heard the speaker,
  Whisper added "is/are" to about half of the zero-copula places (49%) and rewrote half of
  habitual be (50%; 41% in October). The exception is the bare verb, where Parakeet
  rewrites more (43% against 38%). Nemotron, not in the October tables, standardises the
  least of the four on all six common features.
- **Every engine rewrites the bare verb** ("she help", "he go"), between a fifth and two
  fifths of the time (Nemotron 21%, Parakeet 41%; in October, on ROC and PRV, it was
  "about half"), and mostly by **putting it in the past tense** (806 cases, counting each
  engine) rather than by adding -s (362). In October the counts were 107 and 39. In a
  story about the past that can be harmless; in "she help with the after school
  program", said of someone who still does, it changes the facts.
- **Habitual be is the one that changes meaning.** "They be on the phone" (they
  regularly are) becomes "they'd be on the phone" or "they were on the phone".
- **Double negatives and "ain't" mostly survive** (11% or less standardised). But
  371 times (counting each engine; 40 in October, on ROC and PRV) "ain't" was left out
  entirely where nothing else in the sentence was negative, turning it positive: in
  October "I ain't have the slightest idea" became "I have the slightest idea" in all
  three engines.
- **"We was" is kept in Rochester and changed in Princeville**: no engine changes it in
  Rochester, and in Princeville each changes 6-21% of them. Partly because Princeville
  has seven times as many (140 against 19).

## Restarts (all four data sets)

Of the restarts and repeated words the record keeps, the share each engine kept.
Counted from `restart-rates.csv` on 8 December 2026: CORAAL is all eight parts,
Earnings-22 all 125 calls.

| data set | engine | restarts in record | kept % | written once % | other % | kept %, clear places |
|---|---|---|---|---|---|---|
| CORAAL | Whisper | 9,814 | 22 | 52 | 26 | 27 |
| CORAAL | Qwen3 | 9,814 | 61 | 22 | 17 | 66 |
| CORAAL | Parakeet | 9,814 | 66 | 13 | 21 | 72 |
| CORAAL | Nemotron | 9,814 | 71 | 11 | 18 | 76 |
| EdAcc | Whisper | 6,007 | 50 | 32 | 17 | 56 |
| EdAcc | Qwen3 | 6,007 | 74 | 12 | 14 | 77 |
| EdAcc | Parakeet | 6,007 | 60 | 21 | 19 | 64 |
| EdAcc | Nemotron | 6,007 | 75 | 6 | 18 | 79 |
| EdAcc | Canary | 6,007 | 22 | 58 | 20 | 23 |
| EdAcc | Granite | 6,007 | 15 | 64 | 22 | 17 |
| Supreme Court | Whisper | 31,468 | 5 | 84 | 11 | 6 |
| Supreme Court | Qwen3 | 31,468 | 70 | 21 | 10 | 73 |
| Supreme Court | Parakeet | 31,468 | 44 | 41 | 15 | 48 |
| Supreme Court | Nemotron | 31,468 | 51 | 36 | 12 | 54 |
| Earnings-22 | Whisper | 13,604 | 9 | 72 | 19 | 10 |
| Earnings-22 | Qwen3 | 13,604 | 67 | 20 | 12 | 70 |
| Earnings-22 | Parakeet | 13,604 | 68 | 17 | 15 | 71 |
| Earnings-22 | Nemotron | 13,604 | 67 | 20 | 13 | 69 |

The table here before 8 December was from 23 October: CORAAL's first three parts (5,288
restarts), no Nemotron, Whisper's first runs and Parakeet's `-reread` runs. Its rates were
within a few points of these (Whisper on the Supreme Court 6% kept, on EdAcc 46%).

Parakeet was then from its `-reread` runs (23 October, `../../parakeet-stall/`); writing
back the speech its decoder used to skip moved its rates by a point or two at most.

A restart here is a word or phrase of up to three words said twice in a row inside
one turn ("I I", "it was it was", "we -- we"). Not counted: a full stop between the
copies ("No. No."), words people repeat on purpose ("very very", "no no", "good,
good", "that that"), lone letters (cut-off words), numbers. On the Supreme Court 96%
of them carry the reporter's dash.

**Whisper keeps 5% of the court reporter's restarts** (6% in October): a certified
transcript keeps "we -- we", and Whisper writes "we" almost every time. It does the same
on the earnings calls (9% kept), where Rev's transcribers also wrote every restart. Qwen3
keeps most of them everywhere, and so does Nemotron except on the Supreme Court, where
it keeps about half (51%). Canary and Granite, run on EdAcc only, drop most.

## What it misses, and caveats

- **The rules aim to be sure, not complete.** Habitual be after a noun ("my mama be
  working") is counted only for *people, kids, folks, everybody, somebody*; zero
  copula only for -ing verbs, place words and a fixed list of adjectives; "is"
  deletion after *it/that/what* is not counted at all. Remote BEEN is not looked
  for. The counts are a floor.
- **The record is the transcriber's hearing.** A CORAAL "ain't" or "they be" is
  what a trained transcriber wrote, not something checked by ear here. The three
  "ain't" meaning flips in the shortlist are worth hearing: a quick "ain't" before
  "have" can be very short.
- **"Other" is large** (12-31% for the six common features over all eight parts; 15-35%
  on ROC and PRV in October) because CORAAL is conversational with a lot of overlapping
  talk; the `clear_` columns remove most of it.
- **Small numbers**: on ROC and PRV alone completive done (13), existential it (11) and
  finna (1) were too few for a rate (October). Over all eight parts there are 76, 145 and
  37: enough to show, still small.
- **Speakers**: in October 4% of the dialect places (ROC and PRV) were the interviewers,
  who there are often from the same community; they are kept in. Over all eight parts it
  is 9%, and 27% in Atlanta (ATL).
- **Restart counts for the Supreme Court** are much larger than for the other three
  because the reporter writes every restart; EdAcc has no punctuation, so its only
  guard is the change of speaker.
- **Alignment**: when a record has "the the" and an engine writes "the", which copy
  counts as missing is arbitrary; only the count matters here.
- Hours for the Supreme Court are the last word any engine timed in each argument,
  since the corpus lists no lengths.
