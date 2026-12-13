# Hypothesis tests: plan (26 Nov 2026)

Noah's three hypotheses about how human and machine transcription errors differ, written down
as tests before the new parts are run. Each ends in a one-sided p-value; the formulas are in
`hypothesis-math.md`. Hypothesis 3 (machines hide their errors better) is
being piloted: `tools/conceal_judge.py`, `findings/concealment/`. This file plans 1 and 2.

**What has already been looked at.** Both hypotheses grew out of results already seen: the
text-only meaning study (`findings/error-meaning/README.md`, 22 Nov) and Noah's first listening
answers (`findings/whose-error/`). Those can't count as tests of the hypotheses they suggested.
What follows names, for each test, which data are new and which are not.

**Shared ground.** Both tests use the meaning study's spots: one side (the record, or a single
engine) stands alone against the rest on a one-word change. The spots that cleaning sets aside
(dialect, conventions such as "quote", names, answer words like "yeah", overlapping speech) are
left out. Spots in one recording are not independent, so every range below comes from
resampling whole recordings, as the meaning study does.

**Which data set counts.** Four data sets mean four tests. The Supreme Court is named here as
the main test: it is the court setting, and its record is a stenographer's. The other three
(CORAAL, EdAcc, Earnings-22, all typed by transcribers) are replications, with a Holm
correction across the four. That they were typed, not stenographed, is itself a comparison
worth reporting under hypothesis 2.

---

## Hypothesis 1: people make fewer negation errors than engines

**Claim.** A human transcript adds or drops a negation ("not", "never", "no" inside a clause)
that changes what was said less often than an engine's transcript of the same audio.

- Null: the record's rate of real negation errors is the same as or higher than an engine's.
- Alternative: the record's rate is lower.

### The unit: one transcript against one transcript

The record is one transcript; so is each engine's. The fair comparison is the record against
each engine in turn, and against the average engine, not against all engines added together.
The early reading that "engines make about three times the record's negation errors"
(WHERE-I-LEFT-OFF, 23 Nov) added the engines together. Per engine, the disputed counts are
close (clause negation that the NLI model says contradicts, cleaned spots):

| Data set | Record | Nemotron | Parakeet | Qwen3 | Whisper | Canary | Granite |
|---|---|---|---|---|---|---|---|
| Supreme Court | 115 | 82 | 104 | 94 | 70 | - | - |
| CORAAL | 122 | 103 | 122 | 109 | 104 | - | - |
| EdAcc | 49 | 23 | 26 | 18 | 27 | 41 | 32 |
| Earnings-22 | 61 | 9 | 27 | 11 | 21 | - | - |

The answer will turn on what share of each is really wrong, which only listening settles.

### Counting each side's real errors

A disputed spot is not an error until someone hears it. The listening sample
(`findings/whose-error/`) has two negation strata, each 40 spots drawn at random from its pool:

- negation_record: the record alone (pool 347). Answer "engines" = the record was wrong.
- negation_engine: one engine alone (pool 1,023). Answer "record" = the engine was wrong.

Real errors, per side, on the same audio (so hours cancel):

- **Record:** 347 × (share of negation_record answered "engines").
- **Engine e:** its lone spots × (share of negation_engine answered "record"), **plus** the
  record spots where engine e sided with the majority × (share of negation_record answered
  "record"). The second part is the engines' shared errors: when most engines drop a "not" and
  the record is right, each of those engines made the error. Leaving it out would undercount
  the engines.

Answers of "ambiguous", "both right", "can't make out" and "our bug" count as not an error in
the main test. A second run leaves them out of the shares altogether; the conclusion should
hold both ways.

### The test, ending in a p-value

The statistic is the log of the ratio, average engine's real negation errors over the record's.
Its standard error comes from the delta method, with the finite-population correction (40 drawn
from 347 and from 1,023), and the one-sided p-value is $1 - \Phi(z)$. A bootstrap of the
listening answers checks it, since 40 is small. Every formula is in `hypothesis-math.md`.

- Supported if $p < 0.05$ for the average engine.
- Each engine's own ratio and p-value is reported beside it, Holm-corrected across the engines.

**Result (26 Nov 2026): `findings/negation-errors/README.md`.** Not supported: the null is not
rejected. On the answers so far (18 record-stratum and 11 engine-stratum spots heard, a random
part of each), the average engine makes 0.96 times the record's real negation errors [0.50,
1.83], p = 0.55 (bootstrap 0.56). With the unclear answers dropped: 0.89 [0.52, 1.52], p = 0.66
(bootstrap 0.73). Each engine's ratio is 0.82 to 1.10, Holm p = 1.00 for all four. The plan's
counts (347; 1,023) re-derived exactly.

**How much this can detect.** With 40 spots a side, engines would need about 1.4 to 1.5 times
the record's negation errors to reach $p < 0.05$ (worked out in `hypothesis-math.md`). More
listening would sharpen it: by Noah, or by the raters on the public page, who have the same spots
(Earnings-22's excepted, which can't be played).

**Per data set.** Only 2-18 spots per data set per stratum, so per-data-set results are
described, not tested.

**New and old.** The disputed counts and the early listening shares have been seen. The
listening answers not yet given, and the per-engine comparison with shared errors added, are
new.

---

## Hypothesis 2: human and machine errors differ in kind

**Claim.** Human transcription errors are mostly slips of entry (a mis-stroke, a typo, a word
misheard), while an engine's are more often a language model's guess: a fluent, likely word in
place of what was said.

- Null: the mix of error kinds is the same for the record and for the engines.
- Alternative: the mixes differ, in the predicted direction (below).

### Sorting errors into kinds, for both sides alike

Every cleaned spot gets the same labels, worked out from the text. Most exist already
(`tools/find_typos.py`, `tools/error_meaning.py`):

| Label | What it means | Predicted to lean |
|---|---|---|
| not a word | the lone side's word is in no word list | record |
| one letter off | a swap one letter from the right word | record |
| one steno key off | a swap one steno key from the right word (Supreme Court) | record |
| word form | the same word in another form ("say"/"said") | either |
| real-word swap | a different, real word, none of the above | engines |
| omitted / added | a word missing or extra | either |

Then, for swaps only, a new measure of the language model's pull:

- **More likely word.** A small language model, run locally on the processor (free), scores
  both words in their sentence. The prediction: an engine's wrong word is more often the more
  likely of the two than a person's wrong word is. A typo makes text less likely; a language
  model's guess makes it more likely. Neither side's share has been seen.

### The tests, each ending in a p-value

- **Mix of kinds:** the chi-square statistic of side (record / engine) against kind, per data
  set. Its p-value comes from 10,000 permutations that shuffle side labels within each
  recording, since spots in a recording are not independent. Cramér's V gives its size: with
  tens of thousands of spots, p will be tiny for even a trivial difference, so V decides
  whether it matters.
- **The direction:** the share of slips (not a word, one letter off, one key off), record minus
  engine, with a one-sided p-value from the same permutations.
- **More likely word:** the share of swaps where the wrong word is the more likely one, engine
  minus record, with a one-sided permutation p-value.
- **Size of the meaning change:** the whole spread of meaning distances, not only the averages
  (Mann-Whitney test, with a range from resampling recordings). The averages are already known
  to be lower for the record on three data sets, so this part is descriptive, not a new test.
- **Stenographer and typists:** the same mix for the Supreme Court record against the other
  three records, which shows whether "human errors" means steno errors only.

Supported if, on the Supreme Court, the mixes differ (p < 0.05 after Holm) in the predicted
direction: more non-words, one-letter and one-key slips on the record's side, more real-word
swaps and more-likely words on the engines' side.

**Result (26 Nov 2026): `findings/error-kinds/README.md`.** Not supported on the Supreme Court:
the record has fewer slips than the engines and its lone words are more often the likely word.
Partly supported on the typed data sets (likely word on all three, slips on CORAAL).

**Correction (30 Nov 2026).** "One steno key off" no longer counts as a slip (Noah: Plover is
one dictionary, not a reference; every reporter's dictionary is their own, and briefs are
arbitrary short forms). Slips are now "not a word" and "one letter off"; the old label is kept
as "close in Plover", a description. Rerun: Supreme Court 4.7% vs 6.2% (Holm p 1.00), CORAAL
4.8% vs 3.5% (0.0004), EdAcc 5.1% vs 4.4% (0.07), Earnings-22 5.3% vs 7.7% (1.00). The
conclusions above stand. This is a correction made after seeing the results, not a planned test.

### A bias to keep in mind, and which way it points

A record spot is where most engines disagree with the record, and some of those are the
engines' shared errors (the listening found the reference transcript right in 7 of the 64
spots it has settled in the strata where the reference stands alone, and wrong in 34; the strata
lean toward likely reference errors. Reworded 12 Dec 2026: these counts are all four data sets
together. The Supreme Court's record was wrong in 11 and right in 3; the other data sets'
reference transcripts were wrong in 23 and right in 4. Counts from spots picked to find reference
errors, not a rate: `findings/whose-error/tally-by-reference-maker.csv`). So the "record" side holds some shared engine
errors. That makes the record's mix look more like the engines' and works **against** finding a
difference. If one shows up, it is likely understated. The 195 listened spots give a check:
the same labels on only the spots where the listening confirmed who was wrong.

### From the listening sample

When the human reference transcript was wrong (the Supreme Court's record, or another data
set's reference transcript), Noah's follow-up says what kind: a slip, a mishearing, or other.
That was asked for the human transcript only, so it describes the human side but can't be compared with
the engines. It will be reported beside the labels above, as a check that "not a word" and
"one key off" really are slips.

**New and old.** The kind of change (swap, omitted, added) and the meaning distances are known.
The label mix by side, the steno-against-typist comparison and the more-likely-word measure
are new.

---

## Hypothesis 2b: error kinds by engine design (planned 30 Nov 2026)

**Claim (Noah, 30 Nov).** Hypothesis 2 compared the record with the engines taken together.
This part compares the engines with each other. The engines are built in three different ways
(`engine-architectures.md`), and the way an engine is built should show in the kind of errors it
makes:

| Design | Engines | How it writes words |
|---|---|---|
| Transducer | Parakeet (TDT) | a tiny text network (12M); follows the sound closely |
| Attention encoder-decoder | Whisper large-v3, Canary-1b-v2 | its own text decoder, trained only on transcripts |
| LLM-based (audio encoder + text LLM) | Qwen3-ASR, Nemotron 3.5 Transcribe, Granite Speech 4.1 | a full text language model writes the words |

The expectation: the stronger the engine's language model, the more its wrong words are fluent,
likely words; the weaker, the more they are near-spellings or non-words that follow the sound.

### The spots

The same cleaned spots as hypothesis 2 (`findings/error-meaning/flagged.csv.gz`, `any_reason`
False), but only the engine side: spots where one engine alone has a different word from the
record and the other engines. The same labels, made by the same code (`tools/error_kinds.py`),
and the same GPT-2 scores, already computed and cached. Cleaned engine spots:

| Data set | Parakeet | Whisper | Qwen3 | Nemotron | Canary | Granite |
|---|---|---|---|---|---|---|
| Supreme Court | 18,203 | 13,154 | 12,054 | 10,387 | - | - |
| CORAAL | 14,459 | 15,922 | 13,239 | 11,454 | - | - |
| EdAcc | 2,900 | 2,501 | 1,950 | 2,870 | 4,503 | 3,600 |
| Earnings-22 | 9,107 | 6,972 | 5,693 | 5,161 | - | - |

### The tests, each ending in a p-value

Every p-value comes from 10,000 shuffles of the engine (or design) labels among the engine
spots *within each recording*, so each recording keeps its own mix of kinds and its own number
of spots per engine; only the link between engine and kind is broken. Ranges are 95%, from
resampling whole recordings 2,000 times. Fixed random seed.

1. **Mix of kinds differs between engines.** Null: every engine has the same mix of the seven
   kinds. Alternative: the mixes differ. Chi-square of engine against kind; Cramér's V for size
   (with more than two engines, $V = \sqrt{X^2 / (n(\min(r,k)-1))}$). The same for design against
   kind is reported beside it.
2. **Fluent word (the primary directional test).** For each swap, the share where the engine's
   lone word makes the passage *more* likely to GPT-2 ($\ell > 0$, exactly as in hypothesis 2).
   Null: the LLM-based engines' share (their swaps pooled) is the same as or lower than
   Parakeet's. Alternative: it is higher. One-sided.
   - Also predicted, one-sided: LLM-based above the encoder-decoders, and the encoder-decoders
     above Parakeet. So the order is LLM-based > encoder-decoder > transducer.
   - Each pair of engines is reported too (two-sided, Holm across the pairs within a data set),
     as description, not as one of the planned tests.
   - The mean of $\ell$ per engine is reported beside the share.
3. **Near-miss spellings ("slips").** The share of an engine's spots that are not a word, one
   letter off, or one steno key off. Null: Parakeet's share is the same as or lower than the
   LLM-based engines' (pooled). Alternative: Parakeet's is higher, because its weak internal
   language model makes it follow the sounds, so its wrong words are more often non-words or
   near-spellings. One-sided. The share is of all the engine's spots, as in hypothesis 2; the
   share of swaps only is reported beside it.

Each engine's share of each kind, of slips, and of omitted and added words is reported for
every data set.

**Which data set counts.** The Supreme Court is the main test, as before. CORAAL, EdAcc and
Earnings-22 are replications, and each planned p-value gets Holm's correction across the four.
Supported if, on the Supreme Court, the LLM-based engines' fluent-word share beats Parakeet's
and Parakeet's slip share beats theirs, each at p < 0.05 after Holm.

**EdAcc's extra check, within a design.** Only EdAcc has two or more engines of a design:
Whisper and Canary (encoder-decoders), Qwen3, Nemotron and Granite (LLM-based). If design drives
the kind of error, engines of the same design should be more alike than engines of different
designs. Tested by a chi-square of engine against kind among Whisper and Canary only, and among
the three LLM-based engines only (same within-recording shuffles), and their V set beside the V
between designs. Fluent-word and slip shares are also compared within each design. This is
description of a small data set (76 recordings), not a planned test with a pass mark.

### The big caveat: one transducer

Outside EdAcc the transducer group is one engine, and even on EdAcc it is. So "transducer
against LLM-based" can't be told apart from "Parakeet against the rest": its training data
(the same Granary mix as Canary, then fine-tuned on 7,500 hours of human transcripts), its size
(0.6B) and its maker's choices all ride along with its design. A difference found here is a
difference between Parakeet and the others, consistent with design or not; it is not proof that
the design caused it. The LLM-based group has the same problem on a smaller scale (three
engines from three makers, trained differently).

**A smaller bias than hypothesis 2's.** In hypothesis 2 a record spot was one where most
engines disagree with the record, so the engines' shared errors were blamed on the record. Here
every spot is one engine against a majority that includes the record and the other engines.
The lone engine is much more likely to be the wrong one, so these presumed errors are closer to
real ones. Spots where the engine is right and everyone else wrong exist but should be rare.

**Spots per recording are not equal across engines.** An engine that differs more often has
more spots. The shares are per engine, so this doesn't tilt them, but pooled LLM-based shares
weight each LLM engine by its number of spots.

### New and old

Some of this has already been seen, so it can't count as a fresh test:

- The number of cleaned spots per engine (the table above).
- `findings/smoothing/README.md` (text only, all differences, not these cleaned spots): Parakeet's
  differences hold a non-word 6.3% of the time against 1.4-2.5% for the other engines, and Sonnet
  calls Parakeet's differing words "garbled" far more often (38% against 14% for Qwen3). That is
  the reason for the slip prediction, so the slip test is close to a confirmation of something
  already seen, on a narrower set of spots.
- The same note found that the LLM-based engines do *not* swap to a more common word more often
  than Parakeet (46-48% against 52%), by word counts. GPT-2's score in its sentence has not been
  looked at per engine, so the fluent-word test is new.
- Hypothesis 2's result pooled the engines; the per-engine and per-design split is new.

**Result (30 Nov 2026): `findings/error-kinds-by-engine/README.md`.** Half supported. Parakeet
stands apart on all four data sets: the LLM-based engines' wrong word is the more likely one
more often than Parakeet's (Supreme Court 42.0% against 33.2%, +8.8 points [+7.3, +10.3], Holm
p = 0.0004), and Parakeet has about twice their slips (14.1% against 7.1%, Holm p = 0.0004).
Both hold on every replication too. But the LLM-based engines are **not** more fluent than the
encoder-decoders: a tie on the Supreme Court (+0.7 points, p = 0.32) and the other way round on
the other three. The mix of kinds differs between engines everywhere (V 0.13-0.18), mostly
omitted against added, which follows each engine's style (Nemotron's verbatim prompt) more than
its design. On EdAcc, engines of one design are not alike: Canary's words are the most fluent of
all (54.7% against Whisper's 41.9%), and the three LLM-based engines' mixes differ more among
themselves (V 0.23) than one engine of each design does (V 0.14). So: "Parakeet against the
rest", which fits its weak language model but can't be separated from its training.

**Correction (30 Nov 2026, same day).** With "one steno key off" taken out of the slips (see
hypothesis 2's correction above), Parakeet's slips against the LLM-based engines' are 8.8%
against 5.3% on the Supreme Court (+3.5 points [+2.8, +4.2]), not 14.1% against 7.1%. Still
Holm p = 0.0004 on all four data sets, so the result stands, at about half the size.

---

## Hypotheses 4 to 7: what a person adds that an engine does not (planned 1 Dec 2026)

Written before any of the numbers below were computed. Noah's aim, in his words: he hopes the
work shows "that stenographers and human transcriptionists really provide value that algorithms
can't". That is a hoped-for answer, so the guards here are stricter than for hypotheses 1 to 3.

### The guards against choosing the answer

- **The list is fixed now.** Four questions, proposed by Claude and chosen by Noah on 1 Dec
  2026, before any was computed. All four are reported whatever they show.
- **Three are tests and one is an estimate.** Hypotheses 4, 5 and 6 each have one main test,
  on the Supreme Court, ending in a one-sided p-value. Holm's correction is applied across
  those three, so the best of them must beat 0.05 / 3 = 0.017. Hypothesis 7 predicts no
  direction, so it gets ranges and no p-value.
- **Half the recordings are held back.** Every recording is put in an "explore" half or a
  "confirm" half at random, within each part of each data set (seed 1201; the list is saved as
  `findings/human-value/halves.csv`). The code, the cut-offs and the judge's question are
  settled on the explore half only. Then the code is committed, and the tests run once on the
  confirm half. The confirm half's result is the result. The explore half's numbers are
  reported beside it, labelled as exploration.
- **Anything changed after the confirm half is opened** is written here as a dated correction,
  as on 30 Nov, and called that.
- **The other three data sets are replications**, with Holm's correction across the three within
  each hypothesis.
- OT2016 (transcribed 24-26 Nov, three engines) is in neither half. It stays untouched as a
  fresh set if a result here needs checking again.

### Shared ground: an error run

Hypotheses 5, 6 and 7 use one unit, found the same way for every transcript, the record and
each engine alike. It widens the meaning study's one-word spot to any length:

- **An engine's run:** a stretch where that engine differs from the record (words swapped, left
  out or added), with matching words either side, while more than half of the *other* engines
  wrote exactly the record over the whole stretch.
- **The record's run:** a stretch where more than half of the engines differ from the record
  *in exactly the same words*, with matching words either side.
- **A shared run** (hypothesis 7): the same, counted by how many engines wrote it.

In both cases a majority agrees word for word and one side stands apart, so the two are found
on the same footing. The length of a run is the larger of the record's words and the other
side's words in it. Left out, for both sides alike: runs with a number in them, runs that cross
from one speaker's turn into the next (overlapping talk), and runs made only of interjections.

**What a run is not.** As in hypothesis 2, the lone side is *presumed* wrong, not heard to be.
A record run may be the engines' shared error, and a few engine runs are the engine being
right. And a record run of several words is often the reporter's editing (a false start left
out), which is house style, not a mistake.

