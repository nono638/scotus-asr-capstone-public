# Prior work on ASR error severity

As of December 7, 2026. Literature review for the DATA 698 capstone (ASR vs. official stenographic transcripts of SCOTUS oral arguments, plus EdAcc and CORAAL).

## Bottom line

The core idea, that WER hides how serious an error is and that errors should be graded by their effect on meaning, is already well established. It has a long history in live-subtitle quality control (the NER model, 2015), in clinical dictation studies (2016 to 2018), and in recent ASR papers that use a 0 to 2 severity scale with human raters (Whetten & Kennington 2023; Ellis et al. 2026) or an LLM rubric (LASER, EMNLP 2025; SITAR 2026).

What still looks new in this project:

1. **The domain and reference.** I found no study that grades ASR error severity on US court or legal speech against an official stenographic record. Legal ASR papers report WER only. The closest legal precedent is a 1983 Federal Judicial Center study in which judges and lawyers screened transcript discrepancies for whether they would "make a difference."
2. **The engine comparison across settings.** Grading severity for several current engines (Qwen3, Parakeet, Whisper) on court speech, accented speech (EdAcc) and African American English (CORAAL) in one design.
3. **The combination of an LLM severity judge with a fact-checking model.** I found no paper that pairs an LLM judge with MiniCheck, AlignScore or another entailment model to grade ASR errors. The nearest work uses an NLI model inside a weighted score with no LLM judge (Phukon et al. 2025; SHALLOW 2025), or tests NLI metrics and an LLM judge side by side without combining them (Ellis et al. 2026). One caveat: an arXiv item numbered 2611.37415 (Nov 2026) came up in an AlignScore search but could not be opened. Check it before calling the combination new.

Frame the paper as extending established severity work into the legal record, not as introducing severity grading.

## Semantic and embedding metrics

These score how far the ASR sentence's meaning sits from the reference using sentence or token embeddings. Against human ratings they beat WER, but only modestly, and they are weak on negation, which is this project's key serious error.

| Metric | What it measures | How it was validated | Relevance here |
| --- | --- | --- | --- |
| SemDist (Kim et al. 2021) | Cosine distance between RoBERTa sentence embeddings of reference and hypothesis | Meta in-house data; tracks NLU accuracy where WER is tied. Table 5: adding "not" raised SemDist only about 30% | The standard "WER hides meaning" citation |
| SemDist vs. user perception (Kim et al. 2022) | Same, against 4-level human ratings (exact / useful / wrong / nonsense) | 71k ratings: Pearson r WER 0.36, SemDist 0.47, best variant 0.59 | A 4-level scale close to yours; even the best metric explains about a third of the variance |
| Semantic-WER (Roy 2021) | WER where entity and sentiment words always count, other substitutions only if embedding similarity < 0.6 | 60 TTS sentences, 10 raters; vague reporting | Catches "not" only if its sentiment lexicon does |
| H_eval (Sasindran et al., ASRU 2023) | SBERT distance plus a non-keyword error rate | Three equal-WER sets matched intent accuracy; no correlation coefficients | Weak validation |
| SeMaScore (Sasindran et al., Interspeech 2024) | Segment-aligned embedding similarity times (1 − MER), importance-weighted | Same equal-WER design; no coefficients; negation not discussed | Weak validation |
| Aligned Semantic Distance (Rugayan et al. 2022, 2023) | Token-embedding alignment (Norwegian) | 30 pairs, 40 raters: r WER −0.60, ASD up to −0.70 | Mean-pooled SemDist shrinks for long sentences (r −0.34 with length), a problem for long SCOTUS sentences |
| BERTScore on disordered speech (Tobin et al. 2022) | BERTScore vs. word accuracy | Speech-language pathologists rated 3,473 errors on a 0 to 2 meaning scale (κ 0.64); BERTScore fit ratings better | A 0 to 2 meaning-severity scale with expert raters |
| Clinical BERTScore (Shor et al. 2023) | BERTScore with medical terms up-weighted | 18 clinicians, 149 synthetic pairs: agreement WER 10.5%, BERTScore 66.7%, CBERTScore 75.4% | Domain-term weighting; a legal version would up-weight case names and statutes |

