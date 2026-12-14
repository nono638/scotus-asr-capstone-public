# Where this was left off: the archive

Entries and sections that used to be in `WHERE-I-LEFT-OFF.md`. They were moved here on
7 December 2026, when that file had grown to 2,310 lines. Nothing was rewritten, apart
from three lines that named a private file or folder and now describe it instead. Later
moves go at the top, under a heading that says when they were moved.

Each part was written as the state of things on its own date. Figures, file names and
plans in it may have been replaced since. The current ones are in `WHERE-I-LEFT-OFF.md`,
in `findings/` and on the website.

## Moved on 13 December 2026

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


**9 December 2026, overnight: audio-condition labels, pilot run (`findings/audio-conditions/`).**

- Noah asked (via another Claude agent) for time-aligned labels of what the audio is like in all four
  data sets, from the audio alone (no transcripts, engine output or error rates), so a later analysis
  can relate them to where engines insert, skip, substitute or loop. Plan approved by Noah that night
  ("just do it"); full run, push, publish and paid API still wait for him.
- Seven tool families, each in its own environment on `D:/audio-labels-env/` (never the project
  `.venv`): Silero speech and pauses; pyannote speakers and overlap (gated model; Noah's account
  already had access); Brouhaha SNR and echo; DNSMOS and SQUIM quality; PANNs sound events; pitch,
  loudness, clipping, bandwidth and syllable rate; VoxLingua107 language. Scripts in
  `tools/audio_conditions/`; four sub-agents wrote and ran the families.
- Pilot: 16 excerpts (146 min), 10,840 spans. Counts per label per data set, thresholds, trust,
  speed and the full-run plan are in the folder's README. Nothing feeds the site or any count.
- Surprises: Silero hears speech in only 90 of 600 s of Earnings-22 call 4468307 while two other
  tools hear it nearly throughout (worth knowing for the repo's own Silero-based pause rules); no hold
  music in the calls; SQUIM separates the data sets, DNSMOS hardly does; Brouhaha's own speech
  detector over-calls speech; "reverberant" on tape is probably the narrow band.
- **Waiting on Noah:** listen to the 89 clips at
  `D:/scotus-corpus/experiments/audio-conditions/pilot/listen.html` (call 4468307 first); then decide
  on the full run (about 42 card-hours and 11 processor-hours for ~630 h of audio, slower while the
  Qwen judge holds the card). Committed locally, not pushed.

**Newest first (8 December 2026, near midnight): the literature comparison brought up to date.**

- Noah asked for a thorough answer on ASR hallucinations (when they occur, what papers find, what our
  data shows). Claude wrote it as `final-paper/hallucination-research-brief.md` (git-ignored, Noah
  asked), from three sub-agents: the repo's literature notes, our findings, and a web check of the
  papers.
- Then, at Noah's request, `findings/literature-vs-ours/` was run again on today's data (one sub-agent
  re-ran `tools/literature_vs_ours/`, a second worked every number out independently; they agree).
  `write_claims.py` again reproduces the whole `claims.csv` (the 13 Nov hand corrections folded in).
  New `litcheck4.py` rescores the Earnings-22 two-reference calls on the current runs. A bug fixed in
  `litcheck.py` (an engine with no cases on a data set lost that data set's hours). One verdict
  changed: Koenecke's pause link "we see it" to "we see it weaker": per hour of non-speech time the
  pooled gap is within chance; Parakeet and Qwen3 keep it, Whisper and Nemotron do not. Site rebuilt
  and published.
- Not done: `findings/earnings22/subset10-two-references.csv` still holds the 1 Nov runs.
- 9 Dec, Noah: "Update the read me files." Two sub-agents brought 13 READMEs up to date from the
  committed CSVs (`findings/failures/` and its invented, skips, breakdown, edits and meaning
  folders; `invented-words/` and its speaker-labels note; `audit/` README and best-practice.md;
  `integrity/`, `smoothing/`, `nemotron/`), keeping the old tables under dated headings. Conclusions
  that changed: invented words pass one an hour for Nemotron on three data sets; Whisper now leads
  skips on CORAAL; Canary and Granite no longer lose more at joins; Parakeet, not Whisper, rewrites
  the bare verb and negations most; the audit's "Whisper and Parakeet skip cards are safest" was
  wrong (our settings caused some). Still stale: `engine-architectures.md` (~464-480) and the paper
  drafts' AAE 23.8 / 11.9 (now 24.4 / 12.0); the invented, skips and meaning shortlists need picking
  again (most October picks are gone, none are Nemotron's); `findings/audit/join-errors.csv`,
  `probe.csv`, `thin-pieces.csv` and `seam-repeats.csv` predate the current runs. The two oldest
  entries here moved to the archive (the file had passed 1,200 lines).

## Moved on 11 December 2026

**8 December 2026, late: Nemotron repaired and run again; a blind spot in the skip audit.**

- Noah: "Fix and re run, choice one." Done as written up in `findings/integrity/README.md` ("The splice
  gap fixed"): 49 stretches on RunPod Secure (~$0.91, $16.52 left, no pod), 78 spliced, 24 held back.
  Benchmark rule, Supreme Court Nemotron 5.14% to 4.87% (EdAcc 12.79 to 12.73, CORAAL 12.18 to 12.16,
  Earnings-22 10.77 to 10.48, now the best engine there). Commit 882670c.
- **The rebuild found a blind spot** (same README, "A blind spot found by the rebuild"): `piece_map.py`
  and `audit_skips.py` did not recognise a spliced copy of a fallback run, so since 16 Nov the Supreme
  Court and CORAAL Nemotron runs had no run joins and no piece-length check. Fixed and tested
  (`test_piece_map.py`); `rebuild.py` now tracks `piece_map.py`. Noah decided ("Yes", on Claude's
  advice) to hold back the Supreme Court's Nemotron deletion rates too: 87 of 107 show a sign of our
  handling, 73 of them depending on piece length (`DELETIONS_HELD`; site-decisions.md, 8 Dec).
- The public build stopped on Cloudflare's 25 MiB a file: the data page's "experiments" bundle had grown
  to 28.7 MB. Split into two more bundles (`build_data.py`; site-decisions.md, 8 Dec). Rebuilt, all
  checks passed; published 8 Dec after the decision above.
- For the paper (Noah's `[CHECK]` marks): Table 2 Nemotron 4.87 / 12.73 / 12.16 / 10.48; reversals
  Parakeet 125, Qwen3 91, Nemotron 87, Whisper 81 (1.37 to 1.54 times, Holm p 0.006 to 0.032;
  `small_sample_stats.py` re-run); restarts kept by Nemotron 51.0%. The AAE shares in
  `findings/smoothing/README.md` (23.8%, 11.9%) are from an older run; the file now gives 24.4% and
  12.0% (all nine features pooled), unchanged by the repair.
- Noah: "Yes send those to sonnet." The 129 cases Sonnet had not judged (new after the repair) went as
  one batch (msgbatch_01U1w2sMvgWP8G7xdA6LaTSN, estimated $0.37): 129 answers, 0 invalid. Rebuilt from
  spots; check-page failed once on the CORAAL "clip stops at its end" timing check and passed when run
  again (nothing in the player changed). Published with the decision above (about 22:20).

**Newest first (8 December 2026, night): "not synched" investigated; a gap in the Nemotron splice.**

- Noah: investigate whether the syncing is bugged more broadly, "a deep investigation with sub agents".
  Three subagents, CPU only; write-up in `findings/integrity/README.md` (8 Dec section); scripts and
  data in `D:/scotus-corpus/experiments/desync-2026-12-08/`.
- **No bug in the sentence matching** (recomputed, identical on 1.4 million rows). Noah's 30, 35 and 93
  sit in **holes in the engine's transcript** (Nemotron 280 s pieces that stopped or looped; one Whisper
  window decoded short), and jiwer pairs the few stray engine words nearby with the sentence, so the
  context looks unrelated. 87 is overlapping talk where all four engines agree against the record.
- **How much:** a text-plus-time flag catches exactly his three and none of the other 196 checked;
  13 of the 3,008 judged sentences, 0.12% of error pairs. Rated far more serious; without them Sonnet's
  serious share is 1.9% instead of 2.0%.
- **Found on the way (verified):** `broken_stretches.py window_errors()` books a multi-minute drop on
  one minute, so the 16 Nov splice redid only that minute (21-439: no Nemotron word 2336-3005 s). 53
  Supreme Court regions, 12,480 words. Earnings-22 and EdAcc Nemotron were never spliced. Four
  Earnings-22 calls have Korean interpretation the record leaves out.
- **Noah chose to fix and re-run** (entry above). The paper (4.2, limits) should still say the 13 are
  engine holes shown with misleading context.

**Newest first (8 December 2026, evening): Noah's 100 rated, plan 1 run.**

- Noah: "I rated or passed on all 100. A handful, I couldn't rate." Laptop sheet 96 of 100; the
  phone page held 8 answers (28 to 35, 7 Dec), all re-rated later on the laptop, 5 of the 6 rated
  both times at a different level. Noah chose: laptop counts, phone kept apart (`noah-100-phone.csv`);
  the four with no level (30, 35, 87, 93) left out. Both written into plan 1 and committed before
  counting. `noah-100.csv` committed.
- **Result** (`tools/severity_checks.py noah`; plan 1 in `hypothesis-tests.md`; `findings/severity/`):
  within one level of Sonnet 79%, kappa 0.50; of Qwen 80%, 0.56; the judges with each other 0.81,
  Sonnet with itself 0.96. Noah rates higher (+0.74; serious 24 against Sonnet's 7). Predictions 1 and
  2 fail (2 narrowly, for Sonnet only); 3 holds only as worded. In the paper: 4.7, and 4.2's 2.0%
  serious is the judges' standard, not a court reporter's.
- **Done 8 Dec night (entry above):** Noah's notes on all four: "looks like a bug, not synched".
  The page has no audio, so the two texts must not line up: our comparison's bug. 4 of 100 held-out
  sentences suggests the judged sample has some too. Look at the four (by case id, not his levels),
  find the cause, and estimate how many of the 3,008 are affected.
- Not updated: the website's severity page does not mention the human check (Claude's to suggest).

**Newest first (8 December 2026, afternoon): the paper's groundwork, and the Qwen judge running again.**

- **Qwen judge resumed** at Noah's word ("If we can do any productive qwen work now, let's do it"):
  `tools/run_qwen_judge.ps1 -Subset qwen-targets-v2`, its own window, on the 330 W brick (card at 109 W,
  about 19 s an answer). That list (27 Nov: every case Sonnet called changed or opposite, and a random
  10% of the rest) had been paused on 27 Nov at 134 of 3,702; 3,568 left, about 19 hours. The judge code's
  changes since (4 Dec) touch only whole-sentence cases and error-free controls, so the answers match the
  44,049 already saved. Log `D:/scotus-corpus/experiments/judge/qwen-full-v1.log`. Still open: new Qwen
  answers are not a `rebuild.py` input.
- **Done for the paper, no GPU, no API** (Noah: "do the items you said that you can do now"):
  - `tools/small_sample_stats.py`: the script of Noah's 6 Dec research note, logic unchanged; same output
    (0 of 24 engine pairs separate on serious share; Parakeet's reversals 1.37 to 1.56 times each other
    engine's, Holm p 0.004 to 0.032). `findings/severity/small-sample-stats.txt`, `small-sample-serious.csv`.
  - `whose_error.py tally`: the listening answers laid out as the FJC's 1983 study, with its conservative
    count (`findings/whose-error/README.md`, `tally.csv`). Still 77 of 195 answered. Record alone: wrong in
    34 of 60 disagreements, right in 7. The 20 cards taken off the site: record right in 4 of 9 heard.
  - `findings/flip/README.md`: the figure note said 234/24; it is 199/58 and one tie. Also marked dated:
    its scores are from 6-7 Nov, before the 22 Nov two-pass scoring.
  - `tools/paper_figures.py`: figures 1 to 5 in `final-paper/figures/`. Figure 3 uses the Jeffreys
    intervals, not the resampling ranges of the site's chart (too narrow at 0 serious; Claude's choice).
  - `tools/make_paper_pdf.py`: `final-paper/paper.md` to PDF, reporting pages and warning on stale
    numbers; tested on the midterm draft (13 pages, its six stale numbers caught). No `paper.md` yet.
  - `final-paper/outline.md` updated to match.

**Newest first (8 December 2026): a severity page on the site, and the preview published.**

- Noah asked for a refresher on the whole project (given in chat), then, looking at the interactive error
  profile: make "188 judged" explicit (it is sentences, not recordings: each row now says how many recordings
  they come from), give each data set a short line and a note on hover, and put it on the public site.
- **The record-doubt chart was a side question with one engine's text**; its description now says so. Noah's
  better design (record plus all four engines: fair, tidied or wrong; about $20 to $30 of Sonnet) was declined
  for now ("Not now"): future work in the paper (`final-paper/outline.md`, 4.4).
- New: `site/severity.html` ("How serious the errors are", Findings menu), from `tools/severity_page.py` and
  `tools/site_page/severity.html`, sharing `build_error_profile.profile_data()` with the standalone page. The
  home page's first sentence says "at least once an hour" with a link to it (Claude's wording; why in
  `site-decisions.md`, 8 Dec). Built with `rebuild.py --from site` (the full rebuild would re-run spots and card
  scores, still put off). Fact-checked by a separate agent (ten corrections made, among them: the 6 an hour is
  the home page's rule, not all of levels 3 and 4; the shares are weighted; CORAAL runs to 2019; the Qwen judge
  does separate a few engine pairs). Published 8 Dec about 10:55 (`rebuild.py --from check-public --deploy`),
  checked live. Left open: `site_stats` lets "once an hour" stand for 0.7 to 1.4, so after "at least" a
  value under 1.0 would pass the check yet be false (it is 1.10 now).

**Newest first (7 December 2026, late): the final paper's outline.**

- `final-paper/outline.md`, for Noah to mark up: what the syllabus asks (15 to 20 pages,
  12-point, PDF accepted, repository link; presentation 10 to 15 minutes), a five-step
  argument, a page budget, each section with its numbers and sources, numbers that must not
  appear, a schedule to Sunday 13 Dec, a presentation sketch and six questions for Noah.
- Recomputed tonight: the pooled error rates and the Supreme Court reversal counts (Parakeet
  126, Qwen3 92, Nemotron 87, Whisper 81; the midterm's 124/93/89/81 is out of date).
- Noah checked an apparent bug in Earnings-22's side-by-side texts the same evening: Claude
  measured every place the site shows them and found them lined up as well as the other data
  sets'. The one difference: speech the record leaves out (a question asked in Korean, then
  in English, call 4481967). Nothing changed; Noah asked to be shown the spot if he sees it
  again.

**Newest first (7 December 2026, evening): Qwen scored, plan 2 done, an interactive error profile.**

- **Qwen's 3,108 answers are in** (`findings/judge/answers-qwen3.8-27b-sentences-v1.csv`,
  committed). `severity.py score` and `summary` were run again; Sonnet's figures did not move
  (checked). Qwen and Sonnet: same level 74%, within one 98% on the check half; Qwen calls more
  serious (2.9% against 1.7%). The severity notebook was re-run and its two "Qwen is still
  reading" sentences corrected.
- **Plan 2: the Qwen judge does not go easier on the Qwen3 engine** (+0.04 of a level, range
  -0.004 to +0.09; `severity.py own-family`, `findings/severity/judge-own-family.csv`, result
  written under the plan in `hypothesis-tests.md`).
- **The judges' doubt about the record is now counted** (`judged-profile.csv`, `share_doubt_*`;
  a description, no test). Weighted over all error sentences, "the record looks wrong": Sonnet
  2.7%, Qwen 4.2%; Earnings-22 16% and 20%, the Supreme Court under 1%.
- **Noah asked for interactive visuals of the error profiles, filterable by engine and data
  set.** `tools/build_error_profile.py` writes `findings/severity/error-profile.html` (three
  charts: the levels, serious errors with ranges, the judge's doubt about the record; a table of
  every number). Also a private claude.ai page: https://claude.ai/artifact/XoeS4Fx2DgdTGXxbGZYFfD
  (republish after rebuilding). Not on the website: that is Noah's call, and the site has its own
  chart parts (`web/widget/`) it would be rebuilt with.
- **Noah also asked what qualitative work is left,** given the research notes of 6 Dec. The answer
  given (7 Dec): plan 1 once he has rated; the small-sample statistics script moved into `tools/`
  and run; an FJC-style tally of the `whose-error` listening, with the conservative version; a
  rough name and number error rate without new packages; checking arXiv 2611.37415 before calling
  the judge-plus-fact-checker idea new. Not recommended now: paid re-rating, outside raters
  (ethics approval), the judges on HATS-en.

**Newest first (7 December 2026, evening): the 100 sentences can be rated on a phone.**

- **Why.** Noah asked to rate away from his computer. The page is a private claude.ai page
  (https://claude.ai/artifact/3uxWoNkkxeWWBmDhuA7BJr), not part of the website: deploying
  the site would also have published the preview he has not approved, and a claude.ai page
  needs no new hosting. Only its owner can open it, and its database rule lets only the
  owner read or write.
- **What is on it.** Each sentence's number, data set and two texts, the judge's guide to
  the levels and its CORAAL note, as on the laptop page. Of the laptop's answers it carries
  only a flag saying a sentence already has a level (27 had one when it was built), so the
  page skips those. No rating, judge's answer or engine name went online.
- **When he says he is finished:** read the page's answers (`db_list` on collection
  `ratings` of artifact `17972a39-e60e-4957-ac47-8b48196ad273`, or his "Copy my answers"
  text), save them as a JSON list, and run `python asr-capstone/tools/rate_100_online.py
  merge <file>`. A level given online replaces the laptop's for that sentence (the page
  tells him so). Then Plan 1. The flags are fixed when the page is built, so rating more on
  the laptop after that is fine but the page will not know; one place at a time is simpler.

**Newest first (7 December 2026, afternoon): the repository got a map, and this file was split.**

- **Why.** Noah asked for an audit of how the project is organised, for himself, for Claude
  and for a professor seeing it for the first time, and for files that keep the structure in
  place as the work goes on.
- **What was found.** No README at the top of the repository or in this folder; this file at
  2,310 lines with an October "state in one paragraph"; about 150 tools with no index; 33 of
  the 57 folders in `findings/` not named in its README.
- **What was done. No code, data or results file was moved or renamed.** New: `README.md` at
  the repository root (the front door), `README.md` here (the map and the rules for where new
  things go), `tools/README.md`, `notebooks/README.md`, an index at the top of
  `findings/README.md`, and `pipeline/tests/test_repo_map.py`, which fails when a tool, a
  results folder, a notebook or a document is missing from its index, or when this file
  passes 1,200 lines. The November entries and October sections went to
  `WHERE-I-LEFT-OFF-archive.md` unchanged, apart from three lines that named a private file
  or folder (the public-copy tool refuses those in a newly added line). `CLAUDE.md` has the
  rules.
