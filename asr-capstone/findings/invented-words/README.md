# Invented words

Words a speech engine wrote where nobody said anything. A stenographer can
mishear a word, but does not write words into a silence. A machine sometimes
does, and this folder lists where.

Made by `tools/find_invented_words.py` (processor only, about 15 minutes for
everything with the four terms run side by side; a few seconds once cached).
The same tool writes the real cases in the format all four failure finders
share to `findings/failures/invented/`, with a hand-picked shortlist.

## What counts

An insertion means the engine wrote a word and the alignment has no reference word
to set against it. It is counted as invented only if the audio there is quiet:

- **speech share under 0.2**: Silero VAD hears speech in less than a fifth of
  the span, and
- **at least 15 dB below the recording**: measured against the whole recording's
  level, not a fixed number, because the equipment changed between 2010 and 2025.
- **EdAcc and CORAAL**: no reference turn may overlap the span, and no stretch
  the reference leaves out of scoring either (EdAcc's read-aloud passages,
  CORAAL rows with a bleeped name or unclear speech). Their reference turns
  carry times; the Supreme Court's and Earnings-22's do not, so there the
  alignment alone decides that "the record has nothing".

The span runs from the first inserted word's start to the last one's end, in the
engine's own timings. A span shorter than 0.5 s is widened to 0.5 s around its
middle, so the level is not read off a handful of samples.

Why these numbers: of 76,106 insertions, most sit on speech (speech share above
0.5, within 10 dB of the recording). The quiet ones form a separate group at
speech share 0 and 20 to 30 dB down, with few in between. Moving the cut-offs
changes the count a little: 0.1 and 15 dB gives 811 candidates, 0.3 and 12 dB
gives 1,391. The 0.2 and 15 dB cut gave 990. (These figures are for the Supreme
Court and EdAcc test, before EdAcc dev and CORAAL were added, on the first runs of
October 2026. Today, over every data set, there are 248,579 insertions and 5,321 quiet
ones; the sensitivity test was not run again.)

Engines and runs: Whisper large-v3, Qwen3-ASR 1.7B, Parakeet TDT 0.6b and Nemotron (since
10 November 2026) on four Supreme Court terms (258 arguments), on all eight parts of
CORAAL (271 interviews) and on all 125 Earnings-22 calls; six engines (those four, Canary
and Granite) on EdAcc's test (40 conversations) and dev (36). The runs are listed in
`tools/lineup.py`. Since 16 November they are Whisper's W1 runs (word timestamps off,
word times from the Qwen3 forced aligner), Parakeet's `-guarded` runs, Qwen3's `-reread`
runs and Nemotron's spliced runs.

## Counts

Counted from `counts.csv` on 8 December 2026. The Supreme Court is shown by term, the
other data sets as a whole (`counts.csv` has every split, component and region).
"Insertions" counts runs of inserted words, as the alignment groups them.