**Negation is a documented blind spot for embeddings.** BERTScore gives 0.874 to "The project deadline is flexible" vs. "...is not flexible" (Phukon et al. 2025) and 0.966 to a clinically severe "Not throat" / "not so" error (Ellis et al. 2026). On a negation benchmark, BERTScore's sensitivity to critical negation was 0.21 (Anschütz et al. 2023). The embedding model matters a lot: on paraphrase-vs-negation triples, all-MiniLM-L6-v2 picked correctly 1.9% of the time and an NLI-tuned RoBERTa 93.6% (Vahtola et al. 2022). This supports using an LLM judge and an entailment model rather than an embedding score for "not" reversals.

## Entity- and keyword-weighted error rates

These weight errors on names, terms or salient words more heavily.

- **Earnings-21 (Del Rio et al. 2021):** WER on entity words exceeded overall WER for every commercial system (e.g. 30.4 vs. 17.8); person names were worst, around 42 to 52%.
- **Medical entities in accented speech (Afonja et al. 2024):** on 93 African accents, Whisper-large WER 0.373 but medical-entity WER 0.454. Entity labels were automatic.
- **Human perceived accuracy (Mishra et al. 2011):** errors weighted by word salience (IDF), with negations deliberately in the high-salience class. r 0.91 with usefulness ratings vs. 0.65 for WER, but fitted and tested on the same 27 voicemails.
- **Keyword error rate (Park et al. 2008):** keyword errors rose faster than WER as accuracy fell, yet downstream call analytics barely changed (abstract only).

Relevance: a sentence-level meaning judge may rate a misspelled justice's name or case citation as minor, while for a legal record it matters. Reporting an entity error rate for case names, justices, statutes and numbers would cover that gap.

## Human severity rubrics

| Source | Scale | Raters and agreement | Serious share |
| --- | --- | --- | --- |
| NER model, live subtitles (Romero-Fresco & Martínez 2015; regulators Ofcom UK, CRTC Canada) | Minor −0.25 (no effect on comprehension), standard −0.5 (confusion, lost information), serious −1 ("misleading but credible information"); 98% threshold | Ofcom project: 30 evaluators, about 78,000 subtitles; aggregate discrepancy 0.09% (Romero-Fresco 2021). No per-error kappa. CRTC calls it subjective and requires certified evaluators | ASR subtitles: serious errors were 1 to 3% of errors (Romero-Fresco & Fresno 2023) |
| NER Buddy (Romero-Fresco et al. 2024) | NER scored by GPT-3.5/GPT-4 | Per-error agreement with humans 71.4% on 300 examples (minor 64%, standard 75%, serious 83% = 10 of 12) | Model could not separate standard from serious until the labels were renamed "nonsensical" and "misleading" |
| Kanal typology, clinical speech recognition (via Hodgson & Coiera 2016) | 0 no meaning change; 1 ungrammatical; 2 meaning changed but obvious; 3 meaning changed and not obvious | Review of 23 studies; none tested clinical impact directly | Class 3: 0.01 to 0.37 per document |
| Zhou et al. 2018, JAMA Netw Open | Clinically significant: "could plausibly change a note's interpretation" | 2 physicians; 85.7% raw agreement on significance (no kappa) | 5.7% of speech-recognition draft errors |
| Hodgson et al. 2017, JAMIA | Potential harm major / moderate / minor (FDA guidance) | κ 0.69 to 0.80 | Speech recognition 138 non-typographical errors vs. 32 for keyboard |
| Whetten & Kennington 2023, BioNLP | 0 very minor, 1 not so severe, 2 severe | 3 medical students, 150 pairs; Fleiss κ 0.452 | Embeddings correlated 0.53 to 0.59 with severity vs. WER 0.43 (statistic not named) |
| Ellis et al. 2026 (arXiv) | 0 no change, 1 minimal clinical impact, 2 significant | 2 ophthalmologists, 298 utterances; κ 0.54 (Table 11 gives 0.505) | NLI was the best automatic metric (Kendall τ 0.42 vs. WER 0.21) |
| Greenwood et al. 1983, Federal Judicial Center | "Likely to make a difference" at trial or on appeal | Panels of judges and lawyers reviewed 6,781 discrepancies | 744 (about 11%) likely to make a difference |
| Kafle & Huenerfauth 2017, ASSETS | Usefulness for deaf and hard-of-hearing readers; ACE metric weights errors by predictability and meaning | 30 DHH participants, 45 equal-WER caption pairs: Spearman ACE 0.743 vs. WER 0.109 | n/a |

Two design lessons:

1. **Human rubrics grade two things: whether meaning changed, and whether the reader would notice.** The NER model's "serious" requires a credible change; an obviously garbled one is only "standard." Kanal's class 3 is a meaning change that is not obvious. A dropped "not" is high on both. Your scale may benefit from that second axis.
2. **Denominators differ.** NER's 1 to 3% and Zhou's 5.7% are shares of errors; your 2 to 3% is a share of rated sentences. State the denominator when comparing.

Legal and policing work beyond the 1983 study is thin. Jones et al. (2019) found court reporters transcribing African American English at 82.9% word accuracy, with 31% of transcriptions changing who, what, when or where (read via abstract and secondary sources; already in your midterm). A 2026 policing study (Harrington, Wormald & Buckley, conference abstract) found 32.4% of substitutions changed meaning while still making sense in context. Recent legal ASR papers (French legal speech; UK Supreme Court) report WER or entity errors only, with no severity scale.

## LLM-as-judge for ASR

| Source | Judge and task | Validation | Takeaway |
| --- | --- | --- | --- |
| LASER (Parulekar & Jyothi, EMNLP 2025) | Gemini 2.5 Pro etc. apply a rubric: major error 1, minor 0.5, acceptable variant 0 | Hindi: 94% correlation with linguists. English (80 Whisper pairs): gain over WER "significantly smaller." Fine-tuned Llama-3-8B: 88.7% overall but 66.7% on the minor class | Closest rubric to yours; small English gain is a caution |
| Ellis et al. 2026 | Gemini 2.5 Pro, prompt-optimized with a cost matrix penalizing missed significant errors | κ 0.816 against reconciled gold on 50 items (0.790 in a five-run comparison) vs. 0.505 to 0.54 between clinicians | Strongest precedent; test set is small |
| Bañeras-Roux et al. 2026 (arXiv) | LLM picks the better of two hypotheses (French HATS) | Agreement with unanimous human choices: GPT-4.1 94%, Qwen3.5-35B 92%, Qwen3-8B 80%, Qwen3-0.6B 50% (chance), WER 63% | Local Qwen judges work only at larger sizes |
| Wang et al. 2026 (arXiv), S²ER | Qwen3-32B binary semantic-equivalence verdict | 120 balanced pairs: r 0.83 with consensus vs. 0.81 for individual experts | Balanced sample hides rare-class performance |
| SITAR (Lu et al. 2026, arXiv) | 3 tiers (expression only / changed uptake / changed outcome); LLM labels distilled into a regressor | 2 annotators, 330 pairs, κ 0.84; regressor checked against LLM labels, not humans | Very close concept; contrast its LLM-made labels with your human raters |
| NER Buddy (2024) | GPT applies the NER subtitle model | See rubric table | LLM severity grading already used in subtitle QA |
| Atwany et al. 2025, Findings of ACL | GPT-4o-mini labels hallucinations; Hallucination Error Rate | Human–human agreement 0.71, human–GPT 0.60, on 500 samples with WER > 60 | Includes a Supreme Court speech dataset: whisper-large-v3 WER 18.8, HER 15.4; parakeet-tdt-1.1b WER 15.7, HER 15.7 |
| HALAS (Baranski et al. 2026) and Jasiński et al. 2026 (arXiv) | LLM detectors of hallucination spans on earnings calls | GPT-4o-mini F1 about 41%; recall 62.6% at 30.1% precision; all methods missed single function-word insertions (12% of cases) | LLM judges can over-flag, and one-word changes like "not" are a known blind spot |

Known weaknesses of LLM judges: position, verbosity and self-preference bias (Zheng et al. 2023; Panickssery et al. 2024); leniency when unsure, and percent agreement hiding poor alignment (Thakur et al. 2024); exact-match agreement overstating kappa by 34 to 41 points (Norman et al. 2026). Machine translation has a mature analogue in GEMBA-MQM (Kocmi & Federmann 2023), whose authors caution against using it to claim improvements in academic work.

Self-preference has not been tested for ASR. Whether a Qwen judge rates Qwen3-ASR output more leniently is worth one check.

## Fact-checking and entailment measures

