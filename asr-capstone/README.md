# The ASR capstone: a map of this folder

**Is machine transcription ready to replace a certified verbatim record?** Current open
speech recognition engines are run over audio that comes with a human transcript: Supreme
Court oral argument first, then three other public data sets. Their output is compared with
the transcript, and the differences are counted, sorted by kind and weighed by how much
they matter.

This file says where everything is. It does not hold results or the state of the work:

- What the project asks and why: [`project-overview.md`](project-overview.md).
- The results, as a visitor sees them: https://asrproject2026.pages.dev
- Where the work stands today: [`WHERE-I-LEFT-OFF.md`](WHERE-I-LEFT-OFF.md).

## If you are new here

A reading order that takes about twenty minutes and needs nothing installed:

1. [`project-overview.md`](project-overview.md): the question, the data, what is measured.
2. The website, https://asrproject2026.pages.dev: the findings, with audio.
3. [`notebooks/`](notebooks/README.md): the write-ups with their tables and charts.
   Start with `findings.ipynb` and `error-severity.ipynb`.
4. [`hypothesis-tests.md`](hypothesis-tests.md): each test's plan, written and committed
   before anything was counted, and what came out.
5. [`implementation-lessons.md`](implementation-lessons.md): why the numbers changed
   during the semester, which changes were our own mistakes, and how results are checked.
6. The code: [`pipeline/README.md`](pipeline/README.md) for the part that transcribes and
   scores, then [`tools/README.md`](tools/README.md) for the analyses.

## How the work flows

```
audio + human transcript           one adapter per data set (pipeline/scotus_asr/corpora/)
        |
        v
pipeline/   runs an engine, scores it three ways        -> a "run" folder, outside git (D:)
        |
        v
findings/   the small result tables, copied into git    <- every later step reads only this
        |
        v
tools/      line-ups, failure searches, AI judges, hypothesis tests, checks of our own code
        |
        +--> notebooks/   one question each, with tables and charts
        +--> site/, public/   the website (tools/rebuild.py runs every step in order)
```

The audio, the model weights and the full runs are gigabytes, so they live outside the
repository, on `D:/scotus-corpus/` and `D:/asr-corpora/` of the laptop with the graphics
card. Everything from `findings/` down runs on any laptop.

## The folders

| Folder | What it holds | Written by |
|---|---|---|
| `pipeline/` | The Python package `scotus_asr` that downloads, transcribes and scores; its settings (`config/`); its tests; the overnight queue. | hand |
| `tools/` | About 150 scripts that work on finished runs. Indexed by purpose in [`tools/README.md`](tools/README.md). | hand |
| `findings/` | Every result table, one folder per question, each with a `README.md`. Indexed in [`findings/README.md`](findings/README.md). | the tools |
| `notebooks/` | The write-ups. Indexed in [`notebooks/README.md`](notebooks/README.md). | hand, then run |
| `datasets/` | One fact sheet per outside data set: size, licence, format, how others scored it. | hand |
| `literature/` | The reading list, notes on the papers, and the long report on what a "true and accurate" transcript is. The PDFs stay off git. | hand |
| `research_notes/`, `reports/` | Research reports pasted in from outside this repository: on error severity and rater agreement, and on the site's design. | pasted in |
| `midterm/` | The midterm paper: draft, numbers, figures, and the script that makes the PDF. | hand |
| `final-paper/` | The final paper (due 13 Dec 2026), starting from `outline.md`, and the presentation. `overnight-audit.md` (11 Dec) audits the paper's figures: what holds, what changes, what to cut. `overnight-2.md` (11 Dec) is the second overnight job, six parts, with the same kind of summary on top. `final-visualizations/` (11 Dec) holds 36 charts for the presentation and a README ranking them (`tools/final_visualizations.py` remakes them). `timeline.md` (12 Dec) is a dated timeline of the project from the git history: what existed when each later step was done, and where the record or the draft tells the order differently. `fixes-12-12.md` (12 Dec) records five fixes made that evening, with a short summary and the open questions for Noah on top: the 525 screening ratings reworded on the site, H2b against the smoothing analysis, the blind listening split by who made the reference, the timeline, and the severity profile retrained on all 15,893 judged sentences. | hand `slide-visualizations/` (12 Dec) holds the 36 presentation charts again with few words, for slides; `final-visualizations/` holds the long versions the site uses. |
| `sample/` | Six Supreme Court cases checked by hand in September, used by the tests. | downloaded |
| `runs/` | One early run of the three hand-checked cases, kept in git so the first notebook opens on a laptop with no graphics card (`findings/README.md` says why). | the pipeline |

