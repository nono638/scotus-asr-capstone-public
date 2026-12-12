# Long audio: what each engine's makers recommend, and what we do

Written 11 November 2026. Research only: no code was changed and nothing was run on the GPU.

**Brought up to date on 8 December 2026.** Several of our settings below changed after this
was written, and two verdicts turned out wrong. Each place says what changed, with the date:

- Canary and Granite join their pieces by matching the overlapping words since 13 Nov
  (`asr/stitch.py`; `README.md` point 5).
- Whisper's `word_timestamps=True`, called harmless here, caused skips. Whisper was run again
  with it off (W1), in the line-up since 16 Nov (section 5).
- Parakeet's stall re-read missed blanks under 4 s and had no lead-in; those skips were ours,
  not the model's. The guarded re-read is in the line-up since 16 Nov (section 2).
- Nemotron's broken stretches are found by comparing engines and transcribed again
  (16 Nov, repaired 8 Dec; `../integrity/README.md`).

The web sources were not fetched again.

**The question.** Our site says an engine "left out N words of clear speech". Some of
those may be caused by how *we* cut and join long recordings, not by the model. This note
compares our settings with what each model's authors document, and ranks the differences
by how likely they are to make a false "skipped speech" finding.

**How to read the sources.** Every web page below was fetched on 11 November 2026. The
pages were read through a tool that returns short excerpts, so quotes are short and exact
but trimmed. The Nemotron technical report is the exception: I read its PDF text directly.
Check a quote against its page before it goes in the paper. Anything I could not confirm
at the source is marked **unverified**.

Verdict words used below:

- **matches**: we do what they document.
- **deviates-harmless**: different, but it cannot plausibly lose words (or we already measured it).
- **deviates-could-lose-words**: different in a way that can drop or misplace words.

---

## 0. What all our chunked engines share

Read from the code (`pipeline/scotus_asr/`):

| Step | What we do | Where |
|---|---|---|
| Load | `librosa.load(sr=16000, mono=True)` | every engine |
| Cut | fixed-length chunks, step = chunk - overlap, no VAD, cut wherever the clock says (can be mid-word) | e.g. the `while offset < total_seconds` loop in `asr/qwen3_engine.py` |
| Join | keep a word if its **start time** is in [offset + overlap/2, offset + chunk - overlap/2). Still so for Parakeet and Qwen3; since 13 Nov Canary and Granite match the overlapping words instead (`asr/stitch.py`) | `keep_window`, `asr/parakeet_engine.py` (line 836 on 8 Dec) |
| Doubles | words both chunks kept are removed later | `scoring/seams.py` |
| Bad chunk | retry at temperatures 0, 0.2 ... 1.0 if the text looks like a loop or is completely empty | `decode_with_fallback`, `asr/base.py` 648-722 |

Three things about this shared design matter for every engine below.

**A. The join trusts word times. No vendor joins that way with borrowed times.**
NVIDIA merges overlapping chunks by matching the *tokens* (Longest Common Subsequence).
Qwen cuts with *no* overlap at a quiet spot and simply concatenates. We keep or drop
each word by its time, and for five engines that time comes from a separate aligner.
`scoring/seams.py` already documents the failure in one direction: the same word timed
at 898.20 s by one chunk and 900.29 s by the next, so both chunks keep it. The mirror
case is just as possible: chunk A times a word *after* the cut and chunk B times it
*before* the cut, so **neither** keeps it. We remove the doubles. Nothing puts the
losses back.

**B. Only 4 seconds of lead-in on each side.** The cut is the middle of the 8 s overlap.
If a chunk's model skips its first partial sentence for more than 4 s, or stops more
than 4 s before its end, those words are in neither chunk. The Whisper paper names this
as a general failure of this kind of model: "not transcribing the first or last few
words of an audio segment" (section 6, https://arxiv.org/abs/2212.04356).

**C. The retry ladder catches loops, not short answers.** `looks_like_a_loop` tests for
too many words (over 250 a minute), high compression, and back-to-back repeats.
Only a *fully empty* answer counts as "too little". A chunk where the model writes two
sentences and stops passes every test. Our own Nemotron notes found exactly this: 60
Supreme Court pieces "where the model wrote a sentence or two and then ended its
answer" and "the loop fallback retries loops, not early stops, so nothing caught them"
(`findings/nemotron/README.md`). The same gap exists for Qwen3, Voxtral, Canary and
Granite. Only Parakeet has a second net (gaps of 4 s or more are decoded again; since the
guarded re-read of 15-16 Nov, gaps of 2 s or more too). Since 16 Nov Nemotron has one of a
different kind: minutes where it does much worse than the other engines are transcribed
again on their own (`tools/broken_stretches.py`).

What the project already does about seams: `tools/find_skips.py` marks a skip `at_seam`
when it is within 2 s of a cut and keeps it off the shortlist. Counts in today's
`findings/failures/skips/candidates.csv`:

| Engine | Skip candidates | Marked `at_seam` | Share | Share expected by chance (4 s zone / step) |
|---|---|---|---|---|
| Canary | 15 | 8 | 53% | about 12% (step 32 s) |
| Granite | 23 | 8 | 35% | about 8% (step 52 s) |
| Nemotron | 195 | 15 | 8% | about 1.5% (step 272 s) or less for whole recordings |
| Parakeet | 471 | 12 | 3% | about 1.4% (step 292 s) |
| Qwen3 | 70 | 2 | 3% | about 1.5% (step 272 s) |
| Whisper | 347 | 0 | - | has no pipeline seams |

The "by chance" column is my own rough sum, not a measured figure. The point (on 11 Nov):
for Canary and Granite, seams produced skips far more often than chance. Counted again on
8 Dec 2026 from the same file, after the joins by matching words and the re-runs: Canary 9
(1 at a seam), Granite 29 (3), Nemotron 265 (9), Parakeet 162 (3), Qwen3 88 (4), Whisper
261 (0). Canary and Granite no longer stand out. The 2 s rule catches those.
It does **not** catch (a) losses up to 4-6 s from the cut, or (b) an early stop in the
middle of a chunk, which runs *up to* the next cut but may start far from it.

---

## 1. Qwen3-ASR-1.7B (+ Qwen3-ForcedAligner-0.6B)

**Sources**
- Toolkit code: https://github.com/QwenLM/Qwen3-ASR (`qwen_asr/inference/utils.py`, `qwen_asr/inference/qwen3_asr.py`)
- README: https://github.com/QwenLM/Qwen3-ASR/blob/main/README.md
- Paper: https://arxiv.org/abs/2601.21337 (HTML v2)
- Aligner card: https://huggingface.co/Qwen/Qwen3-ForcedAligner-0.6B
- Model card we load: https://huggingface.co/Qwen/Qwen3-ASR-1.7B-hf

**1. Length and long-form method**
- One pass: "naturally support single speech no longer than 20 minutes" (paper, section 2.3).
  Toolkit: `MAX_ASR_INPUT_SECONDS = 1200`.
- Aligner: "supports speech in 11 languages with durations of up to 300 seconds" (paper 3.1);
  "the maximum number of classes is 3,750, corresponding to ... up to 300s" (paper 3.2).
- **But the toolkit cuts at 180 s when timestamps are wanted:** `MAX_FORCE_ALIGN_INPUT_SECONDS = 180`
  and `max_chunk_sec = MAX_FORCE_ALIGN_INPUT_SECONDS if return_time_stamps else MAX_ASR_INPUT_SECONDS`.
- How it cuts: "Split a long audio into chunks close to max_chunk_sec, using a low-energy boundary."
  It searches 5 s either side of the target (`search_expand_sec: float = 5.0`) for the quietest 100 ms.
- Overlap: none. The docstring promises "no overlaps, no gaps".
- Merge: plain concatenation, `merged_text = "".join(...)`; times are shifted by each chunk's offset.

**2. Decoding settings**
- `max_new_tokens`: README comment "Set a larger value for long audio input." Toolkit default
  512 (transformers) or 4096 (vLLM). Their own evaluation "set `max_new_tokens=1024` using vLLM".
- Greedy (vLLM path sets `"temperature": 0.0`). No VAD, no no-speech threshold, no temperature ladder.
- Loop clean-up after decoding: `detect_and_fix_repetitions(text, threshold=20)`; collapses a
  character repeated over 20 times or a block of up to 20 characters repeated 20+ times.

**3. Documented failure modes that delete words**
- The paper has no limitations section and says nothing about early stops or omissions (checked; none found).
- The existence of `detect_and_fix_repetitions` shows loops are a known problem. A loop uses up
  the token budget, so the speech after it is lost.
- Aligner accuracy on 300 s audio is good on average: English "58.6" ms average shift on the
  "MFA-Labeled Concat-300s" rows, and 24.8 ms on human-labelled Concat-300s (aligner card). That is
  an *average* on stitched read speech. It does not rule out occasional words placed seconds away.

**4. Ours vs theirs**

| Setting | Theirs | Ours | Verdict |
|---|---|---|---|
| Chunk with timestamps | 180 s | 280 s | **deviates-could-lose-words** (misplace more than lose): inside the paper's 300 s, outside the toolkit's 180 s |
| Cut point | quietest spot within 5 s | fixed clock time, can be mid-word | **deviates-could-lose-words** at seams |
| Overlap and merge | none; concatenate | 8 s; keep by aligner start time; fuzzy de-dupe later | **deviates-could-lose-words** (point A above) |
| `max_new_tokens` | "larger for long audio"; 1024 in their evals | 2048 for 280 s | matches (about 1,100-1,500 tokens needed) |
| Loop handling | collapse repeats in the text | temperature retries, keep least repetitive | deviates-harmless for deletions |
| Token-limit hit | not flagged by them either | **not recorded at all** (Canary and Parakeet record it; Qwen3 does not) | small gap: a cut-off chunk is invisible |

