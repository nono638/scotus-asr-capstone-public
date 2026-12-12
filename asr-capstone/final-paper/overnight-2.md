# The second overnight job: six parts (10 to 11 December 2026)

Asked for by Noah on the night of 10 to 11 December 2026: six parts, A to F. Subagents did all of them;
Claude (the lead session) read their reports and wrote this file. Nothing that already existed was
edited: not the paper, the site, the existing results, the technical records or last night's audit. No
paid call and no network request was made.

Line numbers are for `final-paper/paper.md` (Noah's copy) as it stood that night.

> **Note, 11 December 2026.** Part A was run again after a timing fault in the speech labels was
> repaired, and its answer holds. The part A figures in this file are now the second run's. The first
> run's three headline ratios were 1.66, 2.00 and 1.73 (now 1.67, 1.97 and 1.69). See
> `findings/overnight-2/README.md`, "Part A run again"; the first run's files are in git at ed96445.

> **Note on part F, 11 December 2026.** Noah downloaded the answers and the script was run. Two raters,
> 51 and 11 answers, with 9 clips in common: too few for an agreement figure. Which account is Noah's is not
> certain. See `findings/overnight-2/README.md`, "Part F run on 11 December 2026".

## The short version

### What holds

- **A. The gap between data sets holds after controlling for measured audio quality.** Raw, the four
  engines together make 2.7 (CORAAL), 2.2 (Earnings-22) and 2.5 (EdAcc) times the Supreme Court's errors
  per reference word. With the quality measures and turn-taking held equal the ratios are 1.7 (1.57 to
  1.78), 2.0 (1.81 to 2.15) and 1.7 (1.57 to 1.82). No range comes near 1, and it holds for each engine
  alone (lowest: Parakeet on CORAAL, 1.42). On seconds that are good by every measure, with one speaker,
  the error rate is 3.1% on the Supreme Court against 8.2%, 7.9% and 6.8%. This was looked at after the
  results were known, and the quality measures are programs' estimates.
- **A. The Supreme Court is not the cleanest data set by signal-to-noise ratio (SNR).** Earnings-22 and
  EdAcc have 68% and 66% of their words at the 30 dB cap; the Supreme Court has 36%.
- **C. The best engine in each column of the paper's Table 2 stays the best** when one scoring rule at a
  time is switched off and everything is scored again (contractions left as written; fillers such as
  "uh" kept; the project's "hm" rule off). That is Qwen3 on the Supreme Court and EdAcc, and Nemotron on
  CORAAL and Earnings-22 once its row is updated.
- **C. "About 4% on the Supreme Court and about 11 to 12% on the other three" (line 341) holds.** So does
  Qwen3's "95% accuracy on 78% of arguments" under the benchmark rule (77.5%).
- **D. The best engine on each data set is the same under a rule built from the court reporters' grading
  guide** (the NCRA's "What is an Error?") as under the benchmark rule.
- **E. Noah calls far more error sentences serious than either judge does**: 24 of his 96 (25%), against
  Sonnet's 7 and Qwen's 9 on the same 96. The gap survives weighting and a paired exact test (19
  sentences serious to Noah only, 2 to Sonnet only, p = 0.0002).
- **F. The paper makes no claim from other raters' answers today.** Nothing should be added until part F
  is run.

### What changes

1. **A. The gap is not the same size everywhere.** It is largest in the best audio (2.5 to 3.4 times at
   the 30 dB cap) and it is gone below about 15 dB of SNR, where the Supreme Court is as bad as the
   others. Those seconds hold only 2.5% of the Supreme Court's words. So "the gap holds" is true of
   ordinary audio, not of the worst audio.
2. **A. The size depends on the method.** About 1.7 to 2.0 from the main model; 1.5 to 2.6 across every
   method tried. Every version is well above 1.
3. **C. On the Supreme Court, Parakeet is ahead of Whisper (5.47 against 5.52) only because contractions
   are expanded.** Parakeet spells contractions out: the record has "it's", "that's" and the like 41,448
   times and Parakeet wrote them 29,312 times. With contractions left as written, Parakeet is 6.79 and
   last; Whisper is 5.62. If a sentence ever says "Whisper is last on the Court", say "level with
   Parakeet".
4. **C. On Earnings-22, Qwen3 is second (10.78, ahead of Parakeet's 11.42) only because fillers are
   dropped.** With fillers kept it is 14.13 against 12.82.
5. **C. Two corrections to last night's audit, item 8** (`final-paper/overnight-audit.md`, which is not
   edited; see the list under "What Noah needs to do or decide").
6. **C. The paper's description of the benchmark rule (lines 256 to 258) is too narrow.** The rule does
   more than fix "differences nobody can hear". It also treats "gonna" as "going to", "'cause" as
   "because" and "it's" as "it is", which can be heard. On CORAAL that hides 0.25 points of difference
   for Nemotron and 0.42 to 0.58 for the other three. Suggested addition: "It also treats a contraction
   and its full form, and "gonna" and "going to", as the same words, so it cannot see an engine tidying
   those."
7. **C. Small faults in the project's own scoring rules**, none of which changes an order. The largest:
   on Earnings-22 a reference word that ends in the ellipsis character ("uh…") leaves a scored token
   ".." that no engine can match (2,273 of them, 0.23 points on every engine). The others are in the
   part C section below. None was fixed, because fixing one changes published figures.
8. **D. Every engine is 0.6 to 2.0 points worse under the NCRA rule.** On the Supreme Court the order
   behind Qwen3 changes: Whisper goes from last to second (5.52 to 6.14) and Parakeet from third to last
   (5.47 to 7.52), because Parakeet spells out contractions and the NCRA rule counts that. Qwen3's "95%
   on 78% of arguments" becomes 50.4% under the NCRA rule.
9. **E. Noah's serious share now has a weighted figure: 14.8% (95% range 6.6% to 24.9%).** On the same
   96 sentences with the same weights Sonnet's is 1.5% (0.4% to 3.2%) and Qwen's 1.8% (0.6% to 3.5%).
   "Not weighted back" in `findings/severity/README.md` can now be followed by this figure. It was worked
   out afterwards; the plan did not include it. It is one rater, who is the study's author.
10. **B. The site's "interest" score does not cover all the audio.** It covers 1,335 spots that the
    searches and the judge had already put forward. So a random set of cards could not be drawn by
    interest. The 300 random cards are drawn by the severity model's score instead.

### What to cut (or not write)

- **A. Do not write that audio quality "explains" any share of the gap**, or that it causes or does not
  cause the gap. The fall from 2.7 to about 1.7 is what a model with these terms gives, not a measured
  share. The most the paper may say is that the gap "holds after controlling for measured audio quality".
- **A. Do not write "with audio held equal" without "measured".** Recording bandwidth for Earnings-22 and
  speech level for CORAAL could not be held equal at all. Do not use the "poor quality" label.
- **B. Do not call the random cards a sample by interest.** The bands are by the severity model's score
  (its chance that an error is serious), not an interest score. Five equal bands are close to a plain
  random sample, so they barely add serious errors.
- **C. Nothing in the paper needs cutting because of part C.** No figure in the paper changes.
- **D. Do not call the NCRA figures "what an NCRA grader would give".** The rule is the project's reading
  of the guide. It compares words only, and it counts a hyphen difference as two errors where the guide
  counts one, so its figures are too high by up to about half of the hyphen part.
- **E. Do not quote a ratio** ("ten times Sonnet's"): it rests on 24 and 7 sentences. Do not quote a
  weighted share for one data set: each rests on 22 to 25 sentences and 4 to 9 serious ones. Give the
  range every time; it is 18 points wide. Do not call it "the human standard": it is one reporter's.
- **F. Write nothing from other raters' answers yet.** When there are figures, carry this caution: the
  rating queue was not random, so agreement on those clips is not agreement on errors in general.

### What Noah needs to do or decide

1. **Part F was not done.** The site's ratings exist only in the online database, and no download of
   them is on the laptop. The script is written and tested on made-up data only. Two steps:
   - Sign in to the site's admin page and press the download for all answers. It saves
     `answers-all-<date>.csv`. Keep that file out of git: it has one row per person per clip.
   - From `asr-capstone`, run
     `..\.venv\Scripts\python.exe tools\overnight2_raters.py site <path to the csv> --noah-uid <his id>`.
     Noah's id is the `uid` on his own rows in that file (the first part of their `evaluation_id`). Add
     `--robot-uid <id>` for any test account. The script never writes an id. It writes
     `F-rater-counts.csv`, `F-agreement.csv` and `F-crosstab.csv`, all totals. Read its first real
     output with care.
2. **The random cards page is local only.** Open `findings/overnight-2/random-cards/index.html` in a
   browser (it reads the 300 clips from `D:` by file path), or run
   `..\.venv\Scripts\python.exe tools\overnight2_random_cards.py serve` from `asr-capstone` and open
   `http://127.0.0.1:8811/`. Nobody has listened to a clip. The page has no rating questions. Its data
   file `cards-data.js` (2.3 MB) is kept out of git; `overnight2_random_cards.py build` remakes it.
3. **The decisions about the random cards** (the report lists seven):
   - Publish or not. A random set breaks the site's card rules on purpose (the 11 Nov, 14 Nov and 20 Nov
     decisions), so if it goes public it needs its own page, its own wording and an entry in
     `site-decisions.md`.
   - Rate the whole sentence (one named engine, one severity question) or turn each into a blind spot
     like the rating page's.
   - Where ratings are stored: a new pool name in the same collection, or a new collection (which needs
     new database rules). Either way the stored row needs the card id, so the weight can be joined.
   - Who rates. If only Noah, the local page is enough. If outsiders, the CUNY HRPP review noted on
     23 Nov still stands.
   - Licences. The local page has no credits block and shows three data sets on one page. Before
     publishing it needs the credits, and probably one page per data set (CORAAL is non-commercial and
     should not be merged with EdAcc material). CORAAL's bleeped names will appear; the page should say
     what a bleep is.
   - The bands: keep five equal bands, or switch to unequal ones that hold more serious errors (a
     one-line change and a re-run).
   - Whether bands by interest are wanted at all. That would need a new card model fitted on inputs that
     exist for every sentence.
4. **Twelve short Earnings-22 text excerpts are in `findings/overnight-2/D-real-pairs.csv` and in the
   notebook** (`notebooks/overnight2-normalizers.ipynb`). The project keeps Earnings-22 audio off the
   public site. Decide whether short text excerpts need the same care before the notebook or that table
   goes anywhere public.
5. **Corrections part C makes to last night's audit, item 8.** These correct
   `final-paper/overnight-audit.md` and its report 8
   (`findings/overnight-audit/parts/08-verbatim-accents.md`). Neither file was edited, so read them with
   these in hand:
   - **Wrong:** "Nemotron's CORAAL lead exists only under the 'hm' rule", "up to 1.12 points higher
     (about 13.3, third)". **Right:** with the "hm" rule off and everything scored again, Nemotron is
     12.76 on CORAAL and still first (Qwen3 12.85, Parakeet 13.15, Whisper 16.42). The rule is worth 0.60
     points to it, not 1.12. Its lead is 0.59 points with the rule and 0.08 without. The 1.12 was an
     upper bound. Do **not** add last night's suggested table note "Nemotron leads on CORAAL only
     because ...". Part C's suggested note: "Nemotron's lead on CORAAL is 0.6 points with every spelling
     of "hm" treated as a filler and 0.1 without."
   - **Still right:** on EdAcc, Nemotron without the rule is 13.29 (+0.56), last of the four by 0.04.
   - **Wrong:** "dropping fillers spares Parakeet and Nemotron about 2 points on the Court". **Right:**
     0.91 and 0.87 points. The rest of that gap was contractions and numbers. **New:** on Earnings-22
     the same rule favours Qwen3 and Whisper by 3.2 to 3.4 points, because the reference keeps fillers
     and those two engines leave them out.
   - The site's sentence is too strong in the same way (`tools/findings_page.py` line 187: "it leads only because we
     count every spelling of "hm" as a filler"). Part C suggests "almost all of its lead comes from
     counting ...". Not edited; this is a site decision.
6. **Decide whether to fix the scoring faults part C found** (the list is in the part C section). Each
   fix changes published figures by the small amounts shown, so each needs
   `python asr-capstone/tools/rebuild.py` and a line in the record.
7. **Decide whether any of this goes into the paper.** Suggested sentences are in the sections below and
   in the reports. Nothing here requires a change to a figure in the paper.

## Each part: the question, what was counted, and what backs it

"Error rate" below is the word error rate: substituted, dropped and added words over the reference's
words, added up over a whole data set (pooled), not a mean of recordings. The "benchmark rule" is the
scoring rule the paper uses: OpenAI's English normalizer (a program that evens out spelling, numbers and
contractions before words are compared) with the project's own rules around it.

### A. Does the gap between data sets hold once measured audio quality is held equal?

Yes, for ordinary audio. Found after looking; nothing was predicted first.

| Figure | Numerator | Denominator | Code and table |
|---|---|---|---|
| Raw error rates 4.99% (Supreme Court), 13.57% (CORAAL, 2.72 times), 11.23% (Earnings-22, 2.25), 12.35% (EdAcc, 2.47) | Word errors of the four engines added together: 653,618; 887,718; 440,965; 150,636 | Reference tokens, each counted four times: 13,088,567; 6,544,065; 3,927,746; 1,219,944. All 730 recordings, every second | `tools/overnight2_dataset_gap.py`, `A-regression.csv` (raw rows). Matches the published figures to 0.01 |
| With quality held equal: 1.54 (1.44 to 1.66), 1.78 (1.63 to 1.95), 1.71 (1.58 to 1.84) | The same errors, in a Poisson regression (a model for counts) with a term per data set, per engine and per band of SNR, reverberation (C50), DNSMOS, STOI, SI-SDR, PESQ, narrowband and "reverberant speaker" | The same tokens; ranges clustered by recording (730) | `A-regression.csv` |
| With quality and turn-taking held equal: 1.67 (1.57 to 1.78), 1.97 (1.81 to 2.15), 1.69 (1.57 to 1.82) | As above, plus overlap and speaker change | Same | `A-regression.csv`. Each engine alone: 1.42 to 2.24 |
| Good by every measure, one speaker: 3.14% against 8.21% (2.61), 7.87% (2.51), 6.82% (2.17) | 168,846; 139,233; 78,472; 15,655 errors | 5,382,272; 1,696,551; 997,453; 229,604 tokens (41.0%, 25.8%, 25.3% and 18.7% of each data set's words) | `A-matched.csv` |
| Re-weighted to the Supreme Court's mix of SNR, STOI and SI-SDR: 1.87, 1.79, 1.91 | Each data set's error rate with each quality stratum given the Supreme Court's share of tokens | Strata both sides hold; ranges from resampling recordings 300 times | `A-standardised.csv` |
| No gap below about 15 dB | Ratios in the same SNR band: 0.69 to 1.18 under 15 dB; 2.48 to 3.36 at the 30 dB cap | Tokens in that band; under 15 dB is 2.5% of the Supreme Court's words | `A-matched.csv`, `A-support.csv` |

Limits. The quality labels are models' estimates and nobody listened to check them. SNR is capped at
30 dB. The data sets overlap well on SNR, C50 and DNSMOS, badly on STOI and SI-SDR (98% of Supreme Court
words score 0.95 or more on STOI; 37% of EdAcc's do), and not at all on bandwidth for Earnings-22 or
speech level for CORAAL. The model gives every data set the same quality effects, which is not true: the
single ratio is an average of a gap that is about 2.5 to 3.5 in good audio and about 1 in the worst. Not
controlled: accent and dialect, speaking style, each reference's conventions, topic, and what the
engines were trained on. The paper and the technical record were not searched for sentences on this gap.

### B. A random set of cards

300 random cards are built, 100 each for the Supreme Court, CORAAL and EdAcc, on a local page that uses
the site's own card code. Nothing is published.

| Figure | Numerator | Denominator | Code and table |
|---|---|---|---|
| 300 cards, 20 from each of five bands per data set | Sentences drawn with seed 20261211 | Every sentence where one of the four main engines differs from the reference, in the severity tables of 5 Dec: Supreme Court 319,897; CORAAL 482,371; EdAcc 51,831 | `tools/overnight2_random_cards.py`, `B-random-cards-sample.csv`, `B-random-cards-bands.csv` |
| Weight of a card: about 3,199 (Supreme Court), 4,824 (CORAAL), 518 (EdAcc) | The band's pool | The 20 drawn from it | `B-random-cards-bands.csv` |
| 1 skipped as stale | A drawn sentence whose error is gone from today's transcript; the next in the random order replaced it | 301 looked at | `B-random-cards-skipped.csv` |
| 48 of the 300 are sentences the engine left out entirely | CORAAL 24, EdAcc 13, Supreme Court 11 | 300 | `B-random-cards-sample.csv` |
| The interest score covers 1,335 spots | Spots with a card score | (not all errors: every spot comes from a search and a judge case) | `findings/screening/card-scores.csv`, read only |

Limits. The bands are by the severity model's chance that an error is serious, not by interest. Four
fifths of error sentences score under about 2%, so equal bands are close to a plain random sample and
only band 5 holds serious errors. Nothing was left out for being dull, faint, cross-talk or a name. The
draw is not balanced by engine. Nobody listened to a clip; the check was by browser automation. A
sentence that became an error only after 5 Dec is not in the pool. For a sentence an engine left out,
the clip is centred on a borrowed time and may sit a little off the speech. The 300 clips (115.8 MB) are
on `D:`, outside git. Earnings-22 is not in the set.

### C. Where the normalizer changes what is scored

Every recording and all four engines were scored again (730 recordings, 2,920 engine transcripts, not a
sample). The script's benchmark scores are identical to `findings/recordings.csv` for 2,920 of 2,920.

| Figure | Numerator | Denominator | Code and table |
|---|---|---|---|
| Contractions left as written, Supreme Court: Qwen3 4.34, Whisper 5.62, Parakeet 6.79, Nemotron 5.10 (benchmark 4.12 / 5.52 / 5.47 / 4.87) | Word errors, rescored with OpenAI's contraction list emptied | Reference words under that rule (1.6% to 4.5% fewer than the benchmark's, because "don't" is one word) | `tools/overnight2_normalizer_quirks.py`, `C-wer-switches.csv`, rule `no_contractions` |
| "hm" rule off, CORAAL: Nemotron 12.76 (+0.60), Qwen3 12.85, Parakeet 13.15, Whisper 16.42; EdAcc: Nemotron 13.29 (+0.56) | Word errors, rescored with the project's rule that drops any word of only h's and m's switched off | Reference words under that rule | `C-wer-switches.csv`, rule `no_hm` |
| Fillers kept: Parakeet +0.91 and Nemotron +0.87 on the Supreme Court; Qwen3 +3.36 and Whisper +3.23 on Earnings-22 | Word errors, rescored with "uh", "um", "hmm", "mm", "mhm", "hm" counted as words | Reference words under that rule | `C-wer-switches.csv`, rule `fillers_kept` |
| Parakeet wrote 29,312 of the record's 41,448 "'s on a pronoun" contractions; the others 39,181 to 41,569 | Times the form is written by the engine | Times it is written in the Supreme Court reference | `C-contractions.csv` |
| Hidden by contraction rules on CORAAL: Qwen3 0.49, Whisper 0.58, Parakeet 0.42, Nemotron 0.25 points | Places scored as the same words though written differently, one place taken as one error (an upper bound) | Reference words | `C-contractions.csv`, `C-contraction-pairs.csv` |
| 0.80 to 0.96 points of every engine's CORAAL error rate is a missing "mm-hmm" | The reference's 16,917 yes sounds less all the engine wrote of that kind (13,072 to 15,658): a lower bound on the misses | CORAAL's reference words | `C-word-forms.csv`, `C-other-rules.csv` |
| ".." tokens: 0.23 points on every engine on Earnings-22 | 2,273 scored tokens left by reference words ending in "…" | Earnings-22's reference words | `C-other-rules.csv`, `C-probes.csv` |
| 181 test sentences and 68 test pairs | Made-up inputs run through each rule | (not a rate) | `C-probes.csv`, `C-probe-pairs.csv` |

The faults found in the project's own rules, none fixed: the ".." token (above); "$12.3 million" against
the same amount in words is two errors (0.02 to 0.10 points on Earnings-22, Whisper least); a possessive
in EdAcc's all-capitals reference ("PEOPLE'S") never matches "people's" (0.08 to 0.09 points); "mm-mm" (a
no) is deleted (474 in CORAAL's reference); "under standing" (the legal term) is forgiven against
"understanding" (9 places at the Court); "twenty-four thousand" is not read whole; "ninth" is not turned
into "9th"; CORAAL's spelling "I'm'a" is not known. Nobody has marked the 1,350-pair spacing list: every
pair is decided by Claude's suggestion.

Limits. Only three rules were rescored exactly (contractions, fillers, "hm"). The other figures are
upper bounds: every place counted as one error, or every error in a short stretch that holds such a
word. Stretches longer than eight words a side (3% to 15% of an engine's errors) are not sorted. These
are pooled counts with no resampling; differences under about 0.3 points between two engines were
"within chance" in the project's own tests. Nobody listened to hear whether a speaker said "it's" or
"it is". The package checked is `whisper_normalizer` 0.1.15; the public leaderboard's copy may differ.

### D. OpenAI's normalizer against the NCRA rule (the notebook)

The NCRA is the court reporters' association. The "NCRA rule" here is `pipeline/scotus_asr/scoring/ncra.py`,
written on 10 November from the NCRA's grading guide. It is the project's reading of that guide, not an
NCRA program, and it had never been used to score a recording. So these figures are new.

| Figure | Numerator | Denominator | Code and table |
|---|---|---|---|
| Supreme Court under the NCRA rule: Qwen3 5.18, Whisper 6.14, Nemotron 6.21, Parakeet 7.52 (benchmark 4.12 / 5.52 / 4.87 / 5.47) | Substituted, dropped and added words, on whole texts | The reference's words after the NCRA rule (2.3% to 4.1% fewer than the benchmark's). All 258 arguments | `tools/overnight2_normalizer_quirks.py`, `D-wer-by-rule.csv` |
| Every engine 0.62 to 2.04 points higher; the leader unchanged on all four data sets | The same, 16 engine and data set pairs | All 730 recordings | `D-wer-by-rule.csv` |
| The best engine differs between the rules in 35 of 258 arguments, 33 of 271 CORAAL recordings, 3 of 76 EdAcc, 21 of 125 Earnings-22 | Recordings whose best engine changes | Recordings in the data set | `D-wer-per-recording.csv` |
| Arguments at 5% error or less: Qwen3 77.5% (benchmark) and 50.4% (NCRA); Parakeet 34.1% and 1.9% | Supreme Court arguments at or under 5% | 258 | `D-wer-per-recording.csv` |
| Where the rules part: the benchmark counts nothing and the NCRA rule an error, 0.64 to 1.96 points; the other way, 0.00 to 0.11 | Errors in short stretches (eight words or fewer a side) | Reference words | `D-disagreements.csv`; 48 real examples in `D-real-pairs.csv` |

The notebook `notebooks/overnight2-normalizers.ipynb` (30 cells, executed, one chart) reads only
`findings/overnight-2/`. It shows the 181 test sentences through each normalizer, 24 real stretches and
the table above.

Limits. Nobody has graded these transcripts by the guide, so how close the rule comes to a grader is
unknown. Hyphens count double (the largest single part of the gap, 0.2 to 0.9 points). The rule does not
know some spoken numbers, which charges the engines that write numbers in words. It compares words only:
capitals and punctuation, which the guide also counts, were not run. Dropping fillers is the author's
choice; the guide is silent. No ranges: the Supreme Court order of Whisper 6.14 and Nemotron 6.21 is
0.07 points apart, which is surely not beyond chance. A suggested sentence for the paper (lines 262 to
268): "Scored by a rule built from that guide, words only, every engine's error rate is about a point
higher and the best engine on each data set is unchanged."

### E. Noah's 96 severity ratings, weighted back

"Weighted back" means each rated sentence counts for all the error sentences it was drawn to stand for.

| Figure | Numerator | Denominator | Code and table |
|---|---|---|---|
| Unweighted: Noah 25.0% (16.5 to 34.3), Sonnet 7.3%, Qwen 9.4% | Sentences rated level 3 or 4: 24, 7, 9 | The 96 sentences Noah rated (of 100 set aside; four he marked as badly lined up), in 83 recordings | `tools/overnight2_raters.py noah`, `E-weighted-serious.csv` |
| Weighted: Noah 14.8% (6.6 to 24.9), Sonnet 1.5% (0.4 to 3.2), Qwen 1.8% (0.6 to 3.5) | The same sentences, each times its weight: (cell pool / cell drawn) x (sampled in the data set and group / rated by Noah there) | The weights' total, 507,039 (the true pool is 498,497, so 1.7% over by chance). Ranges from 5,000 resamples of whole recordings | `E-weighted-serious.csv`, `E-strata.csv` |
| Noah minus Sonnet: 13.3 points (5.0 to 23.3) | Difference of the two weighted shares | Same | `E-weighted-serious.csv` |
| McNemar's exact test (a paired test on the sentences where two raters disagree): p = 0.0002 against Sonnet, 0.0015 against Qwen | Serious to Noah only: 19 and 18. To the judge only: 2 and 3 | The 21 disagreements in each pair, of 96 | `E-crosstab-serious.csv` |
| Agreement on the levels 0 to 4 (kappa with quadratic weights, where 1 is full agreement and 0 is chance): 0.49 with Sonnet, 0.56 with Qwen | (an agreement measure) | 96 sentences | `E-weighted-serious.csv` |

Limits. One rater, who is the study's author; there is no second person on these sentences. The estimate
rests on 24 serious sentences; unequal weights cut the sample's worth to about 43 equally weighted
sentences, and one sentence can move the share by up to 3.5 points. Always give the range. The weighting
was asked for on 11 Dec, after the ratings were seen, so report it as an added estimate, not a test. It
cannot rank engines or data sets. The four unrated sentences are treated as missing at random. A check
that came out well: Sonnet's weighted share on these 96 (1.5%) sits inside its range on the whole judged
sample (1.9%, 1.65% to 2.16%). No E table holds a sentence's rating; all are counts, shares and ranges.

### F. Other raters on the public site

Not done. There is no copy of the site's ratings on the laptop: they are only in the online database, and
the job's rules forbade network requests. No numerator or denominator exists yet, and there are no F
tables. `tools/overnight2_raters.py site` is written and has run only on a made-up file. When it runs,
it names Noah's rows "Noah" and every other rater "rater A", "rater B" and so on, drops the ids, and
shows only "under 10" for a rater with fewer than 10 answers or a pair with fewer than 10 shared clips.
With one friend, a 3 by 3 table of the pair is close to that person's own answers in total; Noah should
decide whether to publish it if the friend has few answers.

## Could not check

- Whether any audio quality label is right (A). Nothing was listened to in any part.
- Bandwidth held equal between the Supreme Court and Earnings-22, and speech level between the Supreme
  Court and CORAAL (A): there is no shared range.
- Whether each random card's clip sits well on its sentence by ear (B).
- The exact effect of the hyphen, number, title and spelling rules (C): only bounds.
- The NCRA rule against a human grader, or with punctuation counted (D).
- Whether Noah would give the same levels a second time (E).
- How many other raters there are and whether their clips overlap Noah's (F).

## Where the rest is

- The six full reports follow below, unchanged, with headings moved down one level.
- Tables: `findings/overnight-2/` (its `README.md` lists them). Scripts: `tools/overnight2_*.py`.
- The notebook: `notebooks/overnight2-normalizers.ipynb`. The local page:
  `findings/overnight-2/random-cards/index.html`.

---


# Part A: the gap between data sets and measured audio quality

*Unchanged from `findings/overnight-2/parts/A-dataset-gap-audio-quality.md`, with headings moved down one level.*

## A. Does the gap between data sets hold once measured audio quality is held equal?

Overnight 2, 11 December 2026. Written by Claude Code (Claude Fable 5.2). Post hoc: nothing here
was planned before the results were seen. No GPU, no network, no paid call. No existing file was
changed. Script: `tools/overnight2_dataset_gap.py`. Tables: `findings/overnight-2/A-*.csv`.

### Summary

- **What holds.** The gap holds after controlling for measured audio quality. Raw, the four
  engines together make 2.7 (CORAAL), 2.2 (Earnings-22) and 2.5 (EdAcc) times the Supreme Court's
  errors per reference word. With the quality measures held equal the ratios are 1.5, 1.8 and 1.7.
  With quality and turn-taking held equal they are 1.7 (1.57 to 1.78), 2.0 (1.81 to 2.15) and 1.7
  (1.57 to 1.82). No interval comes near 1. It holds for each engine alone (lowest: Parakeet on
  CORAAL, 1.42, 1.33 to 1.51).
- **The plainest check.** On seconds that are good by every measure, with one speaker, the error
  rate is 3.1% on the Supreme Court against 8.2%, 7.9% and 6.8%: still 2.2 to 2.6 times.
- **What changes.** The gap is not the same size everywhere. It is largest in the best audio
  (2.5 to 3.4 times at the 30 dB cap) and it is gone below about 15 dB of SNR, where the Supreme
  Court is as bad as the others. Those seconds hold only 2.5% of the Supreme Court's words. So
  "the gap holds" is true of ordinary audio, not of the worst audio.
- **What to cut or not write.** Do not write that audio quality "explains" any share of the gap
  (the fall from 2.7 to about 1.7 invites it). Do not write that audio quality does or does not
  cause the gap. Do not use the "poor quality" label; I did not.
- **Weak spots.** The data sets overlap well on SNR, C50 and DNSMOS. They overlap badly on STOI and
  SI-SDR (98% of Supreme Court words score 0.95 or more on STOI; 37% of EdAcc's do), not at all on
  recording bandwidth for Earnings-22, and not at all on speech level for CORAAL. The adjusted
  ratios lean on thin Supreme Court data in the low bands.

Suggested wording, if the paper wants one sentence: "The gap holds after controlling for measured
audio quality: with signal-to-noise ratio, reverberation, two quality scores, narrowband audio and
turn-taking held equal, the other three data sets still have about 1.7 to 2.0 times the Supreme
Court's error rate (raw: 2.2 to 2.7 times). This was looked at after the results were known, and
the quality measures are programs' estimates."

### What was counted

- **Error rate**: (substituted + deleted + inserted tokens) over (correct + substituted + deleted
  tokens), added up over the seconds in a group. Pooled, never a mean of recordings.
- **Source**: `D:/scotus-corpus/experiments/audio-conditions/full/master/seconds.parquet`
  (2,255,319 seconds, 730 recordings: Supreme Court 258, CORAAL 271, Earnings-22 125, EdAcc 76).
  The four engines every data set has: Qwen3, Nemotron, Parakeet, Whisper.
- **Whole data sets, not samples.** Every second of every recording is in.
- **Check against the existing figures.** My whole-data-set rates match the README's master-table
  figures to 0.01 (for example Qwen3 4.12 / 12.74 / 10.77 / 10.85; README 4.12 / 12.75 / 10.78 /
  10.85, which is from the word table and includes the 0.005% of tokens past the last second).
  My "clean" rates differ a little from `clean-audio.csv` (Qwen3 Supreme Court 3.07 against 3.05)
  because I did not remove "poor quality" seconds. **Matches.**

Whole data sets, four engines added together (each reference word counts four times):

| | Errors | Reference tokens | Error rate | Ratio to Supreme Court |
|---|---|---|---|---|
| Supreme Court | 653,618 | 13,088,567 | 4.99% | |
| CORAAL | 887,718 | 6,544,065 | 13.57% | 2.72 |
| Earnings-22 | 440,965 | 3,927,746 | 11.23% | 2.25 |
| EdAcc | 150,636 | 1,219,944 | 12.35% | 2.47 |

**The quality measures used**, per second: Brouhaha SNR read where Silero or pyannote also hear
speech (`nz_snr_db_agreed`, capped at 30 dB); Brouhaha C50 (reverberation); DNSMOS overall; SQUIM
STOI, SI-SDR and PESQ; the narrowband flag; the "reverberant speaker" label. DNSMOS and SQUIM score
10-second windows; each second takes its window's score. A window with under 5 s of speech is its
own band. The low and very-low SNR labels are the SNR bands under 10 dB and under 5 dB (I checked:
they coincide but for 136 seconds), so the bands replace them.

**"Poor quality": not used anywhere.** The README marks it "do not use" because DNSMOS and SQUIM
never agreed on a poor window. I used the two tools' continuous scores as separate bands instead.
This also means my "clean" is not quite the follow-ups' "clean", which removed those seconds.

**Turn-taking** is kept apart from quality: the four-way term from `condition_model.py` (one
speaker and no change / speaker change only / overlap only / both).

### 1. Do the data sets overlap in quality? (`A-support.csv`)

Share of each data set's reference tokens in each band. The file also has seconds and counts.

| SNR band | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| under 5 dB | 0.15% (4,961 tokens) | 2.9% | 0.2% (2,304) | 1.7% (5,124) |
| 5 to 10 | 0.6% | 6.5% | 0.6% | 2.6% |
| 10 to 15 | 1.7% | 11.8% | 1.5% | 3.4% |
| 15 to 20 | 5.1% | 15.6% | 3.3% | 4.0% |
| 20 to 25 | 17.4% | 16.1% | 6.4% | 4.7% |
| 25 to 30 | 35.9% | 16.7% | 14.9% | 9.7% |
| 30 (the cap) | 36.4% | 19.3% | 67.9% | 65.6% |
| no SNR (no agreed speech) | 2.8% | 11.1% | 5.2% | 8.3% |

| SQUIM STOI band | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| under 0.8 | 0.02% (734 tokens) | 3.1% | 4.8% | 4.3% |
| 0.8 to 0.9 | 0.2% (5,342) | 9.0% | 14.8% | 20.0% |
| 0.9 to 0.95 | 1.7% (54,045) | 15.6% | 23.2% | 34.1% |
| 0.95 to 0.98 | 28.5% | 26.9% | 24.3% | 28.5% |
| 0.98 or more | 69.1% | 28.8% | 21.2% | 8.1% |
| window under 5 s speech | 0.6% | 16.6% | 11.7% | 5.1% |

| DNSMOS overall | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| under 2.5 | 7.7% | 15.5% | 7.0% | 9.5% |
| 2.5 to 2.75 | 26.7% | 17.8% | 12.6% | 13.7% |
| 2.75 to 3.0 | 42.6% | 25.6% | 24.0% | 25.5% |
| 3.0 to 3.25 | 20.3% | 19.5% | 29.9% | 29.1% |
| 3.25 or more | 2.2% | 5.1% | 14.8% | 17.1% |

Reading it:

- **SNR: good overlap, and the Supreme Court is not the cleanest.** Earnings-22 and EdAcc have 68%
  and 66% of their words at the 30 dB cap; the Supreme Court has 36%. Only CORAAL is noisier than the
  Supreme Court by this measure. So SNR cannot be why Earnings-22 and EdAcc do worse, whatever
  else is true. The cap hides any difference above 30 dB.
- **C50 and DNSMOS: good overlap.** Every band has tens of thousands of tokens on every side,
  except C50 under 10 dB (65 Supreme Court tokens).
- **STOI, SI-SDR, PESQ: poor overlap at the low end.** 97.6% of Supreme Court words are at STOI
  0.95 or more; 55.8% of CORAAL's, 45.5% of Earnings-22's and 36.6% of EdAcc's are. The Supreme
  Court's few low-STOI seconds are mostly overlap and turn changes, not ordinary speech.
- **Recording bandwidth: no overlap with Earnings-22.** 95% of Earnings-22 words are in recordings
  that stop below 8 kHz; no Supreme Court recording does (91% are 12 to 16 kHz). The narrowband
  flag covers 23% of Earnings-22 words and 0.09% of the Supreme Court's (3,068 tokens). Bandwidth
  cannot be held equal between these two. It is in the model only as the narrowband flag.
- **Speech level: no overlap with CORAAL.** 83% of CORAAL words are quieter than -30 LUFS; 1.2% of
  the Supreme Court's are. Level is recording gain more than quality, so it is only in a
  side model.
- **Good by every measure** (defined below): 41.0% of Supreme Court words, 25.8% of CORAAL's,
  25.3% of Earnings-22's, 18.7% of EdAcc's.

### 2. Matched comparison (`A-matched.csv`, `A-standardised.csv`)

#### 2a. Inside the same band

Four engines together, all seconds. Error rate, and in brackets the ratio to the Supreme Court's
rate in the same band. Every cell has at least 5,000 tokens on both sides.

| SNR band | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| under 5 dB | 32.8% | 24.1% (0.74) | 30.1% (0.92) | 33.7% (1.03) |
| 5 to 10 | 29.0% | 19.9% (0.69) | 23.3% (0.80) | 28.3% (0.97) |
| 10 to 15 | 20.9% | 16.5% (0.79) | 17.8% (0.85) | 24.7% (1.18) |
| 15 to 20 | 11.3% | 13.7% (1.21) | 14.0% (1.24) | 19.5% (1.72) |
| 20 to 25 | 5.9% | 11.4% (1.92) | 12.1% (2.04) | 15.9% (2.68) |
| 25 to 30 | 4.0% | 9.7% (2.43) | 11.3% (2.82) | 12.8% (3.21) |
| 30 (the cap) | 3.1% | 7.6% (2.48) | 10.3% (3.36) | 8.8% (2.88) |

Single-speaker seconds only (no overlap, no speaker change), same bands:

| SNR band | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| under 5 dB | 21.5% (7,793 tokens x 4) | 20.1% (0.93) | 29.3% (1.36) | 25.6% (1.19) |
| 5 to 10 | 18.1% | 15.8% (0.87) | 22.5% (1.24) | 20.5% (1.13) |
| 10 to 15 | 13.5% | 13.7% (1.01) | 17.2% (1.27) | 18.1% (1.34) |
| 15 to 20 | 7.8% | 12.0% (1.54) | 13.7% (1.75) | 15.8% (2.02) |
| 20 to 25 | 4.8% | 10.5% (2.21) | 11.9% (2.50) | 12.8% (2.70) |
| 25 to 30 | 3.5% | 9.3% (2.68) | 11.2% (3.23) | 11.1% (3.22) |
| 30 (the cap) | 2.8% | 7.4% (2.62) | 10.3% (3.64) | 8.2% (2.91) |

**The gap shrinks as the audio gets worse and is gone below about 15 dB.** The Supreme Court's
error rate climbs tenfold from the cap to under 5 dB; CORAAL's climbs threefold. Bad seconds are
bad everywhere; good seconds are much better on the Supreme Court. The bands under 15 dB hold 2.5%
of the Supreme Court's words, 21% of CORAAL's, 2.4% of Earnings-22's and 7.7% of EdAcc's.

Other measures, all seconds, range of the ratio across bands (thin cells left out):

| Measure | CORAAL | Earnings-22 | EdAcc | Note |
|---|---|---|---|---|
| DNSMOS overall (6 bands) | 2.07 to 2.60 | 2.25 to 2.74 | 2.24 to 2.69 | flat: the gap is the same in every band |
| C50 (5 bands, 10 dB and up) | 2.34 to 3.46 | 1.84 to 2.70 | 2.31 to 3.24 | |
| STOI (4 bands, 0.8 and up) | 1.18 to 2.33 | 0.82 to 2.11 | 0.95 to 1.79 | no gap at 0.9 to 0.95, where the Supreme Court has 1.7% of its words at 12.8% errors |
| SI-SDR (5 bands) | 1.13 to 2.82 | 0.94 to 2.62 | 0.96 to 2.02 | no gap at 0 to 15 dB (10% of Supreme Court words) |
| PESQ (5 bands) | 1.67 to 3.05 | 1.33 to 2.85 | 1.59 to 2.50 | |
| not narrowband | 2.72 | 2.11 | 2.46 | |

In single-speaker seconds every one of these cells is above 1.2 (STOI 0.9 to 0.95: 1.54, 1.25,
1.21; SI-SDR 10 to 15: 1.70, 1.51, 1.34). So the bands with no gap in the "all seconds" table are
mostly the Supreme Court's overlap and turn-change seconds sitting in its low-score bands.

Per engine the pattern is the same (the file has every engine). In single-speaker seconds at SNR
20 dB or more, every engine's ratio is between 1.95 and 4.61.

#### 2b. The stricter version: clean, and good by every measure

- **Single speaker**: one speaker, no speaker change.
- **Clean**: single speaker, and none of low SNR, music, laughter, not English, reverberant speaker.
- **Good by every measure**: clean, and SNR 20 dB or more, STOI 0.95 or more, SI-SDR 15 dB or
  more, DNSMOS 2.75 or more, C50 30 dB or more, not narrowband.

Four engines together: errors / reference tokens = error rate (ratio to the Supreme Court).

| Subset | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| all seconds | 4.99% | 13.57% (2.72) | 11.23% (2.25) | 12.35% (2.47) |
| single speaker | 482,110 / 12,304,363 = 3.92% | 685,181 / 5,791,399 = 11.83% (3.02) | 426,252 / 3,849,237 = 11.07% (2.82) | 108,542 / 1,060,243 = 10.24% (2.61) |
| clean | 473,361 / 12,250,016 = 3.86% | 591,213 / 5,259,496 = 11.24% (2.91) | 393,718 / 3,728,074 = 10.56% (2.74) | 101,989 / 1,027,312 = 9.93% (2.57) |
| good by every measure | 168,846 / 5,382,272 = 3.14% | 139,233 / 1,696,551 = 8.21% (2.61) | 78,472 / 997,453 = 7.87% (2.51) | 15,655 / 229,604 = 6.82% (2.17) |

Good by every measure, each engine (error rate; ratio with a 95% interval clustered by recording):

| Engine | Supreme Court | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| Qwen3 | 2.44% | 7.75%, 3.18 (2.89-3.49) | 7.29%, 2.99 (2.62-3.41) | 6.18%, 2.53 (2.19-2.93) |
| Nemotron | 3.03% | 6.99%, 2.31 (2.08-2.57) | 7.33%, 2.42 (2.15-2.72) | 6.71%, 2.22 (1.88-2.61) |
| Parakeet | 3.35% | 7.90%, 2.36 (2.15-2.59) | 7.75%, 2.31 (2.09-2.56) | 7.20%, 2.15 (1.86-2.48) |
| Whisper | 3.73% | 10.15%, 2.72 (2.50-2.96) | 9.09%, 2.44 (2.23-2.67) | 7.19%, 1.93 (1.67-2.22) |

Recordings with any such second: 258, 249, 108, 72. Taking out the bad seconds lowers every data
set's error rate by about the same proportion, so the ratio hardly moves. Removing turn-taking
alone makes the gap wider (2.7 to 3.0 for CORAAL), because overlap and speaker changes hurt the
Supreme Court proportionally more.

#### 2c. Each data set re-weighted to the Supreme Court's mix of quality

Direct standardisation: split the seconds into strata by their bands; keep the strata where both
data sets have at least 500 reference tokens per engine; give each stratum the Supreme Court's
share of tokens; compare. Four engines together; interval from resampling recordings 300 times.

| Strata | Data set | Supreme Court tokens covered | Its own tokens covered | Its rate at the Supreme Court's mix | Supreme Court, same strata | Ratio (95%) | Raw ratio |
|---|---|---|---|---|---|---|---|
| SNR (8 bands) | CORAAL | 100% | 100% | 10.00% | 4.99% | 2.00 (1.89-2.14) | 2.72 |
| | Earnings-22 | 100% | 100% | 11.56% | 4.99% | 2.31 (2.06-2.58) | 2.25 |
| | EdAcc | 100% | 100% | 12.78% | 4.99% | 2.56 (2.42-2.72) | 2.47 |
| SNR x STOI x SI-SDR | CORAAL | 99.7% | 83.0% | 9.28% | 4.96% | 1.87 (1.76-2.03) | 2.72 |
| | Earnings-22 | 97.4% | 84.9% | 8.29% | 4.64% | 1.79 (1.60-1.97) | 2.25 |
| | EdAcc | 79.1% | 82.8% | 8.50% | 4.45% | 1.91 (1.63-2.18) | 2.47 |
| all eight quality measures | CORAAL | 46.7% | 39.3% | 8.79% | 4.18% | 2.10 (1.94-2.29) | 2.72 |
| | Earnings-22 | 27.5% | 26.3% | 7.72% | 2.98% | 2.59 (2.24-3.02) | 2.25 |
| | EdAcc | 2.1% | 10.1% | 7.67% | 3.54% | 2.17 (1.85-2.59) | 2.47 |
| all eight x turn-taking | CORAAL | 44.0% | 35.1% | 8.40% | 3.43% | 2.45 (2.25-2.67) | 2.72 |
| | Earnings-22 | 26.7% | 25.4% | 7.69% | 2.74% | 2.80 (2.43-3.23) | 2.25 |
| | EdAcc | 2.0% | 8.7% | 7.23% | 3.12% | 2.32 (2.01-2.80) | 2.47 |

The last two rows cut the data into thousands of strata and too few are shared (2% of the Supreme
Court's words for EdAcc). Trust the first two schemes; read the last two as "nothing reverses when
the match is made very fine". Per engine (no interval computed) the ratios run from 1.63 to 3.51.

### 3. Regression (`A-regression.csv`)

Poisson regression of errors with log(reference tokens) as the offset, as `condition_model.py`
does. One term per data set (Supreme Court the comparison), one per engine, one per band of each
measure (so no straight-line assumption). Seconds are added into cells (recording x engine x
bands), which loses nothing. Standard errors clustered by recording (730 clusters). A band with
under 2,000 tokens or 5 recordings gets no term of its own. Every model converged.

Rate ratio against the Supreme Court (95% interval), four engines:

| Model | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|
| raw (data set + engine) | 2.72 (2.56-2.89) | 2.25 (2.02-2.50) | 2.47 (2.29-2.67) |
| + SNR bands only | 1.87 (1.75-1.99) | 2.39 (2.16-2.64) | 2.33 (2.18-2.50) |
| + turn-taking only | 2.49 (2.35-2.63) | 2.45 (2.21-2.72) | 2.18 (2.02-2.34) |
| **+ quality** (SNR, C50, DNSMOS, STOI, SI-SDR, PESQ, narrowband, reverberant speaker) | **1.54 (1.44-1.66)** | **1.78 (1.63-1.95)** | **1.71 (1.58-1.84)** |
| **+ quality + turn-taking** | **1.67 (1.57-1.78)** | **1.97 (1.81-2.15)** | **1.69 (1.57-1.82)** |
| + quality + turn-taking + music, laughter, not English, fast, slow | 1.66 (1.56-1.77) | 1.92 (1.77-2.09) | 1.68 (1.55-1.81) |
| + quality + turn-taking + energy above 4 kHz + speech level | 1.79 (1.63-1.96) | 1.83 (1.63-2.05) | 1.71 (1.58-1.85) |

Numerators and denominators of the main rows are the whole-data-set counts in the first table.

Each engine alone:

| Engine | Model | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| Qwen3 | raw | 3.10 (2.90-3.30) | 2.62 (2.27-3.01) | 2.64 (2.43-2.85) |
| | quality | 1.75 (1.62-1.89) | 2.02 (1.78-2.28) | 1.80 (1.66-1.96) |
| | quality + turn-taking | 1.90 (1.78-2.04) | 2.24 (1.99-2.53) | 1.79 (1.65-1.95) |
| Nemotron | raw | 2.50 (2.32-2.69) | 2.15 (1.93-2.40) | 2.61 (2.39-2.85) |
| | quality | 1.35 (1.25-1.46) | 1.68 (1.53-1.86) | 1.70 (1.56-1.86) |
| | quality + turn-taking | 1.48 (1.38-1.58) | 1.88 (1.71-2.07) | 1.68 (1.54-1.83) |
| Parakeet | raw | 2.38 (2.24-2.54) | 2.09 (1.88-2.32) | 2.30 (2.13-2.48) |
| | quality | 1.30 (1.21-1.40) | 1.63 (1.49-1.78) | 1.55 (1.44-1.67) |
| | quality + turn-taking | 1.42 (1.33-1.51) | 1.81 (1.66-1.97) | 1.54 (1.43-1.65) |
| Whisper | raw | 2.96 (2.80-3.13) | 2.22 (2.03-2.42) | 2.40 (2.21-2.61) |
| | quality | 1.80 (1.69-1.93) | 1.85 (1.71-2.00) | 1.78 (1.64-1.93) |
| | quality + turn-taking | 1.92 (1.81-2.05) | 2.01 (1.86-2.18) | 1.76 (1.63-1.91) |

Checks on subsets (four engines):

| Sample | Model | CORAAL | Earnings-22 | EdAcc |
|---|---|---|---|---|
| single speaker | raw | 3.02 (2.83-3.22) | 2.83 (2.54-3.14) | 2.61 (2.39-2.86) |
| single speaker | quality | 1.96 (1.82-2.11) | 2.25 (2.05-2.46) | 2.00 (1.83-2.19) |
| clean | quality | 2.01 (1.87-2.16) | 2.21 (2.04-2.40) | 2.02 (1.84-2.21) |
| good by every measure | raw | 2.62 (2.39-2.86) | 2.51 (2.28-2.76) | 2.17 (1.88-2.51) |
| all seconds, CORAAL's interviewers left out | raw | 2.31 (2.15-2.48) | | |
| all seconds, CORAAL's interviewers left out | quality + turn-taking | 1.63 (1.52-1.75) | 1.96 (1.79-2.14) | 1.66 (1.54-1.80) |

Leaving out CORAAL's interviewers (seconds whose main speaker is not an interviewee, by
`condition_model.py`'s rule) lowers CORAAL's raw ratio from 2.72 to 2.31. The adjusted ratio
hardly moves (1.67 to 1.63).

**How to read the regression, and its limit.** The model gives every data set the same quality
effects. Section 2a shows they are not the same: quality matters far more on the Supreme Court. So
the regression's single ratio is an average of a gap that is about 2.5 to 3.5 in good audio and
about 1 in the worst audio. It is a fair one-number summary, not a constant. The number also
depends on how the match is made: 1.5 to 2.0 from the regression, 1.8 to 2.6 from re-weighting,
2.2 to 2.6 on seconds good by every measure. Every version is well above 1. "About 1.5 to 2.6
times, depending on the method" is the honest range; "about 1.7 to 2.0" is the main model's.

Why the ratio falls for Earnings-22 and EdAcc though their SNR is better than the Supreme Court's:
the fall comes from STOI, SI-SDR and PESQ, on which the Supreme Court scores much higher. Those are
the measures with the poorest overlap (section 1), so that part of the adjustment rests on the
Supreme Court's few low-scoring seconds.

### 4. What holds, plainly

1. **Holds:** "The gap holds after controlling for measured audio quality." Raw 2.2 to 2.7 times;
   adjusted 1.7 to 2.0 times (quality and turn-taking), each engine between 1.4 and 2.2, every
   interval clear of 1. On audio that is good by every measure, 2.2 to 2.6 times.
2. **Holds, and worth a clause:** the gap is in ordinary audio. Below about 15 dB of SNR there is
   no gap; that is 2.5% of the Supreme Court's words.
3. **Holds:** the Supreme Court is not the cleanest data set by SNR. Earnings-22 and EdAcc sit at
   the 30 dB cap for 68% and 66% of their words, the Supreme Court for 36%.
4. **Do not say:** that audio quality explains a share of the gap, causes it, or does not cause
   it. The ratio moving from 2.7 to 1.7 is what a model with these terms gives. It is not a
   measured share. That is the limit Noah set, and the data support nothing stronger.
5. **Do not say** "with audio held equal" without "measured". Bandwidth for Earnings-22 and speech
   level for CORAAL could not be held equal at all.

**Not controlled.** Any of these may be part of what remains, or of what the quality terms took:

- The speakers: accent and dialect. CORAAL is all African American English. EdAcc is accented and
  second-language English. Earnings-22 has many non-native speakers.
- Speaking style: sociolinguistic interview, video or phone call between two people, earnings
  call, formal argument from prepared notes.
- Reference transcript conventions. CORAAL's is verbatim. Each data set has its own rules for
  fillers, false starts and numbers. An "error" is a difference from the reference.
- CORAAL's interviewers are counted (one check above leaves them out).
- Topic and vocabulary: legal argument against everyday talk and company finance.
- What the engines were trained on. Supreme Court audio and transcripts are public; I did not
  check any engine's training data.
- The quality labels are models' estimates. Nobody has listened to check them. Brouhaha's SNR and
  C50 were trained on synthetic mixtures and are relative on tape and telephone audio. DNSMOS and
  SQUIM were trained on simulated audio and are untested on narrowband audio.
- SNR is capped at 30 dB, so audio at 35 dB and at 60 dB look the same.
- Mislabelled seconds leave quality differences inside each band (residual confounding).
- Microphone distance, codec and compression, beyond what the scores pick up.
- All of it is post hoc. No prediction was written down first. No held-out data.

### Could not check

- Whether any quality label is right. No listening was done.
- Bandwidth held equal between the Supreme Court and Earnings-22: there is no shared range.
- Speech level held equal between the Supreme Court and CORAAL: there is no shared range.
- A within-recording version. A recording belongs to one data set, so the data-set term cannot be
  estimated inside recordings.
- Speaker held equal. The data sets share no speakers.
- Intervals for the per-engine re-weighted ratios (only the four-engine rows were resampled).
- A few seconds carry very many reference tokens (up to 936 in one Supreme Court second), where a
  long run of deleted words was placed in time from its neighbours. I did not look into them.
  They move tokens between bands, not between data sets.
- The paper and the technical record were not searched for sentences on this gap; this part was
  the analysis only.

### Files

- `tools/overnight2_dataset_gap.py`: the script. Run with
  `D:\audio-labels-env\venvs\tables\Scripts\python.exe tools/overnight2_dataset_gap.py`
  (about 15 minutes; `--regression-only` for the last table alone).
- `findings/overnight-2/A-support.csv`: section 1 (280 rows).
- `findings/overnight-2/A-matched.csv`: sections 2a and 2b, every engine and band.
- `findings/overnight-2/A-standardised.csv`: section 2c (60 rows).
- `findings/overnight-2/A-regression.csv`: section 3 (90 rows).


# Part B: a random set of cards

*Unchanged from `findings/overnight-2/parts/B-random-cards.md`, with headings moved down one level.*

## B. A random set of cards (overnight 2, 11 Dec 2026)

### Summary

- 300 random cards are built: 100 each for the Supreme Court, CORAAL and EdAcc. They are on a new
  local page that uses the site's own card code. Nothing is published and no existing file was changed.
- The card models' "interest" score does **not** cover all the audio. It covers 1,335 spots that the
  searches and the judge had already put forward. So it could not be used to draw the sample.
- One score does cover every error: the frozen severity model's chance that an error is serious. The
  draw uses it. Population: every sentence where one of the four main engines differs from the
  reference (Supreme Court 319,897; CORAAL 482,371; EdAcc 51,831). Five bands of equal size per data
  set, 20 drawn from each, seed 20261211. Each card carries its weight (band size / 20).
- Nothing was left out for being dull, faint, cross-talk or a name. One drawn sentence was skipped as
  stale (its error is gone from today's transcript) and the next in the random order took its place.
- All audio was cut from local files on D:. No remote server was touched. The 300 clips are 115.8 MB
  and sit on D:, outside git.
- Noah must decide: whether to publish, where ratings on random cards are stored, and how CORAAL's
  non-commercial licence is kept on a new page. Details at the end.

### Paths

| What | Where |
|---|---|
| The page (open it in a browser) | `findings/overnight-2/random-cards/index.html` |
| The cards' words, times and waveforms | `findings/overnight-2/random-cards/cards-data.js` (2.3 MB) |
| The sample list | `findings/overnight-2/B-random-cards-sample.csv` (300 rows) |
| The bands: score range, pool, weight | `findings/overnight-2/B-random-cards-bands.csv` |
| Drawn but skipped | `findings/overnight-2/B-random-cards-skipped.csv` (1 row) |
| The script | `tools/overnight2_random_cards.py` (`build`, `page`, `serve`) |
| The clips | `D:/scotus-corpus/experiments/overnight-2/random-cards/<data set>/<card id>.mp3` |

To look at it: open `index.html` directly (the page then reads the clips from D: by file path), or run
`..\.venv\Scripts\python.exe tools\overnight2_random_cards.py serve` and open `http://127.0.0.1:8811/`.
Both were checked in Edge through Playwright: 10 cards draw at once with a "Show more" button, a clip
plays from the middle of the file, words light up, the data set and band buttons work, no console
errors. Port 8795 was already in use by `rate_100.py` on this laptop, so the default is 8811.

### 1. How cards are made today

There are two things a visitor can meet, and they are made differently.

**Cards (the data-set pages, the front page, `card-<data set>-<n>` pages).**

- Where spots come from: the failure searches (`find_meaning_changes.py`, `find_edits.py`,
  `find_skips.py`, `find_breakdowns.py`, `find_invented_words.py`) write candidates under
  `findings/failures/`. `update_cases.py` turns them into the judges' case list
  (`findings/judge/full-v1.csv`). Sonnet and Qwen label each case.
- How they are scored: `build_spots.py` merges overlapping cases into spots and adds a "worth asking"
  score from signals already computed (dialect edit, negation, all engines against the record, and so
  on). `card_model.py` and `card_model_v3.py` are two tries at a model of Noah's 1-5 ratings.
  `card_scores.py` is the one the site uses: the mean of four fitted models' percentile ranks within
  the data set (`findings/screening/card-scores.csv`). `build_site.py` then orders the cards by that
  score, moved by Noah's own rating, and filters them: fact-checked, backed by the record
  (`record_backed()`), loud enough and mostly about one error (`card_quality()`), not a pipeline fault,
  no deletion cards, no Earnings-22.
- How a clip is cut: `make_card()` in `tools/build_site.py` with `tools/clips.py`. It reads the stretch
  from the recording on D: (`D:/scotus-corpus/cases/.../*_audio.mp3`, `D:/asr-corpora/coraal|edacc/...wav`),
  about 30 seconds, with edges moved up to 5 seconds to land between sentences (`snap_window()`), and a
  shorter 15-second view inside it. `normalize_clip()` brings the speech to -20 dBFS and writes a mono
  MP3 at about 96 kbps.
- Where it is hosted: the clip is a file under `site/clips/failures/<data set>/`. `build_public.py`
  copies the clips the pages use into `public/clips/` (323 MB now, all kinds of clip). The public site is
  on Cloudflare Pages; a small worker (`tools/public_page/_worker.js`) answers byte ranges for the audio.
  So the audio is served by the project's own site. Nothing is played from the Court's site or Oyez.
- The card UI: `web/widget/cards.js` (`Cards.failure`), with `web/widget/listen.js` (the player and the
  word highlighting), `web/widget/compare.js` (the reference and engine lines, the red proof ring),
  `web/widget/tokens.css`, and `tools/site_page/site.css` and `site.js`. Templates:
  `tools/site_page/dataset.html` and `card.html`. `build_site.fill()` copies the widget files into each page.

**The raters' queue (the rating page, `tools/public_page/rate.js`).** Visitors do not rate cards. They
rate "spots" from `findings/spots/spots.json`, blind, five sources per spot.

- `rate.js` picks about 80% targeted, 10% ordinary, 10% checks (there are no check clips now).
  Targeted spots are walked in one fixed order, each offered until 3 raters have it, then 5.
  Coverage is read from the Firestore document `stats/coverage`, which changes once a day
  (`publish_tallies.py`).
- The "ordinary" pool is 200 spots drawn once (24 Nov) from the lower half of the scores and kept
  (`findings/spots/ordinary.csv`). They are random among judge cases, not among all errors.
- Spot audio is not a cut clip: the page plays a stretch of the whole recording's file on the site
  (`recordings/<data set>/...`), by from/to times.
- Answers go to Firestore `evaluations/<uid>__<spot>`; who wrote each line is in `reveals/`.
- Noah's own screening queue (`findings/screening/queue.csv`, admin page) is drawn 7 top, 2 random
  "explore", 1 suspect per ten, with `p_pick` recorded. That random part is also random only within
  the spots.

### 2. Is there an interest score for all the audio?

No, not an interest score.

- `findings/screening/card-scores.csv`: 1,335 spots. Its own docstring says it covers "the pool the
  random draws came from, rated or not, plus any spot behind a card on the site now".
- `findings/spots/spots.csv`: 14,676 spots, with the "worth asking" score. Every one comes from a judge
  case, and every judge case comes from a search. A plain misheard word that no search flagged has no
  spot and no score.

What does cover everything is the **severity model** (`tools/severity.py`, frozen 5 Dec,
`findings/severity/model.joblib`). Its tables on D: hold every reference sentence as each engine wrote
it. For each sentence with an error it gives a chance of each severity level 0 to 4. I used the chance
of level 3 or 4 ("serious"). This is a severity score, not Noah's interest; the two are related but
not the same. It is the only score whose population is all errors.

Exact population of the draw: one row is one reference sentence as one engine wrote it, where the two
differ under the scoring rule, in the severity tables of 5 Dec. Engines: Qwen3, Whisper, Parakeet,
Nemotron (EdAcc's Canary and Granite rows are left out, to keep the three data sets alike). Recordings:
all 258 Supreme Court arguments of the four terms in the study, all 271 CORAAL recordings, all 76 EdAcc
conversations. The held-out terms (2016, 2018) are not in those tables.

What the population does not hold: sentences every engine got right, and audio with no reference
sentence (pauses). An insertion in a pause is counted in the sentence the alignment attaches it to.

### 3. The draw

- Within each data set the rows are sorted by score and cut into five bands of equal size. Ties at a
  band edge are split by a fixed order (recording, engine, sentence), so the bands are exactly equal.
- 20 are drawn from each band without replacement. Seed 20261211; each band has its own generator
  seeded with (seed, data set number, band), so one band's draw does not depend on another's.
- Weight = band pool / 20: Supreme Court about 3,199, CORAAL about 4,824, EdAcc about 518. Within one
  data set the weights are equal across bands, because the bands are equal in size. So within a data set
  the 100 cards are, in effect, a plain random sample spread evenly over the score. The weights matter
  when pooling the three data sets.

| Data set | Band | Score range | Pool | Drawn |
|---|---|---|---|---|
| Supreme Court | 1 | 0.000 to 0.001 | 63,980 | 20 |
| | 2 | 0.001 to 0.002 | 63,979 | 20 |
| | 3 | 0.002 to 0.005 | 63,980 | 20 |
| | 4 | 0.005 to 0.013 | 63,979 | 20 |
| | 5 | 0.013 to 0.999 | 63,979 | 20 |
| CORAAL | 1 | 0.000 to 0.000 | 96,475 | 20 |
| | 2 | 0.000 to 0.002 | 96,474 | 20 |
| | 3 | 0.002 to 0.007 | 96,474 | 20 (21 looked at) |
| | 4 | 0.007 to 0.023 | 96,474 | 20 |
| | 5 | 0.023 to 0.987 | 96,474 | 20 |
| EdAcc | 1 | 0.000 to 0.001 | 10,367 | 20 |
| | 2 | 0.001 to 0.003 | 10,366 | 20 |
| | 3 | 0.003 to 0.007 | 10,366 | 20 |
| | 4 | 0.007 to 0.023 | 10,366 | 20 |
| | 5 | 0.023 to 0.979 | 10,366 | 20 |

A caution on the bands. The score is very skewed: four fifths of all error sentences have under about a
2% chance of being serious. So equal bands barely enrich for serious errors; only band 5 holds them.
If Noah wants more serious errors in the set (still weighted back), the bands should be unequal, for
example the top 1%, 1 to 5%, 5 to 20% and the rest. That is a one-line change and a re-run.

What was excluded:

- Nothing for being dull. No filter for loudness, cross-talk, names, pipeline joins, record-backing or
  deletions. 8 CORAAL clips measure below the site's -42 dBFS floor for a card; they are in.
  48 of the 300 are sentences the engine left out entirely (CORAAL 24, EdAcc 13, Supreme Court 11).
- One stale sentence: `coraal-b3-009` (Qwen3, DCA_se3_ag1_m_04_1). Today's alignment has no error there.
  The test is the one `severity.py sample-more` uses, plus "an error still exists". The next sentence in
  the band's random order replaced it.
- Existing cards were **not** excluded. None of the 300 falls on a card ever published (checked
  against `findings/site/card-ids.csv`: same recording and engine, start inside the sentence). I did not
  check against the rating page's spots; with 14,676 spots some overlap is likely and does no harm.
- No two cards are the same reference sentence.
- Engines came out as drawn: Supreme Court Parakeet 31, Nemotron 27, Whisper 23, Qwen3 19; CORAAL
  Whisper 32, Qwen3 24, Nemotron 23, Parakeet 21; EdAcc Qwen3 29, Whisper 26, Parakeet 25, Nemotron 20.
  The draw is not balanced by engine. An engine with more error sentences gets more cards.

The CSV's columns: id, corpus, part, recording, engine, sentence, start, end (the sentence, seconds),
clip_start, clip_end, score, band, band_pool, band_drawn, weight, seed, order_in_band, status, n_sub,
n_del, n_ins, speech_dbfs_before, gain_db, clip_bytes, existing_card, clip_file.

### 4. The cards and the page

- Each card is laid out as `build_site.make_card()` does it: the same clip window (`clips.snap_window`),
  the same loudness step (`clips.normalize_clip`), the same reference line (`reference_by`), the same
  waveform, the same "Show normalized text" data. Clips run 19 to 38 seconds, 32 on average.
- The highlighted reference words and the yellow band on the waveform are the whole drawn sentence.
  The proof ring falls on the engine's differences inside it. A second engine sits behind "For
  comparison", one that wrote the sentence with no error when there is one.
- The top line reads "Randomly drawn error", not an error type: nobody has classed these. The title
  gives the engine and the count of words substituted, left out and added. The fold gives the band,
  the score and where it is. The foot says "Not checked by ear."
- The page copies the site's current `listen.js`, `compare.js`, `cards.js`, `menu.js`, `site.js`,
  `tokens.css` and `site.css` at build time, as `build_site.fill()` does. If those change, run
  `python tools/overnight2_random_cards.py page` to refresh the copies; that does not cut audio again.
- The page has no rating questions. It only shows the cards.
- `build` took about 25 minutes, mostly seeking inside the hour-long Supreme Court MP3s. No GPU.
- In git terms: `cards-data.js` is 2.3 MB and `index.html` 110 KB. Neither is ignored. The lead may
  prefer to leave `cards-data.js` out of the commit, since `build` remakes it exactly.
- The script reads the line-ups' cache and never writes it. Its only imports that touch other tools are
  read-only uses of `severity`, `lineup`, `clips`, `build_site`, `reference_by`, `semantic_distance`.

### 5. What Noah must decide

1. **Publish or not.** The 11 Nov rule "blame the engine only when the engine is to blame", the 14 Nov
   quality check, the 14 Nov "no deletion cards" and the 20 Nov "no card where most engines agree
   against the record" all exist because unfiltered cards mislead. A random set breaks every one of
   them on purpose. If it goes public it needs its own page and wording that says so, and an entry in
   `site-decisions.md`. It should not be mixed into the data-set pages.
2. **Rate the sentence, or the spot?** The rating page shows five blind versions of a few seconds. These
   cards show one named engine against the reference over a whole sentence. For ratings that compare
   with the existing ones, the random sentences would have to be turned into blind spots
   (`build_spots.py` format). For "how serious is a typical error", a card with one severity question is
   closer to `rate_100.py`. This choice comes before any storage design.
3. **Where ratings are stored.** Today every answer is `evaluations/<uid>__<spot>` and `rate.js` tags
   where the spot came from (targeted, ordinary, check). Options: a new pool name ("random") with ids
   that cannot collide (these ids start `scotus-b1-`, `coraal-b…`, `edacc-b…`), or a separate collection.
   Either way the stored row needs the card id, so the weight can be joined from the sample CSV. A new
   collection means new Firestore rules, which Noah's 15 Nov permission covers but which I did not touch.
   `publish_tallies.py` and `read_ratings.py` would need to keep the pools apart.
4. **Who rates.** If only Noah rates them, the local page is enough and nothing needs publishing. If
   outsiders rate them, the CUNY HRPP review noted on 23 Nov still stands.
5. **Licences.** What the project's notes already say (`site-decisions.md` "Licences", `going-public.md`):
   - Supreme Court audio: public domain. No issue.
   - EdAcc: CC BY-SA 4.0. May be shown with credit and a note of changes. The site's credits block
     (`CREDITS` in `build_site.py`) has the wording.
   - CORAAL: CC BY-NC-SA 4.0. May be shown with credit on a non-commercial page; no ads or paid tier;
     the page must not forbid copying the clips; each clip needs the credit, the licence link and
     "clipped, re-encoded". `going-public.md` also says CORAAL material should not be merged with EdAcc
     material into one adapted work, and advises a separate CORAAL page and file. My local page shows the
     three data sets behind buttons on one page and has **no credits block**. That is fine on this
     laptop. Before publishing, it needs the credits and probably one page per data set.
   - CORAAL bleeps names in the audio. Random clips will include bleeps; the rating page leaves bleeped
     spots out, a random set should not, so the page should say what a bleep is.
   - Hosting 116 MB more audio on Cloudflare Pages is within what the site already does (323 MB of clips).
6. **The bands.** Keep five equal bands (close to a plain random sample), or switch to unequal bands
   that hold more serious errors. See the caution in section 3.
7. **The score's meaning.** If Noah wants bands by *interest* and not severity, a card model would have
   to be fitted on inputs that exist for every sentence. The present card models use judge answers and
   search flags, which exist only for the spots.

### Could not do

- I did not listen to any clip. The check was by browser automation: the clip loads, seeks and plays,
  and the words light up. Whether each clip's window sits well on its sentence by ear is unchecked.
- I did not add rating questions or any storage. That waits on decisions 2 and 3.
- I did not check the 300 against the rating page's spots or the judged severity samples for overlap.
- The sentence tables are from 5 Dec. Sentences whose words changed since then are caught by the stale
  test, but a sentence that became an error only after 5 Dec is not in the pool at all. After the
  Nemotron repair of 8 Dec this is a small number of Nemotron sentences.
- Sentence times in the tables come from the engines' word times. For a sentence an engine left out
  with no time of its own (start equal to end in 13% to 31% of rows), the clip is centred on a borrowed
  time and may sit a little off the speech.
- No entry was added to `tools/README.md`, `findings/README.md` or the map (no existing file was to be
  edited), so `test_repo_map.py` will fail on the new tool until the lead adds the lines.


# Part C: where the normalizer changes what is scored

*Unchanged from `findings/overnight-2/parts/C-normalizer-quirks.md`, with headings moved down one level.*

## Part C: where the normalizer changes what is scored

Checked 11 December 2026 by a Claude Code sub-agent (AI). No GPU, no network, no paid calls, nothing
transcribed again. Script: `tools/overnight2_normalizer_quirks.py` (about 20 minutes on 16 processes;
reads the stored transcripts on `D:`; writes only new files). Every recording of the four data sets and
all four engines was scored again: 730 recordings, 2,920 engine transcripts, not a sample. Its benchmark
scores are identical to `findings/recordings.csv` for 2,920 of 2,920, which the script checks each run.

Tables, all in `findings/overnight-2/`: `C-probes.csv`, `C-probe-pairs.csv`, `C-contractions.csv`,
`C-contraction-pairs.csv`, `C-other-rules.csv`, `C-other-pairs.csv`, `C-word-forms.csv`,
`C-wer-switches.csv`.

### Summary

- **Holds:** the leader in each column of the paper's Table 2 (Qwen3 on the Supreme Court and EdAcc,
  Nemotron on CORAAL and Earnings-22 once its row is updated) stays the leader when contraction
  expansion, the filler rule or the "hm" rule is switched off, one at a time, and the scores counted
  again. Apart from the choice to drop fillers (worth 0.9 to 2.2 points to the leader on CORAAL,
  Earnings-22 and EdAcc), no quirk found here moves the best engine's figure on a data set by more than
  about a point.
- **Changes:** on the Supreme Court, Parakeet is ahead of Whisper (5.47 against 5.52) only because
  contractions are expanded. Parakeet spells contractions out: the record has "it's", "that's" and the
  like 41,448 times and Parakeet wrote them 29,312 times. With contractions left as written, Parakeet is
  6.79 and last; Whisper is 5.62.
- **Changes to last night's audit (item 8):** with the "hm" rule switched off and everything rescored,
  Nemotron is 12.76 on CORAAL and still first (Qwen3 12.85), not "about 13.3, third". That estimate was
  an upper bound; the exact cost is 0.60 points, not 1.12. And dropping fillers spares Parakeet and
  Nemotron 0.9 points on the Court, not "about 2": the rest of that gap was contractions and numbers.
- **Faults in the project's own rules** (small; none changes an order): on Earnings-22 every word the
  reference ends with an ellipsis character ("uh…", "the…") leaves a scored token ".." that no engine can
  match (2,273 of them, 0.23 points on every engine); "$12.3 million" against the same amount in words is two errors (0.08 to 0.10 points on
  Earnings-22 for three engines, 0.02 for Whisper); a possessive in EdAcc's all-capitals reference
  ("PEOPLE'S") never matches the engine's "people's" (0.08 to 0.09 points); "mm-mm" (a no) is deleted;
  "under standing" against "understanding" is forgiven as a spacing difference.
- **Paper wording:** the benchmark rule does more than fix "differences nobody can hear". It also
  treats "gonna" as "going to", "'cause" as "because" and "it's" as "it is", which can be heard. On
  CORAAL that hides 0.25 points of difference for Nemotron and 0.42 to 0.58 for the other three. This
  supports the paper's point that engines tidy speech by different amounts, and that Nemotron tidies
  least; it is worth one sentence in section 2.3 or 3.5.
- **Nothing to cut.** No figure in the paper changes because of anything here.

---

### 1. What the scoring does to a contraction

The benchmark rule is OpenAI's English normalizer (package `whisper_normalizer` 0.1.15), applied one
word at a time, with the project's rules before and after it (`normalize.py`, `harmonise.py`). I ran
181 test sentences through it (`C-probes.csv`: OpenAI's on the whole sentence, OpenAI's word by word,
the benchmark rule, lower case only, and the NCRA rule) and 68 test pairs (`C-probe-pairs.csv`: errors
counted between a made-up reference and engine line under each rule).

| Form | What the benchmark rule makes of it | Surprise |
|---|---|---|
| I'd, he'd | "i would", always | "I'd seen it" becomes "i would seen it". Against "I had seen it" the project's `settle_contractions` forgives it (0 errors; OpenAI's alone counts 1). |
| he's, it's, that's (a pronoun) | "he is"; "he has" only before "been", "got", "gotten" | "He's finished" (has) becomes "he is finished"; forgiven against "he has finished" by the same fix. |
| the court's (any other word) | OpenAI's: "the court is". The project: "the courts" (possessive = plural) | "the court's going to rule" against "the court is going to rule" is **2 errors**, made by the project's plural rule; OpenAI's alone counts none. |
| Respondents' | apostrophe dropped | same as the plural, by design. |
| 'cause, cause | "because", both | The noun too: "probable cause" becomes "probable because", on both sides. |
| gonna, wanna, gotta, kinda, sorta, dunno, woulda | "going to", "want to", ... | An engine that writes "going to" for a spoken "gonna" is scored as correct. |
| I'ma, imma | "i am going to" | "I'mma" becomes "i mma"; CORAAL's own spelling "I'm'a" is not known either. |
| finna, tryna, lemme, gimme, 'em, goin' | left as written | "tryna" against "trying to" is 2 errors; "gonna" against "going to" is none. |
| y'all | "you all" | "ya'll" becomes "ya will". |
| ain't | "aint", one word | against "isn't" ("is not") it is 2 errors for one changed word. |
| can't | "cannot" (OpenAI's "can not", joined by the project) | none. |
| it's / its, who's / whose, they're / their, we're / were | "it is" against "its" | a one-word sound-alike costs **2 errors**, not 1. |
| don’t with a curly apostrophe | "don t" | 2 errors against "don't". Almost never happens: one such word in the four references, none from the engines. |

### 2. Contractions: how often, and what the rule hides or creates

`C-contractions.csv` has one row per data set, engine and rule (27 rules), with:

- how often the form is written in the reference and by the engine;
- **hidden**: places the benchmark rule scores as the same words although the written words differ
  ("gonna" against "going to", "it's" against "it is", "court's" against "courts");
- **charged**: errors in short stretches (eight words or fewer a side) that contain the form;
- **created, written the same**: errors charged although both sides wrote the same words;
- **extra errors, one-word swap**: one written word against one written word that costs more than one
  error ("it's" / "its");
- **errors made by the plural rule**: "court's" against "court is".

`C-contraction-pairs.csv` lists the ten commonest written pairs behind each count.

**How often the forms are written** (reference; then Qwen3 / Whisper / Parakeet / Nemotron):

| Data set | Form | Reference | Engines |
|---|---|---|---|
| Supreme Court | 's on a pronoun | 41,448 | 41,052 / 39,181 / **29,312** / 41,569 |
| | 're | 13,058 | 12,984 / 12,693 / **8,415** / 13,325 |
| | 'm | 6,503 | 6,110 / 5,867 / **3,744** / 6,308 |
| | 've | 3,289 | 3,305 / 3,359 / **1,530** / 3,344 |
| | n't (other than can't, won't) | 25,774 | 25,336 / 24,585 / 25,013 / 24,852 |
| | cause (the noun) | 1,563 | 1,592 / 1,543 / 1,549 / 1,618 |
| | gonna | 0 | 23 / 4 / 361 / 428 |
| CORAAL | cause | 4,263 | 718 / 111 / 448 / **3,525** |
| | gonna | 3,129 | 2,233 / 1,107 / 3,411 / 3,345 |
| | wanna | 1,908 | 47 / 15 / 515 / **1,542** |
| | ain't | 1,076 | 867 / 836 / 878 / 1,050 |
| | tryna, finna, lemme, gimme | 367 | under 25 each engine |
| Earnings-22 | gonna | 533 | 30 / 11 / 476 / 360 |
| EdAcc | wanna | 178 | 20 / 1 / 18 / 204 |

Parakeet un-contracts the Supreme Court's speakers (it keeps "n't" but spells out "'s", "'re", "'m",
"'ve"). Nemotron keeps CORAAL's informal forms; Qwen3 and Whisper write the standard ones.

**Hidden: scored the same, written differently** (places; Qwen3 / Whisper / Parakeet / Nemotron):

| Data set | Rule | Places | Commonest pair (reference > engine) |
|---|---|---|---|
| Supreme Court | 's on a pronoun | 2,113 / 2,012 / **12,115** / 1,989 | it's > it is; that's > that is; there's > there is |
| | 're | 1,092 / 826 / **4,754** / 858 | you're > you are |
| | 'm | 556 / 436 / **2,443** / 420 | |
| | 've | 255 / 290 / **1,637** / 276 | |
| | 's on any other word | 694 / 697 / 908 / 627 | respondent's > respondents'; humphrey's > humphreys |
| | s' | 557 / 631 / 580 / 638 | |
| | gonna | 22 / 4 / 349 / 422 | going to > gonna |
| CORAAL | cause | 3,171 / 3,542 / 3,113 / **698** | cause > because (9,720 of the 9,810 are this way round) |
| | wanna | 1,707 / 1,697 / 1,407 / **579** | wanna > want to |
| | gonna | 1,090 / 1,879 / 178 / 216 | gonna > going to (3,089); going to > gonna (269) |
| | kinda, sorta | 16 / 16 / 454 / 635 | kind of > kinda |
| | gotta | 282 / 325 / 136 / 158 | |
| Earnings-22 | gonna | 499 / 498 / 251 / 314 | |
| | 're | 405 / 441 / 385 / 408 | |
| EdAcc | cause | 28 / 12 / 12 / 220 | because > cause (Nemotron) |
| | wanna | 140 / 143 / 137 / 55 | |

All contraction rules together, hidden places as points of word error rate (one place taken as one
error; Qwen3 / Whisper / Parakeet / Nemotron):

| | Supreme Court | CORAAL | EdAcc | Earnings-22 |
|---|---|---|---|---|
| Hidden, all contraction rules | 0.18 / 0.17 / **0.73** / 0.19 | 0.49 / 0.58 / 0.42 / **0.25** | 0.33 / 0.33 / 0.30 / 0.37 | 0.21 / 0.23 / 0.18 / 0.20 |
| of which "'s", "'re", "'m", "'ve", "'d", "'ll", "n't" | 0.14 / 0.13 / 0.68 / 0.14 | 0.07 / 0.08 / 0.06 / 0.06 | 0.19 / 0.19 / 0.18 / 0.21 | 0.12 / 0.13 / 0.11 / 0.12 |
| of which "cause" | 0.00 | 0.19 / 0.22 / 0.19 / 0.04 | 0.01 / 0.00 / 0.00 / 0.07 | 0.00 |
| of which gonna, wanna, gotta, kinda | 0.00 / 0.00 / 0.01 / 0.01 | 0.20 / 0.25 / 0.15 / 0.11 | 0.12 / 0.12 / 0.10 / 0.08 | 0.07 / 0.07 / 0.04 / 0.05 |
| of which possessive against plural | 0.04 / 0.04 / 0.05 / 0.04 | 0.03 / 0.02 / 0.03 / 0.02 | 0.01 | 0.03 |

**Created: errors the rule makes.**

| What | Supreme Court | CORAAL | EdAcc | Earnings-22 |
|---|---|---|---|---|
| Extra errors when one word is swapped for one word ("it's" / "its", "you're" / "your", "ain't" / "didn't") | 379 to 469 errors (0.01 points) | 1,224 to 1,604 (0.07 to 0.10) | 333 to 369 (0.11 to 0.12) | 280 to 360 (0.03 to 0.04) |
| "court's" against "court is" (the plural rule) | 423 to 597 (0.01 to 0.02) | 231 to 294 (0.01 to 0.02) | 19 to 30 (0.01) | 66 to 82 (0.01) |
| Same words on both sides, still charged | 2 to 10 | 0 | **238 to 274 (0.08 to 0.09)** | 0 to 5 |

The EdAcc row is a fault. `harmonise.py`'s possessive pattern (`_POSSESSIVE`) matches a lower-case "'s"
only. EdAcc's reference is all capitals, so "PEOPLE'S" is not seen as a possessive, goes to OpenAI's
normalizer as it is and becomes "people is"; the engine's "people's" becomes "peoples". Two errors each
time the engine was right: "children's", "people's", "master's", "friend's", "dad's", "mom's" are the
commonest. About 130 places an engine, the same for all four.

**Counted exactly: the benchmark rule with contractions left as written.** The script scored everything
again with OpenAI's contraction list emptied (titles kept) and an apostrophe inside a word kept, so
"don't" matches only "don't" (`C-wer-switches.csv`, rule `no_contractions`).

| Pooled word error rate, % | Supreme Court | CORAAL | EdAcc | Earnings-22 |
|---|---|---|---|---|
| Benchmark, Qwen3 / Whisper / Parakeet / Nemotron | 4.12 / 5.52 / 5.47 / 4.87 | 12.75 / 16.33 / 13.05 / 12.16 | 10.85 / 13.24 / 12.58 / 12.73 | 10.78 / 12.23 / 11.42 / 10.48 |
| Contractions left as written | 4.34 / 5.62 / **6.79** / 5.10 | 13.73 / 17.37 / 13.90 / 12.82 | 11.62 / 13.94 / 13.31 / 13.53 | 11.15 / 12.53 / 11.73 / 10.83 |
| Change, points | +0.22 / +0.10 / **+1.32** / +0.23 | +0.98 / +1.04 / +0.84 / +0.65 | +0.77 / +0.70 / +0.74 / +0.80 | +0.38 / +0.30 / +0.31 / +0.35 |
| of it, more errors (as points of the benchmark's word count) | +0.10 / -0.06 / +1.12 / +0.08 | +0.41 / +0.33 / +0.27 / +0.13 | +0.25 / +0.08 / +0.14 / +0.20 | +0.20 / +0.10 / +0.12 / +0.17 |

Most of the change outside Parakeet's Supreme Court figure is arithmetic: "don't" is one word instead
of two, so the reference has 1.6% to 4.5% fewer words to divide by. The real movement is in the last
row. It is smaller than the "hidden" count because an unexpanded contraction also turns some two-error
swaps ("it's" / "its") back into one.

Orders with contractions left as written: Supreme Court Qwen3, Nemotron, Whisper, Parakeet (benchmark:
Qwen3, Nemotron, Parakeet, Whisper). CORAAL Nemotron, Qwen3, Parakeet, Whisper (same). EdAcc Qwen3,
Parakeet, Nemotron, Whisper (same). Earnings-22 Nemotron, Qwen3, Parakeet, Whisper (same).

### 3. The other rules

`C-other-rules.csv` has the same columns for 17 other kinds of word; `C-other-pairs.csv` the commonest
written pairs; `C-word-forms.csv` how often each filler and back-channel spelling is written.

**"mm-hmm", "uh-huh", "mhm" (yes sounds).** The project's alternates list turns all of them into one
counted word, "uhhuh". OpenAI's alone deletes "mm-hmm" and "mhm" and turns "uh-huh" into "huh".

- CORAAL's reference has 16,917 of them (14,007 "Mm-hm", 2,898 "Uh-huh"). The engines wrote 1,942
  (Qwen3), 1,259 (Whisper), 3,845 (Parakeet) and 2,511 (Nemotron). So at least 13,072 to 15,658 of the
  reference's are unmatched for each engine: **0.80 to 0.96 points of every engine's CORAAL error rate
  is a missing "mm-hmm"**, mostly the interviewer's. The spread between engines is 0.16 points.
- "Mm-hmm" against "mm hmm" written as two words is 1 error: each half alone is a filler and is dropped.
- "Mm-hmm" against "Mm" or "hm" is 1 error: the hum is dropped, the yes is counted. Nemotron writes "hm"
  17,809 times on CORAAL, where the reference mostly has "Mm-hm".
- "uh-huh" against "mm-hmm" is 0 errors, by design. Two yes sounds or two spellings of one ("Mm-hm" /
  "Mm-hmm") were scored as the same at 697 to 2,512 places an engine on CORAAL.

**"uh-uh", "mm-mm", "huh-uh" (no sounds).** "uh-uh" becomes "uhuh" and counts. **"mm-mm" is deleted:**
the alternates list turns it into "mmmm" and the "hm" rule then drops it. CORAAL's reference has 474
"Mm-mm"; an engine that writes "no" there is charged an added word. "huh-uh" (no) becomes "huh", the
same token as the question "huh?". At most 0.03 points on CORAAL.

**"hm" (the project's own filler rule).** Counted exactly by rescoring with the rule off (rule `no_hm`):
Nemotron +0.60 on CORAAL and +0.56 on EdAcc; every other engine +0.09 to +0.10 on CORAAL and +0.01 on
EdAcc; nothing on the other two data sets. See section 5 for what that does to last night's figures.

**"uh", "um" (fillers OpenAI drops).** Counted exactly by rescoring with fillers kept (rule
`fillers_kept`; "uh", "um", "hmm", "mm", "mhm", "hm" all count as words):

| Pooled word error rate, % | Supreme Court | CORAAL | EdAcc | Earnings-22 |
|---|---|---|---|---|
| Fillers kept, Qwen3 / Whisper / Parakeet / Nemotron | 4.13 / 5.54 / 6.38 / 5.74 | 14.11 / 17.84 / 13.39 / 13.01 | 13.07 / 15.20 / 13.68 / 14.07 | 14.13 / 15.46 / 12.82 / 11.78 |
| Change, points | +0.01 / +0.02 / **+0.91 / +0.87** | +1.36 / +1.51 / +0.34 / +0.85 | +2.22 / +1.97 / +1.10 / +1.34 | **+3.36 / +3.23** / +1.40 / +1.30 |

The record at the Court has no fillers and Parakeet and Nemotron write them (26,461 and 21,678 "uh"),
so they gain 0.9 points from the rule there. Earnings-22's reference keeps fillers (31,973 "uh") and
Qwen3 and Whisper leave them out (75 and 1,154), so they gain 3.2 to 3.4 points there. With fillers
kept, Earnings-22 reads Nemotron, Parakeet, Qwen3, Whisper and CORAAL reads Nemotron, Parakeet, Qwen3,
Whisper.

**Fillers nobody drops: "er", "ah", "eh", "huh", "uhh", "umm", "uhm", "erm".** They are not on OpenAI's
list, so each one written on one side only is an error. Errors in stretches that contain one: 0.10 to
0.12 points on CORAAL and Earnings-22, 0.19 to 0.27 on EdAcc, nothing on the Court. "oh" is a word too
(and becomes "0"): CORAAL's reference has 6,560 and Whisper wrote 4,074.

**A scored token with no letters: "..".** OpenAI's normalizer, given one word that ends in the single
ellipsis character, leaves ".." as a token of its own ("wait…" becomes "wait ..", "uh…" becomes "..").
Earnings-22's reference marks trailing-off speech that way on 2,264 words ("uh…" 186 times, "the…" 150,
"um…" 98, "to…" 68); the other three references never do. That makes 2,273 such tokens. No engine
writes one, so each is a missing word: **0.23 points on every engine on Earnings-22**. Whisper's own
"..." leaves about 500 such tokens on the Court and on CORAAL (0.02 and 0.03 points, Whisper only).

**Numbers.** Mostly they work: from a few hundred places (EdAcc) to 18,065 (Nemotron on Earnings-22)
where a number in words and the same number in digits score as the same ("twenty twenty one" = "2021", 886 times on Earnings-22).
The surprises, from the probes and the commonest charged pairs:

| Input | Benchmark rule | What happens |
|---|---|---|
| "$12.3 million" against "twelve point three million dollars" | "$12.3 1000000" against "$12300000" | **2 errors.** The project's "$" rule turns "$12.3" into "12.3 dollars" before the scale word is read. OpenAI's alone counts none. Earnings-22: 787 / 227 / 895 / 975 errors (0.08 / 0.02 / 0.09 / 0.10 points); the Court 30 to 438. Whisper writes "$742 million" like the reference, so it is charged least. |
| "one and a half" against "1.5" or "1 1/2" | "one and a half" | 4 and 3 errors. |
| "five dollars and twenty-five cents" against "$5.25" | "$5 and 25 cents" | 4 errors. |
| "twenty-four thousand" against "24,000" | "24 1000" | 2 errors: the hyphen stops the number being read whole. CORAAL writes years as "two-thousand fifteen". |
| "ninth" against "9th" | "ninth" | 1 error. It is the only ordinal OpenAI's table misses ("eighth" is "8th"). CORAAL: 103 across the four engines ("ninth grade"). |
| "count one, two" against "count one two" | "one 2" against "12" | 2 errors for a comma: a number run stops at punctuation. 0.01 points at most. |
| "wait one second" | "wait 12nd" | Both sides get the same, so no error; "second" is read as an ordinal. |
| "oh" | "0" | "Oh, I see" is "0 i see" on both sides. Harmless unless an engine writes a real "0". |
| "five o'clock" against "5:00" | "5 oclock" against "5 00" | 1 error (OpenAI's alone: "50 clock", 2). |
| "a hundred dollars" against "$100" | "a $100" | 1 error. |
| "the nineties" against "the 1990s" | "90s" / "1990s" | 1 error. |
| "2/3", "50/50" | "2 3", "50 50" | "two thirds" is "2 thirds": 1 error. |

All errors in short stretches that contain a number: 0.10 to 0.15 points on the Court, 0.26 to 0.44 on
CORAAL, 0.25 to 0.47 on EdAcc, 0.74 to 0.87 on Earnings-22. That is a ceiling for every number quirk
together; most of those errors are real (a wrong figure). The part that is only how the number was
written (the NCRA rule reads both sides as the same) is 0.01 points or less everywhere but Earnings-22,
where it is 0.07 / 0.01 / 0.08 / 0.09.

**Titles and abbreviations.** OpenAI's list expands "mr", "mrs", "dr", "st", "prof", "gen", "sen",
"rep", "gov", "pres", "rev", "hon", "col", "lt", "jr", "sr", "esq", "asst", "assoc", "capt", "ald"
wherever they stand. "Main St." is "main saint"; "the sales rep" is "the sales representative"; "next
gen" is "next general". Both sides get the same, so the only effect is to hide "Mr." against "Mister"
(555 across the four engines at the Court) and "rep" against "representative". Hidden places: 0.01
points at most. "Ms." against "Miss" is **not** evened out and is charged (it turned up five times in
the random draw for the notebook; at most 133 errors an engine at the Court).

**Spelling.** British to American, from OpenAI's table: 274 to 522 hidden places on Earnings-22 for
three engines ("colour", "tonnes", "aluminium", "labour"), 0.01 to 0.05 points. Nothing surprising.

**Hyphens, compounds and spacing.** OpenAI's splits at a hyphen; the project then forgives a stretch
whose letters are the same when a hyphen was written, or the pair is on its 1,350-pair list
(`spacing-pairs.csv`). Hidden places: 0.16 to 0.30 points on the Court, 0.12 to 0.19 on CORAAL, 0.11 to
0.13 on EdAcc, **0.40 to 0.46 on Earnings-22** ("long term" / "long-term", "year on year" /
"year-on-year"). Two things to know:

- **Nobody has marked the list.** All 1,350 rows have an empty `verdict`; every pair is decided by
  Claude's suggestion (1,150 "same", 109 "your call" forgiven, 91 "different").
- One "same" pair is wrong: **"under standing" / "understanding"** (nine places, all at the Court, all
  the record's "under standing", the legal term). An engine that writes "sufficient understanding" for
  "sufficient under standing" is scored as correct. "on to" / "onto", "in to" / "into", "may be" /
  "maybe" are marked different and charged (about 60 to 90 each way across the engines at the Court).

**Brackets and parentheses.** OpenAI's deletes anything in parentheses; the project keeps section
letters ("3553(e)" = "3553 e"; 3,380 to 3,503 hidden places an engine at the Court, by design). Because
the scoring normalizes one word at a time, a note of several words is **not** deleted: "(Laughter and
applause.)" becomes "laughter and applause", three scored words. The references hold almost none (six
such notes in the Court's 258 transcripts, nine broken tags in CORAAL's, none in the other two), so it
does not show in the counts.

**Symbols.** "&" is deleted: "you & me" against "you and me" is 1 error; "R&D" is "r d"; "AT&T" is "at
t" (forgiven against "ATT", 128 places at the Court).

**Roman numerals, "versus", "OK", "alright", "etc."** work as `harmonise.py` says. "II" against "two"
is forgiven 104 times and charged 165 times at the Court, across the four engines. The rule turns a Roman
numeral into a number only after "Article", "Title", "Chapter" or "Part"; I did not check what the
charged ones follow.

**What deletes whole words:** "uh", "um", "hmm", "mm", "mmm"; "hm" and any word of only h's and m's;
"mm-mm"; a one-word note in brackets or parentheses; "&"; "subsection" inside a citation. Nothing else.
Repeated words and cut-off words are kept.

### 4. How far each quirk can move a word error rate, and what depends on it

Points of pooled word error rate, Qwen3 / Whisper / Parakeet / Nemotron. "Exact" rows are from rescoring
with the rule off. The others are upper bounds: every place counted as one error.

| Quirk | Supreme Court | CORAAL | EdAcc | Earnings-22 |
|---|---|---|---|---|
| Fillers dropped (exact) | 0.01 / 0.02 / 0.91 / 0.87 | 1.36 / 1.51 / 0.34 / 0.85 | 2.22 / 1.97 / 1.10 / 1.34 | 3.36 / 3.23 / 1.40 / 1.30 |
| Contractions expanded (exact, change in rate) | 0.22 / 0.10 / 1.32 / 0.23 | 0.98 / 1.04 / 0.84 / 0.65 | 0.77 / 0.70 / 0.74 / 0.80 | 0.38 / 0.30 / 0.31 / 0.35 |
| Contractions expanded (hidden places, bound) | 0.18 / 0.17 / 0.73 / 0.19 | 0.49 / 0.58 / 0.42 / 0.25 | 0.33 / 0.33 / 0.30 / 0.37 | 0.21 / 0.23 / 0.18 / 0.20 |
| "hm" rule (exact) | 0.00 | 0.10 / 0.09 / 0.09 / 0.60 | 0.01 / 0.01 / 0.01 / 0.56 | 0.00 |
| "mm-hmm" counted as a word (bound: errors in stretches with one) | 0.01 | 1.27 / 1.40 / 1.18 / 1.26 | 0.00 to 0.04 | 0.01 |
| Hyphens and spacing forgiven (bound) | 0.24 / 0.16 / 0.20 / 0.30 | 0.17 / 0.19 / 0.15 / 0.12 | 0.11 / 0.13 / 0.12 / 0.11 | 0.40 / 0.46 / 0.41 / 0.45 |
| Numbers in words = digits (hidden places, bound) | 0.23 / 0.09 / 0.12 / 0.47 | 0.15 / 0.32 / 0.21 / 0.23 | 0.15 / 0.28 / 0.28 / 0.12 | 0.47 / 0.35 / 0.57 / 1.84 |
| Number formats still charged (same under the NCRA rule) | 0.01 / 0.00 / 0.01 / 0.01 | 0.01 | 0.00 to 0.01 | 0.07 / 0.01 / 0.08 / 0.09 |
| Section letters in parentheses kept (bound) | 0.11 / 0.10 / 0.11 / 0.11 | 0.00 | 0.00 | 0.00 |
| One-word sound-alike costs two ("it's" / "its") | 0.01 | 0.09 / 0.07 / 0.10 / 0.09 | 0.11 / 0.11 / 0.12 / 0.11 | 0.03 / 0.03 / 0.04 / 0.03 |
| ".." left from "uh…" | 0.00 / 0.02 / 0.00 / 0.00 | 0.00 / 0.03 / 0.00 / 0.00 | 0.00 / 0.01 / 0.00 / 0.00 | 0.23 / 0.23 / 0.23 / 0.23 |
| Capitals and "'S" (EdAcc) | 0.00 | 0.00 | 0.09 / 0.08 / 0.08 / 0.09 | 0.00 |
| "er", "ah", "huh", "uhh" not on the filler list (bound) | 0.00 | 0.12 / 0.10 / 0.10 / 0.12 | 0.27 / 0.20 / 0.19 / 0.25 | 0.10 |
| "court's" = "courts" but not "court is" | 0.01 / 0.01 / 0.02 / 0.02 | 0.02 / 0.02 / 0.01 / 0.02 | 0.01 | 0.01 |
| Titles, spelling, alternates, Roman numerals, initialisms (hidden, bound, together) | 0.07 / 0.03 / 0.02 / 0.07 | 0.04 / 0.06 / 0.02 / 0.02 | 0.05 / 0.04 / 0.03 / 0.06 | 0.10 / 0.10 / 0.06 / 0.06 |

**Paper claims that touch these.**

1. **Table 2** (`final-paper/paper.md` 344-351). The leaders hold under every switch. Two orders behind
   the leader depend on a rule:
   - Supreme Court, Parakeet 5.47 against Whisper 5.52: holds only with contractions expanded (6.79
     against 5.62 without). Parakeet beats Whisper in 122 of the 258 arguments under the benchmark rule.
     The paper does not lean on this order, but if a sentence ever says "Whisper is last on the Court",
     it should say "level with Parakeet".
   - Earnings-22, Qwen3 second (10.78) ahead of Parakeet (11.42): holds only with fillers dropped (14.13
     against 12.82 with them kept).
   - CORAAL, Nemotron first: holds under every switch, by 0.59 points as published, 0.08 with the "hm"
     rule off (12.76 against Qwen3's 12.85), 0.38 with fillers kept (13.01 against Parakeet's 13.39).
2. **"about 4% on the Supreme Court and about 11 to 12% on the other three data sets"** (line 341).
   Holds. The Earnings-22 and CORAAL figures carry two things a reader would not guess: about 0.2 points
   of ".." tokens on Earnings-22 and about 0.8 to 1.0 points of unmatched "mm-hmm" on CORAAL, on every
   engine.
3. **The description of the benchmark rule** (lines 256-258: "plus a few fixes for differences nobody
   can hear"). True of the project's fixes; not true of OpenAI's part, which evens out "gonna" / "going
   to", "'cause" / "because" and "it's" / "it is". Suggested addition: "It also treats a contraction
   and its full form, and "gonna" and "going to", as the same words, so it cannot see an engine
   tidying those."
4. **"Engines also edit the speaker, each in its own way"** (section 3.5, lines 503-508). The counts here
   agree and could be cited. On CORAAL the reference writes "cause" 4,263 times; where the engine wrote
   the other form and was scored as correct, Qwen3 did so 3,171 times, Whisper 3,542, Parakeet 3,113,
   Nemotron 698. For "gonna" (3,129): 1,090 / 1,879 / 178 / 216. For "wanna" (1,908): 1,707 / 1,697 /
   1,407 / 579. At the Court, Parakeet spelled out about 12,100 of the record's 41,448 "it's"-type
   contractions; the others about 2,000 each. (A few of each count run the other way, engine informal
   and reference formal: 90 of 9,810 for "cause", 269 of 3,363 for "gonna", across the four engines.)
5. **"Qwen3 reaches 95% accuracy on 78% of the Supreme Court arguments under the benchmark rule"** (line
   370). Matches (77.5%). It is sensitive to the rule even with punctuation ignored: 74.4% with
   contractions left as written, 68.2% under OpenAI's normalizer alone on whole texts, 50.4% under the
   NCRA rule (part D). Parakeet goes from 34.1% to 8.5% with contractions left as written.
6. **The restart, African American English and severity figures** do not use the normalizer's contraction
   or number rules in a way these quirks reach. Not affected. (The grammar-feature counts come from
   `tools/find_edits.py`'s own patterns; "ain't" becoming "aint" does not touch them.)

### 5. Corrections to last night's audit (`findings/overnight-audit/parts/08-verbatim-accents.md`)

1. **A4(a), "Nemotron's CORAAL lead exists only under the 'hm' rule ... would be up to 1.12 points
   higher (about 13.3, third)".** That was each "hm" taken as an added word. Rescored with the rule off:
   Nemotron 12.76 (+0.60), Qwen3 12.85, Parakeet 13.15, Whisper 16.42. Nemotron is still first, by 0.08
   points instead of 0.59. About half of Nemotron's "hm" words sit where the reference has "Mm-hm", which
   is an error with or without the rule. On EdAcc the exact figure is 13.29 (+0.56), last of the four by
   0.04 (Whisper 13.25); last night's "about 13.35, last" holds. Suggested table note for the paper:
   "Nemotron's lead on CORAAL is 0.6 points with every spelling of "hm" treated as a filler and 0.1
   without." The site's "it leads only because we count every spelling of "hm" as a filler"
   (`tools/findings_page.py` line 187) should become "almost all of its lead comes from counting ...".
   I did not edit it.
2. **A5 item 2, "The benchmark rule spares Parakeet and Nemotron about 2 points there" (fillers, the
   Court).** With fillers kept and nothing else changed: Parakeet +0.91, Nemotron +0.87. The lower-case
   column used last night also leaves contractions unexpanded (Parakeet +1.32 on its own) and numbers
   as words (Nemotron). Suggested sentence for the paper: "It drops fillers, which spares the engines
   that write them (about 0.9 points for Parakeet and Nemotron on the Court, and 3.2 to 3.4 points for
   Qwen3 and Whisper on Earnings-22, whose reference keeps fillers and whose text they leave them out
   of)". The second half was not in last night's report: on Earnings-22 the filler rule favours Qwen3
   and Whisper.
3. **"Could not check: fillers alone"** and **"the 'up to 1.12 points' ... a rescoring with the rule off
   would give the exact figure"**: both are now done (`C-wer-switches.csv`).

### 6. Faults worth fixing later (not fixed: no existing file was edited)

| Fault | Where | Size |
|---|---|---|
| A word ending in "…" leaves a scored ".." | OpenAI's normalizer applied to one word ending in the ellipsis character; could be stripped in `normalize._standard` | 2,273 reference tokens on Earnings-22, 0.23 points on every engine |
| "$12.3 million" against the amount in words | `harmonise._fix_glued`, the "$" branch, runs before the number phrase is read | Earnings-22 0.02 to 0.10 points; uneven between engines (Whisper least) |
| "PEOPLE'S" in an all-capitals reference | `harmonise._POSSESSIVE` is case-sensitive | EdAcc 0.08 to 0.09 points, even |
| "mm-mm" (no) deleted | `ALTERNATES["mm-mm"] = "mmmm"`, then the "hm" rule | 474 in CORAAL's reference |
| "under standing" = "understanding" | `spacing-pairs.csv` row 335, suggested "same" | 9 places at the Court; a meaning change scored as correct |
| "twenty-four thousand" not read whole | `normalize._number_kind` does not know a hyphenated number word | CORAAL's "two-thousand fifteen" style; tens of places |
| "ninth" not turned into "9th" | OpenAI's table | about 25 an engine on CORAAL |
| "I'm'a" (CORAAL's spelling) | not in OpenAI's list ("i'ma" and "imma" are) | about 230 an engine on CORAAL, charged against "gonna" or "I'ma" |

Fixing any of them changes published figures by the amounts shown, so each would need
`python asr-capstone/tools/rebuild.py` and a line in the record.

### Could not check

- **The yes-sound figure is a range, not a count.** I did not count how many of CORAAL's 16,917
  "mm-hmm" tokens each engine matched; 0.80 to 0.96 points is "reference count less everything the
  engine wrote of that kind" over the word count, a lower bound on the misses.
- **"Hidden" places are counted on the benchmark alignment**, one place as one error. The exact effect of
  a rule needs a rescoring with it off; I did that for three (contractions, fillers, "hm") and not for
  hyphens, numbers, titles or spelling.
- **"Charged" columns for wide kinds (numbers, titles, "oh") are ceilings**: every error in a short
  stretch that contains such a word, most of them real errors. Stretches longer than eight words a side
  (3% to 15% of an engine's errors) are not sorted at all.
- **Whether a speaker said "it's" or "it is"** where Parakeet and the record differ: nobody listened. The
  record and three engines agree on the contraction in most of those places.
- **The exact count of "Ms." against "Miss"** as its own kind; it is inside "other".
- **Ranges.** Everything here is a pooled count over whole data sets, with no resampling. Differences of
  under about 0.3 points between two engines were "within chance" in the project's own tests.
- **The Open ASR Leaderboard's copy of the normalizer** may differ from the package used here (version
  0.1.15); no network request was made.
- **The loaders' cleaning of each reference** (what they strip before any of this) was not re-read.


# Part D: OpenAI's normalizer against the NCRA rule

*Unchanged from `findings/overnight-2/parts/D-normalizer-notebook.md`, with headings moved down one level.*

## Part D: OpenAI's normalizer against the NCRA rule (the notebook)

Made 11 December 2026 by a Claude Code sub-agent (AI). No GPU, no network, no paid calls, nothing
transcribed again.

- Notebook: `notebooks/overnight2-normalizers.ipynb`, executed with `nbconvert --execute` in the project
  `.venv` (30 cells, no errors, outputs and one chart embedded). It reads only `findings/overnight-2/`.
  It also loads the two normalizers to check the saved probe answers live (181 of 181 the same); that
  needs `pipeline/` and the `whisper_normalizer` package, not `D:`, and it falls back to the saved
  answers if they cannot be loaded. It is not a site page and the site was not touched.
- Tables the notebook reads, written by `tools/overnight2_normalizer_quirks.py`: `D-probes.csv`,
  `D-probe-pairs.csv`, `D-real-pairs.csv`, `D-wer-by-rule.csv`, `D-disagreements.csv`. Also written:
  `D-wer-per-recording.csv` (errors and reference words for each of the 2,920 recording-and-engine pairs
  under six rules).
- `notebooks/README.md` was not edited; the index line is for the assembling agent. Suggested line:
  "`overnight2-normalizers.ipynb`: OpenAI's normalizer and the project's NCRA rule side by side: test
  sentences, real stretches where they score differently, and each engine's error rate under both
  (`findings/overnight-2/D-*.csv`)."

### Summary

- **What "NCRA normalizer" means here.** It exists in code: `pipeline/scotus_asr/scoring/ncra.py`,
  written on 10 November 2026 from the NCRA's grading guide "What is an Error?" (the PDF is in
  `literature/pdfs/`), with the guide's examples as its tests (`pipeline/tests/test_ncra.py`, all
  passing). It is the project's reading of that guide, not an NCRA program, and several of its choices
  are the author's (fillers dropped, British spellings evened, all punctuation and capitals ignored). It
  had never been used to score a recording: the technical record says "Built, not used in any figure".
  So **no stored NCRA scores existed**; the figures here are new, from rescoring all 730 recordings (no
  sample, so no seed for the scores; seed 2026 is only for the draw of example stretches).
- **Holds:** the best engine on each data set is the same under the NCRA rule as under the benchmark
  rule (Qwen3 on the Supreme Court and EdAcc, Nemotron on CORAAL and Earnings-22).
- **Changes:** every engine is 0.6 to 2.0 points worse under the NCRA rule. On the Supreme Court the
  order behind Qwen3 changes: Whisper goes from last to second (5.52 to 6.14) and Parakeet from third to
  last (5.47 to 7.52), because Parakeet spells out contractions and the NCRA rule counts that.
- **For the paper:** the paper says (lines 262-268) that the NCRA guide and the normalizer "agree on the
  basic count but part on everything about how a transcript is written". That can now carry a number if
  wanted: "Scored by a rule built from that guide, words only, every engine's error rate is about a
  point higher and the best engine on each data set is unchanged." Qwen3's "95% on 78% of arguments"
  becomes 50% under the NCRA rule even with punctuation and capitals ignored.
- **Nothing to cut.** The NCRA figures should not be called "what an NCRA grader would give": the rule
  compares words only and counts a hyphen difference as two errors where the guide counts one.

---

### 1. Each engine's error rate under the two rules

Numerator: substituted, dropped and added words. Denominator: the reference's words after that rule's
normalizer. Pooled over every recording of a data set. Whole data sets, four engines. Benchmark figures
are the published ones (identical to `findings/recordings.csv` for 2,920 of 2,920). "OpenAI alone" is
OpenAI's normalizer on each whole text, with none of the project's rules (not even the "hm" rule), as a
leaderboard would run it. The NCRA rule is `ncra_tokens` with its defaults (no punctuation, fillers
dropped, yes and no sounds kept apart by spelling), on each whole text, lined up with `jiwer`.

| Data set | Engine | Benchmark rule | OpenAI alone | NCRA rule | NCRA minus benchmark |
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

Orders, best first:

| Data set | Benchmark rule | NCRA rule |
|---|---|---|
| Supreme Court | Qwen3, Nemotron, Parakeet, Whisper | Qwen3, **Whisper, Nemotron, Parakeet** |
| CORAAL | Nemotron, Qwen3, Parakeet, Whisper | the same |
| EdAcc | Qwen3, Parakeet, Nemotron, Whisper | Qwen3, **Nemotron, Parakeet**, Whisper (0.15 and 0.06 points apart) |
| Earnings-22 | Nemotron, Qwen3, Parakeet, Whisper | the same |

Three things about the gap:

- **Part of it is the denominator.** The NCRA rule keeps "don't" as one word and joins number runs, so
  its reference has 2.3% to 4.1% fewer words. Counting only the extra errors over the benchmark's word
  count, the rise is 0.88 / 0.40 / 1.78 / 1.12 points on the Court (Qwen3 / Whisper / Parakeet /
  Nemotron), 0.65 / 0.77 / 0.55 / 0.30 on CORAAL, 0.93 / 0.79 / 0.85 / 0.64 on EdAcc and 0.92 / 1.05 /
  0.85 / 1.08 on Earnings-22.
- **Recording by recording** (`D-wer-per-recording.csv`): the best of the four engines differs between
  the two rules in 35 of 258 Supreme Court arguments, 33 of 271 CORAAL recordings, 3 of 76 EdAcc
  recordings and 21 of 125 Earnings-22 calls. Parakeet beats Whisper in 122 of the 258 arguments under
  the benchmark rule and in 16 under the NCRA rule.
- **The 95% bar.** Share of Supreme Court arguments at 5% error or less: Qwen3 77.5% under the benchmark
  rule and 50.4% under the NCRA rule; Nemotron 59.3% and 21.3%; Parakeet 34.1% and 1.9%; Whisper 29.5%
  and 15.9%.

A guard in the script: a whole-text normalizer deletes from an opening bracket to the next closing one,
so one stray bracket could delete a long stretch. I compared each text's NCRA token count with the same
text read 200 words at a time: the largest gap in any of the 5,840 texts is 10 tokens.

### 2. Where the two rules part (`D-disagreements.csv`)

Counted on short stretches (eight words or fewer a side) lined up under the benchmark rule. Errors as
points of word error rate, Qwen3 / Whisper / Parakeet / Nemotron.

| | Supreme Court | CORAAL | EdAcc | Earnings-22 |
|---|---|---|---|---|
| Benchmark counts nothing, NCRA counts an error | 1.02 / 0.64 / 1.96 / 1.31 | 1.14 / 1.41 / 0.97 / 0.74 | 1.07 / 1.18 / 1.04 / 0.97 | 1.45 / 1.63 / 1.39 / 1.61 |
| Benchmark counts an error, NCRA counts nothing | 0.02 / 0.00 / 0.01 / 0.01 | 0.01 | 0.00 | 0.09 / 0.03 / 0.10 / 0.11 |

The larger kinds in the first row:

| Kind | Supreme Court | CORAAL | EdAcc | Earnings-22 |
|---|---|---|---|---|
| Hyphens and compounds ("long term" / "long-term") | 0.40 / 0.23 / 0.30 / 0.50 | 0.11 / 0.20 / 0.12 / 0.08 | 0.07 / 0.15 / 0.10 / 0.02 | 0.63 / 0.75 / 0.57 / 0.62 |
| Same letters, joined or split ("healthcare" / "health care") | 0.06 / 0.04 / 0.06 / 0.09 | 0.19 / 0.17 / 0.17 / 0.17 | 0.13 / 0.10 / 0.12 / 0.20 | 0.17 / 0.15 / 0.25 / 0.26 |
| "it's" / "it is" and the other pronoun contractions | 0.11 / 0.10 / **0.73** / 0.10 | 0.04 / 0.04 / 0.03 / 0.03 | 0.11 / 0.12 / 0.11 / 0.12 | 0.05 / 0.05 / 0.04 / 0.05 |
| "'re", "'m", "'ve" | 0.10 / 0.08 / **0.53** / 0.08 | 0.05 / 0.05 / 0.04 / 0.04 | 0.18 / 0.16 / 0.16 / 0.20 | 0.11 each |
| "cause" / "because" | 0.00 | 0.19 / 0.22 / 0.16 / 0.04 | 0.00 to 0.11 | 0.00 |
| "gonna", "wanna" | 0.00 / 0.00 / 0.02 / 0.03 | 0.34 / 0.44 / 0.19 / 0.10 | 0.15 / 0.15 / 0.12 / 0.06 | 0.13 / 0.12 / 0.08 / 0.09 |
| Numbers | 0.06 / 0.03 / 0.04 / 0.11 | 0.03 / 0.08 / 0.05 / 0.04 | 0.16 / 0.24 / 0.18 / 0.06 | 0.18 / 0.24 / 0.20 / 0.29 |
| Section letters in parentheses | 0.13 / 0.08 / 0.14 / 0.25 | 0.00 | 0.00 | 0.00 |

The second row is almost all numbers and money on Earnings-22 ("$1.6 billion" against "1.6 billion
dollars", a fault of the benchmark rule described in part C) and the ".." tokens.

### 3. What is in the notebook

1. **The same test sentences through each normalizer** (181 sentences in 16 groups): OpenAI alone, the
   benchmark rule and the NCRA rule side by side, with a short note after each group. Then 68 test pairs
   with the errors each rule counts: the NCRA rule counts more on 20, fewer on 22, the same on 26.
2. **Real stretches** (24 printed of the 48 in `D-real-pairs.csv`): for each data set, three where the
   benchmark rule counts nothing and the NCRA rule counts an error, and three the other way, each with
   the reference, what the engine wrote, and both alignments. Then the disagreement tables above.
3. **Each engine's error rate under both rules**: the table in section 1, one chart (four panels, a
   solid bar for the benchmark rule and a hatched bar for the NCRA rule), the orders, and cautions.

### 4. Where the NCRA rule itself is weak (so its figures are read rightly)

- **Hyphens count double.** The guide (rule 15) counts "drop out" for "dropout" as one error. A word
  line-up counts one changed word and one missing word. "section-by-section" against "section by
  section" is 3 errors here. Hyphens and joined or split words together are the largest single part of the
  gap (0.2 to 0.9 points by data set and engine), so the NCRA figures are too high by up to about half
  of that.
- **Numbers it does not know.** "seventy two oh seven" is not read as 7207, "twenty six eighty a" is not
  "2680(a)", "fifty eight ninety" is not 5890, "six-hour" is not "6-hour". This charges the engines
  that write numbers in words (Nemotron most: 0.11 points on the Court against Whisper's 0.03).
- **Section letters.** "3553(e)" becomes "3553e" and an engine's "3553 e" stays two words: 0.08 to 0.25
  points on the Court.
- **Words only.** The guide also counts capitals "clearly needed" and required punctuation. The rule can
  keep sentence marks (`punctuation="sentence"`) but that was not run.
- **Fillers, false starts, "mm-hmm".** The guide is for dictated tests and is silent on them. The rule
  drops "uh", "um", "er", "hmm", "hm", "mm" and keeps each yes and no sound apart by spelling; those are
  the author's choices.
- **It reads the pronoun "one" as "1"** on both sides. Harmless, but it shows in the alignments.

### Could not check

- **Against a human grader.** Nobody has graded any of these transcripts by the NCRA guide, so how close
  the rule comes to a grader's count is unknown. The guide's own examples pass as tests; that is all.
- **The NCRA rule with punctuation counted** (`punctuation="sentence"` or `"all"`), or with fillers kept:
  not run. EdAcc's reference has no punctuation, so it could not have a figure.
- **Ranges.** The table is pooled rates with no resampling. I did not test whether the Supreme Court
  order under the NCRA rule (Whisper 6.14, Nemotron 6.21) is beyond chance; 0.07 points is surely not.
- **The short-stretch counts do not add up to the whole-recording gap** exactly: each rule lines a
  recording up its own way, and stretches over eight words a side are left out.
- **The real examples include Earnings-22 text** (twelve short stretches of reference and engine words).
  The project keeps Earnings-22 audio off the public site; whether short text excerpts in a notebook
  need the same care is for Noah to decide before the notebook goes anywhere public.
- **Whether the paper's sentence that the guide "counts a wrong acronym as three errors"** matches the
  guide: not re-read; `ncra.py` keeps an acronym against its expansion as written (rule 14) and the word
  line-up counts whatever number of words differ.


# Part E: Noah's 96 severity ratings, weighted back

*Unchanged from `findings/overnight-2/parts/E-noah-weighted.md`, with headings moved down one level.*

## E. Noah's 96 severity ratings, weighted back

### Summary

- **Holds.** Noah calls far more error sentences serious than either judge does. Unweighted: 24 of 96
  (25%) against Sonnet's 7 (7%) and Qwen's 9 (9%), as the record already says.
- **New.** Weighted back to all the error sentences the 96 stand for, Noah's serious share is **14.8%
  (95% range 6.6% to 24.9%)**. On the same 96 sentences with the same weights Sonnet's is 1.5% (0.4% to
  3.2%) and Qwen's 1.8% (0.6% to 3.5%). Noah minus Sonnet: 13.3 points (5.0 to 23.3).
- **The test.** Exact McNemar, Noah against Sonnet on serious or not: 19 sentences serious to Noah only,
  2 to Sonnet only, p = 0.0002. Against Qwen: 18 and 3, p = 0.0015.
- **Changes.** "Not weighted back" in `findings/severity/README.md` and plan 1 can now be followed by the
  weighted figure. Say it was worked out afterwards: plan 1 did not plan it.
- **Cut or soften.** Do not quote a ratio ("ten times Sonnet's"): it rests on 24 and 7 sentences. Do not
  quote a per-data-set weighted share: each rests on 22 to 25 sentences and 4 to 9 serious ones. Give the
  range every time; it is 18 points wide.
- **Check that came out well.** Sonnet's weighted share on these 96 (1.5%) sits inside its range on the
  whole judged sample (1.9%, 1.65% to 2.16%). The 96 are not an odd corner of the sample.

### Method

Script: `python tools/overnight2_raters.py noah` (processor only, a few seconds, reads the repository
only). Tables: `findings/overnight-2/E-weighted-serious.csv`, `E-crosstab-serious.csv`, `E-strata.csv`.
No table holds a sentence's rating; all are counts, shares and ranges.

**Who and what.** 100 sentences were set aside for Noah; he rated 96 (four he marked as badly lined up).
Levels 0 to 4; "serious" is 3 or 4. The judges' levels are the first severity run's (Sonnet 5.5 and the
local Qwen), read through `severity.answers()`.

**How the 100 were drawn** (`tools/severity.py`, `sample()`). Two steps.

1. The 3,008: drawn in cells of data set, engine, half and group (A to D). A sentence's weight in
   `sample-weights.csv` is its cell's pool over the number drawn there.
2. Noah's 100: drawn from the confirm half of that sample, 6, 6, 6 and 7 per group in each data set,
   with no regard to engine. Each data set and group held 88, 60, 100 or 128 sampled sentences.

**The weight used (main figure): the product of the two steps.**
weight = (cell pool / cell drawn) x (sampled in the data set and group / rated by Noah there).
Why: that is one over the chance the sentence reached Noah, so it is the design's own weight. It keeps
the engines in their true proportions even though step 2 ignored them. The four unrated sentences are
treated as missing at random inside their data set and group (the second factor uses the number rated,
not the number given). The product weights add up to 507,039; the true pool (confirm half, all four
engines) is 498,497, so they are 1.7% over by chance.

**Thin strata.** There are 64 cells of data set, engine and group but only 96 ratings, so many cells hold
one or none. The product weight does not need a rating in every engine cell, because step 2 was a plain
random draw inside each data set and group. At that level all 16 strata have ratings: 6 or 7 in fourteen
of them, 5 in one (CORAAL C) and 3 in one (Earnings-22 B, which holds 0.4% of the pool). No strata were
merged. As a second view, "collapsed over engines" gives every rated sentence in a data set and group
the same weight, that group's whole pool over the number rated. It gives nearly the same answers.

**Ranges.** 5,000 resamples of whole recordings (83 recordings hold the 96 sentences),
percentile ranges, ratio recomputed each time. This is the project's usual method.

### The figures

All four data sets, 96 sentences, 83 recordings.

| Rater | Serious / rated | Unweighted | Weighted, product | Weighted, collapsed |
|---|---|---|---|---|
| Noah | 24 / 96 | 25.0% (16.5 to 34.3) | **14.8% (6.6 to 24.9)** | 15.5% (6.8 to 25.9) |
| Sonnet | 7 / 96 | 7.3% (2.2 to 13.2) | 1.5% (0.4 to 3.2) | 1.5% (0.3 to 3.3) |
| Qwen | 9 / 96 | 9.4% (4.1 to 15.5) | 1.8% (0.6 to 3.5) | 1.9% (0.6 to 3.8) |
| Noah minus Sonnet | | 17.7 points (8.9 to 26.8) | 13.3 points (5.0 to 23.3) | 14.0 points (5.2 to 24.5) |
| Noah minus Qwen | | 15.6 points (7.0 to 25.0) | 13.0 points (4.7 to 22.9) | 13.6 points (4.8 to 24.1) |

The weighted shares are lower than the unweighted ones for every rater. The sample took extra sentences
from the groups likely to be serious (A, B, C); group D, the ordinary errors, is 58% of the pool but 29%
of the 96.

**Serious or not, counts (McNemar, exact, two-sided).**

| Pair | Both serious | First only | Second only | Neither | p |
|---|---|---|---|---|---|
| Noah, Sonnet | 5 | 19 | 2 | 70 | 0.0002 |
| Noah, Qwen | 6 | 18 | 3 | 69 | 0.0015 |
| Sonnet, Qwen | 6 | 1 | 3 | 86 | 0.63 |

McNemar's test is unweighted: it asks whether the 21 disagreements split evenly, and they do not.

**Kappa with quadratic weights, levels 0 to 4.** Noah against Sonnet: 0.49 unweighted (0.37 to 0.62),
0.46 with the product weights (0.35 to 0.56). Noah against Qwen: 0.56 (0.42 to 0.68) and 0.56 (0.39 to
0.66). The unweighted values match `noah-vs-judges.csv` (0.495, 0.557); the ranges differ a little
because that file resampled sentences and this resamples recordings.

**By data set** (in `E-weighted-serious.csv`; too thin to quote). Noah's serious count is 4 of 25
(Supreme Court), 5 of 24 (CORAAL), 6 of 25 (EdAcc), 9 of 22 (Earnings-22). Weighted shares run from 11%
to 35% with ranges 22 to 57 points wide. The gap to Sonnet has a range that touches or crosses zero for
the Supreme Court and EdAcc.

### What 96 sentences can and cannot show

- **Can show:** that one court reporter, using the judges' own guide, calls several times as many error
  sentences serious as the judges do. The gap survives weighting, a paired exact test and both weightings.
- **Cannot show a precise rate.** The whole estimate rests on 24 serious sentences. The range is 6.6% to
  24.9%, a factor of almost four. Unequal weights cut the sample's worth to about 43 equally weighted
  sentences. The largest single weight is 3.5% of the total, so one sentence moves the share by up to
  3.5 points.
- **Cannot rank engines or data sets.** 96 sentences over four engines and four data sets is about six
  per cell.
- **One person.** Noah is the study's author. He rated blind to engine and judges (one sentence
  excepted, per plan 1). There is no second human on these sentences, so this is one reporter's
  standard, not "the human standard".
- **Not planned.** Plan 1 said "not weighted back". This weighting was asked for on 11 Dec, after the
  ratings were seen. Report it as an added estimate, not a test.
- **What it stands for:** error sentences from the four main engines in the confirm half of the four
  data sets. Weighted by sentence count, CORAAL is 49% of that pool, the Supreme Court 32%, Earnings-22
  13% and EdAcc 6%.

### Could not check

- Whether the four unrated sentences differ from the rest. They are treated as missing at random; one
  stratum (Earnings-22 B) lost three of its six.
- Whether Noah would give the same levels a second time. He has no repeat ratings on the laptop sheet
  that count (the eight phone answers were set aside by his own decision of 8 Dec and are not used).
- The second, larger draw (12,885 sentences) has no human ratings, so nothing here extends to it.
- The new script is not yet in `tools/README.md` and the new folder is not in `findings/README.md`, as
  the brief forbids editing existing files. `test_repo_map.py` will fail until the lead adds them.


# Part F: other raters on the public site (not done)

*Unchanged from `findings/overnight-2/parts/F-other-raters.md`, with headings moved down one level.*

## F. Other raters on the public site

### Summary

- **Not done: there is no copy of the site's ratings on this laptop.** They live only in the Firestore
  database. No export file is in the repository, in Downloads or on `D:`. So there are no counts, no
  agreement figures and no F tables. I stopped here, as the brief says to.
- **Why I did not read the database.** The audit's rules forbid network requests. The one tool that
  reads answers on its own (`tools/publish_tallies.py`, the robot account) asks on purpose for no rater
  id, so it could not tell one rater from another anyway. Any per-rater read needs Noah's admin sign-in.
- **What Noah needs to do** is below: one download from the admin page, then one command. The script is
  written and tested on made-up data.
- **Holds.** The paper and record make no claim from other raters' answers today, and nothing should be
  added until this is run.
- **Caution to carry into any later text.** The rating queue was not random. Cards were picked for being
  interesting and ordered by a score fitted to Noah's own screening. Agreement on those clips is not
  agreement on errors in general, and no share from them estimates a population rate.

### What exists, and where

- Ratings are saved by the rating page into Firestore, collection `evaluations`, one document per person
  per clip ("spot"), id `<user id>__<spot>` (`hosting/firestore.rules`, `tools/public_page/backend.js`;
  technical record 7.4).
- The documented way out is the admin page's download: `admin.html` writes `answers-all-<date>.csv` (or
  one file per licence). `tools/read_ratings.py` reads that file. Its docstring says the file holds a
  user id per row and no emails or names.
- Looked for an existing download: `git ls-files`, the whole `asr-capstone` tree, `Downloads`, `Desktop`,
  `Documents`, `D:/scotus-corpus`, `D:/Dropbox (Old)`. None found. Downloads holds only Noah's own
  screening file and an overlap file, which are not rating-page answers.
- `findings/whose-error/answers.csv` and `findings/screening/` are Noah's own answers from pages on this
  laptop and the admin page. They hold no other rater.
- Noah's own site id is not written anywhere in the repository (the admin list sits in the database's
  `config` document). There is no documented flag that marks a test account in the download. The robot
  account's id is printed once by `publish_tallies.py --make` and is not stored in the repository. Its
  `--check` tries to write an answer to see that it is refused; I could not confirm that no test rows
  exist.

### What Noah would need to run himself

1. Sign in to the site's admin page and press the download for all answers. It saves
   `answers-all-<date>.csv`. Keep it out of git (it has one row per person per clip).
2. Find his own id: it is the `uid` on his own rows in that file (the first part of their
   `evaluation_id`). I did not check where else the site shows it. Pass it on the command line; the
   script never writes it.
3. From `asr-capstone`:
   `..\.venv\Scripts\python.exe tools\overnight2_raters.py site <path to the csv> --noah-uid <his id>`
   Add `--robot-uid <id>` for any test account he knows of (may be repeated).

It writes `findings/overnight-2/F-rater-counts.csv`, `F-agreement.csv` and `F-crosstab.csv`.

### Method the script uses (tested on made-up data only)

- Rows are read with `read_ratings.load()`, which drops rows whose clip is not in `findings/spots/`.
- Noah's rows are named "Noah" from the id given. Every other rater becomes "rater A", "rater B", ...
  by number of answers. Ids are dropped before anything is written or printed.
- **Counts:** clips answered per rater and data set. A rater with fewer than 10 answers is shown only as
  "under 10", with no split by data set.
- **Agreement, each pair of raters:** the unit is one version of one clip that both marked "Matches the
  audio", "Wrong, same meaning" or "Wrong, meaning changes" (a three-step ordered scale). It reports the
  percent the same, Cohen's kappa and kappa with quadratic weights, each with a 95% range from 2,000
  resamples of whole clips (a clip's versions stay together). A pair with fewer than 10 shared clips is
  shown only as "under 10", with no figures and no cross-tab.
- **Cross-tab:** 3 by 3 counts for each pair that passes that floor.
- It prints the non-random-queue caution with the results.

Denominators and numerators: none yet.

### Could not check

- How many raters there are, how many answers each gave, and whether the friend's clips overlap Noah's
  at all. The queue gives everyone the same front of the list, so overlap is likely, but that is a guess.
- Whether any test account has rows in the database.
- With one friend, a 3 by 3 table of the pair is close to that person's own answers in total. It is
  still counts, not rows, but Noah should decide whether to publish it if the friend has few answers.
- The script's `site` part has run only on a made-up file. Read its first real output with care.