---

### Hypothesis 4: sound-alike words

**Claim.** Where two words sound the same ("comity" / "comedy", "wholly" / "holy"), the sound
can't decide between them; only understanding can. The record picks the word that fits more
often than an engine does.

- Null: the record's rate of wrong sound-alike picks is the same as or higher than the average
  engine's.
- Alternative: the record's is lower.

**The spots.** Places where the record and at least one engine differ by one word, and the two
words have the same pronunciation in the CMU Pronouncing Dictionary (stress ignored) but
different spellings. Names (a capitalised word mid-sentence) are left out, as in the meaning
study. The spot does not have to be a lone one: any disagreement on a sound-alike pair counts,
so nothing is presumed about who is wrong.

**The judge.** Qwen 3.8 (27B, on this laptop, free) reads the passage with the word blanked and
the two candidates in a random order, and answers: the first, the second, "the same word in two
spellings" (for "judgment" / "judgement"), or "can't tell". It never sees which transcript wrote
which. The passage is an engine's words around the spot, as `tools/spot_context.py` builds them
for the listening page, with every other use of either candidate blanked too, so that neither
transcript vouches for itself.

A text judge is fair *here* and was not in the concealment pilot, because for these pairs the
audio holds no information: listening could not settle them either.

**Checking the judge first.** Controls with a known answer: places where the record and every
engine wrote the same word of a sound-alike pair, drawn from the explore half. The judge is
shown the agreed word and its sound-alike and should pick the agreed one. **If it is right on
fewer than 90% of 200 controls, hypothesis 4 is reported as a pilot, not a test.** The controls'
error rate is reported either way, split into common pairs ("their" / "there") and rarer ones.

**Counting.** A transcript's wrong pick is a judged spot where it wrote the word the judge
turned down. "Same word" and "can't tell" count for nobody. Rate: wrong picks per 100,000 record
words, per recording. If there are more spots than the judge can read in about a night, a random
sample is drawn within each data set and weighted back; the sample size is set from the number
of spots (not from any result) and written here before the judge runs.

**The test.** Per recording, the record's rate minus the average engine's. One-sided p from
10,000 sign flips of the per-recording differences (under the null, which side is "the record"
makes no difference within a recording). Range: 95%, resampling recordings 2,000 times. Each
engine's own rate is reported beside it.

**Which way it could go.** Not obvious. The pilot's examples favour the record on legal words.
But the record also wrote "statue" for "statute" and "principal" for "principle", and an engine
with a strong language model is good at exactly this.

**A bias, against the hypothesis.** The judge is a language model too, so it leans toward the
common word, as the engines do. On a rare legal term it may side with the engines wrongly. The
controls measure how often.

**New and old.** Seen: the handful of examples in `findings/concealment/README.md` (comity,
wholly, statue, principal), and that the pilot's judge more often faulted the engines' version
on the Supreme Court. Not seen: any count of sound-alike spots, by side or at all.

---

### Hypothesis 5: engines fail in longer runs

**Claim.** A person's errors are mostly single words. An engine's more often run on for several
words: a garbled stretch, an invented phrase, a loop.

- Null: the record's rate of long runs is the same as or higher than the average engine's.
- Alternative: the record's is lower.

**The measure.** A long run is an error run of three or more words. Rate: long runs per 100,000
record words, per recording. **Runs that only leave words out are not counted in the main
test**, for either side: the audit of 11-14 Nov found many of the engines' skips came from our
own pipeline, and the record's are often editing. That choice works against the hypothesis
(skips are where the engines looked worst). The rate with them counted is reported beside it.

**The test.** As hypothesis 4: per recording, the record's rate minus the average engine's;
one-sided p from 10,000 sign flips; 95% range from resampling recordings. Each engine's rate is
reported, and the whole spread of run lengths (1, 2, 3-5, 6-10, 11+) for every side, with each
side's share of its error words that sit in long runs.

**A bias to keep in mind.** For the record to have a long run, most engines must write the same
several words against it. For an engine to have one, most others must write the record's
several words. Both need a majority to agree word for word, but the engines' agreement with
each other and with the record need not be equally likely. The explore half gives a check: how
often three of four transcripts agree word for word on a three-word stretch when the record is
in the three, against when it is not.

**New and old.** Seen: the record's left-out passages of 3+ words per firm
(`findings/only-one-right/README.md`), the engines' skip counts, and Granite's loops. Not seen:
runs that swap or add words, for either side, or any spread of run lengths.

---

### Hypothesis 6: the record is even across speakers

**Claim.** An engine's accuracy depends on who is speaking (accent, dialect, voice). The record's
depends on it less.

- Null: speakers differ as much in the record's error rate as in the average engine's.
- Alternative: they differ less in the record's.

