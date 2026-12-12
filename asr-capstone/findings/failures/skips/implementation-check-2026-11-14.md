# Are the deletions the engines' fault? Implementation check, 14 November 2026

Noah, listening to the deletion cards: the missed speech is clear and the engine wrote the audio around it well, so the fault is likely our pipeline. A Claude sub-agent tested that by re-decoding the 16 carded skips and, for the rate, all 456 Parakeet and 119 Whisper skip candidates, changing one setting at a time on the same GPU set-up as the runs. Its report, unedited, follows. Scripts and raw results were in the session scratchpad (skips_investigation/) and are not kept.

## Skips investigation: most of the 16 cards are caused by our decoding set-up, not by the engines

**Bottom line:** Noah's suspicion holds for most of the cards, but the fault is not in the chunking or stitching code. It is in two decoding choices:
- **Whisper:** faster-whisper's long-form 30 s window logic, which is switched on by `word_timestamps=True`.
- **Parakeet:** the stall re-read only reads blanks of 4 s or more, and it reads them with no lead-in.

Of the 16 cards: **10 are fixable by the set-up** (one of them depends on where the window falls rather than a clear mechanism), **4 are the engine**, and **2 are unclear**.

Every experiment reproduced the original output first, then changed one thing. Precision: GPU float16 is what the runs used. CPU float32 was used for the first Whisper tests and gave exactly the same window boundaries and text for 21-588 and 17-5639. I found the GPU at 4.6 GB free and started on the processor. After your message it showed 23.9 GB free (24.1 GB when I finished), and I used it from then on. Nothing in the repo or under `D:/` was changed. All my processes are stopped.

### 1. Verdict per hypothesis

**H1, Whisper long-form decoding: confirmed for the Supreme Court and roughly half of the rest.**
- **VAD can't be the cause.** It is off (`vad_filter: false` in `run-scotus250-whisper/config_used.yaml`; passed at `faster_whisper_engine.py:137`). `condition_on_previous_text` is also off.
- **The no-speech skip never fired.** The windows' no-speech probabilities are about 0.001–0.15, and turning that check off changed nothing.
- **Where the skips sit:** I grouped Whisper's stored segments into decode windows (segments from one window share avg_logprob, no_speech_prob and compression ratio). 20 of 23 Supreme Court skips sit at a window edge: the first 3 s, the last 5 s, or straddling the next window's start. By chance you would expect about 20%. EdAcc and CORAAL skips are spread evenly through the windows. Earnings-22 has about twice the chance rate in the last 3–5 s.
- **Mechanism.** It is in faster-whisper 1.2.1, `transcribe.py:1288-1291`: with word timestamps on, the next window starts at the aligned end of the last word.
  - *Tail* (17-5639): the model writes "at all. And" and stops. The alignment step stretches "And" over 941.84–942.52, so the next window starts at 942.52, past "there's no principled basis…" (937–942).
  - *Head* (21-588, 24-38): the next window starts mid-sentence at the aligned end of the last word (551.94 / 1557.76), and Whisper leaves out the opening fragment. Its first segment starts at 554.62.
- **One setting changed at the original window (GPU):**

| setting | 21-588 | 17-5639 |
|---|---|---|
| `word_timestamps=False` | recovered | recovered |
| `beam_size=1` | recovered | recovered |
| `condition_on_previous_text=True` | recovered | not recovered |
| temperature 0 only | no change | no change |
| no-speech check off | no change | no change |

  With word timestamps off, the window boundary falls at the model's own timestamp instead (937.74 / 552.06).
- **Fresh windows:** any window that puts the speech mid-window writes all of it (17-5639 at 905, 920 and 928.66; 21-588 at 542).
- This logic matches OpenAI's reference long-form decoding, as far as I know. So it is a library decoding procedure we chose, not a limit of the model.

