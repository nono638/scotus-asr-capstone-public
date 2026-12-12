# The site as built, 2 December 2026

A factual record of what is on the pages, for comparing with usability research later.
It describes; it does not recommend.

## How this record was made, and its limits

- **What was looked at.** The built pages in `asr-capstone/site/` (built 2026-12-01, repository at
  commit `bf215e1`), their sources in `tools/site_page/` and `web/widget/`, and the data each page
  carries inline (`const D = {...}`).
- **A browser was used.** Playwright 1.64 is already in `.venv` and drives the Edge already on the
  laptop (the same set-up as `tools/check_page.py`). Nothing was installed. Edge ran headless with
  `--disable-gpu`. `site/` was served on `127.0.0.1` from the `.venv` Python and the server was
  stopped afterwards.
- **Nothing outside the laptop was contacted.** Every request to another address was refused. Two
  things follow:
  1. The pages ask Google Fonts for Newsreader and Atkinson Hyperlegible Next. Those were refused,
     so the screenshots show the fall-back fonts (a Georgia-like serif, Segoe UI). Pixel positions
     below are therefore close, not exact.
  2. `data.html` loads PapaParse from `cdnjs.cloudflare.com`. That was refused, so the page's table
     showed "The table didn't load (Papa is not defined)." The table is described from its source.
- **Viewports.** Desktop 1280 x 800, phone 390 x 844, light mode. Two extra captures in dark mode.
- **Screenshots** (top of page and full page, both widths) of `index`, `scotus`, `findings`,
  `finding-opposite`, `compare`, `data`, `models`, `card-scotus-002`, plus a few interaction
  captures, are in
  `C:/Users/noahc/AppData/Local/Temp/claude/7a7e27a7f0cce1d9/7cb322e2-409f-47a5-b544-98a7d794cd87/scratchpad/site-shots/`.
  That folder is temporary.
- **Counts** (words, folds, positions, tap sizes) were measured in the drawn page by script.
  "Visible words" means text a reader can see with every fold shut, counted inside the page
  wrapper, menu included. The 14 November audit counted differently, so the two sets of numbers
  are comparable only roughly.
- **`site/` is not quite the public site.** The published copy is `public/` (made by
  `tools/build_public.py`). From its source, it adds `<!doctype html>`, `<html lang="en">`, a
  viewport tag, Open Graph tags and a favicon to every page; "Rate clips" at the end of the
  "Listen and explore" menu group and a "Sign in" link at the right of the top bar
  (`web/widget/menu.js:15, 19, 48, 60`); and a footer line "Privacy · Contributor terms · Contact"
  (`public/js/public.js:40-42`). The `site/` pages have no `lang` attribute, and the front page
  there has no doctype or viewport tag. The public copy was not rendered for this record.
- **Not examined:** the whole-recording pages (`recordings/`), the rating, account and admin
  pages, `licences.html`, `privacy.html`, `terms.html` (none of them is in `site/`). The
  smoothing, normalizer, EdAcc, CORAAL, Earnings-22, AI, About and Transcription basics pages
  were measured and skimmed, not read line by line. No screen reader was run.
- **A note on the background files.** `findings/audit/best-practice.md` is not about web design:
  it compares the project's long-audio settings with each engine maker's advice. It has nothing
  on the site.

---

## 1. The top bar

Source: `web/widget/menu.js` (the items), `tools/site_page/site.js:22-33` (skip link, back to
top), `tools/site_page/site.css:28-58` (layout).

### Items, in order

Row 1, left: the site's name as a link to the front page, in bold serif:
**"Writing down speech is harder than it sounds"**.

Row 1, right: four group links. Each goes to the first page of its group.

| # | Group label | Goes to |
|---|---|---|
| 1 | "The story" | `index.html` |
| 2 | "Findings" | `findings.html` |
| 3 | "Listen and explore" | `explore.html` |
| 4 | "How it was done" | `how.html` |

Row 2: the pages of the group the current page belongs to (15 px, grey, between two hairlines).

| Group | Row 2 items, in order |
|---|---|
| The story | "Home", "Transcription basics" |
| Findings | "All findings", "The big picture", "Language-model smoothing" |
| Listen and explore | "Overview", "Supreme Court", "EdAcc", "CORAAL", "Earnings-22", "Whole recordings", "Search every error" (public copy adds "Rate clips") |
| How it was done | "Overview", "The engines", "The scoring rule", "How AI was used", "About the project" |

So 4 group links and 17 page links in all (18 on the public copy), never more than 4 + 7 on screen.

- Two groups each have an item called "Overview".
- Menu labels and page headings differ in places: "The engines" opens a page headed "The models";
  "The scoring rule" opens "The standard scoring counts some right answers as wrong"; "Search every
  error" opens "The data"; "The big picture" opens "The big picture: four data sets side by side";
  "Home" opens "People slip. Machines smooth."
- The data sets are listed by corpus name only ("EdAcc", "CORAAL", "Earnings-22"), with no
  description beside them in the menu.
- The eight `finding-*.html` pages are not in the menu. They are reached from `findings.html`; on
  them the "Findings" group is marked and no row-2 item is marked.
- "The scoring rule" (`normalizer.html`) is in the menu under "How it was done". (The 21 Nov
  decision said it should be reachable only through the findings; the 25 Nov menu lists it.)

### Marking the current page

- The current group: `aria-current="true"` and a 3 px blue line under the label (`site.css:38`).
- The current page in row 2: `aria-current="page"`, bold, navy instead of grey (`site.css:43`).
- Single-card pages (`card-*.html`) call the menu with no current page (`card.html`,
  `siteNav($("#nav"), D.pages, "")`), so they show row 1 only, nothing marked, no row 2.

### On a phone (390 px)

- Below 760 px wide, the four group links are hidden and a pill button labelled **"Menu"** appears
  (79 x 44 px, `aria-expanded`, `aria-controls="nav-all"`).
- The site name wraps to two lines. The bar is then: name (48 px), "Menu" button (44 px), row 2
  (48 px). The whole bar is 150 px tall and the page's own content starts about 188 px down, 22%
  of an 844 px screen. On desktop the bar is 94 px tall.
- Row 2 stays visible on a phone as **one line that scrolls sideways** (`site.css:56-57`), scrolled
  so the current page is in view. On the Supreme Court page the row shows "rview", "Supreme
  Court", "EdAcc", "CORAAL", "Ear": the first and last items are cut off by the screen edges, and
  nothing marks that the row scrolls.
- Pressing "Menu" opens a full list in the page flow (not an overlay): the four group names as
  bold labels, each followed by its pages, indented, 46 px tall each. Row 2 is hidden while it is
  open. The current page is bold. The group names in the open menu are plain text, not links.
- No close button other than "Menu" itself; Escape does not close it (no key handler in
  `menu.js`).

### Other navigation aids

| Aid | Present? |
|---|---|
| Site search | No. The only search box is in the data table on `data.html` ("Search every column…"). |
| Skip link | Yes. "Skip to content", the first Tab stop, visible only when focused; it jumps to the page's `h1` (`site.js:24-30`). Checked: first Tab lands on it. |
| Breadcrumbs | No. Row 2 does that job. Card pages have a sentence instead: "One of the negation errors shown on the Supreme Court page." |
| Table of contents | Only on data-set pages: a row of pill links under "Highlights" with a count each ("Negation errors 8", "Semantic errors 6", "Insertions and hallucinations 4", "Deletions none yet", "Non-verbatim transcription none yet"). The smoothing page has a "Jump to a group" list. No other page has one. |
| Footer | Yes, on every page, small grey text: a build line ("Built 2026-12-01 by tools/build_site.py from the files in findings/.") and "This site was built with a lot of help from AI: the speech engines, the judges that labelled the errors, and the assistant that wrote most of the code. How AI was used." Data pages add credits. No list of pages in the footer. |
| Back to top | A round 44 px button with an arrow, fixed at the bottom right, appears after scrolling 0.8 of a screen (`site.js:45-53`, `site.css:239-244`). Accessible name "Back to top". |
| "Next" link | Finding pages end with "Next: <next finding's title>". Transcription basics ends with "Next: what we found". |
| Landmarks | One `<nav aria-label="Pages">` and one `<footer>` per page. No `<main>` on any page. `<header>` only on data-set pages. |

---

## 2. The front page (`index.html`), top to bottom

Source: `tools/site_page/front.html`. Page title: "Writing Down Speech Is Harder Than It Sounds".
Height: 4,188 px on desktop (5.2 screens of 800), 6,703 px on a phone (7.9 screens of 844).
Visible words with folds shut: **888** (desktop), of 2,789 in the page.

### Before scrolling

**At 1280 x 800**, in order:
1. The bar (name, four groups; row 2 "Home", "Transcription basics").
2. A grey line, 15 px: "A capstone project on speech recognition (CUNY SPS, DATA 698, fall 2026),
   still in progress."
3. Headline (`h1`, about 59 px serif): **"People slip. Machines smooth."**
4. Lede (about 21 px grey serif, 5 lines): "In one Supreme Court argument, the court reporter wrote
   “grand injuries” for “grand juries”, a slip a stenographer could plausibly make: in a common
   steno dictionary the two are one key apart. An algorithm doesn't make typos, but it does tidy
   messy speech, and 1 in 10 of its tidy-ups change what was said."
   - "“grand injuries”" is a link that opens the whole recording at that moment in a new tab.
   - "1 in 10" has the dotted underline (a statistic box, section 6).
   - "Supreme Court" has the pale blue-grey name tint.
5. The top of a white rounded panel (the "hero"): red label "Negation errors"; title (`h2`) "The
   court reporter wrote “can't”; Qwen3 wrote “can”"; a round blue play button (76 px) beside a
   120-bar waveform with a yellow band; under it "City of Hays v Vogt, No. 16-1495, 2017 term,
   3:41 into the recording" and, at the right, "Length" with two buttons "16 seconds" and "31
   seconds"; then the start of the shaded reference band: "Reference transcript (“ground truth”)",
   "as transcribed by Heritage Reporting Corporation, the Court’s official court reporters", and
   the first line of the transcript, cut off by the bottom of the screen.

**At 390 x 844**: the name (two lines), "Menu", row 2, the grey line (two lines), the headline on
two lines ("People slip." / "Machines smooth.", about 35 px), the lede (7 lines), then the hero's
label, title (two lines), play button (60 px) and waveform, the case line (two lines) and "Length"
with the two buttons. The reference band starts at about 852 px, just below the screen.