| Corpus | Term | Engine | Recordings | Hours | Insertions | Quiet | of which speaker labels | Quiet per hour |
|---|---|---|---|---|---|---|---|---|
| Supreme Court | OT2010 | Whisper | 77 | 76.3 | 6,006 | 72 | 56 | 0.94 |
| |  | Qwen3 | 77 | 76.3 | 10,906 | 46 | 0 | 0.60 |
| |  | Parakeet | 77 | 76.3 | 9,664 | 113 | 0 | 1.48 |
| |  | Nemotron | 77 | 76.3 | 10,435 | 189 | 0 | 2.48 |
| | OT2017 | Whisper | 61 | 61.1 | 1,602 | 5 | 2 | 0.08 |
| |  | Qwen3 | 61 | 61.1 | 2,671 | 5 | 0 | 0.08 |
| |  | Parakeet | 61 | 61.1 | 4,282 | 55 | 0 | 0.90 |
| |  | Nemotron | 61 | 61.1 | 4,420 | 69 | 0 | 1.13 |
| | OT2021 | Whisper | 62 | 86.7 | 1,884 | 13 | 2 | 0.15 |
| |  | Qwen3 | 62 | 86.7 | 2,422 | 9 | 0 | 0.10 |
| |  | Parakeet | 62 | 86.7 | 4,942 | 74 | 1 | 0.85 |
| |  | Nemotron | 62 | 86.7 | 4,957 | 83 | 0 | 0.96 |
| | OT2025 | Whisper | 58 | 86.0 | 2,268 | 10 | 0 | 0.12 |
| |  | Qwen3 | 58 | 86.0 | 3,033 | 11 | 0 | 0.13 |
| |  | Parakeet | 58 | 86.0 | 5,851 | 69 | 0 | 0.80 |
| |  | Nemotron | 58 | 86.0 | 5,977 | 100 | 0 | 1.16 |
| EdAcc | test + dev | Whisper | 76 | 35.6 | 2,903 | 3 | 0 | 0.08 |
| |  | Qwen3 | 76 | 35.6 | 3,549 | 45 | 0 | 1.26 |
| |  | Parakeet | 76 | 35.6 | 4,135 | 52 | 0 | 1.46 |
| |  | Nemotron | 76 | 35.6 | 8,834 | 245 | 0 | **6.88** |
| |  | Canary | 76 | 35.6 | 3,153 | 8 | 0 | 0.22 |
| |  | Granite | 76 | 35.6 | 2,872 | 7 | 0 | 0.20 |
| CORAAL | all eight | Whisper | 271 | 160.9 | 17,316 | 134 | 0 | 0.83 |
| |  | Qwen3 | 271 | 160.9 | 11,477 | 240 | 0 | 1.49 |
| |  | Parakeet | 271 | 160.9 | 17,167 | 711 | 0 | 4.42 |
| |  | Nemotron | 271 | 160.9 | 27,998 | **1,469** | 0 | **9.13** |
| Earnings-22 | all seven regions | Whisper | 125 | 120.0 | 14,538 | 131 | 3 | 1.09 |
| |  | Qwen3 | 125 | 120.0 | 15,777 | 293 | 5 | 2.44 |
| |  | Parakeet | 125 | 120.0 | 19,648 | 532 | 2 | 4.43 |
| |  | Nemotron | 125 | 120.0 | 17,892 | 528 | 12 | 4.40 |

The table below was this file's until 8 December. It is from 23 October 2026: Whisper's
first runs (word timestamps on), Parakeet's `-reread` runs, no Nemotron, CORAAL's ROC,
PRV and DCB only.

