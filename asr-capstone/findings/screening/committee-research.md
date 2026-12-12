# Picking interesting errors: what the research says

Research notes, 15 November 2026, by Claude Code from web searches and the papers themselves.
Claims checked only against an abstract or a second-hand summary are marked.

## What to do

1. **Build the pool as two strata (layers) with known odds.** Layer A is the top of the
   interestingness ranking: every clip in it is taken (probability 1). Layer B is everything
   else: draw from it at random at a fixed, recorded rate. Because each clip's chance of being
   picked is known, any rate can be weighted back to the whole data set (Horvitz & Thompson
   1952). This is plain stratified sampling with a "take-all" layer.
2. **Random slice: at least 150 clips, about 50 per data set, and never fewer than 1 in 5
   rated clips.** With 50 clips and an agreement rate near 80%, the 95% margin is about ±11
   points; with 150 pooled, about ±6. The random clips must **skip the expert's filter**: he
   may label them, but they go to raters whatever he says. Drop pipeline bugs from both
   layers by one written rule.
3. **Combine features by rank, not raw score.** Turn each feature (engine disagreement, engines
   agreeing against the reference, scorer disagreement, stakes) into a percentile. Then fill the
   top of the list by **quota per reason**, say a quarter each, rather than adding scores, so
   no feature takes over. Cap clips per recording and per engine. Merge errors covering the
   same stretch of reference into one item.
4. **Raters: 3 per clip at minimum, 5 for the random slice.** Add about 1 gold item (known
   answer) in 10. Hide the engine name. Hide the LLM verdicts. Shuffle the order for each rater.
5. **Agreement: Krippendorff's alpha** (nominal for yes/no, ordinal for a severity scale),
   with a bootstrap interval. Read α ≥ 0.80 as reliable and 0.667–0.80 as tentative. Below
   0.667, report the number but do not lean on it. Expect lower than you would like: in
   language-generation studies, 0.3–0.5 is common.
6. **Learning the expert's taste:** after about 100 screened clips, fit a small, penalised
   logistic regression on his yes/no, using the ranking features. Use it to reweight Layer A.
   Keep exploring: about 1 in 5 clips sent to him should come from below the cutoff, picked at
   random with a known probability.
7. **Report two numbers, labelled:** LLM–human agreement on the random slice (the honest,
   population figure) and on the top-ranked clips (the hard cases). Never pool them without
   weights.

## 1. Disagreement-based selection (query by committee)

Query by committee (QBC) trains several models (a "committee") and asks for labels where they
disagree most (Seung, Opper & Sompolinsky 1992). Settles' survey (2009, §3.2) gives the two
standard measures: *vote entropy*, the entropy of the committee's votes (Dagan & Engelson
1995), and *KL-to-mean*, the average divergence of each member's probabilities from the
committee average (McCallum & Nigam 1998). Here the committee is the five engines (vote entropy
over which wording each produced) or the four scorers.

Known failure modes:

- **Outliers.** Settles (§3.6) says uncertainty sampling and QBC are "prone to querying
  outliers". Here, outliers will often be pipeline bugs: misalignment, timing drift,
  normalisation.