**Already measured, and reassuring:** `findings/qwen3-official-check.csv` ran Qwen's own
settings on 12 recordings. Our word totals are within about 2% of theirs and, on 11 of 12, a
little *higher* (for example 9,827 against 9,798). So our set-up is not dropping words in
bulk. Their settings score slightly better on 11 of 12, which `scoring/seams.py` puts
down mostly to seam repeats. That check compares totals; it does not show whether single
skip cards sit at our seams.

---

## 2. Parakeet TDT 0.6B v3 (through transformers, not NeMo)

**Sources**
- Card: https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3
- NeMo chunked script: https://github.com/NVIDIA/NeMo/blob/main/examples/asr/asr_chunked_inference/rnnt/speech_to_text_buffered_infer_rnnt.py
- Paper (Canary v2 and Parakeet v3): https://arxiv.org/abs/2509.14128
- transformers docs: https://huggingface.co/docs/transformers/main/en/model_doc/parakeet
- User report: https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3/discussions/42

**1. Length and long-form method**
- One pass: "supporting audio up to 24 minutes long with full attention (on A100 80GB)" "or up to
  3 hours with local attention" (card). Local attention is switched on in NeMo with
  `change_attention_model(self_attention_model="rel_pos_local_attn", att_context_size=[256, 256])`.
- NeMo buffered inference: "Buffered inference will use large chunk sizes (5-10 seconds) + some
  additional buffer for context." For TDT the merge must be the TDT one: the script raises
  "merge_algo must be 'tdt' for TDT models". Defaults `chunk_len_in_secs: float = 1.6`,
  `total_buffer_in_secs: float = 4.0`.
- The card's streaming example uses `chunk_secs=2`, `left_context_secs=10.0`, `right_context_secs=2.0`.
- The transformers docs give **no** long-audio method at all (searched the page for long, chunk, seconds).

**2. Decoding settings**
- NeMo caps tokens per frame: `max_steps_per_timestep: int = 5` in the buffered script; transformers
  config `max_symbols_per_step ... defaults to 10`. No VAD, no temperature, no no-speech threshold.

**3. Documented failure modes that delete words**
- Card: "Not recommended for word-for-word/incomplete sentences as accuracy varies based on the context of input text".
  That is a direct warning for verbatim work like ours.
- Discussion 42, "The model sometimes drops full sentences": a clean 120 s clip, official NeMo
  pipeline, two whole sentences missing, Whisper and Canary fine. NVIDIA has not replied.
- The other reports cited in `parakeet_engine.py` (m2moiz issue 228 and PR 234, superlinked PR 624,
  transformers issue 49388) were **not re-fetched today: unverified by this audit.**

**4. Ours vs theirs**

| Setting | Theirs | Ours | Verdict |
|---|---|---|---|
| Chunk | up to 24 min in one pass, or small buffered chunks with context | 300 s independent chunks | deviates-harmless: well inside 24 min; our own tests found 300 s best |
| Merge | NeMo's TDT merge (token level) | midpoint by the model's **own** word times | deviates-harmless: times are native; doubles are 0.001% of words |
| Tokens per frame | 5 (buffered script), 10 (config) | 10, put back by `ParakeetForTDTCapped` | matches |
| Precision | float32 in NVIDIA's config (per our notes) | float16 | deviates-harmless: we tested all three precisions on the failing window |
| Stalls after a full stop | no documented remedy | every wordless gap of 4 s or more decoded again; since 15-16 Nov also the guarded re-read: gaps of 2 s or more, read with several lead-ins (0.5 to 3 s, and two wide readings), kept only when two readings agree on 80% of the words (`GUARD_*` in `parakeet_engine.py`) | deviation that **reduces** deletions |
| Runaway chunk | not applicable | halved with **no overlap** | could lose a word at the split; rare |

**What is left (11 Nov).** A stall shorter than 4 s (about 10 words) is not re-read. Those are the
model's own behaviour (it happens in NeMo too), so a card that says Parakeet left the words
out is fair. Parakeet has by far the most skip candidates (471, median 7 words), which fits
short stalls. Worth saying on the site that this is a known behaviour of the model, with the
link to discussion 42.

**Corrected (14-16 Nov): half of that was wrong.** The stall itself is the model's: the same
pieces stall the same way through four decoders, NVIDIA's ONNX export among them
(`../failures/skips/smoke-test-2026-11-14.md`). But leaving short stalls unread was our
choice, and so was starting the re-read with no lead-in. Read again with a lead-in, 291 of
456 Parakeet skips came back (`../failures/skips/implementation-check-2026-11-14.md`). So
those cards blamed Parakeet for our set-up. With the guarded re-read, counted 8 Dec 2026,
Parakeet has 162 skip candidates (median 6 words), fewer than Nemotron (265) and Whisper (261).