**H2, Parakeet chunking and the stall re-read: confirmed.**
- The re-read's sample slicing and offsets are correct (`parakeet_engine.py:383`). It has three real faults:
  - **(a) The 4 s threshold** (`:161`, `:605`). 419 of the 456 Parakeet skips not at a seam sit in blanks under 4 s, so they were never re-read. 10-174's blank is 3.92 s.
  - **(b) No lead-in.** The re-read starts exactly at Parakeet's last word end. After a stall that can be mid-sentence. In 16-1161, "the state." is stamped at 3046.08 with zero length, but Kagan's question actually starts at about 3045.0.

    | re-read starts | result |
    |---|---|
    | at 3046.08 (as the pipeline does) | nothing |
    | 0.5, 1, 1.5, 2.5, 3 or 5 s earlier | the whole question, 20/20 words |
    | 2 s or 4 s earlier | partial / an invented sentence |

  - **(c) An empty re-read is never tried again** (`:609`).
- The stall itself reproduces at float16 and float32 and in 20 s, 60 s and 300 s windows, so the underlying stall is the model or decoder. I did not cross-check it against NeMo; it isn't installed.

**H3, Stitching and chunk seams: not a cause for these cards.**
- Granite C49 sits inside piece 4 (208–268 s), 38 s from either seam. The raw piece never wrote "I loved going to the river". The joins on both sides were decided by matching runs of 21 and 16 words.
- Re-decoded on the GPU at 5 piece positions, Granite never writes the phrase, so it is the engine.
- Parakeet and Qwen3 still use the old time-midpoint join (`keep_window`, `parakeet_engine.py:641`; `qwen3_engine.py:313`) that `stitch.py` replaced for Canary and Granite. Their seam skips (12 Parakeet, 4 Qwen3) are already counted separately. I did not audit `join_point` more widely.

**H4, Downstream text handling: not a cause.** For all 16 cards I read the engine's raw output (Whisper segments, Parakeet word lists, Granite `pieces.jsonl`): the words are not there. Rule 9 in `find_skips` covers the rest.

### 2. The 16 cards

| # | Engine | Case | Likely cause | Evidence |
|---|---|---|---|---|
| 1 | Whisper | 21-588 | Set-up: window head | Reproduced. Recovered by windows starting 10 s and 3 s earlier, word timestamps off, beam 1, conditioning on |
| 2 | Parakeet | 16-1161 | Set-up: re-read has no lead-in (engine stall underneath) | 20/20 words with 0.5–2.5 s lead-in |
| 3 | Whisper | 17-5639 | Set-up: window tail (stretched "And") | Word timestamps off and 3 shifted windows recover it |
| 4 | Parakeet | 09-1343 | Set-up: 2.72 s blank, under 4 s | Gap starting 0.3 s later, and 20/60/300 s windows, recover it. The exact-gap re-read gives only "Yeah." |
| 5 | Whisper | 24-38 | Set-up: window head | Windows 10 s and 3 s earlier, and a fresh 60 s window, recover it |
| 6 | Parakeet | 10-174 | Set-up: 3.92 s blank | Gap alone gives 15/15 |
| 7 | Parakeet | 24-5438 | Engine | 10 different windows at float16 and float32: never written |
| 8 | Whisper | EDACC-C46_P2 | Window position (mid-window) | All 3 alternative windows recover it |
| 9 | Whisper | EDACC-C29_P1 | Engine | 0 of 4 alternatives |
| 10 | Whisper | EDACC-C57_P1 | Set-up: window tail | Shifted windows recover it |
| 11 | Granite | EDACC-C49 | Engine | 5 piece positions: never written |
| 12 | Whisper | EDACC-C54 | Engine | 0 of 4 |
| 13 | Whisper | ROC_se0_ag2_f_03_1 | Unclear (depends on context) | 3 of 4 recover (window 3 s earlier, fresh 60 s, word timestamps off); not the window 10 s earlier |
| 14 | Whisper | LES_se0_ag3_m_02_1 | Unclear | Fresh 60 s and word timestamps off give 0.91; windows 10 s and 3 s earlier fail |
| 15 | Parakeet | VLD_se0_ag2_f_02_1 | Set-up: 3.28 s blank | Gap alone gives 9/9 |
| 16 | Whisper | DCB_se1_ag3_f_01_1 | Set-up: window tail (window ended at 29.98 s) | Windows 10 s and 3 s earlier recover it |

### 3. Across all skips