- **Left for Noah to decide:** a pass over "Open work" below, which is 580 lines and holds
  items that are finished; a folder for the final paper; whether to fold `reports/` into
  `research_notes/`, and whether to delete `MOVING-OFF-DROPBOX.md` at the repository root,
  which only points elsewhere.

**Newest first (7 December 2026, just after midnight): three more checks on the severity work, and the plan for Noah's 100.**

- **Why.** Noah pasted in research notes (`research_notes/Capstone research/`) and asked what
  to do next about the qualitative impact of errors, and what could be done before he rates his
  100 sentences. Five plans went into `hypothesis-tests.md` ("Five more checks on the severity
  work") before anything was counted; their details are Claude's. Three ran on the processor
  (`tools/severity_checks.py`; results in `findings/severity/README.md`, "Three more checks",
  and in the notebook).
- **A sentence's own error rate says little about how serious its error is** (0.58 at picking
  serious sentences out, where 0.5 is a coin toss). The plain count of wrong words does better
  (0.79). Character error rate is no better than word error rate on our data.
- **A weighted error rate:** about a fifth of the word error rate is left under the caption
  standard's weights (21%, 19 to 23): 18% on the Supreme Court, 26% on Earnings-22. A third
  under LASER's weights; a twentieth if only serious sentences count.
- **HATS-en, people's choices:** the paper's figures reproduced exactly. Our embedding distance
  (83.2%) and MiniCheck (83.4%) beat word error rate (75.5%) and not character error rate
  (86.3%). Most of word error rate's deficit is ties; where it chooses, it agrees with people
  88.8% of the time.
- **Waiting:** Noah's 100 ratings (plan 1; the sheet has three optional columns since 6 Dec; since 7 Dec he rates them in a page on this laptop, `python asr-capstone/tools/rate_100.py`, http://127.0.0.1:8795/, which saves into the same file) and
  the Qwen judge (plan 2: does it go easier on the Qwen3 engine?). Not started: Sonnet and Qwen
  as judges on HATS-en (Sonnet costs a few dollars and needs Noah's go-ahead), and a name and
  number error rate (needs new packages).
- **Corrected:** the notebook, the README and these notes no longer say Qwen3 leads on serious
  errors. That was the model's ordering; the judged sentences do not rank the engines.
- **The Qwen run slowed again at about 00:30 on 7 Dec** (about 6 tokens a second, the card held
  at 35 W, the battery at 38% while plugged in): the charger again, by every sign. 1,518 of
  3,108 answered. At this speed (about 122 s an answer) the rest takes about 54 hours; at full speed (about 44 s) about 19.

**Newest first (6 December 2026, evening): Parakeet writes "Trevor Burrus", a speaker's name
nobody said (`findings/invented-words/parakeet-speaker-labels/README.md`).**

- Noah asked whether two Parakeet insertion cards are the engine's doing or ours (a seam?).
  **They are the model's.** Not at a seam, already in the first run before any re-reading, and
  reproduced word for word with transformers' own class and with an independent implementation
  (`onnx-asr`). Which moments get the words depends on where a piece of audio starts; how often
  does not much (one recording: 18, 16 with the seams moved, 8 at 120 s, 13 at 60 s).
- **"Trevor Burrus" 724 times in 202 of the 258 Supreme Court recordings** (2.3 an hour; the
  same in OT2016 and OT2018), none on the other three data sets. Probably a speaker label from
  the training data; not proved. `LABEL` in `tools/find_invented_words.py` misses it.
- **Other people's transcripts have the same stray names (6 Dec, late evening).** A web search
  for the exact forms found "Trevor Burrus, Jr." and "Aaron (Ross) Powell" in automatic
  transcripts of at least ten unrelated podcasts (two MIT energy episodes, Freakonomics on
  Audioscrape, several Buzzsprout shows), at the ends and starts of turns as in ours. None names
  its engine, and no report of the defect was found. The two men hosted the Cato podcast *Free
  Thoughts*; that it is in Parakeet's training audio is a guess. Among our engines only Parakeet
  writes the names (Whisper, Qwen3, Nemotron: 0). So: not our code, a defect learned in training,
  met by others and apparently not written up.
- **Noah's decision (7 Dec): a note, not a card.** No insertion card shows the name any more
  (`STRAY_NAMES` in `tools/build_site.py`; the old card's page stays, unlinked, as retired cards
  do), and the engines page has a short section, "A flaw we found only on court audio", with
  the counts from `names-by-engine.csv` and the caution that a model can carry a flaw nobody
  has found. In the preview only, not published. Noah has not yet read the note's wording
  (`site-decisions.md`, "What to show", 7 Dec).
- **The counts are unchanged.** Still open, for Noah: fix the label rule and recount; a finding
  for the paper; a draft report to NVIDIA.
- Also fixed in the preview: an insertion card now rings its own words (it ringed the largest
  difference in the clip, which on this card was outside the short clip).
- The Qwen run was paused for the test and again for sleep, and is running again since 18:57
  (1,182 answered): see "Running again" below.

## Moved on 10 December 2026

**Newest first (4-5 December 2026): how serious are the errors? Two measures beside word error rate (`findings/severity/`).**

- Noah's idea (4 Dec): quantify how substantial the errors are, with embeddings (a sentence or a
  paragraph at a time) and negations: a simple measure and a fuller one, in their own notebook,
  for the site to draw on later. Plan first (`hypothesis-tests.md`, "How serious are the
  errors?"), then `tools/severity.py`, `notebooks/error-severity.ipynb`, and the write-up
  `findings/severity/README.md`. Estimates, not tests.
- **What it found.** About 9 in 10 sentences with an error are level 0 or 1 on the judges' 0-4
  scale; about **2 in 100 are serious** (2.0%, 1.4 to 2.6). That is still about **6 serious
  errors per hour of audio** by the site's own rule (4.2 to 8.1; Supreme Court 2.9), against the
  **1.1 an hour** the site states from the searched-for cases: **the searches find about a
  fifth.** **The engines cannot be ranked by serious errors (corrected 7 Dec):** the model puts
  Qwen3 lowest everywhere, but each engine has only 5 to 17 sentences rated serious in a data
  set, and by those alone Qwen3 has the highest serious share on EdAcc. Qwen3 does have the
  fewest changed sentences (Measure 1, no judge) on all four. On the Supreme Court and
  Earnings-22 Whisper's errors change a sentence less often than its word error rate suggests.
- **Measure 1** (changed sentences: left out, or past the embedding line, or a contradiction)
  needs no judge and runs on anything, but about half of what it counts is not a change of
  meaning by Sonnet's reading. **Measure 2** (a small model placing each error sentence on the
  0-4 scale) is within one level of Sonnet 96% of the time on sentences it never saw; it is a
  profile, not a verdict on one sentence.
- **Whisper is now in the sentence-level meaning measure** (`findings/semantic/`, sub agent,
  b5b6d3b): the 4 Dec refresh added it and rebuilt the summary from the current line-up. On the
  Supreme Court Whisper ties Qwen3 on sentence distance, so "Qwen3 moves meaning least on every
  data set" is no longer true.
- **Running again since 6 Dec 18:57**, from 1,182 of 3,108 (all valid). Paused four times that
  day: 14:08 to 15:10 at 1,148, 15:55 to 16:54 at 1,163 and 18:17 to 18:57 at 1,182 so Noah
  could sleep the laptop, and 17:55 to 18:15 for a Parakeet test on the card. Qwen 3.8 on the same 3,108 sentences (`tools/run_qwen_judge.ps1 -Sample
  sentences-v1`, its own window, started 5 Dec 00:36; log
  `D:/scotus-corpus/experiments/judge/qwen-sentences-v1.log`; about 75 s a sentence on USB-C
  power, so two to three days; faster on the 330 W brick). It saves each answer; running the script
  again carries on. **Restarted 6 Dec 10:13** after a Windows update rebooted the laptop at 02:00
  with 864 of 3,108 answered (all valid). It ran at about 25 tokens a second (55 s a sentence)
  until about 09:00 on 5 Dec, then at 6.5 (185 s) for the 17 hours before the reboot; cause not
  confirmed, the charger is the first thing to check. Back at about 25 after the restart (284 more
  in 233 minutes). **Slow again (6.5) since the 15:10 restart on 6 Dec**, with the card held near
  33 W and the battery charging at only 4 to 8 W, which again points at the charger: about 27
  hours for what is left on the 330 W brick, about four days as it is. **Fast again (about 26)
  since about 20:57 on 6 Dec**, at 1,225 of 3,108; nothing was changed in the run, so the charger
  is again the likely cause (not confirmed). **Slow again (about 6) since about 00:30 on 7 Dec**, at 1,518 of 3,108, the card at 35 W and the battery at 38% while plugged in. About 54 hours for the rest as it is, about 19 at full speed. **Paused at 08:20 on 7 Dec** at Noah's word ("please pause the qwen work. I'm going to sleep the laptop."): window closed, model unloaded, 1,685 of 3,108 answered, the file whole. It stayed slow to the end (about 3 minutes an answer, the card at 35 W). 1,423 left: about 17 hours at full speed, about 65 as it was. **Started again at 09:17 on 7 Dec** after Noah plugged in the 330 W brick (`.\asr-capstone\tools\run_qwen_judge.ps1 -Sample sentences-v1`, window PID 36160). The first seven answers came at about 63 tokens a second with the card at 109 W, about 20 seconds an answer. That is well above the 25 the notes called normal, so the earlier "full speed" was probably held back by the charger too (a guess from one check). About 8 hours for the rest at this speed. **When it finishes:** `python tools/severity.py score`, then `summary`, re-run
  the notebook with `nbconvert --execute`, update the README's "Limits" and the check, commit
  `findings/judge/answers-qwen3.8-27b-sentences-v1.csv`.
- **Level by level (5 Dec, later):** `python tools/severity.py levels` describes the judged sample
  at each of Sonnet's levels (`findings/severity/levels*.csv`, a notebook section, the README).
  Level 0 and 1 sentences hold 81% of the wrong words; level 4 is almost only negations (24
  sampled); embedding distance stops separating after level 2; left-out one-word answers are
  rated 0 (68 of 74), which a court's standard would not accept. When Qwen finishes, also re-run
  `levels` only if the write-up should carry Qwen's levels too (it uses Sonnet's).
