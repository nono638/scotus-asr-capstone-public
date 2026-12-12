# Commercial and other engines: what is disclosed, and which ones test the smoothing hypothesis

Web research only, 13 November 2026. Nothing was signed up for and no audio was sent anywhere.
"Unverified" means the claim comes only from a third-party page, a search summary, or memory,
not from the vendor's own page. Prices were read from the vendor pricing pages on this date
unless marked otherwise.

## Why these engines

The working hypothesis: engines with a strong built-in language model (Qwen3-ASR, Nemotron 3.5
Transcribe, Whisper large-v3) over-smooth, while the weak-LM transducer (Parakeet TDT 0.6B) stays
near the sound. Two problems block a clean test:

1. **Design is mixed up with transcript style.** Verbatim-trained or verbatim-prompted engines
   keep restarts; clean-trained ones delete them.
2. **Parakeet is the only weak-LM engine**, so "transducer" and "Parakeet's training" cannot be
   separated.

So the useful additions are (a) a second engine that is not LLM-based, ideally from a maker that
also sells an LLM-based engine, and (b) engines with a verbatim/clean switch, which change the
style while the model stays the same.

## Summary table

Cost for 310 h is list price, before any free credit. AA-WER is from the Artificial Analysis
leaderboard as read on 13 Nov 2026 (lower is better; its test set is 50% agent-style talk, 25%
VoxPopuli, 25% Earnings-22, so it is not a court-audio number).

| Engine | Design (as disclosed) | Style switch with model fixed | Word times | Max per file | Price | 310 h | AA-WER |
|---|---|---|---|---|---|---|---|
| **Rev Reverb ASR (open weights)** | **Joint CTC/attention**, 18-layer Conformer encoder, 6-layer bidirectional attention decoder, ~600M | **`verbatimicity` 0 to 1**; plus decoding mode (greedy CTC vs attention) | Yes | Not stated | Free locally (non-production licence); Rev.ai API $0.20/h | $0 local | Rev AI 5.9% |
| **AssemblyAI Universal-2** | **Conformer RNN-T, 600M** (vendor research page) | `disfluencies` true/false (English um/uh only) | Yes (unverified for U2 specifically) | Not stated | $0.15/h | $46.50 | "Universal" 3.8% (may or may not be U2) |
| AssemblyAI Universal-3.5 Pro | "uses an LLM-based decoder" | `disfluencies`; `prompt` (context only); `temperature` 0-1 | Yes (unverified) | Not stated | $0.21/h (+$0.05/h prompting) | $65.10 | 3.0% |
| **Gemini 3.5 Transcribe** | "based on Gemini's audio understanding capabilities" (speech LLM; no detail) | **`mode`: verbatim (default) or smart** | Yes, verbatim mode only | 1 h; 30 min with word times or speakers | Free tier; paid $0.005/min | $93 paid | 2.6% |
| Gemini 3 Flash / 3.8 Flash (prompted) | General multimodal LLM | **The prompt** (ask for verbatim or clean) | Only as text you ask for (MM:SS) | 9.5 h per prompt | Free tier; 3 Flash audio $1/M tokens (32 tokens/s) | ~$40-50 paid (estimate) | 3 Flash (High) 2.9% |
| **MAI-Transcribe-2 (Microsoft)** | Not disclosed | **`transcribeStyle`: verbatim or clean** | Yes | 300 MB / 2 h | **$0.10/h until end of 2026** | $31 per style | 2.0% |
| ElevenLabs Scribe v3 | Not disclosed | **`no_verbatim`** (drops fillers, false starts, non-speech sounds); `temperature` 0-2; `seed` | Yes (word or character) | 5 GB upload | $0.20/h | $62 | 1.9% |
| Deepgram Nova-3 | Not disclosed ("latent space architecture"); older Nova = acoustic transformer + "Language Transformer" decoder | `filler_words` (um/uh etc. only) | Yes | Not checked | $0.0043/min | $80 | 5.2% |
| OpenAI GPT Transcribe | Not disclosed | Free-text context/prompt only | **No** (only deprecated whisper-1 has them) | 25 MB | $0.0045/min | $84 | 3.3% |
| Speechmatics Enhanced (Ursa) | **Modular**: 2B self-supervised encoder, acoustic model to **phoneme** probabilities, then a "large language model" picks words | `remove_disfluencies` (tags then removes) | Yes | Not checked | $0.75/h Enhanced, $0.45/h Standard; Melia $0.129/h, 10 h/month free | $233 Enh / $40 Melia | Enh 4.0%, Melia 4.9% |
| Mistral Voxtral (Mini 3B, open) | Whisper large-v3 encoder + Ministral 3B LLM decoder | Prompt | Transcribe V2 API: yes | 3 h (API V2) | API V2 $0.003/min; Voxtral 3 Mini $0.0035/min (unverified) | $56-65 API; $0 local | Mini Transcribe 3 2.2% |