**Method.** "Recovered" means at least 80% of the missing reference words come back, in order.
- **Parakeet:** all 456 non-seam candidates, on the GPU. Three fresh decodes each: the gap alone; the gap with 1 s either side; 20 s centred on the skip.
- **Whisper:** 119 of 347. All the Supreme Court, EdAcc and Earnings-22 ones, plus 31 CORAAL (6 picked cards plus 25 random). Two decodes started at one of the run's own window starts at least 60 s before the skip:
  - a control with the same settings, which reproduced the skip in 101 of 119;
  - one setting changed: word timestamps off.

  Plus one fresh 60 s window with the skip in the middle.

**Parakeet: 291 of 456 (64%) recovered** (360 at a 60% threshold).
- Supreme Court 115/166, EdAcc 12/18, CORAAL 110/195, Earnings-22 54/77.
- In short blanks the gap alone recovers 175; another 100 need context.
- Long blanks: 15 recover only with context; 21 never recover.

**Whisper:**

| data set | skips tested | recovered with word timestamps off | recovered by either decode | at a window edge |
|---|---|---|---|---|
| Supreme Court | 23 | 20 | 20 | 20 |
| EdAcc | 16 | 5 | 8 | |
| Earnings-22 | 49 | 24 | 34 | |
| CORAAL sample | 31 | 16 | 17 | |

Recovery with word timestamps off is measured on segment text, which biases it slightly upward.

**Published rates would change a lot.**

| | now | after the fix (estimate) |
|---|---|---|
| Parakeet, Supreme Court | 0.51 an hour | about 0.15–0.2 |
| Parakeet, CORAAL | 0.65 | about 0.3 |
| Parakeet, Earnings-22 / EdAcc | about 0.56 | about 0.2 |
| Whisper, Supreme Court | 0.07 | about 0.01 |
| Whisper, Earnings-22 | | down about 2/3 |
| Whisper, EdAcc / CORAAL | | down about half |

What remains for Whisper on EdAcc and CORAAL is mostly the other speaker's short turn: that is the engine.

**Caveats:**
- **The README counts table is out of date** against `candidates.csv`: CORAAL Whisper 257 candidates vs 65 in the table; Supreme Court Parakeet 166 vs 157. Check which one the site uses.
- A fresh window is partly a second roll of the dice. Only the Supreme Court Whisper result and the Parakeet threshold and lead-in result have a clear mechanism behind them.

### 4. Fixes, ranked

1. **Parakeet re-read.**
   - Read blanks of about 2 s or more (try 1.5 / 2 / 2.5).
   - Start each re-read 1–2 s early and keep only new words that fall strictly inside the gap.
   - Retry an empty re-read once with a different lead-in.

   It can be applied to the existing runs the way `tools/reread_parakeet_gaps.py` did it, decoding only the gaps. The GPU work is small; loading the audio dominates, so roughly 2–4 hours for all four data sets. Then re-score, re-run `find_skips` (about a minute) and rebuild the site. Check that insertions in real pauses don't rise; the README says 2 s added little.
2. **Whisper:** run with `word_timestamps=False` and take the word times from the project's own forced aligner (already used for Qwen3, Canary and Granite). This needs a full re-run: about 540 hours of audio at about 19x real time is about 28 GPU hours plus the aligner. A cheaper option I did not test: re-decode a 30 s window centred on each window boundary where the next window starts more than 1 s after the last word, or where the last word is stretched more than 1 s, then splice. It is self-contained, so it doesn't lean on the other engines. faster-whisper's `BatchedInferencePipeline` is another option I did not test.
3. **Parakeet and Qwen3 seam joins:** move them to `stitch.py`. That affects only the 16 seam skips.

**Not checked:** the stall against NeMo or ONNX; Qwen3 and Canary skips; `BatchedInferencePipeline`; whole-file re-runs with any fix; the effect of any fix on word error rate.

Everything is in `C:\Users\noahc\AppData\Local\Temp\claude\7a7e27a7f0cce1d9\4e337cc9-12d1-448d-a4c4-61a6a8eef0cd\scratchpad\skips_investigation\`. The main results are `sweep_parakeet.csv`, `sweep_whisper.csv`, `whisper_position.csv`, `redecode_whisper.jsonl` and `redecode_parakeet.jsonl`; the scripts are alongside them.