| Corpus | Term | Engine | Recordings | Hours | Insertions | Quiet | of which speaker labels | Quiet per hour |
|---|---|---|---|---|---|---|---|---|
| Supreme Court | OT2010 | Whisper | 77 | 76.3 | 9,695 | **593** | 489 | **7.77** |
| |  | Qwen3 | 77 | 76.3 | 11,615 | 44 | 0 | 0.58 |
| |  | Parakeet | 77 | 76.3 | 9,187 | 68 | 0 | 0.89 |
| | OT2017 | Whisper | 61 | 61.1 | 3,452 | 51 | 24 | 0.83 |
| |  | Qwen3 | 61 | 61.1 | 3,297 | 4 | 0 | 0.07 |
| |  | Parakeet | 61 | 61.1 | 3,962 | 23 | 0 | 0.38 |
| | OT2021 | Whisper | 62 | 86.7 | 4,765 | 57 | 12 | 0.66 |
| |  | Qwen3 | 62 | 86.7 | 3,281 | 8 | 0 | 0.09 |
| |  | Parakeet | 62 | 86.7 | 4,584 | 33 | 1 | 0.38 |
| | OT2025 | Whisper | 58 | 86.0 | 4,981 | 48 | 6 | 0.56 |
| |  | Qwen3 | 58 | 86.0 | 3,778 | 7 | 0 | 0.08 |
| |  | Parakeet | 58 | 86.0 | 5,580 | 37 | 0 | 0.43 |
| EdAcc | dev | Whisper | 36 | 17.4 | 1,747 | 21 | 0 | 1.21 |
| |  | Qwen3 | 36 | 17.4 | 1,782 | 33 | 0 | 1.90 |
| |  | Parakeet | 36 | 17.4 | 1,730 | 15 | 0 | 0.86 |
| |  | Canary | 36 | 17.4 | 1,504 | 5 | 0 | 0.29 |
| |  | Granite | 36 | 17.4 | 1,357 | 3 | 0 | 0.17 |
| | test | Whisper | 40 | 18.2 | 1,977 | 6 | 0 | 0.33 |
| |  | Qwen3 | 40 | 18.2 | 1,831 | 29 | 0 | 1.59 |
| |  | Parakeet | 40 | 18.2 | 1,902 | 14 | 0 | 0.77 |
| |  | Canary | 40 | 18.2 | 1,707 | 2 | 0 | 0.11 |
| |  | Granite | 40 | 18.2 | 1,569 | 4 | 0 | 0.22 |
| CORAAL | DCB | Whisper | 63 | 46.1 | 6,131 | 100 | 0 | 2.17 |
| |  | Qwen3 | 63 | 46.1 | 3,294 | 76 | 1 | 1.65 |
| |  | Parakeet | 63 | 46.1 | 5,114 | 225 | 0 | 4.89 |
| | PRV | Whisper | 32 | 14.0 | 2,002 | 28 | 0 | 2.01 |
| |  | Qwen3 | 32 | 14.0 | 1,424 | 25 | 0 | 1.79 |
| |  | Parakeet | 32 | 14.0 | 1,773 | 51 | 0 | 3.65 |
| | ROC | Whisper | 19 | 13.2 | 1,429 | 7 | 0 | 0.53 |
| |  | Qwen3 | 19 | 13.2 | 610 | 4 | 0 | 0.30 |
| |  | Parakeet | 19 | 13.2 | 981 | 19 | 0 | 1.44 |
| Earnings-22 | African | Whisper | 5 | 5.1 | 733 | 22 | 0 | 4.35 |
| |  | Qwen3 | 5 | 5.1 | 891 | 20 | 1 | 3.96 |
| |  | Parakeet | 5 | 5.1 | 885 | 15 | 0 | 2.97 |
| | Asian | Whisper | 28 | 25.3 | 3,672 | 56 | 0 | 2.21 |
| |  | Qwen3 | 28 | 25.3 | 3,865 | 123 | 7 | 4.86 |
| |  | Parakeet | 28 | 25.3 | 4,215 | 49 | 0 | 1.93 |
| | English | Whisper | 26 | 22.9 | 2,635 | 66 | 0 | 2.89 |
| |  | Qwen3 | 26 | 22.9 | 2,397 | 42 | 0 | 1.84 |
| |  | Parakeet | 26 | 22.9 | 2,772 | 46 | 1 | 2.01 |
| | Germanic | Whisper | 12 | 14.3 | 1,630 | 26 | 0 | 1.82 |
| |  | Qwen3 | 12 | 14.3 | 1,444 | 19 | 2 | 1.33 |
| |  | Parakeet | 12 | 14.3 | 1,940 | 20 | 0 | 1.40 |
| | Other Romance | Whisper | 13 | 15.8 | 2,974 | 44 | 0 | 2.79 |
| |  | Qwen3 | 13 | 15.8 | 3,072 | 65 | 1 | 4.13 |
| |  | Parakeet | 13 | 15.8 | 3,631 | 46 | 0 | 2.92 |
| | Slavic | Whisper | 10 | 7.7 | 1,096 | 15 | 0 | 1.94 |
| |  | Qwen3 | 10 | 7.7 | 1,127 | 19 | 0 | 2.46 |
| |  | Parakeet | 10 | 7.7 | 1,431 | 31 | 0 | 4.01 |
| | Spanish/Portuguese | Whisper | 31 | 28.9 | 4,359 | 119 | 2 | 4.12 |
| |  | Qwen3 | 31 | 28.9 | 4,401 | 123 | 3 | 4.26 |
| |  | Parakeet | 31 | 28.9 | 5,428 | 149 | 1 | 5.16 |

Parakeet in that table is from its `-reread` runs (23 October, `../parakeet-stall/`).
Writing back the speech its decoder used to skip also put a few more words in quiet
stretches: its quiet insertions went from 123 to 161 on the Supreme Court, 23 to 29 on
EdAcc and 283 to 295 on CORAAL. The other engines' rows did not change.

EdAcc test lost three rows (Whisper 8 to 6, Parakeet 12 to 11) when the test for
stretches left out of scoring was added with CORAAL (October): all three sat on the
read-aloud passage, two at the very start of the recording and one with no
content word, so none was among the 48 below. Nothing else changed.