- **Context experiment, done 5 Dec** (`python tools/severity.py context`, `findings/severity/context-*.csv`,
  $8.45): Sonnet's own wobble is 12.5% of sentences by one step; less or more context moves about a
  sixth more, by one step; the whole transcript makes it a little more lenient (mean level 1.70 to
  1.52), not stricter; the serious share does not clearly change; left-out short answers stay at
  the bottom. So "everything on the record is serious" needs its own question, not more context.
  **Other approaches, looked up and tested on Python 3.14:** `findings/severity/other-approaches.md`
  (the MiniCheck fact-checking model runs with what is installed; nothing was added to `.venv`).
  **MiniCheck scored on the sample (5 Dec):** `python tools/severity.py minicheck`; a better
  embedding distance, not a way to tell levels 2, 3 and 4 apart; log loss 0.775 to 0.731 when added.
  Open: refit and freeze a second model with it (a second look at the confirm part, Noah's call);
  the 7B version through Ollama once Qwen is off the card.
  **MiniCheck's two other small models (5 Dec):** `python tools/severity.py minicheck-models`,
  processor only, 25 minutes. Flan-T5 is best at serious-from-level-2 (0.68; RoBERTa 0.63,
  embedding distance 0.57) but both siblings mark error-free short fragments "not supported", so
  RoBERTa stays the best factor for the model. The first run joined the texts with one separator
  too many; `minicheck-sample-roberta.csv` holds the scores joined the authors' way and is the
  one to use from now on.
  Ideas raised with Noah and not started: the `weight` question on the sentence sample; a
  fact-checking model, a real name tagger and sound-alike distance as extra factors; a second,
  larger judged sample drawn by the model's serious chance, to compare engines.
- **HATS-en downloaded (6 Dec), nothing run on it:** 1,000 sentences, two faulty transcripts
  each, three people's votes on the better one (481 unanimous). Files on
  `D:/scotus-corpus/hats-en/`, not in git: its own repository has no licence, though a copy
  sits in an MIT-licensed one. What it is, the licences and the limits: `datasets/hats-en.md`.
  It checks which of two transcripts a measure prefers, not a 0-4 level, and it is read
  audiobooks. A test on it needs a plan in `hypothesis-tests.md` first.
- **Waiting on Noah:** (1) rate `findings/severity/noah-100.csv` (100 sentences, 0 to 4 from the
  two texts, in the page `python asr-capstone/tools/rate_100.py` opens, about 30 to 40 minutes); (2) whether the site's "about once an hour" needs a new
  sentence, since the all-sentences estimate is several times higher (a `site-decisions.md`
  entry either way); (3) what from this goes on the site and under what names; (4) the AI-use
  statement: Noah proposed the measures and the notebook; Claude proposed the definitions, the
  factors, the sample and the check and wrote the code; Sonnet 5.5 and Qwen 3.8 are the judges.
- **Not done on purpose:** no site rebuild. `tools/build_spots.py` reads the per-sentence files,
  so the next `rebuild.py --from spots` will change spot scores and the screening queue where
  Whisper differs, and the data page's row counts for `findings/semantic/`.
- Sonnet cost about $9.31 (one batch, 3,108 requests, none invalid).


**Newest first (6 December 2026): the site's headline is open again, and one card for every
page. In the preview only; nothing published.** Detail: `site-decisions.md`, the two 6 Dec entries.

- **Headline.** Noah doubts "People slip. Machines smooth."; the results support it weakly (on
  the Supreme Court hypothesis 2 came out the other way). His direction: a headline saying word
  error rate oversimplifies transcription, then bullets of talking points, each a link to its
  page, each page linking to its notebook. **Waiting on Noah:** the wording; a yes on a severity
  page (none exists); what becomes of the two panels under the headline.
- **One card everywhere.** Noah wants every card the same shape, with a one-sentence explanation
  and a fold for more. Built in the preview: the sentence is now on every standard card, and the
  fold names its parts. **Not built:** the 35 smoothing cards, the scored sentence, the basics
  pair, the two front-page panels and the scoring-rule examples still have their own shapes;
  Earnings-22 has no cards. **Waiting on Noah:** what "why it matters" and "why this severity"
  should say (Sonnet's own reason, or sentences Claude writes and checks), and whether to convert
  the others.
- **Notebooks a visitor can read or run:** looked up, not decided, nothing built.
  `notebook-hosting.md`. Claude's suggestion: a read-only copy on the site plus a Binder link.

**Entries before December 2026** (23 November back to early November), the October sections
("A general tool", "The numbers", "Seven sets of ears", "The scoring was inventing
differences", "A local LLM fixing the formatting") and the old table of which file answers
which question are in `WHERE-I-LEFT-OFF-archive.md`. The table's current version is in
`README.md`.

**(3 December 2026): what published research says about the site's design
(`reports/ASR site design research.md`). Nothing on the site was changed.**

- Noah asked whether research suggests improvements to the cards, the clarity of the data and
  how easy the site is to get around. Three web searches of the research and one description of
  the site as built (local `site/` build, desktop 1280 px and phone 390 px; not the public copy,
  and not the whole-recording, rating or account pages) are in
  `research_notes/ASR site design research/`. The report ties each recommendation to a place on
  the pages and says how strong its evidence is.
- **Short answer:** the cards hold up; the numbers around them and the signposting lag. 17
  ranked recommendations. The top five: say what the site is and found in one sentence on the
  first screen (the "627 hours" sentence is three screens down); put a rate beside the example
  cards (the first word error rate on the Supreme Court page is 10 desktop screens down); put
  the count, what it is out of and who judged it in the visible sentence for headline claims;
  show the key to the card's marks before the first card (it is a shut fold after all of them);
  define "within chance" where it is first used.
- **Also built and NOT yet published (3 Dec, evening): two panels under the front page's
  opening sentence**, a person's slip ("grand juries" written "grand injuries") beside an
  algorithm's tidy-up ("It wasn't no albumin" written "there was no infection showing",
  Nemotron, a card Noah has heard and rated 4), with a line under them saying both make
  mistakes. Noah asked for it on seeing the preview and said the site is "still imperfect",
  so nothing is deployed. **Waiting on Noah:** whether the tidy-up example is the right one
  (the stronger candidate on paper, "I ain't have the slightest idea" written "I have a slight
  idea" by three engines, severity 4 of 4, has not been heard: CORAAL PRV_se0_ag1_m_02_1 at
  39:56), the wording of the line under the panels, and what else is imperfect. The clip's
  play button is now below the first screen on a desktop too. `site-decisions.md`, 3 Dec.
- **Also built and NOT yet published (4 Dec): one kind of audio player, "Error type" on every card, "Home" in
  the menu** (Noah's three points on the preview; `site-decisions.md`, 4 Dec). Every clip sits in the same card
  (`Cards.clip`): the front page's first clip, the scored sentence and the basics pair lost their own players.
  A card's top line reads "Error type: negation error" with the definition on hover (`ERROR_TYPES`). The menu's
  first group is "Home". Rebuilt and checked (`rebuild.py --from site`, exit 0); 14 fact-check rows added.
  **Waiting on Noah:** the play buttons in the data table's rows and the whole-recording pages are unchanged;
  the section headings still say "Negation errors"; "Home" shows twice on the two pages of that group.
- **Recommendations 1 to 6 are built, checked and NOT yet published** (Noah, 3 Dec: "Do the
  five changes that were ranked the highest", plus the ones that pull against logged decisions).
  What changed and what it cost in screen position is in `site-decisions.md`, 3 Dec. Every new
  sentence is fact-checked in `findings/audit/claims-2026-12-03.csv`. To look:
  `python tools/preview_site.py`. To publish once Noah has seen the front page's new first
  screen: `python tools/rebuild.py --deploy`. Recommendations 7 to 17 are not done.
- The site check still warns about some 565 sentences no fact-check has seen. They were there
  before today (566 on 1 Dec, mostly card text and the pages reworked on 25 Nov and 1 Dec);
  today's changes add none.
- **Small defects it found, not yet fixed:** duplicate `id="names"` in `basics.html`;
  "The sentence above" in `finding-opposite.html` (against the 20 Nov rule); "The scoring rule"
  is in the menu though the 21 Nov decision kept it off the bar; no `<main>` landmark; focus is
  lost after "Show N more". The full list of 17 is the report's last table.
- **Not settled by research:** nothing tested court audiences, circles as marks, rates per
  hour or "within chance". The report lists seven cheap tests with readers; any invitation is a
  draft for Noah to send.

---

## Moved on 9 December 2026

**Newest first (2 December 2026): hypotheses 8 to 13, combining engines and what stakeholders can use (`findings/combine/`).**

- Noah asked for findings useful to decision makers, reporters and students, without choosing
  the hypothesis after the result, and whether several engines combined beat one. Planned
  first (`hypothesis-tests.md`, "Hypotheses 8 to 13"; Noah chose the list), same halves as 4
  to 7, confirm half run once. Two tests:
  - **Supported: a trust table beats the best engine** (hypothesis 8). Supreme Court 4.18 to
    3.90 errors per 100 words, 6.7% fewer, Holm p 0.0002, better in all 128 arguments, and on
    all three other data sets. A plain vote gets most of it (3.99) and beats the table on
    EdAcc and Earnings-22. The most any combination could reach is 2.67 (36% fewer).
  - **Not supported: engine disagreement predicts hard hearings** (hypothesis 9), on the
    Supreme Court (p 0.58); it held on the other three. Cause, looked at afterwards: Nemotron
    left out 1,300 to 2,200 words in 20-1143, 21-439 and 10-76, and one engine's breakdown
    counts as a dispute. Those are a known Nemotron failure on long pieces
    (`findings/nemotron/README.md`); all four such Supreme Court arguments fell in the confirm
    half by chance, none in the explore half.
- Estimates: checking only where engines disagree covers 6.5% of the words and 60% of the
  errors, so four in ten errors sit where no engine disagrees (10). 23.5% of Qwen3's wrong
  words, and 52% of its wrong names, are one mistake repeated 3+ times in the argument (12).
- Descriptions: 98% accuracy is reached by 1 of 2,920 transcripts on the benchmark rule and
  none as written (`findings/accuracy-bars/`). `findings/models/README.md` now opens with
  "are these the same kind of product?" (no; and Qwen3 against Parakeet is fair for "which
  to run", not for "which design").
- **Correction made the same day:** hypothesis 11 (hard spots on unseen terms) was withdrawn.
  `findings/error-model/three-engines-by-term/` had already fitted every term in October;
  Claude's search missed it. Re-fitted with today's four engines as an update only
  (`findings/error-model/four-engines-by-term/`): legal term 10.0, speaker change 5.8, dash
  5.8, name 5.6, close to October's. The site still shows the October three-engine figures.
- **Hypothesis 13, speed** (`findings/speed-bands/`): 61% of the Court's words are at 180
  words a minute or faster. Every engine's error rate climbs with speed (Qwen3 2.2% to 8.2%),
  **but on calm words, away from interruptions and speaker changes, it hardly moves** (1.1%
  to 1.5%). The climb is mostly crosstalk. The calm check was added after seeing the bands.
- **October Term 2018, the fresh term, is done (4 Dec).** 71 arguments transcribed after the
  table and lines were committed: Parakeet, Whisper W1 and Qwen3 on the laptop (2 to 4 Dec, in
  `run-scotus-ot2018-*`; Qwen3's `-reread` is an unchanged copy, no chunk was empty), Nemotron
  on RunPod (4 Dec, $2.62, one Community pod, balance $19.62; `nemotron_jobs.py` and
  `nemotron_fallback.py --extra-term OT2018`). The frozen table and lines were applied once
  (f0bbf46). **Hypothesis 8 holds:** Qwen3 alone 4.07 errors per 100 words, combined 3.78,
  7.1% fewer [6.4%, 7.7%], p 0.0001, better in all 71. **Hypothesis 9 as planned fails again**
  (p 0.85). **Hypothesis 9b is supported on its one test:** the line is off by 0.38 points
  where the average is off by 0.64 (p 0.0002); 7 of the 8 worst arguments are in the
  most-disputed fifth. Written up in `hypothesis-tests.md` ("Results on October Term 2018"),
  `findings/combine/README.md` and the two notebooks. OT2018 stays out of `lineup.PARTS`, so
  the site did not move; whether any of this goes on the site is Noah's call. Nothing is
  queued for the card.
- **Hypothesis 14, a learned model in place of the trust table (4 Dec; Noah's idea, a decision
  tree and stronger models).** Plan, cross-validation on the explore half, the model frozen,
  then one test on October Term 2016 (Nemotron run on RunPod for it, $2.19; balance $17.43).
  **The forest beats the table by 1.4% [1.1%, 1.7%], p 0.0001, under the 2% set beforehand:
  works, not worth the complexity.** The 4-level tree ties with the table and is the picture
  (`notebooks/combine-14-learned-model.ipynb`). The table makes 5.0% fewer errors than Qwen3
  on OT2016. `tools/combine_model.py`, `findings/combine/model/`; the forest's 34 MB file is
  on D: (`experiments/combine-model/`), rebuilt exactly by `combine_model.py fit`. **No fresh
  Supreme Court term is left in reserve now**: OT2016 and OT2018 are both used.
- **Hypothesis 9b** (at least two engines dispute) was added after hypothesis 9 failed and
  before OT2018 existed, and was proposed by Claude. Noah had not struck it when OT2018 was
  scored; he can still set it aside.
- Six executed notebooks: `combine-8-trust-rule`, `combine-9-hard-hearings`,
  `combine-10-proofreading-flag`, `combine-12-word-list`, `speed-13-certification-speeds`,
  `accuracy-bars`. Not on the site.
- **Open:** the AI-use statement should say Claude proposed hypotheses 8 to 13 and 9b, that a
  second Claude agent reviewed the design and cut two, and that Claude's search missed the
  October by-term fit. Which of these go on the site is Noah's call (`site-decisions.md`).

**1 December 2026: hypotheses 4 to 7, "what a person adds" (`findings/human-value/`).**

- Planned first (`hypothesis-tests.md`, "Hypotheses 4 to 7"), half the recordings held back, the
  confirm half run once. **Supported: sound-alike words on the Supreme Court** (record 4.8 wrong
  picks per 100,000 words, average engine 11.6; Holm p 0.0003), but not on CORAAL or Earnings-22.
  **Not supported:** fewer long error runs; more even across speakers (except EdAcc). Engines
  share about half their differences from the record word for word; where most agree against
  the record, the judge calls it the record's error about half the time (range 20-72%).
- Four executed notebooks, `notebooks/human-value-4` to `-7`. Qwen 3.8 was the judge (free,
  about 4 s a question with thinking off). `cmudict` added to `requirements.txt`. Not on the site.
- **Open:** the AI-use statement should say Claude proposed these four hypotheses and Qwen 3.8
  judged two of them. More of the ordinary listening spots would settle hypothesis 7's "who is
  right" (5 of the baseline stratum are heard). OT2016 is still an unused fresh set.

**30 November 2026: hypothesis 2 by engine design (`findings/error-kinds-by-engine/`).**

- Planned first (`hypothesis-tests.md`, "Hypothesis 2b"), then run with `tools/error_kinds_by_engine.py`
  (2 minutes, processor). Parakeet has more slips and fewer fluent words than every
  other engine, on all four data sets; LLM-based engines are not more fluent than Whisper/Canary.
  Not on the site.
- Same day, correction (Noah): "one steno key off" is no longer a slip, since Plover is one
  dictionary and every reporter's is their own (briefs are arbitrary). Label renamed
  `plover_close`, slips = not a word + one letter off; hypotheses 2 and 2b rerun, old files in
  each folder's `superseded-plover-slips-2026-11-30/`. Conclusions stand; Parakeet's slip excess
  halves (8.8% vs 5.3% on the Supreme Court). The home page's "grand injuries" line now says
  "a slip a stenographer could plausibly make" (deployed). Still says "steno" as before:
  `find_typos.py` and the listening strata in `whose_error.py` (search aids, left alone).

**27 November 2026: the Qwen judge runs on a second target list.**

- 7,714 live cases had no Qwen answer, mostly Whisper W1's. Noah chose the 19 Nov rule again:
  `findings/judge/qwen-targets-v2.csv` holds every one Sonnet called changed or opposite (3,256)
  and a random 10% of the rest (446, seed 2027). Started 27 Nov 15:59 with
  `tools/run_qwen_judge.ps1 -Subset qwen-targets-v2` (log `D:/scotus-corpus/experiments/judge/qwen-full-v1.log`);
  about 36 hours on the 330 W brick. Night of 26-27 Nov it ran at the 35 W card limit, 5x slower.
  `tools/resume_qwen_judge.ps1` restarts without `-Subset`: after a stop, run the line above instead.
- Still open: new Qwen answers are not a `rebuild.py` input (code review item 1 below).

## Moved on 8 December 2026

**24 November 2026: a first look at "only one can be right" (`findings/only-one-right/`).**

- Exploratory, text only, not on the site. Strongest lead: where every engine agrees against the
  Supreme Court record, OT2010 (Alderson) leaves out about 5 times as many words as the Heritage terms
  (167 against 35 per 100,000). Firm and date are confounded; transcribing OT2016 (audio is on D:)
  against OT2017 would separate them better. **Started 24 Nov in the evening** (Noah; the Qwen judge
  is paused for it, 138 more answers saved): Parakeet, Whisper W1 and Qwen3, each in its own folder
  `run-scotus-ot2016-*`, so the folders behind the site do not change. Nemotron (RunPod, paid) not asked for.
- **Two answers per spot on the listening page, and an LLM test, both built 24 Nov.** Listening:
  `python tools/whose_error.py serve`; 118 left, by ear and then with the text around it
  (`findings/whose-error/README.md`). LLM: `tools/context_judge.py`, run 24 Nov ($9.24);
  first results, on the 77 finished spots: more text did not help it (36, 38, 36, 36 of 49 the same
  as Noah). `report` again as Noah listens (`findings/context-judge/README.md`). Don't open its answers.csv.
- Examples for listening: Snyder v. Phelps "can or cannot?" (09-751, 38:01), and the rest in the README.

## Moved on 7 December 2026: entries from November 2026, newest first

**Newest first (23 November 2026, afternoon): Noah's listening started; 77 of 195 answered.**

- **The whose-error page served wrong clips for w001-w115** (cut for the first draw, kept after
  the redraw); fixed before the real listening (commit bf13631, `findings/whose-error/README.md`).
- **Early readings, small counts (3-17 per group):** suspected Supreme Court steno slips, record
  wrong 10 of 15; record-alone negations, record wrong 10 of 18; one-engine negations, engine
  wrong 7 of 11; the 20 disputed cards, record right 4 and ambiguous 4 of 9 heard. When the record
  was wrong: slip 13, misheard 12, other 2. Weighted by pool, engines still make about three
  times the record's negation errors, but the record's are not rare. Not yet written up.
- **Next:** finish the 118 left (`python tools/whose_error.py serve`), then write up the strata,
  decide on the disputed cards, and use the numbers for the human-against-machine section.
- **Raters get the same task (Noah, 23 Nov evening).** The 155 playable spots of the sample are
  on the rating page as two-row spots (`tools/listening_spots.py`, list in
  `findings/spots/listening.csv`), after Noah's 5s and taken in turn with the other targeted
  spots; new optional answer "the audio fits more than one version" (`ambiguous`, guidelines
  1.2). Rules published (validate, diff, deploy, read back, `check_rules.py` 0 failed of 30).
  **Noah:** upload the new `findings/spots/transcript-sources.json` (called `reveals.json` until
  24 Nov) on the admin page ("Upload where each transcript came from"), or raters' account pages show nothing for these spots after 24 hours. To compare
  with his answers: join raters' rows (`read_ratings.py`) to `listening.csv` by spot, and
  `record_v` says which row was the record. Not reportable until CUNY's HRPP has answered.
- **Listening spots ordered by impact, deployed 24 Nov 07:43 and checked live** (site-decisions,
  24 Nov). **Noah:** (1) Noah says `reveals.json` is uploaded (24 Nov; needed the copy
  from this rebuild, since 176 of the 200 ordinary spots were redrawn). (2) Rater
  counts update only when the tallies are published (daily on its own since 24 Nov, below); in
  between, every rater gets the same front of the list.
- **Ordinary clips fixed and the file renamed, 24 Nov** (site-decisions): `findings/spots/ordinary.csv`
  is the list; `reveals.json` is now `transcript-sources.json` (older notes below use the old name).
- **Rating questions changed, 24 Nov (guidelines 1.3; site-decisions).** Two questions about the
  clip (`hearing`, `fits`), three reworded answers per version. **Noah:** save one clip on the live
  page, and one with "I can't make them out", to confirm the published rules accept both: they pass
  Firebase's validation but have not been run in its emulator (no Java on this laptop).
- **The tallies publish themselves once a day (24 Nov).** Windows task "Publish tallies" on the 5090
  laptop, 9:00, or when it is next on; `tools/publish_tallies.py` (`--log` shows the runs, `--check`
  what its robot account may do). Replaces pressing the admin page's button, which still works. The
  password is encrypted for Noah's Windows account in `%LOCALAPPDATA%\asrproject2026`. To stop it:
  disable the task, or delete `config/robot` in the Firebase console.

**Newest first (23 November 2026): one command recomputes every number on the site.**

- **After any change to transcripts, scoring, the normalizer or the judges' answers:**
  `python tools/rebuild.py` (`--dry-run` says what would run and why; `--deploy` publishes when
  every check passes; `--status` says whether the site's numbers are current). It replaces the
  "Rebuild, in order" lists further down. Logs and state: `D:/scotus-corpus/experiments/rebuild/`.
  It never spends money or uses the card: it prices the Sonnet batch and stops there.
- `check_public.py` now fails when the site's numbers came from older data than the current.
- `tools/catalog.py` holds the data sets and engine names once; how to add a data set or an
  engine is in its docstring. Word-for-number sentences ("often") have ranges in
  `site_stats.WORDS` and stop the build when the number leaves them.
- Found while building it: the whole-recording pages had not been rebuilt since 18 Nov, and the
  held-back deletions note was typed and stale (now counted). Decision logged in
  `site-decisions.md` (23 Nov).
- **First full run, 23 Nov, 00:22-02:37:** published; live check 0 failed. The case list held at
  39,432 live cases; no question changed, so no Sonnet batch is owed.
- **Open, from the code review of rebuild.py (23 Nov), for Noah to choose:** (1) Qwen's answers feed
  the raters' queue and the card scores but are not one of the rebuild's inputs, so new Qwen
  answers leave the site "up to date"; (2) when a question changes only its `meaning` answer is set
  aside, not weight/story/repair/cause/aae (about 8,500 such answers); (3) cases that leave and come
  back keep unchecked answers (90 today); (4) a step's fingerprint misses the tools it imports, and a
  `lineup.py` change reuses old cached line-ups; (5) the lost-cases guard counts the net change, not
  cases newly gone; (6) `omissions-check.csv` comes out in a new row order every run (one sort in
  `find_skips.py`). Fixed already: the check-page call, the deploy gate, card-quality.csv as an input.

**Newest first (22 November 2026, overnight): one site; raters' queue and rating page; the two-pass rebuild.**

- **One site.** The redesign is now https://asrproject2026.pages.dev. `site-redesign` was merged
  into `main` and deleted (here and on GitHub); deploy with `--branch main`. Old preview
  deployments sit unused on Cloudflare.
- **Rating page, for the first outside raters** (`site-decisions.md`, 22 Nov): three optional
  answers (real difference in words or only the writing; how interesting, 1-5; a comment), a
  standing note under the form on what to judge, versions that score as the same words shown
  once. Bugs fixed: Skip bounced between two clips; Enter in the note saved; a half-done
  answer was lost on reload; and others (commit 6a173c6). Firestore rules published
  (validate, diff, deploy, read back, `check_rules.py` 0 failed of 26).
  - **Not provable by me:** `check_rules.py` is a stranger, so it shows only that outsiders are
    refused. That an allowed rater's save with the new fields is accepted will first show on a
    real save. If a save fails, the page says so; tell Claude.
  - **Saving is open to anyone with a confirmed account** (Noah, 22 Nov morning: friends just
    sign up and start; filter by user later). `config/public.open_to_public` is true and the
    privacy page says CUNY's HRPP has not yet reviewed the study (`site-decisions.md`). The
    allowlist (`config/access.allowlist`, edited in the Firebase console, not on the admin
    page) is no longer needed. To close again: set the field to false in the console.
  - **Research agreement (22 Nov):** a tick at sign-up, or a panel on the rating page for older
    accounts (Noah's own included: tick it once before the next save). Stored on the profile
    with the server's time; the rules refuse a rating without it (`check_rules.py` 0 failed
    of 30); the admin dashboard has an "Agreed (research)" column. Not a substitute for
    whatever consent wording CUNY's HRPP asks for.
  - **The ethics gate is Noah's call:** the notes say CUNY HRPP approval is needed before
    outsiders' ratings are *collected*. Friends testing the page was not blocked on it.
- **Raters' queue** (`tools/build_spots.py`): Noah's 5s, then 4s, then 3s, then unheard spots by
  the model fitted to his ratings (`card_scores.py`), then the old worth-asking score; data
  sets dealt out to their shares inside each tier. 1,500 targeted, 200 ordinary. The first 31
  are his 5s, nearly all Supreme Court (that is where his 5s are).
  - **Future work (Noah):** is "interesting" the same as "what a human ear should check"? The
    raters' own 1-5 answers are the data for it.
  - **Left alone on purpose:** every rater gets the same order between tally publishes (with
    two friends the overlap is useful); the checks pool is empty; deleting and re-saving an
    answer resets its 24 hours.
  - A rebuild after ratings exist is now safe: every queued spot's move is recorded in
    `findings/screening/spot-moves.csv` and `read_ratings.py` follows it.
  - **Noah's screening tool:** `screen_spots.py export` rerun on 22 Nov; all clips are on the
    site again (835 spots; 7 queued spots no longer exist under the new scoring, 4 moved and
    are followed). **Noah:** upload the new `findings/screening/screening.json` on the admin
    page, or the screener there still lists the old spot ids.
- **The two-pass rebuild is done** (was open work below): searches rerun, `update_cases.py`
  (794 gone, 658 new, 55,913 rows), 342 Sonnet and 102 Qwen answers on changed questions moved
  aside. The "before" fingerprints had to be the 17 Nov file
  (`prints-after-numbers-granite-2026-11-17.csv`) plus the 166 cases added on 18 Nov counted
  as changed: fingerprints taken tonight already reflected the new scoring. **Lesson: take the
  "before" fingerprints before changing the scoring code.** Logs:
  `D:/scotus-corpus/experiments/*-2026-11-22-twopass.log`.
  - **Sonnet batch** for the 1,000 new and changed cases (meaning question):
    `msgbatch_01WqnKSad7mcmvULwTeEqdE2`, estimated $2.86 (approved by Noah up to $10), back
    with 1,000 valid answers; spots, scores, queue and site rebuilt with them and published.
  - **Cards 61 -> 55 -> 60.** The refit of the interest model picked cases with no fact-check
    row, so they were not shown and older cards lost their places to them. On the morning of
    22 Nov Claude fact-checked the seven then waiting, from the text (`card_evidence.py --new`;
    rows `*-r01...` in `findings/audit/cards.csv`, also `cards-new4.csv`). Six are shown:
    scotus 16-1454 Whisper (interbrand) and 24-1238 Qwen3 (intrastate), coraal
    DCA_se1_ag1_m_02_1 Qwen3 (rob), edacc C23_P2 Nemotron (another / not a; **worth Noah's
    ear**, three engines heard each), C45 Whisper (not there), C08 Canary (insane). One is
    held: edacc C11 Parakeet ("would eat" / "wouldn't need"). The finder counts Granite as
    agreeing with the record, but Granite wrote "wouldn't eat", so only two of five other
    engines back the record and Noah's rule of 20 Nov keeps it off until someone listens.
    **To look at:** why the finder's `others_right` counted Granite there.
  - **Weight for the new cases: done** (22 Nov, evening; Noah approved anything under $20,
    as a batch). `stakes_cases.py` lists 3,303 card candidates; 75 had no weight;
    `msgbatch_01QBgXEunRt76T3tNYjFkJRU`, estimated $0.21, 75 answers, 0 invalid. Card scores,
    raters' queue and site rebuilt and published. Three CORAAL picks surfaced and were
    fact-checked from the text (rows `coraal-s01..s03`, also `cards-new5.csv`): shown are
    DCA_se2_ag1_m_05_1 Nemotron (wouldn't / would) and DCA_se1_ag1_m_02_1 Parakeet (ain't see
    him); held is LES_se0_ag4_m_02_1 Qwen3, whose title says "wrote nothing there" where
    Qwen3 wrote "I had" for "That ain't" (**to fix:** the title for a swap the finder files as
    a deletion). Cards now 61 (scotus 19, edacc 18, coraal 24).
- **`check_page.py` is timing-sensitive on a busy machine:** twice tonight one card's word was
  lit 0.06-0.07 s past the check's 0.3 s allowance, on a different card each time, and the
  rerun passed. If it keeps happening, widen the allowance or retry inside the check.
- **"How errors are counted" page** after its fact-check: Supreme Court 6.4-9.2% of each
  engine's errors, other data sets 0.9-3.4% (`findings/normalizer/README.md`). Still Noah's:
  mark `spacing-pairs.csv` (4,422 errors wait on the "your call" rows), check the examples by
  ear, decide whether to show the page to anyone.

**Newest first (18 November 2026, evening): CORAAL line breaks; charts; smoothing v2.**

- **CORAAL chart 12.4% vs headline 12.2%:** the headline was right. `benchmark.csv` (all three
  data sets) had not been made again after the re-runs; `benchmark_tables.py` run, and
  `build_site.py` now stops if a headline and its chart disagree. Earnings-22 Nemotron went
  14.05% -> 10.84% (tied with Qwen3). `midterm/numbers-pack.md` updated. Published.
- **Meaning search compares speakers, not CORAAL's lines:** 145 more CORAAL cases (the other
  data sets identical); 166 new cases judged by Sonnet, plus 13 weight answers ($0.52). No
  card changed. Published.
- **Smoothing sample v2** drawn and judged ($9.26; Noah approved under $10 in all, total
  $9.78). Comparison in `findings/smoothing/README.md` ("Sample v2"): B smoothed 62% -> 67%;
  C (Parakeet adds words) smoothed 18% -> 4%, much of v1's C came from our pipeline.
  **The smoothing page still reads v1: ask Noah whether to switch** (smoothing_page.py,
  build_clip_panel.py; the page's sentences need a fact-check after switching).
- **Open for Noah:** should the rating page's pool be ranked by Sonnet's weight and severity
  instead of the worth-asking score?

**Earlier (18 November 2026): cards and your ear; spots rebuilt.**

- **Card ranking tested against Noah's ratings** (`findings/screening/card-model.md`). Sonnet's
  weight filled in for his rated spots (335 requests, about $0.96). The site's order (weight,
  then severity) already predicts his 4-5 ratings (AUC 0.73); a fitted model reached 0.74, and
  meaning distance, negation score and number of versions added nothing. So the order stays,
  and his own rating now moves a card (5 up, 4 half up, 1-2 to the bottom, "our bug" off).
- **150 card spots first in the screening queue** (53 behind shown cards, 57 top, 40 random).
  Server restarted: http://127.0.0.1:8766/. Refit once they are screened.
- **Spots: a bug of ours fixed.** CORAAL's record splits one speaker's talk into many lines,
  and build_spots counted each line break as a change of speaker, leaving most CORAAL spots
  out as crosstalk. Now it compares speakers: 14,591 spots (was 10,127), card candidates in a
  spot 1,755 (was 1,014). Spot ids now come from the record's words, and
  `findings/screening/spot-moves.csv` carries answers to new ids (292 of 319 followed; 23 of
  the rest held only cases later repairs removed). The rating page's pools changed with it.
- **Not fixed, for Noah:** find_meaning_changes.py and find_smoothing.py also skip an error
  whose words cross a CORAAL line break; fixing means re-running them and judging new cases.
- **Account page:** a late redraw closed the profile form under a visitor who had clicked
  Edit; fixed. `check_public.py` had an indentation slip of mine that stopped it running.
- **Recordings buttons** (earlier on 18 Nov): "Listen to all N" at the top of each data-set
  page and on the front page; the recordings panel moved up. Published.

**Earlier (18 November 2026): every card has its own page, with "Share this card".**

- Each of the 77 cards is at `/card-<data set>-<number>` (e.g. `/card-scotus-002`), with a
  share button (share sheet on a phone, copies the link elsewhere) and link previews that
  show the card's title and caption. Addresses are kept in `findings/site/card-ids.csv`; a
  card that leaves the site keeps its page with a "no longer shown" note. Published 18 Nov;
  checks pass locally and live. Details in `site-decisions.md` (Cards and clips, 18 Nov).

**Earlier on 18 November 2026: cards ranked by weight; rebuild done and published.**

- **Rebuild finished:** the searches with numbers read whole and Granite spliced;
  `update_cases.py` (1,077 gone, 1,794 new); 204 changed answers moved aside; Sonnet answered
  the 1,998 new and changed cases (`msgbatch_01VVHhVtaeDgRofhb2Ubkt9J`, about $5.71).
- **Granite stays hidden by default** on the whole-recording pages (Noah, 18 Nov).
- **Weight.** Noah: a front-page card about whether to listen to a band trivialized the work,
  and trivial examples let readers assume people speak casually only when nothing is at stake.
  Prompt 0.7's `weight` (0-3, judged on the subject, never on how casually it is said) asked of
  3,282 card candidates (`msgbatch_01FJyw3Z1W9FvVsdwbxE1Xzp`, about $9.22). Cards rank by weight
  first; front-page headliners need 2+. Eight hand cards whose error a repair removed are off.
  67 newly surfaced cards fact-checked by sub-agents: 45 shown, 22 held
  (`findings/audit/README.md`). Published 18 Nov, 79 cards; `check_public` local and `--live`
  0 failed (`site-decisions.md`, 18 Nov).
- **To listen to:** EDACC-C35_P2 1140-1143 s, an undocumented worker who "can't go to the
  police" (five of six engines wrote "gotta"), the weightiest EdAcc case, held until heard;
  CORAAL coraal-n29 at 221-224 s ("I done seen it", all four engines wrote a negative).
- **Still to do:** integrity report for Whisper and Parakeet; audit_skips; spots rebuild
  with the screening model (then Noah uploads `screening.json` and `reveals.json`); the
  AI-use statement (the weight question and the second card check); Qwen keeps running.

**Earlier (17 November 2026): numbers read whole, "etc." = "et cetera"; second rebuild.**

- **Why.** Noah's screening (319 answers, all 314 queue spots; 150 read from the database
  into `findings/screening/labels.csv`) marked 10 spots as our bug. None was the line-up
  moving words (every word is in the engine's own output at that time, no seam, no broken
  stretch), but 5 were numbers scored one word at a time. Noah: adopt numbers as other ASR
  evaluation does; spelling differences are not interesting. `standard` now reads number
  runs whole (`findings/numbers/README.md`, "Adopted"); "etc" joins `ALTERNATES`.
  Commit 9e0a597. Logged in `site-decisions.md` (17 Nov).
- **Sonnet's 19,032 re-asks for the W1/guarded switch are collected** (batch, 0 invalid,
  commit e2fbf33). Integrity decodes done for Whisper and Parakeet (report not yet written).
- **Rebuild, in order:** line-up cache and the five searches (logs
  `D:/scotus-corpus/experiments/*-2026-11-17-numbers.log`); `update_cases.py --gone-reason
  "gone when numbers were read whole"`; `reask_changed.py --prints` then `--compare
  prints-after-w1-guarded-2026-11-17.csv <new> --move --body`; Sonnet batch (estimate first,
  ask Noah); restart Qwen; audit_skips; card check; semantic refresh; spots (with the
  screening model: logistic regression on his 319 answers); integrity report; site; publish.
- **Granite (17 Nov, evening): its odd errors were repetition loops** in 26 of its 60 s pieces
  (all six temperatures looped). Its 25 broken EdAcc minutes were read again in 30 s pieces and
  spliced in (`run-edacc-granite-joined-spliced`, now in the line-up), about 18.0% to 17.4%;
  its ordinary errors check out as its own. `findings/integrity/README.md`, "Granite". The
  first rebuild was stopped at find_invented_words and started again with the splice (logs
  `*-2026-11-17-granite.log`). Qwen judge restarted 17 Nov. Ask Noah whether Granite should be
  shown by default again on the whole-recording pages.
- **Bug-spot notes for the site or paper:** Nemotron made up words in 3 of them ("in need
  of help", a 7-word phrase repeated from 6 s before and stamped at one instant, "They can
  identify."), expanded "EPA" despite the verbatim prompt, and wrote "1982" for "2018".
  10-174: Qwen3 and Whisper wrote "after not acting" where the record has "after acting";
  worth a listen.

**16 November 2026, night: the one big update - line-up switched, rebuild running.**

- **Switched together** (`tools/lineup.py`, 16 Nov): Whisper W1 runs on all four data
  sets, Parakeet -guarded runs (capped swap off: `CAPPED_SWAP`), Nemotron -spliced on the
  Supreme Court and CORAAL. Same recordings as before (258/76/271/125).
- **Two faults of ours fixed first** (`findings/failures/skips/README.md`, "The fixes
  switched in"): W1 word times out of order at segment starts (293,348 words moved,
  `tools/order_w1_word_times.py`); guarded re-read words piled on one moment, copies of
  the words before the gap (1,275 dropped, `tools/drop_guarded_piles.py`). Both rules are
  now in the engines for future runs.
- **Parakeet guarded, standard rule:** Supreme Court 6.07 -> 5.93, EdAcc 12.90 -> 12.82,
  CORAAL 13.14 -> 12.84, Earnings-22 12.56 -> 12.60 (deletions down everywhere).
- **Judge fingerprints before the switch** were taken with the old line-up in a scratch
  cache: `D:/scotus-corpus/experiments/judge/prints-before-w1-guarded-2026-11-16.csv`.
- **Steps, in order** (tick as done): line-up cache; the five searches (logs
  `D:/scotus-corpus/experiments/find_*-2026-11-16-w1.log`); `update_cases.py`; prints after,
  `reask_changed.py --compare ... --move`; Sonnet batch; restart Qwen; `audit_skips.py`;
  deletion rates back; `card_pipeline_check.py`; semantic refresh (Whisper, Parakeet);
  spots with the screening safeguard; `integrity_check.py sample --engines Whisper
  Parakeet`; site (say the Nemotron stretches were re-transcribed); publish.

**Newest first (14 November 2026): every claim on the site fact-checked; numbers carried in the text.**

- **Why.** Noah found site claims the data did not back or that overstated, and asked for
  every claim to be "neither overstated nor understated", with a summary statistic in the
  text or as hover text, without making the site boring (`site-decisions.md`, 14 Nov).
- **What was done.** `tools/site_text.py` captures every sentence on the public site (2,206);
  4 sub-agents checked the 1,066 that might claim something, 2 fresh ones re-checked the 199
  flagged or sampled; `findings/audit/claims-2026-11-14.csv` (`final` column): 151 changed
  (86 overstated, 33 vague, 15 wrong, 10 understated, 6 unbacked). Summary in
  `findings/audit/README.md`, "The claims fact-check". Many were fixes from the 12-13 Nov
  check that had never been applied.
- **How numbers work now.** `tools/site_stats.py` computes every statistic a sentence quotes
  and writes its rows to `site/data/stat-<id>.csv`; a sentence names one as `{stat:id}`
  (`:ten` "7 in 10", `:one` "1 in 760", `=words` to underline your own words), filled by
  `site_stats.fill` in `build_site.fill`. The page shows it with a dotted underline and a
  box (hover, focus or tap) with the count, denominator, source and a link to the rows
  (`rich()` in `tools/site_page/site.js`). Smoothing, findings and data pages define more
  stats in their own builders. `check_public.py` now warns about sentences no fact-check has
  seen and quantity words with no number (warning only).
- **Other changes:** Supreme Court error rates pooled over words (Qwen3 4.35, was a
  per-argument mean shown as 4.5); every deletion card states its re-decode result; card
  captions name the rule in words; section headlines carry each data set's numbers; front
  page rates for negation and semantic errors are the judge's counts (the rule's were half
  false alarms, and "semantic" counted numbers only); insertions say "in a pause, where the
  voice detector hears no speech"; contributor terms state CC BY 4.0 for the Court as our
  choice; restarts finding on the findings page has 95% ranges.
- **Row clips re-cut (14 Nov, later):** `build_row_clips.py` cut 3,508 clips in 12 Ogg files
  (129 MB; 40 sampled clips matched the source within 0.1 s). The data page's Play buttons
  now cover 9 in 10 serious rows (3,508 of 3,956); the other 448 are cases gone after a
  repair, which have no moment to play. Deployed; live check 0 failed.
- **Design audit and redesign (14 Nov, evening):** Anthropic's `design` plugin installed for
  this folder (`.claude/settings.json`). Audit of 15 pages: `findings/audit/design-audit-2026-11-14.md`
  (clips come last on most pages, cards hard to read, small/wide text, plain bugs listed).
  Three directions mocked up on a private canvas, https://claude.ai/artifact/HmYYwsiaXa5a1htY6HhMLJ:
  A "certified page" (evolve today's look), B "the proof" (editor's red-pen marks),
  C "captions" (audio-first, Atkinson Hyperlegible). Plain bugs fixed and deployed first
  (aef5e23). Reviewers' full reports: `findings/audit/design-audit-2026-11-14-reviewers.md`.
- **Redesign applied (14 Nov, night):** Noah picked C's audio-first opening with B's proof
  marks on the cards (site-decisions.md, 14 Nov entries). Front page opens on a playable clip
  with its real waveform (`hero_peaks()` in build_site.py) and the two transcripts as
  captions; cards strike the engine's wrong words and give the record's in red (`proof()` in
  `web/widget/compare.js`, aligned on normalized words); cards and whole-recording pages open
  as written; Newsreader + Atkinson Hyperlegible Next, signal blue and proof red
  (`web/widget/tokens.css`); nav shows "EdAcc / accented speech" etc., folds to a Menu on
  phones, has a skip link; pipeline status and roadmap moved to `about.html`. Reworded
  sentences checked (`claims-2026-11-14d.csv`). **Open, from the audit, not yet done:**
  data-set pages still put scores before cards; smoothing page needs a contents bar and
  examples first; findings page needs charts; data page's word columns; player's case list
  open by default; Rate page's Best control.
- **Card quality control and red circles (14 Nov, late):** every card is checked before it is
  shown (`card_quality()` in build_site.py): it must have audio, its speech must reach -42 dBFS,
  and apart from its own error at most 1 reference word in 3 may differ. 83 cards shown, 29 held
  back (all 20 Earnings-22, 5 too quiet, 4 cluttered); the list is `findings/audit/card-quality.csv`.
  Cards now circle the engine's error in red and add no words to its transcript. Reworded
  sentences checked (`claims-2026-11-14e.csv`). Card clips then volume-normalized
  to -20 dBFS speech (shown cards now -22.6 to -20; `normalize_clip()` in tools/clips.py; record
  in site/clips/failures/loudness.json, gains in card-quality.csv). The engines never got
  normalized audio (librosa.load, no gain); Parakeet's front end normalizes per mel band, while
  Whisper, Qwen3 and Granite only clamp to 8 log units below the peak. Not normalized yet: the
  data page's row clips (build_row_clips.py) and the whole-recording audio.
- **Deletions are partly our pipeline (14 Nov, night):** `findings/failures/skips/implementation-check-2026-11-14.md`.
  Whisper (faster-whisper, word_timestamps=True) starts each 30 s window at the aligned end of the
  last word and can step past speech: 20 of 23 Supreme Court skips sit at a window edge and come
  back with word timestamps off. Parakeet's stall re-read reads only blanks >= 4 s, from the last
  word with no lead-in, never retried: 291 of 456 skips come back when re-decoded. Of the 16 carded
  skips, 10 set-up, 4 engine, 2 unclear. Deletion cards AND rates are off the site (Noah's rule).
  **Open, fixes (ranked by the check):** (1) Parakeet re-read: blanks >= ~2 s, 1-2 s lead-in,
  keep only new words inside the gap, retry once; patch existing runs like
  tools/reread_parakeet_gaps.py (~2-4 GPU hours), then re-score, find_skips, rebuild. (2) Whisper:
  re-run with word_timestamps=False and times from our forced aligner (~28 GPU hours), or re-decode
  around window boundaries and splice (untested). (3) Parakeet/Qwen3 seam joins onto stitch.py.
  Also: WER includes these lost words (small effect, not yet measured); the README counts table in
  findings/failures/skips/ is out of date against candidates.csv. Qwen judge restarted 14 Nov.
- **Open:** `tools/literature_vs_ours/write_claims.py` would overwrite the hand-corrected
  `claims.csv` cells if rerun. Noah: the AI page's "court reporter for 15 years" is his to confirm.

**Newest first (13 November 2026, day): "hm" rule, new pages, Canary/Granite re-decoded.**

- **Chain finished and deployed (13 Nov, about 06:00).** The five searches were rerun on the
  joined Canary/Granite runs and the "hm" rule (logs `D:/scotus-corpus/experiments/*-2026-11-13-joined.log`).
  Changes are on EdAcc Canary/Granite (Canary's skips 16 → 8; Granite's breakdowns 21 → 30,
  its kept loops) and on "hm" spots. **Side effect of the "hm" rule:** Nemotron's habit of
  writing "hm" in silence is no longer counted as invented words (CORAAL 762 → 198, EdAcc
  160 → 44 cases; 566 of the 574 CORAAL ones gone were only "hm"). `update_cases.py`: 816
  gone, 173 new. `reask_changed.py --compare prints-after-aligner-2026-11-12.csv
  prints-after-joined-2026-11-13.csv --move`: 1,220 prompts changed (812 Canary/Granite) plus
  186 new; Sonnet batch of 1,393 (about $4, log `sonnet-batch-joined-2026-11-13.log`); all
  39,031 live cases now have a Sonnet answer. Qwen judge restarted (`run_qwen_judge.ps1`).
  `findings_page.PENDING` is empty, so Canary and Granite are back in the judge-based
  findings; the restart headline counts only the four engines that ran everywhere. The nine
  shown Canary/Granite EdAcc cards were checked against the joined runs: same error, none at
  a join; edacc-11 ("Dying") is gone because Granite no longer makes it.
- **`implementation-lessons.md`** (13 Nov): a short plain-language note for outside readers on
  what went wrong in our pipeline (cutting, joining, timing, scoring, counting) and how we check now.
- **Paper numbers updated (13 Nov).** A sub-agent recomputed all 33 flagged rows of
  `findings/audit/claims-paper.csv` from the current files (new `current` and `fixed`
  columns) and edited `midterm/draft.md` and `midterm/numbers-pack.md`; two dated "Numbers
  updated 13 November 2026" notes in the draft. Reviewed: the smoothing claim it rewrote as
  "style more than design" overreached (Parakeet drops more Court restarts than Qwen3 but
  fewer on CORAAL; AAE standardised 20% vs 18%), so it now says the two cannot be separated;
  "seven engines on the 2017 term" now names Nemotron as the eighth. The midterm PDF is
  unchanged. **Open:** candidate images not used in the draft are stale
  (`midterm/figures/candidates/06-garbled-vs-fluent.png`, `07-reference-doubt.png`,
  `T2-search-to-judge-funnel.png`, `13-four-data-sets.png`, `05-says-the-opposite.png`), and
  `make_candidates.py` `check()` still expects 37,354 and 11.44 vs 17.46 (caption near line 483).
- **"hm" is now a filler (Noah's decision, 13 Nov).** `scoring/normalize.py` `_HM`: any
  word made only of h's and m's ("hm", "hmm", "mm", "mhm") is dropped under the benchmark
  rule, on top of Whisper's normalizer; documented as our choice, not OpenAI's
  (`pipeline/tests/test_normalize_hm.py`). Every run rescored (`tools/rescore_runs.py`),
  every line-up rebuilt. Nemotron fell about 0.6 points on CORAAL and EdAcc and is now
  lowest on CORAAL (12.38 against Qwen3 12.83), only under this rule; the Court and
  Earnings-22 did not move. The line-up cache now also checks the scoring code
  (`lineup.SCORING_CODE`); before, a scoring change was silently ignored.
- **New pages, deployed:** `models.html` (`tools/models_page.py` from
  `findings/models/models.json` + README, every fact quoted and linked);
  `findings.html` restructured into sections (engines, data sets, design philosophies,
  measuring, literature `findings/literature-vs-ours/claims.csv` (typed-in numbers, see
  its script), big picture); admin dashboard (accounts, ratings per account, by day;
  display names only). Data page: "only rows with a clip" ticked by default. Third
  fact-check `findings/audit/claims-new-pages.csv` (78 claims; 22 reworded, 5 wrong; all
  applied).
- **Waiting on Noah:** publish `hosting/firestore.rules` in the Firebase console, then set
  `SAVE_JOINED = true` in `tools/public_page/backend.js` and redeploy (join dates).
  Semantic-distance check (embeddings + a contradiction model) proposed, not started.
- **Canary and Granite re-decoded with the text join** into `run-edacc-{canary,granite}-joined`
  (finished 03:29 on 13 Nov; retimed and rescored; `lineup.py` switched to them). EdAcc
  rates on the benchmark rule (`findings/edacc/benchmark.csv`, as on the site), both under
  the "hm" rule: Canary 15.68 → 15.46 (better on 69 of 76 recordings); Granite 17.71 →
  17.87, though better on 64 of 76. (The runs' own score files give 15.83 → 15.62 and
  17.82 → 17.98; quote the benchmark figures.) Granite's total rose because 26 pieces
  looped at every temperature and the least repetitive attempt is now kept (since the
  36aff4c retry fix an empty attempt cannot win, so these are no longer emptied and read
  again in halves). Loops are counted as Granite's own errors, as 21 of its 30 were in the
  old run. To repair them instead, `redecode_chunks.py` would need a "looped" kind and a
  re-join from `.pieces.jsonl` with `asr/stitch.py`.
- **The 12 Nov join-loss estimate (0.48 / 0.42 points) was inflated** by how
  `check_join_errors.py` measured: a deletion's gap covers time, so any point catches extra
  deletions. It now also counts at placebo joins; real minus placebo is about zero for
  Canary and Granite now. The real gain from the fix: Canary 0.21, Granite 0.16 (on the 55
  recordings with no loops). Nemotron shows a real excess at its rare joins (point 3).
  `findings/audit/README.md` point 5 rewritten.
- Data-set pages: each section starts with one headline sentence (large), the definition
  smaller, caveats under "More about this"; the big picture's headline comes from
  `findings_page.leader_line` (same bootstrap as the findings page). Deletion-probe figures
  now come from one function, `build_site.probe_rows` (the pages had said 926/53%/12%
  against the findings page's 811/55%/11%).
- Fixed site claims: "about 80,000 restarts" is now computed (`build_site.restart_total`);
  "All eight ran on the 2017 term".

**Newest first (12-13 November 2026, night): claims fact-checked; findings page; all audio.**

- **Counts by engine were tilted by our bookkeeping.** Spots where every engine wrote the
  same thing against the reference (`failures/meaning/all-agree.csv`, `source == "all-agree"`)
  are filed under one engine only so they are shown once: Qwen3 on the Court, Whisper on the
  other data sets. Counting them made "the lowest-error engine reverses meaning most" (Qwen3
  146 on the Court; the professor doubted it) and "Whisper reverses most" on three pages.
  Rows with `not_counted` set (dropped by later repairs) were also counted. Now every count
  by engine uses `build_site.own_cases()` (counted, not all-agree); `make_candidates.py`
  filters both. Court reversals: Parakeet 124, Qwen3 93, Nemotron 89, Whisper 81; only
  Parakeet's lead is beyond chance. Midterm draft paragraph and Figure 2 corrected, with a
  dated note (the handed-in PDF is unchanged).
- **Two fact-checks** (AI sub-agents): `findings/audit/claims-site.csv` (59 claims: 13
  wrong) and `claims-paper.csv` (52: 21 wrong, mostly stale numbers in `numbers-pack.md` and
  section 4 written before Nemotron joined). Fixed on the site so far: the reversal tallies,
  reference doubt, case total, stale `benchmark.csv` (rerun `benchmark_tables.py` after
  `build_data.py`), four Korean calls, the probe sentence (now read from `probe.csv`).
  **Still open:** the rest of both CSVs' "wrong" and "holds-reword" rows; the paper's
  numbers; "Seven/eight ran on the 2017 term" (unsettled); "about 80,000 restarts" (95,637).
- **"hm" is scored as a word** while "hmm" and "Mm" are fillers. Nemotron writes "hm"
  18,364 times on CORAAL where CORAAL writes "Mm": about 0.47 points of its CORAAL error
  rate and most of its "insertions in silence" there and on EdAcc. Whisper's standard
  normalizer also keeps "hm", so changing it is a scoring-rule decision for Noah.
- **New page `findings.html`** (`tools/findings_page.py`): six results, every number worked
  out at build time with 95% bootstrap ranges, rows in `site/data/finding-<id>.csv`, the
  fact-check CSVs published beside them. Not yet in the whole-recording pages' menu.
- **Every recording's audio is on the public site:** `build_explorer.py` now also encodes
  every publishable recording into `explorer/<c>/audio-public/` (`catalog-public.json`,
  which `build_public.py` prefers); Supreme Court 258/258, CORAAL 271/271, 3.3 GB public
  site, routed through the worker so clicks can jump. The claude.ai artifacts keep the
  smaller `audio/` set. Rev email draft for Earnings-22 audio: open work 1c2.
- **Whole-recording pages: following the audio no longer jerks the page up** (fillers hidden
  by "Show normalized text" had no position; the follow logic now follows one line).
- Cards' top line: "Reference transcript ("ground truth")" with who transcribed it
  (`tools/reference_by.py`; firms read from each Court transcript, `tools/transcript_firms.py`).
- Canary/Granite join fix (`asr/stitch.py`) re-decode still running into
  `run-edacc-<engine>-joined`; then retime, rescore, switch `lineup.py`, rerun searches.

**Newest first (12 November 2026, later morning): the audit is done; the cards are fact-checked.**

- **Published (12 Nov, about 09:00):** asrproject2026.pages.dev shows only fact-checked cards: 118 (Supreme Court 31, EdAcc 24, CORAAL 39, Earnings-22 20; 125 passed, a few fell out of the pool after the Sonnet re-ask). New page `smoothing.html`, linked from every menu, the whole-recording pages included. `check_public.py` (blank key and `--live`) and `check_page.py --site site` pass. Note: run `check_page.py` on `site/`, not `public/` (the public menu adds Rate clips and Sign in).
- **Write-up: `findings/audit/README.md`.** Read it first. In short: most "left-out speech"
  is not a failure to hear. Of 768 stretches decoded again as fresh 60 s clips, the engine
  wrote over 85% of the words in 447 (58%) and left them out again in 105 (14%).
  `probe.csv`'s `recovered` column is too strict (about 85%); use `share_a`/`share_b`.
- **All 192 cards have a verdict** in `findings/audit/cards.csv` (four AI sub-agents reading
  `D:/scotus-corpus/experiments/cards/<data set>.md` from `tools/card_evidence.py`; nobody
  listened). 104 shown as they were, 21 with a corrected caption, 67 not shown. By verdict:
  engine 123, our implementation 45, reference doubtful 14, cannot tell 10.
  `tools/build_site.py` shows a card only with a passing row (`card_verdicts`, `passed`);
  `HELD_SECTIONS` is empty now. Sections are thinner (no edits cards on EdAcc or
  Earnings-22): a second round of candidates would need evidence and verdicts too.
- **Canary and Granite lose words at their joins** (`tools/check_join_errors.py`,
  `findings/audit/join-errors.csv`): about 0.48 and 0.42 points of EdAcc word error rate,
  against 0.02 for the Whisper control. **Not fixed.** The fix is a join that matches the
  overlapping text, then decoding those two EdAcc runs again. Parakeet's joins cost nothing;
  Qwen3's about 0.1 point (leftover repeats).
- **After the aligner repair:** case list updated (183 gone, 182 new; 47,804 rows); 2,658
  prompts changed and were re-asked (Sonnet batch about $8, log
  `D:/scotus-corpus/experiments/judge/sonnet-batch-2026-11-12-aligner.log`); the Qwen judge
  was restarted. Audit scans rerun: no recording over 1 s off; Qwen3 repeats left at 36 of
  3,976 Supreme Court joins (Whisper 50); Qwen3 "stopped early" pieces 405 to 3. Qwen3's
  CORAAL error rate 18.12 to 17.95 (times feed the set-aside scoring).
- **Smoothing:** pairs rebuilt, sample redrawn, 3,146 Sonnet answers (0 invalid). New site
  page `smoothing.html` (`tools/smoothing_page.py`, template `site_page/smoothing.html`).
- **For Noah to listen to:** the `listen` column of `cards.csv` (ten "cannot tell" cards),
  and Supreme Court cards 05, 06, 08 and 11, where the engines may be right and the
  reference wrong. Still open from before: upload `reveals.json`; Parakeet's
  PRV_se0_ag3_f_02_2 at 0:48 to 0:50.
- **Open:** the join fix above; the skip search still reports some stretches the engine
  wrote nearby; probe the 180 new or moved stretches; hand-written shortlist rows that are
  stale (`cards-auto.csv`, flag `stale`) should be dropped or re-linked; `Case.window()` is
  still time-based; label choices to ask Noah about ("Deletions" or "Omissions";
  "hallucinations" in a section title; "Negation errors" covering other reversals).

**Before that (12 November 2026, morning): Qwen3's word times, and what is running.**

- **The forced aligner fails late in Qwen3's 280 s pieces** (runs of words stamped with one
  instant; 2-6% of Qwen3's words were over 2 s from Parakeet's time for the same word,
  Whisper under 1%). Text and error rates are unaffected: the doubled words this leaves at
  joins were already removed by `scoring/seams.py`. Clips, judge windows, the skip search and
  the Supreme Court reference's borrowed times were affected. `tools/retime_aligned.py`
  repaired Qwen3, Granite and Canary (a word keeps its own time unless it is over 2 s from
  Parakeet's or Whisper's). Originals in each run's `superseded-aligner-times-2026-11-12/`.
  Write-up: `findings/word-times/README.md`. A new Qwen3 run needs this step too.
- **Cleared as causes of skips:** token limits (one Qwen3 piece of 8,669 near 2,048 tokens,
  a known loop; Granite and Canary nowhere near); "every retry failed and an empty attempt was
  kept" (never happened in any run.log; closed in `asr/base.py` anyway); Qwen3 pieces
  "stopping early" (405 in `thin-pieces.csv` were squeezed times, not missing words).
- **Running (background, started about 03:20 on the machine's clock):** Nemotron rebuilt from
  the repaired times, ten runs rescored, then the five searches again (logs
  `D:/scotus-corpus/experiments/*-2026-11-12-retimed2.log`). **Then:** stop the Qwen judge
  (`run_qwen_judge.ps1`; note `resume_qwen_judge.ps1` mistakes a Sonnet batch for it),
  `update_cases.py --gone-reason "gone after the aligner times were repaired"`,
  `reask_changed.py --prints` and `--compare D:/scotus-corpus/experiments/judge/prints-after-retime-2026-11-12.csv <new> --move`,
  restart Qwen, Sonnet batch. Then `audit_skips.py`, `check_thin_pieces.py`,
  `find_smoothing.py`, redraw the smoothing sample and send its batch, fact-check the cards
  (plan step 3), rebuild and publish the site.
- **Sonnet batch sent 12 Nov** for about 7,100 cases changed by Nemotron's re-timing (about
  $20; log `D:/scotus-corpus/experiments/judge/sonnet-batch-retime-2026-11-12.log`).
- **Skip audit after Nemotron's re-timing** (`findings/audit/skips.csv`, 1,210 stretches):
  896 no sign of our handling; 179 Nemotron "depends on piece length" (101 of its 144
  Supreme Court skips); 88 near a join; 24 ours; 23 stopped early or went quiet. To be rerun.
- A sub-agent is adding the "Show normalized text" checkbox and the terms-of-art labels to
  `tools/build_site.py` (not deployed).

**Read this first (11 November 2026, late): the audit of left-out speech.** Noah doubted
that the engines skipped as much speech as the site's cards said, and asked for every
headline card to be fact-checked and for findings about how an engine's design drives its
errors. The plan is `C:/Users/noahc/.claude/plans/streamed-sniffing-ocean.md`. State:

- **Site:** every data set's "left out speech" section is held with a notice
  (`HELD_SECTIONS`, `SKIPS_HOLD_NOTICE` in `tools/build_site.py`), published 11 Nov. CORAAL
  and EdAcc invented-word cards are still held too. Nothing comes back without a passing row
  in `findings/audit/cards.csv` (not written yet: plan step 3).
- **Seams were looked for in the wrong places.** `tools/piece_map.py` now gives the true
  joins per engine (Nemotron's 3,300 s pieces and the stretches filled from its 280 s run;
  Parakeet's half-cuts from the run a `-reread` run was copied from). `find_skips.py` and
  `find_breakdowns.py` use it; both rerun. `nemotron_engine.py` still writes 280 s into
  `config_used.yaml` (not fixed; nothing reads it for seams any more).
- **`tools/audit_skips.py` → `findings/audit/skips.csv`**: a verdict per left-out stretch
  from saved files only. Of 1,121: 882 no sign of our handling; 95 Nemotron "depends on
  piece length" (83 left out of a 3,300 s piece but written in the 280 s pieces, 12 the other
  way; only 5% in a piece where our loop clean-up fired); 92 within 15 s of a join (all 15
  Canary, 15 of 23 Granite); 30 ours (written elsewhere, or in the raw reply but lost
  joining pieces); 22 piece stopped early or went quiet.
- **NVIDIA documents 55-minute pieces with 5 s shared** (technical report 4.3;
  `findings/audit/best-practice.md`), so a stretch Nemotron drops from a 3,300 s piece is the
  model's doing under its documented use. Say it that way: left out of the whole-recording
  pass, written in 280 s pieces.
- **`tools/probe_skips.py` → `findings/audit/probe.csv`**: each stretch decoded again alone
  (two 60 s clips cut at different places), local engines only. First 12 Parakeet Supreme
  Court skips: written in both clips 4, in one 3, in neither 5. So many Parakeet skips happen
  only inside a 300 s piece. Running for all five local engines (logs
  `D:/scotus-corpus/experiments/probe-<engine>-2026-11-11.log`); carries on if rerun.
- **Best practice** (`findings/audit/best-practice.md`, quotes to re-check before the paper):
  biggest gap is that nothing catches a piece that stops early (only loops and fully empty
  text are retried); next, words can be lost on both sides of a seam because kept words are
  chosen by start time; Canary's 40 s pieces are at the top of NVIDIA's range. Whisper and
  Parakeet match documented use.
- **Judges:** case list updated (`update_cases.py`: 1,505 gone, 2,182 new, 46,203 rows).
  11,250 Sonnet and 10,533 Qwen answers set aside as superseded (nearly all CORAAL: the
  reference text in the prompt changed with the tag split). To do: Sonnet batch on about
  13,400 cases (about $40), `judge_failures.py --prompt 0.4 --model claude-sonnet-5-5
  --think --batch --sample full-v1 --ask meaning --sizes minute`. **Qwen is paused** (the
  probes need the card); restart with `tools/resume_qwen_judge.ps1` when they finish.
- **Smoothing** (`findings/smoothing/README.md`, `tools/find_smoothing.py`; pairs file is
  git-ignored, rebuild it): 251,586 short spots where Parakeet and a language-model engine
  differ. Parakeet garbles more (non-words 6.3% of its differences against 1.4-2.5%; Sonnet
  "garbled" 38% against 14-26%). But there is no "rare word in, common word out" signature,
  Parakeet standardizes AAE more than Qwen3 and Nemotron, and style (training, prompt) moves
  the numbers more than design does. Nemotron is a 34B speech LLM, so Parakeet is the only
  weak-language-model engine (`engine-architectures.md`). A Sonnet question for the pairs is
  drafted; `tools/judge_smoothing.py` is being written (nothing sent yet, about $10).
- **Nemotron's word times were wrong by minutes, and are now borrowed (12 Nov).** Its own
  `ctc_timestamps` drift on 55-minute pieces: median word over 1 s off in 161 of 258 Supreme
  Court recordings and 48 of 125 Earnings-22 calls, worst 528 s (`tools/check_word_times.py`,
  `findings/word-times/per-recording.csv`). `tools/nemotron_fallback.py` now gives every
  Nemotron word the time of the other engines that wrote it (`tools/retime_words.py`:
  Parakeet, Whisper, Qwen3; 90-97% of words anchored; rest spread between neighbours) before
  it chooses which piece keeps a word. The four `*-nemotron-3300s-fallback` runs were
  rebuilt and rescored (old transcripts in each run's `superseded-ctc-times-2026-11-12/`,
  old scores in `superseded-scores-2026-11-12/`). Text is the same to 0.03%. Mean
  per-recording error rate, both rules together: EdAcc 14.96 -> 13.31 (the read-aloud
  passages are now set aside properly), CORAAL 13.30 -> 13.15, Supreme Court 6.77 -> 6.73,
  Earnings-22 14.16 -> 14.13. **The published Nemotron numbers must be rebuilt**
  (`build_data.py`, `benchmark_tables.py`), and the paper's. The five searches are being
  rerun (logs `D:/scotus-corpus/experiments/find_*-2026-11-12-retimed.log`); after them:
  pause Qwen if running, `update_cases.py --gone-reason "gone after Nemotron was re-timed"`,
  fingerprint and `reask_changed.py --compare .../prints-after-setaside-2026-11-11.csv <new> --move`,
  `audit_skips.py`, Sonnet batch on what has no answer.
- **Thin pieces** (`tools/check_thin_pieces.py`, `findings/audit/thin-pieces.csv`, run before
  the re-timing, so rerun it): Parakeet has none; Qwen3 has about 58 pieces 50+ words short
  (5,000 words in all); Granite 9. Its Nemotron rows were mostly the timing drift.
- The Sonnet batch for the set-aside re-asks was sent 12 Nov (13,432 requests, about $38;
  log `D:/scotus-corpus/experiments/judge/sonnet-setaside-batch-2026-11-12.log`; run the same
  command again to collect if it was stopped).
- **Still to do:** finish the probes; fold them into the verdicts and write
  `findings/audit/README.md`; fix what is confirmed (a "too few words" retry, a seam join
  that cannot drop a word twice, record token-limit hits, save each piece's raw text) with
  tests, then re-decode only the affected pieces through the ASR queue; fact-check every
  card on the four pages (plan step 3); the smoothing section, the terms of art and the
  "Show normalized text" checkbox on the site; Nemotron word-time write-up
  (`check_word_times.py`, `findings/word-times/README.md`).

**Open, found 11 November 2026: CORAAL's "adds words nobody said" includes our own
mistakes.** A CORAAL line with `/slashes/` (an uncertain word, a bleep) is set aside, and
`drop_ignored` (`pipeline/scotus_asr/scoring/metrics.py`) removes the engine words whose
midpoint falls inside that line's time, with no margin. When an engine's word timings
drift a few seconds, the words of the set-aside line leak out at its edges and count as
invented. Example: Qwen3 at DCB_se2_ag4_f_01_1 1:05:45 wrote "Because you live on the
other side of the river" — the interviewer's line `/It's cause/ you live on the other
side of the river`, which Qwen3 got right — and the site shows it as invented ("Because
you live on the river"; the middle words fell inside the window). In 88 of 749 CORAAL
invented cases most of the words are in a slashed line within 5 s (Qwen3 38 of 110,
Parakeet 31 of 152, Nemotron 16 of 462, Whisper 3 of 25). Earnings-22 and the Supreme
Court have no set-aside lines; EdAcc 2 cases. Not a temperature or row-order problem:
the site rows match the raw engine output at the same times, and over 99% of Qwen3's
chunks were decoded at temperature 0.0. Checked as a true error: Parakeet's "that's the
case." at PRV_se0_ag3_f_02_2 0:49 sits in a 2.06 s pause that CORAAL, Whisper, Qwen3 and
Nemotron all leave empty, about 20 dB below the speech around it, from its first pass on
19 Oct (before the gap re-read), greedy decoding. Not yet heard by ear.

**The set-aside fix, IN PROGRESS (evening of 11 November).** Done so far:
- The leak runs both ways, and the second way is bigger: real words of the main speaker
  that overlap an interviewer's set-aside "yeah" were dropped and charged as missed. On
  CORAAL every engine's error rate was 0.6-0.9 points too high (Nemotron 13.10 → 12.45,
  Qwen3 13.32 → 12.56, Parakeet 13.54 → 12.97, Whisper 17.05 → 16.38, before the tag split
  below); the ranking holds at every reach. EdAcc barely moves. A plain time margin is
  ruled out (5 s pushes CORAAL to ~29%). Numbers: `findings/set-aside/sweep-before-tag-split.csv`
  (`tools/measure_set_aside.py`). Research: `literature/set-aside-scoring-research.md`.
- `drop_set_aside` (`scoring/metrics.py`) replaces `drop_ignored` in every scoring path
  (score_case, lineup, crowd, benchmark_tables, rescore_numbers): a placeholder in the
  reference where each set-aside line was; the engine's words between the trusted matches
  either side are its version of the line, within `SET_ASIDE_REACH` = 10 s. Tests in
  `pipeline/tests/test_corpora.py` (TestSetAsideLines). Left on the old rule on purpose:
  `nemotron_whole_test.py`, `qwen3_official_check.py` (past experiments).
- Noah's decision: CORAAL tags split by kind. Best guesses and mispronounced `/words/` are
  scored (slashes removed, as Koenecke et al.); rows with a bleep or unintelligible tag,
  paired or not, stay set aside. 15,579 set-aside rows became 9,325; 6,279 rows (about
  42,000 clear words) now scored. Every CORAAL run's `reference/` rewritten
  (`tools/rewrite_references.py`; old copies in each run's `superseded-reference-2026-11-11/`).
- Live site: CORAAL and EdAcc "Adds words nobody said" cards taken down with a notice
  (`HELD_SECTIONS` in `tools/build_site.py`; also any card within 10 s of a set-aside line);
  published with `npx wrangler pages deploy` (Noah logged wrangler in on 11 Nov). Empty
  `HELD_SECTIONS` once the rebuild and the judges are done.

Still to do, in order: rescore the CORAAL and EdAcc run folders (running); rebuild their
line-ups (running; old ones in `D:/scotus-corpus/superseded/lineup-cache-before-set-aside-fix-2026-11-11/`);
run the five searches on all four data sets (Supreme Court and Earnings-22 rows must come
out identical); measure again into `findings/set-aside/sweep.csv`; **pause Qwen**;
`update_cases.py --gone-reason "gone after the set-aside fix"`; fingerprint again and
`reask_changed.py --compare D:/scotus-corpus/experiments/judge/prints-before-setaside-2026-11-11.csv <after> --move`
(the judge rows to redo are exactly the ones whose question changed, plus new cases);
restart Qwen; Sonnet batch on the cases with no answer; rebuild recordings.csv, benchmark
tables, site, spots, public; unhold the cards; publish; write `findings/set-aside/README.md`;
update the paper's numbers and AI-use statement.

Measured again with the new references (`findings/set-aside/sweep.csv`, 11 Nov night),
CORAAL old rule → new at 10 s: Whisper 17.39 → 16.98, Qwen3 13.49 → 13.09, Parakeet
13.90 → 13.57, Nemotron 13.42 → 13.09. All four rose about 0.5 against the numbers before the
tag split, because the best-guess words now scored are hard ones. Qwen3 and Nemotron are now
tied: which one is ahead depends on the reach (2 s favours Nemotron, 30 s Qwen3), so report a
tie. EdAcc moves 0.0-0.4.

**Noah's direction (11 Nov): terms of art on the site, not softened labels.** Section and
label names use the literature's terms (hallucination, omission/deletion, insertion,
substitution, normalized text), each with a one-line definition and its source; a term is
used only where it fits (an insertion is not by itself a hallucination). Proposed mapping
in the 11 Nov conversation; apply it in the rebuild.

**Nemotron's word times on EdAcc, queued after the five searches (11 Nov):** look into the
~6 s offset properly (see the QA list below) before relying on its timings anywhere.
First look (`tools/check_word_times.py`, tried on EDACC-C06): no overall shift (median
offset against the other engines -0.02 s), but 36% of its correct words sit more than 1 s
from where the others put them (others under 4%). Its aligner packs stretches of words too
tightly: about 25 words in 3.5 s at 79-82 s, then a jump to 91 s. That piece had every word
timed by Nemotron (2,890 timed, 0 filled in), so this is Nemotron's own alignment, not our
code. Separately, across the 3300 s runs, many words have **no** Nemotron time, and our
`attach_times` (`remote/nemotron_client.py`) fills them in evenly. Share filled in:
Supreme Court 52% (225 of 515 pieces more than half filled), Earnings-22 17%, EdAcc 13%,
CORAAL 6.5%. Where the times either side of a gap run backwards, the fill-in stacks every word
at one instant. The raw `ctc_timestamps` replies were not saved, so the cause has to be
read from the patterns.

**Noah's idea for the rebuild (11 Nov): a "Show normalized text" checkbox** on recording
pages and cards, ticked by default, with hover text saying what scoring ignores (capitals,
punctuation, fillers, speaker labels, cuz/because, two/2). Unticked shows the text as
written. Workable at build time with no re-runs: compute each word's scored form with
`normalize_tokens` (benchmark rule) and store only the words where it differs from simple
lowercasing (8.2% on CORAAL shard 001). Keep one slot per written word so the error
highlighting still lines up. Cards would also need the scored context in `build_site.py`.
Possible extra: in the unticked view, show set-aside lines greyed out with CORAAL's markup.

**For the deep QA pass Noah asked for (11 November)** - noticed along the way, not fixed:
- Nemotron's word times near EdAcc's read-aloud passages look off by about 6 s (median
  distance of its leaked words 6.3 s, against 0.1-2 s for the others).
- Qwen3-ForcedAligner runs on our 280 s chunks; the official toolkit aligns 180 s pieces.
- `test_gpu_watch.py` compares rounded GB figures exactly, so it fails on rounding.
- `check_public.py` runs its sign-in checks in test mode only with a blank Firebase
  config; with the real one it reports 7 false failures (use `--live` after publishing).
- Hand-written card explanations (`findings/failures/*/shortlist.csv`) and the combo-v1
  "story" answers were written against the old line-ups; check them after the rebuild.
- Parakeet's "that's the case." (PRV_se0_ag3_f_02_2 0:49) still to be heard by ear.

**Nemotron 3.5 Transcribe, the eighth engine, ran on RunPod on 8-9 November 2026.** Every
recording the line-up compares (258 arguments, Earnings-22, CORAAL, EdAcc; 730 in all) plus
an Earnings-22 clean-prompt pass, for $5.98 of a $25 credit. With 280 s pieces it came last.
Run again on whole recordings (55-min pieces, NVIDIA's set-up; 9-10 Nov, $10.35 after a
$2.35 test; $6.20 left), with a fallback to the 280 s run where a long piece loops or drops
speech (`tools/nemotron_fallback.py`, 35 of 1,098 pieces), and with numbers compared as
numbers, it is best of the four on CORAAL (13.47) and Earnings-22 (11.98), level with
Whisper and Parakeet on the Supreme Court (6.26; Qwen3 4.67), fourth on EdAcc. All in
`findings/nemotron/README.md`. Code: `pipeline/scotus_asr/remote/`
(`python -m scotus_asr.remote --help`; key in the git-ignored keys folder); cost note
`runpod-nemotron-estimate.md`. The failure searches with Nemotron added are in
`findings/with-nemotron/` (`LINEUP_EXTRA=nemotron`; the published findings are untouched):
fewest meaning changes and dialect edits of the four, most breakdowns. Sonnet judged its
5,773 cases on 10 November ($17.15): on mistakes that change the meaning it is level with
Qwen3 (3,234 against 3,194; Whisper 4,802, Parakeet 7,964), best on CORAAL, fewest flipped
meanings (`findings/with-nemotron/README.md`; compared on the four-engine searches with
`tools/judge_by_engine.py`, because adding an engine raises the search's bar for all).
**Nemotron joined the main line-up the same day** (Noah's decision, 10 November):
`tools/lineup.py` has it as the fourth main engine, the five searches were run again into
`findings/failures/`, the judge's full-v1 grew to 44,021 cases (5,571 marked "gone when
Nemotron joined", 6,667 new; `findings/judge/README.md`), every live case has a Sonnet
answer, and `findings/recordings.csv` and the benchmark tables include it. So the paper's
tables change when they are next rebuilt from findings/. Qwen 3.8 is reading the new
cases (about 33 hours from 10 Nov, `tools/run_qwen_judge.ps1`). Not in the error model.
Open: whether the headline rule becomes `standard_numbers`.

**The new evaluation page is built (10 November, evening), not online yet.**
`tools/build_spots.py` lines up the record, Nemotron, Qwen3, Whisper and Parakeet over the
same words at each live judge case in a recording whose audio may be played (Supreme
Court, EdAcc, CORAAL: 146 recordings), using the saved line-ups, and merges what the NCRA
normaliser calls identical. After Noah's first listen, every row must start and end on
the same two words and spots with a change of speaker inside are dropped (overlapping
speech made every version wrong): 3,152 spots. Then (Noah, later that night: ask about
smoothing and real disagreements, not predictable structural failures) 1,135 more are set
aside as garbled, rewritten at length, skipped, inside a breakdown or bleeped, and the
score rewards dialect edits, lost AAE features, Sonnet's smoothing labels, "Parakeet
matches the record but Qwen3 or Nemotron doesn't", flipped negations, all four engines
against the record, Sonnet's doubt and repair, and Sonnet against Qwen (the table is in
`tools/build_spots.py`). Pools: 1,225 targeted (score 3 and up; CORAAL 534, EdAcc 563,
Supreme Court 128), 200 ordinary from
the lower half, checks from `hosting/check-spots.csv` (none yet). Output in
`findings/spots/` (`spots.json` is what the page shows; `transcript-sources.json`, formerly `reveals.json`, who wrote what and
the judges' answers, is uploaded from the admin page and never goes on the site). Pages,
rules and checks rewritten (`tools/public_page/`, `hosting/firestore.rules`,
`build_public.py`, `check_public.py`, `read_ratings.py`): blind rows A-E, four answers per
row, best star, punctuation tick, typed text; answers lock after 24 hours; reveals and
tallies readable only 24 hours after one's own answer (enforced in the rules); tallies
and coverage written only by the admin page, so no shared counter; AUTH-REVIEW fixes
(token refresh and clear refusal messages, password minimum 15, admin reads on demand).
**Online since 10 November 2026, about 23:30: https://asrproject2026.pages.dev** (Cloudflare
Pages, direct upload of `public/`; `check_public.py --live` 0 failed of 26). Firebase project
`asrproject2026-faef4` on Spark, owned by asrproject2026@gmail.com (also the contact
address; Cloudflare account on the same address): email/password sign-in, Firestore nam5,
rules deployed, `config/public` (open_to_public false) and `config/access` (Noah's uid as
admin and only allowlist entry), localhost and the pages.dev address authorized. Rules
passed the stranger test (`tools/check_rules.py`, 0 failed of 22). Email addresses deleted
by 1 December 2027 at the latest (privacy page). The admin page works for Noah's account
(asrproject2026@gmail.com, uid hhJuq12q...; `config/access` had been misspelled "aceess"
until about midnight, so no answer had reached the database before then). Qwen's judge
restarted at about midnight, 10-11 November (38,806 of 44,021 answered). **Pick up here:**
the spots were rebuilt after the upload (smoothing over structure), so first upload
`public/` to Cloudflare again (project > Create deployment), then upload
`findings/spots/reveals.json` from admin.html ("Upload who wrote what");
save a few answers on the live rating page; check the 24-hour lock and reveal on Noah's own answers on 11-12 November;
Cloudflare "Fail open" (not found in Settings yet); try it on a phone; Google sign-in as a
second option before testers (needs code, a privacy line, a line in the HRPP email).
Open: a rater could delete and re-save an answer
after its reveal (needs developer tools; accepted for now, as the design says); the
Sonnet companion pass that judges whole spots (estimate the cost first, ~$5 for 1,500);
Noah still to choose the contact address, the deletion date and the password minimum.
Qwen's run was paused at 21:20 for the evening and resumed at midnight by a one-time
scheduled task (`tools/resume_qwen_judge.ps1`, which does nothing if it is already
running). A Windows update restarted the laptop at 02:35 on 11 November and stopped it at
39,206 of 44,021 answered (answers file checked: last line whole, no duplicates, all
valid). Restarted by hand on the evening of 11 November with `resume_qwen_judge.ps1`.

**The evaluation page is being redesigned** (10 November): the record, Nemotron, Qwen3,
Whisper and Parakeet for a clip, shown blind and without punctuation, each marked right /
harmless slip / changes the meaning, plus a "best" star and a "meaning depends on
punctuation" tick. No feedback while rating; answers are revealed on a profile dashboard
after 24 hours. Profile: court reporter? if not, transcriptionist? (no demographics) and a
hidden "verified by Noah" mark. Clips targeted by a "worth asking" score. Design and what
is still open: `hosting/EVALUATION-DESIGN.md`. HRPP draft (`midterm/drafts/email-hrpp-ratings.md`,
not sent) updated to match. Hosting re-checked: Cloudflare plus Firebase on the free plan.

**NCRA normaliser** (10 November): `pipeline/scotus_asr/scoring/ncra.py`, from the NCRA's
"What is an Error?" grading guide; tests in `pipeline/tests/test_ncra.py`. Keeps what the
guide counts (contractions, compounds, acronyms, the yes/no sounds "uh-huh"/"huh-uh",
which OpenAI's normaliser collapses to "huh"), removes what it doesn't (number forms,
times, "Ms."/"Miss"). Not wired into scoring yet; a rough check on 20 arguments puts every
engine 0.2-1.6 points higher than under OpenAI's rule, Parakeet most (it writes "you are"
where the record has "you're").
**Methods worth adding** (phonetic distance, rater aggregation, NLI, semantic distance,
acoustic tie-breaker): `literature/analysis-methods.md`.

**Scoring fixed 9 November 2026** (`findings/numbers/README.md`). A fourth rule,
`standard_numbers`, compares spoken and written numbers fairly for every engine. And 50 of
51 run folders held stale stored scores (Whisper's from before the 7 Nov seam clean-up:
Earnings-22 14.73 stored, 13.52 fresh); all were rescored in place
(`tools/rescore_runs.py`, old tables kept in each run's `superseded-scores-2026-11-09/`).
The paper's figures come from `findings/recordings.csv`, scored afresh, so were not
affected. The per-data-set summary tables (`tools/summarise_runs.py`) were rebuilt from the
fixed scores. The published long-skip search still reads Whisper's pre-fix omissions; it is
re-run with the next full rebuild of the searches.

**Numbers corrected 6 November 2026.** `midterm/numbers-pack.md` and `findings/` hold the
right figures. Older sections below still quote some from before the corrections (Whisper
verbatim 14.53, 15.76, 14.72, 15.07; 203 and 187; the leaderboard column; Earnings-22
12.05, 12.56, 14.13). What changed and what's left: `bug-audit-2026-11-05.md`.

**Going public is the plan (6 November 2026), not done yet; everything is still private.**
Before then: listen to a sample of the serious clips, re-decode the stripped and vanished
chunks on the GPU once Qwen finishes, and choose where it lives. Credits and page bugs are
fixed. Qwen's partial answers are kept off the pages by `SHOW_QWEN = False` in
`tools/build_site.py` (the one place they enter: `judged()`), so a full rebuild is safe now;
turn it on once Qwen has read every case.

**The website and the four whole-recording pages were rebuilt and republished on 7 November
2026**, same links, on the `-reread` runs and Sonnet's complete answers, Qwen left out. Every
card was cut again from the current runs. New page `ai.html`, "How AI was used", linked from
every page's bar and foot and summarised on the front page. Also fixed: misquoted
`engine_wrote` (display, and the finder for its next run), rows with no real time shown as
unknown with no clip, the data page's wording, CORAAL speaker labels. The recording pages now
have audio for 24 arguments (29.2 h), all 76 EdAcc calls and 51 CORAAL interviews (33.2 h).
What's left: `bug-audit-2026-11-05.md`.

**Later on 7 November the site was republished again** (same link; the recording pages
unchanged): the error-model sections say it was re-fitted on the repaired runs and holds
without Parakeet (figures read from `findings/error-model/`; the Supreme Court bars are still
the 23 October three-engine fit by term, which was not re-fitted), and each data-set page
now counts Sonnet's "opposite" answers per engine and how often it doubts the reference
(Earnings-22 27%, the others 1-3%), computed in `build_site.py` from the judge files.

Everything below is committed and pushed to
`github.com/nono638/scotus-asr-capstone`.

> **The capstone is the ASR work only (decided with Professor Hagstrom, 16 Oct
> 2026).** The 12 October idea of moving the main question to steno is dropped for
> the capstone. Beam search (`steno-plan.md`) carries on as a personal project
> outside it, on the work laptop.
>
> **Deadlines (from the syllabus, read 15 Oct 2026).** Midterm draft and code
> walkthrough due 28 October, **moved to 8 November** (the user, 27 Oct): 10-12 pages covering the introduction with a literature
> review, methods, and preliminary results. Final paper due 13 December: 15-20 pages,
> Quarto with a rendered PDF preferred, plus a link to a repository with all code and
> data. Presentation of 10-15 minutes the week of 14 December, pitched at peers and
> non-technical managers. Grade: proposal 10%, midterm 10%, final paper 60%,
> presentation 20%. The syllabus itself is in the top folder, kept out of git.
>
> **The proposal as submitted** is the PDF "_Same Room, Same Problems_ ..." in the
> top folder, kept out of git: a five-page essay in the first person, written from
> a court reporter's side, with no section headings and no citations. It is not
> `proposal/proposal.md`, which is an earlier, more technical draft. The midterm
> builds on the submitted one. What it promised: CORAAL, bankruptcy hearings if
> time permits, a website pairing the audio with the record and the machines, the
> drop-in tool with notes on normalising transcripts, fine-tuning Qwen3 (expected
> gain under 1%), and more work on speaker identification, which nothing here
> measures yet.
>
> **The midterm (8 November 2026).** The paper is `midterm/draft.md`, built into a PDF
> by `midterm/make_pdf.py` (12-point, single-spaced, about 13 pages plus references).
> It was written in conversation: Noah answered questions and made the decisions, Claude
> drafted the text and checked every number against `findings/`. The paper's AI-use
> statement says this, and says what the language models did in the analysis. Noah
> arranges the code walkthrough with the professor himself.


---

# Moved on 7 December 2026: the sections written in October 2026

## The state of it in one paragraph

Seven speech recognition models have been run over the 61 arguments of October
Term 2017 and scored three ways against the certified transcript. Two faults in
this project's own measuring were found and fixed in September, and everything
was re-scored. In October a word-by-word comparison of all seven models was added
(`findings/crowd/`): which words every model hears, which they all miss, whether a
vote among them helps, and where they agree with each other against the record.
The notebook at `notebooks/first-look.ipynb` is the short write-up. What is
missing is not more models - it is a human baseline, and listening to the short
lists the comparisons produced.

## A general tool, not only a Supreme Court one (16 October 2026)

Part of the project is now a general ASR bench: any corpus with a reference,
any set of models, the same scoring and the same word-by-word comparison.
`project-overview.md` says why; `pipeline/README.md` ("Other corpora") says how.

- **Corpora are adapters** in `pipeline/scotus_asr/corpora/`: each one downloads
  its data, lists its recordings and reads its reference into speaker turns.
  The Supreme Court is one of them, wrapped round the old code, so its numbers
  do not move. Shared parts: a resuming downloader, a safe unpacker, NIST
  STM/CTM readers and writers, an index with Lhotse's field names.
- **A settings file per corpus serves every model**: `--config config/qwen3.yaml
  --config config/corpora/edacc.yaml`. `--limit N` tries the first N.
- **The comparison takes any models.** `tools/crowd.py` with no arguments is the
  seven, unchanged (`pipeline/config/model-sets/scotus-seven.yaml`). `--set`,
  `--runs-dir` (every engine in a folder) or `--model Name=run` for anything else.
  Thresholds are written for n models and give the old numbers at seven. It
  writes `runs-used.csv` so a table says which runs made it.
- **EdAcc is the first other corpus** (video calls, many second-language
  speakers; `D:/asr-corpora/edacc/`, outside the repo). Its reference is upper
  case without punctuation, so only the `standard` rule is fair there - the
  verbatim rule reads about 96% and means nothing. Five engines on the whole test
  split (40 conversations, 18.2 hours, 157,504 reference words), results in
  `findings/edacc/`:

  | Engine | Error rate | Speed (x real time) |
  |---|---|---|
  | Qwen3 | **11.7%** (4.4% on the Supreme Court) | 6.9 |
  | Parakeet | 13.4% | 32.9 |
  | Whisper | 14.5% | 20.4 |
  | Canary | 16.5% | 20.4 |
  | commercial engine shipped with EdAcc (`company.ctm`) | 17.5% | - |
  | Granite | 18.5% | 4.9 |

  Qwen3 beat the commercial engine on all 40 conversations. 6.1% of the words
  were written by none of the five; the engines share most of their misses (80-84%
  of Qwen3's, a little more than on the Supreme Court); and a vote of all five
  (12.2%) is worse than Qwen3 alone. Voxtral and Granite Plus were dropped:
  slow, and not good enough on the Supreme Court to be worth it.
  Surprise: the conversations labelled all first-language English were not the
  easiest for Qwen3 (12.9%, against 11.4% for all second-language), but the labels
  are unreliable and two hard L1 conversations (C52, C45) carry that. Engines also
  add the most words there, which may mean the reference skipped crosstalk: worth
  a listen.
- **New corpora get three engines by default: Qwen3, Whisper and Parakeet**
  (decided 16 October 2026). The rest are backfilled only if a result calls for
  them; a fixed `--run-id run-<corpus>-<engine>` makes that one command. The
  commands are in `pipeline/README.md` ("Other corpora").
- **Which words go wrong: a first model** (16 October 2026, `findings/error-model/`).
  A logistic regression of every word for every engine on the conditions around it.
  The conditions explain about 38 times as much as the engine on the Supreme Court
  (McFadden R-squared 0.226 against 0.006), about 9 times on EdAcc (0.062 against
  0.007). Odds of an error: 5.5 times for the first word after a speaker change, 6.4
  near a reporter's dash, 14.8 for a legal term, 5.0 for a name; worst engine against
  best, 2.6. This is H2 in `heilmeier-notes.md`, and the core result for the midterm.
- **Next: a bring-your-own-data application** (planned 16 October 2026): your own
  audio and transcript in, engines of your choice, scores and error kinds out, with a
  gallery and an evaluation site later. Phased; the plan and progress are in
  `app-roadmap.md`. Phase 0 (groundwork) is done.
- **A rough preliminary website** (18 October 2026), private:
  https://claude.ai/artifact/3Q9MW1VB1ZgMNPPkLsTELX. One page - findings, Figure 1,
  how much of each term is done, a first gallery of passages no engine got, the tool's
  roadmap, the queue. Not polished on purpose. Rebuilt from `findings/` and the queue by
  `tools/build_site.py` into `site/`, then republished to the same link (the
  `asr-work` skill does this after each batch).
- **The website rebuilt from shared widgets** (19 October 2026, same link). The
  opening states the flip; Figure 1 is interactive (switch rules, filter by term,
  hover, click a dot to hear the 12 seconds where Qwen3 and Whisper disagree most -
  `tools/flip_clips.py`, `findings/flip/listen-windows.csv`); the coverage grid and
  the error model respond too; 14 passages play at 5, 10 or 20 seconds with the words
  lit (8 no engine or one engine got, 6 invented words). Built from `web/widget/`, which
  the listening bench's builder now shares (it rebuilds the same 200 spots; the live
  bench was left as it is, holding the labels). `tools/check_page.py` checks either page
  in Edge before publishing. Clips (35 MB) are cut again, not kept in git.
- **CORAAL onboarded** (19 October): Rochester and Princeville, 51 interviews, 27 hours,
  in `D:/asr-corpora/coraal/`; read through a general `references/timed_table.py`.
  Queued after EdAcc dev. A two-interview Qwen3 trial scored 6.4% and 7.5% (benchmark).
  `datasets/coraal.md` and `datasets/earnings22.md` hold the scouting.
- **CORAAL, all 271 interviews, three engines** (finished 25 October, 01:08): the five
  other parts (ATL, DCA, DTA, LES, VLD; 157 interviews) added to ROC, PRV and DCB. No
  failed recordings. Standard-rule medians by part run from ROC (Parakeet and Qwen3 7.3%,
  Whisper 10.7%) to PRV (Qwen3 20.5%, Parakeet 19.0%, Whisper 25.1%); Qwen3 is 14.2% on
  all 271. Worst is DCA_se1_ag4_m_02_1 (39.1% Qwen3), whose record leaves speech out.
  Worth a look: Qwen3 quietly skips seven short stretches on DTA_se2_ag3_f_01_1
  (210 words, e.g. a question at about 1205 s), a "skips" example. The four failure
  searches were last run before these parts, so CORAAL's share of them will grow when
  re-run. The queue is empty: every row is done or on hold.
- **A fifth failure search: breakdowns** (25 October, `findings/failures/breakdown/`,
  `tools/find_breakdowns.py`): 30 s+ with nothing written (empty chunks, Parakeet's
  stall), loops, and text that isn't speech (Hangul, Cyrillic, "Thanks for watching!").
  155 cases: 23 blackouts, 42 loops, 90 artifacts; Granite on EdAcc worst (10 empty
  chunks, 18 loops). Finds every known breakdown; DCB_se1_ag2_f_02_1's "empty chunk" is
  really words timed two minutes late. `per-recording.csv` gives each recording's broken
  share. Not on the website yet. The four other searches now cover all 271 CORAAL
  interviews: meaning 24,410 candidates in all (CORAAL 10,247), edits 4,506, invented
  735, skips 764.
- **Earnings-22, all 125 calls, three engines** (finished 23 October,
  `findings/earnings22/`). Benchmark rule: Qwen3 11.34%, Parakeet 11.79% (after its
  full-stop fix), Whisper 12.42%. Qwen3 is worst on the Asian calls (19.3%) only
  because of three interpreted Korean calls (Hangul against an English-only reference,
  and one kept loop on 4481766); without them it is first there too. Whisper keeps
  9% of the restarts the transcribers wrote. Two Qwen3 loops were kept (MP3-A chunk
  11, 4481766 chunk 8): re-run or report as Qwen3 errors is still to decide.
- **Two human references for the same calls** (1 November, `tools/subset10_two_refs.py`,
  `findings/earnings22/subset10-two-references.csv`). Earnings-22's Subset 10 (10 calls,
  11.1 h) has a verbatim and a cleaned-up reference. Fillers kept, punctuation and capitals
  ignored: the two humans differ by 13.4% (the clean one leaves out 9.6% of the verbatim
  words). Whisper is 7.1% from the clean one and 13.0% from the verbatim one; Parakeet 9.8%
  from verbatim and 15.4% from clean; Qwen3 in between (10.0% clean, 11.3% verbatim) and,
  with fillers removed, closer to verbatim: it drops "uh" but keeps restarts. Whisper is
  closer to the clean transcriber on all 10 calls, Parakeet closer to the verbatim one on 9.
  Whisper's figures match McNamara et al. 2024's OpenAI engine (13.1% and 6.4%).
- **Invented words** (19 October, `findings/invented-words/`): of 76,106 added words,
  990 fall on quiet audio; 532 are Whisper writing speaker names into pauses (489 in
  OT2010); 48 are real words inside an argument. 30 clearest listed for the bench.
- **Interesting failures first** (19-20 October; the user's direction: names, speaker
  labels and capitals are dull, show where ASR fails in a way that matters). Four kinds,
  found the same way on all three data sets, in `findings/failures/` (one README there
  for the shared format; one finder each: `tools/find_meaning_changes.py`,
  `find_invented_words.py`, `find_edits.py`, `find_skips.py`, all reading
  `tools/lineup.py`, which lines every engine up against every reference and caches it):
  - meaning changes - a lost or added "not" runs 0.25-0.49 an hour per engine on the
    Supreme Court, 0.33-0.48 on Earnings-22, about 2-3 on EdAcc and CORAAL; most "other
    word" swaps are plain mishearings (an upper bound);
  - invented words - 0.05 an hour on the Supreme Court, 0.17 EdAcc, 0.38 CORAAL, about 1
    on Earnings-22 (where a reference that leaves speech out inflates it);
  - the engine edits the speaker - on CORAAL every engine rewrites African American
    English grammar as standard English (Whisper most: 35% of "they working", 36% of
    habitual be; "she help" becomes "she helped" about half the time); Whisper keeps 6% of
    the Supreme Court's restarts, Qwen3 70%;
  - silent skips - Parakeet dropped clear one-speaker speech about 1.5 times an hour
    everywhere (474 on the Supreme Court, up to 186 words). That was its decoder stall
    (Parakeet bullet below); since the re-read it is about 0.5 an hour (157 on the
    Supreme Court, none over 22 words), still the most of the three except on CORAAL,
    where Whisper skips more. Whisper's long skips all cross speakers.
  116 shortlisted cases, read by a machine judge, none heard yet - the next listening job.
  (23 October: all four searches re-run on Parakeet's re-read transcripts and all 125
  Earnings-22 calls; the 21 Parakeet skip cards were fixed by the re-read and came out.)
- **An LLM judge on the failure cases** (23 October, `findings/judge/`,
  `tools/judge_failures.py`): Gemma 4 26B through Ollama on 40 fixed cases (20 shortlist,
  16 random, 4 controls), asked whether the meaning changed or flipped, how much it
  matters, whether the rule was right, which version was said (blind), which engine keeps
  the meaning, and what the rules missed. Shown the rule's evidence, it repeated it even
  over two identical texts, so the rule now gets its own request (prompt 0.2; controls 16
  of 16). A minute of context is enough for 31 of 36 verdicts. Good on negations,
  numbers, invented phrases and restarts; can't judge "would a reader notice". Found
  things the rules miss: "done did" → "didn't do it" (meaning search skips differences
  over 3 words), possessive "they" → "their", and a Supreme Court "Thank you." wrongly
  called invented.
  24-25 October: prompt 0.3 (tested blind against 0.2), then seven judges on the same 40
  cases: Haiku 5.5 and Sonnet 5.5 through the API (key in the git-ignored keys folder),
  Gemma 4 26B and 31B and Qwen 3.8 27B on the card. Sonnet is the best overall, at $3.35
  for the 40; Qwen 3.8 is the best local judge; every judge matches Claude's meaning
  verdict 67-81% of the time. Write-up: `notebooks/llm-judge.ipynb`.
- **Both judges finished** (3 November). Sonnet has read all 37,261 places in full-v1;
  Qwen 3.8 read the 19,111 it was aimed at (23,468 in all). Same label on 80% of the
  cases both read, Qwen agrees with 84% of Sonnet's serious cases and 91% of its
  reversals (`notebooks/findings.ipynb`, re-run that day). Run GPU jobs on the 330 W
  charger: on USB-C the card ran 3-4 times slower. What's left for the judges, such as
  asking Qwen twice with temperature on: `future-work-llm-judge.md`. **Started again
  4 November, 01:32:** Qwen is reading the other 13,793 cases, 500 at a time in random
  order, about 21 s a case, so about 3.4 days. `tools/run_qwen_judge.ps1` runs it in its
  own window (close the window to stop; run it again to carry on); the log is
  `D:/scotus-corpus/experiments/judge/qwen-full-v1.log`. **Finished 9 November, 18:12**:
  37,351 of 37,354 cases (3 dropped by the repair), all valid; same label as Sonnet 69.9%,
  same "matters / doesn't" call 89.6% (`findings/judge/README.md`).
- **Clips on the data page's serious rows** (5 November, same link). `tools/build_row_clips.py`:
  2,599 rows (Sonnet's opposite or severity 3-4, not Earnings-22) have a Play button, about
  17 s around the error, plus a box to show only those rows. The clips are joined into 10
  Ogg Opus files at 24 kbps (105.5 MB), since the host allows 511 files a page and 15 MB a
  file; `data/row-clips.json` says where each case is. Run it after `build_data.py`. Not
  heard yet. Two things found on the way:
  - `errors.csv` had doubled line endings, so in the browser every row's id began with a
    line break and the page counted 37,416 rows (37,415 is right). Fixed in `build_data.py`.
  - **13 CORAAL rows have no real time** (11 "ain't", 2 "finna", in the edits search): they
    start at 0 and end far into the recording. Two are in the serious set (f08874, f15905)
    and get no clip. Still to do: find out why the search lost their place, and whether
    the judges were shown the wrong text for them. (Answered by the audit: 25 rows, a
    fallback to time 0 in `find_edits.py`, fixed 6 November. After the rebuild only 5 rows
    have no real time, all "gone after the repair"; the data page shows them as unknown.)
  - **Links between artifacts must be letters, digits and hyphens after the `#`.** claude.ai
    passes only a plain `#name` to the page, never `.`, `@`, `=` or a query string, so every
    link into a recording opened the list, and the whole-recording pages' menu links to the
    site's pages landed on its home page. Now `#r-<data set>-<seconds>-<recording>` (in the
    name `-` is written `-h`, `_` is `-u`) and `#go-data`; `site.js` and `explorer.js` must
    agree on this. Fixed 5 November.
  - **Stronger error highlights, on the record and the engines alike** (5 November; the
    user found the old tint and thin wavy line nearly invisible, on an engine's line above
    all). Now a yellow highlighter for any difference, bright yellow where every engine
    differs, and a bold solid colour for the errors the searches found (`--mark*` and
    `--e-*` in `tokens.css`, separate from the charts' `--k-*`). An engine's dropped word
    still has nothing to highlight on its own line; it shows on the record's only.
  - **"Every engine missed this" was wrong for words the scoring drops.** `build_explorer.py`
    counted any record word with no match, and "um", "--" and merged pieces ("a way" scored
    as "away") can never match, so they claimed every engine. Fixed; the built transcript
    files were corrected from the real alignment, leaving 235,449 such words of 441,385.
    Only this highlight used the count, so no result or table changes.
  - **One error painted every word timed inside its span,** up to 9,687 words, which the
    stronger colours made obvious. `explorer.js` now marks only the words the case quotes.
- **Bug audit, 5 November: `bug-audit-2026-11-05.md`.** Not fixed yet, and it changes numbers
  the site and the midterm quote: Whisper's verbatim 14.53 is really 14.01, the site shows
  Parakeet from before its fix, "benchmark rule" means two rules, and the aligner stripped
  punctuation from some Qwen3 and Voxtral chunks (needs a GPU re-decode). Read it before
  quoting a figure.
- **The website reworked** (29 October, same link), after the user's list of what was
  wrong (memory note `pages-need-rework`):
  - Cards play about 15 and 30 seconds, each edge moved up to 5 s to fall between
    sentences (`clips.snap_window`); buttons say the real length, the longer one shows
    more text, the record's words are timed and its passage marked.
  - Each data-set page: a link to the data set, the big picture (error rate per engine,
    rule counts per hour), a box on who wrote the reference with checked links
    (`SOURCES` in `build_site.py`), then five sections by what an error does to a
    reader (says the opposite, gets a fact wrong, adds words, leaves out, rewrites),
    filled from the shortlists and then from Sonnet's judged cases. Preliminary.
  - Gone from the Supreme Court page: Figure 1, the rule switch, the seven-engine table
    (the user finds ASR-against-reporter scoring unsurprising).
  - New `compare.html` and `data.html`: `tools/build_data.py` writes `site/data/`
    (git-ignored): `errors.csv` (every case, 37,415 rows, with both judges' answers),
    `recordings.csv` (every recording x engine, 2,342 rows, error rates counted from
    the same line-ups as the failure searches) and the smaller tables in six bundles.
  - The whole-recording pages are now one artifact per data set (URLs in
    `tools/explorer_page/published.json`), audio as Opus at 14 kbps, every found error
    highlighted by section, player controls and keys (Space, arrows, J/K for errors),
    and `#r-<data set>-<seconds>-<recording>` opens a recording at a moment.
    Supreme Court https://claude.ai/artifact/3pzYvWbX1WtcdLqqycpPQS (258 arguments, audio
    for 20, 24.6 h); EdAcc https://claude.ai/artifact/Tkzb4Nj8s7hyqTGUS8D9E7 (76, audio
    for all since 6 November, 35.6 h; `BUDGET_MB` went from 215 to 245, so the next rebuild
    of the other two also picks a little more audio); CORAAL https://claude.ai/artifact/UmA8KeREAGjcBPok4pjMZr (271, audio
    for 46, 28.6 h); Earnings-22 https://claude.ai/artifact/M5Q1JCD8EWz9wwr8FMMkXa (125,
    text only). The old single explorer below (CK7C...) is superseded and no longer linked.
    More audio, if wanted (measured 6 November, not started): Supreme Court in full would be
    2.0 GB and CORAAL 1.0 GB against 256 MB a page. Options: play Supreme Court from
    supremecourt.gov (its server allows seeking; whether claude.ai allows it needs a small
    test page); or keep only 10 s either side of errors (Supreme Court, every case, 146 MB;
    CORAAL, all but plain differences, 131 MB), with the player skipping the gaps; or split
    into about 14 pages. A full `build_explorer.py` run reads the judges through
    `build_site.judged()`, so `SHOW_QWEN` keeps Qwen's unfinished answers out of it too
    (rebuilt that way on 7 November).
- **The recording explorer** (23 October, https://claude.ai/artifact/CK7CSqhV8e97d2YnUmCk4c,
  linked from the site's top bar as "Every recording"). Pick any of the 573 recordings,
  then read the reference beside every engine 30 seconds at a time (differences marked),
  see its error rates, its failure cases and every file behind it, and listen with the
  words lit up. A data page shows all 195 findings CSVs as tables. Built by
  `tools/build_explorer.py` into `explorer/` (ignored by git apart from `index.html`);
  checked by `tools/check_explorer.py`. Limits of the host shape it: 256 MB and 511
  files a page, at most 64 MB a publish, no compressed files (the transcripts are gzip
  written as base64 text) and no audio from other sites. So only 14 recordings (about 8
  hours) have full audio on the page; Earnings-22 has none (no licence). On the 5090
  laptop, `python tools/explore_local.py` serves the same page with every recording's
  audio and opens any file behind it. Room is left for about 7 more hours of audio.
- **The website is now four pages from one template** (20 October, same link): a front
  page and one page per data set (`site/scotus.html`, `edacc.html`, `coraal.html`), each
  leading with the four kinds as cards to hear, then error rates, then the data set's own
  extras (Figure 1 and the error model on the Supreme Court), then progress. Template
  `tools/site_page/dataset.html`; per-data-set wording in `DATASETS` in
  `tools/build_site.py`. EdAcc and CORAAL error rates by part in
  `findings/<corpus>/engines-by-part.csv` (`summarise_runs.py --index`). On Princeville,
  Parakeet (19.9% since its full-stop fix, 20.5% before) edges Qwen3 (20.7%) - the
  first place Qwen3 is not first. Since the fix it also edges Qwen3 on Rochester and
  Princeville together (14.03% against 14.39%).
- **The ASR queue, replenished 18 October**: EdAcc's 36 dev recordings for five
  engines, then the twelve Supreme Court terms not yet done (2011-2016, 2018-2020,
  2022-2024) for Parakeet, Whisper and Qwen3 - about 165 GPU hours. OT2020 (argued by
  telephone, almost no crosstalk) first; the rest spread across the years. A queue row
  can now name several settings files, so any corpus with a config can be queued.
- **Parakeet stops writing after a full stop** (23 October 2026, `findings/parakeet-stall/`).
  Parakeet's long blank stretches over clear speech (up to 154 s; 319 minutes over the
  Supreme Court runs, 3.4% of the Earnings-22 audio) are a decoder stall, not the model
  failing to hear. 98% start right after a word ending a sentence, against 6% of its
  words overall. The decoder gets stuck, and in our 300-second chunks only the next
  chunk reset it. Others report the same in NVIDIA's own NeMo, so it is the model, but
  a pipeline can avoid it. The fix: decode every blank stretch of 4+ seconds again on
  its own (from [dekho-suno-jaano PR #234](https://github.com/m2moiz/dekho-suno-jaano/pull/234)).
  On the worst recording from each data set, Parakeet's error rate fell from 7.6% to 5.6%
  (Supreme Court), 9.4% to 8.0% (Earnings-22), 8.4% to 4.1% (CORAAL) and 28.1% to 26.1%
  (EdAcc). Shorter chunks were tested and are not the answer.
  **The re-read has been applied to every existing Parakeet transcript** (same day,
  `tools/reread_parakeet_gaps.py`, into new `run-*-parakeet-reread` folders; the old
  runs are untouched). Standard rule, every recording: Supreme Court 7.24% to 6.18%,
  Earnings-22 14.47% to 12.56%, CORAAL 12.45% to 12.11%, EdAcc 13.25% to 12.92%;
  111,036 words brought back, 665 of 760 recordings better and 10 worse. Parakeet is
  now worst of the three on 100 of 258 arguments on the benchmark rule (205 before) and
  second in OT2021 and OT2025. Two side effects are written up: Korean calls with an
  interpreter get worse, and Parakeet's habit of stamping a stock phrase ("a very
  important thing") on one instant shows up a little more. The tools, the flip, the
  error model and the website now read the `-reread` runs. **Still on the old Parakeet
  run:** the seven-engine OT2017 analyses (the table below, `findings/crowd/`, the
  seven-engine error model, the listening bench), because the bench's labels are tied
  to that set.

## The numbers, so you do not have to go looking

61 arguments, all seven models, after both September corrections and the
October scoring fixes (see "The scoring was inventing differences" below).

| model | params | benchmark rule (leaderboard) | benchmark rule | verbatim rule | times worse | speed |
|---|---|---|---|---|---|---|
| Qwen3-ASR | 1.7B | 4.90% | **4.44%** | 15.55% | 3.5x | 4.6x\* |
| Whisper large-v3 | 1.55B | 6.16% | 5.71% | **14.53%** | 2.5x | 18.2x |
| Voxtral Mini 3B | 4.7B | 6.62% | 6.12% | 15.71% | 2.6x | 7.1x |
| Granite 4.1 2B Plus | 2.3B | 7.03% | 6.42% | 29.05%† | 4.5x | 1.6x |
| Canary-1b-v2 | 0.98B | 7.19% | 6.68% | 16.12% | 2.4x | 35.3x\* |
| Parakeet TDT | 0.6B | 7.39% | 6.94% | 18.18% | 2.6x | 47.0x |
| Granite 4.1 2B | 2.3B | 8.38% | 7.84% | 17.21% | 2.2x | 7.9x |

Parakeet here is from before its full-stop fix. After it (`run-20260924-064733-reread`):
6.22%, **5.77%**, 17.18%, 3.0x, 42.7x with the re-read - third on the benchmark rule,
just behind Whisper, and fifth verbatim.

Also in `findings/final-seven-model-results.csv`. Each figure is the mean of the
61 per-case rates. "Leaderboard" is the benchmark rule exactly as leaderboards
compute it, quirks included, for comparing with published numbers; the other
two columns use the October fixes, and "times worse" compares those two.

\* Measured before the GPU memory fix of 21 September, while the card was quietly
paging; probably too low, Qwen3's most of all. Error rates are unaffected.
† IBM removed punctuation and capitalisation from this model on purpose, so this
measures that decision rather than its hearing.

**The claim to lead with** is the gap, not the ordering: every model is two to
four and a half times worse scored as a record than scored the way benchmarks score, and the
model that wins the benchmark rule by the widest margin has one of the widest
gaps. A leaderboard still recommends the wrong model for this work.

**The claim not to lead with any more.** An earlier version said benchmark rank
and verbatim rank are close to unrelated. Much of that turned out to be one of
our own faults. Among the six models that punctuate the rank correlation is +0.89.

## Seven sets of ears (October 2026)

`tools/crowd.py`, results in `findings/crowd/`, write-up in the notebook.

- **87% of the official words are heard by all seven models; 1.6% by none.** That
  1.6% is a floor no combination of these models can get under. Qwen3 alone misses
  3.6%.
- **A vote does not beat the best model.** Built without looking at the official
  transcript, and once with each model as the pivot, the vote scores 5.0% to 6.4%:
  better than most of the models alone, never as good as Qwen3's 4.5%. The vote
  fixes wrong and added words but leaves out about 10,000 more words than Qwen3
  does: repeated words and second speakers that most models drop. Qwen3 and
  Granite Plus each get over 13,000 words right where most of the others are
  wrong, and the majority overrules them.
- **The models share their mistakes.** Every pair misses the same words 8 to 15
  times more often than chance would give - most of all Whisper and Voxtral, which
  shares Whisper's encoder. Seven models are not seven independent ears.
- **The hard words are crosstalk.** Words the models split over or all miss sit
  next to the reporter's interruption dash more than half the time, against 9% for
  ordinary words, and 81% of the 1,587 hard passages do. The reporter wrote both
  voices; the machines kept one.
- **Where six or more models agree against the record, plain mishearing is rare.**
  A hand read of 157 random flagged spots (`flagged-spots-review.md`) found about
  47 overlapping speech, 36 disfluencies the record keeps, 35 not real differences
  at all, 13 names and legal terms, 18 small words that need an ear, and only about
  6 clear mishearings of clear speech. That was text only - nobody listened yet.

## The scoring was inventing differences (12 October 2026)

A small web page showing flagged spots with their audio made the labels look
wrong, so 157 random spots were read by hand (`flagged-spots-review.md`). Two
problems came out of it.

- **The comparison counted differences nobody could hear.** Whisper's normaliser
  deletes anything in parentheses ("3553(e)" lost its "e"), turns every 's into
  "is" ("Vogt's" became "vogt is"), and splits hyphenated words; the engines'
  word timings split "U.S." into "U" and ".S.". Fixed in
  `pipeline/scotus_asr/scoring/harmonise.py`, tested with real spots in
  `pipeline/tests/test_harmonise.py`. Every model went down by 0.4 to 0.6 points
  on the benchmark rule; no rank changed. 592 of the 1,337 "machines add words"
  spots were lone subsection letters; that list is now 372.
- **The sorting named which rule fired first, not what happened.** `crowd.py` now
  gives every spot two labels - what happened in the speech, and what the
  machines did - from checks that all run, picked in a fixed order. Spots no
  check claims ("other", 819 of them) go to a language model,
  `tools/judge_spots.py`, which says what kind of difference and why, never who
  is right. The judge is Gemma 4 31B, run locally through Ollama: a mid-sized
  open model, not a frontier one, reading text only. Its labels are in
  `findings/crowd/judge.csv`; for the hard passages it sees all seven models'
  versions (the first run showed it only Qwen3's and was redone). It is held to
  the same terms as a person on the listening page - the same nine descriptions,
  and as many kinds as fit, each primary or secondary - because the labels should
  follow what a person hears, and the judge should follow the labels.

The rule-based labels have not yet been checked against labels made by ear. The
overlap check in particular may be too generous: it calls about half the
"record has it" spots overlap, where the hand read found about a third.

## A local LLM fixing the formatting (October 2026)

`tools/llm_format.py`, results in `findings/llm-format/`, write-up in
`notebooks/llm-formatting.ipynb`. Gemma 4 31B through Ollama reformatted every
model's transcript of 15 arguments three ways: formatting only with the words
locked in code; plus removing doubled words and obvious mishearings; and a
conservative proofread.

- **Formatting alone helps every model, without changing a word.** Qwen3 goes
  from 15.70% to 13.48% verbatim - past Whisper, raw (14.70%) or formatted
  (13.92%). Granite Plus goes from 29.28% to 17.43%. Most of it is the
  reporter's "--" dash, which no speech model writes.
- **It holds on all 61 arguments** (run overnight 13 October, step 1, Qwen3
  only; `findings/llm-format/*-gemma4-31b-all.csv`). Qwen3 goes from 15.88% to
  13.45% verbatim, against raw Whisper's 14.75%. Formatting helped in 60 of 61
  arguments (the exception, 16-476, got 0.26 points worse) and put Qwen3 ahead of
  raw Whisper in 54. On the 46 arguments the 15-argument run never saw: 15.94%
  to 13.45%, the same gain. Standard rule: 4.90% to 4.53%. The formatted
  transcripts are on `D:/scotus-corpus/experiments/llm-format/`, outside the repo.
- **Letting the LLM change words helps some models and hurts others.** It helps
  Whisper, Voxtral, Canary and Granite a little, mostly by cutting stray junk
  words; it hurts Qwen3 and Parakeet, because it deletes repetitions the record
  keeps ("for -- for -- for years"). The best two results tie: Qwen3 formatted
  only (13.48%) and Whisper with light fixes (13.44%).
- **The formatting penalty** (verbatim minus the words-only rule) shrinks to
  about 7.7 to 9.4 points for every model. The rest needs the audio.
- **What the word-changing steps fixed and broke** (sorted by hand in October,
  not saved as a table). Fixed: misheard names and legal terms - "comedy" to
  comity, "council" to counsel, Breyer, Freytag, Blackledge, AEDPA, de minimis -
  and Whisper's stray junk words. Broke: repetitions the record keeps (3,877 at
  step 2), short words smoothed away ("is it there is" to "there is"), and at
  step 3 the speakers' grammar ("is" to "are"). Never fixed: words the speech
  model left out, mostly crosstalk. Across all seven models step 2 added about
  900 errors and step 3 removed about 300.
- **The "versus" line in the step 2 and 3 prompts backfired.** The LLM also
  rewrote spoken "Loving against Virginia" as "versus", and once "Bandemer and
  Vieth" as "Bandemer versus Vieth": about 126 words broken against 104 fixed.
  Drop it on any re-run.


---

# Moved on 7 December 2026: the old table of which file answers which question

The current version is in `README.md`.

## Where each kind of finding is written down

| Question | File |
|---|---|
| What are the seven models, and how is each used here? | `model-usage-notes.md` |
| What are the results, and which run produced them? | `findings/README.md` and the CSVs beside it |
| How do I run the pipeline and the tools? | `pipeline/README.md` |
| Why does the project exist, what is being measured? | `project-overview.md` |
| The eight questions the professor wants the proposal to answer | `heilmeier-summary.md` (short), `heilmeier-notes.md` (everything) |
| What do court transcription vendors claim? | `vendor-claims.md` |
| Can you get the audio of an FTR-recorded hearing? | `court-audio-access.md` |
| What did the scoping work in September assume? | `scoping-report.md` (a dated record) |
| Why did the laptop crash, and what stops it? | the GPU section at the end of `model-usage-notes.md` |
| The findings: which rules are right, serious errors per hour beside the error rate, doubt about the "true" transcript, the two judges (30 Oct, Sonnet on every case) | `notebooks/findings.ipynb` |
| The first write-up (seven engines, Supreme Court only, 13 Oct) | `notebooks/first-look.ipynb` |
| Can a local LLM fix the formatting? | `notebooks/llm-formatting.ipynb` |
| Can a language model judge the failure cases? | `notebooks/llm-judge.ipynb` |
| What are the flagged spots really, and how are they sorted? | `flagged-spots-review.md` |
| Which differences does the scoring forgive, and why? | `pipeline/scotus_asr/scoring/harmonise.py` |
| How to run a language model on this card safely | the Ollama paragraph at the end of `model-usage-notes.md` |
| How would the models do on accented or unclear speech? (started: EdAcc) | `future-work-harder-speech.md` |
| What to look for with the LLM judge: inversions, a trust map, who's right, how much needs an LLM | `future-work-llm-judge.md` |
| How to run over another corpus, or compare any set of models | `pipeline/README.md` ("Other corpora"), `pipeline/scotus_asr/corpora/`, `pipeline/scotus_asr/model_sets.py` |
| ASR, beam search, or both? The options taken to the professor, and what he said | the notes of the 15 October meeting (kept out of git; on disk only) |
| Do vendors overstate accuracy off the record? Did lawyers go back to stenographers? | `digital-reporting-claims.md` (17 Oct: FTR's homepage says 98%; no documented regret wave) |
| Does the winner change with the scoring rule, argument by argument? (Figure 1) | `findings/flip/` (`tools/flip.py`) |
| Does the error model hold in every term? | `findings/error-model/three-engines-by-term/` |
| The numbers for the midterm's results section | `midterm/numbers-pack.md` |
| The midterm's methods, as an outline with every number's file | `midterm/methods-outline.md`; hours and the record fixes in `findings/corpus/` (`tools/corpus_table.py`) |
| The website, and how it is rebuilt | `site/` (`tools/build_data.py`, then `tools/build_site.py`, then `tools/build_public.py`); public at https://asrproject2026.pages.dev (the old private preview was https://claude.ai/artifact/3Q9MW1VB1ZgMNPPkLsTELX) |
| What Noah has decided about the website, and why (read before changing the site; add an entry for each new decision) | `site-decisions.md` |
| What runs when I say "do some ASR work" | `pipeline/overnight-queue.csv`; `overnight_watch.py --queue` for progress |
| The plan for the next session (paste it in plan mode) | `next-session-plan.md` (carried out 18-19 Oct) |
| CORAAL and Earnings-22: size, licence, format, how others scored them | `datasets/coraal.md`, `datasets/earnings22.md` |
| One recording at a time: transcripts side by side, errors highlighted, its files | the whole-recording pages, one per data set (`tools/build_explorer.py <data set>`, `tools/explore_local.py <data set>`; URLs in `tools/explorer_page/published.json`) |
| Words engines wrote into quiet audio | `findings/invented-words/` (`tools/find_invented_words.py`) |
| What does a language model say about the failure cases? | `findings/judge/` (`tools/judge_failures.py`) |
| The shared widgets every page uses, and the browser check | `web/widget/`; `tools/check_page.py` |
| What is a "true and accurate" transcript, and according to whom? Law (28 U.S.C. § 753(b), CPLR 5525), NCRA opinions, Hansard, history, linguistics, ASR styles (3 Nov; quotes still to check in a library are listed at the end) | `literature/true-and-accurate-transcripts/report.md`, sources in `notes/` |