- **MiniCheck (Tang, Laban & Durrett, EMNLP 2024)** checks whether a claim is supported by a grounding document. On LLM-AggreFact it reached 74.7% balanced accuracy vs. 75.3% for GPT-4 and 70.4% for AlignScore, at far lower cost. It was not built or tested for ASR. Support runs one way: if the ASR drops words, the shorter hypothesis is still "supported" by the reference. Checking both directions (reference supports hypothesis and hypothesis supports reference) would catch deletions.
- **Phukon, Zheng & Hasegawa-Johnson (Interspeech 2025)** combine bidirectional NLI (weight 0.40), BERTScore (0.28) and phonetic similarity (0.32) for dysarthric speech. r 0.890 with 6 raters on 100 pairs; weights fit by regression on those pairs with 5-fold cross-validation.
- **SHALLOW (Koudounas et al. 2025, arXiv)** multiplies BERTScore by an NLI factor (entailment 1, neutral 0.5, contradiction 0). "I can not rotate my neck" → "I can rotate my neck" gets WER 0.16 but a high semantic error. Validated only on synthetic pairs.
- **Ellis et al. 2026** found NLI models were the best automatic metric family against clinician severity labels.

Your own finding that MiniCheck helps a little but is not the missing piece fits this record: MiniCheck was built for claim support, not for spotting a one-word flip in a near-identical sentence.

## Sources that complicate the framing

- **Gains over WER are modest, and CER is a strong baseline.** On English HATS (1,000 triplets, 119 annotators), CER agreed with humans 86.3% vs. 75.5% for WER, and the best SemDist was not significantly better than CER (Sharma et al. 2026). Report CER and one embedding metric beside WER.
- **Human agreement on severity is only moderate.** κ 0.45 (Whetten), 0.505 to 0.54 (Ellis), 0.31 (HATS-en). With serious errors at 2 to 3%, raw agreement is close to meaningless; report kappa or alpha, plus the judge's precision and recall on the serious class.
- **Metrics can be biased by the technology that made the text.** Deaf and hard-of-hearing viewers rated TV and ASR captions about the same, but WER and ACE2 rated ASR captions better than viewers did and NER rated them worse (Thompson et al., ASSETS 2026). Your measure compares steno and ASR, so check it for the same bias.
- **The reference is not ground truth.** In the 1983 FJC study, on the 744 consequential discrepancies the audio-based transcript matched the tape 62% of the time and the steno transcript 38%. Jones et al. (2019) show court reporters err on African American English. Reference conventions alone moved one system's WER from 9.81% to 17.38% or 10.46% (Choi et al. 2026, arXiv), and choice of CORAAL reference moved WER about 5 points (Heuser et al. 2024, arXiv). SCOTUS transcripts are edited, so some "errors" are convention differences.
- **Definitions and units drive the numbers.** Atwany et al. report about 15% hallucination on Supreme Court speech, against your 2 to 3% serious share, because they count whole examples, use a broader definition, and a text-only judge cannot tell a reference edit from an ASR error.
- **Severity may not predict task outcomes.** In a meeting-audit task, WER had no significant effect on users' scores (Favre et al. 2013).
- **Meaning-preservation is not the legal standard.** A verbatim court record treats a meaning-preserving paraphrase as an error. Meaning-weighted metrics, which forgive paraphrase, measure something narrower than record accuracy. (My point; none of the sources addresses legal verbatim standards.)

## How to position the capstone

- Cite the NER model and the clinical severity studies as the lineage, and Whetten & Kennington 2023, Ellis et al. 2026 and LASER 2025 as the closest ASR precedents.
- Claim as new: severity grading on court speech against an official steno record; the engine comparison across SCOTUS, EdAcc and CORAAL; the LLM judge plus entailment combination (after checking arXiv 2611.37415); and a court reporter's account of where the reference itself differs from the audio.
- Add baselines: CER and one embedding metric (SemDist or BERTScore), shown failing on "not" reversals.
- Report agreement as kappa or alpha for raters and for judge vs. raters, with serious-class precision and recall.
- Consider a "credible vs. obvious" flag alongside meaning change, following NER and Kanal.
- Consider an entity error rate for case names, justices, statutes and numbers.
- Run MiniCheck in both directions, and test whether the Qwen judge is more lenient on Qwen3-ASR output.

## References

Read in full unless marked. 2025 and 2026 arXiv items are preprints unless a venue is given.

**Semantic and entity metrics**