---

## 3. Canary 1B v2

**Sources**
- Card: https://huggingface.co/nvidia/canary-1b-v2
- Paper: https://arxiv.org/abs/2509.14128 (section 6.4)
- NeMo chunked script: https://github.com/NVIDIA/NeMo/blob/main/examples/asr/asr_chunked_inference/aed/speech_to_text_aed_chunked_infer.py
- transformers docs: https://huggingface.co/docs/transformers/main/en/model_doc/canary

**1. Length and long-form method**
- The model degrades on "utterances beyond the average training length (e.g., >40 seconds)" (paper 6.4).
- Method: "Each input audio file is segmented into chunks of 30-40 seconds", "adjacent chunks
  overlap by 1 second", and "we apply a Longest Common Subsequence (LCS) algorithm at the token
  level" to join them (paper 6.4.1). Card: "dynamic chunking with 1-second overlap between chunks".
- The older NeMo script uses "non-overlapping segments" of `chunk_len_in_secs: float = 40.0`, and
  says "When `timestamps` is True, it's recommended to use `chunk_len_in_secs=10.0` for optimal results."
- How the dynamic cut point is chosen (quiet spot or fixed): **not found, unverified.**

**2. Decoding settings**
- Timestamps are not the decoder's: "produced by the external NeMo Forced Aligner (NFA) with an
  auxiliary CTC model ... so they are not part of the `generate` output" (transformers docs).
- transformers examples use `max_new_tokens=128` on short clips. No guidance for 40 s.

**3. Documented failure modes that delete words**
- Same card warning as Parakeet: "Not recommended for word-for-word/incomplete sentences".
- Trained with silence paired "with empty string targets to teach the model when not to generate
  transcriptions" (paper 3.2). A model taught to write nothing for non-speech can also write
  nothing for quiet or noisy speech. That is my reading, not NVIDIA's claim.

**4. Ours vs theirs**

| Setting | Theirs | Ours | Verdict |
|---|---|---|---|
| Chunk | 30-40 s, chosen dynamically | fixed 40 s, the very top of their range | **deviates-could-lose-words** |
| Overlap and merge | 1 s; token LCS | 8 s; keep by Qwen-aligner start time. Since 13 Nov: 8 s, joined by matching the overlapping words (`asr/stitch.py`) | was **deviates-could-lose-words** (point A); now matches in method, and the placebo check finds no loss left at the joins (`README.md` point 5) |
| Timestamps | NFA + auxiliary CTC; 10 s chunks advised for timestamps | Qwen3-ForcedAligner on 40 s | deviates; affects placement, not the words written |
| `max_new_tokens` | 128 on short examples | 320 for 40 s; hits are counted (`truncated_chunks`) but the cut-off text is kept | small risk; we report 3 hits in the corpus |

**Our own numbers already point at the chunk length.** The comment on `CHUNK_SECONDS` in
`asr/canary_engine.py` records one stretch decoded at several lengths: "138 words a minute at
20 seconds, 126 at 40, then 93 at 60". So at 40 s Canary already wrote about 9% fewer words
than at 20 s on that passage. And 8 of Canary's 15 skip candidates sat at a seam on 11 Nov
(1 of 9 on 8 Dec, after the joins by matching words).

---

## 4. Granite Speech 4.1 2B, and 2B Plus

**Sources**
- Base card: https://huggingface.co/ibm-granite/granite-speech-4.1-2b
- Plus card: https://huggingface.co/ibm-granite/granite-speech-4.1-2b-plus

**1. Length and long-form method**
- **Base model: the card states no audio length limit and no long-audio method.** I looked for
  one and found none. I will not guess. Its example calls
  `model.generate(**model_inputs, max_new_tokens=200, do_sample=False, num_beams=1)` on a short clip.
- Plus: "this model works well with audio segments up to 9 minutes long for ASR and SAA, and up
  to 3.5 minutes for timestamps." Trained "on audio samples up to 10 minutes for ASR and SAA, and
  up to 5 minutes for timestamps."
- Neither card describes chunking or merging for longer audio.

**2. Decoding settings (Plus card, as it reads today)**
- Helper signature: `def transcribe(audio, prompt, tokens_per_second=12, prefix_text=None, repetition_penalty=2.0, num_beams=1)`.
- "`repetition_penalty=2.0` prevents the model from getting stuck in a repetition loop, which
  happens mostly on long audio and in the SAA and timestamp modes."
- Token limit scales with audio: "the examples below use 12 for ASR, 16 for SAA and 48 for timestamps."
- Leaderboard figures "were obtained with `num_beams=4`".
- **The card changed:** "We have updated the model weights and configuration." "Updated October 19, 2026."

