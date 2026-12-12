# Final visualizations (11 December 2026)

Thirty-six charts for the presentation, made liberally so that some can be chosen and the rest
left out. Every one is drawn by `tools/final_visualizations.py` from the result files under
`findings/`; no figure is typed in, and the numbers in the titles are read from the same files.
To remake them all (about a minute, no graphics card):

```
..\.venv\Scripts\python.exe tools\final_visualizations.py
```

One colour per engine on every chart (Qwen3 blue, Nemotron yellow, Parakeet green, Whisper red)
and one per data set (Supreme Court black, CORAAL green, Earnings-22 violet, EdAcc pink). Engine
colours and data-set colours never appear on the same chart. "WER" is the word error rate. "Found
after looking" means the result was not predicted before the numbers were counted.

## Which to use

For a 10 to 15 minute talk, six to eight charts are plenty. In order:

1. **02 Overall WER.** The anchor. Everyone needs the 4 to 6 against 10 to 16 picture before
   anything else makes sense.
2. **09 Overlap error rate** (with **10** or **11** as the follow-up). The strongest finding in
   the project: 39% wrong where two people talk at once against 3.9% with one speaker. It is
   simple, large, and it was confirmed on two terms never looked at (chart 11). If there is room
   for only one, use 09 and say "confirmed on held-out terms" aloud.
3. **06 The gap with measured audio quality held equal** (with **07** if someone asks). It
   answers the first question an audience will have about chart 02: "is the Supreme Court just
   better audio?" The honest answer is "not by what we could measure".
4. **19 Severity levels.** Most errors do not matter, by an AI judge's standard. This is the
   turn in the talk from "how many errors" to "which errors".
5. **22 The author against the AI judges.** Show it straight after 19. It is the most honest
   chart in the set: the same sentences, and a court reporter calls far more of them serious. It
   also makes 19 safe to show.
6. **27 Arguments reaching 95%** (or **25**). The scoring rule decides the headline: 78% of
   arguments under one rule, 50% under another. A court-reporting audience will care about this
   one most.
7. **28 Two human references.** A clean, surprising slide: the engine order turns over, and two
   professional transcripts differ from each other by 10%.
8. **05 Accuracy as written**, if the talk is to court reporters: no transcript reaches 95% when
   punctuation and capitals count.

Good spares: **35** (speed is mostly interruptions, a nice myth-buster), **32** (African American
English rewritten, for a point about whose speech gets tidied), **04** (every recording as a dot).

Weak or redundant:

- **01** is context, not a finding. **03** and **04** show the same thing; 04 reads better on a
  slide.
- **08, 12, 13, 14, 15, 16** all support the overlap story. Keep them as backup slides for
  questions; do not show more than one.
- **17** repeats chart 02 with a filter. **26** repeats 25 and 27. **29** overlaps 05 and rests on
  a 2 December file.
- **20** (serious errors per hour by engine) is fragile: found after looking, among 24 pairs, and
  it comes from the sample weights. Do not build a slide on "Whisper is safest".
- **21, 23, 24** are true but need AUC or sampling explained; too slow for a short talk.
- **30, 31, 34** rest on small counts or a hand-made word list. **18** is a correction more than a
  finding. **36** is a real, planned result but a modest one (3 to 10% fewer errors).

## The charts

### 01-data-overview.png
Hours of audio, recordings and words in each of the four data sets. It is the setting, not a
finding: about half the audio is Supreme Court argument. People may read the four as comparable
samples of speech; they are four very different collections with different transcript styles.
Source: `findings/recordings.csv`.

### 02-overall-wer.png
Word error rate for each engine on each data set, under the benchmark rule. The Supreme Court is
far easier than the other three, and no engine wins everywhere (Qwen3 on the Supreme Court and
EdAcc, Nemotron on CORAAL and Earnings-22). The gaps between engines on one data set are small
next to the gap between data sets, so do not read this as "engine X is best", and remember the
human transcripts have errors of their own.
Source: `findings/overnight-2/C-wer-switches.csv` (rule: benchmark).

### 03-wer-histograms.png
Sixteen small histograms: the spread of per-recording error rates for each engine on each data
set. Supreme Court arguments bunch tightly; the other data sets spread widely, with a long tail
on Earnings-22. A reader may compare bar heights across rows as counts; they are shares, and the
data sets have 76 to 271 recordings.
Source: `findings/recordings.csv`.

### 04-wer-per-recording.png
The same data as chart 03 with every recording drawn as a dot and the median marked. It shows at
a glance that an average hides recordings from about 3% to over 40%. The sideways spread of the
dots means nothing, and nine scores above 40% sit on the top edge; at least one of those calls
(all four engines above 60% on it) has a reference known to be broken, so it is not an engine
failure.
Source: `findings/recordings.csv`.

