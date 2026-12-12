# What the literature found, and whether we see it

Written 13 November 2026 as a draft section for the site's findings page. A Claude Code
sub-agent (AI) wrote it from the papers in `literature/pdfs/` and the project's saved
files. It ran nothing on the GPU.

Brought up to date on 8 December 2026, also by a Claude Code sub-agent, on the data as they
stand that day: Whisper's re-run without word timestamps, Parakeet's guarded re-read,
Nemotron's repaired runs, the "hm" rule in the scoring and Sonnet's latest answers. Every
number below is from that day. One verdict changed: the link between pauses and
insertions in silence is now "we see it weaker", because a new control takes away most of
it (see the first point below).

For each finding in a paper we hold, `claims.csv` has: what the paper found, with its number
and conditions; our closest measure and number; how we worked it out; how comparable the
two really are; and a verdict. The verdicts are **we see it**, **we see it weaker**, **we
see it stronger**, **we do not see it** or **not comparable**. This page gives the short
version.

## The comparisons

| Paper | What they found | What we find | Comparable? | Verdict |
|---|---|---|---|---|
| Koenecke et al. 2024 (Careless Whisper) | 1.4% of ~10 s clips had a hallucination (Whisper API, 2023): about 5 an hour if one per clip | Whisper large-v3: 0.11 insertions in silence an hour; 0.04 an hour of three or more words | partly | we see it weaker |
| Koenecke et al. 2024 | Hallucination looked OpenAI-only: the six other services had 0 | Whisper has the *fewest* insertions in silence of our four engines; Qwen3, Parakeet and Nemotron have more, beyond chance | partly | we do not see it |
| Koenecke et al. 2024 | 38% of hallucinations were harmful (violence, made-up people, false authority) | Sonnet rated 0.5% of 1,124 insertions in silence a "wrong fact" or worse (1.4% of the 284 phrase-length ones) | no | not comparable |
| Koenecke et al. 2024 | More hallucination where there is more silence (aphasia 1.7% vs 1.2%) | CORAAL interviews with more pause time have 2.2 times the insertions in silence per hour; per hour of pause time the gap stays for Parakeet and Qwen3 but not for Whisper or Nemotron | partly | we see it weaker |
| Koenecke et al. 2020 (PNAS) | WER 0.35 for Black speakers vs 0.19 for white (five 2019 services) | CORAAL 12.2-16.3%; we have no white-speaker baseline | no | not comparable |
| Koenecke et al. 2020 | Princeville worst, DC next, Rochester as low as the white sites | Same order for all four engines: PRV 17-23%, DC 9-18%, ROC 6-10%; gaps beyond chance | yes | we see it |
| Koenecke et al. 2020 | Black men 0.41 vs Black women 0.30 | Men 1.7-2.6 points higher (15-18% higher, not 37%); beyond chance for all four engines | partly | we see it weaker |
| Li et al. 2024 | Analog-tape parts of CORAAL do worse: recording quality is a confounder | Tape parts (DCA, DTA, PRV) 5.6-6.3 points worse than digital, all engines, beyond chance | partly | we see it |
| Radford et al. 2022 (Whisper) | Long-form WER, Whisper large-v2: Earnings-22 12.6%, CORAAL 19.6% | Whisper large-v3: Earnings-22 12.2%, CORAAL 16.3% | partly | we see it |
| Jones et al. 2019 (Testifying while Black) | Court reporters got 82.9% of AAE words right | Engines get 83.7-87.8% of CORAAL words right | partly | not comparable |
| Del Rio et al. 2022 (Earnings-22) | English and Germanic calls easiest, Asian and Other Romance hardest; Asian, Other Romance, Spanish/Portuguese differ from English | All four engines put the seven regions in the same order; those three regions beyond chance for every engine; African and (mostly) Slavic too | yes | we see it |
| Sanabria et al. 2023 (EdAcc) | Whisper 16.4% dev, 19.7% test | Whisper large-v3 12.6% dev, 13.9% test | partly | we see it weaker |
| Sanabria et al. 2023 | Worse on Jamaican, Indonesian, Nigerian, Kenyan English | Conversations with such a speaker 2.4-3.2 points worse, all engines, beyond chance; L2 speakers as a group are not worse | partly | we see it |
| McNamara et al. 2024; Heuser et al. 2024 | OpenAI 13.1% against the verbatim reference, 6.4% against the clean one; human references differ 10-20%; the reference moves WER up to 5 points | Whisper 12.8% and 6.8% on the same calls; the two human references differ 13.4%; Whisper and Parakeet move 5.7-6.0 points | yes | we see it |
| Heuser et al. 2024 | Whisper writes non-verbatim text with more deletions | Whisper drops more words than the other three main engines on all four data sets, beyond chance (CORAAL 10.5% vs 4.7-7.7%) | partly | we see it |
| Ellis et al. 2025 (WER is Unaware) | WER correlates poorly with the real impact of errors | Parakeet beats or ties Whisper on WER on all four sets but makes more meaning changes on all four, beyond chance; on the Court Nemotron is worse than Qwen3 on WER with no more meaning changes | partly | we see it |
| Saadany et al. 2025 (UK Supreme Court) | Whisper 9.6% and 15.3% on two UK Supreme Court cases | Whisper 5.5% on 258 US Supreme Court arguments | partly | we see it weaker |