**How rare, today.** Quiet insertions are under one an hour for Whisper and Qwen3 on the
Supreme Court, for Whisper on EdAcc and CORAAL, and for Canary and Granite on EdAcc.
Nemotron has the most on every data
set but Earnings-22, where it and Parakeet are level (4.40 and 4.43 an hour): about 9 an
hour on CORAAL and 7 on EdAcc. This file used to say they were under one an hour for
every engine except Whisper on OT2010 (7.77, 489 of its 593 speaker labels); that was
already untrue of several rows of the 23 October table. On the W1 runs Whisper on
OT2010 is 0.94. Most of
the quiet ones fail one of the three tests for a real case (a single small word such as
"and" or "the", a speaker label, or the very start or end of the recording): 4,197 of the
5,321. In October, on the Supreme Court and EdAcc test, only 48 held a real word, were
not at the start or end of the recording and were not a speaker label; 27 of those 48
were inserted by that engine alone. On 23 October `findings/failures/invented/candidates.csv`
held 533 such cases: Supreme Court 51, EdAcc 31, CORAAL 84 and Earnings-22 367 (181 by
one engine alone). On 8 December it holds 1,124: Supreme Court 132, EdAcc 69, CORAAL
(now all eight parts) 418 and Earnings-22 505 (519 by one engine alone).

**Earnings-22's count needs care.** Its reference has no times, so a stretch counts
as "nobody speaking" only by the voice detector, and phone audio, hold music and an
operator talking over the line make that less sure. Some calls' references also
leave speech out (4453076 is known to be cut short), so the engine's words there
look invented when the reference is what is missing: on 23 October 29 of Qwen3's 208
real cases were on 4453076 alone; on today's runs 13 of the 505 Earnings-22 real cases
are (Qwen3 5, Nemotron 5, Whisper 3). Read Earnings-22 cases one by one before quoting a
rate. Per hour, leaving it aside, CORAAL has the most quiet insertions (Nemotron about
nine an hour, Parakeet about four) and the Supreme Court the fewest. In October the
CORAAL leader was Parakeet, about four an hour on Washington DC.

**Whisper writes speaker labels.** On the first runs (October) 532 of the 990 were a
name printed the way a transcript prints it, written into the pause where one speaker
hands over to the next: "MR." (322 times), "JUSTICE KAGAN.", "GENERAL VERRILLI.", "CHIEF
JUSTICE ROBERTS.". Nobody says these out loud. Whisper wrote 489 of them in OT2010
and only 6 to 24 in each later term. It also wrote names that belong to no Supreme
Court argument: "CHAIRMAN BERNANKE." seven times, at the moment the Chief Justice
thanks counsel, and "CONSUELO MACK." once. The most likely explanation is that
Whisper's training data included transcripts formatted like these, possibly
the 2010-era Supreme Court ones, but nothing here proves that.

