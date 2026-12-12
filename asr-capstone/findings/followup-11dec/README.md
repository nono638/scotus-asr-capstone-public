# Follow-up to the two overnight jobs (11 December 2026)

Noah asked on 11 December whether the two overnight jobs (`final-paper/overnight-audit.md` and
`final-paper/overnight-2.md`) mean any finding needs a second look. Claude named four and Noah said
"do all four now". Two are checks against existing files; two are wording for the paper. Nothing
existing was edited: not `paper.md`, the site, the technical records or any earlier result. No paid
call and no graphics card.

Code: `tools/followup_11dec.py` (run from `asr-capstone`:
`..\.venv\Scripts\python.exe tools\followup_11dec.py`). Tables: `engine-per-hour.csv` and
`earnings22-two-references.csv` in this folder.

## Check 1. Is Whisper still lowest on the Supreme Court per hour of audio?

**Yes.** The worry was that "serious share" divides by an engine's error sentences, and the scoring
rule sets how many of those each engine has. Per hour of audio that worry goes away.

| Supreme Court, both draws (Sonnet) | Error sentences an hour | Serious share | Serious an hour (95% range) |
|---|---|---|---|
| Whisper | 270 | 0.56% | 1.5 (1.0 to 2.2) |
| Qwen3 | 233 | 1.39% | 3.2 (1.6 to 5.2) |
| Nemotron | 245 | 1.79% | 4.4 (2.7 to 6.5) |
| Parakeet | 283 | 1.70% | 4.8 (3.1 to 6.7) |

- **Numerator:** error sentences Sonnet rated level 3 or 4, weighted back to all error sentences
  (`findings/severity/judged-profile-v2.csv`, "both draws").
- **Denominator:** hours of audio, through each engine's error sentences per hour
  (`findings/severity/profile-by-engine.csv`). This is the same sum `severity.py` uses for a whole
  data set.
- Whisper's range sits below Nemotron's and Parakeet's and overlaps Qwen3's. By the site's stricter
  rule the figures are 0.8, 2.8, 3.8 and 3.1.

Cautions:

- **The result comes from the weights.** Sonnet rated about the same number of sampled sentences
  serious for each engine (38 for Whisper, 37 for Qwen3, 42 for Nemotron, 60 for Parakeet, of about
  1,000 each). Whisper's are in groups that stand for few sentences. Nobody has traced which groups.
- The ranges cover the share only; the error sentences per hour are treated as known.
- Nemotron's error-sentence count is from the 5 December table, before its repair.
- Found after looking, among 24 pairs, with no correction. Judged by Sonnet, whose standard is far
  more lenient than Noah's (part E of the second overnight job).
- All four engines' figures for the other three data sets are in `engine-per-hour.csv`.

**Combining engines (hypothesis 8)** does not depend on the order behind the leader. It compares the
combined transcript with Qwen3 alone, and Qwen3 leads on the Supreme Court under every rule tried. Its
trust table goes by which engines agree, not by rank. Whether its "6.7% fewer errors" holds under
another scoring rule was not tested.

## Check 2. How much of the Earnings-22 gap is the reference?

**The gap stays; which engine looks best does not.** Part A of the second overnight job scored
Earnings-22 against its main reference, the verbatim one, under the benchmark rule. Ten calls (11.1
hours) also have a clean reference from a second professional transcriber. Scored today on the runs
the line-up uses:

| Ten calls, benchmark rule | Verbatim reference | Clean reference | Supreme Court | Ratio, verbatim | Ratio, clean |
|---|---|---|---|---|---|
| Qwen3 | 7.09% | 9.09% | 4.12% | 1.7 | 2.2 |
| Nemotron | 7.57% | 9.50% | 4.87% | 1.6 | 2.0 |
| Parakeet | 8.05% | 10.62% | 5.47% | 1.5 | 1.9 |
| Whisper | 9.59% | 6.50% | 5.52% | 1.7 | 1.2 |
| Four engines | 8.08% | 8.93% | 4.99% | 1.6 | 1.8 |

- **Numerator:** word errors from the project's scoring (a Python rule; no judge).
- **Denominator:** the reference's words on the ten calls of "Subset 10". The Supreme Court column is
  all 258 arguments.
- The four engines together are about as far from the clean reference as from the verbatim one, so
  the reference style does not explain the gap.
- For Whisper alone the gap nearly closes against the clean reference (1.2). Whisper is last of four
  against the verbatim reference and first against the clean one.
- The two human transcripts differ from each other by 10.1% under the same rule. That is more than
  any engine differs from the reference it suits.
- The ".." fault from part C is 9,092 of part A's 440,965 Earnings-22 errors (2%). It moves the raw
  ratio from 2.25 to about 2.20.

Cautions: ten calls, no ranges, and they are easier than the whole set (the four engines average
11.2% on all 125 calls against the verbatim reference, 8.1% on these ten). The ratios here are raw,
with no audio quality held equal, so they are not part A's 2.0. The script takes these figures from
what `tools/literature_vs_ours/litcheck4.py` prints, because the stored table
(`findings/earnings22/subset10-two-references.csv`) is from 1 November, before several re-runs.

## Wording 1. Seriousness is the judge's standard (suggested, not applied)

The paper's body already says it (line 403: "The 2.0% is the judges' standard, not a court
reporter's"). Three places do not yet:

- **Abstract, lines 22 to 24.** After "about 2 in 100 serious", add: "by the language model's
  standard; on the 96 of those sentences I rated myself, I called many more serious".
- **Lines 404 to 407, "about a fifth".** Add: "That fifth is by the judge's standard. If the judge
  is too lenient, the searches find a smaller share still."
- **Section 3.6, near line 512.** Add the weighted figure from part E: "Weighted back to all error
  sentences, I rated 14.8% serious (95% range 6.6% to 24.9%) where Sonnet rated 1.5% (0.4% to 3.2%)
  of the same 96 sentences. That is one rater, who is also the author, and the weighted figure was
  worked out after the ratings were seen." Give no ratio and no figure for one data set.

Section 3.3's AUC figures (0.58, 0.79, 0.89) need one clause where they start: "taking the judge's
levels as the truth".

## Wording 2. The 95% bar (suggested, not applied)

Lines 370 to 373 give 78% under the benchmark rule and none as written. Part D adds the middle
case. Suggested: "Under a rule I built from the reporters' own grading guide, which compares words
only, it is 50% of arguments." Keep the sentence that this is not a certification test, and do not
call it what an NCRA grader would give.

The audit's earlier corrections to the same paragraph still apply: 13.0% and 7.1% are now 12.8% and
6.8%, and under the benchmark rule the drop is a third (9.6% to 6.5%), not a half.
