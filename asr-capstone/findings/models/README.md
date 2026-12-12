# The engines, as their makers describe them

Fact sheet for the site's "Models" page. Every fact comes from the makers' own pages: the
Hugging Face model card, the official release post, or the technical report. Quotes,
sources and the per-field details are in `models.json`; this note gives the overview,
compares the design philosophies, and lists where the sources disagree with each other or
with this repository's notes. Checked 13 November 2026. "Not stated" means the makers do
not say.

## Are these the same kind of product? (2 Dec 2026)

Noah's question: is Qwen3 a fair comparison to Parakeet, and are the engines "similarly
consumer-facing and enterprise-ready or is one more meant to be a quick transcription and the
other is more meant to be enterprise-grade?" The figures are in `comparable.csv`.

| Engine | Size | Its maker says it is for | Ran on | Speed (times real time) | Supreme Court error rate |
|---|---|---|---|---|---|
| Parakeet | 0.6B | "high-throughput speech-to-text transcription" | the laptop | 47 | 5.47% |
| Canary | 0.98B | "Comparable quality to models 3x larger, while being up to 10x faster" | the laptop | 35 | 6.68% (2017 term only) |
| Whisper | 1.55B | researchers; warns against "high-risk domains" | the laptop | 18 | 5.52% |
| Granite | 2.3B | "enterprise applications", "use cases on the edge" | the laptop | 8 | 7.76% (2017 term only) |
| Voxtral Mini | 4.7B | "local and edge deployments" | the laptop | 7 | 5.91% (2017 term only) |
| Qwen3 | 2.0B | not stated | the laptop | 5 (about 7 on the other data sets) | 4.12% |
| Nemotron | 34B (4.3B active) | "Highest accuracy, customization, and fine-tuning" | a rented 96 GB card | not comparable | 5.14% |

Speed is from the 2017 term on the 5090 laptop in September 2026
(`findings/final-seven-model-results.csv`). The error rate is the benchmark rule over all four
terms (`findings/recordings.csv`) for the four engines that ran them, and over the 2017 term
for the other three.

**None of them is a courtroom product.** All eight are model weights a company would build a
product around, not a service with speaker labels, a foot pedal and a certification. Their
licences all allow commercial use. The vendors courts buy from (FTR, Verbit) do not say which
model is inside (`../../vendor-claims.md`), and no commercial service has been run here yet
(the clip panel of 13 November is waiting on API keys).

**They are not built for the same job.**

- **Parakeet and Canary are the fast, small ones.** NVIDIA sell them on speed for the
  accuracy. Both cards carry a warning that matters for a record: "Not recommended for
  word-for-word/incomplete sentences as accuracy varies based on the context of input text".
  Word for word is what a court record is.
- **Whisper is the old general-purpose one** (November 2023), aimed at researchers, and its
  maker recommends against using it in "high-risk domains like decision-making contexts".
- **Qwen3 and Nemotron are the newest, built on a text language model.** Qwen3 is ten times
  slower than Parakeet on the same laptop. Nemotron is too big for the laptop at all.
- **Only IBM use the word "enterprise"**, for Granite, the least accurate engine here.

**So is Qwen3 against Parakeet fair?** It depends on the question.

- *"Which should a court run?"* Yes. It compares what each actually writes on the same audio,
  and the cost side is in the table: Parakeet gets through an hour of audio in about 80
  seconds on this laptop, Qwen3 in about 13 minutes.
- *"Is a strong language model better for a record?"* No. Parakeet is the only engine with a
  weak language model, so the group is one engine (`../../engine-architectures.md`). It also
  differs from Qwen3 in size (0.6B against 2.0B), in training text (mostly Whisper's output
  against text Qwen do not describe) and in maker. Anything that sets Parakeet apart is
  "consistent with the design", not caused by it.

**The gap is smaller than the size difference suggests.** On the Supreme Court Parakeet's
error rate is 5.47% against Qwen3's 4.12%, level with Whisper (5.52%) at under half the size.
On CORAAL it is 13.05% against Qwen3's 12.75%, and scored as written it is the best of the
four there (26.6% against 28.1%). A model fifty times Parakeet's size, Nemotron, beats it by a
third of a point on the Supreme Court.

**What it costs to run.** The laptop engines cost electricity. Nemotron on a rented card cost
$5.98 for one pass over all 626 hours of audio, about one cent an audio hour
(`../nemotron/README.md`); a hosted service lists it at $0.12 an audio hour
(`../../runpod-nemotron-estimate.md`).

## Which engines, and where they ran

