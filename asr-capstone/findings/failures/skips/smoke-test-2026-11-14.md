# Smoke test of the skip fixes, 14 November 2026

Before re-running days of GPU work, each proposed fix was tried on a few recordings and
scored with the project's own line-up (`tools/lineup.py`) and skip checks
(`tools/find_skips.py`), against the transcripts the site uses now. Scripts and test
transcripts: session scratchpad `smoke/` and `D:/scotus-corpus/experiments/skips-smoke/`
(not in git). Research behind the choices: `skips-research-2026-11-14.md` beside this file.

**Test set.** Whisper: 15 recordings (its 7 cards, the recordings with the most Whisper
skips in each data set, and EdAcc C29 and C54 as controls the investigation blamed on the
engine). Parakeet: 30 (those 15, its 5 cards with 24-5438 as the engine control, and its
worst recordings). Chosen for having skips, so the gains are larger than across all data.

## Whisper: word timestamps off, word times from the aligner (W1) - adopted

| data set | standard WER now | W1 | W2 (batched, VAD pieces) |
|---|---|---|---|
| Supreme Court (5) | 6.14% | **5.79%** (all 7 skips back) | 6.07% |
| EdAcc (4) | 13.63% | **12.80%** | 14.67% |
| CORAAL (4) | 18.64% | **16.89%** | 18.70% |
| Earnings-22 (2) | 23.56% | **21.69%** | 46.08% |
| all 15 | 12.64% | **11.65%**, skips 42 -> 14 | 14.99% |

- W1 recovers 25 of 42 skips (80%+ of their words) and creates 5 new ones; insertions fall
  on every data set (Supreme Court 598 -> 371). What is left is mostly the interviewer's
  short turns in CORAAL and the EdAcc controls: the engine.
- W2's voice detector threw away speech (Earnings-22 deletions 788 -> 6,276). Rejected.
- **How much of the old Whisper output survives:** only 51% of its error chunks (39% of
  errors of 3+ words) are identical in W1; 70% of the words wrong now are still wrong. Once
  one window start moves, every later window starts somewhere else and Whisper writes
  some of it differently. So Whisper's cards and judge answers must be matched against the
  re-run (`tools/update_cases.py` keys) before they are reused.
- Built into the pipeline as `engine_options.word_times: aligner` (`config/whisper-w1.yaml`,
  commit da89da5); on EDACC-C57_P1 it writes the smoke output word for word. Full re-run
  queued 14 Nov 22:27 (about 33-40 GPU hours).

## Parakeet: the blank-stretch re-read

| version | skips left (of 58) | back (80%+) | WER (now 10.57%) | Earnings-22 WER (now 20.48%) |
|---|---|---|---|---|
| P2: blanks of 2 s+, lead-in 1.5 s (then 0.75 s) | 18 | 26 | 10.58% | 22.15% |
| P15: blanks of 1.5 s+ | 13 | 28 | 10.63% | 22.53% |
| P2c: P2, kept only when two of lead-ins 1.5/0.75/2.5 s agree (60% of words, in order) | 26 | 21 | 10.36% | 20.03% |
| P2c5: five lead-ins (+0.5, 3 s) | 22 | 23 | 10.37% | 20.36% |
| P2cw: five lead-ins + 8 s and 10 s either side | 18 | 25 | 10.36% | 20.60% |

- **Without a guard the re-read writes gibberish over foreign-language speech.** On two
  Earnings-22 calls with Korean interpreting, Rev's English reference has nothing and
  Parakeet left it blank; re-read with an English lead-in, it wrote "Could you go to the
  Chibangong bo..." (740 of the 1,232 words P2 added on Earnings-22 were extra words). It
  also looped "the same thing is that the same thing" over silence. Parakeet gives no word
  confidence, so the guard is agreement: real speech reads the same from different lead-ins
  (the investigation's 16-1161 test: 0.5-5 s lead-ins all gave the question), guesses do not.
  With it, words written over audio the voice detector calls silent fell from 398 to 89.
- The lead-in is matched by text, not time: Parakeet stamps the word before a stall late
  (16-1161: "the state." at 3046.08 with Kagan's question starting about 3045.0), so a
  time cut would drop the question's opening.
- More readings recover more skips but let a little gibberish back in on Earnings-22.
- **Chosen: P2cw8** (Noah, 15 Nov), below. Built into the engine as
  `ParakeetEngine.reread_gaps_guarded` and applied to the finished runs by
  `tools/reread_parakeet_guarded.py` (new `run-*-parakeet-guarded` folders), after the
  Whisper re-run.

### A stricter agreement for the wide readings (P2cw8, 15 Nov)

P2cw with agreement raised from 60% to 80% of words:

| version | skips left (of 58) | WER | Supreme Court | Earnings-22 | words added: right / wrong / extra | in VAD silence |
|---|---|---|---|---|---|---|
| P2c | 26 | 10.36% | 5.74% | 20.03% | 962 / 211 / 126 | 89 |
| **P2cw8** | 20 | **10.33%** | 5.65% | 20.26% | 1,364 / 336 / 259 | 240 |
| P2cw | 18 | 10.36% | 5.64% | 20.60% | 1,434 / 407 / 412 | 293 |

P2cw8 keeps most of what the wide readings recover (Supreme Court: 530 right and 40
extra words added, against 317 and 25 for P2c) and halves their extra words. Its extra
words are mostly on the two calls with Korean interpreting (Earnings-22 extra: P2c 58,
P2cw8 148, P2cw 264), e.g. "Sabungi, Chura Manjagun, Ityong panel..." over speech Rev's
English reference leaves out.

### Short pieces cut at pauses: tried, worse (15 Nov)

Two other projects fixed the same stall by never giving Parakeet long audio
(superlinked/sie PR #624: pieces of at most 30 s cut at the quietest 100 ms; Sussurro
PR #202: about 8 s). Our October test (`findings/parakeet-stall/`) cut at fixed times,
so this was tried on the same 30 recordings: pieces of 15-30 s ending at the quietest
100 ms, each decoded fresh (V30), and V30 with the P2c re-read on top (V30c).

| version | skips left (of 58) | new skips | WER | Supreme Court | Earnings-22 | CORAAL | EdAcc |
|---|---|---|---|---|---|---|---|
| now (300 s + 4 s re-read) | 58 | - | 10.57% | 5.87% | 20.48% | 16.22% | 13.24% |
| P2c | 26 | 1 | 10.36% | 5.74% | 20.03% | 15.96% | 13.03% |
| V30 | 67 | 51 | 11.67% | 7.75% | 22.68% | 15.59% | 12.86% |
| V30c | 34 | 22 | 10.88% | 6.74% | 21.82% | 15.10% | 12.71% |

Parakeet still stalls inside 30 s pieces (as Sussurro #194 found at 20-30 s), and with
less audio around each word it writes more wrong and extra words on the Supreme Court
(insertions 1,634 -> 2,769). Slightly better on CORAAL and EdAcc, clearly worse on the
two data sets with long turns. So long pieces plus the guarded re-read stay, as in
October. Script: smoke `pause_smoke.py`.

## The stall is the model, not our set-up

The same 300 s chunks of 7 stalled cases, decoded four ways, wrote the same words:
the runs' set-up (GPU, float16, transformers); the processor at float32 (no CUDA, no
driver); a greedy loop written here from NeMo's TDT decoder; and onnx-asr 0.12 (NVIDIA's
NeMo export to ONNX, its own audio front end and decoder, onnxruntime on the processor) -
888, 869, 906, 905, 775 and 764 words, as in the runs. So the stall after a full stop is in
the weights. What was ours is the re-read that should have caught it.
