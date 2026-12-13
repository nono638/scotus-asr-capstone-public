# Where this was left off

Last worked on 13 December 2026. Written to be read cold, after a gap.

**How this file is laid out (since 7 December 2026).** The state of the work now; then the
entries of the last few weeks, newest first; then the open work; then what was deliberately
not done; then what to check before running anything. Where every file and folder is, and
which file answers which question: `README.md` in this folder. Entries from before
December, and the October sections that used to sit below them, are in
`WHERE-I-LEFT-OFF-archive.md`, moved there unchanged. A new entry goes at the top of
"Recent entries". When this file passes about 1,200 lines, the oldest entries move to the
top of the archive.

## The state of it now (8 December 2026)

- **What has been run.** Four engines (Qwen3, Whisper, Parakeet, Nemotron) on four data
  sets: 258 Supreme Court arguments (310 hours), 76 EdAcc recordings (36 hours), 271 CORAAL
  recordings (161 hours) and 125 Earnings-22 calls (120 hours). Canary and Granite also ran
  on EdAcc. Counted from `findings/recordings.csv`. The seven-engine work on the 61
  arguments of October Term 2017 is the earlier stage (`notebooks/first-look.ipynb`).
- **What has been done with it.** Five searches for failures, AI judges on what they found,
  hypotheses 1 to 16 with each plan committed before anything was counted
  (`hypothesis-tests.md`), checks of whether an error is the engine's or our own
  pipeline's, and since 4 December a measure of how serious the errors are
  (`findings/severity/`).
- **The website** is public at https://asrproject2026.pages.dev, last published 11 December 2026 at
  22:56 (the audio page and the rename to "Overall accuracy"; 21:40 the same day, the severity page on both
  draws, 15,893 sentences; `site-decisions.md`). Published again on 12 December: a new headline, two new
  findings and a page of all the charts, and last at 23:41 that night (the link to the per-second table; first entry below). Before that, 8 December at
  about 22:20, with the repaired Nemotron runs, Sonnet's answers on the 129 new cases and the
  Supreme Court's Nemotron deletion rates held back (first entry). The severity page
  (`site/severity.html`) went up that morning. Noah has still not read the wording of the
  "Trevor Burrus" note on the engines page.
- **In progress.** The Qwen judge finished its second target list at 05:47 on 9 Dec (2,325 new
  answers, 47,608 in `findings/judge/answers-qwen3.8-27b-full-v1.csv`, committed 9 Dec; not yet
  scored against Sonnet's). It finished the 3,108 sentences of sample `sentences-v1` at
  17:01 on 7 December, scored that evening (plan 2 done). Noah rated his 100 held-out sentences
  (96; 8 Dec) and plan 1 has been run. Audio-condition labels: pilot done 9 Dec; full run started
  the same morning at Noah's word. By the evening speech, events and voice/pitch were done for all
  730 recordings; the rest are running (newest entry). Outputs on D:, not in git.
- **Due.** The final draft is due 13 December by the syllabus. The outline, the figures and the
  PDF maker exist (`final-paper/`). Claude's full draft is `paper-claude.md` and Noah is editing his
  copy, `paper.md` (both git-ignored, 8 Dec).

`model-usage-notes.md` is the one to read before touching any engine. Its rule -
**a documented maximum is not a quality threshold** - was written after two
settings taken on trust cost a run each.

## Recent entries, newest first

### 13 December 2026, evening: the "I'd heard" card replaced by "Article I"

Noah, 13 Dec: "I recall seeing a card that showed its headline error as replacing I had with I'd or perhaps vice
versa. I don't find that error particularly interesting, and I'd like to replace that card." Of four moments
offered he chose "Article I", "with a writeup that this shows that we can't catch all formatting / normalizing
errors in ASR evaluation".

- **The new card** (top line "Counted as an error by OpenAI's rule"): the court reporter wrote "Article I, Section 10"; the engines wrote "Article One" or
  "Article 1" (No. 20-603, 12:17 in). OpenAI's rule marks all four wrong. Our scoring forgives it, and still
  counts "Count II" against "Count 2"; the card and the normalization finding now say so.
- **Where it shows:** under the home page's headline, and on the normalization and accuracy-bar finding pages
  (the same three places). `MOMENTS["article-one"]` in `tools/examples.py`; entry in `site-decisions.md`.
- **Not done:** nobody has listened to the clip. The other three moments offered (a statute's bracketed letters,
  "v." against "versus", "Mt. Healthy") are in `findings/normalizer/spots.csv` if another card is wanted.
- The old clip (`site/clips/examples/id-heard.mp3`, not in git) is still on this laptop and is no longer published.

### 13 December 2026, later: both technical records read against the files and brought up to date

Noah, 13 Dec: "look over the techincal documents and see if they're factual and up to date ... both the internal
and public one", then "make sure whatever algorithms, models, or assets we used are named, and explain how
figures were arrived at".

- **How.** Five reading agents each took a part of `technical-record.md` (and the matching part of the internal
  copy), opened the cited files and reported; they edited nothing. Claude checked Appendix A with a script and
  recomputed every figure before changing it. No result was rerun and no result changed.
- **What they found.** No wrong headline figure. Nearly all the faults were text that the work of 10 to 13 Dec
  had overtaken, most of it in Section 7 (the site as it stood on 8 Dec) and 8.5.
- **Figures corrected.** Total hours 626.5, not 626.6. OT2017 seven-engine rates in 3.2 (4.69% to 8.30%; the
  old 4.90 and 8.38 were September's). The Qwen judge's answer counts after the 11 Dec re-ask (47,611 rows,
  35,318 live cases, six cells of the judge-against-judge table). A note that `findings/accuracy-bars/` was
  built on 2 Dec, before Nemotron's repair (today 586 and 1,685 transcripts reach 95% and 90%; Nemotron 59.3%
  of Supreme Court arguments at 95%, not 56.6%).
- **Sentences corrected.** 6.11 said no tool changed between hypothesis 15's two runs and that fast and slow
  speech were cut within the held-out terms; 6.12 and the plan's correction say otherwise. 6.17 had a check the
  wrong way round (1.5% is not inside 1.65% to 2.16%; the reverse holds). The audio page was still "preview
  only" in three places.
- **The public copy** named Noah in seven sentences and gave one cost ($38.61); it now says "the author" and
  gives no cost.
- **Added.** Section 4.5: every model, algorithm and outside asset by name with what it was used for (the
  MiniCheck checkpoints, the NLI model `cross-encoder/nli-deberta-v3-base`, both negation word lists, GPT-2 for
  hypothesis 2b, the audio models), and a table of how each kind of figure is computed. The 12 Dec retrained
  severity profile (5.9). 23 files in Appendix A.
- The edit script and the list of edits are not kept; `git show` on this commit is the record of the changes.

### 13 December 2026: a combining model that also sees the audio (hypothesis 16), no gain

Noah asked whether the ensemble with sound features had been done. It had not: on 12 Dec Claude had answered
the idea with a table of each engine's error rate under each audio condition and advised against building it
(the "Not built" line in the entry below). Noah: "I'd say we need a model that considers audio to actually test
if it makes an improvement or not." Built and tested the same day.

- **Result: no gain shown.** On October Terms 2016 and 2018 together (135 arguments, once): the text-only model
  3.864 errors per 100 words, the model with 28 audio measurements 3.866; 0.05% more errors [0.32% more, 0.20%
  fewer], p 0.70. The bar set beforehand was 2% fewer.
- **The gain faded with distance from the training recordings:** 0.65% in cross-validation, 0.78% on the confirm
  half, 0.33% on OT2018, 0.45% the wrong way on OT2016.
- **How:** two models by hypothesis 14's recipe on rebuilt candidates (Nemotron's 8 Dec repair had changed 5 of
  the 130 training arguments), differing only in their features. Plan and tool committed first (7361062c), the
  models frozen before the test (c7a26aa7). One check was added after the result and is marked so: each kind of
  model with and without audio, same answer.
- **Where:** `tools/combine_audio.py`, `findings/combine-audio/`, `hypothesis-tests.md` ("Hypothesis 16"),
  section 6.19 of both technical records. No notebook, nothing on the site, `paper.md` not touched.
- **Limits:** Supreme Court only; the other data sets have no held-out recordings, and CORAAL showed a bigger
  swing between engines in the 12 Dec table. 28 summary numbers a second, not the audio itself.
- **How the 12 Dec check was done** (recovered from the session log, since it was not saved): errors and words
  summed by engine and audio label from `findings/audio-conditions/model-cells.csv.gz`; no model fitted.

### 12 December 2026, night: the data page's smaller tables in three tiers