Bold rows are the ones that most directly help the hypothesis.

## (a) Second engines that are not LLM-based

**1. Rev Reverb ASR, run locally. The strongest single addition, and it is free.**
- Design: "joint CTC/ attention architecture", encoder "18 conformer layers", decoder "6
  transformer layers, 3 in each direction", "approximately 600M parameters" (arXiv 2410.03930).
- Training: "200,000 hours of English speech, all expertly transcribed by humans": "120,000 hours
  of speech with verbatim transcription labels and 80,000 hours with non-verbatim labels".
  Verbatim includes "all speech sounds in the audio (including false starts, filler words, and
  laughter)"; non-verbatim is "lightly edited for readability".
- Style knob: a verbatimicity value "anywhere between zero and one" built from language-specific
  layers in the encoder and decoder. Model card: "1 corresponds to a verbatim transcript and 0
  corresponds to a non-verbatim transcript."
- Design knob: the same weights decode by "greedy CTC decoding", "CTC prefix beam search, with or
  without attention rescoring", "attention decoding" or "joint CTC/attention decoding". Greedy CTC
  has no text context at all; attention decoding is a small autoregressive text decoder.
- Why it matters: one model, one training set, and **two independent knobs** (verbatimicity x
  decoding mode). That is a 2 x 2 (or 2 x 4) design that separates "has a text decoder" from
  "trained or asked for clean text", which no other engine here allows.
- Caveats: licence is the "Rev Model Non-Production License" (evaluation, research and personal
  use; Hugging Face lists it as "other"). The attention decoder is small (6 layers), so it is a
  medium-LM, not an LLM. Built on WeNet; whether it installs on this Python 3.14 environment is
  **untested**. Rev transcribes legal proceedings commercially, so court-like audio may be in its
  training data (unverified). Paper reports Earnings-22 WER 11.38 (Reverb verbatim) vs 18.53
  (Whisper large-v3), the vendor's own numbers.
- Also on Rev.ai's API: `transcriber: machine` "routes to our standard (Reverb) model", $0.20/h,
  5 free hours, up to 17 h per file, `remove_disfluencies` (um/uh only). The `verbatim` option
  ("transcribe every syllable") may apply only to human transcription (unclear in the docs).

**2. AssemblyAI Universal-2. A second commercial transducer, sold next to an LLM-decoder model.**
- AssemblyAI research page: "We use a 600M parameter Conformer RNN-T model"; supervised data
  "expanded from 150,000 to 300,000 hours", encoder pre-trained on "12.5 million hours"; the ASR
  model "is trained to predict normalized text", and punctuation/casing come from a separate
  "Text Formatting module". It cites "robustness against hallucinations" as an advantage of RNN-T.
- The current models reference says Universal-3.5 Pro "uses an LLM-based decoder". Both are
  selectable in one request (`speech_models: ["universal-3-5-pro", "universal-2"]`) and
  `speech_model_used` reports which ran. Universal-2 is still listed and priced ($0.15/h).
- Why it matters: same company, probably overlapping training data, transducer vs LLM decoder.
  Not as clean as Reverb (the training sets are not stated to be the same), but it is a second
  weak-LM engine that is not Parakeet.
- Caveats: Universal-2 predicts normalized text then formats it, so its non-words may be cleaned
  by the formatter. The `disfluencies` switch is English um/uh only. AssemblyAI's own "Universal"
  AA-WER row (3.8%) is not labelled as Universal-2.

**3. Speechmatics (Ursa / Enhanced). Not end-to-end, not an LLM decoder, but not weak-LM either.**
- "We then use paired audio-transcript data in a second stage to train an acoustic model that
  learns to map self-supervised representations to phoneme probabilities. The predicted phonemes
  are then mapped into a transcript by using a large language model to identify the most likely
  sequence of words." Scaled "our SSL model ... to 2 billion parameters and our language model by
  a factor of 30" (speechmatics.com/Ursa, 2023).