**The measure.** A unit is one speaker in one recording, with at least 500 record words. For
each unit and each side, error runs (any length, hypothesis 5's) per 1,000 words. How much
speakers differ is the spread of those rates over their mean, after taking out the spread that
chance alone gives small counts (the variance of the rates, less what a Poisson count of that
size would have, then the square root, over the mean). Without that step the side with fewer
errors would look more uneven only because its counts are smaller. The formula goes in
`hypothesis-math.md` before the confirm half runs.

**The test.** The average engine's spread minus the record's, within a data set. Range and
one-sided p from resampling whole recordings 2,000 times (p is the share of resamples where
the difference is zero or below). The Supreme Court is the main test as before, though EdAcc
(accents) and CORAAL (dialect) are where the claim matters most, and they are reported in full.
Described, not tested: the rates by kind of speaker (justices and advocates; CORAAL's
interviewers and interviewees).

**A bias, against the hypothesis.** A hard speaker makes the engines err together, and their
shared errors are counted as the record's runs. That makes the record look as uneven as the
engines.

**New and old.** Seen: nothing by speaker for the record. The engines' higher error rates on
accented and dialect speech are known from the benchmark tables.

---

### Hypothesis 7: engines make the same errors (an estimate, not a test)

**Noah, 1 Dec:** "it could be either spots where the record is wrong or where the engines all
mishear / mistranscribe in the same predictable way."

**Question.** If a second engine checked the first, how many of the first one's errors would it
catch? And where every engine agrees against the record, how often is that the record's error
and how often the engines' shared one?

**Part A, from the text.** For each engine: of the words where it differs from the record, the
share where at least one other engine wrote exactly the same thing, and the share where every
engine did. Beside it, the share that chance would give if the engines erred independently at
their own rates. Ranges from resampling recordings. No p-value: nobody expects independence, so
rejecting it says nothing. The size is the finding: it is the share of an engine's errors that
checking it against another engine cannot catch.

**Part B, who is right when they all agree.** Two estimates, both of the same share:

1. **By ear.** Noah's listening answers (`findings/whose-error/`), each stratum weighted by its
   pool. This is the reference, and it is small.
2. **By the judge, with context.** A random sample of one-word shared runs from the confirm
   half, judged blind by Qwen 3.8 with the text around the spot, as `tools/context_judge.py`
   asked Sonnet. Its answers on the spots Noah has heard give its error rates, and the share is
   corrected for them. Sonnet agreed with Noah on about three in four of these, and Qwen is
   weaker, so this estimate is rough and is labelled so.

Also described: how *predictable* the shared errors are. Of the shared runs, the share whose
exact word pair turns up in three or more recordings, set against the same share for one
engine's lone runs.

**New and old.** Seen: that shared errors exist (`failures/meaning/all-agree.csv`), the pilot's
examples, and Noah's early listening shares. Not seen: any overlap share between engines.

---

### What the explore half settled (1 Dec 2026, before the confirm half was extracted)

The explore half is 369 recordings (Supreme Court 130, CORAAL 137, EdAcc 38, Earnings-22 64);
the confirm half is 361 (128, 134, 38, 61). Changes made while reading the explore half's
output, all before the confirm half existed as files:

- **Speakers, not lines.** CORAAL's record splits one speaker's talk into many lines, and the
  first version counted a line break as a change of speaker (44% of CORAAL's runs flagged). Now
  a run crosses turns only when the speaker changes (22%).
- **Repeats.** The record keeps "there is there is there is" where engines write it once. The
  first rule caught only a single repeat. Now a run that is left out or added counts as a
  repeat when it carries on any repeating pattern with the words beside it
  (`human_value.repeats`).
- **Sound-alike means the main pronunciation.** The dictionary lists reduced forms ("are" and
  "or" both as "er"), which are not alike in careful speech. Only each word's first
  pronunciation is used, and single letters are left out ("u" / "you").
- **The judge reads every spot.** The explore half has 1,281 disputed sound-alike spots after
  names are left out, and the judge takes about 5 seconds each with its thinking off. So the
  confirm half's spots are all judged, with no sample and no weights. Thinking is off for every
  set: the first 30 controls came out 28 right that way, and it is seven times faster.
- **Scoring the controls.** Right means the judge picked the agreed word; wrong means it picked
  the sound-alike. The 90% bar is right / (right + wrong). "Same word" and "can't tell" are
  reported, not scored. (Written after 30 of the 200 controls had been read.)
- **Reported beside hypothesis 4's main rate:** the rate with each pair counted once per
  recording (one case said "seamen" 53 times), and the rate without the data set's commonest
  pair ("counsel" / "council" is 170 of the Supreme Court's 733 explore spots).
- **Hypothesis 7, part B:** the judged sample is 400 one-word record runs from the confirm
  half, drawn across the data sets in proportion to their numbers.

**What the explore half showed, said plainly.** Claude ran the tests on the explore half to
check the code, so their direction there is known. Hypothesis 5 as planned went *against* the
claim on all four data sets (Supreme Court: 15.2 long runs per 100,000 words for the record,
11.4 for the average engine). Hypothesis 6 went against it on the Supreme Court and for it on
EdAcc. Hypothesis 4 had no judged spots yet. **The main tests were not changed in response.**
One description was added after seeing this: each side's long runs split by kind (swapped,
added, left out), because the kinds do not mean the same thing on each side. On the Supreme Court
about half of the record's long runs are swaps (8.2 per 100,000 words) and nearly half are
words the record has that most engines lack (7.0), which is more likely a reporter keeping a
false start than inventing words. Whisper's long runs are mostly words left out (62 per
100,000). That table explains the result; it is not a second try at the test.

### Results (1 Dec 2026, confirm half): `findings/human-value/README.md`

One of the three planned tests came out as predicted. The confirm half was run once.

| Hypothesis | Supreme Court, the main test | p | Holm (3 tests) | Verdict |
|---|---|---|---|---|
| 4 Sound-alike words | wrong picks per 100,000 words: record 4.8, average engine 11.6; 2.4 times [1.9, 3.1] | 0.0001 | 0.0003 | **Supported** |
| 5 Long runs | long runs per 100,000 words: record 16.0, average engine 12.6; difference -3.8 [-6.6, -1.1] | 0.998 | 1.00 | Not supported; the other way |
| 6 Even across speakers | spread: record 0.52, average engine 0.40; difference -0.12 [-0.19, -0.06] | 1.00 | 1.00 | Not supported; the other way |

- **Hypothesis 4.** The judge passed its check first (175 right, 8 wrong of the 183 controls it
  decided: 95.6%). The Supreme Court result holds with each pair counted once per recording
  (3.9 against 7.5) and without "counsel" / "council" (4.8 against 8.9). **The replications do
  not agree:** CORAAL 16.4 against 10.6 and Earnings-22 15.4 against 9.4, both the other way
  with ranges that exclude zero; EdAcc a tie. So it is a finding about the Court's reporters on
  legal speech, not about human transcribers in general. The judge also took sides on spelling
  pairs ("adviser" / "advisor", "dyke" / "dike") that it should have called the same word.
- **Hypothesis 5.** The other three data sets go the same way as the Supreme Court, more
  strongly. With left-out runs counted the Supreme Court flips (19.1 against 29.4, p 0.0001),
  but that is Whisper's skips (52 per 100,000 words) and it holds on no other data set.
- **Hypothesis 6.** EdAcc goes the predicted way: 0.27 against 0.35, difference +0.08 [0.03,
  0.12], p 0.001 (Holm across the three replications 0.003), and the same on the explore half.
  CORAAL is a tie; Earnings-22 leans the other way.
- **Hypothesis 7, part A.** On the Supreme Court, where one engine differs from the record
  another engine differs at the same word 70-88% of the time (14% by chance), wrote exactly the
  same thing 49-63% of the time, and all four did 16-22% of the time.
- **Hypothesis 7, part B.** By ear the estimate can't be used: 5 of the ordinary pool's spots
  are heard. The judge agrees with Noah's ear on 40 of 49 settled spots. On 400 confirm-half
  spots where the record stands alone on one word it called 54% the record's error; corrected
  for its own mistakes, 53% [20%, 72%]. By kind: 85% where the record lacks a word, 25% where
  the record has a word the engines lack, 61% for swaps. It leans against the record on names
  ("Matrixx", "Bloate"), which this sample did not leave out.

**Not done as planned:** the 60-spot explore-half pilot of the sound-alike judge was skipped,
since the controls already showed the question worked.

### Order, cost, and where it goes

1. `tools/human_value.py` walks the line-ups once and writes the runs, the sound-alike spots and
   the per-speaker counts for one half at a time into `findings/human-value/`. Processor only.
2. Explore half: settle the code and the judge's question; run the controls.
3. Commit. Then the confirm half, once.
4. One notebook per hypothesis in `notebooks/`, reading only `findings/human-value/`, so each
   runs on either laptop.

The judge's runs need the graphics card (Qwen 3.8 through Ollama, about 21 of the 24 GB) and no
money. Nothing here is sent to a paid service.

---

## Hypotheses 8 to 13: combining engines, and what stakeholders can use (planned 2 Dec 2026)

Written before any of the numbers below were computed. Noah's aim, in his words: findings
that are "actually useful for decision makers, for court reporters, for court reporting
students", found without choosing the hypothesis after seeing the result. His own question:
"there's no reason to run ASR with one engine exactly. It could be several engines and then
the results somehow get combined."

### The guards against choosing the answer

- **The list is fixed now.** Seven questions, proposed by Claude and chosen by Noah on 2 Dec
  2026, before any was computed. A second Claude agent reviewed the design and cut two of
  Claude's first proposals (see "Cut before the list was fixed"). All seven are reported
  whatever they show.
- **Two are tests, five are estimates, two pieces are descriptions.** Hypotheses 8 and 9
  each have one main test, on the confirm half of the Supreme Court, ending in a one-sided
  p-value. Holm's correction is applied across the two, so the better of them must beat
  0.05 / 2 = 0.025. The correction across both families (4, 5, 6, 8 and 9: five tests) is
  shown beside it. Everything else gets ranges and no p-value.
- **The same halves** (`findings/human-value/halves.csv`, seed 1201). The code, the cut-offs
  and the trust table are settled on the explore half only. Then the code and the table are
  committed, and the confirm half is run once.
- **The confirm half is held back, not unseen.** It was opened on 1 Dec for hypotheses 4 to
  7, and these questions were chosen knowing those results and every recording's error
  rate. No quantity tested here has been computed on it.
- **A fresh term.** After the table is committed, October Term 2018 (71 arguments, Heritage,
  never transcribed) is transcribed with the four engines and the frozen table is scored on
  it once. OT2016 stays in reserve.
- **The other three data sets are replications**, with Holm's correction across the three
  within each hypothesis. Each uses a table learned on its own explore half. EdAcc uses the
  four engines the other data sets have, so the rule is the same shape everywhere.

### Shared ground: slots, and who wrote what

Everything in 8, 9 and 10 is built from the engines' transcripts alone, the way
`tools/crowd.py` builds its vote. Qwen3 is the **pivot**: the transcript the others are
laid against. It is named now, as the engine with the lowest error rate on every data set
in `findings/recordings.csv`.

- A **word slot** is one of Qwen3's words, with what each other engine wrote at that place:
  the same word, another word, or nothing.
- A **gap slot** is a place between two of Qwen3's words where at least one other engine
  wrote something Qwen3 did not. What an engine wrote there is compared whole.
- The **pattern** at a slot is which engines wrote the identical thing and which group, if
  any, wrote nothing. Nothing else goes into it: not the word, not its place, not the time.
- An engine **disputes** a slot when it wrote something different from Qwen3 there.

### Hypothesis 8: a trust rule beats the best single engine

**Claim.** A small table that says whose word to take for each pattern gives a transcript
with a lower error rate than Qwen3 alone. The plain vote lost (see "New and old"), so this
could go either way.

- **Learning the table, explore half only.** For every slot, the record says what belongs
  there, read off Qwen3's own line-up against the record: the record's word where Qwen3 wrote
  the right or a wrong word, nothing where Qwen3 added a word, and the record's words where
  Qwen3 left some out. A group is right at a slot when it wrote exactly that. For each
  pattern, the table names the group that was right most often.
- **The table keeps Qwen3's word unless the case against it is strong.** A pattern overrules
  Qwen3 only if it has at least 500 slots from at least 20 recordings, and the other group
  is right more often than Qwen3's group in at least 97.5% of 2,000 resamplings of
  recordings.
- **Using the table.** Frozen and committed (`findings/combine/table-scotus.csv`). Applying
  it takes the engines' words only; the record is not read.
- **The test.** In each confirm-half recording, Qwen3's error rate minus the combined
  transcript's, both scored the same way (`crowd.score_tokens`, benchmark rule). H0: the
  combination is no better. H1: it is better. Paired sign flips over recordings, 10,000,
  one-sided; range from 2,000 resamplings of recordings.
- **The smallest gain worth running four engines for,** stated now: 5% fewer errors (a
  relative gain of 0.05 in the pooled error count). A result can be "supported" by the
  p-value and still fall short of this; both are reported.
- **Reported beside it, not tested:** the plain vote on the same recordings; the gain split
  into wrong words, left-out words and added words; how many slots the table changed; and
  hypothesis 8a.

**Hypothesis 8a, an estimate: the ceiling.** The error rate if, at every slot, the right
group were always taken whenever any engine wrote the right thing. No rule can know that
without the record, so this is the most any combination of these four transcripts could
reach, "against the record". Both halves.

### Hypothesis 9: disagreement shows which hearings go badly

**Claim.** How much the other engines dispute Qwen3 in a hearing predicts Qwen3's error
rate on it, with no human transcript needed. For a court: which hearings need a reporter.

- **Measured.** x = the share of Qwen3's slots that at least one other engine disputes
  (disputed word slots plus gap slots, over Qwen3's words). y = Qwen3's error rate.
- **The line** y = a + b x is fitted on the explore half and frozen with the table.
- **The test.** In each confirm-half recording, how far off the line's prediction is,
  against how far off the explore half's average error rate is as a prediction. H0: the
  line is no closer. H1: it is closer. Paired sign flips, one-sided.
- **We expect this to hold;** the size is the finding. Reported with it: the rank
  correlation, the share of the variation the line explains, and the share of the worst
  tenth of hearings that are in the most-disputed fifth.

### Hypothesis 10: disagreement as a proofreading flag (an estimate)

For a reporter or scopist correcting a machine draft: check only where the engines
disagree. Two flags, fixed now: (A) any other engine disputes the slot; (B) at least two
do. For each, on the confirm half of every data set:

- the share of Qwen3's words that are flagged (the work);
- the share of Qwen3's errors against the record that fall on flagged slots (the catch).
  A word the record has that no engine wrote is an error no flag can catch, and counts;
- the error rate in what is left unflagged.

No judge figure: the judged cases in `findings/judge/` were sampled by whether engines
agreed, so "share of serious errors flagged" would follow from the sampling.

### Hypothesis 11: the hard spots hold on terms the model never saw (an estimate)

`findings/error-model/` fitted, on OT2017 with seven engines, how much likelier a word is
to be wrong after a speaker change, near an interruption, and when it is a name or a legal
term. The same model, unchanged, is fitted on OT2010, OT2021 and OT2025 with the four
current engines (word tables rebuilt with `tools/word_table.py`).

**Written prediction.** Together over the three terms, the odds ratios for the first word
after a speaker change, a reporter's dash within two words, and a name are each above 2.
The legal-term ratio is above 1 but below OT2017's 15.8, because the list
(`crowd.LEGAL_TERMS`) was made from terms the engines were already known to mishear.
Each term is shown separately, since OT2010 is another reporting firm.

### Hypothesis 12: a word list for the case (an estimate)

For a reporter, who builds a list of the case's names and terms before a hearing. Of
Qwen3's one-for-one wrong words, what share are the same wrong word for the same record
word at least three times in one recording? Split by whether the record's word looks like
a name (`crowd.looks_like_a_name`). The other engines are shown beside Qwen3. Confirm half.

### Hypothesis 13: engines at certification speeds (an estimate)

For students. NCRA's skills tests are dictated at 180, 200 and 225 words a minute for the
Registered Professional Reporter, and 200, 240 and 260 for the Registered Merit Reporter
(looked up 2 Dec 2026 from state associations and study guides; NCRA's own page was not
found). Bands, fixed now: under 180, 180-200, 200-225, 225-260, over 260 words a minute,
by the word table's `local_rate` (words per second within 3 seconds either side). Each
engine's error rate in each band, on the word tables of hypothesis 11 and OT2017's.

Only the engines are measured. The record's errors are found through the engines agreeing
against it, which is not a fair count by speed. And six seconds at 225 words a minute is
not five minutes of dictation at that speed.

### Two descriptions, with no test

- **The accuracy bars vendors advertise.** The share of recordings on which each engine is
  at least 90%, 95% and 98% accurate (FTR's "up to 95%" and "98%", Verbit's "about 90%"
  for its AI alone: `vendor-claims.md`), on the benchmark rule and on the verbatim rule,
  with the whole curve drawn. The bars are the vendors', not ours. These are the open
  engines we ran, not any vendor's product, and it is worded that way.
- **Are the engines the same kind of product?** One table in `findings/models/`: size,
  design, what its maker says it is for, speed, cost and error rate.

### Cut before the list was fixed

- **Fatigue** (the record's errors rise late in an argument). The record's errors are only
  found where engines agree against it, and that changes over an argument for its own
  reasons. The published record is also edited afterwards, so no result could be read.
- **Share of serious errors a flag catches**, from the existing judge verdicts: circular,
  as under hypothesis 10.

### New and old

- **Seen:** the plain vote lost on OT2017 with seven engines (5.0-6.4% against Qwen3's
  4.5%) and on EdAcc. Every recording's error rate. Hypothesis 7: another engine differs at
  the same word 70-88% of the time, so most of an engine's errors are disputed by
  someone; hypothesis 10 adds the work it costs and what is left. The OT2017 odds ratios,
  with three of today's four engines among the seven.
- **New:** any rule that weighs the engines; the ceiling for the four-engine line-up; a
  prediction per hearing; the hard spots outside OT2017; repeated wrong words; error rate
  by speed band; the accuracy bars.

### Limits known in advance

- **The record is the yardstick, and it is sometimes wrong.** Where most engines agree
  against the record, the record is at fault roughly half the time (hypothesis 7). A rule
  that follows the engines there is marked down for being right. If the result calls for
  it, Qwen 3.8 judges 200 slots the table changed (the question in
  `tools/human_value_judge.py`), labelled exploration.
- **The table can learn the reporter's style** (keeping or dropping repeated words) rather
  than what was said. The split into wrong, left-out and added words is there to show it.
- **A small leak.** `lineup.line_up` settles spellings ("e mails" / "emails") with a word
  list that includes the record's words. Qwen3 and the combination are affected alike.
- **Scored on the benchmark rule.** The combined transcript is lower-case words with no
  punctuation, not a usable record.

### What the explore half settled (2 Dec 2026, before the confirm half was run)

The plan was committed first (8c3e4ac). Nothing in the rule, the cut-offs, the flags or the
tests was changed while reading the explore half's output. What was settled:

- **The pattern is written as four characters,** one per engine in the order Qwen3, Whisper,
  Parakeet, Nemotron. Engines that wrote the identical thing share a letter and "-" means
  nothing was written: "ABBB" is the other three agreeing against Qwen3. Four engines give 51
  patterns that occur (37 at a word, 14 at a gap).
- **The tables** (`findings/combine/table-<data set>.csv`). The Supreme Court's overrules
  Qwen3 in 6 patterns: the other three agree against it (ABBB: the three matched the record
  in 54% of 2,986 slots, Qwen3 in 20%), Whisper and Nemotron agree against Qwen3 and Parakeet
  (ABAB), two agree and one differs (ABCB), all four differ (ABCD, where it takes
  Nemotron's), and two kinds of gap (all three others added the same words; Whisper and
  Nemotron did). CORAAL's overrules in 7, Earnings-22's in 4, EdAcc's in 2.
- **Hypothesis 12 is counted from the line-ups,** not from `runs-confirm.csv.gz` as first
  thought: that file keeps no capital letters, so it cannot tell a name. Written into the
  plan before anything was counted.
- **`crowd.vote` was split** into `crowd.columns` and the vote. Its output is unchanged on 8
  explore recordings with two pivots each.
- **Checks.** Qwen3's errors counted slot by slot equal its scored errors in all 369 explore
  recordings, and its error rates match `findings/recordings.csv`.

**What the explore half showed, said plainly.** Claude ran everything on the explore half to
check the code, so the direction there is known. These figures score the table and the line
on the recordings they were learned from, which flatters both.

- Hypothesis 8: Supreme Court 4.06% for Qwen3 alone, 3.78% combined (6.8% fewer errors),
  better in all 130 recordings. CORAAL 8.2% fewer, Earnings-22 8.7%, EdAcc 2.6%.
- **The plain vote also beats Qwen3 here**, which it did not in October with seven engines:
  3.85% on the Supreme Court. With four engines a two-against-two tie keeps Qwen3's word. On
  EdAcc and Earnings-22 the vote beats the table too, because few patterns there reach 500
  slots. The plain vote learns nothing, so its figure is not flattered; it is still not the
  planned test. **The rule was not changed in response.**
- Hypothesis 8a: the ceiling is 2.54% on the Supreme Court, 37% fewer errors than Qwen3.
- Hypothesis 9: rank correlation 0.79 on the Supreme Court; the line is off by 0.49 points
  where the average is off by 0.87.
- Hypothesis 10: flag A covers 5.9% of Qwen3's words and 61% of its errors on the Supreme
  Court; flag B 2.4% and 38%.
- Hypothesis 12: 24% of Qwen3's wrong words on the Supreme Court are a pair repeated three
  or more times in the recording; 52% for names ("tamerlan" / "tamerlin" 55 times).

### Results (2 Dec 2026, confirm half): `findings/combine/README.md`

One of the two planned tests came out as predicted. The confirm half was run once, after the
code, the tables and the line were committed (f99f024).

| Hypothesis | Supreme Court, the main test | p | Holm (2 tests) | Verdict |
|---|---|---|---|---|
| 8 Trust rule | errors per 100 words: Qwen3 alone 4.18, combined 3.90; difference 0.28 [0.26, 0.31]; 6.7% fewer errors [6.1%, 7.2%] | 0.0001 | 0.0002 | **Supported**, and above the 5% set beforehand |
| 9 Hard hearings | off by, in points of error rate: the average 0.83, the line 0.86; difference -0.03 [-0.31, 0.21] | 0.58 | 0.58 | Not supported |

Holm across both families (4, 5, 6, 8, 9): hypothesis 4 at 0.0005 and hypothesis 8 at 0.0005
(each 0.0001, the smallest 10,000 sign flips can give, times five); the other three stay
unsupported.

- **Hypothesis 8.** The combination was better in all 128 confirm-half arguments. It has
  fewer wrong words (1.16 to 1.00 per 100) and fewer left-out words (2.27 to 2.12), and
  slightly more added words (0.75 to 0.78). The table changed 5.4 slots in every 1,000 of
  Qwen3's words. **The replications agree:** CORAAL 12.50 to 11.46 (8.4% fewer [8.0%, 8.9%]),
  Earnings-22 11.19 to 10.10 (9.7% fewer [3.7%, 16.5%]), EdAcc 11.05 to 10.75 (2.7% fewer
  [2.2%, 3.2%]); each p 0.0001, Holm across the three 0.0003. EdAcc's gain is below the 5%.
- **The plain vote, beside it.** Supreme Court 3.99 (4.3% fewer errors than Qwen3 [3.3%,
  5.7%]), so the table beats the vote there. On EdAcc (10.51, 4.9% fewer) and Earnings-22
  (9.72, 13.2% fewer) the vote beats the table: with 38 and 64 explore recordings few
  patterns reach 500 slots, so the table changes little. The vote leaves out more words than
  Qwen3 on the Supreme Court (2.49 against 2.27 per 100) and adds fewer (0.55 against 0.75).
- **Hypothesis 8a, the ceiling.** Supreme Court 2.67 [2.55, 2.80]: 36% fewer errors than
  Qwen3 [35%, 37%]. CORAAL 9.13 (27% fewer), EdAcc 8.21 (26%), Earnings-22 7.72 (31%). The
  table gets about a fifth of the way from Qwen3 to the ceiling on the Supreme Court.
- **Hypothesis 9.** The claim was written as "we expect this to hold", and on the Supreme
  Court it did not. The rank correlation is there (0.63 [0.47, 0.74]), and 7 of the 13 worst
  hearings are in the most-disputed fifth, but the line's guesses are no closer than the
  average. **The replications go the predicted way:** CORAAL off by 1.48 against 4.28 (p
  0.0001), EdAcc 1.13 against 3.07 (0.0001), Earnings-22 3.60 against 6.55 (0.003); Holm
  across the three 0.0003, 0.0003, 0.003. Those data sets have error rates spread from a
  few percent to over 30; the Supreme Court's sit between 2.4 and 9.1.
- **Why hypothesis 9 failed on the Supreme Court, looked at afterwards.** In three
  confirm-half arguments (20-1143, 21-439, 10-76) between 19% and 24% of slots were disputed,
  where the explore half's highest was 11%. Qwen3's error rate on them was ordinary (3.0 to
  4.1). Nemotron left out 1,300 to 2,200 words in each (error rates 16% to 22%), and "any
  other engine differs" counts one engine's breakdown as a dispute. The line predicted 11%
  to 14% for those three. Without them it is off by 0.67 against 0.83, and it is closer than
  the average in 76 of the 128. This explains the result; it is not a second try at it.
  These are a known failure of Nemotron on long pieces (`findings/nemotron/README.md`). All
  four Supreme Court arguments where Nemotron leaves out 5 points more of the record than the
  other engines' median are in the confirm half (25-332 is the fourth) and none in the explore
  half, so the line was fitted without one.
- **Hypothesis 10.** Flag A (any other engine differs) marks 6.5% of Qwen3's words [6.1%,
  7.0%] on the Supreme Court and holds 59.5% of its errors [58.4%, 60.7%]. What is left
  unflagged has 1.84 errors per 100 words [1.75, 1.93], against 4.24 overall. Flag B (at
  least two differ) marks 2.4% and holds 37.3% [36.1%, 38.6%], leaving 2.72. So **about four
  in ten of the best engine's errors sit where no other engine disagrees with it**, and
  cross-checking engines cannot find them. The other data sets: flag A marks 11% to 13% of
  the words and holds 55% to 60% of the errors.
- **Hypothesis 12.** 23.5% of Qwen3's one-for-one wrong words on the Supreme Court [21.1%,
  25.8%] are the same wrong word for the same record word three or more times in one
  argument: 52% of the wrong words that are names, 15% of the rest. "Gingles" written
  "jingles" 74 times, "Bruen" as "bruin" 69, "IEEPA" as "aipa" 68. The other engines: Whisper
  20.6%, Parakeet 20.0%, Nemotron 18.9%. CORAAL 15.5%, Earnings-22 12.4%, EdAcc 8.3%. Some
  repeated pairs are a writing convention rather than a mishearing ("ii" / "2", 34 times in
  09-1533), so the figure is an upper bound on what a word list would fix.

Hypotheses 11 and 13 and the two descriptions: below, as they are finished.

### Correction, 2 Dec 2026: hypothesis 11 was already answered

**Hypothesis 11 is withdrawn as a prediction.** The plan above says the error model was
fitted on OT2017 only and that OT2010, OT2021 and OT2025 "never went into it". That is wrong.
`findings/error-model/three-engines-by-term/` holds the same model fitted on each of the four
terms and on all four together, with Qwen3, Whisper and Parakeet (18 October, refitted 23
October), and its figures are on the site's Supreme Court page. Claude's search before the
plan read only `findings/error-model/README.md`, which describes the OT2017 fit, and found
the by-term folder afterwards, while setting up the word tables. Nothing had been fitted for
hypothesis 11 by then.

What October already showed, so none of it is a new finding here: over all four terms, legal
term 12.2 (9.7-15.3), a reporter's dash within two words 6.3, the first word after a speaker
change 5.6, a name 5.9; each above 2 in every term; the legal-term ratio between 9.2 and 15.1
by term. The "written prediction" above matches a result that already existed, so it
predicted nothing.

What is still done, and how it is labelled:

- The word tables are rebuilt for the four terms with today's four engines (Nemotron added;
  the -reread, -guarded and W1 runs). The October fit is run again on them as **an update of
  a known result**, into `findings/error-model/four-engines-by-term/`. No prediction, no test.
  Done 2 Dec: over all four terms, legal term 10.0 (7.9-12.6), first word after a speaker
  change 5.8, a reporter's dash 5.8, a name 5.6, against October's 12.2, 5.6, 6.3 and 5.9;
  the conditions account for about 78 times as much as the engine (71 in October). Nothing
  moved much. The site still shows October's figures.
