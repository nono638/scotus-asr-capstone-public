# Analysis methods worth adding: normalisation, automatic searches, and learning from human ratings

10 November 2026. Web research only; nobody was contacted. Compiled by a research agent
(Claude) at Noah's request and saved as it reported it; the package versions, numbers and
paper claims below were not re-checked one by one. This builds on `../existing-tools.md`
(scoring tools) and does not repeat it. Anything the agent could not confirm is marked
(unverified). Install checks are against PyPI metadata, not real installs, apart from one
normaliser test.

## Top recommendations, ranked by value for effort

1. **Phonetic distance on every substitution** (jellyfish Metaphone + CMUdict). Splits
   "misheard a sound-alike" from "rewrote the words". Pure Python, Windows 3.14 wheels. Effort S.
2. **Rater aggregation and agreement** for the human site (crowd-kit Dawid-Skene/GLAD,
   krippendorff). Treat the two LLM judges as extra raters. Effort S.
3. **Entity error rate** on Earnings-22, using the entity tags already in its `.nlp` files,
   and spaCy names/numbers on the court data. Effort S.
4. **NLI contradiction + semantic distance** as a cheap second opinion beside the LLM judge.
   Effort S. In a French human study, SemDist matched people far better than WER did.
5. **Disagreement entropy + active learning** to pick which clips go to raters. `crowd.py`
   already does most of the counting. Effort S.
6. **Acoustic tie-breaker**: score the reference words and each engine's words against the
   same audio with a CTC model on the 5090. This tests whether a disputed word is really in
   the sound. Effort M. The most novel item, and nothing off the shelf does it.
7. **A fifth, "steno-style" normalisation rule**, written by hand. No machine-readable court
   style normaliser exists. Effort M. **Done 10 November 2026** as
   `pipeline/scotus_asr/scoring/ncra.py`, built from the NCRA's "What is an Error?"
   grading guide (`pdfs/ncra-2026-what-is-an-error-rpr.pdf`), with every example in the
   guide as a test (`pipeline/tests/test_ncra.py`). Not yet wired into scoring.
8. **AAE feature detection on CORAAL** (habitual *be*, copula absence, negative concord) to
   count rewrites by feature. Effort M. Multi-VALUE will probably not install on 3.14.

Skip for now: NeMo ITN on Windows, WhisperX, e-WER, LLM error correction (reasons below).

---

## A. Normalisation beyond Whisper's

| Tool / source | What it does | Package, licence, last release | Windows / 3.14 risk | Use here | Effort |
|---|---|---|---|---|---|
| NeMo text processing (TN/ITN) | Grammar-based written<->spoken conversion; also audio-based TN that picks the written form matching the speech | `nemo-text-processing` 1.2.0, June 2026, Apache-2.0 | **High.** Needs pynini. pynini 2.1.7 (Sept 2025) has wheels for Linux only (cp39-cp314). Windows route is conda (banned here) or WSL | Cross-check the number-phrase rule | L |
| text2num | Number words to digits in running text (`alpha2digit`), ordinals | `text2num` 3.1.0, Aug 2026, MIT | **Low.** Rust wheels for Windows, CPython 3.8-3.15 | Second opinion on the number-phrase rule | S |
| num2words | Digits to words (the other direction) | `num2words` 0.5.14, Dec 2024, LGPL | Low (pure Python) | Build a "spoken form" canonical side for a steno rule | S |
| word2number | Words to number | `word2number` 1.1, **2017**, MIT | Low, but abandoned | Skip; text2num covers it | - |
| HF Open ASR Leaderboard normaliser | Whisper's English normaliser plus: non-speech tag list, wider filler regex, title expansion, acronym joining ("b b c" -> "bbc"), name variants | `normalizer/normalizer.py` in `huggingface/open_asr_leaderboard`, Apache-2.0 | Low (copy the file) | Report WER under it too, since the leaderboard is what readers know | S |
| fstalign synonyms | Two-way word equivalences; auto-ignores hyphens and cut-off words; per-entity-class WER | `revdotcom/fstalign`; Rev's own list at `sample_data/synonyms.rules.txt` | Medium (CMake/Docker; Windows not stated) | Mine Rev's list for harmonise entries | S |
| NIST GLM files | sclite/csrfilt "global mapping" rules: contractions, alternations, spelling variants. Example: the RT-04 GLM in the AMI data set maps *ain't* to [are not / have not] | SCTK (public domain, unverified); GLM copies on LDC docs and HF (AMI) | Low (it is a text file) | Borrow alternations, especially AAE contractions for CORAAL | S |
| Court style guides | NCRA CART guidelines; Morson's *English Guide for Court Reporters* (2nd ed., last published 1997, unverified); federal court transcript format rules; Rev legal style | Books / PDFs, not machine-readable | - | Source for the steno rule | - |

