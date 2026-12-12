# Does a strong language model "smooth" what was said?

11 November 2026. Made by `tools/find_smoothing.py`. Processor only, about two minutes.

**Brought up to date on 8 December 2026.** The tables in "Results" were first written from
the 11 November run. They now show the files in this folder as they are: `counts.csv`,
`types.csv`, `asymmetry.csv` and `pairs.csv.gz` from the 18 November run ("Sample v2" at the
end), and the restart and AAE rates from `findings/failures/edits/` as last written (22 Nov
and 8 Dec). Where a reading changed, the text says what it was on 11 November. The examples
(section 6) and the 30-row check are still from the 11 November run.

**Everything here is text only. Nothing was checked by ear.** Every example below is a
candidate until someone listens to it.

## The question

The engines are built differently. Parakeet is a transducer: the part of it that looks
at the words already written is tiny. The other engines write their text with a much
bigger language model. The guess is:

- A strong language model **over-smooths**. It writes fluent, usual text. That can rescue
  an unclear word. It can also override what was really said.
- Parakeet **under-smooths**. It stays near the sound. When it is unsure it writes garble
  or a non-word, which costs it on word error rate. But sometimes it may be truer to the
  audio than a tidier transcript.

This note looks for both directions in the same place: short spots where Parakeet and a
language-model engine come out differently against the reference.

## The engines

| Engine | Design | Text side (the part that writes words) | Style it was trained or told to write |
|---|---|---|---|
| Parakeet TDT 0.6B v3 | Transducer | Prediction network, about 12M | Mostly Whisper large-v3's output, then 7,500 h of human transcripts. Filler policy not stated |
| Canary-1b-v2 (EdAcc only) | Encoder-decoder | Own decoder, 151M | Mostly Whisper large-v3's output. Not stated |
| Whisper large-v3 | Encoder-decoder | Own decoder, about 0.9B | Web captions and Whisper large-v2's output. Looks tidied |
| Granite Speech 4.1 2B (EdAcc only) | Audio encoder + text LLM | LLM, about 1.6B | Not stated |
| Qwen3-ASR 1.7B | Audio encoder + text LLM | LLM, 1.7B | Not stated |
| Nemotron 3.5 Transcribe | Audio encoder + text LLM | LLM, 30B (34B in all, 4.3B active) | Told by its prompt: "Wording: verbatim, including fillers and repetitions" |

Sources: `engine-architectures.md`, `runpod-nemotron-estimate.md` section 1,
`findings/nemotron/README.md`. Parakeet is the only engine with a weak language model.
Canary's decoder is small next to the others but still twelve times Parakeet's.

## The confound, up front

**Design and style are mixed together, and this data cannot pull them apart.** The engines
differ in how big their language model is. They also differ in what kind of transcript
they learned from (word for word, or tidied), and Nemotron is told to be verbatim by its
prompt. There is only one weak-language-model engine, so anything special about Parakeet's
training looks the same as something special about its design.

Two results already in the repository show style matters a lot:

- Qwen3 and Whisper both have a strong text side. Qwen3 keeps about 70% of the Supreme
  Court's restarts. Whisper keeps about 5%.
- Nemotron with its verbatim prompt sits nearer the verbatim Earnings-22 reference.
  The same model with the clean prompt sits nearer the clean one (table below).

So every finding here is worded "consistent with" the design. None is proof of it.

## Method

1. Every recording the line-up compares: 730 recordings (Supreme Court 258, CORAAL 271,
   Earnings-22 125, EdAcc 76); 6,182,937 reference tokens in the 18 Nov run (6,200,723 on
   11 Nov). Engines are lined up word
   by word against the reference by `tools/lineup.py` (benchmark rule, so fillers like
   "uh" and "um" are already removed and "don't" is "do not").
2. A run of differences next to each other is one edit. Only short edits count: up to
   three tokens on each side, as in `find_meaning_changes.py`. Short edits of all engines
   that overlap are merged into one **spot**.