The website is spread over several folders, because each step of building it has its own:

| Folder | What it holds | Written by |
|---|---|---|
| `tools/site_page/`, `tools/public_page/`, `tools/explorer_page/` | The page templates, styles and scripts. **Edit the site here.** | hand |
| `web/widget/` | The shared parts every page uses: cards, charts, tables, the audio player. | hand |
| `site/` | The built pages, kept in git. Never edited by hand. | `tools/build_site.py` |
| `public/` | The version that is uploaded, with sign-in and ratings added. Not in git. | `tools/build_public.py` |
| `explorer/` | The whole-recording pages. Only each page's shell is in git; the data is rebuilt. | `tools/build_explorer.py` |
| `hosting/` | How the site is put online: Cloudflare Pages, Firebase sign-in, the database rules, the design of the rating page. | hand |

## The documents in this folder

**Start here**

| File | What it is |
|---|---|
| `project-overview.md` | The proposal: the question, the data, what is in and out of scope. |
| `WHERE-I-LEFT-OFF.md` | The state of the work now, the last few weeks' entries, and the open work. Kept short. |
| `WHERE-I-LEFT-OFF-archive.md` | Everything older that used to be in that file, moved here unchanged. |
| `heilmeier-summary.md`, `heilmeier-notes.md` | The eight questions the proposal must answer: short answers, and the long notes behind them. |
| `technical-record.md` | The public technical record: one self-contained account of the questions, data, methods, every result with its source file, the site, the limitations and the critiques. A dated snapshot (10 Dec 2026); `findings/` is the current source. A blunter internal copy, `technical-record-internal.md`, is kept out of git. Each carries a "Last updated" line and an update log at its top: when a result is added to either, add it to both, add a log row and change the date. |

**Plans and logs that are still added to**

| File | What it is |
|---|---|
| `hypothesis-tests.md` | Every test's plan and result. A plan is committed here before anything is counted. |
| `hypothesis-math.md` | The same tests as formulas. |
| `site-decisions.md` | What Noah has decided about the website, and why. Read it before changing the site; add a dated entry for each new decision. |
| `overnight-log.md` | One section per session of ASR work: what was queued, what each check found. |
| `app-roadmap.md` | The plan to grow the tools into an application. `tools/build_site.py` reads its checklist for the site's work-in-progress list, so keep the checklist's format. |

**How things work, and why they are set as they are**

| File | What it is |
|---|---|
| `model-usage-notes.md` | How each engine is meant to be used and how this project uses it. Read before touching any engine. Its last sections cover the graphics card and Ollama. |
| `engine-architectures.md` | How each engine turns speech into text. |
| `implementation-lessons.md` | What makes speech-to-text hard to measure: the lessons of this project. |
| `labelling-guidelines.md` | The rules for labelling a flagged spot, used word for word by the listening page and a judge. |
| `flagged-spots-review.md` | What the flagged spots really are, and how they are sorted. |

**Background research**

| File | What it is |
|---|---|
| `vendor-claims.md`, `digital-reporting-claims.md` | What court transcription vendors claim about accuracy, with quotes and sources. |
| `court-audio-access.md` | Whether the audio of a recorded hearing can be had. |
| `existing-tools.md` | Whether a tool like this one already exists. |
| `going-public.md` | Licences, ratings and hosting: what was looked up before the site went public. |
| `notebook-hosting.md` | Letting a visitor run a notebook: looked up, nothing decided. |
| `future-work-harder-speech.md`, `future-work-llm-judge.md` | Ideas for later: other kinds of speech, and more to ask a judge. |

**Dated records, kept as they were**

| File | What it is |
|---|---|
| `scoping-report.md` | The plan of 13 September, before anything was built. |
| `bug-audit-2026-11-05.md` | A read-only audit of five parts of the project. |
| `runpod-nemotron-estimate.md` | What running Nemotron on rented cards was expected to cost, and what it cost. |
| `next-session-plan.md` | A plan carried out on 18 and 19 October. |
| `listening-bench-links.md` | The links to the October listening bench. |
| `fstalign-setup.md` | How to set up fstalign, a scoring tool (written 1 November; not installed then). |
| `steno-plan.md` | A side project on stenography, not part of the capstone. |

