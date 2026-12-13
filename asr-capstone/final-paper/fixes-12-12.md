# Fixes of 12 December 2026

This work was done by Claude Code subagents at Noah's request, on the evening of 12 December
2026. The paper (`paper.md`) and the existing results were left untouched. The site was rebuilt
and published once, at 21:01 on 12 Dec, with 0 failures in the check from outside.

Paths are from the top of the repository. Line numbers are as each subagent read them. The
subagents worked at the same time, so some have moved since (see "Open, for Noah to decide").

## Summary

1. **The 525 ratings on the site.** The 525 are interest-screening marks, as Noah said: he
   marked each error spot from 1 to 5 for how interesting it would be to show. They only pick
   and order the cards. The site now says so in every place that named them, and says they are
   not ratings of how serious an error is.
2. **H2b's "more likely word" against the smoothing analysis.** The two numbers do not really
   conflict. They measure different things on different errors: H2b scores the wrong word in
   its context with GPT-2, and the smoothing analysis counts how common the word is, with no
   context. The paper should use H2b and say "more likely in context, by GPT-2's score", not
   "more common".
3. **Blind listening split by who made the reference.** Of the 34 spots where the reference
   was heard to be wrong, only 11 are the Supreme Court's record (court reporters). The other
   23 are the other data sets' reference transcripts. These are counts, not rates. The
   project's record and the data page now say "reference transcript" where all four data sets
   are meant, and "the record" only for the Supreme Court.
4. **The timeline.** `final-paper/timeline.md` is a dated timeline built from the 979 commits,
   with a commit hash on every dated row. It found seven places where the draft or the record
   tells the order differently from the git history.
