# The tools

Every script here works on runs that are already finished: it scores them, compares them,
searches them, asks a judge about them, or builds a page from them. The code that does the
transcribing is not here; it is the package in `../pipeline/` (`../pipeline/README.md`).

Each tool's own docstring is the full description: the question it answers, how to run it,
what it writes. This file is only the index, so a reader can find the right one. Tools are
grouped by what they are for, and each is listed once.

**All of them sit in this one folder on purpose.** They import each other by bare name
(`import lineup`), and they find `findings/` and the pipeline from their own location. So a
new tool goes in this folder too, and gets a line in this file. `pipeline/tests/test_repo_map.py`
fails when a tool is missing from this index.

Run any of them from the repository root with the project's own Python:

```powershell
.\.venv\Scripts\python.exe asr-capstone\tools\<name>.py --help
```

† marks a step of `rebuild.py`, the one command that brings the website's numbers up to
date. Run those through `rebuild.py`, not one by one.

## 1. The website: from findings to published pages

| Tool | What it does |
|---|---|
| `rebuild.py` | One command that reruns every count, search and page in order, then checks the site. `--dry-run` first; `--deploy` to publish. |
| `catalog.py` | The data sets and engines the website shows: one list, read by every site tool. |
| `site_stats.py` † | Every statistic the website quotes in its sentences, worked out from `findings/` at build time. |
| `site_text.py` | Every sentence a visitor can read on the public site, for the claims fact-check. |
| `build_data.py` † | The website's data: two big tables of all the ASR work, and the smaller ones. |
| `data_tables.csv` | The keep-list for the data page's smaller tables: one line per table under `findings/` with its tier (1 backs something the site shows, 2 for re-running the analysis, 3 not on the site), group and description. Read by `build_data.py`; a table no line names stays off the site. |
| `seconds_release.json` | The per-second table the data page links to, a release on the public GitHub repository: its tag, addresses, sizes, counts and licence, as read from the release on 12 Dec 2026. Read by `build_data.py` (the page's fourth tab) and `check_public.py --live`; its note says how to update it. |
| `build_site.py` † | The site itself: front page, one page per data set, the comparison, the data page, the cards. Templates in `site_page/`. |
| `build_public.py` † | The public version, into `../public/`, ready to upload to Cloudflare Pages. Templates in `public_page/`. |
| `build_explorer.py` † | The whole-recording pages: every recording of a data set, start to finish. Templates in `explorer_page/`. |
| `explore_local.py` | Opens the recording explorer on this laptop, where every recording plays in full. |
| `preview_site.py` | Serves the built public site on this laptop, to look at before it is published. |
| `check_page.py` † | Checks a built page in a real browser before it is published. |
| `check_public.py` † | Checks the public site before uploading it. |
| `check_explorer.py` | Checks a whole-recording page in a real browser. |
| `check_rules.py` | The "stranger" test of `hosting/firestore.rules` against the live project. |
| `findings_page.py` † | The findings page: each result in one sentence, its numbers, links to the rows behind it. |
| `finding_pages.py` † | The findings as statements, each on a page of its own. |
| `examples.py` † | Single examples with audio, for the finding pages and Transcription basics. |
| `normalizer_page.py` † | The scoring-rule page: where OpenAI's normalizer counts an error that is only how the words were written. |
| `severity_page.py` † | The severity page (`site/severity.html`): the judged sample's error profile, its three charts and the sentences around them, from `findings/severity/` (Noah, 8 Dec 2026). Since 11 Dec the Sonnet judge's rows are both draws (15,893 sentences, the `-v2` files); the Qwen judge's are the first draw. |
| `audio_page.py` † | The audio page (`site/audio.html`): where in the audio the errors are, four charts and the sentences around them, from `findings/audio-conditions/` (Noah, 10 Dec 2026). Published 11 Dec. |
| `site_charts.py` † | The charts on the site (`site/charts.html`, and the charts on the newest finding pages): for each chart, its data from `site_plots.py` under the title and small print that `final_visualizations.py` writes for the PNG (it runs that chart's code and reads the words back). Also three site-only charts, and the numbers for the "where engines disagree" and "95% bar" findings (Noah, 11 and 12 Dec 2026). No GPU. |
| `site_plots.py` † | Every chart on the site as data: one function per chart reads a result file and returns rows and a few settings, and the browser draws them (`web/widget/plot.js`) with hover text, a click through to the recording or page behind a point, and filters that rescale. Its docstring says how a new engine or data set is added (Noah, 12 Dec 2026). No GPU. |
| `smoothing_page.py` † | The data for the "Language-model smoothing" page. |
| `models_page.py` † | The Models page: each engine as its makers describe it. |
| `card_model.py` †, `card_model_v3.py` †, `card_scores.py` † | Which error spots the site's cards feature: two tries at a model, and the score the site uses (an average of four fitted models). |
| `card_evidence.py` | Everything a fact-checker needs for each card, in one text file per data set. |
| `reference_by.py` | What a card calls its reference line, and who transcribed it. |
| `clips.py` | Cuts short audio clips from the recordings, for any page that plays them. |
| `flip_clips.py`, `build_row_clips.py` | Clips for Figure 1's dots, and for the most serious rows of the data page. |
| `literature_vs_ours/` | The numbers behind `findings/literature-vs-ours/`: each finding from the literature against our closest measure. |

## 2. Getting audio, running engines, repairing runs

| Tool | What it does |
|---|---|
| `build_manifest.py`, `fetch_corpus.py` | Ask the Court's site what exists; download what the list points at. |
| `overnight_watch.py` | Waits while the overnight queue runs, and comes back when something needs a look. |
| `sanity_check_run.py` | Reads a run's transcriptions and asks whether they are coherent at all. Run it before scoring anything. |
| `chunk_sweep.py` | Is each model's chunk length safe, or merely permitted? (GPU) |
| `check_granite_plus_conformance.py` | Checks the Granite Plus engine against IBM's published model card. |
| `qwen3_official_check.py` | Do Qwen's own recommended settings score better than ours? A check on a sample. |
| `redecode_chunks.py`, `run_redecode.ps1` | Decode again only the chunks of a run that came out damaged; the script that does every run in turn. |
| `reread_parakeet_gaps.py`, `reread_parakeet_guarded.py`, `drop_guarded_piles.py` | Repairs to Parakeet's blank stretches (`findings/parakeet-stall/`), without transcribing again. |
| `retime_aligned.py`, `retime_words.py`, `order_w1_word_times.py` | Repairs to word times (`findings/word-times/`), without transcribing again. |
| `rewrite_references.py` | Writes a data set's saved references again, in every run, from today's corpus code. |
| `nemotron_jobs.py`, `nemotron_fallback.py`, `nemotron_splice.py`, `nemotron_table.py`, `nemotron_whole_test.py` | Nemotron ran on rented cards: its job lists, its fallback and splice for broken stretches, its table, and a test of whole recordings (`findings/nemotron/`). `nemotron_fallback.py --holes` counts Nemotron's words minute by minute against the other engines' and lists the holes to mend (8 Dec 2026). `nemotron_splice.py` puts in only stretches not in yet, and only those whose second transcript scored better (8 Dec 2026). |

## 3. Scoring, and tables of error rates

| Tool | What it does |
|---|---|
| `export_pairs.py` | Turns a finished run into a side-by-side comparison of record against machine. |
| `summarise_runs.py` | One table of every engine's error rate and speed, from a folder of runs. |
| `rescore_runs.py` | Scores finished runs again with today's scoring code, keeping the old tables. |
| `rescore_harmonised.py`, `rescore_numbers.py` | The two re-scores: with the October fixes (`findings/harmonise/`), and with numbers compared as numbers (`findings/numbers/`). |
| `benchmark_tables.py` † | One benchmark rule on every data set: error rates by engine and part. |
| `measure_set_aside.py` | How much the set-aside fix moves each engine's error rate (`findings/set-aside/`). |
| `normalizer_audit.py` †, `count_joins.py`, `spacing_pairs.py` | Where OpenAI's normalizer counts the same words as an error (`findings/normalizer/`), and two checks on joined and spaced words. |
| `corpus_table.py` | How much audio and record each term holds (`findings/corpus/`). |
| `transcript_firms.py` | Which court-reporting firm made each Supreme Court transcript. |
| `subset10_two_refs.py` | Earnings-22 Subset 10: each engine against two human references of the same calls. |
| `flip.py` | Does the winner change with the scoring rule, argument by argument? (`findings/flip/`, Figure 1) |

## 4. Lining the engines up against each other

| Tool | What it does |
|---|---|
| `lineup.py` † | Every recording of every data set, and each engine lined up against its reference. Most later tools read this. |
| `crowd.py` | Several engines on the same audio: where they agree, where they all miss, whether a vote beats the best one. |
| `word_table.py` | One row per reference word: did each model get it right, and what was going on around it. |
| `error_model.py` | Which conditions make a word likely to be wrong, and does the engine matter more? (`findings/error-model/`) |
| `triangulate.py` | Asks every model that transcribed a recording about the same seconds of it. |
| `build_clip_panel.py` | One fixed set of short clips that every engine transcribes (`findings/panel/`). |

## 5. Searching for failures worth showing

| Tool | What it does |
|---|---|
| `find_meaning_changes.py` † | Places where an engine wrote something fluent that means something else. |
| `find_edits.py` † | Where an engine rewrites how the person spoke, rather than mishearing them. |
| `find_skips.py` † | Stretches of clear speech an engine left out, with nothing to show the gap. |
| `find_breakdowns.py` † | Places where an engine broke down, rather than misheard. |
| `find_invented_words.py` † | Words an engine wrote where nobody said anything. |
| `find_smoothing.py` | Places where Parakeet and the engines with a strong language model part ways. |
| `find_typos.py` | Likely typos in the human records: every engine heard one word, the record has a slip of the fingers. |
| `broken_stretches.py` | Stretches where one engine's transcript breaks down while another engine is fine; cuts them for transcribing again, pass after pass. Its docstring gives the whole repair in order (fixed 8 Dec 2026: a long hole was booked on its first minute only). |

## 6. Is the error the engine's, or ours?

| Tool | What it does |
|---|---|
| `audit_skips.py` † | For every left-out stretch: did the engine leave it out, or did we lose it? (`findings/audit/`) |
| `probe_skips.py` | Decodes again the audio around each left-out stretch: does the engine write it then? |
| `integrity_check.py`, `integrity_context.py` | Is each error the engine's or our pipeline's? Is an engine better on a short clip than on its long piece? (`findings/integrity/`) |
| `card_pipeline_check.py` | Does each card on the site show the engine's error, or a fault of our own pipeline? |
| `check_join_errors.py`, `check_seam_repeats.py`, `piece_map.py` | Errors and repeats at the places where we join an engine's pieces of audio, and where those places are. |
| `check_thin_pieces.py` | Pieces of audio where an engine wrote far fewer words than the others. |
| `check_word_times.py` | How far each engine's word times sit from where the words were said. |
| `check_silences.py`, `check_parentheticals.py` | What a speech detector hears in audio a model left untranscribed; whether the models were silent where the reporter wrote a notation. |
| `audio_conditions/` | Labels what the audio is like, from the audio alone (speech and pauses, speakers and overlap, noise and echo, quality, sound events, voice, language), each tool family in its own environment on D:. Pilot (9 Dec 2026). Also `master_tables.py` (labels joined to errors), `condition_model.py` (all conditions in one model, clustered by recording), `heldout_test.py` (hypothesis 15: the same model on October Terms 2016 and 2018, which the findings were not found on; the tools take `AUDIO_CONDITIONS_DIR` to write to another folder), `overlap_listening.py` (whose are the overlap errors) and `condition_followups.py` (nine follow-ups: serious errors, clean audio, error shares, insertions in silence, continuous scores, engines, speakers, accents, label checks). (`findings/audio-conditions/`) |

## 7. The AI judges

| Tool | What it does |
|---|---|
| `judge_failures.py` † | Asks a language model about the failure cases the searches found. Holds the prompts, the severity guide and the samples. (`findings/judge/`) |
| `run_qwen_judge.ps1`, `resume_qwen_judge.ps1` | The local Qwen judge in its own window, 500 cases at a time; and a restart that does nothing if it is already running. |
| `update_cases.py` †, `reask_changed.py` †, `carry_answers.py`, `stakes_cases.py` | The judges' case list: bring it up to date keeping its ids, find the cases to ask again, copy answers across samples, list the cases that could become cards. |
| `judge_compare.py`, `judge_sample_v2.py`, `judge_ab.py`, `judge_review.py` | Checks on the judges themselves: local models compared, scored against a blind answer key, a blind A/B of two prompts, Claude's review of the Gemma judge. |
| `judge_by_engine.py`, `qwen_vs_sonnet.py`, `python_vs_judge.py` | Sonnet's labels per engine; how far the two judges agree; how much of a verdict plain features predict. |
| `judge_spots.py` | Asks a local model what kind of difference each leftover spot is (`findings/crowd/judge.csv`). |
| `judge_smoothing.py`, `smoothing_interest.py` | Sonnet on which engine is "literal" and which "smoothed"; how much each judged pair changes the meaning. |
| `context_judge.py` | How far does the surrounding text alone settle a disputed spot? (`findings/context-judge/`) |
| `llm_format.py` | Can a local language model format machine transcripts the way the record does? Prompts in `llm_format_prompts/`. (`findings/llm-format/`) |

## 8. Hypothesis tests and estimates

The plan for each is in `../hypothesis-tests.md`, written and committed before anything was
counted; the formulas are in `../hypothesis-math.md`.

| Tool | What it does |
|---|---|
| `negation_test.py` | Hypothesis 1: do people make fewer negation errors than engines? |
| `error_kinds.py`, `error_kinds_by_engine.py` | Hypotheses 2 and 2b: do the record's errors and the engines' differ in kind, and do engines built differently differ? |
| `conceal_judge.py` | Hypothesis 3 (pilot): do machines hide their errors better than people do? |
| `human_value.py`, `human_value_tests.py`, `human_value_judge.py` | Hypotheses 4 to 7: what a person adds that an engine does not. The data, the tests, and the local judge. |
| `combine.py`, `combine_tests.py`, `combine_model.py` | Hypotheses 8 to 12 and 14: several engines combined, and a learned model in place of the trust table. |
| `combine_audio.py` | Hypothesis 16: the same learned model with and without the audio measurements, to see whether hearing the audio helps it choose between engines. |
| `speed_bands.py` | Hypothesis 13: each engine's error rate at the speeds court reporters certify at. |
| `accuracy_bars.py` | How often an engine reaches the accuracy vendors advertise. A description, with no test. |
| `error_meaning.py` | Do the human record's errors change the meaning less than the engines' errors do? |
| `semantic_distance.py`, `semantic_summary.py` | How far each engine's version of a sentence moved from the record's meaning (`findings/semantic/`). |
| `severity.py`, `severity_checks.py` | How serious are the errors? Two measures beside word error rate, and the later checks on them (`findings/severity/`). |
| `audit_overnight_overlap.py`, `audit_overnight_record_vs_engines.py`, `audit_overnight_combine_today.py`, `audit_overnight_terms_negation.py`, `audit_overnight_wer_seriousness.py`, `audit_overnight_verbatim_accents.py`, `audit_overnight_models.py` | The overnight audit of the paper's figures (10 to 11 Dec 2026): each recomputes one group of figures from `findings/` and writes its tables to `findings/overnight-audit/`. They change no existing result. |
| `overnight2_dataset_gap.py`, `overnight2_random_cards.py`, `overnight2_normalizer_quirks.py`, `overnight2_raters.py` | The second overnight job (11 Dec 2026): does the gap between data sets hold with measured audio quality held equal; 300 cards drawn at random, on a local page; where the normalizer changes what is scored, and the NCRA rule beside it; Noah's 96 severity ratings weighted back, and (not yet run) other raters on the site. Each writes to `findings/overnight-2/` and changes no existing result. |
| `followup_11dec.py` | Two checks after the overnight jobs (11 Dec 2026): serious errors per hour by engine from the larger judged sample, and the Earnings-22 gap against each of its two references on the ten calls that have both (runs `literature_vs_ours/litcheck4.py`, needs D:). Writes `findings/followup-11dec/`. |
| `severity_profile_all.py` | If the severity profile (the logistic regression of `severity.py`) is retrained on all 15,893 judged sentences, how well does it fit, can it find the serious ones, and does its serious share match the judge's? Cross-validated with whole recordings held out; processor only. Writes `findings/severity-profile-all/`. |
| `final_visualizations.py` | Presentation charts (11 Dec 2026): 36 PNGs of the main and the most interesting findings, each drawn from the current files under `findings/` (run it again after any result changes; `final_visualizations.py 07 12` remakes only those). Writes `final-paper/final-visualizations/`, with a README that says what each chart shows and how it could be misread. |
| `slide_visualizations.py` | The same 36 charts with few words, for slides (12 Dec 2026): it runs each chart of `final_visualizations.py` as it stands and swaps in one short headline and one line under it, with no small print. A short headline takes its numbers from the long one, so none is typed in. Writes `final-paper/slide-visualizations/`; changes nothing else. |
| `build_slides.py` | The presentation as a PowerPoint file (14 Dec 2026): thirteen slides for a 15-minute talk, each chart slide one picture from `final-paper/slide-visualizations/` with the chart's small print in the speaker's notes, and the home page's two cards read from the built site. Edit `DECK` to change the talk. Writes `final-paper/presentation.pptx`. |
| `small_sample_stats.py` | Is the severity sample big enough to rank the engines, and do they differ on reversals? Statistics for small counts, from Noah's research note of 6 Dec (`findings/severity/small-sample-stats.txt`, `small-sample-serious.csv`). |
| `paper_figures.py` | The final paper's figures as still images, drawn from `findings/` (`final-paper/figures/`). |
| `make_paper_pdf.py` | The final paper from Markdown to PDF through Edge, with checks for page count, unfinished marks, missing figures and stale numbers (`final-paper/paper.md` to `final-paper/final-paper.pdf`). |
| `build_error_profile.py`, `error_profile_page.html` | The error profile as an interactive page, filtered by judge, data set and engine: the levels, serious errors and the judge's doubt about the record (`findings/severity/error-profile.html`). `profile_data()` also feeds the website's severity page. |
| `smoothing_rates.py` | Smoothing and over-literal writing per hour of audio, for each engine. |

## 9. Listening and rating by people

| Tool | What it does |
|---|---|
| `whose_error.py`, `whose_error_page.html`, `spot_context.py`, `listening_spots.py` | The blind listening sample of places where engines and the human reference transcript disagree: the sample, its page on this laptop, the text around each spot, and the same spots on the public rating page. `whose_error.py tally` lays the answers out as the Federal Judicial Center's 1983 study did (`findings/whose-error/tally.csv`); `whose_error.py by-maker` splits them by who made the reference, court reporters (the Supreme Court's record) against the others (`tally-by-reference-maker.csv`). |
| `rate_100.py`, `rate_100_page.html` | A page on this laptop for Noah to rate his 100 held-out sentences, saving into `findings/severity/noah-100.csv`. |
| `rate_100_online.py`, `rate_100_online_page.html` | The same page as a private claude.ai page, to rate on a phone: `build` writes it (texts only, no ratings), `merge` brings its answers back into the sheet. |
| `build_spots.py` † | The evaluation page's "spots", and which are worth asking people about. |
| `screen_spots.py`, `screen_page.html` | Noah's screening of rating-page spots: interesting, boring, or our bug. |
| `smoothing_shortlist.py`, `smoothing_shortlist.html` | A shortlist of smoothing examples for Noah to listen to, on this laptop only. |
| `build_listening_page.py`, `listening_page/` | The listening page: random flagged spots to label by ear. |
| `build_judge_bench.py`, `judge_bench/` | The judge bench: 300 cases to label by ear. |
| `compare_labels.py` | How well do the rules, the judge and a second person agree with labels made by ear? |
| `read_ratings.py` | Reads the answers file that the public site's admin page downloads. |
| `publish_tallies.py` | Does what the admin page's "Publish tallies" button does; run once a day by a scheduled task on the 5090 laptop. |

## Finished experiments

`archive/` holds scripts for experiments that are over, kept so their results can be traced
back to the code that made them. `archive/README.md` lists them.