3. At each spot every engine is **match** (wrote exactly the reference's tokens),
   **differs** (has a short edit there) or **unclear** (its differences run past the
   spot; not counted either way). The same number written another way ("13.3" and
   "thirteen point three") counts as a match.
4. Spots in overlapping talk are left out, the same way `find_meaning_changes.py` does.
5. Each spot gets a direction:
   - **lm_recovered** (A): Parakeet differs, at least one language-model engine matches.
   - **lm_overrode** (B): Parakeet matches, at least one language-model engine differs.
   - **parakeet_alone_vs_reference** (C): Parakeet differs, every other engine matches,
     and what Parakeet did is something a transcriber tidies away (a repeated word, a
     cut-off word, a small extra word, another form of the same word). Spots where
     Sonnet doubted the reference and Parakeet differs are put here too, flagged. This
     is a listening list, not a finding.
6. B spots where Sonnet doubted the reference are left out (366 spots in the 11 Nov run).
7. Simple features for each engine that differs:
   - **non-word**: it wrote a word that is "not known" (seen fewer than 2 times in all
     the references and fewer than 5 times in references and outputs together). Rough:
     a rare real word like "deity" can be flagged.
   - **freq_ratio**: how common its word is next to the reference's word, counted in the
     references of all four data sets. Above 1 means it wrote the more usual word.
   - **sound_alike**: 0 to 1, how alike the letters are. Rough: letters, not sounds.
   - **type**: a guess (the list is in the script and in `types.csv`).

"Language-model engine" here means Qwen3, Nemotron and Whisper, plus Canary and Granite
on EdAcc. Rates are per 1,000 reference words so engines can be compared. Canary and
Granite rates are over EdAcc's words only.

## Files

| file | what |
|---|---|
| `pairs.csv.gz` | one row per spot, 241,157 rows in the 18 Nov run (23 MB zipped; not in git; `pandas.read_csv` opens it as it is). Columns: `corpus, part, recording, start, end, direction, key_engine, type, record, text_<Engine>, match, differ, alone, non_word, freq_ratio, sound_alike, sonnet_meaning, sonnet_cause, reference_doubt, record_context, context_<Engine>, type_<Engine>, record_tokens, ref_token`. `start` is the reference word's time in seconds. `key_engine` is the engine whose features the row shows (Parakeet for A and C; the differing engine for B). `alone` means it is the only engine that differs |
| `counts.csv` | spots per data set, direction and engine, and per 1,000 reference words |
| `types.csv` | per data set and engine: how many of its differences fall in each type |
| `asymmetry.csv` | per data set and engine: non-word share, frequency test, Sonnet labels |

`pairs.csv.gz` is big. Ask before committing it; the script rebuilds it in two minutes.

## Results

### 1. How many spots, by direction and data set

| | Supreme Court | EdAcc | CORAAL | Earnings-22 | All |
|---|---|---|---|---|---|
| A. lm_recovered | 29,788 | 8,397 | 36,466 | 21,923 | 96,574 |
| B. lm_overrode | 27,943 | 18,048 | 57,845 | 29,515 | 133,351 |
| C. parakeet_alone_vs_reference | 4,218 | 483 | 3,518 | 3,013 | 11,232 |
| Total | 61,949 | 26,928 | 97,829 | 54,451 | 241,157 |

(18 Nov run. On 11 Nov: A 95,990, B 146,770, C 8,826, 251,586 in all. B fell most on the
Supreme Court, 36,353 to 27,943.)

B is bigger than A mostly because B has three to five engines that can differ and A
has one. The fair comparison is engine by engine, below.

### 2. Engine by engine, per 1,000 reference words

"Parakeet differs, this engine matches" is A and C together. "Parakeet matches, this
engine differs" is B.

| Engine | Parakeet differs, engine matches | Parakeet matches, engine differs | Who is ahead at short spots |
|---|---|---|---|
| Qwen3 | 68,629 (11.10) | 48,814 (7.89) | Qwen3 |
| Nemotron | 76,758 (12.41) | 51,709 (8.36) | Nemotron |
| Whisper | 69,724 (11.28) | 68,050 (11.01) | level (Whisper, just) |
| Canary (EdAcc) | 4,010 (13.17) | 8,011 (26.30) | Parakeet |
| Granite (EdAcc) | 4,144 (13.61) | 7,932 (26.04) | Parakeet |

By data set, per 1,000 words (A only, then B):

| | Supreme Court | EdAcc | CORAAL | Earnings-22 |
|---|---|---|---|---|
| A, Qwen3 matches | 5.58 | 16.29 | 12.31 | 14.54 |
| A, Nemotron matches | 6.25 | 17.36 | 16.32 | 13.57 |
| A, Whisper matches | 6.67 | 13.19 | 11.66 | 14.03 |
| B, Qwen3 differs | 3.97 | 10.65 | 13.53 | 10.73 |
| B, Nemotron differs | 3.91 | 19.37 | 14.02 | 10.37 |
| B, Whisper differs | 3.04 | 14.63 | 20.59 | 20.48 |
| B, Canary differs | | 26.30 | | |
| B, Granite differs | | 26.04 | | |
| C (any) | 1.29 | 1.59 | 2.15 | 3.08 |

So a strong language model does not put an engine ahead of Parakeet by itself. Qwen3 and
Nemotron are ahead. Canary and Granite are behind, and the next table shows why. Whisper is
now level with Parakeet (11.28 against 11.01). **This changed:** on 11 Nov Whisper was
behind (10.84 against 12.85). Its B spots fell from 79,698 to 68,050, most of the fall on
the Supreme Court (5.55 to 3.04 per 1,000 words). The main change to Whisper between the two
runs was its re-run with word timestamps off (W1, in the line-up since 16 Nov).

### 3. What kind of difference each engine makes (per 1,000 reference words)

Counted where the other side wrote the reference. Canary and Granite are EdAcc only, so
compare them with the EdAcc Parakeet column.

| Type | Parakeet | Qwen3 | Nemotron | Whisper | Parakeet (EdAcc) | Canary | Granite |
|---|---|---|---|---|---|---|---|
| non-word | 0.35 | 0.07 | 0.06 | 0.06 | 1.13 | 0.43 | 0.38 |
| name misspelt or changed | 2.50 | 0.57 | 0.61 | 0.54 | n/a | n/a | n/a |
| different word, much rarer | 0.53 | 0.21 | 0.19 | 0.19 | 0.90 | 0.46 | 0.43 |
| different word, much more common | 0.60 | 0.16 | 0.16 | 0.18 | 1.44 | 0.92 | 0.63 |
| different word, similar frequency | 0.84 | 0.26 | 0.27 | 0.35 | 1.75 | 1.33 | 0.85 |
| another form of the same word | 1.88 | 0.86 | 0.87 | 0.92 | 3.01 | 2.24 | 1.70 |
| one small word for another | 1.61 | 0.69 | 0.71 | 0.73 | 2.50 | 1.25 | 1.35 |
| small word left out | 2.02 | 1.82 | 0.99 | 2.06 | 3.62 | 4.75 | 5.28 |
| small word put in | 1.67 | 0.46 | 1.48 | 0.88 | 2.94 | 1.61 | 1.14 |
| content word left out | 0.63 | 0.43 | 0.26 | 1.08 | 1.25 | 2.49 | 2.51 |
| repeated word left out (restart deleted) | 0.78 | 0.55 | 0.38 | 2.41 | 3.81 | 7.82 | 8.53 |
| repeated word put in | 1.17 | 0.64 | 0.63 | 0.20 | 1.24 | 0.06 | 0.06 |
| filler or listener's noise put in ("hm") | 0.02 | 0.05 | 0.07 | 0.00 | 0.07 | 0.01 | 0.01 |
| AAE feature standardized (CORAAL) | 0.07 | 0.02 | 0.01 | 0.04 | | | |

(EdAcc's reference is all capitals, so names cannot be spotted there.)

What this shows:

- Parakeet makes about **five times** as many non-words as the three main language-model
  engines, about **four times** as many name errors, and **two to four times** as many
  word-for-word swaps of every kind.
- Whisper, Canary and Granite lose to Parakeet mainly by **deletions**: they leave out
  repeated words (restart deletion, a kind of non-verbatim transcription), small words
  and content words. Qwen3 and Nemotron do not do this. So restart deletion follows the
  engine's style, not the size of its language model.
- Whisper's "repeated word put in" was 1.74 on 11 Nov, odd for an engine that deletes
  restarts. A look at 12 of them then showed a word written twice with nothing in the
  reference ("could do [do] this"), and the guess was that they came from where Whisper's
  30-second windows join. **That guess fits what happened next:** in the re-run with word
  timestamps off (W1), which changed only how Whisper steps from one window to the next, it
  is 0.20. Canary's and Granite's (0.30 to 0.06) fell after their pieces were joined by
  matching words (13 Nov).
- Nemotron's "hm" insertions (0.40 on 11 Nov) were a listener's "mm-hm" written down, which
  fits its verbatim prompt. Since 13 Nov "hm", "hmm" and "mm" are fillers, ignored in
  scoring like "um" (`site-decisions.md`), so few are left (0.07).
- Parakeet's "repeated word put in" rose from 0.86 to 1.17 between the two runs (EdAcc 0.64
  to 1.24). Not looked into.

### 4. The asymmetry test

For each engine: of the spots where it differs and the other side matches, what do its
own differences look like? (`asymmetry.csv`, all four data sets together.)

| | Parakeet | Qwen3 | Nemotron | Whisper | Canary | Granite |
|---|---|---|---|---|---|---|
| Differences counted | 107,806 | 48,814 | 51,709 | 68,050 | 8,011 | 7,932 |
| Share with a non-word | **6.3%** | 2.5% | 2.2% | 1.8% | 1.6% | 1.5% |
| Word swaps (a word on each side) | 47,236 | 18,157 | 18,230 | 20,333 | 2,674 | 2,307 |
| Swap wrote a MORE common word than the reference | 52.5% | 47.7% | 49.6% | 47.4% | 49.1% | 50.2% |
| Swap wrote a word 5 or more times as common | 21.7% | 16.9% | 16.7% | 17.7% | 24.0% | 22.7% |
| Swap wrote a word 5 or more times rarer | 20.8% | 21.2% | 19.9% | 19.3% | 18.7% | 20.3% |
| Median sound-alike score (rough) | 0.57 | 0.57 | 0.50 | 0.50 | 0.53 | 0.50 |
| Spots with a Sonnet label | 9,141 | 2,907 | 2,612 | 3,707 | 579 | 483 |
| Sonnet: garbled | **39.2%** | 15.9% | 16.0% | 26.5% | 8.5% | 15.3% |
| Sonnet: changed or opposite | 44.1% | 46.6% | 48.9% | 46.6% | 38.2% | 57.6% |
| Sonnet: same or reworded | 16.7% | 37.5% | 35.1% | 26.9% | 53.4% | 27.1% |

The same pattern holds when only spots where one engine alone differs are counted (the
`only this engine differs` rows of `asymmetry.csv`): non-words 8.1% for Parakeet against
1.8 to 3.2%; garbled 44.5% against 5 to 31%.

Reading it:

- **Consistent with the guess:** Parakeet's differences are non-words two and a half to
  four times as often, and Sonnet calls them garbled far more often. The language-model
  engines' differences are more often a rewording that keeps the meaning.
- **Not consistent with the guess:** the over-smoothing signature was "rare word in,
  common word out". The language-model engines do **not** show it more than Parakeet.
  Their swaps go to a more common word a little *less* often than Parakeet's (47 to 50%
  against 52.5%), and Parakeet makes far more rare-to-common swaps per 1,000 words (0.60
  against 0.16 to 0.18). On word frequency all the engines look alike.