- **Fix: density weighting.** Multiply informativeness by how typical the item is ("information
  density": Settles & Craven 2008; McCallum & Nigam 1998).
- **Sampling bias.** Actively chosen data "are a biased distribution, not drawn i.i.d."
  (Settles §6). Dasgupta & Hsu (2008) make sampling bias the central problem.
- **Fix: randomise and reweight.** Make the choice a weighted random draw instead of a hard
  cutoff (Dagan & Engelson 1995), and correct with importance weights (Beygelzimer, Dasgupta &
  Langford 2009). Mixing in plain random picks is the cheap version of this.
- **Redundancy.** Top items tend to repeat one cause; quotas and dedup fix this.

## 2. Honest estimates from a non-random sample

- **Inverse-probability weighting.** Weight each labelled item by 1/(its chance of being picked)
  and the estimate is unbiased (Horvitz & Thompson 1952). This needs the chance to be above
  zero for every item, which is why Layer B is sampled rather than dropped.
- **Stratified evaluation** with uneven sampling rates can cut labelling effort by about 20% at
  the same precision (Bennett & Carvalho 2010; abstract only).
- **Active testing** (Kossen et al. 2021) picks test items with an acquisition score and removes
  the resulting bias with a weighted estimator. It builds on Farquhar, Gal & Rainforth (2021),
  who show the unweighted estimate is biased and give unbiased "PURE"/"LURE" versions.
- **Prediction-powered inference** (PPI; Angelopoulos et al. 2023) combines a small human-labelled
  random set with machine labels on everything. The human set corrects the machine's bias, and
  the interval shrinks as the machine gets better. *Active statistical inference* (Zrnic &
  Candès 2024) extends PPI to non-uniform picking.

For a student project, weighting plus stratification is enough. PPI is an optional extra: LLM
judges on all errors plus human labels on the random slice give a corrected rate of meaning
change. I found no published rule for the slice size; the numbers above use the ordinary margin
of error for a proportion, 1.96·√(p(1−p)/n).

## 3. Engine disagreement as a signal

ROVER (Fiscus 1997) aligns several engines' outputs and votes word by word. Where the votes
split is, by construction, where the engines are unsure. Lightly supervised training (Lamel,
Gauvain & Adda 2002) throws away audio where recogniser output and approximate transcripts
disagree too much. That is disagreement used as a data filter (method from a later review;
full text not checked). Wang et al. (2019) detect errors in human transcripts by comparing them
with ASR output, and warn that the recogniser itself is fallible.

The closest match to this project is a 2026 preprint (Lebryk et al.). A panel of four ASR
models flagged a reference edit only when **all four** agreed against it. On VoxPopuli, 93% of
the flags matched an independent human-corrected version. Not peer reviewed.

**Caution for CORAAL:** unanimous agreement can also be a *shared bias*. Engines all lean toward
Standard English, and their error rates are far higher on African American speakers (Koenecke et
al. 2020). On CORAAL, "every engine disagrees with the reference" may mean every engine
normalised the dialect away. Let the expert decide those, and report them separately.

## 4. Human rating design

- **Raters per item.** Snow et al. (2008): "on average it requires only 4 non-expert annotations
  per example to achieve the equivalent ITA as an expert annotator" (affect-rating tasks).
  Repeated labelling helps most on noisy items (Sheng, Provost & Ipeirotis 2008).
- **Quality control.** Graham et al. (2013) built quality checks for crowd ratings that need no
  expert agreement, and they raised agreement. But van der Lee et al. (2019) warn that removing
  people who fail attention checks "may be a biased subsample". Use gold items to *weight* or
  *flag* raters, not to silently delete them.
- **Order effects.** "In most cases, randomising the order of examples should be sufficient"
  (van der Lee et al. 2019).
- **Blinding** to engine and LLM verdict guards against anchoring; I found no ASR study
  measuring it.
- **Agreement thresholds.** Krippendorff (2004, p. 241): "it is customary to require α ≥ .800.
  Where tentative conclusions are still acceptable, α ≥ .667 is the lowest conceivable limit"
  (checked via a secondary quote, not the book). Alpha handles any number of raters and
  missing ratings, which suits volunteers (Hayes & Krippendorff 2007). Van der Lee et al. found
  reported agreement in generation studies "ranged from 0.3 to 0.5".
- **LLM judges.** Across 20 tasks, LLM–human agreement varied widely with the property and the
  raters' expertise, and the authors say to validate against humans before relying on an LLM
  judge (Bavaresco et al. 2025). That is the job of the random slice.

## 5. Learning the expert's taste

- **Precedents.** Active Anomaly Discovery (Das et al. 2016) shows an analyst its top item,
  takes an "anomaly / not" label and reweights the detector toward the analyst's idea of
  interesting: very close to this plan. In legal e-discovery, retraining on each lawyer's label
  ("continuous active learning") beat uncertainty sampling (Cormack & Grossman 2014).
- **Pitfall 1: feedback loops.** A ranker trained on what it chose to show narrows over time.
  Chaney et al. (2018) find this "homogenizes user behavior without increasing utility" and
  biases held-out evaluation.
- **Pitfall 2: you only see what you show.** Joachims et al. (2017) correct biased feedback with
  propensity (inverse-probability) weights; the same 1/π weights work on the expert's labels
  if exploration clips are drawn at known rates.
- **Fix: exploration.** Spend a fixed share of the screening budget off-policy (outside the
  ranking), as bandit methods do (Li et al. 2010).
- **Pitfall 3: too few labels.** With ~100 labels, keep the model to the four or five ranking
  features and use L2 regularisation (a penalty on large weights).

## 6. Human judgements of ASR error severity

Word error rate counts every error the same; people do not. Human Perceived Accuracy matched
human ratings at r = 0.91, against 0.65 for WER, on voicemail (Mishra, Ljolje & Gilbert 2011).
A word-importance caption metric tracked deaf and hard-of-hearing users' preferences when WER
was identical (Kafle & Huenerfauth 2017).

SemDist is 1 − cosine similarity between sentence embeddings of the reference and the engine
output (Kim et al. 2021), the same idea as the project's EmbeddingGemma distance. It tracks user
ratings better than WER (Kim et al. 2022; abstract only).

Koenecke et al. (2024) hand-coded Whisper's hallucinations: invented text. They found 38% of
them carried explicit harms, such as violence or false authority. That is a ready-made
severity scheme for "invented words".

## References

- Angelopoulos, Bates, Fannjiang, Jordan, Zrnic (2023). Prediction-powered inference. *Science*. https://arxiv.org/abs/2301.09633
- Bavaresco et al. (2025). LLMs instead of human judges? *ACL* (short). https://aclanthology.org/2025.acl-short.20
- Bennett & Carvalho (2010). Online stratified sampling. *CIKM*. https://doi.org/10.1145/1871437.1871677
- Beygelzimer, Dasgupta, Langford (2009). Importance weighted active learning. *ICML*. https://arxiv.org/abs/0812.4952
- Chaney, Stewart, Engelhardt (2018). Algorithmic confounding in recommendation systems. *RecSys*. https://arxiv.org/abs/1710.11214
- Cormack & Grossman (2014). Machine-learning protocols for technology-assisted review. *SIGIR*. https://cormack.uwaterloo.ca/calstudy/
- Das, Wong, Dietterich, Fern, Emmott (2016). Incorporating expert feedback into active anomaly discovery. *ICDM*. https://web.engr.oregonstate.edu/~afern/papers/icdm16-das.pdf
- Dasgupta & Hsu (2008). Hierarchical sampling for active learning. *ICML*. https://www.cs.columbia.edu/~djhsu/papers/hier.pdf
- Farquhar, Gal, Rainforth (2021). On statistical bias in active learning. *ICLR*. https://arxiv.org/abs/2101.11665
- Fiscus (1997). ROVER. *IEEE ASRU*. https://doi.org/10.1109/ASRU.1997.659110
- Graham, Baldwin, Moffat, Zobel (2013). Continuous measurement scales in human evaluation of MT. *LAW*. https://aclanthology.org/W13-2305/
- Hayes & Krippendorff (2007). Answering the call for a standard reliability measure. *Communication Methods and Measures*. https://www.asc.upenn.edu/sites/default/files/2021-03/Answering%20the%20Call%20for%20a%20Standard%20Reliability%20Measure%20for%20Coding%20Data.pdf
- Horvitz & Thompson (1952). Sampling without replacement from a finite universe. *JASA*. https://doi.org/10.1080/01621459.1952.10483446
- Joachims, Swaminathan, Schnabel (2017). Unbiased learning-to-rank with biased feedback. *WSDM*. https://arxiv.org/abs/1608.04468
- Kafle & Huenerfauth (2017). Usability of automatically generated captions. *ASSETS*. https://arxiv.org/abs/1712.02033
- Kim et al. (2021). Semantic Distance. *Interspeech*. https://arxiv.org/abs/2104.02138
- Kim et al. (2022). User perception of ASR quality with SemDist. *Interspeech*. https://www.isca-archive.org/interspeech_2022/kim22p_interspeech.html
- Koenecke et al. (2020). Racial disparities in automated speech recognition. *PNAS* 117(14). (cited from memory; not re-checked)
- Koenecke, Choi, Mei, Schellmann, Sloane (2024). Careless Whisper. *FAccT*. https://arxiv.org/abs/2402.08021
- Kossen, Farquhar, Gal, Rainforth (2021). Active testing. *ICML*. https://proceedings.mlr.press/v139/kossen21a.html
- Krippendorff (2004). *Content Analysis*, 2nd ed., Sage. (thresholds via secondary quote)
- Lamel, Gauvain, Adda (2002). Lightly supervised and unsupervised acoustic model training. *Computer Speech & Language* 16(1). https://doi.org/10.1006/csla.2001.0186
- Lebryk et al. (2026). Towards quantifying benchmark optimization in ASR models. arXiv preprint. https://arxiv.org/abs/2608.19936
- Li, Chu, Langford, Schapire (2010). Contextual-bandit news recommendation. *WWW*. https://arxiv.org/abs/1003.0146
- Mishra, Ljolje, Gilbert (2011). Predicting human perceived accuracy of ASR systems. *Interspeech*. https://www.isca-archive.org/interspeech_2011/mishra11_interspeech.html
- Settles (2009). Active learning literature survey. UW–Madison CS TR 1648. https://burrsettles.com/pub/settles.activelearning.pdf
- Settles & Craven (2008). Active learning strategies for sequence labeling. *EMNLP*. https://aclanthology.org/D08-1112/
- Seung, Opper, Sompolinsky (1992). Query by committee. *COLT*. https://doi.org/10.1145/130385.130417
- Sheng, Provost, Ipeirotis (2008). Get another label? *KDD*. https://archive.nyu.edu/handle/2451/25882
- Snow, O'Connor, Jurafsky, Ng (2008). Cheap and fast, but is it good? *EMNLP*. https://aclanthology.org/D08-1027/
- van der Lee, Gatt, van Miltenburg, Wubben, Krahmer (2019). Best practices for human evaluation of generated text. *INLG*. https://aclanthology.org/W19-8643/ (journal version: *CSL* 67, 2021)
- Wang, Yang, Li, Sadhu, Hermansky (2019). Automatic detection of errors in manual transcription. arXiv. https://arxiv.org/abs/1904.04294
- Zrnic & Candès (2024). Active statistical inference. *ICML*. https://arxiv.org/abs/2403.03208

Cited inside Settles (2009) but not opened: Dagan & Engelson (1995), McCallum & Nigam (1998).