**Is there a machine-readable court-reporter normaliser?** None found. No package encodes
NCRA, Morson's or court transcript rules. The nearest things are fstalign's synonym list,
NIST GLM files, and vendor style guides (Rev, SpeechPad) written for people, not code.
Secondary sources agree on a few points: interruptions take a double dash at the break and
again where the speaker resumes; strict verbatim is the court norm; number style follows the
reporter's guide or the client's style sheet. Morson's own number rules could not be read
(unverified).

**How a steno-style rule would differ from ASR-style normalisation.** The project's Whisper
normaliser, run on test strings:

| Input | Whisper rule gives | Why a reporter would object |
|---|---|---|
| `Uh-huh.` / `Huh-uh.` | `huh` / `huh` | Yes and no become the same word |
| `Mm-hmm.` / `Mm-mm.` | (empty) / (empty) | Yes and no both vanish |
| `I was -- I went` | `i was i went` | The interruption marker is lost |
| `five dollars` | `$5` | Fine for meaning, but court style writes small numbers in words |
| `(Laughter.)` | (empty) | Correct: a reporter's note, not speech |

The project's `harmonise.py` already protects `uh-huh`, `uh-uh`, `mm-hmm` and `mm-mm`
before this step. **`huh-uh` is not in its list**, so that spelling still collapses into
"huh".

A steno rule would concretely: (1) keep yes/no grunts as distinct words; (2) drop only
pure fillers (uh, um), but keep repeated words and false starts, because a court record
keeps them; (3) turn `--` into an `<interrupt>` token and score it like a word, or at least
log where engines lose it; (4) convert numbers on both sides to one spoken form (num2words)
rather than to digits, so "Section 1983" and "nineteen eighty-three" match, but "oh" and
"zero" stay apart; (5) strip speaker labels and Q./A. markers; (6) treat `(inaudible)` and
`[unintelligible]` as "the reporter could not hear this" and exclude or flag those spans.
CORAAL marks these too. Heuser et al. (2024) show that verbatim vs non-verbatim style alone
moves WER a lot on AAE, so this rule matters most there.

---

## B. Other automatic searches