- Labels cover 19,590 of the 241,157 spots (8.1%; 16,389 of 251,586 on 11 Nov): the judge only read
  `find_meaning_changes.py` candidates, which leave out names, non-words and restarts.
  Cases were matched by text and time, because the judge's case list was being rebuilt
  while this ran. So the Sonnet rows describe meaning-change candidates, not all spots.

### 5. The rates already computed, in one place

**Restarts kept** (`findings/failures/edits/restart-rates.csv`, share of the reference's
restarts the engine wrote):

| | Parakeet | Qwen3 | Nemotron | Whisper | Canary | Granite |
|---|---|---|---|---|---|---|
| Supreme Court | 44.0% | 69.6% | 51.0% | 5.4% | | |
| CORAAL | 66.1% | 61.0% | 71.4% | 22.5% | | |
| Earnings-22 | 67.9% | 67.3% | 66.7% | 8.9% | | |
| EdAcc | 60.1% | 73.8% | 75.3% | 50.5% | 21.9% | 14.9% |

Counted 8 Dec 2026 from the file as written that day. Parakeet is in the middle, not at the
top: on each data set Qwen3 or Nemotron keeps more, except Earnings-22, where all three are
within 1.2 points.

**AAE grammar standardized** (`findings/failures/edits/dialect-rates.csv`, component
"all", the nine features pooled, 6,870 places in the record; counted 8 Dec 2026 from the
file as last written, 22 Nov):