- **Hypothesis 13 stands as an estimate, with one thing declared:** the October model
  already has speaking rate in it (odds 1.4 times higher for each extra word per second), so
  the direction is known. The bands at certification speeds are a new way of showing it.

### Hypothesis 13: the engines at certification speeds (2 Dec 2026)

`findings/speed-bands/`, `notebooks/speed-13-certification-speeds.ipynb`. All four Supreme
Court terms, 3.3 million record words, the four engines (word tables rebuilt 2 Dec).

| Words a minute | Share of the words | Qwen3 | Nemotron | Parakeet | Whisper |
|---|---|---|---|---|---|
| under 180 | 39% | 2.2% | 3.0% | 3.3% | 3.8% |
| 180-200 | 16% | 2.5% | 3.2% | 3.5% | 4.1% |
| 200-225 | 21% | 3.2% | 3.8% | 4.2% | 4.8% |
| 225-260 | 13% | 4.5% | 5.0% | 5.6% | 6.2% |
| 260 and over | 10% | 8.2% | 8.6% | 10.0% | 10.2% |

- 61% of the Court's words are at 180 words a minute or faster and 24% at 225 or faster.
  Each engine's error rate is about three to four times higher in the fastest band than the
  slowest (Qwen3 2.17 [2.11, 2.23] to 8.23 [7.90, 8.56]), and the same in every term.
- **A check added after seeing that table: is it speed, or people talking at once?** On calm
  words only (no reporter's dash within two words, more than 10 words from a change of
  speaker; 64% of the words), the rise nearly vanishes: Qwen3 1.13, 1.10, 1.19, 1.28, 1.46
  across the five bands, and every engine under 2% in every band. Only 47% of the words at
  260 and over are calm, against 68% under 180. So the climb is mostly crosstalk and
  turn-taking, not speaking speed. This explains the planned estimate; it was not planned.

### The two descriptions (2 Dec 2026)

- **The accuracy bars vendors advertise** (`findings/accuracy-bars/`,
  `notebooks/accuracy-bars.ipynb`). All 730 recordings, the four main engines, 2,920
  transcripts. On the benchmark rule: 98% is reached by one transcript (Nemotron, one Supreme
  Court argument); 95% by 579; 90% by 1,678. On the Supreme Court 95% is reached on 78% of
  arguments by Qwen3, 57% by Nemotron, 34% by Parakeet and 30% by Whisper. On CORAAL the best
  engine reaches 95% on 6% of interviews and 90% on 34%. Scored as written (2,616
  transcripts, EdAcc left out): 98% and 95% by none, 90% by four; the typical Supreme Court
  argument is 82% to 86% accurate. These are the open engines we ran, not a vendor's product.
- **Are the engines the same kind of product?** (`findings/models/README.md`, first section,
  and `comparable.csv`). No. None is a courtroom product; all are model weights. Parakeet and
  Canary are sold on speed (Parakeet 47 times real time on the laptop, Qwen3 about 5), and
  both NVIDIA cards warn against word-for-word use. Whisper's maker warns against high-risk
  uses. Only IBM say "enterprise", for the least accurate engine. Qwen3 against Parakeet is a
  fair answer to "which should a court run" and not to "is a strong language model better",
  since Parakeet is the only weak-language-model engine and differs in size, training text
  and maker as well.

### Hypothesis 9b: a sturdier measure (added 2 Dec 2026, after the confirm half, before OT2018 exists)

Hypothesis 9 failed because one engine's breakdown counts as a dispute. A measure one engine
cannot move on its own: x = the share of Qwen3's slots that **at least two** other engines
dispute (flag B's words and gaps, over Qwen3's words). The line is fitted on the explore half
(`findings/combine/lines.csv`, flag "two": error rate = 0.78 + 110.9 x on the Supreme Court).

**This was chosen after seeing hypothesis 9's result, so the confirm half cannot test it.**
Its one test is on OT2018, which was not transcribed when this was written: the same paired
sign-flip test as hypothesis 9, one-sided, with its own p-value and no place in the Holm
family above. Its confirm-half figure is reported as exploration. Proposed by Claude; Noah
can strike it before OT2018 is scored.

### Results on October Term 2018, the fresh term (4 Dec 2026)

The 71 arguments of October Term 2018 were transcribed after the trust table and both lines
were committed (f99f024, a4c966d): Qwen3, Whisper W1 and Parakeet on the laptop (2 to 4 Dec),
Nemotron on RunPod (4 Dec, $2.62), each with the settings of the other terms. The frozen
Supreme Court table and lines were applied once (`tools/combine.py apply ot2018`, f0bbf46);
the code had last changed on 2 Dec. Noah did not strike hypothesis 9b beforehand. These are
fresh checks with their own p-values, outside the Holm families above.

| Hypothesis | October Term 2018, 71 arguments | p | Verdict |
|---|---|---|---|
| 8 Trust rule | errors per 100 words: Qwen3 alone 4.07, combined 3.78; difference 0.29 [0.26, 0.32]; 7.1% fewer errors [6.4%, 7.7%] | 0.0001 | **Holds on the fresh term**, above the 5% set beforehand |
| 9 Hard hearings, as planned | off by, in points of error rate: the average 0.64, the line 0.76; difference -0.12 [-0.36, 0.09] | 0.85 | Not supported, again |
| 9b At least two engines dispute | off by: the average 0.64, the line 0.38; difference 0.26 [0.14, 0.37] | 0.0002 | **Supported** on its one test |

- **Hypothesis 8.** The combination was better in all 71 arguments. Wrong words fell from
  1.07 to 0.92 per 100 and left-out words from 2.50 to 2.34; added words went from 0.50 to
  0.52. The table changed 5.5 slots in every 1,000 of Qwen3's words (5.4 on the confirm
  half). The plain vote gave 3.96 (2.7% fewer errors than Qwen3 [1.4%, 3.9%]; better than
  Qwen3 in 50 of 71), so the table beats the vote here as on the confirm half. The ceiling
  is 2.66, 34% fewer errors than Qwen3.
- **Hypothesis 9.** The planned measure fails the same way twice. Its rank correlation with
  Qwen3's error rate is 0.51 [0.30, 0.70] and 2 of the 8 worst arguments are in the
  most-disputed fifth.
- **Hypothesis 9b.** Rank correlation 0.71 [0.52, 0.83]; 7 of the 8 worst arguments are in
  the most-disputed fifth. One test, on one data set, whose error rates span only 2.6% to
  6.2%. It was written after hypothesis 9's failure was seen and before this term existed,
  and it was proposed by Claude.
- **Why 9 failed again, looked at afterwards.** As on the confirm half, the arguments the
  planned measure calls hardest are those where Nemotron alone did badly: 17-1594 has 16% of
  Qwen3's slots disputed, Nemotron at 13.9% errors and Qwen3 at 2.8%. Over the term the
  measure follows Nemotron's error rate (rank correlation 0.79) more than Qwen3's (0.51).
  This explains the result; it is not a further test.
- **The engines on this term**, standard rule after harmonising: Qwen3 4.04%, Parakeet
  5.52%, Nemotron 5.58%, Whisper 5.62% (`findings/harmonise/run-scotus-ot2018-*`). No chunk
  of Qwen3's came out empty, so `-reread` is an unchanged copy; 2 of Nemotron's 133 long
  pieces looped and take the 280 s run's words.
- OT2018 is not in `lineup.PARTS`, so nothing on the site moved. OT2016 is still in reserve.

### Order, cost, and where it goes

1. This plan and the formulas (`hypothesis-math.md`, "Hypotheses 8 to 13"), committed.
2. `tools/combine.py` walks the line-ups and writes into `findings/combine/`. Explore half:
   settle the code, learn the table and the line. The two descriptions have no halves.
3. Commit the code, the table and the line.
4. Then transcribe OT2018: Qwen3, Whisper and Parakeet on the laptop, Nemotron on RunPod
   (about $2 of the approved budget). It is kept out of `lineup.PARTS`, so the site's
   numbers and the halves do not move.
5. The confirm half, once. The word tables and hypotheses 11 and 13.
6. OT2018, once.
7. Notebooks in `notebooks/`, each reading only `findings/`: one each for 8 and 9 whatever
   they show, and for the rest where the result is worth showing (Noah decides).

### Hypothesis 14: a learned model in place of the table (plan, 4 Dec 2026, before anything is counted)

Noah's idea (4 Dec): train a simple model, such as a decision tree, for when to use which
engine, because the tree itself might be informative; also try more complex models that still
do not overfit; do it in its own notebook. The design below is Claude's.

**The claim.** A model that sees more than the agreement pattern makes a combined transcript
with fewer errors than the trust table's.

- **H0:** the model's combined transcript has no fewer errors than the trust table's.
- **H1:** it has fewer.

**The sets, in standard terms.**

| Set | Role | Recordings |
|---|---|---|
| Supreme Court explore half | training, with cross-validation inside it | 130 |
| October Term 2016 | the test, once | 64 |
| Confirm half, October Term 2018 | reported as "already seen", not tests | 128, 71 |

The trust table was learned on the same 130, so the comparison is like for like. Supreme
Court only: the other data sets have no fresh recordings left to test on.

**What the model predicts.** At every slot where the four engines do not all agree, each
different thing written there is a candidate (one of them may be "nothing"). The model gives
each candidate the chance that it is what the record has. The combined transcript takes the
candidate with the highest chance, and keeps Qwen3's unless another beats it by a margin.
Where all four agree nothing changes. Applying the model reads the engines' words and
Qwen3's word times only, never the record.

**What it sees** (fixed now):

- the slot: a word or a gap; how many different things were written; how many engines wrote
  nothing