- A phoneme-plus-word-LM design probably cannot write non-words (unverified), so it would fail
  "loudly" by substituting real words. It is a different failure style from both groups. Their
  2023 post reports CORAAL WER 12.68% (Enhanced).
- Expensive at Enhanced ($0.75/h). Melia (June 2026, $0.129/h, 10 h/month free) has no disclosed
  design. Speechmatics does not train on customer data unless you opt in (opt-in gives 33% off).

**Not usable as a second weak-LM engine:** Deepgram Nova-3 (design not disclosed; the 2023 Nova
blog describes a "Language Transformer" that "decodes the audio embeddings into text, given some
initial context from an input prompt", i.e. an encoder-decoder), Google Chirp 3 (Google says it
uses USM "powered by our large language model (LLM) technology"; the USM paper allows CTC, LAS or
RNN-T heads, but Chirp 3's head is not stated), ElevenLabs, OpenAI, Microsoft MAI (none disclosed).
Hosted Parakeet (Together AI, NVIDIA) is the same model, so it adds nothing.

## (b) Engines with a verbatim/clean switch

Two kinds of switch, and they test different things:

- **Generation-level switches** change what the model writes, including restarts and
  self-corrections. These are the valuable ones:
  - Gemini 3.5 Transcribe `mode`: verbatim "keeps filler words, repetitions, pauses, and false
    starts"; smart "removes filler words, stuttering, and false starts, resolves spoken
    self-corrections, and applies formatting". Smart cannot be combined with word timestamps or
    speakers, and neither can `custom_vocabulary`.
  - MAI-Transcribe-2: "verbatim captures speech exactly as spoken, including fillers and false
    starts ...; clean removes disfluencies" (model card, 3 Sep 2026). The parameter path
    `enhancedMode.modelOptions.transcribeStyle` comes from OpenRouter and a Japanese blog
    (unverified on Microsoft Learn). Public preview, no SLA.
  - ElevenLabs Scribe v3 `no_verbatim`: "omits filler words, false starts, and non-speech sounds".
  - Reverb `verbatimicity` (above). Trained-in, not a filter, per the paper.
  - Prompted LLMs (Gemini 3 Flash / 3.8 Flash, Voxtral, Universal-3.5 Pro, GPT Transcribe): style
    by prompt. Note AssemblyAI says Universal-3.5 Pro's prompt should "describe the audio", and
    "Formatting and behavioral instructions are ignored", so it is not a style switch there.
- **Filler filters** only drop um/uh: Deepgram `filler_words` ("uh" and "um" are "stripped out
  of the transcript" by default), AssemblyAI `disfluencies`, Rev.ai `remove_disfluencies`
  ("we only define disfluencies as 'ums' and 'uhs'"), Speechmatics `remove_disfluencies` (tags
  then removes). These are likely post-processing and do not touch restarts or repetitions, so
  they say little about the decoder. Useful only as a normalization check.

Test idea: for each generation-level switch, run both settings on the same recordings and measure
restart retention, deletions and meaning changes against both human references (the same
analysis already done for Nemotron's verbatim vs clean prompts). If the switch moves a speech-LLM
engine's deletions as far as the gap between Parakeet and the LLM engines, style explains the gap;
if a gap remains with style matched, design does.

## Gemini free tier for ~310 hours of court audio

- Pricing page: gemini-3.5-transcribe is "Free of charge" on the free tier; paid is "$2.00 or
  $0.003/min (audio)" input and "$12.00 or $0.002/min (text)" output, about $0.005/min in all.
- Free tier data use: "Used to improve our products: Yes" (paid: No). Fine for public-domain court
  audio; **check the CORAAL and EdAcc terms before sending those on any free tier**.
- Rate limits: the rate-limits page does **not** list gemini-3.5-transcribe; it says to view
  active limits in AI Studio, that limits are per project, reset at midnight Pacific, and are
  "more restricted for experimental and preview models". The model page does not mark it preview,
  but news coverage calls it public preview.
- Forum reports (Sept 2026): paid Tier 1 and Tier 2 projects were capped at 100 requests per day
  for this model; a forum user said on 12 Oct "This should have been resolved". No free-tier number
  was found anywhere.
- Arithmetic: at the 1-hour limit, 310 h is 310 requests; with word timestamps (30-minute limit)
  it is 620. One third-party guide says free-tier prompts are limited to 10 minutes of audio
  (unverified), which would mean about 1,860 requests. Batch API is not supported for this model.
  So the free tier is plausible over days to weeks, depending on the daily cap shown in AI Studio.
  Paid would be about $93, close to the whole budget.
- Warning from the docs: audio over the limit "is truncated, yet the response still reports
  `status: "completed"`". Chunk to 30 minutes or less and check each transcript's end time.
- Word timestamps "may reduce overall accuracy" per Google, so do the WER run without them.

## Data use on paid tiers (for CORAAL, EdAcc, Earnings-22)

| Vendor | Trains on API audio? |
|---|---|
| Google Gemini | Paid: no. Free: yes ("Used to improve our products"). |
| AssemblyAI | Opt-out is a paid-plan dashboard toggle; "Free users can't opt out". Free credits = training use. |
| Deepgram | Model Improvement Program; opt out per request with `mip_opt_out=true`. Default and price effect not stated on the page read. |
| Speechmatics | No, unless you opt in (opt-in gives 33% off). Batch data deleted after 7 days. |
| ElevenLabs | Not stated on the pricing or API pages; zero-retention mode (`enable_logging=false`) is "enterprise customers" only. Unverified. |
| OpenAI | API data not used for training by default (standing OpenAI policy; not re-read today). |
| Microsoft, Mistral, Rev | Not checked. |

## Independent evidence

- Artificial Analysis AA-WER (13 Nov 2026): Fun-Realtime-ASR-preview 1.7%, Scribe v3 1.9%,
  MAI-Transcribe-2 2.0%, Voxtral Small Transcribe 3 2.1%, Scribe v2 2.2%, Voxtral Mini
  Transcribe 3 2.2%, Gemini 3.5 Transcribe 2.6%, Gemini 3 Flash (High) 2.9%, Universal-3.5 Pro
  3.0%, GPT Transcribe 3.3%, Nemotron 3.5 Transcribe 3.4%, Universal 3.8%, Whisper large-v3 4.1%
  (fal.ai), Speechmatics Enhanced 4.0%, Parakeet TDT 0.6B v3 4.5%, Deepgram Nova-3 5.2%, Rev AI
  5.9%. Read through a page summary; the page was truncated, so check before quoting.
- AA-WER uses "Earnings22-Cleaned-AA" for a quarter of its score, and vendors now advertise this
  leaderboard, so commercial engines may be tuned toward Earnings-22. Treat their Earnings-22
  results with that in mind.
- No vendor in this list publishes a hallucination rate, except AssemblyAI's 2024 paper (arXiv
  2404.09841) claiming a 30% lower hallucination rate than Whisper for its RNN-T model.
- The Hugging Face Open ASR Leaderboard did not render through the fetch tool; not checked.

## Suggested use of the $100

1. **Reverb locally (free):** verbatimicity 0 and 1 x greedy CTC and attention decoding, on the
   sets already run. This is the design-vs-style test with training held fixed.
2. **AssemblyAI Universal-2 vs Universal-3.5 Pro** on the same subset: about $3.60 per 10 h for
   both. A second transducer next to an LLM decoder from the same maker.
3. **Gemini 3.5 Transcribe verbatim vs smart** on court audio, free tier.
4. **MAI-Transcribe-2 verbatim vs clean**: $2 per 10 h for both while the $0.10/h price lasts
   (until the end of 2026).
5. Optional: ElevenLabs Scribe v3 with and without `no_verbatim` ($4 per 10 h for both).

A stratified subset of 20 to 40 hours across the four data sets keeps items 2, 4 and 5 well
under $100 combined. Full 310-hour runs fit only for Universal-2 ($46.50) or MAI-Transcribe-2
($31 per style).

Side note, not researched here: `findings/models/README.md` says Nemotron 3.5 Transcribe gets
word timestamps from a "CTC head". If that head can emit text on its own, Nemotron could be
decoded both ways with the same weights, another design-only comparison worth checking.

## Sources

- Gemini 3.5 Transcribe docs: https://aistudio.google.com/docs/transcribe (via ai.google.dev/gemini-api/docs/transcribe)
- Gemini model page: https://aistudio.google.com/docs/models/gemini-3.5-transcribe
- Gemini pricing: https://aistudio.google.com/docs/pricing ; rate limits: https://aistudio.google.com/docs/rate-limits ; audio tokens: https://aistudio.google.com/docs/audio
- Forum, 100 RPD cap: https://discuss.ai.google.dev/t/tier-2-gemini-3-5-transcribe-shows-10-000-rpd-but-api-enforces-100-rpd/183223
- AssemblyAI Universal-2 research: https://www.assemblyai.com/research/universal-2 ; paper: https://arxiv.org/abs/2404.09841
- AssemblyAI models reference: https://www.assemblyai.com/llms/models.md ; pricing: https://www.assemblyai.com/llms/pricing.md ; filler words: https://www.assemblyai.com/docs/pre-recorded-audio/include-filler-words.md ; prompting: https://assemblyai.com/docs/pre-recorded-audio/prompting ; data controls: https://www.assemblyai.com/docs/data-controls
- ElevenLabs API reference: https://elevenlabs.io/docs/api-reference/speech-to-text/convert ; Scribe v3 post: https://elevenlabs.io/blog/scribe-v3 ; pricing: https://elevenlabs.io/pricing/api
- Deepgram pricing: https://deepgram.com/pricing ; filler words: https://developers.deepgram.com/docs/filler-words ; Nova (2023) architecture: https://deepgram.com/learn/nova-speech-to-text-whisper-api ; MIP: https://developers.deepgram.com/docs/the-deepgram-model-improvement-partnership-program
- OpenAI speech-to-text guide: https://developers.openai.com/api/docs/guides/speech-to-text ; model page: https://developers.openai.com/api/docs/models/gpt-transcribe
- Speechmatics Ursa: https://www.speechmatics.com/Ursa ; Melia: https://speechmatics.com/company/articles-and-news/introducing-melia-multilingual-speech-to-text-model ; pricing: https://www.speechmatics.com/pricing ; formatting: https://docs.speechmatics.com/speech-to-text/formatting
- Reverb paper: https://arxiv.org/abs/2410.03930 ; model card: https://huggingface.co/Revai/reverb-asr ; Rev.ai job options: https://docs.rev.ai/api/asynchronous/reference/jobs/submittranscriptionjob.md ; pricing: https://www.rev.ai/pricing
- Voxtral paper: https://arxiv.org/abs/2507.13264 ; Transcribe 2: https://mistral.ai/news/voxtral-transcribe-2/
- MAI-Transcribe-2 model card: https://microsoft.ai/pdf/MAI-Transcribe-2-Model-Card.pdf ; announcement: https://microsoft.ai/news/mai-transcribe-2 ; MAI-Transcribe-1: https://microsoft.ai/news/today-were-announcing-3-new-world-class-mai-models-available-in-foundry/
- Artificial Analysis: https://artificialanalysis.ai/speech-to-text

## Can each data set be sent to these vendors? (checked 13 Nov 2026; not legal advice)

Licences are from `going-public.md` and `datasets/*.md`; vendor terms from their docs.

| Data set | Licence | Free tier (vendor trains on it) | Paid tier with training off |
|---|---|---|---|
| Supreme Court | Public domain (17 U.S.C. 105; supremecourt.gov only, never Oyez) | Yes | Yes |
| EdAcc | CC BY-SA 4.0; speakers consented to public sharing | Avoid | Yes |
| CORAAL | CC BY-NC-SA 4.0 | **No**: the vendor's training is its own commercial use | Yes: paying a service to process it for non-commercial research is our use, like hosting (my reading) |
| Earnings-22 | Transcripts CC BY-SA 4.0; audio has no stated licence | **No** | Probably yes: Rev released it as a speech-recognition benchmark, and Artificial Analysis sends it to every vendor |

Vendor settings that make a "paid, training off" call:

- **Gemini:** a project with Cloud billing on is paid tier, and Google says paid prompts and
  responses are not used to improve its products. Google AI Pro gives $10 a month of Cloud
  credit (claim it through the Google Developer Program). Keep the free-tier key (Supreme
  Court only) and the billed key in separate projects.
- **AssemblyAI:** free accounts cannot opt out. On a paid account, opt out in the
  dashboard's Data Controls page **before** the first upload (it applies to later requests only).
- **ElevenLabs:** non-Enterprise accounts may be used for training unless opted out in
  account settings (Terms and Privacy, Data use). This is from third-party summaries, so
  check it in the account before uploading.
- **Microsoft (Foundry):** Microsoft Learn says prompts and outputs of models sold by Azure
  are not used to train or improve the base models. I haven't confirmed that MAI-Transcribe
  is covered by that page.