`local-paths.example.yaml` is the template for `local-paths.yaml`, which says where the
corpora are on one laptop and is not in git.

## Which file answers which question

| Question | Where |
|---|---|
| What are the results, and which run produced them? | `findings/README.md` and the tables beside it |
| How do I run the pipeline? | `pipeline/README.md` |
| How do I run over another data set, or compare any set of engines? | `pipeline/README.md` ("Other corpora"), `pipeline/scotus_asr/corpora/`, `pipeline/scotus_asr/model_sets.py` |
| Which tool does what? | `tools/README.md` |
| How is the website rebuilt and published? | `python tools/rebuild.py` (`--dry-run` first, `--deploy` to publish); `hosting/SETUP.md` |
| Where do the numbers in the site's sentences come from? | `tools/site_stats.py`. They are never typed in. |
| Which differences does the scoring forgive, and why? | `pipeline/scotus_asr/scoring/harmonise.py` |
| Why did the laptop crash, and what stops it? How do I run a language model on this card safely? | the last sections of `model-usage-notes.md` |
| What does a language model say about the failure cases? | `findings/judge/` (`tools/judge_failures.py`); `notebooks/llm-judge.ipynb` |
| How serious are the errors? | `findings/severity/`; `notebooks/error-severity.ipynb` |
| Words engines wrote into quiet audio | `findings/invented-words/` (`tools/find_invented_words.py`) |
| Does the winner change with the scoring rule? (Figure 1) | `findings/flip/` (`tools/flip.py`) |
| CORAAL, Earnings-22, HATS-en: size, licence, format | `datasets/` |
| What is a "true and accurate" transcript, and according to whom? | `literature/true-and-accurate-transcripts/report.md`, sources in `notes/` beside it |
| The numbers and methods of the midterm | `midterm/numbers-pack.md`, `midterm/methods-outline.md` |
| One recording at a time: transcripts side by side | the whole-recording pages (`tools/build_explorer.py <data set>`, `tools/explore_local.py <data set>`) |
| What runs when I say "do some ASR work"? | `pipeline/overnight-queue.csv`; `tools/overnight_watch.py --queue` for progress |
| The shared parts every page uses, and the browser check | `web/widget/`; `tools/check_page.py` |
| What the professor said about ASR against beam search | the notes of the 15 October meeting, kept out of git and on the 5090 laptop only, beside this file |

## Where new things go

These rules are what keep the layout above true as the work grows. `CLAUDE.md` at the
repository root repeats them for Claude Code.

1. **A new analysis is three things, each in its place.** The script goes in `tools/` with a
   docstring that says the question, how to run it and what it writes. Its tables go in a
   folder of their own under `findings/`, with a `README.md` that gives the question, the
   tool, the result and the cautions. A write-up for a reader, if there is one, is a notebook
   in `notebooks/` that reads only `findings/`.
2. **Then add it to the indexes:** a line in `tools/README.md`, in `findings/README.md` and,
   for a notebook, in `notebooks/README.md`. `pipeline/tests/test_repo_map.py` fails until
   they are there.
3. **A test's plan goes in `hypothesis-tests.md` and is committed before anything is counted.**
4. **A decision about the website goes in `site-decisions.md`**, dated, with Noah's words.
5. **`WHERE-I-LEFT-OFF.md` holds the present, not the history.** A new entry goes at the top.
   When the file passes about 1,200 lines, the oldest entries move, unchanged, to the top
   of `WHERE-I-LEFT-OFF-archive.md`. The same test checks the length.
6. **A new document in this folder gets a line in the tables above.** Research pasted in
   from outside goes in `research_notes/`, in a folder named for its subject.
7. **Nothing is moved or renamed casually.** The tools find each other and the data by where
   they sit, and about 140 other files name a tool by its path. To retire a script, move it
   to `tools/archive/` and add it to the table in `tools/archive/README.md`.
8. **Large or private things stay out of git**: audio, model weights, full runs, papers,
   keys, drafts of messages. `.gitignore` at the repository root says why for each.