| | Parakeet | Qwen3 | Nemotron | Whisper |
|---|---|---|---|---|
| kept | 58.3% | 61.0% | 71.8% | 49.9% |
| standardized | 19.9% | 18.2% | 12.0% | 24.4% |

On 11 Nov the same count (6,907 places) gave standardized 19.7%, 18.1%, 11.9% and 23.8%;
the order has not changed. Parakeet standardizes AAE grammar more than Qwen3 and Nemotron
(for third-person -s, 41% against 30% and 21%). That goes against the guess.

**Earnings-22, two human references** (`findings/nemotron/subset10-two-references-with-nemotron.csv`
and `findings/earnings22/subset10-two-references.csv`; ten calls, fillers kept,
punctuation ignored; error rate against each reference). These files still hold the runs of
1-10 Nov, from before Whisper's and Parakeet's re-runs and the Nemotron repairs; the newer
rescoring of these calls is in `findings/literature-vs-ours/` (`litcheck4.py`, 8 Dec):

| | against verbatim reference | against clean reference | nearer to |
|---|---|---|---|
| Parakeet | 9.8% | 15.4% | verbatim |
| Qwen3 | 11.0% | 9.6% | clean, just |
| Whisper | 13.0% | 7.1% | clean |
| Nemotron, verbatim prompt | 15.4% | 21.6% | verbatim |
| Nemotron, clean prompt | 17.7% | 12.3% | clean |

One model, two prompts, two styles. Style can be set without changing the design.

**Sonnet's causes** (`findings/judge/answers-claude-sonnet-5-5-full-v1.csv`, ask
`cause`, the 2,829 cases it held on 11 Nov; not counted again): "usual phrase" was the cause in 18 of 933 Parakeet cases (1.9%),
18 of 737 Qwen3 (2.4%), 24 of 1,001 Whisper (2.4%), 3 of 84 Granite and 0 of 74 Canary.
Small numbers and no real difference. "Sound-alike" was 39% for Parakeet, 37% for Qwen3,
38% for Whisper.

**Garbled share over all judged cases** (`findings/with-nemotron/judge/sonnet-by-engine.csv`,
written 10 Nov on the runs of then, garbled out of labelled): Parakeet 33.9%, Whisper 20.8%, Granite 15.3%, Qwen3 12.2%,
Nemotron 11.9%, Canary 9.4%.