## The most interesting agreements and disagreements

1. **Whisper is not the hallucinating engine here.** Koenecke et al. found hallucination
   only in Whisper (API, 2023). With our test (words written where the audio is quiet and
   the reference has nothing), Whisper large-v3 has the lowest rate of the four engines and
   Parakeet the most whole made-up phrases. And the rates are low for everyone: Whisper's
   0.11 an hour is far below the roughly 5 an hour that 1.4% of 10-second clips would
   give. Possible reasons: OpenAI's late-2023 fixes, our long recordings (each piece is
   decoded with real speech around it, not as an isolated 10-second clip), and our test,
   which only looks at quiet stretches and has not been listened to. Their link between
   silence and hallucination shows up only in part. CORAAL interviews with more pause time
   have about twice the rate per hour of audio. But our test can only fire in gaps, so we
   also counted per hour of pause time. Then Parakeet and Qwen3 still have 2.6 to 2.9
   times the rate in the interviews with more pauses, beyond chance. Whisper and Nemotron
   have no gap at all. For Whisper, the engine Koenecke et al. studied, the gap was within
   chance even per hour of audio (0.15 against 0.10).
2. **The CORAAL patterns from 2020 still hold, smaller.** The site order (Princeville worst,
   Rochester best) is the same for every 2025 engine, and men still score worse than women
   for all four engines, though the gap is less than half the 2020 size in relative terms
   (15-18% against 37%). Li et al.'s point also holds: the three parts recorded on tape are
   5.6-6.3 points worse. Princeville is both the most dialect-dense part and a cassette
   recording, so we cannot say which causes what.
3. **Error counts and meaning changes do not rank engines the same way** (Ellis et al.'s
   point). Parakeet has a lower error rate than Whisper on three data sets and the same
   rate on the Court, yet Sonnet finds more meaning changes in Parakeet's text on all four.
   Part of this is the kind of error: Whisper's extra errors are mostly words left out,
   which the meaning search does not count, while Parakeet's are swapped words.

The plainest agreement is Earnings-22: every engine puts the regions in the same order, with
the same easiest and hardest regions as in Del Rio et al., and Whisper large-v3's scores
against the two human references land within 0.4 points of McNamara et al.'s OpenAI figures
on the same calls.

## The weakest comparisons

- **Koenecke 2020's race gap**: we have only Black speakers (CORAAL), so the gap cannot be
  measured. Comparing CORAAL with the Supreme Court is not a race comparison.
- **Jones et al.'s court reporters**: "engines get as many words right as court reporters
  did" is tempting, but Jones chose short utterances dense in AAE grammar and scored them
  by hand. CORAAL is whole interviews scored by a program.
