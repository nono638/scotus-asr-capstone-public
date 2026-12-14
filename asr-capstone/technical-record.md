# Technical record of the ASR capstone

**Is machine transcription ready to replace a certified verbatim record?**
A master's capstone in data science (CUNY SPS, DATA 698, Fall 2026).

**This is a public snapshot, dated 13 December 2026.** It was compiled on 9 December 2026 from the
committed files in the project's repository and has been updated since; the update log below lists
each change. It was read against the repository's files again on 13 December 2026. Later work may have replaced
figures given here; the repository's `findings/` folders are the current source.

**AI use.** This record was compiled by Claude (Anthropic's AI model, through Claude Code) from the
repository's committed files under the author's direction, and updated the same way. The author is
responsible for the content.

**Last updated: 14 December 2026.**

Update log (add a row, and change the date above, whenever this record is edited):

| Date | What changed |
|---|---|
| 9 Dec 2026 | First compiled from the repository's committed files. |
| 10 Dec 2026 | Audio-condition run finished; master tables and the all-conditions model (5.12, 6.9). |
| 10 Dec 2026 | Nine follow-up analyses (6.10); audio headlines added to the one-page summary (2). |
| 10 Dec 2026 | Notebook `notebooks/audio-conditions.ipynb`; first listening answers on overlap errors (6.9); this update log. |
| 10 Dec 2026 | Severity: a second draw judged, about 1,000 sentences per engine and data set; both draws together (6.4). |
| 10 Dec 2026 | Hypothesis 15: the audio-condition findings tested on two held-out terms; all twelve predictions confirmed (6.11). |
| 11 Dec 2026 | Code review of the unpushed work, fifteen findings fixed: Silero's per-second values re-timed and the audio results run again (low SNR 1.62x, was 1.65x; hypothesis 15 still twelve of twelve; the insertions paragraph corrected) (6.12). |
| 11 Dec 2026 | The overnight audit's corrections to this record (`findings/overnight-audit/record-corrections.md`) put into the text, each marked "[Corrected 11 Dec 2026, overnight audit, part ...]"; where later work overtook a correction (the "hm" rule, fillers, the audio figures, the severity model's excess) the later figure is used and the marker says so (Sections 1 to 6, 8 to 10). |
| 11 Dec 2026 | The second overnight job, parts A to E: the gap between data sets with measured audio quality held equal (6.13), 300 random cards (6.14), the scoring rules switched off one at a time (6.15), an NCRA-style rule beside the benchmark rule (6.16), the one human rater's serious share weighted back (6.17). Part F (other raters on the site) was run the same day: two raters, too few clips in common for an agreement figure (6.17). |
| 11 Dec 2026 | Follow-up checks to the two overnight jobs: serious errors per hour of audio by engine, and the Earnings-22 gap against each of its two references (6.18). |
| 11 Dec 2026 | Brought up to these: the one-page summary (2), hypothesis 15 and "planned or found after looking" (3), limitations (8), critiques 13 to 15 (9), conflicts (10), Appendix A (three new folders) and Appendix B. |
| 11 Dec 2026 | The site's severity page moved to both draws (15,893 sentences) for the Sonnet judge; the Qwen judge's rows stay the first draw (6.4). |
| 11 Dec 2026 | Site, in the preview only: the presentation charts redrawn in the page (`tools/site_charts.py`, `web/widget/figure.js`); two finding pages (hypothesis 10's disagreement flag; the 95% bar under two rules); a new headline. No result changed. |
| 12 Dec 2026 | Site: three fixes to findings' wording (the human-transcript shares like for like; the author's ratings on the severity page; the home page's hourly figure from the random sample); the charts drawn from data (`tools/site_plots.py`, `web/widget/plot.js`); a new headline. No result changed. |
| 12 Dec 2026 | Site: the headline reworded to say what the data shows ("An accuracy score depends on how errors are counted, and it does not say which errors matter."); every chart on the charts page looked at and six drawing faults and six sub-titles corrected. No result changed. |
| 12 Dec 2026 | Blind listening sample split by who made the reference transcript: court reporters (the Supreme Court's record) against the others (CORAAL, EdAcc, Earnings-22) (4.4, 6.7, 8.1; `findings/whose-error/tally-by-reference-maker.csv`). "The record" now means only the Supreme Court's transcript where this finding is described; the earlier wording gave all four data sets' 34 as the record's. The answers are unchanged. |
| 13 Dec 2026 | Hypothesis 16: the combining model with and without 28 audio measurements, tested once on OT2016 and OT2018 together; no gain shown (3.864 against 3.866 errors per 100 words, p = 0.70) (2, 3.3, 5, 6.5, 6.19, Appendix A; `findings/combine-audio/`). |
| 13 Dec 2026 | A read-through of both copies against the repository's files (five reading agents; every figure they wanted changed was recomputed before it was changed). **Brought up to date:** the site's present state (7 and 8.5: the headline, whose final wording gained the word "transcription" at 19:16 on 12 Dec; the home page; ten finding pages; the audio and charts pages; the data page and the per-second table as a download); hypothesis 16 in Sections 2, 3.1, 4.1, 8.5 and 9; the Qwen judge's answer counts after the 11 Dec re-ask (5.6, 6.6); the severity profile retrained on 12 Dec (5.9; `findings/severity-profile-all/`). **Corrected:** total hours 626.5, not 626.6 (2, 4.1); the OT2017 seven-engine figures in 3.2; the accuracy-bar counts after Nemotron's repair (6.1); which tools changed between hypothesis 15's two runs, and how fast and slow speech are defined (6.11); a check in 6.17 stated the wrong way round; smaller points in 3.1, 4.2, 4.3, 5.5, 5.11, 5.12, 6.2, 6.4, 6.9, 6.16 and 10. **Added:** Section 4.5, every model, algorithm and outside asset by name with what it was used for, and how each kind of figure is computed; 23 files to Appendix A; places to Appendix B. Changes in the text are marked "13 Dec 2026". No result was rerun and no result changed. |
| 14 Dec 2026 | Site: seven points raised by a check of the built pages against this record, each checked against the files before anything was changed (7.6). **Corrected:** CORAAL's rate line no longer says Nemotron "leads only because" of the "hm" rule; it now gives the rate with the rule off from `findings/overnight-2/C-wer-switches.csv` (12.8%, still lowest, 0.08 of a point ahead of Qwen3), and the best-engine finding's paragraph on the rule is computed from the same file (6.15). The severity page gives the two judges' agreement on all 3,008 sentences both rated (same level 67%, within one 97%; `tools/severity_page.py`), not "about three sentences in four", the check half's figure (6.6). The pages no longer say the Qwen judge "is still reading the cases": it has read 47,611 of full-v1's 55,958 and is not running (5.6). **Reworded:** who did what on the AI, severity and audio pages, to match the paper's AI-use statement; overlap error rates as words that "differ from the human transcript", not words the engines got "wrong" (6.9), on the audio page and in three chart titles. **Added:** under "Negation errors", how many of the judge's reversals the negation rule found (Supreme Court 315 of 386, CORAAL 1,288 of 1,322, EdAcc 204 of 214; new statistic `opposite-by-negation`); in the home page's hover box, the figure by level 3 or 4 alone (7.5 an hour) beside the site's rule (5.0). **Not changed:** the table column "Negations lost or added, per hour", which is the negation rule's own count and not the judge's labels, and the section title "Negation errors". No result was rerun and no result changed. |
| 14 Dec 2026 | Site: the card section "Negation errors" is now "Reversals of meaning" (7.6). The 36 long charts and 36 slide charts were drawn again from the same files, with overlap error rates worded as words that differ from the record; `tools/build_slides.py` writes the presentation, `final-paper/presentation.pptx`. No result changed. |

---

## 0. How to read this record

**What it is.** A single, self-contained account of what the project asked, what data and engines it used,
how every step was done (with the script that does it), what came out (with the file that holds each
number), what the public website shows, and where the work is weak. It is written for a reader who has
not seen the repository, and as a reference for the final paper.

**Where the numbers come from.** Every number carries its source in brackets, e.g.
`(findings/severity/README.md)`. Paths are relative to `asr-capstone/`. Where a figure was computed for
this record (row counts, sums, cross-tabulations), the source is the CSV it was computed from and the
figure is marked *computed here*. Computations were read-only, with pandas in the project's `.venv`.
Committed `findings/` files are preferred over any other text. Where two files disagree, both are given and the newer is named (Section 10 collects them).

**How claims are marked.**

| Mark | Meaning |
|---|---|
| **[Tested]** | A pre-registered test (plan committed in `hypothesis-tests.md` before counting) with a p-value, or a measured quantity with a stated interval. |
| **[Estimate]** | A planned estimate or description: a number with a range, but no test decides anything. |
| **[Post hoc]** | Looked at after the results were seen; a description or explanation, not a test. |
| **[Untested]** | A claim, guess or explanation that no analysis in the repository checks. |
| **[Text only]** | A judgement by a language model (or a person) from text, with no listening. |

**What was not opened, by rule.** The author's own ratings (the individual rating files and columns, and
the raw listening and screening answers) were not opened for this record; only the agreement statistics
already computed in `findings/` are reported. `findings/context-judge/answers.csv` was not opened.
Judges' answers are reported as totals and distributions only. No GPU work, network call, paid API call,
rebuild or deploy was done for this record, and the audio-condition run's outputs were not touched.

---

## 1. Acronyms and terms

| Term | Meaning |
|---|---|
| **ASR** | Automatic speech recognition: software that turns speech audio into text. Also called an "engine" here. |
| **WER** | Word error rate: (substituted + deleted + inserted words) / words in the reference, as a percentage. "Pooled" WER sums errors and words over recordings; "mean" WER averages per-recording rates. |
| **CER** | Character error rate: the same, counted in characters. |
| **S / D / I** | Substitution, deletion (a reference word the engine left out), insertion (an engine word with no reference word). |
| **Reference / record** | The human transcript the engine is scored against. For the Supreme Court it is the official transcript ("the record"). |
| **Benchmark rule** | WER after OpenAI's Whisper English text normaliser (lower case, no punctuation, contractions and spellings standardised, "um"/"uh" removed), followed by the project's own rules (5.2), including treating every spelling of "hm" as a filler. Leaderboards use OpenAI's normaliser without these. [Corrected 11 Dec 2026, overnight audit, part 08; was "How leaderboards score."] Also `wer_standard`. |
| **NCRA-style rule** | The project's own scoring rule built from the NCRA's grading guide "What is an Error?" (`pipeline/scotus_asr/scoring/ncra.py`). It compares words only and is not an NCRA program (6.16). |
| **Weighted back** | Each rated or judged sentence counts for all the error sentences it was drawn to stand for (one over its chance of being drawn). |
| **Verbatim rule** | WER with punctuation and capitals kept and every spoken word counted: the transcript scored as a record. |
| **VAD** | Voice activity detection: a model that marks where speech is (here Silero VAD). |
| **SNR** | Signal-to-noise ratio, in decibels (dB). |
| **C50** | Clarity index: early-to-late reflected sound energy, in dB; low C50 means an echoing (reverberant) room. |
| **DNSMOS** | Deep Noise Suppression Mean Opinion Score: Microsoft's model that predicts a 1-5 listener quality rating (SIG speech, BAK background, OVRL overall; P.808 a variant). |
| **SQUIM** | TorchAudio's Speech Quality and Intelligibility Measures: model estimates of STOI, PESQ and SI-SDR without a clean reference. |
| **STOI / PESQ / SI-SDR** | Short-time objective intelligibility (0-1); perceptual evaluation of speech quality; scale-invariant signal-to-distortion ratio (dB). |
| **MOS** | Mean opinion score, a 1-5 listener rating. |
| **LUFS** | Loudness units relative to full scale (EBU R128 / ITU BS.1770 loudness). |
| **PANNs** | Pretrained Audio Neural Networks (Cnn14): sound-event tagger over AudioSet's 527 classes. |
| **F0** | Fundamental frequency (voice pitch). |
| **NLI** | Natural language inference: a model that says whether one sentence entails or contradicts another. |
| **LLM** | Large language model. **Judge**: an LLM asked to label an error from text. |
| **AAE** | African American English (the dialect in CORAAL). |
| **CORAAL** | Corpus of Regional African American Language. |
| **EdAcc** | Edinburgh International Accents of English Corpus. |
| **OT** | October Term of the U.S. Supreme Court (OT2017 = arguments from October 2017 to mid-2018). |
| **NCRA, RPR, RMR** | National Court Reporters Association; Registered Professional / Merit Reporter certifications. |
| **FTR** | For The Record, a court audio and transcription vendor. **FJC**: Federal Judicial Center. |
| **TDT** | Token-and-duration transducer (Parakeet's decoder design). |
| **AUC** | Area under the ROC curve: how well a score separates two groups (0.5 = coin toss, 1 = perfect). |
| **QWK / kappa** | Cohen's kappa with quadratic weights: chance-corrected agreement for ordered levels. |
| **Holm** | Holm-Bonferroni step-down correction for several tests. |
| **CI / range** | 95% interval. In this project usually from resampling whole recordings (cluster bootstrap). |
| **Sign-flip test** | Paired permutation test: per recording differences are given random signs 10,000 times. |
| **Jeffreys interval** | A Bayesian interval for a proportion using a Beta(0.5, 0.5) prior; good for small counts. |
| **Explore / confirm halves** | Every recording assigned at random (seed 1201) to a half; methods are settled on explore, tests run once on confirm (`findings/human-value/halves.csv`). |
| **Spot / case** | One place where an engine's text and the reference differ, found by a search; a "case" is a spot in the judge's list (`findings/judge/full-v1.csv`). |
| **Sentence pair** | One reference sentence and the same stretch as one engine wrote it (the severity unit). |
| **Serious** | Severity level 3 or 4 on the 0-4 scale. **The site's rule**: Sonnet says "changed" or "opposite" *and* level 3 or 4. |
| **Reversal / opposite** | The judge's label "the meaning is reversed (yes/no, can/can't, is/isn't, more/less)". |
| **Card** | One error example on the website, with an audio clip and both texts. |
| **RunPod** | A rented-GPU cloud service, used for Nemotron. |

---
## 2. The project on one page

**The question.** Is machine transcription ready to replace a certified verbatim record? Open ASR
engines were run over audio that comes with a human transcript, the output was compared with the
transcript, and the differences were counted, sorted by kind and weighed by how much they matter
(`README.md`, `project-overview.md`). The author is a court reporter of fifteen years, which is both the
project's expertise and its main conflict of interest (`heilmeier-summary.md`).

**The data.** 730 recordings, about **626.5 hours**, **6.2 million reference words**: 258 Supreme Court
oral arguments (OT2010, OT2017, OT2021, OT2025; 310.1 h), 271 CORAAL sociolinguistic interviews (160.9 h),
125 Earnings-22 earnings calls (119.9 h) and 76 EdAcc video calls (35.6 h), plus two held-out Supreme Court
terms (OT2016, OT2018) used once each as fresh test sets (computed here from `findings/recordings.csv`).

**The engines.** Four main engines on everything: Qwen3-ASR 1.7B, Whisper large-v3, Parakeet TDT 0.6B v3,
Nemotron 3.5 Transcribe (run on rented GPUs). Canary-1b-v2 and Granite Speech 4.1 2B also on EdAcc; seven
engines (adding Voxtral Mini 3B and Granite Plus) on the 61 arguments of OT2017, the project's first stage.

**The steps.** Transcribe (`pipeline/`); score three ways (benchmark, lower-case, verbatim) after a
documented two-pass normalisation; line every engine up word by word (`tools/lineup.py`); search for five
kinds of failure with Python rules; have two AI judges (Claude Sonnet 5.5 and a local Qwen 3.8 27B) label
the 39,369 live cases from text; draw a random sample of 3,008 error sentences (+100 controls) for a
severity profile on a 0-4 scale; check the judges against one human expert's 96 ratings; run fourteen
pre-registered hypotheses (and a fifteenth, on the audio conditions, on 10 Dec, and a sixteenth, on combining engines with audio measurements, on 13 Dec); audit our own pipeline; publish a website with audio cards; and (from 9 Dec)
label the audio's conditions second by second and relate them to the errors in one model (10 Dec).

**Headline results** (details and sources in Sections 3 and 6):

| Result | Figure | Status |
|---|---|---|
| Best benchmark WER on the Supreme Court | Qwen3 4.12% (others 4.87-5.52%) | Measured |
| WER off the Supreme Court | 10.5-17.3% (best per data set: Nemotron 10.48 Earnings-22, 12.16 CORAAL; Qwen3 10.85 EdAcc) | Measured |
| Scored as a record (verbatim) | Supreme Court about 14-18% per engine; no transcript of 2,616 reaches 95% accuracy, 4 reach 90% | Measured |
| Searched-for cases that change nothing a reader cares about | about 36% (Sonnet "same" or "reworded") | [Text only] |
| Error sentences that are serious (level 3-4) | 2.0% (1.4-2.6) by Sonnet; the author rates 24 of 96 serious vs Sonnet's 7 (weighted back to all error sentences: 14.8%, 6.6-24.9, against Sonnet's 1.5% on the same 96; 6.17) | [Estimate] |
| Serious errors per engine-hour, random sample, site's rule | about 6 (4.2-8.1); by levels 3-4, the definition the paper uses, 7.9 (5.7-10.3); both draws 7.5 and 5.0 [Corrected 11 Dec 2026, overnight audit, part 11]; the searches find about a fifth | [Estimate] |
| Can engines be ranked by serious errors? | No in the first draw (0 of 24 pairs separate); in both draws together (15,893 sentences, Sonnet only, 10 Dec) 4 of 24 separate, about 1 expected by chance, not predicted (6.4, 6.18) [Corrected 11 Dec 2026, overnight audit, part 11; was "No: 0 of 24 pairs separate"] | [Estimate] |
| Supreme Court reversals ("opposite") | Parakeet 126 vs 81-92 for the others; 1.37-1.56x, Holm p 0.004-0.03 (recounted from the 8 Dec answers; `small-sample-stats.txt` predates them and has 125 / 91) [Corrected 11 Dec 2026, overnight audit, part 04-05; was "125-126 ... 1.37-1.54x, Holm p 0.006-0.032"] | [Post hoc test] |
| Human vs engine hypotheses (H1-H6) | 1 of 6 supported (H4, Supreme Court only; reverses on two replications) | [Tested] |
| Combining engines (H8) | 6.7% fewer errors than the best engine; 7.1% on a fresh term | [Tested] |
| Does seeing the audio help a model combine engines? (H16, 6.19) | No: 3.864 errors per 100 words without the audio measurements, 3.866 with them, on 135 held-out arguments (0.32% more to 0.20% fewer; bar 2%) | [Tested] |
| Judge agreement | Sonnet vs Qwen kappa about 0.78-0.81; human vs Sonnet 0.50, vs Qwen 0.56 | [Tested measurement] |
| Overlapping speech, other audio conditions held fixed (6.9) | Supreme Court 39% errors in overlap against 3.9% with one speaker (10x raw; 8.1x with the other labelled conditions held fixed; 6.5x to 9.3x by engine; 7.2x on two held-out terms) [Corrected 11 Dec 2026, overnight audit, part 01; figures are the corrected run's; was "32% errors vs 3.9% with one speaker (8x)", where 32% is the model's adjusted rate, not a measured one]; CORAAL 2.6x, EdAcc 3.0x; a speaker change alone 1.5-4x | [Post hoc] |
| Noise, other conditions held fixed (6.9) | 1.2-2.0x at low SNR (an average: on the Supreme Court 4.5x with one speaker and 1.1x inside overlap) [Corrected 11 Dec 2026, overnight audit, part 01; corrected run's figures]; fast speech no effect | [Post hoc] |
| Clean audio (6.10) | 74-91% of words; best engine still 3.05% errors on clean Supreme Court speech, 9-10% elsewhere | [Post hoc] |
| Are serious errors in bad audio? (6.10) | No: about 2% of error sentences are serious in clean audio and in overlap alike; 55% of serious errors are in clean audio | [Post hoc], [Text only] |
| Accent (6.9, 6.10) | Earnings-22 Asian-region calls 2.1x English-region, 1.3-1.7x without the five calls whose references are broken (four Korean-interpretation calls and 4453076) [Corrected 11 Dec 2026, overnight audit, part 08]; EdAcc East and Southeast Asian first languages 1.42x (1.13-1.77); no other group reliably higher (Arabic and Hebrew, 3 speakers, lower: 0.77, 0.62-0.95); six groups, no correction [Corrected 11 Dec 2026, overnight audit, part 08; was "other groups not distinguishable"] | [Post hoc] |
| The gap between data sets with measured audio quality held equal (6.13) | Raw, CORAAL, Earnings-22 and EdAcc have 2.7, 2.2 and 2.5 times the Supreme Court's error rate; with the quality measures and turn-taking held equal 1.67 (1.57-1.78), 1.97 (1.81-2.15) and 1.69 (1.57-1.82); no gap below about 15 dB of SNR | [Post hoc] |
| The scoring rule: benchmark against an NCRA-style rule (6.15, 6.16) | Every engine 0.6-2.0 points worse under the NCRA-style rule; the best engine on each data set unchanged; the order behind it changes; Qwen3 at 5% error or less on 77.5% of Supreme Court arguments (benchmark rule) and 50.4% (NCRA-style rule) | [Post hoc] |
| The one human rater against the judges, weighted back (6.17) | The author 14.8% serious (6.6-24.9); Sonnet 1.5% (0.4-3.2) and Qwen 1.8% (0.6-3.5) on the same 96 sentences | [Post hoc]; one rater, who is the author |

## 3. Research questions and hypotheses, with verdicts

### 3.1 How the hypotheses were guarded

The project's later work (from 26 November 2026) was run as pre-registered tests. The rules, from
`hypothesis-tests.md` and `README.md`:

- **A plan is committed before anything is counted** (`hypothesis-tests.md`; formulas in
  `hypothesis-math.md`). Changes made after seeing a result are written in as dated "corrections" and
  called that.
- **Explore / confirm halves.** Every recording was put at random (seed 1201, within each part of each
  data set) into an explore half (369 recordings: Supreme Court 130, CORAAL 137, EdAcc 38, Earnings-22
  64) or a confirm half (361: 128, 134, 38, 61) (`hypothesis-tests.md`, "What the explore half settled";
  `findings/human-value/halves.csv`, 730 rows). Code, cut-offs and judge prompts were settled on explore;
  the test ran once on confirm.
- **Fresh terms.** October Terms 2016 (64 arguments) and 2018 (71 arguments) were kept out of the main
  line-up. October Term 2018 was transcribed after the trust table was committed and was the fresh test for
  H8, H9 and H9b. October Term 2016 was the one test for H14; it had been transcribed on 24-27 Nov and used
  once before (26 Nov, the firm-or-date question), so it was fresh for that question, not untouched. Both
  were used again for hypothesis 15 (10 Dec) and, together, for hypothesis 16 (13 Dec) (`hypothesis-tests.md`). [Corrected 11 Dec 2026, overnight audit, part 02-03; was "used once each as untouched test sets"]
- **The Supreme Court is the main test**; CORAAL, EdAcc and Earnings-22 are replications with Holm's
  correction across them. Tests are one-sided because each hypothesis predicts a direction.
- **Who proposed what** is recorded: e.g. hypotheses 4-7 were proposed by Claude and chosen by the author
  on 1 Dec 2026, before any was computed; hypotheses 8-13 likewise on 2 Dec, with a second Claude agent
  reviewing the design (`hypothesis-tests.md`).

**Planned, or found after looking.** [Added 11 Dec 2026, from the overnight audit.] Not every result in
this record was planned before it was counted. These were found after looking: the reversal comparison
between engines (6.3), the level-by-level severity breakdown (6.4), the legal-term model (hypothesis 11 was
withdrawn as a prediction), the reporting-firm difference (4.4), the "winner flips" count (6.1), the 4 of
24 engine pairs that separate in the larger severity sample (6.4), everything in 6.9 and 6.10, and
everything in 6.13 to 6.18. Hypothesis 15 (6.11) was planned and committed first; it was run a second
time on 11 December because its inputs had been repaired (6.12). Hypothesis 16 (6.19) was also planned and committed first; its same-kind check, added after the result, is marked post hoc. [Added 13 Dec 2026]

A caution that applies to most of the "human versus engine" tests: **the record's errors are not
observed directly.** A "record error" is a spot where most engines agree against the record (hypotheses 2, 5, 6 and 7); some of
those are the engines' shared mistakes. Hypothesis 4 is different: any one engine disagreeing makes a spot,
and a language model decides who was wrong. [Corrected 11 Dec 2026, overnight audit, part 02-03] Listening found the reference transcript right in 7 and wrong in 34 of the 66
record-strata spots heard, over all four data sets (11 of the 34 are the Supreme Court's record; `findings/whose-error/README.md`, `tally-by-reference-maker.csv`). [Corrected 13 Dec 2026; was "34 of the 64 ... it settled", an earlier count that `hypothesis-tests.md` still prints] This bias works against finding
that people do better, and the plans say so.

### 3.2 The six research questions of the proposal

From `project-overview.md`, "The research questions". Answers are summarised from the sections cited.

| # | Question | Answer in brief | Status | Where |
|---|---|---|---|---|
| RQ1 | How accurate are current ASR systems on Supreme Court argument, against the official transcript? | Benchmark-rule pooled WER over 258 arguments (310 h): Qwen3 4.12%, Nemotron 4.87%, Parakeet 5.47%, Whisper 5.52% (computed here from `findings/recordings.csv`). On OT2017 with seven engines, Qwen3 4.69% to Granite 8.30% (mean of per-case rates; `findings/final-seven-model-results.csv`, column `wer_standard`; the table is in 6.1). [Corrected 13 Dec 2026; was "4.90% ... 8.38%", the September figures in `findings/README.md`, which the cited file no longer holds] | **Answered** [Tested measurement] | 6.1 |
| RQ2 | How much of that accuracy survives when the output is scored as a record (punctuation, capitals, disfluencies)? | Little. Scored as written, no engine reaches 95% accuracy on any Supreme Court argument and only four transcripts of 2,616 reach 90%; the typical argument is 82-86% accurate (`hypothesis-tests.md`, "The two descriptions"; `findings/accuracy-bars/`). Qwen3 is 4.9% on the benchmark rule and 15.9% on the verbatim rule on OT2017 (`vendor-claims.md`, which quotes the September figures; `findings/final-seven-model-results.csv` now gives 4.7% and 15.0%) [note added 13 Dec 2026]. Under a words-only rule built from the NCRA's grading guide, Qwen3 is at 5% error or less on 50.4% of the 258 arguments, against 77.5% under the benchmark rule (6.16; added 11 Dec). | **Answered** [Estimate] | 6.1 |
| RQ3 | What kinds of error? Do engines omit speech silently, and substitute plausible wrong names? | Yes to both, with large caveats about our own pipeline's share of the omissions. Five rule-based searches found meaning changes, invented words, dialect edits, skips and breakdowns; a judge labels about 2,549 live cases "opposite" (computed here). Repeated wrong names: 52% of Qwen3's wrong names repeat 3+ times in an argument (H12). Many skips were our own pipeline's doing (Section 5.5). | **Answered, with caveats** | 6.2-6.4 |
| RQ4 | Do several models together hear better than one? | Yes, a little, measured as agreement with the record: a frozen trust table, learned from the record on the explore half, was 6.7% closer to the record than the best engine on the confirm half and 7.1% on OT2018 (H8). Not checked by ear; the record is itself wrong at many of the places where engines agree against it (H7). [Corrected 11 Dec 2026, overnight audit, part 02-03; was "a frozen trust table beat the best engine by 6.7% fewer errors"] About four in ten of the best engine's errors sit where no other engine disagrees (H10). | **Supported** [Tested], against the record only [Corrected 11 Dec 2026, overnight audit, part 02-03; was "**Confirmed** [Tested]"] | 3.3, 6.5 |
| RQ5 | Where is the human floor (two independent professional transcripts of the same audio)? | Not measured on court audio. A proxy exists for Earnings-22 (two human references of the same calls; Section 6.1). No second court transcript was obtained. | **Unanswered** | 8 |
| RQ6 | Do the findings hold off the Supreme Court? | Error rates roughly double to triple (EdAcc 10.9-17.3%, CORAAL 12.2-16.3%, Earnings-22 10.5-12.2%, pooled, computed here). With measured audio quality and turn-taking held equal the other three data sets are still 1.7 to 2.0 times the Supreme Court's rate (6.13, post hoc; added 11 Dec). Several Supreme Court results do not replicate: H4 reverses on CORAAL and Earnings-22; H6 holds only on EdAcc; H9 fails on the Supreme Court but holds on all three others. | **Partly** | 3.3, 6.1 |

### 3.3 The hypotheses, one by one

Plans and results are in `hypothesis-tests.md` (results also in each `findings/<folder>/README.md`).
"Verdict" is the project's own word where it gives one.

| # | Claim (one sentence) | Main test and numbers (Supreme Court unless said) | Verdict |
|---|---|---|---|
| **H1** | The record adds or drops a meaning-changing negation less often than an engine. | Average engine's real negation errors / record's: **0.96** [0.50, 1.83], one-sided p = 0.55 (bootstrap 0.56); unclear answers dropped 0.89 [0.52, 1.52], p = 0.66. Each engine 0.82-1.10, Holm p = 1.00. Based on 18 record-stratum and 11 engine-stratum spots heard. Detectable only if engines had about 1.4-1.5x the record's rate (`findings/negation-errors/README.md`). | **Not supported** [Tested; low power] |
| **H2** | Human errors are mostly slips (non-words, one-letter errors); engine errors are fluent, likely words. | On the Supreme Court a *smaller share* of the record's presumed one-word errors (its lone disagreements) are slip-like than of the engines', and its lone words are *more* often the likely word; the direction was seen after the test failed. After the 30 Nov correction (steno one-key errors no longer counted as slips): slips as a share of each side's spots (926 of 19,744 record spots; 3,320 of 53,798 engine spots), SC 4.7% vs 6.2% (Holm p 1.00 for the predicted direction; difference -1.5 points [-2.0, -0.9]). By engine: Parakeet 8.8%, Qwen3 5.7%, Nemotron 4.8%, Whisper 4.0%; without Parakeet the engines are 4.8%, a tie with the record. This is a share of presumed errors by a spelling rule, not an error rate. [Corrected 11 Dec 2026, overnight audit, parts 02-03 and 11; was "the record has *fewer* slips than the engines"] Slip share record vs engines on the others: CORAAL 4.8% vs 3.5% (0.0004), EdAcc 5.1% vs 4.4% (0.07), Earnings-22 5.3% vs 7.7% (1.00) (`findings/error-kinds/README.md`). | **Not supported** on SC; partly on typed data sets (likely-word on all three, slips on CORAAL) |
| **H2b** | Engines with stronger language models make more fluent wrong words; Parakeet (weak LM) more slips. | LLM-based engines' wrong word is the more likely one more often than Parakeet's: 42.0% vs 33.2%, +8.8 points [+7.3, +10.3], Holm p = 0.0004. Parakeet's slips 8.8% vs 5.3% (+3.5 [+2.8, +4.2], Holm p 0.0004) after correction. Holds on all four data sets. But LLM-based vs encoder-decoders: tie on SC (+0.7, p = 0.32), reversed elsewhere. Mix of kinds differs between engines everywhere, Cramér's V 0.13-0.18 (`findings/error-kinds-by-engine/README.md`). | **Half supported**: "Parakeet against the rest", not "design" |
| **H3** | Machines hide their errors better than people (a reader cannot spot them). | Pilot on presumed errors: the opposite (p = 1.00), but invalid because many "record errors" were the record being right. On 49 listening-confirmed spots: engine errors hidden 10 of 14 (71%), record 19 of 35 (54%), Fisher one-sided p = 0.22; without steno strata 0.71 (`findings/concealment/README.md`). | **Not supported**; predicted direction, not significant [Pilot] |
| **H4** | Where two words sound alike, the record picks the right one more often than an engine. | Wrong picks per 100,000 words: record **4.8**, average engine **11.6**, ratio 2.4 [1.9, 3.1], p = 0.0001, Holm (3 tests) 0.0003. Judge passed its controls (175 of 183 decided, 95.6%). Holds counting each pair once per recording (3.9 vs 7.5) and without "counsel/council" (4.8 vs 8.9). Who was wrong at each spot is the Qwen 3.8 judge's reading of the text ("wrong pick" is the word a text-only judge turned down); nobody listened or checked its answers. Rates are pooled over the 128 confirm-half arguments; 11.6 is the mean of four engines' rates (Nemotron 6.9, Qwen3 8.9, Whisper 9.1, Parakeet 21.4; 8.3 without Parakeet). About 30 of the record's 79 wrong picks are accepted spelling variants the judge should have called the same word; without variant pairs 3.1 vs 10.1 (audit, hand list). The name filter tested only the record's word, because engine words carry a leading space; with it applied to both, 4.7 vs 9.1. [Corrected 11 Dec 2026, overnight audit, parts 02-03 and 11] **Replications go the other way:** CORAAL 16.4 vs 10.6 (11.7 vs 8.7 without spelling variants, 80 of its spots being 'til' / 'till') [Corrected 11 Dec 2026, overnight audit, part 02-03], Earnings-22 15.4 vs 9.4; EdAcc a tie (`findings/human-value/README.md`). | **Supported on SC only** [Tested]; a finding about the Court's reporters on legal speech |
| **H5** | Engine errors come in longer runs (3+ words) than the record's. | Long runs per 100,000 words: record 16.0, average engine 12.6; difference -3.8 [-6.6, -1.1], p = 0.998. Same direction, stronger, on the other three. With left-out runs counted SC flips (19.1 vs 29.4, p 0.0001), driven by Whisper's skips (52 per 100,000). | **Not supported; the other way** |
| **H6** | The record's accuracy varies less between speakers than an engine's. | Spread: record 0.52, average engine 0.40; difference -0.12 [-0.19, -0.06], p = 1.00. EdAcc goes the predicted way (0.27 vs 0.35, p 0.001, Holm 0.003); CORAAL tie; Earnings-22 leans the other way. | **Not supported on SC; supported on EdAcc** |
| **H7** | Engines make the same errors (estimate). | Where one engine differs from the record, another differs at the same word 70-88% of the time (14% by chance), writes exactly the same 49-63%, all four 16-22%. On 400 confirm-half spots where the record stands alone on one word, the Qwen judge called 54% the record's error (corrected for its own mistakes 53% [20%, 72%]); it agreed with the author's ear on 40 of 49 settled spots. | [Estimate]; wide |
| **H8** | A small trust table that picks whose word to take beats the best single engine (Qwen3). | Errors per 100 words: Qwen3 **4.18**, combined **3.90**; 6.7% fewer [6.1%, 7.2%], p = 0.0001, Holm 0.0002; better in all 128 confirm arguments; above the 5% minimum gain set beforehand. Replications: CORAAL 8.4% fewer, Earnings-22 9.7%, EdAcc 2.7% (below 5%); each p 0.0001. **Fresh OT2018:** 4.07 to 3.78, 7.1% fewer, p 0.0001, all 71 better. **OT2016** (a description, not a test): 5.0% fewer, all 64 better. Ceiling (best possible from these four): 36% fewer (`findings/combine/README.md`). | **Supported** on the confirm half and on OT2018 [Tested]; held on OT2016 |
| **H9** | How much other engines dispute the best engine predicts which hearings go badly. | Line's error vs the average's: 0.86 vs 0.83 points, p = 0.58 (confirm); OT2018 0.76 vs 0.64, p = 0.85. Rank correlation 0.63 and 0.51. Replications go the predicted way (CORAAL 1.48 vs 4.28, EdAcc 1.13 vs 3.07, Earnings-22 3.60 vs 6.55; Holm 0.0003-0.003). Failure explained post hoc by holes in Nemotron's transcript counting as disputes. On the confirm half the three arguments concerned (20-1143, 21-439, 10-76) had holes left by the project's own 16 Nov splice, repaired on 8 Dec. On the repaired line-ups the same frozen line is off by 0.56 against the average's 0.83 (p 0.0001, rank correlation 0.78): a recount after the fact, not the planned test (`findings/overnight-audit/03-combine-today-summary.csv`). October Term 2018's Nemotron run was never repaired and was not rechecked. [Corrected 11 Dec 2026, overnight audit, part 02-03; was "Failure explained post hoc by Nemotron breakdowns counting as disputes."] | **Not supported on SC as tested** (twice); holds on the confirm half once Nemotron's holes are repaired (a recount); supported on the three others [Corrected 11 Dec 2026, overnight audit, part 02-03] |
| **H9b** | Same, counting only slots at least two engines dispute (added after H9 failed, tested once on OT2018). | Line 0.38 vs average 0.64; difference 0.26 [0.14, 0.37], p = 0.0002; rank correlation 0.71; 7 of the 8 worst arguments in the most-disputed fifth. One test, on a term whose error rates span only 2.6-6.2%. The comparison line (H9 as planned) was run on an unrepaired Nemotron transcript for this term. [Corrected 11 Dec 2026, overnight audit, part 02-03] | **Supported** on its one test |
| **H10** | Disagreement as a proofreading flag (estimate). | Flag A (any engine differs) marks 6.5% of Qwen3's words and holds 59.5% of its errors (8.2 places per 100 words when flagged gaps are counted as work too; on OT2018, 6.6% and 59.3%) [Corrected 11 Dec 2026, overnight audit, part 04-05]; flag B (two or more) 2.4% and 37.3%. About four in ten of the best engine's errors are where no other engine disagrees. | [Estimate] |
| **H11** | Hard spots (names, legal terms, speaker changes, dashes) hold on other terms. | **Withdrawn**: the result already existed (October by-term fits). Update with four engines: legal term odds ratio 10.0 (7.9-12.6; in plain rates 16.5% against 3.0% for an ordinary content word (5.6 times; by engine 3.5 to 8.7 times, Parakeet highest); 4,516 words from a 44-word list made from known mishearings; one ratio for all engines; fitted on the 2 Dec word tables, before Nemotron's 8 Dec repair) [Corrected 11 Dec 2026, overnight audit, part 04-05], first word after a speaker change 5.8, reporter's dash 5.8, a name 5.6; conditions explain about 78x as much as the engine (`findings/error-model/four-engines-by-term/`). | Withdrawn; update only |
| **H12** | A case word list would fix many errors (estimate). | 23.5% [21.1%, 25.8%] of Qwen3's one-for-one wrong words (6.5% of all its errors; OT2018 24.0%) [Corrected 11 Dec 2026, overnight audit, part 04-05] are the same wrong word for the same record word 3+ times in one argument; 52% of wrong names, 15% of the rest ("Gingles"->"jingles" 74 times, "Bruen"->"bruin" 69). Others: Whisper 20.6%, Parakeet 20.0%, Nemotron 18.9%. Upper bound. | [Estimate] |
| **H13** | Engines at NCRA certification speeds (estimate). | 61% of the Court's words are at 180+ words a minute, 24% at 225+. Qwen3's WER 2.17% under 180 wpm to 8.23% at 260+. On calm words only (no dash nearby, >10 words from a speaker change) the rise nearly vanishes (Qwen3's error rate 1.13% in the slowest band, 1.46% in the fastest, 1.29 times; the four engines 1.09 to 1.50 times) [Corrected 11 Dec 2026, overnight audit, part 04-05; was "(Qwen3 1.13 to 1.46)"]: it is crosstalk, not speed [Post hoc] (`findings/speed-bands/`). | [Estimate] |
| **H14** | A learned model (random forest) beats the trust table by at least 2%. | OT2016, once: forest 4.06 errors per 100 words vs table 4.12; 1.4% fewer [1.1%, 1.7%], p = 0.0001, better in 52 of 64. H0 rejected, but below the 2% set beforehand. Gain shrank from 3.0% (cross-validation) to 2.6/2.5% (seen sets) to 1.4% (test). The forest was chosen over a logistic regression in cross-validation (3.68 against 3.74 errors per 100 words; 1.7% fewer, 1.2% to 2.4%; better in 102 of 130 arguments); only the forest was scored on OT2016. [Corrected 11 Dec 2026, overnight audit, part 09-10] | **Works, not worth it** [Tested] |
| **H15** | The audio-condition findings of 6.9 and 6.10 (overlap, speaker change, low SNR and the rest) hold on two terms they were not found on (OT2016 and OT2018, 135 arguments). | Twelve predictions, plan and script committed before any held-out figure existed. All twelve confirmed: overlap only 7.22x (6.88 to 7.59) against 8.09x on the original four terms; overlap and a speaker change 7.14x; speaker change only 3.76x; low SNR adjusted 1.64x (1.57 to 1.72). The test was run a second time on 11 December, after its results were first seen, because a timing fault in its inputs was repaired; the first run also gave twelve of twelve (6.11, 6.12). Added to this table 11 Dec. | **Confirmed**, twelve of twelve [Tested]; second run after the results were seen |
| **H16** | The H14 kind of model makes fewer errors when it also sees 28 audio measurements (overlap, speaker changes, noise, echo, loudness, rate and the rest) at each disputed word. | OT2016 and OT2018 together, once (135 arguments): text only 3.864 errors per 100 words, text and audio 3.866; 0.05% more errors [0.32% more, 0.20% fewer], p = 0.70, better in 68 and worse in 58. Bar set beforehand: 2% fewer. Cross-validated gain 0.65%; confirm half (seen) 0.78%; OT2018 alone 0.33%; OT2016 alone 0.45% the wrong way. With the kind of model held the same [Post hoc]: forest 0.03% more errors, boosted trees 0.11% fewer (6.19). Added to this table 13 Dec. | **No gain shown** [Tested] |

**Severity predictions** (`hypothesis-tests.md`, "How serious are the errors?", and "Five more checks"):

| Prediction (Claude's, written before counting) | Result | Verdict |
|---|---|---|
| S1. Qwen3 is best in every data set on both severity measures. | Holds by Measure 1 (tied with Nemotron on CORAAL) and by the frozen model. **Not confirmed by the judged sample alone**: by Sonnet's own answers Qwen3 has the highest serious share on EdAcc (2.7%) and second highest on Earnings-22; 0 of 24 engine pairs within a data set separate in the first draw; 4 of 24 in both draws together (10 Dec) (`findings/severity/README.md`, `small-sample-stats.txt`). On both draws (15,893 sentences) the judged sample contradicts it on the Supreme Court: Whisper has fewer serious errors an hour than Qwen3 (1.5 against 3.2; difference 1.7, 0.01 to 3.9, found after looking; see the caution about sample weights in 6.18). Qwen3 is lowest by the judged figures only on EdAcc. [Corrected 11 Dec 2026, overnight audit, parts 09-10 and 11] | Holds by the model only; the larger judged sample goes against it on the Supreme Court (found after looking) |
| S2. Worst-to-best gap is wider on serious errors per hour than on WER. | 3 of 4 data sets (SC 1.47 vs 1.34; EdAcc 1.28 vs 1.22; Earnings-22 1.22 vs 1.14); fails on CORAAL (1.24 vs 1.34). | Mostly holds |
| Context: more context moves levels more than the judge's own wobble, by one step; mean moves < 0.2; short left-out sentences move most, upward. | First two held (wobble 12.5%; +15 to +19 points beyond it; mean 1.67/1.70/1.52). Third wrong (none of 40 became serious). | 2 of 3 |
| MiniCheck separates serious from level 2 better than embedding distance; adds to the model. | First not supported (0.59 vs 0.57 AUC); second held (log loss 0.775 to 0.731). | 1 of 2 |
| Plan 1: the author within one level of Sonnet on 85%+; kappa 0.5-0.75; the author higher on wholly left-out sentences. | 79% (fails); kappa 0.495 (fails narrowly; Qwen 0.56 holds); third holds only as worded (the author higher everywhere, +0.44 on left-out vs +0.81 elsewhere). Added afterwards, not part of the plan: weighted back to all error sentences the rater calls 14.8% serious (6.6-24.9) against Sonnet's 1.5% on the same 96 (6.17). | 0-1 of 3 |
| Plan 2: the Qwen judge is not easier on the Qwen3 engine (within 0.1 of a level). | +0.043 [-0.004, +0.093]; within Sonnet's levels +0.037. | Holds |
| Plan 3: on HATS-en, embedding distance and MiniCheck beat WER but not CER. | 83.2% and 83.4% vs WER 75.5% and CER 86.3%. | Holds |
| Plan 4: no plain rate separates serious from level 2 above 0.65; count of wrong words reaches 0.75 for serious vs rest; CER no better than WER. | Best 0.62; 0.79; within 0.03. | Holds |
| Plan 5: 15-30% of WER survives caption-style weights. | 21% (19-23). | Holds |

**The headline the site carried until 12 December, "People slip. Machines smooth."** The results support it only
weakly: on the Supreme Court, hypothesis 2 came out the other way. The author put the wording under review on
6 Dec (`WHERE-I-LEFT-OFF.md`) and replaced it on 11 and 12 December. The headline is now "A transcription accuracy score depends on how errors are counted, and it does not say which errors matter."
(`site-decisions.md`; Section 7.2). [Updated 13 Dec 2026; was "it had not been settled at the date of this record"]

## 4. Data

### 4.1 The data sets

| Data set | What it is | Recordings used | Hours (measured) | Reference words (benchmark tokens) | Reference made by | Licence | Source |
|---|---|---|---|---|---|---|---|
| **Supreme Court oral arguments** | U.S. Supreme Court arguments, one mono courtroom channel; nine justices interrupting; legal vocabulary | 258: OT2010 77 (76.2 h), OT2017 61 (61.1 h), OT2021 62 (86.7 h), OT2025 58 (86.0 h) | 310.1 | 3,272,196 | The Court's contracted reporting firm: Alderson (OT2010-OT2016, 491 arguments) then Heritage (OT2017-OT2025, 546) | Public domain (U.S. Government work) | supremecourt.gov; `findings/corpus/terms.csv`, `findings/scotus-transcript-firms.csv` (1,037 rows) |
| **CORAAL** (v.2023.06) | Sociolinguistic interviews in African American Language; 8 components; tape (DCA 1968-69, DTA 1966, PRV 2003-04 cassette) and digital (ATL, DCB, LES, ROC, VLD) | 271 (221 interviewees) [Corrected 11 Dec 2026, overnight audit, part 08] | 160.9 (guide: 159.49) | 1,636,245 | Research assistants for the corpus; keeps AAE grammar; the guide calls it "a proxy to the original recording" | CC BY-NC-SA 4.0 | University of Oregon; `datasets/coraal.md` |
| **Earnings-22** | 125 company earnings calls from 27 countries in 7 regions (accent assumed from company country); MP3 at mixed rates (8-48 kHz) | 125 | 119.9 (stated 119) | 981,945 | Rev's paid transcribers, verbatim (fillers, stutters, punctuation kept) | Transcripts CC BY-SA 4.0; **audio has no stated licence** (never played on the site) | `revdotcom/speech-datasets`; `datasets/earnings22.md` |
| **EdAcc** (v1.0) | Video calls between friends, many second-language speakers (77 of 122 speakers, 63%) | 76 (dev 36, test 40), from 61 conversations [Corrected 11 Dec 2026, overnight audit, part 08] | 35.6 | 305,000 | "Professional transcribers at an external transcription company" (firm not named); STM, upper case, no punctuation | CC BY-SA | University of Edinburgh DataShare, DOI 10.7488/ds/7914 |
| **HATS-en** (not transcribed) | 1,000 LibriSpeech sentences, each with two faulty transcripts and 3 human votes on the better one (481 unanimous; Fleiss kappa 0.31) | - | - | - | - | Unclear (kept off git) | `datasets/hats-en.md` |
| **Held-out Supreme Court terms** | OT2016 (64 arguments, Alderson) and OT2018 (71, Heritage), used as fresh test sets: OT2018 for H8, H9 and H9b; OT2016 for H14 (and once before, on 26 Nov, for the firm-or-date question); both for H15 and, together, for H16 (3.1) | 135 | - | - | as above | as above | `hypothesis-tests.md` |
| **Other Supreme Court terms** | Qwen3, Parakeet, old Whisper also ran OT2013, OT2015, OT2019, OT2020, OT2022, OT2023 (371 arguments); not in the line-up or searches | - | - | - | - | - | `findings/harmonise/run-scotus250-*` |

Hours and words are *computed here* from `findings/recordings.csv` (sum of `minutes` and
`reference_words` over unique recordings; 3,072 rows = 730 recordings x 4 main engines + 76 x 2 for
Canary and Granite on EdAcc). Total **626.5 hours, 6,195,386 reference words** [Corrected 13 Dec 2026; was 626.6: the minutes sum to 626.53 hours]. The audio-condition work
measured 626.7 hours from the audio files (`findings/audio-conditions/README.md`).

### 4.2 The engines

| Engine (checkpoint) | Maker, release | Size | Design | Our piece length / overlap | Notable settings | Where run | Data sets |
|---|---|---|---|---|---|---|---|
| **Qwen3-ASR 1.7B** | Alibaba, Jan 2026 | about 2.0B (300M encoder + Qwen3-1.7B LLM) | Audio encoder + text LLM | 280 s / 8 s | float16; "-reread" runs re-decode chunks the aligner stripped or the engine gave up on | Local GPU (RTX 5090, 24 GB) | All four |
| **Whisper large-v3** (faster-whisper) | OpenAI, Nov 2023 | 1.55B | Encoder-decoder | 30 s windows inside faster-whisper | float16, beam 5, `condition_on_previous_text=False`, VAD off; **"W1" runs** (word timestamps off, times from the shared aligner, since 16 Nov) | Local GPU | All four |
| **Parakeet TDT 0.6B v3** | NVIDIA, Aug 2025 | 0.6B | FastConformer + token-and-duration transducer (weak internal LM) | 300 s / 8 s | Ceiling 12 tokens per second of audio; loop re-decode; 10 symbols per frame cap; **"-guarded"**: blank stretches >= 2 s re-read and kept only when two readings agree | Local GPU | All four |
| **Nemotron 3.5 Transcribe** (30B-A4B) | NVIDIA, Oct 2026 | 34B total, 4.3B active (MoE LLM) | Audio encoder + mixture-of-experts LLM | 3,300 s pieces / 5 s, fallback to 280 s where a piece loops or is short (35 of 1,098 pieces); broken minutes re-run and spliced (16 Nov, 8 Dec) | BF16, vLLM; NVIDIA's verbatim prompt ("including fillers and repetitions"); words re-timed from other engines | **RunPod** (RTX PRO 6000 96 GB) | All four |
| Canary-1b-v2 | NVIDIA, Aug 2025 | 0.98B | FastConformer + text decoder | 40 s / 8 s | LCS word-matching join ("-joined", 13 Nov) | Local GPU | OT2017, EdAcc |
| Granite Speech 4.1 2B | IBM, Apr 2026 | about 2.3B | Encoder + LLM (LoRA) | 60 s / 8 s (loops above about 70 s) | IBM prompt; EdAcc "-joined-spliced" (26 looping pieces re-read in 30 s pieces) | Local GPU | OT2017, EdAcc |
| Granite Speech 4.1 2B Plus | IBM, Apr 2026 | about 2.1-2.3B | as Granite | 120 s / 8 s | **No punctuation or capitals by design** | Local GPU | OT2017 |
| Voxtral Mini 3B | Mistral, Jul 2025 | 4.7B | Whisper-derived encoder + LLM | 280 s / 8 s | Peak 21.7-23.3 GB of 23.9 | Local GPU | OT2017 |
| Canary-Qwen-2.5B | NVIDIA | 2.5B | - | - | **Not run**: NeMo will not install on Python 3.14 | - | none |

Sources: `findings/models/README.md`, `engine-architectures.md`, `model-usage-notes.md`,
`pipeline/config/*.yaml`. A shared forced aligner (`Qwen3-ForcedAligner-0.6B`) times the words for
Qwen3, Whisper W1, Canary, Granite and Voxtral. Licences: Qwen3, Granite, Voxtral Apache 2.0; Whisper MIT;
Parakeet, Canary CC BY 4.0; Nemotron OpenMDW-1.1. Speed on OT2017 (times real time): Parakeet 47.0,
Canary 35.3, Whisper 18.2, Granite 7.9, Voxtral 7.1, Qwen3 4.6, Granite Plus 1.6
(`findings/final-seven-model-results.csv`; Qwen3 and Canary measured while the card silently paged to
system RAM, so probably too low). Nemotron ran on a rented GPU (`findings/nemotron/README.md`,
`findings/integrity/README.md`). **No engine is a courtroom product**; the
NVIDIA cards warn against word-for-word use and OpenAI warns against high-risk uses
(`findings/models/README.md`).

**Size per engine and data set** (all four main engines cover every recording, so recordings, hours and
reference words are the data set's): 258 / 310.1 h / 3.27 M words (Supreme Court); 271 / 160.9 h / 1.64 M
(CORAAL); 125 / 119.9 h / 0.98 M (Earnings-22); 76 / 35.6 h / 0.31 M (EdAcc, also Canary and Granite).
Engine-hours over the main four: about 2,506. OT2017's seven-engine stage: 61 arguments, 61.1 h, 656,527
reference words as counted at the time (`findings/crowd/`; 657,725 under today's rules, `findings/recordings.csv`).

### 4.3 How audio and reference transcripts were aligned

- **Reading the reference.** Supreme Court: born-digital PDFs read with PyMuPDF, lines grouped by vertical
  position, margin line numbers 1-25 separate speech from page furniture; speaker turns, page and line kept;
  stage directions such as "(Laughter.)" stored as events, not scored; speaker labels dropped for scoring
  (`pipeline/scotus_asr/transcripts/extract.py`, `parse.py`). No OCR is used for any result. CORAAL: a timed
  table (`references/timed_table.py`); EdAcc: NIST STM (`corpora/formats.py`); Earnings-22: Rev's NLP token
  format, untimed (`references/nlp.py`). One adapter per corpus (`pipeline/scotus_asr/corpora/`).
- **Reference markup.** CORAAL: pause rows dropped; bleeped names and `/unintelligible/`, `/inaudible/`,
  `/??/` rows set aside from scoring; `/best guesses/` kept as words (since 11 Nov; before that 42,000 clear
  words in 6,256 rows were thrown away); overlap brackets and cut-off hyphens removed. EdAcc: `<LAUGH>`,
  `<OVERLAP>`, `<DTMF>`, `<FOREIGN>` removed; read-aloud passages set aside. Earnings-22: `<inaudible>`,
  `<crosstalk>`, `<unk>`, `<foreign>` and similar dropped; with no times, anything an engine writes over
  `<inaudible>` counts as an insertion.
- **No time alignment of reference to audio is needed for WER**: the engine's text is aligned to the
  reference text. Text alignment uses **jiwer** (RapidFuzz edit distance) in `scoring/align.py`, mapped
  back to the engine's timed words. Error counting per non-equal chunk: S = min(r, h), D = max(0, r-h),
  I = max(0, h-r) (`tools/build_data.py`).
- **Set-aside stretches** (CORAAL, EdAcc): a placeholder replaces each ignored reference line and engine
  words between the matched neighbours within a 5 s reach are dropped (`metrics.drop_set_aside`, 11 Nov).
- **Word times** (for clips, silence checks and the searches) come from each engine (Parakeet, Nemotron,
  Granite Plus) or from the shared forced aligner. Nemotron's own times drifted on 55-minute pieces (161 of
  258 Supreme Court recordings had median word offset > 1 s, worst 528 s) and were re-timed from other
  engines (`tools/retime_words.py`); the aligner failed late in 280 s pieces (Qwen3 words > 2 s off: SC
  2.13% -> 0.01%) and was repaired (`tools/retime_aligned.py`) (`findings/word-times/README.md`). Aligner
  times raise reported silence compared with native times, nearly three times in total and about double in the median argument (`findings/aligner-control.csv`: 20
  arguments, silent seconds 2,075 -> 5,975), so time-based measures are not comparable across timing
  sources.
- **Sentences** for the severity work end at . ? ! or a speaker change and are matched to the engine's
  words through the same alignment (`tools/semantic_distance.py`). Rechecked 8 Dec on 1.4 million rows: no
  matching bug; 1,152 of 987,291 error pairs (0.12%) sit in holes of an engine's transcript and are shown
  with misleading context (`findings/integrity/README.md`).

### 4.4 Known problems with the references

| Data set | Problem | Source |
|---|---|---|
| Supreme Court | Provisional: every page reads "Official - Subject to Final Review" | `project-overview.md` |
| | The reporting firm changed after OT2016. Where all engines agree against the record, Alderson's records have about four times as many places where three engines (Qwen3, Whisper, Parakeet) wrote the same words and the record has none (OT2010 183, OT2016 155 per 100,000 record words) as Heritage's (35-43). Firm and term group coincide exactly (Alderson OT2010-16, Heritage OT2017-25), so firm and date cannot be told apart. [Corrected 11 Dec 2026, overnight audit, part 04-05; was "leave out about four times as many words"] | `findings/only-one-right/` |
| | Four records repaired: 20-1530 cut at a recess (10,208 -> 22,793 words; every engine had scored about 124%); 24-699, 24-781, 24-993 parsed empty; OT2013/14 margin numbers misread | `findings/corpus/record-fixes.csv` |
| | 12-9012 (Robers) still scores about 24% for every engine against a 9,434-word record (the record looks short) | `WHERE-I-LEFT-OFF.md` |
| | Reporter's editing: false starts left out, house style ("Article III") | `hypothesis-tests.md` |
| | Real errors exist (steno slips such as "grand injuries"). In the blind listening sample the author heard 25 Supreme Court spots where the record stands alone against the engines: the record was wrong in 11 and right in 3. Ten of the 11 come from the stratum drawn to find steno slips, so these are counts, not a rate. [Reworded 12 Dec 2026: was "wrong in 34 and right in 7 of the 66 record-alone spots", which counted all four data sets; the other 23 and 4 are the other data sets' reference transcripts, Section 6.7] | `findings/whose-error/tally-by-reference-maker.csv` |
| CORAAL | "A proxy to the original recording", not verbatim; human transcripts of such speech disagree 10-20% (Mojarad 2024, as cited) | `datasets/coraal.md` |
| | Set-aside overlap bug (fixed 11 Nov): every engine 0.6-0.9 points too high before | `implementation-lessons.md` |
| | Best guesses cannot be told from mispronunciations | `datasets/coraal.md` |
| Earnings-22 | Korean speech with English interpretation the record leaves out, on four calls (4430051, 4463693, 4481766, 4481967; the parakeet-stall README lists three) | `findings/integrity/README.md` |
| | 4453076 has a short (truncated) reference: every engine near 62% | `findings/invented-words/README.md`; `findings/earnings22/benchmark.csv` |
| | Sonnet doubts the reference on 24% of live cases; the Claude key found it wrong on 18 of 22 all-agree spots ("currently" for "kindly", "million" for "billion") | Section 6.3; `findings/judge/README.md` |
| | At least 10 MP3s have damaged frames | `findings/audio-conditions/README.md` |
| EdAcc | Upper case, no punctuation, numbers spelled out: only the benchmark rule is fair (verbatim reads 96-98% for every engine) | `findings/edacc/README.md` |
| | `conv.list` (dev) disagrees with the STM; `stm.filt` damaged (neither used); L1/L2 labels "may not be entirely reliable"; transcribing firm unknown | `pipeline/scotus_asr/corpora/edacc.py`; `findings/edacc/README.md` |

### 4.5 Every model, algorithm and outside asset, by name [Added 13 Dec 2026]

The sections that follow describe each of these where it is used. This is the one list, so that nothing the
project relied on goes unnamed. Identifiers are as they appear in the code (`pipeline/config/*.yaml`,
`pipeline/scotus_asr/`, `tools/`). "Where" is the section of this record that gives the detail.

**Models trained by others**

| Name (identifier in the code) | Maker | What it was used for here | Where |
|---|---|---|---|
| Qwen3-ASR 1.7B (`Qwen/Qwen3-ASR-1.7B-hf`) | Alibaba | Speech engine under test; the pivot the other engines are laid against | 4.2, 5.3 |
| Whisper large-v3, run through faster-whisper | OpenAI | Speech engine under test | 4.2 |
| Parakeet TDT 0.6B v3 (`parakeet-tdt-0.6b-v3`) | NVIDIA | Speech engine under test | 4.2 |
| Nemotron 3.5 Transcribe (`nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B`), served with vLLM | NVIDIA | Speech engine under test, on rented GPUs | 4.2 |
| Canary-1b-v2; Granite Speech 4.1 2B and 2B Plus; Voxtral Mini 3B (`Voxtral-Mini-3B-2507`) | NVIDIA; IBM; Mistral | Speech engines in the first stage (OT2017), Canary and Granite also on EdAcc | 4.2 |
| Qwen3-ForcedAligner-0.6B (`Qwen/Qwen3-ForcedAligner-0.6B-hf`) | Alibaba | Forced aligner: gives each word a time for the engines that have no usable times of their own | 4.2, 4.3 |
| Claude Sonnet 5.5 (`claude-sonnet-5-5`) | Anthropic | The main AI judge: meaning label, severity 0-4, weight and reference doubt, from text; also the context, concealment and smoothing judging | 5.6 |
| Qwen 3.8 27B (`qwen3.8:27b`, run locally in Ollama) | Alibaba | The second AI judge, on the same prompt | 5.6 |
| Claude Haiku 5.5; Gemma 4 (26B and 31B, in Ollama) | Anthropic; Google | Judges tried in the comparison of judges and not kept | 5.6 |
| EmbeddingGemma 300M (`google/embeddinggemma-300m`, sentence-similarity prompt) | Google | Sentence and passage embeddings; "embedding distance" is 1 minus the cosine of the two texts' embeddings. Used in measure 1, as a factor of the severity profile, and to form group C of the severity sample | 5.7, 5.9 |
| `cross-encoder/nli-deberta-v3-base` | Sentence-Transformers project (a DeBERTa-v3 model) | Natural-language inference: the chance that the engine's sentence contradicts the reference's. Used in measure 1 and as a factor of the severity profile | 5.9 |
| MiniCheck: `lytang/MiniCheck-RoBERTa-large`, `lytang/MiniCheck-DeBERTa-v3-Large`, `lytang/MiniCheck-Flan-T5-Large` | Tang, Laban and Durrett (2024) | Fact-checking models: is one text supported by the other? Tried as extra severity factors and against HATS-en; not part of the frozen profile | 5.9, 6.4 |
| GPT-2 (`openai-community/gpt2`) | OpenAI | A small language model that scores which of two words is the more likely in its context, for hypothesis 2b (`tools/error_kinds.py`) | 3.3 |
| Silero VAD v6.0 (inside faster-whisper 1.2.1) | Silero | Marks where speech is. Used by the invented-words and silent-skips searches and for the pause and speech labels | 5.4, 5.12 |
| pyannote.audio 4.2, `pyannote/speaker-diarization-community-1` | pyannote | Who speaks when: turns, overlapping speech, speaker changes, speaker count | 5.12 |
| Brouhaha | Lavechin and others | Signal-to-noise ratio and C50 (how echoing the room is), second by second | 5.12 |
| DNSMOS P.835 (through torchmetrics) | Microsoft | An estimate of how a listener would rate the sound quality, 1 to 5 | 5.12 |
| TorchAudio SQUIM (objective) | TorchAudio | Estimates of intelligibility (STOI), quality (PESQ) and distortion (SI-SDR) without a clean reference | 5.12 |
| PANNs `Cnn14_DecisionLevelMax` (Kong and others 2020; AudioSet's 527 classes) | Kong and others | Sound events: music, laughter, telephone, tones, static and so on | 5.12 |
| penn, FCNF0++ (`maxrmorrison/fcnf0-plus-plus`) | Morrison and others | Voice pitch | 5.12 |
| SpeechBrain `speechbrain/lang-id-voxlingua107-ecapa` | SpeechBrain | Language identification: the "not English" label | 5.12 |
| GLM-OCR (`zai-org/GLM-OCR`) | Z.ai | Configured in the pipeline for scanned transcripts. **No result uses it**: every reference was read from born-digital text | 4.3 |

**Algorithms, rules and fitted models of the project's own, and standard methods**

| Name | What it does | Where |
|---|---|---|
| OpenAI's Whisper `EnglishTextNormalizer`, plus the project's two-pass rules | Makes two texts comparable before counting errors (the benchmark rule) | 5.2 |
| The NCRA-style rule (`scoring/ncra.py`) | A second scoring rule built from the NCRA's grading guide "What is an Error?" | 5.2, 6.16 |
| jiwer, on RapidFuzz's edit distance | Aligns the engine's words to the reference's words; every error count starts here | 4.3 |
| The line-up and "slots" (`tools/lineup.py`, `crowd.py`, `combine.py`) | Lays every engine against the reference and against Qwen3, word by word | 5.3 |
| The loop detector; longest-common-subsequence joining of pieces (`asr/base.py`, `asr/stitch.py`) | Catches an engine repeating itself; joins overlapping pieces of a long recording | 5.1, 5.2 |
| The five rule-based searches (`find_meaning_changes.py`, `find_invented_words.py`, `find_edits.py`, `find_skips.py`, `find_breakdowns.py`) | Find candidate failures of five kinds from the line-up | 5.4 |
| **The negation rule** of the meaning search | A negator (not, never, no, nothing, nobody, none, neither, nor, cannot, ain't) on one side only, in an edit of at most three words a side, with at least one other engine backing the reference; names, restarts, "no/know" and double negatives are excluded | 5.4 |
| **The negation check** of the severity work (`tools/semantic_distance.py`) | The same idea at sentence level, with "nowhere" added to the list: a negation word on one side only, and then the NLI model must give a contradiction chance over 0.5 | 5.9 |
| The trust table (H8) | A lookup table: for each pattern of agreement among the four engines, which engine's word to take, learned on the explore half | 6.5 |
| The combining model (H14): a random forest (scikit-learn, 300 trees, at least 50 candidates per leaf) on 24 text features | Gives each candidate word at a disputed slot a chance of matching the reference | 6.5 |
| The combining models of H16: the same forest, and gradient-boosted trees (scikit-learn `HistGradientBoostingClassifier`, at most 31 leaves) given 28 audio measurements as well | Tests whether seeing the audio helps the combining model | 6.19 |
| The severity profile: multinomial logistic regression (scikit-learn, C = 1.0) on 24 factors | Gives each error sentence a chance of each severity level; a depth-4 tree and a random forest were the alternatives | 5.9 |
| The word-level error model: logistic regression (`tools/error_model.py`) | Relates whether a word is wrong to its context | 5.3, 6.1 |
| The card-order models: two logistic regressions, a random forest and gradient boosting, averaged (`tools/card_model.py` and its later versions) | Orders the site's cards, fitted to the author's 525 screening ratings | 7.3 |
| The audio-condition model: Poisson regression with a log link (statsmodels), cluster-robust by recording | Error rate against all audio conditions at once | 5.12, 6.9 |
| The project's own audio measures: a syllable-rate counter after de Jong and Wempe (unvalidated), EBU R128 short-term loudness, a clipping test, a bandwidth test | The voice and signal labels | 5.12 |
| Statistical methods (cluster bootstrap, sign-flip test, permutation tests, Holm, Jeffreys and Wilson intervals, Fisher's exact test, cross-validation by whole recordings) | Ranges and p-values | 5.11 |

**Outside data and services**

| Asset | Use | Where |
|---|---|---|
| Supreme Court audio and official transcripts; CORAAL; EdAcc; Earnings-22 | The four data sets | 4.1 |
| HATS-en | 1,000 human preferences between two faulty transcripts; a check of the severity measures | 4.1, 6.4 |
| The NCRA's "What is an Error?" grading guide | The source of the NCRA-style rule | 5.2 |
| Plover's open steno dictionary | A description only in hypothesis 2 ("keys apart"); not treated as a reference, because every reporter's dictionary differs | 3.3 |
| AudioSet's class list | The 527 sound classes PANNs tags | 5.12 |
| PyMuPDF | Reads the Supreme Court's PDF transcripts | 4.3 |
| RunPod (rented GPUs); Ollama (local language models); the Anthropic API | Where Nemotron, the Qwen judge and the Sonnet judge ran | 4.2, 5.6 |
| Cloudflare Pages; Firebase; a GitHub release | Hosting for the site, for sign-in and ratings, and for the per-second table | 7 |

**How each kind of figure is computed**

| Figure | How it is arrived at |
|---|---|
| Word error rate (WER) | After normalising both texts, the engine's words are aligned to the reference's. WER = (substituted + deleted + inserted) / reference words. Inside one stretch that differs, with r reference words and h engine words, substituted = min(r, h), deleted = max(0, r - h), inserted = max(0, h - r). **Pooled** WER sums errors and words over recordings first; **mean** WER averages the recordings' own rates. Headline rates are pooled |
| Accuracy | 100 minus WER, per recording |
| "Errors per 100 words" (H8, H14, H16) | Pooled WER without the percent sign, counted over the recordings of the test set |
| "x% fewer errors" | (errors of the baseline - errors of the method) / errors of the baseline, pooled over the test recordings. Its range comes from resampling recordings; its p-value from the paired sign-flip test on per-recording differences |
| A count "per hour" | The count divided by hours of audio. Summed over engines the divisor is engine-hours: one engine over one hour of audio is one engine-hour (about 2,506 for the four main engines) |
| A share "weighted back" (severity) | Each judged sentence counts for all the error sentences it was drawn to stand for: its weight is the number of error sentences in its cell and group divided by the number judged there. Share = weighted serious sentences / weighted sentences |
| "Serious" | Severity level 3 or 4. The site's rule also requires the judge's meaning label to be "changed" or "opposite" |
| Rate ratio (audio conditions) | exp of the condition's coefficient in the Poisson model: the error rate with the condition over the rate without, other conditions held fixed. A "raw" ratio is the plain error rate with the condition over the plain rate without |
| Agreement between raters | Share on the same level; share within one level; Cohen's kappa with quadratic weights; for "serious", positive specific agreement 2a / (2a + b + c), where a is both serious and b, c are one only |
| AUC | The chance that a score ranks a randomly chosen serious sentence above a randomly chosen other one |
| A 95% range | Unless said otherwise, 2,000 resamples of whole recordings (300 for the audio model's adjusted rates); Jeffreys or Wilson intervals for small counts |
| A judge's count | The latest valid answer per case, live cases only, counted from the answer files |

## 5. Methodology

### 5.1 The transcription pipeline (`pipeline/scotus_asr/`)

`python -m scotus_asr.cli` runs stages `fetch` -> `transcripts` -> `asr` -> `score`. Each task is the file
it writes (atomic writes, a `ledger.jsonl`, a `STOP` file for a clean stop), so a run can be stopped and
resumed. A model YAML and a corpus YAML set each run (`pipeline/config/`). `remote/` runs Nemotron on
RunPod with a spending limit, smoke gates and a watchdog that deletes idle pods. `model_sets.py` names which
runs belong together; `tools/lineup.py` fixes which run of each engine every later tool reads (Section
4.2's "-reread", "W1", "-guarded", "-spliced", "-joined" runs). Long recordings are **cut into overlapping
pieces**, decoded, and **joined**; a loop detector (> 250 words a minute, gzip ratio > 4.0, or a repeated
phrase of 30+ words) triggers re-decoding (`asr/base.py`). Settings were checked before trust: "a
documented maximum is not a quality threshold" (`model-usage-notes.md`); `tools/chunk_sweep.py` tests
whether a chunk length is safe (e.g. Granite at 100 s: 12.94% WER and a median 480 omitted words per
argument; at 60 s 8.20%; `findings/README.md`). `tools/sanity_check_run.py` asks whether a run is a
coherent transcript before it is scored. Every engine checks the GPU and its free memory before loading
(`gpu.prepare_gpu`).

### 5.2 Normalisation and the scoring rules

`pipeline/scotus_asr/scoring/normalize.py` and `harmonise.py`:

| Rule | What it does | Used for |
|---|---|---|
| **Benchmark / `standard`** | OpenAI Whisper `EnglishTextNormalizer` (lower case, no punctuation, fillers dropped, contractions expanded, numbers to digits, British to American spelling), **plus** the project's two-pass fixes (below), plus: any "hm/mm/mhm" spelling is a filler (13 Nov; a stated choice that hides Nemotron's habit of writing "hm" where nobody spoke, 18,373 times on CORAAL (the 11 Dec count; Section 10, row 23)); a run of number words read as one number ("six oh two" = 602; 17 Nov). "mm-hmm", "mhm" and "uh-huh" are turned into one counted word by the alternates list (OpenAI's alone drops "mm-hmm" and "mhm"); this adds 10,411 reference words on CORAAL. Restarts and cut-off words are counted. [Corrected 11 Dec 2026, overnight audit, part 08] With the "hm" rule switched off and every recording scored again, Nemotron's CORAAL rate is 12.76 against 12.16 and it is still first (6.15). | The headline WER |
| `wer_leaderboard` | OpenAI's normaliser alone, no project fixes ("OpenAI's alone" in `normalizer/counts.csv` still has the "hm" rule and whole number phrases; CORAAL's rates in that column are 0.30 to 0.40 points lower than under the project's rules, which the audit puts down to the "mm-hmm" words the project counts. With none of the project's rules at all, part D of the second overnight job finds the opposite on CORAAL: 12.53 against 12.16 for Nemotron; 6.16 and Section 10) [Corrected 11 Dec 2026, overnight audit, part 08; the second sentence is from part D] | Comparison with published figures |
| `lowercase_nopunct` | Lower case, punctuation to spaces; fillers and contractions kept | Older tables |
| **Verbatim** | Whitespace only: punctuation, capitals, fillers all count; forgives only compound spacing and digit splitting | "Scored as a record" |
| `ncra` | A normaliser built from NCRA's 2026 grading guide | Not used in any figure until 11 Dec, when every recording was scored under it once (6.16) |

**Two-pass scoring** (decided 21 Nov, rebuilt 22 Nov; `site-decisions.md`): before OpenAI's pass, keep
subsection letters ("3553(e)" had lost its "e"), merge possessives (OpenAI turned every "'s" into "is"),
join initialisms, treat "versus" = "vs." = "v.", "can not" = "cannot", and a list of alternates; after it,
forgive spacing and glued-digit differences at the spot ("red-nosed" = "red nosed", "170.70" = "17070"),
reshaping only the engine's side so the record's word count is the same for every engine
(`harmonise.respace`, with a 1,350-pair list `scoring/spacing-pairs.csv`, of which Claude suggested 1,150
"same", 91 "different", 109 "your call"). Origin: a hand review of 157 flagged spots found the comparison
inventing differences nobody could hear (`flagged-spots-review.md`). Effect: every engine fell 0.4-0.6
points on the benchmark rule; no rank changed (`findings/harmonise/before-after.csv`). Where OpenAI's
normaliser counts the same words written two ways as an error: 84,183 of 2,284,099 errors (4%); Supreme
Court 8% (`findings/normalizer/`).

**Seam handling.** Words two overlapping pieces both wrote were counted twice until September; now removed
at scoring time (`scoring/seams.py`), leaving the files on disk as the engines wrote them (Qwen3 5.74% ->
4.90%; `findings/seam-fix-before-after.csv`). Canary and Granite pieces are joined by longest-common-subsequence
word matching (`asr/stitch.py`, 13 Nov), as NVIDIA's toolkit does.

### 5.3 How errors are extracted: the line-up

`tools/lineup.py` aligns every engine's transcript to the reference for every recording of every data set,
word by word, and caches it locally (the cache is not in the repository). Most later tools read it. For the
cross-engine analyses `tools/crowd.py` and `tools/combine.py` lay engines against a **pivot** (Qwen3) to
form "slots" and agreement patterns; `tools/word_table.py` writes one row per reference word with whether
each engine got it right and its context (speaker change, reporter's dash, fillers, speaking rate, kind of
word) for the logistic error model (`tools/error_model.py`). `tools/build_data.py` writes
`findings/recordings.csv` (per recording and engine: S, D, I, error rate, and counts of each search's finds
and of judged reversals).

### 5.4 The five rule-based searches, and the judge confirmation step

All five run on the processor from the line-up, share one candidate format (`corpus, part, recording,
engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right,
evidence`) and write `candidates.csv`, `counts.csv` (per part and engine, with per-hour rates) and a
hand-read `shortlist.csv` (`findings/failures/README.md`). Deliberately not searched for: names, speaker
labels, capitals and punctuation, "uh/um", number formatting.

| Search (tool) | Rule, in short | Candidates now |
|---|---|---|
| **Meaning changes** (`find_meaning_changes.py`) | Edits of at most 3 tokens a side; subkinds: **negation** (a negator on one side only: not, never, no, nothing, nobody, none, neither, nor, cannot, ain't), **number** (different value), **word** (a 3+ letter content word swapped), **dropped/added** (a "sense word": only, all, every, always, still, ever, more, less, just...). Excludes names, spelling variants, inflections, overlapping talk (turn crossings; within 2 words of a reporter's dash), "no/know", restarts, double negatives, IDs. Other engines must back the reference: at least half for word/dropped/added, at least one for negation/number. Where every other engine wrote the same thing, the spot goes to `all-agree.csv` instead. | 25,990 (SC 4,873; EdAcc 3,641; CORAAL 11,450; Earnings-22 6,026); all-agree 5,950 |
| **Invented words** (`find_invented_words.py`) | An insertion over a span (widened to 0.5 s) where Silero hears speech under 20% of the time and the level is at least 15 dB below the recording's; on CORAAL/EdAcc no timed reference turn overlaps. "Real" cases: not a speaker label, not at the edges, a content word. | 1,124 real (of 5,321 quiet insertions) |
| **Edits** (`find_edits.py`) | (1) Nine AAE features on CORAAL (habitual be, zero copula, ain't, third-person -s, was-levelling, negative concord, existential it, completive done, finna) kept, standardised or other, each by a strict rule; precision checked by hand on 30 random places (all real). (2) Restarts (1-3-word repeats in a turn) written once. | 5,572 dialect cases; 96,064 restarts dropped (not in git) |
| **Silent skips** (`find_skips.py`) | 5+ missing reference words, one speaker, 2+ content words, another engine wrote >= 80% of them, the skipping engine wrote at most a fifth as many words there, not in its raw output within a minute, and Silero hears speech in >= 60%; whole-turn / long (15+) / short; marked `at_seam` within 2 s of a piece join (`tools/piece_map.py`). | 814 (794 not at a seam) |
| **Breakdowns** (`find_breakdowns.py`) | Blackout (30 s+ almost nothing written where another engine wrote half), loop (a 2-6-word phrase 4+ times, or a 60+ word passage repeated), artifact (another alphabet, model tags, stock subtitle lines such as "Thanks for watching!", 25+ letter "words"). | 253 (49 blackouts, 75 loops, 129 artifacts) |

**Judge confirmation.** Every candidate (and every all-agree spot) becomes a case in
`findings/judge/full-v1.csv` and is sent to the judges with prompt 0.4 (5.6), which never shows the rule's
verdict in the meaning question. The judges' labels then (a) decide which cases count as "serious" or
"reversed" in the site's figures (the site's rule: Sonnet says changed or opposite and severity 3-4), (b)
feed the card picker, and (c) give the per-engine reversal counts. Cases are re-asked only when their
prompt fingerprint changes (`tools/reask_changed.py`). The judge has never been the only gate for a card:
cards also pass a separate AI fact-check, a quality check and the record-backed rule (Section 7.3).

**Related searches** (not part of the five): `tools/find_smoothing.py` (where Parakeet and the
LLM-based engines part ways; `findings/smoothing/`), `tools/find_typos.py` (likely typos in the human
records: every engine wrote the same single word against the record; `findings/typos/`, 20,748
candidates).

### 5.5 Checks of our own pipeline (is an error the engine's or ours?)

| Check (tool) | What it does | Key result (source) |
|---|---|---|
| Decode alone (`probe_skips.py`) | Re-decode a fresh minute around each left-out stretch | 58% of 768 stretches written in full again; 14% left out again (`findings/audit/`) |
| Fake joins (`check_join_errors.py`) | Count errors at real joins and at placebo joins | After the 13 Nov fix no loss at Canary's/Granite's joins (deletions per 100 words, real vs placebo, 15.64/15.80 and 20.76/21.16) |
| Skip audit (`audit_skips.py`, step of `rebuild.py`) | Classify each skip by sign of our handling | 814 rows: no sign 571, depends on piece length (Nemotron) 132, near a join 63, lost joining pieces 15, written elsewhere 13, went quiet 12, piece stopped early 8 |
| Integrity re-decode (`integrity_check.py`) | 50 cases per engine per data set, decoded fresh on two clips | Engine's own error / gone / mixed: Whisper 123/37/40, Qwen3 114/54/32, Parakeet 84/71/45, Nemotron 59/90/51 (Nemotron's "gone" mostly reflects input length; `findings/integrity/`) |
| Broken stretches (`broken_stretches.py`) | Minutes with > 50% error while another engine < 25% | 411 minutes (8 Dec): Nemotron 150, Qwen3 130, Parakeet 66, Whisper 58, Granite 6, Canary 1; Nemotron's re-run on RunPod took its Supreme Court minutes from 88% to 5.7% error and its CORAAL minutes from 72% to 28% (`findings/integrity/README.md`) |
| Card checks (`card_pipeline_check.py`, `card_evidence.py`) | Does each card show the engine's error or ours? | 9 cards removed 16 Nov; of 323 AI card fact-checks, cause "our implementation" 51 (`findings/audit/cards.csv`) |
| Published figures | Compare with papers | Whisper Earnings-22 12.2% (pooled) vs OpenAI's 12.6% (large-v2); EdAcc Whisper 12.6/13.9 vs 16.4/19.7 in the EdAcc paper (`findings/literature-vs-ours/claims.csv`) |
| Stale-number guard (`rebuild.py`, `check_public.py`) | Fingerprints of transcripts, scoring code and judge answers; the deploy check fails if any changed | `implementation-lessons.md` |

### 5.6 The AI judges

**Why a judge.** The searches (5.4) decide with Python rules: they can find a "not" on one side only but
cannot say whether the meaning really flipped, or how much it matters. A language model reads both texts
and labels each case (`findings/judge/README.md`). Nothing a judge does involves the audio. **[Text only]**

**The judges tried, on the same 40 cases** (`findings/judge/sample-v1.csv`: 20 hand-picked shortlist
cases, 16 random, 4 controls with a known answer; prompt 0.3; `findings/judge/README.md`):

| Judge | Runs on | Time for 40 cases | Cost | Severity gap from Claude's key | Blind pick same in both orders |
|---|---|---|---|---|---|
| Claude Haiku 5.5 | Anthropic API | 13 min | paid API | +0.25 | 73% |
| Haiku 5.5, thinking (effort medium) | API | 19 min | paid API | +0.11 | 85% |
| **Claude Sonnet 5.5** (thinking allowed, never used) | API | 14 min | paid API | -0.17 | **93%** |
| Gemma 4 26B | local RTX 5090 (Ollama) | 22 min | power | +0.42 | 70% |
| Gemma 4 26B, thinking | local | 3 h 1 min | power | +0.11 | 82% |
| Gemma 4 31B, thinking | local | 5 h 29 min | power | 0.00 | 89% |
| **Qwen 3.8 27B**, thinking (medium, 32k) | local | 1 h 46 min | power | -0.06 | 85% |

All seven got the 4 controls right (12/12 answers each). Only Haiku "believed" a planted false rule claim
on control s37; the others checked the text. The 40 cases could not separate the judges on meaning
(any two disagreed on 3-5 of 36; about ±14 points of uncertainty), so larger keyed samples followed.

**Answer keys written by Claude agents.** `sample-v2` (300 random rows, seed 2027) and `sample-v3` (400
rows: those 300, 50 more random, and 50 "all engines agree against the reference" spots) were keyed by
8 and then 4 more Claude Opus 5.5 agents answering the same questions without seeing any judge
(`findings/judge/claude-review-v2/`, 400 files). On the 350 random rows of sample-v3:

| Against the Claude key | Haiku (thinking) | Sonnet (medium) | Sonnet (high) | Qwen 3.8 27B |
|---|---|---|---|---|
| Same meaning label | 63% | 70% | 71% | 62% |
| Same "matters / doesn't" call | 83% | 86% | 89% | 87% |
| Severity above the key, mean | +0.65 | +0.08 | +0.10 | +0.34 |
| Severity 2+ steps off (of 350) | 41 | 1 | 1 | 7 |
| Of the key's 25 "opposite" (all 400): found / extra | 23 / 8 | 24 / 3 | 23 / 3 | 19 / 2 |

(`findings/judge/README.md`.) The key is Claude, not ground truth: this measures agreement between
models. Decision (26-27 Oct): **Sonnet 5.5 at medium effort is the main judge; Qwen 3.8 27B, free on
the local card, is the second judge and a sieve.**

**The prompt actually used (prompt 0.4, the "meaning" request).** Quoted from `tools/judge_failures.py`
(`system_v3`, `meaning_message_v4`, `SEVERITY_GUIDE`, `AAE_NOTE`, `MEANING`, `FOLLOW_V4`):

- *System:* "You check a speech recognition engine's transcript of {a U.S. Supreme Court oral argument |
  a recorded video call between two people (the EdAcc accent data set) | a recorded sociolinguistic
  interview (CORAAL, ...) | a company earnings call (the Earnings-22 data set)} against a reference
  transcript. The reference is {per data set, e.g. 'the official transcript made by the Court's
  reporter: a careful word-for-word record with speaker names; "--" marks where someone breaks off or is
  cut off'; for Earnings-22: 'a hand transcript made for the data set; its transcribers sometimes left
  stretches out, so it can lack words that were said'}. It is usually right, but people make mistakes
  too. You read text only; you cannot hear the audio. The place to judge is marked with `<mark>` and
  `</mark>`; `<mark>(nothing)</mark>` means that text has no words there. Answer in JSON."
- *User message:* about a minute of the reference and the engine's text either side, the spot marked;
  "At the marked place the reference has "…"; the engine has "…"."; a line on the other engines ("The
  other N speech recognition engines at the marked place: a wrote what the reference has, b wrote the
  same as this engine, c wrote something else."); the severity guide (below); for CORAAL only, the AAE
  note; then the answers asked for, in order:
  - `reason`: "one or two plain sentences on what the engine's text does at the marked place, compared
    with the reference. Judge only the marked place."
  - `meaning`: one of **same** ("the same words, or the same words written differently"), **reworded**
    ("different words, the same meaning"), **changed** ("a different meaning"), **opposite** ("the meaning
    is reversed (yes/no, can/can't, is/isn't, more/less)"), **garbled** ("not sensible English; a reader
    can't tell what was meant").
  - `severity`: 0 to 4.
  - `follow_up`: a question that depends on the case's kind (e.g. for a negation "Is a negation really
    lost or added?" -> negation lost / negation added / no change; for a skip "What does leaving it out
    do?" -> content lost, gap hidden / content lost, gap shows / little lost; for a whole sentence "Taken
    together, what do the engine's differences in the marked sentence do?").
  - `reference_doubt`: "does the reference itself look wrong at the marked place, with the engine's
    words making more sense? yes, maybe or no."
  - `misspoke`: "did the speaker probably say the engine's words aloud by mistake (a slip of the tongue,
    a wrong word, name or number), with the reference writing what they meant instead? ... yes, maybe or
    no."
- *AAE note (CORAAL only):* "The reference keeps African American English grammar. Written as standard
  English, it changes the meaning only when the feature carries meaning: habitual "be" does ("he be
  working" means he usually works; "he's working" means right now); a verb without -s is present tense
  ...; a dropped "is" or "are" does not ("they not ready" means "they're not ready")."
- Answers are held to a JSON schema; Sonnet runs through the Batch API at half price with adaptive
  thinking allowed at effort medium (it used 0 thinking tokens); Qwen runs through Ollama with thinking
  at medium, up to 32k tokens, temperature 0.

**Lessons that shaped the prompt** (`findings/judge/README.md`): prompt 0.1 showed the rule's evidence
inside the meaning question and Gemma repeated it back, calling two identical-text controls "opposite,
severity 4"; from 0.2 the rule's claim is kept out of the meaning question. "Would a reader notice?" was
the weakest answer of every judge (they cannot un-read the reference). The blind "which version was
said?" request leans on order and is read only when both orders agree.

**Other requests** (smaller samples): `stakes` (could a reader be misled; 0.3), `cold` (engine text
alone), `rule`, `blind`, `rank`, `misses` (300 cases each); `story` (how good an example, 0.5; 300);
`aae`, `cause`, `repair`, `qa_question`/`qa_answer` (0.6; 1,304-2,829 cases); `weight` (0.7: "set the error
aside, and score 0-3 how much rides on what the speaker is saying"; 3,661 answers) (counts computed here
from `findings/judge/answers-claude-sonnet-5-5-full-v1.csv`). Weight on 3,282 card candidates (3,238 of them answered): Supreme
Court 598 of 669 at the top score (3), Earnings-22 350 of 464, CORAAL 62 of 1,756, EdAcc 3 of 349
(`findings/judge/README.md`, "Weight").

**The case list and re-asking.** `findings/judge/full-v1.csv` holds every case the searches have ever
found (55,958 rows), with stable ids; cases a later repair removed are kept but marked in `not_counted`
(e.g. 6,037 "gone after Whisper W1, Parakeet guarded and Nemotron spliced", 5,133 "gone when Nemotron
joined", 1,473 "gone after the set-aside fix") (computed here). **Live cases: 39,369.** Each prompt is
fingerprinted; `tools/update_cases.py` and `tools/reask_changed.py` (steps of `rebuild.py`) find cases
whose prompt changed and move their old answers to `-superseded` files; `rebuild.py` prints a cost
estimate but never sends a Sonnet batch itself (`findings/judge/README.md`).

**Answer files** (rows = requests, all asks and sizes):

| File | Rows | What |
|---|---|---|
| `judge/answers-claude-sonnet-5-5-full-v1.csv` | 77,422 | Sonnet on full-v1: 55,958 meaning answers (one per case ever listed, all valid) plus the other requests |
| `judge/answers-claude-sonnet-5-5-full-v1-superseded.csv` | 40,846 | answers whose prompt later changed |
| `judge/answers-qwen3.8-27b-full-v1.csv` | 47,611 | Qwen on full-v1 (meaning only); 35,318 of the 39,369 live cases have one (computed here; 47,608 and 35,315 before 11 Dec, when the 41 set-aside cases were asked again and three more were answered) |
| `judge/answers-qwen3.8-27b-full-v1-superseded.csv` | 30,525 | superseded Qwen answers |
| `judge/answers-claude-sonnet-5-5-sentences-v1.csv`, `answers-qwen3.8-27b-sentences-v1.csv` | 3,108 each | the random severity sample (5.7) |
| `judge/answers-claude-sonnet-5-5-sentences-v2.csv` | 12,885 | the second severity draw (10 Dec; 6.4), Sonnet only [row added 13 Dec 2026] |
| `judge/answers-claude-sonnet-5-5-full-v1-repeat.csv` | 700 | full-v1 requests sent a second time [row added 13 Dec 2026] |
| `judge/answers-claude-sonnet-5-5-sentences-context-v1.csv` | 912 | 304 sentences x 3 context sizes |
| `judge/qwen-targets-v1.csv`, `qwen-targets-v2.csv` | 19,111; 3,702 | Qwen's narrowed reading lists (every Sonnet "changed"/"opposite" plus a random 10% of the rest) |

**Cost.** Sonnet's full-v1 meaning answers used 123.3 million input and 7.4 million output tokens
(computed here); the main full run went through a paid API and was sent in parts from 27 October
(`findings/judge/README.md`). The severity batch and the context experiment were smaller paid batches
(`findings/severity/README.md`). Qwen is free but slow: about 19 s a case on the 330 W charger and 93-142 s
on a USB-C charger.

### 5.7 The random severity sample: `sentences-v1` (3,008 error sentences + 100 controls = 3,108)

**The number.** The sample has **3,108 rows**: **3,008 sentence pairs with an error**, drawn at random
with known chances, plus **100 error-free control sentences** (25 per data set) that both judges should
call "same" (`findings/judge/sentences-v1.csv`, 3,108 rows: `source` = sample 3,008, control 100; computed
here; plan in `hypothesis-tests.md`, "The sample that checks them": "About 3,008 in all" plus "Controls:
100"). So "3,008 sentences" (the judged error sentences) and "3,108" (everything sent to the judges) are
both right; they count different things. The Sonnet batch was "3,108 requests" (`findings/severity/README.md`).

**How it was drawn** (`tools/severity.py sample`; `findings/severity/sample-weights.csv`,
`sample-counts.csv`):

- **Population:** every sentence pair with at least one error: **987,291** of 2,295,768 sentence pairs
  over 730 recordings and the four main engines (`findings/severity/README.md`). A sentence ends at
  . ? ! or a change of speaker; over 60 words is cut near a comma (`tools/semantic_distance.py`).
- **Cells:** 4 data sets x 4 engines x 2 halves = 32 cells; 94 sentences per cell, from four groups made
  from automatic factors alone: **A** 22 with a contradiction or a number on one side only; **B** 15 the
  engine left out wholly or mostly; **C** 25 others past the embedding line (0.0917); **D** 32 the rest.
  A short group's remainder goes to D. Drawn: A 704, B 480, C 800, D 1,024 (computed here from
  `sample-weights.csv`).
- **Weights:** each sentence keeps its chance of being drawn (`weight` column), so weighted counts stand
  for all error sentences. Per data set 777 rows (computed here; 386-391 per half).
- **Held back for the human:** 100 of the confirm part (25 per data set, spread over the groups),
  flagged in a column of `sample-weights.csv`, rated by the author later (5.10).

**What the judges read.** Prompt 0.4's meaning request word for word, the whole sentence marked, a
minute of context, thinking on; the sentence-level follow-up ("Taken together, what do the engine's
differences in the marked sentence do?"). A left-out sentence gets the skip follow-up
(`hypothesis-tests.md`, "Details settled when the tool was written").

**Judge answers on the sample, unweighted counts** (computed here from the two answer files and
`sentences-v1.csv`; the weighted shares are in 6.4):

| Level | 0 | 1 | 2 | 3 | 4 | Serious (3+4) |
|---|---|---|---|---|---|---|
| Sonnet, 3,008 error sentences | 1,350 | 1,049 | 434 | 151 | 24 | 175 |
| Qwen 3.8, same sentences | 1,086 | 948 | 683 | 222 | 69 | 291 |
| Controls, Sonnet (100) | 100 | - | - | - | - | 0 (all "same") |
| Controls, Qwen (100) | 99 | 1 | - | - | - | 0 (all "same") |

Meaning labels on the 3,008: Sonnet same 1,123, changed 1,047, reworded 596, garbled 175, opposite 67;
Qwen same 1,210, changed 1,113, reworded 505, garbled 114, opposite 66 (computed here).

### 5.8 The 0-4 severity scale

Defined once, in `tools/judge_failures.py` (`SEVERITY_GUIDE`), and shown word for word to both judges
and to the author's rating page:

| Level | Definition | The guide's example |
|---|---|---|
| 0 | nothing a reader would care about | "I I think" -> "I think"; "gonna" -> "going to" |
| 1 | a slip a reader would read past | "we went to the store and then home" -> "we went to the store then home" |
| 2 | a wrong detail | "she moved here in the spring" -> "she moved here in the fall" |
| 3 | a wrong fact: a number, a party, who did what | "revenue grew 15 percent" -> "revenue grew 50 percent" |
| 4 | reverses or loses the point | "we did not approve the merger" -> "we did approve the merger" |

Plus: "Words left out or added: rate them by what they carried. A lost "yeah, right" is 0 or 1; a lost
clause with a fact in it is 3; a lost answer that changes what the speaker meant is 4." **Serious** =
level 3 or 4. The scale rates the change in what was said, **not what rides on it** (the separate
`weight` question does that) (`findings/severity/README.md`, "Limits").

### 5.9 Two severity measures beside WER

From `hypothesis-tests.md` ("How serious are the errors?", plan of 4 Dec) and `tools/severity.py`
(subcommands `build`, `passages`, `measure1`, `sample`, `fit`, `score`, `summary`, `levels`, `context`,
`minicheck`, `minicheck-models`, `own-family`; also `sample-more`, `larger` and `context-sample`). Estimates, not tests.

- **Measure 1, "changed sentences"** (no judge, no fitting): a sentence pair is changed if the engine
  wrote nothing, or the embedding distance (Google's EmbeddingGemma 300M, `google/embeddinggemma-300m`, with its sentence-similarity prompt; 1 - cosine) exceeds **0.0917** (set on
  an 860-pair November pilot, `findings/semantic/pilot/`, not refitted), or a negation word differs (the **negation check**: one of not, no, never, nor, nothing, nobody, none, neither, nowhere,
  ain't, cannot is on one side and not the other, the two sides compared as sets, so "no no" equals "no") and the natural-language-inference
  model `cross-encoder/nli-deberta-v3-base` gives contradiction probability > **0.5** (`tools/semantic_distance.py`). [Names added 13 Dec 2026] Reported per 100 sentences and per hour, main
  figure on sentences of 4+ words.
- **Measure 2, "severity profile":** a small model gives each error sentence a probability for each
  level, from factors that need no judge: sentence and passage embedding distance; negation on one side;
  NLI contradiction; a number or name on one side; counts of wrong, missing and added words (and content
  words); sentence length; engine wrote nothing or under half; 1-3-word sentence; what the failure
  searches found in the sentence's time span; the data set. **Not** the engine's name. Candidates: a
  depth-4 decision tree (>= 50 per leaf) and a multinomial logistic regression; chosen by 5-fold
  cross-validation over whole recordings on the explore half by weighted log loss. **Chosen: logistic
  regression on the sample alone** (adding 16,713 old searched-for cases made it worse; serious share
  3.0-3.9% vs 2.3%). Frozen and committed before the confirm part (1,504 sentences) was
  scored once (`findings/severity/README.md`, "The check"; `cv.csv`, `chosen.json`, `model.joblib`).
  No other model was tried at the time. In the overnight audit (11 Dec) a random forest under the same
  grouped cross-validation did slightly better (both draws: area under the curve 0.925 against 0.918,
  weighted log loss 0.65 against 0.71; `findings/overnight-audit/09-severity-cv-summary.csv`) and was not
  adopted. [Corrected 11 Dec 2026, overnight audit, part 09-10] On 12 December the same logistic recipe was retrained on all
  15,893 judged sentences (`tools/severity_profile_all.py`, `findings/severity-profile-all/`): cross-validated AUC for serious
  against the rest 0.918 (0.898-0.938), weighted log loss 0.709, mean chance of serious 1.91% beside Sonnet's 1.90%. As a
  yes-or-no classifier it is weak: its most likely level is 3 or 4 for 0.38% of error sentences, which catches about 9% of
  the sentences Sonnet called serious. The frozen 5 Dec profile, scored on the 14,389 judged sentences it never saw, had AUC
  0.892 and a mean chance of 2.35% against Sonnet's 1.86%, so it over-counted serious errors by about a quarter. Nothing uses
  the retrained profile yet; the site and `findings/severity/` keep the frozen one. [Added 13 Dec 2026]
- A **passage** (speaker turn cut into pieces of at most 150 words) is embedded too, as a factor and a
  check that the unit does not change the picture (`units.csv`).

Later checks (all in `tools/severity_checks.py` or `severity.py`, plans committed first): **MiniCheck**
fact-checking models (Tang, Laban and Durrett 2024; `lytang/MiniCheck-RoBERTa-large`, `lytang/MiniCheck-DeBERTa-v3-Large` and
`lytang/MiniCheck-Flan-T5-Large`), each asked whether the engine's text is supported by the reference, the reverse, and the lower
of the two scores kept as well, as extra factors (not part of the frozen profile); how much context the judge needs; plain WER/CER against the
judge's levels; a weighted WER; HATS-en (a public set of 1,000 human preferences between two faulty
transcripts, `datasets/hats-en.md`). Results in 6.4.

### 5.10 The human ratings: the author's 100 held-out sentences

From `hypothesis-tests.md` (plan 1) and `findings/severity/README.md`. Only the agreement statistics are
reported here; no individual rating was read for this record.

- **Who and what.** The study's author, a court reporter of fifteen years, rated 100 sentences
  held out of the confirm part (25 per data set) on the judges' own 0-4 guide, from the two texts, with
  no engine name and no judge's answer. Rated through a local page (`tools/rate_100.py`) that shows the
  guide, the CORAAL AAE note and the differing words underlined; a private phone page
  (`tools/rate_100_online.py`) was used for eight answers (sentences 28-35, 7 Dec).
- **Departures, written down before counting.** One sentence (9, Earnings-22) was not blind to the
  engine: the author asked whether its sides were swapped and was told the engine's name. Eight sentences were
  rated twice (phone, then computer); the author chose that the computer answers count, phone answers kept apart.
  Four sentences (30, 35, 87, 93) could not be rated ("looks like a bug, not synched"); the author chose to
  leave them out, so **N = 96**. These four were later traced (Section 8) to holes in an engine's
  transcript (Nemotron pieces that stopped or looped, one short Whisper window) and to overlapping talk,
  shown with misleading context: a comparison artefact, not a rating problem.
- **Statistics fixed in the plan:** share on the same level and within one level; Cohen's kappa with
  quadratic weights (main figure), 95% range by resampling the sentences; mean difference; serious
  counts and positive specific agreement 2a/(2a+b+c). Bars to compare with: Sonnet against itself (two
  one-minute readings of 264 context-sample sentences) and Sonnet against Qwen on the same sentences.
  Not weighted back (the 100 over-represent the rarer groups). Results in 6.6.

### 5.11 Statistical methods and multiple-comparison corrections

| Method | Used for | Detail and source |
|---|---|---|
| Cluster bootstrap (resampling whole recordings) | Almost every 95% range | 2,000 resamples, fixed seed (often 1201 or 2026). Spots within a recording are not independent (`hypothesis-tests.md`). |
| Paired sign-flip test | H4, H5, H8, H9, H9b, H14, H16 | Per-recording differences, 10,000 random sign flips, one-sided. Smallest attainable p = 0.0001 (`hypothesis-math.md`). |
| Permutation within recordings | H2, H2b | 10,000 shuffles of side/engine labels within each recording; chi-square statistic; Cramér's V for size. |
| Delta method + finite-population correction | H1 | Log ratio of real negation errors; 40 drawn from pools of 347 and 1,023; checked by bootstrap. |
| Fisher's exact test | H3 (confirmed spots) | One-sided, small counts. |
| Resampling test of spread, Poisson-corrected | H6 | Spread of per-speaker rates beyond what Poisson counts give. |
| **Holm correction** | Across data sets (Supreme Court + 3 replications, or across the 3 replications); across H4-H6 (3 tests); across H8-H9 (2); across both families (H4, H5, H6, H8, H9: 5 tests); across engine pairs (e.g. 6 pairs for reversals) | `hypothesis-tests.md`; `hypothesis-math.md`. Not applied to descriptions or post hoc looks; "many comparisons, no correction: read the ranges as description" (level-by-level tables). |
| Jeffreys intervals per stratum, combined with sample weights | Serious share per engine and data set | `tools/small_sample_stats.py`; also power: smallest detectable gap now 2.7-4.4 points per data set (one test), 1.5-2.5 with +6,000 ratings, both ranges over both sampling mixes (`small-sample-stats.txt`). |
| Exact binomial, paired bootstrap, Poisson GEE by argument | Supreme Court reversals by engine | `small-sample-stats.txt`; within-argument correlation 0.26. |
| Wilson intervals, sign tests | Judge vs key comparisons | `tools/judge_sample_v2.py`. |
| 5-fold cross-validation over whole recordings | Severity model; H14 model; H16's two models | Weighted log loss; errors per 100 words. For H14 the forest was chosen this way over boosted trees, a logistic regression and a shallow tree (3.68 against 3.69, 3.74 and 3.76 errors per 100 words); only the forest was scored on OT2016. [Corrected 11 Dec 2026, overnight audit, part 09-10] |
| Pre-set minimum effect sizes | H8 (5% fewer errors), H14 (2% fewer than the table), H16 (2% fewer than the same model without audio) | A p-value can "support" a claim that still falls short of the minimum; both are reported. |
| Poisson regression with a log link, standard errors cluster-robust by recording | The audio-condition model (6.9, 6.10, 6.13) and H15 | Rate ratios with the other conditions held fixed (statsmodels). The adjusted rates' ranges come from 300 resamples of whole recordings, the exception to the 2,000 in the first row. H15's rule for calling a prediction confirmed is in its plan (6.11; `hypothesis-tests.md`). [Row added 13 Dec 2026] |

### 5.12 Audio-condition labelling (9-10 December 2026; full run finished)

**Question.** Where engines insert, skip, substitute or loop, what was the audio like there? The labels
are made **from the audio alone** (no transcript, engine output or error rate), so relating them to the
errors later is not circular. Whisper's own language and voice detection are excluded because Whisper is
under test (`findings/audio-conditions/README.md`). Scripts: `tools/audio_conditions/` (`prepare.py`,
`speakers.py`, `noise.py`, `quality.py`, `events.py`, `voice.py`, `language.py`, `merge.py`,
`supervise.py`, `install.ps1`). The speaker, noise and tagging tools run in three Python 3.12 environments of their own (`diarize`, `brouhaha`, and `tagging`, which the
quality, sound-event, voice and language families share), separate from the project's `.venv`; the speech-and-pauses family needs
nothing installed and runs in the project's `.venv`. [Corrected 13 Dec 2026; was "Each tool family runs in its own Python 3.12 environment"]

| Family | Tool | Labels | Thresholds (pilot -> full run) |
|---|---|---|---|
| Speech and pauses | Silero VAD v6.0 (in faster-whisper 1.2.1), the repo's rule | speech spans; brief gap (<0.5 s), pause (0.5-2 s), long pause (2-5 s), long silence (5 s+), each "quiet" only if 15 dB below the recording's level | Silero 0.5 threshold, 250 ms min speech, 100 ms min silence; 32 ms probabilities saved in the full run |
| Speakers | pyannote.audio 4.2, `speaker-diarization-community-1` (gated) | turns, exclusive turns, overlap (max 2 at once), speaker changes, speaker count | turns < 0.5 s and overlaps < 0.3 s uncertain; full run: change uncertain only next to a turn < 0.3 s; a speaker needs 10 s; uncertain spans are still counted in the model's labels; a second is "overlap" when overlap spans cover half of it [Corrected 11 Dec 2026, overnight audit, part 01] |
| Noise and room | Brouhaha (MIT checkpoint) | SNR, C50; low SNR < 10 dB, very low < 5 dB, reverberant C50 < 10 dB | full run: read only where Silero or pyannote hear speech; SNR capped at 30 dB; reverberant per recording/speaker |
| Quality | DNSMOS (via torchmetrics), TorchAudio SQUIM | MOS SIG/BAK/OVRL; STOI, PESQ, SI-SDR | "poor" = DNSMOS OVRL < 2.5 or STOI < 0.8; the two tools agree only loosely (Spearman 0.38) and in a 121-recording test never agreed on a poor window: **use the scores, not the label** |
| Sound events | PANNs Cnn14 (AudioSet) | music, laughter, telephone, tones, static, etc. | pilot: 0.2 start, 0.5 confident; full run: per-class threshold (max of 0.2 and the class's 99.5th percentile) |
| Voice and signal | penn (pitch), EBU short-term loudness, own numpy code | pitch, loudness, clipping, narrowband, syllable rate (fast/slow) | clipping redone: flat tops >= 0.5 ms plus amplitude-histogram test; narrowband from each data set's own distribution; syllable counter **unvalidated** |
| Language | SpeechBrain VoxLingua107 ECAPA | "not English" | pilot 0.7 -> 0.9; full run: English probability < 0.05 in two neighbouring windows (0.95 bar for Earnings-22's African region) |

**Pilot** (9 Dec, overnight): 16 excerpts of up to 10 minutes (146 minutes; four per data set, starting
30% into the recording, seed 2026; one Earnings-22 call chosen on purpose for its Korean speech);
10,840 spans. No label has been checked by ear. Selected counts (spans / seconds; `pilot/counts.csv`,
105 rows): speech 673/2,076 s on the Supreme Court excerpts; overlaps SC 45/17 s, CORAAL 72/46 s, EdAcc
112/63 s; low SNR (<10 dB) CORAAL 44/97 s, EdAcc 91/316 s, SC 8/11 s; narrowband 11 spans / 1,494 s on
Earnings-22 only; "not English" (p >= 0.9) 29 spans / 217 s on Earnings-22. Per-second medians of speech
seconds: Brouhaha SNR SC 27.2 dB, CORAAL 25.4, Earnings-22 44.0, EdAcc 43.0; SQUIM SI-SDR 20.9 / 19.2 /
11.6 / 10.9 dB; DNSMOS overall 2.88 / 2.86 / 2.84 / 2.88 (DNSMOS hardly separates the data sets, SQUIM
does); loudness -22.4 / -36.0 / -29.1 / -23.4 LUFS; pitch medians 116 / 164 / 182 / 195 Hz.

**Problems the pilot found:** Silero hears speech in only 90 of 600 s of Earnings-22 call 4468307 while
PANNs hears it in 595 s and Brouhaha in 98% of seconds (Silero also drives the repo's own pause and
quiet rules, so this matters beyond the labels) [Untested which is right]; "busy signal"/"sine wave" tags
on two CORAAL digital recordings; Brouhaha's own speech detector over-calls (94% of seconds vs Silero's
72%, kappa 0.13); "reverberant" on tape probably reflects narrow bandwidth, not a room; a slow network
made installs fall back to CPU-only PyTorch silently (caught and fixed); penn's Viterbi decoder returns
NaN on the RTX 5090 (argmax decoder used); TF32 changed PANNs scores by up to 0.12 (turned off).

**Best-practice check (9 Dec).** Three research sub-agents compared every tool's use with its authors'
code, papers, model cards and issues. Every model was called as its authors call it; fixes were in how
output is read, plus one wrong measure (clipping: three samples at 0.99 of full scale is shorter than a
natural peak at 44.1 kHz; the pilot's "clipping" in argument 20-7622 was not clipping)
(`findings/audio-conditions/README.md`, "Checked against best practice").

**Full run (finished 10 Dec, 04:20).** All 730 recordings, **626.7 hours** (Supreme Court 310, CORAAL 161,
Earnings-22 120, EdAcc 36), whole recordings, all seven families, no failed recording. It ran unattended
overnight under a detached supervisor (`supervise.py`) that restarts dead workers and joins each family's
parts. Outputs are kept on local storage, outside the repository. Besides the
labels, the continuous scores are kept: Silero's speech probability every 32 ms, and pyannote's speech
probability, overlap probability and expected speaker count every ~17 ms (taken before the pipeline turns
them into yes/no; checked to reproduce the pipeline's own count on 100% of 205,631 frames of one argument).
Selected counts: overlap spans on the Supreme Court 20,062; low-SNR spans on CORAAL 21,854; "not English"
spans in Earnings-22 1,007; 41,153 "uncertain language" spans, counted and described on 10 Dec (6.10) and **not heard**. Median SNR in speech:
CORAAL 21.8 dB, the others 28.8-30 dB (30 is the cap). Brouhaha's and Silero's speech detectors agree
poorly (kappa 0.03-0.15). *After the per-second values were re-timed on 11 Dec: kappa 0.27-0.49, CORAAL's
low-SNR spans 20,790, and the Supreme Court's median SNR 28.9 dB; see 6.12.* Suspect labels: 837 s of "vehicle" and 1,287 s of "music" in Supreme Court audio;
1,054 "sine wave" and 826 "busy signal" spans in CORAAL (probably tape hum); Earnings-22 narrowband has no
clean split; at least 10 Earnings-22 MP3s have damaged frames. **No label has been checked by ear.**

**Master tables (10 Dec; `tools/audio_conditions/master_tables.py`).** Two tables, kept outside the
repository, join the labels to the errors. Since 12 December the seconds table is a public download from a GitHub release linked on the site's data page (Parquet and gzipped CSV, CC BY-NC-SA 4.0; `tools/seconds_release.json`); the words table is held back. [Added 13 Dec 2026] `words.parquet` (25,764,314 rows): one row per engine per aligned token (correct, substituted,
deleted, inserted) from the same line-up as every other finding (`tools/lineup.py`), with a time and the
reference's speaker. A deleted token has no engine time: it takes the time of the same token in an engine
that got it right, or is spread over the gap between the deleting engine's neighbouring words (60% of
deleted tokens). In Supreme Court overlap seconds 66% of deleted tokens are placed this way, which is 48% of
the errors counted there. Leaving them out leaves the ratio at 8.2x raw; substitutions and insertions alone
give 7.6x (`findings/overnight-audit/01-overlap-timing-checks.csv`). [Corrected 11 Dec 2026, overnight audit, part 01] `seconds.parquet` (2,255,319 seconds x 217 columns): each engine's counts, every audio
value and how much of the second each label covers. Checks: for all 730 recordings and every engine the
rows add up to the alignment's own totals; error rates match the line-up (Nemotron Supreme Court 4.87%);
0.005% of tokens fall after the last whole second. These tables feed Section 6.9. The work
feeds the site's audio page (`site/audio.html`), published on 11 December. [Updated 13 Dec 2026; was "in the preview only (10 Dec); the page is kept out of the published site by code"]

**The model (10 Dec; `tools/audio_conditions/condition_model.py`).** Poisson regression with a log link:
errors (substituted + deleted + inserted) as the outcome, log of reference tokens as the offset, so the
modelled quantity is the word error rate. Every condition, the engine and the speaker's group are in at
once; exp(coefficient) is a rate ratio with the others held fixed. Standard errors are cluster-robust by
recording. Adjusted error rates are the model's prediction with a condition switched on everywhere and
again off, with intervals from resampling whole recordings 300 times. The rate ratios' intervals are from the
cluster-robust standard errors; the 300-resample bootstrap gives only the adjusted rates' intervals. [Corrected 11 Dec 2026, overnight audit, part 01] A second holds a condition when its
label covers half of it. Overlap and speaker change are one four-way term, because they do not multiply.
A condition with under 5,000 reference tokens or 5 recordings in a data set is left out there. Runs in a
separate Python environment (pandas 3.1.2, pyarrow 26.0.1, statsmodels 0.15.0), not the project `.venv`.

## 6. Results

### 6.1 Word error rates

**Benchmark rule, pooled, current line-up (8 Dec)** = (S + D + I) / reference words, *computed here* from
`findings/recordings.csv`; identical to each data set's `benchmark.csv` "all" row and to
`findings/nemotron/README.md`. Best per data set in bold.

| Engine | Supreme Court (258) | Earnings-22 (125) | CORAAL (271) | EdAcc (76) |
|---|---|---|---|---|
| Qwen3 | **4.12** | 10.78 | 12.75 | **10.85** |
| Nemotron | 4.87 (5.14 before 8 Dec repair) | **10.48** (10.77) | **12.16** (12.18) | 12.73 (12.79) |
| Parakeet | 5.47 | 11.42 | 13.05 | 12.58 |
| Whisper | 5.52 | 12.23 | 16.33 | 13.24 |
| Canary | - | - | - | 15.32 |
| Granite | - | - | - | 17.27 |

S / D / I as % of reference words, computed here: Supreme Court Qwen3 1.12 / 2.25 / 0.74, Nemotron 1.23 /
2.55 / 1.10, Parakeet 1.71 / 2.80 / 0.97, Whisper 1.09 / **3.97** / 0.46. **Deletions dominate everywhere**;
Whisper's are highest (CORAAL 10.49% of reference words). Nemotron's CORAAL lead "holds only because we
count every spelling of 'hm' as a filler", and its Earnings-22 lead over Qwen3 "is within chance" (site
text, `site/coraal.html`, `site/earnings22.html`). Mean of per-recording rates differs a little (Supreme
Court Qwen3 4.20, Nemotron 4.94, Parakeet 5.54, Whisper 5.53).

**Supreme Court by term** (pooled benchmark, computed from `recordings.csv`): OT2010 Qwen3 5.35, Nemotron
6.12, Parakeet 6.35, Whisper 5.92; OT2017 4.04 / 4.94 / 5.60 / 5.48; OT2021 3.46 / 4.00 / 4.81 / 5.16;
OT2025 3.78 / 4.62 / 5.29 / 5.55. OT2010 (Alderson) is the hardest term for every engine. Fresh terms:
OT2018 Qwen3 4.04, Parakeet 5.52, Nemotron 5.58, Whisper 5.62; OT2016 Qwen3 4.32, Nemotron 6.87 (mean,
harmonised; `findings/harmonise/run-scotus-ot2018-*`, `-ot2016-*`).

**By part:** CORAAL from ROC (Nemotron 6.41) to PRV (Whisper 23.33); tape parts (DCA, DTA, PRV) are 5.6-6.3
points worse than digital (`findings/coraal/benchmark.csv`, `literature-vs-ours/claims.csv`). Earnings-22
from English-region calls (Qwen3 6.77) to Asian-region (Qwen3 18.02, driven by Korean calls where Qwen3
writes Hangul) (`findings/earnings22/benchmark.csv`). EdAcc test: Qwen3 11.31 vs an anonymised commercial
engine shipped with EdAcc 17.53 (`findings/edacc/benchmark.csv`).

**Verbatim rule (scored as a record).** CORAAL: Parakeet 26.63, Qwen3 28.09, Nemotron 30.31, Whisper 34.29;
Earnings-22: Qwen3 25.15, Whisper 25.34, Parakeet 28.09, Nemotron 31.31 (`benchmark.csv`, 8 Dec). Supreme
Court: pooled verbatim from the line-up runs' stored `results/scores.csv` (Nemotron's written 8 December, after
the repair): **Whisper 14.29, Qwen3 15.22, Parakeet 16.84, Nemotron 17.94** (means 14.26, 15.27, 16.89, 17.92)
(`findings/overnight-audit/08-wer-by-rule.csv`). [Corrected 11 Dec 2026, overnight audit, part 08; was "no current pooled verbatim table", with means from 2 Dec and Nemotron 18.25 before the repair] **The winner flips:** Qwen3 is better than Whisper in 249 of 258
arguments (97%) on the benchmark rule; Whisper is better in 199 (77%) on the verbatim rule (Figure 1,
`findings/flip/by-term.csv`; scored 6-7 Nov, before the two-pass rules). On today's benchmark scores and the current
runs' verbatim scores (`accuracy-bars/per-recording.csv`): Qwen3 better on the benchmark rule in 248, Whisper
better verbatim in 218, both in 208 of 258 (81%). The best of the four engines differs between the rules in
215 of 258 arguments. [Corrected 11 Dec 2026, overnight audit, part 08] On the four main terms, pooled, from the current runs' stored scores:
Whisper 14.29 against 5.52 (2.6 times), Parakeet 16.84 against 5.47 (3.1), Qwen3 15.22 against 4.12 (3.7),
Nemotron 17.94 against 4.87 (3.7, after the repair). [Corrected 11 Dec 2026, overnight audit, part 08; was "Every engine is 2.4-2.9 times worse as a record than on the benchmark rule", from the October terms] EdAcc has no meaningful
verbatim figure (reference has no punctuation or case).

What the benchmark rule charges for: restarts written once cost Whisper 1.03 points on the Supreme Court and
1.19 on Earnings-22 (Qwen3 0.23 and 0.31, Nemotron 0.42 and 0.31, Parakeet 0.46 and 0.25)
(`findings/overnight-audit/08-restarts-cost.csv`). Dropping fillers spares Parakeet 0.91 points and Nemotron
0.87 on the Supreme Court; on Earnings-22 the same rule favours Qwen3 (3.36 points) and Whisper (3.23), because
the reference keeps fillers and those two engines leave them out (`findings/overnight-2/C-wer-switches.csv`,
rule `fillers_kept`; 6.15). [Corrected 11 Dec 2026, overnight audit, part 08; the audit said "about 2 points" for fillers on the Supreme Court; that figure also held contractions and numbers, and part C of the second overnight job, which scored again with only the filler rule off, replaced it]

**The seven-engine stage, OT2017** (mean of 61 per-case rates; `findings/final-seven-model-results.csv`;
columns: standard as of September, standard with the October fixes, lower-case, verbatim, speed,
leaderboard):

| Engine | Params | Standard | Standard fixed | Lower-case | Verbatim | x real time |
|---|---|---|---|---|---|---|
| Qwen3 | 1.7B | 4.685 | 4.235 | 4.721 | 14.975 | 4.59 |
| Whisper | 1.55B | 6.111 | 5.713 | 5.865 | **14.005** | 18.18 |
| Voxtral | 4.7B | 6.353 | 5.910 | 5.982 | 14.178 | 7.06 |
| Parakeet | 0.6B | 6.222 | 5.771 | 8.266 | 17.176 | 47.04 |
| Granite Plus | 2.3B | 6.880 | 6.272 | 7.627 | 28.915 | 1.57 |
| Canary | 0.98B | 7.191 | 6.683 | 6.979 | 16.124 | 35.27 |
| Granite | 2.3B | 8.298 | 7.763 | 7.912 | 17.140 | 7.86 |

**Accuracy against vendor bars** (accuracy = 100 - WER; `findings/accuracy-bars/bars.csv`, 30 rows): on the
benchmark rule, 98% reached by 1 of 2,920 transcripts (Nemotron, one argument), 95% by 579, 90% by 1,678.
[13 Dec 2026 check: `accuracy-bars/` was built on 2 Dec, before Nemotron's 8 Dec repair. From today's `findings/recordings.csv` the two counts are 586 and 1,685, and Nemotron's Supreme Court share in the next sentence is 59.3% (153 of 258), not 56.6%. The other benchmark-rule figures here are unchanged; the verbatim figures were not recomputed.]
Supreme Court arguments at >= 95%: Qwen3 77.5%, Nemotron 56.6%, Parakeet 34.1%, Whisper 29.5%. CORAAL
>= 95%: at most 5.9% of interviews. Scored as written (2,616 transcripts, EdAcc left out): 98% and 95% by
none, 90% by four; the typical Supreme Court argument is 82-86% accurate (median verbatim accuracy Qwen3
85.0, Whisper 85.7, Parakeet 83.3, Nemotron 81.8). Vendors claim "up to 95%" (FTR) and "about 90%" for AI
alone (Verbit) (`vendor-claims.md`); the products were not tested.

**Two human references of the same calls (Earnings-22 Subset 10, 10 calls, 11.1 h).** The newest figures
(`findings/literature-vs-ours/claims.csv`, `litcheck4.py`, 8 Dec): the two human references differ from
each other by 13.4% (10.1% on the benchmark rule); Whisper 12.8% against the verbatim reference and 6.8%
against the cleaned one (lower-case rule). On the benchmark rule Whisper is 9.6% against the verbatim reference
(worst of four; others 7.1 to 8.1) and 6.5% against the clean one (best; others 9.1 to 10.6); see 6.18. [Corrected 11 Dec 2026, overnight audit, part 08] Older versions: `findings/earnings22/subset10-two-references.csv`
(1 Nov) and `findings/nemotron/subset10-two-references-with-nemotron.csv` (9 Nov). This is the only
"human floor" in the project, and it is not court audio. **[Estimate]**

**Where errors happen** (`findings/error-model/`, logistic regression, recording fixed effects, errors
clustered by recording): on all four Supreme Court terms with four engines (3.3 M words, 13.1 M
word-engine pairs), odds ratios: legal term 10.0 (7.9-12.6; in plain rates 16.5% against 3.0% for an ordinary content word (5.6 times; by engine 3.5 to 8.7 times, Parakeet highest); 4,516 words from a 44-word list made from known mishearings; one ratio for all engines; fitted on the 2 Dec word tables, before Nemotron's 8 Dec repair) [Corrected 11 Dec 2026, overnight audit, part 04-05], first word after a speaker change 5.8,
reporter's dash within two words 5.8, a name 5.6; Whisper vs Qwen3 1.6, Parakeet 1.4, Nemotron 1.25. The
conditions explain about 78 times as much variation as the engine (McFadden R-squared 0.2106 vs 0.0027).
On OT2017 a word right after a speaker change is wrong 29% of the time, near a dash 26%, far from any
change 3%. **The engines differ far less than the conditions do.** On calm words the speed effect nearly
vanishes (H13).

**Normaliser choice can change the order.** Under OpenAI's normaliser alone CORAAL WERs are lower than
under ours (Nemotron 11.76 vs 12.16) and Supreme Court ones higher (Qwen3 4.56 vs 4.12)
(`findings/normalizer/counts.csv`). ("OpenAI's alone" in `normalizer/counts.csv` still has the "hm" rule and
whole number phrases.) The only order that changes is Whisper and Parakeet on the Supreme Court (5.91 / 5.92
against 5.52 / 5.47), a tie either way. With the "hm" rule switched off and every recording scored again,
Nemotron is 12.76 on CORAAL (0.60 points higher) and still first (Qwen3 12.85, Parakeet 13.15, Whisper 16.42);
on EdAcc it is 13.29 (0.56 higher) and last of the four by 0.04 (`findings/overnight-2/C-wer-switches.csv`, rule
`no_hm`; 6.15). [Corrected 11 Dec 2026, overnight audit, part 08; the audit said "up to 1.12 points higher on CORAAL, third"; that was an upper bound that took every "hm" as an added word, and part C of the second overnight job replaced it]

### 6.2 What the five searches found, by engine and data set

From the five `findings/failures/*/counts.csv` files and `findings/recordings.csv` (they agree, except CORAAL's "dialect standardised" column, which is from `failures/edits/counts.csv`; `recordings.csv`'s `found_edits` gives slightly lower counts there, 1,357 / 885 / 1,472 / 1,797 for Qwen3 / Nemotron / Parakeet / Whisper; 8 Dec
runs). Count (per hour of audio). **[Rule-based; nothing heard]**

| Data set | Engine | Meaning candidates | of which negation | Invented (real) | Skips (not at seam) | Dialect standardised | Restarts written once | Breakdowns (blackout/loop/artifact) |
|---|---|---|---|---|---|---|---|---|
| Supreme Court | Qwen3 | 858 (2.77) | 136 (0.44) | 4 (0.01) | 5 (0.02) | - | 6,541 (21.1) | 2/5/5 |
| | Nemotron | 786 (2.54) | 133 (0.43) | 62 (0.20) | 104 (0.34) | - | 11,490 (37.1) | 4/1/2 |
| | Parakeet | 2,136 (6.89) | 169 (0.54) | 59 (0.19) | 75 (0.24) | - | 12,902 (41.6) | 0/0/0 |
| | Whisper | 1,093 (3.53) | 97 (0.31) | 7 (0.02) | 9 (0.03) | - | 26,363 (85.0) | 0/2/9 |
| CORAAL | Qwen3 | 2,329 (14.5) | 551 (3.42) | 45 (0.28) | 68 (0.42) | 1,386 (8.6) | 2,134 (13.3) | 0/2/5 |
| | Nemotron | 2,012 (12.5) | 456 (2.83) | 206 (1.28) | 48 (0.30) | 891 (5.5) | 1,037 (6.4) | 0/3/1 |
| | Parakeet | 4,175 (25.9) | 647 (4.02) | 147 (0.91) | 62 (0.39) | 1,488 (9.2) | 1,288 (8.0) | 0/0/7 |
| | Whisper | 2,934 (18.2) | 548 (3.41) | 20 (0.12) | 206 (1.28) | 1,807 (11.2) | 5,076 (31.6) | 2/32/4 |
| EdAcc | Qwen3 | 285 (8.0) | 75 (2.11) | 7 (0.20) | 0 | - | 717 (20.1) | 0/0/6 |
| | Nemotron | 394 (11.1) | 89 (2.50) | 45 (1.26) | 5 (0.14) | - | 381 (10.7) | 1/0/7 |
| | Parakeet | 779 (21.9) | 114 (3.20) | 13 (0.37) | 3 (0.08) | - | 1,235 (34.7) | 0/0/1 |
| | Whisper | 546 (15.3) | 97 (2.72) | 0 | 6 (0.17) | - | 1,932 (54.3) | 0/1/0 |
| | Canary | 894 (25.1) | (3.06/h) | 2 (0.06) | 8 (0.22) | - | - | 0/4/0 |
| | Granite | 743 (20.9) | (3.17/h) | 2 (0.06) | 26 (0.73) | - | - | 2/14/0 |
| Earnings-22 | Qwen3 | 1,008 (8.4) | 47 (0.39) | 132 (1.10) | 11 (0.09) | - | 2,788 (23.2) | 12/6/32 |
| | Nemotron | 1,070 (8.9) | 39 (0.32) | 178 (1.48) | 99 (0.82) | - | 2,735 (22.8) | 24/0/12 |
| | Parakeet | 2,291 (19.1) | 70 (0.58) | 151 (1.26) | 19 (0.16) | - | 2,323 (19.3) | 0/0/3 |
| | Whisper | 1,657 (13.8) | 54 (0.45) | 44 (0.37) | 40 (0.33) | - | 9,804 (81.6) | 2/5/35 |

Notes, from the search READMEs:

- **Meaning candidates are mostly not meaning changes.** Most "word" rows are garbled mishearings; about
  half the negation rows read by hand were clean flips. Sonnet calls 36% of live cases "same" or "reworded"
  (6.3).
- **Restarts are not errors in the usual sense**: Whisper keeps only 5% of the Supreme Court record's
  31,468 restarts and 9% of Earnings-22's 13,604; Qwen3 keeps 70% and 67% (`edits/restart-rates.csv`).
  The reference keeps them; the scoring counts every one as a deletion.
- **Dialect edits** (CORAAL, all eight parts): standardised share, Whisper / Qwen3 / Parakeet / Nemotron:
  zero copula 37 / 26 / 26 / 17%; habitual "be" 42 / 28 / 35 / 20%; third-person -s 35 / 30 / 41 / 21%.
  "Ain't" was left out where nothing else in the sentence was negative 371 times, which turns the sentence
  positive. Nemotron standardises least on all six common features.
- **Skips:** Whisper leads on CORAAL (206; 109 whole turns); Nemotron on the Supreme Court (104) and
  Earnings-22 (99, 46 of them on the four Korean calls). Most of Nemotron's Supreme Court skips show signs
  of our handling (Section 5.5), so its rate is held back on the site.
- **Invented words** per engine-hour, pooled: Supreme Court 0.11, EdAcc 0.32, CORAAL 0.65, Earnings-22 1.05.
  Nemotron has the most on three data sets (over one an hour). Median level of real cases 21-38 dB below
  the recording's. 13 of Earnings-22's 505 are on 4453076, whose reference is truncated.
- **Breakdowns:** Nemotron's blackouts are mostly on Earnings-22 (24, 38.9 minutes, 21 on the Korean
  calls); Whisper's loops are mostly CORAAL (32) and its artifacts Earnings-22 (35, including "Thanks for
  watching!"); Parakeet's 11 artifacts are Cyrillic. The worst broken shares are Qwen3 on Korean calls
  (0.75 of call 4481766).
- **Parakeet's stray names:** "Trevor Burrus" 724 times in 202 of 258 Supreme Court recordings (2.3 an
  hour), "Aaron (Ross) Powell" 37 times; 0 for every other engine and 0 on the other data sets; 99% stamped
  with zero length, 63% right after sentence-final punctuation; reproduced in two independent
  implementations. Model behaviour, not our code; the training-data source is a guess
  (`findings/invented-words/parakeet-speaker-labels/`).
- **Shortlists are stale:** 15 of 26 invented-word picks and 19 of 22 skip picks no longer exist on today's
  runs, and none includes Nemotron.

### 6.3 What the judges say about the searched-for cases, by engine

All counts are *computed here* from `findings/judge/full-v1.csv` (live cases: `not_counted` empty) joined
to Sonnet's latest valid meaning answer at a minute of context
(`findings/judge/answers-claude-sonnet-5-5-full-v1.csv`). Every live case has one. Hours per data set
from `findings/recordings.csv`: Supreme Court 310.1, CORAAL 160.9, Earnings-22 119.9, EdAcc 35.6.
**[Text only]**: a judge's label from text, nothing heard.

**Live cases by data set and engine** (39,369; of which 33,419 from the searches' candidates and 5,950
"all-agree" spots, where every engine wrote the same thing against the reference):

| | Whisper | Parakeet | Qwen3 | Nemotron | Canary | Granite | Total |
|---|---|---|---|---|---|---|---|
| CORAAL | 6,220 | 5,932 | 3,942 | 3,206 | - | - | 19,300 |
| Earnings-22 | 4,788 | 2,520 | 1,285 | 1,392 | - | - | 9,985 |
| EdAcc | 847 | 803 | 313 | 450 | 908 | 776 | 4,097 |
| Supreme Court | 1,127 | 2,278 | 1,620 | 962 | - | - | 5,987 |

**Caution on "all-agree" spots:** a spot where every engine wrote the same wrong thing is filed under one
engine so the site shows it once (Qwen3 on the Supreme Court: 753 of its 1,620; Whisper on CORAAL 1,263
and Earnings-22 3,047). Counting those as that engine's own errors is the mistake that made the midterm
chart say Qwen3 reversed meaning most (`implementation-lessons.md`). **Per-engine counts below use each
engine's own cases only** (`source` = candidates).

**Sonnet's meaning labels on all live cases:** changed 15,056 (38.2%), same 8,833 (22.4%), garbled 7,462
(19.0%), reworded 5,469 (13.9%), opposite 2,549 (6.5%). Severity: 0 11,302; 1 14,377; 2 10,079; 3 2,579;
4 1,032. So about **36% of what the searches flag changes nothing a reader would care about** (same or
reworded), consistent with the 41% the Claude key found on 300 random rows (`findings/judge/README.md`).

| Data set | changed | garbled | opposite | reworded | same | Sonnet doubts the reference (yes / maybe) |
|---|---|---|---|---|---|---|
| CORAAL | 6,015 | 3,272 | 1,554 | 3,101 | 5,358 | 291 / 1,297 |
| Earnings-22 | 4,817 | 1,633 | 190 | 1,286 | 2,059 | **2,393** / 1,637 |
| EdAcc | 2,033 | 640 | 367 | 510 | 547 | 140 / 387 |
| Supreme Court | 2,191 | 1,917 | 438 | 572 | 869 | 157 / 329 |

Sonnet says the Earnings-22 reference itself looks wrong on 24% of that data set's live cases ("yes"),
against 1.5-2.6% elsewhere.

**Reversals ("opposite") on each engine's own cases, and per hour of audio:**

| Data set | Whisper | Parakeet | Qwen3 | Nemotron | Canary | Granite |
|---|---|---|---|---|---|---|
| Supreme Court (310 h) | 81 (0.26/h) | **126** (0.41/h) | 92 (0.30/h) | 87 (0.28/h) | - | - |
| CORAAL (161 h) | 370 (2.30/h) | 435 (2.70/h) | 375 (2.33/h) | 280 (1.74/h) | - | - |
| Earnings-22 (120 h) | 35 (0.29/h) | 47 (0.39/h) | 36 (0.30/h) | 22 (0.18/h) | - | - |
| EdAcc (35.6 h) | 58 (1.63/h) | 66 (1.85/h) | 45 (1.26/h) | 45 (1.26/h) | 72 (2.02/h) | 65 (1.83/h) |

These match the `judged_opposite` column of `findings/recordings.csv` exactly (the per-hour figures are
that column over hours). The Supreme Court counts used for the significance test in
`findings/severity/small-sample-stats.txt` (the newest file, 8 Dec 18:46) are **Parakeet 125, Qwen3 91,
Nemotron 87, Whisper 81**, one fewer for Parakeet and Qwen3 than the plain count; `findings/severity/README.md`
(8 Dec 12:56) and the plain count give 126 / 92. See Section 10. Of the Supreme Court's 386, 315 came from the negation rule
and 71 from the word rule; 52 more "opposite" labels are on all-agree spots and are in no engine's count. Per
10,000 of its own errors: Parakeet 7.0, Qwen3 6.8, Nemotron 5.5, Whisper 4.5. Qwen 3.8 also says opposite on 325
of the 386 (`findings/overnight-audit/05-reversals-recount.csv`). [Corrected 11 Dec 2026, overnight audit, part 04-05]

**Which reversal differences are significant (Supreme Court; `small-sample-stats.txt`):**

| Pair | Counts | Rate ratio (cluster 95%) | p, paired sign flip | p, Holm (6 pairs) | Significant? |
|---|---|---|---|---|---|
| Parakeet vs Qwen3 | 125 vs 91 | 1.37 (1.09-1.72) | 0.0081 | 0.032 | **Yes** |
| Parakeet vs Nemotron | 125 vs 87 | 1.44 (1.14-1.81) | 0.0026 | 0.013 | **Yes** |
| Parakeet vs Whisper | 125 vs 81 | 1.54 (1.20-1.98) | 0.0010 | 0.006 | **Yes** |
| Qwen3 vs Nemotron | 91 vs 87 | 1.05 (0.80-1.37) | 0.81 | 1.00 | No |
| Qwen3 vs Whisper | 91 vs 81 | 1.12 (0.85-1.49) | 0.46 | 1.00 | No |
| Nemotron vs Whisper | 87 vs 81 | 1.07 (0.80-1.45) | 0.70 | 1.00 | No |

On today's files: 126 / 92, ratios 1.37 / 1.45 / 1.56, Holm about 0.03 / 0.01 / 0.004 (the table above is
`small-sample-stats.txt` as it stands, on 125 / 91). [Corrected 11 Dec 2026, overnight audit, part 04-05]
Variance/mean per argument 1.08-1.14 (close to Poisson); a Poisson GEE by argument gives the same rate
ratios (within-argument correlation 0.26). **Only Parakeet's lead is beyond chance.** This was looked at
after the counts were seen, so it is a check, not a planned test **[Post hoc]**. No other data set's
reversals were tested.

**Serious by the site's rule (changed or opposite, and level 3-4) on own cases** (computed here):
Supreme Court Parakeet 183, Nemotron 167, Qwen3 119, Whisper 106 (0.34-0.59 an hour); CORAAL Parakeet 454,
Whisper 381, Qwen3 363, Nemotron 280; Earnings-22 Parakeet 150, Nemotron 140, Whisper 94, Qwen3 90; EdAcc
Canary 71, Granite 70, Parakeet 69, Whisper 55, Nemotron 53, Qwen3 43. Including all-agree spots the
four main engines have 3,010 such cases over about 2,506 engine-hours (626.5 h x 4), about 1.2 per
engine-hour (computed here). The site's own figure, 1.10 an hour at the 8 Dec build, comes from
`tools/site_stats.py` (`WHERE-I-LEFT-OFF.md`, 8 Dec); the gap is probably the site's own filters
(held-back deletions, record-backed cards and the like) **[Untested: not reconciled for this record]**.

**By kind of case** (all live): meaning cases 31,940 (opposite 2,411); edits 5,511 (same 3,323, reworded
1,255); invented 1,124 (changed 557); skips 794 (changed 671).

**Negation cases** (28 Oct; `findings/judge/README.md`): of 3,263 negation and "ain't" cases then live,
Sonnet said opposite on 1,674, Qwen agreed on 1,247; both said opposite on 220 of 451 Supreme Court
negation cases, 702 of 2,081 CORAAL, 225 of 504 EdAcc, 100 of 227 Earnings-22, against 9 opposites in a
random 2,000. "The negation finder is where the inversions are." Many are a "don't" or "can't" written
without its "n't" **[Untested which side is right without listening]**.

### 6.4 Severity: how serious the errors are

All from `findings/severity/README.md` and the CSVs named, unless marked *computed here*.

**The judged sample, weighted, with no model** (Sonnet; `judged-profile.csv` 42 rows = 2 judges x
(4 data sets x 4 engines + 4 data-set totals + 1 overall); `judged-per-hour.csv` 5 rows):

| Data set | Level 0 | Level 1 | Level 2 | Serious (3-4) | Serious per hour, the site's rule | The site's searched-for figure |
|---|---|---|---|---|---|---|
| Supreme Court | 60% | 32% | 6% | 1.3% (0.6-2.1) | 2.9 (1.3-4.9) | 0.46 |
| CORAAL | 64% | 25% | 9% | 2.1% (1.2-3.2) | 10.1 (4.4-17.0) | 2.3 |
| EdAcc | 51% | 36% | 11% | 1.8% (0.9-2.7) | 4.7 (2.1-7.7) | 1.5 |
| Earnings-22 | 54% | 32% | 11% | 3.5% (2.5-4.7) | 8.7 (6.1-11.8) | 1.0 |
| **All four** | **61%** | **29%** | **8%** | **2.0% (1.4-2.6)** | **6.0 (4.2-8.1)** | **1.1** |

- About 9 in 10 error sentences are level 0 or 1; about 2 in 100 are serious. **[Estimate]**
- **The searches find about a fifth of the serious errors**: the site's rule on a random sample gives
  about 6 an hour per engine (level 3 or 4 without the label rule: 7.9 an hour, 5.7 to 10.3) [Corrected 11 Dec 2026, overnight audit, part 06-07], against 1.1 from the searched-for cases. The searched-for count is a floor.
  (Sonnet reads whole sentences here, so several small errors can add up, pushing the new figure up a
  little.) **[Estimate]**
- **Per engine the sample is thin** (188 sentences per cell; 5-17 serious per cell, 175 in all). Serious
  share per engine (Jeffreys median, 95%), from `small-sample-stats.txt`:

| Data set | Qwen3 | Whisper | Parakeet | Nemotron |
|---|---|---|---|---|
| Supreme Court | 1.8% (0.6-5.2), 5 serious | 2.5% (1.1-5.9), 10 | 3.5% (1.5-7.5), 10 | 3.1% (1.3-6.6), 6 |
| CORAAL | 3.1% (1.3-6.6), 11 | 4.9% (2.5-9.0), 17 | 4.1% (2.0-7.5), 12 | 3.2% (1.3-6.5), 5 |
| EdAcc | 4.2% (2.1-8.1), 15 | 3.5% (1.5-7.1), 10 | 2.6% (1.2-5.4), 10 | 3.2% (1.5-6.5), 7 |
| Earnings-22 | 5.4% (3.1-9.7), 14 | 4.1% (2.4-7.6), 15 | 5.9% (3.5-10.2), 17 | 3.8% (2.0-7.1), 11 |

  **0 of 24 engine pairs within a data set separate** (first draw; 4 of 24 on both draws, see "The larger sample" below) [Corrected 11 Dec 2026, overnight audit, parts 06-07 and 09-10] (every 95% interval of the difference crosses 0).
  Over all four data sets, serious errors per hour: Qwen3 12.0 (7.5-19.4), Whisper 17.6 (11.2-27.3),
  Parakeet 17.0 (11.3-25.2), Nemotron 12.6 (7.9-19.5); every rate ratio's interval includes 1.
  The Jeffreys middle values run well above the plain weighted shares (3.7% against 2.1% averaged over the
  16 cells; 12 to 18 an hour against 7.9), because the method adds half a sentence to each sampling group
  and the largest group has a large weight. On the larger sample all 16 cells' shares are below their
  Jeffreys middle value and 3 are below the Jeffreys lower limit. Use `judged-profile-v2.csv` for per-engine
  shares. [Corrected 11 Dec 2026, overnight audit, part 06-07]
  **The engines cannot be ranked by serious errors.** **[Estimate, post hoc]** Power: with 188 per cell
  the smallest detectable gap is about 2.7-4.4 points per data set; even 18,000 more ratings would only
  bring it to about 1.0-1.7 points (`small-sample-stats.txt`).
- Where the serious errors are, by sampling group (plug-in): group A (contradiction or number) holds 33%
  of serious sentences but 3.7% of error sentences; C (past the embedding line) 39% and 18.9%; D (the
  rest) 14% and 57.9%; B (left out) 13% and 19.6% (`small-sample-stats.txt`).

**Level by level** (`levels.csv`, 53 rows; Sonnet's levels, weighted, both halves):

| Sonnet's level | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Sentences sampled | 1,350 | 1,049 | 434 | 151 | 24 |
| % of error sentences | 60.7 | 29.0 | 8.3 | 1.9 | 0.15 |
| Per hour of audio | 239 | 114 | 33 | 7.3 | 0.6 |
| % of all wrong words | 46 | 35 | 14 | 4.7 | 0.4 |
| Words wrong, missing or added (mean) | 1.6 | 2.5 | 3.7 | 5.5 | 5.5 |
| % a negation differs | 1 | 5 | 6 | 28 | 91 |
| % a number differs | 1.5 | 3 | 7 | 22 | 0 |
| % a name differs | 6 | 18 | 33 | 32 | 7 |
| % left out wholly | 22 | 12 | 7 | 3 | 0 |
| % a short sentence (1-3 words) | 32 | 22 | 18 | 3 | 10 |
| Middle embedding distance | 0.014 | 0.065 | 0.151 | 0.171 | 0.184 |
| % Measure 1 counts it | 33 | 46 | 69 | 79 | 100 |

- 81% of wrong words sit in level 0-1 sentences; 5% in serious ones.
- Level 4 is the negation level (91% a negation, 93% called "opposite"); level 3 is mixed (negation 28%,
  number 22%, name 32%, garbled 26%).
- Embedding distance separates 0, 1, 2 and then flattens.
- **Left-out short answers are rated low:** short sentences an engine left out are 82% level 0 and never
  serious; 68 of 74 sampled one-word answers ("yes", "no", "correct") left out are level 0. A court's
  standard would not call a lost answer nothing (the guide itself says a lost answer can be a 4).
- Serious vs levels 1-2 (95% ranges exclude 0): negation +27 points, number +16, contradiction +16, past
  the embedding line +34, garbled +15, words wrong +2.7; one word wrong -20, short -18, left out -8. Name
  not clear (+9, -3 to 23) (`levels-34-against-12.csv`). **[Post hoc description]**

**Measure 1, changed sentences per 100 (4+ words)** (`measure1-by-engine.csv`, 18 rows; WER in brackets
is the sentence-table WER):

| | Qwen3 | Whisper | Nemotron | Parakeet |
|---|---|---|---|---|
| Supreme Court (WER 4.1 / 5.5 / 5.1 / 5.5) | **4.8** | 4.9 | 5.6 | 6.8 |
| CORAAL (12.8 / 16.3 / 12.2 / 13.1) | **13.0** | 16.5 | 13.1 | 15.8 |
| EdAcc (10.9 / 13.2 / 12.8 / 12.6) | **15.0** | 18.7 | 17.9 | 19.5 |
| Earnings-22 (10.8 / 12.2 / 10.8 / 11.4) | **11.1** | 11.7 | 11.7 | 13.3 |

Qwen3 is lowest everywhere (tied with Nemotron on CORAAL). Whisper is last on WER on the Supreme Court and
Earnings-22 but second on changed sentences: its errors change a sentence less often. Against Sonnet's
labels Measure 1 is rough: it counts 68% of sentences Sonnet calls changed/opposite/garbled and 30% of
those it calls same/reworded; of what it counts, Sonnet calls 46% changed ("sentences worth a second
look, about twice too many"). 1-3-word sentences: 18-62 per 100 count as changed, nearly all left out.

**Measure 2, the frozen model** (`profile-by-engine.csv`, 18 rows; `check-confirm.csv`): on the confirm
part (1,504 sentences, scored once) its most likely level is within one of Sonnet's 96% (95-97; always
guessing 0 gets 89%); serious-or-not AUC 0.90 (0.85-0.94); serious share 2.2% (1.9-2.5) vs Sonnet's 1.7%
(1.1-2.3). On the second draw, judged after the freeze (12,885 sentences no model had seen): serious-or-not
AUC 0.89 (0.86-0.92), and 0.87 (0.82-0.92) on its confirm half, whose recordings the model never trained
on; average precision 0.23. The model calls 2.37% of those sentences serious where the judge says 1.88%:
about 2.4% against 1.9%, about a quarter too high. It puts too few sentences at level 2 (7.2% against 9.1%)
and too many at levels 1 and 3. It is clearly high on CORAAL (+0.69 points) and Earnings-22 (+1.06) and level
on the Supreme Court. By the model there are 9.5 serious errors an hour over all data; by Sonnet's ratings
7.5. So the per-hour ranges that follow run about a quarter high outside the Supreme Court
(`findings/overnight-audit/07-calibration.csv`). [Corrected 11 Dec 2026, overnight audit, parts 06-07 and 09-10; the two audit reports give different ranges for the model's excess, so no range is given here; Section 10]
Serious per hour by the model: Supreme Court 2.9 (Qwen3) to 4.2 (Parakeet); EdAcc 6.5-8.4;
Earnings-22 10.5-12.8; CORAAL 17.3-21.5. Judged on both draws, with no model: Supreme Court 1.5 (Whisper)
to 4.8 (Parakeet); EdAcc 5.6-9.0; Earnings-22 6.1-10.9; CORAAL 11.9-17.9
(`findings/overnight-audit/10-per-hour.csv`). The frozen model's CORAAL and Earnings-22 figures are too high;
refit on both draws it gives 12.8-16.1 and 8.0-9.5. [Corrected 11 Dec 2026, overnight audit, part 09-10] **The model "evens the engines out"**:
against the first draw's ranges its serious share is above in 3 of 16 cells (Qwen3 on SC: judged 0.3%, model
1.2%; Parakeet on EdAcc; Nemotron on Earnings-22); against both draws' ranges in 5 of 16 (Whisper on the
Supreme Court, 1.2% against a judged 0.56%; Qwen3 and Nemotron on CORAAL; Whisper and Nemotron on
Earnings-22). Qwen3 on the Supreme Court and Parakeet on EdAcc are inside the range now: those two were the
first draw's small counts (judged 1.39% and 2.41% on the larger sample, against the model's 1.29% and 2.33%).
[Corrected 11 Dec 2026, overnight audit, parts 06-07 and 09-10; was "above the judged range in 3 of 16 cells"] Its tree (`tree.txt`) has only one leaf whose likeliest level is 3 and none at
4: "a single reversed word looks to it like any other one-word swap". So the model gives a profile, not a
verdict on any sentence, and its per-engine ranking should not be read as a ranking.

**Against WER** (`against-wer-correlation.csv`, `same-wer-pairs.csv`): per recording, WER's Spearman rank
correlation with **the frozen model's estimate** of serious errors per hour (Measure 2, not the judge's
ratings) is 0.64-0.92 within an engine and data set (lowest for Whisper on the Supreme Court). The estimate
sums over a recording's error sentences and the model's inputs include the counts of wrong words, so some of
this correlation is built in: WER's rank correlation with plain error sentences per hour is already 0.48-0.88
(`findings/overnight-audit/06-per-recording.csv`). **The twelve most extreme pairs of** recordings within 0.2
points of WER (`same-wer-pairs.csv`, three per data set) differ two to ten times in estimated serious errors
per hour. These are model estimates, not ratings. [Corrected 11 Dec 2026, overnight audit, parts 06-07 and 11; was "WER's rank correlation with serious errors per hour is 0.64-0.92 ... recordings within 0.2 points of WER differ two to ten times"]
Among all judged error sentences (first draw, weighted; unweighted 0.52 and 0.69), a sentence's own WER
separates serious sentences from the rest at AUC 0.58 (CER 0.58) and the plain count of wrong words at 0.79;
on both draws 0.60 and 0.77. The gap is sentence length: among sentences of four or more reference words WER
scores 0.75 and the count 0.76, and comparing only sentences of like length both score 0.75
(`findings/overnight-audit/06-auc.csv`, `06-auc-by-length.csv`). The sample holds only sentences with an
error. [Corrected 11 Dec 2026, overnight audit, part 06-07; was "at only AUC 0.58 (CER 0.58); the plain count of wrong words 0.79"] Embedding distance 0.69 (0.83 among sentences the engine wrote something for); MiniCheck RoBERTa 0.89 on
those. **Nothing separates serious from level 2 well** (best 0.63 among the plain scores; Flan-T5
MiniCheck 0.68) (`baselines-auc.csv`, `minicheck-models-auc.csv`).

**A weighted error rate** (`weighted-error-rate.csv`, 63 rows; Sonnet's levels, weighted back):

| Data set | WER | Caption-style (0, .25, .5, 1, 1) | LASER-style (0, .5, 1, 1, 1) | Serious only (0, 0, 0, 1, 1) |
|---|---|---|---|---|
| Supreme Court | 5.06 | 0.90 = 18% (14-21) | 1.59 = 31% | 0.21 = 4% |
| CORAAL | 13.58 | 2.70 = 20% (17-23) | 4.78 = 35% | 0.61 = 4% |
| EdAcc | 12.36 | 3.06 = 25% (21-28) | 5.51 = 45% | 0.60 = 5% |
| Earnings-22 | 11.30 | 2.98 = 26% (22-32) | 5.06 = 45% | 0.90 = 8% |
| All four | 8.66 | 1.81 = 21% (19-23) | 3.17 = 37% | 0.44 = 5% |

About a fifth of WER survives the caption standard's weights; a point of WER is worth less on the Supreme
Court than on Earnings-22. The mapping of levels to those scales' classes is Claude's reading.

**How much context the judge needs** (`context-*.csv`; 304 sentences, 3 sizes, 912 answers):
Sonnet's own wobble (same question twice) 12.5% of sentences, never by two steps; context moves about a
sixth more, by one step; mean level 1.67 (6 words either side) / 1.70 (a minute) / 1.52 (whole
transcript first); with the whole transcript 60 went down and 12 up. Serious share weighted back 2.7% /
2.6% / 2.1% with overlapping ranges; the first reading of the same sentences gave 2.0%. All 24 level-4
sentences stay serious. More of the hearing does not make the judge stricter.

**HATS-en** (481 unanimous comparisons; `hats-en-agreement.csv`): agreement with people when a tie counts
as wrong: WER 75.5% (72 ties), CER 86.3% (15 ties), embedding distance 83.2%, MiniCheck RoBERTa 82.7%,
DeBERTa 78.6%, Flan-T5 83.4%. The paper's two figures were reproduced exactly. Where WER does choose, it
agrees 88.8% of the time (CER 89.1%): most of WER's deficit is ties.

**The larger sample (10 Dec 2026): `judged-profile-v2.csv`, `judged-per-hour-v2.csv`, `engine-pairs-v2.csv`.**
The author asked whether 3,008 judged sentences were enough and had the sample raised to about 1,000 per
engine in each data set. A second draw of 12,885 error sentences (`../judge/sentences-v2.csv`; same
tables, cells and groups; never a sentence already drawn; 107 left out as stale, 94 of them Nemotron's
repaired stretches) was judged by Sonnet 5.5 with the first run's settings (one batch, none invalid). Both draws together are 15,893 sentences from 724 of the 730
recordings; weights in `sample-weights-v2.csv` (pool over the number judged in both draws). The plan was
committed before any new answer existed (hypothesis-tests.md, "A larger judged sample"). Script:
`python tools/severity.py larger`. The first draw's files are unchanged. Since 11 Dec 2026 the site's severity page
shows both draws for the Sonnet judge (the author: "The website should have the latest verified correct
figures"); the Qwen judge's rows there are still the first draw, the only one it read.

| Serious share (level 3 or 4), Sonnet | First draw (3,008) | Both draws (15,893) |
|---|---|---|
| All four data sets | 2.00% (1.45 to 2.61) | 1.90% (1.65 to 2.16) |
| Supreme Court | 1.27% (0.61 to 2.08) | 1.35% (1.04 to 1.73) |
| CORAAL | 2.09% (1.20 to 3.18) | 1.96% (1.53 to 2.38) |
| EdAcc | 1.75% (0.95 to 2.66) | 1.92% (1.46 to 2.42) |
| Earnings-22 | 3.50% (2.41 to 4.70) | 3.00% (2.41 to 3.62) |

- **The one check written in advance held:** the combined share for all data, 1.90%, is inside the first
  draw's range (1.4% to 2.6%). Every data set's combined figure is inside its first-draw range too. The
  ranges are a little under half as wide. 933 serious sentences were judged in all (175 in the first draw).
- **Per hour of audio:** level 3 or 4, 7.5 an hour for each engine (6.5 to 8.5; first draw 7.9, 5.7 to
  10.3); by the site's rule (also called changed or opposite), 5.0 (4.3 to 5.9; first draw 6.0, 4.2 to 8.1).
- **Engines, described as found, not predicted** (`engine-pairs-v2.csv`: the difference in serious share
  for each pair within a data set, range from the same resamples). Of 24 pairs, 4 have a range that
  excludes zero, where about 1 would by chance alone. On the Supreme Court, Whisper's share (0.56%, 0.36
  to 0.80) is below Parakeet's (1.70%), Nemotron's (1.79%) and, narrowly, Qwen3's (1.39%; difference
  0.83 points, 0.06 to 1.74). On Earnings-22, Parakeet's (3.81%) is narrowly above Nemotron's (2.26%;
  difference 1.55 points, 0.06 to 2.98). No pair separates on CORAAL or EdAcc.
- **A first-draw figure that did not last:** Qwen3 on the Supreme Court was 0.33% (0.07 to 0.64) on 188
  sentences and is 1.39% (0.67 to 2.24) on 1,000, outside its first range. The first draw had 5 serious
  sentences in that cell; a range from resampling so few is too narrow.
- **Read with care.** These are shares of each engine's own error sentences, not rates: Whisper makes
  more error sentences on the Supreme Court than Qwen3 does, so a lower share is not by itself fewer serious
  errors an hour (worked out per engine on 11 Dec: on the Supreme Court 1.5 an hour for Whisper to 4.8 for Parakeet; 6.18) [Updated 13 Dec 2026; was "not worked out per engine"]. The ranges leave out the judge's own inconsistency (about
  one sentence in eight changes level when asked again) and its moderate agreement with the author (kappa
  0.50). Only Sonnet judged the second draw. Nemotron's pools and its 752 first-draw
  sentences are of its 5 Dec transcripts, before the 8 Dec repair; 94 of its second-draw sentences were left
  out as stale and the rest of their groups stand in for them. Leaving Nemotron out moves the serious share
  from 1.90% to 1.92%. [Corrected 11 Dec 2026, overnight audit, part 06-07]

### 6.5 Other analyses: meaning, smoothing, human errors, combining engines

**Do the record's errors change meaning less than the engines'?** (`findings/error-meaning/`,
`tools/error_meaning.py`, 22 Nov; text only). One-token changes where the record stands alone against most
engines (67,209 after cleaning) against those where one engine stands alone (154,129), scored as minimal
pairs:

| Data set | Mean embedding distance, record vs engines | Share "moved" | Clause negation | NLI contradictions per 10,000 |
|---|---|---|---|---|
| Supreme Court | 0.0224 vs 0.0279 | 4.17% vs 6.44% | 0.73% vs 0.86% | 58 vs 65 |
| CORAAL | 0.0351 vs 0.0479 | 9.0% vs 15.6% | 0.77% vs 1.04% | 56 vs 80 |
| EdAcc | 0.0305 vs 0.0366 | 8.4% vs 12.2% | 1.40% vs 1.40% | 95 vs 91 |
| Earnings-22 | 0.0272 vs 0.0265 | 7.0% vs 6.7% | 0.37% vs 0.40% | 30 vs 25 |

The record's presumed errors move meaning less on three data sets (not Earnings-22), but carry a negation
change or contradiction about as often. 347 record-side contradictions remain that text cannot settle.
**[Estimate; record errors presumed]**

**Sentence meaning by embedding** (`findings/semantic/`, 2.30 million sentence-engine pairs, sentences of
4+ words, EmbeddingGemma-300m distance, NLI on flagged sentences): Supreme Court mean distance Qwen3 0.0133,
Whisper 0.0133, Nemotron 0.0145, Parakeet 0.0189; contradictions per 1,000 sentences 4.0 / 3.8 / 4.4 / 5.2.
CORAAL Qwen3 0.0331 to Parakeet 0.0409; Earnings-22 all within chance of each other; EdAcc Qwen3 0.0375 to
Granite 0.0555. The 0.0917 "moved" line and the NLI step were set on a pilot of 760 Sonnet-labelled pairs
(`semantic/pilot/`): AUC for "meaning changed" EmbeddingGemma 0.80, bge-small 0.72, mpnet 0.66, plain word
share 0.57; NLI AUC for reversals 0.95.

**Language-model "smoothing"** (`findings/smoothing/`, `tools/find_smoothing.py`, 18 Nov run; Sonnet judge
v2, 3,200 requests): 241,157 short-edit pairs over 730 recordings. Directions: A, Parakeet differs and
an LM engine matches the reference (96,574 spots); B, Parakeet matches and an LM engine differs (133,351);
C, only Parakeet differs on a tidy-away kind (11,232). Per 1,000 reference words (A vs B): Qwen3 11.10 vs
7.89, Nemotron 12.41 vs 8.36, Whisper 11.28 vs 11.01, Canary 13.17 vs 26.30, Granite 13.61 vs 26.04. Sonnet
called 67.3% of B spots "smoothed" (43.1% a restart or filler deleted) and 89.8% of C "too literal".
Parakeet's differences are non-words 6.3% of the time (others 1.5-2.5%) and "garbled" 39.2% (others
8.5-26.5%). **No frequency signature of over-smoothing**: an LM engine's swap is the more common word 47-50%
of the time, Parakeet's 52.5%. On the site: 91 of 942 (10%) of the LM engines' tidy-ups change the meaning,
against 1 of 237 (0.4%) of the human transcripts' tidy-ups. Meaning-changing smoothing is highest for
Qwen3 on CORAAL (14.5 an hour, 9.0-19.9). Design and transcript style are confounded, and Parakeet is the
only weak-LM engine.

**Typos in the human records** (`findings/typos/`, `tools/find_typos.py`): 20,748 places where every
engine wrote the same single word against the record (word form 7,148; repeated pair 5,603; other word
5,015; not a word 990; sound-alike 848; one steno key 593; one letter 551). True misspellings per 10,000
record words: Earnings-22 0.69 (68), CORAAL 0.65 (106), Supreme Court 0.11 (36, mostly accepted variants),
EdAcc none. "One steno key apart in Plover" flags 176 on the Supreme Court but as many or more on the typed
data sets, so it narrows a search and decides nothing (the project's rule since 30 Nov: Plover is not a
reference, every reporter's dictionary differs).

**Combining engines** (`findings/combine/`; H8-H12, H14 in Section 3.3; the H14 model with audio measurements added, H16, is in 6.19: no gain). Confirm-half pooled errors per 100
words, Qwen3 alone / trust table / plain vote / ceiling: Supreme Court 4.18 / 3.90 / 3.99 / 2.67; CORAAL
12.50 / 11.46 / 11.72 / 9.13; Earnings-22 11.19 / 10.10 / 9.72 / 7.72; EdAcc 11.05 / 10.75 / 10.51 / 8.21;
OT2018 4.07 / 3.78 / 3.96 / 2.66. The table changes about 5.4 of every 1,000 of Qwen3's words; on the
Supreme Court it overrules Qwen3 in 6 of 51 patterns (e.g. "ABBB", the other three agree against it:
they matched the record in 54% of 2,986 slots, Qwen3 in 20%). In October, a plain vote of seven engines on
OT2017 (5.0%) was **worse** than Qwen3 alone (4.46%) (`findings/crowd/models-and-vote.csv`).

**Seven engines lined up** (`findings/crowd/`, OT2017, 656,527 reference words, pre-reread runs): 87.17% of
words written by all seven; 1.56% by none; `against-the-record.csv` lists 7,917 stretches where six or more
engines agree against the record (a first sort by rules, not a finding). EdAcc (5 engines): 75.9% written
by all five, 6.14% by none.

**A local LLM fixing the format** (`findings/llm-format/`, 13 Oct, Gemma 4 31B, 15 arguments; scored before
later repairs): verbatim WER raw -> best step: Qwen3 15.70 -> 13.48% (punctuation only, words locked),
Whisper 14.70 -> 13.44%, Granite Plus 29.28 -> 16.46%. Letting it change words broke more than it fixed
for Qwen3 and Parakeet.

**Whisper fed its own previous output** (`findings/experiment-conditioning/`, 10 cases): mean standard WER
9.32 vs 6.62 without; loops appeared. The hypothesis that conditioning would help was wrong.

**Parakeet's stall** (`findings/parakeet-stall/`): 97-99% of its blank stretches follow a sentence end;
re-reading them restored 111,036 words; Supreme Court (terms other than OT2017) 7.24 -> 6.18%, Earnings-22 14.47 -> 12.56%.

**Literature against ours** (`findings/literature-vs-ours/claims.csv`, 17 claims): we see it 8, weaker 5,
not comparable 3, do not see 1. E.g. Whisper large-v3 12.2% Earnings-22 and 16.3% CORAAL against the Whisper
paper's large-v2 12.6 and 19.6; insertions in silence per hour Whisper 0.11, Qwen3 0.30, Parakeet 0.59,
Nemotron 0.78; CORAAL men 1.7-2.6 points worse than women (the gap is in the five digital parts, 1.8 to 3.5 points, and absent
in the three tape parts, 0.3 to 0.8 with ranges that include zero; resampling the 221 speakers instead of the
271 recordings, every overall range still leaves out zero) [Corrected 11 Dec 2026, overnight audit, part 08]; Koenecke's pause link "we see it weaker" (pooled
gap within chance per hour of non-speech time).


### 6.6 Agreement: human against the judges, and judge against judge (kept separate)

**(a) Human against Sonnet (and against Qwen)** — the author's 96 rated sentences (`findings/severity/noah-vs-judges.csv`,
an aggregate table of 4 rows; `findings/severity/README.md`; `hypothesis-tests.md` plan 1). Not weighted back.

| Comparison | n | Same level | Within one | Quadratic kappa (95%) | Mean first - second | First higher / lower | Serious: both / first only / second only | Positive specific agreement (serious) |
|---|---|---|---|---|---|---|---|---|
| Author vs Sonnet | 96 | 41.7% (32.3-51.1) | 79.2% (70.8-86.5) | **0.495 (0.36-0.61)**; plain kappa on serious-or-not 0.24 [Corrected 11 Dec 2026, overnight audit, part 06-07] | +0.74 (0.53-0.95) | 51 / 5 | 5 / 19 / 2 | 0.32 |
| Author vs Qwen | 96 | 45.8% (36.5-56.2) | 80.2% (71.9-87.5) | **0.557 (0.42-0.67)** | +0.47 (0.25-0.68) | 40 / 12 | 6 / 18 / 3 | 0.36 |

- The author calls 24 of 96 serious; Sonnet 7; both 5.
- Within one level of Sonnet by data set: Supreme Court 88%, EdAcc 88%, CORAAL 83%, Earnings-22 55%.
- Optional columns (description): of 45 sentences the author rated 2+, a reader would notice on 40 of the 41
  answered; the author marked the record wrong on 4, where Sonnet's doubt was yes 2, maybe 1, no 1 (on the other
  92: no 81, maybe 11).
- The author against the author (phone then computer, six sentences): same level 1 of 6, within one 6 of 6. Description only.
- **Reading:** the judges agree with each other and with themselves far more than either agrees with the
  one court reporter who rated. The author rates higher, most of all at levels 3-4, so **the judges' 2.0% serious
  share is a language model's standard, low by a court reporter's**. One rater, who is also the study's
  author and knows its aims (but not the judges' answers).
- **Weighted back (added 11 Dec, after the ratings were seen; 6.17):** the rater calls 14.8% of error
  sentences serious (6.6% to 24.9%); Sonnet 1.5% (0.4% to 3.2%) and Qwen 1.8% (0.6% to 3.5%) on the same 96.

**(b) Sonnet against itself** (two one-minute readings of 264 context-sample sentences): same level 87.5%
(83.3-91.3), within one 100%, quadratic kappa **0.961** (0.946-0.974), mean +0.027; serious both 76,
first only 8, second only 5, positive specific agreement 0.92 (`noah-vs-judges.csv`).

**(c) Sonnet against Qwen** — three separate views:

| Set | n | Same severity level | Within one | Quadratic kappa | Same meaning label | Same "matters" call | Serious: Sonnet / Qwen / both | Source |
|---|---|---|---|---|---|---|---|---|
| The author's 96 | 96 | 68.8% | 97.9% | 0.806 (0.72-0.87) | - | - | 7 / 9 / 6 (PSA 0.75) | `noah-vs-judges.csv` |
| Severity sample, check (confirm) half | - | 74% | 98% | - | - | - | 1.7% / 2.9% (shares) | `findings/severity/README.md` |
| Severity sample, all 3,008, unweighted | 3,008 | 66.6% | 97.4% | 0.782 | 71.5% | - | 175 / 291 / 147 | *computed here* |
| Searched-for cases (full-v1), live, both answered | 35,318 | 61.5% | 97.6% | 0.790 | 70.7% | 89.7% | - | *computed here* |
| Searched-for cases, all 37,351 answered by 9 Nov | 37,351 | - | - | - | 69.9% | 89.6% | Qwen opposite on 74.7% of Sonnet's 1,903 opposites | `findings/judge/README.md` |

- **Qwen rates higher** than Sonnet: mean severity 1.50 vs 1.24 on the live searched-for cases (computed
  here); +0.30 of a level on Qwen3's sentences and +0.25 on the others in the sample (plan 2).
- **Qwen is more cautious about reversals:** on the live searched-for cases Sonnet says "opposite" 2,549
  times, Qwen 2,055; Qwen agrees on 1,880 of Sonnet's opposites and calls 521 of the rest "changed"
  (computed here). On the severity sample both say "opposite" about equally (67 vs 66).
- **Does the Qwen judge favour the Qwen3 engine?** No: +0.043 of a level (95% -0.004 to +0.093), within
  Sonnet's levels +0.037; per data set only Earnings-22 is clear of zero (+0.105, +0.005 to +0.208), one
  of four looks (`judge-own-family.csv`). **[Tested as a planned estimate]**
- Sonnet vs Qwen's meaning labels on the live searched-for cases (rows Sonnet, columns Qwen; computed here):

| Sonnet \ Qwen | changed | garbled | opposite | reworded | same | total |
|---|---|---|---|---|---|---|
| changed | 13,030 | 225 | 136 | 999 | 629 | 15,019 |
| garbled | 3,991 | 1,887 | 26 | 131 | 149 | 6,184 |
| opposite | 521 | 68 | 1,880 | 45 | 35 | 2,549 |
| reworded | 1,028 | 31 | 4 | 2,485 | 1,189 | 4,737 |
| same | 549 | 43 | 9 | 556 | 5,672 | 6,829 |
| total | 19,119 | 2,254 | 2,055 | 4,216 | 7,674 | 35,318 |

[Recounted 13 Dec 2026 after the Qwen judge's 11 Dec re-ask: three more cases, six cells moved by one or two; no percentage above changes at the digits given.]

**(d) Judges against Claude-written keys** (5.6): Sonnet 70-71% same label and 86-89% same "matters"
call; Qwen 62% and 87% (350 random rows). These are model-against-model.

**(e) Judges against the author's ear** (listening, not the 100): Sonnet with context matched the author's ear on
about 73% of 49 spots the author was sure of (36-38 of 49 by context size), 86-88% of those it chose on
(`findings/context-judge/README.md`); the Qwen judge agreed with the author's ear on 40 of 49 settled spots
(H7, `findings/human-value/README.md`).

### 6.7 Listening by a person, and the rating-page spots

**Blind listening sample** (`findings/whose-error/tally.csv`, 8 rows, laid out like the Federal Judicial
Center's 1983 study; the author's answers are not reproduced here). 195 spots in seven strata; **77 answered**,
none since 23 Nov.

"Reference" in this table is the human reference transcript: the Supreme Court's record in the first
stratum, a typed data set's reference transcript in the next two, and a mix of the four data sets in the rest.
The stratum names in the files still say "record" for all of them. [Reworded 12 Dec 2026; the counts are
unchanged.]

| Stratum | Pool | Heard | Reference wrong / right / unresolved |
|---|---|---|---|
| Suspected steno slip (Supreme Court) | 176 | 15 | 10 / 1 / 3 |
| Typed data, steno-like | 417 | 7 | 5 / 0 / 2 |
| Typed misspellings | 174 | 12 | 6 / 0 / 3 |
| Random baseline | 6,414 | 5 | 2 / 0 / 1 |
| The 20 disputed cards | 20 | 9 | 1 / 4 / 4 |
| Negation, reference alone | 347 | 18 | 10 / 2 / 5 |
| **Reference alone, six strata** | | 66 | **34 / 7 / 18** (wrong in 57%, 44-68%) |
| Negation, engine alone | 1,023 | 11 | engine wrong 7 / right 1 / unresolved 3 |

Of the 34 reference errors, the follow-up called 13 slips, 12 mishearings, 9 other. Of the 20 cards taken off
the site because most engines agree against the reference transcript, the reference was right in 4 of the 9
heard. Sample sizes are small; the strata lean toward likely reference errors. **[Estimate]**

**Split by who made the reference transcript** (added 12 Dec 2026; `findings/whose-error/tally-by-reference-maker.csv`,
`python tools/whose_error.py by-maker`, counted from `queue.csv` and `answers.csv` because `tally.csv` has no
data-set column). Only the Supreme Court's transcript is a court reporter's record; CORAAL's, EdAcc's and
Earnings-22's are reference transcripts made by other people. The categories are the tally's own: reference
wrong (the other version is what was said), reference right, neither version said, and unresolved
(legitimately ambiguous, or the audio can't be made out); "both right" is spelling or style only.

| Who made the reference | Strata | Drawn | Heard | Both right | Reference wrong | Reference right | Neither | Unresolved |
|---|---|---|---|---|---|---|---|---|
| Court reporters (Supreme Court: the record) | reference alone, four strata | 54 | 25 | 2 | 11 | 3 | 1 | 8 |
| | one engine alone (negation) | 14 | 3 | 0 | 0 | 3 | 0 | 0 |
| | **all together** | 68 | 28 | 2 | 11 | 6 | 1 | 8 |
| Others (CORAAL, EdAcc, Earnings-22: reference transcripts) | reference alone, five strata | 101 | 41 | 4 | 23 | 4 | 0 | 10 |
| | one engine alone (negation) | 26 | 8 | 0 | 1 | 4 | 0 | 3 |
| | **all together** | 127 | 49 | 4 | 24 | 8 | 0 | 13 |

The strata each group's heard spots came from (heard of drawn; reference wrong / right / neither / unresolved):

| Stratum | Court reporters (Supreme Court) | Others |
|---|---|---|
| Suspected steno slip (Supreme Court) | 15 of 30; 10 / 1 / 0 / 3 | none drawn |
| Typed data, steno-like | none drawn | 7 of 15; 5 / 0 / 0 / 2 |
| Typed misspellings | none drawn | 12 of 30; 6 / 0 / 0 / 3 |
| Random baseline | 1 of 4; 0 / 0 / 1 / 0 | 4 of 16; 2 / 0 / 0 / 1 |
| The 20 disputed cards | 4 of 5; 0 / 1 / 0 / 3 | 5 of 15; 1 / 3 / 0 / 1 |
| Negation, reference alone | 5 of 15; 1 / 1 / 0 / 2 | 13 of 25; 9 / 1 / 0 / 3 |
| Negation, engine alone | 3 of 14; 0 / 3 / 0 / 0 | 8 of 26; 1 / 4 / 0 / 3 |

**These are counts, not rates.** The spots were picked to find reference errors, the strata are added up without
weights, and the two groups were drawn from different strata, so the two cannot be compared as shares. Ten of
the 11 spots where the Supreme Court's record was heard to be wrong are from the stratum drawn to find steno
slips; only one Supreme Court spot from the random baseline has been heard. **[Estimate]**

**Screening and card ordering** (`findings/screening/`): the author screened 525 rating-page spots (179 rated 4-5);
an ensemble of four models fitted to those ratings orders the site's cards (cross-validated AUC 0.696 ±
0.010 against 0.621 for the earlier order; 0.796 on 74 held-out spots, not a clean test).
`findings/spots/spots.csv` holds 14,676 rating-page spots (CORAAL 9,059, Supreme Court 3,912, EdAcc 1,705).

**Context judge** (`findings/context-judge/README.md`; answers file not opened): Sonnet, from text only,
matched the author's ear on 36-38 of the 49 spots the author was sure of at four context sizes (7 s to
the whole recording); more text did not help; on 21 spots the author could not settle it chose the record
14 times. 1,560 answers.

**Hypothesis 3 confirmed-only run, negation hiding:** negation errors were hidden about 4 times in 5
whichever side made them (`findings/concealment/README.md`).

### 6.8 Rates per hour of audio: a summary

Per engine-hour unless said; sources as in 6.2-6.4 and 7.1.

| Measure | Supreme Court | CORAAL | EdAcc | Earnings-22 | Source |
|---|---|---|---|---|---|
| Reversals, Sonnet "opposite", own cases (range over 4 main engines) | 0.26-0.41 | 1.74-2.70 | 1.26-1.85 | 0.18-0.39 | 6.3 |
| Serious, site's rule, searched-for cases (site figure) | 0.5 | 2.3 | 1.5 | 1.0 | `site_stats` at 8 Dec build |
| Serious, site's rule, random sample (first draw; the larger sample after the semicolon) [Corrected 11 Dec 2026, overnight audit, part 06-07] | 2.9 (1.3-4.9); 2.6 (1.9-3.5) | 10.1 (4.4-17.0); 8.1 (5.9-10.5) | 4.7 (2.1-7.7); 5.0 (3.7-6.4) | 8.7 (6.1-11.8); 7.2 (5.8-8.8) | `judged-per-hour.csv`; `judged-per-hour-v2.csv` |
| Serious (level 3-4), random sample, per engine (Jeffreys) | 4.3-9.9 | 22.6-41.3 | 9.5-14.5 | 10.2-16.9 | `small-sample-stats.txt` |
| Serious by the frozen model (runs high against the ratings; too high on CORAAL and Earnings-22: the larger sample gives 3.5 / 14.7 / 7.0 / 8.3 an hour for the Supreme Court / CORAAL / EdAcc / Earnings-22, `judged-per-hour-v2.csv`, against the model's 3.6 / 19.7 / 7.9 / 11.7) [Corrected 11 Dec 2026, overnight audit, parts 06-07 and 09-10] | 2.9-4.2 | 17.3-21.5 | 6.5-8.4 | 10.5-12.8 | `profile-by-engine.csv` |
| Serious (level 3 or 4), judged, both draws, by engine [Corrected 11 Dec 2026, overnight audit, part 09-10] | 1.5-4.8 | 11.9-17.9 | 5.6-9.0 | 6.1-10.9 | `overnight-audit/10-per-hour.csv`; `followup-11dec/engine-per-hour.csv` |
| Error sentences at level 0 / 1 / 2 / 3 / 4, all data | 239 / 114 / 33 / 7.3 / 0.6 (all four data sets) | | | | `levels.csv` |
| Meaning candidates (rule) | 2.5-6.9 | 12.5-25.9 | 8.0-21.9 | 8.4-19.1 | 6.2 |
| Invented words, real (pooled) | 0.11 | 0.65 | 0.32 | 1.05 | 6.2 |
| Skips not at a seam | 0.02-0.34 | 0.30-1.28 | 0-0.17 | 0.09-0.82 | 6.2 |
| Parakeet "Trevor Burrus" | 2.3 | 0 | 0 | 0 | 6.2 |

The two "serious" lines differ by about five times because the searches look for particular kinds of
error, while the random sample covers every error sentence and lets several small errors add up within a
sentence (Section 6.4). The serious per-engine rates from the sample have wide intervals and do not rank
the engines.

### 6.9 Audio conditions and errors (10 December 2026)

Source: `findings/audio-conditions/adjusted.csv`, `first-look.csv`, `overlap-error-types.csv` and that
folder's README. Method in 5.12. Four engines (Whisper, Qwen3, Parakeet, Nemotron) pooled unless said.
None of this was pre-registered: it is **[Post hoc]** throughout, with intervals clustered by recording.
The rate ratios' intervals are from cluster-robust standard errors; the 300-resample bootstrap gives only the
adjusted rates' intervals. [Corrected 11 Dec 2026, overnight audit, part 01]
Figures here are the corrected run's (11 Dec 2026); see 6.12 for what moved.

**Adjusted error rate, other conditions held fixed; rate ratio (95% interval):**

| | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| comparison: one speaker, no change | 3.9% | 12.1% | 11.1% | 10.4% |
| overlap only | 31.9%, 8.1x (7.8-8.4) | 31.8%, 2.6x (2.5-2.8) | too few | 31.1%, 3.0x (2.7-3.3) |
| overlap and speaker change | 31.1%, 7.9x (7.6-8.1) | 32.2%, 2.7x (2.5-2.8) | too few | 33.1%, 3.2x (3.0-3.4) |
| speaker change only | 15.7%, 4.0x (3.9-4.1) | 20.9%, 1.7x (1.7-1.8) | 17.1%, 1.5x (1.4-1.7) | 21.5%, 2.1x (1.9-2.2) |
| low or very low SNR | 8.0% vs 4.9%, 1.62x (1.57-1.68) | 16.4% vs 13.1%, 1.25x (1.19-1.31) | 22.4% vs 11.1%, 2.0x (1.6-2.6) | 18.8% vs 11.9%, 1.58x (1.47-1.71) |
| poor quality | 1.20x (1.12-1.30) | 1.02x (0.96-1.09) | 1.51x (1.16-1.98) | 1.22x (1.08-1.37) |
| music | 1.22x (1.04-1.43) | 1.52x (1.31-1.76) | too few | too few |
| not English | too few | too few | 3.6x (1.7-7.6) | 1.03x (0.88-1.21) |
| fast speech | 1.09x (1.07-1.12) | 0.85x (0.82-0.88) | 0.97x (0.92-1.03) | 0.99x (0.93-1.04) |
| slow speech | 0.87x (0.83-0.90) | 0.90x (0.87-0.93) | 0.97x (0.92-1.02) | 0.89x (0.83-0.95) |
| narrowband | 0.87x (0.79-0.95) | too few | 1.41x (1.16-1.72) | 1.47x (0.90-2.38) |

- **Overlap is the largest effect and survives the controls.** The model's adjusted rate for overlapped seconds
  is near 32% in all three data sets that have enough of them (measured, unadjusted: 38% to 39%), whatever the
  data set's ordinary rate. [Corrected 11 Dec 2026, overnight audit, part 01; was "Overlapped seconds sit near 32% errors"; the measured rates are from `findings/overnight-audit/01-overlap-refit.csv`]
- **Controlling matters.** Raw, one condition at a time (`first-look.csv`): Supreme Court low SNR 29.7% vs
  4.8% (6.2x); adjusted 1.62x in a model with one noise term. More than half of low-SNR tokens
  are in overlap or at a speaker change (57%, computed here from
  `findings/overnight-audit/01-overlap-snr-interaction.csv`). The one term hides a difference: with one
  speaker low SNR goes with 4.5x the error rate in the model (the raw rates are 18.7% against 3.9%, 4.8x), inside overlap 1.1x.
  [Corrected 11 Dec 2026, overnight audit, part 01; corrected run's figures; was "adjusted 1.62x, because noisy seconds there are mostly overlap and turn changes."]
- **Overlap and speaker change do not multiply.** Supreme Court: overlap alone 39% raw, overlap with a
  change 38%. A first model with two yes/no terms put overlap at 3.1x; that version was wrong and replaced.
- **Fast speech does not raise errors** (by a syllable counter that is itself unvalidated).
- **All four data sets in one model**, a term per data set: overlap 4.3-4.5x, speaker change alone 2.5x,
  low SNR 1.41x, music 1.42x, fast speech 0.98x.
- **Within-recording check.** With a term per recording (seconds compared only inside one recording):
  Supreme Court overlap 7.9x, CORAAL 2.5x, EdAcc 3.1x; speaker change and SNR barely move. Narrowband on
  Earnings-22 goes from 1.41x to 1.00x: it marks which calls are worse, not which seconds.
- **By engine.** Whisper is least hurt by overlap (Supreme Court, overlap only: 6.5x, against 8.1x for Nemotron,
  9.0x for Parakeet and 9.3x for Qwen3; `findings/overnight-audit/01-overlap-refit.csv`) [Corrected 11 Dec 2026, overnight audit, part 01; corrected run's figures; was "(Supreme Court 6.5x, against 7.5-9.3x for the others)"] but
  starts from the highest error rate.

**Who is speaking, the audio conditions held fixed:**

| Data set | Group | Adjusted error rate | Against | Rate ratio (95%) |
|---|---|---|---|---|
| Earnings-22, the call's language region | Asian (28 calls) | 16.3% | English 7.9% (26 calls) | 2.07 (1.57-2.74) |
| | Other Romance (13) | 12.7% | | 1.62 (1.31-1.99) |
| | Spanish/Portuguese (31) | 12.3% | | 1.57 (1.25-1.95) |
| | Slavic (10) | 10.3% | | 1.31 (1.00-1.70) |
| | African (5) | 9.6% | | 1.22 (0.92-1.63) |
| | Germanic (12) | 7.6% | | 0.96 (0.77-1.20) |
| EdAcc, the speaker's first language | another language | 12.1% | English only 11.5% | 1.05 (0.87-1.27) |
| | English and another | 13.5% | | 1.17 (0.97-1.41) |
| EdAcc | men | 13.3% | women 11.2% | 1.19 (1.07-1.32) |
| CORAAL | interviewee men | 13.6% | interviewee women 10.5% | 1.30 (1.16-1.46) |
| | interviewers | 17.9% | | 1.71 (1.55-1.88) |
| Supreme Court | justices | 5.7% | advocates 4.5% | 1.26 (1.23-1.30) |

Limits of these: Earnings-22's region belongs to the company, per call, not to each speaker; the
Asian-region ratio (2.07) is 1.3-1.7x without the five calls whose references are broken (four
Korean-interpretation calls and 4453076; `findings/overnight-audit/08-earnings-regions.csv`). [Corrected 11 Dec 2026, overnight audit, part 08] EdAcc's
"English only" group is itself varied (Scottish, Irish, American, Jamaican, Indian English), so no
detectable first-language difference is not evidence that accent is irrelevant; EdAcc has 76 recordings.
CORAAL's interviewees all speak African American English, so it has no accent comparison inside it; the
men-women gap in CORAAL's benchmark rates (6.5) is in the five digital parts (1.8 to 3.5 points) and absent in
the three tape parts (0.3 to 0.8, ranges include zero) [Corrected 11 Dec 2026, overnight audit, part 08]; why
interviewers do worse is **[Untested]** (distance from the microphone is a guess). Taking out the interviewer
and every labelled condition does not shrink the CORAAL gaps: Princeville against Rochester is 2.62 times on
all words and 2.75 on interviewees' clean seconds; tape against digital 1.55 and 1.60
(`findings/overnight-audit/08-coraal-clean.csv`). Interviewers speak 21.4% of CORAAL's reference words (10.5%
in ROC to 32.4% in DTA), so every pooled CORAAL figure includes them. [Corrected 11 Dec 2026, overnight audit, part 08]

**Whose errors are the overlap errors?** If references left crosstalk out and engines wrote it, the extra
errors would be insertions. They are mostly deletions (`overlap-error-types.csv`), per 100 reference tokens:

| | substituted | deleted | inserted | all |
|---|---|---|---|---|
| Supreme Court, one speaker | 1.1 | 2.1 | 0.7 | 3.9 |
| Supreme Court, overlap | 7.1 | 28.1 | 3.1 | 38.3 |
| CORAAL, one speaker / overlap | 4.4 / 9.5 | 6.1 / 25.2 | 1.4 / 4.0 | 11.8 / 38.7 |
| EdAcc, one speaker / overlap | 4.1 / 9.5 | 4.1 / 23.5 | 2.1 / 6.0 | 10.2 / 38.9 |
| Earnings-22, one speaker / overlap | 4.6 / 9.8 | 3.2 / 15.1 | 3.3 / 8.9 | 11.1 / 33.7 |

In overlap, 2-3% of inserted words are inserted by three or four engines at once (10% on Earnings-22),
against 12-19% with one speaker. So engines mostly write fewer words than the reference has. 55% of the
reference words an engine missed or changed in overlap were written correctly by another engine (64% with one
speaker), so at least that share were said. 3.0% of deleted words there were inserted by the same engine
within 5 s (1.4% with one speaker) (`findings/overnight-audit/01-overlap-timing-checks.csv`). [Corrected 11 Dec 2026, overnight audit, part 01] Whether the
missing words can be heard was tested on a small sample: 60 errors were drawn at random from overlap seconds (15 per data
set, seed 20261210; `overlap-sample.csv`) and the author, a court reporter, listened to 17 of them
(`overlap-listening-totals.csv`): the reference's word was said (engine wrong) in 6; the engine was right
(reference wrong) in 3; both were said by different voices in 2; something else in 1; and 5 could not be
judged. Of the 12 that could be judged, the engine was clearly wrong in half. The sample is small and the
listening was hard, so the overlap figures are best read as how often engine and reference **disagree**, not
how often the engine is wrong **[Estimate]**.

### 6.10 Audio conditions: nine follow-up analyses (10 December 2026)

Source: `findings/audio-conditions/` (the file named in each item).
Figures here are the corrected run's (11 Dec 2026); see 6.12 for what moved.
Nine descriptions made after the model's results were seen, none pre-registered **[Post hoc]**.
Script: `tools/audio_conditions/condition_followups.py` (one step per analysis). Four engines
pooled unless said. "Clean" seconds have one speaker, no speaker change, and none of: low SNR, poor
quality, music, laughter, another language, a reverberant speaker.

**1. Do the serious errors happen in bad audio? Mostly not** (`serious-by-audio.csv`). Each of the
3,008 error sentences Sonnet rated for severity was matched to the audio of its seconds:

| Audio of the sentence | Sentences rated | Share of all error sentences | Share of serious (3 or 4) errors | Serious, of error sentences (95%) |
|---|---|---|---|---|
| clean | 1,506 | 55% | 55% | 2.0% (1.3-2.7) |
| speaker change | 940 | 29% | 21% | 1.5% (0.7-2.4) |
| overlap | 335 | 8% | 9% | 2.0% (0.8-4.0) |
| other flagged | 227 | 8% | 16% | 3.8% (0.9-8.4) |

Bad audio brings more errors, but an error there is no more likely to be serious, and over half the
serious errors sit in clean audio. Only 175 sentences were rated serious, so the per-data-set rows
in the file are thin. Measure 1 (changed sentences per 100, no judge) does rise with the audio,
because there are more errors to change a sentence: Supreme Court 2.9 clean, 6.8 at a speaker
change, 24.1 in overlap; CORAAL 10.8 / 19.9 / 37.8.

**2. Error rate on clean audio, and how much of each data set it is** (`clean-audio.csv`):

| | Share of words in clean seconds | Qwen3 | Nemotron | Parakeet | Whisper |
|---|---|---|---|---|---|
| Supreme Court | 91% | 3.05 (all audio 4.12) | 3.73 (4.87) | 4.14 (5.47) | 4.43 (5.52) |
| CORAAL | 74% | 10.58 (12.74) | 9.74 (12.15) | 10.78 (13.05) | 13.69 (16.32) |
| Earnings-22 | 89% | 9.37 (10.77) | 9.62 (10.48) | 10.21 (11.42) | 11.21 (12.23) |
| EdAcc | 79% | 8.72 (10.85) | 9.71 (12.73) | 10.18 (12.58) | 10.47 (13.24) |

Clean audio is easier but not solved: the best engine still gets about 3 words in 100 wrong on
clean Supreme Court speech, and about 9 to 10 on the other three.

**3. Where the errors are** (`error-shares.csv`). Share of words against share of errors:

| | clean | speaker change | overlap | other flagged |
|---|---|---|---|---|
| Supreme Court | 90.7% of words, 69.7% of errors | 4.6%, 15.4% | 1.4%, 10.9% | 3.3%, 4.1% |
| CORAAL | 74.4%, 61.4% | 9.3%, 16.7% | 2.2%, 6.2% | 14.1%, 15.8% |
| Earnings-22 | 88.8%, 79.9% | 1.9%, 2.9% | 0.2%, 0.5% | 9.2%, 16.8% |
| EdAcc | 79.4%, 62.9% | 9.9%, 18.0% | 3.2%, 10.0% | 7.5%, 9.2% |

Most errors are in clean audio, because most audio is clean. If overlap and speaker-change seconds
had the clean rate, Supreme Court errors would fall by about 22% (9.8 + 11.9 points), EdAcc by 18%,
CORAAL by 13%, Earnings-22 by 1.5%.

**4. Do engines add words where nobody speaks? Less than where someone does** (`insertions-by-speech.csv`;
corrected 11 Dec 2026, see the corrections below). Inserted tokens per minute are lower in seconds
with no speech (Silero under 0.1) than in seconds with speech for three engines on the Supreme Court
(Whisper 0.42 against 0.81, Qwen3 0.21 against 1.34, Nemotron 1.14 against 1.94) and about level for
Parakeet (1.60 against 1.71); 92% to 95% of Supreme Court insertions fall in speech seconds. Until 11 Dec
this paragraph said "about the same" (Whisper 0.81 against 0.81, Qwen3 0.99 against 1.31): the
seconds it called "no speech" were mostly mislabelled speech. Long silences (5 s or more) hold under 2% of insertions
everywhere. Parakeet is the exception worth a look: in long silences it has 9 to 16 bursts an hour
of three or more inserted words with no reference word, against 0 to 8 for the others (the silences
total only a few hours). Caveat: Qwen3's and Nemotron's word times come from a forced aligner, so
where their insertions fall is less sure.

**5. Error rate against the continuous scores** (`dose-response.csv`). It rises step by step, so
the results do not hang on where a threshold was put:

| pyannote overlap probability | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| under 0.01 | 3.3% | 9.2% | 10.2% | 8.5% |
| 0.03 to 0.1 | 14.9% | 18.3% | 15.7% | 17.3% |
| 0.2 to 0.3 | 26.5% | 27.5% | 18.6% | 27.3% |
| 0.5 to 0.7 | 36.7% | 37.2% | 37.9% | 38.0% |
| 0.9 to 1 | 43.5% | 51.0% | too few | too few |

| SNR, seconds with no overlap or speaker change | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| 0 to 5 dB | 21.9% | 19.0% | 28.9% | 24.9% |
| 10 to 15 dB | 13.5% | 13.7% | 17.2% | 18.1% |
| 20 to 25 dB | 4.8% | 10.5% | 11.9% | 12.8% |
| 30 dB (the cap) | 2.8% | 7.4% | 10.3% | 8.2% |

Even a 1 to 3% overlap probability, far under the label's threshold, goes with nearly three times
the Supreme Court's base rate, so the yes/no label understates how much speech is touched.

**6. Is one engine hurt more than another?** (`engine-robustness.csv`; the model with
engine-by-condition terms, Whisper the comparison, clustered by recording.) In overlap on the
Supreme Court, Qwen3 and Parakeet lose 1.49 times as much as Whisper (1.44-1.55 and 1.45-1.54) and
Nemotron 1.28 times (1.23-1.34); at a speaker change all three lose about 1.28 times as much. On
CORAAL overlap Nemotron loses 1.50 times as much as Whisper (1.44-1.55), Parakeet 1.24, Qwen3 1.14;
on EdAcc only Nemotron differs (1.32, 1.22-1.42). Low SNR hurts the engines about equally (all
within 1.0 to 1.2). Whisper degrades least but starts from the highest error rate.

**7. How much does the error rate vary by person?** (`speakers.csv`.) Observed errors over the
errors the model expects from the audio conditions and the engine alone; 1.0 is "as expected".

| Speakers with 3,000+ words | Number | 10th percentile | Median | 90th percentile |
|---|---|---|---|---|
| Supreme Court advocates | 200 | 0.60 | 0.88 | 1.30 |
| Supreme Court justices | 13 | 0.88 | 1.08 | 1.50 |
| CORAAL interviewees | 178 | 0.45 | 0.88 | 1.44 |
| EdAcc speakers | 33 | 0.65 | 0.94 | 1.25 |
| Earnings-22 speakers | 38 | 0.46 | 0.66 | 1.05 |

The person matters about as much as a speaker change does: a factor of two to three between the
10th and 90th percentile. Justices, lowest to highest (ratio, 95% interval over recordings):
Jackson 0.80 (0.76-0.85), Kagan 0.87 (0.84-0.90), Barrett 0.93 (0.87-0.99), Sotomayor 0.98
(0.95-1.01), Alito 1.04 (1.01-1.08), Kavanaugh 1.05 (0.98-1.12), Thomas 1.08 (1.02-1.15), Breyer
1.16 (1.13-1.20), Roberts 1.31 (1.27-1.37), Gorsuch 1.32 (1.28-1.36), Scalia 1.43 (1.36-1.51),
Kennedy 1.52 (1.46-1.58), Ginsburg 1.60 (1.53-1.67). These are not a ranking of how clearly anyone
speaks: Scalia, Kennedy and Ginsburg appear only in the older terms' recordings; the Chief Justice
speaks mostly short procedural turns; and names, case citations and cut-off sentences count as
errors like any other. Why any one speaker is high is **[Untested]**.

**8. EdAcc by first-language group** (`accent-edacc.csv`; in the model in place of
English-or-not; against the 20 English-only speakers at 11.6%):

| Group (speakers) | Adjusted error rate | Rate ratio (95%) |
|---|---|---|
| East and Southeast Asian (24) | 16.5% | 1.42 (1.13-1.77) |
| African (12) | 13.6% | 1.17 (0.97-1.41) |
| Romance (27) | 11.8% | 1.02 (0.84-1.23) |
| South Asian (13) | 11.2% | 0.96 (0.74-1.24) |
| Slavic and Baltic (15) | 10.8% | 0.93 (0.77-1.14) |
| Arabic and Hebrew (3) | 8.9% | 0.77 (0.62-0.95) |

The English-or-not split hid a difference: speakers whose first language is East or Southeast Asian
have about 1.4 times the error rate, which matches Earnings-22's Asian-region calls (2.1 times; 1.3-1.7 without the five calls whose references are broken). [Corrected 11 Dec 2026, overnight audit, part 08]
The other groups are not distinguishable from English-only speakers. The groups are small (3
speakers in the last row), the grouping is ours from each speaker's own survey answer, and
Caribbean and other-European speakers were too few to estimate.

**9. Checks of the labels that need no listening** (`label-checks.csv`).
- *Syllable counter.* Against the reference's own syllables per second (a rough vowel-group count
  of the reference words, 5-second windows, clean seconds), the counter's rate correlates only
  moderately: Spearman 0.50 Supreme Court, 0.46 EdAcc, 0.38 CORAAL and Earnings-22. Its labels do
  point the right way: Supreme Court seconds labelled fast have 5.0 reference syllables a second,
  slow 3.4, neither 4.3 (CORAAL 4.4 / 3.2 / 3.7). So "fast speech does not raise errors" rests on a
  weak measure of speed and should be said with that caveat.
- *"Uncertain language".* It covers 3% of Supreme Court audio but 15% of CORAAL, 32% of EdAcc and
  34% of Earnings-22, and its commonest top guess is Welsh (4,714 of 6,570 Supreme Court spans),
  with Latin and Maori. It is the language model failing on accented or unusual English, not a
  finding about language. It is not noise either: in clean seconds the error rate is higher where
  it fires (Supreme Court 5.3% against 3.8%; CORAAL 13.2 against 10.7; Earnings-22 10.9 against 9.6;
  EdAcc 10.0 against 9.7), so it may be picking up speech the engines also find harder.
- *"Music" and "vehicle" in Supreme Court audio.* Music: 778 spans, 1,287 s, in 231 of 258
  recordings, 119 confident, median 2 s, spread evenly (13% in the ten recordings with most).
  Vehicle: 522 spans, 837 s, 159 recordings, only 2 confident. Short, scattered and mostly
  low-confidence: these look like false alarms of the sound-event model, not events. Unheard.

**The notebook.** `notebooks/audio-conditions.ipynb` is the stand-alone write-up of Sections 6.9 and 6.10. It
reads only `findings/audio-conditions/`, refits the Poisson model itself from `model-cells.csv.gz` (the
model's input added up to recording x engine x conditions x speaker group; 95,945 rows) and asserts that
its 60 rate ratios match `adjusted.csv` (largest difference 0.0005). The audio labelling and the
word-by-word line-up happen before it and are not rerun there.

### 6.11 Hypothesis 15: the audio-condition findings on two held-out terms (10 December 2026)

The results of 6.9 and 6.10 were found by looking, so the Supreme Court ones were tested on October
Terms 2016 and 2018 (135 arguments, 134.2 hours), which had been transcribed by the same four engines
but never labelled. The plan (`hypothesis-tests.md`, "Hypothesis 15") and the test script
(`tools/audio_conditions/heldout_test.py`) were committed before any held-out figure existed. Rule:
confirmed if the held-out 95% interval excludes 1 on the original's side and the estimate is within a
factor of 1.5. All twelve predictions are confirmed. Files: `findings/audio-conditions/heldout/`.
Figures here are the corrected run's (11 Dec 2026); see 6.12 for what moved.

| Prediction | Original (258 arguments) | Held out (135 arguments) | Verdict |
|---|---|---|---|
| 15a. Overlap only | 8.09x (7.80 to 8.38) | 7.22x (6.88 to 7.59) | confirmed |
| 15b. Overlap and a speaker change | 7.89x (7.65 to 8.14) | 7.14x (6.84 to 7.46) | confirmed |
| 15c. Speaker change only | 3.98x (3.89 to 4.07) | 3.76x (3.59 to 3.94) | confirmed |
| 15d. Low or very low signal-to-noise, adjusted | 1.62x (1.57 to 1.68) | 1.64x (1.57 to 1.72) | confirmed |
| 15e. Raw low-SNR ratio over the adjusted one, 2 or more | 3.81 (6.18 over 1.62) | 3.94 (6.48 over 1.64) | confirmed |
| Justice against advocate | 1.26x (1.23 to 1.30) | 1.26x (1.21 to 1.31) | confirmed |
| Poor quality | 1.20x (1.12 to 1.30) | 1.20x (1.035 to 1.385), 36 recordings | confirmed |
| Fast speech | 1.09x (1.07 to 1.12) | 1.05x (1.01 to 1.08) | confirmed |
| Slow speech | 0.87x (0.83 to 0.90) | 0.83x (0.80 to 0.87) | confirmed |
| Overlap and speaker changes: under 10% of words, over 20% of errors | 6% and 26% | 6.0% and 25.8% | confirmed |
| Best engine on clean seconds between 2.5% and 3.7% | 3.05% (Qwen3) | 3.17% (Qwen3) | confirmed |
| Whisper's error rate rises least in overlap | every other engine above 1 | Qwen3 1.44 (1.38 to 1.515), Parakeet 1.51 (1.44 to 1.58), Nemotron 1.17 (1.07 to 1.28) | confirmed |

**What was run, and what differed from the plan.** The labelling tools ran on the 135 arguments
(134.2 hours of audio) from 14:39 to 18:41 on 10 December, every family reaching 135 of 135 with no
failures. `master_tables.py` built the word and second tables (483,017 seconds; no recording failed the
count check), and `heldout_test.py`, committed in fd9bfa6 before any held-out result existed, wrote the
verdicts. No analysis code was changed to run on these terms. Between the two runs the code review's repairs were made to the
labelling tools (the timing of the speech labels and the poor-quality label; 6.12), and `heldout_test.py` now reads a missing label
column as zero, which cannot touch these terms. [Corrected 13 Dec 2026; was "No tool was changed after the results of that first run were seen"] The figures in the table are the second run's, made on
11 December after a timing fault in the speech labels was repaired (below). Three things to know: the speaker-score worker gave up at 19 of 135 because it had
caught up with the step that prepares the audio, and was restarted by hand (same code, same settings);
"reverberant speaker" and "narrowband" were found nowhere in these terms, so those two columns are
absent (the original run found no reverberant speaker on the Supreme Court either); and fast and slow speech are defined against
each recording's own rate, so no cut was taken over the 135 arguments (6.12). [Corrected 13 Dec 2026; was "are cut within the 135 arguments, as the plan said"]

**Read with care.**

- *The overlap ratios are a little smaller on the held-out terms.* 15a and 15b came out near 7.2x
  and 7.1x against 8.1x and 7.9x, and the two intervals do not overlap. That is well inside the factor of 1.5 the
  plan allowed, so the verdict is "confirmed", but the honest figure for overlap is "about 7 to 8 times",
  not 8.09.
- *Two of the secondary results only just pass.* Fast speech (lower end 1.01) and poor quality (lower end
  1.035, from 36 recordings and 78 labelled spans, none of them "certain") clear 1 narrowly. "Poor quality"
  is still marked "do not use" in this folder's README, and this result does not change that.
- *Five of the twelve are the plan's main predictions (four ratios and 15e); nothing was corrected for making twelve.* [Corrected 11 Dec 2026, overnight audit, part 01; was "Four of the twelve predictions are the plan's main ratios"]
  The main ones are nowhere near the line, so a correction would not change them.
- *What the plan said it could not test still stands.* Only the Supreme Court has held-out audio. The
  two terms share justices and a courtroom with the original four. The labels are a program's, and in
  overlap the reference transcript is itself unsure (17 clips heard), so 15a and 15b say engine and
  record disagree there as often as before, not that the engine is wrong that often.
- *Nemotron is worse on the held-out terms.* Its error rate there is 6.22% against 4.87% on the four terms;
  without Nemotron the raw overlap ratio is 9.56x held out against 9.80x
  (`findings/overnight-audit/01-overlap-heldout-by-engine.csv`). [Corrected 11 Dec 2026, overnight audit, part 01]

### 6.12 Corrections to 6.9 to 6.11 after a code review (11 December 2026)

**Corrections after a code review (11 December 2026).** The author ran a review of the unpushed work and
said "Do all" to its fifteen findings. Three reach these results.

- **Silero's per-second values were out of time.** `prepare.py` cut Silero's probabilities into
  seconds 31 at a time, but there are 31.25 a second, so `speech_prob_mean` and `speech_prob_max`
  described audio 0.8% earlier than their second: 24 seconds early by second 3,000. The speech
  spans' own times were always right, so the families that ran on the card were not affected.
  `prepare.py --fix-frames` rebuilt the per-second files from the saved 32 ms values (worked out
  again from the audio for the held-out terms), keeping the old files as `*.v1.csv`. The side of
  0.5 changed in 13.7% of Supreme Court seconds, 37.8% of CORAAL's, 31.3% of Earnings-22's, 31.0%
  of EdAcc's and 12.7% of the held-out terms'. Then `noise.py`, `events.py` and `quality.py
  --collect`, `master_tables.py --join`, `condition_model.py`, `condition_followups.py` and
  `heldout_test.py` were run again for both sets. A check that the repair is right: Brouhaha's and
  Silero's speech detectors now agree second by second at kappa 0.39, where it was 0.13.
- **What moved.** Low-SNR seconds: 74,029, was 79,661. Low or very low SNR with the other
  conditions held equal, Supreme Court: 1.62x (1.57 to 1.68), was 1.65x (1.60 to 1.71); EdAcc 1.58x,
  was 1.63x; CORAAL 1.25x, was 1.27x; Earnings-22 2.02x, unchanged. Raw over adjusted on the Supreme
  Court: 3.81, was 3.74. Overlap only 8.09x (7.80 to 8.38), was 8.03x; overlap and a speaker change
  7.89x, was 7.85x; speaker change only 3.98x, was 3.97x. Words and errors in overlap or speaker
  changes, fast and slow speech, justices and poor quality: unchanged to the figures quoted.
  Clean-audio error rates moved by at most 0.04 points (CORAAL and EdAcc). Sound-event labels: none changed. The one conclusion that changes is the
  insertions paragraph (follow-up 4).
- **More words now have no SNR.** The SNR of a second is taken only over frames where Brouhaha
  and one other detector (Silero or pyannote) both hear speech. Words in seconds with no such frame:
  Supreme Court 2.8% (was 0.6%), CORAAL 11.1% (7.5%), Earnings-22 5.2% (2.5%), EdAcc 8.3% (3.7%).
  This is the repair working: the mistimed Silero values were close to a random flag and filled the
  gaps between the detectors. pyannote's values are the same in both runs (checked).
- **Held-out test (hypothesis 15): all twelve still confirmed.** Overlap only 7.22x (6.88 to 7.59),
  was 7.20x; overlap and a speaker change 7.14x, was 7.13x; speaker change only 3.76x, unchanged;
  low SNR adjusted 1.64x (1.57 to 1.72), was 1.65x, against the refit original 1.62x; raw over
  adjusted 3.94, was 3.90. The test was run again after its results were first seen, because its
  inputs were corrected; the first run's files are in git at commit 0727b22.
- **"Poor quality" labels** now read the collected voice and language spans, not stale part
  files, and use the same 4,500 Hz narrowband cut as `voice.py` and `noise.py`: the same 3,731
  spans, 117 marked certain (was 139). The model uses the label whether certain or not, so its
  1.20x did not move. The label is still marked "do not use".
- **"Deleted by all four engines"** in `overlap-error-types.csv` was counted inside each kind of
  second and understated. Counted per word: 16.5% in Supreme Court overlap (was 10.4%), 12.1% with
  one speaker (was 10.3%). On CORAAL and EdAcc overlap is still at or below one speaker.
- **Pauses:** the first and last pause of a recording are no longer marked "cut by the excerpt's
  edge" in the full run.
- Since this note was written, 6.9 to 6.11 and the audio lines of section 2 have been brought up to
  the corrected run (each says so at its top). 5.12 keeps the first run's counts as history, with the
  corrected ones noted beside them. The CSV files are the corrected ones. The old collected files are in `before-fix-11dec/` in each
  run's folder on `D:`.

The audio page was preview-only by code (`build_public.PREVIEW_ONLY`) until it was published at 22:56 on 11 December; that list is now empty. [Updated 13 Dec 2026] "Fast" and "slow" speech are relative to the recording's own rate (more than 1.28 standard deviations), in both runs; the hypothesis 15 plan's "tenth of the data set" described the pilot. `rebuild.py` now fingerprints the audio and severity pages' result files; `judge_failures.py` retries dropped connections on batch status and results; `supervise.py` holds, and does not collect, a family that gave up.

### 6.13 The gap between data sets with measured audio quality held equal (11 December 2026)

Sections 6.13 to 6.17 are the five finished parts (A to E) of a second overnight job the author asked for on
the night of 10 to 11 December. Subagents did each part and wrote new scripts and new tables only. No GPU,
paid call or network request was used. The summary is `final-paper/overnight-2.md`; the tables and the six
reports are in `findings/overnight-2/`. **All of it was looked at after the results were known: [Post hoc]
throughout, and none of it is a planned test.** "Error rate" here is the pooled word error rate under the
benchmark rule unless said.

**What was asked (part A).** CORAAL, Earnings-22 and EdAcc have two to three times the Supreme Court's error
rate. Do they stay worse once the measured quality of the audio is held equal?

**What was counted.** Word errors (substituted, deleted and inserted words) of the four main engines, from
the same word-by-word line-up as every other finding. This is a Python rule; no judge is involved.

**Out of what.** Reference tokens, each counted once per engine, in every second of all 730 recordings (no
sample): 13,088,567 for the Supreme Court, 6,544,065 for CORAAL, 3,927,746 for Earnings-22 and 1,219,944 for
EdAcc. The quality measures are the audio labels of 5.12: SNR, reverberation (C50), DNSMOS, STOI, SI-SDR,
PESQ, narrowband and "reverberant speaker". They are programs' estimates.

**Code and files.** `tools/overnight2_dataset_gap.py` (it needs the master tables of 5.12, which are outside
the repository); `findings/overnight-2/A-support.csv`, `A-matched.csv`, `A-standardised.csv` and
`A-regression.csv`; report `findings/overnight-2/parts/A-dataset-gap-audio-quality.md`. The figures below are
the second run's, made on 11 December after the speech labels were repaired (6.12). The first run's three
headline ratios were 1.66, 2.00 and 1.73.

**Result. The gap holds for ordinary audio.**

| | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| Raw error rate, four engines together (ratio to the Supreme Court) | 4.99% | 13.57% (2.72) | 11.23% (2.25) | 12.35% (2.47) |
| Ratio with the quality measures held equal | 1 | 1.54 (1.44-1.66) | 1.78 (1.63-1.95) | 1.71 (1.58-1.84) |
| Ratio with quality and turn-taking (overlap, speaker change) held equal | 1 | 1.67 (1.57-1.78) | 1.97 (1.81-2.15) | 1.69 (1.57-1.82) |
| Error rate on seconds that are good by every measure, with one speaker | 3.14% | 8.21% (2.61) | 7.87% (2.51) | 6.82% (2.17) |
| Ratio with each data set re-weighted to the Supreme Court's mix of SNR, STOI and SI-SDR | 1 | 1.87 | 1.79 | 1.91 |

The second and third rows are from a Poisson regression (a model for counts) with a term for each data set,
each engine and each band of each quality measure; the ranges are 95% intervals clustered by recording (730
recordings). The re-weighted row's ranges come from resampling recordings 300 times and are in
`A-standardised.csv`.

- No range comes near 1, and the gap holds for each engine alone: 1.42 to 2.24 (lowest, Parakeet on CORAAL).
- **The gap is not the same size everywhere.** Inside the same SNR band the ratios are 2.48 to 3.36 at the
  30 dB cap and 0.69 to 1.18 under 15 dB. So in the worst audio the Supreme Court is as bad as the others.
  Those seconds hold 2.5% of the Supreme Court's words.
- **The size depends on the method**: about 1.7 to 2.0 from the main model, 1.5 to 2.6 across every method
  tried. Every version is well above 1.
- **The Supreme Court is not the cleanest data set by SNR.** Earnings-22 and EdAcc have 68% and 66% of their
  words at the 30 dB cap; the Supreme Court has 36%.

**Limits.** Nobody listened to check any quality label. SNR is capped at 30 dB. The data sets overlap well on
SNR, C50 and DNSMOS and badly on STOI and SI-SDR (98% of Supreme Court words score 0.95 or more on STOI; 37% of
EdAcc's do). Recording bandwidth for Earnings-22 and speech level for CORAAL could not be held equal at all,
because there is no shared range. The model gives every data set the same quality effects, which is not true:
the single ratio averages a gap of about 2.5 to 3.5 in good audio and about 1 in the worst. Not controlled:
accent and dialect, speaking style, each reference's conventions, topic, and what the engines were trained
on. So the result says the gap "holds after controlling for measured audio quality". It does not say that
audio quality explains any share of the gap, or what causes the gap.

### 6.14 A random set of cards (11 December 2026)

**What was asked (part B).** The site's cards are chosen to be interesting, so ratings on them cannot speak
for a typical error. What does a set of cards drawn at random look like?

**What was counted.** 300 sentences with an error: 100 each for the Supreme Court, CORAAL and EdAcc. In each
data set the sentences were sorted by the frozen severity model's score (its chance that the error is
serious, 5.9), cut into five bands of equal size, and 20 were drawn from each band with seed 20261211. No
judge and no person chose a card.

**Out of what.** Every sentence where one of the four main engines differs from the reference, in the
severity tables of 5 December: 319,897 for the Supreme Court, 482,371 for CORAAL and 51,831 for EdAcc. Each
card stands for its band's pool divided by 20: about 3,199 sentences (Supreme Court), 4,824 (CORAAL) and 518
(EdAcc). Earnings-22 is not in the set.

**Code and files.** `tools/overnight2_random_cards.py` (`build`, `page`, `serve`);
`findings/overnight-2/B-random-cards-sample.csv` (300 rows, no ratings), `B-random-cards-bands.csv`,
`B-random-cards-skipped.csv`; the local page `findings/overnight-2/random-cards/index.html`, which uses the
site's own card code. The page's data file and the 300 clips (115.8 MB) are kept out of the repository; the
script remakes them. Report: `findings/overnight-2/parts/B-random-cards.md`.

**Result.** The 300 cards exist on a local page. **Nothing is published, the page has no rating questions,
and nobody has listened to a clip**; the page was checked by browser automation only. One drawn sentence was
skipped as stale (its error is gone from today's transcript) and the next in the random order replaced it. 48
of the 300 are sentences the engine left out entirely (CORAAL 24, EdAcc 13, Supreme Court 11). The draw could
not go by the site's "interest" score, because that score covers only 1,335 spots that the searches and the
judge had already put forward (`findings/screening/card-scores.csv`).

**Limits.** The bands are by the severity model's score, not by interest. Four fifths of error sentences score
under about 2%, so five equal bands are close to a plain random sample and only the top band holds serious
errors. Nothing was left out for being dull, faint, cross-talk or a name. The draw is not balanced by engine
(Whisper 81, Parakeet 77, Qwen3 72, Nemotron 70; computed here from the sample file). A sentence that became
an error only after 5 December is not in the pool. For a sentence an engine left out, the clip is centred on a
borrowed time and may sit a little off the speech. Seven decisions wait for the author before anything is
rated or published, among them whether to publish at all, where ratings would be stored, who rates, and how
CORAAL's non-commercial licence is kept on a new page.

### 6.15 The scoring rules switched off one at a time (11 December 2026)

**What was asked (part C).** Where does the scoring's text normaliser change what is scored in a way a reader
would not expect, and how far can each rule move an error rate?

**What was counted.** Word errors under the benchmark rule, and again with one rule switched off at a time:
contractions left as written (OpenAI's contraction list emptied); fillers kept ("uh", "um", "hmm", "mm",
"mhm", "hm" counted as words); and the project's "hm" rule off. This is a Python rule; no judge.

**Out of what.** The reference's words under each rule, in all 730 recordings and all four engines (2,920
transcripts, not a sample). The script's benchmark scores match `findings/recordings.csv` for 2,920 of 2,920.
Also 181 made-up test sentences and 68 test pairs run through each rule.

**Code and files.** `tools/overnight2_normalizer_quirks.py`; `findings/overnight-2/C-wer-switches.csv` (the
rescoring), `C-contractions.csv`, `C-contraction-pairs.csv`, `C-other-rules.csv`, `C-other-pairs.csv`,
`C-word-forms.csv`, `C-probes.csv`, `C-probe-pairs.csv`; report
`findings/overnight-2/parts/C-normalizer-quirks.md`.

**Result.** Pooled error rate, %, from `C-wer-switches.csv`:

| Data set | Engine | Benchmark rule | Contractions as written | Fillers kept | "hm" rule off |
|---|---|---|---|---|---|
| Supreme Court | Qwen3 | 4.12 | 4.34 | 4.13 | 4.12 |
| | Nemotron | 4.87 | 5.10 | 5.74 | 4.87 |
| | Parakeet | 5.47 | 6.79 | 6.38 | 5.47 |
| | Whisper | 5.52 | 5.62 | 5.54 | 5.52 |
| CORAAL | Nemotron | 12.16 | 12.82 | 13.01 | 12.76 |
| | Qwen3 | 12.75 | 13.73 | 14.11 | 12.85 |
| | Parakeet | 13.05 | 13.90 | 13.39 | 13.15 |
| | Whisper | 16.33 | 17.37 | 17.84 | 16.42 |
| EdAcc | Qwen3 | 10.85 | 11.62 | 13.07 | 10.86 |
| | Parakeet | 12.58 | 13.31 | 13.68 | 12.59 |
| | Nemotron | 12.73 | 13.53 | 14.07 | 13.29 |
| | Whisper | 13.24 | 13.94 | 15.20 | 13.25 |
| Earnings-22 | Nemotron | 10.48 | 10.83 | 11.78 | 10.49 |
| | Qwen3 | 10.78 | 11.15 | 14.13 | 10.78 |
| | Parakeet | 11.42 | 11.73 | 12.82 | 11.42 |
| | Whisper | 12.23 | 12.53 | 15.46 | 12.23 |

- **The best engine on each data set stays the best under every switch**: Qwen3 on the Supreme Court and
  EdAcc, Nemotron on CORAAL and Earnings-22.
- **The order behind the leader depends on the rule.** On the Supreme Court Parakeet is ahead of Whisper
  (5.47 against 5.52) only because contractions are expanded: Parakeet spells contractions out (it wrote
  29,312 of the record's 41,448 contractions of the "it's" kind; the other engines 39,181 to 41,569). With
  contractions left as written Parakeet is 6.79 and last. On Earnings-22 Qwen3 is second (10.78, ahead of
  Parakeet's 11.42) only because fillers are dropped; with fillers kept it is 14.13 against 12.82.
- **The "hm" rule and Nemotron.** With the rule off Nemotron is 12.76 on CORAAL, 0.60 points higher, and
  still first (Qwen3 12.85). Its lead is 0.59 points with the rule and 0.08 without. On EdAcc it is 13.29
  (0.56 higher) and last of the four by 0.04. This corrects the overnight audit, which gave an upper bound of
  1.12 points and put Nemotron third on CORAAL.
- **Fillers.** Dropping them spares Parakeet 0.91 points and Nemotron 0.87 on the Supreme Court. On
  Earnings-22 it favours Qwen3 (3.36 points) and Whisper (3.23), because the reference keeps fillers and
  those two engines leave them out. This also corrects the audit, which said "about 2 points" on the
  Supreme Court.
- **The benchmark rule hides some tidying.** It treats a contraction and its full form, and "gonna" and
  "going to", as the same words. On CORAAL that hides up to 0.25 points of difference for Nemotron and 0.42
  to 0.58 for the other three (an upper bound: each such place taken as one error).
- **Two things in the figures a reader would not guess.** 0.80 to 0.96 points of every engine's CORAAL rate
  is a missing "mm-hmm" (a lower bound on the misses). On Earnings-22, 2,273 reference words that end in the
  ellipsis character leave a scored token ".." that no engine can match: 0.23 points on every engine.
- **Qwen3 at 5% error or less** is 77.5% of Supreme Court arguments under the benchmark rule, 74.4% with
  contractions left as written, and 68.2% under OpenAI's normaliser alone on whole texts.

Eight small faults in the project's own rules were found and **none was fixed**, because each fix changes
published figures: the ".." token; "$12.3 million" against the same amount in words counts as two errors
(0.02 to 0.10 points on Earnings-22); a possessive in EdAcc's all-capitals reference never matches (0.08 to
0.09 points); "mm-mm" (a no) is deleted (474 in CORAAL's reference); "under standing" is forgiven against
"understanding" (9 places on the Supreme Court); "twenty-four thousand" is not read whole; "ninth" is not
turned into "9th"; CORAAL's spelling "I'm'a" is not known. None changes an order.

**Limits.** Only three rules were scored again exactly. The other figures are upper bounds: every place
counted as one error, or every error in a short stretch that holds such a word. Stretches longer than eight
words a side (3% to 15% of an engine's errors) are not sorted. These are pooled counts with no resampling;
differences under about 0.3 points between two engines were within chance in the project's own tests. Nobody
listened to hear whether a speaker said "it's" or "it is". The package checked is `whisper_normalizer` 0.1.15;
the public leaderboard's copy may differ.

### 6.16 An NCRA-style rule beside the benchmark rule (11 December 2026)

**What was asked (part D).** How does each engine score under a rule built from the court reporters' own
grading guide, next to the benchmark rule?

**What the rule is.** `pipeline/scotus_asr/scoring/ncra.py`, written on 10 November from the NCRA's grading
guide "What is an Error?". It is the project's reading of that guide, not an NCRA program. It compares words
only: capitals and punctuation, which the guide also counts, were not run. It had never been used to score a
recording, so these figures are new.

**What was counted.** Substituted, dropped and added words on whole texts, under three rules: the benchmark
rule, OpenAI's normaliser alone (none of the project's rules, as a leaderboard would run it), and the
NCRA-style rule. A Python rule; no judge.

**Out of what.** The reference's words after each rule (2.3% to 4.1% fewer under the NCRA-style rule than
under the benchmark rule), in all 730 recordings and four engines.

**Code and files.** `tools/overnight2_normalizer_quirks.py`; `findings/overnight-2/D-wer-by-rule.csv`,
`D-wer-per-recording.csv`, `D-disagreements.csv`, `D-real-pairs.csv`, `D-probes.csv`, `D-probe-pairs.csv`;
notebook `notebooks/overnight2-normalizers.ipynb` (reads only `findings/overnight-2/`); report
`findings/overnight-2/parts/D-normalizer-notebook.md`.

**Result.** Pooled error rate, %:

| Data set | Engine | Benchmark rule | OpenAI alone | NCRA-style rule | NCRA-style minus benchmark |
|---|---|---|---|---|---|
| Supreme Court | Qwen3 | 4.12 | 4.54 | 5.18 | +1.06 |
| | Nemotron | 4.87 | 5.32 | 6.21 | +1.34 |
| | Parakeet | 5.47 | 5.91 | 7.52 | +2.04 |
| | Whisper | 5.52 | 5.90 | 6.14 | +0.62 |
| CORAAL | Nemotron | 12.16 | 12.53 | 12.99 | +0.83 |
| | Qwen3 | 12.75 | 13.17 | 13.97 | +1.22 |
| | Parakeet | 13.05 | 13.51 | 14.18 | +1.13 |
| | Whisper | 16.33 | 16.76 | 17.83 | +1.50 |
| EdAcc | Qwen3 | 10.85 | 10.95 | 12.28 | +1.43 |
| | Parakeet | 12.58 | 12.70 | 13.99 | +1.41 |
| | Nemotron | 12.73 | 13.43 | 13.93 | +1.20 |
| | Whisper | 13.24 | 13.42 | 14.62 | +1.38 |
| Earnings-22 | Nemotron | 10.48 | 10.95 | 11.84 | +1.36 |
| | Qwen3 | 10.78 | 11.13 | 11.97 | +1.19 |
| | Parakeet | 11.42 | 11.82 | 12.57 | +1.15 |
| | Whisper | 12.23 | 12.65 | 13.60 | +1.37 |

- **Every engine is 0.62 to 2.04 points worse under the NCRA-style rule, and the best engine on each data set
  is unchanged.**
- **The order behind the leader changes on the Supreme Court.** Whisper goes from last to second (5.52 to
  6.14) and Parakeet from third to last (5.47 to 7.52), because Parakeet spells out contractions and the
  NCRA-style rule counts that. On EdAcc Nemotron and Parakeet change places (0.06 points apart).
- **Recording by recording**, the best of the four engines differs between the two rules in 35 of 258 Supreme
  Court arguments, 33 of 271 CORAAL recordings, 3 of 76 EdAcc recordings and 21 of 125 Earnings-22 calls.
- **The 95% bar depends on the rule.** Share of the 258 Supreme Court arguments at 5% error or less: Qwen3
  77.5% under the benchmark rule and 50.4% under the NCRA-style rule; Nemotron 59.3% and 21.3%; Parakeet 34.1%
  and 1.9%; Whisper 29.5% and 15.9%.
- **Where the rules part.** In short stretches, places the benchmark rule counts as nothing and the
  NCRA-style rule as an error are worth 0.64 to 1.96 points; the other way, 0.00 to 0.11.

**Limits.** Nobody has graded these transcripts by the guide, so how close the rule comes to a human grader
is unknown. The figures should not be called what an NCRA grader would give. A hyphen difference counts as
two errors where the guide counts one (with joined or split words, the largest single part of the gap, 0.2 to 0.9 points; hyphens alone 0.02 to 0.75). The rule does
not know some spoken numbers, which charges the engines that write numbers in words. Dropping fillers is the
author's choice; the guide is silent. There are no ranges: Whisper's 6.14 and Nemotron's 6.21 on the Supreme
Court are 0.07 points apart, which is not beyond chance. `D-real-pairs.csv` and the notebook hold twelve
short Earnings-22 text excerpts; the author decides whether they may go anywhere public.

### 6.17 The one human rater's serious share, weighted back (11 December 2026)

**What was asked (part E).** The author rated 96 error sentences (5.10, 6.6) and called 24 serious. Those 96
were not a plain random sample. Weighted back to all the error sentences they stand for, what share does the
rater call serious, against the two judges on the same sentences?

**What was counted.** Sentences rated level 3 or 4, by one person (the author) and by the two LLM judges
(Sonnet and Qwen) on the same sentences. Each sentence is multiplied by its weight: one over its chance of
reaching the rater, which is the product of the two sampling steps.

**Out of what.** The 96 sentences the author rated (of 100 set aside; four were marked as badly lined up), in
83 recordings. The weights add up to 507,039 error sentences; the true pool is 498,497.

**Code and files.** `tools/overnight2_raters.py noah`; `findings/overnight-2/E-weighted-serious.csv`,
`E-crosstab-serious.csv`, `E-strata.csv`; report `findings/overnight-2/parts/E-noah-weighted.md`. These tables
hold counts, shares and ranges only. No sentence's rating was opened for this record.

**Result.**

| On the same 96 sentences | The author | Sonnet | Qwen |
|---|---|---|---|
| Rated serious (count) | 24 | 7 | 9 |
| Share, unweighted | 25.0% (16.5-34.3) | 7.3% | 9.4% |
| Share, weighted back | **14.8% (6.6-24.9)** | 1.5% (0.4-3.2) | 1.8% (0.6-3.5) |

- The weighted gap between the author and Sonnet is 13.3 points (5.0 to 23.3).
- On the 21 sentences where the author and Sonnet disagree on serious-or-not, 19 are serious to the author
  only and 2 to Sonnet only (McNemar's exact test, a paired test, p = 0.0002). Against Qwen it is 18 and 3
  (p = 0.0015).
- Ranges are from 5,000 resamples of whole recordings.
- A check that came out well: Sonnet's weighted share on the whole judged sample (1.9%, 1.65% to 2.16%) sits inside
  its range on these 96 (1.5%, 0.4% to 3.2%). [Corrected 13 Dec 2026: the sentence had the two the other way round, and 1.5% is not inside 1.65% to 2.16%]

**Planned or found after looking.** The weighting was asked for on 11 December, after the ratings were
seen. The plan for the ratings (5.10) did not include it. It is an added estimate, not a test.

**Limits.** One rater, who is the study's author; no second person rated these sentences. The estimate rests
on 24 serious sentences. Unequal weights cut the sample's worth to about 43 equally weighted sentences, and
one sentence can move the share by up to 3.5 points. The range is 18 points wide and should be given every
time. No ratio between the rater and a judge should be quoted, and no weighted share for one data set (each
rests on 22 to 25 sentences). The four unrated sentences are treated as missing at random. Whether the rater
would give the same levels a second time was not checked. It is one court reporter's standard, not "the
human standard".

**Part F, other raters on the public site.** This part was not done overnight: the site's ratings are only
in the online database and the job allowed no network request. On the afternoon of 11 December the author
downloaded the answers (the file stays outside the repository) and `tools/overnight2_raters.py site` was run
on it (`findings/overnight-2/README.md`, "Part F run on 11 December 2026"; `F-rater-counts.csv`,
`F-agreement.csv`). There are two raters and 62 answers: one account gave 51 and the other 11. The two rated
9 clips in common. The script gives agreement only from 10 shared clips up, so that a table of totals cannot
be read back into one person's answers. **So there is no agreement figure yet.** Which of the two accounts
is the author's is not certain. The rating queue was not random, so nothing here is a rate for errors in
general.

### 6.18 Two follow-up checks to the overnight jobs (11 December 2026)

After the audit and the second job, the author asked whether any finding needed a second look. Two checks
against existing files were made (`tools/followup_11dec.py`; `findings/followup-11dec/README.md`,
`engine-per-hour.csv`, `earnings22-two-references.csv`). No paid call, no GPU. Both are **[Post hoc]**.

**Check 1. Is Whisper still lowest on the Supreme Court when serious errors are counted per hour of audio?**
The worry: a "serious share" divides by an engine's error sentences, and the scoring rule sets how many of
those each engine has. Per hour of audio that worry goes away.

*Counted:* error sentences Sonnet rated level 3 or 4 (an LLM judge reading text), weighted back to all error
sentences, both draws (`findings/severity/judged-profile-v2.csv`). *Out of:* hours of audio, through each
engine's error sentences per hour (`findings/severity/profile-by-engine.csv`; a Python rule).

| Supreme Court, both draws | Error sentences an hour | Serious share | Serious an hour (95% range) |
|---|---|---|---|
| Whisper | 270 | 0.56% | 1.5 (1.0 to 2.2) |
| Qwen3 | 233 | 1.39% | 3.2 (1.6 to 5.2) |
| Nemotron | 245 | 1.79% | 4.4 (2.7 to 6.5) |
| Parakeet | 283 | 1.70% | 4.8 (3.1 to 6.7) |

**Yes.** Whisper's range sits below Nemotron's and Parakeet's and overlaps Qwen3's. By the site's stricter
rule the figures are 0.8, 2.8, 3.8 and 3.1.

Cautions. **The result comes from the sample weights.** Sonnet rated about the same number of sampled
sentences serious for each engine (38 for Whisper, 37 for Qwen3, 42 for Nemotron, 60 for Parakeet, of about
1,000 each). Whisper's are in sampling groups that stand for few sentences, and nobody has traced which
groups. The ranges cover the share only; the error sentences per hour are treated as known. Nemotron's
error-sentence count is from the 5 December table, before its repair. It was found after looking, among 24
pairs, with no correction. The judge is Sonnet, whose standard is far more lenient than the one human
rater's (6.17).

**Hypothesis 8 is not affected.** It compares the combined transcript with Qwen3 alone, and Qwen3 leads on the
Supreme Court under every rule tried (6.15, 6.16). Its trust table goes by which engines agree, not by rank.
Whether its "6.7% fewer errors" holds under another scoring rule was not tested.

**Check 2. How much of the Earnings-22 gap is the reference?** 6.13 scored Earnings-22 against its main
reference, the verbatim one. Ten calls (11.1 hours) also have a clean reference from a second professional
transcriber.

*Counted:* word errors under the benchmark rule (a Python rule; no judge), scored on 11 December on the runs
the line-up uses. *Out of:* the reference's words on the ten calls; the Supreme Court column is all 258
arguments.

| Ten calls, benchmark rule | Verbatim reference | Clean reference | Supreme Court | Ratio, verbatim | Ratio, clean |
|---|---|---|---|---|---|
| Qwen3 | 7.09% | 9.09% | 4.12% | 1.7 | 2.2 |
| Nemotron | 7.57% | 9.50% | 4.87% | 1.6 | 2.0 |
| Parakeet | 8.05% | 10.62% | 5.47% | 1.5 | 1.9 |
| Whisper | 9.59% | 6.50% | 5.52% | 1.7 | 1.2 |
| Four engines | 8.08% | 8.93% | 4.99% | 1.6 | 1.8 |

- **The gap stays.** The four engines together are about as far from the clean reference as from the
  verbatim one, so the style of the reference does not explain the gap.
- **Which engine looks best does not stay.** Whisper is last of four against the verbatim reference and first
  against the clean one; for Whisper alone the gap nearly closes (1.2).
- **The two human transcripts differ from each other by 10.1%** under the same rule. That is more than any
  engine differs from the reference that suits it.
- The ".." fault of 6.15 is 9,092 of the 440,965 Earnings-22 errors in 6.13 (2%). It moves the raw ratio from
  2.25 to about 2.20.

Cautions. Ten calls and no ranges. They are easier than the whole set: the four engines average 11.2% on all
125 calls against the verbatim reference and 8.1% on these ten. The ratios are raw, with no audio quality
held equal, so they are not the 2.0 of 6.13. The stored table
`findings/earnings22/subset10-two-references.csv` is from 1 November and was not used.

### 6.19 Hypothesis 16: a combining model that also sees the audio (13 December 2026)

Source: `findings/combine-audio/README.md`, `result.csv`, `cv.csv`, `same-family.csv`; plan and result in
`hypothesis-tests.md`, "Hypothesis 16"; tool `tools/combine_audio.py`. Plan and tool committed before anything
was fitted (7361062c); the two models frozen before any test recording was scored (c7a26aa7).

**The question.** The combining models of H8 and H14 read only the engines' words. The author asked (12 Dec) whether
a model that also sees the audio quality would choose better between engines, since some engines might do
better under some conditions. On 12 Dec Claude answered with a table of each engine's error rate under each
audio condition, from `findings/audio-conditions/model-cells.csv.gz`, and advised against building the model:
Qwen3 led in every condition on the Supreme Court except overlapping speech, 1.4% of the words. That table
fitted no model and was not saved. The author, 13 Dec: "I'd say we need a model that considers audio to actually test
if it makes an improvement or not."

**What was built.** Two models by H14's recipe (a chance for each candidate at every slot where the four engines
disagree; four kinds of model, eight settings, four margins; five folds of whole recordings), on the same 130
explore-half arguments (122,587 disputed slots, 260,396 candidates). *Text only* sees H14's 24 features. *Text
and audio* sees those and 28 values from the audio-condition tools (5.12), read from the per-second table at
the start of Qwen3's word: pyannote's chance of overlap, speaker count and chance of speech, overlapping turns,
speakers active, speaker changes, Silero's chance of speech, two loudness measures, Brouhaha's signal-to-noise
ratio, C50 and "other speech", syllable rate, pitch, energy above 4 kHz, DNSMOS overall, SQUIM's STOI and
SI-SDR, PANNs' laughter, cough and music, and the chance of English; five of them also as a five-second mean.
Neither model reads the record. The candidates were rebuilt for both, because Nemotron's repair of 8 Dec
changed the candidates of 5 of the 130 training arguments since H14's were cached.

**Cross-validation on the explore half** (errors per 100 words; Qwen3 alone 4.057).

| | Text only | Text and audio |
|---|---|---|
| Shallow tree (4 levels) | 3.764 | 3.764 |
| Logistic regression | 3.743 | 3.742 |
| Random forest | **3.679** | 3.667 |
| Boosted trees | 3.683 | **3.655** |

The text-only model is the forest (its 3.679 matches H14's 3.680) and the audio model is the boosted trees:
0.65% fewer errors in cross-validation. The shallow tree never picks an audio feature. A forest given both
lists puts 9% of its importance on the 28 audio features.

**The test** (October Terms 2016 and 2018 together, once; paired sign-flip, one-sided; bar set beforehand: 2%
fewer errors than the text-only model).

| Set | Arguments | Qwen3 alone | Trust table | Text only | Text and audio | Audio against text only |
|---|---|---|---|---|---|---|
| **OT2016 and OT2018 (the test)** | 135 | 4.195 | 3.941 | 3.864 | 3.866 | **0.05% more errors [0.32% more, 0.20% fewer], p = 0.70; better in 68, worse in 58** |
| OT2016 alone (description) | 64 | 4.339 | 4.120 | 4.063 | 4.081 | 0.45% more [0.85% more, 0.08% more] |
| OT2018 alone (description) | 71 | 4.067 | 3.780 | 3.686 | 3.674 | 0.33% fewer [0.00%, 0.69%] |
| Confirm half (already seen) | 128 | 4.176 | 3.895 | 3.792 | 3.762 | 0.78% fewer [0.50%, 1.06%] |

**Verdict: no gain shown.** H0 is not rejected, and the top of the range is a tenth of the bar. The gain shrank
as the recordings moved away from the training ones: 0.65% in cross-validation, 0.78% on the confirm half (the
same four terms as the training half), 0.33% on OT2018, and the wrong way on OT2016. Both learned models still
beat the trust table on the test by about the same amount (text only 1.94% fewer errors, audio 1.89%) and Qwen3
alone (7.89% and 7.84%).

**A check added after the result was seen** [Post hoc] (`same-family.csv`). The two chosen models are different
kinds, so each kind was fitted with and without the audio. On the two test terms: forest, 0.03% more errors
with audio [0.23% more, 0.18% fewer]; boosted trees, 0.11% fewer [0.13% more, 0.36% fewer]. Same pattern by term.

**Cautions.** Supreme Court only: the other data sets have no held-out recordings, and the 12 Dec table showed
a bigger swing between engines on CORAAL, so noisier audio could answer differently. The model saw 28 summary
numbers a second, not the audio. Qwen3's word times are from a forced aligner, which works against the audio
model. OT2016 and OT2018 had been used for H8, H9b, H14 and H15, so they were fresh for this question, not
untouched. Why the audio model does worse on OT2016 was not looked into; that the model learned something
particular to the training terms' recordings is Claude's reading, not a tested claim. The author had not seen the
frozen models before the test ran. No notebook; not on the site.

## 7. The public website

https://asrproject2026.pages.dev, titled **"Writing Down Speech Is Harder Than It Sounds"** (renamed 16
Nov from "Where speech recognition goes wrong", which the author judged too opinionated;
`site-decisions.md`). Read from the repository only; no network call was made for this record.

### 7.1 Where it lives and how it is built

| Folder / file | Role |
|---|---|
| `tools/site_page/`, `tools/public_page/`, `tools/explorer_page/` | Templates, styles, scripts (the site is edited here) |
| `web/widget/` | Shared parts: `cards.js`, `chart.js`, `compare.js`, `listen.js` (player with word highlighting), `plot.js` (charts drawn from rows of data, 12 Dec), `table.js`, `menu.js`, `credits.js`, `tokens.css` |
| `site/` | Built pages, in git, never edited by hand (`tools/build_site.py`) |
| `public/` | The uploaded copy with sign-in and ratings (`tools/build_public.py`); not in the repository; 3,067 files (3,088 on 13 Dec), about 3.6 GB at the 8 Dec build |
| `explorer/` | Whole-recording pages (`tools/build_explorer.py`); only shells in git |
| `hosting/` | Hosting set-up notes and configuration, and the design of the rating task |
| `findings/site/card-ids.csv` | Lasting card numbers (129 rows) |

**`tools/rebuild.py`** runs, in order, from the first step whose fingerprint (sources, code, judge
answers) changed: lineups -> meaning -> edits -> skips -> breakdowns -> invented -> normalizer -> cases
(`update_cases.py`) -> judges (`reask_changed.py`; prices a Sonnet batch, never sends) -> audit-skips ->
spots -> card-topics -> card-scores -> queue -> data (`build_data.py`) -> benchmark -> explorer -> site
(`build_site.py` with `site_stats.py`, finding pages, severity page, etc.) -> check-page (Playwright in
Edge, desktop/phone, light/dark) -> public -> check-public (links, that the blind rating data does not
reveal who wrote each version, the host's file-size limit, accessibility basics, the rating flow, and a
refusal if numbers are older than the data). `--deploy` publishes and then runs the same check against
the live site. It never spends money, uses the GPU, or proceeds if the case list would lose
over 10% of live cases. Since 12 December the public check also confirms that the two removed table bundles' old addresses redirect to the data page and, against the live site, that the four GitHub release files of the per-second table answer. Its state is kept outside the repository, so a rebuild needs the machine that holds the corpus.

**Numbers in sentences come from `tools/site_stats.py`**, never typed in. Each figure has an id and a
"word guard": a word such as "often" (0.25-0.75), "most" (0.5-1.0), "minor" (0-0.2) or "once an hour"
(0.7-1.4) must stay in range or the build stops. `site_stats.py` was **not run** for this record because
it writes `site/data/stat-<id>.csv` files inside the repository; the values below are those embedded in
the built `site/*.html` at the 8 Dec build. [13 Dec 2026 check: the site has been rebuilt and published about twelve times since, last at 23:41 on 12 Dec, and this table was not rebuilt. Still printed in the built pages: 2,747 of 2,133,715; 544 of 760; 91 of 942; 1 of 237; 84,183 of 2,284,099; 2,048 of 2,199; 315 of 535; and the Burrus counts. The "Serious per engine-hour 1.10" row is no longer shown anywhere on the site: the home page now gives the random sample's figure, about 5 an hour (4.3 to 5.9). The other rows were not re-read.] Selected values:

| Statistic | Value at the 8 Dec build |
|---|---|
| Audio hours | 627 (Supreme Court 310, CORAAL 161, Earnings-22 120, EdAcc 36) |
| Word errors rated serious by Sonnet (site's rule), four main engines | 2,747 of 2,133,715 (0.13%) |
| Serious per engine-hour | 1.10 (2,747 in 2,507 engine-hours; SC 0.5, EdAcc 1.5, CORAAL 2.3, Earnings-22 1.0) |
| Reversals per engine-hour | SC 0.31 (386), EdAcc 1.50 (214), CORAAL 2.05 (1,322), Earnings-22 0.29 (140) |
| Share of negation-rule finds Sonnet calls reversals | SC 59% (315/535), EdAcc 54%, CORAAL 58%, Earnings-22 53% |
| Reversals found by the negation rule | 2,048 of 2,199 (93%) |
| Insertions in a pause per hour | SC 0.11, EdAcc 0.46, CORAAL 0.65, Earnings-22 1.05 |
| Skipped speech where the text reads on with no sign of the gap | 544 of 760 (72%) |
| Restarts tidied per hour | SC 46.2, EdAcc 30.0, CORAAL 23.5, Earnings-22 36.7 |
| Language-model engines' tidy-ups that change meaning / human tidy-ups | 91 of 942 (10%) / 1 of 237 (0.42%) |
| Errors that are the same words written differently (normaliser) | 84,183 of 2,284,099 (4%); SC 8% (Whisper 6.4% to Qwen3 9.2%) |
| Parakeet "Trevor Burrus" | 724 times in 202 of 258 recordings, 2.33 an hour; 0 elsewhere |
| Reference doubt (Sonnet) | SC 3%, EdAcc 3%, CORAAL 2%, Earnings-22 24% |

### 7.2 What the pages show

- **Home**: headline "A transcription accuracy score depends on how errors are counted, and it does not say which errors matter." (since 19:16 on 12 Dec; it replaced "People slip. Machines smooth.", 19 Nov,
  by way of two other wordings on 11 and 12 Dec; `site-decisions.md`). The opening sentence now says, in part, "about 5 times in an hour of
  audio, on average, an engine makes an error that changes what the transcript says (95% range 4.3 to 5.9), as rated from the text by
  an AI model on a random sample" (`tools/build_site.py`); it no longer says "at least once an hour". Four linked points sit under it
  (11 Dec). The two cards side by side are now a contraction an engine expanded and a Supreme Court negation error; the earlier pair
  ("grand injuries" and "It wasn't no albumin") remain on their finding pages. [Updated 13 Dec 2026]
- **Four data-set pages** (one template): a rate line (e.g. Supreme Court "4.1% (Qwen3) to 5.5%
  (Whisper)"; CORAAL noted Nemotron "leads only because we count every spelling of 'hm' as a filler" until 14 Dec, and now gives its rate with that rule off, still the lowest (7.6);
  Earnings-22 says Nemotron's lead over Qwen3 "is within chance"); cards in sections Negation errors,
  Semantic errors, Insertions and hallucinations, Deletions (rates only, no cards), Non-verbatim
  transcription; how the cards were found; who wrote the reference; scores in detail. **Earnings-22 has no
  cards**: Rev states no licence for its audio.
- **Finding pages** (10 statements; two were added on 11-12 Dec: "More than half of an engine's errors are where another engine disagrees
  with it" and the 95% accuracy bar under two scoring rules), e.g. "A sentence can have 92% of its words right and say the opposite
  of what the speaker said"; "No engine has the lowest word error rate on all four data sets";
  "Normalization choices can change which engine has the lowest word error rate"; "The human transcript can
  be wrong too"; "People can reasonably disagree about what was said".
- **Severity page** (added 8 Dec): three charts of the judged random sample (share at each level; serious
  share with 95% ranges; the judge's doubt about the record, flagged as a side question where Sonnet saw
  one engine's text). Since 11 Dec Sonnet's rows are both draws (15,893 sentences; serious share 1.9%) and Qwen's the first draw
  (3,008). A caution added on 12 Dec gives the one human rater's 14.8% against Sonnet's 1.5% on the same 96 sentences, and another
  names the 4 of 24 engine pairs.
- **Models page** (makers' descriptions, three designs, and "A flaw we found only on court audio": the
  Trevor Burrus note); **Overall accuracy** (`compare.html`, called "Compare" until 11 Dec; filterable charts);
  **Audio** (`audio.html`, published 11 Dec: "A small part of the audio holds a large part of the errors"; 6.9, 6.10); **All the charts**
  (`charts.html`, 12 Dec: 39 charts drawn in the page from rows of data, `tools/site_plots.py` and `web/widget/plot.js`); **Smoothing**;
  **How errors are counted** (normaliser problems, "Two of the faults we found were ours"); **Transcription
  basics** (legal role of transcripts, e.g. 28 U.S.C. § 753(b)); **Data** (a searchable table of every case
  with clips, plus findings tables chosen by a keep-list, `tools/data_tables.csv`: 110 that back something on the site, shown first, and 269 more
  "for re-running the analysis"; the one human rater's row-by-row rating files are left out; and, since 12 Dec, a fourth tab, "Every
  second (download)", linking the per-second audio table on a GitHub release); **How AI was used**.
- **Whole-recording explorer**: any recording, reference and every engine side by side 30 s at a time,
  every found case highlighted, words lit as Opus audio (14 kbps) plays; Supreme Court, CORAAL and EdAcc
  audio, Earnings-22 text only; Granite hidden by default.

### 7.3 The clip cards

A card (`web/widget/cards.js`; shape unified 4-6 Dec) has: a top line "Error type: <negation error |
semantic error | insertion | deletion | non-verbatim transcription>" with a definition on hover (an
insertion is never called a hallucination until a listen confirms nothing was said); a title naming who
wrote what, human first ("The court reporter wrote "can't"; Qwen3 wrote "can""); two clip lengths (about
15 s and 30 s, snapped to sentence ends, levelled to -20 dBFS); a 60-bar waveform with the words shaded;
the reference labelled *"ground truth"* in quotes with the hover "...according to a fallible human"; the
engine's line with wrong words circled in red; a comparison engine; a "Show normalized text" box; a
one-sentence explanation; "See this in context of the full audio" and "Share this card"; and a fold, "More
about this error", with Sonnet's label and severity "from the text", how it was found, and "Checked by
ear." or "Not yet checked by ear."

**Gates a card must pass** (`card_plan()`, `section_cards()` in `tools/build_site.py`): a fact-check row in
`findings/audit/cards.csv` saying keep or fix (323 rows: keep 95, fix 114, no 114; of the first 192, the
cause was the engine 123 times, our implementation 45, a doubtful reference 14, can't tell 10; all by AI
reading text); **`record_backed()`**: more than half the other engines wrote what the record has (20 Nov;
20 cards removed: CORAAL 12, SC 5, EdAcc 3); **`card_quality()`**: speech at -42 dBFS or louder and other
differences at most a third of the words (71 rows, 59 shown, 12 held); not in `NOT_CARDS`; not matching
**`STRAY_NAMES`** (Burrus / Aaron (Ross) Powell, 7 Dec); not in **`HELD_SECTIONS`** (no deletion cards
anywhere since 14 Nov: "they point at how we cut up long recordings more than at the engines"); Sonnet's
`weight` at least 1; the author's rating not "bug" or "inaudible"; no two cards with one title. Order: an
average of four models fitted to the author's 525 screening ratings (179 rated 4-5), shifted by the
author's own rating.

**`DELETIONS_HELD`** (in `tools/site_stats.py`): deletion rates withheld for Nemotron on Earnings-22 (76 of
105 show a sign of our handling) and on the Supreme Court (87 of 107, added 8 Dec), and for Canary and
Granite on EdAcc (24 of 38 near a join).

**Numbering**: `findings/site/card-ids.csv` gives every card ever published a lasting id; a card keeps its
number while it matches the same recording and engine within 1 s; retired cards keep their page. 129 ids:
**57 current cards** (Supreme Court 18, EdAcc 19, CORAAL 20) and 72 retired pages. Current cards by kind:
meaning 49, invented 5, edits 3 (the 57 rows of `card-ids.csv` with `last_shown` = 12 Dec; the two counts now agree). [Updated 13 Dec 2026; was "meaning 55, invented 5, edits 3", which did not reconcile]

### 7.4 Ratings, sign-in and consent

- **Hosting:** Cloudflare Pages for pages and audio (clips are served by byte range so they can start
  mid-file); Firebase for email-and-password sign-in and the database that holds the ratings.
- **Who may rate:** a visitor who has signed in, verified an email address and accepted research agreement
  version 1.0. The rating page has been open to any such visitor since 22 Nov. The study has not been
  reviewed by a human-subjects review board; the privacy page says so, and that the rating page "is being
  tried out by people the author has asked personally".
- **The rating task** (guidelines 1.3, 24 Nov; `tools/public_page/rate.html`): a "spot" is a few seconds of
  audio where transcripts disagree; versions are normalised, shown once each, shuffled and blind. The
  rater says how clearly they can hear, marks each version "Matches the audio / Wrong, but the meaning is
  the same / Wrong, and the meaning changes", may star the best, says whether the audio could fit more
  than one version, and optionally types what they hear, rates interest 1-5 and comments. Nothing is
  revealed on saving; after 24 hours the answer locks and the rater sees who wrote each version, what
  the AI judges said and others' counts. Queue: the author's highest-rated spots first, the 155 blind listening
  spots, about 1 in 10 an ordinary clip (`findings/spots/ordinary.csv`, 200); Earnings-22 never offered.
  Tallies are published daily by a scheduled task (`tools/publish_tallies.py`).
- **Consent and data:** the agreement text "I acknowledge that my responses are being collected for
  research purposes" (version 1.0, 22 Nov; a required tick, timestamped by the server); the profile asks
  only whether one is a court reporter or transcriptionist (no demographics). Collected: email (Firebase
  Auth only, deleted by 1 Dec 2027 at the latest), a display name (real names discouraged), each answer's
  full record. Answers may be published under a random id with the licence of the transcript they concern
  (CORAAL CC BY-NC-SA 4.0; EdAcc and Earnings-22 CC BY-SA 4.0; Supreme Court CC BY 4.0). Users can delete
  their account and answers. The database's access rules were tested with 26 attempts by an unauthorised
  visitor; the test recorded no failure.

### 7.5 Fact-checking the site's own claims (`findings/audit/`)

On 14 Nov `tools/site_text.py` captured 2,206 sentences on 17 pages; four Claude sub-agents checked the
1,066 that might claim something, two fresh ones re-checked the flagged and a 1-in-10 sample. Verdicts
(`claims-2026-11-14.csv`): 511 hold, 404 not a claim, 86 overstated, 33 vague, 15 wrong, 10 understated,
6 unbacked. Smaller rounds followed through 3 Dec (`claims-2026-12-03.csv`, 83 sentences). The check
before deploy still warned of about 565 sentences no fact-check had seen (1-3 Dec). The 8 Dec severity
page was checked by a separate agent (ten corrections), but no claims file for it was found.

### 7.6 State on 13 December 2026

- Last published at 23:41 on 12 Dec, with no failure in the check from outside. The table in Section 7.1 is still the 8 Dec
  build's, with the exceptions noted under it.
- Published since 8 Dec: the severity page on both draws (11 Dec); the audio page (11 Dec); a new headline and home page
  (11-12 Dec); two more finding pages; the charts page; "reference transcript" for CORAAL, EdAcc and Earnings-22 and "the
  record" only for the Supreme Court (12 Dec, `tools/reference_by.py`); the 525 screening ratings reworded; the data page in
  tiers, with the per-second table as a download.
- Not in the site's numbers: Qwen's 2,325 new answers. Nothing from hypothesis 16 (6.19) is on the site.
- Settled since 9 Dec: the headline "People slip. Machines smooth." was replaced, and no sentence now says "at least once an
  hour".
- Still open: a review note of 20 Nov says the site reads as favouring human transcribers and should be balanced; and the
  CORAAL page still says Nemotron "leads only because we count every spelling of 'hm' as a filler", which 6.15 contradicts
  (with that rule off Nemotron is at 12.76 and still first).
- **14 Dec 2026, the pages checked against this record.** The "hm" sentence above is corrected in the build of 14 Dec: the CORAAL
  page now says that with the rule off Nemotron is at 12.8%, "still the lowest but only 0.08 of a point ahead of Qwen3", worked out
  from `findings/overnight-2/C-wer-switches.csv`. In the same build: the severity page's caution gives the two judges' agreement on
  all 3,008 sentences (67% the same level, 97% within one); no page says the Qwen judge is "still reading"; the "who did what"
  notes agree with the paper's AI-use statement (the author chose the questions, data sets and engines and decided what is claimed;
  Claude proposed the severity sample, scale and examples and the audio page's tools and model); the "Negation errors" sections say
  how many of the judge's reversals the negation rule found (2,048 of 2,199 over the four data sets); the home page's hover box
  names both definitions of a serious error (5.0 an hour by the site's rule, 7.5 by level 3 or 4 alone); and overlap error rates
  are worded as words that differ from the human transcript. The column "Negations lost or added, per hour" was left as it is: it
  counts the negation rule's finds, as its name says. Later the same day the section "Negation errors" was renamed "Reversals of meaning" on the data-set pages and the home page (the author's decision; the cards' type is still "negation error"), published at 16:47 with no failure in the check from outside. Published at 16:12 on 14 Dec, with no failure in the check from outside.


## 8. Limitations, threats to validity, false positives, and work not done

### 8.1 Measurement validity

1. **Nothing in the severity, meaning or reversal counts was heard.** Every label is a language model (or
   one person) reading text. The only listening is the author's blind listening sample (77 of 195 spots answered
   by 23 Nov; Section 6.7) and the screening of rating-page spots. `implementation-lessons.md`: "Nobody
   has listened yet. Every check reads text."
2. **The reference is the yardstick and is sometimes wrong.** Where most engines agree against the
   reference transcript, the reference is at fault roughly half the time (H7: 53% [20%, 72%] by the judge;
   listening found the reference wrong in 34 of 60 disagreements and right in 7, per the FJC-style tally in
   `findings/whose-error/`: 11 and 3 on the Supreme Court's record, 23 and 4 on the other data sets'
   reference transcripts; counts from spots picked to find reference errors, not a rate, Section 6.7).
   [Reworded 12 Dec 2026: "the record" was used here for all four data sets.] Sonnet doubts the Earnings-22 reference on 24% of its live cases (6.3), and on
   18 of 22 Earnings-22 "all engines agree" spots the Claude key said the reference was wrong
   (`findings/judge/README.md`). Each such spot counts against the engines as an error.
3. **Engines and references are different products.** The Supreme Court record is a stenographer's edited
   transcript ("Official - Subject to Final Review"); CORAAL, EdAcc and Earnings-22 references were typed
   by transcribers to each corpus's conventions. An engine that writes what was said can be marked wrong
   where the reporter edited (false starts left out, house style).
4. **"Human error" is inferred, never observed.** A record error is where most engines disagree with the
   record (H1-H7). That inflates the record's apparent error count with the engines' shared errors, which
   biases the human-vs-machine tests **against** humans; the tests say so.
5. **The judges' standard is not a court reporter's.** The author rates 0.74 of a level higher than Sonnet on
   average and calls 24 of 96 serious where Sonnet calls 7 (6.6). Left-out one-word answers are rated 0
   by the judge (68 of 74) although the guide says a lost answer can be a 4. So "2.0% serious" is a floor
   by a language model's reading. Weighted back to all error sentences (6.17, added 11 Dec), the one human
   rater calls 14.8% serious (6.6% to 24.9%) where Sonnet calls 1.5% and Qwen 1.8% of the same 96 sentences.
   That is one rater, who is the study's author, and it was worked out after the ratings were seen.
6. **Severity rates the change in meaning, not the stakes.** A separate `weight` question exists but was
   asked only of card candidates.
7. **The scale is anchored by a handful of examples written by Claude** and has not been validated with
   more than one human rater.
8. **Sentence segmentation and "names" are rough.** The name factor is capital letters (EdAcc's reference
   is all capitals); sentences end at punctuation or speaker change; over 60 words is cut near a comma.
9. **The 95% bar, and the order of engines behind the leader, depend on the scoring rule** (added 11 Dec;
   6.15, 6.16). With punctuation and capitals ignored, Qwen3 is at 5% error or less on 77.5% of Supreme Court
   arguments under the benchmark rule, 74.4% with contractions left as written, 68.2% under OpenAI's normaliser
   alone and 50.4% under the NCRA-style rule. The best engine on each data set is the same under every rule
   tried. The order behind it is not: on the Supreme Court Parakeet is ahead of Whisper only because
   contractions are expanded, and on Earnings-22 Qwen3 is second only because fillers are dropped. The
   NCRA-style rule is the project's reading of the guide; nobody has graded a transcript by the guide.
10. **Two human transcripts of the same calls differ by 10.1%** under the benchmark rule (added 11 Dec; ten
   Earnings-22 calls, 6.18). That is more than any engine differs from the reference that suits it, and the
   choice of reference decides which engine looks best there. Ten calls, no ranges.
11. **The gap between data sets is described, not explained** (added 11 Dec; 6.13). It holds with measured
   audio quality held equal (1.7 to 2.0 times), but the quality labels are programs' estimates that nobody
   has checked by ear, two measures could not be held equal at all, and accent, dialect, speaking style, each
   reference's conventions and the engines' training data are not controlled.

### 8.2 Our own pipeline as a source of errors (possible false positives)

The repository's own record (`implementation-lessons.md`, `findings/audit/`, `findings/integrity/`) lists
errors that our code charged to engines:

| Problem | Effect | Status |
|---|---|---|
| Parakeet's decoder stalls after a full stop until the next piece; long pieces let it last minutes | Re-decoding blank stretches recovered 111,000 words; Parakeet's SC WER 7.24% -> 6.18% | Fixed ("guarded" re-read), 23 Oct-15 Nov |
| Nemotron's output depends on piece length (55-minute pieces) | Of 319 stretches it left out, 180 were written at 280 s; 52 of 200 sampled errors the same on one-minute clips, 77 gone | Partly repaired (spliced re-decodes on RunPod, 16 Nov and 8 Dec); **Supreme Court Nemotron deletion rates held back from the site** (87 of 107 show a sign of our handling) |
| A splice bug booked a multi-minute drop on one minute (`broken_stretches.window_errors()`) | 53 Supreme Court regions, 12,480 words missing (e.g. 21-439: no Nemotron word from 2,336-3,005 s) | Fixed and re-run 8 Dec: Nemotron SC 5.14% -> 4.87% |
| Canary and Granite lost words at joins | EdAcc Canary 15.68% -> 15.46% | Fixed 13 Nov; **their Supreme Court runs still use the old join** (about 0.2 points high) |
| Word times wrong in places (Nemotron drift; aligner late in pieces) | Changed which errors were found and which clip a card played | Fixed 12 Nov |
| CORAAL set-aside lines threw away real overlapping words | Every engine's CORAAL WER 0.6-0.9 points too high | Fixed 11 Nov |
| Seam duplicates (words two overlapping chunks both wrote) | Qwen3 5.74% -> 4.90%, Voxtral 7.41% -> 6.62% | Fixed at scoring time, Sept |
| Qwen3 repeats at joins that differ slightly ("seatbelt"/"seatbelts") | About 1,700 extra words, 0.26 points on OT2017 | **Open**: a looser match would change published numbers |
| Whisper normaliser quirks (deletes parentheses, "'s" -> "is", splits hyphens) | 0.4-0.6 points on the benchmark rule | Fixed in `harmonise.py` (Oct) and two-pass rules (21-22 Nov) |
| The midterm chart counted all-agree spots as Qwen3's own and included dropped cases | Said Qwen3 reversed meaning most (146); corrected to Parakeet 124, Qwen3 93, Nemotron 89, Whisper 81 (now 126 / 92 / 87 / 81) [Corrected 11 Dec 2026, overnight audit, part 04-05; was "125-126 / 91-92"] | Fixed 12 Nov |
| 13 of the 3,008 judged sentences sit in engine transcript holes shown with misleading context | 0.12% of error pairs; Sonnet's serious share 1.9% instead of 2.0% without them | Diagnosed 8 Dec; still in the sample |
| The skip audit missed spliced copies of fallback runs (`piece_map.py`, `audit_skips.py`) | Since 16 Nov SC and CORAAL Nemotron had no run-join or piece-length check | Fixed 8 Dec |
| "hm"/"hmm"/"mm" treated as fillers (a choice, 13 Nov) | Hides Nemotron's habit of writing "hm" where nobody spoke | Stated as a choice |
| Dot-only tokens ("...") count under the standard rule | Every engine's Earnings-22 rate up to about 0.23 points high, equally | Open; ranking unchanged |
| West Virginia v. EPA (20-1530) record cut at a recess; OT2013/14 margin numbers | Every engine ~120% WER on one case; 1,790 of ~9,200 words read on 12-872 | Fixed Oct; 12-9012 (Robers) still scores ~24% for every engine (record looks short) |

Possible false positives that remain:

- **Invented words:** a search flagged Whisper's "Thank you." as written over silence, but Justice Kagan
  says "Thank you." a few words earlier (s33). The search depends on Silero VAD, which missed most speech
  in one Earnings-22 call in the audio-condition pilot (5.12).
- **Skips:** many are the long-audio pass, not the engine: in a probe, "more than half came back" when the
  spot was decoded alone (`implementation-lessons.md`).
- **Meaning changes:** about 36% of searched-for cases are "same" or "reworded" by Sonnet (6.3); "dividend"
  -> "didn't" was called "opposite" by Gemma but is a garble. Many negation "reversals" are a "can't"
  written without its "t" in fast speech; only listening settles them.
- **"All agree" spots** are often reference errors (the key: 23 of 50 wrong, 12 maybe).
- **Parakeet's "Trevor Burrus"** (724 times in 202 of 258 SC recordings, 2.3 an hour) is real engine
  output, reproduced with two independent implementations; that it comes from training data is a guess
  **[Untested]** (`findings/invented-words/parakeet-speaker-labels/README.md`).

### 8.3 Statistical validity

- **Many analyses, one data set, and several post hoc looks.** Explore/confirm halves, fresh terms and
  committed plans limit this, but corrections after results (e.g. H2's steno-slip change, the H9 -> H9b
  move) are documented post hoc.
- **Power is low where it matters most.** H1 had 18 and 11 heard spots; engines would need about 1.4-1.5x
  the record's negation errors to show. The severity sample cannot rank engines (0 of 24 pairs in the first draw; 4 of 24 in both draws together, found after looking, 6.4). 96
  human ratings by one rater give kappa intervals about ±0.13 wide.
- **Weighted shares rest on the model of the sampling** (`weight` column); the 100 human sentences were
  weighted back only on 11 Dec, after the ratings were seen (6.17); unequal weights cut the 96 rated
  sentences' worth to about 43 equally weighted ones.
- **Whisper's low serious-error figure on the Supreme Court comes from the sample weights** (6.18). Sonnet
  rated about the same number of sampled sentences serious for each engine (38 for Whisper, 37 for Qwen3, 42
  for Nemotron, 60 for Parakeet, of about 1,000 each); Whisper's are in sampling groups that stand for few
  sentences. Nobody has traced which groups.
- **Supreme Court arguments are clustered** (same justices, rooms, microphones, two reporting firms:
  Alderson to OT2016, Heritage from OT2017). Recordings are the resampling unit, not terms.
- **Training-data contamination** **[Untested]**: Supreme Court audio and transcripts are public; engines
  and judges may have seen them. The context-judge study reports results by data set to look for it and
  found "no sign" (Supreme Court 11 of 17, below Earnings-22's 12 of 12).

### 8.4 Generalisability

- Four engines (seven on OT2017; six on EdAcc), all open weights run locally or on rented GPUs; **no
  commercial product** (FTR, Verbit, Google, etc.) was tested. The "up to 95%" vendor claims are not
  directly comparable (`vendor-claims.md`).
- Supreme Court argument is one courtroom; no trial, deposition or lower-court audio with a certified
  transcript was used. A bankruptcy-court plan exists (`court-audio-access.md`) but was not carried out.
- Earnings-22 audio has no stated licence, so it is never played on the site; EdAcc's transcription firm
  is unknown.

### 8.5 What was not done, and future work (compiled 9 Dec 2026; checked 13 Dec 2026)

From `WHERE-I-LEFT-OFF.md` ("Open work") and the findings READMEs:

- **The human floor** (RQ5): no second professional transcript of the same court audio exists in the
  project. One way to get it would be a blind second transcript of a bankruptcy-court hearing.
- **Listening:** 77 of 195 blind listening spots are answered; the listening bench (200 spots) and judge
  bench (300 cases) labels are not finished; the 89 audio-condition pilot clips have not been heard.
- **"Whose error is it?"** where most engines agree against the record is unsettled, and the author treats
  it as a question of academic integrity: cards where most engines agree against the record are kept off
  the site until it is settled.
- **Audio conditions** (run, master tables and model done 10 Dec, Section 6.9): 17 of the 60 overlap listening clips have been heard (6.9) and the 50-clip label page has not [corrected 13 Dec 2026; was "has not been heard"]; 41,153 "uncertain language" spans have been described (6.10) and not heard; no label has been checked
  by ear; the syllable counter is unvalidated and Silero v6.3 has not been compared; it feeds the site's audio page, published 11 Dec. [Updated 13 Dec 2026]
- **Qwen's 2,325 new answers** on `qwen-targets-v2` (finished 9 Dec) are not yet scored against Sonnet's.
- **Nemotron:** two 16 Nov Supreme Court re-decoded stretches made things worse (17-43, 24-1234);
  Earnings-22 and EdAcc Nemotron runs were never spliced.
- **Files known to be out of date:** `findings/earnings22/subset10-two-references.csv` (1 Nov runs);
  `findings/audit/join-errors.csv`, `probe.csv`, `thin-pieces.csv`, `seam-repeats.csv`; the invented,
  skips and meaning shortlists; `engine-architectures.md` (~lines 464-480).
- **Not done on purpose:** fine-tuning on court audio; checking names against briefs; a commercial API
  comparison; Canary-Qwen-2.5B (NeMo will not install on Python 3.14); the other twelve Supreme Court
  terms in the failure searches; outside raters as a source for any result (part F found two rating accounts on the site with too few clips in common to use; 6.17).
- **Ideas recorded:** a larger severity sample drawn by the model's serious chance (a larger sample was judged on 10 Dec, drawn by the original design; 6.4); Sonnet and Qwen as
  judges on HATS-en; a name and number error rate; the record-plus-four-engines "fair, tidied or wrong"
  design; LLM proofreading of human transcripts.
- **Added 11 Dec, from the second overnight job** (6.13 to 6.17): part F (other raters' answers on the site)
  found two raters with 9 clips in common, one fewer than the script needs, so agreement between raters is
  still unmeasured; the 300 random cards are on a local
  page that nobody has listened to, with seven decisions waiting; eight small faults in the project's own
  scoring rules were found and none was fixed, because each fix changes published figures; the NCRA-style
  rule was not run with punctuation and capitals, and was not compared with a human grader; nobody has traced
  which sampling groups make Whisper's low serious-error figure on the Supreme Court (6.18).
- **Added 13 Dec, from hypothesis 16** (6.19): the combining model that sees audio measurements was tested on the Supreme Court only,
  because the other three data sets have no held-out recordings; it was given 28 summary measurements a second, not the audio
  itself; and the four engines are of similar design. Nothing from it is in the paper or on the site.

## 9. The toughest critiques, with honest answers

**1. "Your ground truth is wrong in thousands of places, so your error rates are wrong."**
Partly true. The references contain errors; on Earnings-22 the judge doubts the reference on a quarter of
flagged cases, and where more than half of the engines agree against the record on one word, a language
model reading the text calls it the record's error about half the time (54% of 390 decided; 53% corrected
against 49 listened spots, range 20% to 72%). [Corrected 11 Dec 2026, overnight audit, part 02-03; was "where all engines agree against the record the record is wrong about half the time"]
Every such spot inflates the engines' WER. The project measures this rather than hiding it (H7, the
FJC-style tally, `reference_doubt`), but it has **not corrected** the WERs for it. *Real weakness*;
direction known (engines look worse than they are), size uncertain.

**2. "An LLM judging an LLM-based transcriber is circular, and Claude wrote the answer key."**
Partly true. The keys for judge selection were written by Claude agents, and Sonnet is Claude. Mitigations:
a second, unrelated judge (Qwen) agrees with Sonnet at kappa 0.78-0.79 and on 90% of "matters" calls; a
planned test found no own-family leniency for Qwen on the Qwen3 engine (+0.04, range includes 0); 100
error-free controls were all called "same". But agreement between models is not validity: against the one
human rater, kappa is 0.50 (Sonnet) and 0.56 (Qwen). *Real weakness*: judge validity rests on one human.

**3. "Your human validation is one person who is also the author and has a stake."**
True. The author is a court reporter of fifteen years with a professional interest, rated 96 sentences,
and knew the study's aims. Mitigations: ratings were blind to engine and judge (one exception documented); the
plan and predictions were committed first; the result (the author rates harsher) was reported even though it
complicates the judges' figures. Outside raters were not used. *Real weakness.*

**4. "Nothing was heard. Text-only judgements cannot tell a mishearing from a reporter's edit."**
True for severity, reversals and meaning labels. The judges themselves cannot detect slips of the tongue
from text (the key found none in 50 "all agree" spots; judges disagreed with it). Listening covers only
77 of 195 spots. *Real weakness*; the audio-condition labels and the listening tools are the planned remedy. The labels now
show where errors concentrate (Section 6.9), but they too are unheard.

**5. "Many of your 'engine errors' are your pipeline's errors."**
This was true and much of it has been found and fixed (8.2), with a dated record. What remains: the
Canary/Granite Supreme Court joins, Qwen3 join repeats (0.26 points), Nemotron's length-dependent skips
(rates held back), and 13 sentences in transcript holes. The project checks itself from outside its own
code (decode-alone probes, fake joins, published-figure comparisons: Whisper 12.2% on Earnings-22 vs
OpenAI's 12.6%). Residual risk is moderate and mostly affects skip counts, not substitutions.

**6. "You ran dozens of analyses; something was bound to be significant."**
Mitigated in part: committed plans, explore/confirm halves, two fresh terms, Holm
corrections within and across families, and every planned result reported whatever it showed (most
"human beats machine" hypotheses failed: H1, H2, H3, H5, H6). Post hoc analyses are labelled. The one
human-favouring supported test (H4) fails to replicate on two of three other data sets, which the project
reports.

**7. "The engines are open models on a laptop, not what courts buy."**
True. No commercial courtroom product was tested; vendor accuracy claims are not comparable. The results
speak to what current open models do on court audio, and the method could be pointed at a vendor's output.

**8. "Supreme Court argument is unrepresentative: the best audio, the best reporters, one room."**
True; that is partly the design (a clean, public, certified record). Three other data sets show error rates
two to three times higher, and several Supreme Court results do not transfer (H4, H6, H9). Trial and
deposition audio remain untested.

**9. "WER is the field's standard; your severity scale is arbitrary."**
The scale is a stated choice, defined in one place and shown to every rater; weighted-WER variants using
two published schemes (caption NER, LASER) give 21-37% of WER surviving, a range, not a point. On HATS-en
our meaning measures beat WER mostly by breaking its ties and do not beat CER. The honest claim is
narrower: WER mixes harmless and serious errors (a sentence's WER separates serious error sentences from other error
sentences at AUC 0.58 over all of them, 0.75 among sentences of four or more words) [Corrected 11 Dec 2026, overnight audit, part 06-07],
not that the severity scale is correct.

**10. "You can't rank engines, so what's the takeaway for a court?"**
Correct that serious-error rankings are not supported (0 of 24 pairs in the first draw; 4 of 24 in both draws, found after looking and with no correction for 24 comparisons). What is supported: every engine
makes serious errors at roughly several per hour of audio by a model's lenient standard; about four in ten
of the best engine's errors are invisible to cross-checking; combining engines helps a little (5-10%), and giving the combining model audio measurements added nothing measurable (H16, 6.19);
Parakeet reverses meaning more often than the others on the Supreme Court (1.37-1.56x, Holm p <= 0.03 on today's counts,
post hoc); and scored as a record, no engine reaches 95% on any argument. How many arguments reach 95% with
punctuation ignored depends on the scoring rule (critique 14).

**11. "Your 'record' is provisional and edited; you can't call its differences errors either way."**
True; the transcripts carry "Official - Subject to Final Review". The project scores against it as the
document a court would use, and treats record-side "errors" as presumed, never confirmed without
listening.

**12. "Decisions changed as results came in (e.g. 'Plover is not a reference', 'hm' as filler)."**
True and documented as corrections with dates and reasons, and where a change was made after seeing a
result it is called that. Rankings did not change under any of them.

**13. "By your own human rater, serious errors are far more common than the 2% you headline."**
True, as far as one rater goes. Weighted back to all error sentences, the one human rater called 14.8% serious
(95% range 6.6% to 24.9%) where Sonnet called 1.5% (0.4% to 3.2%) and Qwen 1.8% of the same 96 sentences
(6.17). Of the 21 sentences where the rater and Sonnet disagree, 19 are serious to the rater only. The record
says throughout that the 2% is the judge's standard. But the rater is the study's author, a court reporter
with a stake; the estimate rests on 24 serious sentences; the weighting was done after the ratings were seen;
and no second person rated. *Real weakness*: this study does not settle which standard is right, and "the
searches find about a fifth of the serious errors" is also by the judge's standard.

**14. "Your accuracy figures depend on a scoring rule you chose."**
Partly true. The best engine on each data set is the same under every rule tried: three rules switched off one
at a time, OpenAI's normaliser alone, and an NCRA-style rule (6.15, 6.16). What moves is the level and the
order behind the leader. Every engine is 0.6 to 2.0 points worse under the NCRA-style rule. Qwen3 is at 5%
error or less on 77.5% of Supreme Court arguments under the benchmark rule and on 50.4% under the NCRA-style
rule. Parakeet is ahead of Whisper on the Supreme Court only because contractions are expanded. The NCRA-style
rule is the project's reading of the guide, words only, and no human grader was used. Read any claim about
second place, or about "95% accurate", with its rule named.

**15. "The other data sets are worse because their audio is worse, not because the speech is harder. And
their references are a different kind of transcript."**
Not by the quality that was measured. With SNR, reverberation, the quality scores and turn-taking held equal,
CORAAL, Earnings-22 and EdAcc still have 1.67, 1.97 and 1.69 times the Supreme Court's error rate (6.13), and
the Supreme Court is not the cleanest of the four by SNR. But the gap is gone below about 15 dB, the labels
are unheard, and the result makes no claim about cause. On the reference: on ten Earnings-22 calls the gap
stays against either of two human references (1.6 and 1.8 times), yet the two human transcripts differ from
each other by 10.1%, and which engine looks best turns over between them (6.18). Found after looking.

## 10. Numbers that conflict between files, or could not be pinned down

| # | Item | What the files say | Which is newer / which to use |
|---|---|---|---|
| 1 | **"3,008" vs "3,108" sentences** | `judge/sentences-v1.csv` and both judges' answer files have **3,108 rows = 3,008 sampled error sentences + 100 error-free controls** (`source` column). The severity README's "3,008 sentences" is the judged error sample; "3,108 requests" is the Sonnet batch; WHERE-I-LEFT-OFF says Qwen "finished the 3,108 sentences". | Both correct; they count different things. Use 3,008 for error sentences, 3,108 for everything judged. The author's 100 are drawn from the 3,008 (confirm half), and 96 were rated. |
| 2 | Supreme Court reversals | `severity/small-sample-stats.txt` (8 Dec 18:46): Parakeet **125**, Qwen3 **91**, Nemotron 87, Whisper 81. `severity/README.md` (8 Dec 12:56) and a plain recount of today's `judge/full-v1.csv` (8 Dec 22:05) and `recordings.csv` `judged_opposite`: **126 / 92** / 87 / 81. Midterm: 124 / 93 / 89 / 81. | The CSVs are newest (126/92); the significance test was run on 125/91. The difference (one case each) does not change any conclusion. Recomputed on 126/92 on 11 Dec (`tools/audit_overnight_terms_negation.py`): same conclusions, Holm p 0.004 to 0.03. [Corrected 11 Dec 2026, overnight audit, part 04-05] |
| 3 | Serious per hour on the site vs here | Site: 1.10 (2,747 in 2,507 engine-hours). Plain count of Sonnet's live cases by the site's rule, four main engines, all-agree included: 3,010 (about 1.2 an hour) (computed here). | The site's figure applies its own filters; not reconciled here. Since 12 Dec the site no longer prints 1.10: the home page gives the random sample's figure, about 5 an hour. [13 Dec 2026] |
| 4 | Nemotron repair, before/after | `nemotron/README.md`: Supreme Court 5.14 -> 4.87, Earnings-22 10.77 -> 10.48 (pooled benchmark). `integrity/README.md`: 5.59 -> 5.32 and 11.22 -> 10.93. | Both 8 Dec. Probably different rules or averaging **[guess]**; the pooled `recordings.csv` figures are the ones to quote. |
| 5 | Severity: Sonnet vs Qwen agreement | README: same level 74%, within one 98% (confirm half). Computed here on all 3,008, unweighted: 66.6% and 97.4%, quadratic kappa 0.78. | Different subsets; both reported in 6.6. |
| 6 | Supreme Court verbatim WER | No current pooled table. `accuracy-bars/per-recording.csv` (2 Dec, Nemotron before repair): mean Whisper 14.26, Qwen3 15.27, Parakeet 16.89, Nemotron 18.25. `nemotron/wer-by-dataset.csv` (10 Nov): Qwen3 15.27, Whisper 14.50, Parakeet 16.97. `vendor-claims.md`: Qwen3 15.9% (OT2017, September). | Pooled verbatim from the line-up runs' stored `results/scores.csv` (Nemotron's written 8 December, after the repair): Whisper 14.29, Qwen3 15.22, Parakeet 16.84, Nemotron 17.94 (means 14.26, 15.27, 16.89, 17.92). `findings/overnight-audit/08-wer-by-rule.csv`. [Corrected 11 Dec 2026, overnight audit, part 08; was "Use the 2 Dec figures with the caveat; none is post-repair for Nemotron."] |
| 7 | Accuracy bars, speed bands, error model (four terms) | Built 2 Dec, before the 8 Dec Nemotron repair (accuracy-bars has Nemotron SC mean 5.23 vs 4.94 now). | Non-Nemotron figures unaffected **[inference]**. |
| 8 | Earnings-22 two references | `earnings22/subset10-two-references.csv` (1 Nov): Whisper 11.27 vs verbatim ref, 8.46 vs clean; `nemotron/subset10-two-references-with-nemotron.csv` (9 Nov): 9.97 / 7.00; `literature-vs-ours/claims.csv` (8 Dec): 9.6 / 6.5 benchmark, 12.8 / 6.8 lower-case. | `claims.csv` is newest; the 1 Nov file is stale (its own folder says so). `findings/followup-11dec/earnings22-two-references.csv` (11 Dec) gives all four engines on the benchmark rule and agrees with `claims.csv` (Whisper 9.59 / 6.50). |
| 9 | Per-data-set tables | `findings/{coraal,earnings22,edacc}/engines*.csv`, `per-recording.csv` (10 Nov) use older runs without the October fixes (CORAAL `engines.csv` covers 51 recordings only). `edacc/README.md` says Qwen3 11.8% / 11.22%; `project-overview.md` "Qwen3 4.4% to 11.7%"; `datasets/earnings22.md` Qwen3 11.34%. | `benchmark.csv` (8 Dec) is newest: EdAcc Qwen3 10.85, Earnings-22 10.78. |
| 10 | `findings/models/README.md` | Supreme Court Nemotron 5.14% (pre-repair); Canary/Granite/Voxtral given as "standard fixed" values. | `recordings.csv` (4.87) is newer. |
| 11 | Midterm chart | Qwen3 146 reversals (wrong, all-agree spots counted as its own). | Corrected 12 Nov (`implementation-lessons.md`). |
| 12 | Flip figure note | Said 234/24; the files give 199/58 and one tie (scored 6-7 Nov, before two-pass scoring). | `flip/by-term.csv` (199/58/1) for the 6-7 Nov scoring. On today's scores: Qwen3 better on the benchmark rule in 248, Whisper better verbatim in 218, both in 208 of 258 (overnight audit, part 08; 6.1). |
| 13 | AAE shares (smoothing) | Older 23.8% / 11.9% (once in `findings/smoothing/README.md`, which now gives 24.4% / 12.0% and keeps the older pair as dated history) vs 24.4% / 12.0% recomputed. | 24.4 / 12.0 (`WHERE-I-LEFT-OFF.md`, 8 Dec). The overnight audit found the older 23.8 / 11.9 still printed in both drafts of the paper. [Corrected 11 Dec 2026, overnight audit, part 08] |
| 14 | Korean-interpretation calls | `parakeet-stall/README.md` names three; `integrity/README.md` four (adds 4481967). | Four. |
| 15 | Parameter counts | `final-seven-model-results.csv`: Qwen3 1.7B, Granite 2.3B; `engine-architectures.md`: Qwen3 about 2.0B; Nemotron card 34B / 4.3B active vs report 31.6B / 3.5B LLM. | Sources disagree; noted in `models/README.md`. |
| 16 | Hours and words | CORAAL measured 160.93 h vs guide 159.49 h; Earnings-22 119.93 h vs 119 stated; Supreme Court record words 3,269,192 (`corpus/terms.csv`) vs 3,272,196 benchmark tokens (`recordings.csv`); total 626.6 h (recordings.csv) vs 626.7 h (audio-conditions). | Different tokenisation / rounding **[guess]**. |
| 17 | Current cards | Built pages: 57 current cards (SC 18, EdAcc 19, CORAAL 20) and 72 retired; `card-ids.csv`: 63 rows with `last_shown` = 8 Dec (two builds that day). | The built `site/` pages (57). Resolved by 12 Dec: `card-ids.csv` now has 57 rows with `last_shown` = 12 Dec. [13 Dec 2026] |
| 18 | Audit probe | README: 768 stretches probed; `probe.csv`: 926 rows (some stretches have more than one row **[reading]**). Only 37 of today's 814 skips have a probe row. | Probe predates the 16 Nov runs. |
| 19 | Listening tallies | `error-kinds` (30 Nov): 34 wrong of 64, 7 right; `whose-error/tally.csv` (8 Dec): 66 heard, 34 / 7. | Tally is newer; core numbers agree. |
| 20 | Stale code text | `judge_failures.py` docstring: "15,500 of 18,500 meaning candidates"; today 19,153 of 25,990. | The CSV. |
| 21 | Analyses on older line-ups | error-meaning (22 Nov), negation-errors, error-kinds (26-30 Nov), typos (21 Nov), human-value (1 Dec), combine (2-4 Dec), semantic (4 Dec), smoothing (18 Nov) predate the 8 Dec Nemotron re-splice of 46 recordings. | Tested on 11 Dec for human-value (H4: no change) and combine (H8: no change; H9 on the Supreme Court confirm half changes from p 0.58 to p 0.0001). Still untested: error-meaning, negation-errors, error-kinds, typos, semantic, smoothing. [Corrected 11 Dec 2026, overnight audit, part 02-03; was "Nemotron figures there may differ slightly **[untested]**."] |
| 22 | Power of H1 | `hypothesis-tests.md`: engines would need about 1.4-1.5x the record's negation errors to reach p < 0.05; `findings/negation-errors/README.md`: about 1.6-1.7x. | Same order of magnitude; the folder README is the later write-up of the run. |
| 23 | "hm" words Nemotron wrote on CORAAL | Section 5.2 of this record said 18,364 until 13 Dec. `overnight-audit/08-hm-tokens.csv` (11 Dec): 18,373 dropped only by the project's rule. | 18,373, the 11 Dec count. The audit traced 18,364 to a code docstring. |
| 24 | What the "hm" rule is worth to Nemotron on CORAAL | Overnight audit, part 08: up to 1.12 points, "about 13.3, third" (each "hm" taken as an added word). Second overnight job, part C, scored again with the rule off: 0.60 points, 12.76, still first (Qwen3 12.85). | Part C (`overnight-2/C-wer-switches.csv`). The audit's figure was an upper bound. |
| 25 | What dropping fillers spares Parakeet and Nemotron on the Supreme Court | Overnight audit, part 08: about 2 points (read off the lower-case rule, which also leaves contractions and numbers as written). Part C, with only the filler rule off: 0.91 and 0.87. | Part C. |
| 26 | "OpenAI's normaliser alone" | `normalizer/counts.csv` (keeps the "hm" rule and whole number phrases): Nemotron on CORAAL 11.76, Qwen3 on the Supreme Court 4.56, Whisper 5.91, Parakeet 5.92. `overnight-2/D-wer-by-rule.csv` (none of the project's rules, whole texts): 12.53, 4.54, 5.90, 5.91. Against the benchmark's 12.16 on CORAAL the two point opposite ways. | Two definitions, both real; name which one is meant. The second is what a leaderboard would run. |
| 27 | How far the frozen severity model runs above the judge | Overnight audit, part 06-07: 0.26 to 0.74 points. Part 09-10: 0.2 to 0.75 points. Both: 2.37% against 1.88%. | Neither range is used in this record: the model calls 2.4% serious where the judge says 1.9% (6.4). |
| 28 | Overlap on the Supreme Court, "about 8 times" | The model's adjusted rate in overlap, 32%, against a measured 39.2%. Ratios: 10.0x raw; 8.09x with the other conditions held equal; 9.34x in a model with a noise term per turn-taking state; 7.22x on the held-out terms; 6.47x to 9.34x by engine (`overnight-audit/01-*.csv`). | All are right; say which. 32% is a model's prediction, not a measured rate. |
| 29 | Serious errors per engine-hour, random sample | By the site's rule 6.0 (5.0 on the larger sample); by level 3 or 4 alone 7.9 (7.5 on the larger sample). | Two definitions. The paper defines serious as level 3 or 4, so 7.9 and 7.5 go with that definition. |
| 30 | "About a million errors" | The overnight audit: 987,291 is the count of sentences with at least one error, once per engine; word errors are about 2.1 million. | Use the one the sentence means. |
| 31 | Part A of the second overnight job, first and second run | First run (commit ed96445): 1.66 / 2.00 / 1.73. Second run, after the label repair: 1.67 / 1.97 / 1.69. The "Part A run again" paragraph of `findings/overnight-2/README.md` ends by saying that the part A report and `final-paper/overnight-2.md` quote the first run; both files now say at their top that they quote the second. | The second run (the `A-*.csv` files). The README was brought up to date the same day and now says so. [13 Dec 2026] |
| 32 | The author's agreement with Sonnet on levels 0 to 4 | Unweighted quadratic kappa 0.495 (6.6); with the sampling weights 0.456 (0.35-0.56) (`overnight-2/E-weighted-serious.csv`). | Both; the plan's test used the unweighted one. |
| 33 | The size of the November embedding pilot | Section 5.9, `findings/semantic/pilot/README.md` (first lines) and `hypothesis-tests.md`: 860 pairs (640 judged plus 220 made by hand). The same README's breakdown (120 x 4 + 60 judged, plus 220) and `scores.csv`: 760. | Probably 760, the count in the data; not settled. [Row added 13 Dec 2026] |

**Not pinned down:** the human floor on
court audio (never measured); the share of Earnings-22 reference errors (judge doubt only, no listening);
the exact reason the site's 1.10 differs from a plain recount; whether words deleted in overlap are audible
(17 clips heard, 5 of them unjudgeable; Section 6.9); how well two people agree on the
site's clips (part F of the second overnight job found two raters with only 9 clips in common; 6.17); how close the NCRA-style rule comes to a human
grader (6.16); which sampling groups make Whisper's low serious-error figure on the Supreme Court (6.18). The
Supreme Court verbatim WER on the current line-up is now pinned down (row 6). [Corrected 11 Dec 2026, overnight audit, part 08]

## Appendix A. Every CSV under `findings/`, with row counts and columns

Generated for this record by reading each file's header and counting data rows (Python `csv` module, so
quoted line breaks count once). Cache folders (`findings/*/cache/`, one small file per recording) and the
per-case review folders are summarised, not listed. Files marked "NOT OPENED (rule)" hold a person's own
ratings or an answer file set aside by rule and were not read; their meaning is described in the sections above.
"Columns" lists the header, shortened where long. 541 CSV files in all when first compiled; the three folders added on 11 December (`followup-11dec`, `overnight-2`, `overnight-audit`) hold 79 more; `combine-audio` (13 December) holds 8, and 23 files the lists had left out are in a block at the end of this appendix. What each folder's files mean is in
that folder's `README.md`; the main ones are described in Sections 4-7.

**`(top level)`** (13 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `aligner-control.csv` | 20 | 2 kB | docket, engine, audio_seconds, native_silent_seconds, native_silent_share, native_silences_over_10s, aligned_silent_seconds, aligned_silent_share, ... (10 columns) |
| `chunk-sweep-granite-plus-16-285.csv` | 20 | 1 kB | engine, docket, chunk_seconds, words, words_per_minute, compression_ratio, verdict, seconds |
| `chunk-sweep-granite-plus-halves.csv` | 12 | 829 B | engine, docket, chunk_seconds, words, words_per_minute, compression_ratio, verdict, seconds |
| `chunk-sweep-granite-plus-wide.csv` | 40 | 3 kB | engine, docket, chunk_seconds, words, words_per_minute, compression_ratio, verdict, seconds |
| `chunk-sweep-granite-plus.csv` | 12 | 833 B | engine, docket, chunk_seconds, words, words_per_minute, compression_ratio, verdict, seconds |
| `chunk-sweep-voxtral-parakeet.csv` | 30 | 2 kB | engine, docket, chunk_seconds, words, words_per_minute, compression_ratio, verdict, seconds |
| `chunk-sweep.csv` | 69 | 4 kB | engine, docket, chunk_seconds, words, words_per_minute, compression_ratio, verdict, seconds |
| `final-seven-model-results.csv` | 7 | 578 B | model, parameters, wer_standard, wer_standard_fixed, wer_lowercase_nopunct, wer_verbatim, speed_x_realtime, cases, wer_leaderboard |
| `phase3-final-rescore.csv` | 18 | 1 kB | engine, run, rule, cases, wer_before, wer_after, change, cases_worse |
| `qwen3-official-check.csv` | 12 | 929 B | corpus, part, recording, minutes, pieces_gave_up, words_ours, words_official, benchmark_ours, benchmark_official, verbatim_ours, verbatim_official |
| `recordings.csv` | 3,072 | 316 kB | corpus, part, recording, engine, run, minutes, reference_words, error_rate, substituted, dropped, added, found_meaning, found_invented, found_edits, found_skips, ... (17 columns) |
| `scotus-transcript-firms.csv` | 1,037 | 89 kB | folder, docket, term, firm |
| `seam-fix-before-after.csv` | 15 | 1 kB | engine, run, rule, cases, wer_before, wer_after, change, cases_worse |

**`accuracy-bars`** (2 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `bars.csv` | 30 | 3 kB | corpus, engine, rule, recordings, median_accuracy, lowest, highest, at_least_90, at_least_90_low, at_least_90_high, at_least_95, at_least_95_low, at_least_95_high, ... (16 columns) |
| `per-recording.csv` | 3,072 | 172 kB | corpus, part, recording, engine, minutes, reference_words, benchmark, verbatim |

**`audio-conditions`** (23 CSV files; the first four were added on 10 December)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `adjusted.csv` | 295 | 36 kB | model, corpus, engine, term, level, recordings_with, ref_tokens_with, raw_wer_with, raw_wer_without, raw_ratio, adj_wer_with, adj_with_lo, adj_with_hi, adj_wer_without, adj_without_lo, adj_without_hi, rate_ratio, ratio_lo, ratio_hi, p, boot_reps |
| `first-look.csv` | 242 | 14 kB | condition, corpus, engine, seconds_with, ref_tokens_with, err_pct_with, err_pct_without, ratio |
| `overlap-error-types.csv` | 12 | 1 kB | corpus, kind, ref_tokens, substituted_pct, deleted_pct, inserted_pct, wer_pct, deleted_ref_tokens, deleted_by_all_4_pct, inserted_words, inserted_by_3_or_4_pct |
| `overlap-sample.csv` | 60 | 4 kB | clip, corpus, recording, engine, op, ref_i, ref, hyp, start, clip_start, clip_end |

Added later on 10 December (rows; columns in brief):

| File | Data rows | Columns |
|---|---|---|
| `serious-by-audio.csv` | 36 | what, corpus, kind, sentences, shares of error sentences and of serious errors, changed and left out per 100 |
| `clean-audio.csv` | 18 | corpus, engine, clean share of words, wer_all, wer_clean, wer_not_clean, errors_outside_clean_pct |
| `error-shares.csv` | 75 | corpus, split, seconds, share_of_words_pct, share_of_errors_pct, wer, errors beyond the clean rate |
| `insertions-by-speech.csv` | 108 | corpus, engine, seconds, hours, inserted tokens, per minute, bursts per hour |
| `dose-response.csv` | 93 | score, corpus, from, to, seconds, ref_tokens, wer |
| `engine-robustness.csv` | 33 | corpus, condition, engine, against, extra_ratio, lo, hi, p |
| `speakers.csv` | 19 | corpus, who, speakers, recordings, ref_tokens, wer, ratio and its interval, percentiles |
| `accent-edacc.csv` | 6 | level, recordings, tokens, raw and adjusted error rates, rate_ratio and interval, speakers |
| `label-checks.csv` | 42 | check, corpus, what, value, note |
| `label-sample.csv` | 50 | clip, question, recording, start, end, value, confidence |
| `model-cells.csv.gz` | 95,945 | corpus, recording, the nine conditions, turns, who, first_language, gender, region, l1_group, engine, err, n |
| `overlap-listening-totals.csv` | 5 | corpus, both, hyp, neither, ref, unclear |

| File | Data rows | Size | Columns |
|---|---|---|---|
| `pilot/clips.csv` | 89 | 28 kB | clip, family, label, corpus, recording, start, end, clip_start, clip_end, confidence, uncertain, reason, tool |
| `pilot/counts.csv` | 105 | 4 kB | family, label, corpus, spans, seconds, uncertain |
| `pilot/frames-events.csv` | 8,776 | 1.8 MB | recording, second, speech, conversation, narration, whispering, music, laughter, applause, cheering, crowd, chatter, cough, throat_clearing, sneeze, breathing, typing, ... (46 columns) |
| `pilot/frames-language.csv` | 8,776 | 378 kB | recording, second, window_start, window_end, top_language, top_prob, english_prob |
| `pilot/frames-noise.csv` | 8,776 | 337 kB | recording, second, bh_speech_prob_mean, bh_speech_share, snr_db, c50_db |
| `pilot/frames-quality.csv` | 877 | 59 kB | recording, second, window_s, speech_s, dnsmos_p808, dnsmos_sig, dnsmos_bak, dnsmos_ovrl, squim_stoi, squim_pesq, squim_si_sdr |
| `pilot/frames-speakers.csv` | 8,776 | 243 kB | recording, second, speakers_active, speech_s, overlap_s |
| `pilot/frames-speech.csv` | 8,776 | 347 kB | recording, second, speech_prob_mean, speech_prob_max, level_dbfs, level_vs_recording_db |
| `pilot/frames-voice.csv` | 8,776 | 690 kB | recording, second, speech_s, voiced_s, f0_median_hz, periodicity_median, loudness_lufs, peak_abs, clipped_share, clip_runs, rolloff99_hz, above4k_db, ... (15 columns) |
| `pilot/language-timing.csv` | 1 | 74 B | measure, device, seconds, seconds_per_audio_hour |
| `pilot/sample.csv` | 16 | 3 kB | recording, corpus, part, file, audio, duration_s, excerpt_start, excerpt_end, native_rate, recording_dbfs, why |
| `pilot/spans-events.csv` | 64 | 18 kB | recording, start, end, family, label, value, unit, confidence, uncertain, reason, tool |
| `pilot/spans-language.csv` | 202 | 60 kB | recording, start, end, family, label, value, unit, confidence, uncertain, reason, tool |
| `pilot/spans-noise.csv` | 227 | 82 kB | recording, start, end, family, label, value, unit, confidence, uncertain, reason, tool |
| `pilot/spans-quality.csv` | 98 | 44 kB | recording, start, end, family, label, value, unit, confidence, uncertain, reason, tool |
| `pilot/spans-speakers.csv` | 4,372 | 636 kB | recording, start, end, family, label, value, unit, confidence, uncertain, reason, tool |
| `pilot/spans-speech.csv` | 5,626 | 1.0 MB | recording, start, end, family, label, value, unit, confidence, uncertain, reason, tool |
| `pilot/spans-voice.csv` | 251 | 74 kB | recording, start, end, family, label, value, unit, confidence, uncertain, reason, tool |
| `pilot/voice-timing.csv` | 5 | 189 B | measure, device, seconds, seconds_per_audio_hour |

**`audit`** (42 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `card-pipeline-check.csv` | 58 | 8 kB | card, corpus, section, recording, engine, start, title, case, broken, join_seconds, spot_suspect, spot_left_out, w1_fixed_run, before_redecode, before_reread, ... (17 columns) |
| `card-quality.csv` | 71 | 14 kB | corpus, section, recording, engine, title, where, speech_dbfs, gain_db, other_differences, reference_words, shown, why_not |
| `cards-auto.csv` | 192 | 25 kB | card, corpus, section, source, recording, engine, kind, start, end, title, flags |
| `cards-coraal-new.csv` | 33 | 21 kB | card, corpus, section, recording, engine, start, verdict, title_ok, caption_ok, keep, reason, suggested_caption, listen |
| `cards-coraal-new2.csv` | 20 | 16 kB | card, corpus, section, recording, engine, start, verdict, title_ok, caption_ok, keep, reason, suggested_caption, listen |
| `cards-coraal.csv` | 60 | 20 kB | card, section, recording, engine, start, verdict, title_ok, caption_ok, keep, reason, suggested_caption, listen |
| `cards-earnings22.csv` | 41 | 17 kB | card, section, recording, engine, start, verdict, title_ok, caption_ok, keep, reason, suggested_caption, listen |
| `cards-edacc-new.csv` | 18 | 14 kB | card, corpus, section, recording, engine, start, verdict, title_ok, caption_ok, keep, reason, suggested_caption, listen |
| `cards-edacc-new2.csv` | 5 | 6 kB | card, corpus, section, recording, engine, start, verdict, title_ok, caption_ok, keep, reason, suggested_caption, listen |
| `cards-edacc.csv` | 44 | 15 kB | card, section, recording, engine, start, verdict, title_ok, caption_ok, keep, reason, suggested_caption, listen |
| `cards-new3.csv` | 7 | 9 kB | card, corpus, section, recording, engine, start, verdict, title_ok, caption_ok, keep, reason, suggested_caption, listen |
| `cards-new4.csv` | 7 | 7 kB | card, corpus, section, recording, engine, start, verdict, title_ok, caption_ok, keep, reason, suggested_caption, listen |
| `cards-new5.csv` | 3 | 3 kB | card, corpus, section, recording, engine, start, verdict, title_ok, caption_ok, keep, reason, suggested_caption, listen |
| `cards-scotus-new.csv` | 16 | 12 kB | card, corpus, section, recording, engine, start, verdict, title_ok, caption_ok, keep, reason, suggested_caption, listen |
| `cards-scotus-new2.csv` | 16 | 14 kB | card, corpus, section, recording, engine, start, verdict, title_ok, caption_ok, keep, reason, suggested_caption, listen |
| `cards-scotus.csv` | 47 | 19 kB | card, section, recording, engine, start, verdict, title_ok, caption_ok, keep, reason, suggested_caption, listen |
| `cards.csv` | 323 | 180 kB | card, corpus, section, recording, engine, start, verdict, title_ok, caption_ok, keep, reason, suggested_caption, listen |
| `claims-2026-11-14.csv` | 1,066 | 496 kB | id, page, section, where, sentence, source, kind, checked, verdict, shown, recomputed, how, problem, rewrite, stat, placement, prior, confidence, pages, verdict_2, ... (27 columns) |
| `claims-2026-11-14b.csv` | 632 | 229 kB | id, page, section, where, sentence, source, kind, checked, verdict, recomputed, how, problem, rewrite, confidence, final, settled |
| `claims-2026-11-14c.csv` | 41 | 21 kB | id, page, section, where, sentence, source, kind, verdict, final, checked, how, confidence |
| `claims-2026-11-14d.csv` | 5 | 2 kB | id, page, section, where, sentence, source, kind, verdict, final, checked, how, confidence |
| `claims-2026-11-14e.csv` | 10 | 5 kB | id, page, section, where, sentence, source, kind, verdict, final, checked, how, confidence |
| `claims-2026-11-14f.csv` | 2 | 1 kB | id, page, section, where, sentence, source, kind, verdict, final, checked, how, confidence |
| `claims-2026-11-14g.csv` | 5 | 3 kB | id, page, section, where, sentence, source, kind, verdict, final, checked, how, confidence |
| `claims-2026-11-19.csv` | 26 | 8 kB | id, page, section, where, sentence, source, kind, checked, verdict, shown, recomputed, how, problem, rewrite, stat, placement, prior, confidence, pages, verdict_2, ... (27 columns) |
| `claims-2026-11-20-datasets.csv` | 275 | 62 kB | id, page, section, where, sentence, source, kind, checked, verdict, shown, recomputed, how, problem, rewrite, stat, placement, prior, confidence, pages, verdict_2, ... (27 columns) |
| `claims-2026-11-20-front.csv` | 243 | 66 kB | id, page, section, where, sentence, source, kind, checked, verdict, shown, recomputed, how, problem, rewrite, stat, placement, prior, confidence, pages, verdict_2, ... (27 columns) |
| `claims-2026-11-20-models-findings.csv` | 208 | 64 kB | id, page, section, where, sentence, source, kind, checked, verdict, shown, recomputed, how, problem, rewrite, stat, placement, prior, confidence, pages, verdict_2, ... (27 columns) |
| `claims-2026-11-20-smoothing-data.csv` | 335 | 118 kB | id, page, section, where, sentence, source, kind, checked, verdict, shown, recomputed, how, problem, rewrite, stat, placement, prior, confidence, pages, verdict_2, ... (27 columns) |
| `claims-2026-11-21-normalizer.csv` | 95 | 57 kB | id, page, section, where, sentence, source, kind, checked, verdict, shown, recomputed, how, problem, rewrite, stat, placement, prior, confidence, pages, verdict_2, ... (27 columns) |
| `claims-2026-12-03.csv` | 83 | 35 kB | id, page, section, where, sentence, source, kind, checked, verdict, shown, recomputed, how, problem, rewrite, stat, placement, prior, confidence, pages, verdict_2, ... (27 columns) |
| `claims-new-pages.csv` | 78 | 50 kB | id, page, where, claim, shown, recomputed, how_recomputed, verdict, problem, suggested_wording |
| `claims-paper.csv` | 52 | 29 kB | id, section, where, claim, shown_number, recomputed, how_recomputed, modes_tested, verdict, problem, suggested_wording, current, fixed |
| `claims-site.csv` | 59 | 34 kB | id, page, where, claim, shown_number, recomputed, how_recomputed, modes_tested, verdict, problem, suggested_wording |
| `join-errors.csv` | 144 | 10 kB | corpus, engine, joins, from_join, reference, changed, deleted, deletions, added, deleted_per_100, changed_per_100, added_per_100 |
| `probe.csv` | 926 | 1.6 MB | corpus, recording, engine, start, end, tokens, verdict_before, share_a, share_b, words_a, words_b, clip_a, clip_b, recovered, text_a, text_b |
| `record-disputed-cards.csv` | 20 | 2 kB | corpus, section, recording, start, title, others_with_record, other_engines, noah_rating |
| `seam-repeats-raw.csv` | 31,717 | 1.9 MB | corpus, recording, engine, join, kind, piece_words, stacked, repeat, repeated |
| `seam-repeats.csv` | 31,717 | 1.6 MB | corpus, recording, engine, join, kind, piece_words, stacked, repeat, repeated |
| `site-text.csv` | 2,633 | 402 kB | page, section, where, sentence, id, has_stat, copies, source |
| `skips.csv` | 814 | 194 kB | corpus, recording, engine, start, end, words, subkind, others_right, record, found_share, tokens, found_at, found_seconds_away, join_distance, join_kind, from_start, ... (30 columns) |
| `thin-pieces.csv` | 72 | 5 kB | corpus, recording, engine, piece, start, end, words, others, tail_gap, others_in_tail, thin, stopped_early |

**`combine`** (21 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `lines.csv` | 8 | 618 B | flag, corpus, a, b, mean_error_rate, recordings |
| `model/cv-recordings.csv` | 4,420 | 262 kB | recording, part, words, wrong, left_out, added, changed, model, margin |
| `model/cv.csv` | 34 | 3 kB | family, model, margin, error_rate, changed, log_loss |
| `model/importances.csv` | 24 | 1 kB | feature, forest_importance, logistic_weight |
| `model/recordings-confirm.csv` | 128 | 10 kB | recording, part, words, qwen3_wrong, qwen3_left_out, qwen3_added, qwen3_changed, table_wrong, table_left_out, table_added, table_changed, model_wrong, model_left_out, ... (19 columns) |
| `model/recordings-ot2016.csv` | 64 | 5 kB | recording, part, words, qwen3_wrong, qwen3_left_out, qwen3_added, qwen3_changed, table_wrong, table_left_out, table_added, table_changed, model_wrong, model_left_out, ... (19 columns) |
| `model/recordings-ot2018.csv` | 71 | 5 kB | recording, part, words, qwen3_wrong, qwen3_left_out, qwen3_added, qwen3_changed, table_wrong, table_left_out, table_added, table_changed, model_wrong, model_left_out, ... (19 columns) |
| `pairs-confirm.csv` | 2,609 | 118 kB | corpus, part, recording, record, written, name, times |
| `pairs-explore.csv` | 2,534 | 116 kB | corpus, part, recording, record, written, name, times |
| `pairs-ot2018.csv` | 338 | 14 kB | corpus, part, recording, record, written, name, times |
| `patterns-explore.csv` | 16,834 | 824 kB | corpus, part, recording, kind, pattern, slots, right_A, right_B, right_C, right_D, right_none |
| `recordings-confirm.csv` | 361 | 40 kB | corpus, part, recording, words, qwen3_words, changed, qwen3_wrong, qwen3_left_out, qwen3_added, combined_wrong, combined_left_out, combined_added, vote_wrong, ... (25 columns) |
| `recordings-explore.csv` | 369 | 40 kB | corpus, part, recording, words, qwen3_words, changed, qwen3_wrong, qwen3_left_out, qwen3_added, combined_wrong, combined_left_out, combined_added, vote_wrong, ... (25 columns) |
| `recordings-ot2018.csv` | 71 | 8 kB | corpus, part, recording, words, qwen3_words, changed, qwen3_wrong, qwen3_left_out, qwen3_added, combined_wrong, combined_left_out, combined_added, vote_wrong, ... (25 columns) |
| `table-coraal.csv` | 51 | 2 kB | kind, pattern, slots, recordings, right_qwen3, best_other, right_other, sure, take |
| `table-earnings22.csv` | 51 | 2 kB | kind, pattern, slots, recordings, right_qwen3, best_other, right_other, sure, take |
| `table-edacc.csv` | 51 | 2 kB | kind, pattern, slots, recordings, right_qwen3, best_other, right_other, sure, take |
| `table-scotus.csv` | 51 | 2 kB | kind, pattern, slots, recordings, right_qwen3, best_other, right_other, sure, take |
| `wordlist-confirm.csv` | 2,888 | 146 kB | corpus, part, recording, engine, name, names_possible, swaps, repeated |
| `wordlist-explore.csv` | 2,952 | 149 kB | corpus, part, recording, engine, name, names_possible, swaps, repeated |
| `wordlist-ot2018.csv` | 568 | 26 kB | corpus, part, recording, engine, name, names_possible, swaps, repeated |

**`combine-audio`** (8 CSV files; added 13 December)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `cv-recordings.csv` | 8,450 | 558 kB | recording, part, words, wrong, left_out, added, changed, arm, model, margin |
| `cv.csv` | 65 | 5 kB | arm, family, model, margin, error_rate, changed, log_loss |
| `importances.csv` | 52 | 2 kB | feature, kind, forest_importance |
| `recordings-confirm.csv` | 128 | 10 kB | recording, part, words, qwen3_wrong, qwen3_left_out, qwen3_added, qwen3_changed, table_wrong, table_left_out, table_added, table_changed, text_wrong, text_left_out, text_added, text_changed, audio_wrong, ... (19 columns) |
| `recordings-ot2016.csv` | 64 | 5 kB | recording, part, words, qwen3_wrong, qwen3_left_out, qwen3_added, qwen3_changed, table_wrong, table_left_out, table_added, table_changed, text_wrong, text_left_out, text_added, text_changed, audio_wrong, ... (19 columns) |
| `recordings-ot2018.csv` | 71 | 6 kB | recording, part, words, qwen3_wrong, qwen3_left_out, qwen3_added, qwen3_changed, table_wrong, table_left_out, table_added, table_changed, text_wrong, text_left_out, text_added, text_changed, audio_wrong, ... (19 columns) |
| `result.csv` | 24 | 6 kB | role, sets, way, against, recordings, against_rate, way_rate, difference, low, high, p, fewer_errors, fewer_low, fewer_high, better_in, worse_in, ... (17 columns) |
| `same-family.csv` | 8 | 1 kB | sets, family, recordings, text_rate, audio_rate, fewer_errors, fewer_low, fewer_high, p, better_in, worse_in |

**`concealment`** (4 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `answers.csv` | 1,600 | 276 kB | id, version, answer, words, reason, spotted, stop, tokens_in, tokens_out, model, prompt, at |
| `confirmed-answers.csv` | 98 | 28 kB | id, version, answer, words, reason, spotted, stop, tokens_in, tokens_out, model, prompt, at |
| `confirmed-spots.csv` | 49 | 126 kB | id, item, stratum, corpus, side, kind, wrong, right, text_wrong, marks_wrong, text_right, marks_right |
| `spots.csv` | 400 | 356 kB | id, corpus, side, source, recording, time, pos, kind, wrong, right, distance, text_wrong, marks_wrong, text_right, marks_right |

**`context-judge`** (1 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `answers.csv` | NOT OPENED (rule) | 521 kB |  |

**`coraal`** (4 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `benchmark.csv` | 36 | 1 kB | part, engine, recordings, words, benchmark, verbatim |
| `engines-by-part.csv` | 24 | 3 kB | part, engine, recordings, wer_standard, wer_lowercase_nopunct, wer_verbatim, swapped_pct, dropped_pct, added_pct, audio_hours, hours_taken, speed_x_realtime, ... (14 columns) |
| `engines.csv` | 3 | 477 B | engine, recordings, wer_standard, wer_lowercase_nopunct, wer_verbatim, swapped_pct, dropped_pct, added_pct, audio_hours, hours_taken, speed_x_realtime, ... (13 columns) |
| `per-recording.csv` | 153 | 14 kB | engine, part, docket, audio_minutes, runtime_seconds, speed_x_realtime, wer_standard, wer_lowercase_nopunct, wer_verbatim, swapped_pct, dropped_pct, added_pct |

**`corpus`** (2 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `record-fixes.csv` | 12 | 929 B | docket, term, fix, engine, record_words_before, record_words_after, benchmark_wer_before, benchmark_wer_after, benchmark_wer_after_october_fixes |
| `terms.csv` | 5 | 257 B | term, arguments, audio_hours, median_minutes, shortest_minutes, longest_minutes, record_words |

**`crowd`** (8 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `against-the-record.csv` | 7,917 | 2.2 MB | docket, clock, speaker, turn_starts_page, turn_starts_line, words, record, record_normalised, machines_wrote, direction, crosses_turn, near_interruption, ... (18 columns) |
| `hard-passages.csv` | 1,587 | 478 kB | docket, clock, speaker, turn_starts_page, turn_starts_line, words, kind, near_interruption, record, what_happened, tags, models_right, machines, context_before, ... (22 columns) |
| `heard-by.csv` | 8 | 154 B | heard_by, words, share |
| `interruptions.csv` | 4 | 112 B | kind, words, share_near_a_dash |
| `judge.csv` | 819 | 135 kB | list, docket, clock, record, machines_wrote, judge_primary, judge_secondary, judge_reason |
| `models-and-vote.csv` | 7 | 629 B | model, missed_words_pct, wer_pct, substitutions, deletions, insertions, right_against_the_majority, vote_with_this_pivot_wer_pct, vote_substitutions, vote_deletions, ... (11 columns) |
| `runs-used.csv` | 7 | 645 B | model, engine, run, recordings_in_run, recordings_compared, pivot |
| `shared-misses.csv` | 7 | 426 B | when_this_model_misses, Whisper, Qwen3, Voxtral, Canary, Parakeet, Granite, Granite Plus |

**`earnings22`** (5 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `benchmark.csv` | 32 | 1 kB | part, engine, recordings, words, benchmark, verbatim |
| `engines-by-part.csv` | 21 | 3 kB | part, engine, recordings, wer_standard, wer_lowercase_nopunct, wer_verbatim, swapped_pct, dropped_pct, added_pct, audio_hours, hours_taken, speed_x_realtime, ... (14 columns) |
| `engines.csv` | 3 | 493 B | engine, recordings, wer_standard, wer_lowercase_nopunct, wer_verbatim, swapped_pct, dropped_pct, added_pct, audio_hours, hours_taken, speed_x_realtime, ... (13 columns) |
| `per-recording.csv` | 375 | 32 kB | engine, part, docket, audio_minutes, runtime_seconds, speed_x_realtime, wer_standard, wer_lowercase_nopunct, wer_verbatim, swapped_pct, dropped_pct, added_pct |
| `subset10-two-references.csv` | 240 | 14 kB | who, call, reference, rule, errors, sub, del, ins, ref_words |

**`edacc`** (10 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `benchmark.csv` | 19 | 625 B | part, engine, recordings, words, benchmark, verbatim |
| `crowd/against-the-record.csv` | 6,881 | 1.8 MB | docket, clock, speaker, turn_starts_page, turn_starts_line, words, record, record_normalised, machines_wrote, direction, crosses_turn, near_interruption, ... (18 columns) |
| `crowd/hard-passages.csv` | 583 | 162 kB | docket, clock, speaker, turn_starts_page, turn_starts_line, words, kind, near_interruption, record, what_happened, tags, models_right, machines, context_before, ... (20 columns) |
| `crowd/heard-by.csv` | 6 | 121 B | heard_by, words, share |
| `crowd/models-and-vote.csv` | 5 | 554 B | model, missed_words_pct, wer_pct, substitutions, deletions, insertions, right_against_the_majority, vote_with_this_pivot_wer_pct, vote_substitutions, vote_deletions, ... (11 columns) |
| `crowd/runs-used.csv` | 5 | 526 B | model, engine, run, recordings_in_run, recordings_compared, pivot |
| `crowd/shared-misses.csv` | 5 | 348 B | when_this_model_misses, Qwen3-ASR-1.7B-hf, canary-1b-v2, granite-speech-4.1-2b, parakeet-tdt-0.6b-v3, whisper-large-v3 |
| `engines-by-part.csv` | 11 | 1 kB | part, engine, recordings, wer_standard, wer_lowercase_nopunct, wer_verbatim, swapped_pct, dropped_pct, added_pct, audio_hours, hours_taken, speed_x_realtime, ... (14 columns) |
| `engines.csv` | 6 | 791 B | engine, recordings, wer_standard, wer_lowercase_nopunct, wer_verbatim, swapped_pct, dropped_pct, added_pct, audio_hours, hours_taken, speed_x_realtime, ... (13 columns) |
| `per-recording.csv` | 240 | 20 kB | engine, part, docket, audio_minutes, runtime_seconds, speed_x_realtime, wer_standard, wer_lowercase_nopunct, wer_verbatim, swapped_pct, dropped_pct, added_pct |

**`error-kinds`** (6 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `counts.csv` | 8 | 471 B | corpus, side, not_a_word, one_letter, plover_close, word_form, other_swap, omitted, added |
| `listened.csv` | 49 | 3 kB | item, stratum, corpus, side, wrong, right, label, heard_as |
| `superseded-plover-slips-2026-11-30/counts.csv` | 8 | 474 B | corpus, side, not_a_word, steno_one_key, one_letter, word_form, other_swap, omitted, added |
| `superseded-plover-slips-2026-11-30/listened.csv` | 49 | 3 kB | item, stratum, corpus, side, wrong, right, label, heard_as |
| `superseded-plover-slips-2026-11-30/tests.csv` | 4 | 3 kB | corpus, n, chi2, p_chi2, V, D_slip, p_slip, slip_record, slip_engine, D_slip_lo, D_slip_hi, slip_of_swaps_record, slip_of_swaps_engine, strict_record, strict_engine, ... (36 columns) |
| `tests.csv` | 4 | 3 kB | corpus, n, chi2, p_chi2, V, D_slip, p_slip, slip_record, slip_engine, D_slip_lo, D_slip_hi, slip_of_swaps_record, slip_of_swaps_engine, strict_record, strict_engine, ... (36 columns) |

**`error-kinds-by-engine`** (4 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `counts.csv` | 18 | 8 kB | corpus, engine, design, n, not_a_word, one_letter, plover_close, word_form, other_swap, omitted, added, share_not_a_word, share_one_letter, share_plover_close, ... (30 columns) |
| `superseded-plover-slips-2026-11-30/counts.csv` | 18 | 8 kB | corpus, engine, design, n, not_a_word, steno_one_key, one_letter, word_form, other_swap, omitted, added, share_not_a_word, share_steno_one_key, share_one_letter, ... (30 columns) |
| `superseded-plover-slips-2026-11-30/tests.csv` | 93 | 15 kB | corpus, test, a, b, planned, n, chi2, V, p, share_a, share_b, diff, lo, hi, sided, p_holm |
| `tests.csv` | 93 | 15 kB | corpus, test, a, b, planned, n, chi2, V, p, share_a, share_b, diff, lo, hi, sided, p_holm |

**`error-meaning`** (8 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `by-kind.csv` | 24 | 2 kB | corpus, side, kind, spots, sampled, mean_distance, median_distance, moved_pct, negation_pct, contradicts_pct, contradicts_per_10k, mean_nli_if_negation |
| `by-side.csv` | 8 | 674 B | corpus, side, spots, sampled, mean_distance, median_distance, moved_pct, negation_pct, contradicts_pct, contradicts_per_10k, mean_nli_if_negation |
| `by-source.csv` | 22 | 2 kB | corpus, source, spots, sampled, mean_distance, median_distance, moved_pct, negation_pct, contradicts_pct, contradicts_per_10k, mean_nli_if_negation |
| `clean-by-kind.csv` | 24 | 2 kB | corpus, side, kind, spots, sampled, mean_distance, median_distance, moved_pct, negation_pct, contradicts_pct, contradicts_per_10k, mean_nli_if_negation |
| `clean-by-side.csv` | 8 | 675 B | corpus, side, spots, sampled, mean_distance, median_distance, moved_pct, negation_pct, contradicts_pct, contradicts_per_10k, mean_nli_if_negation |
| `clean-by-source.csv` | 22 | 2 kB | corpus, source, spots, sampled, mean_distance, median_distance, moved_pct, negation_pct, contradicts_pct, contradicts_per_10k, mean_nli_if_negation |
| `clean-record-vs-engines.csv` | 16 | 1 kB | corpus, measure, record, engines, record_minus_engines, range_95_lo, range_95_hi, clear |
| `record-vs-engines.csv` | 16 | 1 kB | corpus, measure, record, engines, record_minus_engines, range_95_lo, range_95_hi, clear |

**`error-model`** (30 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `error-rates-edacc.csv` | 17 | 501 B | condition, value, words, error_pct |
| `error-rates-scotus.csv` | 22 | 641 B | condition, value, words, error_pct |
| `four-engines-by-term/error-rates-OT2010.csv` | 19 | 554 B | condition, value, words, error_pct |
| `four-engines-by-term/error-rates-OT2017.csv` | 19 | 550 B | condition, value, words, error_pct |
| `four-engines-by-term/error-rates-OT2021.csv` | 19 | 556 B | condition, value, words, error_pct |
| `four-engines-by-term/error-rates-OT2025.csv` | 19 | 555 B | condition, value, words, error_pct |
| `four-engines-by-term/error-rates-all-four.csv` | 19 | 566 B | condition, value, words, error_pct |
| `four-engines-by-term/odds-ratios-OT2010.csv` | 14 | 546 B | term, odds_ratio, ci_low, ci_high, p_value |
| `four-engines-by-term/odds-ratios-OT2017.csv` | 14 | 546 B | term, odds_ratio, ci_low, ci_high, p_value |
| `four-engines-by-term/odds-ratios-OT2021.csv` | 14 | 546 B | term, odds_ratio, ci_low, ci_high, p_value |
| `four-engines-by-term/odds-ratios-OT2025.csv` | 14 | 550 B | term, odds_ratio, ci_low, ci_high, p_value |
| `four-engines-by-term/odds-ratios-all-four.csv` | 14 | 540 B | term, odds_ratio, ci_low, ci_high, p_value |
| `four-engines-by-term/variance-explained.csv` | 15 | 386 B | corpus, model, mcfadden_r2_beyond_recording |
| `odds-ratios-edacc.csv` | 12 | 475 B | term, odds_ratio, ci_low, ci_high, p_value |
| `odds-ratios-scotus.csv` | 17 | 663 B | term, odds_ratio, ci_low, ci_high, p_value |
| `three-engines-by-term/error-rates-OT2010.csv` | 18 | 520 B | condition, value, words, error_pct |
| `three-engines-by-term/error-rates-OT2017.csv` | 18 | 520 B | condition, value, words, error_pct |
| `three-engines-by-term/error-rates-OT2021.csv` | 18 | 523 B | condition, value, words, error_pct |
| `three-engines-by-term/error-rates-OT2025.csv` | 18 | 523 B | condition, value, words, error_pct |
| `three-engines-by-term/error-rates-all-four.csv` | 18 | 535 B | condition, value, words, error_pct |
| `three-engines-by-term/odds-ratios-OT2010.csv` | 13 | 510 B | term, odds_ratio, ci_low, ci_high, p_value |
| `three-engines-by-term/odds-ratios-OT2017.csv` | 13 | 505 B | term, odds_ratio, ci_low, ci_high, p_value |
| `three-engines-by-term/odds-ratios-OT2021.csv` | 13 | 503 B | term, odds_ratio, ci_low, ci_high, p_value |
| `three-engines-by-term/odds-ratios-OT2025.csv` | 13 | 505 B | term, odds_ratio, ci_low, ci_high, p_value |
| `three-engines-by-term/odds-ratios-all-four.csv` | 13 | 503 B | term, odds_ratio, ci_low, ci_high, p_value |
| `three-engines-by-term/variance-explained.csv` | 15 | 389 B | corpus, model, mcfadden_r2_beyond_recording |
| `variance-explained.csv` | 6 | 175 B | corpus, model, mcfadden_r2_beyond_recording |
| `without-parakeet/error-rates-scotus.csv` | 21 | 611 B | condition, value, words, error_pct |
| `without-parakeet/odds-ratios-scotus.csv` | 16 | 623 B | term, odds_ratio, ci_low, ci_high, p_value |
| `without-parakeet/variance-explained.csv` | 3 | 111 B | corpus, model, mcfadden_r2_beyond_recording |

**`experiment-conditioning`** (2 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `cases.csv` | 10 | 2 kB | docket, engine, model, audio_minutes, reference_words, hypothesis_words, words_per_minute, speaking_rate_ok, runtime_seconds, speed_x_realtime, omission_basis, ... (27 columns) |
| `scores.csv` | 30 | 3 kB | docket, engine, model, normalizer, wer, wer_percent, hits, substitutions, deletions, insertions, reference_tokens, hypothesis_tokens, deletion_rate |

**`failures`** (21 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `breakdown/candidates.csv` | 253 | 276 kB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, what, start_clock, seconds, ... (24 columns) |
| `breakdown/counts.csv` | 88 | 7 kB | corpus, part, engine, hours, candidates, candidates_per_hour, recordings, blackouts, blackout_minutes, loops, loop_minutes, artifacts, artifact_minutes, ... (20 columns) |
| `breakdown/per-recording.csv` | 3,072 | 192 kB | corpus, part, recording, engine, seconds, blackouts, blackout_seconds, loops, loop_seconds, artifacts, artifact_seconds, broken_share |
| `edits/candidates.csv` | 5,572 | 2.3 MB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, outcome, how, sides_right, ... (22 columns) |
| `edits/counts.csv` | 88 | 4 kB | corpus, part, engine, recordings, hours, candidates, candidates_per_hour, dialect_changed, restarts_dropped |
| `edits/dialect-instances.csv` | 27,480 | 10.7 MB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, outcome, how, sides_right, ... (22 columns) |
| `edits/dialect-rates.csv` | 348 | 25 kB | component, feature, engine, in_record, kept_pct, standardised_pct, other_pct, kept, standardised, other, of_which_dropped, clear_in_record, clear_kept_pct, ... (15 columns) |
| `edits/restart-rates.csv` | 18 | 1 kB | corpus, engine, in_record, kept_pct, dropped_pct, other_pct, kept, dropped, other, clear_in_record, clear_kept_pct, clear_dropped_pct, clear_other_pct |
| `edits/shortlist.csv` | 24 | 13 kB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, interest, clarity, ... (18 columns) |
| `invented/candidates.csv` | 1,124 | 335 kB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, start_clock, content_words, ... (21 columns) |
| `invented/counts.csv` | 88 | 4 kB | corpus, part, engine, recordings, hours, candidates, candidates_per_hour, quiet_insertions, alone |
| `invented/shortlist.csv` | 26 | 11 kB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, interest, clarity, ... (20 columns) |
| `meaning/all-agree.csv` | 5,950 | 1.8 MB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, record_tokens, engine_tokens, ... (19 columns) |
| `meaning/candidates.csv` | 25,990 | 8.3 MB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, record_tokens, engine_tokens, ... (19 columns) |
| `meaning/counts.csv` | 88 | 7 kB | corpus, part, engine, recordings, hours, added, dropped, negation, number, word, candidates, candidates_per_hour, negation_per_hour, number_per_hour, word_per_hour, ... (17 columns) |
| `meaning/shortlist.csv` | 44 | 18 kB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, interest, clarity, ... (18 columns) |
| `skips/candidates.csv` | 814 | 489 kB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, start_clock, words, ... (30 columns) |
| `skips/counts.csv` | 88 | 9 kB | corpus, part, engine, recordings, hours, left_out_stretches, not_edge, not_two_speakers, not_interruption, not_overlap, not_unclear, not_engine_wrote_there, ... (29 columns) |
| `skips/guarded-piles-dropped.csv` | 1,275 | 47 kB | corpus, recording, start, word |
| `skips/omissions-check.csv` | 663 | 154 kB | corpus, part, recording, engine, omitted_words, audio_start, audio_end, ref_start_token, text, verdict, words_here |
| `skips/shortlist.csv` | 22 | 17 kB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, interest, clarity, ... (33 columns) |

**`flip`** (3 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `by-term.csv` | 5 | 265 B | term, arguments, qwen3_beats_whisper_benchmark, whisper_beats_qwen3_verbatim, flips, parakeet_last_benchmark, parakeet_last_verbatim |
| `listen-windows.csv` | 258 | 12 kB | term, docket, clip_start, clip_seconds, verbatim_winner, loser_errors_minus_winner, qwen3_wrong, whisper_wrong, record_tokens |
| `per-argument.csv` | 258 | 14 kB | term, docket, Parakeet_benchmark, Qwen3_benchmark, Whisper_benchmark, Parakeet_verbatim, Qwen3_verbatim, Whisper_verbatim |

**`followup-11dec`** (2 CSV files; added 11 December)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `earnings22-two-references.csv` | 12 | 640 B | who, reference, error_rate, calls, supreme_court_error_rate, ratio_to_supreme_court, all_125_calls_error_rate_verbatim_reference |
| `engine-per-hour.csv` | 16 | 2 kB | corpus, engine, sentences, serious_sentences_judged, error_sentences_per_hour, severity 3 or 4, share, severity 3 or 4, per hour, severity 3 or 4, per hour lo, ... (13 columns) |

**`harmonise`** (36 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `before-after.csv` | 7 | 700 B | model, leaderboard, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, verbatim_before, ... (11 columns) |
| `per-case.csv` | 427 | 54 kB | model, docket, leaderboard_wer, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, standard_after_words, ... (21 columns) |
| `run-20260916-041602/before-after.csv` | 3 | 444 B | model, term, cases, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, verbatim_before, ... (12 columns) |
| `run-20260916-041602/per-case.csv` | 3 | 874 B | model, docket, term, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, standard_after_words, ... (21 columns) |
| `run-20260917-041257/before-after.csv` | 1 | 271 B | model, term, cases, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, verbatim_before, ... (12 columns) |
| `run-20260917-041257/per-case.csv` | 8 | 2 kB | model, docket, term, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, standard_after_words, ... (21 columns) |
| `run-20260918-035220/before-after.csv` | 2 | 383 B | model, term, cases, leaderboard, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, ... (13 columns) |
| `run-20260918-035220/per-case.csv` | 138 | 20 kB | model, docket, term, leaderboard_wer, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, ... (22 columns) |
| `run-20260924-064733-reread/before-after.csv` | 1 | 295 B | model, term, cases, leaderboard, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, ... (13 columns) |
| `run-20260924-064733-reread/per-case.csv` | 61 | 9 kB | model, docket, term, leaderboard_wer, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, ... (22 columns) |
| `run-scotus-ot2016-nemotron-3300s-fallback/before-after.csv` | 1 | 320 B | model, term, cases, leaderboard, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, ... (13 columns) |
| `run-scotus-ot2016-nemotron-3300s-fallback/per-case.csv` | 64 | 11 kB | model, docket, term, leaderboard_wer, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, ... (22 columns) |
| `run-scotus-ot2016-qwen3-reread/before-after.csv` | 1 | 290 B | model, term, cases, leaderboard, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, ... (13 columns) |
| `run-scotus-ot2016-qwen3-reread/per-case.csv` | 64 | 10 kB | model, docket, term, leaderboard_wer, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, ... (22 columns) |
| `run-scotus-ot2018-nemotron-3300s-fallback/before-after.csv` | 1 | 319 B | model, term, cases, leaderboard, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, ... (13 columns) |
| `run-scotus-ot2018-nemotron-3300s-fallback/per-case.csv` | 71 | 13 kB | model, docket, term, leaderboard_wer, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, ... (22 columns) |
| `run-scotus-ot2018-parakeet-guarded/before-after.csv` | 1 | 292 B | model, term, cases, leaderboard, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, ... (13 columns) |
| `run-scotus-ot2018-parakeet-guarded/per-case.csv` | 71 | 11 kB | model, docket, term, leaderboard_wer, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, ... (22 columns) |
| `run-scotus-ot2018-qwen3-reread/before-after.csv` | 1 | 291 B | model, term, cases, leaderboard, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, ... (13 columns) |
| `run-scotus-ot2018-qwen3-reread/per-case.csv` | 71 | 11 kB | model, docket, term, leaderboard_wer, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, ... (22 columns) |
| `run-scotus-ot2018-whisper-w1/before-after.csv` | 1 | 290 B | model, term, cases, leaderboard, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, ... (13 columns) |
| `run-scotus-ot2018-whisper-w1/per-case.csv` | 71 | 10 kB | model, docket, term, leaderboard_wer, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, ... (22 columns) |
| `run-scotus250-parakeet-capped/before-after.csv` | 9 | 992 B | model, term, cases, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, verbatim_before, ... (12 columns) |
| `run-scotus250-parakeet-capped/per-case.csv` | 53 | 8 kB | model, docket, term, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, standard_after_words, ... (21 columns) |
| `run-scotus250-parakeet-reread/before-after.csv` | 9 | 1 kB | model, term, cases, leaderboard, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, ... (13 columns) |
| `run-scotus250-parakeet-reread/per-case.csv` | 568 | 83 kB | model, docket, term, leaderboard_wer, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, ... (22 columns) |
| `run-scotus250-parakeet/before-after.csv` | 6 | 724 B | model, term, cases, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, verbatim_before, ... (12 columns) |
| `run-scotus250-parakeet/per-case.csv` | 384 | 54 kB | model, docket, term, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, standard_after_words, ... (21 columns) |
| `run-scotus250-qwen3-reread/before-after.csv` | 9 | 1 kB | model, term, cases, leaderboard, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, ... (13 columns) |
| `run-scotus250-qwen3-reread/per-case.csv` | 568 | 81 kB | model, docket, term, leaderboard_wer, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, ... (22 columns) |
| `run-scotus250-qwen3/before-after.csv` | 9 | 967 B | model, term, cases, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, verbatim_before, ... (12 columns) |
| `run-scotus250-qwen3/per-case.csv` | 568 | 77 kB | model, docket, term, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, standard_after_words, ... (21 columns) |
| `run-scotus250-whisper-w1/before-after.csv` | 4 | 566 B | model, term, cases, leaderboard, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, ... (13 columns) |
| `run-scotus250-whisper-w1/per-case.csv` | 258 | 37 kB | model, docket, term, leaderboard_wer, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, ... (22 columns) |
| `run-scotus250-whisper/before-after.csv` | 8 | 933 B | model, term, cases, leaderboard, standard_before, standard_after, standard_change, lowercase_nopunct_before, lowercase_nopunct_after, lowercase_nopunct_change, ... (13 columns) |
| `run-scotus250-whisper/per-case.csv` | 491 | 70 kB | model, docket, term, leaderboard_wer, standard_before_wer, standard_before_errors, standard_before_words, standard_after_wer, standard_after_errors, ... (22 columns) |

**`human-value`** (16 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `answers-controls.csv` | 200 | 62 kB | id, answer, picked, a, b, reason, seconds, tokens_in, tokens_out, done, model, think, at |
| `answers-shared-confirm.csv` | 400 | 184 kB | id, answer, picked, a, b, reason, seconds, tokens_in, tokens_out, done, model, think, at |
| (the author's own ratings, not opened for this record) | NOT OPENED (rule) | 73 kB |  |
| `answers-sound-confirm.csv` | 1,255 | 483 kB | id, answer, picked, a, b, reason, seconds, tokens_in, tokens_out, done, model, think, at |
| `controls.csv` | 200 | 14 kB | id, corpus, recording, pos, truth, partner, pair_spots |
| `halves.csv` | 730 | 25 kB | corpus, part, recording, half |
| `overlap-confirm.csv` | 1,520 | 165 kB | corpus, part, recording, engine, words, wrong, another_wrong_too, chance_another_wrong, another_same, all_same, windows, agree_record, agree_Whisper, agree_Parakeet, ... (18 columns) |
| `overlap-explore.csv` | 1,552 | 169 kB | corpus, part, recording, engine, words, wrong, another_wrong_too, chance_another_wrong, another_same, all_same, windows, agree_record, agree_Whisper, agree_Parakeet, ... (18 columns) |
| `result-h4.csv` | 4 | 1 kB | data set, judged spots, recordings, record, average engine, difference, low, high, ratio, ratio low, ratio high, p, Nemotron, Parakeet, Qwen3, Whisper, Canary, Granite |
| `result-h5.csv` | 4 | 1 kB | data set, recordings, record, average engine, difference, low, high, ratio, ratio low, ratio high, p, Nemotron, Parakeet, Qwen3, Whisper, Canary, Granite |
| `result-h6.csv` | 4 | 1012 B | data set, speakers, recordings, record, average engine, difference, low, high, p, Nemotron, Parakeet, Qwen3, Whisper, Canary, Granite |
| `shared-sample.csv` | 400 | 56 kB | id, corpus, part, recording, side, pos, ref_len, hyp_len, length, kind, record_words, other_words, backers, of, speaker, digit, crosses_turn, noise, stutter, keep |
| `soundalike-confirm.csv` | 2,616 | 317 kB | corpus, part, recording, pos, time, speaker, record_word, other_word, record_raw, other_raw, name, turn_start, n_record, n_other, n_engines, wrote_Qwen3, ... (21 columns) |
| `soundalike-explore.csv` | 2,627 | 314 kB | corpus, part, recording, pos, time, speaker, record_word, other_word, record_raw, other_raw, name, turn_start, n_record, n_other, n_engines, wrote_Qwen3, ... (21 columns) |
| `speakers-confirm.csv` | 2,565 | 104 kB | corpus, part, recording, speaker, words |
| `speakers-explore.csv` | 2,848 | 116 kB | corpus, part, recording, speaker, words |

**`integrity`** (12 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `broken-redo-granite.csv` | 19 | 1 kB | corpus, recording, stretch, minutes, new_errors, record_words, Whisper_errors, Qwen3_errors, Parakeet_errors, Canary_errors, Granite_errors, Nemotron_errors |
| `broken-redo-nemotron-2.csv` | 49 | 3 kB | corpus, recording, stretch, minutes, new_errors, record_words, Whisper_errors, Qwen3_errors, Parakeet_errors, Nemotron_errors, Canary_errors, Granite_errors |
| `broken-redo-nemotron.csv` | 133 | 8 kB | corpus, recording, stretch, minutes, new_errors, record_words, Whisper_errors, Qwen3_errors, Parakeet_errors, Nemotron_errors, Canary_errors, Granite_errors |
| `broken-stretches.csv` | 411 | 24 kB | corpus, recording, engine, start, end, record_words, errors, rate, best_other |
| `context-nemotron.csv` | 400 | 13 kB | case, clip, corpus, kind, record_words, lineup_errors, clip_errors |
| `decodes.csv` | 1,700 | 1.4 MB | case, engine, clip, lo, hi, seconds, text |
| `sample.csv` | 850 | 126 kB | case, engine, corpus, part, recording, kind, subkind, start, end, record, engine_wrote, others_right, join_seconds, chance, run, pool |
| `selftest.csv` | 400 | 19 kB | case, engine, corpus, kind, own, other, other_verdict |
| `splice-log-granite.csv` | 20 | 1 kB | corpus, recording, stretch, broken_from, broken_to, old_words_out, old_times, new_words_in |
| `splice-log-nemotron-2026-12-08.csv` | 102 | 11 kB | corpus, recording, stretch, pass, broken_from, broken_to, action, old_words_out, old_times, new_words_in |
| `splice-log.csv` | 83 | 6 kB | corpus, recording, stretch, broken_from, broken_to, old_words_out, old_times, new_words_in |
| `verdicts.csv` | 850 | 101 kB | case, engine, verdict_a, fit_engine_a, fit_record_a, verdict_b, fit_engine_b, fit_record_b, corpus, kind, subkind, join_seconds, chance, record, engine_wrote, overall, ... (17 columns) |

**`invented-words`** (4 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `candidates.csv` | 5,321 | 1.2 MB | corpus, term, docket, engine, start, end, start_clock, words, n_words, content_words, speech_share, level_dbfs, level_vs_recording_db, confidence, shared_with, ... (19 columns) |
| `clearest-30.csv` | 30 | 8 kB | corpus, term, docket, engine, start, end, start_clock, words, n_words, content_words, speech_share, level_dbfs, level_vs_recording_db, confidence, shared_with, ... (19 columns) |
| `counts.csv` | 88 | 4 kB | corpus, term, engine, arguments, hours, insert_chunks, quiet_candidates, of_which_speaker_labels, candidates_per_hour |
| `parakeet-speaker-labels/names-by-engine.csv` | 7 | 701 B | data_set, engine, what, files, hours, Burrus, times, Aaron Powell, times, Aaron Ross Powell, times, Burrus, files with it, Aaron Powell, files with it, ... (17 columns) |

**`judge`** (34 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `answers-claude-haiku-5-5-sample-v2.csv` | 300 | 135 kB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-claude-haiku-5-5-sample-v3.csv` | 400 | 190 kB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-claude-haiku-5-5.csv` | 792 | 404 kB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-claude-sonnet-5-5-full-v1-repeat.csv` | 700 | 314 kB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-claude-sonnet-5-5-full-v1-superseded.csv` | 40,846 | 17.8 MB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-claude-sonnet-5-5-full-v1.csv` | 77,422 | 32.5 MB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-claude-sonnet-5-5-high-sample-v3.csv` | 400 | 179 kB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-claude-sonnet-5-5-sample-v2.csv` | 300 | 126 kB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-claude-sonnet-5-5-sample-v3.csv` | 400 | 177 kB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-claude-sonnet-5-5-sentences-context-v1.csv` | 912 | 418 kB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-claude-sonnet-5-5-sentences-v1.csv` | 3,108 | 1.4 MB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-claude-sonnet-5-5.csv` | 396 | 180 kB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-gemma4-26b.csv` | 1,253 | 460 kB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-gemma4-31b.csv` | 397 | 127 kB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-qwen3.8-27b-full-v1-superseded.csv` | 30,525 | 13.9 MB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-qwen3.8-27b-full-v1.csv` | 47,611 | 21.9 MB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-qwen3.8-27b-sample-v3.csv` | 400 | 185 kB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-qwen3.8-27b-sentences-v1.csv` | 3,108 | 1.4 MB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-qwen3.8-27b.csv` | 396 | 175 kB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `combo-v1.csv` | 300 | 102 kB | case, corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, source, interest, ... (21 columns) |
| `full-v1-repeat.csv` | 700 | 225 kB | case, corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, source, interest, ... (20 columns) |
| `full-v1.csv` | 55,958 | 18.8 MB | case, corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, source, interest, ... (21 columns) |
| `qwen-targets-v1.csv` | 19,111 | 812 kB | case, why, sonnet |
| `qwen-targets-v2.csv` | 3,702 | 153 kB | case, why, sonnet |
| `sample-v1.csv` | 40 | 17 kB | case, corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, source, interest, ... (20 columns) |
| `sample-v2.csv` | 300 | 96 kB | case, corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, source, interest, ... (20 columns) |
| `sample-v3.csv` | 400 | 127 kB | case, corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, source, interest, ... (20 columns) |
| `sentences-context-v1.csv` | 304 | 145 kB | case, corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, source, interest, ... (21 columns) |
| `sentences-v1.csv` | 3,108 | 1.5 MB | case, corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, source, interest, ... (21 columns) |
| `sonnet-serious-v1.csv` | 2,829 | 71 kB | case, why |
| `speakers-v1.csv` | 166 | 4 kB | case, corpus, section |
| `stakes-v1.csv` | 3,303 | 71 kB | case, corpus, section |
| `stakes-v2.csv` | 395 | 9 kB | case, corpus, section |
| `stakes-v3.csv` | 57 | 1 kB | case, corpus, section |

**`literature-vs-ours`** (1 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `claims.csv` | 17 | 27 kB | id, paper, paper_file, what_they_found, their_conditions, our_measure, our_number, how_computed, comparable, verdict, caveats |

**`llm-format`** (20 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `broken-words-gemma4-26b-pilot.csv` | 612 | 54 kB | llm, step, compared_with, model, docket, official, word, llm_wrote |
| `broken-words-gemma4-31b-all.csv` | 4,275 | 393 kB | llm, step, compared_with, model, docket, official, word, llm_wrote |
| `broken-words-gemma4-31b-pilot.csv` | 638 | 56 kB | llm, step, compared_with, model, docket, official, word, llm_wrote |
| `broken-words-gemma4-31b-sample.csv` | 4,171 | 384 kB | llm, step, compared_with, model, docket, official, word, llm_wrote |
| `changes-gemma4-26b-pilot.csv` | 9 | 455 B | llm, step, compared_with, model, docket, fixed, broken, added_before, added_after |
| `changes-gemma4-31b-all.csv` | 367 | 16 kB | llm, step, compared_with, model, docket, fixed, broken, added_before, added_after |
| `changes-gemma4-31b-pilot.csv` | 9 | 455 B | llm, step, compared_with, model, docket, fixed, broken, added_before, added_after |
| `changes-gemma4-31b-sample.csv` | 315 | 14 kB | llm, step, compared_with, model, docket, fixed, broken, added_before, added_after |
| `punctuation-gemma4-26b-pilot.csv` | 40 | 2 kB | llm, model, step, mark, tp, fp, fn, precision, recall |
| `punctuation-gemma4-31b-all.csv` | 112 | 6 kB | llm, model, step, mark, tp, fp, fn, precision, recall |
| `punctuation-gemma4-31b-pilot.csv` | 40 | 2 kB | llm, model, step, mark, tp, fp, fn, precision, recall |
| `punctuation-gemma4-31b-sample.csv` | 112 | 5 kB | llm, model, step, mark, tp, fp, fn, precision, recall |
| `scores-gemma4-26b-pilot.csv` | 90 | 7 kB | llm, step, model, docket, rule, wer, substitutions, deletions, insertions, reference_tokens |
| `scores-gemma4-31b-all.csv` | 2,382 | 180 kB | llm, step, model, docket, rule, wer, substitutions, deletions, insertions, reference_tokens |
| `scores-gemma4-31b-pilot.csv` | 90 | 7 kB | llm, step, model, docket, rule, wer, substitutions, deletions, insertions, reference_tokens |
| `scores-gemma4-31b-sample.csv` | 1,260 | 96 kB | llm, step, model, docket, rule, wer, substitutions, deletions, insertions, reference_tokens |
| `summary-gemma4-26b-pilot.csv` | 30 | 1 kB | llm, model, step, rule, wer, cases |
| `summary-gemma4-31b-all.csv` | 84 | 4 kB | llm, model, step, rule, wer, cases |
| `summary-gemma4-31b-pilot.csv` | 30 | 1 kB | llm, model, step, rule, wer, cases |
| `summary-gemma4-31b-sample.csv` | 84 | 4 kB | llm, model, step, rule, wer, cases |

**`models`** (1 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `comparable.csv` | 7 | 1 kB | engine, design, parameters_billions, maker_says_it_is_for, ran_on, speed_x_realtime, speed_from, supreme_court_error_rate, error_rate_from, verbatim_error_rate_ot2017 |

**`negation-errors`** (3 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `backers.csv` | 347 | 24 kB | corpus, part, recording, pos, kind, backers, backed_by |
| `by-data-set.csv` | 4 | 365 B | data_set, N_R, M_Nemotron, M_Parakeet, M_Qwen3, M_Whisper, M_Canary, M_Granite, S_bar, rec_heard, rec_record_wrong, rec_record_right, eng_heard, eng_engine_wrong, ... (15 columns) |
| `results.csv` | 10 | 2 kB | run, engine, N_R, N_E, M, S, n_R, x_R, y_R, n_E, x_E, p_R, r_R, q, R, E, ratio, theta, se, lo, hi, z, p, p_boot, boot_lo, boot_hi, p_holm, p_boot_holm |

**`nemotron`** (3 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `subset10-two-references-with-nemotron.csv` | 360 | 21 kB | who, call, reference, rule, errors, sub, del, ins, ref_words |
| `wer-by-dataset.csv` | 27 | 1 kB | dataset, engine, recordings, standard, standard_numbers, lowercase_nopunct, verbatim |
| `whole-recording-test.csv` | 12 | 685 B | dataset, condition, recordings, standard, lowercase_nopunct, verbatim, number_error_pct, long_skip_pct |

**`normalizer`** (2 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `counts.csv` | 18 | 2 kB | corpus, engine, words_openai, errors_openai, words_ours, errors_ours, alternate, cannot, case_name, compound, contraction, initialism, number, other, parentheses, ... (18 columns) |
| `spots.csv` | 53,025 | 17.9 MB | corpus, part, recording, engine, group, errors, start, end, record, engine_wrote, record_context, record_openai, engine_openai, record_window, engine_window, ... (17 columns) |

**`numbers`** (2 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `by-dataset.csv` | 27 | 1 kB | dataset, engine, recordings, standard, standard_numbers, change |
| `per-recording.csv` | 4,656 | 471 kB | dataset, part, recording, engine, run, standard_wer, standard_errors, standard_words, standard_numbers_wer, standard_numbers_errors, standard_numbers_words |

**`only-one-right`** (2 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `scripts/an8_ot2016.csv` | 5 | 604 B | term, firm, recordings, record_words, left_out, left_out_lo, left_out_hi, left_out_n, swaps, swaps_lo, swaps_hi, swaps_n, left_out_3plus, left_out_3plus_lo, ... (16 columns) |
| `scripts/an8_ot2016_per_recording.csv` | 322 | 9 kB | term, rec, w, om, om3, sw |

**`overnight-2`** (27 CSV files; added 11 December)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `A-matched.csv` | 2,410 | 225 kB | subset, measure, corpus, band, errors, ref_tokens, recordings, engine, wer_pct, scotus_wer_pct, scotus_ref_tokens, ratio_to_scotus, thin |
| `A-regression.csv` | 90 | 11 kB | model, sample, engine, corpus, rate_ratio_vs_scotus, ratio_lo, ratio_hi, errors, ref_tokens, recordings, scotus_errors, scotus_ref_tokens, scotus_recordings, cells, terms, ... (16 columns) |
| `A-standardised.csv` | 60 | 6 kB | strata, engine, corpus, common_strata, strata_scotus_has, strata_other_has, scotus_tokens_covered_pct, other_tokens_covered_pct, raw_wer_pct, raw_scotus_wer_pct, ... (17 columns) |
| `A-support.csv` | 280 | 16 kB | measure, corpus, band, seconds, seconds_with_ref, ref_tokens, share_of_seconds_pct, share_of_ref_tokens_pct |
| `B-random-cards-bands.csv` | 15 | 722 B | corpus, band, score_low, score_high, pool, drawn, looked_at, weight |
| `B-random-cards-sample.csv` | 300 | 67 kB | id, corpus, part, recording, engine, sentence, start, end, clip_start, clip_end, score, band, band_pool, band_drawn, weight, seed, order_in_band, status, n_sub, n_del, ... (26 columns) |
| `B-random-cards-skipped.csv` | 1 | 146 B | id, corpus, recording, engine, sentence, band, order, reason |
| `C-contraction-pairs.csv` | 1,286 | 72 kB | corpus, rule, scored, reference_wrote, engine_wrote, times_all_four_engines |
| `C-contractions.csv` | 416 | 44 kB | corpus, engine, rule, what_the_rule_does, written_in_reference, written_by_engine, hidden_scored_same_written_differently, charged_stretches, charged_errors, ... (18 columns) |
| `C-other-pairs.csv` | 998 | 81 kB | corpus, rule, scored, reference_wrote, engine_wrote, times_all_four_engines |
| `C-other-rules.csv` | 320 | 32 kB | corpus, engine, rule, what_the_rule_does, written_in_reference, written_by_engine, hidden_scored_same_written_differently, charged_stretches, charged_errors, ... (16 columns) |
| `C-probe-pairs.csv` | 68 | 9 kB | group, what, reference, engine, benchmark_errors, openai_errors, ncra_errors, benchmark_alignment, openai_alignment, ncra_alignment |
| `C-probes.csv` | 181 | 15 kB | group, input, openai_whole_text, openai_word_by_word, benchmark, lowercase_nopunct, ncra |
| `C-wer-switches.csv` | 64 | 7 kB | corpus, engine, rule, rule_label, recordings, reference_words, errors, wer_pooled, wer_mean_of_recordings, rank_in_data_set, points_against_benchmark |
| `C-word-forms.csv` | 56 | 2 kB | corpus, word, engine_Nemotron, engine_Parakeet, engine_Qwen3, engine_Whisper, reference_as_scored_for_Nemotron, reference_as_scored_for_Parakeet, ... (10 columns) |
| `D-disagreements.csv` | 921 | 90 kB | corpus, engine, which, kind, errors, points_of_wer |
| `D-probe-pairs.csv` | 68 | 9 kB | group, what, reference, engine, benchmark_errors, openai_errors, ncra_errors, benchmark_alignment, openai_alignment, ncra_alignment |
| `D-probes.csv` | 181 | 10 kB | group, input, benchmark, openai_whole_text, ncra |
| `D-real-pairs.csv` | 48 | 17 kB | corpus, recording, engine, which, kind, reference, engine_wrote, benchmark_errors, openai_errors, ncra_errors, benchmark_alignment, openai_alignment, ncra_alignment |
| `D-wer-by-rule.csv` | 48 | 6 kB | corpus, engine, rule, rule_label, recordings, reference_words, errors, wer_pooled, wer_mean_of_recordings, rank_in_data_set |
| `D-wer-per-recording.csv` | 2,920 | 276 kB | corpus, part, recording, engine, benchmark_errors, benchmark_words, no_contractions_errors, no_contractions_words, fillers_kept_errors, fillers_kept_words, no_hm_errors, ... (18 columns) |
| `E-crosstab-serious.csv` | 3 | 258 B | pair, both serious, Noah only, judge only, neither, sentences, McNemar exact p (two-sided) |
| `E-strata.csv` | 16 | 742 B | corpus, group, sampled, pool, given, rated, engines_with_a_rated_sentence_of_4, pool_share, product_weight_share |
| `E-weighted-serious.csv` | 81 | 8 kB | scope, weighting, sentences, recordings, figure, serious_sentences, value, low, high, effective_sentences |
| `F-agreement.csv` | 1 | 50 B | first, second, shared_clips |
| `F-crosstab.csv` | 0 | 2 B |  |
| `F-rater-counts.csv` | 7 | 133 B | rater, corpus, clips |

**`overnight-audit`** (50 CSV files; added 11 December; `10-judged-factors.csv` is kept out of git and `tools/audit_overnight_models.py` rebuilds it)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `01-overlap-heldout-by-engine.csv` | 12 | 799 B | terms, engine, wer_all, wer_one_speaker, wer_speaker_change, wer_overlap, raw_overlap_ratio, overlap_share_of_tokens_pct |
| `01-overlap-refit.csv` | 100 | 12 kB | corpus, engine, model, term, ref_tokens_with, raw_wer_with, raw_wer_comparison, raw_ratio, rate_ratio, lo, hi |
| `01-overlap-snr-interaction.csv` | 45 | 4 kB | corpus, what, term, rate_ratio, lo, hi, ref_tokens, recordings, raw_wer |
| `01-overlap-timing-checks.csv` | 356 | 37 kB | check, corpus, group, measure, value, n |
| `02-soundalike-controls.csv` | 5 | 253 B | corpus, controls, right, wrong, same_word, cannot_tell, right of decided |
| `02-soundalike-detection.csv` | 8 | 997 B | data set, spots, n, mean engines that wrote the other word, mean engines that wrote the record's word, all engines wrote the other word, one engine wrote the other word |
| `02-soundalike-judge-answers.csv` | 4 | 291 B | data set, judged, picked the record's word, picked the other word, same word, cannot tell, other word, share of decided |
| `02-soundalike-recomputed.csv` | 4 | 2 kB | data set, recordings, record words, spots found, of them names, left out, judged, record wrong picks (count), record, pooled, record, mean of recordings, ... (30 columns) |
| `02-soundalike-sensitivity.csv` | 24 | 4 kB | version, data set, judged spots, record wrong picks, record, average engine, ratio, ratio low, ratio high, p |
| `02-soundalike-today.csv` | 4 | 874 B | data set, judged spots, saved, spots today, of them with a saved answer, new today, no answer, saved spots gone today, engine columns that changed on kept spots, ... (13 columns) |
| `02-soundalike-top-pairs.csv` | 176 | 6 kB | data set, side charged, record wrote, other word, wrong picks, of the side's |
| `03-combine-recomputed.csv` | 12 | 3 kB | set, data set, recordings, record words, Qwen3 alone, trust table, plain vote, ceiling, fewer errors than Qwen3, vote, fewer, ceiling, fewer, mean of recordings, Qwen3, ... (22 columns) |
| `03-combine-today-confirm.csv` | 361 | 72 kB | corpus, part, recording, words saved, qwen3_words saved, changed saved, qwen3_wrong saved, qwen3_left_out saved, qwen3_added saved, combined_wrong saved, ... (48 columns) |
| `03-combine-today-summary.csv` | 8 | 3 kB | version, data set, recordings, Qwen3 alone, trust table, fewer errors, plain vote, table better in, H8 p, any: average off by, any: line off by, any: p, ... (19 columns) |
| `03-h9-recomputed.csv` | 10 | 2 kB | set, data set, flag, recordings, the average is off by, the line is off by, difference, rank correlation, Qwen3 error rate, lowest, highest, p (sign flips, my seed) |
| `03-slip-share-recomputed.csv` | 30 | 3 kB | data set, who, spots, slips, slip share, slips of swaps, not a word, one letter |
| `04-legal-term-by-frequency.csv` | 6 | 233 B | times_the_word_occurs, legal_words, legal_wrong_pct, content_words, content_wrong_pct |
| `04-legal-term-by-word.csv` | 42 | 1 kB | token, words, arguments, wrong_pct_Qwen3, wrong_pct_Whisper, wrong_pct_Parakeet, wrong_pct_Nemotron |
| `04-legal-term-rates.csv` | 5 | 210 B | engine, legal_pct, content_pct, times_as_often, plain_odds_ratio |
| `04-speed-ratios.csv` | 4 | 239 B | engine, all_under_180, all_260_plus, all_ratio, calm_under_180, calm_260_plus, calm_ratio |
| `05-reversals-recount.csv` | 16 | 2 kB | data_set, engine, recordings, hours, record_words, errors, own_cases, own_cases_unjudged, negation_candidates, opposite, recordings_csv_judged_opposite, ... (21 columns) |
| `06-auc-by-length.csv` | 54 | 6 kB | sample, score, reference words, n, serious judged, share of error sentences (weighted), serious share (weighted), left out wholly (weighted share), auc_weighted, ... (10 columns) |
| `06-auc.csv` | 144 | 22 kB | sample, sentences, task, score, n, in the higher group, auc_weighted, auc_unweighted, weighted_lo, weighted_hi |
| `06-per-recording.csv` | 16 | 1 kB | corpus, engine, recordings, spearman: WER with the model's serious per hour (the README's figure), spearman: WER with error sentences per hour, ... (8 columns) |
| `07-calibration.csv` | 630 | 84 kB | sample, corpus, engine, level, sentences, judged at this level (count), sonnet_share, sonnet_lo, sonnet_hi, model_share, model_minus_sonnet, difference_lo, difference_hi, ... (16 columns) |
| `07-reliability.csv` | 16 | 1 kB | sample, model's serious chance, sentences, share of error sentences (weighted), model's mean chance, sonnet's serious share, judged serious (count) |
| `08-aae-rates.csv` | 28 | 2 kB | cut, engine, places, speakers, standardised, standardised_pct, lo, hi, kept_pct |
| `08-coraal-clean.csv` | 80 | 6 kB | words, contrast, engine, a, b, diff_points, ratio, ratio_lo, ratio_hi, speakers_a, speakers_b |
| `08-coraal-contrasts.csv` | 56 | 4 kB | contrast, engine, clustered_by, a, b, diff_points, lo, hi, relative_pct, clusters_a, clusters_b |
| `08-coraal-groups.csv` | 48 | 2 kB | cut, group, engine, recordings, speakers, hours, ref_words, wer_pooled, wer_mean |
| `08-earnings-regions.csv` | 32 | 1 kB | engine, region, calls, wer_pooled, ratio_to_english, calls_without_odd, wer_without_odd, ratio_without_odd |
| `08-hm-tokens.csv` | 16 | 600 B | corpus, engine, files, hm_type_words, dropped_only_by_project_rule, as_points_of_wer_if_all_were_insertions |
| `08-restarts-cost.csv` | 18 | 1013 B | corpus, engine, restarts_written_once, words_lost, ref_words, points_of_wer, wer_pooled, wer_without_those |
| `08-wer-by-rule.csv` | 126 | 10 kB | corpus, engine, rule, recordings, ref_words, wer_pooled, wer_mean_of_recordings, deletions_pct, insertions_pct |
| `09-card-cv.csv` | 200 | 15 kB | model, seed, fold, spots, rated_4_or_5, auc, average_precision, brier, brier_skill, base_rate, mean_chance, auc_within_data_set |
| `09-card-summary.csv` | 4 | 702 B | run, metric, forest, forest_sd_folds, logistic, logistic_sd_folds, forest_minus_logistic, difference_sd_folds, difference_lowest_seed, difference_highest_seed, ... (12 columns) |
| `09-h14-own-cv.csv` | 30 | 2 kB | model, seed, fold, candidates, auc, average_precision, brier, brier_skill, base_rate, mean_chance |
| `09-h14-saved-folds.csv` | 24 | 2 kB | model, seed, fold, candidates, auc, average_precision, brier, brier_skill, base_rate, mean_chance |
| `09-h14-summary.csv` | 11 | 2 kB | run, metric, forest, forest_sd_folds, logistic, logistic_sd_folds, forest_minus_logistic, difference_sd_folds, difference_lowest_seed, difference_highest_seed, ... (22 columns) |
| `09-severity-cv-folds.csv` | 1,000 | 131 kB | sample, target, training, model, seed, fold, test_sentences, test_serious, test_recordings, scored, setting, auc, average_precision, brier, brier_skill, base_rate, ... (18 columns) |
| `09-severity-cv-summary.csv` | 68 | 12 kB | sample, target, training, scored, metric, forest, forest_sd_folds, logistic, logistic_sd_folds, forest_minus_logistic, difference_sd_folds, difference_lowest_seed, ... (20 columns) |
| `10-calibration-bins.csv` | 96 | 15 kB | what, trained_on, tested_on, model_chance_from, model_chance_to, sentences, serious_judged_count, share_of_error_sentences_weighted, model_mean_chance_weighted, ... (10 columns) |
| `10-coefficients.csv` | 72 | 6 kB | model, factor, level_0, level_1, level_2, level_3, level_4, serious_minus_rest |
| `10-draw-cells.csv` | 16 | 656 B | corpus, engine, pool, drawn_first, drawn_now, stale, judged |
| `10-draw-checks.csv` | 33 | 2 kB | check, value, expected, ok |
| `10-importance.csv` | 21 | 688 B | factor, auc_drop_when_shuffled: frozen model on first-draw confirm, auc_drop_when_shuffled: both-draw model on both-draw confirm |
| `10-judged-factors.csv` | 16,100 | 3.5 MB | case, corpus, part, recording, engine, sentence, half, source, group, pool, drawn, weight, noah, draw, sampling_group_now, status, distance, passage_distance, negation, ... (44 columns) |
| `10-per-hour-pairs.csv` | 24 | 2 kB | corpus, engine_a, engine_b, per_hour_a, per_hour_b, difference, lo, hi, range_excludes_zero |
| `10-per-hour.csv` | 16 | 5 kB | corpus, engine, hours, error_sentences, reported_model_per_hour, reported_model_share, frozen_share, frozen_per_hour, refit_both_explore_share, ... (41 columns) |
| `10-retrain-metrics.csv` | 12 | 6 kB | what, trained_on, tested_on, sentences, recordings, serious_judged_count, auc, average_precision, brier, brier_skill, serious_share_judged, serious_share_model, ... (44 columns) |

**`panel`** (1 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `manifest.csv` | 1,377 | 2.2 MB | clip, corpus, term, recording, start, end, seconds, pools, free_tier_ok, spots, why, file, reference, text_Whisper, text_Qwen3, text_Parakeet, text_Nemotron, ... (19 columns) |

**`parakeet-stall`** (5 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `four-recordings.csv` | 36 | 3 kB | data_set, recording, version, wer_standard, dropped_pct, wrong_pct, added_pct, words, gaps_over_speech, blank_seconds, longest_gap_seconds |
| `full-pass.csv` | 5 | 458 B | data_set, recordings, wer_before, wer_after, dropped_before, dropped_after, added_before, added_after, wrong_before, wrong_after, better, worse |
| `gaps-by-data-set.csv` | 4 | 367 B | data_set, recordings, audio_hours, gaps_over_speech, blank_minutes, blank_pct_of_audio, longest_gap_seconds, gaps_after_sentence_end, gaps_after_sentence_end_pct, ... (10 columns) |
| `random-sample.csv` | 12 | 1009 B | data_set, recording, reference_words, parakeet_before, parakeet_after, dropped_before, dropped_after, added_before, added_after, words_restored, whisper, qwen3 |
| `stacked-phrases.csv` | 5 | 747 B | data_set, words_before, stacks_before, stacked_words_before, words_restored, stacks_added, stacked_words_added, commonest |

**`screening`** (10 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `card-features-v2.csv` | 14,591 | 3.3 MB | spot, weight, weight_known, severity, severity_mean, q_severity, sensitive_topic, n_cases, n_engines, type_rank, invented, added_word, opposite, fact, changed, ... (62 columns) |
| `card-features-v3.csv` | 14,676 | 5.0 MB | spot, weight, weight_known, severity, severity_mean, q_severity, sensitive_topic, n_cases, n_engines, type_rank, invented, added_word, opposite, fact, changed, ... (89 columns) |
| `card-scores.csv` | 1,335 | 90 kB | spot, corpus, cases, v2_boosting, v3_logistic, v3_forest, v3_boosting, ensemble, ensemble_rank |
| `labels.csv` | 619 | 38 kB | spot, label, interest, note, at, pick |
| `queue-2026-11-15-v1.csv` | 300 | 19 kB | order, spot, pick, p_pick, score, corpus, recording, start, end |
| `queue.csv` | 812 | 52 kB | order, spot, pick, p_pick, score, corpus, recording, start, end |
| `rerate.csv` | 30 | 2 kB | order, spot, pick, p_pick, score, corpus, recording, start, end |
| `spot-moves.csv` | 304 | 15 kB | old, new, how, on |
| `spot-speakers.csv` | 14,591 | 386 kB | spot, speaker |
| `spot-topics.csv` | 1,763 | 116 kB | spot, topic_violence, topic_ruling, topic_police, topic_hardship, topic_money, topic_small_talk, source |

**`semantic`** (8 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `by-engine.csv` | 18 | 2 kB | corpus, engine, recordings, sentences, distance, distance_lo, distance_hi, share_of_ceiling, moved, moved_gemma_only, deleted, negation_per_1000, number_per_1000, ... (14 columns) |
| `by-recording.csv` | 3,072 | 501 kB | corpus, engine, recording, sentences, distance, moved, negation, number, reversal, moved_gemma, deleted |
| `calibration.csv` | 4 | 116 B | corpus, ceiling, threshold |
| `pilot/negation-rules.csv` | 7 | 498 B | rule, opposite caught, changed caught, same/reworded flagged (false alarms), not flips caught |
| `pilot/negation-scores.csv` | 760 | 473 kB | case, corpus, engine, label, subkind, single, a, b, group, a_light, b_light, a_std, b_std, gemma_light, gemma_std, mpnet_light, mpnet_std, bge-small_light, ... (30 columns) |
| `pilot/negation-summary.csv` | 14 | 679 B | score, AUC changed, AUC reversal, AUC reversal, flagged pairs (n=124), not flips > kept median, speed |
| `pilot/scores.csv` | 760 | 395 kB | case, corpus, engine, label, subkind, single, a, b, group, a_light, b_light, a_std, b_std, gemma_light, gemma_std, mpnet_light, mpnet_std, bge-small_light, ... (20 columns) |
| `pilot/summary.csv` | 7 | 686 B | score, AUC changed, AUC reversal, AUC 1-word (n=223), floor, kept, changed, reversal, garbled, ceiling, not flips > kept median, number swaps > kept median |

**`set-aside`** (4 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `per-recording-before-tag-split.csv` | 7,700 | 561 kB | corpus, recording, engine, rule, words, substituted, deleted, inserted, engine_words, dropped |
| `per-recording.csv` | 7,700 | 560 kB | corpus, recording, engine, rule, words, substituted, deleted, inserted, engine_words, dropped |
| `sweep-before-tag-split.csv` | 50 | 4 kB | corpus, engine, rule, words, substituted, deleted, inserted, engine_words, dropped, error_rate |
| `sweep.csv` | 50 | 4 kB | corpus, engine, rule, words, substituted, deleted, inserted, engine_words, dropped, error_rate |

**`severity`** (52 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `against-wer-correlation.csv` | 32 | 1 kB | corpus, engine, measure, recordings, spearman_with_word_error_rate |
| `against-wer-ranks.csv` | 16 | 1 kB | corpus, measure, order, best, worst_over_best |
| `baselines-auc.csv` | 27 | 3 kB | sentences, task, measure, n, of them in the higher group, auc, low, high |
| `by-recording.csv` | 3,072 | 443 kB | corpus, recording, engine, sentences, changed, left_out, short_sentences, short_changed, short_left_out, hours, reference_words, word_errors, changed_per_100, ... (24 columns) |
| `check-confirm.csv` | 20 | 2 kB | what, against, sentences, value, low, high |
| `check-profile.csv` | 25 | 916 B | corpus, level, sentences, sonnet, qwen, model |
| `context-changes.csv` | 44 | 7 kB | group, sentences, from, to, share with a different level, share with a different level, low, share with a different level, high, share two or more levels apart, ... (23 columns) |
| `context-examples.csv` | 40 | 8 kB | case, corpus, engine, drawn_as, first, minute, line, whole, record, engine_wrote |
| `context-extra.csv` | 6 | 680 B | group, pair, share differing, less the share differing between the two minute readings, low, high |
| `context-levels.csv` | 44 | 3 kB | group, sentences, context, mean level, low, high, serious (3 or 4) |
| `context-moves.csv` | 5 | 215 B | minute, line 0, line 1, line 2, line 3, line 4, whole 0, whole 1, whole 2, whole 3, whole 4 |
| `context-sample.csv` | 304 | 14 kB | case, corpus, engine, drawn_as, sonnet_severity, weight |
| `context-serious.csv` | 8 | 566 B | context, what, share of error sentences, low, high |
| `controls.csv` | 2 | 99 B | judge, controls, called same, severity 0, severity 2 or more |
| `cv.csv` | 9 | 608 B | training, model, log_loss, within_one, serious_expected, serious_judged |
| `examples.csv` | 20 | 4 kB | case, corpus, engine, record, engine_wrote, sonnet_severity, qwen_severity, level, serious_chance, is_changed |
| `factors.csv` | 108 | 7 kB | corpus, engine, carried_by, error_sentences, serious, share_of_error_sentences, share_of_serious, serious_per_100 |
| `hats-en-agreement.csv` | 12 | 1 kB | comparisons, measure, tie rule, paper's figures reproduced, agreement, low, high, ties, agreement, a tie is wrong, agreement, a tie is half, agreement, ties left out |
| `hats-en-differences.csv` | 20 | 1 kB | comparisons, measure, minus, difference, low, high |
| `judge-own-family.csv` | 10 | 986 B | corpus, what, sentences, qwen3_sentences, qwen_minus_sonnet_on_qwen3, qwen_minus_sonnet_on_others, value, low, high |
| `judged-per-hour.csv` | 5 | 2 kB | corpus, sentences_judged, error_sentences_per_hour, searched_for_serious_per_hour, severity 3 or 4, share, severity 3 or 4, share lo, severity 3 or 4, share hi, ... (64 columns) |
| `judged-profile.csv` | 42 | 8 kB | judge, corpus, engine, sentences, share_0, share_0_lo, share_0_hi, share_1, share_1_lo, share_1_hi, share_2, share_2_lo, share_2_hi, share_3, share_3_lo, share_3_hi, ... (28 columns) |
| `levels-34-against-12.csv` | 34 | 2 kB | what, levels 1 and 2, levels 3 and 4, difference, low, high |
| `levels-examples.csv` | 39 | 19 kB | case, corpus, engine, sonnet_severity, sonnet_meaning, follow_up, record, engine_wrote, reason |
| `levels.csv` | 53 | 4 kB | what, 0, 1, 2, 3, 4, 1 and 2, 3 and 4 |
| `measure1-by-engine.csv` | 18 | 3 kB | corpus, engine, recordings, sentences, hours, word_error_rate, word_error_rate_lo, word_error_rate_hi, changed_per_100, changed_per_100_lo, changed_per_100_hi, ... (24 columns) |
| `measure1-by-recording.csv` | 3,072 | 246 kB | corpus, recording, engine, sentences, changed, left_out, short_sentences, short_changed, short_left_out, hours, reference_words, word_errors, changed_per_100, ... (15 columns) |
| `minicheck-auc.csv` | 36 | 3 kB | task, measure, sentences, of them serious, auc, low, high |
| `minicheck-cv.csv` | 4 | 295 B | factors, log_loss, within_one, same_level, auc_serious |
| `minicheck-levels.csv` | 13 | 1 kB | what, 0, 1, 2, 3, 4, 1 and 2, 3 and 4, controls (no error) |
| `minicheck-models-agree.csv` | 4 | 238 B | , RoBERTa, texts as a pair (the first run), RoBERTa, DeBERTa, Flan-T5 |
| `minicheck-models-auc.csv` | 48 | 5 kB | task, model, score, sentences, of them serious, auc, low, high |
| `minicheck-models-controls.csv` | 4 | 247 B | model, controls, under 0.5, with identical texts, of those, under 0.5, middle score, identical texts |
| `minicheck-models-cv.csv` | 6 | 392 B | factors, log_loss, within_one, same_level, auc_serious |
| `minicheck-models-differences.csv` | 6 | 455 B | task, first, second, difference in auc, low, high |
| `minicheck-models-levels.csv` | 8 | 745 B | model, what, 0, 1, 2, 3, 4, controls (no error) |
| `minicheck-sample-deberta.csv` | 3,108 | 88 kB | case, mc_engine_supported, mc_reference_supported, mc_lower |
| `minicheck-sample-flan-t5.csv` | 3,108 | 88 kB | case, mc_engine_supported, mc_reference_supported, mc_lower |
| `minicheck-sample-roberta.csv` | 3,108 | 88 kB | case, mc_engine_supported, mc_reference_supported, mc_lower |
| `minicheck-sample.csv` | 3,108 | 152 kB | case, mc_engine_supported, mc_reference_supported, mc_lower, mc_engine_supported_plain, mc_reference_supported_plain, mc_lower_plain |
| (the author's own ratings, phone answers; not opened for this record) | NOT OPENED (rule) | 221 B |  |
| (the author's own ratings, not opened for this record) | NOT OPENED (rule) | 30 kB |  |
| `noah-vs-judges-tables.csv` | 10 | 219 B | noah, 0, 1, 2, 3, 4, judge |
| `noah-vs-judges.csv` | 4 | 931 B | comparison, sentences, same level (+ low, high), within one level (+ low, high), quadratic kappa (+ low, high), mean of first minus second (+ low, high), ... (20 columns; aggregate agreement table, no individual ratings) |
| `profile-by-engine.csv` | 18 | 5 kB | corpus, engine, recordings, hours, error_sentences, word_error_rate, word_error_rate_lo, word_error_rate_hi, changed_per_100, changed_per_100_lo, changed_per_100_hi, ... (38 columns) |
| `profile-by-recording.csv` | 17,911 | 1.5 MB | corpus, recording, engine, carried_by, error_sentences, level_0, level_1, level_2, level_3, level_4 |
| `same-wer-pairs.csv` | 12 | 972 B | corpus, fewer, fewer_wer, fewer_serious_per_hour, more, more_wer, more_serious_per_hour |
| `sample-counts.csv` | 128 | 4 kB | corpus, engine, half, group, pool, drawn |
| `sample-weights.csv` | 3,108 | 266 kB | case, corpus, part, recording, engine, sentence, half, source, group, pool, drawn, weight, noah |
| `small-sample-serious.csv` | 16 | 835 B | corpus, engine, rated, serious_rated, plugin_pct, jeffreys_median_pct, jeffreys_lo_pct, jeffreys_hi_pct |
| `units.csv` | 18 | 863 B | corpus, engine, sentence_distance, passage_distance, passages_left_out, rank_by_sentence_distance, rank_by_passage_distance |
| `weighted-error-rate.csv` | 63 | 8 kB | level from, corpus, engine, weights, word error rate, word error rate lo, word error rate hi, weighted error rate, weighted lo, weighted hi, ... (14 columns) |

**`site`** (1 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `card-ids.csv` | 129 | 17 kB | id, corpus, recording, engine, kind, start, title, first_shown, last_shown |

**`smoothing`** (8 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `answers-claude-sonnet-5-5-smoothing-v1.csv` | 3,146 | 1.6 MB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `answers-claude-sonnet-5-5-smoothing-v2.csv` | 3,200 | 1.6 MB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `asymmetry.csv` | 48 | 5 kB | corpus, engine, spots_counted, differences, word_swaps, swap_more_common_pct, swap_much_more_common_pct, swap_much_rarer_pct, median_log10_freq_ratio, non_word_pct, ... (15 columns) |
| `counts.csv` | 72 | 4 kB | corpus, direction, engine, spots, reference_words, per_1000_words |
| `interest-v2.csv` | 1,958 | 84 kB | case, letter, corpus, type, distance, contradiction |
| `judge-sample-v1.csv` | 3,146 | 2.3 MB | case, direction, corpus, part, recording, start, end, ref_token, cell, cell_size, type, lm_engine, parakeet_is, engine_1, engine_2, swap_of, record, text_1, text_2, ... (23 columns) |
| `judge-sample-v2.csv` | 3,200 | 2.3 MB | case, direction, corpus, part, recording, start, end, ref_token, cell, cell_size, type, lm_engine, parakeet_is, engine_1, engine_2, swap_of, record, text_1, text_2, ... (23 columns) |
| `types.csv` | 960 | 59 kB | corpus, engine, spots_counted, type, differences, pct, per_1000_words |

**`speed-bands`** (2 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `bands.csv` | 120 | 8 kB | terms, band, engine, words, share_of_words, error_rate, low, high |
| `counts.csv` | 1,290 | 80 kB | term, recording, band, words, wrong_Whisper, wrong_Qwen3, wrong_Parakeet, wrong_Nemotron, calm, near_dash, calmwrong_Whisper, calmwrong_Qwen3, calmwrong_Parakeet, ... (14 columns) |

**`spots`** (3 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `listening.csv` | 155 | 11 kB | id, corpus, part, recording, start, end, item, stratum, record_v |
| `ordinary.csv` | 200 | 3 kB | id, corpus |
| `spots.csv` | 14,676 | 4.3 MB | id, corpus, part, recording, start, end, cases, left_out, suspect, dialect_edit, feature_lost, smoothed, llm_smooth, words_added, negation, far_meaning, ... (37 columns) |

**`typos`** (1 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `candidates.csv` | 20,748 | 5.2 MB | corpus, part, recording, time, speaker, record_word, record, engines, engine_words, n_engines, record_context, pair_recordings, spelling_distance, sound_alike, ... (17 columns) |

**`whose-error`** (3 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `answers.csv` | 125 | 6 kB | item, verdict, record_kind, note, at, chose |
| `queue.csv` | 195 | 75 kB | item, stratum, pool, p_pick, corpus, part, recording, start, end, speaker, group, record_word, engines, record_context, engine_context, detail, order, record_is_a |
| `tally.csv` | 8 | 912 B | stratum, pool, answered, both_right, disagreements, record_wrong, record_right, neither, unresolved, record_wrong_pct, record_wrong_95lo, record_wrong_95hi, ... (19 columns) |

**`with-nemotron`** (23 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `failures/breakdown/candidates.csv` | 253 | 282 kB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, what, start_clock, seconds, ... (24 columns) |
| `failures/breakdown/counts.csv` | 88 | 6 kB | corpus, part, engine, hours, candidates, candidates_per_hour, recordings, blackouts, blackout_minutes, loops, loop_minutes, artifacts, artifact_minutes, ... (20 columns) |
| `failures/breakdown/per-recording.csv` | 3,072 | 192 kB | corpus, part, recording, engine, seconds, blackouts, blackout_seconds, loops, loop_seconds, artifacts, artifact_seconds, broken_share |
| `failures/edits/candidates.csv` | 5,359 | 2.2 MB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, outcome, how, sides_right, ... (22 columns) |
| `failures/edits/counts.csv` | 88 | 4 kB | corpus, part, engine, recordings, hours, candidates, candidates_per_hour, dialect_changed, restarts_dropped |
| `failures/edits/dialect-instances.csv` | 26,388 | 10.3 MB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, outcome, how, sides_right, ... (22 columns) |
| `failures/edits/dialect-rates.csv` | 344 | 25 kB | component, feature, engine, in_record, kept_pct, standardised_pct, other_pct, kept, standardised, other, of_which_dropped, clear_in_record, clear_kept_pct, ... (15 columns) |
| `failures/edits/restart-rates.csv` | 18 | 1 kB | corpus, engine, in_record, kept_pct, dropped_pct, other_pct, kept, dropped, other, clear_in_record, clear_kept_pct, clear_dropped_pct, clear_other_pct |
| `failures/invented/candidates.csv` | 1,594 | 467 kB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, start_clock, content_words, ... (21 columns) |
| `failures/invented/counts.csv` | 88 | 4 kB | corpus, part, engine, recordings, hours, candidates, candidates_per_hour, quiet_insertions, alone |
| `failures/meaning/all-agree.csv` | 5,684 | 1.8 MB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, record_tokens, engine_tokens, ... (19 columns) |
| `failures/meaning/candidates.csv` | 24,702 | 7.9 MB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, record_tokens, engine_tokens, ... (19 columns) |
| `failures/meaning/counts.csv` | 88 | 7 kB | corpus, part, engine, recordings, hours, added, dropped, negation, number, word, candidates, candidates_per_hour, negation_per_hour, number_per_hour, word_per_hour, ... (17 columns) |
| `failures/skips/candidates.csv` | 1,075 | 621 kB | corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, start_clock, words, ... (26 columns) |
| `failures/skips/counts.csv` | 88 | 9 kB | corpus, part, engine, hours, candidates, candidates_per_hour, recordings, left_out_stretches, not_edge, not_two_speakers, not_interruption, not_overlap, not_restart, ... (29 columns) |
| `failures/skips/omissions-check.csv` | 868 | 206 kB | corpus, part, recording, engine, omitted_words, audio_start, audio_end, ref_start_token, text, verdict, words_here |
| `invented-words/candidates.csv` | 6,330 | 1.4 MB | corpus, term, docket, engine, start, end, start_clock, words, n_words, content_words, speech_share, level_dbfs, level_vs_recording_db, confidence, shared_with, ... (19 columns) |
| `invented-words/clearest-30.csv` | 30 | 8 kB | corpus, term, docket, engine, start, end, start_clock, words, n_words, content_words, speech_share, level_dbfs, level_vs_recording_db, confidence, shared_with, ... (19 columns) |
| `invented-words/counts.csv` | 88 | 4 kB | corpus, term, engine, arguments, hours, insert_chunks, quiet_candidates, of_which_speaker_labels, candidates_per_hour |
| `judge/answers-claude-sonnet-5-5-nemotron-v1.csv` | 5,773 | 2.5 MB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `judge/answers-qwen3.8-27b-nemotron-v1.csv` | 112 | 51 kB | case, ask, variant, model, prompt, think, num_ctx, answer, valid, tokens_in, tokens_out, seconds, memory_mib, spill_mib, temperature_c |
| `judge/nemotron-v1.csv` | 5,773 | 1.9 MB | case, corpus, part, recording, engine, kind, subkind, start, end, record, engine_wrote, record_context, engine_context, others_right, evidence, source, interest, ... (20 columns) |
| `judge/sonnet-by-engine.csv` | 24 | 1 kB | engine, corpus, cases, labelled, matters, opposite, changed, garbled, reworded, same |

**`word-times`** (2 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `aligner-repair.csv` | 228 | 8 kB | corpus, recording, engine, words, moved, moved_over_5s |
| `per-recording.csv` | 3,072 | 316 kB | corpus, recording, engine, words, median_offset, p90_abs_offset, share_over_1s, lines_timed_words, share_outside_line, median_outside_by, tenth_1, tenth_2, tenth_3, ... (20 columns) |

**`run-20260917-041257`** (5 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `cases.csv` | 8 | 1 kB | docket, engine, model, audio_minutes, reference_words, hypothesis_words, words_per_minute, speaking_rate_ok, runtime_seconds, speed_x_realtime, omission_basis, ... (21 columns) |
| `notations.csv` | 39 | 3 kB | docket, engine, kind, text, page, line, audio_seconds, audio_clock, model_was_silent, silence_seconds |
| `omissions.csv` | 1 | 411 B | docket, engine, rank, word_count, gap_seconds, expected_seconds, audio_start, audio_end, audio_start_clock, timing_disagrees, at_start, at_end, ref_start_token, ... (15 columns) |
| `scores.csv` | 24 | 3 kB | docket, engine, model, normalizer, wer, wer_percent, hits, substitutions, deletions, insertions, reference_tokens, hypothesis_tokens, deletion_rate |
| `silence_speech.csv` | 84 | 6 kB | docket, engine, silence_start, silence_seconds, speech_seconds, speech_share, holds_speech, level_dbfs, level_vs_recording_db, start_clock |

**`run-20260918-035220`** (7 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `cases.csv` | 138 | 21 kB | docket, engine, model, audio_minutes, reference_words, hypothesis_words, words_per_minute, speaking_rate_ok, runtime_seconds, speed_x_realtime, omission_basis, ... (27 columns) |
| `notations.csv` | 546 | 45 kB | docket, engine, kind, text, page, line, audio_seconds, audio_clock, model_was_silent, silence_seconds |
| `omissions.csv` | 2 | 780 B | docket, engine, rank, word_count, gap_seconds, expected_seconds, audio_start, audio_end, audio_start_clock, timing_disagrees, at_start, at_end, ref_start_token, ... (15 columns) |
| `scores.csv` | 414 | 44 kB | docket, engine, model, normalizer, wer, wer_percent, hits, substitutions, deletions, insertions, reference_tokens, hypothesis_tokens, deletion_rate |
| `silence_speech.csv` | 1,264 | 90 kB | docket, engine, silence_start, silence_seconds, speech_seconds, speech_share, holds_speech, level_dbfs, level_vs_recording_db, start_clock |
| `silences.csv` | 55 | 4 kB | docket, engine, rank, seconds, audio_start, audio_end, audio_start_clock, at_start, at_end |
| `triangulation.csv` | 470 | 34 kB | docket, engine, start, seconds, speech_seconds, engines_asked, engines_silent, verdict, needs_an_ear, start_clock |

**`run-20260919-052010`** (3 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `cases.csv` | 1 | 461 B | docket, engine, model, audio_minutes, reference_words, hypothesis_words, words_per_minute, speaking_rate_ok, runtime_seconds, speed_x_realtime, omission_basis, ... (21 columns) |
| `scores.csv` | 3 | 537 B | docket, engine, model, normalizer, wer, wer_percent, hits, substitutions, deletions, insertions, reference_tokens, hypothesis_tokens, deletion_rate |
| `silence_speech.csv` | 10 | 835 B | docket, engine, silence_start, silence_seconds, speech_seconds, speech_share, holds_speech, start_clock |

**`run-20260919-052219`** (7 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `cases.csv` | 61 | 11 kB | docket, engine, model, audio_minutes, reference_words, hypothesis_words, words_per_minute, speaking_rate_ok, runtime_seconds, speed_x_realtime, omission_basis, ... (27 columns) |
| `notations.csv` | 257 | 22 kB | docket, engine, kind, text, page, line, audio_seconds, audio_clock, model_was_silent, silence_seconds |
| `omissions.csv` | 91 | 26 kB | docket, engine, rank, word_count, gap_seconds, expected_seconds, audio_start, audio_end, audio_start_clock, timing_disagrees, at_start, at_end, ref_start_token, ... (15 columns) |
| `scores.csv` | 183 | 23 kB | docket, engine, model, normalizer, wer, wer_percent, hits, substitutions, deletions, insertions, reference_tokens, hypothesis_tokens, deletion_rate |
| `silence_speech.csv` | 1,081 | 81 kB | docket, engine, silence_start, silence_seconds, speech_seconds, speech_share, holds_speech, level_dbfs, level_vs_recording_db, start_clock |
| `silences.csv` | 95 | 7 kB | docket, engine, rank, seconds, audio_start, audio_end, audio_start_clock, at_start, at_end |
| `triangulation.csv` | 1,081 | 84 kB | docket, engine, start, seconds, speech_seconds, engines_asked, engines_silent, verdict, needs_an_ear, start_clock |

**`run-20260919-174623`** (4 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `cases.csv` | 1 | 606 B | docket, engine, model, audio_minutes, reference_words, hypothesis_words, words_per_minute, speaking_rate_ok, runtime_seconds, speed_x_realtime, omission_basis, ... (27 columns) |
| `scores.csv` | 3 | 523 B | docket, engine, model, normalizer, wer, wer_percent, hits, substitutions, deletions, insertions, reference_tokens, hypothesis_tokens, deletion_rate |
| `silence_speech.csv` | 15 | 1 kB | docket, engine, silence_start, silence_seconds, speech_seconds, speech_share, holds_speech, start_clock |
| `silences.csv` | 1 | 162 B | docket, engine, rank, seconds, audio_start, audio_end, audio_start_clock, at_start, at_end |

**`run-20260919-175553`** (6 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `cases.csv` | 61 | 10 kB | docket, engine, model, audio_minutes, reference_words, hypothesis_words, words_per_minute, speaking_rate_ok, runtime_seconds, speed_x_realtime, omission_basis, ... (27 columns) |
| `notations.csv` | 258 | 21 kB | docket, engine, kind, text, page, line, audio_seconds, audio_clock, model_was_silent, silence_seconds |
| `scores.csv` | 183 | 22 kB | docket, engine, model, normalizer, wer, wer_percent, hits, substitutions, deletions, insertions, reference_tokens, hypothesis_tokens, deletion_rate |
| `silence_speech.csv` | 1,223 | 88 kB | docket, engine, silence_start, silence_seconds, speech_seconds, speech_share, holds_speech, level_dbfs, level_vs_recording_db, start_clock |
| `silences.csv` | 84 | 6 kB | docket, engine, rank, seconds, audio_start, audio_end, audio_start_clock, at_start, at_end |
| `triangulation.csv` | 1,223 | 92 kB | docket, engine, start, seconds, speech_seconds, engines_asked, engines_silent, verdict, needs_an_ear, start_clock |

**`run-20260921-033436`** (7 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `cases.csv` | 61 | 10 kB | docket, engine, model, audio_minutes, reference_words, hypothesis_words, words_per_minute, speaking_rate_ok, runtime_seconds, speed_x_realtime, omission_basis, ... (27 columns) |
| `notations.csv` | 258 | 20 kB | docket, engine, kind, text, page, line, audio_seconds, audio_clock, model_was_silent, silence_seconds |
| `omissions.csv` | 8 | 2 kB | docket, engine, rank, word_count, gap_seconds, expected_seconds, audio_start, audio_end, audio_start_clock, timing_disagrees, at_start, at_end, ref_start_token, ... (15 columns) |
| `scores.csv` | 183 | 20 kB | docket, engine, model, normalizer, wer, wer_percent, hits, substitutions, deletions, insertions, reference_tokens, hypothesis_tokens, deletion_rate |
| `silence_speech.csv` | 742 | 51 kB | docket, engine, silence_start, silence_seconds, speech_seconds, speech_share, holds_speech, level_dbfs, level_vs_recording_db, start_clock |
| `silences.csv` | 25 | 2 kB | docket, engine, rank, seconds, audio_start, audio_end, audio_start_clock, at_start, at_end |
| `triangulation.csv` | 742 | 51 kB | docket, engine, start, seconds, speech_seconds, engines_asked, engines_silent, verdict, needs_an_ear, start_clock |

**`run-20260921-051927`** (6 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `cases.csv` | 61 | 10 kB | docket, engine, model, audio_minutes, reference_words, hypothesis_words, words_per_minute, speaking_rate_ok, runtime_seconds, speed_x_realtime, omission_basis, ... (27 columns) |
| `notations.csv` | 258 | 21 kB | docket, engine, kind, text, page, line, audio_seconds, audio_clock, model_was_silent, silence_seconds |
| `scores.csv` | 183 | 22 kB | docket, engine, model, normalizer, wer, wer_percent, hits, substitutions, deletions, insertions, reference_tokens, hypothesis_tokens, deletion_rate |
| `silence_speech.csv` | 1,240 | 90 kB | docket, engine, silence_start, silence_seconds, speech_seconds, speech_share, holds_speech, level_dbfs, level_vs_recording_db, start_clock |
| `silences.csv` | 255 | 17 kB | docket, engine, rank, seconds, audio_start, audio_end, audio_start_clock, at_start, at_end |
| `triangulation.csv` | 1,240 | 90 kB | docket, engine, start, seconds, speech_seconds, engines_asked, engines_silent, verdict, needs_an_ear, start_clock |

**`run-20260922-002324`** (7 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `cases.csv` | 61 | 11 kB | docket, engine, model, audio_minutes, reference_words, hypothesis_words, words_per_minute, speaking_rate_ok, runtime_seconds, speed_x_realtime, omission_basis, ... (27 columns) |
| `notations.csv` | 258 | 22 kB | docket, engine, kind, text, page, line, audio_seconds, audio_clock, model_was_silent, silence_seconds |
| `omissions.csv` | 10 | 3 kB | docket, engine, rank, word_count, gap_seconds, expected_seconds, audio_start, audio_end, audio_start_clock, timing_disagrees, at_start, at_end, ref_start_token, ... (15 columns) |
| `scores.csv` | 183 | 23 kB | docket, engine, model, normalizer, wer, wer_percent, hits, substitutions, deletions, insertions, reference_tokens, hypothesis_tokens, deletion_rate |
| `silence_speech.csv` | 1,485 | 112 kB | docket, engine, silence_start, silence_seconds, speech_seconds, speech_share, holds_speech, level_dbfs, level_vs_recording_db, start_clock |
| `silences.csv` | 319 | 22 kB | docket, engine, rank, seconds, audio_start, audio_end, audio_start_clock, at_start, at_end |
| `triangulation.csv` | 1,485 | 113 kB | docket, engine, start, seconds, speech_seconds, engines_asked, engines_silent, verdict, needs_an_ear, start_clock |

**`run-20260922-123112`** (4 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `cases.csv` | 61 | 11 kB | docket, engine, model, audio_minutes, reference_words, hypothesis_words, words_per_minute, speaking_rate_ok, runtime_seconds, speed_x_realtime, omission_basis, ... (27 columns) |
| `omissions.csv` | 571 | 170 kB | docket, engine, rank, word_count, gap_seconds, expected_seconds, audio_start, audio_end, audio_start_clock, timing_disagrees, at_start, at_end, ref_start_token, ... (15 columns) |
| `scores.csv` | 183 | 23 kB | docket, engine, model, normalizer, wer, wer_percent, hits, substitutions, deletions, insertions, reference_tokens, hypothesis_tokens, deletion_rate |
| `silences.csv` | 272 | 19 kB | docket, engine, rank, seconds, audio_start, audio_end, audio_start_clock, at_start, at_end |

**`run-20260923-011250`** (7 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `cases.csv` | 61 | 11 kB | docket, engine, model, audio_minutes, reference_words, hypothesis_words, words_per_minute, speaking_rate_ok, runtime_seconds, speed_x_realtime, omission_basis, ... (27 columns) |
| `notations.csv` | 258 | 22 kB | docket, engine, kind, text, page, line, audio_seconds, audio_clock, model_was_silent, silence_seconds |
| `omissions.csv` | 52 | 17 kB | docket, engine, rank, word_count, gap_seconds, expected_seconds, audio_start, audio_end, audio_start_clock, timing_disagrees, at_start, at_end, ref_start_token, ... (15 columns) |
| `scores.csv` | 183 | 23 kB | docket, engine, model, normalizer, wer, wer_percent, hits, substitutions, deletions, insertions, reference_tokens, hypothesis_tokens, deletion_rate |
| `silence_speech.csv` | 888 | 68 kB | docket, engine, silence_start, silence_seconds, speech_seconds, speech_share, holds_speech, level_dbfs, level_vs_recording_db, start_clock |
| `silences.csv` | 57 | 4 kB | docket, engine, rank, seconds, audio_start, audio_end, audio_start_clock, at_start, at_end |
| `triangulation.csv` | 888 | 69 kB | docket, engine, start, seconds, speech_seconds, engines_asked, engines_silent, verdict, needs_an_ear, start_clock |

**`run-20260924-064733`** (7 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `cases.csv` | 61 | 11 kB | docket, engine, model, audio_minutes, reference_words, hypothesis_words, words_per_minute, speaking_rate_ok, runtime_seconds, speed_x_realtime, omission_basis, ... (27 columns) |
| `notations.csv` | 258 | 22 kB | docket, engine, kind, text, page, line, audio_seconds, audio_clock, model_was_silent, silence_seconds |
| `omissions.csv` | 124 | 37 kB | docket, engine, rank, word_count, gap_seconds, expected_seconds, audio_start, audio_end, audio_start_clock, timing_disagrees, at_start, at_end, ref_start_token, ... (15 columns) |
| `scores.csv` | 183 | 23 kB | docket, engine, model, normalizer, wer, wer_percent, hits, substitutions, deletions, insertions, reference_tokens, hypothesis_tokens, deletion_rate |
| `silence_speech.csv` | 1,188 | 89 kB | docket, engine, silence_start, silence_seconds, speech_seconds, speech_share, holds_speech, level_dbfs, level_vs_recording_db, start_clock |
| `silences.csv` | 131 | 9 kB | docket, engine, rank, seconds, audio_start, audio_end, audio_start_clock, at_start, at_end |
| `triangulation.csv` | 1,188 | 92 kB | docket, engine, start, seconds, speech_seconds, engines_asked, engines_silent, verdict, needs_an_ear, start_clock |

**`run-20260924-164308`** (7 CSV files)

| File | Data rows | Size | Columns |
|---|---|---|---|
| `cases.csv` | 61 | 11 kB | docket, engine, model, audio_minutes, reference_words, hypothesis_words, words_per_minute, speaking_rate_ok, runtime_seconds, speed_x_realtime, omission_basis, ... (27 columns) |
| `notations.csv` | 252 | 23 kB | docket, engine, kind, text, page, line, audio_seconds, audio_clock, model_was_silent, silence_seconds |
| `omissions.csv` | 5 | 2 kB | docket, engine, rank, word_count, gap_seconds, expected_seconds, audio_start, audio_end, audio_start_clock, timing_disagrees, at_start, at_end, ref_start_token, ... (15 columns) |
| `scores.csv` | 183 | 25 kB | docket, engine, model, normalizer, wer, wer_percent, hits, substitutions, deletions, insertions, reference_tokens, hypothesis_tokens, deletion_rate |
| `silence_speech.csv` | 984 | 79 kB | docket, engine, silence_start, silence_seconds, speech_seconds, speech_share, holds_speech, level_dbfs, level_vs_recording_db, start_clock |
| `silences.csv` | 20 | 2 kB | docket, engine, rank, seconds, audio_start, audio_end, audio_start_clock, at_start, at_end |
| `triangulation.csv` | 984 | 83 kB | docket, engine, start, seconds, speech_seconds, engines_asked, engines_silent, verdict, needs_an_ear, start_clock |

**Per-case review folders (one file per case, not CSV tables):** `judge/ab-review/` 1 files; `judge/ab-review/answers/` 40 files; `judge/ab-review/verdicts/` 40 files; `judge/claude-review/` 40 files; `judge/claude-review-v2/` 400 files.

**Added 13 December 2026: files the lists above had left out** (23 CSV files; most are from 10 to 12 December)

| File | Data rows | Columns |
|---|---|---|
| `human-value/answers-shared-noah.csv` | NOT OPENED (rule) | a person's own answers |
| `human-value/runs-confirm.csv.gz` | 234,286 | corpus, part, recording, side, pos, ref_len, hyp_len, length, kind, record_words, ... (19 columns) |
| `human-value/runs-explore.csv.gz` | 229,317 | as `runs-confirm.csv.gz` |
| `judge/answers-claude-sonnet-5-5-sentences-v2.csv` | 12,885 | as the other answer files (15 columns); the second severity draw |
| `judge/qwen-reask-11dec.csv` | 41 | case |
| `judge/sentences-v2.csv` | 12,885 | case, corpus, part, recording, engine, kind, subkind, start, end, ... (21 columns) |
| `severity/engine-pairs-v2.csv` | 24 | corpus, engine_a, engine_b, serious_a, serious_b, difference, lo, hi, range_excludes_zero |
| `severity/judged-per-hour-v2.csv` | 10 | sample, corpus, sentences, and per-hour figures with ranges for severity 3 or 4 and for the site's rule (9 columns) |
| `severity/judged-profile-v2.csv` | 42 | sample, judge, corpus, engine, sentences, recordings, serious_sentences_judged, share_0, share_0_lo, ... (34 columns) |
| `severity/noah-100.csv`, `severity/noah-100-phone.csv` | NOT OPENED (rule) | a person's own ratings |
| `severity/sample-counts-v2.csv` | 128 | corpus, engine, half, group, pool, drawn_first, drawn_now, stale, drawn, ... (10 columns) |
| `severity/sample-weights-v2.csv` | 16,100 | case, corpus, part, recording, engine, sentence, half, source, group, ... (14 columns) |
| `severity-profile-all/coefficients.csv` | 24 | factor, plain, level_0, level_1, level_2, level_3, level_4, serious_minus_rest |
| `severity-profile-all/confusion.csv` | 25 | sonnet_level, model_most_likely_level, sentences, share_of_error_sentences_weighted |
| `severity-profile-all/counts.csv` | 15 | what, count |
| `severity-profile-all/folds.csv` | 5 | fold, recordings, sentences, sonnet_serious_count, log_loss, accuracy_same_level, auc_serious, ... (13 columns) |
| `severity-profile-all/profile.csv` | 25 | corpus, level, sentences, sonnet, model_mean_chance, model_most_likely_level |
| `severity-profile-all/serious-bins.csv` | 8 | model_chance_from, model_chance_to, sentences, sonnet_serious_count, ... (7 columns) |
| `severity-profile-all/summary.csv` | 105 | which, scored, figure, value, low, high |
| `whose-error/tally-by-reference-maker.csv` | 17 | reference_made_by, data_sets, stratum, drawn, answered, both_right, disagreements, reference_wrong, reference_right, ... (11 columns) |

Two row counts in the `judge` list above were also brought up to date on 13 December (the Qwen judge's two full-v1 answer files).

## Appendix B. Where to look next

- Every script, by purpose: `tools/README.md`. Every results folder: `findings/README.md`. Every notebook:
  `notebooks/README.md` (start with `findings.ipynb` and `error-severity.ipynb`). The map: `README.md`.
- Every test's plan and result, in order: `hypothesis-tests.md`; formulas: `hypothesis-math.md`.
- Why numbers changed during the semester: `implementation-lessons.md`; dated history:
  `WHERE-I-LEFT-OFF.md` and its archive.
- Website decisions with the author's reasons: `site-decisions.md`.
- The two overnight jobs of 10 to 11 December: `final-paper/overnight-audit.md` (the audit of the paper's
  figures; its corrections to this record are listed in `findings/overnight-audit/record-corrections.md`) and
  `final-paper/overnight-2.md` (parts A to F). Tables: `findings/overnight-audit/` and `findings/overnight-2/`.
  The follow-up checks: `findings/followup-11dec/README.md`. The two scoring rules side by side:
  `notebooks/overnight2-normalizers.ipynb`.
- Added 13 December: the audio conditions, `findings/audio-conditions/` (with `heldout/` for hypothesis 15) and
  `notebooks/audio-conditions.ipynb`; hypothesis 16, `findings/combine-audio/` and `tools/combine_audio.py`; the retrained severity
  profile, `findings/severity-profile-all/`; the listening sample split by who made the reference,
  `findings/whose-error/tally-by-reference-maker.csv`; the 12 December fixes and the timeline, `final-paper/fixes-12-12.md` and
  `final-paper/timeline.md`; what the data page offers, `tools/data_tables.csv` and `tools/seconds_release.json`.