Noah: "the website exposes a lot of csvs, and I'm wondering if that's overkill." The data page's
third tab now shows 110 tables that back something on the site, grouped by page, each with a
one-line description; 269 more "for re-running the analysis", folded shut; and 206 internal ones
are off the site, with a link to the public repository's `findings/` folder. A table is published
only if `tools/data_tables.csv` names it (tier, group, path, description); a new CSV under
`findings/` stays off and the build prints it under "not sorted yet". Bundles 68.4 MB to 43.6 MB.
Published 22:42, 0 failures (`site-decisions.md`, "Data page and whole-recording player").
**Closed at 22:59:** the old address `/data/tables-experiments.json` was still answering with
the copy from before 22:13, which holds five of the private ratings files. That was not a header
of ours: Cloudflare Pages keeps serving a removed file for up to a week. Asked whether to shorten
it, Noah said "sure"; there was nothing to shorten, so the two old bundle addresses now redirect
to the data page (`GONE` in `tools/build_public.py`; a redirect comes before any kept file).
Checked from outside twice: `302`, no table contents. To take a file off the site at once, add
it to `GONE`. Not checked: older deployments may still hold the old bundle at their own preview addresses.
Not decided: whether the seven September run folders that the early study still reads belong in
tier 2 (they are tier 3 now).
**The per-second master table is out, as a GitHub release** (Noah: "The github release is fine for
just the seconds table."). He uploaded it himself to the public repository, release
`data-seconds-2026-12-12`: Parquet 114 MB, gzipped CSV 210 MB and `COLUMNS.md`, under CC BY-NC-SA 4.0.
The data page has a fourth tab, "Every second (download)", that links to it; its addresses, sizes
and counts are in `tools/seconds_release.json`, and `check_public.py --live` checks that GitHub
answers at each. The words table was held back and is not mentioned on the site.
Published 23:41, 0 failures from outside.

### 12 December 2026, evening: the headline says which accuracy, and five fixes

Noah asked for five fixes, done "only through subagents". The full record, with a short summary and the open
questions on top, is `final-paper/fixes-12-12.md`. The paper (`paper.md`) and the existing results were not touched.

- **The headline** on the home page now begins "A transcription accuracy score depends on..." (live 19:16,
  commit ea850541).
- **The AI-use page** says how far Noah's oversight of the code went (live 18:38).
- **The two paper drafts** are committed privately and left out of the public repository.
- **The public repository** was updated at d2e0ec5c. It does not yet have the later changes.
- **Not built:** a quick check found the best engine barely changes with audio quality, so no audio-aware
  combining model was built. The check was not saved as a finding.
- **Fix 1, the 525 ratings.** They are interest-screening marks that pick and order the cards, not severity
  ratings. The site now says so wherever it named them.
- **Fix 2, H2b against smoothing.** The two numbers measure different things on different errors and do not
  really conflict. The paper should say "more likely in context, by GPT-2's score".
- **Fix 3, blind listening by who made the reference.** Of the 34 spots where the reference was wrong, 11 are
  the Supreme Court's record and 23 are the other data sets' reference transcripts; counts, not rates. New file
  `findings/whose-error/tally-by-reference-maker.csv` (`python tools/whose_error.py by-maker`).
- **Fix 4, the timeline.** `final-paper/timeline.md`, from the 979 commits, with the places where the draft or
  the record tells the order differently.
- **Fix 5, the severity profile retrained** on all 15,893 judged sentences (`findings/severity-profile-all/`,
  `tools/severity_profile_all.py`): AUC 0.918 and the right total, but it finds about one serious sentence in
  ten. The site and the paper still use the frozen profile.
- The site was republished at 21:01 on 12 Dec (0 failures from outside). Open items: first in the open work.
- **Late evening: "reference transcript" across the site** (Noah: "where appropriate, the record should be
  changed to reference transcript on the site. Don't rename the data columns."). About 38 pieces of text now say
  "the reference transcript"; "the record" stays only where the Supreme Court is meant. One-template text picks the
  word per data set with `name()` in `tools/reference_by.py`. Columns, answers and file names keep "record".
- **Late evening: Noah's row-by-row ratings are off the data page.** It had been publishing the 11 files that
  `exclude.txt` keeps out of the public repo. `tools/build_data.py` now reads that list (`private_files()`).
  Older Cloudflare deployments still serve the old tables at their own preview addresses; none was deleted.
- Both went live at 22:13 on 12 Dec (`rebuild.py --from data --deploy`, 0 failures from outside).

### 12 December 2026, afternoon: after a restart, and slide charts with few words

The laptop restarted while the last session was idle. Nothing was lost: the 12:04 deploy was live and pushed.
The restart stopped two local programs, the rating page for Noah's 100 sentences and the local preview of the
site; neither was restarted, and whether the rating page held unsaved ratings was not checked.

- **Slide charts.** Noah: the existing charts "will go on the site, but these ... would go in a presentation,
  so I want people to be able to get the gist quickly." `tools/slide_visualizations.py` runs each chart of
  `final_visualizations.py` unchanged and swaps in one short headline and one line under it, with no small
  print: about 26 words a chart against about 117. It writes `final-paper/slide-visualizations/` (36 PNGs,
  all looked at). The long charts and the site are untouched.
- Making every letter a fifth larger was tried and dropped: names under the bars ran into each other.
- The small print is left off the slides, so its cautions belong in the speaker's notes.
- `midterm/midterm-wrtieup.pdf` is now in `.gitignore`; the asr-work skill starts its supervisor on Sonnet.

### 12 December 2026, later: the headline once more, and every chart looked at

Noah: "look at the other 25 charts and fix any problems", and of the headline, "Can mislead implies an active
attempt to mislead almost, and sort of conveys that I have a bias."

- **The headline** is now "A transcription accuracy score depends on how errors are counted, and it does not say which errors matter." He chose it from four Claude offered, and that evening asked for it to say which accuracy ("like transcription accuracy").
- **The charts.** All 39 were pictured and looked at. Faults fixed in `web/widget/plot.js`: axis figures cut
  off (01), names colliding under bars (08), figures colliding over bars (02) and under dots (04), cramped rows
  (23), a figure struck through by a marked line (34). Six sub-titles described the PNG and not the page
  (04, 05, 12, 17, 24, 28); `site_plots.py` charts can now carry `"swap"` pairs to correct them. Chart 28 gained
  its line for the two human transcripts. Chart 36 lost a bold figure that did not mean "best".
- **Not done:** chart 12's title names Whisper's ratio, which the page shows only on hover (the PNG has a
  second panel for it). Drawing that panel needs a second value axis in `plot.js`.
- Details: `site-decisions.md`, the two "12 Dec, later" entries.

### 12 December 2026: the headline again, new cards under it, and charts drawn from data

Noah's words: "Let's change the headline to 'Judging a transcript by a single number can mislead.'", "get rid
of the cards that support the old headline. See if you can find cards that support this new headline", and
for the charts: click a point to reach the audio, hover text about the point, filters that rescale, and a
way of building them that takes more engines or data sets later. `site-decisions.md` has the three entries.

- **Home page:** the new headline; under it the "Article I" moment (13 Dec; until then "I'd heard") and a Supreme Court negation error.
- **Charts:** every chart on the site is now rows of data (`tools/site_plots.py`) drawn by
  `web/widget/plot.js`. Recording dots open the recording; other marks open the page they belong to.
- **To add an engine or a data set to the charts:** the docstring of `tools/site_plots.py`.
- Published (live 00:48 on 12 December, 0 failures from outside), pushed, and the public repository updated, as
  Noah asked in the same message.

### 11 December 2026, night: a new headline, two findings and the charts, in the preview

Noah asked whether the site's findings hold up, for a headline that rests on data, for the two findings
Claude named to be added with cards and charts, and for the presentation charts to go on the site
"interactive", with "filtering". Built on the 11th, published on the 12th.
`site-decisions.md` has the three entries.

- **The check of the ten findings**: most hold. Three things to fix, done on 12 December:
  the "3% against 24%" on the human-transcript page mixes two kinds of case (like for like it is 14% against
  61%, and 0.9% against 5.9%); the severity page never says the author rated far more sentences serious
  than Sonnet did; and the home page's "at least once an hour" is the searched figure, where the random
  sample says about 5.
- **The headline** in the preview is Noah's wording, "Assessing transcription accuracy from one metric is
  misleading.", with four points from the data under the opening sentence.
- **Two finding pages:** `finding-cross-check.html` (where engines disagree: 6.5% of Qwen3's Supreme Court
  words, 59.5% of its errors) and `finding-accuracy-bar.html` (78% against 50% of arguments at a 95% bar).
- **"All the charts"** (`charts.html`): the 36 presentation charts and three new ones, redrawn in the page
  by `web/widget/figure.js` from what `tools/site_charts.py` reads out of the matplotlib figures.
- **12 December, after midnight:** Noah said "do the three fixes, then publish and push". The three fixes are
  made (the human-transcript sentence like for like; the author's stricter ratings on the severity page; the
  home page's "about 5 times in an hour" from the random sample), and everything above is published (live 00:14 on 12 December, 0 failures from outside).

### 11 December 2026, evening: pushed, and the severity page on both draws

- **Pushed:** all 28 commits went to the private repository (Noah: "proceed", after a check of the 412
  changed files found no secrets, private files or oversized files). The public repository is untouched.
- **The severity page shows both draws** (Noah: "The website should have the latest verified correct
  figures"). Sonnet's rows are the 15,893 sentences; Qwen's stay the first 3,008. Serious share 1.9%;
  about 5 an hour. The first caution now names the 4 of 24 engine pairs that separate and still ranks no
  engine: Claude's wording, for Noah to read. Published 21:40, 0 failures. `site-decisions.md`.
- **Qwen asked again about its 41 set-aside cases** (Noah: "you can do those 41 qwen cases now"): all 41
  answered and valid, 10 minutes on the card (`findings/judge/qwen-reask-11dec.csv` lists them; run with
  `--subset qwen-reask-11dec`). The plain launcher would not have reached them first: Qwen has a standing
  backlog of 8,390 full-v1 cases it has never read (about 33 hours), and three of those were answered
  before the first run was stopped. The site does not show Qwen's answers on cards (`SHOW_QWEN` is off),
  so nothing needed publishing.
- **Asked, not decided:** whether Qwen reads the second draw's 12,885 sentences (about 72 hours at about
  20 s each on the 330 W brick; the Supreme Court's 3,216 alone about 18 hours, Claude's recommendation
  because Whisper's result there rests on Sonnet alone).
- **The audio page is published, and "The big picture" is now "Overall accuracy"** (Noah: "publish the
  audio page"; the rename is his idea, the exact name Claude's). Live 22:56, 0 failures. `site-decisions.md`.
- **The public repository is up to date** (Noah: "Update the public repo"), a snapshot of d95bb8d, its first
  update since 8 Nov (1,095 files). Left out, in the skill's `exclude.txt`: five files the safety scan
  stopped on (the site's Firebase web key in three, the private keys folder named in two) and eleven files
  of Noah's own row-by-row ratings and listening labels (asked; Noah: "Leave my ratings out").
- **Qwen on the second draw: not run.** Noah asked whether it is needed; Claude's answer was no, the 3,008
  shared sentences are enough to describe how far the two judges agree.
- **Still open:** the random cards; the
  public repository; the paper wording in `findings/followup-11dec/README.md`.

### 11 December 2026, later: the records, part F, the charts and a full deploy

- **Technical records:** both brought up to date by a subagent. The audit's 69 corrections are applied
  and marked; new sections 6.13 to 6.18 cover the second overnight job and the follow-up checks.
- **Part F:** Noah downloaded the answers (kept on `D:`). Two raters, 51 and 11 answers, 9 clips in
  common, one fewer than the script needs, so no agreement figure. Which account is Noah's is not
  certain. The admin export now has a `mine` column so this cannot recur.
- **Charts for the presentation:** 36 in `final-paper/final-visualizations/`, with a README ranking
  them; `tools/final_visualizations.py` remakes them from `findings/`.
- **Site:** published twice on 11 Dec (14:39 the public build with the export and footer-credit fixes;
  15:47 a full rebuild from the judges step). The audio page is still held back by the build. 41 of
  the Qwen judge's answers were set aside (questions changed) and wait to be asked again.
- **Open:** the audio page; the random cards (the severity page and the push were done that evening,
  entry above). Paper wording suggestions are in `findings/followup-11dec/README.md`.

### 11 December 2026: a code review of the unpushed work, fifteen findings fixed

Noah ran `/code-review xhigh` on the 23 unpushed commits and said "Do all". Not deployed, not pushed.

- **The one that reached results:** Silero's per-second speech values were out of time (31 values
  taken per second where there are 31.25; 24 seconds early by second 3,000). `prepare.py
  --fix-frames` rebuilt them for both runs, and every step after it was run again (noise, events and
  quality collect; the join; the model; the follow-ups; the held-out test; part A of the second
  overnight job). The old collected files are in `before-fix-11dec/` on `D:`.
- **What moved:** little. Low SNR on the Supreme Court 1.62x (was 1.65x); overlap 8.09x (was
  8.03x); hypothesis 15 still twelve of twelve; part A 1.67 / 1.97 / 1.69 (was 1.66 / 2.00 / 1.73).
- **What changed its conclusion:** engines insert fewer words where nobody speaks than where someone
  does (Supreme Court: Whisper 0.42 a minute against 0.81, Qwen3 0.21 against 1.34). The write-ups
  said "about the same". Also "deleted by all four engines" in overlap is 16.5%, not 10.4%.
- **The audio page cannot be deployed by accident now:** `build_public.PREVIEW_ONLY` keeps it and
  its menu link out of `public/`, and `check_public.py` fails if it gets there. `site-decisions.md`
  says how to release it.
- **Where it is written up:** "Corrections after a code review" in
  `findings/audio-conditions/README.md`; technical record 6.12; `heldout/README.md`;
  `hypothesis-tests.md`; `findings/overnight-2/README.md`.
- **Then the open items, the same day (Noah: "Do all of those still open items, and redo any
  analysis that needs redoing"):** the audio notebook run again (its refit matches the saved results
  on all 60 terms); the part C tables remade (only the miscounted column changed); the audio page's
  "10 decibels" now read from `noise.py`; the audit's overlap and accents scripts run again (timing
  checks identical; per-engine overlap 6.5x to 9.3x; no conclusion changed); and the older quoted
  figures in the audio README, both technical records, the held-out README, part A's report,
  `overnight-2.md` and `overnight-audit.md`'s summary brought up to the corrected run.
- **Worth knowing:** after the repair more words have no SNR at all (Supreme Court 2.8%, was 0.6%),
  because the mistimed values used to fill the gaps between detectors. Checked; not a new fault.
- **Not changed on purpose:** `hypothesis-tests.md`'s first-run results (dated record, with the
  re-run note beneath), report 1 inside `overnight-audit.md` (first run, with what moved listed at
  its start), and the audit's corrections copy of the internal record.

### 11 December 2026: four follow-ups to the overnight jobs

Noah asked whether the overnight jobs mean any finding needs a second look, then said "do all four
now". Results and suggested wording are in `findings/followup-11dec/README.md`; the code is
`tools/followup_11dec.py`. Nothing existing was edited, `paper.md` included.

- **Whisper on the Supreme Court:** still lowest per hour of audio (1.5 serious an hour against 3.2
  to 4.8), so the result is not made by the scoring rule. It does come from the sample weights: the
  judge rated about as many sampled sentences serious for Whisper as for Qwen3. Not traced.
- **Earnings-22:** the gap stays against the clean reference on the ten calls that have one (four
  engines 1.6 times the Court against the verbatim reference, 1.8 against the clean). Whisper alone
  nearly closes it (1.2). The two human transcripts differ by 10.1%.
- **Hypothesis 8** compares with Qwen3 alone, which leads under every rule, so it is not touched.
- **Wording for Noah to paste:** the judge's standard in the abstract and two other places, and
  "50% under the NCRA rule" beside the 78%.

**Newest (11 December 2026, morning): a second overnight job, six parts. Part F waits on Noah.**

- Noah asked for six parts, A to F; subagents did them and nothing existing was edited. The summary (what
  holds, what changes, what to cut, what Noah needs to do) opens `final-paper/overnight-2.md`; reports,
  tables and the local page are in `findings/overnight-2/`, scripts are `tools/overnight2_*.py`.
- A: the gap between data sets holds after controlling for measured audio quality (raw 2.2 to 2.7 times
  the Supreme Court's error rate; 1.7 to 2.0 with quality and turn-taking held equal). It is gone below
  about 15 dB of SNR. Never say audio quality causes or explains it. C: the leaders in Table 2 hold with
  each scoring rule switched off; Parakeet is ahead of Whisper on the Court only because contractions are
  expanded. C also corrects last night's audit, item 8: without the "hm" rule Nemotron is 12.76 on CORAAL
  and still first, not "about 13.3, third"; fillers spare Parakeet and Nemotron 0.9 points, not 2.
  D: under the NCRA rule every engine is 0.6 to 2.0 points worse and the leaders are the same
  (`notebooks/overnight2-normalizers.ipynb`). E: Noah's serious share weighted back is 14.8% (6.6% to
  24.9%) against Sonnet's 1.5% on the same 96; one rater, added afterwards, always give the range.
- **Open: part F (other raters) was not done.** The site's ratings are only in the online database. Noah
  downloads `answers-all-<date>.csv` from the admin page, then runs `tools\overnight2_raters.py site`.
- **Open: the random cards (B).** 300 cards are on a local page
  (`findings/overnight-2/random-cards/index.html`), banded by the severity model's score, not interest.
  Noah decides: publish or not, sentence or spot, where ratings are stored, who rates, licences, the bands.
- **Open:** whether the 12 Earnings-22 text excerpts in `D-real-pairs.csv` and the notebook may go
  public; whether to fix the small scoring faults part C lists.

**Newest (10 December 2026, 23:30): an overnight audit of the paper's figures. Read it before submitting.**

- Noah asked for an audit only, in ten items. Seven subagents recomputed the figures; almost every number
  matches its file. The summary (what holds, what changes, what to cut) opens
  `final-paper/overnight-audit.md`; reports, tables and scripts are in `findings/overnight-audit/` and
  `tools/audit_overnight_*.py`. Main changes for `paper.md`: "about 1 million errors" is sentences with an
  error (word errors are 2.1 million); "every test was planned" is not so; "barely predicts" is a
  short-sentence effect; "none of the 24 pairs separates" is overtaken; Table 2's Nemotron row is from
  before the repair. Nothing in the paper, site, results or technical records was edited.
- 69 corrections to the technical record are applied only in `technical-record-internal-audit-copy.md`
  (git-ignored, like the original). **Open: Noah decides which go into the two real records.**

**Newest (10 December 2026, 19:00): hypothesis 15 is run. All twelve predictions confirmed.**

- The labelling of October Terms 2016 and 2018 finished at 18:41 (135 of 135, no failures) and
  `heldout_test.py` ran unchanged. Overlap only 7.20x (original 8.03x), overlap and a speaker change
  7.13x (7.85x), speaker change only 3.76x (3.97x), noise adjusted 1.65x (1.65x); the eight others
  hold too. The overlap ratios are a little smaller than the originals; fast speech and "poor quality"
  only just clear 1. Detail: `findings/audio-conditions/heldout/README.md`. The steps listed in the
  14:40 entry below are done. The site's audio page shows this in the preview only.

**Newest (10 December 2026, 17:20): the judged severity sample is five times larger.**

- Noah: 3,008 "sounds small"; "do 1,000 for all four data sets"; "send it via batch API". A second draw
  of 12,885 error sentences (`tools/severity.py sample-more`, plan in hypothesis-tests.md before any
  answer) was judged by Sonnet ($38.61). Both draws: serious share 1.90% (1.65 to 2.16), inside the first
  draw's range as predicted; Whisper's share on the Supreme Court is below the other engines'. Detail:
  `findings/severity/README.md`, "The larger sample". **The site's severity page moved to both draws on
  11 Dec (entry at the top).**

**Newest (10 December 2026, 15:45): an audio page on the site, in the preview only.**

- Noah said "yes" to putting the audio findings on the site. `site/audio.html` (`tools/audio_page.py`,
  `tools/site_page/audio.html`) is built and passes the checks; **not published, waiting for Noah to read it**
  (`site-decisions.md`, 10 Dec, including how it sits with "cross-talk is not interesting"). Its held-out
  section fills in by itself after hypothesis 15 is run and the site rebuilt.

**Newest (10 December 2026, 14:40): the card is labelling two held-out terms, for hypothesis 15.**

- Noah: "is there gpu work to do? If so, do it." The speech-to-text queue was empty. The card now
  labels the audio of October Terms 2016 and 2018 (135 arguments, four engines already run), so the
  post hoc audio findings can be tested on recordings they were not found on. Plan and predictions:
  `hypothesis-tests.md`, "Hypothesis 15" (4d694ce, before any count); test script
  `tools/audio_conditions/heldout_test.py` (fd9bfa6). Output:
  `D:/scotus-corpus/experiments/audio-conditions/heldout/` (status in `supervise/status.txt`).
- **When `supervise/supervise.done` exists**, with `AUDIO_CONDITIONS_SET=heldout` and
  `AUDIO_CONDITIONS_DIR` set to that folder: `events.py --collect` and `quality.py --collect`
  (tagging environment), `master_tables.py --words` (project .venv) and `--join` (tables
  environment), then `heldout_test.py`. Results go in `findings/audio-conditions/heldout/`, then
  into hypothesis-tests.md, the README and both technical records.

**Newest first (10 December 2026, evening): nine follow-ups on the audio data; two technical records.**

- Noah: "do each of those analyses", and two technical records. `technical-record.md` is now the
  public one (cleaned by a sub-agent: no first name, spending, draft emails, machine paths or
  sign-in details; AI-use line; dated snapshot), in git and in the map. `technical-record-internal.md`
  is the blunt copy, git-ignored. Both have the audio results (5.12, 6.9, 6.10). The sub-agent left
  ten small choices for Noah (its list is in the session; e.g. the sentence that the study had no
  human-subjects review stays because the site says it; `WHERE-I-LEFT-OFF.md` is still cited).
- `tools/audio_conditions/condition_followups.py`, results in `findings/audio-conditions/README.md`:
  serious errors are NOT concentrated in bad audio (about 2% of error sentences are serious in clean
  audio and in overlap alike; 55% of serious errors are in clean audio); clean audio is 74-91% of
  words and the best engine still has 3.1% errors there on the Supreme Court; overlap and speaker
  changes carry 26% of Supreme Court errors from 6% of words; engines do not add many words in
  silence (Parakeet's bursts in long silences are the exception); error rate rises steadily with
  the overlap score and with falling SNR; Whisper degrades least in overlap; speakers differ by a
  factor of 2-3; EdAcc East and Southeast Asian first languages 1.42x; the syllable counter is
  only moderately right (Spearman 0.38-0.50); "uncertain language" is the language model failing
  on accented English (top guess Welsh).
- **Noah to do:** the 60 overlap clips (`full/overlap-listening/listen.html`) and 50 label clips
  (`full/label-listening/listen.html`), both on D:; read the public record before it goes to the
  public repo. Not pushed.
- Later the same day: `notebooks/audio-conditions.ipynb` (Noah: a claim "should be shown in code ...
  a standalone self explanatory jupyter notebook") refits the model from
  `findings/audio-conditions/model-cells.csv.gz` and matches the saved results. The listening page
  had a bug (lines in clock order scrambled the reference in 18 of 60 clips; fixed), now names the
  drawn word in its answers and lights words as the clip plays. Noah judged 17 clips: engine wrong 6,
  reference wrong 3, both 2, other 1, cannot tell 5; stopping there is fine.

**(10 December 2026, later): all the conditions in one model, and a listening sample.**

- Noah asked for a clustered test of all conditions together, "controlling for everything else,
  overlap gives an error rate of ...", the same for accent, and a listening sample of overlap errors.
- `tools/audio_conditions/condition_model.py` (tables environment, now with statsmodels): a Poisson
  regression of errors per reference token, every condition in at once, with engine and the
  speaker's group; standard errors clustered by recording; adjusted error rates by switching a
  condition on and off in the fitted model, with intervals from resampling whole recordings.
  Results in `findings/audio-conditions/adjusted.csv`; the README section has the tables.
- Headlines (four engines, other things held fixed): Supreme Court overlap 31% errors vs 3.9% for
  one speaker with no change (7.9x; raw 9.6x); 2.6x on CORAAL, 3.0x on EdAcc. A speaker change alone:
  4.0x Supreme Court, about 2x elsewhere. Low SNR 1.3x to 2.0x. Fast speech: nothing.
  A within-recording version agrees. Overlap and speaker change do not multiply, so they are one
  four-way term.
- Speakers: Earnings-22 calls from the Asian group 16.3% vs 7.9% for English-region calls (2.1x),
  Other Romance and Spanish/Portuguese about 1.6x, Germanic no different. EdAcc: first language
  other than English 12.1% vs 11.5%, no detectable difference (0.87 to 1.27). CORAAL has no accent
  comparison inside it.
- `tools/audio_conditions/overlap_listening.py`: overlap errors are mostly deleted words (Supreme
  Court 28 of 38 points), few insertions, so mostly not a reference that left crosstalk out.
  **Noah to do:** open `D:/scotus-corpus/experiments/audio-conditions/full/overlap-listening/listen.html`,
  judge the 60 clips, download the answers; then `--score FILE`.
- Not pushed.

**(10 December 2026, morning): audio-condition full run finished; master tables built.**

- The overnight run finished at 04:20: all seven families, all 730 recordings, no failures, every
  collect step run by the supervisor. Counts are in `findings/audio-conditions/README.md`.
- Noah: "Make the master tables now." `tools/audio_conditions/master_tables.py` writes, on D: (not
  git), `full/master/words.parquet` (25.8 M rows: each engine's tokens, C/S/D/I, timed, with
  speaker) and `seconds.parquet` (2.26 M seconds x 217 columns: engine error counts, audio values,
  label coverage). Every recording passes the check that its rows equal the alignment's totals.
  The join runs in a new `D:/audio-labels-env/venvs/tables` (pandas + pyarrow), not the project .venv.
- First look (`findings/audio-conditions/first-look.csv`, descriptive, untested): overlap goes with
  ~3x the error rate in every data set (Supreme Court 38.3% vs 4.5%); speaker changes and low SNR
  next; fast speech hardly matters. Caveat: some overlap "errors" may be gaps in the reference.
- Fixed: noise's collect read stale voice parts, so no reverberant span was flagged narrowband
  (now 236). Not yet looked at: 41,153 "uncertain language" spans.
- Next: a test that treats recordings as clusters, with the conditions together; listening to
  some overlap errors to see whose they are. Nothing pushed.

**9 December 2026, evening: audio-condition labels, full run under way.**

- Noah approved the full run (processor work, then the card once the Qwen judge was done), asked
  for a best-practice check (done, commit b2849e1), and asked that pyannote's continuous scores be
  saved too. Outputs on `D:/scotus-corpus/experiments/audio-conditions/full/`, not in git.
- Finished: speech and pauses (730 recordings, 626.7 h); Silero's 32 ms probabilities
  (`prepare.py --full-probs`, checked against the per-second file); sound events and voice/pitch,
  both collected. Running at 16:45: pyannote scores (`speakers.py --full-scores`, ~18:45), DNSMOS,
  SQUIM, language (~midnight), noise (tonight or tomorrow), speakers (90 of 730; Thursday or later).
- Results so far and the caveats (suspicious "vehicle"/"music" in Supreme Court audio and
  "sine wave"/"busy signal" in CORAAL; Earnings-22 narrowband has no clean cut; damaged MP3 frames in
  at least 10 Earnings-22 calls) are in the folder's README. Voice must be collected again once
  speakers finishes.
- Overnight (from 16:50): `tools/audio_conditions/supervise.py` runs detached, restarts dead workers
  and collects each family when it finishes; speakers, noise and language each have a second worker
  from the end of the list (`--reverse`). Morning: read `full/supervise/status.txt` and
  `supervise.log` on D:.
- Next: check the collects; then the per-second master table joining the labels to the engines'
  word alignments. Nothing pushed.

## Open work, roughly in order of value

**From the read-through of the technical records (13 Dec; Noah decides each).** Other files still carry what
the records had wrong; none was touched.
- `findings/audio-conditions/heldout/README.md` and `hypothesis-tests.md` (hypothesis 15's result) still say
  "Four of the twelve" main predictions (five) and that fast and slow speech were cut within the 135 arguments.
- `findings/accuracy-bars/` was built on 2 Dec, before Nemotron's 8 Dec repair; its README says 57% for Nemotron.
- `findings/severity/README.md` still says serious errors an hour are "not worked out per engine" (they are,
  `findings/followup-11dec/`), and gives the first draw's range as 4.2 to 8.0 (its own file says 8.1).
- `findings/overnight-2/parts/E-noah-weighted.md` has the 1.5% check the wrong way round.
- The CORAAL page of the site still says Nemotron "leads only because we count every spelling of 'hm' as a
  filler"; with that rule off it is still first (12.76 against Qwen3's 12.85).
- The November embedding pilot is called 860 pairs in three places; its data has 760 (Section 10, new row).
- `findings/human-value/README.md` still calls OT2016 unused; `hosting/firestore.rules` has out-of-date comments.
- Not checked in the records: Section 7.1's table of site figures is still the 8 Dec build's (eight rows
  confirmed as still printed); the verbatim accuracy-bar figures; most of Section 8.2; about half of Section 10.

**From hypothesis 16 (13 Dec; Noah decides each).**
- `paper.md` and its AI-use statement do not mention hypothesis 16. Two sentences would do: a combining model
  given the audio measurements did no better on held-out terms (`findings/combine-audio/README.md`).
- The public repository does not have hypothesis 16 yet (`/publish-public` when wanted).
- Not done: the same test on CORAAL, EdAcc or Earnings-22, which have no held-out recordings; a notebook.

**From the five fixes of 12 Dec (Noah decides each; details in `final-paper/fixes-12-12.md`).**
- Older Cloudflare deployments (for example the 21:01 one) still serve Noah's row-by-row ratings in their data
  tables at their own preview addresses. Deleting them in the Cloudflare dashboard is Noah's call.
- `paper.md` line 461 says the record "was wrong in 34 of 60 disagreements". That counts all four data sets;
  11 of the 34 are the Supreme Court's record.
- `paper.md` tells the order differently from the git history in six places (`final-paper/timeline.md`,
  section 11), among them "every test ... planned before its numbers were counted" (line 311; also in "The state
  of it now" above and in the map) and the one random sample where there are two.
- `hypothesis-tests.md` still quotes the 11 Nov smoothing figures ("46-48% against 52%"; now 47 to 50% against
  52.5%).
- The retrained severity profile is not in use: the site and the paper keep the frozen one, and serious errors
  per hour were not recomputed.
- Column, stratum and answer names in `findings/whose-error/` keep the word `record` for every data set, and
  older dated notes use it in the wider sense. Left as they are.
- Dates that differ between a note and its commit (`timeline.md`, section 12), and the "not confirmed" list
  (section 13).
- Not verified: that 100 severity sentences were drawn (read from the technical record, not counted), and the
  word-frequency recount in fix 2 (a stand-in for `find_smoothing.py`'s own count).
- The public repository is at d2e0ec5c and lacks everything after it.

**Nemotron's holes: what is left after the 8 Dec repair (Noah decides each).** Fixed and run again
8 Dec (first entry; `findings/integrity/README.md`, "The splice gap fixed"). (1) Decided 8 Dec:
the Supreme Court's Nemotron deletion rates are held back too (`DELETIONS_HELD`; site-decisions.md);
CORAAL's (12 of 48 depending on piece length) stay shown. Left: (2) two 16 Nov Supreme Court stretches that made
things worse (17-43 at 540 s, 24-1234 at 4440 s): take them out or leave them; (3) the paper (4.2,
limits) says the 13 "not synched" sentences are engine holes shown with misleading context.

**Where most engines agree against the record: whose error is it, and what kind? (Noah, 20 Nov;
outstanding.)** Cards where more than half of the other engines wrote what the card's engine
wrote are off the site until this is done (`record_backed()` in `tools/build_site.py`;
site-decisions.md, 20 Nov). Noah calls it an academic-integrity question.
- **Noah's hypothesis.** The human record's errors are mostly typos (mis-entries, such as a
  steno one-key slip: "grand injuries" for "grand juries"), with some omissions and
  mishearings. The engines' errors are partly mishearings and partly a language model's
  hypothesis about what was said, a meaning insertion. In his view that is a different
  error type from a typo: one is a mis-entry, the other inserts meaning.
- **To do.**
  - Take every case where most engines agree against the record; the 20 cards taken off on
    20 Nov (`findings/audit/record-disputed-cards.csv`) are a start.
  - Sort each by who erred: record, engines or audibly ambiguous. Use `tools/find_typos.py`'s
    groups (steno one key, one letter, sound-alike, not a word) for the record side.
  - Classify the engines' side: sound-alike mishearing, or a fluent rewrite that changes
    the meaning.
  - Noah listens to a sample; a text-only reading cannot settle who is right. **Built 21 Nov:**
    `tools/whose_error.py serve` (http://127.0.0.1:8767/), a blind page of 115 spots in five
    strata (suspected steno slips, a typed-data control, typed misspellings, the 20 disputed
    cards, a random baseline), with "legitimately ambiguous" as an answer (Noah). See
    `findings/whose-error/README.md`. **Noah: 77 of 195 answered (23 Nov); do more when you
    can** (`python tools/whose_error.py serve`, 5090 laptop only; early readings at the top).
    **Rebuilt the same day, before any answers:** Noah asked about spots with odd word
    boundaries, and they were our artefacts, not the engines'. `find_typos.py` now requires a
    clean swap on both sides: no extra engine word next to it ("the country's doing" against
    "the country is doing" had been read as "country's" written "is"), and each side's word
    one compared word as written. That dropped 26,129 candidates to 20,748; the sample was
    drawn again (pools 176 / 417 / 174 / 6,414).
  - Then decide whether those cards come back, captioned by what was found.
- **Scoring: two passes, OpenAI's normalizer then Noah's common-sense rules (21 Nov; code
  done and in force, full rebuild not yet run).** Noah approved rules 1-3 and the
  reorganisation; `site-decisions.md` (21 Nov) has the rules and the numbers. In short:
  versus = vs. = v.; "subsection"/"sub" dropped inside a citation; digits glued or split
  ("170.70" = "170 70" = "17070") forgiven; the old joining (`join_compounds`, any two words
  whose joined form appears anywhere: "are a" = "area", "the Re" = "there") replaced by
  `harmonise.respace`, which decides at each spot and only reshapes the engine's side, so
  the record's words are the same for every engine. Tests: `pipeline/tests/test_harmonise.py`
  (the crowd golden tables were re-frozen: Alpha, which writes "versus", 3.1% -> 1.5%).
  - **Noah marks the pair list** `pipeline/scotus_asr/scoring/spacing-pairs.csv`: in the
    `verdict` column, "same" (a writing choice: "cash flow" / "cashflow") or "different"
    (two words: "are a" / "area"). Unmarked rows follow `suggested`, Claude's guess (Noah,
    21 Nov: "follow suggestions"), and its "your call" rows, where open or closed changes the
    grammar ("every day" / "everyday", "set up" / "setup"), count as same until marked
    ("forgiven until marked"). So only the 91 "different" rows count by default. Worth
    Noah's eye first: the 109 "your call" rows and the 91 "different" ones (some guesses
    are wrong: "in so far" / "insofar" is suggested "different").
    Rebuild the list with `tools/spacing_pairs.py`; marks are kept. Marking can come
    before or after the rebuild: any mark makes the line-ups stale again.
  - **Rebuild everything: done 22 Nov (see the top).** What was planned:
    the line-up cache goes stale by itself (it watches the scoring code and the pair list),
    then the finders, `update_cases.py` (keeps case ids; changed cases get new ids, gone
    ones are marked), `build_data.py`, `benchmark_tables.py`, `build_site.py`, deploy.
    - **What it touches (measured 21 Nov, scratch judge_impact2.py):** of 39,517 live judge
      cases, about 1,056 change shape and 62 become matches (2.8%; an upper bound), plus a
      few hundred new ones from spots now counted (on to/onto, a while/awhile, maybe). 576
      of Qwen's answered cases are touched. 3 of the 61 cards (coraal-001, scotus-032,
      coraal-047): check them by eye after the rebuild.
    - **Sonnet re-judging: through the Batch API** (Noah, 21 Nov: "do it after this work is
      done, but through the batch api"). Estimate about $3-5 for the meaning question plus a
      few dollars for weight/cause/repair/QA on touched cases, under $10; give Noah the exact
      count and cost before sending.
    - **Qwen keeps running** (37,674 of 55,255 on 21 Nov, ~165 cases an hour): the runner
      rereads the case list each batch of 500, skips cases marked gone and picks up new ones.
  - Also found and fixed 21 Nov (in `harmonise.py`, tests in `test_harmonise.py`): "can not" =
    "cannot" on both sides (keeps the "can't"/"can" negation cards a one-word swap), and a
    contraction matches either word it can stand for ("I'd" = had/would, "it's" = is/has),
    "shan't" = "shall not", "o'clock" kept whole.
  - Before the change, about 7,000 joined words sat inside counted errors; none of the 61
    cards on the site rested on a bad join (scotus-032 "intra brand" = "intrabrand" is
    right). `tools/count_joins.py` measured it (against the old joining).
- **The "How errors are counted" page (21 Nov; fact-checked and published 22 Nov, see the top; the numbers below are the earlier ones).**
  `site/normalizer.html`, reached only from the Findings page (first finding under "About
  the measuring itself"; Noah: not on the banner). Where OpenAI's normalizer counts the same
  words written two ways as an error: Supreme Court 6.5-9.4% of each engine's errors, other
  data sets 1.0-3.9%; largest causes section letters in parentheses, compounds, possessives;
  two examples with clips per problem; a list of changes to ask OpenAI for (Noah may show it
  to someone there himself; nothing is sent on his behalf). Data `findings/normalizer/`
  (README), code `tools/normalizer_audit.py` and `tools/normalizer_page.py`.
  - **Waiting:** an independent fact-check agent writing
    `findings/audit/claims-2026-11-21-normalizer.csv`; apply its corrections, then rebuild,
    check_page, build_public, check_public, deploy the preview, check `--live`. A fix is
    already in the code, not yet built: shares shown to one decimal place.
  - Examples not yet checked by ear (the page says so).
- **Do the record's errors change the meaning less? (Noah, 22 Nov; first pass done, text
  only.)** `tools/error_meaning.py`, `findings/error-meaning/README.md`. One-token changes
  where the record stands alone against most engines, against those where one engine
  stands alone against the record and most other engines, scored as minimal pairs. The
  record's move the meaning less on the Supreme Court, CORAAL and EdAcc (not Earnings-22),
  but carry a negation change and an NLI contradiction about as often as the engines'
  (CORAAL alone is lower). Cleaned the same day (`clean` stage: dialect, conventions,
  names, answer words, overlapping speech left out of both sides; negation narrowed to
  clause negation): about the same share left both sides and the result held. What is left
  (347 record-side contradictions) can't be sorted by text. **Added the same night (Noah):**
  40 record-side and 40 engine-side clause-negation contradictions on the blind page
  (`whose_error.py add-negation`; 195 items now, none answered). **Noah:** listen
  (`python tools/whose_error.py serve`). Site raters also flag record errors, since the
  record is one of the blind versions on the rating page, but only on clips in their queue.
- **Noah, 21 Nov: the human errors need addressing too, and they look like typos of two kinds.**
  The Supreme Court's are steno slips: they come out as correctly spelled real words, so they
  are wrong and often nonsensical in context, and a lay reader can't read through them (Noah,
  a court reporter, can). The typed data sets' are ordinary keyboard typos ("grwoth",
  "luxtury") that readers have read through for a century. Ideas to follow up:
  - **Detect real-word errors by sense, not spelling.** A spell-checker (word list) catches
    the typed ones; it cannot catch "the stork market". Score each record word in context
    with a small language model: a steno slip should be far less likely than the engines'
    word there. This also finds slips where the engines don't all agree, which
    `find_typos.py` (clean one-word swaps only) misses. Existing libraries to look at first:
    contextual / real-word spell-checkers (e.g. NeuSpell, spaCy's contextualSpellCheck,
    LanguageTool's confusion rules).
  - **A keyboard-distance mirror of the steno distance:** for the typed data sets, whether the
    wrong letters sit next to each other on a QWERTY keyboard, as the steno test does for
    steno keys.
  - **LLM proofreading of human transcripts** (a separate study; Noah bets the human errors are
    algorithmically correctable). A cheap pilot: give an LLM record passages with known slips
    ("grand injuries") and no audio, and count what it fixes and what it wrongly "fixes".

**The site reads as pro-human-transcriber; balance it (Noah, 20 Nov; later).** Looking at the
redesigned front page: every card shows an engine wrong and the human right, which "taints the
whole study". The data points both ways.
- **Errors ASR makes against errors humans make.** Consider a section, or a page, setting the
  two side by side: the human slips (`findings/typos/`, the "grand injuries" kind), the places
  most engines agree against the record (the item above), and the tidying both sides do
  (smoothing study: `tidy-meaning-human` against `tidy-meaning-machine`).
- **A write-up on the imperfections of human transcription.** What court reporters and
  transcribers get wrong and why (steno mis-strokes, omissions under crosstalk, tidying,
  house style), with our own examples. For the site and the paper.
- Depends on the "whose error is it" analysis above for its numbers.

**Findings and smoothing pages need more work (Noah, 20 Nov; later).** The 20 Nov redesign
trimmed them, but they still need a proper rework. Smoothing may become a sub-page of findings.

**Skip fixes smoke-tested; Whisper re-running (14 Nov).** `findings/failures/skips/smoke-test-2026-11-14.md`.
- Whisper W1 (word timestamps off, aligner word times) re-running for all four data sets
  since 14 Nov 22:27 (queue, about 33-40 GPU hours, into `-whisper-w1` runs). After it:
  re-score, `find_skips`, match Whisper judge cases to the new run (only ~40-50% survive
  word for word; judge the rest: Sonnet batch, Qwen), re-check the Whisper cards against
  the new run, then put the deletion rates back.
- **W1 word times at segment seams are out of order** (31-348 words a recording start
  before the word before them; the aligner's 0.5 s padding). Words and WER unaffected.
  Before skips, cards or clips use W1: a no-GPU step that puts them in order, and the
  same clamp in `faster_whisper_engine._align_words` for future runs.
- The EdAcc dev W1 row was skipped by the running queue (it shared run name + terms with
  the test row; runner fixed in 0363083). The supervisor restarts the queue once after the
  Supreme Court row so it runs.
- Parakeet: the stall is in the model (four independent decodes agree, onnx-asr included).
  30 s pieces cut at pauses tried and rejected (15 Nov). Noah chose P2cw8 (15 Nov): wide
  readings, 80% agreement. In the engine as `reread_gaps_guarded` (29d0802; matches the
  smoke output word for word on 24-38) and applied to finished runs by
  `tools/reread_parakeet_guarded.py`, which writes `run-*-parakeet-guarded` from exactly
  the files lineup uses. The supervisor starts it when the Whisper queue is empty (730
  recordings, about 12-18 GPU hours; log `D:/scotus-corpus/runs/guarded-reread.log`).
  Then: point `lineup.py` at the -guarded runs (and stop the -capped swap for them) at
  the same time as the Whisper W1 runs, so finders, cards and judge cases rebuild once.
- **Integrity check of every engine, next on the GPU after the queue (Noah, 15 Nov: "we
  should do that integrity check after the ASR queue is done"), before the Qwen judge
  restarts (it takes ~21 GB).** Only Whisper's and Parakeet's skips were ever re-decoded;
  Qwen3's non-seam skips and all of Nemotron's were not. Plan: a random sample of each
  engine's errors (not just skips), about 50 per engine and data set; re-decode each clip
  alone with the same engine settings; same error = the engine, gone = our pipeline is
  suspect. Also compare full-file WER with published figures on the same data sets.
  Nemotron needs RunPod (tell Noah before spending). **Started 16 Nov** (`tools/integrity_check.py`,
  `findings/integrity/README.md`, which has every result below): Qwen3 and Nemotron sampled
  (200 each); verdict self-test 396/400 and 302/341; the supervisor runs the Qwen3 decode
  after the guarded re-read. Whisper and Parakeet: sample after the line-up switch and case
  rebuild (`integrity_check.py sample --engines Whisper Parakeet`), then decode.
  **Nemotron done 16 Nov** (RunPod $0.59): 52 of 200 errors the same on both one-minute
  clips, 77 gone, but away from the error the clips are about as accurate
  (`tools/integrity_context.py`): its particular errors depend on input length, not on our
  code. What is ours: **broken stretches** where the long-input transcript collapsed
  (`tools/broken_stretches.py`, every engine, by minute): Nemotron 110 Supreme Court minutes
  in 53 recordings, 14% of its errors there; smaller pockets for Granite (EdAcc), Qwen3 and
  others (Earnings-22, not looked at: a gap in Rev's record would look the same).
  Re-transcribed on their own on RunPod ($1.24, after a stuck card cost $1.38; balance
  ~$2.78): 78% error to 13% (Supreme Court), 18% (CORAAL).
- **Nemotron spliced runs, ready for the rebuild** (Noah, 16 Nov: "Do your suggestion"):
  `tools/nemotron_splice.py` wrote `run-scotus250-nemotron-3300s-fallback-spliced` and
  `run-coraal-nemotron-3300s-fallback-spliced` (originals untouched; cut by the line-up's
  alignment, not the collapsed word times; log `findings/integrity/splice-log.csv`), rescored.
  Standard rule: Supreme Court 7.10 to 6.58% (all 53 spliced recordings better), CORAAL
  11.94 to 11.83% (6 better, 2 worse by 0.15 and 0.38). Nemotron is still last on the
  Supreme Court (Qwen3 4.77, Whisper W1 5.93, Parakeet 6.07 before guarded). **At the
  rebuild:** point `lineup.py` (`SCOTUS_RUNS`/`OTHER_RUNS` Nemotron for scotus and coraal)
  at the -spliced runs together with W1 and -guarded; say on the site that these stretches
  were transcribed again on their own. Earnings-22 and EdAcc not spliced.
- **Cards checked against every pipeline fault** (`tools/card_pipeline_check.py`, 16 Nov):
  nine taken down (six Whisper cards the W1 run does not make, three Parakeet cards at a
  join); 58 shown. Still to check: Supreme Court Parakeet cards against -guarded, Nemotron
  card scotus-23. Rerun the check after the rebuild.
- Site renamed 16 Nov: "Writing down speech is harder than it sounds" (site-decisions.md).
- **Screening safeguard for the rebuild:** spots Noah has rated whose versions change with
  the W1/guarded runs go back into his queue, flagged (spot ids are reference positions, so
  answers stay attached, but Whisper's line can change).
- The Qwen judge is paused for the re-run (it needs about 21 GB of the card); restart it
  with `tools/run_qwen_judge.ps1` when the queue is done.

**Embedding-based meaning measure (14-15 Nov; running on the processor).**
Research: `findings/semantic/embedding-research-2026-11-14.md`; pilot:
`findings/semantic/pilot/` (EmbeddingGemma-300m chosen: AUC 0.80 against Sonnet's meaning
labels, 0.77 on single-word errors where word counts get 0.50; blind to changed digits and
some lost "not"s, so negation and number flags sit beside it). **Full run done 15 Nov**
on every engine but Whisper: `findings/semantic/README.md` (then: Qwen3 moves meaning least on
every data set; 4-6% of Supreme Court sentences moved, 11-19% elsewhere). Numbers compared
as whole phrases (Nemotron's spoken-out numbers were being scored as changes). **Done 4 Dec:
Whisper W1 added and the summary rebuilt from the current line-up; Whisper ties Qwen3 on the
Supreme Court, so Qwen3 no longer leads on every data set (see the top of this file).** To do:
a paired engine comparison if it goes in the paper; a line in
the paper's AI-use statement (Claude Code built and ran the measure).

**Screening spots before others rate them (15 Nov).** Noah: many errors are boring, so the
scores pick likely-interesting spots, he screens them (interesting / boring / looks like our
bug), and only what he passes goes to raters. `findings/screening/README.md`. `build_spots.py`
gained meaning-measure signals (contradiction, large distance, embedding against Sonnet, all
engines different) and a `suspect` column of pipeline fingerprints (277 of 2,125 spots held
back: Whisper-only before W1, piece joins, spelling-only, times apart). Queue of 300
(`screen_spots.py build`: 7 top, 2 random explore, 1 hidden suspect per ten, chances
recorded); page `python asr-capstone/tools/screen_spots.py serve` (local, port 8766).
Research: `findings/screening/committee-research.md`. To do: Noah screens; after about 100
answers fit a logistic regression on them to reweight the score and check the bug rule;
re-decode test of held clips on the GPU after the queue; his call on two research points
(quota per reason; a truly random "ordinary" pool). spots.json changed but the rating page
is not redeployed.
**Then, same day: on the live admin page** ("Screen spots"; 1-5 interest, our bug, can't make
out; clips levelled to -20 dBFS; deployed, `check_public.py --live` 0 failed). Rating page
redeployed with the rebuilt spots (some spot ids changed). Rules published by Claude through
the Firebase CLI (Noah signed it in as the project account; `hosting/firebase.json`): adds
`screening/`, `screen_answers/` and the join-date rule; stranger test 0 failed of 26;
`SAVE_JOINED = true` deployed. **Waiting on Noah:** upload `findings/screening/screening.json`
("Upload a new screening queue") and `findings/spots/reveals.json` ("Upload who wrote what")
on the admin page. Answers come back with "Download my answers" + `screen_spots.py pull`.

**New engines to test the architecture hypothesis (13 Nov, Noah: "about $100"; Supreme
Court on Gemini 3.5 Transcribe's free tier).** Research: `findings/models/commercial-architectures.md`.
Chosen because they separate design from style: AssemblyAI Universal-2 (Conformer RNN-T,
a second weak-language-model engine) against Universal-3.5 Pro (LLM decoder, same maker);
Rev's open Reverb (same weights decoded CTC-only or with its attention decoder, and a
verbatimicity knob 0-1; local, free; WeNet on Python 3.14 untested); Gemini 3.5 Transcribe
verbatim vs smart; MAI-Transcribe-2 verbatim vs clean; ElevenLabs Scribe v3 as the best
black box. Plan: a clip panel (~1,200 clips, ~8-10 h) from the smoothing judge sample,
audited cards, skips, flip windows, dialect places and restarts; every engine, ours
included, on the same clips (pad 2 s of silence at the end: Gemini drops final words).
Licence check done (13 Nov, same file): Supreme Court anywhere; EdAcc, CORAAL and
Earnings-22 only on paid tiers with training off (AssemblyAI and ElevenLabs: opt out
before the first upload). Google AI Pro gives $10/month Cloud credit for the Gemini API.
Waiting on Noah: go-ahead and API keys (his to create; never opened by Claude).
Panel built 13 Nov (`tools/build_clip_panel.py` -> `findings/panel/manifest.csv`, audio in
`D:/scotus-corpus/experiments/clip-panel/audio/`). **Noah's setup, about an hour:**
(1) Google: claim the AI Pro $10/month Cloud credit (Google Developer Program); in AI
Studio make two projects, one left free (Supreme Court only) and one with billing on;
(2) AssemblyAI: paid account, opt out in Data Controls *before* any upload;
(3) ElevenLabs: account, opt out of training under Terms and Privacy > Data use;
(4) Azure: Foundry resource with MAI-Transcribe-2 deployed (the slowest step).
Store each key with `setx` (GEMINI_API_KEY_FREE, GEMINI_API_KEY_PAID, ASSEMBLYAI_API_KEY,
ELEVENLABS_API_KEY, AZURE_SPEECH_KEY + AZURE_SPEECH_REGION) and restart Claude Code so it sees them. Our own
engines on the clips need the GPU, so that half waits for the Qwen judge (~43 h left on 13 Nov).

**Decision for Noah (13 Nov): ellipses scored as words.** The standard OpenAI normalizer
leaves a "." where an ellipsis was ("online… about..." becomes "online . about ."); ours
leaves "..". Earnings-22 references have 2,264 such tokens (0.23% of their words) and the
engines almost none, so every engine's Earnings-22 rate is up to about 0.23 points high,
equally (ranking unchanged). Elsewhere only Whisper writes "...", worth at most 0.03 points.
Recommendation: keep the standard rule (published figures, such as OpenAI's 12.6% for
Whisper on Earnings-22, include it) and say so in the paper. Alternative: drop dot-only
tokens as a stated choice, like "hm", and rescore and rebuild (about an hour, CPU only).
Found because the cards' new normalization shading showed "and .." on the Earnings-22 page.

**1. The human floor. Nothing else scales the results without it.**
A verbatim error rate of 15% means nothing until somebody knows what two
professionals score against each other. Oyez does not work for this - it appears
to edit the Court's own transcripts rather than transcribe independently. Three
routes, best first:

- commission a certified reporter for one or two arguments from the same audio;
- ask Heritage Reporting whether draft and final transcripts differ, and by how
  much;
- ask Oyez directly how theirs are produced, which settles it either way.

New in October 2026, and now the plan: federal bankruptcy courts sell the FTR audio
and the filed transcript of the same hearing for a few dollars, and I hold an RPR, so
I can make the second transcript myself, blind. Budget about $100. The steps, and how
to choose hearings, are in `court-audio-access.md` ("The $100 plan"). Next action:
register for PACER, then pick hearings on CourtListener.

**1b. Ask Taylor Jones for the "Testifying while Black" audio** (added 1 November 2026).
The 83 stimulus clips the 27 Philadelphia court reporters transcribed are not published;
with them the engines could be scored on the same audio as the reporters. A draft email is
in `midterm/drafts/email-taylor-jones.md` (local only, git-ignored), for Noah to send
himself. Nothing here sends messages on his behalf (see `CLAUDE.md`).

**1c. Ask CUNY's HRPP before collecting anyone's ratings** (added 7 November 2026). The
public site will let people make an account and rate clips (Cloudflare Pages plus
Firebase, chosen 7 Nov; `going-public.md`). Analysing those ratings is probably human
subjects research, likely exempt, but the HRPP decides. A draft email is in
`midterm/drafts/email-hrpp-ratings.md` (local only, git-ignored), for Noah to send himself
after telling his professor. Noah's own ratings don't wait for this.

**1c2. Ask Rev whether the Earnings-22 audio may be played on the site** (added 12 November
2026). The repository licenses the transcripts (CC BY-SA 4.0) but says nothing about the
audio, so the Earnings-22 pages are text only. A draft email is in
`midterm/drafts/email-rev-earnings22-audio.md` (local only, git-ignored), for Noah to send;
it links the site's Earnings-22 page. If Rev agrees, set `PUBLISHABLE` in
`tools/build_explorer.py` and drop the Earnings-22 exceptions in `tools/build_public.py`.

**1c3. Ask the EdAcc authors who transcribed it** (added 23 November 2026). No public
source names the firm (checked: paper, corpus README, project page and blog, Hugging Face
card, Nina Markl's thesis with the data statement). What they do say, all of it more than the
site now carries: "professional transcribers at an external transcription company", data
deleted ten days after receipt, paid from an ILCC small research grant, "no further
annotations" (no second check). The transcripts mark unclear speech "(( ))", an LDC-style
convention. One UK firm (Armstrong Transcriptions) states a 10-day audio retention, a
coincidence only, not evidence. A draft email is in `midterm/drafts/email-edacc-transcribers.md`
(local only, git-ignored), for Noah to send himself. Site wording ("the paper does not say
who", `tools/build_site.py`) could be updated with the facts above; Noah's call.

**1d. Deploy the public site** (built 7 November 2026). `tools/build_public.py` writes
`public/` (git-ignored): the site and the four whole-recording pages as a normal static
site, plus accounts, `rate.html` (the bench's questions, blind to the judge until saved),
an admin CSV export and the privacy and contributor pages. Checked in Edge in its test
mode by `tools/check_public.py`; Firebase and `hosting/firestore.rules` are untested until
the project exists. Noah's steps, about 2-3 hours: `hosting/SETUP.md`. Ratings stay
limited to the allowlist until the HRPP answers (1c). Made ready for Cloudflare on 8 Nov
(`hosting/cloudflare-readiness.md`): security headers and a strict Content-Security-Policy,
a small `_worker.js` so clips can start mid-file (Pages can't otherwise), a real 404.
Two decisions still Noah's: the contact address and the date emails are deleted (SETUP
step 0); then the go-live checklist at the end of SETUP.

**2. Listen, on the listening bench** (https://claude.ai/artifact/EXPd6H8ScWUMjqhpZZrDgs,
private). 200 random flagged spots, each with audio
and every model's words (each word highlighted as the clip plays), built by
`tools/build_listening_page.py`. Labelled by the rules in
`labelling-guidelines.md`: once, by ear, ticking eight yes/no questions, then who
is right - blind to the sorter's and the judge's labels (kept in `answers.json`
beside the page). The reading pass was dropped on 15 October. The guidelines are at
version 0.2: pilot 20 spots, fix them, freeze as 1.0, then run
`judge_spots.py --bench` and compare. Then compare: how often
the rules and the judge agree with the ear is the number that says whether the
counts in `findings/crowd/` can be quoted. The page keeps every label in the
browser as well as the account, and says beside the count which one is saving
(fixed 12 October, after the account's copy was found empty).
When the labelling is done, press "Copy all labels" and paste into a JSON file,
or Claude exports the page's `labels-v02` collection; then run
`python tools/compare_labels.py --labels <file> --answers findings/crowd/listening-bench-answers.json`.
Also still to hear:
- the small-word spots in `findings/crowd/against-the-record.csv`, where all the
  machines heard one thing and the record has another. These are where a
  reporter's slip or edit would show, and a reporter is the right judge.
- the silence list at the end of the notebook: 12 moments, 52 seconds in all,
  where every model wrote nothing and a speech detector hears speech. This replaces
  the old "eighteen", which compared four models before the September fixes.

**3. Before the next corpus run** - done 16 October 2026, apart from the last
sentence. Every engine, Whisper included, now calls `gpu.prepare_gpu` before
loading: it refuses if PyTorch sees no card (the processor-only build), checks
free memory against the engine's own `APPROX_VRAM_GB`, and sets the ceiling.
The ceiling is worked out from the card in use (leave 8%, at least 1.5 GB, and
never plan on what other programs hold), which is the old 92% on the 5090, so
nothing measured there changes. Qwen3's figure is 16 GB: it peaked at 14.4
GB on OT2010, well above the first estimate of 10. The aligner's precision is now its own
setting, `engine_options: {aligner_compute_type: ...}`, recorded in every
result; left unset it keeps the old rule (float16 for Qwen3 and Canary, float32
for Voxtral and Granite), so the published runs stay reproducible. **Still to
decide:** whether new runs should all use one aligner precision - doing so
changes Qwen3's timings between OT2017 and later terms. Then the six copies of
the chunk loop could become one helper in `asr/base.py` - not done yet because
it changes the engines that produced the published numbers.

**3b. Qwen3's repeats at the joins between its pieces** (found 19 October 2026 while
picking Figure 1's clips). The scoring removes words written twice where two 280-second
pieces overlap only when the repeat matches word for word; "seatbelt" against
"seatbelts" breaks the match and the whole repeat stays. In OT2017 the 10 seconds round
each join hold 37% of Qwen3's added words in 7.4% of the time: about 1,700 extra words,
0.26 points of its error rate on both rules. No ranking or finding changes. A looser
match in `scoring/seams.py` would fix it, but it changes the scoring behind the
published numbers, so it waits for a decision.

**4. A frontier model for the formatting.** The same tool, the same 15
arguments, with Claude or another hosted model in place of Gemma: one more
backend in `ask()`. The transcripts are public domain. Worth trying the step 1
prompt first, since it is the one that helped every model. Then a narrower
word step than step 2: allowed to fix names and legal terms only, never
repetitions or grammar, which should keep most of the fixes and little of the
damage.

**5. The other fourteen terms.** 148 arguments of 1,037 have been transcribed,
but outside October Term 2017 only by Whisper. Checked on `D:` on 16 October 2026:

| What | Arguments | Models | Run |
|---|---|---|---|
| October Term 2017 | 61 | all seven | the runs listed in `findings/README.md` |
| October Term 2010 | 77 | Whisper only | `run-20260918-035220`, the same run as Whisper's 2017 cases |
| October Term 2025, the first corpus trial | 8 | Whisper only | `run-20260917-041257` |
| Hand-checked sample: Braidwood (OT2024), Callais (OT2025) | 2 | Whisper only | `runs/run-20260916-041602` (Kasten, its third case, is one of the 77) |

The 2010 scores had never been reported. They are Whisper's only result outside
2017. Re-scored with the October fixes on 16 October 2026
(`findings/harmonise/run-20260918-035220/`, by `tools/rescore_harmonised.py
--run`, 15 seconds on the processor):

| Whisper | arguments | benchmark rule (leaderboard) | benchmark rule | verbatim rule |
|---|---|---|---|---|
| OT2010 | 77 | 6.77% | 6.32% | 15.76% |
| OT2017 | 61 | 6.16% | 5.71% | 14.53% |
| OT2025 trial | 8 | 6.12% | 5.67% | 14.90% |

The 2017 row reproduces the published table exactly, which is the check that
the 2010 row was scored the same way. So 2010 looks somewhat harder for Whisper,
by about 0.6 points on the benchmark rule and 1.2 verbatim. One model and one
other term - not a finding yet. The three sample cases are in
`findings/harmonise/run-20260916-041602/`; their transcripts are not in git, so
those numbers can only be remade on the 5090 laptop.

Still to do, in order:

- ~~Re-score the 2010, 2025-trial and sample runs with the October fixes~~ -
  done 16 October 2026, above. "Before" matched each run's own saved scores to
  within 0.009 points (one case, 09-571, whose reference was re-read a day after
  scoring and lost one word).
- ~~`tools/llm_format.py` and `tools/build_listening_page.py` broken~~ - fixed
  16 October 2026: both read files through the model set, as `crowd.py` does.
  A rebuild of the listening page gives the same 200 spots; only the judge
  columns of `findings/crowd/listening-bench-answers.json` are behind (the judge
  now gives primary and secondary labels and has judged 10 of the 200, not 1).
  The planned `judge_spots.py --bench` run will bring that file up to date.
- The corpus location now comes from `asr-capstone/local-paths.yaml` (not in
  git; copy `local-paths.example.yaml`). Configs say `{scotus_corpus}/runs`.
  This laptop has the file; a fresh clone on the 5090 laptop needs it made.
- ~~Sanity-check the early Whisper runs~~ - done 16 October 2026, because they
  were transcribed before the September bug fixes and before each model got its
  own settings. They hold up. Whisper's engine code has changed only twice since
  (load the model once a run; record the settings used), neither of which
  changes the words, and its settings are the same as today's. The published
  2017 Whisper figures come from the same run as the 2010 cases.
  `sanity_check_run.py` results: 2010 + 2017, 1 of 138 flagged; the 2025 trial,
  3 of 8; the three sample cases, none. Every flag is either words repeated at a
  join between two pieces of audio (`09-150`, `25-112`, `25-466`), which the
  scoring step already removes, or `25-406`, flagged as a loop at 256 words a
  minute but in fact 25 seconds of real, fast speech - the check's limit is 250.
  No re-transcribing needed.
- Item 3 above, then the three default engines (Qwen3, Whisper, Parakeet) on
  2010, so the comparison across terms rests on more than one model.
- Then everything else: twelve terms not started at all (OT2011-2016 and
  OT2018-2023), plus 61 of 62 arguments in OT2024 and 49 of 58 in OT2025 - 889
  arguments. Nothing new has to be built; it is machine time. Re-run Qwen3 and
  Canary for honest speeds while at it.

**The near target (16 October 2026): about 250 arguments with all or most
models**, run overnight and during office days on the 5090 laptop. Started the
night of 16 October: Parakeet then Qwen3 on 2010 (for the midterm), then
Parakeet, Whisper and Qwen3 on 2021, then the same on 2025. Since 17 October the
queue is a file, `pipeline/overnight-queue.csv`, run by `pipeline/overnight.ps1`
and looked after by the `asr-work` skill (`.claude/skills/asr-work/`): say "do
some ASR work" or "good night", at any hour, and Claude checks the card and starts
it, then a background supervisor agent checks the first output of each item,
restarts it after a crash, confirms progress is saved and keeps `overnight-log.md`,
while the conversation stays free. Say "stop the ASR work" or "good morning" and it
stops after the recording in progress and reports.
17 October: 2010 is done for the three default engines. Qwen3 ran at about 10x
real time, not the 4.6x in the table above, which confirms that figure was
measured while the card was paging. Both new runs pass `sanity_check_run.py`
(the one pace flag, 09-1159, is a fast speaker in Stanford v. Roche, read and
coherent). Re-scored with the October fixes (`findings/harmonise/run-scotus250-*`):

| Engine | benchmark rule, OT2017 → OT2010 | verbatim rule, OT2017 → OT2010 |
|---|---|---|
| Qwen3 | 4.44% → 5.79% | 15.55% → 17.01% |
| Whisper | 5.71% → 6.32% | 14.53% → 15.76% |
| Parakeet | 6.94% → 7.84% | 18.18% → 18.68% |

2010 is harder for all three, the order holds (Qwen3 first on the benchmark
rule, Whisper first verbatim), and every engine is still 2.4 to 2.9 times worse
as a record. Qwen3's lead over Whisper on the benchmark rule shrinks from 1.3
points to 0.5. Not yet looked at: why 2010 is harder (recording quality, more
crosstalk, the reporter's conventions that year).
**18 October: the near target is met for the three default engines.** Parakeet,
Whisper and Qwen3 now cover all four terms, 258 arguments: OT2017 (61), OT2010
(77), OT2021 (62), OT2025 (58). The queue ran from 09:59 on 17 Oct to 19:12 on
18 Oct with no restarts and no failed recordings. Whisper's 2010 is the September
run, not redone. Benchmark and verbatim rules, after the October fixes
(`findings/harmonise/`):

| Engine | OT2010 | OT2017 | OT2021 | OT2025 |
|---|---|---|---|---|
| Qwen3, benchmark | 5.79% | 4.44% | 3.95% | 4.14% |
| Whisper, benchmark | 6.32% | 5.71% | 5.51% | 5.82% |
| Parakeet, benchmark | 7.84% | 6.94% | 5.85% | 6.31% |
| Qwen3, verbatim | 17.01% | 15.55% | 15.21% | 15.47% |
| Whisper, verbatim | 15.76% | 14.53% | 14.72% | 15.07% |
| Parakeet, verbatim | 18.68% | 18.18% | 17.20% | 17.38% |

The order is the same in every term: Qwen3 first on the benchmark rule, Whisper
first verbatim, Parakeet last on both. 2010 is the hardest term for all three.
(23 October: those Parakeet rows are from before its full-stop fix. Fixed: 6.54%,
5.77%, 4.95%, 5.36% benchmark and 17.55%, 17.18%, 16.43%, 16.56% verbatim, so it is
now second on the benchmark rule in OT2021 and OT2025. `midterm/numbers-pack.md` R3.)
Canary, Voxtral, Granite and Granite Plus stay on hold in the queue file
(backfill only if a result calls for it). Both analyses re-run on all four terms
the same day: the argument-by-argument flip holds in every term (`findings/flip/`;
since 2020 Qwen3 wins every argument on the benchmark rule, Whisper about 72% of
them verbatim), and so does the error model (`findings/error-model/three-engines-by-term/`;
conditions 21-39 times the engine in every term; 60-78 times since Parakeet's full-stop fix). The seven-engine parts (the
crowd, the vote) stay OT2017 only.

**27 October: ten terms done for the three default engines.** The queue (25-27 Oct,
no failures) added OT2013 (70), OT2015 (69), OT2019 (58), OT2020 (57), OT2022 (57) and
OT2023 (60), then ran Parakeet again with the per-frame cap on its 67 piled-up
recordings (`run-*-parakeet-capped`; 18-1323 10.59% → 5.81%, 13-1339 8.25% → 7.24%,
the rest within 0.2 points). Average per argument, after harmonising, Parakeet with
the capped re-runs swapped in:

| Engine | OT2013 | OT2015 | OT2019 | OT2020 | OT2022 | OT2023 |
|---|---|---|---|---|---|---|
| Qwen3, benchmark | 6.98% | 5.58% | 4.19% | 4.08% | 4.18% | 4.27% |
| Whisper, benchmark | 7.21% | 7.20% | 5.65% | 5.73% | 5.85% | 5.90% |
| Parakeet, benchmark | 7.69% | 6.81% | 5.30% | 4.58% | 5.06% | 5.22% |
| Qwen3, verbatim | 15.81% | 14.34% | 15.03% | 13.91% | 15.44% | 15.54% |
| Whisper, verbatim | 14.23% | 14.25% | 14.76% | 15.33% | 15.25% | 15.31% |
| Parakeet, verbatim | 16.35% | 15.41% | 16.23% | 16.08% | 16.45% | 16.48% |

Qwen3 is first on the benchmark rule in every term and Whisper first verbatim in every
term but one: OT2020, argued by telephone, where the justices took turns and hardly
anyone talked over anyone, Qwen3 is first on both. That fits the crosstalk finding.
Not yet re-run on the new terms: the flip, the error model and the failure searches
(`lineup.PARTS` still lists the original four terms; adding six would about double the
cases, and the cost of judging them).

The parser used to stop 20-1530's record (West Virginia v. EPA) at a mid-argument
recess on page 64 of 151, so it held 10,001 of 22,307 words and every engine
scored about 120% on it. Fixed 17 Oct; it was the only one of 1,037 transcripts
affected. Parakeet's OT2021 benchmark average went 8.18% → 6.26%, Whisper's
7.89% → 5.94%. Old files kept in `D:/scotus-corpus/superseded/`.
Also fixed 17 Oct, before any 2025 run started: eight PDFs whose margin numbers sit
in the same piece of text as the words used to parse to an empty record. Three are
OT2025 (24-699, 24-781, 24-993); the other five are OT2019-2020, outside the study.
No record that already parsed changed.
Fixed 20 Oct: in most OT2013 and OT2014 PDFs (and three OT2015 ones) the margin
number sits 3.4 points above its words, so only the first line of each turn was read
(12-872: 1,790 words of about 9,200). `extract.py` now joins a bare number to the words
just below it; every OT2010-12 and OT2017-25 record parses identically. The OT2013
Parakeet and Whisper records were rebuilt and re-scored 21 Oct (standard-rule medians
8.8% and 7.1%); old files in `D:/scotus-corpus/superseded/2026-10-20_OT2013-records-line-numbers/`.
Still open: 12-9012 (Robers) scores about 24% for every engine against a 9,434-word
record while each engine writes about 11,000, so that record looks short for another reason.

- Proposed terms: 2010, 2017 (done), 2021 and 2025 - 258 arguments, spread
  across the span, with two terms on each side of the 2020 change. Arguments
  were about an hour each through 2019 and run 80 to 93 minutes since, so the
  recent terms cost about half again as much per argument. OT2020 (argued by
  telephone) is left out on purpose; it is its own condition, worth a later look.
- New audio to transcribe: 76 hours (2010), 87 (2021), 86 (2025).
- Machine time, from the speed column above, one model at a time:

  | models | hours |
  |---|---|
  | all seven | about 300 |
  | six, without Granite Plus | about 145 |
  | five, without either Granite | about 110 |

  Granite Plus alone is half the total: it runs at 1.6x real time, and its
  verbatim figure measures IBM's choice to drop punctuation anyway. Qwen3 and
  Canary were timed while the card was paging, so their share is probably an
  overestimate. A 12-hour night does about a twelfth of the six-model job.
- One run per model, all three new terms at once, under a fixed name so each
  night carries on where the last stopped:
  `python -m scotus_asr.cli run --config config/qwen3.yaml --term 2010 --term 2021 --term 2025 --run-id run-scotus250-qwen3`
  Whisper skips 2010 - its 2010 transcripts in `run-20260918-035220` passed the
  sanity check and used today's settings, so redoing them would only cost hours
  and electricity: `--config config/corpus.yaml --term 2021 --term 2025`. (The
  hour estimates above already leave it out.) Without `--run-id`, a command
  continues the most recent run, which is the wrong one when switching models.
- Pausing: start each run in its own PowerShell window, not inside a Claude
  session, so it survives the session closing. To pause without losing anything,
  from any other window: `python -m scotus_asr.cli stop --config <same config>
  --run-id <same name>` - it finishes the argument it is on, then ends (added
  16 October 2026; `pipeline/README.md`, "Stopping and starting again"). Ctrl+C
  stops at once but restarts the argument in progress: about 5 minutes lost for
  Whisper, 20 for Qwen3, 55 for Granite Plus on a recent 85-minute argument. To
  resume either way, run the same command. If a script runs several models in a
  row, end it on exit code 130 so a stop does not start the next model.
- Before the first night: item 3 above (the memory protection matters most when
  nobody is watching), `ollama stop`, and Windows sleep turned off while plugged
  in. Afterwards: `sanity_check_run.py` on each run, then a model set like
  `config/model-sets/scotus-seven.yaml` pointing at the new runs.

## Things deliberately not done, so they are not rediscovered as ideas

**Dropped in October 2026:** fine-tuning a model on court audio (LoRA), and
checking names against each case's briefs. Fine-tuning was dropped because
training on some Supreme Court arguments and testing on others means the same
justices, room and microphones, so it would overstate what fine-tuning does in
the real world. **Back in on 16 October** as an honest best-case test (H6 in
`heilmeier-notes.md`): if fine-tuning cannot fix crosstalk even with the same
justices, room and microphones, it will not fix it elsewhere. Gains are reported
only as a ceiling. Also not pursued: a commercial API
comparison (Gemini and the rest), and streaming models.

**Canary-Qwen-2.5B was researched and cannot run on this laptop.** No
transformers path, NeMo will not install on Python 3.14, and NVIDIA support
Windows only through WSL2. Written up in `model-usage-notes.md`.

**The two Granite models keep a residual loop rate** of 0.065% and 0.057% of
their words. Splitting the audio and re-decoding at higher temperatures were both
tried; combining them might recover some of it, for several hours of machine time.

**Seam duplication is corrected at scoring time, not in the engines.** The
transcriptions on disk are what the models produced, which is the evidence.
Every tool that reads them back must load them through
`stages._load_asr_result`, which applies the correction. Four tools did not until
October 2026, and their tables were regenerated.

## Before running anything again

To bring the website's numbers up to date after any change: `python tools/rebuild.py` (above).

```powershell
# which laptop is this, and is the card free?
nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv
# a loaded Ollama model sits on ~21 of the 24 GB
ollama stop
```

Then, for a model whose settings have not been checked lately:

```
python tools/check_granite_plus_conformance.py     # engine against IBM's live card
python tools/chunk_sweep.py --engine <name>        # before trusting any chunk length
python tools/sanity_check_run.py --run <run dir>   # after any run, before believing it
```

`sanity_check_run.py` is the one that earns its keep. It asks whether the output
is a coherent transcript of the recording at all, which is a cruder question than
word error rate and has to be settled first - both of the faults fixed in
September were found with it rather than by scoring.