**3. Documented failure modes that delete words**
- Plus: loops on long audio (quote above). A loop eats the token budget and the rest of the chunk is lost.
- Both cards: small models "may exhibit increased susceptibility to hallucination".

**4. Ours vs theirs**

| Setting | Theirs | Ours | Verdict |
|---|---|---|---|
| Base: chunk | nothing documented | 60 s (we measured loops from 60-80 s up) | cannot compare; our choice is measured |
| Base: tokens | 200 on a short example | 640 for 60 s | matches in spirit |
| Base: join | nothing documented | 8 s overlap, aligner start time; since 13 Nov joined by matching the overlapping words (`asr/stitch.py`) | was **deviates-could-lose-words** (point A; 8 of 23 skip candidates at a seam on 11 Nov); 3 of 29 on 8 Dec, and no loss at the joins in the placebo check |
| Plus: chunk | up to 210 s for timestamps | 120 s | matches |
| Plus: loop guard | `repetition_penalty=2.0` | none; a looping chunk is halved (to 15 s at most) | **deviates-could-lose-words**: an unrecovered loop keeps the looped text and loses the speech |
| Plus: tokens per second | 48 for timestamps | 60 | matches (ours is roomier) |
| Plus: weights | updated 19 October 2026 | our runs may be from before that date | **check which weights each run used** |

Note: the comment in `granite_plus_engine.py` quotes IBM passing "a flat
`max_new_tokens=10000`". That is not on the card today. I take it the card was rewritten
on 19 October. The old wording is **unverified** by this audit.

---

## 5. Whisper large-v3 (faster-whisper 1.2.1)

**Sources**
- Code: https://github.com/SYSTRAN/faster-whisper/blob/master/faster_whisper/transcribe.py (and the installed copy in `.venv`, same defaults)
- README: https://github.com/SYSTRAN/faster-whisper/blob/master/README.md
- Paper: https://arxiv.org/abs/2212.04356 (sections 4.5 and 6)
- `hallucination_silence_threshold`: https://github.com/openai/whisper/pull/1838

**1. Length and long-form method**
- The model sees 30 s at a time. Long audio is a sliding window: decode 30 s, move `seek` to the
  last timestamp, repeat. No overlap, no merge step. This is the authors' own method (paper 4.5).

**2. Decoding settings: defaults and ours**

| Setting | faster-whisper default | Paper | Ours | Verdict |
|---|---|---|---|---|
| `beam_size` | 5 | "beam search with 5 beams" | 5 | matches |
| `temperature` | 0.0 to 1.0 in steps of 0.2 | "increase the temperature by 0.2 up to 1.0" | same | matches |
| `compression_ratio_threshold` | 2.4 | - | 2.4 | matches |
| `log_prob_threshold` | -1.0 | "-1" | -1.0 | matches |
| `no_speech_threshold` | 0.6 | "0.6" | 0.6 | matches |
| `condition_on_previous_text` | True | used "when the applied temperature is below 0.5" | **False** | deviates-harmless for skips (see below) |
| `vad_filter` | False (`WhisperModel`) | no VAD | False | matches |
| `hallucination_silence_threshold` | None | not in the paper | None | matches |
| `word_timestamps` | False | - | True until 16 Nov; since then False (W1), with word times from our forced aligner (`config/whisper-w1.yaml`) | on 11 Nov called deviates-harmless. **It was deviates-could-lose-words** (14 Nov, below); W1 matches |

- On `condition_on_previous_text`, the docstring says disabling it "may make the text inconsistent
  across windows, but the model becomes less prone to getting stuck in a failure loop". Turning it
  off is a common, documented choice. It should not cause skips.
- VAD: README says "Vad filter is enabled by default for batched transcription" (the
  `BatchedInferencePipeline`). We use the plain `WhisperModel`, where it is off. Good, and worth a
  line in the paper because many published faster-whisper numbers use the batched path.

**3. Documented failure modes that delete words**
- Paper, section 6: "getting stuck in repeat loops, not transcribing the first or last few words of
  an audio segment, or complete hallucination".
- The paper "constrained the initial timestamp token to be between 0.0 and 1.0 second" to stop the
  model skipping the start of a window.
- Whole-window skip, in code: `should_skip = result.no_speech_prob > options.no_speech_threshold`,
  cancelled if the average log probability is high enough; then "fast-forward to the next segment
  boundary", `seek += segment_size`. So a 30 s window that starts with noise, music or a long pause
  can be thrown away whole, speech included.
- If a window returns no usable timestamps, `seek += segment_size` also jumps the full 30 s.
- `hallucination_silence_threshold` (off for us): a commenter on the PR reports it "makes whole
  non-hallucinating segments or part of segments disappear". Leaving it off is the safer choice.

**4. Verdict (11 Nov)**
We run Whisper the way it is documented. Its skips are not caused by our chunking, because we do
not chunk. They may still be caused by *Whisper's own* 30 s window logic and not by the model's
hearing. That is still "Whisper as shipped", so the cards are fair, but the test in the ranked list
tells the two apart.