- Kim, S., Arora, A., Le, D., et al. (2021). Semantic Distance: A New Metric for ASR Performance Analysis Towards Spoken Language Understanding. Interspeech 2021. DOI 10.21437/Interspeech.2021-1929. https://www.isca-archive.org/interspeech_2021/kim21e_interspeech.pdf
- Kim, S., Le, D., Zheng, W., et al. (2022). Evaluating User Perception of Speech Recognition System Quality with Semantic Distance Metric. Interspeech 2022. DOI 10.21437/Interspeech.2022-11144. https://ar5iv.labs.arxiv.org/html/2110.05376
- Roy, S. (2021). Semantic-WER: A Unified Metric for the Evaluation of ASR Transcript for End Usability. arXiv:2106.02016. https://arxiv.org/pdf/2106.02016
- Sasindran, Z., Yelchuri, H., Prabhakar, T. V., Rao, S. (2023). HEVAL: A New Hybrid Evaluation Metric for ASR Tasks. IEEE ASRU 2023. DOI 10.1109/ASRU57964.2023.10389717. https://arxiv.org/html/2211.01722v3
- Sasindran, Z., Yelchuri, H., Prabhakar, T. V. (2024). SeMaScore: A New Evaluation Metric for Automatic Speech Recognition Tasks. Interspeech 2024. DOI 10.21437/Interspeech.2024-2033. https://arxiv.org/html/2401.07506v2
- Rugayan, J., Svendsen, T., Salvi, G. (2022). Semantically Meaningful Metrics for Norwegian ASR Systems. Interspeech 2022. DOI 10.21437/Interspeech.2022-817. https://www.isca-archive.org/interspeech_2022/rugayan22_interspeech.pdf
- Rugayan, J., Salvi, G., Svendsen, T. (2023). Perceptual and Task-Oriented Assessment of a Semantic Metric for ASR Evaluation. Interspeech 2023. DOI 10.21437/Interspeech.2023-1778. https://www.isca-archive.org/interspeech_2023/rugayan23_interspeech.pdf
- Tobin, J., Li, Q., Venugopalan, S., et al. (2022). Assessing ASR Model Quality on Disordered Speech using BERTScore. arXiv:2209.10591. https://export.arxiv.org/pdf/2209.10591
- Shor, J., Bi, R. A., Venugopalan, S., et al. (2023). Clinical BERTScore. Clinical NLP Workshop 2023. https://aclanthology.org/2023.clinicalnlp-1.1.pdf
- Sharma, et al. (2026). Rethinking Human-Aligned Evaluation: An Analysis of Semantic Metrics Beyond WER. arXiv:2609.21663. https://arxiv.org/pdf/2609.21663
- Wang, Y.-Y., Acero, A., Chelba, C. (2003). Is Word Error Rate a Good Indicator for Spoken Language Understanding Accuracy? IEEE ASRU 2003. https://microsoft.com/en-us/research/wp-content/uploads/2003/01/2003-wang-acero-chelba-asru.pdf
- Del Rio, M., Delworth, N., Westerman, R., et al. (2021). Earnings-21: A Practical Benchmark for ASR in the Wild. Interspeech 2021. https://ar5iv.labs.arxiv.org/html/2104.11348
- Afonja, T., Olatunji, T., Ogun, S., et al. (2024). Performant ASR Models for Medical Entities in Accented Speech. Interspeech 2024. DOI 10.21437/Interspeech.2024-2261. https://www.isca-archive.org/interspeech_2024/afonja24_interspeech.pdf
- Park, Y., Patwardhan, S., Visweswariah, K., Gates, S. C. (2008). An Empirical Analysis of Word Error Rate and Keyword Error Rate. Interspeech 2008. Abstract only. https://www.isca-archive.org/interspeech_2008/park08b_interspeech.html
- Mishra, T., Ljolje, A., Gilbert, M. (2011). Predicting Human Perceived Accuracy of ASR Systems. Interspeech 2011. DOI 10.21437/Interspeech.2011-364. https://www.isca-archive.org/interspeech_2011/mishra11_interspeech.pdf

**Negation and embeddings**

- Anschütz, M., Miguel Lozano, D., Groh, G. (2023). This is not correct! Negation-aware Evaluation of Language Generation Systems. INLG 2023. DOI 10.18653/v1/2023.inlg-main.12. https://ar5iv.labs.arxiv.org/html/2307.13989
- Vahtola, T., Creutz, M., Tiedemann, J. (2022). It Is Not Easy To Detect Paraphrases: Analysing Semantic Similarity With Antonyms and Negation Using the New SemAntoNeg Benchmark. BlackboxNLP 2022. https://preview.aclanthology.org/author-url/2022.blackboxnlp-1.20.pdf
- Ettinger, A. (2020). What BERT Is Not. TACL 8. DOI 10.1162/tacl_a_00298. https://aclanthology.org/2020.tacl-1.3