| Engine | Maker | Checkpoint | Released | Size | Design | Ran on |
|---|---|---|---|---|---|---|
| Qwen3-ASR 1.7B | Alibaba (Qwen) | `Qwen/Qwen3-ASR-1.7B-hf` | 29 Jan 2026 (-hf copy 26 Jun 2026) | about 2B: 300M audio encoder + Qwen3-1.7B LLM | Audio encoder + text LLM | all four data sets |
| Whisper large-v3 | OpenAI | `openai/whisper-large-v3` (via faster-whisper) | 6 Nov 2023 | 1.55B | Encoder-decoder | all four |
| Parakeet TDT 0.6B v3 | NVIDIA | `nvidia/parakeet-tdt-0.6b-v3` | 14 Aug 2025 | 0.6B | Transducer (TDT) | all four |
| Nemotron 3.5 Transcribe | NVIDIA | `nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B` | 28 Oct 2026 | 34B, 4.3B active | Audio encoder + mixture-of-experts LLM | all four (rented GPU) |
| Canary-1b-v2 | NVIDIA | `nvidia/canary-1b-v2` | 14 Aug 2025 | 0.98B | Encoder-decoder | EdAcc and the 2017 term |
| Granite Speech 4.1 2B | IBM | `ibm-granite/granite-speech-4.1-2b` | 29 Apr 2026 | about 2B (LLM 1.6B) | Audio encoder + text LLM (LoRA) | EdAcc and the 2017 term |
| Voxtral Mini 3B | Mistral AI | `mistralai/Voxtral-Mini-3B-2507` | 15 Jul 2025 | 4.7B: 640M encoder + 3.6B LLM | Audio encoder + text LLM | 2017 term only |
| Granite Speech 4.1 2B Plus | IBM | `ibm-granite/granite-speech-4.1-2b-plus` | 28 Apr 2026 (weights replaced 19 Oct 2026) | about 2B | As Granite 4.1 2B | 2017 term only |

"All four" means the Supreme Court, CORAAL, Earnings-22 and EdAcc. All seven older engines
ran on October Term 2017 (`findings/final-seven-model-results.csv`, 61 cases); Nemotron ran
on all four Supreme Court terms.

## The headline specs

| Engine | Languages | Longest audio per call | Punctuation and capitals | Timestamps | Licence |
|---|---|---|---|---|---|
| Qwen3-ASR 1.7B | 30 + 22 Chinese dialects | 20 minutes | Not stated (example output is punctuated) | Separate aligner model, up to 5 min | Apache 2.0 |
| Whisper large-v3 | about 99; "strong" in ~10 | 30-second window, longer audio stitched | As in its web transcripts | Yes | MIT (GitHub; HF card says Apache 2.0) |
| Parakeet TDT 0.6B v3 | 25 European | 24 min full attention, 3 h local | Yes | Word and segment | CC BY 4.0 |
| Nemotron 3.5 Transcribe | 40 | 1 hour | Chosen by the prompt | Word (CTC head), speakers | OpenMDW-1.1 |
| Canary-1b-v2 | 25 European | Chunks audio over 40 s | Yes | From a separate aligner | CC BY 4.0 |
| Granite Speech 4.1 2B | 6 | Not stated | Only when the prompt asks | None | Apache 2.0 |
| Voxtral Mini 3B | 8 named | 30 minutes | Not stated | Not stated | Apache 2.0 |
| Granite 4.1 2B Plus | 5 | Works well up to 9 min | No, by design | Word, in the text | Apache 2.0 |

Benchmarks the makers highlight: Parakeet 6.34% and Canary 7.15% average WER on the
Hugging Face Open ASR Leaderboard; Granite 4.1 2B 5.33% ("among the top models on the
OpenASR Leaderboard"); Nemotron 4.71% on the current nine-set leaderboard and 10.98% on the
long-form track (CORAAL, Earnings-21, Earnings-22); Granite Plus 5.71% (older sets).
OpenAI and Qwen give no leaderboard average for these checkpoints; OpenAI report "10% to
20% reduction of errors compared to Whisper large-v2", Qwen report per-set WERs (e.g.
LibriSpeech 1.63 / 3.38). Mistral give Earnings-22 (10-minute) 11.84% against Whisper's
13.07% in the same table. Leaderboard test sets changed in 2026, so older and newer
averages are not comparable (IBM say this on the Plus card).

## The philosophies, in the makers' words