### 6. Examples

All three lists were picked by reading, for clear cases a reader can follow without
audio, from the 11 Nov run; an engine's words at a spot may differ in its runs now. The words
in **[ ]** are the spot in the reference. None was heard.

#### A. The language model recovered it (Parakeet differs, every other engine matches)

1. *Supreme Court, 21-588, 1:11:17*: added a provision saying there would be no **[stare]** decisis effect of any decision reached by the
   - Parakeet: **styard** · Qwen3, Nemotron, Whisper: **stare**
2. *Supreme Court, 09-993, 36:13*: documented a serious association between long-term use of **[metoclopramide]** and tardive dyskinesia
   - Parakeet: **metaclobromide** · Qwen3, Nemotron, Whisper: **metoclopramide**
3. *Supreme Court, 24-1056, 10:09*: which walks through empirically that **[abscondments]** tend to occur early
   - Parakeet: **abscomments** · Qwen3, Nemotron, Whisper: **abscondments**
4. *Supreme Court, 16-8255, 59:06*: whether Mr. English was, in fact, investigating his **[alibi]** defense.
   - Parakeet: **alibide** · Qwen3, Nemotron, Whisper: **alibi**
5. *Supreme Court, 24-7351, 23:02*: The determination of fact here is that she **[waived]** or, really, more accurately, forfeited.
   - Parakeet: **weighed** · Qwen3, Nemotron, Whisper: **waived**
6. *Supreme Court, 10-174, 54:56*: think that you have a Federal common law **[cause]** of action against anybody in the world?
   - Parakeet: **course** · Qwen3, Nemotron, Whisper: **cause**
7. *Supreme Court, 10-382, 16:30*: has a thousand trust accounts for a thousand **[tribes.]** Okay.
   - Parakeet: **trials.** · Qwen3, Nemotron, Whisper: **tribes.**
8. *Earnings-22, 4466251, 24:15*: bottlenecks, and currency volatility will be the main **[headwinds]** for our operations.
   - Parakeet: **headbands** · Qwen3, Nemotron, Whisper: **headwinds**
9. *Earnings-22, 4474327, 6:40*: extremely well protected by our three year rolling **[hedging]** program.
   - Parakeet: **hitching** · Qwen3, Nemotron, Whisper: **hedging**
10. *Earnings-22, 4466718, 15:46*: we have already **[disbursed]** during this year 26 trillion pesos
    - Parakeet: **disboarded** · Qwen3, Nemotron, Whisper: **disbursed**
11. *Earnings-22, 4484563, 0:46*: Our speakers on the **[call]** today are Paul Hudson, Chief Executive Officer
    - Parakeet: **cloud** · Qwen3, Nemotron, Whisper: **call**
12. *CORAAL, VLD_se0_ag4_f_01_1, 9:14*: it goes back and forth until all the **[marbles]** are outside of the circle
    - Parakeet: **mobbers** · Qwen3, Nemotron, Whisper: **marbles**
13. *CORAAL, DCB_se1_ag2_m_02_1, 23:29*: to wear only dresses that came past their **[knees]**
    - Parakeet: **needs.** · Qwen3, Nemotron, Whisper: **knees**
14. *EdAcc, EDACC-C29_P1, 5:39*: YOU'RE CRAVING FOR A FOOD NOW YOU GET **[PIZZA]** INSTANTLY YOU EAT IT
    - Parakeet: **PISA** · Qwen3, Nemotron, Whisper, Canary, Granite: **pizza**
15. *EdAcc, EDACC-C50, 14:45*: REALLY SLEEZY GENIE HE FINDS AND LIKE UH **[THE GENIE]** WAS VOICED BY NORM
    - Parakeet: **Eugenie** · Qwen3, Nemotron, Whisper, Canary, Granite: **the genie**

Parakeet's versions are close in sound and far in sense. That fits "stays near the
sound". It also fits "knows fewer words". Text cannot tell these apart.

#### B. The language model overrode it (Parakeet matches the reference)

Semantic errors, where the engine wrote a usual word that changes the sense:

1. *CORAAL, DCB_se2_ag1_m_01_1, 4:10*: got tired of throwing the ball we would **[start]** playing soccer.
   - Parakeet: **start** · Qwen3, Nemotron, Whisper: **stop**
2. *Earnings-22, 4468654, 35:50*: The uh, the- the **[bad]** news about the Verigene two, is that the
   - Parakeet, Nemotron, Whisper: **bad** · Qwen3: **good**
3. *Supreme Court, 25-197, 2:33*: appellate jurisdiction? No. District courts can only exercise **[original]** jurisdiction.
   - Parakeet, Nemotron, Whisper: **original** · Qwen3: **appellate**
4. *Supreme Court, 09-11121, 23:18*: what others might think are special characteristics or **[subjective]** characteristics.
   - Parakeet, Qwen3, Nemotron: **subjective** · Whisper: **objective**