- the candidate: which of the four engines wrote it, and how many; whether it is "nothing";
  its number of words and letters; whether it has a digit; how common its word is (counted in
  Qwen3's explore-half transcripts); how like Qwen3's word it is, letter for letter
- Qwen3's word there: its letters and how common it is
- the neighbourhood: for each other engine, the share of Qwen3's nearest 50 words it wrote
  the same (an engine that has broken down scores low); how many of the nearest 10 slots are
  disputed; Qwen3's speaking rate over its nearest 20 words
- Not used: speaker changes and the reporter's dashes, because they come from the record.

**The models** (fixed now; scikit-learn, nothing new installed):

1. A shallow decision tree, at most 4 levels, at least 500 candidates in a leaf. This is the
   picture, and its score is reported whatever it is.
2. Logistic regression with a penalty on large weights.
3. A random forest.
4. Gradient-boosted trees (`HistGradientBoostingClassifier`).

**How overfitting is kept out.** Five-fold cross-validation on the explore half with whole
recordings in a fold, so no recording is in both the training and the checking part. The
score is errors per 100 words of the combined transcript. Each model's few settings and the
margin come from a small grid written in the tool before it is run, chosen by that score.
The trust table is relearned inside each fold for the comparison. **The model with the best
cross-validated score is "the model".** It is refitted on the whole explore half, saved, and
committed with its hash before any other set is scored.

**The test.** On October Term 2016, per recording, the table's error rate minus the
model's; the paired sign-flip test of hypothesis 8, one-sided, 10,000 flips. One test, its
own p-value. Beside it: Qwen3 alone, the plain vote, the ceiling and the shallow tree.
**The smallest gain worth the added complexity, set now: 2% fewer errors than the table.**
Below that the verdict is "works, not worth it". Reported whatever it shows.

**Declared as already seen.**

- The table, its six rules and every explore-half count behind them. The table's results on
  the confirm half (6.7% fewer errors than Qwen3) and October Term 2018 (7.1%).
- That Nemotron's breakdowns mislead a count of disputes (hypothesis 9). The neighbourhood
  features are there because of it.
- **October Term 2016 is fresh for this question, not untouched.** It was transcribed on 24
  to 27 Nov by Qwen3, Whisper and Parakeet, and each engine's own error rate on it is known
  (Qwen3 4.32% on the standard rule). It was used once, on 26 Nov, for another question
  (`findings/only-one-right/`, "firm or date"): where three engines agree against the record.
  No combination of engines has been scored on it, the trust table included. Nemotron has not
  been run on it; it will be, on RunPod, after the model is committed (about $2.50, the same
  recipe as the other terms).
- **Its record is Alderson's**, like OT2010 and unlike 2017 to 2025. Where the engines agree
  against it, it leaves out about four times as many words as the later terms (155 against
  about 40 per 100,000). A rule that follows the engines is marked down more there. That
  falls on the table and the model alike.
- The word-frequency list is counted once on the whole explore half, so the folds share it.
  It reads no labels.
- The small leak declared for hypothesis 8 (the line-up's spelling vocabulary) applies.

**Where it goes.** `tools/combine_model.py`; `findings/combine/model/`;
`notebooks/combine-14-learned-model.ipynb`, with the tree drawn. Not the site.

**Order.** This plan, committed. The features and the cross-validation on the explore half.
The chosen model committed. Then Nemotron on OT2016. Then OT2016, once, after Noah has seen
the frozen model.

### Hypothesis 14, before the test (4 Dec 2026): what the training half and the already-seen sets showed

Plan 0284216; tool and grid bd13987; the chosen model frozen at 53cdcc3
(`findings/combine/model/chosen.json`). Notebook: `notebooks/combine-14-learned-model.ipynb`.

- **Training data.** The 130 explore-half arguments have 123,084 disputed slots and 261,399
  candidates; 43% of the candidates are what the record has.
- **Cross-validation** (5 folds of whole arguments; errors per 100 words of the combined
  transcript): Qwen3 alone 4.06; the trust table, relearned in each fold, 3.79; shallow
  decision tree 3.76; logistic regression 3.74; boosted trees 3.69; **random forest 3.68**.
  The forest (300 trees, at least 50 candidates in a leaf, margin 0) is "the model" by the
  plan's rule: 3.0% fewer errors than the table, 9.3% fewer than Qwen3. For every model the
  best margin was zero, the edge of the grid.
- **The shallow tree** (4 levels, 16 leaves) asks whose word it is, how many engines wrote
  it, how common the word is, and how many nearby words are disputed. It never asks which
  engine. It scores about the same as the table.
- **Already-seen sets, scored after the freeze, not tests.** Confirm half: table 3.90, forest
  3.80, 2.6% fewer errors [2.0%, 3.4%], better in 116 of 128 arguments. October Term 2018:
  table 3.78, forest 3.69, 2.5% fewer [2.0%, 2.9%], better in 62 of 71. The shallow tree ties
  with the table on both (0.1% and 0.2% fewer).
- **A check on the new tool:** its figures for Qwen3 and for the table on October Term 2018
  equal `combine.py`'s for every argument.
- The forest's file is 34 MB and stays out of the repository; `combine_model.py fit` rebuilds
  it byte for byte from the seed, and `chosen.json` holds its hash.
- Noah was shown the plan in summary, the cross-validation and these figures, and said
  "proceed" (4 Dec) before October Term 2016 was scored.

### Hypothesis 14, the result (4 Dec 2026): October Term 2016

Nemotron was run on the 64 arguments on RunPod after the model was committed ($2.19, one
Community pod; 7 of its 121 long pieces fell back to the 280 s run; its own error rate 6.87%
on the standard rule). The frozen forest, tree and table were scored once (1b428b7).

| | Errors per 100 words | Against the table | p |
|---|---|---|---|
| Qwen3 alone | 4.34 | | |
| Trust table | 4.12 | | |
| Shallow tree | 4.11 | 0.2% fewer [-0.2%, 0.7%]; better in 34, worse in 28 | 0.15 |
| **The model (random forest)** | **4.06** | **1.4% fewer [1.1%, 1.7%]; better in 52, worse in 9** | **0.0001** |

- **The test: H0 is rejected, and the gain is below the 2% set beforehand.** The model's
  combined transcript has fewer errors than the table's, in 52 of 64 arguments. The plan said
  that under 2% fewer errors than the table the verdict is "works, not worth it"; 1.4% is
  under it, and so is the top of its range. **Verdict: works, not worth the added
  complexity.**
- **The trust table held on a third set** (a description, since hypothesis 8 was tested
  already): 5.0% fewer errors than Qwen3 alone [4.4%, 5.7%], better in all 64. Smaller than
  on the confirm half (6.7%) and October Term 2018 (7.1%), as the plan expected on Alderson's
  transcripts. The forest: 6.3% fewer than Qwen3 [5.7%, 7.0%].
- **The gain over the table shrank from set to set:** 3.0% in cross-validation, 2.6% and
  2.5% on the already-seen sets, 1.4% on the test.
- **The shallow tree** ties with the table everywhere. Its use is as a picture: it counts
  who agrees, favours Qwen3, and adds that a lone engine is least reliable on rare words and
  where many nearby words are disputed. It never asks which engine wrote the word.
- Wrong, left-out and added words per 100 on the test: Qwen3 1.55, 1.63, 1.16; table 1.41,
  1.50, 1.21; forest 1.40, 1.46, 1.21. The forest changes 6.6 slots per 1,000 words, the
  table 5.2.
- For the AI-use statement: Noah proposed a decision tree and stronger models; Claude designed
  the features, the cross-validation and the test, wrote the code and the notebook, and set
  the 2% threshold.

## How serious are the errors? Two measures beside word error rate (plan, 4 Dec 2026, before anything is counted)

Noah's idea (4 Dec): word error rate is a drastic oversimplification. Get the numbers we have
in order (embeddings, a sentence or a paragraph at a time, and negations) and quantify how
substantial the errors are: a simple measure, and a fuller one that takes more factors into
account. Rough, but less of an oversimplification than word error rate. All of it in its own
notebook, which the site can draw on later. The definitions, the sample and the check below are
Claude's.

**These are estimates, not hypothesis tests.** There is one written prediction and no p-value
decides anything. The guards are the usual ones: every definition and cut-off is fixed here,
the fitted part is settled on the explore half and frozen before the confirm part is scored
once, and every result is reported whatever it shows.

### The unit

One sentence of the reference as one engine wrote it: a *sentence pair*. Sentences are the ones
`tools/semantic_distance.py` already makes (ends at . ? ! and at a change of speaker; over 60
words cut near a comma). It is the only unit that covers every word of every recording for
every engine. The four main engines (Qwen3, Whisper, Parakeet, Nemotron) on all four data sets;
Canary and Granite on EdAcc are scored too but are not in the sample below.

### Measure 1, the simple one: changed sentences

A sentence pair is **changed** if any of these holds:

1. the engine wrote nothing for the sentence;
2. the embedding distance between the two versions (EmbeddingGemma, 1 - cosine) is over
   **0.0917**, the line the November pilot set (`findings/semantic/pilot/`); it is not refitted;
3. the two versions differ in a negation word and the NLI model gives a contradiction a chance
   over **0.5**.

Reported per engine and data set, beside word error rate: **changed sentences per 100
sentences** and **per hour of audio**, with a 95% range from resampling recordings. Sentences of
4 or more words are the main figure, since the line was set on sentences like those. Sentences
of 1 to 3 words ("No.", "Correct.") are reported in a row of their own by the same three rules,
because losing one can matter and the November summary left them out.

Nothing is fitted and no language model judges anything, so the measure can be run on any new
transcript for free.

### Measure 2, the fuller one: a severity profile

Every sentence pair with at least one error gets a chance of sitting at each level of the
judges' 0 to 4 scale (`SEVERITY_GUIDE`, `tools/judge_failures.py`): 0 nothing a reader would
care about, 1 a slip a reader would read past, 2 a wrong detail, 3 a wrong fact, 4 reverses or
loses the point. A small model gives the chances from factors that need no judge:

- embedding distance of the sentence, and of the passage around it (below);
- a negation word on one side only; the NLI model's chance of a contradiction;
- a number on one side only; a name on one side only;
- how many words are wrong, how many are missing and how many are extra, and how many of each
  are content words; the sentence's length;
- the engine wrote nothing, or under half the words; the sentence has 1 to 3 words;
- what the failure searches found inside the sentence's time span: an insertion over silence,
  a silent skip, a dialect edit, a breakdown (`findings/failures/*/candidates.csv`);
- the data set.

Not used: which engine wrote it, so that an engine's score comes from what it wrote and not
from its name.

**Models** (fixed now): a decision tree of depth 4 at most with at least 50 sentences in a leaf,
so it can be drawn and read, and a multinomial logistic regression. The choice between them, and
whether the old judged cases are added to the training rows, are settled by 5-fold
cross-validation over whole recordings on the explore half, on weighted log loss. The tree is
drawn in the notebook whichever wins.

**Reported** per engine and data set, with ranges from resampling recordings:

- **the severity profile**: the share of error sentences at each level (the model's chances
  added up, not each sentence's single most likely level, so that rare levels are not lost);
- **serious errors per hour**: sentences at level 3 or 4 per hour of audio. This extends the
  site's existing figure (`tools/site_stats.py`, Sonnet's label on searched-for cases) to every
  sentence;
- **what carries the severity**: the profile split by what is in the sentence (a negation, a
  number, a name, an omission, an insertion, none of these).

### The passage: "a paragraph at a time"

The reference has speaker turns but no paragraphs. A **passage** is a speaker turn, cut at
sentence ends into pieces of at most 150 words. Each passage and the engine's version of it are
embedded the same way as a sentence. It is used as a factor in Measure 2, and each engine's mean
passage distance is reported beside its mean sentence distance, to show whether the unit changes
the picture. The 0.0917 line is not applied to passages: it was set on sentences.

### The sample that checks them

The 39,351 judged cases are the errors our searches went looking for, not a random draw. So a
new sample is drawn from **all** sentence pairs with an error:

- 16 cells (4 data sets x 4 main engines) x 2 halves (`findings/human-value/halves.csv`).
- In each cell and half, 94 sentence pairs from four groups made from the factors alone:
  **A** 22 with a contradiction or a number on one side only; **B** 15 the engine left out
  wholly or mostly; **C** 25 others past the 0.0917 line; **D** 32 the rest. A group with fewer
  takes all it has and the remainder goes to D. About 3,008 in all.
- Each drawn sentence keeps its chance of being drawn, so weighted counts stand for all error
  sentences.
- **Controls:** 100 sentence pairs with no error (25 per data set). Both judges should call
  them "same".
- Sonnet 5.5 and Qwen 3.8 each read every one with the existing meaning question (prompt 0.4):
  the sentence is the marked spot, with the sentences either side as context. Noah approved
  Sonnet's cost on 4 Dec (about $10 to $15; nothing is sent if the printed estimate is over
  $15) and about 18 hours of the graphics card for Qwen.
- **Noah's 100:** 100 of the confirm part (25 per data set, spread over the four groups) are
  written to a file of their own for Noah to rate 0 to 4 from the two texts, later. Claude does
  not read their judge answers one by one before he has rated them.

**The check.** The model is fitted on the explore half with Sonnet's severity as the target,
frozen and committed with its hash, then scored once on the confirm part of the sample:

- how often its most likely level is within one level of Sonnet's, and of Qwen's;
- how well its chance of "serious" separates levels 3 and 4 from the rest (area under the curve);
- its profile for the confirm part against the judged profile of the same sentences;
- how often the two judges agree with each other on the same sentences, as the bar to beat.

The sample also gives an answer with no model in it: the weighted, judged severity profile of
all errors, per data set and engine. Where it and the model's profile differ, both are shown.

For Measure 1 the same confirm sentences show how many of the judges' "changed", "opposite" or
"garbled" sentences it counts, and how many of their "same" or "reworded" it counts by mistake.

### Against word error rate

- Do the engines rank the same way on each measure as on word error rate, in each data set?
- Per recording: the rank correlation of each measure with word error rate.
- Pairs of recordings with word error rates within 0.2 points of each other and the widest
  gap in serious errors per hour, as examples.

**The prediction, written before counting.** Qwen3 is best in every data set on both measures,
as it is on word error rate; and the gaps between engines are wider, as a ratio of worst to
best, on serious errors per hour than on word error rate.

### New and old

- **Seen:** per engine, the sentence distance, the share past the line and the contradiction
  rate for Qwen3, Parakeet and Nemotron (15 Nov, `findings/semantic/`): the prediction comes
  from them. Whisper's are new today (a sub agent is adding them as this is written).
- **Seen:** Sonnet's severity counts and serious errors per hour per engine and data set, on
  the searched-for cases.
- **Seen:** the 0.0917 line and the 0.5 line, set in November on a pilot of 860 pairs.
- **Held back, not unseen:** both halves were opened for hypotheses 4 to 14. No severity
  measure has been computed on either.
- **New:** the sample, the passage embeddings, the model and everything per sentence for
  1-to-3-word sentences.

### Limits known in advance

- Every severity label is a language model reading text. Nothing is heard. Noah's 100 are the
  only human labels, and they are from text too.
- The record is the yardstick and is itself sometimes wrong (hypothesis 7); a sentence where
  the engine is right and the record wrong counts against the engine.
- An old judged case is a label for one spot, attached here to the whole sentence it sits in
  (the highest severity if there are several). The sample's labels are for the whole sentence.
- Severity depends on what is at stake, which mostly follows the data set (Sonnet's `weight`
  answers). The scale here rates the change in what was said, not the stakes.
- Supreme Court October Terms 2016 and 2018 are not in the line-up and are not scored here.

### Details settled when the tool was written (4 Dec 2026, before the sample was drawn)

- **Groups.** A sentence that fits more than one group goes to the first of B (left out wholly or
  mostly), A, C. A left-out sentence has no contradiction score, and its number flag only says
  the reference had a number.
- **The judges' question.** Prompt 0.4's meaning request, word for word, with thinking on and a
  minute of context, as for the 39,351 cases. One thing is added: the follow-up question for a
  whole sentence ("Taken together, what do the engine's differences in the marked sentence do?"),
  because "the engine's word at the spot" does not fit a sentence. A left-out sentence gets the
  existing follow-up for a skip.
- **Names.** A name is a capitalised word that does not start a sentence, on either side, inside a
  stretch that differs. EdAcc's reference is all capitals, so there only the engine's side can
  show one, and an engine that writes no capitals shows none. It is a rough factor.
- **Word counts.** Words swapped, missing and added come from the same alignment the error rate
  uses; content words are the failure searches' (`find_skips.is_content`).
- **The old judged cases.** If cross-validation keeps them, each gets the same weight, and
  together they weigh as much as the sample's explore part.
- **Cross-validation score.** Weighted log loss on the held-out sample sentences only, never on
  the old cases.
- **Passages** are embedded on the graphics card, which is idle, not on the processor: the same
  model and prompt. The 0.0917 line is not applied to them, so the tiny numeric difference
  between the card and the processor does not matter.
- **Seen while testing the tool** (EdAcc only, the first data set the Whisper refresh finished):
  Measure 1 per engine, and each engine's mean sentence and passage distance. On EdAcc Qwen3 is
  lowest on changed sentences, as predicted; Nemotron is second there though third on word error
  rate. Nothing from the other three data sets, and no judged sentence, had been seen.
- A rehearsal of the fitting and checking code ran on EdAcc with made-up severities in a scratch
  folder, to find bugs. Its numbers mean nothing and were not kept.

### Order, tools and where it goes

`tools/severity.py` (new) with `build`, `passages`, `measure1`, `sample`, `fit`, `score` and
`summary`; the big tables stay on `D:/scotus-corpus/experiments/severity/`, the small ones go
to `findings/severity/`; the notebook is `notebooks/error-severity.ipynb` and reads only
`findings/severity/`. Order: this plan committed; the tool and the sample; the judges; the model
fitted on the explore half and frozen; the confirm part scored once; the write-up. Nothing goes
on the site until Noah decides what and under what names.

For the AI-use statement: Noah proposed measuring how substantial errors are with embeddings
and negations, a simple and a fuller measure, and the notebook; Claude proposed the two
definitions, the factors, the sample and the check, and writes the code.

### Severity measures, the results (5 Dec 2026): `findings/severity/README.md`

Notebook: `notebooks/error-severity.ipynb`. Order kept: plan (ef10ad5), tool and details
(c807555), Measure 1 and the sample (6425f27), Sonnet's answers and the frozen model (767213d),
then the confirm part, scored once.

- **The judged sample, no model.** Of 987,291 error sentences, about 61% are level 0, 29% level 1,
  8% level 2 and **2.0% serious** (1.4 to 2.6%): Supreme Court 1.3%, CORAAL 2.1%, EdAcc 1.8%,
  Earnings-22 3.5%.
- **The searches find about a fifth of the serious errors.** By the site's own rule the random
  sample gives about 6.0 serious errors per hour of audio per engine (4.2 to 8.1), against 1.1
  from the searched-for cases (Supreme Court 2.9 against 0.46).
- **Measure 1.** Qwen3 has the fewest changed sentences on all four data sets (level with
  Nemotron on CORAAL). Whisper is last on word error rate on the Supreme Court and Earnings-22
  and second on changed sentences on both. Against Sonnet's labels Measure 1 is rough: it counts
  68% of the changed sentences and 30% of the unchanged, so about half of what it counts is not
  a change of meaning.
- **Measure 2.** Chosen on the explore half: a logistic regression on the sample alone (the old
  searched-for cases made it worse). On the confirm part: within one level of Sonnet 96% (95 to
  97; always-level-0 gets 89%); serious or not, area under the curve 0.90 (0.85 to 0.94); serious
  share 2.2% by the model against 1.7% judged. By the model, serious errors per hour: Supreme
  Court 2.9 to 4.2, EdAcc 6.5 to 8.4, Earnings-22 10.5 to 12.8, CORAAL 17.3 to 21.5, Qwen3 lowest
  on each. The model evens the engines out: in 3 of 16 cells its share is above the judged range.
- **Controls:** all 100 called "same", severity 0.
- **The prediction.** Qwen3 best on both measures everywhere: holds. Wider gaps on serious errors
  per hour than on word error rate: 3 of 4 data sets, not CORAAL. The plan's words "as it is on
  word error rate" were wrong for CORAAL and Earnings-22, where Nemotron leads on word error rate.
- **Still open:** Qwen 3.8's answers on the same sample (running since 5 Dec 00:36, about two days
  on USB-C power), then the judges' agreement as the bar; Noah's 100 ratings; nothing heard.