**Whisper: learn from the internet, as it is.** OpenAI "study the capabilities of speech
processing systems trained simply to predict large amounts of transcripts of audio on the
internet", with "a minimalist approach to data pre-processing": the model learns "the raw
text of transcripts without any significant standardization". Machine-made transcripts
were filtered out "to avoid learning 'transcript-ese'". The decoder is "an audio-conditional
language model" trained to "use longer-range text context to resolve ambiguous audio".
large-v3 adds 4 million hours written by its predecessor, large-v2. The aim is robustness
and generality; OpenAI aim it at researchers and warn against "high-risk domains like
decision-making contexts".

**Canary and Parakeet: efficiency on a big pseudo-labelled corpus.** NVIDIA's pitch is
speed for the accuracy: Parakeet is "designed for high-throughput speech-to-text
transcription"; Canary offers "Comparable quality to models 3× larger, while being up to
10× faster". Both learn mostly from Granary, whose text was written by Whisper-large-v3
and then repunctuated, topped up with human-labelled sets. NVIDIA added 36,000 hours of non-speech audio with empty targets to Canary's training set "to enhance model robustness against hallucinations, particularly those potentially inherited from Whisper-based pseudo-labeling"; Parakeet was trained on that set's speech-recognition subset, and whether the subset includes the non-speech audio is not stated. Parakeet
had a last stage on about 7,500 hours of human transcripts. The two differ in decoder:
Canary writes with a small Transformer decoder (encoder-decoder, like Whisper); Parakeet is
a transducer that walks through the audio frame by frame.

**Qwen3-ASR: understand first, then write.** Qwen place it in the "Large Audio-Language
Model" paradigm: "The model first forms a high-level understanding of the audio signal and
then generates transcription conditioned on this understanding, rather than relying solely
on bottom-up acoustic pattern matching." It is built from the general Qwen3-Omni model,
then narrowed on purpose into "an ASR-only model that does not follow natural-language
instructions in the prompt". Reinforcement learning at the end "plays an essential role in
models' noise robustness, transcription stability". Training-text style is not stated.

**Voxtral Mini: an audio chat model that can also transcribe.** Mistral built "speech
understanding" models (questions, summaries, function calls from voice) and gave
transcription its own "transcribe mode" token. The 3B is "for local and edge deployments".
Hours, sources and transcript style are not stated; missing transcripts were written by an
unnamed ASR model.

**Granite Speech 4.1: compact, enterprise, mostly public data.** IBM call it "a compact
and efficient speech-language model", "tuned for use cases on the edge", trained on
174,000 hours of named public corpora (audiobooks, phone calls, meetings, earnings calls).
The LLM is adapted with LoRA rather than retrained. Punctuation is opt-in through the
prompt. The Plus sibling trades punctuation for speaker labels and word timings, and IBM
point to the base model "where accuracy is the primary concern".

**Nemotron 3.5 Transcribe: no single correct transcript.** NVIDIA's stated premise:
"There is no single correct transcript of a recording ... Conventional speech recognition
systems fix one convention at training time, whereas speech-augmented language models ...
can be steered with natural language instructions." It is trained on the same audio
against several target styles (verbatim with punctuation; written form; written form "with
disfluencies removed"), and the user picks one by prompt. It is a specialist: "a
specialized model for transcription rather than ... a general-purpose assistant". Its audio encoder was first trained as a TDT transducer (Parakeet's kind of decoder) on Granary-v2, a newer version of the data Parakeet learned from; it is a different encoder (a plain Transformer, not Parakeet's FastConformer).

**In short.** Three styles of design: an encoder-decoder whose text side learned only
from transcripts (Whisper, Canary); a transducer with almost no text side (Parakeet); and an
audio encoder bolted onto a pretrained text LLM (Qwen3, Voxtral, both Granites, Nemotron).
And four sources of training text: human web captions plus the model's own predecessor
(Whisper); Whisper-large-v3's output plus human sets (Canary, Parakeet, and part of Granite); Granary-v2 pseudo-labels from a model NVIDIA do not name, plus human-improved labels (Nemotron); and text whose source is mostly not disclosed (Qwen3: an unnamed model labelled the encoder's pretraining audio, and the fine-tuning set is not described; Voxtral: existing transcripts, gaps filled by an unnamed model). Only NVIDIA's Nemotron documents whether it was trained to write verbatim or tidied wording. No maker states a filler
or restart policy for the other seven. Neither NVIDIA card mentions fillers; the nearest is a general warning in both: "Not recommended for word-for-word/incomplete sentences as accuracy varies based on the context of input text".

## Hallucination and limits, as the makers state them

- **Whisper:** "the predictions may include texts that are not actually spoken in the audio
  input (i.e. hallucination)", which OpenAI put down to the model combining "trying to
  predict the next word in audio with trying to transcribe the audio itself". Also prone to
  "repetitive texts", and "disparate performance on different accents and dialects".
