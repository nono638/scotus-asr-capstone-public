# Set-aside lines, word-time drift and hallucination: what the sources say

Research brief gathered on 11 November 2026 by a Claude Code research agent, from primary
sources (SCTK docs, papers, model cards, source code, GitHub issues), for the set-aside fix
(`drop_set_aside` in `pipeline/scotus_asr/scoring/metrics.py`; measurements in
`findings/set-aside/`). Claims marked *(inference)* are the agent's reasoning, not a source's.

## The bug it was gathered for

A reference line that cannot be scored fairly (CORAAL `/slashes/`, EdAcc read-aloud passages)
was set aside, and every engine word whose midpoint time fell inside the line's span was
dropped, with no margin. Engine word times drift, so words belonging to the line leaked out
and counted as insertions ("invented words"), and real neighbouring words drifted in and were
dropped (charged as deletions).

## 1. Excluded regions in scoring

- **NIST SCTK.** `IGNORE_TIME_SEGMENT_IN_SCORING` "ignores all hypothesis words whose
  time-midpoints occur within the reference segment's beginning and ending time"; no collar
  is described. Our old rule was exactly this.
  https://raw.githubusercontent.com/usnistgov/SCTK/master/doc/infmts.htm,
  https://raw.githubusercontent.com/usnistgov/SCTK/master/doc/sclite.htm
- **asclite** filters UEM regions by mid-time too; `-time-prune` is an alignment tolerance,
  not a margin. https://raw.githubusercontent.com/usnistgov/SCTK/master/doc/asclite.pod
- **Optional words `(word)`** are forgiven when deleted (`-D`); alternations `{a / b / @}`
  allow a null word. No SCTK token absorbs an unknown number of words.
  https://raw.githubusercontent.com/usnistgov/SCTK/master/doc/options.htm
- **Collars.** MeetEval's tcpWER lets words match within a collar, recommended 3-5 s
  ("the tcpWER is close to the desired WER for a collar between 3 s and 5 s"),
  https://arxiv.org/pdf/2307.11394; CHiME-8 DASR uses 5 s. No published convention for a
  margin around ignored WER regions was found.
- **Hub-4 1997** scores unintelligible speech `(( ))` text-wise: a deletion of the best-guess
  words is no error, a match is no error, anything else is a substitution; overlapping speech
  is not scored. https://catalog.ldc.upenn.edu/docs/LDC2001S91/h4ne97sc.htm
- **Faria et al. 2022 (Switchboard):** "The NIST tools can misalign hypotheses with
  word-level timestamps that differ slightly from the reference utterance-level
  segmentation"; optional words reward engines that leave them out. https://arxiv.org/pdf/2206.06192

### CORAAL