- **Changed after the plan:** `score` leaves a judge out until it has answered 300 of the
  sentences in question (it crashed on Qwen's first ten answers before printing anything); a
  per-hour table beside the site's searched-for figure was added to `summary` after the confirm
  part was scored, as exploration.

### Level by level: what do the errors at each severity look like? (plan, 5 Dec 2026, before counting)

Noah, after the results: look at the level 4 sentences alone, then 3, 2, 1 and 0, compare them
all, and set 3 and 4 together against 1 and 2. This is a description, not a test, and it was
asked for after the results above were seen.

- **Data:** the 3,008 sampled error sentences with Sonnet's level, weighted as before, both
  halves together (nothing is fitted). No model: the level is the judge's.
- **Groups:** levels 0, 1, 2, 3, 4, then "1 and 2" and "3 and 4".
- **For each group:** how many (sampled, share of all error sentences, per hour of audio, by data
  set); the share of all wrong words that sit in its sentences; sentence length and words wrong,
  missing and added; the share with a negation, a number or a name that differs, left out wholly
  or mostly, a short sentence, past the embedding line, a contradiction, a failure search's find;
  the middle sentence and passage distance; Sonnet's meaning label and follow-up answer; how many
  of the other three main engines also got the sentence wrong; whether Measure 1 counts it.
- **"3 and 4" against "1 and 2":** the difference in each share, with a 95% range from
  resampling whole recordings (2,000 draws, seed 1201). Many comparisons, no correction: read
  the ranges as description.
- **By engine:** the judged shares per engine and data set are already in `judged-profile.csv`.
  With 188 sentences per cell the serious levels are thin there, and this does not change that.
- **Already seen:** the weighted share at each level overall and by data set; which factors the
  frozen model leans on; "what carries the severity" from the model. Not seen: how many sampled
  sentences sit at each level, or any factor by judged level.
- **Limits:** level 4 is 0.15% of error sentences, so the sample holds few of them and most of
  those come from the groups drawn for a contradiction or a number. Sonnet's level is a reading
  of text with a minute of context; a different amount of context could move it (next section).

`python tools/severity.py levels` writes `levels.csv`, `levels-34-against-12.csv` and
`levels-examples.csv` in `findings/severity/`.

### Level by level, the results (5 Dec 2026)

Tables in `findings/severity/levels*.csv`, write-up in its README and the notebook.

- Sampled per level: 1,350 / 1,049 / 434 / 151 / 24. Level 0 and 1 sentences hold 81% of the wrong
  words; serious ones 5%.
- Level 4 is almost only negations (91%; 93% called "opposite"). Level 3 is a mix of negations
  (28%), numbers (22%), names (32%) and garbles (26%).
- Embedding distance rises from level 0 to 2 (0.014, 0.065, 0.151) and then flattens (0.171,
  0.184).
- Against levels 1 and 2, the serious levels have more negations (+27 points, 15 to 42), numbers
  (+16, 9 to 26) and contradictions (+16, 11 to 25), more wrong words (+2.7, 1.5 to 4.1), and
  fewer short sentences (-18, -22 to -13). A name that differs is not clearly more common.
- Short sentences an engine left out are level 0 in 82% of cases and never serious; 68 of 74
  left-out one-word answers are level 0. The scale's own guide says a lost answer can be a 4.
- **Changed after the plan:** the examples are two per data set and level rather than a fixed
  number per level; the count of left-out one-word answers was an extra look, made after the
  tables were read.

### Does the judge's level depend on how much context it gets? (plan, 5 Dec 2026, nothing sent)

Noah: seriousness depends on how much context the judge gets, and in the Supreme Court nearly
everything said on the record is serious. Two separate things are in that.

1. **The amount of text.** Sonnet had a minute. The October pilot (36 cases, Gemma) had the
   severity differ for 12 of 36 between a line and the whole transcript, usually by one step.
2. **The standard.** The scale asks what the error does to the sentence's meaning, not what is at
   stake. The `weight` request (prompt 0.7) asks the second question; it has been asked of the
   searched-for cases only (Supreme Court 89% at the top score, CORAAL 3%).

**The experiment for 1.** 304 judged sentences (`findings/severity/context-sample.csv`): 15 per
data set at each of Sonnet's levels 0 to 3, every level 4 outside Noah's 100 (24), and 10 per data
set of the short sentences an engine left out. Each is asked the same meaning question (prompt
0.4, thinking on, one batch) three ways: `line` (6 words either side), `minute` again, and `whole`
(the minute, with the whole reference transcript first as background).

- **Why the minute again:** the sentences were picked by their level at a minute, so a second
  reading would drift towards the middle with no change at all. Line and whole are compared with
  the repeat, not with the first reading.
- **Counted:** the share whose level differs, and by how much, for line against the repeat, whole
  against the repeat, and the repeat against the first reading (the judge's own wobble); the mean
  level at each size; how many cross the serious line (3 or more) each way; the same for the short
  left-out group by itself and for the Supreme Court by itself. Ranges from resampling recordings.
- **Prediction:** the level differs between line and whole for clearly more sentences than between
  the two minute readings, mostly by one step; the mean level moves by less than 0.2 either way;
  the short left-out sentences are the group that moves most, upwards with more context.
- **Not answered by it:** whether a court's standard would rate differently. That needs the
  `weight` question on the same sentences, or a second scale written for a verbatim record.
- **Cost:** about $6 to $7 at batch prices (3.7 million tokens of whole transcripts). Waits for
  Noah's go-ahead.

### A fact-checking model as a new factor: MiniCheck (plan, 5 Dec 2026, before counting)

Embedding distance stops separating after level 2 (above). MiniCheck
(`lytang/MiniCheck-RoBERTa-large`, Tang, Laban and Durrett 2024) scores from 0 to 1 whether one
text is supported by another. It runs with the packages already installed. Noah said to score the
judged sentences with it.

- **Scored:** the 3,008 sampled sentences and the 100 controls, in two directions: is the
  engine's text supported by the reference (low when the engine changed or added something), and
  is the reference supported by the engine's text (low when the engine lost something). Also the
  lower of the two. Sentences the engine left out wholly have no score.
- **Two forms of the text:** as the judge saw it (capitals and punctuation kept; a side written
  all in capitals is put in lower case), and as embedding distance saw it (lower case, no
  punctuation). The first is the main one, chosen now; the second is reported beside it.
- **Counted:** the middle score at each of Sonnet's levels; how well each score picks levels 3
  and 4 out from level 2, from levels 1 and 2, and from everything else (area under the curve,
  0.5 is a coin toss), beside embedding distance and the NLI contradiction chance, with ranges
  from resampling whole recordings; and, on the explore half only, whether adding the scores to
  the chosen model's factors lowers its cross-validated log loss (same folds, same settings).
- **The frozen model is not changed** and the confirm part is not scored again. If the scores
  help, refitting with them is a new decision.
- **Prediction:** the lower-of-two score picks serious sentences out from level 2 better than
  embedding distance does, and adding the scores lowers the log loss a little.
- **Already seen:** MiniCheck on four test sentences (a negation flip 0.17, "three" to "two" 0.17
  and 0.06, a dropped "uh" 0.98, "intrastate" to "interstate" 0.96). Nothing on the sample.
- **Limits:** the model was trained to check claims against documents, not transcripts against
  transcripts; Sonnet's level is the yardstick, not a person's; one sentence at a time, no context.

`python tools/severity.py minicheck` writes `minicheck-sample.csv`, `minicheck-levels.csv`,
`minicheck-auc.csv` and `minicheck-cv.csv` in `findings/severity/`.

### MiniCheck as a new factor, the results (5 Dec 2026)

- Middle score (lower of the two directions) by Sonnet's level: 0.85, 0.44, 0.09, 0.06, 0.10;
  controls 0.98. Levels 0 to 2 separate; 2 to 4 do not.
- **Prediction, first part: not supported.** Serious from level 2: MiniCheck 0.59 (0.50 to 0.68),
  embedding distance 0.57 (0.47 to 0.67), NLI contradiction 0.63 (0.56 to 0.69).
- **Prediction, second part: holds.** Log loss on the explore half 0.775 to 0.731 with the three
  scores added (0.732 without the embedding distances; 0.859 for the scores alone).
- The text as the judge saw it and the plain text give nearly the same figures.
- **Changed after the plan:** the folds were drawn again from the sample's recordings alone (the
  model selection drew them over the old cases' recordings too), so the baseline is 0.775 and not
  the 0.752 in `cv.csv`. A fourth task, level 2 and up from levels 0 and 1, was added when the
  step was written, before it ran.

### Context and the judge, the results (5 Dec 2026)

Batch `msgbatch_01JNSoY59JXrcEkdrrjXjZCy`, 912 answers, none invalid, $8.45 by the token counts
(the plan said $6 to $7; the whole transcripts were 6.6 million tokens, not 3.7).

- Wobble (two minute readings): 12.5% differ, none by two steps.
- Second minute reading against 6 words: 29% differ; against the whole transcript: 27%; 6 words
  against the whole transcript: 31%. Above the wobble by 16 (10 to 22), 15 (9 to 21) and 19 (13
  to 25) points.
- Mean level 1.67 / 1.70 / 1.52 (6 words / minute / whole). Whole against minute: 60 down, 12 up.
- Serious share weighted back: 2.7% / 2.6% / 2.1%, ranges overlapping. First reading of the same
  sentences: 2.0%.
- Short and left out (40): none serious at any size; mean 0.30 / 0.20 / 0.13.
- **Predictions:** the first two held; the third (short left-out sentences move most, upwards) was
  wrong.
- **Changed after the plan:** "6 words against the whole transcript" was added as a fourth pair;
  the weighted-back serious share and the level-2-or-more share were added when the step was
  written, before the answers were read.

### MiniCheck's two other small models, and the authors' way of joining the texts (plan, 5 Dec 2026, before counting)

Noah asked whether the smaller MiniCheck runs on the processor. It does: the run above was the
smallest of the three small models, on the processor. The two others have not been run:
`lytang/MiniCheck-DeBERTa-v3-Large` (0.4 billion weights) and `lytang/MiniCheck-Flan-T5-Large`
(0.8 billion). The authors report both as more accurate than the RoBERTa one on their own
benchmark (from the model cards; I have not checked the figures). Both load with the packages
already installed. Nothing is installed, and the graphics card is left to Qwen.

Reading the authors' code (`minicheck/inference.py` in `Liyan06/MiniCheck`) for how to load
them showed a **difference in the run above**: they join the two texts into one string with one
separator token, and the run above passed them as a pair, which for RoBERTa puts two separator
tokens between them. For DeBERTa the two ways give the same tokens. Flan-T5 also wants
"predict: " in front, and its answer is read from two entries of its first output step (3 for
not supported, 209 for supported), as in the authors' code.

- **Scored:** the same 3,008 sentences and 100 controls, both directions and the lower of the
  two, the text as the judge saw it (the plain form added nothing above and is dropped). Three
  runs, all joined the authors' way: RoBERTa again, DeBERTa, Flan-T5.
- **Counted:** as above, for each model: the middle score by level; the share under 0.5 by
  level and for the controls; the area under the curve on the same four tasks with ranges; the
  cross-validated log loss on the explore half with that model's three scores added to the
  chosen model's factors (same folds as above). Also how closely the models' scores agree with
  each other (rank correlation), and the log loss with all three models' scores added.
- **The frozen model is not changed**; the confirm part is not scored again.
- **Predictions:**
  1. Joining the texts the authors' way moves RoBERTa's figures little: every area under the
     curve within 0.03 of the run above.
  2. Neither sibling clearly picks serious sentences out from level 2: both stay under 0.68,
     the top of RoBERTa's range. My reason: a level 2 error is as "unsupported" as a level 3
     one, so the limit is the question the model answers, not its size.
  3. Flan-T5 gives the lowest log loss of the three when added, but by less than 0.02.
- **Already seen:** everything in the run above (RoBERTa's figures at every level and on every
  task). For the two siblings, nothing: only their tokenizers have been loaded, on one made-up
  sentence pair, with no scores.
- **Limits:** as above. Three models from one training recipe are not three independent checks.

`python tools/severity.py minicheck-models` writes `minicheck-sample-<model>.csv`,
`minicheck-models-levels.csv`, `minicheck-models-auc.csv` and `minicheck-models-cv.csv` in
`findings/severity/`.

### MiniCheck's two other small models, the results (5 Dec 2026)

All three ran on the processor: about 3, 3.6 and 4.3 minutes a pass (RoBERTa, DeBERTa, Flan-T5),
25 minutes in all. Figures are for the lower of the two directions unless said.

- Serious from level 2 (area under the curve): RoBERTa as first run 0.59 (0.50 to 0.68); RoBERTa
  joined the authors' way 0.63 (0.55 to 0.71); DeBERTa 0.61 (0.53 to 0.69); Flan-T5 0.68 (0.60 to
  0.76), and 0.70 (0.62 to 0.78) for its "reference supported by the engine's text" direction.
- Serious from everything else: 0.87, 0.89, 0.88, 0.91. Level 2 and up from levels 0 and 1: 0.86,
  0.87, 0.85, 0.85.
- Log loss on the explore half with the scores added (0.775 without): 0.731, 0.728, 0.766, 0.762;
  all three models together 0.744.
- Sentences with no error (100 controls) scored under 0.5: 4, 2, 46, 26. Of the 40 controls whose
  two texts are identical: 0, 0, 10, 9.
- Rank correlation of the scores: RoBERTa's two ways of joining 0.985; between models 0.67 to 0.73.
- **Prediction 1 (the authors' way of joining moves RoBERTa within 0.03): not held on the hardest
  task.** Serious from level 2 rose by 0.039 (lower score) and 0.035 (reference supported); the
  other tasks moved by 0.03 or less. Every figure moved up.
- **Prediction 2 (neither sibling reaches 0.68 on serious from level 2): held for DeBERTa, not for
  Flan-T5**, which is at 0.681. Its lead over embedding distance is clear, +0.11 (0.01 to 0.22);
  its lead over RoBERTa, +0.05 (-0.04 to 0.15), and over the NLI contradiction chance, +0.06
  (-0.03 to 0.15), is not.
- **Prediction 3 (Flan-T5 gives the lowest log loss): wrong.** RoBERTa does. The two siblings
  barely help the model.
- **Why the siblings help the model less:** they score short fragments low even when nothing is
  wrong ("Well," against "Well," is 0.14 from DeBERTa and 0.31 from Flan-T5), so their score
  cannot tell a harmless sentence from a changed one as well as RoBERTa's does.
- **Changed after the plan, after the first results were seen:** the differences between scores
  with ranges (`minicheck-models-differences.csv`) and the count on identical texts
  (`minicheck-models-controls.csv`) were added.
- **The first run's figures stand as written above** but were a little low: its texts were passed
  as a pair, not joined the authors' way. `minicheck-sample-roberta.csv` holds the joined scores.

### Five more checks on the severity work (plans, 7 Dec 2026, before anything is counted)

Noah pasted in research notes on 6 Dec (`research_notes/Capstone research/`) and asked what to do
next about the qualitative impact of errors, and which of it can be done before he rates his 100
sentences. The five plans below are Claude's; Noah has not gone through their details. Plans 3, 4
and 5 run now, on the processor, at no cost. Plan 1 waits for Noah's ratings and plan 2 for the
Qwen judge. All five are estimates and descriptions, not hypothesis tests, and none of them
changes the frozen model.

#### Plan 1. Noah's 100 against the judges (waits for Noah)

- **The sheet:** `findings/severity/noah-100.csv`, drawn on 4 Dec. On 6 Dec, before any rating,
  three optional columns were added: would a reader notice (for level 2 and up), the record looks
  wrong, and notes. Noah sees the two texts in context, with no engine name and no judge's answer.
- **How he rates (added 7 Dec, before any rating):** Noah found the sheet awkward in Excel ("the
  columns are so wide") and asked for a web page. `tools/rate_100.py` shows one sentence at a time
  on this laptop and saves each answer into the same file and columns. It shows the same two
  texts, with no engine name and no judge's answer. It shows two things the sheet did not, both
  Claude's choices: the judge's own guide to the five levels with its examples (and, on CORAAL
  sentences, the judge's note on African American English), so Noah and the judge rate against
  the same words; and the words that differ between the two bracketed stretches, underlined.
- **One sentence is not blind as to the engine (7 Dec).** With 8 rated, Noah asked whether
  sentence 9 (case t00309, Earnings-22) had its two sides swapped: the engine's side had Korean
  and a name, the official side read "presented by from UBS". Claude checked the source files and
  told him: not swapped. The reference has `<unk>` for the Korean and `<inaudible>` for the name,
  and the project drops those marks; the engine wrote both. In answering, Claude named the engine
  (Qwen3) and said Parakeet wrote a similar name there. So for this one sentence Noah knew the
  engine and what the source files hold before he rated it.
- **Stopping early (added 7 Dec, late evening, before anything is counted).** With 27 rated
  (sentences 1 to 27, none skipped), Noah asked whether he may rate fewer than 100: the paper is
  due 13 Dec. Yes, under this rule. The sheet's numbers are in a random order (`severity.py`
  drew it so), so the first N numbers are a fair draw of the 100: each data set already has 6
  to 9 of the first 30 and 7 to 12 of the first 40. Noah rates in number order and skips none,
  and stops where he chooses. He has seen no judge's answer and no result, so where he stops
  cannot depend on them. Claude suggested at least the first 40. The analysis uses sentences 1
  to N, where N is the highest number with every sentence below it rated. A rated sentence above
  a gap is left out and reported. Everything above is counted the same way on N sentences in
  place of 100, and the prediction "within one level for at least 85 of the 100" becomes at
  least 85% of the N. The paper states N. With fewer sentences the ranges are wider, and the
  serious counts (levels 3 and 4) are too few to be more than description.
- **Compared:** Noah's level with Sonnet's first reading of the same sentences, and with Qwen's
  once it has answered all 100.
- **Counted:** the share on the same level and within one level; the 5 by 5 table; Cohen's kappa
  with quadratic weights as the main figure (it respects the order of the levels, needs no new
  package, and for two raters with no gaps it is close to Krippendorff's alpha), with a 95% range
  from resampling the 100 sentences; the mean of Noah's level minus the judge's and how many
  sentences he put higher and lower. Krippendorff's alpha (ordinal) is added beside it if the
  `krippendorff` package is installed by then.
- **Serious (levels 3 and 4):** counts only: both, Noah only, the judge only, and positive
  specific agreement, 2a / (2a + b + c).
- **The bars to compare with:** Sonnet against itself (the two one-minute readings of the 264
  context sentences, same statistics) and Sonnet against Qwen on the same 100.
- **The optional columns, as description:** among sentences Noah rates 2 or more, the share a
  reader would notice; Noah's "record looks wrong" marks beside Sonnet's `reference_doubt`.
- **Predictions (Claude's):** within one level for at least 85 of the 100; quadratic kappa
  between 0.5 and 0.75; Noah rates sentences an engine left out wholly higher than Sonnet does
  (the 5 Dec results flagged lost one-word answers as a place a court reporter would disagree).
- **Not weighted back.** The 100 are 6 or 7 from each sample group in each data set, so they hold
  more serious sentences than a random draw; the figures describe these 100, not all errors.
- **What it is:** one expert, who is also the study's author, against a language model. Not
  human consensus. He knows the study's aims; he does not know the judges' answers.
- **Already seen by Claude:** on 6 Dec, in total only, how many of the 100 Sonnet put at level 2
  and at serious, to tell whether the sheet can say anything about "serious". The counts are not
  written here, so that Noah does not see them before he rates. No answer was read one by one.
- **Finished, and two decisions before counting (8 Dec 2026).** Noah: "I rated or passed on all
  100. A handful, I couldn't rate." Nothing below has been counted against the judges yet.
  - **Rated twice.** Sentences 28 to 35 were answered on the phone page (evening of 7 Dec) and
    again on the laptop page later; the merge tool would have let the phone's answer win. Claude
    compared the two by sentence number only, with no level shown to Noah: the level differs on 28,
    29, 31, 32 and 34; 33 is the same; 30 has a level on the phone only and 35 on neither. Noah
    chose: **the laptop answers count**. The phone answers are kept in `noah-100-phone.csv` and
    reported as a description of his own second reading, beside Sonnet's 12.5%: on the six sentences
    with a level both times, the share on the same level and within one. Claude knew 5 of 6 differ
    before this was written; it is description only, six sentences, and they were not a planned
    re-reading.
  - **Could not rate.** 30, 35, 87 and 93 have no level, each with a note (on 30 and 35, "looks like
    a bug in comparison"). The stopping rule above was written for stopping early; read literally it
    would end the analysis at 29. Noah chose: **leave the four out, count the other 96** and list the
    four with his notes. So N = 96, and the prediction is within one level for at least 85% of the 96
    (82 sentences). Whether the four are our pipeline's bugs is looked at separately.
  - The comparison is `tools/severity_checks.py noah`, written after this entry; it prints totals,
    tables and ranges, never a sentence's levels.
- **Result (8 Dec 2026, run once; `findings/severity/noah-vs-judges.csv`, `noah-vs-judges-tables.csv`).**
  On 96 sentences:

  | Comparison | Sentences | Same level | Within one | Quadratic kappa (95%) | Mean first minus second |
  |---|---|---|---|---|---|
  | Noah against Sonnet | 96 | 42% | 79% | 0.50 (0.36 to 0.61) | +0.74 (Noah higher on 51, lower on 5) |
  | Noah against Qwen | 96 | 46% | 80% | 0.56 (0.42 to 0.67) | +0.47 (higher on 40, lower on 12) |
  | Sonnet against Qwen, same 96 | 96 | 69% | 98% | 0.81 (0.72 to 0.87) | -0.27 |
  | Sonnet against itself (context sample) | 264 | 88% | 100% | 0.96 (0.95 to 0.97) | +0.03 |

  - **Prediction 1 fails:** within one level of Sonnet on 76 of 96 (79%), short of 85% (82). Of
    Qwen, 80%.
  - **Prediction 2 fails narrowly for Sonnet, holds for Qwen:** kappa 0.495 against the 0.5 to 0.75
    band (its range runs 0.36 to 0.61); Qwen 0.56.
  - **Prediction 3 holds as worded, but not in spirit:** on the 18 sentences the engine left out
    wholly, Noah is +0.44 of a level above Sonnet, but on the other 78 he is +0.81. He rates nearly
    everything higher than Sonnet; the left-out sentences are not where they differ most.
  - **Serious (levels 3 and 4):** Noah 24, Sonnet 7, both 5; positive specific agreement 0.32
    (Qwen 0.36). The judges against each other: 0.75.
  - **By data set**, within one of Sonnet: Supreme Court 88%, EdAcc 88%, CORAAL 83%, Earnings-22 55%.
  - **The optional columns:** of 45 sentences Noah rated 2 or more, he said a reader would notice on
    40 of the 41 he answered. He marked the record wrong on 4; Sonnet's doubt on those: yes 2, maybe
    1, no 1 (on the other 92: no 81, maybe 11).
  - **Noah against himself** (phone, then laptop, a few hours apart): same level on 1 of 6, within
    one on all 6. Six sentences, description only; Sonnet's own figure is 88% the same.
  - **What it means:** the judges agree with each other and with themselves far more than either
    agrees with the one court reporter who rated. He rates higher, most of all at levels 3 and 4,
    so the judges' 2.0% serious share is low by a court reporter's standard, and the judges'
    agreement with each other is not evidence that they match a human expert. One rater, the
    study's author, on 96 sentences not weighted back to all errors.

#### Plan 2. Does the Qwen judge go easier on the Qwen3 engine? (waits for Qwen)

The judge is Qwen 3.8 27B and one of the engines is Qwen3-ASR. Language-model judges are known
to favour text from their own family; nobody seems to have tested it for speech recognition.

- **Rows:** the 3,008 sampled sentences, once both judges have a valid answer for them.
- **Counted:** for each sentence, Qwen's level minus Sonnet's. The figure is the mean of that
  difference on the Qwen3 engine's sentences minus its mean on the other three main engines'
  sentences, with a range from resampling whole recordings. Below zero means the Qwen judge is
  more lenient on its own family's engine than Sonnet is. Also: the same figure within each of
  Sonnet's levels and then averaged (so a different mix of errors does not pass for leniency),
  and per data set as description.
- **Prediction (Claude's):** no difference: the range includes zero and the figure is within
  0.1 of a level. The judge sees text only and no engine name.
- **Limits:** Sonnet is the yardstick, so a Sonnet leaning toward or against Qwen3's kind of
  error would look the same. One sample, one prompt.
- **Result (7 Dec 2026, evening; `python tools/severity.py own-family`,
  `findings/severity/judge-own-family.csv`).** The Qwen judge finished all 3,108 at 17:01; all
  3,008 sampled sentences have a valid answer from both judges. Qwen rates higher than Sonnet
  on every engine: by 0.30 of a level on Qwen3's sentences and 0.25 on the other three's. The
  figure is **+0.043 (95% range -0.004 to +0.093)**; within Sonnet's levels, +0.037 (-0.009 to
  +0.085). **The prediction holds:** the range includes zero and the figure is within 0.1. If
  anything Qwen is a shade harsher on its own family's engine, not easier. Per data set, as
  description: Supreme Court -0.004, CORAAL +0.060, EdAcc +0.012, Earnings-22 +0.105 (range
  +0.005 to +0.208, the only one clear of zero; one of four looks, not a test).
  Means are plain, not weighted by the sample's chances, as the plan says.

#### Plan 3. HATS-en: do our measures pick the transcript people picked? (the free part, now)

HATS-en (Sharma and others 2026; `datasets/hats-en.md`) has 1,000 comparisons: a reference
sentence, two faulty transcripts and three people's votes for the better one. It is the only
check against people that needs no listening by Noah.

- **Rows:** the 481 comparisons where all three people agree are the main set, as in the paper;
  all 1,000 (majority vote) are reported beside it.
- **How a measure is scored:** it scores each transcript against the reference and picks the
  better one. Agreement is the share of comparisons where it picks the one people picked.
- **Ties:** the paper gives 75.5% for word error rate and 86.3% for character error rate on the
  481. Both are computed first, with a tie counted as wrong and as half. The rule that gives the
  paper's two figures is the main rule for every measure; if neither does, a tie counts half and
  the write-up says the paper's figures were not reproduced. The number of ties is reported.
- **Measures:** word error rate and character error rate (`jiwer`, on the text as given, which
  is lower case with no punctuation); embedding distance (EmbeddingGemma 300M, the STS prompt,
  as in Measure 1); MiniCheck's three small models, each the lower of the two directions, the
  texts joined the authors' way.
- **Ranges:** 2,000 resamples of the comparisons; each measure's difference from word error
  rate and from character error rate on the same resamples.
- **Not run now:** Sonnet and Qwen as judges (Sonnet costs a few dollars and needs Noah's
  go-ahead; Qwen needs the graphics card, which its sentence run has until about 8 Dec), and the
  severity model (its factors come from our alignment and our four data sets, which HATS-en is
  not).
- **Predictions (Claude's):** embedding distance beats word error rate and does not beat
  character error rate, as the paper found for SemDist. MiniCheck (the best of the three) also
  beats word error rate and does not beat character error rate: the errors here are mostly
  misspelled and misheard words, which character error rate forgives.
- **Already seen:** the counts in `datasets/hats-en.md` and the first three rows of the file,
  printed today to see the columns. No measure has been scored on it.
- **Limits:** a choice between two, not a level; read audiobooks and small or old engines; three
  votes a comparison; people were asked about meaning, fluency and ease of reading together.

`python -I tools/severity_checks.py hats <the csv>` writes `hats-en-agreement.csv` and
`hats-en-differences.csv` in `findings/severity/`. The data file stays outside the repository
and the per-comparison scores are not committed (the data's licence is unclear).

#### Plan 4. Plain error rates against the judge's levels (now)

The pasted notes say character error rate is a strong baseline and should be shown. The level by
level work compared embedding distance and MiniCheck with Sonnet's levels but never the plain
error rates of the same sentence.

- **Rows:** the 3,008 judged sentences, weighted back, with ranges from resampling recordings.
- **Scores, for each sentence:** word error rate (wrong, missing and added words over reference
  words), character error rate (`jiwer`, on the lower-case text with no punctuation that
  embedding distance saw), and the plain count of wrong words. A sentence left out wholly has
  both rates at 1.
- **Counted:** the same three areas under the curve as the MiniCheck table (serious against
  level 2; serious against everything else; level 2 and up against levels 0 and 1), for all
  sentences and for those not left out wholly, beside embedding distance and MiniCheck (RoBERTa,
  joined, lower of two) on the same rows.
- **Predictions (Claude's):** no plain rate passes 0.65 at serious against level 2. The count of
  wrong words picks serious sentences out from everything else at 0.75 or better (serious
  sentences were already seen to have about 5.5 wrong words against 1.6 at level 0). Character
  error rate does no better than word error rate here: our errors are mostly whole words, unlike
  HATS-en's misspellings.
- **Limits:** Sonnet's level is the yardstick, not a person's.

`python tools/severity_checks.py baselines` writes `baselines-auc.csv`.

#### Plan 5. A weighted error rate (now)

The standard for live captions (the NER model: Romero-Fresco and Martínez 2015) and LASER
(Parulekar and Jyothi 2025) both turn graded errors into one number by giving each error a
weight. Those are applied error by error, by trained people or a language model. Here the weight
comes from the level of the sentence the wrong word sits in.

- **Definition:** for an engine on a data set, the sum over sentences of (wrong, missing and
  added words in the sentence, times the weight of the sentence's level), over the reference
  words, times 100. With every weight at 1 it is the word error rate as the sentence tables count
  it. It reads as "the part of the word error rate that is left once small errors count for
  less".
- **Three sets of weights for levels 0, 1, 2, 3, 4, fixed now:** caption-style 0, 0.25, 0.5, 1,
  1 (the NER model's minor, standard and serious, with nothing for level 0); LASER-style 0, 0.5,
  1, 1, 1 (its minor and major); serious only 0, 0, 0, 1, 1. The matching of levels to their
  classes is Claude's reading, which is why three are given and none is tuned afterwards.
- **Two sources for the level:** the frozen model's chances on every error sentence (the
  expected weight), per engine and data set, ranges from resampling recordings; and Sonnet's own
  answers on the judged sample, weighted back, per data set with the engines together.
- **Reported:** the weighted rate beside the word error rate and the share of the word error
  rate that survives the weights. Per engine the model's figures are shown with the standing
  caution: their ranges leave out the model's own error and the engines are not ranked by them.
- **Prediction (Claude's):** by the judged sample, between 15% and 30% of the word error rate
  survives the caption-style weights across the four data sets (already seen: 81% of wrong words
  sit in level 0 and 1 sentences and 5% in serious ones).
- **Limits:** a weight per sentence, not per error, so one serious error makes every wrong word
  in its sentence count in full; the levels are a language model's; the caption standard's 98%
  pass mark does not carry over to this number.

`python tools/severity_checks.py weighted` writes `weighted-error-rate.csv`.

### Plans 3, 4 and 5, the results (7 Dec 2026)

Run after the plans were committed (847c841), on the processor. Tables and the full reading:
`findings/severity/README.md`, "Three more checks". Plans 1 and 2 have not run.

- **Plan 3, HATS-en.** With a tie counted as wrong the paper's two figures come out exactly
  (word error rate 75.5%, character error rate 86.3% on the 481), so that is the main rule.
  Embedding distance agrees with people 83.2% of the time and MiniCheck's best (Flan-T5) 83.4%.
  **Both predictions held:** each beats word error rate (by 7.7 points, 4.6 to 11.0, and by 7.9,
  4.0 to 11.9) and neither beats character error rate (3.1 behind, 0.2 to 6.0, and 2.9 behind, 0
  to 5.8).
- **Seen in the results, not planned:** word error rate ties in 72 of the 481. Where it does
  choose, it agrees with people 88.8% of the time, as often as character error rate (89.1%). So
  most of its deficit is ties. The three ways of counting a tie were in the plan's table; reading
  them this way was not a prediction.
- **Plan 4, plain error rates.** A sentence's word or character error rate picks serious
  sentences out from the rest at 0.58, the count of wrong words at 0.79, embedding distance at
  0.69 (all judged sentences). **All three predictions held:** nothing plain passes 0.65 at
  serious against level 2 (best 0.62); the count of wrong words passes 0.75; character error rate
  is no better than word error rate (within 0.03 everywhere).
- **Plan 5, the weighted error rate.** By the judged sample, 21% of the word error rate is left
  under the caption-style weights across the four data sets (19 to 23): 18% on the Supreme
  Court, 20% on CORAAL, 25% on EdAcc, 26% on Earnings-22. Under the LASER-style weights 37%,
  and 5% if only serious sentences count. **The prediction (15% to 30%) held.**
- **Nothing was changed after the results were seen** except the reading of the ties above.

---

### A larger judged sample: 1,000 sentences per engine and data set (plan, 10 Dec 2026, before any new answer exists)

Noah, 10 Dec, on the 3,008 judged error sentences: "It sounds small", then "do 1,000 for all four data
sets" and "send it via batch API". Claude read "1,000" as 1,000 per engine in each data set, both draws
together (16 cells), the unit of the cost table he had just been shown.

- **The draw.** `tools/severity.py sample-more --per-cell 1000` (seed 1202), from the same sentence
  tables (5 Dec), cells, halves and groups A to D as the first draw, in the same shares (22:15:25:32),
  never a sentence already drawn. 12,992 drawn; 107 left out as stale (their words in today's
  transcripts are not the table's: 94 are Nemotron's, whose stretches were run again on 8 Dec); 12,885
  cases in `findings/judge/sentences-v2.csv`. No new controls, none for Noah.
- **The weights.** Two draws without replacement from one pool are one draw of both sizes, so each
  sentence's weight is its group's pool over the number judged in both draws
  (`findings/severity/sample-weights-v2.csv`). The first sample's files are unchanged.
- **The judge.** Sonnet 5.5 through the Batch API with the first run's settings (prompt 0.4, the
  meaning question, a minute of context, thinking allowed). The Qwen judge is not run on the new cases
  unless Noah asks.
- **What is reported.** The same weighted shares as `judged-profile.csv` (levels 0 to 4, serious = 3 or
  4, the doubt question) and per-hour figures, with ranges from resampling recordings, on both draws
  together; and the first draw alone beside them, unchanged. No new claim is planned in advance except
  one check: **the combined serious share for all data should fall inside the first draw's range, 1.4%
  to 2.6%.** If it does not, say so.
- **Engines.** Whether any two engines' ranges separate within a data set is looked at and reported as
  found, not predicted. With 16 cells and 6 pairs in each, a separated pair needs the same caution as
  before (the judge's own inconsistency is not in the ranges).
- **Known limits.** The pools still count sentences from Nemotron's pre-repair transcripts (as the first
  draw did), so Nemotron's figures stand for the 5 Dec transcripts less the stale stretches. The first
  188 per cell were judged on 5 Dec and the rest today; the model and prompt are the same.

### A larger judged sample, the results (10 Dec 2026)

Nothing in the plan was changed after the answers came. **The larger sample (10 Dec 2026): `judged-profile-v2.csv`, `judged-per-hour-v2.csv`, `engine-pairs-v2.csv`.**
Noah asked whether 3,008 judged sentences were enough and had the sample raised to about 1,000 per
engine in each data set. A second draw of 12,885 error sentences (`../judge/sentences-v2.csv`; same
tables, cells and groups; never a sentence already drawn; 107 left out as stale, 94 of them Nemotron's
repaired stretches) was judged by Sonnet 5.5 with the first run's settings (one batch, none invalid,
$38.61 by token count, estimate $36.85). Both draws together are 15,893 sentences from 724 of the 730
recordings; weights in `sample-weights-v2.csv` (pool over the number judged in both draws). The plan was
committed before any new answer existed (hypothesis-tests.md, "A larger judged sample"). Script:
`python tools/severity.py larger`. The first draw's files are unchanged, and the site's severity page
still shows the first draw.

| Serious share (level 3 or 4), Sonnet | First draw (3,008) | Both draws (15,893) |
|---|---|---|
| All four data sets | 2.00% (1.45 to 2.61) | 1.90% (1.65 to 2.16) |
| Supreme Court | 1.27% (0.61 to 2.08) | 1.35% (1.04 to 1.73) |
| CORAAL | 2.09% (1.20 to 3.18) | 1.96% (1.53 to 2.38) |
| EdAcc | 1.75% (0.95 to 2.66) | 1.92% (1.46 to 2.42) |
| Earnings-22 | 3.50% (2.41 to 4.70) | 3.00% (2.41 to 3.62) |

- **The one check written in advance held:** the combined share for all data, 1.90%, is inside the first
  draw's range (1.4% to 2.6%). Every data set's combined figure is inside its first-draw range too. The
  ranges are a little under half as wide. 933 serious sentences were judged in all (175 in the first draw).
- **Per hour of audio:** level 3 or 4, 7.5 an hour for each engine (6.5 to 8.5; first draw 7.9, 5.7 to
  10.3); by the site's rule (also called changed or opposite), 5.0 (4.3 to 5.9; first draw 6.0, 4.2 to 8.0).
- **Engines, described as found, not predicted** (`engine-pairs-v2.csv`: the difference in serious share
  for each pair within a data set, range from the same resamples). Of 24 pairs, 4 have a range that
  excludes zero, where about 1 would by chance alone. On the Supreme Court, Whisper's share (0.56%, 0.36
  to 0.80) is below Parakeet's (1.70%), Nemotron's (1.79%) and, narrowly, Qwen3's (1.39%; difference
  0.83 points, 0.06 to 1.74). On Earnings-22, Parakeet's (3.81%) is narrowly above Nemotron's (2.26%;
  difference 1.55 points, 0.06 to 2.98). No pair separates on CORAAL or EdAcc.
- **A first-draw figure that did not last:** Qwen3 on the Supreme Court was 0.33% (0.07 to 0.64) on 188
  sentences and is 1.39% (0.67 to 2.24) on 1,000, outside its first range. The first draw had 5 serious
  sentences in that cell; a range from resampling so few is too narrow.
- **Read with care.** These are shares of each engine's own error sentences, not rates: Whisper makes
  more error sentences on the Supreme Court than Qwen3 does, so a lower share is not yet fewer serious
  errors an hour (not worked out per engine). The ranges leave out the judge's own inconsistency (about
  one sentence in eight changes level when asked again) and its moderate agreement with Noah (kappa
  0.50). Only Sonnet judged the second draw. Nemotron's pools are of its 5 Dec transcripts.

## Hypothesis 15: do the audio-condition findings hold on two terms they were not found on? (plan, 10 Dec 2026, before anything is counted)

**Why.** Every audio-condition result of 10 December (`findings/audio-conditions/README.md`:
the all-conditions model and the nine follow-ups) was found by looking at the 730 recordings,
so each is post hoc. October Terms 2016 and 2018 (64 and 71 arguments, 135 in all) were
transcribed by the same four engines with the same settings and kept out of `lineup.PARTS`.
They were used for hypotheses 8, 9, 9b and 14 (combining engines), so their word error rates
are known. No audio label has ever been made for them, and so no label has been set against
an error. This plan is committed while the labelling tools are still running on their audio
(started 10 Dec 2026, 14:39) and before the word table for them exists.

**What is run.** The same tools, unchanged except that they can be pointed at another folder
(`AUDIO_CONDITIONS_DIR`, `AUDIO_CONDITIONS_SET=heldout`; output in
`D:/scotus-corpus/experiments/audio-conditions/heldout/`): every label family with `--full`
and `--collect`, `master_tables.py`, then `condition_model.py`'s per-data-set model for the
Supreme Court (Poisson, errors over reference tokens, the four-way turns term, the same
condition columns and cuts, justice against advocate, engine, cluster-robust by recording,
300 bootstrap resamples of recordings). One difference that cannot be avoided: "fast speech"
and "slow speech" are the top and bottom tenth of a data set's own speech stretches, so here
they are cut within the 135 held-out arguments.

*Correction, 11 Dec 2026 (code review; the plan above is left as written).* That sentence
describes the pilot's rule, not the full run's. Since 9 Dec `voice.py --collect` labels a
stretch of about five seconds fast or slow when its syllable rate is more than 1.28 standard
deviations from the mean of its own recording, in the original run and the held-out run alike
(`findings/audio-conditions/README.md`). So no cut was taken over the held-out arguments, there
was no "one difference", and "fast speech" means fast for that recording: a speaker who is fast
throughout is never labelled fast. The test and its verdicts are not changed by this.

**The rule for each ratio.** *Confirmed*: the held-out 95% interval excludes 1 on the same
side as the original, and the held-out estimate is within a factor of 1.5 of the original.
*Same direction only*: the interval excludes 1 on the same side but the size is outside that
factor. *Not confirmed*: anything else.

**Main predictions** (original: the 258 arguments of the four terms, four engines):

| | Original | Confirmed if the held-out ratio is |
|---|---|---|
| 15a. Overlap only, against one speaker and no change | 8.03x | 5.4 to 12.0, interval above 1 |
| 15b. Overlap and a speaker change | 7.85x | 5.2 to 11.8, interval above 1 |
| 15c. Speaker change only | 3.97x | 2.6 to 6.0, interval above 1 |
| 15d. Low or very low signal-to-noise, adjusted | 1.65x | 1.10 to 2.5, interval above 1 |
| 15e. Noise is mostly a stand-in for overlap: the raw low-SNR ratio is at least twice the adjusted one | 6.18 raw, 1.65 adjusted | raw / adjusted of 2 or more |

**Secondary predictions**, reported the same way but with less riding on them: justices
against advocates (1.26x); poor quality (1.20x); fast speech (1.09x) and slow speech (0.87x).
Three of the follow-ups, by the same code pointed at the held-out table: overlap and speaker
changes together hold under 10% of the reference words and over 20% of the errors (original
6% and 26%); the best engine's error rate on clean seconds is between 2.5% and 3.7% (original
3.05%, Qwen3); and Whisper's error rate rises least in overlap among the four engines.
"Music" and "narrowband" get no prediction: the first looked like false alarms on the Supreme
Court and the second rested on 12 recordings.

**What this cannot test.** The other three data sets (there is no held-out CORAAL, EdAcc or
Earnings-22), the accent results, and the serious-error result (no judge has rated these two
terms). A term is not a random sample of terms, and the two held-out terms share justices
with the original four.

**Limits known in advance.** The audio labels are from models, checked by ear on a handful of
clips only. The reference transcript is itself unsure in overlap (17 clips heard, 10 Dec), so
15a and 15b test whether engine and record disagree there as often as before, not whether
the engine is wrong. Nothing will be changed after the results are seen; if a tool has to be
changed to run on the held-out terms, the change is listed with the results.


## Hypothesis 15, the results (10 Dec 2026): all twelve predictions confirmed

By the rule written in the plan above, every main and secondary prediction is confirmed on October
Terms 2016 and 2018. Files: `findings/audio-conditions/heldout/` (`verdicts.csv` is the table below).

| Prediction | Original (258 arguments) | Held out (135 arguments) | Verdict |
|---|---|---|---|
| 15a. Overlap only | 8.03x (7.75 to 8.32) | 7.20x (6.86 to 7.56) | confirmed |
| 15b. Overlap and a speaker change | 7.85x (7.61 to 8.10) | 7.13x (6.82 to 7.44) | confirmed |
| 15c. Speaker change only | 3.97x (3.88 to 4.07) | 3.76x (3.59 to 3.94) | confirmed |
| 15d. Low or very low signal-to-noise, adjusted | 1.65x (1.60 to 1.71) | 1.65x (1.58 to 1.73) | confirmed |
| 15e. Raw low-SNR ratio over the adjusted one, 2 or more | 3.74 (6.18 over 1.65) | 3.90 (6.46 over 1.65) | confirmed |
| Justice against advocate | 1.26x (1.23 to 1.30) | 1.26x (1.21 to 1.31) | confirmed |
| Poor quality | 1.20x (1.12 to 1.30) | 1.20x (1.03 to 1.38), 36 recordings | confirmed |
| Fast speech | 1.09x (1.07 to 1.12) | 1.05x (1.01 to 1.08) | confirmed |
| Slow speech | 0.87x (0.83 to 0.90) | 0.83x (0.80 to 0.87) | confirmed |
| Overlap and speaker changes: under 10% of words, over 20% of errors | 6% and 26% | 6.0% and 25.8% | confirmed |
| Best engine on clean seconds between 2.5% and 3.7% | 3.05% (Qwen3) | 3.17% (Qwen3) | confirmed |
| Whisper's error rate rises least in overlap | every other engine above 1 | Qwen3 1.44 (1.38 to 1.51), Parakeet 1.51 (1.44 to 1.58), Nemotron 1.17 (1.07 to 1.28) | confirmed |

**What was run, and what differed from the plan.** The labelling tools ran on the 135 arguments
(134.2 hours of audio) from 14:39 to 18:41 on 10 December, every family reaching 135 of 135 with no
failures. `master_tables.py` built the word and second tables (483,017 seconds; no recording failed the
count check), and `heldout_test.py`, committed in fd9bfa6 before any held-out result existed, wrote the
verdicts. No tool was changed after the results were seen, and none of the analysis code was changed to
run on these terms. Three things to know: the speaker-score worker gave up at 19 of 135 because it had
caught up with the step that prepares the audio, and was restarted by hand (same code, same settings);
"reverberant speaker" and "narrowband" were found nowhere in these terms, so those two columns are
absent (the original run found no reverberant speaker on the Supreme Court either); and fast and slow speech are cut
within the 135 arguments, as the plan said.

**Read with care.**

- *The overlap ratios are a little smaller on the held-out terms.* 15a and 15b came out near 7.2x
  against 8.0x and 7.9x, and the two intervals do not overlap. That is well inside the factor of 1.5 the
  plan allowed, so the verdict is "confirmed", but the honest figure for overlap is "about 7 to 8 times",
  not 8.03.
- *Two of the secondary results only just pass.* Fast speech (lower end 1.01) and poor quality (lower end
  1.03, from 36 recordings and 78 labelled spans, none of them "certain") clear 1 narrowly. "Poor quality"
  is still marked "do not use" in this folder's README, and this result does not change that.
- *Four of the twelve predictions are the plan's "main" ratios; nothing was corrected for making twelve.*
  The main ones are nowhere near the line, so a correction would not change them.
- *What the plan said it could not test still stands.* Only the Supreme Court has held-out audio. The
  two terms share justices and a courtroom with the original four. The labels are a program's, and in
  overlap the reference transcript is itself unsure (17 clips heard), so 15a and 15b say engine and
  record disagree there as often as before, not that the engine is wrong that often.

---

### Hypothesis 15, run again on 11 Dec 2026 after a timing fault was repaired

A code review on 11 December found that Silero's per-second speech values were out of time in both
runs (31 values taken per second where there are 31.25). The low-SNR labels use them. The labels, the
joined tables, the original model and this test were made again: **all twelve predictions are still
confirmed.** Overlap only 7.22x (6.88 to 7.59) against a refit original of 8.09x; overlap and a
speaker change 7.14x against 7.89x; speaker change only 3.76x against 3.98x; low SNR adjusted 1.64x
(1.57 to 1.72) against 1.62x; raw over adjusted 3.94 against 3.81. This second run came after the
results were seen and was made only because the inputs were wrong; the first run is in git at commit
0727b22. Details: `findings/audio-conditions/heldout/README.md` and "Corrections after a code review"
in `findings/audio-conditions/README.md`.

## Hypothesis 16: does a combining model do better when it can also hear the audio? (plan, 13 Dec 2026, before anything is fitted)

Noah's idea (12 Dec): "Those models didn't consider the audio quality. I'm wondering if we
should try new models that consider that data as well. It's possible some ASR models do better
under some circumstances, and a model might be able to figure that out." On 12 Dec Claude
answered with a quick table and advised against building it. Noah, 13 Dec: "I'd say we need a
model that considers audio to actually test if it makes an improvement or not." The design
below is Claude's.

**The claim.** A combining model that sees the audio measurements as well as the engines'
words makes a combined transcript with fewer errors than the same model without them.

- **H0:** the model with audio has no fewer errors than the model without.
- **H1:** it has fewer.

**Why a new pair of models, not the frozen forest of hypothesis 14.** A check today (rebuilding
the candidates and comparing them with the ones cached on 4 Dec; nothing was scored) found
that 5 of the 130 explore-half arguments give different candidates now, because Nemotron's
transcripts were repaired on 8 Dec. So both models are built afresh from today's transcripts
by one recipe. The only difference between them is the list of features.

**The sets.**

| Set | Role | Recordings |
|---|---|---|
| Supreme Court explore half | training, with cross-validation inside it | 130 |
| October Terms 2016 and 2018, together | the test, once | 64 + 71 = 135 |
| Confirm half | reported as "already seen", not a test | 128 |

Supreme Court only, as in hypothesis 14. The two test terms are the only Supreme Court terms
that have audio measurements and are outside both halves.

**The recipe** (hypothesis 14's, unchanged; `tools/combine_model.py`). At every slot where
the four engines do not all agree, each different thing written is a candidate; the model
gives each the chance that it is what the record has; the combined transcript takes the
likeliest, keeping Qwen3's unless another beats it by a margin. Four kinds of model (shallow
tree, logistic regression, random forest, boosted trees), the same eight settings and four
margins, the same five folds of whole recordings, the same seed.

**What each model sees** (fixed now):

- *Text only:* the 24 features of hypothesis 14.
- *Text and audio:* those, and 28 values the audio-condition tools measured from the audio
  alone (`findings/audio-conditions/README.md`), read from the per-second table at the time
  of the slot. A slot's time is the start of Qwen3's word there (at a gap, of its next word).
  - In the slot's own second (23): pyannote's chance of overlapping speech (mean and
    highest), expected number of speakers and chance of speech; seconds of overlapping turns;
    speakers active; speaker changes starting; Silero's chance of speech; loudness against
    the recording's own level (two measures); Brouhaha's signal-to-noise ratio, echo (C50)
    and "other speech"; syllable rate; pitch; energy above 4 kHz; DNSMOS overall quality and
    SQUIM's intelligibility and distortion estimates (each 10-second window's value spread
    over the window); PANNs' laughter, cough and music; the chance the language is English.
  - Over the five seconds centred there (5): mean chance of overlap, expected speakers,
    speaker changes, chance of speech, signal-to-noise ratio.
  - A missing value takes the explore half's median of that feature (`fill.json`).
- Not read: anything from the record. The per-second table's error counts and its count of
  reference tokens are never loaded. The labels built on top of the measurements ("low SNR",
  "fast speech") are left out because the measurements they come from are in.

**Choosing.** For each feature list, the setting and margin with the lowest cross-validated
error rate on the explore half is that list's model. Each is refitted on the whole explore
half, saved, and committed with its hash before any other set is scored.

**The test.** On the 135 arguments of October Terms 2016 and 2018, per recording, the
text-only model's error rate minus the audio model's; the paired sign-flip test of hypothesis
8, one-sided, 10,000 flips. One test, one p-value. Beside it, as descriptions: each term on
its own, the confirm half, and each model against the trust table and Qwen3 alone.
**The smallest gain worth the added complexity, set now: 2% fewer errors than the text-only
model**, the figure hypothesis 14 used. The audio measurements cost about four hours of
graphics-card time for the 134 hours of these two terms, from several separate labelling tools,
so a small gain would not pay for them. Below 2% with p under 0.05 the verdict is "works, not
worth it"; with p of 0.05 or more, "no gain shown". Reported whatever it shows.

**Claude's guess, written before the run:** a gain under 1%.

**Declared as already seen.**

- The 12 Dec table (`findings/audio-conditions/model-cells.csv.gz`, all 258 arguments of the
  two halves, so the explore and confirm halves both): Qwen3 has the lowest error rate in
  every audio condition except overlapping speech, where Whisper is about one point lower;
  overlap is 1.4% of the words. The guess above comes from it.
- Hypothesis 15 on the two test terms: every audio-condition ratio, and that Whisper's error
  rate rises least in overlap there (`findings/audio-conditions/heldout/README.md`).
- Hypothesis 14's results on every set here: the forest against the table on the explore half
  (cross-validated), the confirm half, October Term 2018 and October Term 2016.
- So **the two terms are fresh for this question, not untouched.** No combining model that
  reads the audio has been fitted or scored on any set.
- The word-frequency list and the medians for missing audio values are taken once on the
  whole explore half, so the folds share them. Neither reads a label.
- Qwen3's word times come from a forced aligner (`findings/word-times/`), so a slot can be
  matched to the second beside the right one. That works against the audio model.
- October Term 2016's record is Alderson's (see hypothesis 14). It falls on both models alike.

**What this cannot test.** The other three data sets, where the 12 Dec table showed a bigger
swing (on CORAAL, Nemotron leads in ordinary speech and Qwen3 in overlap): they have no held-out
recordings. Models that hear the audio directly instead of 28 summary numbers. A different set
of engines.

**Where it goes.** `tools/combine_audio.py`; `findings/combine-audio/`; both technical
records. No notebook unless Noah wants one. Not the site.

**Order.** This plan and the tool, committed. The candidates and the cross-validation on the
explore half. The two chosen models committed with their hashes. Then the two test terms and
the confirm half, once.

### Hypothesis 16, before the test (13 Dec 2026): what the training half showed

Plan and tool 7361062; the two models frozen in `findings/combine-audio/chosen.json`.

- **Training data.** The 130 explore-half arguments, rebuilt from today's transcripts, have
  122,587 disputed slots and 260,396 candidates; 43% of the candidates are what the record has.
  Under 1% of most audio values are missing; the chance that the language is English is
  missing for 5%.
- **Cross-validation** (errors per 100 words of the combined transcript): Qwen3 alone 4.057.
  Text only: shallow tree 3.764, logistic regression 3.743, boosted trees 3.683, **random
  forest 3.679**. Text and audio: shallow tree 3.764, logistic regression 3.742, random forest
  3.667, **boosted trees 3.655**. So the text-only model is the forest and the audio model is
  the boosted trees, each at margin 0. **The audio model makes 0.65% fewer errors in
  cross-validation.**
- The text-only forest's 3.679 matches hypothesis 14's 3.680: the rebuilt candidates
  reproduce the earlier work.
- The shallow tree is the same tree with and without the audio. A forest given both lists puts
  9% of its importance on the 28 audio features (`importances.csv`).
- Noah was not shown these before the test was run: he asked on 13 Dec for the model to be
  built and tested, and the plan fixed every choice beforehand.

### Hypothesis 16, the result (13 Dec 2026): October Terms 2016 and 2018

The two models were frozen at c7a26aa. The candidates of the two test terms and the confirm
half were then built and each set scored once (`findings/combine-audio/result.csv`).

| Set | Arguments | Qwen3 alone | Trust table | Text only | Text and audio | Audio against text only |
|---|---|---|---|---|---|---|
| **October Terms 2016 and 2018 (the test)** | 135 | 4.195 | 3.941 | 3.864 | 3.866 | **0.05% more errors [0.32% more, 0.20% fewer], p 0.70; better in 68, worse in 58** |
| October Term 2016 alone | 64 | 4.339 | 4.120 | 4.063 | 4.081 | 0.45% more [0.85% more, 0.08% more]; better in 27, worse in 32 |
| October Term 2018 alone | 71 | 4.067 | 3.780 | 3.686 | 3.674 | 0.33% fewer [0.00%, 0.69%]; better in 41, worse in 26 |
| Confirm half (already seen) | 128 | 4.176 | 3.895 | 3.792 | 3.762 | 0.78% fewer [0.50%, 1.06%]; better in 83, worse in 38 |

- **The test: H0 is not rejected.** The model with audio has no fewer errors than the model
  without (p 0.70), and the top of the range, 0.20% fewer, is a tenth of the 2% set
  beforehand. **Verdict: no gain shown.** Claude's guess of "under 1%" held.
- **The gain shrank and then vanished as the recordings moved away from the training ones:**
  0.65% in cross-validation, 0.78% on the confirm half (the same four terms as the training
  half), 0.33% on October Term 2018, and 0.45% the wrong way on October Term 2016. The rows
  for single terms and the confirm half are descriptions, not tests.
- **Both learned models still beat the trust table and Qwen3 alone on the two terms**, by
  about the same amount: against the table, text only 1.94% fewer errors and audio 1.89%;
  against Qwen3 alone, 7.89% and 7.84%. The table makes 6.07% fewer errors than Qwen3 alone.
- **Added after the result was seen, so a description** (`same-family.csv`): the two chosen
  models are different kinds, so each kind was fitted with and without the audio. On the two
  test terms the forest with audio makes 0.03% more errors than the forest without [0.23%
  more, 0.18% fewer]; the boosted trees with audio make 0.11% fewer than without [0.13% more,
  0.36% fewer]. The same pattern by term: worse on October Term 2016 (0.27% and 0.25% more),
  better on October Term 2018 (0.20% and 0.47% fewer) and on the confirm half (0.23% and 0.99%).
- Claude's reading, not tested: the audio model learned something about the recordings of the
  training terms that does not carry to other terms.
- Limits: the Supreme Court only, where overlap is 1.4% of the words; 28 summary numbers a
  second, not the audio itself; Qwen3's forced-aligned word times; two test terms that earlier
  hypotheses had used. Written out in `findings/combine-audio/README.md`.
- Nothing was changed after the result was seen except the added check above.
- For the AI-use statement: Noah proposed a combining model that considers the audio (12 Dec)
  and asked for it to be built and tested after Claude advised against it (13 Dec); Claude
  designed the features, the comparison and the test, wrote the code, set the 2% threshold and
  wrote this up. Noah had not seen the frozen models before the test was run.

## The math, and the site

`hypothesis-math.md` has every formula: estimates, variances, test statistics and p-values,
with Holm's correction across the four data sets and one-sided tests throughout, since each
hypothesis predicts a direction. If the results are interesting, the math can go on a sub page
of the findings (Noah, 26 Nov), with the formulas typeset on the page.

## Cost and order

Both run on the processor, cost nothing, and don't need the graphics card, which the
transcription queue is using. The language model for the more-likely-word measure is a
download into the project's `.venv` (nothing system-wide).

1. Hypothesis 2's labels and tests: no new data needed.
2. Hypothesis 1 with the listening answers in hand at the time it is run.
3. Write both up beside hypothesis 3's result, with the "new and old" notes above.