- **Canary / Parakeet:** non-speech training "to reduce hallucinations"; Canary reports 134.7
  invented characters per minute on 48 hours of noise.
- **Nemotron:** "Errors include substitutions, deletions, repetitions, hallucinated speech,
  incorrect language choice, and speaker attribution errors"; "The model may misrepresent a
  recording and generate a plausible transcript". Loops hit 7 of 451 long-form recordings;
  40% of HALAS (Earnings-22) segments had inserted content.
- **Granite (both):** uncertain whether small models are more prone to hallucination; Plus
  loops "mostly on long audio".
- **Qwen3-ASR, Voxtral:** no statement on hallucination in transcription.

## Conflicts found

Between sources:

1. **Parakeet's training hours.** The card lists 10,000 h of human data *plus* 660,000 h of
   Granary; the report says Parakeet was trained "exclusively on the ASR subset of the
   Canary-1B-v2 training set (660,000 hours ...)", and Canary's card gives 660,000 h for
   all ASR data. The two descriptions do not add up the same way.
2. **Nemotron's audio encoder size.** The card says "approximately 800M-parameter joint
   audio encoder"; the report's Table 1 gives 0.6B (ASR encoder) + 0.1B (diarizer). Its
   LLM is 31.6B total / 3.5B active (report), although the name says "30B-A3B".
3. **Whisper's licence.** OpenAI's GitHub: "code and model weights are released under the
   MIT License"; the Hugging Face card is tagged apache-2.0.
4. **Granite release day.** Base card: 29 April 2026; Plus card: 28 April 2026; IBM blog:
   29 April.
5. **Voxtral's length limit.** Card and blog: 30 minutes for transcription, 40 for
   understanding; the paper's abstract says "up to 40 minutes" without the split.
6. **Leaderboard averages move.** Granite 4.1 2B is 5.33% in IBM's post (older sets) and
   5.35% in NVIDIA's table (newer sets). Treat cross-maker leaderboard numbers as rough.

With this repository's notes:

1. **The task brief and `findings/smoothing/README.md` say Canary was "EdAcc only".**
   Canary also ran on the 2017 term, with all seven engines
   (`findings/final-seven-model-results.csv`). The smoothing table's "(EdAcc only)" is right
   for that analysis's line-up, but not as a statement about the project.
2. **Granite's hallucination warning is quoted too strongly** in `engine-architectures.md`:
   it says the card warns that small models "may exhibit increased susceptibility to
   hallucination ... due to their reduced sizes". The card's sentence is "whether smaller
   models may exhibit increased susceptibility to hallucination ... remains uncertain".
3. **Nemotron's training data is no longer "not looked up".** `engine-architectures.md` says
   training data and style were not checked. The report states it: about 1.72 million
   hours, over 95% from Granary-v2 (pseudo-labelled and human-improved) and internal data,
   and explicit verbatim, written-form and disfluency-removed targets for the same audio.
   That supports the note's reading that style is set by the prompt, and now it rests on a
   source. The note's "about 30B" for the language part should be 31.6B (3.5B active).
4. **Granary quote wording.** `engine-architectures.md` quotes the Granary authors as having
   "selected Whisper-large-v3 for pseudo-labeling". The current arXiv text reads "we
   identified Whisper-large-v3 as a strong candidate for pseudo-labeling". The fact holds;
   the quoted words were not found in the version online now.
5. **Nemotron's test sets are NVIDIA's benchmark sets.** NVIDIA report long-form results on
   CORAAL and Earnings-22, two of this project's data sets, and processed them in
   55-minute chunks, as this project did. Neither appears in the listed training data, but
   Fisher, Switchboard, AMI and SPGISpeech (earnings calls) do. (Granite's training on 105 h
   of Earnings-22 is already flagged in `engine-architectures.md`.)
6. **Qwen3's 40 million hours** were used to pretrain the audio encoder (shared with
   Qwen3-Omni), not as the ASR fine-tuning set. The repo's table is correct but brief; the
   fine-tuning set is "substantially smaller" and its style is not stated.
7. **Sizes.** The repo's 2.3B for Granite and 2.0B for Qwen3 are the repo's own counts.
   IBM name it "2B" and say the name now "reflects actual instead of base LLM size"; Qwen
   give no total. Hugging Face's file counts (2.31B, 2.04B) match the repo's.

Not found: the Qwen announcement page (qwen.ai/blog?id=qwen3asr) loads only with
JavaScript, so it was not read; the Granary-v2 report (which would name Nemotron's
pseudo-labelling model) was not opened.