**Human severity rubrics**

- Romero-Fresco, P., Martínez, J. (2015). Accuracy Rate in Live Subtitling: The NER Model. In Audiovisual Translation in a Global Context, Palgrave. DOI 10.1057/9781137552891_3. Paywalled; details from the author's later papers and slides: https://webs.uab.cat/act/wp-content/uploads/sites/126/2017/03/ner-3.pdf
- Romero-Fresco, P. (2021). Universal Access in the Information Society 20(4). DOI 10.1007/s10209-020-00735-6. https://link.springer.com/article/10.1007/s10209-020-00735-6
- Romero-Fresco, P., Alonso Amigo, Ó., Alonso Bacigalupe, L. (2024). The Use of Artificial Intelligence in the Assessment of Live Subtitling Quality: The NER Buddy. Tradumàtica 22. DOI 10.5565/rev/tradumatica.408. https://ddd.uab.cat/pub/tradumatica/tradumatica_a2024n22/tradumatica_a2024n22p450.pdf
- Romero-Fresco, P., Fresno, N. (2023). Linguistica Antverpiensia NS-TTS 22. DOI 10.52034/LANS-TTS.V22I.774.
- CRTC (2019). Broadcasting Regulatory Policy 2019-308. https://crtc.gc.ca/eng/archive/2019/2019-308.htm
- Zhou, L., Blackley, S. V., Kowalski, L., et al. (2018). Analysis of Errors in Dictated Clinical Documents Assisted by Speech Recognition Software and Professional Transcriptionists. JAMA Network Open 1(3):e180530. DOI 10.1001/jamanetworkopen.2018.0530. https://pmc.ncbi.nlm.nih.gov/articles/PMC6203313
- Hodgson, T., Coiera, E. (2016). Risks and Benefits of Speech Recognition for Clinical Documentation: A Systematic Review. JAMIA 23(e1). DOI 10.1093/jamia/ocv152. https://pmc.ncbi.nlm.nih.gov/articles/PMC4954615
- Hodgson, T., Magrabi, F., Coiera, E. (2017). JAMIA 24(6):1127–1133. DOI 10.1093/jamia/ocx073. https://academic.oup.com/jamia/article/24/6/1127/4049461
- Whetten, R., Kennington, C. (2023). Evaluating and Improving Automatic Speech Recognition using Severity. BioNLP 2023. https://preview.aclanthology.org/fix_video/2023.bionlp-1.6.pdf
- Ellis, Z., Joselowitz, J., Deo, Y., et al. (2026). WER is Unaware: Assessing How ASR Errors Distort Clinical Understanding in Patient Facing Dialogue. arXiv:2511.16544v3. https://arxiv.org/pdf/2511.16544
- Greenwood, J. M., Horney, J., Jacoubovitch, M. D., Lowenstein, F. B., Wheeler, R. R. (1983). A Comparative Evaluation of Stenographic and Audiotape Methods for United States District Court Reporting. Federal Judicial Center FJC-R-83-3. https://www.fjc.gov/sites/default/files/2012/StenAudio.pdf
- Jones, T., Kalbfeld, J. R., Hancock, R., Clark, R. (2019). Testifying While Black. Language 95(2). DOI 10.1353/lan.2019.0042. Abstract and secondary sources only.
- Harrington, Wormald & Buckley (2026). Automatic transcription in policing contexts. BAAP 2026 abstract. https://warwick.ac.uk/fac/soc/al/research/baap2026/ladefoged/automatic-transcription-in-policing-contexts-a-linguistic-evaluation-of-performance.pdf
- Kafle, S., Huenerfauth, M. (2017). Evaluating the Usability of Automatically Generated Captions for People who are Deaf or Hard of Hearing. ASSETS 2017. DOI 10.1145/3132525.3132542. https://arxiv.org/pdf/1712.02033
- Thompson, B., Waller, J., et al. (2026). Are Caption Metrics Broken? Latency, Deaf and Hard of Hearing User Ratings, and Bias across Technologies. ASSETS 2026. https://arxiv.org/pdf/2609.11408
- Favre, B., et al. (2013). Automatic Human Utility Evaluation of ASR Systems: Does WER Really Predict Performance? Interspeech 2013. DOI 10.21437/Interspeech.2013-610. https://pageperso.lis-lab.fr/benoit.favre/papers/favre_interspeech2013.pdf
- Choi, et al. (2026). arXiv:2605.07084 (reference conventions and WER).
- Heuser, et al. (2024). arXiv:2409.03059 (CORAAL reference variability).