### 05-accuracy-as-written.png
Each Supreme Court argument's accuracy under the benchmark rule (solid) and scored exactly as the
record is written (hollow), for three engines. Scored as written, no transcript reaches 95%;
medians are 83 to 86%. This is not evidence that the engines mishear a sixth of the words: most
of the drop is punctuation and capitals, which the engines were never asked to match, and it is
not a certification test. Nemotron is left out because the file predates its repair.
Source: `findings/accuracy-bars/per-recording.csv`.

### 06-gap-raw-vs-adjusted.png
How many times the Supreme Court's error rate each other data set has: as measured (2.2 to 2.7
times) and with measured audio quality and turn-taking held equal (1.7 to 2.0 times), with 95%
ranges. The gap shrinks but does not close. It must not be read as "audio quality explains a
third of the gap" or as a statement about cause: the quality measures are programs' estimates,
several things could not be held equal, and it was looked at after the results were known.
Source: `findings/overnight-2/A-regression.csv`.

### 07-gap-by-snr-band.png
Error rate by signal-to-noise band for each data set. In clean audio the Supreme Court is far
ahead; under about 15 dB the lines meet, so in the noisiest audio it is transcribed no better
than the others. Only 2.5% of Supreme Court words are that noisy, so the left end of its line
rests on little audio, and the signal-to-noise figure is an estimate capped at 30 dB.
Sources: `findings/overnight-2/A-matched.csv`, `A-support.csv`.

### 08-snr-mix-by-data-set.png
Where each data set's words fall on the signal-to-noise scale. The Supreme Court is not the
cleanest by this measure: 36% of its words are at the top of the scale against 68% and 66% for
Earnings-22 and EdAcc. Signal-to-noise is one measure of quality among several, so this does not
show the Supreme Court recordings are worse overall, only that "cleaner audio" is not a ready
explanation for its low error rate.
Source: `findings/overnight-2/A-support.csv`.

### 09-overlap-error-rate.png
Supreme Court error rate by what is happening in the second: one speaker 3.9%, a speaker change
16.8%, overlapping speech 39.2%. This is the largest effect found in the project. These are raw
rates with nothing held equal, overlap is a program's label, and the result was found after
looking (then confirmed, chart 11); it is an association with overlap, not proof that overlap
alone causes every one of those errors.
Source: `findings/audio-conditions/adjusted.csv` (raw rates).

### 10-overlap-words-vs-errors.png
Two bars: where the Supreme Court's words fall and where the engines' errors fall. Overlap and
speaker changes are 6% of the words and 26% of the errors. The easy misreading is the opposite of
the other one: 70% of errors are still in clean audio, so fixing overlap would not fix most
errors.
Source: `findings/audio-conditions/error-shares.csv`.

### 11-audio-conditions-held-out.png
Eight effects on the Supreme Court (overlap, speaker change, low signal-to-noise, a justice
speaking, and so on), each as a multiple with a 95% range, on the original 258 arguments and on
135 arguments from two held-out terms. All eight were confirmed. This is the project's one
planned test of the audio findings, but note it was run a second time after a timing fault was
repaired, the "poor quality" label is marked "do not use", and the axis is a ratio scale.
Source: `findings/audio-conditions/heldout/verdicts.csv`.

### 12-overlap-by-engine.png
Each engine's error rate with one speaker and in overlap, and the multiple with other conditions
held equal. Every engine gets at least 36% of overlapped words wrong; Parakeet 47%. "Whisper
handles overlap best" stretches it: Whisper's multiple is smallest partly because it starts from
the highest one-speaker rate, and its overlap rate equals Qwen3's.
Source: `findings/audio-conditions/adjusted.csv` (model: engine).

### 13-overlap-by-data-set.png
The overlap and speaker-change multiples in each data set. The multiple is biggest on the Supreme
Court (8 times) only because its starting rate is lowest; in absolute terms about 38 to 39% of
overlapped words are wrong everywhere. Earnings-22 has too little overlap to estimate, which is a
gap in the chart, not a finding.
Source: `findings/audio-conditions/adjusted.csv` (model: data set).

### 14-error-rate-by-overlap-score.png
Error rate against the overlap detector's score, in steps, for all four data sets. It rises
steadily everywhere, which is what a real effect looks like. It is still an association, the
score is a program's, and the top bands hold few words (Earnings-22 and EdAcc stop early).
Source: `findings/audio-conditions/dose-response.csv`.

### 15-error-rate-by-distance-from-overlap.png
Supreme Court error rate by distance from the nearest second of overlap: 38% inside, 22% one
second away, 8% two seconds away, 4% far away. It shows the damage is local, and it is one of the
audit's checks that the overlap result is not an artefact of timing. The one-second figure is
inflated by the same timing uncertainty it is checking, so do not quote it as "overlap ruins the
next second".
Source: `findings/overnight-audit/01-overlap-timing-checks.csv`.