**Corrected (14-16 Nov): the window logic was set off by our setting.** The test (number 9
below) was run on 14 Nov (`../failures/skips/implementation-check-2026-11-14.md`). With
`word_timestamps=True`, faster-whisper starts each new 30 s window at the aligned end of the
last word, and a stretched last word pushes the window past speech. 20 of 23 Supreme Court
Whisper skips sat at a window edge, and with word timestamps off both test cases came back.
That setting is not the default, so these skips were ours, not "Whisper as shipped". The fix,
W1, turns word timestamps off and takes word times from our forced aligner. On 15 test
recordings it brought skips from 42 to 14 (`../failures/skips/smoke-test-2026-11-14.md`). All
four data sets were run again, in the line-up since 16 Nov.

---

## 6. Nemotron 3.5 Transcribe (rented endpoint, vLLM)

**Sources**
- Card: https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B
- Technical report (PDF, read directly): https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3.5-Transcribe-Technical-Report.pdf
- Our notes: `findings/nemotron/README.md`, `runpod-nemotron-estimate.md`

**1. Length and long-form method**
- "The model is trained with recordings up to 1 hour long, and its maximum context size in training
  was 65536 tokens." "It is not guaranteed to generalize beyond these limits." (card)
- Long-form benchmark: the model "transcribes each recording without voice activity detection;
  recordings longer than 55 minutes are split into 55-minute chunks with 5 seconds of overlap."
  (report, section 4.3)
- **How the 5 s overlaps are merged is not stated** in the card or the report. Unverified; I will not guess.
- The 30 s encoder chunks are internal: "not a 30-second recording limit".

**2. Decoding settings**
- "Transcription ...: temperature 0, reasoning off" (card).
- "A dense one-hour conversation can need about 20,000 output tokens." "For long recordings, raise
  `max_tokens` or remove it, so that the transcript is not truncated." (card)
- Timestamps: check the `error` field "before using the timestamps" (card). Forced alignment of the
  finished text against CTC outputs at 40 ms frames (report 2.5).
- Loop guardrail (report, Appendix E): collapse a character repeated 21+ times, and "an exact block of
  1-4,096 characters repeated at least 20 times."
- Audio: "any format that can be decoded to PCM"; 16 kHz mono. No bitrate advice.

**3. Documented failure modes that delete words**
- Report, limitations: "The model can produce spurious transcripts for non-speech audio, return
  empty outputs or refusals for valid transcription requests, and enter generation loops."
- Report, Appendix E: the guardrail "cannot recover speech that the model skipped while looping, so
  a loop still causes deletions." Loops "occur mostly on long recordings and on code-switched or
  far-field speech". On the long-form track "generation loops affect 7 of the 451 recordings".
- Card: "Errors include substitutions, deletions, repetitions, hallucinated speech".
- **Early stops on short pieces are not documented by NVIDIA.** We found them ourselves (60 Supreme
  Court pieces at 280 s). NVIDIA's "return empty outputs" is the closest documented relative.

**4. Ours vs theirs**

| Setting | Theirs | Ours | Verdict |
|---|---|---|---|
| Piece length | whole recording; 55 min pieces if longer | run 1: 280 s. Run 2: 3300 s. The line-up uses run 2 with 280 s fallback | run 1 **deviates-could-lose-words** (already shown: long skips 1.39% against 0.21% on the Supreme Court sample). Run 2 matches |
| Overlap | 5 s | 5 s (run 2), 8 s (run 1) | matches |
| Merge | not stated | keep by CTC word start time; unmatched words spread evenly | unknown against theirs; **could misplace words** at the join |
| `max_tokens` | about 20,000 an hour, or no limit | 24,000 for 55 min; 4,096 for 280 s | matches |
| Temperature | 0 | 0 first; hotter retries on 280 s pieces only | matches for run 2 |
| Loop guardrail | exact block up to 4,096 chars, 20+ copies | block up to 20 words, 4+ copies, 30+ words | **deviates-could-lose-words**: ours misses paragraph loops (our notes: 3 recordings gained about 11,000 words each) and, like theirs, loses the speech after a loop |
| Fallback pieces | - | when a 55 min piece fails, its stretch comes from the 280 s run | **deviates-could-lose-words**: the 280 s run is the one with early stops, and on 11 Nov nothing checked the fallback text for them. Since 16 Nov (repaired 8 Dec) broken minutes are found by comparing engines, transcribed again in short pieces and spliced in; since 8 Dec `nemotron_fallback.py` also warns of minutes with too few words (`holes.csv`; `../integrity/README.md`) |
| Timestamp `error` | "Check this field" | stored as `alignment_error`; words then spread evenly | deviates-harmless for word counts; times in such pieces are guesses |
| Audio | any decodable format | re-encoded to about 64 kbps MP3 (court audio was MP3 already, so encoded twice) | deviates-harmless, **unverified**: one smoke test only |
| `finish_reason` | - | not read; the token count is compared with the limit later in `tools/nemotron_fallback.py` | harmless for run 2; the 280 s run has no such check in the runner |

