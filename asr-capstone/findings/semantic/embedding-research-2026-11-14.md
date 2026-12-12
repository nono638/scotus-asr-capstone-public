# Embedding-based semantic distance for the ASR capstone: research notes

Evidence tags: **[card]** = official model card or docs, **[paper]** = peer-reviewed or arXiv paper, **[blog]** = vendor blog or forum, **[est]** = my own estimate, not measured.

## 1. Model choice for CPU

**EmbeddingGemma-300m** ([card](https://huggingface.co/google/embeddinggemma-300m), [paper](https://arxiv.org/abs/2509.20354), [HF blog](https://huggingface.co/blog/embeddinggemma), [Google blog](https://developers.googleblog.com/en/introducing-embeddinggemma/))
- 308M parameters, but about 100M of them are transformer weights and about 200M are the vocabulary table [blog]. The work per token is therefore close to a BERT-base model (24 thin layers, width 768) [paper].
- Output is 768 dimensions. Matryoshka truncation to 512, 256 or 128 is allowed (re-normalize afterwards). Context is 2,048 tokens [card].
- Licence: the Gemma Terms of Use. The Hugging Face repo is gated, so **you have to log in and accept the terms yourself** before it will download [card].
- Prompts: STS uses `task: sentence similarity | query: {text}` (`prompt_name="STS"` in sentence-transformers), applied to both sides. The card says this prompt is not meant for retrieval [card][blog].
- Versions: sentence-transformers ≥ 5.0 and transformers ≥ 4.56.2 [blog]. Your transformers 5.17 meets that.
- Known issue: "activations do not support float16". Use float32 or bfloat16 [card]. On this CPU use float32: bfloat16 is probably slow without AMX/AVX-512-BF16, which Arrow Lake lacks [est].
- An ONNX export exists (`onnx-community/embeddinggemma-300m-ONNX`) [blog].
- STS scores: MTEB English v2 STS mean **83.6**, against bge-base-en-v1.5 at 82.1, bge-large at 82.8 and gte-large at 83.3. MTEB Multilingual v2 STS is 74.7 [paper, Tables 5–7]. Truncating to 128 dimensions costs about one point [paper].
- No published CPU throughput; the only latency figure is "<15 ms for 256 tokens on EdgeTPU" [blog].

**Alternatives**

Do not compare MTEB English v1 scores with v2 scores; they are different benchmarks.

| Model | Size | STS evidence | Licence | Note |
|---|---|---|---|---|
| all-MiniLM-L6-v2 | 22M | v1 STS below mpnet; exact figure not checked | Apache-2.0 (not re-checked) | About 5× faster than mpnet [sbert docs](https://sbert.net/docs/sentence_transformer/pretrained_models.html) |
| all-mpnet-base-v2 | 110M | v1 STS 80.28 [card table in bge card] | Apache-2.0 (not re-checked) | Base of the negation-tuned NegMPNet (see §2) |
| bge-small / base-en-v1.5 | 33M / 110M | v1 STS 81.59 / 82.4 [[card](https://huggingface.co/BAAI/bge-small-en-v1.5)] | MIT [card] | 512-token context |
| gte-base (thenlper) | 110M | v1 STS 82.3 [bge card] | MIT (not re-checked) | |
| bge-m3 | 568M | Multilingual v2 STS 74.12 [Gemma paper] | MIT (not re-checked) | Too slow for no gain |
| nomic-embed-text-v1.5 | 137M | No STS figure found | Apache-2.0 [[card](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5)] | Needs a prefix; there is no STS prefix (`clustering:` is the nearest) |
| snowflake-arctic-embed-m-v2.0 | ~300M | Multilingual v2 STS 66.6 [Gemma paper] | Apache-2.0 [card] | Built for retrieval; weak on STS |
| multilingual-e5-small / base | 118M / 278M | Multilingual v2 STS 71.7 / 71.4 [Gemma paper] | MIT (not re-checked) | |
| **Qwen3-Embedding-0.6B** | 0.6B (28 layers) | **English v2 STS 86.57**, the best here [[card](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B)] | Apache-2.0 [card] | About 4× the per-token compute of Gemma [est] |

Caveat: MTEB's STS tasks grade paraphrase pairs on a 0–5 scale. ASR pairs are near-identical sentences that differ by one or two words. A leaderboard STS score is only a weak guide to how a model behaves on our pairs. The pilot matters more than the leaderboard.

**Throughput at our scale [est, back-of-envelope; measure it in the pilot]**
- About 400k reference sentences plus up to 2.4M hypothesis sentences, at roughly 14 words, which is about 26 tokens with the prompt. That is about 75M tokens if every string is embedded.
- A model with about 100M transformer parameters needs about 0.2 GFLOP per token. Assuming 200–400 GFLOP/s effective in PyTorch float32 on a 24-core hybrid laptop CPU, that is **about 1,000–2,000 tokens/s, or 10–20 h** for EmbeddingGemma.
- Big saving: a hypothesis that matches its reference after normalization has distance 0, so it needs no embedding. Embed only the distinct strings and cache them. At WER around 10%, probably half or more of the sentence pairs are identical, so EmbeddingGemma should finish well within 2 days.
- Other models by the same estimate: MiniLM-L6 is about 8× faster (around 1–2 h), bge-small about 4× faster, and Qwen3-0.6B about 4× slower (2–4 days, not feasible).
- Watch for laptop thermal throttling and for PyTorch threads spreading badly across P-cores and E-cores. Try `torch.set_num_threads` at 8 (P-cores only) and at 24.
- For CPU, the sentence-transformers docs recommend the `openvino` backend on Intel, or `openvino-qint8` if a small accuracy loss is acceptable. Their benchmark was on an i7-13700K; the numbers are in a chart and were not quoted [[docs](https://sbert.net/docs/sentence_transformer/usage/efficiency.html)].

## 2. Prior art

- **SemDist** ([Kim et al., Interspeech 2021](https://arxiv.org/abs/2104.02138)) [paper]
  - Definition: 1 − cosine of mean-pooled RoBERTa embeddings, computed per utterance. The utterances were voice-assistant and dictation clips averaging 3 and 13 words.
  - Pearson correlation with WER was 0.72 (open domain) and 0.65 (assistant domain).
  - It separated synthetic hypothesis sets that had the same WER, and tracked NER F1.
  - **Saturation:** the values are tiny. "This is the cat" scored 0.0077 and "This is a cap" scored 0.0157, and set means were around 0.003.
- **User-perception follow-up** ([Kim et al., Interspeech 2022](https://arxiv.org/abs/2110.05376)) [paper]
  - Based on 71k user ratings (a 4-level scale) and 36k side-by-side choices.
  - Pearson correlation with the ratings: WER 0.36, RoBERTa mean-pool 0.47, XLM-R mean-pool 0.52, and XLM-R **token-pairwise (BERTScore-style F1)** 0.59, which was best. For choices: 0.28, 0.31, 0.35, 0.39.
  - They multiply SemDist by 1,000 for readability, because the range is narrow in practice.
- **BERTScore on ASR** compresses into a narrow range, 0.85–1.0 on disordered speech. It scored "Smoking"→"Something" at 0.98 ([SeMaScore, Interspeech 2024](https://arxiv.org/abs/2401.07506)) [paper].
- **SeMaScore** [paper]
  - Character-level Levenshtein alignment, then RoBERTa-base similarity per aligned segment, multiplied by (1 − MER), then an importance-weighted average. Per utterance.
  - The range is wider (0.3–1). It tracked intent accuracy and entity error where BERTScore did not. No correlation coefficients are reported.
  - Code: [github](https://github.com/zenlab-edgeASR/SeMaScore).
- **H_eval** ([Sasindran et al., ASRU 2023](https://arxiv.org/abs/2211.01722)): semantic distance on keywords blended with a non-keyword error rate [paper, abstract only seen].
- **Aligned Semantic Distance** ([Rugayan et al. 2022](https://www.isca-archive.org/interspeech_2022/rugayan22_interspeech.pdf), [2023](https://www.isca-archive.org/interspeech_2023/rugayan23_interspeech.html))
  - Dynamic-programming alignment of token embeddings (NorBERT), normalized by reference length.
  - Correlated with a human survey better than WER did. I did not find the coefficients [paper, abstract only].
- **LLM metrics** [paper]
  - [LASER (EMNLP 2025)](https://arxiv.org/abs/2510.07437): an LLM rubric marks each mismatch major, minor or none. With Gemini 2.5 Pro it reached 94% correlation with human ratings on Hindi.
  - [Phukon et al. (Interspeech 2025)](https://arxiv.org/abs/2506.16528): NLI, semantic similarity and phonetic similarity combined, 0.890 correlation with human judgments.
  - [*WER is Unaware* (2025/26)](https://arxiv.org/abs/2511.16544): clinicians labelled 278 utterance pairs. WER and a broad suite of metrics (BERTScore, BLEURT, SBERT similarity, SimCSE, NLI, HEVAL…) agreed poorly with clinical-risk labels. Learned semantic metrics were "strongest but still weak". A tuned LLM judge reached κ = 0.816. Its motivating example is a negation flip.
- **The negation pitfall is your main risk.** It is well documented [paper]:
  - In the DEMETR "critical negation" test, base all-mpnet-base-v2 scored 0.14 against 0.65 for negation-tuned [NegMPNet](https://huggingface.co/tum-nlp/NegMPNet) ([Anschütz et al., INLG 2023](https://arxiv.org/abs/2307.13989)).
  - [HEROS](https://arxiv.org/abs/2306.05083) found unsupervised encoders "considerably insensitive to negation".
  - [Cao 2025](https://arxiv.org/abs/2504.00584) reports "negation blindness" in modern universal embeddings (GTE, BGE, E5, LLM-based).
- **Numbers and names:** I found no ASR-specific study of embedding sensitivity to numbers or names. I expect the same weakness, but have no evidence for it.
- **Length:** the same one-word error moves the cosine less in a long sentence (dilution). Correlation with WER also loosens as WER rises [2021 paper, Fig. 3].

## 3. Process for long-form transcripts

- **Unit:** use reference sentences, mapped onto the hypothesis through your existing alignment. This is the same idea as mwerSegmenter in speech-translation evaluation ([Matusov et al. 2005](https://aclanthology.org/2005.iwslt-1.19)). Ignore engine punctuation entirely.
  - A hypothesis span is the engine words aligned to that sentence's reference words, plus insertions that fall inside the sentence.
  - Insertions exactly at a boundary need one fixed rule. Attach them to the preceding sentence, and record them.
  - Split sentences over about 60 words at a clause or a fixed width. Flag pairs under 4 words; they give noisy cosines [est].
- **Context:** none for the main score. Context dilutes a local error. A ±1-sentence variant is a sensitivity check only [est].
- **Normalization:** embed the *same* normalization on both sides (lower case, the WER normalizer, fillers removed), so punctuation differences cannot create distance.
  - Check what your normalizer does with contractions. "wouldn't" becoming "would not" is fine; dropping the "n't" would be fatal.
- **Deletions** (empty hypothesis span): do not embed an empty string. Give them distance 1 and report them separately. Your 72bea02 note says some deletions are pipeline artifacts, so exclude or flag those.
- **Insertion-only stretches** (no reference words): SemDist cannot see these. Report the inserted-word count alongside it.
- **Identical after normalization:** distance 0, no embedding needed.
- **Calibration** (like BERTScore baseline rescaling):
  - Floor: the reference against itself with only punctuation and case changed, then with fillers changed.
  - Ceiling: the reference against a random other reference sentence of similar length from the same data set.
  - Report the raw distance and (d − floor)/(ceiling − floor).
- **Aggregation:** average per recording, then per engine × data set. Give bootstrap confidence intervals over recordings, not sentences. Also report the share of sentences above a threshold set on the validation data.
- **Validation against the LLM judgments:**
  - Map each judged error to its sentence. Use sentences holding exactly one judged error, or score a ±5-word window around the error as a second unit.
  - Report **ROC-AUC** for the binary "meaning change" label, and **Spearman/Kendall** if there is a graded scale. Use bootstrap confidence intervals.
  - The key test is that SemDist beats a WER baseline **within the same error count**, for example among single-substitution sentences. A plain correlation mostly rediscovers WER.
  - Report AUC on the reversal subset separately.
  - LLM labels are not human labels. Check Sonnet-versus-Qwen agreement as a ceiling, and hand-check about 100 cases.

## 4. Recommendation

**Model:** EmbeddingGemma-300m, float32, 768 dimensions, with the STS prompt on both sides.
- Its English v2 STS is the best of the models that fit 2 days of CPU [paper].
- It has a current, maintained sentence-transformers integration, a 2k context and an ONNX export.
- Qwen3-0.6B scores higher but is probably too slow [est].
- MiniLM and bge-small are the fallbacks if the pilot shows Gemma is too slow.

**Process:**
- Score = 1 − cosine on reference-sentence units mapped through the alignment.
- Normalize both sides the same way, and only embed distinct strings that differ.
- Handle deletions and insertions separately.
- Calibrate with floor and ceiling baselines.
- Aggregate per recording.
- Validate by AUC against the LLM labels, controlling for error count.
- **Present it alongside the LLM judges, not instead of them.** The literature says it will under-score negation flips.

**Pilot (about 300–500 pairs, compare EmbeddingGemma, all-mpnet-base-v2 and bge-small; minutes on CPU):**
1. All headline reversal cases ("would"/"wouldn't" and similar), plus 50 correct sentences with "not" added or removed by hand. Also number swaps and name swaps. Look at where they rank in the distance distribution.
2. A balanced sample of LLM-judged meaning-change yes/no cases. Compute AUC per model, and AUC among single-error sentences.
3. Floor and ceiling pairs. Check that the scores do not saturate (spread between floor and typical errors).
4. Normalized text against punctuated text on the same pairs.
5. Speed: sentences/s with torch versus `openvino`, at 8 versus 24 threads. Check that bfloat16 and float32 agree if you try bfloat16.
6. Decision rule: if reversals sit below the median distance of "no meaning change" cases, embeddings cannot carry the headline claim. Either drop that claim from the embedding section, or add NegMPNet as a second, negation-aware score.