### 16-noise-by-turn-taking.png
Error rate in ordinary and in noisy seconds, for each kind of turn-taking on the Supreme Court.
With one speaker, noise takes the error rate from 4% to 19%; inside overlap it adds little. It
corrects the tempting line "noise is just a stand-in for overlap". Noisy seconds are under 1% of
the words, so the dark bars rest on little data.
Source: `findings/overnight-audit/01-overlap-snr-interaction.csv`.

### 17-clean-audio.png
Each engine's error rate on clean seconds only, against all audio. Even on clean Supreme Court
speech the best engine gets 3.0% wrong, and 9 to 10% on the other data sets. "Clean" is decided
by programs' labels, and part of what remains is the human transcript's own errors and
conventions, so 3% is not a pure measure of the engine.
Source: `findings/audio-conditions/clean-audio.csv`.

### 18-added-words-where-nobody-speaks.png
Words an engine adds per minute where a speech detector hears speech and where it hears none.
Nearly every engine adds fewer words in silence; Parakeet on CORAAL is the exception. This
replaces an earlier wrong statement ("about the same"), found in the 11 December code review. An
added word is not always an invented one, and silent seconds are a small part of the audio.
Source: `findings/audio-conditions/insertions-by-speech.csv`.

### 19-severity-levels.png
Of sentences with an error, the share at each seriousness level 0 to 4, by data set, and the
share rated serious with ranges. About 89 in 100 are harmless or a slip and about 2 in 100 are
serious. The judge is an AI reading text, not a person listening, and "2 in 100" is its standard:
the author's is far stricter (chart 22). It also counts sentences, not hours: 2% of a very large
number of error sentences is still several serious errors an hour.
Source: `findings/severity/judged-profile-v2.csv` (both draws).

### 20-serious-errors-per-hour.png
Serious errors per hour of audio for each engine on each data set, with ranges. Whisper is lowest
on the Supreme Court; elsewhere the ranges overlap. This is the easiest chart in the set to
over-read: it was found after looking among 24 pairs with no correction, it comes from the sample
weights and has not been traced, and Nemotron's count predates its repair.
Source: `findings/followup-11dec/engine-per-hour.csv`.

### 21-serious-errors-by-audio.png
The share of error sentences rated serious in clean audio, at speaker changes, in overlap and in
other flagged audio. It is about 2 in 100 in clean audio and overlap alike: bad audio makes more
errors, not worse ones. Only 175 serious sentences stand behind it, so the ranges are wide, and
"no difference" here means "none we could see", not "proved equal".
Source: `findings/audio-conditions/serious-by-audio.csv`.

### 22-author-against-ai-judges.png
On the same 96 error sentences, the share rated serious by the author (14.8%, range 6.6 to 24.9)
and by two AI judges (1.5% and 1.8%), weighted back to all error sentences. It shows that "how
many errors are serious" depends heavily on who is asked. It is one rater who is also the study's
author, the range is 18 points wide, and the weighted figure was worked out afterwards: give the
range, never "ten times", and never call it the human standard.
Source: `findings/overnight-2/E-weighted-serious.csv` (totals only).

### 23-error-rate-against-seriousness.png
How well a sentence's own error rate, and its plain count of wrong words, pick out the serious
sentences (0.5 is a coin toss). The error rate scores 0.58 on all sentences and 0.75 on sentences
of four or more words; the count scores 0.79. The old line "WER barely predicts seriousness" was
too strong: it is about single sentences, short ones drag it down, and the "truth" here is the AI
judge's rating.
Source: `findings/overnight-audit/06-auc.csv` (first draw).

### 24-seriousness-by-sentence-length.png
The same score by sentence length. In one-to-three-word sentences the error rate points the wrong
way (0.30); from four words up it works (0.70 to 0.87). It explains chart 23. The shortest group
has only 11 serious sentences, so 0.30 is rough.
Source: `findings/overnight-audit/06-auc-by-length.csv` (first draw).

### 25-scoring-rule-supreme-court.png
Each engine's Supreme Court error rate under four scoring rules. Qwen3 leads under all four, but
last place moves from Whisper to Parakeet, because Parakeet spells out contractions and only the
benchmark rule forgives that. The fourth rule is the project's reading of the NCRA guide, not an
NCRA grade, and the engines are close enough that order is a weak thing to argue from.
Sources: `findings/overnight-2/C-wer-switches.csv`, `D-wer-by-rule.csv`.

### 26-benchmark-against-ncra-rule.png
Benchmark rule against the NCRA-style rule for every engine and data set. Every engine is 0.6 to
2.0 points worse and the best engine per data set does not change. The NCRA-style rule compares
words only and runs a little high on hyphens; it is not what a grader would give.
Source: `findings/overnight-2/D-wer-by-rule.csv`.