| Method | Package, licence, last release | Win / 3.14 risk | How it applies here | Effort | Evidence it finds something |
|---|---|---|---|---|---|
| **Phonetic similarity** | `jellyfish` 1.3.0, Oct 2026, MIT (Metaphone, NYSIIS, Soundex). `g2p_en` 2.1.0, **2019**, Apache-2.0 (CMUdict + neural fallback). `panphon` 0.22.2, June 2025, MIT (feature edit distance on IPA) | jellyfish low (cp314 Windows wheels). g2p_en low-medium (old, pure Python, needs NLTK data). panphon low, but needs IPA input | For each substitution, a phoneme edit distance: small = misheard, large with same meaning = rewrite, large with different meaning = invention | S | SHALLOW uses Metaphone for "phonetic fabrication". Frieske & Shi (2024) separate phonetic errors from hallucinations by meaning similarity. On HATS, phoneme error rate matched people 64% of the time vs 49% for WER |
| Double Metaphone | `abydos` 0.5.0, **Jan 2020**, GPL-3, classifiers stop at 3.8 | Medium (unmaintained) | Not needed; jellyfish is enough | - | - |
| **Semantic distance** (SemDist) | `sentence-transformers`, Apache-2.0. `bert-score` 0.3.13, **Feb 2023**, MIT | Low (pure Python on torch) | Cosine distance between reference and hypothesis sentences, per flagged case | S | Kim et al. 2021 introduced SemDist. On HATS (French), SemDist matched human choices 73% of the time vs 49% for WER; HATS-en (2026) reports the same ordering |
| **NLI contradiction** | `cross-encoder/nli-deberta-v3-base`, Apache-2.0, labels: contradiction / entailment / neutral | Low | Run reference sentence vs each engine's sentence. "Contradiction" should catch negation flips. Compare with the judge's "opposite" label | S | Used in SHALLOW's semantic score. Test on the known negation flips first |
| **Entity error rate** | `spacy` 3.8.18, Oct 2026, MIT, **cp314 Windows wheel** | Low | Earnings-22 `.nlp` files already carry entity tags, so entity WER needs no NER. For SCOTUS, spaCy finds names, statutes and dollar amounts | S | Earnings-21 paper does exactly this with fstalign. Szymański et al. 2023: NER fails on speech transcripts even without word errors |
| POS / content-word profile | spaCy | Low | Error rate on nouns, verbs and numbers vs function words, per engine and data set. Shows whether errors land on words that carry meaning | S | Standard analysis; no single tool |
| Hallucination lists | Barański et al. 2025 (ICASSP), "Bag of Hallucinations": the most common phrases Whisper writes over non-speech | - | Check the invented-words search against their list. Report which engines produce stock phrases | S | They report a lower WER after filtering on that list |
| Disfluency detection | `deep_disfluency` archived April 2026; `Clausa` (HF token tagger, binary, unverified); joint detector-parser (research code) | Medium-high | Nothing maintained. Keep the rule-based restart search. Use the reporter's `--` in SCOTUS as gold labels | - | Disfluent regions are the main cause of disagreement between human transcribers (older Switchboard work) |
| Overlap / speaker turns | Reference speaker times (CORAAL, EdAcc, Earnings-22 `.nlp`) | none | Error rate inside vs outside overlap windows, per engine. `crowd.py` already tags overlap | S | Shriberg et al. 2001 (in the reading list) |
| **Disagreement entropy** | Own code; ROVER also in `crowd-kit` | none | `crowd.py` already votes and writes "nobody heard it" and "against the record" lists. Add per-word entropy across engines and test whether it predicts judge severity and human ratings | S | Confusion-network slot entropy is a standard confidence feature (Hystoc, ICASSP 2024) |
| **Acoustic tie-breaker** (forced alignment / CTC score) | `torch.nn.functional.ctc_loss` (core torch) + an English wav2vec2 CTC model via `transformers`. `ctc-forced-aligner` 1.0.2, Feb 2025, BSD-2 code but **default model CC-BY-NC**. `torchaudio.functional.forced_align`: deprecated in 2.8 docs, then kept after feedback (issue #3902) | ctc-forced-aligner medium (compiled part, Windows untested, unverified). **WhisperX 3.8.6 requires Python < 3.14 and torch 2.8: will not install** | For each disputed spot, cut the audio window and compare the CTC log-likelihood of the reference words against each engine's words. Higher = the sound supports it better. Run on the "against the record" spots first | M | No paper found that uses this to judge a reference against engines. Caveat: the CTC model has its own biases (trained on read speech), so on CORAAL treat it as one more voter, not a referee |
| **AAE feature detection** | Masis et al. 2022: BERT detectors for 17 AAE features, built with CORAAL, models released (licence unverified). Tang (LREC-COLING 2024): habitual *be* classifier. `value-nlp` (Multi-VALUE) 0.3, June 2024, Apache-2.0 | Multi-VALUE **high**: pins `spacy==3.7.4`, `nltk==3.5`, `stanza==1.8.2`; spaCy 3.7.4 has no cp314 wheel. It also only rewrites standard English into dialect; it does not detect | Tag CORAAL reference sentences for features, then count how often each engine "standardises" each one. Extends the existing edits search from a word list to a feature list | M | Martin & Tang 2020: habitual *be* and its neighbours get higher error rates. Heuser et al. 2024: style choices, not just errors, drive AAE WER |

---

## C. Learning from human ratings: ambiguity and which engine to trust

| Method | Package / paper, licence, last release | Win / 3.14 risk | Use here | Effort |
|---|---|---|---|---|
| **Label aggregation** | `crowd-kit` 1.4.2, Oct 2025, Apache-2.0: Majority Vote, Dawid-Skene, One-coin DS, GLAD, MACE, Wawa, KOS, M-MSR; text: ROVER, RASA, HRRASA | Low-medium (pandas, pyarrow, sklearn, transformers; optional torch) | Combine raters' choices per clip and weight each rater by reliability. GLAD also estimates how hard each item is: a direct "ambiguity" score. Add Sonnet and Qwen as extra raters to see where they sit | S |
| **Agreement statistics** | `krippendorff` 0.9.0, Oct 2026, GPL-3, Python 3.11-3.15 | Low | Alpha on the 0-4 severity scale (ordinal) and on meaning labels (nominal), between humans, and between humans and each judge | S |
| Pairwise ranking | `evalica` 0.4.2, Apache-2.0, Rust: Bradley-Terry, Elo, win rate, Krippendorff alpha with bootstrap | cp314 Windows wheel unverified | The blind site asks raters to compare transcripts; Bradley-Terry turns those choices into an engine ranking with confidence intervals | S |
| **Item difficulty (IRT)** | `py-irt` 0.8.3, Nov 2026, MIT, Python 3.10-3.14, pyro + torch | Medium: **it depends on torch, so a plain install may replace the CUDA build with the CPU one**. Install with `--no-deps` or let `setup.ps1` install torch first, then check `torch.cuda.is_available()` | Items = flagged spots, "test takers" = engines plus humans. Items with high difficulty and low discrimination, where even humans split, are the truly ambiguous audio | M |
| Judge validation | Bañeras-Roux et al. 2026: LLM judges agreed with humans 92-94% on HATS vs 63% for WER. Clinical study (arXiv 2511.16544): judge vs experts, Cohen's kappa 0.816 | - | Use the site's ratings to report how far each judge agrees with people. That is the evidence the judge needs | S |
| "Which engine to trust here" | scikit-learn logistic regression | Low | Predict the human verdict at a spot from features: engine agreement count, phonetic distance, CTC score, NLI label, data set, engine. Coefficients show what signals real ambiguity | S-M |
| Confidence calibration | Engine word confidences where they exist (e.g. Whisper token log-probs); `sklearn.calibration` | Low | Plot confidence against the human verdict. Probably low value: engines differ in what they expose, and agreement across engines is free | M |
| Active learning | No package needed | none | Pick clips for raters by high engine entropy, Sonnet-Qwen disagreement and an unclear CTC score. **Keep a random slice too**, so the human error rates stay unbiased | S |
| WER prediction (quality estimation) | e-WER, e-WER2, e-WER3 (Ali and Renals) | Needs training data | Not needed: there is a reference, and cross-engine agreement is a free proxy | L |
| LLM error correction | HyPoradise (NeurIPS 2023; code said to be MIT at `Hypotheses-Paradise/Hypo2Trans`, unverified) | - | Could feed an LLM all four engines' outputs and ask for one transcript. A baseline only: it can invent words, which is the failure this study measures | M |

**Notes.** Item difficulty (GLAD, IRT) and rater reliability (Dawid-Skene) answer the
question "which spots are truly ambiguous" better than raw majority vote. They need several
ratings per item, so the active-learning plan should aim for 3+ raters on the chosen clips.
Older work puts careful human-vs-human disagreement at about 4-5% of words on telephone
speech and about 10% for quick transcription; that is a sensible floor to compare engines
against.

---

## Not worth it now

- **NeMo ITN on Windows**: pynini has no Windows wheels, and conda is off-limits here. Only
  via WSL. text2num + num2words cover the number cases.
- **WhisperX**: Python < 3.14 and torch 2.8 pins. Use plain CTC scoring instead.
- **Multi-VALUE**: old pins; a separate Python 3.12 venv would be needed. Use Masis et al.'s
  detectors or a hand-written feature list.
- **e-WER and LLM error correction**: off the study's question.

## Sources

- NeMo text processing: https://pypi.org/project/nemo-text-processing/
- pynini: https://pypi.org/project/pynini/
- text2num: https://pypi.org/project/text2num/
- num2words: https://pypi.org/project/num2words/ ; word2number: https://pypi.org/project/word2number/
- Open ASR Leaderboard normaliser: https://github.com/huggingface/open_asr_leaderboard/blob/main/normalizer/normalizer.py
- Whisper normaliser source: https://github.com/openai/whisper/blob/main/whisper/normalizers/english.py
- fstalign usage and synonyms: https://github.com/revdotcom/fstalign/blob/develop/docs/Usage.md
- NIST Hub-5 GLM readme: https://catalog.ldc.upenn.edu/docs/LDC2002T43/readme.htm ; AMI GLM: https://huggingface.co/datasets/edinburghcstr/ami/blob/main/annotations/eval/glm
- NCRA CART guidelines: https://ncra.org/home/the-profession/Captioning/captioning-resources-for-providers/CART-guidelines
- Federal transcript format example: https://www.nced.uscourts.gov/pdfs/TranscriptFormatting.pdf
- Dash and interruption conventions (secondary): https://open-exam-prep.com/study-guides/rpr/ch10-punctuation-spoken/sec02-dashes-parentheticals
- Rev legal style guide: https://sites.google.com/rev.com/revlegaltranscription/punctuation-guidelines
- Heuser et al. 2024: https://arxiv.org/abs/2409.03059
- jellyfish: https://pypi.org/project/jellyfish/ ; g2p_en: https://pypi.org/project/g2p-en/ ; panphon: https://pypi.org/project/panphon/ ; abydos: https://pypi.org/project/abydos/
- SemDist (Kim et al. 2021): https://arxiv.org/abs/2104.02138
- HATS: https://arxiv.org/abs/2604.27542 ; toolkit https://github.com/thibault-roux/metric-evaluator ; HATS-en: https://arxiv.org/abs/2609.21663
- Bañeras-Roux et al. 2026, LLM evaluation of ASR: https://arxiv.org/abs/2604.21928
- Clinical LLM judge study: https://arxiv.org/abs/2511.16544
- bert-score: https://pypi.org/project/bert-score/
- NLI model: https://huggingface.co/cross-encoder/nli-deberta-v3-base
- spaCy: https://pypi.org/project/spacy/
- Szymański et al. 2023: https://aclanthology.org/2023.acl-long.98.pdf ; Earnings-21: https://arxiv.org/abs/2104.11348
- Frieske and Shi 2024: https://arxiv.org/abs/2401.01572
- Barański et al. 2025: https://arxiv.org/abs/2501.11378
- Disfluency tools: https://huggingface.co/oldriku/Clausa ; https://github.com/pariajm/joint-disfluency-detector-and-parser
- Hystoc (confusion-network confidence): https://fit.vut.cz/research/group/speech/public/publi/2024/benes_icassp2024_hystoc-End_ASR_Systems.pdf
- ROVER: https://people.csail.mit.edu/joe/sctk-1.2/doc/rover/rover.htm
- torchaudio forced alignment status: https://docs.pytorch.org/audio/stable/tutorials/ctc_forced_alignment_api_tutorial.html ; https://github.com/pytorch/audio/issues/3902
- ctc-forced-aligner: https://github.com/MahmoudAshraf97/ctc-forced-aligner
- WhisperX metadata: https://pypi.org/project/whisperx/
- Masis et al. 2022: https://arxiv.org/abs/2209.07611
- Tang 2024 habitual *be*: https://aclanthology.org/2024.lrec-main.909.pdf
- Martin and Tang 2020: https://slam.phil.uni-duesseldorf.de/papers/2020/MartinTang_2020_HabitualBe_Interspeech.pdf
- Multi-VALUE: https://pypi.org/project/value-nlp/ ; https://arxiv.org/abs/2212.08011
- crowd-kit: https://github.com/Toloka/crowd-kit ; https://pypi.org/project/crowd-kit/
- krippendorff: https://pypi.org/project/krippendorff/
- evalica: https://pypi.org/project/evalica/
- py-irt: https://pypi.org/project/py-irt/
- e-WER2: https://arxiv.org/abs/2008.03403 ; e-WER3: https://arxiv.org/abs/2304.00649
- HyPoradise: https://arxiv.org/abs/2309.15701
- Human transcriber disagreement: https://arxiv.org/abs/1708.08615 ; https://ttmt001.github.io/pdfs/3134_Paper.pdf