5. *CORAAL, LES_se0_ag4_m_02_1, 37:39*: There was nobody in there. Yeah, that makes **[more]** sense.
   - Parakeet, Qwen3, Nemotron: **more** · Whisper: **no**
6. *CORAAL, PRV_se0_ag1_f_02_1, 25:40*: I would tell 'em my mom was working. **[Don't]** call my mom.
   - Parakeet, Qwen3: **Don't** · Nemotron, Whisper: **I would**
7. *Supreme Court, 17-155, 46:47*: think there's any need for the Court to **[expend]** its resources in this way
   - Parakeet, Qwen3: **expend** · Nemotron, Whisper: **expand**

Non-verbatim transcription, where the engine standardized how the speaker talks:

8. *CORAAL, DCB_se3_ag3_m_02_1, 1:08:23*: Sometimes individuals come there with issues at home **[theirselves.]**
   - Parakeet: **theirselves.** · Qwen3, Nemotron, Whisper: **themselves**
9. *CORAAL, DCA_se2_ag1_m_01_1, 29:29*: buy wine and fix up a ham and **[tater]** salad.
   - Parakeet, Whisper: **tater** · Qwen3, Nemotron: **potato**
10. *CORAAL, DCB_se1_ag1_f_01_1, 20:35*: Like, oh my God, something's **[finna]** happen.
    - Parakeet, Nemotron: **finna** · Qwen3, Whisper: **gonna**
11. *CORAAL, ATL_se0_ag2_m_02_1, 29:20*: **[It's]** a lot of rats in this music industry.
    - Parakeet, Nemotron: **It's** · Qwen3, Whisper: **There's**
12. *CORAAL, DCA_se3_ag1_f_02_1, 0:44*: Sometime I have to beat him cause he **[play]** so much.
    - Parakeet, Nemotron: **play** · Qwen3, Whisper: **plays**
13. *EdAcc, EDACC-C07, 2:54*: DAY SHIFT FROM NINE THROUGH FIVE OR TEN **[TILL]** SIX WHATEVER
    - Parakeet, Qwen3, Nemotron: **till** · Whisper, Canary, Granite: **to**
14. *Supreme Court, 10-238, 19:23*: or didn't fund raise because of this law. **[There's]** some claims to the contrary in your briefs
    - Parakeet, Nemotron: **There's** · Qwen3, Whisper: **There are**
15. *CORAAL, DTA_se1_ag4_f_01_1, 8:53*: I've never seen a farmer who could **[who could]** still look young.
    - Parakeet: **who could** · Qwen3, Nemotron, Whisper: **(nothing)** (restart deleted)

These are the clearest cases, not typical ones. Parakeet does the same things too
(table 3 and section 5); it is just not doing them at these spots.

#### C. Listening list: Parakeet alone against the reference

Parakeet wrote something every other engine and the reference lack. It looks like a
restart or cut-off word that a transcriber would tidy away. It could also be Parakeet
stuttering on its own. Only listening can say.

1. *Supreme Court, 21-499, 1:11*: reference "It gives **[]** defendants a windfall benefit"; Parakeet "It gives **[it gives]** defendants a windfall benefit"
2. *Supreme Court, 09-751, 39:55*: reference "because, as I **[]** indicated"; Parakeet "because, as I, **[as I]** indicated"
3. *Supreme Court, 09-1476, 47:51*: reference "it would **[]** be protected by the Petition Clause"; Parakeet "it would **[it it would]** be protected"
4. *Supreme Court, 09-5801, 55:51*: reference "Well, the **[]** Court's decision in"; Parakeet "Well, the **[the uh the]** court's decision in"
5. *Supreme Court, 10-6, 32:18*: reference "takes a product from a **[]** manufacturer"; Parakeet "from a **[from a]** manufacturer"
6. *Supreme Court, 16-299, 19:59*: reference "the agencies **[]** acting under their general rule-making authority"; Parakeet "the agencies **[act]** acting under"
7. *Supreme Court, 20-659, 53:23*: reference "So we look to **[]** analogous common law torts"; Parakeet "we look to **[an]** analogous common law torts"
8. *Supreme Court, 24-1046, 44:06*: reference "the level of generality to **[]** justify the opposite"; Parakeet "to **[just]** justify the opposite"
9. *Supreme Court, 25-6, 1:03:39*: reference "has used it for **[]** well over a century"; Parakeet "for **[w]** well over a century"
10. *Supreme Court, 09-1227, 40:14*: reference "gives her 8 years. **[Isn't]** that something"; Parakeet "Uh **[is isn't]** that uh something"
11. *Earnings-22, 4481552, 39:21*: reference "And so, **[it's]** going to be a continuous sort of"; Parakeet "so **[it it's]** going to be"
12. *Earnings-22, 4469088, 12:25*: reference "Apologies. Um, **[I'm,]** I'm told that the sound keeps cutting out"; Parakeet "apologies **[I I'm]** I'm told"
13. *Earnings-22, 4479944, 43:45*: reference "passed through the **[]** muster"; Parakeet "pass pass through the **[the]** muster"
14. *EdAcc, EDACC-C38_P2, 4:36*: reference "YES YOU HAVE **[]** TO MENTION THIS"; Parakeet "Yes, you have **[you have]** to mention this"
15. *CORAAL, LES_se0_ag3_m_02_1, 46:00*: reference "because i if **[you've]** seen it"; Parakeet "because it if **[you if you've]** seen it"