### 27-arguments-reaching-95-percent.png
The share of Supreme Court arguments where an engine reaches 95% accuracy, under the benchmark
rule and under the NCRA-style rule: Qwen3 78% against 50%, Parakeet 34% against 2%. The same
transcripts pass or fail depending on the rule. It is not a certification result: both rules
ignore punctuation, capitals and speaker names, and scored as written no argument reaches 95%
(chart 05).
Source: `findings/overnight-2/D-wer-per-recording.csv` (computed per argument).

### 28-two-human-references.png
Four engines on the same ten earnings calls against a verbatim and a clean human transcript.
Whisper is last against one and first against the other, and the two human transcripts differ
from each other by 10.1%, more than most engines differ from either. Ten calls, no ranges, and
easier calls than the whole set: it shows the reference matters, not which engine is best.
Source: `findings/followup-11dec/earnings22-two-references.csv`.

### 29-winner-depends-on-rule.png
One dot per Supreme Court argument: Qwen3's lead over Whisper under the benchmark rule against
its lead scored as written. In 208 of 258 arguments the winner changes with the rule. A
fact-check found the flip is almost all punctuation and capitals, so it does not mean Whisper
hears the words better; it is two engines only, and the scores are from a 2 December file.
Source: `findings/accuracy-bars/per-recording.csv`.

### 30-meaning-reversals.png
Places on the Supreme Court where an engine's version says the opposite of the record: Parakeet
126, the others 81 to 92. A reversal is the kind of error a court cares about most. These are
only the cases the searches found and an AI judge confirmed from text, so they are floors; the
counts are small, the comparison was made after looking, and in some cases the record is the one
that is wrong.
Source: `findings/overnight-audit/05-reversals-recount.csv`.

### 31-legal-terms.png
Error rate on a short list of legal terms against ordinary content words, per engine. Legal terms
go wrong 5.6 times as often; Parakeet gets 29% of them wrong. The list was written from
mishearings already seen, so it leans toward hard words, nothing is held equal (legal terms are
rarer and longer), and the planned test was withdrawn.
Source: `findings/overnight-audit/04-legal-term-rates.csv`.

### 32-african-american-english-rewritten.png
On CORAAL, how often each engine writes the standard English form where the speaker used an
African American English feature: Whisper 24%, Nemotron 12%. It shows engines editing how people
speak, and differing a lot in how much. It does not show the engines treat these speakers worse
than others (CORAAL has no comparison group), and nobody listened to check the places.
Source: `findings/overnight-audit/08-aae-rates.csv`.

### 33-coraal-by-part.png
Each engine's error rate on each of CORAAL's eight parts, from about 7% (Rochester) to 20%
(Princeville). Inside one data set the part matters more than the engine. It is not a ranking of
cities or of how people there speak: the parts differ in recording era, equipment, interviewers
and topics.
Source: `findings/overnight-audit/08-coraal-groups.csv`.

### 34-edacc-first-language.png
EdAcc error rate by the speaker's first-language group, as a multiple of English-only speakers',
with ranges. Only East and Southeast Asian first-language speakers are reliably higher (1.4
times); one group of three speakers comes out lower. The groups are small, there are six
comparisons with no correction, and "not reliably different" is not "accent makes no difference".
Source: `findings/audio-conditions/accent-edacc.csv`.

### 35-speaking-speed.png
Supreme Court error rate at under 180 and at 260 or more words a minute, for all words and for
calm words only. Fast speech looks 2.7 to 3.8 times worse, but on calm words every engine stays
under 2%: the fast stretches are where people interrupt each other. The calm split was added
after the first table was seen, so it is an explanation offered afterwards, not a tested one.
Source: `findings/overnight-audit/04-speed-ratios.csv`.

### 36-combining-engines.png
Qwen3 alone, a plain vote of the four engines, and a trust table, on recordings kept aside for
testing. Combining removes 3 to 10% of Qwen3's errors; this was a planned test and it held. The
gain is modest, the plain vote does as well or better on two data sets, the comparison is with
Qwen3 (Nemotron is now slightly better alone on two data sets), and it was not tested under
another scoring rule.
Source: `findings/overnight-audit/03-combine-today-summary.csv`.

## Left out

- **The searches find about a fifth of the serious errors.** The 1.1 an hour the searches find
  is only in the prose of `findings/severity/README.md`, not in a table, so there is no chart.
- **"Whose error": the record wrong in 34 of 60 listened spots.** Left out on purpose: the audit
  calls this the claim most at risk (a text-only judge and a listening sample chosen to find
  record errors).
- **Reporting firms, and engines "tidying like their training data".** The audit says to cut
  both claims.
- **Other raters' answers (part F).** Too few answers in common for any figure.