**LLM judges, hallucination and entailment**

- Parulekar, A., Jyothi, P. (2025). LASER: An LLM-based ASR Scoring and Evaluation Rubric. EMNLP 2025 (2025.emnlp-main.1257). https://arxiv.org/html/2510.07437v1
- Bañeras-Roux, T., et al. (2026). Evaluation of Automatic Speech Recognition Using Generative Large Language Models. arXiv:2604.21928. https://arxiv.org/pdf/2604.21928
- Wang, et al. (2026). Interactive ASR ... Semantic Coherence Evaluation (S²ER). arXiv:2604.09121. https://arxiv.org/pdf/2604.09121
- Lu, M., Liu, J., Li, Y., Su, H., Fan, L., Luan, J. (2026). SITAR: A Situational Distortion Metric for Automatic Speech Recognition Evaluation. arXiv:2610.21440. https://arxiv.org/pdf/2610.21440
- Atwany, H., Waheed, A., Singh, R., Choudhury, M., Raj, B. (2025). Lost in Transcription, Found in Distribution Shift: Demystifying Hallucination in Speech Foundation Models. Findings of ACL 2025. https://aclanthology.org/2025.findings-acl.1190.pdf
- Baranski, Jasinski, et al. (2026). HALAS: A Human-Annotated Dataset of Hallucinations of Modern ASR Systems. arXiv:2606.23048. https://arxiv.org/pdf/2606.23048
- Jasiński, et al. (2026). From Text Metrics to Model Internals: A Study of Whisper ASR Hallucination Detection. arXiv:2606.23060. https://arxiv.org/html/2606.23060v1
- Frieske, R., Shi, B. E. (2024). Hallucinations in Neural Automatic Speech Recognition: Identifying Errors and Hallucinatory Models. arXiv:2401.01572. https://arxiv.org/html/2401.01572v1
- Koenecke, A., Choi, A. S. G., Mei, K. X., Schellmann, H., Sloane, M. (2024). Careless Whisper: Speech-to-Text Hallucination Harms. FAccT 2024. DOI 10.1145/3630106.3658996. https://arxiv.org/html/2402.08021v2
- Koudounas, A., et al. (2025). Hallucination Benchmark for Speech Foundation Models (SHALLOW). arXiv:2510.16567. https://arxiv.org/html/2510.16567v1
- Phukon, B., Zheng, X., Hasegawa-Johnson, M. (2025). Aligning ASR Evaluation with Human and LLM Judgments: Intelligibility Metrics Using Phonetic, Semantic, and NLI Approaches. Interspeech 2025. DOI 10.21437/Interspeech.2025-891. https://www.isca-archive.org/interspeech_2025/phukon25_interspeech.pdf
- Tang, L., Laban, P., Durrett, G. (2024). MiniCheck: Efficient Fact-Checking of LLMs on Grounding Documents. EMNLP 2024. https://arxiv.org/pdf/2404.10774
- Zheng, L., et al. (2023). Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. NeurIPS 2023. Abstract only. https://arxiv.org/abs/2306.05685
- Thakur, A. S., et al. (2024). Judging the Judges: Evaluating Alignment and Vulnerabilities in LLMs-as-Judges. arXiv:2406.12624. https://arxiv.org/html/2406.12624v2
- Panickssery, A., Bowman, S. R., Feng, S. (2024). LLM Evaluators Recognize and Favor Their Own Generations. NeurIPS 2024. Abstract only. https://arxiv.org/abs/2404.13076v1
- Norman, Rivera, Hughes (2026). Reliability without Validity. arXiv:2606.19544. https://arxiv.org/html/2606.19544v1
- Kocmi, T., Federmann, C. (2023). GEMBA-MQM: Detecting Translation Quality Error Spans with GPT-4. WMT 2023. DOI 10.18653/v1/2023.wmt-1.64. Abstract only. https://aclanthology.org/2023.wmt-1.64

Not opened: arXiv 2611.37415 (Nov 2026), which surfaced in a search on AlignScore for ASR. The arXiv page could not be fetched (fetch-service rate limit), and a web search found nothing on it.