- **Koenecke 2024's 38% harmful**: their harm themes and our 0-4 severity scale measure
  different things, and most of our cases are one or two words.
- **Saadany et al.**: two UK cases against 258 US arguments, Whisper version unknown.
- **Ellis et al.**: only the abstract was read (the paper is not in `literature/pdfs/`), and
  our impact labels come from an AI reading text, not from experts.

## How the numbers were worked out

- **Error rates** come from `site/data/recordings.csv`: errors (substituted + dropped +
  added) over reference words, pooled across recordings, on the benchmark rule.
- **Comparisons between groups or engines** use a bootstrap over recordings (4,000 draws,
  95% range). "Beyond chance" means the range leaves out zero; "within chance" means it
  includes zero.
- **Insertions in silence** come from `findings/failures/invented/candidates.csv`. On
  13 November, rows whose only word was "hm" had to be left out by hand: 664 rows, 663 of
  them Nemotron's. Since then the scoring treats every spelling of "hm" as a filler, so no
  such rows are left. Nemotron still has the most (0.78 an hour).
- **Pause time** for the CORAAL split is the share of each interview not covered by a
  reference speech turn. As a control, the rates are also counted per hour of that
  non-speech time (time inside the transcript with no reference turn), since that is the
  only time our test can fire in.
- **Hallucination is defined differently.** Koenecke et al. count text with no basis in the
  audio, confirmed by people reviewing it. Ours is an insertion in a stretch the voice
  detector calls quiet, with no reference turn there, and nobody has listened. The audit of
  46 site cards in this category (`findings/audit/cards.csv`, 22 November) found 8 caused by
  our own handling (piece joins, timing, the guarded re-read), 5 where the reference is
  doubtful and 6 that text cannot settle.
- **Meaning labels** are Claude Sonnet's (`findings/judge/answers-claude-sonnet-5-5-full-v1.csv`,
  ask "meaning"), from text only; the AI never heard the audio. Cases with `not_counted`
  set are left out, and so are spots where every engine wrote the same thing
  (`source == "all-agree"`), which are filed under one engine only for display.
- **Canary and Granite** appear only on EdAcc. They were re-decoded on 13 November, but
  most of the words they leave out still sit where our pieces join, so the site holds
  their deletion rates back. They appear only in the EdAcc accent row and as a note in the
  deletions row.
- **Held-back deletion rates.** The site does not show deletion rates where most of the
  left-out stretches show a sign of our own handling (`DELETIONS_HELD` in
  `tools/site_stats.py`): Nemotron on the Supreme Court and Earnings-22, Canary and Granite
  on EdAcc. The deletions row leaves them out of its ranges and names them separately.
- **Earnings-22 Subset 10** (the two-reference row) is scored again on today's runs by
  `litcheck4.py`, the same way as `tools/subset10_two_refs.py`.
  `findings/earnings22/subset10-two-references.csv` still holds the older runs of 1 November.
- **CORAAL groups**: the interviewee's sex comes from the file name (`_m_`, `_f_`); tape vs
  digital from the CORAAL user guide (DCA and DTA reel-to-reel, PRV cassette).
- **EdAcc accents**: from each speaker's own description of their accent and first
  language in EdAcc's `linguistic_background.csv`. Eight conversations include a speaker
  naming Jamaica, Nigeria, Kenya or Indonesia.
- The scripts that printed these numbers are in `tools/literature_vs_ours/` (`litcheck.py`,
  `litcheck2.py`, `litcheck3.py`, `litcheck4.py`), and `write_claims.py` writes
  `claims.csv` from them. The numbers in `write_claims.py` are typed in from their output of
  8 December 2026, on the data as they stood that day. That includes the "hm" rule in the
  benchmark scoring (added 13 November), so the error rates and the insertion counts both
  have it. The hand corrections made to `claims.csv` on 13-14 November are now in
  `write_claims.py` too, so it is again the one source for `claims.csv`.