- User guide (https://talkbank.org/ca/access/0docs/CORAAL.pdf, pp. 14-18): `/.../` marks
  unsure transcription (often a best guess), `/unintelligible/`, `/inaudible/`, `/??/`,
  redactions `/RD-NAME-#/` (replaced by tones), **and mispronounced words written as said,
  e.g. `/Folumbus/`** - so not every slashed line is uncertain.
- **Koenecke et al. 2020** (https://pmc.ncbi.nlm.nih.gov/articles/PMC7149386) used
  interviewee-only snippets of 5-50 s with interviewer overlaps removed; their code
  (https://raw.githubusercontent.com/stanford-policylab/asr-disparities/master/src/transcript_cleaning_functions.py)
  deletes the unintelligible/redaction tags and keeps best-guess words as ordinary words. No
  timing logic.
- **Open ASR Leaderboard long-form** (https://arxiv.org/pdf/2510.06961) scores whole CORAAL
  recordings as text, with no timestamps involved.
- **ESB** (https://arxiv.org/pdf/2210.13352) drops TED-LIUM's ignore segments per utterance.

## 2. Word-time accuracy by engine

NVIDIA's Nemotron 3.5 Transcribe technical report, Table 15 (word-boundary F1 within 200 ms;
vendor-run) (https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3.5-Transcribe-Technical-Report.pdf):

| Data set | Nemotron 3.5 | Qwen3-ASR + ForcedAligner | Parakeet TDT v3 | Whisper large-v3 (DTW) |
|---|---|---|---|---|
| AMI-IHM | 80.0 | 63.8 | 70.7 | 54.0 |
| CALLHOME | 81.1 | 71.1 | 77.7 | 64.5 |
| LibriSpeechMix 1-speaker | 95.8 | 97.95 | 93.2 | 73.1 |

- **Qwen3-ForcedAligner-0.6B** (https://arxiv.org/pdf/2601.21337): 80 ms bins, inputs up to
  300 s; English mean shift 37.5 ms (clips) and 58.6 ms (300 s) against pseudo-labels, on
  clean speech. The official toolkit aligns 180 s pieces (we use 280 s). Its repair step
  interpolates runs of bad predictions between anchors
  (https://raw.githubusercontent.com/QwenLM/Qwen3-ASR/main/qwen_asr/inference/qwen3_forced_aligner.py),
  which can spread words evenly across a silence *(inference: one way to get a 3 s error)*.
  Zero-length spans are an open issue (https://github.com/QwenLM/Qwen3-ASR/issues/197).
- **Parakeet TDT:** times from predicted durations on 80 ms frames; "may delay the duration
  emission which leads to inaccurate word-level start and end timestamps"
  (https://arxiv.org/pdf/2505.15646). No published offset figures.
- **Whisper (DTW):** cross-attention timings "are prone to timestamp inaccuracies"
  (WhisperX, https://arxiv.org/pdf/2303.00747); pauses get folded into the next word's start
  (CrisperWhisper, https://arxiv.org/pdf/2408.16589).
- **Nemotron:** a CTC adapter on 40 ms frames aligns the text after decoding, refined by
  diarization boundaries; long-form protocol 55-minute pieces, no VAD - as we ran it.

Each engine drifts its own way, so one fixed time margin cannot treat them equally.

## 3. Hallucination over silence

- **Whisper:** about 1% of API transcriptions held invented phrases (Careless Whisper,
  https://arxiv.org/pdf/2402.08021); on non-speech audio large-v3 wrote text 40% of the time,
  larger beams wrote more, VAD pre-segmentation cut it most (https://arxiv.org/pdf/2501.11378).
- **Parakeet:** HALAS (https://arxiv.org/pdf/2606.23048) found high hallucination on hard
  Earnings-22 segments for Parakeet-TDT v2 (33.7%) and Whisper large-v3 (23.8%); stock fillers
  ("you", "thank you", "okay", "yeah").
- **Qwen3-ASR:** trained with non-speech data; no measured silence-hallucination rate found;
  repetition loops reported (https://github.com/QwenLM/Qwen3-ASR/issues/129).
- **Nemotron:** loops on 7 of 451 long recordings in NVIDIA's runs; its reported long-form
  figures apply a loop-collapse guardrail (12.87% without, 10.98% with).
- **Comparability:** VAD, beam and conditioning changes alter what is tested; apply to every
  engine or none, and report them. Our fix changes none of them: it is scoring only.

## 4. What it means for the fix

- Decide from the words, with time only as a limit - what `drop_set_aside` does. A time
  margin alone large enough for Qwen3's drift swallows real words: on CORAAL a 5 s margin
  took error rates from about 13% to about 29% (`findings/set-aside/`).
- Choose the limit from measured drift, covering the worst engine; report a sweep.
- Report: the rule, how much is set aside per data set, words dropped per engine, error rates
  old and new, whether the ranking changes, and that decoding settings were not changed.

## Not confirmed

Whether sclite's `-D` also forgives substitutions; any English human-labelled accuracy figure
for Qwen3-ForcedAligner; any NVIDIA offset figure for Parakeet TDT; whether Parakeet v3 was
trained on non-speech audio.