In `pairs.csv.gz` the best rows to listen to first are `type` `repeat_added` (3,315 in the
18 Nov run; 1,524 on 11 Nov) and `cutoff_added` (273; 205). `small_word_added` (3,646; 3,073)
is mixed. `word_form` (3,722; 3,731) is mostly Parakeet dropping an ending ("kill" for
"killed") and is the weakest part of the list.

## The check I did on my own output

I read 30 random rows of each direction from the final file of the 11 Nov run (seed 2026).

- **A, lm_recovered:** direction right in 30 of 30, and all 30 are real differences.
  Type guess reasonable in 29 of 30 (a drug name with a digit in it, "interleukin-2",
  was called a number).
- **B, lm_overrode:** direction right in 30 of 30. 29 of 30 are real differences (one
  is "Uh-huh" split in two by the line-up). Type guess reasonable in 28 of 30.
- **C, listening list:** all 30 fit the rule. 7 are a repeated word Parakeet may have
  kept ("I [I] think"). 6 are an extra small word that could go either way. 14 are a
  changed word form that looks more like Parakeet's own slip, and 1 is "'em" for "them".
  2 are reference-doubt rows, and both do look like reference errors ("historical
  leverages" where three engines wrote "averages").

An earlier draw of 30, before the last fixes, turned up the same words written another
way ("etc." for "et cetera", "supply's" for "supply has", "Ms." for "Miss"). Those are
still in the file, roughly 1 row in 15 to 30.

Totals reconcile: the three directions added up to the 251,586 rows of that run's
`pairs.csv.gz`, and the four data sets to the same (they do again in the 18 Nov run,
241,157). A second run gave the same files, byte for byte.

## What this does and does not show

It shows:

- At short spots Parakeet writes non-words, misspelt names and sound-alike wrong words
  several times as often as the engines with a strong language model. Those engines wrote
  the reference's word there. This is consistent with a language model recovering words.
- The language-model engines' own differences are more often fluent: a rewording, a
  standardized form, a deleted restart, and sometimes a usual word that flips the sense.
  This is consistent with a language model overriding the audio.
- Parakeet alone has about 11,200 spots (18 Nov run; about 8,800 on 11 Nov) where it wrote
  a repeat or extra piece nobody else did. Some of these may be speech the transcript tidied away.

It does not show:

- **That design is the cause.** Style and design are confounded, and there is one weak
  engine. Whisper deletes restarts and Qwen3 keeps them; Nemotron changes style with its
  prompt. Parakeet keeps fewer restarts than Qwen3 on the Supreme Court and EdAcc, and
  standardizes more AAE grammar than Qwen3 or Nemotron.
- **A frequency signature of over-smoothing.** The language-model engines do not replace
  rare words with common ones more often than Parakeet does.
- **That Parakeet is "truer to the audio" anywhere.** Nothing was heard. The reference
  is treated as right in A and B, and it is not always right.
- **Anything about long stretches.** Only spots of up to three tokens are counted. Long
  garbled or invented passages, loops and skipped speech are other tools' business.
- Spots near a join between audio pieces or near set-aside lines are not flagged yet
  (`start` is there so they can be).
- The name, non-word and type columns are rough guesses. Use them to sort, then read.

## A judge question for these pairs (draft, not run)

The current judge question asks whether one engine changed the meaning. This one would
show the judge both engines at once and ask which is literal and which is smoothed.

**What the judge sees:** the reference with a few lines either side and the spot in
[[ ]], then two versions of the spot, "Engine 1" and "Engine 2", in random order with no
engine names. One is Parakeet's and one is a language-model engine's.

**Draft wording:**

> Two speech-to-text engines wrote the marked spot differently. A transcript can go wrong
> in two ways. It can be too literal: it follows the sound and writes something that is
> not a word or makes no sense. Or it can be smoothed: it writes fluent, ordinary text
> that is tidier or more usual than what the reference has. Compare each engine with the
> reference at the marked spot. Judge only from the text. If the reference itself looks
> wrong or tidied, say so.

**Answer schema (JSON):**

```
{
  "reason": "one or two sentences",
  "engine_1": "matches | literal | smoothed | other_error",
  "engine_2": "matches | literal | smoothed | other_error",
  "smoothing_type": "none | usual_word | grammar_fixed | dialect_standardized |
                     restart_or_filler_deleted | word_added | other",
  "smoothed_agrees_with_reference": "yes | no | not_applicable",
  "meaning_changed": "yes | no",
  "reference_looks_tidied_or_wrong": "yes | no",
  "confidence": 1 to 4
}
```

**A batch of about 3,000:**

| Direction | Per data set | Total | How drawn |
|---|---|---|---|
| A, lm_recovered | 250 | 1,000 | Parakeet alone differs; half non-word or name, half real-word swaps |
| B, lm_overrode | 350 (EdAcc: 70 per engine; others: about 117 per engine) | 1,400 | one language-model engine differs, or several write the same thing; names, numbers and fillers left out |
| C, parakeet_alone_vs_reference | 150 | 600 | `repeat_added` and `cutoff_added` first, then `small_word_added` |

Draw at random within each cell with a fixed seed, so the shares can be scaled back up
to the counts above. Send 200 of them twice with the order swapped, to see how often the
answer follows the position. C rows are for ranking the listening list, since the judge
cannot hear them either.

## AI use

Claude Code wrote `tools/find_smoothing.py` and this note, picked the examples by reading
the output, and did the 30-row checks. The Sonnet labels come from the earlier judge runs.

## Sample v2 (18 Nov 2026): drawn again after the repairs

`tools/find_smoothing.py` was run again (it had last run on 13 Nov, with the "hm" rule and
Canary's and Granite's re-joined runs, but before the Whisper W1 / Parakeet guarded / Nemotron
spliced switch and numbers read whole; corrected 8 Dec, this said 12 Nov) with the CORAAL
speaker fix: an error across two of the record's lines is left out only when the lines are two
speakers'. Spots: 249,362 then, 241,157 now (CORAAL +2,254; Supreme Court -7,773; Earnings-22
-2,602). Only 890 of v1's 3,146 judged spots were found again at the same start, so the sample
was drawn again with the same design (`judge-sample-v2.csv`, 3,000 + 200 swapped) and sent
(batch msgbatch_017vPWaUzVQSM5cqCV9EV69s, 3,200 answers, 0 invalid, $9.26; Noah approved
spending under $10 on 18 Nov). v1's sample and answers are kept unchanged.