---

## 7. Voxtral Mini 3B

**Sources**
- Card: https://huggingface.co/mistralai/Voxtral-Mini-3B-2507
- Paper: https://arxiv.org/abs/2507.13264

**1. Length and long-form method**
- "With a 32k token context length, Voxtral handles audios up to 30 minutes for transcription, or 40
  minutes for understanding" (card).
- Inside, the Whisper-style encoder works on "each 30 second chunk" and audio is padded "to the next
  multiple of 30 seconds" (paper 2.1). That is internal and automatic.
- The paper's own long-form tests cut recordings "into shorter, 10 minute variants" (Appendix A.1).
  No method for joining pieces of longer audio is documented.

**2. Decoding settings**
- "`temperature=0.0` for transcription" (card). Example uses `max_new_tokens=500` on short clips.

**3. Documented failure modes that delete words**
- None stated in the card or paper (checked). No limitations section.

**4. Ours vs theirs**

| Setting | Theirs | Ours | Verdict |
|---|---|---|---|
| Chunk | up to 30 min | 280 s (the aligner's limit, not Voxtral's) | deviates-harmless for the model itself |
| Join | not documented | 8 s overlap, aligner start time | **deviates-could-lose-words** (point A); Voxtral is one of the three engines with 0.9% doubled words, so its seam timing is known to be loose |
| Aligner | none of its own | Qwen aligner on 280 s (Qwen's toolkit stops at 180 s) | could misplace words |
| Tokens | 500 on short examples | 2048 for 280 s; a hit is not recorded | small gap |

---

## Things I could not verify

- How NVIDIA merges Nemotron's 5 s overlaps. Not in the card or the report.
- How Canary's "dynamic chunking" picks its cut points.
- Any audio length limit for the base Granite Speech 4.1 2B. The card gives none.
- The older Granite Plus card text (`max_new_tokens=10000`) quoted in our code.
- The GitHub reports about Parakeet stalls cited in `parakeet_engine.py` (only the Hugging Face
  discussion was re-read today).
- Whether 64 kbps MP3 changes Nemotron's output beyond the one smoke test.
- Whether early stops happen in Qwen3, Voxtral or Granite chunks at all. Nobody documents them
  and we have never looked. Test 1 below answers it. (Looked at on 12 Nov for Qwen3: see "What
  came of it" at the end.)
- The "expected by chance" seam shares in section 0 are my rough arithmetic.

---

## Deviations most likely to cause false "engine skipped speech" findings (11 Nov)

Ranked by how likely each is to put a wrong card on the site, most likely first. Tests 1, 2,
3 and 9 need no GPU: they read transcripts already on disk.

| # | Deviation | Engines | Why it can fake a skip | Cheap test |
|---|---|---|---|---|
| 1 | **No check for a chunk that stops early.** The retry ladder only catches loops and totally empty text. | Qwen3, Voxtral, Canary, Granite, Nemotron 280 s pieces (and the stretches the Nemotron fallback takes from them) | The model writes a few sentences and ends. The rest of the chunk reads as speech it "left out". Proven for Nemotron in our own notes; never looked for elsewhere. | No GPU: for every chunk on disk, compute words per minute. List chunks under about 60% of the recording's median, or whose last word ends more than 10 s before the chunk end. Compare the list with the skip cards. Then re-decode 5 of them alone as 60 s clips: if the words come back, the card is ours, not the model's. |
| 2 | **Seam losses wider than the 2 s `at_seam` rule.** The join trusts word start times, and there are only 4 s of lead-in each side. | Canary and Granite most (many seams); Qwen3, Voxtral, Granite Plus (borrowed or loose times); Nemotron 280 s | A word timed after the cut by chunk A and before it by chunk B is kept by neither. A chunk that skips its first partial sentence loses up to several seconds. Vendors avoid this by token-level LCS (NVIDIA) or by cutting at a quiet spot with no overlap (Qwen). | No GPU: redo the `at_seam` count with the zone widened to the whole overlap plus 2 s (6 s either side of the cut) and see how many more cards fall in it. Stronger: from the raw per-chunk words (before `keep_window`), check whether the "missing" words are present in the *discarded* part of either chunk. If they are, we threw them away. |
| 3 | **Nemotron fallback and loop clean-up.** Fallback stretches come from the 280 s run; our loop clean-up differs from NVIDIA's and drops what follows a loop. | Nemotron | 195 skip candidates, the largest up to 308 words. Any that fall in a fallback stretch or right after a collapsed loop are pipeline-made. | No GPU: join `fallback.csv` and the `loop_words_dropped` field to the skip cards by time. Count cards inside fallback stretches or within a minute after a collapsed loop. |
| 4 | **Canary at fixed 40 s, the top of NVIDIA's 30-40 s range.** | Canary | Our own sweep: 138 words a minute at 20 s, 126 at 40 s. Canary quietly writes less as chunks grow. | GPU, minutes: re-decode 10 Canary skip cards with 20 s and 30 s chunks centred on the skip. Count how many skips disappear. |
| 5 | **Aligner run on 280 s; Qwen's own toolkit stops at 180 s.** | Qwen3, Voxtral (and the times used to place clips and set-aside lines) | Words placed seconds away can be dropped at a seam, or pushed into a stretch the reference does not score (rule 9 in `find_skips.py` exists because this happens). | GPU, cheap (the aligner is one forward pass): on 10 recordings, align the same text in 140 s halves and compare word times with the 280 s alignment. Report how many words move more than 2 s, and where in the chunk they sit. |
| 6 | **Granite Plus without IBM's `repetition_penalty=2.0`, possibly on pre-update weights.** | Granite Plus | An unrecovered loop keeps looped text and loses the real speech. IBM updated weights on 19 October 2026, "especially ... for word-level timestamps on long samples". | No GPU first: read `unrecovered_chunks` in each run's settings and the run dates. If any are non-zero, re-decode those chunks with the penalty. |
| 7 | **Fixed-time cuts, mid-word, no quiet-spot search.** | all chunked engines | A word cut in half at a chunk edge is garbled in that chunk. The overlap normally covers it, so this matters only together with 2. | Covered by the test for 2. |
| 8 | **Token limit hits kept or not recorded.** | Canary (kept, counted), Qwen3, Voxtral, Granite (not recorded) | A chunk cut off at the limit loses its tail beyond the 4 s the next chunk covers. Should be very rare at our limits. | No GPU: count tokens in each stored chunk's text with the model's tokenizer; flag any within 5% of the limit. |
| 9 | **Whisper's own 30 s window logic** (not our deviation; we run it as documented). | Whisper | A whole window dropped by the no-speech rule, or `seek` jumping 30 s, looks the same as not hearing the words. 347 skip candidates. | No GPU first: check whether Whisper skips start where the previous segment ended and stop at the next segment's start, with a gap near 30 s. Then GPU: re-decode 10 skips with `clip_timestamps` starting 5 s before the skip. If the words appear, it is windowing, not hearing. Still Whisper's doing, but worth labelling. |
| 10 | **Parakeet stalls shorter than 4 s are not re-read.** | Parakeet | Not a false finding: the stall is the model's own (it happens in NeMo too, discussion 42). Listed so the site can say so. | None needed. Optionally re-run 4 recordings with a 2 s gap rule and count the change. |

**The short version (11 Nov).** Whisper and Parakeet are run close to how their makers document, or
with fixes that only add words back. Their skip cards are the safest. Cards for Canary and
Granite are the least safe: short chunks mean many seams, and a third to a half of their
skip candidates already sit on one. Qwen3's totals have been checked against Qwen's own
toolkit and hold up, but single cards near a seam have not. Nemotron's cards depend on
which run the stretch came from. And for every engine except Parakeet and Whisper, nothing
in our pipeline notices a chunk that simply stops early; that is the first thing to test.

**What came of it (added 8 December 2026).** The first sentence was wrong. Whisper's and
Parakeet's skip cards were not the safest: most of the 16 carded skips tested on 14 Nov were
caused by our set-up, Whisper's by `word_timestamps=True` and Parakeet's by the 4 s re-read
with no lead-in (sections 2 and 5). Both engines were run again with fixes. What became of the
tests in the table, as far as this folder's notes show:

- **1, early stops:** `tools/check_thin_pieces.py` (`thin-pieces.csv`, 12 Nov). Qwen3's 405
  thin pieces were squeezed word times, not early stops; 3 remain (`README.md` point 6).
- **2, seam losses:** `tools/check_join_errors.py` with placebo joins (13 Nov). Canary and
  Granite lost words at their joins; since they join by matching words, no loss is left
  (`README.md` point 5).
- **3, Nemotron fallback:** `tools/audit_skips.py` (12 Nov; fixed 8 Dec for spliced runs).
  Many of Nemotron's skips depend on the piece length: on 8 Dec, 132 of 265 (`README.md`
  point 3).
- **5, the aligner on 280 s:** it does fail late in long pieces, putting runs of words on
  one instant; repaired 12 Nov (`../word-times/README.md`).
- **9, Whisper's windows:** run 14 Nov; the cause was our setting, fixed by W1 (section 5).
- **10, Parakeet's short stalls:** a 2 s rule with an agreement guard was adopted as the
  guarded re-read (section 2).
- Tests 4, 6, 7 and 8 are not followed up in this folder.