**On the W1 runs (since 16 November) far fewer of them count as quiet.** 60 of
Whisper's 100 quiet insertions on the Supreme Court are labels, 56 of them in OT2010
("MR." 25 times, "GENERAL VERRILLI." 10, "JUSTICE KAGAN." 5). Whisper has not stopped
writing them: its W1 transcripts still have "CHAIRMAN BERNANKE" 7 times in 6 arguments
(counted in the run's text on 8 December), but none of those is in the quiet list now.
W1's word times come from the forced aligner, not from Whisper, which probably places
a label against the speech beside it; that was not checked. So the labels now count
as ordinary insertions. Parakeet writes labels too ("Trevor Burrus", 724 times on the
Supreme Court), which the capitals rule does not catch; only 2 of those are in the
quiet list (`parakeet-speaker-labels/`).

Whisper's word confidence did not help find them (October). The quiet insertions
averaged 0.59 to 0.60, much the same as all its insertions (0.61). The W1 runs have no
word confidence (it comes with Whisper's own word timestamps, which are off), so the
`confidence` column is empty for Whisper now.

## Examples

| Argument | Clock | Engine | Engine wrote [invented] | Record |
|---|---|---|---|---|
| 20-1410 (OT2021) | 0:28:27 | Parakeet | Mr. Brindley. [I've already said that.] Thank you, Mr. Chief Justice | Mr. Brindley. ^ Thank you, Mr. Chief Justice |
| 24-1063 (OT2025) | 1:32:40 | Whisper | Thank you, counsel. [Thank you, counsel.] Rebuttal, Ms. Black? | Thank you, counsel. ^ Rebuttal, Ms. Blatt. |
| 16-1435 (OT2017) | 0:54:37 | Parakeet | Would that be allowed [to be a question?] Under the statute, yes. | Would that be allowed? ^ Under the statute, yes. |
| 09-11311 (OT2010) | 0:56:41 | Whisper | not an apprentice problem. [CHAIRMAN BERNANKE.] Thank you, Counsel. | not an Apprendi problem. ^ Thank you, counsel. |
| 21-511 (OT2021) | 0:20:14 | Parakeet | any other uh discovery order? [Trevor Burrus] So the harm | any other discovery order? ^ So the harm |
| 20-826 (OT2021) | 0:44:32 | Whisper | satisfied here. [year.] You mentioned that the State | satisfied here. ^ You mentioned that the state |

The first runs over 17 seconds of quiet audio. Two patterns recur: an engine
writing the last phrase again into the silence after it ("Thank you, counsel."
eight seconds later), and Parakeet finishing a sentence the speaker had already
finished ("[to be a question?]", "[of the question?]").

These examples were picked in October. Checked against today's `candidates.csv` on
8 December: the three Parakeet rows are still there; the three Whisper rows (24-1063,
09-11311, 20-826) are not, since the W1 runs (see above). So the echo pattern above is
no longer Whisper's on today's runs.

## Files

- `candidates.csv`: all 5,321 quiet insertions on 8 December (Supreme Court 923, EdAcc
  360, CORAAL 2,554, Earnings-22 1,484); in October, 1,191 (987 Supreme Court and EdAcc
  test, 74 EdAcc dev, 130 CORAAL). `shared_with` names other engines
  that inserted words at the same reference gap or within a second of it.
  `at_edge` means before the first word that matches the record or after the
  last one (53 rows now, 25 in October). `speaker_label` means a word in capitals or
  one ending in a colon (83 rows now).
- `clearest-30.csv`: thirty to listen to first. All are inside the argument and
  hold a real word. At most two come from one recording, and they are spread
  across the four terms and four engines (8 December: Nemotron 10, Parakeet 9,
  Whisper 7, Qwen3 4; three engines before Nemotron joined). Ranked within each term and engine:
  not shared with another engine, not just after a reporter's dash, real words
  before speaker labels, then the most content words, least speech and quietest.
  All thirty are Supreme Court cases. No EdAcc case was clearly better (see below),
  and only the Supreme Court audio is public domain.
- `counts.csv`: quiet insertions per hour, by data set, term or part, and engine.
- `cache/`: what the tool measured for each recording, every insertion included,
  so the thresholds can be changed without loading the audio again. 19.1 MB on
  8 December (6.4 MB in October). It can be rebuilt, so it does not need to be in git.

## Caveats

- **Nothing here has been checked by ear yet.** These are candidates.
- **The detector can miss quiet speech.** A justice speaking away from the
  microphone, or someone whispering, can read as silence. "Yes, sir." or "That's
  right." in a pause may be real speech the reporter chose not to take down. An
  insertion that several engines share is more likely to be real speech, which
  is why `shared_with` is there (335 of the 990 were shared in October; 2,687 of the
  5,321 are today).
- **A word the record dropped is not an invention.** The reporter leaves out
  stutters, "you know" and "I mean". The tool does not count words an engine
  wrote twice in a row, or those hedges, as content words, but it will not
  catch every one.
- **The reporter's dashes.** "the most - --" marks someone cut off. Engines
  sometimes write the words that were drowned out, and those words are real.
  These are ranked last in the clearest list but stay in `candidates.csv`.
- **Start and end of the recording.** The marshal's cry and chatter after the
  case is submitted are not in the record, so words there look invented.
  Parakeet's "The Honorable Courtney." is probably the marshal's "The Honorable, the
  Chief Justice". These rows are flagged `at_edge` and left out of the clearest list.
- **Timings are the engine's own.** Whisper's first word in a segment (its first
  runs), and the Qwen3 forced aligner when it fails (Qwen3's runs, and Whisper's W1
  runs since 16 November), can be placed in the pause beside where the word was
  actually said. That makes a real word look like one written over silence.
  Many single small words in the list are probably this.
- **EdAcc is less clean.** Many of its quiet insertions sit in stretches 50-60 dB
  down (near digital silence between turns), and most are shared by several
  engines. That looks more like timing or reference gaps than invention, so none
  made the clearest list. EdAcc dev looks the same.
- **CORAAL's quiet is less quiet**: in October its quiet cases sat about 19 dB below
  the recording (Supreme Court 24, EdAcc 35-40); today the medians of all quiet
  insertions are 22 dB (CORAAL), 23 (Supreme Court), 24 (Earnings-22) and 40 (EdAcc).
  Its transcript has no row for the time between two speakers (102 minutes of the 27
  hours of ROC and PRV, measured in October). Speech in those gaps
  is thrown out by the quiet test, but soft speech could slip through. The
  clearest CORAAL and EdAcc cases are in `findings/failures/invented/shortlist.csv`;
  this folder's clearest-30 is still Supreme Court only.