The play button is at 563 px (desktop) and 666 px (phone), so it is on the first screen at both
widths.

### Does the first screen say what the site is, who made it, and the main finding?

- **What it is:** the site's name, and "A capstone project on speech recognition (CUNY SPS, DATA
  698, fall 2026), still in progress." No sentence on the first screen says that the site compares
  machine transcripts with human ones; that is said further down ("This site puts it beside the
  recording.", about 2,100 px down on desktop).
- **Who made it:** no person is named anywhere on the front page. The course and school are named.
  The page speaks as "I" in its last section. In the public copy the author's name appears on
  `licences.html` and `privacy.html` only; `about.html` does not give it.
- **The main finding:** the headline and the lede carry one claim with a number (1 in 10 tidy-ups
  change what was said), and the hero is one example of a reversed meaning. The summary line
  "627 hours of real speech, each transcribed by people and by algorithms. Most of what the
  algorithms get wrong is minor, but about once an hour one changes what the transcript says."
  is under the diagram, about 2,470 px down on desktop and 3,680 px on a phone.

### Sections, in order

Positions are the heading's distance from the top (desktop / phone). Words are visible words
with folds shut.

| # | Heading (exact) | At (px) | Words | What is there | Links to |
|---|---|---|---|---|---|
| 0 | (grey line, `h1`, lede) | 184 / 251 | 58 + 15 | See above. | Whole recording (new tab) |
| 1 | "The court reporter wrote “can't”; Qwen3 wrote “can”" (`h2`, the hero) | 511 / 598 | 157 | One playable example: label, title, play button, waveform, case line, two length buttons, reference band, "What the engine wrote", the engine's line with the error circled in red, fold "For comparison: Whisper", buttons "See this in context of the full audio" and "Share this card", fold "About this error". | Whole recording (new tab); the card's own page (via Share) |
| 2 | "A sentence can have 92% of its words right and say the opposite of what the speaker said" | 1,362 / 1,796 | 143 | One line: "Mistakes differ in kind, not only in number. Here is one sentence from a Supreme Court argument, as the score sees it. More on this". Then one sentence shown word by word with two words struck through on yellow, a "Hear it" button ("8 seconds"), and two boxes: "The score: 92% accurate" (green top line) and "The meaning: reversed" (red top line). | `finding-opposite.html` ("More on this"); whole recording; "The card" |
| 3 | (no heading: three ways in) | about 1,840 / 2,580 | 54 | Three blocks with a blue top line: **"New to transcription?"** "Five ideas that make sense of the rest: what a transcript is for, and how one is scored."; **"See what we found"** "Each finding is something to hear, then a chart, then the detail."; **"Check how it was done"** "The engines, the scoring rules, the data, and where AI was used." | `basics.html`, `findings.html`, `how.html` |
| 4 | "How it works" | 2,056 / 2,947 | 124 | "Most people who use a transcript only ever read it, or a summary of it. This site puts it beside the recording. What a transcript is for". A diagram of six boxes: "The recording" → "A person" → "The record", and → "An algorithm" → "Machine transcripts", both → "You" ("read them side by side and listen to the audio, where its licence allows. Try one"). Caption with three statistics, then fold "More". | `basics.html#purpose`; "You" box links to the hero |
| 5 | "More negation errors" | 2,627 / 3,887 | 82 | "The top negation error from each of the other data sets with audio: a place where an engine and the human transcript say opposite things." Two folded cards, each a bar with a red left edge: "Negation errors on EdAcc / The transcriber wrote “ANOTHER”; Canary wrote “not a”" and "Negation errors on CORAAL / The research assistant wrote “don't”; Qwen3 wrote nothing there". Fold "How these were picked". Then one line: "Each kind of error, with an example to hear: Names you'll meet. How often each engine makes them, on every data set: The big picture." | `basics.html#names`, `compare.html` |
| 6 | "The four data sets" | 3,092 / 4,470 | 142 | "Each has its highlights to hear, and every recording from start to finish." Four columns (stacked on a phone, 1,600 px tall there): name in 32 px bold serif, what it is in bold grey ("oral arguments", "accented speech", "African American Language", "earnings calls"), size ("258 arguments, in four terms, 310 hours"), one sentence, a filled blue button "Highlights" ("Results" for Earnings-22), a link "Whole recordings: all 258 arguments" ("Read all 125 calls (no audio licence)"), and "The data set's own site ↗". Under them two outlined buttons: "The big picture: all four data sets side by side" and "Search the data: every error found, in one table". | Each data-set page; whole recordings; each data set's own site (new tab); `compare.html`; `data.html` |
| 7 | "Made with a lot of help from AI" | 3,696 / 6,094 | 52 | "AI models wrote the machine transcripts, an AI judge labelled the errors, and an AI assistant wrote most of the code. I chose the questions and decided what is claimed." Fold "More" (128 words). "How AI was used, in full. Where the work stands: About this project." | `ai.html`, `about.html` |
| 8 | (footer) | about 3,990 / 6,460 | 44 | Fold "Data credits" (105 words, ends with a link "Full credits and licences." to `licences.html`, which exists only in the public copy), the build line, the AI line. | `licences.html`, `ai.html` |

### Paths by audience

There is no path named for a kind of reader (court reporter, student, decision maker). The three
blocks in row 3 are named by what the reader wants to do ("New to transcription?", "See what we
found", "Check how it was done"); the source comment says so: "Three ways in, named by what you do
there rather than by who you are (25 Nov 2026)" (`front.html:67`).

### How the hero differs from an ordinary card

- A separate large round play button (accessible name "Play 16 seconds", then "Stop").
- A 120-bar waveform (cards have 60).
- The length buttons carry the label "Length".
- Its "About this error" fold holds the explanation, the how-it-was-found line and "Checked by
  ear.", but not the "Show normalized text" box or the "This card's own page" link. The page-wide
  "Show normalized text on every card" box is inside the "How these were picked" fold.

---

## 3. A card, piece by piece

Source: `web/widget/cards.js:100-124` (order of parts), `web/widget/compare.js` (transcripts and
marks), `web/widget/listen.js` (player), `site.css:80-101, 326-340`, `tokens.css:83-155`.

### What is visible at once, in order

1. **A coloured top edge**, 4 px, in the colour of the card's kind of error.
2. **Kind label**, 15 px bold, same colour: "Negation errors", "Semantic errors", "Insertions and
   hallucinations" or "Non-verbatim transcription".
3. **Title** (`h3`, 1.35 rem bold serif). Three wordings:
   - "The court reporter wrote “can't”; Qwen3 wrote “can”"
   - "The court reporter wrote “not”; Qwen3 wrote nothing there"
   - "Parakeet wrote “the United States.” in a pause, where the court reporter wrote nothing"

   The human is named by data set: "The court reporter" (Supreme Court), "The transcriber"
   (EdAcc), "The research assistant" (CORAAL). The engine's name carries its sand tint and
   coloured dot.
4. **Two length buttons**, pills 40 px tall, each with a small triangle: for example "▶ 16 seconds"
   and "▶ 31 seconds". The one in use has a blue outline and blue text. There is no word "Play" on
   them; the group's accessible name is "Play".
5. **A waveform**, 60 grey bars, 44 px tall, with a yellow band over the stretch where the
   reference's words in question are spoken. Accessible name: "The clip's waveform. The yellow band
   is where the engine goes wrong; click to play from a point."
6. **The reference band**: shaded, with a navy left edge. Heading in bold: "Reference transcript
   (“ground truth”)" where “ground truth” is italic with a dotted underline (its hover note reads
   "…according to a fallible human."). Under it in grey: "as transcribed by Heritage Reporting
   Corporation, the Court’s official court reporters" (EdAcc: "as transcribed by professional
   transcribers (the corpus does not say who)"; CORAAL: "as transcribed by CORAAL project research
   assistants and checked by a linguist"). Then the transcript in 18 px serif (17 px on a phone),
   as written, with the words in question on a yellow highlight.
7. **"What the engine wrote"**, a small bold grey line.
8. **The engine's line**: the engine's name in its own colour with a dot (to the left on desktop,
   above the text on a phone), then its transcript as the engine wrote it.
9. **Fold: "For comparison: Whisper"** (sometimes followed by "(wrote at least half of these
   reference words exactly)"). Shut. All 61 cards have one.
10. **Two buttons**: a filled blue "See this in context of the full audio" (opens the whole
    recording in a new tab, 5 seconds before the moment) and an outlined "Share this card".
11. **Fold: "About this error"**. Shut.
12. **A last line**, 14 px grey: "Checked by ear." or "Not yet checked by ear." (31 of the 61 cards
    say "Checked by ear.")

### What is folded

- **"For comparison: …"**: one other engine's transcript of the same stretch, same layout, with
  its differing words tinted.
- **"About this error"**:
  1. one plain sentence on what the error does ("Justice Ginsburg said the person can't object to
     a prior compelled statement being used; Qwen3 wrote that he can object.");
  2. where it is ("City of Hays v Vogt, No. 16-1495, 2017 term, 3:41 into the recording"; on other
     data sets "EdAcc conversation EDACC-C23_P2 (dev split), 19:25 into the recording",
     "Rochester interview ROC_se0_ag1_f_02_1, 36:08 into the recording");
  3. how it was found, joined with dots: "Found by the rule for a lost or added “not” · explained
     by Claude (AI) after reading the text, not by ear · Sonnet: opposite, severity 4 of 4";
  4. a tick box "Show normalized text" (unticked);
  5. a link "This card's own page".

So the sentence that says what the error means, the case and time, and the AI judge's verdict are
all inside a fold. The title, the two transcripts and the marks are what a reader sees without
opening anything.

### How errors are marked

| Mark | Looks like | Means | Also carried by |
|---|---|---|---|
| Yellow highlight in the reference band | `#ffe066` background, dark text | The reference's words the card is about | Nothing but colour (a `span`, not a `<mark>`; no hidden text) |
| Red ring around yellow in the engine's line | 2 px `#c0182b` rounded outline, yellow fill | The engine's error the card is about | Shape (the ring) and hidden text for screen readers: "circled, the engine's error: " (`compare.js:217`) |
| Small empty red circle in the engine's line | 0.9 em circle, 2 px red outline | Words left out at this point | Shape; `role="img"`, label "words left out here" (`compare.js:222`) |
| Pale yellow tint in the engine's line | `#fff3c4` background | Other words that differ from the reference | Colour only, at 1.11:1 against the white card |
| Blue block with white text | `#2d4bd6` | The word being spoken (on every line at once) | Colour only; it moves with the audio |
| Faint lilac shade on characters | `#ebe7f3` | Characters normalization wrote in (only when "Show normalized text" is ticked) | Colour only; explained in a `title` hover text |
| Yellow band on the waveform | `#ffe066` | Where in the clip the error is | The waveform's accessible name |

- Nothing is added to the engine's text: no strike-through, no correction written beside it.
- The key to these marks is not on the card. On data-set pages it is a fold, "How to read a card",
  placed after all five kind sections (8,129 px down on desktop, 17,447 px on a phone for the
  Supreme Court page). It is open only on single-card pages.
- The card's colour says its kind (`site.css:81-88`): negation and semantic cards are both
  red (`--e-meaning` `#c62828`), insertion cards green (`#4d7c0f`), non-verbatim cards purple
  (`#6d3fc4`). Deletion cards would be pink (`#c2187a`); none is shown.

### How many cards, and how they are grouped

| Page | Cards in all | Shown at first | Sections with cards (count in each) | "Show more" buttons |
|---|---|---|---|---|
| Supreme Court | 18 | 12 | Negation errors 8, Semantic errors 6, Insertions and hallucinations 4 | "Show 4 more", "Show 2 more" |
| EdAcc | 19 | 8 | Negation errors 7, Semantic errors 12 | "Show 3 more", "Show 8 more" |
| CORAAL | 24 | 13 | Negation errors 8, Semantic errors 11, Insertions and hallucinations 2, Non-verbatim transcription 3 | "Show 4 more", "Show 7 more" |
| Earnings-22 | 0 | 0 | (no audio, so no cards) | none |

- 61 cards in all. Each section shows its first 4 and puts the rest behind one button
  (`site.js:109-119`). Pressing it draws the rest and removes the button; focus is not moved
  anywhere.
- Cards are grouped by kind of error, in a fixed order: Negation errors, Semantic errors,
  Insertions and hallucinations, Deletions, Non-verbatim transcription. Within a section the order
  comes from a ranking model; nothing on the card shows its rank.
- No pagination, no filter and no sort for cards. The only card-wide control is the tick box "Show
  normalized text on every card".
- Layout: two cards a row on desktop (each 551 px wide and about 930 to 1,140 px tall), one a row
  on a phone (358 px wide, about 1,150 to 1,400 px tall, so one card is 1.4 to 1.7 phone screens).
- A section with no cards shows one italic line instead: "No deletion cards: they point at how we
  cut up long recordings more than at the engines." or "No examples picked for this page yet." or
  (EdAcc) "Nothing of this kind clear enough to show here yet."
- Finding pages open with 0 to 4 cards and, on four of them, a button "See 6 more examples" (or
  "See one more example") that opens more cards on the same page, grouped under data-set names.

### The audio player

- **Clip lengths.** Each card has two stretches of one clip. Over the 61 cards the shorter is 9 to
  24 seconds (median 17) and the longer 24 to 38 seconds (median 32). The buttons show the real
  length. The longer one also shows more of the text: words outside the stretch in use are hidden.
- **Starting and stopping.** Pressing a length plays that stretch from its start. While it plays
  the button turns solid blue and its triangle becomes a square. Pressing it again stops it.
  Pressing it once more starts from the beginning: there is no pause and resume.
- **Synced words.** The word being spoken turns blue on the reference line and on every engine
  line at the same time (seen in a capture: "cause" lit on both lines at 9.9 s). Bars of the
  waveform fill blue as the clip plays (21 of 60 at that moment).
- **Seeking.** Click a word to play from it to the end of the stretch; click the waveform to play
  from that point. Both work by mouse or touch only: the words and the waveform cannot be reached
  with the Tab key.
- **One at a time.** There is one hidden `<audio>` element per page (`listen.js:25-27`). Starting a
  second card stops the first and clears its lit words (checked).
- **What the player lacks.** No native controls, no time read-out, no volume, no speed control, no
  download. Nothing plays by itself.
- **For screen readers.** The buttons are toggle buttons (`aria-pressed`, true only while
  playing). A live region says "Playing. Press the button again to stop." A clip that fails says
  why in text ("The clip didn't load: network error. Tried …").
- **Loudness.** The site decisions log says card clips are levelled to about -20 dBFS.

### "Share this card"

On a touch device with a share sheet it opens the sheet; elsewhere it copies the card page's
address and shows "Link copied" for 2.5 seconds (`cards.js:127-146`).

### What a single-card page adds (`card-scotus-002.html`)

- Heading: "One error, from the Supreme Court recordings".
- A line: "One of the negation errors shown on the Supreme Court page." (two links).
- A fold "About this project": "A capstone on speech recognition (CUNY SPS, DATA 698, fall 2026).
  It compares AI speech engines with the transcripts people made for the same recordings."
- The same card, alone, up to 48 rem wide. Its top is 239 px down on desktop and 289 px on a phone.
- **"How to read it"**, open: five rows, each a sample of a mark and what it means ("Reference:
  The human transcript that came with the recording, with the words in question highlighted.",
  "word (ringed): The engine's error the card is about.", "(small circle): Where the engine left
  words out.", "word (tinted): Other words that differ from the human transcript.", "▶ 16 seconds:
  Plays the clip. The words light up as they are spoken."), and a fold "More" ("Another engine's
  version is a click away, under “For comparison”. The foot of the card says how the case was
  found and whether anyone has checked it by ear yet.").
- "Every card from the Supreme Court page, and the front page: Writing Down Speech Is Harder Than
  It Sounds."
- The top bar without row 2 and with no group marked.
- There are 129 card pages in `site/` (39 Supreme Court, 35 EdAcc, 55 CORAAL) for 61 cards shown.
  A page whose card has been taken down is headed "This card is no longer shown" and links to the
  cards shown now (`card.html`).

---

## 4. A data-set page (`scotus.html`), section by section

Source: `tools/site_page/dataset.html`. Page title: "Supreme Court: Writing Down Speech Is Harder
Than It Sounds". Height: 12,327 px on desktop (15.4 screens), 23,562 px on a phone (27.9 screens).
Visible words with folds shut: **3,144** (of 8,630 in the page); about 2,160 of them are in the
three sections that hold the twelve cards.

| # | Heading (exact) | At (px, desktop / phone) | What is there |
|---|---|---|---|
| 0 | `h1` "The Supreme Court: the engines against the official record" | 142 / 188 | Lede: "Oral arguments from four terms, 2010 to 2025. Four engines transcribed them, and we checked every word against the Court's own transcript, made by a professional court reporter." A small grey link: "Whole recordings: listen to all 258 arguments". |
| 1 | "Highlights" | 318 / 495 | The row of five pill links with counts. Then one block per kind of error: a heading (`h3`), one sentence in larger serif type, the cards (first four), "Show N more", a fold "What this is, and how it was counted". |
| 1a | "Negation errors" | 436 / 748 | "The engine says the opposite of what the human transcriber heard." 4 cards + "Show 4 more". After the fold, a chart: "**Reversals Claude Sonnet found, by engine,** in all the arguments, judging from the text." |
| 1b | "Semantic errors" | 3,151 / 6,774 | "A word or a number differs from the human transcript, and the engine's sentence often still reads as if nothing were wrong." 4 cards + "Show 2 more". |
| 1c | "Insertions and hallucinations" | 5,640 / 12,444 | "Words appear in a pause, where the voice detector hears no speech." 4 cards. |
| 1d | "Deletions" | 7,663 / 16,944 | "The engine leaves out a stretch the human transcript has, and in 7 in 10 its text reads on with no sign of the gap." Italic: "No deletion cards: they point at how we cut up long recordings more than at the engines." Folds "Why" and "What this is, and how it was counted". |
| 1e | "Non-verbatim transcription" | 7,910 / 17,227 | "Where the human transcript keeps the speech word for word, the engine tidies it: Whisper writes 8 in 10 of the record's restarts only once." Italic: "No examples picked for this page yet." Then the fold "How to read a card" and the tick box "Show normalized text on every card". |
| 2 | "The big picture" | 8,286 / 17,658 | "Qwen3 gets the fewest words wrong here, 4.1%; Whisper gets the most, 5.5%." Three big numbers: "258 arguments, in four terms", "310 hours of audio", "4 engines on every term, eight on 2017". Chart: "Word error rate (WER) by engine and term" with "Errors per 100 words of the human transcript. Lower is better." and a fold "How it is scored". |
| 3 | "How the cards were found" | 9,206 / 19,196 | "The likely errors that would change what a reader takes away from the transcript." "Each card is a place where an engine and the human transcript disagree. The human transcript is the better bet there, not a certainty, so listen and judge." A six-step diagram: "The recording", "4 engines", "Transcripts compared", "Deterministic evaluation", "LLM as a judge", "Interesting errors found algorithmically*". Caption: "How a card gets made. Data-integrity checks run at several steps in the pipeline. * Ranked by machine-learning models trained on the author's ratings, by ear, of 525 error spots." Fold "How the cards were picked" (384 words). |
| 4 | "Listen to every Supreme Court recording, start to finish" | 9,683 / 19,991 | A pale blue panel: "Play a recording with every transcript running beside it, and hear for yourself who got it right." A filled button "▶ Listen to all 258 arguments". Fold "More". |
| 5 | "Who wrote the “true” transcript" | 9,997 / 20,378 | A white box with a navy left edge: "Professional court reporters, from the firm the Court hires." Three steps: "The argument", "A court reporter", "Posted the same day". Button "Go to the data set: supremecourt.gov: oral argument transcripts ↗". "Claude Sonnet, reading the cases found here, thinks the human transcript itself looks wrong in 3% of them." Fold "Sources, licence and how to cite". |
| 6 | "The scores in detail" | 10,377 / 20,991 | Two sortable tables: "Word error rate, term by term" (4 engines x 5 columns, two decimals, e.g. "4.12%") and "What the rules flagged, per hour of audio" (columns "Negations lost or added, per hour", "Number substitutions, per hour", "Insertions in silence, per hour", "Runs of deletions, per hour", "Non-verbatim edits, per hour", "Hours"), with the line "Counted by the Python rules before any judge or ear has looked, so these are upper bounds." A fold "More" over each. |
| 7 | "What makes a word go wrong" | 11,096 / 21,831 | "Where a word falls matters far more than which engine wrote it." "What is going on around a word accounts for 22% of what the recording leaves unexplained. The engine accounts for 0.3% (McFadden's pseudo R²)." "The bars: how many times the odds that an engine misses a word go up when…" A switch ("All four terms", "2010", "2017", "2021", "2025") and 13 bars. (Supreme Court and EdAcc only.) |
| 8 | "How much is done" | 11,821 / 22,971 | "Every term of arguments on disk, and how far each of the four default engines has got." Fold "Show the progress, part by part". |
| 9 | (footer) | about 12,050 / 23,250 | Credit line, fold "Full credit, as the licence asks", build line ending "Hover over a number in a sentence for its count.", fold "More", the AI line. |

### How far down the first card and the first number are

| | Desktop (800 px screen) | Phone (844 px screen) |
|---|---|---|
| First card's top edge | 528 px (on the first screen) | 856 px (1.01 screens: it starts just below the first screen) |
| First card's title | 586 px | 914 px |
| First play button | 646 px | 998 px (1.2 screens) |
| First number of any kind | 193 px: "four terms, 2010 to 2025" in the lede | 287 px |
| First count | 374 px: "8" beside "Negation errors" in the pill row | 542 px |
| First statistic about the engines | 2,730 px (3.4 screens): reversals per hour in the first chart ("Whisper 0.26 … Parakeet 0.41") | 6,151 px (7.3 screens) |
| First word error rate | about 8,330 px (10.4 screens): "Qwen3 gets the fewest words wrong here, 4.1%" | about 17,700 px (21 screens) |

On the first desktop screen the reader sees the heading, lede, "Highlights", the pill row, the
first section's heading and sentence, and the top 270 px of two cards (label, title, length
buttons, waveform, first line of the reference band). On the first phone screen the reader sees
everything down to the sentence "The engine says the opposite of what the human transcriber
heard."; the card begins on the next screen.

The other data-set pages use the same template. Earnings-22 has no cards: its "Highlights" heading
becomes "What went wrong, and how often", the card diagram and card key are removed, and its lede
ends "There is no audio on this page: Rev, who made Earnings-22, states no licence for its audio."

---

## 5. Charts

Source: `web/widget/chart.js`, styles in `web/widget/tokens.css:157-268`. All charts are drawn by
hand in HTML and SVG; there is no chart library.

### Every kind of picture, and where

| # | Kind | Where | Title or headline wording |
|---|---|---|---|
| 1 | **Dot rows** (`Chart.facets`, "Dots"): one thin grey line per data set (or term), one see-through dot per engine | Data-set pages (2 each); `compare.html` (2); six finding pages (1 or 2 each); `smoothing.html`; `normalizer.html` | "Reversals Claude Sonnet found, by engine, in all the arguments, judging from the text."; "Word error rate (WER) by engine and term"; "Word error rate (WER), by data set and engine"; "Kinds of error per hour, by data set and engine"; on finding pages a sentence, e.g. "Parakeet reverses the meaning most often, or within chance of the most, on all four data sets." |
| 2 | **Small panels of horizontal bars**: the same charts after pressing "Bars" | Same places | Same |
| 3 | **Horizontal bars on a log scale with a thin line for the 95% interval** (`Chart.bars`) | "What makes a word go wrong" on the Supreme Court and EdAcc pages | "Where a word falls matters far more than which engine wrote it." |
| 4 | **Scatter plot** (`Chart.scatter`): 258 dots, one per argument, a dashed diagonal | `finding-normalization.html` | "In 74% of Supreme Court arguments, the rule decides whether Qwen3 or Whisper scores better." |
| 5 | **Plain bars** (`Chart.plain`), all one blue | `finding-disagreement.html` | "How far apart people are" |
| 6 | **One strip in four coloured parts**, each part a button | `finding-other-studies.html` | "Of 17 findings from published studies, we see 9 in our data too, 4 more weakly and 1 not at all; 3 can't be compared." Parts: "9 We see it too", "4 We see it, weaker", "1 We don't see it", "3 Can't compare". |
| 7 | **Stacked and strip charts** | `smoothing.html` (a before-and-after strip figure and three more charts) | Not read in detail for this record. |
| 8 | **Process diagrams** (boxes and arrows in HTML, not data) | Front page "How it works"; data-set pages "How a card gets made" and the three steps under "Who wrote the “true” transcript"; `models.html` "Three ways to turn speech into text" and "Who wrote the text they learned from"; `ai.html`; `data.html` "what one row means" | |
| 9 | **A worked example of the word error rate** | `compare.html`, "How the word error rate is counted" | A made-up sentence in two rows ("Person", "Engine"), tags S, D, I, and "Word error rate = (S + D + I) ÷ the person's words = **3 ÷ 5 = 60%**" |
| 10 | **A scored sentence**: words in a row, missed words struck through on yellow | Front page, `finding-opposite.html`, `basics.html` | "The score: 92% accurate" / "The meaning: reversed" |
| 11 | **Waveforms** | Every card (60 bars), the front-page hero (120 bars) | |
| 12 | **Big-number tiles** | Data-set pages under "The big picture" | "258 arguments, in four terms", "310 hours of audio", "4 engines on every term, eight on 2017" |
| 13 | **Sortable tables** | Data-set pages "The scores in detail"; tables inside folds on finding pages | |
| 14 | **Thin progress meters** | Inside "Show the progress, part by part" | |

`findings.html` and `models.html` have no data chart (the models page has two diagrams).

### How values are labelled

**Dot rows, desktop.**
- No axis, no ticks, no gridlines.
- Each dot is named in place with its value ("Nemotron 5.1%"). The lowest and highest sit beside
  their dots; the ones between sit above or below the line, and a label is hidden when there is no
  room for it (`chart.js:344-357`).
- A legend ("Key") under the chart repeats the engines with a coloured dot each. So the chart has
  both direct labels and a legend.
- A line under the chart states the scale: "The dots run from 3.5% to 6.3%, not from zero, so that
  the differences show." The scale is fitted to the data and does not start at zero.
- On the "Behind the best" view each row starts at its own best engine, shown with its rate
  ("Qwen3 4.1%"), and the others show a gap ("Nemotron +1.0"). The line reads: "Each row starts at
  its best engine. The further right, the more extra errors in every 100 words."
- An engine "within chance" of the leader, or the pair a finding compares, has a dark ring outside
  its dot.

**Dot rows, phone (below 760 px).**
- The names beside the dots are hidden. Under each row's title one line gives only the two ends:
  "Whisper 0.26 to Parakeet 0.41". The dots between are identified by colour and the legend; their
  values show only when a dot is tapped or focused.

**Bars.** Every bar has its value at the right end of its row and its engine's name with a colour
square at the left. Where a value is withheld the row says "held back" in place of a bar.

**Odds bars.** Value at the right ("12.2×"); a scale row under the bars reads "1 (no change)",
"2×", "5×", "10×", "20×" (a log scale). The 95% interval is a thin dark line over the bar's end;
its numbers appear only in the hover box.

**Scatter.** Both axes have tick numbers and labels ("Whisper error rate (%)", "Qwen3 error rate
(%)"); the two halves are labelled "Qwen3 better" and "Whisper better"; a sentence above counts
the result ("Qwen3 has the lower error rate in 249 of the 258 arguments shown.").

**Decimals.** Word error rate: one decimal on charts and in sentences ("4.1%"), two in tables
("4.12%"). Per-hour rates: two decimals ("0.26"). Shares on finding charts: whole percent ("46%").

### Colours (from `web/widget/tokens.css`)

Light mode first, dark mode in brackets.

| Token | Hex | Used for |
|---|---|---|
| `--qwen3` | `#0e7c74` (`#3cc7b9`) | Qwen3: dots, bars, the dot beside its name |
| `--whisper` | `#b5650d` (`#f0a64a`) | Whisper |
| `--parakeet` | `#6550c8` (`#a797f7`) | Parakeet |
| `--nemotron` | `#3f7d1c` (`#8fd16a`) | Nemotron |
| `--canary` | `#7a6a12` (`#d6bc5a`) | Canary |
| `--granite` | `#5d6676` (`#a9b1c0`) | Granite |
| `--record` | `#14213d` (`#e7ebf3`) | The reference band's left edge |
| `--e-meaning` | `#c62828` (`#ff7a6b`) | Negation and semantic cards (edge, label); the "S" tag |
| `--e-fact` | `#00796b` (`#3dd6c6`) | Changed-fact items (front-page fold edge) |
| `--e-invented` | `#4d7c0f` (`#a3e635`) | Insertion cards; the "I" tag |
| `--e-skips` | `#c2187a` (`#ff85c8`) | Deletions; the "D" tag |
| `--e-edits` | `#6d3fc4` (`#b79bff`) | Non-verbatim cards |
| `--mark` | `#ffe066` (`#ffd447`) | Highlighter: the words in question, the ring's fill, the waveform band |
| `--mark-soft` | `#fff3c4` (`#3a3212`) | Other differing words |
| `--proof` | `#c0182b` (`#ff8f9a`) | The red ring and the small circle |
| `--now` | `#2d4bd6` (`#5b78ff`) | The word being spoken |
| `--norm` | `#ebe7f3` (`#2a2c45`) | Characters normalization wrote in |
| `--accent` | `#2d4bd6` (`#9db0ff`) | Links, filled buttons, played waveform bars, odds bars, plain bars |
| `--tag-dataset` | `#dce7f2` (`#213350`) | Tint behind a data set's name in running text |
| `--tag-engine` | `#f2e9db` (`#3a3020`) | Tint behind an engine's name; "machine" boxes in diagrams |
| `--t2010`, `--t2017`, `--t2021`, `--t2025` | `#4063a8`, `#b5532a`, `#5f7f2a`, `#8a4f9e` (`site.css:4`) | Court terms on the scatter plot |
| page, card, ink, muted | `#f6f7fb`, `#ffffff`, `#14213d`, `#55607a` | Background, panels, text, grey text |

Things to know about the colours:
- Each engine keeps one colour on every chart and beside its name.
- Three error-kind colours sit close to three engine colours: `--e-fact` `#00796b` and `--qwen3`
  `#0e7c74`; `--e-invented` `#4d7c0f` and `--nemotron` `#3f7d1c`; `--e-edits` `#6d3fc4` and
  `--parakeet` `#6550c8`.
- The "other studies" strip reuses engine and error colours for something else: green
  (`--nemotron`) "We see it too", teal (`--qwen3`) "We see it, weaker", red (`--diff` `#b42318`)
  "We don't see it", grey (`--granite`) "Can't compare".
- Dots are filled at half strength with a full-strength outline. The six engine colours are close
  in lightness to one another (contrast between any two is 1.0 to 1.4:1), so they differ by hue
  only.
- Dark mode follows the reader's system setting. There is no switch on the page.

### What needs hovering or clicking

- **Chart hover boxes.** Pointing at, or tabbing to, a dot or bar opens a small box above it: the
  value in bold, whose it is ("Nemotron on Supreme Court"), and one or two lines, for example "2nd
  lowest of 4 engines on Supreme Court", "35.6 hours of audio", or a line of the form "Sonnet read N
  of these: X% reverse the meaning, Y% change or garble it, Z% leave it as it was." (`compare.html`,
  the second chart's `tip`). Dots and bars can be reached with Tab and have spoken names ("Nemotron,
  Supreme Court: 5.1%"). The box has no pin: it closes when the pointer or focus leaves.
- **Only in a hover box:** an engine's rank; the hours behind a rate; the AI judge's split of the
  negation cases; the 95% interval of an odds bar; on a phone, the value of any dot that is not an
  end of its row.
- **Only after a click:** the bars view; the second measure ("How many", "Error rate"); five of
  the six kinds on the compare page's second chart; the table and sources under "The numbers, the
  rows and the fact-checks".

### Filters on `compare.html`

- One bar, **"Filter the charts"**, serves both charts. It is a fold: open by default on a screen
  62 rem wide or more, where it also sticks to the top of the window while the page scrolls (136
  px tall when open; the page's text passes under it); shut by default on a phone, where it does
  not stick.
- Beside its title it says what is chosen: "all engines on all data sets".
- Controls, in order:
  - "Engines": six on/off chips with a colour square each ("Qwen3", "Whisper", "Parakeet",
    "Nemotron", "Canary", "Granite"). An off chip has a dashed outline. The last one left on
    cannot be switched off.
  - "Data sets": four on/off chips ("Supreme Court", "EdAcc", "CORAAL", "Earnings-22").
  - "Draw as": "Dots" / "Bars".
  - "Group by": "Data set" / "Engine".
  - "Show all", a text button that appears once something is switched off.
- Each chart also has its own "Show" row. Chart 1: "Behind the best" (chosen first) / "Error rate".
  Chart 2: "Negations lost or added" (chosen first), "Judged real reversals", "Number
  substitutions", "Insertions in silence", "Runs of deletions", "Non-verbatim edits"; one line
  under the row explains the kind chosen ("A “not”, “no”, “never” or the like that the engine
  dropped or added. Not every one reverses the meaning.").
- The scale belongs to the measure, so switching engines or data sets off does not rescale. Each
  kind on chart 2 has its own scale.
- The filter changes only the charts. On finding pages the bar says so: "The filters change the
  charts. The sentences and tables always use every engine and data set."
- Data-set pages have the same controls inside each chart, with "Terms" (or "Parts") in place of
  "Data sets".
- There are no chance or interval marks on `compare.html`, and the words "within chance" do not
  appear on it.

### How "within chance" is worded and shown

- **Defined once per finding page**, inside the fold "How we count" at the foot: "Where two
  engines are compared, the gap comes with a 95% range from resampling recordings. A range that
  includes zero is called “within chance”: a gap so small that it could be luck."
  (`finding.html`, the `#how-count` fold.) The opposite term is "beyond chance".
- **In headlines:** "Parakeet reverses the meaning most often, or within chance of the most, on all
  four data sets." with the second line "It is clearly ahead of every other engine only on the
  Supreme Court and CORAAL."; "Parakeet's errors are more often garbled than Qwen3's on all four
  data sets, beyond chance on each."; on the Earnings-22 page, "Nemotron gets the fewest words
  wrong here, 10.8%, within chance of Qwen3; Whisper gets the most, 12.2%."
- **On the chart:** a dark ring around the leading dot and around every dot within chance of it
  (bold text in the bars view). The caption explains: "Reversals of meaning in each engine's own
  errors. Ringed (bold as bars): the most on that data set, and any engine within chance of it."
  There are no error bars or ranges drawn on the dot charts.
- **In the folded table** ("The numbers, the rows and the fact-checks"): a column "Lead over the
  next (95% range)" with entries such as "34 over Qwen3 (+10 to +59)" and "6 over Parakeet (-12 to
  +23)", and a column "Most, beyond chance over" listing engines; or a last column reading "beyond
  chance".
- **In the fact-check line** of the same fold: "paper-16 (within chance)".
- Where a comparison was not tested the caption says so: "The others are shown beside them, with
  no test of chance."

---

## 6. Numbers in text

### How statistics are written

| Form | Examples from the pages |
|---|---|
| "N in 10" | "1 in 10 of its tidy-ups change what was said"; "in 7 in 10 its text reads on with no sign of the gap"; "8 in 10 of the record's restarts"; "6 in 10 of the speakers" |
| "N of M" | "1 of 237 places we checked"; "23 of the 25 words"; "15 of 18"; "249 of the 258 arguments shown" |
| Percent | "92% accurate"; "4.1%"; "3%"; "24%"; "22%"; "0.3%" |
| Per hour | "about once an hour"; "0.18 an hour"; chart values "0.26" under "Per hour of audio" |
| A word standing for a number | "often", "minor", "most of them" (each with the count in its hover box) |
| Counts and sizes | "627 hours", "258 arguments", "310 hours", "525 error spots", "39,351 cases", "817 of the project's 823 commits" |
| Times as many | "12.2×"; "2.6 to 3.0 times as many errors" |
| Ranges | "34 over Qwen3 (+10 to +59)"; "24 points (20 to 27)" |
| Fractions shown as sums | "3 ÷ 5 = 60%" |
| Times and lengths | "3:41 into the recording"; "16 seconds" |

The rule the builder follows (site decisions, 14 Nov): the number goes in the sentence when it is
the point and short; otherwise a word carries the sentence and the number sits in the hover box.

### The dotted-underline box

Source: `site.js:127-176`, `site.css:256-267`.

- **What it looks like.** The statistic is a real `<button>` set in the sentence, with a blue
  dotted underline and a help cursor. Its box is white with a hairline border and a shadow, 352 px
  wide at most (the screen width less 32 px on a phone), in 13.6 px type.
- **What the box says.** The count, what it is out of, how it was judged and where it was counted,
  for example: "91 of 942 (10%): places where a language-model engine (Whisper, Qwen3, Nemotron,
  Canary or Granite) tidied what Parakeet and the record both kept, which change the meaning; a
  sample drawn across the four data sets, not weighted to their sizes; as judged by Claude Sonnet
  from the text, not by ear. Counted from findings/smoothing/judge-sample-v2.csv and
  answers-claude-sonnet-5-5-smoothing-v2.csv." Many end with a link, "The rows counted.", to a CSV
  file.
- **Where it opens.** Above the line, so it does not cover the text below; it drops below only
  when there is no room above. On a phone the box for "1 in 10" in the lede is 199 px tall and
  covers the second line of the headline and the first lines of the lede while open.
- **Mouse.** Opens on hover; closes 150 ms after the pointer leaves the word and the box. A click
  pins it open; a click elsewhere closes it.
- **Keyboard.** The word is a Tab stop with a 2 px blue focus outline. Focus opens the box;
  Escape closes it; moving focus away closes it unless focus has gone to the link inside the box
  (read from the source, not tested by hand).
- **Touch.** A tap pins it open; a tap elsewhere closes it (checked at 390 px). One box at a time.
- **For screen readers.** The button has `aria-describedby` pointing at the box and
  `aria-expanded`. The box has `role="tooltip"` and may contain a link.
- **The same box is used for “ground truth”** on every card's reference line (italic, dotted
  underline; the box reads "…according to a fallible human.").
- **Wording about it on the page.** Data-set pages' footers say "Hover over a number in a sentence
  for its count." The front page does not explain the underline.

### How many

| Page | Dotted-underline items in the page | Visible with folds shut | Of those, statistics | Of those, “ground truth” notes |
|---|---|---|---|---|
| Front page | 10 | 5 | 4: "1 in 10", "627 hours", "minor", "once an hour" | 1 (the hero) |
| Supreme Court | 28 (34 once every card is shown) | 17 | 5: "often", "7 in 10", "8 in 10", "525", "3%" | 12 (one per visible card) |
| Findings | 3 | 3 | 3: "1 in 10", "3%", "24%" | 0 |
| Models | 0 | 0 | | |

Inside folds: front page "often", "1 of 237", "525" and two “ground truth”; Supreme Court "often",
"6 in 10", "0.18 an hour", "0.11 an hour", "4 in 10", "16%", "78 of 110", "most of them", "24 of
38", "15 of 18", "525".

Most numbers on the pages are plain text with no box: on the front page "92%", "23 of the 25
words", the four data sets' sizes, the clip lengths; on the Supreme Court page the big-picture
headline ("4.1%", "5.5%"), the three big numbers, every chart value and every table cell.

---

## 7. Folded content

All folds are `<details>` with a `<summary>`, blue text and the browser's own triangle. All start
shut except the filter bar on wide screens.

| Page | Folds in the page | Open at first | Of which inside cards | Outside cards |
|---|---|---|---|---|
| Front page | 12 | 0 | 6 (hero 2; two folded cards 2 each) | 6, counting the two folded cards themselves: 8 summaries are visible with everything shut |
| Supreme Court | 41 (53 once every card is shown) | 0 | 24 | 17 |
| Findings | 0 | | | |
| Models | 28 | 0 | | 28 |

For comparison: a finding page has 7 to 10; `data.html` 12; CORAAL 44; EdAcc 34; Earnings-22 15.

### What kinds of thing are folded

**Front page (12).**
- Examples: 2 whole cards ("Negation errors on EdAcc …", "Negation errors on CORAAL …"); 3
  comparison transcripts ("For comparison: Whisper").
- What an example means and where it came from: 3 "About this error".
- Method: 1 "How these were picked" (207 words; also holds the tick box "Show normalized text on
  every card").
- Elaboration and caveats: "More" under the diagram (159 words: what the four kinds of speech
  are; "When an algorithm changes the meaning, often the sentence still reads smoothly."; "People
  tidy too, … But their tidying changed the meaning in 1 of 237 places we checked."); "More" under
  the AI section (128 words, including "The judges' labels are preliminary: no person has checked
  them case by case, though I have listened to many of the cards on this site.").
- Credits: 1 "Data credits" (105 words).

**Supreme Court (17 outside cards).**
- Definitions and how counted: 5 "What this is, and how it was counted", one per kind (21 to 334
  words); 1 "How it is scored" (the definition of a word error).
- A key: 1 "How to read a card" (89 words).
- Method: 1 "How the cards were picked" (384 words).
- A caveat: 1 "Why" (why no deletion cards).
- Elaboration and sources: 5 "More"; 1 "Sources, licence and how to cite" (178 words).
- Status: 1 "Show the progress, part by part".
- Credits: 1 "Full credit, as the licence asks".
- Inside each card: the comparison engine's transcript, and "About this error".

**Models (28).** Three per engine for eight engines ("In the makers' words", "Specifications",
"Hallucination and limits, per <maker>"), plus "Where these facts come from", "More about the
three designs" and two "More". About 4,700 words are inside folds and 826 outside.

### What can be read only by opening a fold

Stated as facts, without judging which are essential:
- On every card: the sentence saying what the error does to the meaning; the case name and time;
  how the case was found and the AI judge's verdict; the other engine's transcript; the
  "Show normalized text" box; the link to the card's own page.
- On data-set pages: the key to the red ring, the small circle and the pale tint ("How to read a
  card"), which is also placed after all the cards.
- On finding pages: the definition of "within chance"; the table of counts and ranges behind each
  chart; the sources and fact-check verdicts.
- On the front page: that the AI judge's labels are preliminary and unchecked case by case; how
  the headline examples were chosen; what the four data sets are, in a sentence (the data-set
  list further down also says it); the licences.
- On the Supreme Court page: what each kind of error is in full, with its counts (the one-line
  sentence above the cards is visible); why deletion cards are absent beyond one line; who wrote
  the reference in detail; the definition of a word error.
- On the models page: every engine's specifications, the makers' own descriptions and their stated
  limits.

Visible without opening anything: every card's title, both transcripts and marks, "Checked by
ear." or "Not yet checked by ear."; each section's one-sentence headline; every chart.

---

## 8. Words

### Visible words with folds shut

| Page | Desktop | Phone | In the page in all | 14 Nov audit's count |
|---|---|---|---|---|
| Front page | 888 | 879 | 2,789 | 1,942 |
| Supreme Court | 3,144 | 3,105 | 8,630 | 5,394 |
| Findings | 427 | 418 | 612 | 3,693 |

The counts include the menu (21 to 29 words on desktop, 12 to 20 on a phone) and a few words
written for screen readers. The site decisions log gives its own counts after the 20 Nov rework:
front 1,043, findings 939.

By section, front page: grey line and menu 39; headline and lede 58; hero 157; the scored sentence
143; three ways in 54; "How it works" 124; "More negation errors" 82; "The four data sets" 142; AI
52; footer 44.

By section, Supreme Court: heading and lede 44; pill row 13; Negation errors 750; Semantic errors
811; Insertions and hallucinations 602; Deletions 52; Non-verbatim transcription 80; The big
picture 151; How the cards were found 145; Listen to every recording 32; Who wrote the “true”
transcript 77; The scores in detail 133; What makes a word go wrong 157; How much is done 27;
footer 75.

Other pages, visible words on desktop: compare 451; a finding page 141 to 1,728; models 826;
basics 1,237; data 648; explore 217; how 205; about 162; ai 378; smoothing 2,396; normalizer
2,966; EdAcc 2,411; CORAAL 3,537; Earnings-22 964; a card page about 320.

### Technical terms used without a definition beside them

"Where defined" names the nearest place found on the site. "Not found" means no definition was
found on the pages read.

**Front page, folds shut.**

| Term, as it appears | Where on the page | Where defined, if anywhere |
|---|---|---|
| "speech recognition" | the grey line | Not defined. `basics.html`, "A transcript is somebody's version", explains "speech engines". |
| "court reporter", "stenographer", "a common steno dictionary", "one key apart" | lede | Not found. |
| "algorithm" (for a speech engine) | lede, diagram | The diagram box: "An algorithm: speech engines: Whisper, Qwen3, Parakeet and Nemotron, plus two more on EdAcc". |
| "tidy", "tidy-ups" | lede | `basics.html`, "Word for word, or tidied up". |
| "Negation errors" | hero label; a section heading | Same page, lower: "a place where an engine and the human transcript say opposite things". `basics.html#names`. |
| "Reference transcript", "“ground truth”" | hero | Hover note "…according to a fallible human."; `basics.html`: "The person's transcript is called the reference." |
| "the engine", "engines" | hero, sections | `basics.html`; `models.html`. |
| "Qwen3", "Whisper", "Canary", "Parakeet", "Nemotron" | hero, diagram, folds' titles | `models.html`. |
| "the score", "as the score sees it", "92% accurate" | scored-sentence section | `basics.html`, "How a transcript gets its score"; `compare.html`, "How the word error rate is counted". The words "word error rate" do not appear on the front page. |
| "the record" | diagram ("The record: the human transcript") | Defined in the same box. |
| "EdAcc", "CORAAL", "Earnings-22" | diagram, fold titles, before the data-set list | The data-set list on the same page (lower) gives each a two-word description. |
| "African American Language" | data-set list | Not defined on this page; the CORAAL page. |
| "AI judge" | AI section | The fold under it; `ai.html`. |
| "no audio licence" | data-set list | "Data credits" fold; `data.html`. |

Inside the front page's folds: "Sonnet: opposite, severity 4 of 4", "the rule for a lost or added
“not”", "dev split", "normalized text", "the error rate", "fillers", "machine-learning model",
"four fitted models, averaged", "breakdowns", "restarts", "commits", "CC BY-SA 4.0".

**Supreme Court page, folds shut.**

| Term, as it appears | Where on the page | Where defined, if anywhere |
|---|---|---|
| "engines", "the official record" | heading, lede | `basics.html`. |
| "Negation errors", "Semantic errors", "Deletions", "Non-verbatim transcription" | section headings | The one sentence under each heading; `basics.html#names`. |
| "Insertions and hallucinations" | section heading | The sentence under it explains insertion ("Words appear in a pause…"). "Hallucination" is defined only in `basics.html#names`. |
| "the voice detector" | Insertions sentence | Not found. |
| "Reference transcript (“ground truth”)" | every card | As above. |
| "Reversals", "Claude Sonnet" | first chart's title | "Claude Sonnet" is first explained about 6,700 px lower, in the diagram step "LLM as a judge: Claude Sonnet reads each case and says what it does to the meaning"; `ai.html`. |
| "restarts" | Non-verbatim sentence | Only in the hover box of "8 in 10": "restarts in the reference (a word or short phrase written twice in a row…)". |
| "normalized text" | tick box | The hint beside it: "the text as the error rate scores it: lower case, with no punctuation, speaker labels or fillers". `basics.html#names`, "Normalization". |
| "Word error rate (WER)" | The big picture | Beside it: "Errors per 100 words of the human transcript. Lower is better." |
| "Behind the best" | chart switch | The line under the chart, once chosen. |
| "term" (a court term) | charts, tables | Not defined. |
| "Deterministic evaluation", "LLM as a judge" | card diagram | A short gloss under each. "LLM" is not spelled out on this page. |
| "Data-integrity checks", "the pipeline", "machine-learning models", "found algorithmically" | card diagram's caption | Partly in the fold "How the cards were picked". |
| "the Python rules", "upper bounds" | The scores in detail | Not defined beside them. |
| "Negations lost or added", "Number substitutions", "Insertions in silence", "Runs of deletions", "Non-verbatim edits" | table headings | The fold "More" over the table; `compare.html`, fold "What each kind counts". |
| "the odds", "McFadden's pseudo R²", "what the recording leaves unexplained" | What makes a word go wrong | Not found. |
| "A reporter's dash", "A filler", "the four default engines" | bar labels; How much is done | Not found. |

---

## 9. Accessibility and phone basics, from the source

### Heading order

- Every page has exactly one `h1`.
- Front page: `h1`, then `h2` for the hero's title and each section; card titles inside folds are
  `h3`.
- Supreme Court page: `h1`; `h2` "Highlights"; `h3` for each kind section; the cards' titles are
  also `h3` (the same level as the section they sit in); each chart row's title ("All of Supreme
  Court", "2010", …) is an `h3` too.
- Finding pages: `h1`, then the opening cards' `h3` titles before any `h2` (a level is skipped).
  One empty, hidden `h2` is in the page (`finding.html`, the `#bars` section).
- Card pages: `h1`, then the card's `h3`, then `h2` "How to read it".
- `data.html` has one empty, hidden `h3`.
- `basics.html` has `id="names"` on both an `h2` and the list after it (`basics.html:48-49`), and
  the page's script fills the first, so the seven definitions are drawn inside the heading
  element.

### Names for charts, pictures and players

- Dot and bar charts: every dot and bar is focusable with a spoken name ("Nemotron, Supreme Court:
  5.1%"); rows are lists. The chart as a whole has no name or text summary beyond its visible
  heading. The legend is labelled "Key".
- Scatter plot: `role="img"`, named "258 arguments: Whisper's error rate across, Qwen3's up"; each
  dot is a button named with the case and term.
- The word error rate example: `role="img"` with a full description in words.
- Diagrams are real text in boxes; arrows and icons are hidden from screen readers; figures are
  named by their captions.
- Waveform: `role="img"` with a name (section 3). It cannot be operated from the keyboard.
- Players: a named group of toggle buttons, a live "Playing…" message, a text error message.
- Progress meters: `role="img"`, named in the form "<engine>: <done> of <total>".
- There are no `<img>` elements on the pages measured, so there is no alt text to check.

### Focus styles

- One rule for buttons, links, summaries, selects, text areas, inputs and anything with a
  `tabindex`: a 2 px outline in the accent blue, 2 px away (`tokens.css:79-80`). Measured on a
  focused link: "solid 2px rgb(45, 75, 214)".
- The `h1`, which the skip link jumps to, has its focus outline removed (`site.css:16`).
- Tab order on the Supreme Court page: skip link, site name, 4 groups, 7 row-2 links (13 stops),
  then the page's own links.
- After "Show N more" is pressed the button is removed and focus is left where it was.

### Marking by colour alone

- Carried by more than colour: the card's main error (a ring, and hidden text), left-out words (a
  circle, and a label), the current page in the menu (bold, an underline bar, `aria-current`),
  pressed buttons (a filled background, bold, `aria-pressed`), a switched-off filter chip (a
  dashed outline), links in running text (underlined), the leading engine on a chart (a ring, or
  bold).
- Carried by colour alone: the yellow words in question in the reference band; the pale tint on
  other differing words; the word being spoken; the kind of error a card is about (its edge and
  label colour, though the label also says the kind in words); which engine a dot is, on a phone,
  for dots that are not an end of their row; the data-set and engine name tints (the engine tint
  also has a dot).

### Contrast, computed from the hex values

WCAG's formula. Text needs 4.5:1 (3:1 for large text); parts of controls and graphics need 3:1.

| Pair | Light mode | Dark mode |
|---|---|---|
| Main text on the page (`--ink` on `--bg`) | `#14213d` on `#f6f7fb` = **14.9** | `#e7ebf3` on `#0d1626` = **15.2** |
| Main text on a card | `#14213d` on `#ffffff` = **16.0** | `#e7ebf3` on `#152036` = **13.6** |
| Grey text on the page (`--muted`) | `#55607a` on `#f6f7fb` = 5.9 | `#a2acc0` on `#0d1626` = 7.9 |
| Grey text on a card | 6.3 | 7.1 |
| Links and blue button text on the page (`--accent`) | 6.4 | 8.7 |
| White on a filled blue button | 6.8 | (dark text on light blue) 8.7 |
| **Main text on the data-set tint** | `#14213d` on `#dce7f2` = **12.8** | `#e7ebf3` on `#213350` = **10.6** |
| **Main text on the engine tint** | `#14213d` on `#f2e9db` = **13.3** | `#e7ebf3` on `#3a3020` = **10.8** |
| Grey text on the data-set tint | 5.0 | 5.6 |
| Grey text on the engine tint | 5.2 | 5.7 |
| A link's blue on the data-set / engine tint | 5.4 / 5.7 | 6.1 / 6.2 |
| The tints themselves against the page (data set / engine) | 1.17 / 1.12 | 1.43 / 1.40 |
| The engine's dot inside its tint (Whisper is the lowest) | 3.6 (others 4.2 to 4.9) | 5.2 to 7.1 |
| Text on the yellow highlight | `#2b2000` on `#ffe066` = 12.3 | 13.0 |
| The yellow highlight against a card | 1.30 | 11.4 |
| Text on the pale tint | 14.4 | 10.7 |
| The pale tint against a card | 1.11 | 1.27 |
| The red ring against the yellow it surrounds | 4.7 | **1.5** (`#ff8f9a` on `#ffd447`) |
| The red ring against the card | 6.2 | 7.5 |
| White text on the spoken-word blue | 6.8 | 3.8 (`#ffffff` on `#5b78ff`) |
| Card label colours on a card (red, teal, green, pink, purple) | 5.6, 5.3, 5.0, 5.7, 6.7 | 6.4 to 10.8 |
| An engine's name in its colour on a card (Whisper is the lowest) | 4.35 (others 5.1 to 5.9) | 6.5 to 8.9 |
| Button and field outlines (`--control`) on a card | 3.6 | 4.5 |
| Hairlines (`--rule`) on the page | 1.2 | 1.4 |
| Unplayed waveform bars (55% `--faint` on a card) | 1.75 | 2.0 |
| Chart dots: outline / half-strength fill, on the page | 4.1 to 5.6 / 1.9 to 2.1 | 7.3 to 9.9 / 2.7 to 3.4 |
| The faint normalization shade on a card | 1.22 | 1.20 |
| `--faint` grey (legend lines, small notes) on the page | 2.9 | 4.1 |

These are computed from the tokens, not sampled from pixels. The project's own check
(`tools/check_public.py`) tests text contrast in both modes before each deploy.

### Touch-target sizes (measured at 390 px)

| Control | Size |
|---|---|
| "Menu" button | 79 x 44 px |
| Row-2 menu links | 48 px tall |
| Open-menu links | 46 px tall |
| The hero's round play button | 60 x 60 px |
| A card's length buttons | 40 px tall (36 px in the hero) |
| "See this in context of the full audio", "Share this card" | 40 px tall |
| "Highlights" / "Results" buttons | 44 px tall |
| "Show 4 more" | 46 px tall |
| "For comparison: …" fold | 40 px tall |
| "About this error" and other fold summaries | about 24 to 32 px tall; "More" is 51 x 23 px |
| Filter chips and "Dots"/"Bars" switches | 34 px tall |
| A statistic in a sentence | 20 to 27 px tall, as wide as its words |
| A link in running text | about 20 px tall |
| A chart dot | 15 x 15 px drawn; an invisible margin makes about 27 x 27 px tappable (`tokens.css:210`) |
| A table's sort heading | about 21 px tall |
| The "Show normalized text" box | 18 x 18 px; its label is also tappable |
| Back to top | 44 x 44 px |

Controls smaller than 24 px on either side, as drawn, on a phone: front page 13 of 56; Supreme
Court 63 of 232 (40 are chart dots, 13 statistics); compare 45 of 62 (36 are chart dots);
findings 5 of 21; models 5 of 47; a card page 4 of 18. Smaller than 44 px: front page 39 of 56;
Supreme Court 191 of 232. No page scrolls sideways at 390 px (page width equals screen width on
every page measured).

### Type sizes

- Body 17 px, line height 1.6 (`site.css:11`). Headline up to 59 px on desktop, 35 px on a phone.
  Transcripts 18 px serif (17 px on a phone). Card "about" text and hints 15 px; card footer and
  reference heading 14 px; statistic boxes 13.6 px; chart hover boxes 12 px; table text 14 px.
- Share of visible text under 14 px: front page 0% (desktop) and 6% (phone: the diagram's boxes
  are 13.5 px there); Supreme Court 2%; compare 3%; models 7%; smoothing 9%; normalizer 18%;
  findings 0%.
- Line length: `.column` text is capped at 42 rem and section headline sentences at 46 rem
  (`site.css:5, 13, 73`). Line lengths in characters were not measured reliably for this record.

### Reduced motion

- A global rule switches off every transition and animation when the reader asks for reduced
  motion (`tokens.css:81`); chart dots have their own rule too (`tokens.css:232`).
- "Back to top" scrolls instantly instead of smoothly in that case (`site.js:48`).
- The word-by-word highlight and the filling waveform are driven by script, not by CSS, so they
  still move while a clip plays. Nothing moves unless the reader starts a clip.

### Captions and transcripts for audio

- Every clip sits beside its transcripts: the reference, the card's engine, and one more engine in
  a fold. The words light up in time with the audio, which works as a caption for the clip.
- There are no `<track>` captions, since the audio element has no controls and is hidden.
- The text shown is limited to the stretch being played.
- Earnings-22 has transcripts and no audio.

### Dark mode and other modes

- Dark colours apply when the system asks for them; a `data-theme` attribute can force either, but
  no control on the page sets it.
- Forced-colours mode gets borders on tinted names, diagram boxes and chart dots
  (`site.css:277, 320`; `tokens.css:233`).

---

## 10. The 14 November audit: what it recommended, what the log shows as done, what looks open

"Log" is `site-decisions.md`. "Build" is what the pages do today. Where the build has changed
with no entry in the log, that is said.

### Its six ranked findings

| Audit finding | Log | Build today | Status |
|---|---|---|---|
| **1. The payoff comes last.** Front page: first Play 2.1 laptop screens down. | 14 Nov, "A new look: … audio-first opening"; 19 Nov headline and diagram. | Play button 563 px down on desktop, 666 px on a phone: first screen. | Done |
| 1. Data-set pages: first card 2,700 px down on a phone. | 20 Nov ("Who wrote the 'true' transcript" moved after the cards); 25 Nov ("cards … lead"). | First card 528 px (desktop), 856 px (phone). | Done |
| 1. Smoothing page: 35 cards start 9.5 phone screens down, no contents list. | 20 Nov (words cut 6,464 to 1,820); 24 Nov (examples play). | First card 2,466 px down on a phone (2.9 screens); 6 of 35 cards shown at first; a "Jump to a group" list. | Mostly done |
| 1. Whole-recording player: transcript 6 screens down. | No entry found. | Not examined (not in `site/`). | Unknown |
| 1. Search the data: the words are columns 9 and 10 of a wide table. | 20 Nov (a "what one row means" picture). | The picture is there; the table itself was not seen. | Unknown |
| **2. A newcomer can't read the card.** Every difference the same yellow. | 14 Nov ("B's proof marks"; then "A red circle"). | Main error ringed in red on full yellow; other differences a pale tint. | Done |
| 2. The explanation comes after all the cards; key switched off on cards. | 20 Nov ("a card key"). | "How to read a card" exists but is a shut fold after all five kind sections; still off on the cards themselves (`cards.js:104`). Open on single-card pages. | Partly |
| 2. A deletion has no marker. | 14 Nov ("a small red circle marks the gap"). | Small red circle, labelled for screen readers. | Done |
| 2. Normalized text ticked by default; its shading explained only on hover. | 14 Nov ("Cards open as written"). | Unticked by default. The shading's explanation is still a `title` hover text; a short visible hint sits beside the page-wide box only. | Mostly done |
| 2. Play buttons don't look like play buttons; drawn pressed before playing. | No entry of its own (part of the 14 Nov look). | A triangle on each; pressed only while playing; a square while playing. | Done in the build |
| 2. Footers hard going ("Found by the rule … · Sonnet: opposite, severity 4 of 4"; "not by ear" twice). | 25 Nov ("the rest folds"). | Same wording, now inside "About this error". An unchecked card still reads "… not by ear · …" there and "Not yet checked by ear." below. | Partly |
| 2. Error-type colours not on the cards; three near-copies of engine colours. | 13 Oct decision restated; no later entry. | Card edge and label take the kind's colour, but negation and semantic share one red. The three near-copies are still in `tokens.css:31, 40-43`. | Partly |
| **3. Getting around.** A flat list of 13 links plus 4; 223 px of a phone screen. | 25 Nov (four groups, `menu.js`). | 4 groups plus a row; 150 px on a phone. | Done |
| 3. Data-set names mean nothing to a newcomer. | 14 Nov ("the corpus name large, what it is beneath … in the menu and the data-set lists"). | Done in the front page's data-set list. The menu shows the bare names. | Partly |
| 3. Recordings pages list the menu in another order. | 25 Nov ("the same on the whole-recording pages"). | Not examined. | Done per the log |
| 3. No skip link; no `<main>` or `<header>`. | No entry. | Skip link present. Still no `<main>`; `<header>` on data-set pages only. | Half done in the build |
| 3. The "↑ Top" button covers text on phones. | No entry. | Now a 44 px circle with extra space left at the foot of the page; still floats over the corner while scrolling. | Changed in the build |
| **4. Small, wide, insider text.** About 30% under 14 px. | 14 Nov look. | 0 to 7% on the main pages (normalizer 18%). | Done |
| 4. Paragraphs up to 173 characters wide. | No entry. | Width caps of 42 and 46 rem; not re-measured. | Unknown |
| 4. Section intros lead with method. | 13 Nov, 20 Nov ("One line per idea"). | Each section opens with one sentence; method is folded. | Done |
| 4. File paths, field names, recording IDs, pipeline status shown to visitors. | 14 Nov (status and roadmap to an About page). | Roadmap and queue are on `about.html`. Still visible: "Built … by tools/build_site.py from the files in findings/." on every page; "How much is done" on data-set pages; column names in the data page's picture. In folds and hover boxes: file paths, "dev split", recording IDs. | Partly |
| **5. Comparisons without pictures.** No charts on findings, smoothing, models; "within chance" defined once, in jargon. | 13 Nov, 20 Nov ("one chart per finding"), 24 Nov (filters, dot plots), 25 Nov. | A chart on every finding page (one of them is the four-part strip) and on smoothing; two diagrams on models. "Within chance" defined in plain words in a fold on each finding page. | Done |
| 5. Wide tables cut off on phones; not scrollable by keyboard. | No entry. | An overflowing table becomes a focusable region named "… (scrolls sideways)" (`table.js:78`). | Done in the build |
| 5. Models page never says how Whisper differs from Parakeet; jargon unexplained. | 20 Nov ("the models page's three designs"). | "Three ways to turn speech into text" explains transducer, encoder-decoder and audio encoder plus language model in a sentence each. | Done |
| **6. Accessibility.** No focus outline on fields and boxes. | No entry. | `input` is in the focus rule (`tokens.css:79`). | Done in the build |
| 6. Colour alone marks which words differ. | 14 Nov (red circle). | The main error has a ring and hidden text. The reference's highlighted words and the other differing words are still colour only. | Partly |
| 6. Too-faint non-text parts (highlight edge 1.30, spoken-word blue 2.19, borders 1.3, "nothing here" 1.85). | No entry. | Spoken-word blue is now 6.8; control borders 3.6; the "nothing here" label uses the grey text colour (6.3). The yellow highlight against a white card is still 1.30. | Mostly done in the build |
| 6. "Show N more" drops focus. | No entry. | Still removes the button without moving focus (`site.js:116`). | Open |
| 6. Statistic box has `role="tooltip"` but holds a link. | No entry. | Unchanged (`site.js:153-154`). | Open |
| 6. Recording pages: title and focus on opening; J and K keys. Rating page: arrow keys and the "Best" star. | No entry. | Not examined. | Unknown |

### Its plain bugs

| Bug | Today |
|---|---|
| Front-page footer's "Full credits and licences" pointed to `data.html`. | Now `licences.html` (`front.html:257`). Fixed. |
| Findings page's `.links` rule shrank the menu. | The findings page was rewritten; the rule is gone. Fixed. |
| `.panel { max-width: 40rem }` capped the data page's tables. | Log, 13 Nov: "Full-width tables". Not re-checked. |
| Supreme Court per-hour table cut off its last column. | All six columns show at 1280 px; on a phone the table scrolls in its region. |
| Rating page: signed-out visitors lose their answers. | Not examined. |
| Earnings-22 never said there is no audio; wording about Rev. | Lede now ends "There is no audio on this page: Rev, who made Earnings-22, states no licence for its audio." Fixed. |
| Empty sections showed pipeline status. | Now "No examples picked for this page yet.", "Nothing of this kind clear enough to show here yet.", "No deletion cards: …". Reworded; still a status line. |
| Two near-identical cards side by side. | Log, 20 Nov: no two cards on a page share a title. The Supreme Court page still shows two "can't" / "can" cards, by different engines. |

### The four decisions it raised

1. Normalized text by default: reversed on 14 Nov (cards open as written).
2. Plain names for the data sets: decided 14 Nov as the corpus name with a description under it.
3. Pipeline status off the public pages: decided 14 Nov (About page).
4. Reworded claims go back through the claims check: done on 14, 19, 20 and 22 Nov (claims files
   in `findings/audit/`).

### What the audit said should survive

- The front-page headline "The transcript reads smoothly, and says something else." was replaced
  on 19 Nov by "People slip. Machines smooth." (the owner's choice of three).
- The card's anatomy, words lighting up in time, and the statistic boxes are all still there.

---

## 11. The owner's decisions a later recommendation must respect

From `site-decisions.md`. Dates are 2026.

**What the site is and shows**
- 8 Nov: the site is the main deliverable, "more for the general public than for academics".
- 16 Nov: the site's name is "Writing down speech is harder than it sounds" (the old name was "too
  opinionated and self-serving").
- 19 Nov: the front-page headline is "People slip. Machines smooth."; say "an algorithm doesn't
  make typos", not "a machine never slips". (25 Nov: a change to "People slip. Machines predict."
  is still open with the owner.)
- 20 Oct: interesting errors first (meaning changes, invented words, edits, skips); names,
  speaker labels, capitals, punctuation and fillers stay out of the showcase.
- 29 Oct: never show the project's own bugs as results.
- 11 Nov: cross-talk is not featured.
- 12 Nov: blame the engine only when the engine is to blame; every headline card is fact-checked.
- 14 Nov: no deletion cards, "even if the investigation gets nothing".
- 16 Nov: cards that show the pipeline's faults come down.
- 18 Nov: cards should carry weight, not only a clean reversal.
- 20 Nov: no card where most engines agree against the record ("an academic integrity question").
- 20 Nov: no two cards on a page share a title.
- 25 Nov: errors are a matter of kind, not only of number; findings are statements, not questions.
- 25 Nov: no label for ambiguous moments, for now.

**Words**
- 12 Nov and 20 Nov: terms of art, not softened labels ("Use the field's terms; don't dumb them
  down"): omissions, hallucinations, insertions; "Transcripts compared", "Deterministic
  evaluation", "LLM as a judge", "Interesting errors found algorithmically*".
- 13 Oct: no coined labels; a clip is named by its length in seconds.
- 13 Oct and 8 Nov: say what the AI did, and mention AI liberally.
- 8 Nov: the data sets are "real-world data"; avoid cases of two reporters disagreeing.
- 13 Nov: name the reference and who made it.
- 20 Nov: "ground truth" in quotes, italic, with the note "…according to a fallible human."
- 20 Nov: correctness is suggested, not certain ("The likely errors…"; the human transcript is "the
  better bet there, not a certainty").
- 20 Nov: card titles say who wrote what, the human first; no "substituted", "deleted", "inserted"
  or "standardized" in titles.
- 20 Nov: no wording that depends on where things sit on the page ("More negation errors", not
  "More like the one above"). (One place found that does: `finding-opposite.html`, "The sentence
  above is one example, chosen because it's clear.")
- 20 Nov: say who is speaking when quoting a maker's stated limits.
- 25 Nov: "African American Language", not "African American English".
- 30 Nov: "one steno key off" is not stated as a fact; the wording is "a slip a stenographer could
  plausibly make: in a common steno dictionary the two are one key apart."
- 14 Nov: claims are neither overstated nor understated, and carry their numbers; numbers come from
  `tools/site_stats.py`, never typed in; the hover box opens above the line (13 Oct).
- 13 Nov: results that are within chance say so.

**Layout and reading**
- 13 Nov and 20 Nov: less reading; one headline line per idea, the rest under a caret; diagrams
  for processes.
- 25 Nov: cards lead with as little write-up as possible, then graphs, then writing; a card is
  title, player, the two transcripts and two buttons, the rest folded.
- 19 Oct: reusable parts that look and behave the same on every page; readable on a phone and in
  dark mode.
- 20 Oct: one template for every data-set page.
- 25 Nov: four menu groups, named as they are: The story, Findings, Listen and explore, How it was
  done; the first page is "Home", not "Start here".
- 21 Nov: the normalization page was to be "not on the banner, only available through findings".
- 14 Nov: data-set names large with what they are beneath; pipeline status on the About page.
- 18 Nov: data sets and engines tinted wherever named (two tints, not one per engine).
- 25 Nov: the five kinds of error are explained in Transcription basics, not on the home page;
  less repetition between the two.
- 25 Nov: "Highlights" leads on data-set pages and the whole recordings are quieter (this replaced
  18 Nov's "featured much more prominently").

**Cards and audio**
- 14 Nov: every card must have audio, be loud enough to hear, and differ mostly in its own error.
- 12 Oct: whole sentences, not arbitrary cuts.
- 13 Oct: the words follow the audio on every clip.
- 29 Oct: two lengths, in seconds, about 15 and about 30, with the real length on the button.
- 16 Oct: no "unlock the audio" step.
- 13 Nov: one engine per card, the other behind a click (the smoothing page keeps two side by
  side).
- 14 Nov: cards open as written, not normalized; the box stays on every card.
- 14 Nov: a red circle, not strike-through and red words; never insert words into the engine's
  text.
- 14 Nov: card clips play at one level.
- 18 Nov: every card has a page of its own and a "Share this card" button; cards stay drawn in
  place, not in frames; addresses last.
- 20 Nov: a card the owner has rated counts as "Checked by ear."
- 25 Nov: every card links to "See this in context of the full audio".
- 1 Dec: a waveform on every card, always shown; "See more examples" on the finding pages, shut to
  begin with.
- 11 Nov: all audio the licences allow; Earnings-22 audio is not played.

**Charts**
- 17 Nov: one filterable chart per section, no tabs over a table; one scale per measure; engines
  in a fixed order and colour, so nothing jumps.
- 17 Nov: the rule's negation counts are called "Negations lost or added".
- 24 Nov: charts filter by engine and data set; sentences and tables never change with the
  filter, and the page says so; dot plots first, bars one press away.
- 25 Nov: dot charts have no "rows within rows", use "translucent and smaller circles", and have
  no axis.
- 24 Nov: a tied headline is said as a tie.
- 14 Nov and 17 Nov: deletion rates are held back where the pipeline may be the cause.

**Other standing rules**
- Nothing is sent to anyone on the owner's behalf (project instructions).
- 26 Nov: a page of hypothesis tests is possible "only if the results are interesting"; not built.
