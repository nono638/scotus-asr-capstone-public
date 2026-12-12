# Word times: where they were wrong, and how they were repaired

Written 12 November 2026. Every engine's transcript gives each word a start and end time.
Error rates do not use those times (they line up words, not seconds). But the times decide:

- which copy of a word is kept where two pieces of audio overlap;
- where the audio clip on a site card is cut;
- how much of the engine's text a judge is shown around a spot;
- where the skip search looks for "missing" words;
- what counts as words written over quiet audio;
- on the Supreme Court set, the time given to each word of the reference, which has no
  times of its own and borrows them from the engines.

So a wrong time can make a sound transcript look like a failure. Two engines had wrong
times, for different reasons. Both were our handling, not the models' hearing.

## 1. Nemotron: its own times drift on long pieces

Nemotron runs on 55-minute pieces, as NVIDIA documents. Its own word times
(`ctc_timestamps`) drift on pieces that long. `tools/check_word_times.py` compares each
engine's time for a word with the middle value of the other engines' times for it:

| Data set | Recordings where Nemotron's median word was over 1 s off |
|---|---|
| Supreme Court | 161 of 258 |
| Earnings-22 | 48 of 125 |
| CORAAL | 2 of 271 |
| EdAcc | 3 of 76 |

The worst recording was off by 528 s. Whole five-minute windows held no words and the next
held twice too many.

**Repair** (`tools/retime_words.py`, used by `tools/nemotron_fallback.py`): each Nemotron
word takes the time Parakeet gives the same word, then Whisper, then Qwen3. Only runs of
three or more matching words count. Words nobody else wrote are spread evenly between
their neighbours. After the repair no recording is more than 1 s off.

This also changed which words were kept where a 55-minute piece meets a stretch taken from
the 280-second run, so Nemotron's error rates moved a little (mean per recording, both
scoring rules): EdAcc 14.96 to 13.31, CORAAL 13.30 to 13.15, Supreme Court 6.77 to 6.73,
Earnings-22 14.16 to 14.13.

## 2. Qwen3, Granite and Canary: the forced aligner fails late in a long piece

These three write text only. A separate model, the forced aligner
(`pipeline/scotus_asr/asr/aligner.py`), says when each word was said. We give it Qwen3's
280-second pieces whole. Late in a piece it often puts a run of words on one instant, or
squeezes the rest of the piece into a few seconds. In one Earnings-22 piece about 140
words in a row carried the time 760.6 s, though they were spoken between 740 s and 805 s.
About three Qwen3 pieces in four had 20 or more words on one instant, nearly always in the
last 14 seconds.

Share of words more than 2 s (and more than 10 s) from where Parakeet has the same word.
Parakeet's times are the model's own. Whisper is shown as the level of ordinary noise.

| Data set | Engine | Over 2 s, before | Over 10 s, before | Over 2 s, after |
|---|---|---|---|---|
| Supreme Court | Qwen3 | 2.13% | 0.21% | 0.01% |
| Supreme Court | Whisper | 0.17% | 0.00% | (unchanged) |
| CORAAL | Qwen3 | 3.49% | 0.68% | 0.01% |
| CORAAL | Whisper | 0.72% | 0.01% | (unchanged) |
| Earnings-22 | Qwen3 | 6.15% | 2.18% | 0.01% |
| Earnings-22 | Whisper | 0.37% | 0.02% | (unchanged) |
| EdAcc | Qwen3 | 4.69% | 1.01% | 0.05% |
| EdAcc | Granite (60 s pieces) | 2.79% | 0.40% | 0.21% |
| EdAcc | Canary (40 s pieces) | 1.54% | 0.08% | 0.10% |
| EdAcc | Whisper | 0.84% | 0.07% | (unchanged) |

**What it did to the text.** Words said in the last four seconds of a piece should be
dropped, because the next piece has them too. Stamped with a time before the join, they
were kept, so the raw files hold about ten words twice at most Qwen3 joins (35,591 words
on the Supreme Court set). This was already known and already handled:
`scoring/seams.py` removes those repeats whenever a transcript is read for scoring. What
is new is the cause. After that clean-up Qwen3 has a repeat left at 110 of 3,976 Supreme
Court joins, against about 50 for Whisper at plain five-minute marks (speakers do repeat
themselves), so the error rates were not inflated. `tools/check_seam_repeats.py` makes
both counts (`findings/audit/seam-repeats.csv` after the clean-up, `seam-repeats-raw.csv`
before).

**What it did to everything timed.** A Qwen3 card could play the wrong seconds of audio.
The thin-piece scan read 405 Qwen3 pieces as "stopped early" when the words were all
there with squeezed times. And the Supreme Court reference borrowed its word times from
Qwen3 first.

**Repair** (`tools/retime_aligned.py`), changing as little as possible. Inside each piece:

1. Find the time Parakeet (then Whisper) gives each word they share with the engine, runs
   of three or more matching words only.
2. A word keeps its own time when that is within 2 s of the other engines' time for it.
   A word no other engine wrote keeps its own time when it falls between the trusted
   times of its neighbours. Any other word takes the other engines' time, or is spread
   between its neighbours.
3. Starts never go backwards.

Words moved (`aligner-repair.csv` has one row per recording):

| Data set | Engine | Words | Moved | Moved over 5 s |
|---|---|---|---|---|
| Supreme Court | Qwen3 | 3,165,551 | 2.69% | 50,866 |
| CORAAL | Qwen3 | 1,544,096 | 4.19% | 29,425 |
| Earnings-22 | Qwen3 | 989,165 | 7.23% | 44,915 |
| EdAcc | Qwen3 | 299,090 | 5.25% | 8,394 |
| EdAcc | Granite | 274,974 | 3.11% | 2,555 |
| EdAcc | Canary | 280,478 | 1.62% | 639 |

The text is not touched. The original files are kept in each run's
`superseded-aligner-times-2026-11-12/`.

**Error rates after rescoring.** On the Supreme Court set and Earnings-22 nothing changed,
because scoring there lines up words and never reads a time. CORAAL and EdAcc set some
stretches of the reference aside from scoring (overlapping talk, redacted names), and the
engine's words inside those seconds are set aside by their times. So corrected times change
which words count. Qwen3's CORAAL error rate went from 18.12 to 17.95 (394 of 1,084 rows
changed). On EdAcc 13 Granite rows, 3 Canary rows and 1 Qwen3 row changed, with no change
to the rounded rates.

**A windowed aligner was tried and set aside.** Aligning each piece in 100-second windows
cut the typical error on the bad Earnings-22 piece from 22 s to 0.08 s, but on a sparse
EdAcc piece it put 335 words in the first 100 seconds. Without trusted times to say which
words belong in which window it is not safe. The repair above could supply those times
if the aligner's own are ever needed.

## Limits

- The repaired times of Nemotron, and of the moved words of the other three, are no
  longer independent of Parakeet and Whisper. Any measure that compares engines by their
  times must say so.
- A new Qwen3 run needs `tools/retime_aligned.py` too, or shorter pieces for the aligner.
  The engine code has a note; it has not been changed to do this by itself.
- `per-recording.csv` is from `tools/check_word_times.py`.

## Files

- `per-recording.csv`: each engine's time offsets, recording by recording.
- `aligner-repair.csv`: words moved by the aligner repair, recording by recording.
- Tests: `pipeline/tests/test_retime.py`.