The tables: `summary-v1.txt` and `summary-v2.txt` (`judge_smoothing.py --summary`). Shares of
the cases drawn:

| | v1 | v2 |
|---|---|---|
| B: the language-model engine "smoothed" | 62.3% | 67.3% |
| B: it was "too literal" | 21.1% | 15.6% |
| B: restart or filler deleted | 38.4% | 43.1% |
| C: Parakeet "smoothed" | 17.8% | 4.3% |
| C: Parakeet "too literal" | 76.0% | 89.8% |
| C: "word added" type | 16.8% | 4.2% |
| C: the reference looks tidied or wrong | 31.5% | 39.5% |

C moved most: much of what looked like Parakeet adding words on 12 Nov came from our pipeline
(the Parakeet guarded repair and numbers read whole removed those spots). v1 drew 546 C cases
(some cells ran short), v2 the full 600. **The smoothing page reads v2 since 18 Nov** (Noah
approved); tools/build_clip_panel.py, the listening panel, still reads v1.

### Which engine smooths most? Per hour of audio (v2, `tools/smoothing_rates.py`)

Noah (18 Nov): "I don't suspect parakeet of over smoothing. If anything, parakeet might
undersmooth. I suspect qwen3 of oversmoothing." Each judged case weighted back to its cell, a
verdict counted for every engine that wrote the same words, divided by hours; 95% ranges and
the Qwen3 comparisons by drawing the judged cases again within their cells (300 times).

- **Parakeet** is called smoothed under 2 times an hour everywhere, and "too literal" 15-27
  times an hour on the Supreme Court, CORAAL and Earnings-22: it under-smooths, as Noah
  thought. (The design takes Parakeet as the yardstick, so it is measured only where it alone
  differs; this is not a neutral test of Parakeet.)
- **Smoothing of any kind:** Whisper most on every data set except the Supreme Court (CORAAL
  126/h, Earnings-22 159/h; Qwen3 95 and 76), largely restarts and fillers deleted.
- **Content smoothing** (a usual word, grammar, dialect, words added; not restarts or
  fillers): Qwen3, Whisper and Nemotron within chance of each other on every data set, except
  that on the Supreme Court Qwen3 does it less than Nemotron (7.2 vs 10.0/h).
- **Smoothing that changes the meaning:** Qwen3 is highest on CORAAL (14.5/h, 95% 9.0-19.9),
  more than Nemotron (+7.1/h, 95% +2.7 to +13.2) but within chance of Whisper (+4.4/h, -1.0 to
  +9.5); on Earnings-22 it does it less than Whisper (-4.7/h); elsewhere within chance.

So Qwen3 over-smooths in one place the data can show: meaning-changing smoothing on CORAAL,
ahead of Nemotron. It is not the heaviest smoother overall; Whisper is. Judged from text by
Sonnet, not heard.
