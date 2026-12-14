# Website decisions

What Noah has decided about the website (https://asrproject2026.pages.dev), why, and where
each decision shows in the code. Started 13 November 2026, filled in from his messages in
every saved session since 12 October and from his answers to Claude's questions. Quotes are
his words, lightly trimmed.

**How to use this file.** Read it before changing how the site looks or what it says. When
Noah makes a new decision about the site, add a dated entry under the right heading, in
the same form: the decision, the reason, and where it lives. If a decision is reversed,
strike nothing out: add the new entry and say which one it replaces. The rating page has
its own, longer record in `hosting/EVALUATION-DESIGN.md`; this file only summarises it.

---

## What the site is for

- **12 Oct. A site that shows the tricky spots, honestly.** The first idea: a page where a
  visitor sees the official transcript, an engine's transcript and an audio clip side by
  side. Noah asked that it be done "in an honest way, not a self-serving way".
- **13 Oct. The first page was a labelling tool, not a public page.** The listening bench
  was for Noah to label spots, which he had not realised ("I thought it was stakeholder
  facing"). The public site came later.
- **16 Oct. Three jobs for one site.** (1) A gallery: a front page of big-picture findings
  and one highlights page per data set. (2) A rating mode with accounts, where people judge
  clips and their answers are saved for analysis. (3) Bring-your-own analysis: people run
  their own audio and reference through the pipeline. Answers the same day: this is part of
  the capstone, done in phases; for (3) the models run in a local app and the site only
  receives the results.
- **19 Oct. An unpolished preview is fine for now,** one Noah can look at as the work
  goes on.
- **7 Nov. Go public.** "I think I want to go public with this."
- **8 Nov. The site is the main deliverable.** What the capstone offers that the
  literature does not is "an approachable website": a visitor can listen to 10 or 20 clips
  and get a real sense of what goes wrong in transcription, "for both machines and humans".
  The same evening: make it more for the general public than for academics.

## What to show, and what not to

- **20 Oct. Interesting errors first.** In this order: meaning changes (a fluent sentence
  that now means something else, such as a lost "not" or a wrong number), invented words
  (text written where nobody spoke), the engine editing the speaker (tidied false starts,
  African American English rewritten as standard English), silent skips. Misspelled names,
  missing speaker labels, capitals, punctuation and fillers stay in the score tables and
  out of the showcase. *Where:* the section order in `tools/build_site.py`.
- **29 Oct. Never show our own bugs as results.** A Canary bug had been shown as if it
  were a finding. Also not featured: that ASR and court reporters are scored differently
  ("a lot of people might guess that").
- **11 Nov. Cross-talk is not interesting.** Engines failing where people talk over each
  other is a known problem. Show where a language-model-heavy engine over-smooths, or where
  engines and the human transcript genuinely disagree, not where ASR fails for a
  predictable structural reason. This applies to the gallery and to the rating clips.
- **12 Nov. Blame the engine only when the engine is to blame.** Before a card says an
  engine hallucinated or skipped speech, confirm our code passed it the right audio:
  "we'd better be sure it's actually the fault of the ASR engine". If it is a hallucination,
  "call it what it is". Doubtful cards come down while they are checked.
- **12 Nov. Every headline card is fact-checked** against the evidence (reference, every
  engine's text, piece joins, set-aside lines), and nothing goes back up without a pass.
  *Where:* `findings/audit/cards.csv`; held cards in `NOT_CARDS` and `HELD_SECTIONS` in
  `tools/build_site.py`.
- **12 Nov. Show how an engine's design shapes its errors.** Engines with a strong built-in
  language model smooth speech: sometimes they rightly recover what was meant, sometimes
  they override what was said. Parakeet stays closer to the sound. Both directions are
  shown. *Where:* `site/smoothing.html`, built from `findings/smoothing/`.
- **13 Nov. Claims are fact-checked and tested for chance.** After the professor called
  the "Qwen3 reverses meaning most" chart contrary to research (it turned out to be a
  counting error), every claim on the findings page is worked out from the data at build
  time, with a test of chance and links to the rows behind it. *Where:*
  `tools/findings_page.py`; its headlines say "within chance" when that is the result.
- **13 Nov. "hm", "hmm", "mm" are fillers,** ignored in scoring like "um" and "uh", and
  the site says this is our choice, not part of the standard OpenAI rule.
- **7 Dec. "Trevor Burrus" is a note, not a card.** Parakeet writes a podcast host's name
  nobody said, 724 times on the Supreme Court recordings
  (`findings/invented-words/parakeet-speaker-labels/`). Noah: "given that this 'Trevor Burrus'
  thing seems to be a bug with Parakeet, I would say we shouldn't prominently feature it as a
  card on the site, but it is interesting and should be noted somewhere, but more as a note
  about how these models can have undiscovered and unknown bugs that might only show
  themselves in production." So no insertion card shows the name (or "Aaron Powell", written
  the same way), and the engines page carries a short section, "A flaw we found only on court
  audio", with the counts and the caution. The place and the wording of the note are Claude's;
  Noah has not yet read them. The name still counts as an insertion in the rates, and can
  still appear in the surrounding text of a card about something else. *Where:* `STRAY_NAMES`
  and `not_a_card()` in `tools/build_site.py`; `#stray-name` in `tools/site_page/models.html`;
  the `stray-name-*` statistics in `tools/site_stats.py`, counted by `names_by_engine.py` in
  the finding's folder.

## Wording

- **13 Oct. Say what the AI did.** Error classes judged by a language model are labelled
  "as judged by an LLM", and the site says which model, since the first one was not a
  frontier model.
- **13 Oct. No coined labels.** "Sound bites" was replaced by the clip's length in
  seconds; "anyone can see that and know exactly what it is."
- **8 Nov. Mention AI liberally** wherever it did the work.
- **8 Nov. The data sets are "real-world data",** without arguing state against federal
  court. Said while drafting the paper, along with: keep Noah's own court-reporting
  experience in the background, and avoid cases of two reporters disagreeing (a touchy
  subject in courthouses). The same care applies to the site's wording.
- **12 Nov. Terms of art, not softened labels.** Call things omissions, hallucinations,
  insertions and so on, as the research does, and use each term only where it fits.
  "Show text as scored" and similar plain-but-vague labels were rejected. *Where:* the
  titles in `tools/build_site.py`; definitions in `literature/error-terms-of-art.md`.
- **13 Nov. Name the reference and who made it.** Feedback: the top line of a card said only
  "Record". Asked for: "reference 'true' record as transcribed by…", or "reference 'true'
  transcript" when the transcriber is unknown, and make it obvious it is the top line.
  Built as a shaded band headed **Reference transcript ("ground truth")** with an "as
  transcribed by" line (Supreme Court cards name the court-reporting firm read off each
  transcript). *Where:* commit 251442d. The wording differs a little from Noah's; change
  it if he prefers his.
- **13 Nov. Less reading.** Feedback: "too text intensive". Each section opens with one
  headline sentence in larger type, the detail below in smaller type, and caveats folded
  away. *Where:* commit 37a0c34.
- **14 Nov. Every claim fact-checked, and claims carry their numbers.** Noah: claims
  should be "neither overstated nor understated", backed by the data, without making the
  site "extremely neutral, conservative, and boring"; a general claim gets "a brief concise
  summary statistic", "sometimes ... in the text write-up and sometimes ... hover text".
  Built as: every sentence on the public site checked twice (`findings/audit/claims-2026-11-14.csv`);
  numbers worked out at build time in `tools/site_stats.py`, never typed into a sentence;
  a statistic shown with a dotted underline that opens a box with the count, what it is
  out of, its source and a link to the rows. **The rule, Claude's call:** the number goes
  in the sentence when it is the point and short ("7 in 10", "0.4 an hour"), above all in
  headlines; otherwise a word carries the sentence ("often", "minor") and the number sits
  in the box. The box opens above the line so it does not cover the text below (13 Oct).
  `tools/check_public.py` warns before a deploy about unchecked sentences. House wording
  from the check: "in a pause, where the voice detector hears no speech" (not "where
  nobody spoke"); "the record" (not "what the speaker said"); Supreme Court "audio public
  domain; transcripts posted free, no licence stated". *(12 Dec: "the record" as house wording
  is replaced for the site's text; it now names only the Supreme Court's transcript. See "12 Dec,
  late evening" at the end of this section.)*
- **20 Nov. No wording that depends on where things sit on the page** (Noah: "phrasing ...
  without relative positioning baked into the text would make the site more maintainable if
  things shift around"). Name the thing instead: "More negation errors", not "More like the
  one above"; "Credits and licences" as a link, not "at the bottom of this page"; "cards on
  this page", not "cards below". "Above all" (meaning "especially") is fine. Applied across
  the page sources and the findings READMEs whose file descriptions the data page shows.
- **20 Nov. Say who is speaking.** A quote about an engine's limits names its maker and
  whether it is from the model card or the maker's paper, and the models page says these are
  the makers' statements, not this project's findings (Noah: otherwise it "can be read as
  though it's the website's and my opinions"). *Where:* the limits fold in
  `tools/site_page/models.html`.
- **20 Nov. Use the field's terms; don't dumb them down** (Noah, on the card diagram: "I don't
  want the dumbed down version too much"). The steps are "Transcripts compared", "Deterministic
  evaluation", "LLM as a judge" and "Interesting errors found algorithmically*", not "Lined up",
  "Rules flag", "AI judge" and "The cards".
- **12 Dec, evening. The 525 spots are interest screening, and the site says so** (Noah: "Those
  were interest-screening ratings used only to pick and order cards, not severity ratings"). The
  home page said the cards were ordered by models "trained on my ratings by ear of 525 error
  spots", which a reader could take for ratings of how serious the errors are. Every place that
  describes them now says the author screened the spots by ear, marking each 1 to 5 for how
  interesting it would be to show, that this only picks and orders the cards, and that it is
  not a rating of how serious an error is. Checked first against the code: `tools/screen_spots.py`
  saves an `interest` of 1 to 5, and `tools/card_scores.py` fits the four models to it. The hover
  box on the number also says they are separate from three other things the author did: the
  severity ratings (96 of 100 sentences rated, severity page), the listening to errors in
  overlapping speech (17 heard, 5 could not be told, audio page) and the blind listening on who
  was right (77 of 195 answered, `findings/whose-error/`). The count still comes from
  `findings/screening/card-model-ensemble.json`. *Where:* `tools/site_page/front.html`
  ("How these were picked"), `tools/site_page/ai.html` (four places),
  `tools/site_page/dataset.html` (the card diagram's footnote), `JUDGE_NOTE` in
  `tools/build_site.py`, `card_model_rated()` in `tools/site_stats.py`, and the note under a
  finding's extra cards in `tools/finding_pages.py`.
- **12 Dec, evening. "The record" is only the Supreme Court's transcript** (Noah: 'Say "the
  record" only for the Supreme Court, "reference transcript" otherwise'). Applied to the blind
  listening result (`findings/whose-error/`), which had said "the record was wrong in 34" of
  spots from all four data sets. Only the Supreme Court's transcript is made by court reporters;
  CORAAL's, EdAcc's and Earnings-22's are reference transcripts. The site shows no blind-listening
  totals; what it shows of this result is the data page's one-line descriptions of the folder's
  files, which come from `findings/whose-error/README.md` and are reworded there. The result
  itself is now split by who made the reference, in `findings/whose-error/tally-by-reference-maker.csv`
  (`python tools/whose_error.py by-maker`): of the 34, 11 are the Supreme Court's record and 23
  the other data sets' reference transcripts. Counts, not a rate, because the spots were picked
  to find reference errors. The same wording is fixed in `technical-record.md` (4.4, 6.7, 8.1)
  and `hypothesis-tests.md`. The file, column and stratum names keep "record"; the README says
  how to read them. **Not done, for Noah to decide:** other sentences on the site still say
  "the record" for all four data sets (the 14 Nov house wording above chose "the record" over
  "what the speaker said"); they are not about this result and were left alone. *(Decided and
  done the same night: the next entry.)*
- **12 Dec, late evening. "Reference transcript" across the site; "the record" only for the
  Supreme Court** (Noah: "yes, I'd say where appropriate, the record should be changed to
  reference transcript on the site. Don't rename the data columns."). This replaces the 14 Nov
  house wording ("the record", not "what the speaker said") for the site's text. Text shown for
  all four data sets together, or for CORAAL, EdAcc or Earnings-22, says "the reference
  transcript" (once "the human reference transcript"; "the reference" in the admin page's short
  labels). Text shown only for the Supreme Court keeps "the record". Text one template makes for
  each data set in turn says "the record" on the Supreme Court's and "the reference transcript"
  on the others. **The helper:** `name(corpus)` in `tools/reference_by.py`; a sentence in
  `build_site.py` asks for it with the mark `{the_reference}` (filled by `for_corpus`), and each
  data-set page gets it as `refName`. The same rule is written once more in JavaScript for the
  whole-recording pages (`refName` in `tools/explorer_page/explorer.js`) and for the rater's
  dashboard (`sourceName` in `tools/public_page/account.js`). **Kept as they are:** every data
  column, CSV header, stratum name, saved answer, file name, folder name, id and key that says
  "record" (`record`, `record_wrong`, `negation_record`, `against-the-record.csv`); the charts'
  words, which say "the record" only on Supreme Court charts, so `final_visualizations.py` and
  the `swap` lists were not touched; the law's sense of the word on the basics page ("the law
  treats the transcript as the record"); and the judges' own sentences in the result files, which
  some cards and tables quote. Changed: the home page's diagram ("The reference transcript") and
  its two tidying statistics, the normalized-text hover note on every page, CORAAL's grammar
  table, the restarts sentence on each data-set page, the "beside ..." fact on each data-set
  page, a column note on the data page, the AI-use page, the whole-recording pages' key, legend
  and labels, the rating pages' descriptions and dashboard, and five one-line file descriptions
  the data page reads from `findings/README.md`, `findings/failures/edits/README.md`,
  `findings/combine/README.md` and `findings/negation-errors/README.md`. Published 22:13 on 12 Dec, 0 failures from outside.

## Pages and layout

- **19 Oct. Reusable parts, more interactive visuals.** The audio player and other widgets
  are built once and look and behave the same on every page, so visitors learn them once.
  Asked for a "flashier", more editorial design that opens with the finding. Readable on a
  phone and in dark mode.
- **19 Oct. Figure 1:** clicking a dot plays the spot in that argument where the two
  scoring rules disagree.
- **20 Oct. One site, a page per data set, one template.** The front page links to the
  Supreme Court, EdAcc, CORAAL and Earnings-22 pages. They share one template and one
  builder, customised only where a data set really differs. Order on each: one-sentence
  finding, where it goes wrong (cards), scores, the data set's extra, how much is done.
- **29-30 Oct. Easy to get around.** A home page linking every data set; every page links
  to every other; a big-picture area per data set; a page comparing engines and error
  classes across data sets (`site/compare.html`); cards grouped by error class or judge
  finding, preliminary groupings allowed.
- **29 Oct. Credit the source prominently.** Each data-set page links to the data set's own
  home page and has a box saying who wrote the reference transcript, with links.
- **13 Nov. A Models page:** each engine's design philosophy, intended use, parameter
  count, release date and other specifications, taken from the makers' own pages.
  *Where:* `site/models.html`, from `findings/models/`.
- **13 Nov. A Findings page:** results between engines, between data sets and between
  design philosophies, with the big picture as one part of it. It also covers problems
  reported in the literature (such as hallucination rates) and whether our data shows
  them. *Where:* `site/findings.html`, `tools/findings_page.py`.

- **14 Nov. A new look: C's audio-first opening with B's proof marks on the cards.** After a
  design audit (`findings/audit/design-audit-2026-11-14.md`; the reviewers' full reports beside it)
  and three mocked-up directions (A "certified page", B "the proof", C "captions";
  https://claude.ai/artifact/HmYYwsiaXa5a1htY6HhMLJ), Noah: "try C's audio-first opening with B's
  proof marks on the cards ... we can try to mix and match things until it feels right." The front
  page opens on a playable clip with its waveform and the two transcripts as captions; cards mark
  an engine's error the way an editor marks a proof (the record's words in red at a caret or over a
  struck word). Built with Anthropic's `frontend-design` skill.
- **14 Nov. Data-set names: the corpus name large, what it is beneath** ("EdAcc", then "accented
  speech"), in the menu and the data-set lists.
- **14 Nov. Pipeline status and the roadmap move to an About page,** off the front page.

- **18 Nov. Data sets and speech engines tinted wherever they are named.** Noah: a reader
  "can get a bit overwhelmed initially as to what's an ASR model, what's a dataset"; each
  should have its own colour class, e.g. data sets blue and engines brown. Done as two
  classes, adjusted to the colours already in use: data sets a pale blue-grey (not the
  signal blue of links), engines a pale sand with a dot in the engine's own chart colour
  (a brown tint would have read as Whisper, whose colour is brown). One tint per engine was
  ruled out: the engine colours sit near the error-type colours and would read as error
  highlights. Not in transcripts, buttons, chips, charts, the big table's rows or the h1.
  *Where:* `nameTags()` in `tools/site_page/site.js`, `--tag-dataset`/`--tag-engine` in
  `web/widget/tokens.css`. Not yet on the whole-recording, rating and account pages.

- **20 Nov. One line per idea, the rest under a caret; diagrams for processes** (Noah: "the
  site has too much text, not enough diagrams ... more one liners where there's a drop down
  caret"; "Do all of them"). Four agents redid every page in parallel, then everything was
  merged and checked together; every reworded sentence was fact-checked
  (`findings/audit/claims-2026-11-20-*.csv`). Visible words with the folds shut: front 1,991
  to 1,043; models 5,232 to 850; findings 3,461 to 939; smoothing 6,464 to 1,820. New pictures:
  the front page's five-kinds strip, the word error rate diagram and the who-did-what diagram;
  on the data-set pages, how a card gets made and how the human transcript was made, plus a
  card key; the models page's three designs and who wrote the training text; one chart per
  finding; smoothing's before-and-after strip and method diagram; the data page's "what one
  row means". The data-set pages put "Who wrote the 'true' transcript" after the cards, so
  the first card sits about 1,250 px higher on a phone. First shown on a preview address
  (site-redesign branch) for Noah to look over before it replaced the live site.
- **20 Nov. The card diagram's checks are a footnote, not a step:** "Data-integrity checks run
  at several steps in the pipeline." The last step carries an asterisk: ranked by
  machine-learning models trained on Noah's ratings by ear of 525 error cases (the count is
  read from `findings/screening/card-model-ensemble.md`, site_stats card-model-rated). Noah
  had remembered about 700; 525 is what the ensemble was fitted on. *Where:*
  `tools/site_page/dataset.html`.
- **21 Nov. "525 error spots", not "error cases"** (code review): what Noah rated is a spot,
  and one spot can hold several engines' cases, so "cases" undercounted what lies behind it.
  The count now comes from `findings/screening/card-model-ensemble.json`, which
  `tools/card_scores.py --report` writes when it fits, not from the report's wording.
- **21 Nov. The AI-use page's who-did diagram has a step for Noah's ratings** ("Rated 525
  error spots by ear"), and Claude Code's step says it ordered the cards with models trained
  on them. Nine steps, three to a row. The page no longer says the order of the cards is AI's
  and unchecked. *Where:* `tools/site_page/ai.html`.
- **12 Dec. The AI-use page says how far Noah's oversight of the code went** (Noah asked for the
  AI statement to show he oversaw the coding; he had looked at the code "somewhat", and the
  speech-recognition part was "a bit over my head"). "What I did" now says he decided what each
  piece of code should do and read parts of it, did not review it line by line, could not check
  the speech-recognition pipeline on his own, and so checked the work through its results, by
  listening and by rating error sentences. It claims no review he did not do. The paper's
  AI-use statement has the same account. *Where:* `tools/site_page/ai.html`.
- **21 Nov. A page on how errors are counted: where OpenAI's normalizer counts the same
  words as an error** (Noah: "this normalizer stuff should have its own page and we should
  make a list of problems to address ... for OpenAI. We should even point to cases in audio";
  "maybe I'll have to show someone at OpenAI"). Its own page and address, so it can be shared
  on its own. Headline: "The standard scoring counts some right answers as wrong". The numbers:
  each recording scored twice, with OpenAI's normalizer alone and with our rules after it; a
  stretch counts when OpenAI's finds an error, ours finds the same words, and OpenAI's still
  finds them different when given the stretch whole (as the leaderboards give it whole
  texts), so a fault of our word-by-word use of it is never blamed on it. Stretches that fit
  no problem ("other", mostly the two scorings lining up differently) are left out of every
  number. One block per problem, largest first: what the normalizer does (each checked on
  whole sentences against whisper_normalizer 0.1.15), the count, what would fix it, and two
  real examples with a clip, picked by a rule (audio data sets only, the Supreme Court first,
  the stretch starting and ending on the same words). Then the list of changes we would ask
  OpenAI for, the two faults that were ours, how it was counted and its limits. "Subsection"
  said aloud is shown but is not asked of OpenAI: it is a choice about the record. Noah will
  decide whether to send it to anyone; nothing is sent on his behalf. *Where:*
  `tools/normalizer_audit.py` (findings/normalizer/), `tools/normalizer_page.py`,
  `tools/site_page/normalizer.html`. Not in the top bar (Noah: "I want the normalization page
  not on the banner, only available through findings"): it is the first finding under
  "About the measuring itself" on the Findings page, with a link, and the page links back.

## Cards and clips

- **12 Oct. Whole sentences, not arbitrary cuts.** A 10-second cut "leaves out a lot of
  context". Clips should hold the full sentence, with more context on request.
- **13 Oct. The text follows the audio.** As a clip plays, the words light up in time, on
  every clip on the site, as standard behaviour rather than a demo.
- **13 Oct. Error types colour-coded; explainers labelled;** hover text must not cover the
  text below it.
- **16 Oct. No "unlock the audio" step and no reading pass** before listening; each spot
  is labelled once, by ear.
- **29 Oct. Two lengths, in seconds.** No "moment" and no "10 sec". About 15 and about
  30 seconds, each moved up to 5 seconds either way to land on whole sentences (longer when
  both work); the buttons show the real length (e.g. 17 s, 33 s); the longer one also
  shows more text. On every card on the site.
- **6 Nov. Errors clearly highlighted,** in the engines' transcripts as well as the
  reference. The first colours were too faint.
- **12 Nov. "Show normalized text" box,** ticked by default, with hover text explaining it.
  It shows the words as scored, which explains why speaker labels are missing and some
  formatting differences are not counted. Untick it to see the raw text.
- **13 Nov. One engine per card, the other behind a click.** Cards say "Whisper did this"
  but showed a second engine at the same size, which was disorienting. The card's own
  engine stays up front; the comparison engine (one that wrote at least half of the
  passage right, when there is one) sits under a "For comparison: …" line the reader can
  open. The smoothing page keeps both engines side by side, since there the comparison is
  the finding. *Where:* `lines(..., {focus: true})` in `web/widget/compare.js`, used by
  `web/widget/cards.js`.
- **13 Nov. A "Show normalized text" box on every card.** Each card can be switched on its
  own. The page's box stays, relabelled "on every card", and sets all of them at once.
  *Where:* `Compare.toggle` in `web/widget/compare.js`.
- **13 Nov. Shade what normalization changed, faintly, under the error highlight.** With
  normalized text showing, the characters normalization wrote in get a very faint
  background ("iste" in "mister" for "Mr.", "1" in "1st" for "first"). It gives way to
  the yellow error highlight and the word being spoken. Claude's call, to revisit if
  wanted: lower-casing and dropped punctuation are not shaded (lower-casing touches every
  word and would shade whole all-capitals references), and a deleted filler leaves nothing
  to shade. *Where:* `shaded()` in `web/widget/compare.js`; colour `--norm` in
  `web/widget/tokens.css`.
- **13 Nov. The same shading on the whole-recording pages,** under every highlight there
  (differences, missed words, the coloured search finds, the spoken word). Their single
  "Show normalized text" box at the top is unchanged. *Where:* `tools/explorer_page/explorer.js`
  uses `Compare.shaded`; `tools/build_explorer.py` now loads `compare.js`.

- **14 Nov. Cards open as written, not normalized** (replaces 12 Nov, "ticked by default"). The
  audit found cards whose normalized text contradicts their own titles ("$200,000" read as
  "200000 dollars"). The box stays on every card and on the whole-recording pages; it starts unticked.

- **14 Nov. Cards pass a quality check before they are made** (Noah, after three front-page
  cards failed by eye: a Granite card "so different and missing so much" that the error was
  hard to find; a CORAAL clip "very very faint and basically impossible to hear"; an
  Earnings-22 card with no audio). Every card must (1) **have audio**: "As a requirement cards
  should have audio"; a text-only comparison belongs in the data table, not a card, so
  Earnings-22 has no cards; (2) **be loud enough to hear**: speech in the opening clip at
  -42 dBFS or louder; (3) **differ mostly in its own error**: apart from the error the card
  is about, at most one reference word in three may differ. Thresholds are Claude's, set from
  every card's measurements. *Where:* `card_quality()` in `tools/build_site.py`; every card's
  numbers and verdict in `findings/audit/card-quality.csv`.
- **14 Nov. Card clips play at one level** (Noah: "do the volume normalization of the card
  clips now"). Each card clip's speech is brought to -20 dBFS with one gain for the whole clip
  (at most +24 / -12 dB; peaks rounded off smoothly, never clipped) and re-encoded at 96 kbps.
  Shown cards now play between -22.6 and -20 dBFS, against -15 to -40 before. The quality
  check still judges the recording's own level, before the gain: turning a faint tape up turns
  its hiss up too. Only the website's clips change; the engines were given the recordings as
  they are. *Where:* `normalize_clip()` in `tools/clips.py`, `clip_gain()` in
  `tools/build_site.py`; each clip's gain in `card-quality.csv` (`gain_db`).
- **14 Nov. A red circle, not strike-through and red words** (replaces the proof marks of the
  14 Nov "new look" entry). Noah: a casual onlooker could not tell that the struck word was the
  engine's and the red word the correction, and the site must not "insert words into the ASR
  transcription". The engine's wrong words are circled in red, as a proofreader circles a
  word; where the engine left words out, a small red circle marks the gap; the right words
  are only in the reference above. *Where:* `proof()` in `web/widget/compare.js`.

- **14 Nov. No deletion cards** (Noah, after listening to them: the "missed" speech is very clear
  and the engine wrote the surrounding audio very well). He suspects our pipeline (how audio is
  chunked, chunk boundaries, how chunk transcripts are joined) rather than the engines, and
  wants these cards off "even if the investigation gets nothing": they "show implementation
  kinks that might be worked out with forthcoming updates", not the downfalls of ASR as a
  technology. The deletions section stays, with a notice; an investigation of the cause is
  under way. *Where:* `HELD_SECTIONS` and `SKIPS_HOLD_NOTICE` in `tools/build_site.py`.
- **16 Nov. A saved profile is shown, not asked again** (Noah: "every time I login, it asks me
  yes/no are you a court reporter ... if there's an answer saved for my user, it should just
  say 'You're a court reporter.' And then have an 'edit' button"). The account page shows a
  saved profile as a sentence ("You're a court reporter." / "You're a transcriptionist, not a
  court reporter." / "You're neither a court reporter nor a transcriptionist.") with the
  display name and an Edit button; the questions show only when nothing is saved, or after
  Edit (with Cancel). *Where:* `tools/public_page/account.html` and `account.js`
  (`showProfile`); tested in `check_public.py`, which now runs the sign-in checks in test
  mode even with the real Firebase config (so the seven local failures are gone).
- **16 Nov. The site is called "Writing down speech is harder than it sounds"** (was "Where
  speech recognition goes wrong"). Noah: the old name was "too opinionated and self-serving.
  As I saw, there are a lot of errors in official transcripts as well. Sometimes, speech
  recognition goes [right] where a human gets it wrong." Chosen from options backed by the
  findings: Sonnet doubted the record in 8% of the 35,270 disagreements it read (Earnings-22
  30%, EdAcc 3.4%, Supreme Court 2.6%, CORAAL 1.4%); Noah's listening notes call the record
  wrong on 25 of the 169 spots he screened (picked for interest, so not a rate). The name
  holds for both sides. The front page's heading and the data-set pages' "Where it goes wrong"
  section, which are about the engines' errors, are unchanged. *Where:* `tools/site_page/
  site.js`, `front.html`, `build_site.py` (page titles), `tools/explorer_page/explorer.js` and
  the built `explorer/` pages, `check_public.py`.
- **16 Nov. One combined update for the Whisper and Parakeet re-runs** (Noah: "It's OK, we'll
  await the one big update"). Whisper's fixed runs were done first (standard-rule error rate
  6.22 to 5.93% Supreme Court, 16.52 to 16.18% CORAAL, 14.07 to 13.54% EdAcc), but its headline
  rates are not published alone: the site's counts (inserted words, error tables, meaning
  changes, rating pools) would still come from the old runs. The site moves to both re-runs
  in one rebuild after Parakeet's guarded re-read.
- **16 Nov. Cards that show our pipeline come down** (Noah: "We can take down several cards
  actually including the one you flagged, many of them seemingly point out errors in code more
  than errors that are attributable to the ASR models themselves"). Every shown card was checked
  against each pipeline fault found so far (`tools/card_pipeline_check.py`,
  `findings/audit/card-pipeline-check.csv`). Nine came down (67 to 58): six Whisper cards whose
  error the window-jump-fixed run (-whisper-w1) does not make (scotus-27, scotus-28, edacc-27,
  edacc-28, coraal-18, coraal-53), and three Parakeet cards within about 2 s of one of its piece
  joins (edacc-20, edacc-26, coraal-34). The card flagged first (edacc-11, Granite, inside a
  broken minute) was already off the site by the quality check. No card is in a broken minute
  (`findings/integrity/broken-stretches.csv`); Parakeet's cards all predate our re-read of its
  gaps. Still to check: the Supreme Court Parakeet cards against the guarded re-read (queued),
  and the one Nemotron card (scotus-23, not in the integrity sample). *Where:* `keep` = no with
  the reason in `findings/audit/cards.csv`.
- **14 Nov. Deletion rates hidden too** (Noah: "hide the deletion rates too if it's even partially
  our pipeline, because then those results are unreliable"). The check
  (`findings/failures/skips/implementation-check-2026-11-14.md`) found it is partly ours: Whisper's
  long-form windows with word timestamps on, and Parakeet's re-read of blanks (4 s threshold, no
  lead-in). Gone from the front page's five kinds, the data-set and compare tables, and the
  findings page (finding 5); the deletions section says why. They come back after a re-run with
  the fixes. *Where:* `CLASS_COLUMNS`, `SKIPS_HEAD`, `SKIPS_MORE` in `tools/build_site.py`;
  `findings_page.py` page_data().
- **17 Nov. Deletion rates back, three pairs still held** (following Noah's 14 Nov rule that they
  "come back after a re-run with the fixes"). Whisper W1 and Parakeet's guarded re-read are now
  the line-up; the skip audit finds 811 left-out stretches (was 1,267), 145 with any sign of our
  handling (was 330). Held where most still show it: Nemotron on Earnings-22 (70 of 105, depends
  on piece length; not spliced), Canary (8 of 8) and Granite (17 of 32) on EdAcc, near joins.
  The front page's per-data-set figure leaves the held engine out and says so on hover. Deletion
  cards stay off (his 14 Nov rule holds "even if the investigation gets nothing"). The findings
  page's "probe" item stays off: it described re-decoding the old pipeline's skips. *Where:*
  `DELETIONS_HELD` in `tools/site_stats.py`; `CLASS_COLUMNS`, `SKIPS_HEAD`, `SKIPS_MORE`,
  `SKIPS_HOLD_NOTICE` in `tools/build_site.py`.
- **8 Dec. Nemotron on the Supreme Court held back too** (Noah: "Yes", on Claude's advice). Its
  deletion rates had been shown since 17 Nov only because the skip audit could not see its
  spliced runs (`findings/integrity/README.md`, "A blind spot found by the rebuild"). With that
  fixed, 87 of its 107 left-out stretches show a sign of our handling, 73 of them depending on
  piece length: more than Earnings-22's, which was already held. Its error rate stays. CORAAL's
  Nemotron (12 of 48 depending on piece length) stays shown. `SKIPS_HEAD` now counts the held
  pairs from the list, and `SKIPS_MORE` names the new pair with its own counts
  (`held-skips-scotus`, `held-skips-scotus-piece` in `site_stats.py`).
- **17 Nov. Numbers scored as other ASR evaluations score them; "etc." = "et cetera"** (Noah:
  "we should adopt numbers how other ASR evaluation happens"; "I don't think users of my site
  want to see spelling discrepancies, that's not interesting"). Found through his screening:
  5 of the 10 spots he marked "our bug" were numbers. The pipeline applied Whisper's
  normalizer one word at a time, so "nineteen thousand" never matched "19,000" and Nemotron,
  which writes numbers as words, was charged for formatting (Earnings-22 16.33% against 11.98%
  read whole, on the 10 Nov table: last of four against first). The leaderboards (Open ASR
  Leaderboard, Whisper paper) normalize whole texts; Rev's Earnings-21 tags numbers so any
  spoken form matches. Now `standard` reads a run of number words as one phrase (the
  `standard_numbers` rule of 9 Nov, settling the question left open since 10 Nov). "etc." and
  "et cetera" are our own addition (OpenAI's normalizer keeps them apart), in the alternates
  list with "alright"/"all right", in the tradition of NIST's GLM files and Rev's synonym
  lists; the site and paper say it is ours. *Where:* `WHOLE_NUMBER_PHRASES` in
  `pipeline/scotus_asr/scoring/normalize.py`, `ALTERNATES` in `harmonise.py`; every line-up,
  search, judge case and spot rebuilt from it.
- **21 Nov. Two passes: OpenAI's normalizer, then Noah's common-sense rules** (Noah: "1. We
  do an OpenAI normalization pass. 2. We do a subsequent Noah's common-sense normalization
  pass"). Not counted as errors any more:
  - "versus" / "vs." / "v." ("each of these models is being penalized");
  - "subsection" or "sub" said inside a citation ("375 subsection A") and left out of the
    record;
  - digits glued or split, and a full stop inside a number ("170.70" / "17070" / "170 70";
    "3 75 A" / "375(a)"). A decimal with one digit after the point still counts: "2.3" and
    "23" sound different.
  - spacing where it is a writing choice: a hyphen ("red-nosed" / "red nosed"), one written
    word split ("AT&T"), spelled letters ("u s c"), or a pair in the list marked "same".
    The list (1,350 pairs seen 3+ times) has Claude's suggestion for each: same (1,150,
    mostly compound nouns and names: "cash flow", "web site"), different (91, a short
    word run into its neighbour: "on to" / "onto", "may be" / "maybe"), or "your call"
    (109, open or closed changes the grammar: "every day" / "everyday", "set up" /
    "setup"). Noah: unmarked rows "follow suggestions", and the grammar pairs are
    "forgiven until marked". His own marks win. The paper's AI-use statement says
    Claude's suggestions decide the pairs he has not marked.

  The old joining rule went the other way too, and is replaced. It joined any two words
  whose joined form appeared anywhere in the texts, so "are a" matched "area" (Noah:
  "legitimately sounds like bugs"). Now a spacing difference is forgiven only at the spot
  where it happens, and only for the reasons above. Measured before the change, these
  differences were 0.4-0.9% of each engine's errors on the Supreme Court and 0.1-0.5% on
  the other data sets; Nemotron and Qwen3 (spaced initialisms, split digits) and Whisper
  (versus) were hit most. "clause" is not dropped: in "the Due Process Clause" it is a word
  of the name, and records really do leave it out. The verbatim rule forgives the spacing
  and digits but not "versus" against "v.", which is style. *Where:* `harmonise.py` (its
  introduction lists the rules), `respace()` called from `align_words()`, Noah's pair list
  `pipeline/scotus_asr/scoring/spacing-pairs.csv` (built by `tools/spacing_pairs.py`).
  Every line-up, search, judge case and site number is to be rebuilt from it (not yet done
  on 21 Nov; see WHERE-I-LEFT-OFF).
  - **"can not" = "cannot", on both sides** (added by Claude the same evening, to keep the
    negation cards). OpenAI's normalizer expands "can't" to "can not"; the old joining glued
    it back to "cannot", so the record's "can't" against an engine's "can" was one word
    swapped. Without it the error is a lone "not" left out: the same one error, but not a
    clean swap, and 9 of the 61 cards on the site (the "can't" / "can" negation cards) were
    touched. `join_cannot()` in `harmonise.py`.
  - **Contractions match either word they can stand for** (Noah, 21 Nov: "Do they have
    similar issues where they're getting converted two times"). Checked every "n't" form:
    each equals its spelled-out form ("didn't" = "did not") and against the bare verb
    ("didn't" / "did") counts one error, the left-out "not"; only "can't" needed a rule,
    because "cannot" is a word. But "'d" (had or would) and "'s" (is or has) were charged a
    word against the other expansion. OpenAI's normalizer reads "'d" as "would" and "'s" as
    "is" except before "been", "gone", "done" or "got", and it can only see that next word
    when it is given whole sentences; ours is given one word at a time (to keep each word's
    timestamp), so even "I'd gone" became "I would gone" (our fault, like the numbers on
    17 Nov). "I'd seen" and "it's had" it gets wrong either way. Charged: 116 / 157 / 16 / 33 times
    for 'd and 312 / 73 / 76 / 521 for 's (Supreme Court / CORAAL / Earnings-22 / EdAcc;
    0.02-0.22% of errors). Now where one side wrote the contraction, the other side's
    spelled-out word decides (`settle_contractions()`). Also "shan't" (OpenAI's normalizer makes
    it "sha not") = "shall not", and "o'clock" kept as one word (given a whole sentence,
    OpenAI's normalizer turns "5 o'clock" into "50 clock").
    "ain't" is left alone: it is a dialect word, and an engine writing "isn't" for it is
    an edit the study counts.
- **17 Nov. The compare page: one filterable chart per section, no tabs over a table** (Noah:
  "The lower table awkwardly jumps around as I click through different dataset tabs, but I
  don't think the table and dataset tabs are both needed. This should be one unified
  visualization where the user can filter data"; the kinds of error "should be by dataset
  and/or model(s), and the user should be able to interact with it"). Small panels of bars,
  one per data set or, with "Group by", one per engine; chips above turn engines and data sets
  on and off; the kinds chart picks one kind at a time (edits run ~30 an hour against under 1
  for the rest, so a shared scale would flatten them). One scale per measure whatever is
  filtered, engines in a fixed order, each in its own colour, so nothing jumps. Every bar
  carries its value; the tip (above the bar, as decided 13 Oct) gives the rank or the hours.
  The kinds are now per engine rather than averaged over four, and "Judged real reversals"
  (the rule's negation rate times Sonnet's share, per engine) replaces the two judged
  columns. *Where:* `Chart.facets` in `web/widget/chart.js` (styles in `tokens.css`),
  `tools/site_page/compare.html`, `compare()` and `opposite_share(corpus, engine)` in
  `tools/build_site.py`.
- **17 Nov. The rule's negation counts are "Negations lost or added", with Sonnet's whole
  split** (Noah: a count called negation errors that Sonnet calls reversals only half the time
  "sounds illogical"). The rule counts negation words that differ; Sonnet's verdicts on the
  3,491 it read: 58% opposite, 24% changed, 10% garbled, 4.5% reworded, 4% same, so "not a
  reversal" is mostly still damage. Examples read with him: "if I'm not mistaken" for "Am I
  mistaken?", "No, Your Honor, it doesn't" losing "it doesn't", "neither" for "either" in a
  double negative. The compare page's note and each bar's tip give the split, worked out at
  build time; the data-set pages' per-hour column is renamed. The card sections and the front
  page keep "Negation errors": their cards are the judged reversals. *Where:* `CLASS_COLUMNS`,
  `SUBKIND_COLUMNS`, `opposite_share()` (`verdicts`) in `tools/build_site.py`;
  `tools/site_page/compare.html`.
- **17 Nov. Granite starts hidden on the whole-recording pages** (Noah: "I frequently feel
  like there must have been some serious bugs in our granite runs ... its errors are unlike
  the others. That warrants an investigation, but ... in the meantime, it should be unchecked
  by default"). Visitors can still tick it. The saved choice moved to a new key
  (`explorer.hiddenEngines`), so browsers that saved one before start from the new default.
  Granite stays in the error rates and the compare page; the investigation (an integrity
  re-decode of a sample of its EdAcc errors) runs after the numbers rebuild. *Where:*
  `hidden` in `tools/explorer_page/explorer.js`. Deployed 17 Nov on its own (public/ was the
  16 Nov build otherwise).
- **18 Nov. Granite stays hidden by default**, after the investigation. Its broken EdAcc
  minutes were repetition loops; they were re-read in 30-second pieces and spliced in, but
  it is still the weakest engine and runs only on EdAcc (Noah: "stay hidden for granite").
- **18 Nov. Cards should carry weight, not only a clean reversal** (Noah: "one of the
  headliners on the home page is about if a guy should or shouldn't listen to a band ...
  to lay people, if the discrepancies seem to be only about trivialities, they can wrongly
  assume that people speak casually when it's unimportant and well and formally when the
  stakes are high"). The band card (EDACC-C63, Whisper) topped EdAcc because its hand score
  (interest 5, clarity 5) measured how cleanly the meaning flipped, not what was at stake.
  Noah then asked for the whole Sonnet batch ("just do the whole $10"). What was built:
  - **A weight score, 0-3**, from the judge (prompt 0.7, `findings/judge/README.md`): how
    much rides on what the speaker is saying, judged on the subject and never on how
    casually or in what dialect it is said.
  - **Cards are ranked by weight first**, then as before; at equal weight a hand-read card
    comes first. Weight 0 (no content) is never a card. Hand-read and judged cards now
    compete on one score (hand-read ones used to take up to 8 of 12 places whatever they
    were about), and the turn-taking between subkinds runs within each weight.
  - **Each data set's front-page headliner needs weight 2 or more**: a reversal if one
    passes, else a changed fact, else the top reversal whatever its weight.
  - The cards' note says they are sorted first by what is at stake and that the counts
    include every error.
  - **Hand-read cards whose error a repair took away are off** (eight of them, among them
    the Supreme Court "$200,000" and several "invented" cards from before Whisper was run
    again): their errors were our pipeline's, not the engines'.
  - The cards the new order brings up (67, never fact-checked) were checked the way the
    first 192 were before any is shown (`findings/audit/README.md`).
  *Where:* `candidates()`, `pick_judged()`, `card_plan()`, `front()`, `hand_case()`,
  `still_found()` in `tools/build_site.py`; `tools/stakes_cases.py`;
  `tools/card_evidence.py --new`.
  - At equal weight the front page takes the error the most other engines got right (plainly
    the engine's own), and its sentence says how the headliners are chosen.
  - Published 18 Nov with the rebuilt searches (numbers read whole, Granite's loops re-read):
    77 cards (Supreme Court 23, EdAcc 20, CORAAL 34). Headliners: Liu, "is an equitable
    remedy" to "isn't" (Qwen3); "I can get too distracted" to "can't" (Whisper, EdAcc, the
    mildest: EdAcc is friends chatting, and 3 of its 357 candidates scored 3); methadone,
    "then they become dependent" to "didn't become" (Whisper, CORAAL). The data page's
    checks of our own work became their own bundle (`tables-checks.json`) to stay under
    the host's 16 MB a file.
- **18 Nov. Every card has a page of its own, and a "Share this card" button** (Noah: "a
  user could click share this card, and it'd be a link to just that card instead of the
  whole site"). The page is `card-<data set>-<number>` (e.g. `/card-scotus-002`): the card
  as drawn on its data set's page, a line saying where it comes from, a short "How to read
  it", and links to its section, its data set's page and the front page. On a phone the
  button opens the share sheet; elsewhere it copies the address (without ".html").
  - **Cards stay drawn in place on the data-set pages, not embedded as separate pages**
    (iframes): 77 frames would each load the player, need their heights fitted, and could
    not stop one another's audio. The reader sees the same card either way.
  - **Addresses last.** `findings/site/card-ids.csv` keeps every card ever published; a
    card keeps its number while it matches the same data set, recording and engine within
    1 s (the timing repairs move starts a little). A card no longer shown keeps its page,
    saying it is no longer shown and linking to the cards shown now, so a shared link
    never breaks.
  - **Link previews.** Every page now has Open Graph tags; a card's preview is its title
    and its caption. No preview image yet.
  *Where:* `assign_card_ids()`, `card_pages()` in `tools/build_site.py`;
  `tools/site_page/card.html`; `share()` in `web/widget/cards.js`; `head_extras()` and
  `card_description()` in `tools/build_public.py`; the card-page checks in
  `tools/check_page.py`.

18 Nov. Cards keep weight then severity as their order; Noah's own rating by ear moves a
card. He asked whether his screening and Sonnet's answers had been brought together by a
model. Tested on 283 rated spots: the order already predicts his 4-5 ratings (AUC 0.73), a
fitted model with distance, negation and versions did no better (0.74), so no model. His
rating of a card's spot: 5 up a weight step, 4 half, 1-2 below every card not rated down,
"our bug" or inaudible off; front-page headliners never rated 1-2, and at equal weight the
one he rated higher. Weight floors stay Sonnet's (findings/screening/card-model.md).

18 Nov. The smoothing page reads sample v2 (Noah: "Yes switch it"). v1 (12 Nov) came before the
"hm" rule, the Whisper/Parakeet/Nemotron repairs and numbers read whole; much of v1's "Parakeet
adds words" was our pipeline. Every number on the page is computed from the sample; the one typed
phrase ("the main ones barely move") now follows the numbers. The example clips are drawn from the
new sample. Comparison in findings/smoothing/README.md ("Sample v2").

18 Nov. Open for discussion with Noah: one method for what the site features (cards, and the
rating page's clips), combining impact (Sonnet's weight), seriousness (a reversal or changed fact)
and audible ambiguity, rewarding errors that are several at once; possibly a model fitted to his
ratings. What "audibly ambiguous" should mean is not yet decided.

19 Nov. Noah on the card-picking discussion:
- **"Audibly ambiguous": "you know it when you hear it."** It means one input that can throw off
  both people and engines, because someone misspeaks, stutters or coughs. It covers all three
  readings offered: a listener could hear it two ways, the engines split, and the human record
  may be the one that's wrong.
- **Worst error class: putting words in someone's mouth** (invented words). This overlaps with
  reversing the meaning.
- Noah suggested a random-forest-type model instead of a hand-made formula. Agreed to try it
  against the simple order on the same cross-validation, after he rates more card spots. Not
  implemented yet.

20 Nov. **Cards are ordered by the card-picking ensemble**, replacing weight first. On 74
random card candidates Noah rated, weight-first ordering was at chance (0.47 within data set);
the fitted models scored 0.72-0.95, but which one won changed between batches, so the site
averages four of them (v2 boosting, v3 logistic, forest and boosting; each model's scores
turned into percentile ranks within the data set, then averaged). Sonnet's weight stays as a
floor (1 for a card, 2 for a front-page headliner); Noah's own rating still moves a card. The
front page's "only this engine erred" tie-break and the take-turns-by-subkind rule are gone.
Details: `findings/screening/card-model-log.md`, `findings/screening/card-model-ensemble.md`.
Hand-read cards outside the scored pool get no score and sit at the bottom of their section.

20 Nov. **No card where most engines agree against the record** (Noah: "it is an academic
integrity question"). A card is shown only if more than half of the other engines wrote what
the record has. Where most engines agree with each other against the record, the record may
be the one in error, and that is not yet analysed. Noah's hypothesis: the human record's
errors are mostly typos (mis-entries), some omissions or mishearings; the engines' are partly
mishearings and partly a language model's guess at what was meant, a meaning insertion, which
is a different kind of error from a typo. Until the analysis is done (WHERE-I-LEFT-OFF.md,
open work) those cards stay off, however interesting. This took 20 cards off (listed in `findings/audit/record-disputed-cards.csv`), among them
Granite "can" for "can't" (EdAcc) and 6 of CORAAL's 10 dialect-edit cards, where every engine
standardized the same word. Five more cards moved up and were fact-checked (Claude, from the
text). 62 cards shown. *Where:* `record_backed()` in `tools/build_site.py`; the same rule in
`unchecked_top()` in `tools/card_evidence.py`.

20 Nov. **No two cards on a page share a title** (Noah, after two Supreme Court cards both read
"Qwen3 substituted “interstate” for “intrastate”"). The higher-ranked card stays and the next one
down takes the other's place, if one has passed its fact-check; the Supreme Court's changed-facts
section had none left, so it shows 8. *Where:* `section_cards()` in `tools/build_site.py`.

20 Nov. **Card titles say who wrote what, the human first** (Noah: "model substituted x for y" is
too strong; "it implies that there's a supposed ground truth everyone would agree on"). Titles now
read "The court reporter wrote “can't”; Qwen3 wrote “can”"; "…; Qwen3 wrote nothing there" for a
word only the human has; "Parakeet wrote “…” in a pause, where the court reporter wrote nothing"
for one only the engine has. The human is named by data set: the court reporter (Supreme Court),
the research assistant (CORAAL), the transcriber (EdAcc), Rev's transcriber (Earnings-22). The
verbs "substituted", "deleted", "inserted" and "standardized" are gone from titles; captions keep
saying what the difference does to the meaning. EdAcc's words stay in its transcribers' capitals.
*Where:* `card_title()` in `tools/build_site.py`; `WHO` in `tools/reference_by.py`.

20 Nov. **"Ground truth" in quotes, italic, with a hover note: "…according to a fallible
human."** (Noah). It uses the statistics' dotted-underline hover box, so it works with mouse,
keyboard and tap. And **correctness is suggested, not certain** (Noah: "the language should
reflect that"). The section names stay the field's terms of art (Negation errors, Semantic
errors, Insertions and hallucinations...), but the sentences under them now treat the human
transcript as what a person heard: "The engine says the opposite of what the human transcriber
heard"; "A word or a number differs from the human transcript"; "The engine leaves out a stretch
the human transcript has"; "Where the human transcript keeps the speech word for word, the engine
tidies it". The cards' intro now reads "The likely errors…" and adds: "Each one is a place where
an engine and the human transcript disagree; the human transcript is the better bet there, not a
certainty, so listen and judge." Sonnet's captions ("The judge's reading: …") are left as the
judge wrote them, since they are labelled as its reading. *Where:* `LABEL` in
`tools/reference_by.py`, `web/widget/compare.js`, `tools/site_page/smoothing.html`, the italic
rule in `site.css`; `SECTIONS`, `FRONT_HEADS`, `WRONG_INTRO` in `tools/build_site.py`.

20 Nov. **The front page's second section is "More negation errors"** (Noah), and so it now
shows only negation errors: the top one from each other data set with audio. Before, a data set
with no high-stakes reversal sent a changed fact instead (EdAcc's "MUSLIM"/"missing" and
CORAAL's "kill you"/"keep"), which the new heading would have mislabelled. *Where:* `front()` in
`tools/build_site.py`.

21 Nov. **The "a lot rides on it" line is built from the cards actually shown** (code review).
A data set with no high-stakes negation error still sends its top one, but never one Noah rated
1-2, and the line then names that data set as having none rated that high. Today all three
picks are high-stakes, so the line reads as before. *Where:* `front()` in `tools/build_site.py`
(`oppositeStakes`); `front.html`.

21 Nov. **The front page's examples say "nothing: a pause" only for words added in a pause.**
An added word mid-speech, such as an added "not", shows "nothing". *Where:* `kind_example()` in
`tools/build_site.py`; `front.html`.

20 Nov. **A card Noah has rated by ear counts as checked by ear** (Noah: "I would say many of
these have been checked by ear"). Each card's footer says "Checked by ear." when Noah rated its
spot on the rating page, whatever the rating. The general lines say Noah has listened to many of
the cards, not that none is checked; the judged cases as a whole are still "only some". The
picking note now says the order comes from a machine-learning model trained on Noah's ratings.
*Where:* `"heard"` in `section_cards()` and `JUDGE_NOTE` in `tools/build_site.py`; `front.html`,
`ai.html`, `compare.html`, `data.html`.

## Data page and whole-recording player

- **18 Nov. The whole recordings featured much more prominently** (Noah: "For each dataset
  page, there should be a button towards the top to see all recordings and transcripts").
  Each data-set page has a filled "Listen to all 258 arguments" button beside "Go to the
  data set" (Earnings-22: "Read all 125 calls"), and "Every recording, start to finish"
  moved up from near the bottom to just under the big picture, as a tinted panel with the
  counts, hours and a large button. The front page's data-set doors have the same button
  in place of a small link. Counts come from the public catalog (every recording on the
  three data sets with audio plays there). *Where:* `whole_recordings()` in
  `tools/build_site.py`; `#listen-top`, `#whole` in `tools/site_page/dataset.html`;
  `.listen-button`, `.whole-panel` in `site.css`.

- **23 Oct. Go deep on one recording.** Pick any recording from any data set and see
  everything about it: the audio, the reference and every engine's transcript, with the
  text following the audio. The audio decision: what fits goes on the website, with a full
  local copy on the laptop.
- **29 Oct. One table of all the ASR work,** with a viewer to search and filter it, in
  place of a long list of CSV files.
- **29 Oct. The whole-recording player on far more recordings,** with errors highlighted
  in advance so a listener can wait for them, player controls, and a back-to-top button
  that stays on screen.
- **6 Nov. Each data-page row should play the clip of its own error,** instead of opening
  the whole recording and leaving the visitor lost.
- **11 Nov. "All audio that's allowed from a licensing point of view."** Every recording
  whose licence allows it has its audio on the public site. Earnings-22 has no audio
  licence, so its audio is not played (see Licences).
- **13 Nov. Rows with audio first.** The box that limits the table to rows with a clip is ticked by default;
  untick it for the text-only rows. *Where:* commit 1e781f8.
- **13 Nov. Full-width tables** on the data page (it was "annoyingly narrow"). *Where:*
  commit 03ffc11.
- **8 Dec. Two more bundles of tables: "The smoothing study" and "Severity and ratings by
  people"** (Claude, to keep each file under the host's limit; no change to what is shown).
  The catch-all "Experiments and checks" bundle had grown from 86 tables (21.3 MB, 24 Nov) to
  213 (28.7 MB), past Cloudflare Pages' 25 MiB a file, and the public build stopped. *Where:*
  `GROUPS` in `tools/build_data.py`.
- **12 Dec, late evening. Noah's own row-by-row ratings come off the data page** (Noah, 11 Dec,
  about the public repository: "Leave my ratings out"). An audit of the data page found it was
  still publishing them: `bundles()` in `tools/build_data.py` puts every CSV under `findings/`
  into the downloadable tables unless `LEAVE_OUT` names it, and the 11 files that
  `.claude/skills/publish-public/exclude.txt` keeps out of the public repository were not named.
  They had been on the data page since each was added (between 15 Nov and 8 Dec): the severity
  ratings (`severity/noah-100.csv`, `noah-100-phone.csv`), `context-judge/answers.csv`,
  `human-value/answers-shared-noah.csv`, `whose-error/answers.csv`, the two
  `error-kinds/.../listened.csv`, `audit/record-disputed-cards.csv`, `screening/labels.csv`,
  `screening/rerate.csv` and `spots/listening.csv`. Fixed: `build_data.py` now reads the
  `asr-capstone/findings/` lines of `exclude.txt` (`private_files()`) and leaves those files out,
  so there is one list and the two cannot drift apart; the build stops if the list cannot be
  read. The files themselves are unchanged, and the totals and agreement tables made from them
  are still published. Published 22:13 on 12 Dec, 0 failures from outside. Older Cloudflare deployments were not deleted and
  may still serve the old tables at their own preview addresses.
- **12 Dec, night. The smaller tables in three tiers, and a keep-list** (Noah: "the website
  exposes a lot of csvs, and I'm wondering if that's overkill. A lot of them seem to be internal
  and for development and the end user would probably just be confused seeing them." Then, on
  the audit's three counts: "you can have the 117 more prominent, the 201 for re-running analysis
  somewhere else but still accessible, and then the rest don't need to be there."). The third tab
  ("The smaller tables", was "The other tables") had 584 tables in 9 groups named after folders,
  most with only a file name. Now:
  - **Tier 1, 110 tables, shown first:** those that back a number, chart, card or claim on the
    site, in 9 groups named for the page they back (error rates 21, how errors are counted 24,
    the error searches 14, the example cards 5, the fact-checks 4, severity 9, audio 17, the
    smoothing study 7, which words go wrong and engines combined 9), each with one line saying
    what a row is.
  - **Tier 2, 269 tables, "For re-running the analysis":** under tier 1, folded shut, in 11
    groups. Results by recording, the judges' cases and answers, the hypothesis tests' tables.
  - **Tier 3, 206 tables, not on the site:** pilots, the September seven-engine run folders,
    superseded runs, samples and queues drawn for rating, dated rounds of the card and claim
    checks, re-decode logs. One sentence on the page links to the public repository's
    `findings/` folder, where they stay.
  The audit's counts (117, 201, 277) came from a rule about file names; these come from each
  folder's README. Most of the difference is `severity/`, `human-value/` and the two overnight
  folders, which the rule called internal and which hold results (tier 2).
  **A table is on the site only if the keep-list names it.** The list is
  `tools/data_tables.csv`, one line per table: tier, group, path under `findings/`, description.
  A new CSV under `findings/` that no line names stays off the site, and the build prints it
  under "not sorted yet". To add a table: add a line with tier 1 or 2 and a group key from
  `TIER_1` or `TIER_2` in `tools/build_data.py`, then `rebuild.py --from data`. The private
  ratings stay guarded twice: a tier 1 or 2 line that matches a file in `exclude.txt` stops the
  build. The 5,000-row cap is unchanged (two tier 1 tables are cut, `normalizer/spots.csv` and
  `spots/spots.csv`, and the page says so). The two big tables and the files other pages link
  to are untouched. The bundles went from 68.4 MB to 43.6 MB. The counts in the page's
  sentences come from the build (`tables.json`). *Where:* `tools/data_tables.csv`;
  `keep_list()`, `sort_tables()`, `write_tables()` in `tools/build_data.py`; `#panel-other` in
  `tools/site_page/data.html`. Published 22:42 on 12 Dec, 0 failures from outside.
  **Still open:** the old bundles `tables-experiments.json` and `tables-judge.json` are gone from
  the deployment (a request with `?x=1` added answers 404), but at 22:44 Cloudflare's cache was
  still answering the plain addresses with the old files (`CF-Cache-Status: HIT`,
  `s-maxage=604800`, a week). The cached `tables-experiments.json` is the copy from before 22:13
  and still holds five of Noah's ratings files. It should lapse by itself within a week of when
  it was cached (about 19 Dec); clearing it sooner is done in the Cloudflare dashboard, by Noah.
  (Closed at 22:59 the same night: next entry.)
- **12 Dec, night. The two removed bundles' addresses now redirect; there was no week-long
  header of ours to shorten** (asked "Want me to shorten that storage time for the site's data
  files and republish?", Noah: "sure"). *What was set:* nothing in this project. `_headers`
  never named `data/`, and the site's data files were and are served with Pages' default,
  `Cache-Control: public, max-age=0, must-revalidate` (checked on `tables-rates.json`,
  `errors.csv` and `stat-audio-hours.csv`): a changed file shows at once. *Why it was a week:*
  the `public, s-maxage=604800` came from Cloudflare Pages itself. Pages keeps every file it
  has served, in each data centre that served it, and goes on answering at the same address
  for up to a week after a deployment drops the file, so that a page loaded before an update
  can still fetch what it names. It marks those answers `CF-Cache-Status: HIT` and
  `X-Robots-Tag: noindex`. No setting turns it off, so there was nothing to shorten.
  *What it is now:* the two old addresses, `/data/tables-experiments.json` and
  `/data/tables-judge.json`, answer `302` to the data page (`/data`) with a 20-byte body. Pages
  looks at `_redirects` before any file, kept or not, so the redirect displaces the kept copy.
  Before, at 22:53: `200`, `CF-Cache-Status: HIT`, `Age: 3399`, 19,954,940 bytes, naming all
  five of Noah's ratings files. After, at 23:07 and again later: `302`, `Location: /data`, no
  table contents. Caching of everything else is unchanged. **For any file taken off the site
  that must stop answering at once, add its address to `GONE` in `tools/build_public.py`;** the
  build stops if a file is published at a listed address, and `check_public.py` checks each
  redirect locally and from outside. The two lines can go after 20 Dec. Not covered: older
  deployments at their own preview addresses (not deleted), and anyone who downloaded the
  bundle before 22:59. Checked from one place only (Cloudflare's Newark data centre); the
  redirect is part of the deployment, so it should hold everywhere. *Where:* `GONE`,
  `redirects_file()` in `tools/build_public.py`; `removed_files()` in `tools/check_public.py`;
  `hosting/cloudflare-readiness.md`, section 5. Published 22:59 on 12 Dec, 0 failures from
  outside.
- **12 Dec, night. The per-second table is a release on GitHub, and the data page links to it**
  (Noah: "Could we host the master files somewhere else, and just have links to them?" Then:
  "The github release is fine for just the seconds table."). *Why not on the site:* Cloudflare
  Pages takes 25 MiB a file, and the table is 114 MB as Parquet and 210 MB as gzipped CSV.
  *What it is:* one row per second of the 730 recordings in the four data sets, 2,255,319 rows
  and 217 columns: each engine's counts of correct, substituted, deleted and inserted words,
  and the measurements of the audio in that second. Measurements only: no audio and no
  transcript text. *Where it is:* release `data-seconds-2026-12-12` of the public repository
  (`nono638/scotus-asr-capstone-public`), three files: `scotus-asr-seconds-2026-12.parquet`,
  `scotus-asr-seconds-2026-12.csv.gz` and `COLUMNS.md`, which explains every column. **Noah
  uploaded it himself through GitHub's web page,** because the GitHub command-line tool is not
  installed on this laptop. *Licence:* CC BY-NC-SA 4.0 for the table as a whole, the strictest
  of its sources' terms (CORAAL's), with the credits in the release notes. The release notes
  follow the project's notes on two points: the Supreme Court's transcripts are "posted free, no
  licence stated", and no source states a licence for the Earnings-22 audio. **The words table
  was held back:** only the seconds table is published, and the site does not mention the other.
  *On the page:* a fourth tab on the data page, "Every second (download)", after "The smaller
  tables", so the first two tabs are as they were. It says what the table is and that it is too
  large to show, links the Parquet file, the gzipped CSV and the column guide, and names the
  licence with a link to the release page for the credits. **The facts are in one file,
  `tools/seconds_release.json`:** the tag, the four addresses, the two sizes in bytes, the rows,
  columns and recordings, and the licence, as read from the release on 12 Dec 2026; its note
  says how to update it after a new release. The page prints the rows, columns and sizes from
  it. The 730 recordings are counted from `findings/recordings.csv`, and the build stops if
  that count and the file's differ. *Checks:* `check_page.py` and `check_public.py` open the
  tab (on a phone too) and compare its links and numbers with the file; `check_public.py
  --live` asks GitHub for each of the four addresses and expects 200, and the two sizes to
  match. A missing file fails the check. GitHub refusing for a while (a rate limit, a server
  error, no connection) only warns, because that says nothing about the page. *Where:*
  `tools/seconds_release.json`; `seconds_release()` in `tools/build_data.py`; `#panel-seconds`
  in `tools/site_page/data.html`; `check_seconds_release()` in `tools/check_public.py`. The
  release notes are saved at `D:/scotus-corpus/experiments/audio-conditions/full/master/release/`.
  Published 23:41 on 12 Dec, 0 failures from outside, the four GitHub addresses among the checks.

## Rating page and accounts

The full record is `hosting/EVALUATION-DESIGN.md`. In short:

- **8 Nov. A real host with a database now,** not a private preview: people log in, rate
  clips and transcripts, and their answers are kept for analysis.
- **10 Nov.** Blind rating (who wrote each version is shown only after saving); no feedback
  at the time, with a profile dashboard after 24 hours; five sources (the official record,
  Nemotron, Qwen3, Whisper, Parakeet); targeted clips where the transcripts or judges
  disagree, not random ones; a hidden "verified by Noah" mark on each profile.
- **10 Nov. No demographics.** Only: are you a court reporter, and if not, a
  transcriptionist? (Age and race were considered and dropped.)
- **10 Nov. Punctuation.** Raters should judge the words against the sound, not pick the
  best-punctuated version; no "show punctuation" switch. Noah said this "warrants more
  discussion".
- **11 Nov. "Can't make out the audio"** is one of the answers. *Where:*
  `tools/public_page/rate.js`.
- **11 Nov, Noah's first ratings.** Problems he hit: cross-talk clips where every version
  was wrong only because of speaker changes, and versions whose text covered different
  stretches of the audio ("not an apples to apples comparison").
- **13 Nov. Admin dashboard:** how many accounts, when each was made and how many ratings
  each has given, by display name, never email. Later, perhaps, totals for everyone (number
  of raters, clips rated) without the detail. *Where:* `tools/public_page/admin.*`.

- **15 Nov. Noah screens spots before other raters see them.** "A lot of these ASR errors
  are, in my opinion, a bit boring. So it's hard to ask someone to evaluate boring errors."
  The score picks likely-interesting spots; he marks each interesting, boring or "looks like
  our bug"; interesting ones go first in the targeted pool, boring and bug ones are never
  targeted. Spots with fingerprints of our pipeline (`suspect`) are never sent to raters
  ("is it possible to handle all of them? That makes this work more robust"). A random slice
  stays, so the raters' answers can still measure the judges honestly. *Where:*
  `tools/screen_spots.py`, `screened()` and `suspect()` in `tools/build_spots.py`;
  `findings/screening/README.md`.
- **15 Nov. Screening answers on a 1-5 scale** (Noah: "more granularity, than 1 or 2"), plus
  "looks like our bug" and "can't make out the audio"; screening clips levelled to -20 dBFS
  as the cards are (the first clip was "too faint to hear"). *Where:* `tools/screen_page.html`,
  `clip()` in `tools/screen_spots.py`.
- **15 Nov. Screening on the admin page of the live site** (Noah: "put it on the admin page"),
  so it works from a phone. The queue and the answers are admin-only Firestore documents
  (they name the engines and the judges' verdicts, which would undo the rating page's blind);
  only the levelled clips are public files. *Where:* "Screen spots" in
  `tools/public_page/admin.html` and `admin.js`; `screening/` and `screen_answers/` in
  `hosting/firestore.rules`; `findings/screening/README.md`.
- **15 Nov. Supreme Court a narrow majority of screened and rated spots** (Noah: "I'd want it
  to be majority supreme court, but a narrow majority that way"): 55% Supreme Court, 22.5%
  EdAcc, 22.5% CORAAL, in the screening queue and in the rating page's targeted and ordinary
  pools. Before this the first queue was 14% Supreme Court and the targeted pool 11%, mostly
  because spots were drawn only from the 23 Supreme Court arguments (and 46 CORAAL tapes) in
  the claude.ai artifacts' 245 MB audio set; they now come from every recording the public
  site plays. Each draw is stratified by data set and `p_pick` is the chance within it.
  *Where:* `SHARE` in `tools/build_spots.py` and `tools/screen_spots.py`.
- **23 Nov. Raters do Noah's blind listening task too** (Noah: "we could ask users to do this
  type of evaluation also"). The 155 spots of the whose-error sample that the site may play
  (Earnings-22's 40 left out) join the rating page as ordinary spots with two rows, the
  record's line and the engines' (for the one-engine negation group, that engine's), blind as
  always; the reveal says "the official record" and "most of the speech engines" or the
  engine's name. Order: Noah's 5s first, then these and the rest of the targeted spots taken in
  turn, which halves how fast raters reach the other targeted spots (the 22 Nov order, amended
  here). One new optional answer for every spot, under the versions: "The audio fits more than
  one version: I can hear it, but I can't tell which was said" (`ambiguous`, guidelines 1.2),
  the rating page's form of "legitimately ambiguous" on his page. The follow-up on his page
  (a slip of the fingers or a mishearing) stays his alone: a lay rater can't tell a steno
  mis-stroke from a mishearing. Purpose: how often other listeners agree with a court reporter
  on the same blind spots. CUNY HRPP review is still needed before outsiders' answers are
  reported. *Where:* `tools/listening_spots.py` (spots not in spots.csv but in
  `findings/spots/listening.csv`), called by `tools/build_spots.py`; `rate.html`, `rate.js`,
  `backend.js`, `admin.js`, `hosting/firestore.rules`, `tools/read_ratings.py`.
- **24 Nov. The listening spots go highest impact first** (Noah: "most evaluators are not
  going to be willing to do hundreds of evaluations like I did so we have to make sure we ask
  them the high-impact ones first"). Every rater walks the same targeted list, and a spot is
  offered until it has 3 raters, so the front of the list is what gets answered. The listening
  spots were in a random order; now: Supreme Court negation (29), Supreme Court steno
  near-misses (30), CORAAL and EdAcc negation (44), the rest (52). Within each group the spots
  Noah has already answered come first, so even a few raters give a check on his answers. Still
  taken in turn with the interest-ranked spots, for engagement, after his 5s. *Where:*
  `listening_spots.priority()` and `order()`.
  Correction, later on 24 Nov (the description, not the decision): spots with fewer than 3
  raters are offered first, then those with fewer than 5 (`FEW`, `ENOUGH` in `rate.js`). The
  counts do not update by themselves: the page reads `stats/coverage`, which changes only when
  Noah publishes the tallies on the admin page. Until then every rater gets the same front of
  the list. There are no check clips at present, so about 1 offer in 10 is an ordinary clip and
  the rest are targeted. Live order checked against the built file the same day: they match.
- **24 Nov. The ordinary clips are fixed.** The 200 drawn on 24 Nov are kept in
  `findings/spots/ordinary.csv` and reused by every rebuild; one is replaced, from its own data
  set, only when it becomes unusable or when Noah's own rating moves it to the front of the
  targeted list. Before, a small change in the pool redrew nearly all of them (176 of 200 that
  morning), so each would have gathered few raters. *Where:* `build_spots.fixed_ordinary()`.
- **24 Nov. `reveals.json` is now `transcript-sources.json`**, and the admin panel is "Upload where
  each transcript came from" (Noah: "who" sounds like the raters, and most lines are written by
  engines; `answersToReveal` was not used because "answers" means the raters' answers). The
  database's collection is still `reveals`. The site checks refuse both file names.
- **24 Nov. Two questions about the clip, and new wording for the versions (guidelines 1.3).**
  Noah: "can't make out the audio" "shouldn't be something you can choose for every option. It's
  sort of a prior to choosing". Asked once, above the versions: "How clearly can you hear each and
  every word?" (his wording) Clearly / With some difficulty / I can't make them out; someone who
  can't may save without judging the versions. Asked once, below the versions: "Could the audio
  fit more than one version?" No / Possibly / Yes, I can't tell which was said, in place of the
  optional tick of 23 Nov. Both must be answered. Noah first proposed a six-step scale of
  ambiguity; three steps were agreed, because few raters see each clip and because hard to hear
  and ambiguous are different things (of his own 77 whose-error answers, 20 ambiguous, 1 inaudible).
  Each version is now: Matches the audio / Wrong, but the meaning is the same / Wrong, and the
  meaning changes (Noah: "small slip, harmless" should say the meaning is preserved). The stored
  keys are the same (right, harmless, wrong), so answers from before and after compare. The AI
  judge's "Right" on the account page keeps its word: it never hears the audio. *Where:*
  `rate.html`, `rate.js`, `backend.js`, `account.js`, `admin.js`, `hosting/firestore.rules`,
  `tools/read_ratings.py` (`hearing`, `fits`; `ambiguous` is derived from `fits`).
- **24 Nov. `transcript-sources.json` may go in the public GitHub repository.** Claude suggested
  leaving it out; Noah: raters can look it up if they want, "there's no cash prize", so leaving it
  out is overkill. Claude agreed. Say raters were not told who wrote each line, not that they
  could not have known. It still never goes on the website itself.
- **24 Nov. Publish the tallies once a day on its own, at least for the rest of 2026** (Noah).
  `tools/publish_tallies.py`, run at 9:00 every day by the Windows scheduled task "Publish tallies" on
  the 5090 laptop (or when the laptop is next on), as a robot account that may only list the answers and write the counts (`isRobot()`
  in the rules). Noah made the account and gave it permission (`config/robot`) himself. No end date. Not Firebase's
  scheduler (paid plan) nor a cloud job (a credential held by another company).

## Hosting, publishing and licences

- **8-11 Nov. Cloudflare Pages for the site, Firebase for accounts and ratings** (reasons in
  `going-public.md`). The Firebase project and the site's contact address use the project
  account Noah made for this, not his personal one.
- **11 Nov. Email addresses are deleted by 1 December 2027** or sooner. *Where:*
  `tools/public_page/privacy.html`.
- **11-12 Nov. Deploys are pre-approved.** "Do the site updates as the fixes come in."
  Run `check_public.py` first, report after.
- **Licences.** The Supreme Court material is public domain. EdAcc (CC BY-SA 4.0) and CORAAL
  (CC BY-NC-SA 4.0) are shown with credits. The Earnings-22 transcripts are CC BY-SA 4.0,
  but its audio has no stated licence, so none of it is played. A draft asking Rev for
  permission is in `midterm/drafts/email-rev-earnings22-audio.md`, for Noah to send.

## Not yet decided

- Publishing the new Firestore rules, then saving each account's join date
  (`SAVE_JOINED` in `tools/public_page/backend.js`).
- Whether to add a semantic-distance measure (how far a transcript's meaning is from the
  reference's) to the findings.
- Whether to show raters' totals to everyone.
- How raters should treat punctuation (see above).
- Whether to play Earnings-22 audio, if Rev says yes.
- Whether to keep the reference label as built or use Noah's wording (see Wording, 13 Nov).

19 Nov. **Front page: "People slip. Machines smooth." and a diagram of what the project does.**
- Noah chose headline 1 of three offered. His correction: not "a machine never slips"
  (ambiguous) but "an algorithm doesn't make typos", typos as lay people understand them.
- Under it, a real human slip from our records, linked to its moment in the whole recording:
  "grand injuries" for "grand juries" (16-1495, 37:27; one steno key off, findings/typos/),
  then the share of language-model tidy-ups that change the meaning (91 of 942, site_stats
  tidy-meaning-machine).
- The diagram (Noah's idea): the recording goes to a person and to an algorithm, each makes
  a transcript, and "You" read them side by side and listen. HTML boxes, so the data-set and
  engine names get their tints; left to right on a wide screen, stacked on a phone. "You"
  links to the example just below.
- The caption is the onboarding line (627 hours, the four kinds of speech, transcribed by
  people and algorithms), the human side (people tidy too, but changed the meaning in 1 of
  237 places checked) and the earlier lede's findings.
- New sentences fact-checked in findings/audit/claims-2026-11-19.csv.
- *Where:* `tools/site_page/front.html`, `front()` and `SLIP` in `tools/build_site.py`,
  `.flow` in `site.css`, stats audio-hours and tidy-meaning-* in `tools/site_stats.py`.

22 Nov. **One site.** (Noah: "Just make the preview site the real site ... I just want this one
site that will increment on and improve.") The redesign that lived on the preview address is
now the site at https://asrproject2026.pages.dev. The `site-redesign` branch was merged into
`main` and deleted; deploys go to `--branch main` again. Old preview deployments stay on
Cloudflare, unused and unlinked. This replaces "First shown on a preview address" (20 Nov).

22 Nov. **Raters hear the most interesting clips first** (Noah: "I want the clips they
evaluate to at least be the best use of their time as it stands tonight"; "we're basically
going to use the one model we have now, where it has something to do with which ones I
labeled as interesting"). The order of the targeted pool is now: spots Noah rated 5, then 4,
then 3; then spots he has not heard, by the score of the model fitted to his ratings
(`tools/card_scores.py`), best first; then the rest by the older worth-asking score. Spots he
rated 1-2, "our bug" or inaudible are never offered. Inside each tier the data sets are dealt
out to their shares (55 / 22.5 / 22.5), so no stretch of the queue is one data set. This
answers the question left open on 18 Nov (rank the pool by Sonnet's weight?).
- **Open, as Noah said:** whether "interesting" is the same as "what a human ear should
  check". The raters' own 1-5 answers (below) are the data that will answer it.
- **Same words, one row.** Versions the site's scoring calls the same words ("can not" /
  "cannot") are shown to a rater once, and a spot left with one version is not offered.
- A rebuild can give a spot a new id; every queued spot's move is now recorded in
  `findings/screening/spot-moves.csv` and `tools/read_ratings.py` follows it.
- *Where:* `tools/build_spots.py` (`interleave`, `same_words`, `versions(scored=True)`).

22 Nov. **Three optional answers on the rating page, and the page stays blind.** Under the
existing answers (Right / Small slip / Wrong / Can't hear for each version, and the star):
- "Is the difference a real difference in words, or only in how they are written?" Noah's
  wording was "is the choice you selected the correct transcript post-normalization?"; he
  asked for a better phrasing. This one is how a rater reports a normalization slip of ours.
- "How interesting is this clip?" 1 Dull, 2 Minor, 3 Some, 4 Interesting, 5 Must share:
  Noah's own scale, so raters' answers can be set beside his.
- A comment (1,000 characters).
- **No "our bug" button** (Noah: "I'm not sure we should give them that one because they
  can't evaluate that").
- Stored as `difference` ("words" / "writing" / ""), `interest` (0 = not answered) and
  `comment`; guidelines version 1.1. Rules published 22 Nov (old answers stay valid).
- *Where:* `tools/public_page/rate.html`, `rate.js`, `backend.js`, `hosting/firestore.rules`.

22 Nov. **A standing note on what to judge, in the same place under the form on every clip**
(Noah: "laid out the same each time, kind of below the evaluation"; "a one-sentence summary
and then a more carrot that drops down"). The sentence: "Judge only the words that were said.
Ignore how they are written, and ignore who is speaking." Under "More": every version is
normalized so the comparison is fair; "gonna" / "going to" and "can't" / "cannot" are not
differences worth marking, "can" / "can't" and "drive" / "dive" are; speaker labels are left
out on purpose; diarization (telling speakers apart) is a separate kind of evaluation this
project does not do, partly solved in practice by multi-channel audio and other algorithms.
The same explanation is on the Data page ("More about what is judged").
*Where:* `#guide` in `tools/public_page/rate.html`; `tools/site_page/data.html`.

22 Nov. **The "How errors are counted" page after its fact-check** (95 claims: 69 held, 26
changed; `findings/audit/claims-2026-11-21-normalizer.csv`). This amends the 21 Nov entry.
- OpenAI's normalizer is "the most widely used scoring rule ... or a version adapted from
  it", and the Open ASR Leaderboard is credited under each change its own copy already makes
  (its code was read on 22 Nov 2026; no dates are given for its changes because they could
  not be confirmed).
- **Counts made conservative.** Left out of every number: a currency or percent sign on one
  side only, "uh-huh" against "mm-hm", long contraction or possessive stretches, and
  stretches resting on a spacing pair the author has not yet marked ("your call" rows, 4,422
  errors). The scoring itself still forgives those pairs, as decided on 21 Nov. Supreme
  Court: 6.4-9.2% of each engine's errors (was 6.5-9.4%); other data sets 0.9-3.4%.
- An example is shown only when OpenAI's normalizer, given the lines shown, counts the
  number of errors the page says.
- *Where:* `tools/normalizer_audit.py` (`settle`, `LEFT_OUT`), `tools/normalizer_page.py`.

- **22 Nov (morning). Saving ratings is open to anyone with a confirmed account** (Noah: "I
  want them to make their accounts and they can start evaluating. Later, if needed, I could
  filter by user ... The flood gates aren't going to open"). `config/public.open_to_public`
  is now true, set by Claude with Noah's answer; before, only user ids on the allowlist could
  save. The privacy page no longer says "only invited testers can save answers"; it says
  CUNY's HRPP has not yet reviewed the study and that the page is being tried out by people
  the author has asked personally (wording shown to Noah and chosen by him). This sets aside
  the earlier rule "flip it only after CUNY's HRPP has said yes"; the HRPP question stays
  Noah's. To close it again: set the field back to false in the Firebase console, or ask
  Claude. *Where:* `tools/public_page/privacy.html`,
  `hosting/SETUP.md`.

- **22 Nov. A research agreement before anyone can save a rating** (Noah: "they have to click
  some type of agreement before they start rating that says I acknowledge my responses are
  being collected for research purposes. So I'd have that to cover myself"). The wording,
  version 1.0: "I acknowledge that my responses are being collected for research purposes."
  Under it: you can stop at any time; to have your saved answers destroyed, use "Delete my
  account and answers" on the account page (it was already there) or email the contact
  address. It is a required tick at sign-up, and a panel at the top of the rating page for
  accounts made before today. The profile stores the version and the server's time
  (`agreed`, `agreed_at`); the database rules refuse a rating from an account without it,
  and the time can't be set by the person or taken off. The admin dashboard shows each
  account's date in a new column. Changing the wording means a new version number in
  `backend.js` and the rules. *Where:* `tools/public_page/` (`backend.js` AGREEMENT,
  `rate.html`, `rate.js`, `account.html`, `admin.js`, `privacy.html`), `hosting/firestore.rules`.

- **23 Nov. One command recomputes every number; the site refuses to publish stale ones** (Noah:
  "There should be one place where summary statistics are calculated. Anytime ASR results are
  changed, or ... a new ASR engine is added or a new dataset is added, the page can dynamically
  update itself"). What Claude found first: the sentences already took their numbers from
  `tools/site_stats.py` (14 Nov); a dozen typed results were left, all now counted or dated.
  What went stale was `findings/` behind it, made by about twenty tools run by hand from notes:
  the whole-recording pages had not been rebuilt since 18 Nov, and the held-back deletions note
  said "70 of 105" and "25 of 40" where the audit now counts 78 of 110 and 24 of 38. Built as:
  - `python tools/rebuild.py` runs every step from the line-ups to the checked site, in order,
    starting at the first step whose transcripts, scoring code, judgements or code changed;
    `--deploy` publishes when every check passes. It never spends money or uses the graphics
    card: it prices the Sonnet batch for unanswered cases and stops there (Noah's call). It
    saves the judges' "before" fingerprints after each run (the 22 Nov lesson), leaves the Qwen
    judge's answers alone while it runs, and stops if the case list would lose over 10% at once.
  - `check_public.py` fails when the site's numbers were made from older transcripts, scoring or
    judgements than the current ones. A wording change built by hand still passes.
  - A word standing for a number (`{stat:id=often}`) has a declared range in
    `site_stats.WORDS`; a rebuild that moves the number out of range stops the build.
  - `tools/catalog.py`: the data sets (name, audio allowed) and engine display names in one
    place. The main engines are now worked out from the data: those that ran on every data
    set. A new data set still needs its page text written by hand (what it is, licence,
    citation); the rebuild checks the lists agree before it starts. The rating page's four
    engines and the card model's inputs stay fixed until Noah decides, since raters' answers
    and a fitted model depend on them.
  *Where:* `tools/rebuild.py`, `tools/catalog.py`, `tools/site_stats.py` (WORDS, held-skips-*),
  `tools/check_public.py`, `pipeline/tests/test_rebuild.py`.

- **23 Nov. A taken-down case no longer uses up an engine's card place** (Claude, a bug fix,
  found in the first full rebuild). Each section takes at most three judge picks per engine, and
  picks whose fact-check said "no" counted toward the three before being dropped, so two
  taken-down Parakeet cases pushed CORAAL's checked "to New York?" card off the page. Now they are
  skipped when picking. Cards move only among checked cases: 61 before and after.
- **24 Nov. The smoothing page's examples play** (Noah: "Why does the engine smoothing page not
  play audio for its examples. I think it should"). The page was built from findings/ alone, so
  it would rebuild on either laptop, and never had clips. Each example now has the cards' two
  lengths, with the words of all three lines lighting up; both engines stay side by side (13
  Nov). Earnings-22 stays text only. The clips' word timings are kept in git so the page still
  rebuilds without the recordings. *Where:* `tools/smoothing_page.py` (`cut_example`,
  `findings/smoothing/example-audio.json`), `tools/site_page/smoothing.html`.

- **24 Nov. An example folds out under each kind of error on the home page** (Noah: "a collapsed
  but expandable example of that error type under each definition"). One open at a time; a card
  the page already plays above is passed over. Deletions has none, and says why (no deletion
  cards: they point at how we cut up long recordings more than at the engines). *Where:*
  `tools/site_page/front.html`, `kind_example` and `kind_card` in `tools/build_site.py`.

- **24 Nov. Charts filter by engine and data set** (Noah: "I want the different visuals to be
  interactive so you can filter by dataset and/or models"). Findings, the big picture and
  smoothing have one filter bar for all their charts, which stays in view while you scroll; the
  data-set and normalizer pages' charts have their own; the home page's rates filter by engine.
  The sentences and tables never change with the filter, and the page says so. *Where:*
  `Chart.filterBar` and `Chart.facets` in `web/widget/chart.js`.

- **24 Nov. Dot plots instead of bars to begin with, with bars one press away** (Noah: "I also am
  wondering if some of these should be different visualization and graph types"; Claude's
  choice, Noah to confirm). A row per data set, a lettered dot per engine, one scale from zero.
  Reversals are per hour by default, since the counts forced a different scale per data set. "The
  scoring rule picks the winner" is now every argument as a dot with the rule as a switch (it was
  258 squares); the literature is one strip whose parts filter the table (it was four bars). The
  smoothing page's shares stay stacked and plain bars, which suit parts of a whole. *Where:* as above,
  `tools/findings_page.py`, `tools/site_page/findings.html`.

- **24 Nov. A tied headline is said as a tie** (Claude, a bug fix). Qwen3 and Nemotron each lead two
  data sets, and the code picked one at random each build; the live page had given it to Nemotron
  without the caveat that its CORAAL lead depends on our "hm" rule. *Where:* `rates_headline`.

- **24 Nov. Chart rates are not rounded twice** (Claude, a bug fix). CORAAL's Qwen3 read 12.7% on
  Findings and 12.8% on the big picture (12.747%). *Where:* `chart_rates` in `tools/build_site.py`.

- **25 Nov. The smoothing page's examples will be picked for interest, by ear** (Noah, "sure,
  sounds good", after asking whether the cards had anything to do with how interesting they are).
  They did not: they were picked by rule for being clear cases. Now the 1,958 pairs that may be
  shown are ranked by how much the meaning changes (free, on the processor), Claude read about 270
  and chose 54, and Noah listens and says which to show. Until he has, the cards stay, and the
  page says they were not picked for interest. Once they change it will say they were, so nobody
  takes them as typical. *Where:* `tools/smoothing_interest.py`, `tools/smoothing_shortlist.py`,
  `findings/smoothing/interest-v2.csv`.

- **25 Nov. The smoothing page no longer says six cases were read and taken out** (Claude, a bug
  fix). The six were named by case number in sample v1; v2 (18 Nov) gave those numbers to other
  pairs, so nothing was being taken out. Each is now held with its recording, and the build stops
  on a mismatch. One CORAAL card is taken out: Nemotron's transcript has stray times
  ("00:00.30 00:00.00") beside the spot. *Where:* `EXCLUDED` in `tools/smoothing_page.py`.

- **25 Nov. A mock-up of a regrouped menu; not a decision yet** (Noah: "I find it overall
  disorganized, though the content isn't bad", and pages for beginners, intermediate and technical
  readers; "proceed" to a mock-up). Claude's research says to serve the three depths but label pages
  by what is in them, not by reader. So: four menu groups (The story, Findings, Listen and explore,
  How it was done), a second row with the group's pages, three ways in on the home page, and
  Findings as six questions, each answer first. One question is rewritten; the other five are only
  regrouped. Nothing is on the live site until Noah says. *Where:* `tools/menu_mockup.py` and
  `tools/menu_mockup/` (it serves `public/` as it is, with a script added).

- **25 Nov. What Noah decided from the mock-up** (still only a mock-up; nothing is on the live site).
  - The four menu groups stay as named ("great"): The story, Findings, Listen and explore, How it was done.
  - Findings are statements, not questions.
  - The site must say that errors are a matter of kind, not only of number ("A sentence can be
    transcribed 95% correctly, but if a can is flipped to a can't, the meaning is negated"). Claude's
    example is real and counted by our scoring rule: Whisper has 23 of 25 words (92%) of a Brown v.
    Plata sentence, missing "and" and "not".
  - Cards are the headline piece: "the cards should lead with as little writeup as possible, then
    graphs and further writeup". In the mock-up every finding and data-set page goes cards, graph,
    writing, and a card is title, player, the two transcripts and two buttons; the rest folds.
  - Every card links to "See this in context of the full audio" at the right spot. The link existed,
    as small print at the foot ("Open it in the whole recording"). Now it is a button, and the error
    is ringed where it lands (all 61 cards tested).
  - Dot charts: no "rows within rows", "translucent and smaller circles", and no axis, which "makes
    things confusing and doesn't highlight difference". Now one thin line a row, engines named at
    their dots, and the scale fitted to the data (said under the chart). Claude added a second view,
    "Behind the best", each engine's gap to the row's best; it comes first across data sets.
  - "Tidying speech sounds like a good thing in isolation", so basic ideas of transcription come
    first: a Transcription basics page under The story, linked from the findings. The wording is
    Claude's draft, for Noah to correct.
  *Where:* `tools/menu_mockup.py`, `tools/menu_mockup/` (`chart.js` and `cards.js` there would replace
  `web/widget/chart.js` and `cards.js`).

- **25 Nov. The mock-up is built into the site** (Noah, "I think I like your rework, so I am interested
  in getting it into the main site"). Built and checked, not yet published: Noah sees it on the laptop
  first (`tools/preview_site.py`). The mock-up (`tools/menu_mockup*`) is gone.
  - The bar is `web/widget/menu.js`: four groups, then the group's pages, the same on the
    whole-recording pages. "Whole recordings:" is no longer in the bar of every page.
  - Findings are statements with a page each, `finding-*.html` (`tools/finding_pages.py`). An old
    address such as findings.html#reversals opens the page it is on now. Noah's wordings: "A transcript
    can be 92% accurate and say the opposite of what the speaker said", "No engine is the best for all
    speech types", the best engine's rate on each kind of speech, "Normalization decisions can change
    which engine scores the best word error rate" ("The scoring rule picks the winner" was "so
    oversimplified to the point of meaninglessness"; the chart under it now says which engines and how
    often). Numbers in the titles are worked out at each build.
  - A new finding: "Even people can reasonably disagree about what was said, let alone speech engines
    and language models" (Noah: "we need one more finding"). Its four examples are moments Noah listened
    to and did not settle (findings/screening/labels.csv), with Noah's note quoted on each; Noah to confirm
    them and the quoting. None is in the blind listening sample (`tools/examples.py` stops if one is).
  - The normalization example: the standard rule reads "gonna" as "going to", and "I'd" as "I would".
    Noah's note had it leaving "I'd" alone; it does not, so the page shows a real moment (Tolentino v.
    New York) where the reporter wrote "I had heard", all four engines "I'd heard", and all four are
    marked wrong.
  - Examples have audio wherever the licence allows (Noah): the scored sentence, the verbatim and tidied
    pair, "grand injuries" and the new examples play. Earnings-22 stays text only.
  - "Errors to hear" is now "Highlights", a filled button; the whole recordings are there but quieter
    (Noah). This replaces 18 Nov's "featured much more prominently" for the whole recordings.
  - Two people's transcripts of the ten Earnings-22 calls differ by 10.1% on the current scoring,
    counted at each build; the 13.4% in older notes is out of date.
  *Where:* `web/widget/menu.js`, `cards.js`, `chart.js`; `tools/finding_pages.py`, `tools/examples.py`;
  `tools/site_page/` (finding, findings, basics, explore, how, front, dataset); `tools/explorer_page/`.
- **25 Nov. "African American Language", not "African American English"** (Noah: "African American language
  is better, I suppose, if that's what Corral uses"; CORAAL is the Corpus of Regional African American Language).
  The site's own wording only. Left as they are: the judges' prompts (changing one means re-running the judge),
  the judges' recorded answers, cited titles (Rowe 2005) and other studies' own terms (Jones et al.'s "AAE").
  *Where:* `tools/build_site.py`, `site_stats.py`, `site_page/site.js`, `site_page/compare.html`.
- **25 Nov. The "we be" / "we'd be" card is replaced** (Noah: "this card is kind of lame, can we find a better one").
  On the tidying finding and in Transcription basics, the example is now "it done changed too much", which
  Whisper and Qwen3 both wrote as "it doesn't change too much" (Princeville, PRV_se0_ag3_m_02_1, 12:10), from the
  smoothing study's meaning-changing tidy-ups. An AI judge read it; it is not yet checked by ear. The "we be" card
  is still in the CORAAL page's list of tidy-ups, which is chosen automatically.
  *Where:* `tools/examples.py` (MOMENTS "done-changed"), `tools/finding_pages.py`, `tools/site_page/basics.html`.
- **25 Nov. What a transcript is for, and that this site reads it the unusual way** (Noah: "we need to more
  explicity say that the purpose of transcripts is to provide a more streamlined reading material of a
  proceeding without sitting through its entirety ... comparing transcripts and audio isn't something most
  transcript consumers actually do"). Transcription basics opens with "What a transcript is for": 28 U.S.C.
  § 753(b), FRAP 10(a) (the record on appeal is the transcript, not the audio), 22 NYCRR § 108.1, then AI
  summaries (LexisNexis's claim, Debevoise's "a stoppple" for "estoppel", the NY courts' AI policy). The home
  page has a short version under "How it works". No source says readers skip the audio; that line is the
  author's observation. Sources in `literature/what-transcripts-are-for.md`.
  *Where:* `tools/site_page/basics.html`, `tools/site_page/front.html`.
- **25 Nov. Less repetition between the home page and Transcription basics; the home page is "Home" again**
  (Noah: "I'm seeing some duplication between the transcription basics and the Home page. And why is the
  home page no longer called home"). The menu's first page is "Home", not "Start here". Basics scores a
  different sentence from the home page's ("What the score can't see": the next of SENTENCES, scotus-025 or
  -030). The home page's line on what a transcript is for is two sentences and a link, not a copy of the
  basics section. The verbatim-and-tidied pair stays: it is a false start in scotus-002's clip, not the
  "can't" the home page shows from the same clip.
  *Where:* `web/widget/menu.js`, `tools/finding_pages.py`, `tools/site_page/front.html`.
- **25 Nov. The five kinds of error leave the home page** (Noah: "the error classes are explained twice too,
  both on the home screen and the transcription basics"; asked whether to move them, "yes"). They are
  explained in Transcription basics ("Names you'll meet", each with an example to hear) and counted per hour
  on The big picture, which already had them. The home page has one line linking to both.
  *Where:* `tools/site_page/front.html`, `basics.html` (#names), `tools/check_page.py`.
- **25 Nov. No label for ambiguous moments, for now** (Noah: "I guess not for now, but maybe we'll revisit
  the decision later"). Proposed: a label any card can carry, not a sixth kind, since ambiguity is about
  whether anyone can call it a mistake, not what the mistake does; it could come only from listening.
  Names discussed: "questionable error", "ambiguous", "arguably erroneous".
- **25 Nov. The rework is published** (Noah: "go ahead and deploy it"), with everything above from today.
  Still open with Noah: whether Transcription basics is accurate; the four disagreement examples and quoting
  his notes; the home headline ("People slip. Machines predict." proposed, with a new line under it).
- **26 Nov. Hypothesis tests may get a sub page of the findings** (Noah: "I want to possibly put that math
  on some sub page of the findings page if they're interesting"). Not decided: only if the results are
  interesting. If so, the page shows the formulas from `hypothesis-math.md` typeset, with each test's
  p-value. Nothing built yet.
- **30 Nov. The home page's steno example no longer says "one steno key off" as a fact** (Noah: "plover is
  just one dictionary. Stenographers use many dictionaries. That's not a reference dictionary. Each
  dictionary for each court reporter is unique. And some steno is spelled by sound, but some are psuedo
  random short forms"; then "yes, do your suggestions"). "Grand injuries" for "grand juries" now reads "a
  slip a stenographer could plausibly make: in a common steno dictionary the two are one key apart." The
  same reasoning took "one key apart in Plover" out of the slips in hypotheses 2 and 2b.
  *Where:* `tools/build_site.py` (the hook under the headline).
- **1 Dec. "See more examples" on the finding pages** (Noah: "change the findings sub pages to have more
  cards, but in a collapsable way. So each finding should have a see more examples button, and within that
  same page, it would show more cards that exemplify the finding being discussed. The cards should be a
  little bit from each dataset, and they should be the best examples of what's being said"). Each finding
  page keeps the cards it opens with; under them a button ("See 6 more examples") opens more on the same
  page, shut to begin with, drawn the first time it opens, no clip loaded until played. Up to two from each
  data set with cards (Supreme Court, EdAcc, CORAAL; Earnings-22 has none, its audio can't be published),
  in the order the data-set pages show them (the ranking trained on Noah's ratings); only cards shown on
  the site, never one the page already opens with, and never one Noah rated 1-2. Which cards fit, Claude's
  call: negation errors for "the opposite"; for "no engine is the best", cards by each data set's own
  lowest-error engine (Qwen3 on the Supreme Court and EdAcc, Nemotron on CORAAL, worked out at each build);
  for the speech types, each data set's top cards of different kinds; for tidying, non-verbatim
  transcription (only CORAAL has such cards, so one more). No button where no card shows the point:
  normalization, the human transcript being wrong (a card needs most engines to back the human
  transcript), disagreement (cards are not picked for ambiguity) and other studies.
  *Where:* `MORE` and `more_cards()` in `tools/finding_pages.py`; `#more` in `tools/site_page/finding.html`;
  checked in `tools/check_page.py`.
- **1 Dec. "People can reasonably disagree ...", not "Even people can ..."** (Noah). Only that title
  changed; the 25 Nov entry's wording is replaced. *Where:* `tools/finding_pages.py`.
- **1 Dec. A waveform on every card** (Noah, of the front page's waveform: "I do think I like this wave
  form"; shown a one-card preview with 60 bars that follows both lengths: "yes, I like it better"). Every
  card with audio has the clip's waveform between its length buttons and its transcripts: 60 bars, 44
  pixels tall, real loudness measured from the clip at build time, the reference's words in question
  shaded yellow, bars filling as it plays, a click playing from that point. It is drawn again when the
  length changes, so the longer clip has its own bars; both lengths share one height scale. The front
  page's player keeps its 120 bars and now uses the same code, which fixes what Noah noticed there (the
  bars only moved during the shorter clip's part of the longer one). Cards without audio (Earnings-22)
  have none. Always shown, not only once played (Claude's call; Noah was told a page of cards shows many
  at once).
  *Where:* `card_peaks()` in `tools/build_site.py`; `Cards.wave` in `web/widget/cards.js`; `.wave` in
  `tools/site_page/site.css`; `tools/site_page/front.html`; `tools/examples.py`; checked in
  `tools/check_page.py`.
- **1 Dec. Five finding titles reworded** (Noah: "can some of the findings titles be said more eloquently
  and precisely while still being concise"; then "I also agree with the renames of the findings you'd
  suggested"). These replace the 25 Nov titles and this morning's disagreement title:
  - "A sentence can have N% of its words right and say the opposite of what the speaker said" (was "A
    transcript can be N% accurate ..."; the N% is one sentence's).
  - "No engine has the lowest word error rate on all four data sets" (was "No engine is the best for all
    speech types").
  - "When engines tidy up speech, they sometimes change its meaning" (was "... they can change what was
    said").
  - "Normalization choices can change which engine has the lowest word error rate" (was "Normalization
    decisions can change which engine scores the best word error rate").
  - "People can reasonably disagree about what was said, so no engine can be held to one person's version"
    (was "..., let alone speech engines and language models"; "let alone" wants a negative before it).
  Unchanged: the speech-types title, "The human transcript can be wrong too", and "Most of what other
  studies found shows up here too". *Where:* `tools/finding_pages.py`.
- **3 Dec. Six changes from the design research** (Noah, after reading `reports/ASR site design research.md`:
  "Do the five changes that were ranked the highest. Please also correct the issues where you say the research
  pulls against my logged decisions"). Built and checked; **not yet published**: the wording of the front page's
  first screen is new, so Noah sees it first (`python tools/preview_site.py`). The words are Claude's.
  1. **What the site is, on the first screen.** Under the headline: "627 hours of real speech, transcribed by
     people and by algorithms, to read side by side and, where the licence allows, to hear. Most of what the
     algorithms get wrong is minor, but about once an hour, on average, each engine makes one that changes what
     the transcript says, as judged from the text by an AI model." It was the diagram's caption, about three
     screens down; the caption is now the four kinds of speech. The headline (19 Nov) and the slip's wording
     (19 and 30 Nov) are unchanged; the slip is set a size smaller than the new sentence. Cost: the clip's play
     button is 164 px lower on a desktop (still on the first screen) and 224 px lower on a phone, where it is now
     just under the first screen with the card's title showing above it.
  2. **A rate beside the examples.** Each data-set page says the word error rate under its opening sentence
     ("Word error rate here: 4.1% (Qwen3) to 5.5% (Whisper) of the words wrong..."); it was ten screens down.
     Each kind of error has a line under its headline, "How often here: about once in every 3 hours of audio for
     each engine, as judged from the text by Claude Sonnet, an AI model." Rates in sentences are whole numbers
     (`Stat.in_words`); the box keeps the exact rate. One line says the cards "are picked to be clear and worth
     hearing, not as a random sample". The cards and their order are untouched (20 Oct, 18 Nov stand).
  3. **Headline claims carry their count and who judged.** This amends half of the 14 Nov rule: for the front
     page's two opening sentences and the kinds' headlines, the count, what it is out of and the judge are in
     the sentence ("1 in 10 of its tidy-ups ... (91 of 942 in a sample, as an AI model read them)"; "30 of 70"
     in place of "often"). Elsewhere a word may still carry the sentence with the number in the box, and every
     box stays. "The AI judge's labels are preliminary..." is out of its fold on the front page. The first
     underlined number in view on a page has "Tap or hover over an underlined number for its count." under it.
  4. **The key and the caution before the first card.** Under "Highlights": "Each card is a place where an
     engine and the human transcript disagree. The human transcript is the better bet there, not a certainty,
     so listen and judge." (moved up from "How the cards were found"), and a one-line key to the four marks.
     The full key stays in its fold. The card itself is as decided on 25 Nov. Cost, with change 2: the first
     card starts 260 px lower on a desktop (788 px, still on the first screen) and about 470 px lower on a phone (1,328 px).
  5. **"Within chance" said where it is used.** On a finding page, the definition follows the first sentence in
     view that uses it, and each chart's caption gives the gap and its 95% range for every data set, out of the
     folded table. Where an engine's lead is within chance the data-set page says so in full: "...so these
     results cannot tell which of them is ahead" (Cochrane's wording for a result too close to call).
  6. **Terms of art stay, with a few words beside them at first use** (12 and 20 Nov stand): a court term, the
     voice detector, hallucination, LLM, restart, the odds, upper bounds, and Claude Sonnet in the first chart's
     title. "McFadden's pseudo R²" moved into the fold, and the top bar of "What makes a word go wrong" is read
     out in words.
  Not done, by choice: recommendations 7 to 17, and the small defects the research listed. Every new sentence
  is fact-checked in `findings/audit/claims-2026-12-03.csv` (48 rows, checked once, by Claude).
  *Where:* `front()`, `OFTEN`, `often()`, `SECTIONS`, `WRONG_INTRO`, `opposite_bars()` in `tools/build_site.py`;
  `leader_line()`, `rate_range()`, `ranges_line()` in `tools/findings_page.py`; `Stat.in_words` in
  `tools/site_stats.py`; `statHint()` in `tools/site_page/site.js`; `front.html`, `dataset.html`, `finding.html`.
- **3 Dec. Front page: the slip and a smoothing example side by side** (Noah, on seeing the preview: "we have
  the example of 'grand injuries' but we need to show a counterexample or a contrasting example of an ASR-type
  error where it smooths ... a little bit more of a visual element than merely a long explanatory sentence ...
  a breakdown, like a left and a right ... We have to also be mindful not to do this in a biased self-serving
  way because that defeats the whole research too. It has to basically be honest that they both make errors and
  the error categories are slightly different"). Built and checked; **not yet published** (Noah: "I'd say
  deploy the site, but it's still imperfect"), so the six changes above are still unpublished too.
  - **What it is.** The paragraph under the opening sentence is now one line and two panels: "A person makes
    typos. An algorithm doesn't, but it smooths: it tidies messy speech into something more usual. One real
    example of each:". Left, "A person slipped": said "grand juries", the court reporter wrote "grand
    injuries", with the 30 Nov sentence about the steno dictionary and the link to 37:27. Right, "An algorithm
    smoothed", on the engines' tint: said "It wasn't no albumin", Nemotron wrote "there was no infection
    showing", with a link to the card. Stacked on a phone.
  - **The honesty line under both** (Claude's words, for Noah to correct): "Both make mistakes, and the kinds
    overlap: people tidy speech too, and algorithms mishear it. In a sample, 1 in 10 of the algorithms' tidy-ups
    changed what was said (91 of 942, as an AI model read them). These two examples were picked to be clear,
    not drawn at random.", then links to "The human transcript can be wrong too" and "When engines tidy up
    speech". The 1-of-237 figure for people's tidying stays in the diagram's fold: next to 91 of 942 it would
    read as a score for people, and it is not an audit of the human transcripts.
  - **The example is Claude's pick, for Noah to confirm.** CORAAL, Detroit, DTA_se1_ag3_m_01_1 at 8:06: a card
    Noah has heard and rated 4 of 5; a real tidy-up (the double negative put into standard English, "albumin"
    turned into "infection"); the other three engines kept "wasn't no". Sonnet's severity for it is 2 of 4, not
    the 4 of 4 Noah had in mind. Candidates not used: (a) Princeville, PRV_se0_ag1_m_02_1 at 39:56, "I ain't have
    the slightest idea" written "I have a slight idea" by Whisper, Qwen3 and Nemotron (Parakeet: "I have the
    slightest idea"), severity 4 of 4, the strongest on paper, but nobody has listened to it and all four engines
    lack the "ain't", so the record needs checking by ear first; (b) "two intrastate cases" written "two
    interstate cases" (Qwen3 and Nemotron, 24-1238, rated 5, severity 3) and (c) "Many women thrived" written
    "Many women were fired" (Nemotron, 10-277, rated 4, severity 3): both Supreme Court, both heard, but both
    are sound-alike mishearings, which a person can make too, so they do not show smoothing. Dialect cases with
    a double negative ("ain't had nothing", "can't never") were ruled out: Sonnet called several the opposite
    when the standard-English reading keeps the meaning.
  - **Cost.** The clip's play button is now 1,031 px down on a desktop (727 px before this change, so off an
    800 px first screen) and 1,489 px on a phone (890 px before). The first screen is the headline, the opening
    sentence and, on a desktop, both panels.
  - Fact-checked in `findings/audit/claims-2026-12-03.csv` (21 more rows, checked once, by Claude).
  *Where:* `SMOOTH`, `smooth_card()` and `"contrast"` in `front()`, `tools/build_site.py`; `.contrast` and the
  script under "The pair under the headline" in `tools/site_page/front.html`.
- **4 Dec. One kind of audio player, the error type on every card, and "Home" in the menu** (Noah, on seeing the
  preview: "One thing I haven't liked is that the home page isn't called home, and that it has different types
  of audio players. I'd say all audio players should be cards that are playable and standardized so that the
  user gets familiar with it quickly. I'd also say instead of saying 'Negation errors' at the top, each card
  should say 'error type: ...' and then the error type, like a negation error. Each error type should have a
  standardized hover text that explains what it is."). Built and checked; **not yet published**, with the two
  3 Dec entries above.
  - **Home.** The menu's first group is "Home" (it was "The story", 25 Nov), so the word is in the top row of
    every page. Its row still holds "Home" and "Transcription basics", so on those two pages "Home" shows twice;
    Claude left that for Noah to judge.
  - **One player.** Every clip sits in the same card (`Cards.clip`): top line, title, the play buttons with the
    clip's length, the waveform, then what the clip shows, the two buttons, and the rest folded. This replaces
    three players that had their own look: the front page's first clip (a big round button and a wide waveform,
    14 Nov), the scored sentence ("Hear it", front page, basics and the negation finding), and the verbatim and
    tidied pair on Transcription basics. The scored sentence and the pair now have a waveform and say where the
    clip is from. On the smoothing page the play buttons lost their "Hear" label; its boxes already had the
    card's look and were not rebuilt.
    **Not changed, for Noah to say:** the play buttons in the rows of the data table (a table row cannot be a
    card), and the whole-recording pages, which play a full recording, not a clip.
    Cost: the first clip no longer has its big play button, which the 14 Nov "listen first" design and the
    3 Dec research changes had protected. Its play button is the card's own, lower-key.
  - **Error type.** A card's top line reads "Error type: negation error", with the type underlined; hovering,
    tapping or focusing it opens the type's definition in the same box the underlined numbers use. One name and
    one definition per type, the same on every card of that type (`ERROR_TYPES`): negation error, semantic
    error, insertion, deletion, non-verbatim transcription. The cards under "Insertions and hallucinations" are
    typed "insertion", because none is called a hallucination until a listen confirms nothing was said there
    (11 and 12 Nov stand); the definition says when the word applies. The definitions are Claude's words, built
    from the sections' own. A finding page's example cards that are not an engine's error keep their own label
    ("Hard to settle", "A slip by a person"). **The headings that group cards by type** ("Negation errors" over
    a data-set page's section, "More negation errors" on the front page) are unchanged; Claude read "at the
    top" as the top of the card.
  *Where:* `kindLine()`, `clip()` in `web/widget/cards.js`; `GROUPS` in `web/widget/menu.js`; `ERROR_TYPES`,
  `type_fields()` in `tools/build_site.py`; `sentence()` in `tools/examples.py`; `pair()` in
  `tools/finding_pages.py`; `scored()` in `tools/site_page/site.js`; `front.html`, `basics.html`, `site.css`;
  the checks in `tools/check_page.py`.
- **6 Dec. The front-page headline is open again; a direction, no wording** (Noah: "I'm not even sure I love
  people slip, machines smooth. How supported is that?"). Claude's reading of the results: weakly. On the Supreme
  Court the two planned tests nearest to it came out the other way (hypothesis 2: the record has fewer slip-like
  errors than the engines, 4.7% against 6.2%, and its wrong word is more often the likelier one); Parakeet does
  the opposite of smoothing; restart deletion follows an engine's style, not its design; all of the smoothing
  evidence is Sonnet reading text. Noah's direction: one headline cannot hold the findings and the ones Claude
  offered "oversimplify"; the headline may say that word error rate oversimplifies transcription, with smaller
  text under it as talking points (normalization, the severity of errors), **each a bullet that links to the page
  on that issue, and that page links to the Jupyter notebook that analyses it**. Wordings Claude offered, none
  chosen: "One number can't describe a transcript." / "Word error rate hides what matters." / "A transcript is
  more than its error rate."; earlier, "Most errors are small. A few change what was said." **Not decided, nothing
  built.** A severity page does not exist yet, and the two panels under the headline (3 Dec) were made for the
  present headline. Whether a visitor can run the notebooks: `notebook-hosting.md`, not decided either.
- **6 Dec. One card, the same on every page** (Noah, on the preview: "Some of the cards are missing the sound.
  Some of the cards are missing an explanation. Some of the cards are missing the full transcript, the reference,
  and the 'transcribed by ASR.' The cards are not universal and I think they should be across all the pages so
  users get accustomed to using it ... We should just have a singular way that the cards are shown. I do think
  that the card should have perhaps a one-sentence explanation of what is going on with this error and then
  perhaps a caret where they can read a few more sentences about it, like what Sonnet thought about it, why this
  error is relevant, why its severity score might be what it is, whatever").
  - **What Claude found** (every page of the preview opened in a browser and its cards read, 6 Dec):
    the cards on the Supreme Court, EdAcc and CORAAL pages, the finding pages and the single-card pages all have
    the clip, the waveform, the reference and the engine, and an explanation, but **the explanation was inside the
    fold on every one** (25 Nov). The ones that differ:
    (a) **Language-model smoothing, 35 cards**: no error type, no title, no waveform, no explanation (Sonnet's
    reason in its place), no "full audio" button (a text link);
    (b) **the scored sentence** (front page, Transcription basics, the negation finding): one play button, the
    scoring layout in place of the reference and engine lines, no explanation;
    (c) **the verbatim and tidied pair** on Transcription basics: no error type, no reference and engine lines;
    (d) **the two panels under the headline** (3 Dec) are not cards and have no sound;
    (e) **The scoring rule** page: ten groups of examples with the browser's own audio players, not cards;
    (f) **Earnings-22: no cards at all** (no audio licence, so transcripts only);
    (g) **Rate clips**: its own card with no transcripts, on purpose, so the rater is not led.
    No drawn card on those pages lacked sound; cards behind "show more" were not opened.
  - **Built in the preview, not published: the sentence is on the card.** Every card shows its one-sentence
    explanation under the transcripts, above the two buttons. The fold is "More about this error" (was "About this
    error") and names its parts: "What the AI judges said, from the text" (Sonnet's label and severity, Qwen's
    label), "How it was found", "Where". **This reverses part of 25 Nov** ("the cards should lead with as little
    writeup as possible"): the order is still title, player, transcripts, then the sentence. Placing it under the
    transcripts and not under the title is Claude's choice.
  - **The main problem, in Noah's words the same day:** "Some of the descriptions of the errors aren't cards is
    really the main problem. The first one about grand injuries isn't a card. It's that sometimes, transcriptions
    are being compared without the audio in a non-card way." Claude then searched every page for transcripts
    compared outside a card. Found: the two panels under the headline; two one-line examples on Transcription
    basics ("interstate" for "intrastate"; "That's our position"), each with a "Hear one" link to a card; and the
    20 examples on The scoring rule, each a table with the browser's plain audio player.
  - **Built in the preview, not published: the two panels under the headline are two cards** (3 Dec's "a left and
    a right" stays; its panels of text go). Left, the "grand injuries" card that the human-errors finding already
    shows ("A slip by a person", made by `tools/examples.py`), with its clip and all four engines' lines. Right,
    the "wasn't no albumin" card from the CORAAL page. The intro line and the "Both make mistakes" line are
    unchanged. The slip card's sentence, now on show, takes the 30 Nov wording ("A slip a stenographer could
    plausibly make: in a common steno dictionary the two are one key apart"); it had read "One steno key off".
    Cost: the two cards are far taller than the panels, so the first reversal's clip is pushed further down.
    *Where:* `front()`, `smooth_card()` in `tools/build_site.py`; `MOMENTS` in `tools/examples.py`; `front.html`.
  - **Not built, for Noah to say:** (1) "why this error is relevant" and "why its severity score might be what it
    is" have no text yet: either Sonnet's own reason, word for word and labelled as the judge's (it exists for
    every judged card and was never fact-checked), or sentences Claude writes and fact-checks card by card;
    (2) bringing (a) to (e) into the one card, which for the 35 smoothing cards means a title, an error type and
    an explanation each; (3) whether Earnings-22 gets text-only cards; (4) Claude would leave (g) as it is.
  *Where:* `clip()` in `web/widget/cards.js`; `.card-explain` in `tools/site_page/site.css`.
- **8 Dec. A severity page, and the preview published** (Noah, on the interactive error profile: "I think it's
  basically good and I want to add a few things and then get it on the public site somewhere, along with updating
  the public site"; then, asked: a new findings page, and "Publish it all").
  - **His changes to the charts.** "188 judged" was unclear ("Does it mean that 188 hearings and files were
    transcribed? I think it should be explicit"): each row now says "188 sentences", the opening says what an error
    sentence is, and hovering over the count says how many recordings the sentences come from ("134 of the 258
    Supreme Court recordings"). Each data set's name has a short line under it ("African American English") and a
    longer note on hover (what the recordings are, how many hours, who made the human transcript), as he asked.
  - **The record chart says what the judge saw.** Noah asked whether the judge only compared the record with one
    engine. It did: the doubt question was a side question in the severity prompt, with one engine's text. The
    chart's description now says so, and that the judge couldn't see whether the other engines agree. His better
    design (the record and all four engines at once: fair, tidied or wrong) was costed at roughly $20 to $30 of
    Sonnet; **Noah: "Not now"**, so the paper names it as future work.
  - **Where:** `site/severity.html`, "How serious the errors are", in the Findings menu and last in the Findings
    list; built by `tools/severity_page.py` and `tools/site_page/severity.html`, its data from
    `build_error_profile.profile_data()`, so the standalone page and the site page show the same numbers. The
    charts are the standalone page's own code in the site's colours and fonts, not `web/widget/chart.js`, which has
    no stacked levels or ranged dots in groups (Claude's choice).
  - **The home page's first sentence now says "at least once an hour"** (was "about once an hour"), with a link to
    the severity page. Claude's change, not Noah's wording: the figure counts only the errors the searches looked
    for, and the random sample gives about 6 an hour for each engine, so "about" would contradict the new page.
    Reverse it if he prefers another wording; the 5 Dec question ("whether the site's 'about once an hour' needs a
    new sentence") is otherwise still his.
  - **Published with it, by his "Publish it all":** everything built in the preview since 25 Nov (3 Dec design
    changes and front-page pair, 4 Dec players and error types, 6 Dec cards on the front page and the sentence on
    every card, 7 Dec "Trevor Burrus" note, whose wording he has still not read).
- **10 Dec. An audio page, in the preview only** (Noah, asked whether today's audio findings should go on the
  site: "yes"). "A small part of the audio holds a large part of the errors": `site/audio.html`, in the Findings
  menu ("Where in the audio the errors are") and last in the Findings list.
  - **What it shows.** Four charts, all four data sets: words and errors by kind of second; the model's multiples
    (overlap, speaker change, low signal-to-noise, fast and slow speech); noise measured alone against noise with
    the rest held equal; each engine on ordinary audio and on the rest. Left out: music, narrowband and "poor
    quality" (the findings README marks that label "do not use").
  - **How it sits with the 11 Nov entry "Cross-talk is not interesting".** That entry is about the gallery and
    the rating clips, and still stands: this page adds no cross-talk cards or clips. Claude framed the page around
    how much of the total overlap accounts for and around noise being partly a stand-in for it, and the page says
    plainly that engines failing in overlap is well known. Claude's reading, not Noah's words: he said "yes"
    without being reminded of the 11 Nov entry, so he may still want it reframed or dropped.
  - **Its cautions** say the results were found after looking, give Noah's 17 listened clips (engine wrong 6,
    reference wrong 3), and name the labels as a program's. A section on hypothesis 15 (the two held-out terms)
    appears by itself once `findings/audio-conditions/heldout/verdicts.csv` exists.
  - **Not published.** The audio task's rule is no publish without asking, and Noah has not read the page.
  - **Where:** `tools/audio_page.py` (every number, from `findings/audio-conditions/`), `tools/site_page/audio.html`,
    `AUDIO_STATEMENT` in `tools/build_site.py`, `web/widget/menu.js`, checks in `check_page.py` and
    `check_public.py`. Chart colours checked with the dataviz validator in both modes.
  - **A fault fixed with it, also unpublished:** the footer credit on the severity and scoring pages read
    "[object Object]" four times (live since 8 Dec and 21 Nov). All three pages now show the data sets' credit
    sentence and a link to the licences page, as the front page does.
- **11 Dec. The audio page is held out of every deploy by the build itself, until Noah approves it** (Noah,
  to a code review that found the next deploy would have published it: "Do all").
  - **What was wrong.** The 10 Dec entry says "Not published", but the page was in the public build's page list,
    the public checker's list, the Findings list and every page's menu. Any `rebuild.py --deploy`, such as the
    pre-approved kind for a small fix, would have put it live, unread, with a menu link on every page.
  - **What holds it back now.** `PREVIEW_ONLY = ["audio.html"]` in `tools/build_public.py`. The public build
    leaves the page out and takes its menu entry and its line in the Findings list out of every page and script
    it writes; it stops if the page is still named anywhere. `tools/check_public.py` fails if `public/` holds
    the page or any link to it. The local preview is unchanged: it still shows the page and its menu link.
  - **To publish it,** once Noah has read it and said so: move `"audio.html"` from `PREVIEW_ONLY` into
    `SITE_PAGES` in `tools/build_public.py`, add it back to `ALL_PAGES` in `tools/check_public.py`, and log the
    approval here.
  - **Wording corrected on the page (preview only),** from the same review: fast and slow speech are stretches
    well above or below the speaking rate of their own recording (more than 1.28 standard deviations), not "the
    fastest and slowest tenth of each data set"; "ordinary audio" also leaves out seconds a program scored as
    poor quality.
  - **The footer-credit fix of 10 Dec is still unpublished.** It is a fix of the pre-approved kind and can now
    go out without the audio page.
- **11 Dec. The admin export says which rows are the admin's own** (Noah, on finding that the downloaded
  file had two raters and nothing to tell them apart: "it should be fixed so we don't have this problem in the
  future and we know who gave the answers").
  - **What changed.** `tools/public_page/admin.js` adds a last column, `mine`, to every answers CSV: `true` on
    the rows of whoever is signed in and pressed the button, empty otherwise. The line under the buttons says
    how many rows are "yours". `tools/check_public.py` expects the column.
  - **What did not change.** Still no email or display name in the file; other raters stay a bare id. To put
    a name to another rater's id, use "Raters and the verified mark" on the admin page, which lists id and
    display name side by side on screen.
  - **`tools/overnight2_raters.py site <csv>`** no longer needs `--noah-uid` when the file has the column.
  - **Published 11 Dec, 14:39** (Noah: "deploy"), from the public build only, with the footer-credit fix of
    10 Dec. The audio page stayed out, as the build now makes sure.
- **11 Dec. A full rebuild from the judges step, published 15:47** (Noah: "do a full thorough deploy. I want
  the latest and most fact checked data and judges").
  - **What ran:** `rebuild.py --deploy`, every step from judges to the outside check (67 minutes, 0 failures).
  - **What it found:** Sonnet has an answer for every case (nothing to send). 41 of the local Qwen judge's
    answers were set aside because their questions had changed; those cases count as not yet judged by Qwen
    until it is asked again. The cards are the same; some card scores and 96 spot rows moved slightly.
  - **What it did not change:** the audio page stays out (held by the build). The severity page still shows
    the first judged sample (3,008 sentences), not both draws (15,893): switching it is a change to the page,
    not a rebuild, and is still Noah's decision.
- **11 Dec. The severity page shows both draws** (Noah, told the page still showed the first sample and that
  Claude recommended switching it: "commit push and deploy everything. The website should have the latest
  verified correct figures"). Published 21:40, 0 failures in the check from outside.
  - **What changed.** The Sonnet judge's rows, the opening sentences and the per-hour figure now come from both
    draws together: 15,893 sentences from 724 of the 730 recordings (`judged-profile-v2.csv`,
    `judged-per-hour-v2.csv`). The serious share reads 1.9% (was 2.0%), and "about 5 in an hour" (4.3 to 5.9;
    was about 6).
  - **The first caution is rewritten, in Claude's words, not Noah's.** It said no pair of engines could be told
    apart. It now says 4 of the 24 pairs differ by more than their ranges allow for, where about 1 would by
    chance, and names them from `engine-pairs-v2.csv` (Whisper below the other three on the Supreme Court;
    Nemotron below Parakeet on Earnings-22). It says these were found after looking, are shares of each engine's
    own error sentences and rest on one judge, and it still ends "This page ranks no engine." Reverse or soften
    it if he prefers.
  - **The Qwen judge's rows are still the first 3,008 sentences,** the only ones it read. The page says so in
    "How the sentences were picked and judged" and in the caution. The old sentence that Qwen separates a few
    pairs is gone.
  - **Not changed:** the headline, the three charts' design, the home page's "at least once an hour". The
    standalone `findings/severity/error-profile.html` still shows the first draw, and the page's footer says so.
  - **Where:** `tools/severity_page.py` (every number), `tools/site_page/severity.html`; the three `-v2` files
    are in `rebuild.py`'s `SITE_INPUTS`, so a new `severity.py larger` run makes the page out of date.
  - **Still not on the site:** the audio page (held by the build), and the 41 Qwen answers set aside at 15:47,
    which wait to be asked again.
- **11 Dec. The audio page is published** (Noah, after it was opened for him to read: "publish the audio
  page"). Live 22:56, 0 failures from outside. `audio.html` moved from `PREVIEW_ONLY` (now empty) into
  `SITE_PAGES` in `tools/build_public.py` and into `ALL_PAGES` in `tools/check_public.py`. Its menu entry
  ("Where in the audio the errors are") and its line in the Findings list are live with it. He did not ask for
  any change to its wording or its framing, so the 10 Dec framing stands.
- **11 Dec. "The big picture" is renamed "Overall accuracy"** (Noah: "'big picture' implies that's all that
  matters, which is what my site is arguing against"; he suggested "something like 'aggregate accuracy'").
  - **The name is Claude's pick, not his exact words:** "Overall accuracy" says the same as "aggregate
    accuracy" in plainer words. Change it if he prefers his own.
  - **Where it changed:** the Findings menu (`web/widget/menu.js`), the page's heading ("Overall accuracy: four
    data sets side by side", `tools/site_page/compare.html`), the home page's link and button
    (`front.html`), and the section of that name on each data set's page (`dataset.html`). The file is still
    `compare.html`, so no link breaks. Earlier entries here keep the old name.
- **11 Dec. The headline is "Assessing transcription accuracy from one metric is misleading."** (Noah's wording:
  "I might say assessing transcription accuracy from one metric is misleading". He found Claude's "One number
  can't describe a transcript" "too overly simplistic".) Published 12 Dec (Noah: "do the three fixes, then publish and push"). It replaces "People slip. Machines smooth." (19 Nov), which the 6 Dec entry found
  weakly supported.
  - **Four points under the opening sentence, each linking to its page** (his direction of 6 Dec). Claude chose
    the four and wrote them: Parakeet and Whisper's near-equal scores against their reversal counts; the 95% bar
    under two rules; the 7% of words that hold 20% of the errors; and the author's serious share against the AI
    judge's on the same 96 sentences, with its range. The last is totals only and gives no ratio.
  - **Not changed:** the two
    cards under it with their line "A person makes typos...", which were made for the old headline. Whether
    they stay is his call.
  - **Where:** `tools/site_page/front.html` (the `h1`, `#points`); the numbers in `tools/finding_pages.py`
    (`points`, at the end of `build`).
- **11 Dec. Two findings added, each with its own page** (Noah: "let's add the two findings you mentioned to
  the site with their own page. Include illustrative cards and visualizations"). Published 12 Dec with the headline. The words are Claude's.
  - **"More than half of an engine's errors are where another engine disagrees with it"**
    (`finding-cross-check.html`): hypothesis 10. Cards: two Qwen3 errors where most other engines wrote the
    record's word. Charts: the share of words and of errors flagged, by data set; every recording as a dot;
    the combining chart (36). The title says "more than half" only while that is true of all four data sets.
  - **"At a 95% accuracy bar, the best engine passes 78% of Supreme Court arguments under one scoring rule and
    50% under another"** (`finding-accuracy-bar.html`). Cards: the "gonna" and "I'd" moments. Charts: 27, a
    new one with the bar moved from 90% to 99%, 05 and 25. It names no vendor.
  - **Where:** `tools/finding_pages.py` (the two entries in `build`); the numbers in `tools/site_charts.py`
    (`flags`, `bar`). Both pages sit before "Most of what other studies found" in the Findings list.
- **11 Dec. The presentation charts are on the site, redrawn so they can be hovered and filtered** (Noah: "all
  the visuals generated are great ... I think they belong on the site. I'm just wondering if they can be drawn
  into the website to be interactive and have filtering"). Published 12 Dec with the headline.
  - **A new page, "All the charts"** (`charts.html`, in the Findings menu): the 36 charts of
    `final-paper/final-visualizations/` and three new ones, in seven groups. Each shows its title, what it
    plots, the small print and its source file, all written by the chart's code.
  - **How:** `tools/site_charts.py` runs each chart function as it stands and reads the finished matplotlib
    figure back as shapes; `web/widget/figure.js` redraws them. So the PNGs and the site's charts come from
    the same code and no chart is drawn twice by hand. Claude chose this over rewriting 36 charts for the web.
  - **What "interactive" means here:** hovering or tapping a bar or a dot shows its value; chips above a chart
    fade an engine or a data set. Fading, not removing: the axes do not rescale. A dot does not say which
    recording it is. The charts keep a white sheet in dark mode, because their colours were checked on white.
  - **Not used:** the hand-written notes in the folder's `README.md`, because they have typed-in numbers.
- **12 Dec. Three fixes from Claude's check of the findings** (Noah: "do the three fixes, then publish and
  push"). The wording of all three is Claude's.
  - **The human-transcript finding compares like with like.** Its sentence gave the judge's doubt as 3% of
    Supreme Court cases against 24% on Earnings-22, but Earnings-22 has far more cases of the kind where every
    engine agrees against the transcript. It now gives both kinds: 14% against 61% where every engine agreed
    against it, 0.9% against 5.9% elsewhere. A new limit says these are places the searches turned up, not a
    random sample. The chart and its own headline are unchanged. `doubt()` in `tools/finding_pages.py`.
  - **The severity page says the author's ratings are far stricter.** A new first caution: on the 96 sentences
    the author also rated, 14.8% serious (95% range 6.6% to 24.9%) against the Sonnet judge's 1.5% (0.4% to
    3.1%), weighted back to all error sentences. Totals only, the range given, no ratio, and it says it is one
    rater who is the author. `author()` in `tools/severity_page.py`, from
    `findings/overnight-2/E-weighted-serious.csv`.
  - **The home page's opening sentence uses the random sample.** "At least once an hour" (the searches'
    figure) is now "about 5 times in an hour of audio, on average ... (95% range 4.3 to 5.9) ... on a random
    sample", from `severity_page.per_hour()`. The severity page's line about the home page is reworded to match.
- **12 Dec, later. The headline is "An accuracy score depends on how errors are counted, and it does not say which errors matter."** Noah on the earlier one: "Can mislead implies an active
  attempt to mislead almost, and sort of conveys that I have a bias." Claude offered four wordings that state
  what the data shows and he chose this one. The others: "Scored one way, the best engine reaches 95% accuracy
  on 78% of Supreme Court arguments. Scored another way, 50%."; "A transcript's accuracy score depends on how
  the errors are counted."; "One accuracy score is not enough to judge a transcript." The cards and the four
  points under the headline are unchanged. It is longer, so `h1.long` in `front.html` is a little smaller and wider.
- **12 Dec, evening. The headline says which accuracy: "A transcription accuracy score depends on how errors
  are counted, and it does not say which errors matter."** Noah: "I think the main headline needs a bit more
  clarifying, like transcription accuracy". Claude added the one word and changed nothing else, so the wording
  he chose earlier in the day stands. *Where:* `tools/site_page/front.html`.
- **12 Dec, later. Every chart looked at, and the faults fixed** (Noah: "look at the other 25 charts and fix
  any problems"). In `web/widget/plot.js`: the left margin fits the longest figure on the axis (chart 01's
  "300 hours" was cut off); names under the bars turn on their side when they would collide (chart 08); figures
  over close bars are smaller (chart 02); the middle figure under a column of dots drops the word "middle"
  where there is no room (chart 04); a row whose name takes two lines is taller (chart 23); a figure moves to
  the other side of its range when a marked line would run through it (chart 34).
  - **Words that described the PNG, not the page.** A chart's sub-title and small print still come from
    `final_visualizations.py`, and six of them described a drawing the page does not make ("the black line",
    "Left: ... Right: ...", "Solid dots ... Hollow dots"). A chart in `tools/site_plots.py` can now carry
    `"swap": [(old, new)]`, applied in `spec()`; a swap that finds nothing stops the build. Used on charts 04, 05,
    12, 17, 24 and 28. Chart 28 also gains the line its small print names (the two human transcripts against
    each other, 10.1%).
  - Chart 36 no longer puts the trust table's figure in bold: bold means "best" on chart 02, and the plain vote
    is lower on two data sets.
- **12 Dec. The headline was "Judging a transcript by a single number can mislead."** (Noah's wording; it
  replaces his "Assessing transcription accuracy from one metric is misleading." of the day before.)
- **12 Dec. The two cards under the headline are changed** (Noah: "get rid of the cards that support the old
  headline. See if you can find cards that support this new headline"). The slip ("grand injuries") and the
  tidy-up ("wasn't no albumin") are gone from the home page; both are still on their finding pages.
  - **The new pair, Claude's pick:** the "I'd heard" moment, where all four engines are marked wrong for a
    contraction of the words the court reporter wrote; and a Supreme Court negation error, where an engine gets
    nearly every word right and the sentence says the opposite. One card for each way a score can mislead.
  - The negation card is the first on the Supreme Court page that is not the card just below the pair, and that
    Noah has not rated low. The line over them and the line under them are Claude's.
  - **Where:** `front()` in `tools/build_site.py` (`pair`, `"contrast"`); the check in `tools/check_page.py`.
- **13 Dec. "Article I" replaces the "I'd heard" card** (Noah: "I recall seeing a card that showed its headline
  error as replacing I had with I'd or perhaps vice versa. I don't find that error particularly interesting, and
  I'd like to replace that card"). Offered four moments where all four engines are marked wrong for words that
  were said (a Roman numeral, a statute's bracketed letters, "v." against "versus", "Mt." against "Mount"), he
  chose the first, "with a writeup that this shows that we can't catch all formatting / normalizing errors in
  ASR evaluation".
  - **The card:** the court reporter wrote "Article I, Section 10"; Qwen3 and Nemotron wrote "Article One",
    Whisper and Parakeet "Article 1" (Torres v. Texas Dept. of Public Safety, No. 20-603, 12:17 in). It is in
    three places, as the old one was: under the home page's headline, and on the normalization and accuracy-bar
    finding pages. The "I'd heard" card is on no page now.
  - **What the write-up says, and why it is worded so** (Claude's words): OpenAI's rule counts this as an error
    for all four engines; the site's own scoring does not, because `harmonise.py` reads a Roman numeral after
    "Article", "Title", "Chapter" or "Part" as a number. So the card says the usual rule counts it, that ours
    has a fix, and that ours still counts "Count II" against "Count 2" (scored with `normalize_tokens` on
    13 Dec; "World War II" and "Section II" are charged too). The normalization finding's summary and its
    "no rule can be neutral" paragraph are rewritten around that, and the line under the home page's pair says
    our scoring "can't have a fix for every case like it".
  - Picked from `findings/normalizer/spots.csv` (group "roman"), not in the blind listening sample, not checked
    by ear. The card's top line reads "Counted as an error by OpenAI's rule" (Noah, 13 Dec: "make the label concise but correct"; it first read "Counted as an error", true of that rule and not of ours);
    the first sentence under it says which rule.
  - **Where:** `MOMENTS["article-one"]` in `tools/examples.py`; `front()` in `tools/build_site.py`; the
    `normalization` and `accuracy-bar` entries in `tools/finding_pages.py`.
- **14 Dec. The smoothing page is titled "Which engines tidy speech", not "Language-model smoothing"** (Noah,
  after asking how well the page is backed by data: "I can agreee with which engines tidy speech"). Claude's
  reading was that the counts are sound and the language model as the cause is not: Nemotron, with the largest
  language model, is called tidier least; Qwen3 keeps 70% of Supreme Court restarts and Whisper 5%; the
  rare-to-common word test came out flat. The title, the menu entry and the link on the tidying finding changed.
  - **The opening was reordered by Claude to match; Noah agreed to the title only.** It now leads with the
    7-in-10 share, the Supreme Court's 49% and which engine tidies most and least. The language-model idea
    moved under "More" as the idea tested, with what the page's results say about it. All figures stay computed.
  - **Not changed:** the file name `smoothing.html`, the study, the rest of the page. Nothing was listened to
    (Noah: "I don't think I can get any listening work done now"); the judge's labels are still unchecked by ear.
  - **Where:** `sentences()` in `tools/smoothing_page.py`; `tools/site_page/smoothing.html`; `web/widget/menu.js`;
    `tools/finding_pages.py`; `tools/build_site.py`. Live 09:13 on 14 Dec, 0 failed from outside.
- **14 Dec. Each data-set page says near its top how many recordings and hours were transcribed** (Noah:
  "each dataset page, along the top somewhere, needs to say how many audio files and how many hours of audio
  were transcribed"). The page already had the counts (CORAAL: 271 interviews, 161 hours of audio, 4 engines)
  in a strip under "Overall accuracy", below the cards; the strip now sits in the header, under the opening
  sentence. Nothing was recounted. *Where:* `tools/site_page/dataset.html` (`#facts`).
- **14 Dec. The card section "Negation errors" is now "Reversals of meaning"** (Noah: "I'm OK with reversals
  of meaning. To me, that's basically synonymous with negation errors"). Why: the rate under the heading
  counts every reversal the judge found, and some have no "not" in them (71 of the Supreme Court's 386). This
  replaces the heading kept on 17 Nov and 4 Dec. The home page's "More negation errors" is "More reversals of
  meaning". A card's own top line still reads "Error type: negation error". *Where:* `SECTIONS` in
  `tools/build_site.py`, `tools/site_page/front.html`, `tools/finding_pages.py`, `tools/site_plots.py`.
- **14 Dec. Seven points from another Claude session's check of the pages against the technical record**
  (Noah: "Please scrutinize the following claims, and if they're valid, make the changes"). What Claude found
  and did; built and checked, then published at 16:12 on 14 Dec, 0 failed from outside (Noah: "when it's done, publish it"):
  1. *CORAAL's "leads only because" of the "hm" rule:* valid. The rate line and the best-engine finding now
     compute it from the 11 Dec rescoring (`findings_page.hm_off`, `hm_note`, `hm_detail`); `HM_DECIDES` is gone.
  2. *Judges "agree for about three sentences in four":* valid, that was half the sample. Now counted on all
     3,008 (`severity_page.judges_agree`): 67% the same level, 97% within one.
  3. *Who did what:* partly valid. The pages did not contradict each other outright, but "chose" overstated
     Claude's part. Now "proposed", with the author accepting and deciding what is claimed. The sentence on
     `ai.html` that Noah "accepted some of its proposals and turned others down" is in his voice and is
     Claude's wording: **for Noah to confirm.**
  4. *Qwen "is still reading the cases":* valid, four places. Qwen has read 47,611 of 55,958 and is not
     running. The pages say "has read most of the cases but not all"; `SHOW_QWEN` stays off.
  5. *"Negation" labels:* half valid. The table column "Negations lost or added, per hour" is the negation
     rule's own count (Noah's split of 17 Nov) and is unchanged. The section "Negation errors" keeps its title
     (Noah's term of art, 11 Nov and 4 Dec), but its "How often here" rate is every reversal the judge found,
     so the line now says how many the negation rule found (new statistic `opposite-by-negation`), and the
     card type's hover text says a few are another word. Claude chose this over renaming the section or
     dropping the word-rule cases, which would have changed a count.
  6. *Name the definition of "serious" on the home page:* already named in the hover box since 13 Dec. Added
     to it: the figure by level 3 or 4 alone, 7.5 an hour, "the project's paper counts that way".
  7. *Overlap words "wrong":* valid. The audio page's opening, one chart's hover text and three chart titles
     (`final_visualizations.py`) now say the words "differ from" the transcript. Not changed: "errors" as the
     general term, and the slide deck's own titles (`slide_visualizations.py`).
  - *Where:* `tools/findings_page.py`, `tools/severity_page.py`, `tools/site_stats.py`, `tools/build_site.py`,
    `tools/site_plots.py`, `tools/final_visualizations.py`, `tools/site_page/{severity,audio,ai,front,data}.html`.
- **13 Dec, 23:40. The preview is approved and published** (Noah: "I approve of the website fixes. Publish it and
  deploy it to public"). The two entries below say "NOT published"; both are live now, the "forty-five" / "five"
  first card included. Branch `site-preview-13dec` was merged into `main`; `rebuild.py --deploy` ran all five
  steps and its check of the live site from outside reported 0 failed.
- **13 Dec, late night. The preview's home page leads with an engine's error, not the "Article I" card; NOT
  published either** (Noah, on seeing the preview: "this card is of interest, but not worthy of the first card of
  the homepage, and it should be on the findings page that discusses normalization. We need headliner interesting
  errors for the home page").
  - **First card under the headline:** CORAAL, Lower East Side, an ambulance took "forty-five" minutes to reach a
    shooting and Parakeet wrote "five" (semantic error; Noah rated it 5 by ear). Claude chose it: a different data
    set, engine and kind from the second card, which stays the Supreme Court "That's not our position". Noah has
    not yet said yes to this pick. Runner-up: "Many women thrived" / "were fired" (Supreme Court, Nemotron).
  - **"Article I" stays** on the normalization and accuracy-bar finding pages, unchanged.
  - **The line over the pair** reads "Two real examples:" (Noah: "it's obvious from the play buttons and audiograms
    that they're playable"). The caption under it describes the two new cards; its first link goes to the severity page.
  - **"African American Language" in card explanations too** (Noah: "I'm OK with changing African American
    English"). Changed where a card is read back for the page, so the stored explanations, the judges' answers,
    the data tables and the cited thesis title (Rowe 2005) keep their wording.
  - **Where:** `front()` and the card loop (after `card_title`) in `tools/build_site.py`; `tools/check_page.py`
    (every home-page card now has an error type). The build stops if the "forty-five" card leaves CORAAL's cards.
- **13 Dec, night. Eight changes from Claude's look at the site, built as a preview and NOT published** (Noah,
  asked for improvements and shown eight: "Fix all of these, but do it as a preview that I can approve of before
  it goes live"). They are on the branch `site-preview-13dec` and in `site/` and `public/` on the 5090 laptop.
  **The live site does not have them until Noah approves; do not run `rebuild.py --deploy` from this branch
  before he does.** All eight are Claude's proposals; the wording and the groupings are Claude's.
  1. **Charts fit a phone.** A chart is drawn to the width it has. Under 760 pixels one unit is one pixel, the
     panels go one under another, and a chart of ranges or stacked bars writes each row's name over the row. A
     chart with too many places keeps the width it needs and says "Swipe it sideways". Until now every chart was
     at least 760 pixels wide, and a phone showed its left half with no hint. On a laptop nothing changes.
     *Where:* `web/widget/plot.js` (`room`, `narrow`, `cols`, `above`, `forced`), `.fig-sideways` in `tokens.css`.
  2. **"African American Language" in four more places** (the 25 Nov decision; these were written after it): the
     severity page's line under CORAAL, the audio page's note, and three chart titles and one chart note.
     *Where:* `tools/build_error_profile.py` (`ABOUT`), `tools/site_page/audio.html` (`NOTE`),
     `tools/final_visualizations.py` (`SET_KIND`, charts 32 and 33). The judges' prompts and answers and cited
     titles are left, as on 25 Nov; so are the card explanations that say "African American English".
  3. **Cards that show no engine error are navy, not red.** "Counted as the same", "Counted as an error by
     OpenAI's rule", "Hard to settle" and "A slip by a person" take the reference's navy on the top edge and the
     top line. Red is kept for an engine getting something wrong. *Where:* `NO_ENGINE_ERROR` in
     `tools/examples.py`, `c.tone` in `web/widget/cards.js`, `[data-tone="neutral"]` in `site.css`.
  4. **No stray red circle on a card about scoring.** Where a card's marked words are counted as the same (the
     "Article I" card), nothing is circled. Before, the largest other difference in the clip was circled, and on
     that card it was a dropped "how" a line above the point. *Where:* `proof()` in `web/widget/compare.js`.
  5. **Home page: the two cards straight under the opening paragraph**, the four boxes of results after them
     (two across on a wide screen, under "Four results from the data:"). The line over the cards is now "Two real
     examples to hear:". This is the 14 Nov decision again (listen first): the first play button had slipped to
     two screens down a phone. *Where:* `tools/site_page/front.html`, `"contrast"` in `front()`.
  6. **Home page: a shorter opening paragraph.** "Most of what the algorithms get wrong is minor. But about 5
     times in an hour of audio, an engine makes an error that changes what the transcript says, by an AI judge's
     rating." The 95% range, the judge's name and how the sample was drawn are in the box behind the underlined
     words. Who judged stays in the sentence (13 Oct, 3 Dec). *Where:* `"lede"` in `front()`.
  7. **The findings list is grouped, with an example to play beside a finding.** Five groups, Claude's: "Which
     errors matter", "How errors are counted", "How far the human transcript can be trusted", "Which engine, on
     which speech", "Against other studies". The first two are the two halves of the headline. Two across on a
     wide screen. A finding whose page opens with a clip has a "Hear an example" button that plays it. A finding
     put in no group stops the build. *Where:* `GROUPS`, `hear()` and `listed()` in `tools/finding_pages.py`,
     `tools/site_page/findings.html`.
  8. **Data-set pages show two cards of each kind to begin with** (it was four), with "Show N more". The Supreme
     Court page was about thirty phone screens long. *Where:* `cardGrid()` in `tools/site_page/site.js`.
- **12 Dec. The charts are drawn from data, not from pictures** (Noah: "I'd like it that clicking on a datapoint
  can take you to the right audio, and it has hover text telling you about the data point, and that filtering out
  data does rescale the visualization. And I'd like it to be implemented in a way that allows for future data to
  be added"). This replaces the 11 Dec way, which redrew each finished matplotlib figure and could only fade.
  - **How:** `tools/site_plots.py` has one small function per chart that reads a result file and returns rows.
    `web/widget/plot.js` lays the rows out. It knows no engine's or data set's name: the buttons, bars and
    colours are whatever the rows hold.
  - **Clicking:** a dot that stands for a recording opens that recording's page (four charts, about 5,600 dots).
    Any other bar or dot opens the page it belongs to: the data set's page, the audio page, the severity page,
    or a finding. Claude chose these targets; a bar for a whole data set has no one piece of audio.
  - **Hover:** the name (the case or the interview for a recording), the value, its range where it has one, and
    what was counted (errors and words, recordings, minutes).
  - **Filtering:** switching an engine or a data set off takes its rows out, and the panels, the places along
    the bottom and the axis are worked out again. Charts whose title is about the Supreme Court open with only
    the Supreme Court switched on, and now show the other data sets too when asked.
  - **A new engine or data set:** add its name and colour to `ENGINES` or `SETS` in
    `tools/final_visualizations.py`, make the result files again, rebuild. Charts made from a one-off analysis
    change only when that analysis is run again.
  - **Colours are the site's own** (each engine's colour in `web/widget/tokens.css`), so the charts follow dark
    mode. The PNGs keep the presentation's colours.
  - **Left off the site:** chart 03 (the histograms), which shows the same per-recording rates as chart 04.
    The severity chart is two charts now (the levels, and the serious share).
  - `web/widget/figure.js` (11 Dec) is deleted.