5. **The severity profile retrained on all 15,893 judged sentences.** The retrained profile
   ranks sentences well (AUC 0.918) and gets the total right (1.91% beside Sonnet's 1.90%).
   It cannot point at the serious sentences one by one: it catches about 9% of them. So it is
   sound for counting serious errors over many sentences, and not for flagging single ones.

### Open, for Noah to decide

- **"The record" elsewhere on the site.** About 40 lines in the page sources and builders
  still say "the record" where all four data sets are meant. A 14 Nov decision chose "the
  record" as house wording. Does the new rule apply to them too?
- **The paper says "the record ... was wrong in 34 of 60".** `final-paper/paper.md` line 461
  (and `paper-claude.md` line 450) has the sentence the technical record had. It counts all
  four data sets, not only the Supreme Court. The paper was not edited.
- **Where `paper.md` tells the order differently from the git history.** Six places, listed
  under item 4: the abstract (lines 32-34), Section 3.4 (lines 456-458), Section 2.6 (line
  311, "every test ... planned before its numbers were counted"), lines 289-291 and 522 (the
  "100 held-out sentences"), the one random sample where there are two, and
  `hypothesis-tests.md` line 1681. A seventh note: `paper.md` does not mention screening or
  the card model.
- **`hypothesis-tests.md` still quotes older smoothing figures**: "46-48% against 52%", from
  11 Nov, where the smoothing folder now has 47 to 50% against 52.5%.
- **The paper does not quote H2b's 42.0%, 33.2% or the smoothing 52.5%.** If it should, use
  the wording in item 2.
- **Names inside the files.** Column names (`record_wrong`), stratum names
  (`negation_record`) and the saved answer `record` still use the word for every data set.
  Renaming them would break tools and alter result files. The README says how to read them.
- **Older dated notes** in `findings/whose-error/README.md` and the plans in
  `hypothesis-tests.md` still use "the record" in the old, wider sense.
- **The retrained severity profile is not in use.** The website and the paper still use the
  frozen profile. Serious errors per hour by engine were not recomputed with the new one.
- **Dates that differ between a note and its commit.** Noah's 100 "drawn on 4 Dec" against a
  commit of 5 Dec 00:27; the technical record "compiled on 9 December", first committed
  10 Dec 11:09; four smaller ones (`timeline.md`, section 12).
- **Not verified.**
  - The 100 severity sentences: 96 rated was confirmed from the results file; 100 drawn was
    read from the technical record's text, not counted from the raw ratings.
  - Item 2's word-frequency recount is a close stand-in for `find_smoothing.py`'s count, not
    the same one. Neither `find_smoothing.py` nor GPT-2 was rerun.
  - The timeline's "not confirmed" list (item 4): three prompt versions, one effort setting,
    the smoothing question's version, how many crosstalk clips were heard before a fix, and
    the hours of Noah's rating sessions.
  - Line numbers. Item 2 and item 4 cite lines in `hypothesis-tests.md` and
    `technical-record.md` that item 3's edits have since moved by a few lines. For example
    the H2b sentence is now at `hypothesis-tests.md` line 303 (cited as 298) and
    `technical-record.md` line 230 (cited as 229).

## 1. The 525 ratings on the site

All paths in this section and the next-but-one (item 3) are under `asr-capstone/`.

### What the 525 really were

Noah's description is right. Nothing contradicted it.

- `tools/screen_spots.py` is the screening page. Its docstring says Noah listens to a spot and
  says "whether it is worth their time" before it goes to other raters. The answer saved is an
  `interest` of 1 to 5, or "our bug", or "can't make out the audio".
- `tools/card_scores.py` fits four models to "every spot Noah rated 1-5", with "rated 4-5" as
  the target. Those models order the cards.
- `findings/screening/card-model-ensemble.json` holds the count: 525 rated, 179 of them at 4
  or 5. The site reads the number from this file.

So the 525 are interest-screening marks. They pick and order cards. They are not ratings of how
serious an error is.

### The three other things the author did, checked

| What | Figure | Where it was checked |
|---|---|---|
| Blind listening on who was right | 77 of 195 answered | `findings/whose-error/queue.csv` (195 rows) and `answers.csv` (77 spots with an answer) |
| Severity ratings | 96 rated, of 100 sentences drawn | `findings/overnight-2/E-weighted-serious.csv` (96 sentences); `technical-record.md` line 686 says 100 were drawn. The raw rating file was not opened to count the 100. |
| Crosstalk (overlapping speech) clips | 17 heard, 5 could not be told | `overlap-listening-totals.csv`, row "all": 2 + 3 + 1 + 6 + 5 = 17, and "unclear" is 5 |

The site already described the severity ratings (severity page) and the crosstalk clips (audio
page) as what they are. Those sentences were not changed. The blind listening totals are not
shown on the site at all.

### Wording changed (old, then new)

1. `tools/site_page/front.html`, line 159 (home page, "How these were picked")
   - Old: "Among those cases, a card I rated highly comes first. After that, a machine-learning model decides: four fitted models, averaged, trained on my ratings by ear of 525 error spots."
   - New: "Among those cases, a card I marked as more interesting to hear comes first. After that, a machine-learning model decides: four fitted models, averaged, trained on 525 error spots I screened by ear, marking each from 1 to 5 for how interesting it would be to show. That screening only picks and orders the cards. It does not rate how serious an error is."

2. `tools/site_stats.py`, lines 627 to 635 (the hover box on the number 525, on every page that shows it)
   - Old: "error spots the author rated 1 to 5 by ear, for how interesting they are; the four card-picking models ... were fitted to them, with 'rated 4 or 5' as the target (179 were)"
   - New: "error spots the author screened by ear, marking each from 1 to 5 for how interesting it would be to show. These are interest-screening marks, used only to pick and order the cards. They are not severity ratings, and they are separate from the author's severity ratings (severity page), the listening to errors in overlapping speech (audio page) and the blind listening on who was right. The four card-picking models ... were fitted to them, with 'marked 4 or 5' as the target (179 were)"

3. `tools/build_site.py`, lines 1051 to 1054 (`JUDGE_NOTE`, "How the cards were picked" on each data-set page)
   - Old: "...a machine-learning model trained on the author's ratings, by ear, of 525 error spots: four fitted models whose rankings are averaged. A card the author has rated moves up or down with that rating."
   - New: "...a machine-learning model trained on the author's interest screening, by ear, of 525 error spots: four fitted models whose rankings are averaged. The author marked each spot from 1 to 5 for how interesting it would be to show. That screening only picks and orders the cards; it is not a rating of how serious an error is. A card the author has screened moves up or down with that mark."

4. `tools/site_page/dataset.html`, line 155 (footnote of the "how a card gets made" diagram)
   - Old: "* Ranked by machine-learning models trained on the author's ratings, by ear, of 525 error spots."
   - New: "* Ranked by machine-learning models trained on the author's interest screening, by ear, of 525 error spots: how interesting each is to show, not how serious the error is."

5. `tools/site_page/ai.html`, four places (AI-use page)
   - Line 61. Old: "Rated 525 error spots by ear, for how interesting they are". New: "Screened 525 error spots by ear for how interesting each is to show, to pick and order the cards (not a rating of how serious an error is)".
   - Line 90. Old: "...models trained on my ratings by ear." New: "...models trained on my interest screening by ear: how interesting each spot is to show, not how serious the error is."
   - Line 101. Old: "trained on my ratings by ear". New: "trained on my interest screening by ear".
   - Line 123. Old: "...models trained on my ratings by ear of 525 error spots." New: "...models trained on my interest screening by ear of 525 error spots: each marked for how interesting it is to show, which is not a rating of how serious the error is."

6. `tools/finding_pages.py`, line 139 (note under a finding page's extra cards)
   - Old: "...leaving out cards the author rated low by ear."
   - New: "...leaving out cards the author screened by ear and marked as not interesting to show."

The number 525 is not typed anywhere. Every place uses `{stat:card-model-rated}`, as before.

## 2. H2b: "the more likely word" against the smoothing analysis

The two numbers measure different things on different errors, and they do not really conflict. In H2b, "more likely" means GPT-2 (the small public model) gave the passage, six words either side, a higher probability with the engine's wrong word than with the right one. It covers one-word swaps on the Supreme Court where one engine alone disagrees with the record and every other engine, after cleaning: 42.0% of 10,120 swaps for Qwen3 and Nemotron pooled, 33.2% of 10,681 for Parakeet. The smoothing analysis ignores context. It asks whether the wrong word occurs more often in the reference transcripts than the right word, over all four data sets, edits of up to three words, and Parakeet's errors wherever any other engine was right. Its 47 to 50% also includes Whisper and Canary. Word frequency was recomputed on H2b's own swaps: the reversal disappears (LLM 47.9%, Parakeet 43.1% on the Supreme Court; 48.3% against 47.5% on all four). So the different set of errors explains the reversal, and context explains the rest. The paper should use H2b, which was planned in advance and held on all four data sets, and say "more likely in context, by GPT-2's score", not "more common". Neither result shows these errors are harder for a reader to spot. H3 compared engines with the court record, not LLM engines with Parakeet, on 49 errors confirmed by listening: 10 of 14 hidden against 19 of 35, p = 0.22, not significant.

### Where this comes from

- 42.0% and 33.2% (and +8.8 points, Holm p = 0.0004): `asr-capstone/hypothesis-tests.md` line 298; `asr-capstone/technical-record.md` line 229; exact shares 0.42016 and 0.33180 in `asr-capstone/findings/error-kinds-by-engine/tests.csv` line 4 (n = 20,801 swaps). Per engine (Parakeet 33.2%, Qwen3 41.6%, Nemotron 42.5%): `asr-capstone/findings/error-kinds-by-engine/README.md` lines 80-83 and `counts.csv` lines 2-5. The pooled 42.0% is not in that README's table; the "42.0%" on its line 82 is Qwen3's share of omitted words, a coincidence.
- How "more likely" is scored: `asr-capstone/tools/error_kinds.py` lines 43-45 (rule), 78 (`openai-community/gpt2`), 169-216 (scoring; l = log P with the lone word minus log P with the majority's word); `asr-capstone/tools/error_kinds_by_engine.py` lines 13-20 (which spots), 90 (`fluent` is l > 0), 71-72 (LLM-based = Qwen3, Nemotron, Granite; Granite on EdAcc only). The passage is 6 words either side within one speaker's turn: `asr-capstone/tools/error_meaning.py` lines 77 and 219-237.
- 52.5% and 47 to 50% (Qwen3 47.7, Nemotron 49.6, Whisper 47.4, Canary 49.1, Granite 50.2): `asr-capstone/findings/smoothing/README.md` line 217 and lines 237-238; `asr-capstone/findings/smoothing/asymmetry.csv` lines 38, 40, 42, 44, 46, 48; `asr-capstone/technical-record.md` lines 1290-1291. `asr-capstone/hypothesis-tests.md` lines 291-292 quotes the older 11 Nov figures, "46-48% against 52%".
- How "more common" is counted: `asr-capstone/tools/find_smoothing.py` lines 46-48 and 405-409 (count in the references of all four data sets, rarest changed word on each side, plus 1), 644-648 (Parakeet's spots are where Parakeet differs; another engine's are where Parakeet matched the reference), 654 and 661 (swaps that are not names or numbers; share with ratio above 1). "Language-model engine" there includes Whisper and Canary: `asr-capstone/findings/smoothing/README.md` lines 95-97.
- The smoothing file already shows the set of errors matters: Parakeet falls to 49.2% where it alone differs (`asymmetry.csv` line 39), and on the Supreme Court alone-only rows it is 47.1% against Qwen3 47.6% and Nemotron 52.7% (lines 3, 5, 7).
- The recomputation (nothing in the repository changed; it was a throwaway script, not kept in the repository): H2b's engine swaps from `asr-capstone/findings/error-meaning/flagged.csv.gz`, GPT-2 scores from `asr-capstone/findings/error-kinds/cache/gpt2-scores.csv.gz`, word counts in the record from `asr-capstone/findings/error-kinds/cache/vocab.pkl.gz`. It reproduces 42.0% and 33.2% exactly. Wrong word more common in the record: Supreme Court LLM 47.9%, Parakeet 43.1%, Whisper 39.6%; all four data sets LLM 48.3%, Parakeet 47.5%. Within the swaps where the wrong word is the more common one, GPT-2 still prefers it more often for the LLM engines (49.8% against 39.7%), and the same where it is the rarer one (34.8% against 28.3%). Ties are under 0.5% in both measures and change nothing.
- H3, p = 0.22: `asr-capstone/findings/concealment/README.md` line 54 (10 of 14 against 19 of 35; 0.71 without the non-words and steno strata, line 56); `asr-capstone/technical-record.md` line 230; the method in `asr-capstone/hypothesis-math.md` from line 167. The judge was Sonnet reading text, the two sides were engines against the record, and the README says about 130 confirmed errors per side would be needed (line 64).

### Not verified

- The frequency count uses the record's word counts over the recordings in H2b's cache, not `find_smoothing.py`'s own counter, so it is a close stand-in for that tool's count, not the same one. Neither `find_smoothing.py` nor GPT-2 was rerun.
- The 14 engine errors in H3 were not broken down by engine, so H3 says nothing about LLM engines against Parakeet either way.
- `asr-capstone/final-paper/paper.md` does not currently quote 42.0%, 33.2% or 52.5% (searched), so nothing there was checked against them.

## 3. Blind listening split by who made the reference

Paths in this section are under `asr-capstone/`.

### The split

`tally.csv` has one row per stratum and no data-set column. (A stratum is one of the groups
the sample was drawn from.) Four of its seven strata mix the data sets. So the split cannot be
made from `tally.csv` alone. It was counted from `queue.csv` (which has the data set of each
spot) and `answers.csv`, with the same rules `tally.csv` uses. The code is a new command,
`python tools/whose_error.py by-maker`. It writes a new file,
`findings/whose-error/tally-by-reference-maker.csv`. `tally.csv` itself is untouched, and the
two agree: the groups add up to its totals.

The categories are the file's own:

- **Reference wrong**: the other version is what was said (saved as the answer `engines`).
- **Reference right**: the reference's version is what was said (saved as `record`).
- **Neither**: neither version was said.
- **Unresolved**: legitimately ambiguous, or the audio can't be made out.
- **Both right**: a spelling or style difference only. Not counted as a disagreement.

**These are counts, not rates.** The spots were picked to find reference errors. The strata are
added up without weights. The two groups were drawn from different strata, so they cannot be
compared as shares.

| Who made the reference | Strata | Drawn | Heard | Both right | Reference wrong | Reference right | Neither | Unresolved |
|---|---|---|---|---|---|---|---|---|
| Court reporters (Supreme Court: the record) | reference alone, four strata | 54 | 25 | 2 | 11 | 3 | 1 | 8 |
| | one engine alone (negation) | 14 | 3 | 0 | 0 | 3 | 0 | 0 |
| | all together | 68 | 28 | 2 | 11 | 6 | 1 | 8 |
| Others (CORAAL, EdAcc, Earnings-22: reference transcripts) | reference alone, five strata | 101 | 41 | 4 | 23 | 4 | 0 | 10 |
| | one engine alone (negation) | 26 | 8 | 0 | 1 | 4 | 0 | 3 |
| | all together | 127 | 49 | 4 | 24 | 8 | 0 | 13 |

Check: 28 + 49 = 77 heard. Where the reference stands alone: 11 + 23 = 34 wrong, 3 + 4 = 7
right, 25 + 41 = 66 heard. These match `tally.csv`.

The strata each group's heard spots came from (heard of drawn; then reference wrong / right /
neither / unresolved):

| Stratum | What it is | Court reporters (Supreme Court) | Others |
|---|---|---|---|
| steno_scotus | Supreme Court: a real word one steno key or less from what every engine wrote | 15 of 30; 10 / 1 / 0 / 3 | none drawn |
| steno_typed | the same test on the typed data sets, as a control | none drawn | 7 of 15; 5 / 0 / 0 / 2 |
| misspelt_typed | typed data sets: the reference's word is not a word | none drawn | 12 of 30; 6 / 0 / 0 / 3 |
| baseline | any other clean one-word swap every engine agrees on; the only plain random draw | 1 of 4; 0 / 0 / 1 / 0 | 4 of 16; 2 / 0 / 0 / 1 |
| disputed_cards | the 20 cards taken off the site on 20 Nov | 4 of 5; 0 / 1 / 0 / 3 | 5 of 15; 1 / 3 / 0 / 1 |
| negation_record | the reference alone has or lacks a "not"; most engines wrote the other version | 5 of 15; 1 / 1 / 0 / 2 | 13 of 25; 9 / 1 / 0 / 3 |
| negation_engine | one engine alone has or lacks a "not" | 3 of 14; 0 / 3 / 0 / 0 | 8 of 26; 1 / 4 / 0 / 3 |

Two things stand out:

- Of the 11 spots where the Supreme Court's record was heard to be wrong, 10 come from
  `steno_scotus`, the stratum drawn to find steno slips. The other is a lone negation. Only 1
  Supreme Court spot from the random baseline has been heard.
- The old sentence "the record was wrong in 34" covered all four data sets. Only 11 of the 34
  are the Supreme Court's record. The other 23 are the other data sets' reference transcripts.

### Wording changed

**On the site.** The site shows no blind-listening totals, so there was no total to split
there. What it does show of this result is the data page's one-line descriptions of the
folder's files. Those lines are read from `findings/whose-error/README.md`, so they are fixed
there (lines 187 to 190):

- `queue.csv`. Old: "the sample, with which side the record is shown on (record_is_a)." New: "the blind listening sample, with which side the human reference transcript is shown on (record_is_a; "record" in the column names means the reference transcript of any data set)."
- `tally.csv`. Old: "the tally above, with the kind of each record error". New: "the blind listening answers by stratum, all four data sets together, with the kind of each reference error ...; the columns named record_ count the reference transcript of any data set, not only the Supreme Court's record."
- `tally-by-reference-maker.csv` (new line): "the same answers split by who made the reference transcript, court reporters (the Supreme Court's record) against the others (CORAAL, EdAcc, Earnings-22); counts, not rates, because the spots were picked to find reference errors".

The new file also appears on the data page as a table of 17 rows.

**In the project's record.**

- `findings/whose-error/README.md`
  - Lines 3 to 14: opening sentence says "human reference transcript", and a new note explains that file, column and stratum names keep the word `record` and how to read them.
  - Lines 97 to 134: the tally table's headings and the notes under it say "reference" in place of "record". Old: "Where the record stands alone, it was wrong in 34 of 60 disagreements and right in 7". New: "Where the reference transcript stands alone, it was wrong in 34 of 60 disagreements and right in 7 ... These 34 are all four data sets together: 11 are the Supreme Court's record and 23 are the other data sets' reference transcripts".
  - Lines 136 to 184: a new section, "Split by who made the reference transcript", with the two tables above.
- `technical-record.md`
  - Line 36: a new row in the update log.
  - Line 356 (Section 4.4, the Supreme Court's known problems). Old: "the record was wrong in 34 and right in 7 of the 66 record-alone spots the author heard". New: "In the blind listening sample the author heard 25 Supreme Court spots where the record stands alone against the engines: the record was wrong in 11 and right in 3. Ten of the 11 come from the stratum drawn to find steno slips, so these are counts, not a rate." The old sentence was wrong here: it sat in the Supreme Court's row but counted all four data sets.
  - Lines 1408 to 1459 (Section 6.7): the table says "Reference wrong / right / unresolved", and the split tables are added with the "counts, not rates" caution.
  - Lines 2386 to 2390 (Section 8.1). Old: "listening found the record wrong in 34 of 60 disagreements and right in 7". New: "listening found the reference wrong in 34 of 60 disagreements and right in 7 ...: 11 and 3 on the Supreme Court's record, 23 and 4 on the other data sets' reference transcripts; counts from spots picked to find reference errors, not a rate".
- `technical-record-internal.md` (kept out of git): the same four edits, because the map says a result added to one copy goes in both.
- `hypothesis-tests.md`
  - Lines 169 to 174. Old: "the listening found the record right in 7 of the 64 record-strata spots it has settled, and wrong in 34". New: "the listening found the reference transcript right in 7 of the 64 spots it has settled in the strata where the reference stands alone, and wrong in 34 ... The Supreme Court's record was wrong in 11 and right in 3; the other data sets' reference transcripts were wrong in 23 and right in 4."
  - Lines 181 to 183. Old: "When the record was wrong, Noah's follow-up says what kind". New: "When the human reference transcript was wrong (the Supreme Court's record, or another data set's reference transcript), Noah's follow-up says what kind".

### Every file changed for items 1 and 3

Edited by hand:

- `tools/site_page/front.html`
- `tools/site_page/ai.html`
- `tools/site_page/dataset.html`
- `tools/build_site.py`
- `tools/site_stats.py`
- `tools/finding_pages.py`
- `tools/whose_error.py` (new `by-maker` command and a note in the docstring; nothing else changed)
- `tools/README.md` (one line, the `whose_error.py` row)
- `findings/README.md` (one line, the `whose-error/` row)
- `findings/whose-error/README.md`
- `technical-record.md`
- `technical-record-internal.md` (not in git)
- `hypothesis-tests.md`
- `site-decisions.md` (two entries dated "12 Dec, evening", at the end of the "Wording" section, lines 143 to 174)

New:

- `findings/whose-error/tally-by-reference-maker.csv`

Rewritten by the rebuild, not by hand: `site/index.html`, `site/ai.html`, `site/data.html`,
`site/scotus.html`, `site/coraal.html`, `site/edacc.html`, `site/earnings22.html`,
`site/finding-best-engine.html`, `site/finding-opposite.html`,
`site/finding-speech-types.html`, `site/finding-tidying.html`, and the four
`explorer/<data set>/index.html` shells.

No existing result file under `findings/` changed. Nothing in `final-paper/` was touched by
this work.

### Deploy (items 1 and 3)

- Dry run first, then `rebuild.py --from data --deploy`. It started at the `data` step, not
  the default `site` step, because the data page's file descriptions are made by that step
  and a plain rebuild would have left the old wording there. It took 12 minutes, not 7.
- Finished at 21:01 on 12 Dec 2026. The deploy log,
  `D:\scotus-corpus\experiments\rebuild\2026-12-12-2050\99-deploy.log`, ends "0 failed".
- Checked live with `curl -sL` on https://asrproject2026.pages.dev: the home page and the
  AI-use page carry the new wording and no longer say "ratings by ear"; the Supreme Court page
  carries the new diagram footnote; the "how the cards were picked" note and the finding
  pages' note are in the scripts those pages load; `data/tables-severity.json` carries the
  three new file descriptions.
- `pipeline/tests/test_repo_map.py` passes (5 tests).

### Not verified, and left for Noah (items 1 and 3)

- **Other uses of "the record" on the site.** About 40 lines in the page sources and builders
  still say "the record" where all four data sets are meant (for example the home page's
  tidying statistic, "Parakeet and the record both kept"). A 14 Nov decision chose "the
  record" as house wording. They are not about the blind listening, so they were left. Noah
  should say whether the new rule applies to them too. This is noted in the
  `site-decisions.md` entry.
- **Names inside the files.** Column names (`record_wrong`), stratum names
  (`negation_record`) and the saved answer `record` still use the word for every data set.
  Renaming them would break the tools that read them and would alter result files. The README
  now says how to read them.
- **Older dated notes** in `findings/whose-error/README.md` and the plans in
  `hypothesis-tests.md` still use "the record" in the old, wider sense. Only the sentences
  that report this finding were reworded.
- **The 100 severity sentences.** 96 rated was confirmed from the results file, and 100 drawn
  from the technical record's text, not from the raw ratings.
- **The paper.** `final-paper/` was off limits. If it says "the record was wrong in 34", it
  has the same fault as the technical record did.

## 4. The timeline

The full timeline is in `asr-capstone/final-paper/timeline.md`. This section is the short
report on it.

**What the file holds.** `asr-capstone/final-paper/timeline.md` is a dated timeline built from the 979 commits (15 Sep to 12 Dec 2026), with a short commit hash on every dated row and columns Date | Step | Inputs | Evidence. It opens with a one-page order table ("what already existed" at each step), then has a section each for the transcription runs (per engine and data set, with OT2016 and OT2018 and the engines dropped), the rule searches, every round of LLM judging (Gemma pilots, Sonnet, Qwen, with counts and prompt versions where recorded), the 525 screening ratings, the card-ordering model and both random card draws, the blind listening (77 of 195), the first sentence draw and Noah's 100 (96 rated), the second sentence draw, the audio labels (pilot, full run, held-out terms, correction) and the crosstalk clips (17 heard, 5 cannot tell). It ends with the disagreements, a table of dates that differ between a note and its commit, and a "not confirmed" list. One line was added for it to the final-paper row of `asr-capstone/README.md`; `test_repo_map.py` passes.

**"Both random draws" was read two ways, and both pairs are in the file.** Sentences: 3,008 error sentences plus 100 controls on 5 Dec (6425f274), and 12,885 more on 10 Dec (e06548fa). Cards: 40 "card-test" candidates and 40 "blind-random" candidates, both on 20 Nov (398dadbf, 34c81d66).

**Flagged disagreements (section 11 of the file).**

1. Abstract, `paper.md` lines 32-34: says Noah scrutinized a sample and a larger one was "then" judged by two LLMs. Git shows the judges came first at every stage (Sonnet on all cases by 30 Oct, on the random sample 5 Dec; Noah's 100 on 7-8 Dec), and the only larger sample after his ratings was read by one model.
2. Section 3.4, lines 456-458: the judge's "53%" is given as the reason for listening. The listening was 23 Nov; the 53% is hypothesis 7 on 1 Dec, by the Qwen judge, corrected using Noah's listening answers.
3. Section 2.6, line 311 (also `WHERE-I-LEFT-OFF.md` line 22 and the map): "every test ... planned before its numbers were counted". Not so for the flip (Sep-Oct), the error model (Oct), the listening tally (layout chosen 8 Dec after the answers), the reporting-firm comparison, hypothesis 1 (planned 26 Nov on answers of 23 Nov) and hypothesis 3's pilot (sent four minutes before the plan was committed).
4. Lines 289-291 and 522: "100 held-out sentences" were held out of the model's fitting, not from the judges, who had both read them; the predictions "written before I rated" were Claude's, written after Sonnet's answers on those sentences existed. "Without seeing either judge's answer" is supported; sentence 9 was not blind as to the engine.
5. The draft tells of one random sample (3,008, 2.0%, no engine pair separates); there are two (15,893 together, 1.9%, 4 of 24 pairs separate), and the site has used both since 11 Dec.
6. `hypothesis-tests.md` line 1681: "He has seen no judge's answer and no result". He had seen the sample's overall results (5 Dec) and the severity page was published at his request two hours before he finished; true only if "result" means the comparison with his ratings.
7. No disagreement, noted for the paper: the card-ordering model was fitted after both random card draws were rated, and on them; the record already says "not a clean test". `paper.md` does not mention screening or the card model.

The record's accounts of the audio labels, the crosstalk clips, the blind listening and the two sentence draws match the commits.

**Order facts worth knowing.** Sonnet's and Qwen's answers existed before all 525 screening ratings and before the blind listening, but neither page showed them before an answer (the judges' panel was collapsed; engine names were visible until the blind batch of 20 Nov). The first sentence draw was made on the 5 Dec transcripts, before the 8 Dec Nemotron repair. The 17 crosstalk clips were heard before hypothesis 15's plan was written.

**Dates that differ between a note and the commit (section 12).** Noah's 100 "drawn on 4 Dec" against a commit of 5 Dec 00:27; the technical record "compiled on 9 December", called a 10 Dec snapshot in the map, first committed 10 Dec 11:09; four smaller ones.

**Not confirmed.**

- The prompt version for Haiku and Sonnet on `sample-v2` (25 Oct) and for Qwen on `sample-v3`.
- The effort setting of Sonnet's `full-v1` part 2 (30 Oct).
- The smoothing question's version, and whether a smoothing run preceded the 3,146 answers of 12 Nov.
- How many of the 17 crosstalk clips were heard before the 12:07 fix to the listening page.
- The exact hours of Noah's rating sessions on 7 and 8 Dec (bounded by commit times only).
- The run logs on `D:/scotus-corpus/` were not read; `WHERE-I-LEFT-OFF-archive.md` and `technical-record.md` were searched, not read in full.
- Line numbers cited for `hypothesis-tests.md`, `technical-record.md` and `README.md` were right when read; other agents were editing those files at the same time, so they may have moved.

## 5. The severity profile retrained on all judged sentences

**The answer.** Retrained on all 15,893 judged sentences, the profile ranks sentences well and
gets the total right, but it cannot point at the serious sentences one by one. Its AUC for serious
against the rest is 0.918 (95% range 0.898 to 0.938), and its mean chance of serious is 1.91% of
error sentences beside Sonnet's 1.90%. But the level it thinks most likely is "serious" for only
0.38% of error sentences, and those catch about 9% of the sentences Sonnet called serious: used as
a yes-or-no classifier it mostly says "not serious", and is no more accurate than never saying
"serious" at all (98.07% against 98.10%).

Terms. *Serious* is the judge's level 3 or 4 on its scale of 0 to 4. *AUC* is the chance the model
gives a randomly chosen serious sentence a higher chance than a randomly chosen non-serious one
(0.5 is a coin, 1 is perfect). *Log loss* scores the chance the model gave to the level the judge
picked; lower is better. *Cross-validated* means each sentence is predicted by a model trained
without it; here, without any sentence of its recording.

### The count, and what 1.9% is a share of

- **15,893 is right.** 3,008 sentences from the first judged draw and 12,885 from the second, from
  724 recordings; 933 are serious (802 at level 3, 131 at level 4). All of it is in the repository:
  Sonnet's answers in `asr-capstone/findings/judge/answers-claude-sonnet-5-5-sentences-v1.csv` and
  `-v2.csv`, and the sentences' 24 factors (no transcript text) in
  `asr-capstone/findings/overnight-audit/10-judged-factors.csv`. The factors were checked against the
  sentence tables on `D:/scotus-corpus/experiments/severity/`: largest difference 3e-08. Not
  counted: 100 control pairs with no error, and 107 "stale" sentences never sent to the judge.
- **1.9% is a share of all error sentences of the four main engines** (987,291 sentence pairs
  where the engine's text differs from the reference). It is a weighted figure: the sample was
  drawn rich in likely serious sentences, and each judged sentence counts for as many as it stands
  for. Recomputed: 1.90% (1.65 to 2.16). Counted plainly it is 933 of 15,893, or 5.87%. It is not
  a share of all sentences or of words.

### Existing profile against retrained (weighted, as the existing profile reports)

| | Existing profile, as reported | Existing profile on the 14,389 judged sentences it never saw | Retrained, cross-validated on all 15,893 |
|---|---|---|---|
| Trained on | 1,504 sentences | the same 1,504 | 15,893, each fold from the other four |
| Log loss, five levels | 0.752 cross-validated; 0.780 on its confirm half | 0.763 | **0.709** (0.689 to 0.727) |
| Log loss if every sentence got the average profile | 0.939 | 0.960 | 0.958 |
| Accuracy: most likely level is Sonnet's | 68.0% | 68.1% | **69.0%** (67.9 to 70.1); always "level 0" scores 60.5% |
| Most likely level within one of Sonnet's | 96.3% and 96.2% | 96.4% | 96.9% |
| AUC, serious against the rest | 0.896 (0.847 to 0.942) | 0.892 (0.864 to 0.918) | **0.918** (0.898 to 0.938) |
| Serious share, Sonnet | 1.67% | 1.86% | 1.90% |
| Serious share, model: mean chance of serious | 2.17% | 2.35% (2.20 to 2.51) | **1.91%** (1.80 to 2.02) |
| Serious share, model: most likely level is 3 or 4 | not reported | 0.58% | **0.38%** (0.30 to 0.46); 250 judged sentences |
| Of Sonnet's serious sentences, share the model calls serious | not reported | 10.0% | 9.0% (6.4 to 12.1) |
| Of sentences the model calls serious, share Sonnet agrees | not reported | 32% | 46% (35 to 55) |

Unweighted (each judged sentence counted once), the retrained profile: AUC 0.891 (0.881 to 0.900),
log loss 0.916, accuracy 60.2%, mean chance 5.66% against Sonnet's 5.87%, most likely level
serious for 1.57%.

What changed: the fit is a little better (log loss 0.76 to 0.71, AUC 0.89 to 0.92), and the
existing profile's over-count of serious errors (2.35% against 1.86%, about a quarter too many) is
gone. What did not change: it finds about one serious sentence in ten. The chances themselves are
honest: where the profile says about 29%, Sonnet called 29% serious. So the profile is sound for
counting serious errors over many sentences (a rate per engine or data set) and not for flagging
single sentences.

### How it was done

- New tool `asr-capstone/tools/severity_profile_all.py`. Processor only, about a minute, seed 1201.
- The recipe is imported from `tools/severity.py`, not copied: the same 24 factors, Sonnet's level
  0 to 4 as the target, inputs scaled, multinomial logistic regression, C = 1.0, max_iter 5000,
  sampling weights scaled to average 1.
- Five folds, dealt by recording, as the original did. The tool stops if a recording is on both
  sides of a fold.
- 95% ranges resample whole recordings 2,000 times.
- Two checks that it is the same recipe: refitted on the original 1,504 sentences it gives the
  frozen model's chances back (largest difference 0.0014); and with the original's own fold deal it
  gives the reported log loss of 0.7524 exactly.
- Nothing existing was changed or overwritten. The website and paper still use the frozen profile.

### Limits

- **The target is one AI judge's ratings, not ground truth.** Every figure says how well the
  profile predicts Claude Sonnet, one reading each. It was not scored against Qwen or Noah's own
  ratings here.
- **The two "existing" columns are different tests.** "As reported" is a 1,504-sentence test with
  88 serious, so its ranges are wide. The middle column is the fairer comparison, though about 45%
  of its sentences come from recordings the existing profile trained on.
- **Cross-validation on 1,504 sentences is noisy.** With a different deal of the same recordings
  into folds the existing recipe's log loss is 0.775, not 0.752.
- **Weighted figures lean on a few heavy sentences**; the unweighted ones are steadier and a
  little lower.
- **This is not new.** The overnight audit (11 Dec) already ran the same refit with five other
  fold deals and got AUC 0.917 (0.896 to 0.936), log loss 0.708 and a mean chance of 1.90%
  (`asr-capstone/findings/overnight-audit/10-retrain-metrics.csv`, last row). The two agree. What
  is new here is the share by most likely level, the accuracy figures and the stand-alone tool.
- **Not applied to the corpus.** Serious errors per hour by engine were not recomputed with the
  retrained profile.

### Files written

New:
- `asr-capstone/tools/severity_profile_all.py`
- `asr-capstone/findings/severity-profile-all/README.md`
- in the same folder: `counts.csv`, `summary.csv`, `folds.csv`, `confusion.csv`, `profile.csv`,
  `serious-bins.csv`, `coefficients.csv`, `model-all.joblib` (3 KB, the retrained profile)

Changed (one row added to each):
- `asr-capstone/tools/README.md`
- `asr-capstone/findings/README.md`

The map (`asr-capstone/README.md`) needed no line for this item. `tests/test_repo_map.py` passes
(5 tests).
