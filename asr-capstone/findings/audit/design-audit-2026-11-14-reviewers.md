# Design audit, 14 November 2026: the four reviewers' full reports

Each section is one Claude sub-agent's final report, copied unedited from its run. The merged, ranked
version is `design-audit-2026-11-14.md`. Evidence files the reports name (screenshots, probe scripts)
were in the session scratchpad and are not kept. One correction applies throughout: Earnings-22's audio
has *no stated licence*; it is not that Rev refused one.

## Front page, compare, AI, licences, shared header and footer

### Design and UX audit: front group (index, compare, ai, licences, shared header and footer)

Reviewer: "front". Sources: screenshots in `design_audit\shots\` (`index--*`, `compare--*`,
`ai--*`, `licences--*`), `measure.json`, built pages in `asr-capstone\public\`, sources in
`tools\site_page\site.js`, `tools\site_page\front.html`, `web\widget\tokens.css`, and my own
live checks (script and images in `design_audit\front\`: `probe.py`, `probe2.py`,
`probe.json`, `focus-*.png`, `hover-lede.png`, `playing.png`, `index-lower-1.png`,
`dark-cards.png`, `zoom200-*.png`).

Severity: **Critical** = blocks or loses a newcomer; **Moderate**; **Minor**. Each finding
is tagged **[any style]** (right whatever the visual style) or **[style]** (palette, type,
layout taste).

---

### Design Critique: Front page (index.html)

#### Overall Impression
The headline is excellent: "The transcript reads smoothly, and says something else." is a
real finding, said in plain words, in big type. Then the page makes the newcomer wait.
The first Play button is **1,811 px down on a desktop (2.1 screens)** and **2,729 px down on
a phone (3.2 screens, after 412 words)** (`probe2.py`). Between the headline and the first clip
come a link directory (four data-set boxes with 12 links) and two navigation buttons. The
biggest opportunity: put one playable card straight under the headline.

#### Usability
| Finding | Severity | Recommendation |
|---|---|---|
| **No audio on the first screen at either width.** The Hear buttons first appear at the top of `index--desktop-light-3.png` and at the bottom of `index--phone-light-4.png`. The brief's goal is "listen to 10 or 20 clips"; the page's first job is the first click. [any style] | Critical | Move one card (the Schwarzenegger v Plata card: one clear "would not" → "would increase", 16 s) directly under the lede, as the hero. Under it, one line: "Press 16 seconds to hear it. The words light up as it plays." Then the other three cards, then the data-set directory. |
| **A link directory comes before the content.** "The four data sets" (`index--desktop-light-1/2.png`) is 4 boxes × 3 links, with a lede that reads "Each has a page of results, and a page of whole recordings with the errors the searches list marked (with audio, except Earnings-22)." A newcomer has no reason yet to pick a data set. [any style] | Moderate | Move the section below the cards and retitle it "Explore by kind of speech". Give each box one main link (the results page) and fold the other two into small secondary links. |
| **The second card buries its negation error.** In "Granite deleted 'DON'T'" (`index--desktop-light-3.png`, right) about 35 words of the engine line are yellow, because the engine's text starts in a different place from the reference. The one error the headline names ("do not" → "think") is lost in a wall of highlighter. [any style] | Moderate | For front-page cards, prefer passages where one or two words are highlighted. If this card stays, trim the passage so the two texts start together. The first card is the model to follow. |
| **The Earnings-22 card has no audio and doesn't say so.** Its buttons read "Show: Shorter passage / Longer passage" instead of "Hear: 16 seconds" (`index--desktop-light-4.png`, right). A newcomer pressing it expects sound. [any style] | Moderate | Add a visible note in the button row: "No audio: Earnings-22's licence does not cover it." On the front page, put audio cards first. |
| **The Hear buttons don't look like play buttons.** The "16 seconds" button is drawn pressed (blue outline, `aria-pressed="true"`) before anything has played, so it looks already on. The playing state is a 13 px grey "playing… press again to stop" (`front\playing.png`). [any style] | Moderate | Add a ▶ icon: "▶ 16 s" and "▶ 30 s", becoming "■ Stop" while playing. Show "selected" only while audio plays. The status line should be at least 14 px. The decision to show real lengths in seconds stays. |
| **The page ends in internal project status.** "How much is done: 47 runs done; nothing is waiting in the queue right now. From pipeline/overnight-queue.csv…" and "The tool" roadmap ("Labelling rules into the package", "Results bundle", "Shared widgets") (`front\index-lower-1.png`) mean nothing to the public. [any style] | Moderate | Move both to an "About this project" page (or to `findings.html`). On the front page, keep at most one line: "A student project, still in progress. What's next →". |
| **Process before payoff in section intros.** The negation intro spends its second sentence on "Claude Code picked them from the rule's finds and Claude Sonnet, judging from the text, labelled each a reversal; none is checked by ear yet." "Five kinds of error" opens with a 6-line, 15 px paragraph about method and scoring (`index--desktop-light-4/5.png`). This goes against the "one headline sentence, caveats folded away" decision. [any style] | Moderate | Keep one sentence in larger type. Put the method in a fold: "How these were picked ▸". |
| **The front page carries a full AI-use essay.** "Made with a lot of help from AI" is 8 lines with counts, model names and a parenthesis about "breakdowns (restarts written only once are counted, not judged)" (`index--desktop-light-5.png`). [any style] | Minor | Cut it to two sentences and a link: "AI did much of the work here: the speech engines, the judge that labelled errors, and the assistant that wrote the code. How AI was used →". |
| **The global "Show normalized text on every card" control is unclear.** Its 12–13 px helper text wraps under the checkbox and ends "Hover for more." (`index--desktop-light-2.png`). That means nothing on a phone, and a newcomer doesn't know what "normalized" means. [any style] | Minor | Keep it ticked (12 Nov decision). Label: "Show the text as it was scored". Helper: "Lower case, no punctuation, so small differences like 'Court'/'court' don't count as errors." Remove "Hover for more" and use the site's (i) or stat box. |
| **Card footers are inconsistent.** "Rate this" appears only on the first card, glued to the previous link with no separator: "Open it in the whole recording Rate this" (`index--desktop-light-3.png`). [any style] | Minor | Use the same footer on every card, with a separator: "Open in the whole recording · Rate this clip". |

#### Visual Hierarchy
- **What draws the eye first**: the H1 (54 px Libre Caslon). That is right. The right half of the desktop hero is empty (`index--desktop-light-1.png`, x>780). [style] It would be a good place for the hero card or a single highlighted example line.
- **Reading flow**: headline → lede (21 px grey serif, with three dotted-underline stats in its last two lines) → a directory → buttons → section → cards. The eye hits navigation twice (header, then the data-set boxes) before any content.
- **Emphasis**: the most important thing on each card, the plain-English sentence ("the lawyer said cutting the prison population wouldn't increase crime; Whisper wrote that it would"), is set in body text *below* an italic headline in technical words ("Whisper substituted 'would' for 'wouldn't'"). The plain sentence should lead. [any style]
- The "Five kinds of error" grid is clean and well structured (`index--desktop-light-5.png`). But "Non-verbatim transcription 45.8 an hour" sits beside "0.09 an hour" with no visual scale. A tiny inline bar per row would let a newcomer see the difference. [style]

#### Consistency
| Element | Issue | Recommendation |
|---|---|---|
| Footer | On index the footer has 4 paragraphs: a credits paragraph ending "Full credits and licences are on the **data page**" that links to `data.html`, not `licences.html` (`tools/site_page/front.html:126`). On other pages it has 3; on licences, 2. | Use one shared footer on every page, and point the credits link to `licences.html`. |
| Source lines | Raw file paths in 12 px mono: `findings/failures/<kind>/counts.csv`, `pipeline/overnight-queue.csv`, `app-roadmap.md`. | For the public: "Source data ↗" linking to the CSV, with the path in the link's title or the fold. |
| Card headline vs. kind label | Kind label "Negation errors" (plural) over a single case. | "Negation error" (singular) on a card; plural for section titles. |
| Dark-mode highlighter | `--mark: #8a6a00` with white text reads as olive or brown, not as a highlighter (`front\dark-cards.png`). [style] | Try a brighter amber (`#ffd23f`, already `--mark-strong` in dark) with dark ink, so it is still clearly "yellow highlighter". |

#### Accessibility (summary; full audit below)
- **Color contrast**: text passes (pre-deploy check). The normalization shade `--norm: #ebe7f3` on white is about 1.2:1, so it is nearly invisible (e.g. the "3" and "1st" chips in `index--desktop-light-3.png`). That is intended to be faint, but it carries meaning.
- **Touch targets**: 73 of 111 phone targets are under 24 px (measure.json). The ones that matter are the data-set box links (320×22) and the header's "Whole recordings" links (13 px text, about 21 px tall). The Hear buttons (94×33) and checkboxes are fine.
- **Text readability**: 30% of characters are under 14 px. The card provenance line ("Found by the rule… Sonnet: opposite, severity 4 of 4") is 12–13 px grey.

#### What Works Well
- **The headline.** A real finding in eleven words, in large type. Keep it word for word.
- **The card anatomy**: the reference box labelled "REFERENCE TRANSCRIPT ('GROUND TRUTH')", with who transcribed it, then "WHAT THE ENGINE WROTE". It is a clear, honest comparison, and the plain-language labels are well chosen.
- **Words light up as the audio plays** (`front\playing.png`). This is the site's best moment and should be reached sooner.
- **Hover statistics open above the line, are reachable by keyboard and have a visible focus ring** (`front\focus-20.png`). They are proper `<button>`s with `aria-describedby`.
- No horizontal scroll at 390 px or at 200% zoom (`front\zoom200-index.png`). Dark mode is complete.

#### Priority Recommendations
1. **A playable card in the first screen.** It turns "read about errors" into "hear one in 16 seconds".
2. **Reorder the page**: hero card → three more cards → five kinds → data-set directory → one line about AI. Status and roadmap move off the page.
3. **Make the play control look like play**: ▶ icon, a Stop state, and no "selected" look before playing.

---

### Design Critique: The big picture (compare.html)

#### Overall Impression
It is a clean, calm page with a good lede that defines word error rate in one line. But it is
reachable only from two links on the home page (it is not in the site navigation), it has no
"lower is better" cue, and on a phone both tables are cut off at the right edge with no sign
that they scroll.

#### Usability
| Finding | Severity | Recommendation |
|---|---|---|
| **Not in the navigation.** No header item is underlined as current on this page (`compare--desktop-light-1.png`). It is reached only from the front page's "The big picture…" button and one "Compare the data sets" link. [any style] | Moderate | Add it to the nav. Per the decision log it is "one part of" Findings, so make it a clear sub-link there and underline "Findings" while on it. |
| **No direction on the WER chart.** Nothing says whether a high or a low number is good (`compare--desktop-light-1.png`). [any style] | Moderate | Add under the H2: "Lower is better: 4.3% means about 4 words in every 100 were wrong." |
| **The WER paragraph is written as a formula.** "Substitutions, deletions and insertions over every reference word, in percent, scored on normalized text (the benchmark rule: case, punctuation and fillers ignored)." [any style] | Moderate | See the UX copy table (row 9). |
| **Phone tables are cut off with no scroll cue.** The WER table shows "Earning 22 / 11.0" cut at the edge (`compare--phone-light-2.png`). The kinds table shows 3½ of 8 columns (`compare--phone-light-3.png`). The `.table-wrap` scrolls (`overflow-x:auto`) but has no shadow or hint, and no `tabindex`, so keyboard users can't scroll it. [any style] | Moderate | Add a right-edge fade and a line "Swipe for more columns →". Give `.table-wrap` `tabindex="0"`, `role="region"` and an `aria-label`. On a phone, the kinds table could turn into one card per data set. |
| **The same name is used for two different numbers.** The front page's "Negation errors… EdAcc 1.5 an hour" counts judged reversals. Here "Negation errors, per hour… EdAcc 2.64" counts the rule's raw finds, and the difference is explained only in the intro paragraph. A newcomer who compares the two pages will think one is wrong. (A wording issue, not an accuracy one.) [any style] | Moderate | Label the column "Possible negation errors flagged, per hour". Then "Judged a real reversal" makes sense as the next step. |
| **No clips on the page.** It is all numbers, on a site whose point is listening. [any style] | Minor | Under each table, a line: "Hear an example from each data set →" linking to the front-page cards or the data-set pages. |
| **The chart and the table repeat each other.** The bar chart shows one data set at a time behind a 4-way switch, and the table below shows all four at once with the same numbers (`compare--desktop-light-1/2.png`). [style] | Minor | Keep one: small multiples (four short bar groups) or the table with inline bars. |

#### Visual Hierarchy
- **What draws the eye first**: the H1 "The big picture: four data sets side by side". Correct.
- The bar values sit at x≈840 while the bars end between 570 and 735 (`compare--desktop-light-1.png`). On a phone the value floats far right of a short bar (`compare--phone-light-2.png`). [style] Put the value at the end of each bar.
- The bar colours match the engine dots on the cards (Whisper brown, etc.). Good: keep that mapping site-wide.

#### Consistency
| Element | Issue | Recommendation |
|---|---|---|
| Section openers | No large headline sentence per section (the decision says each section opens with one); both sections open with dense 16 px method text. | Lead with the finding, e.g. "Every engine does best on the Supreme Court and worst on CORAAL or EdAcc." (wording to be fact-checked), with the method folded. |
| Source lines | `findings/judge/answers-claude-sonnet-5-5-full-v1.csv` in 12 px mono. | "Source data ↗". |

#### Accessibility
- **Contrast**: the bars are saturated colours against `#f5f6fa`, so they pass 3:1. Dark mode was checked (`compare--desktop-dark-1.png`).
- **Touch targets**: the switch buttons are about 33 px tall, which is fine. 14 of 40 phone targets are under 24 px, most of them header links.
- **Readability**: 47% of text is under 14 px, the highest in my group, mostly the 13 px table cells. Paragraph lines run up to 173 characters (the source line).

#### What Works Well
- The lede's definition: "The word error rate (WER) says how many words they get wrong; the kinds of error say what the wrong words do." That is a model gloss.
- The tables are tidy, with right-aligned numbers, tabular figures and quiet rules.
- A dash marks engines that didn't run on a data set, with a sentence saying so.

#### Priority Recommendations
1. "Lower is better" plus a plain WER sentence.
2. Phone tables: a visible scroll cue, a focusable region, or cards.
3. Put the page in the navigation and rename the "negation per hour" column so it doesn't clash with the front page.

---

### Design Critique: How AI was used (ai.html)

#### Overall Impression
It is the most readable page in my group: 16 px body, only 14% small text, plain first-person
voice and honest headings ("What I did", "What this means for you"). The main weakness is that
the most useful part for a visitor comes last.

#### Usability
| Finding | Severity | Recommendation |
|---|---|---|
| **"What this means for you" is at the bottom** (`ai--desktop-light-4.png`). It holds the visitor's takeaway: "Play the clip before you trust a card." [any style] | Moderate | Make it the lede, or a short box under the H1: "In short: the transcripts are by AI engines, the error labels are by an AI judge and not yet checked by a person, and most of the code was written by an AI assistant. Play the clip before you trust a card." |
| **Unexplained jargon**: "open models", "Anthropic's API", "27B", "RTX 5090", "the breakdowns (restarts written only once are counted, not judged)", "Python rules" (`ai--desktop-light-1/2.png`). [any style] | Minor | Gloss once: "open models (anyone can download and run them)". Drop the "breakdowns" parenthesis to a fold. "27B" → "a 27-billion-parameter model (large; runs on one graphics card)". |
| **A file name with no link.** "(`bug-audit-2026-11-05.md`)" is in code font but cannot be opened (`ai--desktop-light-3.png`). [any style] | Minor | Link it, or say "listed in the project's notes on GitHub" with a link. |
| **Long lines**: median 79 characters, maximum 104 (measure.json). [any style] | Minor | Cap the text column at about 68ch. |

#### Visual Hierarchy
- The H1 and the large section headings read well. Big gaps between sections (about 120 px) and an empty right half on desktop make it look sparse. [style]
- The bold run-in "**The judges' labels are preliminary.**" is effective and could be a callout box.

#### Consistency
- Body text is 16 px here, while the front page and compare page use 15 px and 13 px for similar prose. Pick one body size site-wide (16 px or more).

#### What Works Well
- The headings are statements, not labels: "The speech engines are AI", "AI judges labelled the errors", "An AI assistant wrote most of the code". Use this pattern elsewhere.
- Plain disclosure: "Read 'Sonnet: opposite' as one AI model's opinion of two pieces of text, not as a finding." This sentence explains the cards' provenance line better than the card does; reuse it in that line's hover box.

---

### Design Critique: Credits and licences (licences.html)

#### Overall Impression
It does its job: one section per source, a clear part-by-part list at the end, and links to
each DOI and licence. It is low-stakes for newcomers. The issues are findability and a little
legal density.

#### Usability
| Finding | Severity | Recommendation |
|---|---|---|
| **The footer elsewhere sends people to the wrong page.** The front-page footer says "Full credits and licences are on the data page." and links `data.html` (`tools/site_page/front.html:126`). [any style] | Moderate | Change it to "Credits and licences" → `licences.html`. |
| **Not in the navigation; reached only from the footer.** That is acceptable for a credits page. [any style] | Minor | Keep it in the footer. If an "About" item is added to the nav, put it there. |
| **The intro paragraph is 7 lines of mixed content**: what the licence is, what was changed, and the endorsement disclaimer (`licences--desktop-light-1.png`). [any style] | Minor | Lead with one sentence: "You may reuse what's here: my words and charts under CC BY 4.0, recordings and transcripts under their own licences, listed below." Then the changes and the disclaimer. |
| "MIT" and "Apache-2.0" are not linked, while the CC licences are. [any style] | Minor | Link them. |

#### What Works Well
- "This site's own licence, part by part" (`licences--desktop-light-3.png`) is the clearest licensing summary on the site. The footer could link straight to it (`licences.html#own`).
- "No source states a licence for the audio, so none of it is played here." explains the missing Earnings-22 audio. Reuse it on the Earnings-22 cards.

---

### Design Critique: Shared header and footer (every page)

#### Overall Impression
The header is a flat list of **13 links plus a second row of 4 external links**. It wraps to
two lines on desktop. On a phone it takes **223 px of an 844 px screen** before the "capstone"
line, and the H1 starts at 337 px (`probe.json`, `index--phone-light-1.png`). Several labels
are names a newcomer cannot decode (EdAcc, CORAAL, Earnings-22, Models, Language-model
smoothing, Sign in).

#### Usability
| Finding | Severity | Recommendation |
|---|---|---|
| **Too many items, with no grouping.** Home, Findings, four data sets, Models, Language-model smoothing, Search the data, How AI was used, Rate clips, Sign in, plus "Whole recordings: Supreme Court ↗ EdAcc ↗ CORAAL ↗ Earnings-22 ↗". The data-set names appear twice in the header with different destinations. [any style] | Moderate | Group into about 5 items: **Listen** (the four data sets, each with its whole-recordings link, in a dropdown or panel), **Findings** (including the big picture and Language-model smoothing), **Search the data**, **Rate clips**, **About** (How AI was used, Models, Credits). Put Sign in at the far right as a small text link. On a phone, use a "Menu" button. |
| **The data-set names are opaque.** "EdAcc", "CORAAL", "Earnings-22" mean nothing to the public. [any style] | Moderate | Pair each name with a plain description wherever the names are listed: "Accents (EdAcc)", "African American English (CORAAL)", "Earnings calls (Earnings-22)", "Supreme Court". The front-page boxes already have these descriptions; carry them into the header. |
| **No skip link.** A keyboard user needs **17 Tab presses** (title + 12 nav + 4 recordings) to reach the first content control (`probe.json` "tab"). [any style] | Moderate | Add "Skip to content" as the first focusable element, visible on focus. |
| **No `<main>` or `<header>` landmark** (0 and 0 in `probe.json`). The nav does have `aria-label="Pages"`. [any style] | Moderate | Wrap the header in `<header>` and the content in `<main id="content">`, the skip link's target. Change the nav label to "Site". |
| **The "↑ Top" button covers text on a phone.** The fixed pill (about 125×75 css px) sits over body text: "counsel o[f]…", "you" in the Whisper line (`index--phone-light-4.png`), "lo[oked]", "negatio[n]" (`compare--phone-light-2.png`), the footer licence text (`compare--phone-light-3.png`). [any style] | Moderate | Make it smaller (44×44 icon-only "↑" with `aria-label`), put it in a corner gutter, add `padding-bottom` to the page so the last lines clear it, or hide it while scrolling down. |
| **No current-page indicator on pages outside the nav** (compare, licences): nothing is underlined. [any style] | Minor | Covered by the grouping above: underline the parent item. |
| **Developer details in the footer**: "Built 2026-11-14 by tools/build_site.py from the files in findings/." [any style] | Minor | "Updated 14 November 2026." The build detail can go to the About page. |
| **The footer repeats the licence summary in 13 px** on every page, and on index adds a second credits paragraph with citations (`front\index-lower-1.png`). [any style] | Minor | Use a 2-line footer: "Updated 14 Nov 2026 · A CUNY SPS student project, not an official record · Built with AI help (how) · Credits and licences · Privacy · Contributor terms · Contact". |

#### Visual Hierarchy
- The site name "Where speech recognition goes wrong" is 19 px grey serif, visually weaker than the nav links under it, so it reads as a subtitle. [style] Make it the darkest, boldest thing in the header (it is a strong name).
- The red underline for the current page is clear and pleasant (`index--desktop-light-1.png`). Keep it.
- "Whole recordings:" is right-aligned in 13 px, in a different colour from the nav and in a separate row, so it reads as an afterthought. Fold it into the grouped "Listen" item.

#### What Works Well
- `aria-current="page"` is set correctly, and the focus ring is a visible 2 px blue outline on every header link (`front\focus-0.png`, `focus-2.png`).
- External links are marked ↗ and open in a new tab, so they are announced visually.
- Dark mode is complete and consistent (`*--desktop-dark-*.png`).

---

### UX Copy: the 18 most important rewrites (front group and shared chrome)

| # | Where | Current | Rewrite | Why |
|---|---|---|---|---|
| 1 | Front, under the hero card (new) | *(nothing)* | "Press **16 seconds** to hear it. The words light up as it plays." | Teaches the one interaction the whole site runs on. |
| 2 | Hear buttons, every card | "Hear [16 seconds] [30 seconds]" | "▶ 16 s  ▶ 30 s", becoming "■ Stop" while playing | A verb-icon, a real length (per decision), and an obvious stop. |
| 3 | Playing status | "playing… press again to stop" (13 px grey) | Drop it once the button shows "■ Stop"; otherwise "Playing. Press again to stop." at 14 px | A visible state, not a footnote. |
| 4 | Card headline (front page) | "Whisper substituted 'would' for 'wouldn't'" | Keep it, but lead with the plain sentence in larger type: "The lawyer said cutting the prison population **wouldn't** increase crime. Whisper wrote that it **would**." Then the headline in smaller type. | The plain sentence is the hook; "substituted" is the term of art and can stay as the label. |
| 5 | Card provenance line | "Found by the rule for a lost or added 'not' · explained by Claude (AI) after reading the text, not by ear · Sonnet: opposite, severity 4 of 4 / Not yet checked by ear." | "Flagged by a search for a lost or added 'not'. An AI judge (Claude Sonnet) read both texts and rated it **opposite meaning, serious (4 of 4)**. No person has listened to check it yet." | The same facts in one reading order, with the AI-judge term glossed. |
| 6 | Front, negation section intro | "One case from each data set where an engine wrote a sentence that reads smoothly and says the opposite of the record. Claude Code picked them…" | Headline: "Four times an engine flipped the meaning, and the sentence still reads fine." Fold: "How these were picked ▸" | One headline sentence, with the method folded (per decision). |
| 7 | "Five kinds of error" intro | "Not the dull ones. Every engine spells some names its own way…" (6 lines) | Headline: "Five ways a transcript goes wrong that matter more than a misspelled name." Detail: "Rates are per hour of audio. Hover a rate for the count." Fold: what's left out and how it was counted. | Less reading; the lead sentence is the point. |
| 8 | Insertions box | "Words appear in a pause, where the voice detector hears no speech." | "Words appear where nobody spoke: in a pause or silence. (A *hallucination* is the extreme case: whole phrases invented.)" | Glosses the term of art; "voice detector" is unexplained. |
| 9 | Compare, WER section | "Substitutions, deletions and insertions over every reference word, in percent, scored on normalized text (the benchmark rule: case, punctuation and fillers ignored)." | "Out of every 100 words in the official transcript, how many the engine got wrong: a wrong word, a missing word or an extra word. **Lower is better.** Capitals, punctuation and 'um's don't count." | Turns a formula into a sentence and adds direction. |
| 10 | Compare, kinds table column | "Negation errors, per hour" | "Possible negation errors flagged, per hour" | Doesn't clash with the front page's judged rate. |
| 11 | Global checkbox | "Show normalized text on every card. The text as scored: lower case, no punctuation, speaker labels or fillers; a faint shade marks what normalization wrote in. Each card also has its own box. Hover for more." | "**Show the text as scored** (all cards). Lower case and no punctuation, so 'Court' and 'court' don't count as different. Shaded letters were filled in by the scoring, e.g. '1st' for 'first'." | Explains "normalized" without the word; drops "Hover for more" (no hover on phones). |
| 12 | Data-set section lede | "Each has a page of results, and a page of whole recordings with the errors the searches list marked (with audio, except Earnings-22)." | Headline: "Explore by kind of speech." Detail: "Each has a results page and full recordings you can play with the errors marked." | "The errors the searches list" is insider phrasing. |
| 13 | Data-set box links | "Results: the Supreme Court page" / "Play whole recordings, errors marked ↗" / "The data set's own site ↗" | "See the results" / "Play full recordings ↗" / "About this data set ↗" | Shorter and verb-first; the box title already names the set. |
| 14 | Earnings-22 card button row | "Show [Shorter passage] [Longer passage]" | "No audio for this one (licence). Show: [Short] [Long]" | Says why there's no sound. |
| 15 | Header data-set labels | "EdAcc · CORAAL · Earnings-22" | "Accents (EdAcc) · African American English (CORAAL) · Earnings calls (Earnings-22)" | Newcomers can't decode corpus names. |
| 16 | Footer credits link (index) | "Full credits and licences are on the data page." → data.html | "Credits and licences" → licences.html | Wrong destination today. |
| 17 | Footer build line | "Built 2026-11-14 by tools/build_site.py from the files in findings/." | "Updated 14 November 2026." | Developer detail. |
| 18 | Source lines (all pages) | "From `findings/failures/<kind>/counts.csv`." | "Source data ↗" (path in the link or a fold) | File paths are noise for the public. |
| 19 | Stat hover box (lede, "minor") | "3,006 of 2,285,399 (0.13%): word errors that the AI judge says change or reverse the meaning and rates serious (3 or 4 of 4), for Qwen3, … Counted from findings/judge/answers-claude-sonnet-5-5-full-v1.csv and recordings.csv." | "About 1 word in 760 (3,006 of 2.3 million) seriously changes the meaning, by an AI judge's reading of the text. Details · Source data ↗" | Lead with the human-scale number; put the method behind a link. |
| 20 | AI page, top | *(the takeaway is at the bottom)* | Under the H1: "In short: AI wrote the transcripts, labelled the errors and wrote most of the code. No person has checked the labels yet, so play the clip before you trust a card." | The visitor's takeaway, first. |

---

### Accessibility Audit: front group (index, compare, ai, licences, shared chrome)
**Standard:** WCAG 2.1 AA, plus 2.2's 2.5.8 Target Size (Minimum) | **Date:** 14 Nov 2026

#### Summary
**Issues found:** 12 | **Critical:** 0 | **Major:** 6 | **Minor:** 6
Text contrast is not re-checked here (the pre-deploy check passes it).

#### Findings

##### Perceivable
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 1 | No `<main>` or `<header>` landmarks on any page in the group (`probe.json`: main 0, header 0). Screen-reader users can't jump to the content. | 1.3.1 Info and Relationships | Major | `<header>` around the nav, `<main id="content">` around the content. |
| 2 | Compare tables have no `<caption>`, so a table's purpose is only in the H2 above it. | 1.3.1 | Minor | Add a caption (it can be visually hidden) or `aria-labelledby` pointing at the H2. |
| 3 | The normalization shade `--norm: #ebe7f3` on white is about 1.2:1 (`tokens.css:30`). It marks meaningful characters ("1" in "1st") but is nearly invisible, especially for low-vision users. | 1.4.11 Non-text Contrast | Minor | Keep it faint, per the decision, but add a second cue: a 1 px dotted underline in a 3:1 colour under the shaded characters. |
| 4 | Dark-mode highlight `--mark: #8a6a00` with white ink: the text passes, but against the dark card it is only about 3.4:1 and reads as brown, not highlighter. | 1.4.11 | Minor | Use a brighter amber with dark ink in dark mode. |
| 5 | Body text below 14 px: 30% on index and 47% on compare (measure.json). The card provenance lines and helper text are 12–13 px grey. | 1.4.4 (best practice) | Minor | 15–16 px minimum for anything a newcomer must read. Keep 13 px only for true metadata. |

##### Operable
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 6 | No skip link: 17 Tab stops before the first content control on every page (`probe.json` "tab"). | 2.4.1 Bypass Blocks | Major | "Skip to content" link, first in the tab order, visible on focus. |
| 7 | Compare tables scroll sideways inside `.table-wrap` (`overflow-x:auto`, table 644 px in a 358 px box on a phone), but the wrapper can't take focus, so keyboard users can't scroll to the hidden columns. | 2.1.1 Keyboard | Major | `tabindex="0"`, `role="region"`, `aria-label="Kinds of error per hour, scrolls sideways"`. |
| 8 | The fixed "↑ Top" button covers body text on a phone (`index--phone-light-4/5/6.png`, `compare--phone-light-2/3.png`). | 2.4.11 Focus Not Obscured (2.2) / 1.4.10 Reflow (practical) | Major | A smaller corner button, `padding-bottom` on the page, or hide it while scrolling down. |
| 9 | Tap targets under 24 px that are not inline in a sentence: header nav row 2 and the "Whole recordings" links (about 21 px tall), and the data-set box links (320×22, stacked about 4 px apart) (measure.json `tinyExamples`). Inline links in prose and the stat buttons are exempt. | 2.5.8 Target Size (Minimum) | Major | Pad the nav and box links to at least 24 px, or 44 px on a phone (2.5.5 AAA, and the plugin's own target). |
| 10 | Focus is visible everywhere I tested: a 2 px `#1f4e8c` outline (`front\focus-*.png`). The tab order follows the visual order. When a stat button has focus its box opens, and the box's link "The rows counted" is the next stop. That works, though the box covers the H1 while open. | 2.4.7 / 2.4.3 | Pass | Keep. |

##### Understandable
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 11 | Unexplained jargon in labels and helper text: "normalized", "the searches list", "Sonnet: opposite, severity 4 of 4", "voice detector", corpus names in the nav. | 3.1 (readability, AAA 3.1.5 as guidance) | Minor | See the copy table. |
| 12 | The Earnings-22 card's button row ("Show: Shorter / Longer passage") looks like the audio cards' row but gives no sound and no explanation. | 3.2.4 Consistent Identification | Minor | Say "No audio (licence)" in the row. |

##### Robust
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 13 | The Hear buttons are `aria-pressed` toggles named "16 seconds". A screen reader announces "16 seconds, toggle button, pressed" before anything plays, with no "play". | 4.1.2 Name, Role, Value | Major | Use a plain button with an accessible name like "Play 16 seconds" (`aria-label`), switching to "Stop" while playing. Use `aria-pressed` only for the playing state. |
| 14 | Built pages have no `<body>` element and a duplicate `<meta charset>` (`public/index.html` head). Browsers recover from both. | 4.1.1 (obsolete in 2.2) | Minor | Tidy in the page template. |

#### Color Contrast Check (non-text only; text passes the pre-deploy check)
| Element | Foreground | Background | Ratio | Required | Pass? |
|---|---|---|---|---|---|
| Focus ring (light) | #1f4e8c | #f5f6fa | about 8:1 | 3:1 | Yes |
| Yellow highlighter, light | #ffe066 | #ffffff | about 1.3:1 as a fill (the text on it is dark and passes) | n/a for the fill; the highlighted text carries the meaning | Yes, with the caveat that it is told apart from the reference only by colour; the reference also highlights the matching words, so the structure helps |
| Normalization shade | #ebe7f3 | #ffffff | about 1.2:1 | 3:1 if meaningful | No (finding 3) |
| Dark highlighter | #8a6a00 | about #141c30 | about 3.4:1 | 3:1 | Yes (barely) |
| WER bars | teal, violet, brown, green | #f5f6fa | all > 3:1 | 3:1 | Yes |

#### Keyboard Navigation
| Element | Tab Order | Enter/Space | Escape | Arrow Keys |
|---|---|---|---|---|
| Header links | 1–17 (no skip) | Follows the link | n/a | n/a |
| Stat buttons ("minor", "once an hour") | In reading order; the box's link follows | Toggles the box | Closes (observed) | n/a |
| Hear buttons | In card order | Plays or stops | Not tested | n/a |
| "For comparison" (details/summary) | In card order | Opens | n/a | n/a |
| Compare switch (Supreme Court / EdAcc / …) | 4 separate stops | Selects | n/a | Arrows don't move between options (acceptable for an `aria-pressed` group) |
| Compare tables | Not reachable | n/a | n/a | Can't scroll (finding 7) |

#### Screen Reader (inferred from markup)
| Element | Announced As | Issue |
|---|---|---|
| Hear button | "16 seconds, toggle button, pressed" | No verb; "pressed" before playing (finding 13). |
| Stat "once an hour" | "once an hour, button, collapsed" plus its description | Good. The description is long and full of file paths (copy row 19). |
| Nav | "Pages, navigation" | Fine; "Site" would be clearer. |
| ↑ Top | "Back to top, button" | Good name. |

#### Priority Fixes
1. **A skip link, plus `<header>` and `<main>` landmarks.** Affects every keyboard and screen-reader user on every page.
2. **A play name and state on the Hear buttons.** The site's core action is currently announced as "16 seconds, pressed".
3. **Focusable, labelled scroll regions for the compare tables; move or shrink the Top button.** These fix phone and keyboard access to hidden content.

---

### Fixes that are right whatever the visual style (front group)
1. A playable card in the first screen of the front page (desktop and phone).
2. Reorder the front page: cards → kinds → data sets → one line about AI; move status and roadmap off.
3. Hear buttons: ▶ / ■ Stop, an accessible name "Play 16 seconds", no "pressed" look before playing.
4. A skip link, `<header>`/`<main>`, and a nav grouped into about 5 items with plain names for the data sets.
5. The Top button no longer covers text on a phone.
6. Compare: "lower is better", a plain WER sentence, scroll cues and focusable scroll regions, and a renamed negation column.
7. Footer: one shared version, the credits link pointing to `licences.html`, no build-tool line, no repeated licence essay.
8. Body text at 15–16 px or more; card provenance at 14 px or more; text column at most about 68ch.
9. Section intros: one headline sentence, method folded (applies the decision the pages don't yet follow).
10. Front-page card choice: one or two highlighted words per card; say "No audio (licence)" on Earnings-22.

### Matters of visual style
- Use the empty right half of the desktop hero (`index--desktop-light-1.png`) for the hero card or a big pull quote of the error.
- Make the site name in the header stronger than the nav links.
- Dark-mode highlighter: brighter amber with dark ink, so it still reads as a highlighter.
- Transcripts in Courier Prime monospace at a wide 1.9 line height read like code (`index--phone-light-4.png`). A proportional face (the body's Public Sans) with the same highlights would read faster; keep mono only if alignment needs it.
- The compare chart: value at the end of each bar; small multiples instead of a switch plus a duplicate table.
- Inline mini-bars in the "Five kinds" grid so 45.8 vs 0.09 an hour is visible at a glance.

---

### Top 10 for your pages (ranked by impact on a newcomer)
1. **No clip on the first screen** (Critical). The first Play button is 2.1 desktop screens and 3.2 phone screens down, after 412 words. Put one clean card (Schwarzenegger v Plata, 16 s) right under the headline.
2. **Front-page order** (Moderate). Move the data-set link directory, the "How much is done" queue and "The tool" roadmap below the cards or off the page; lead with the clips.
3. **Hear buttons don't read as play** (Moderate, plus Major for accessibility). Add ▶ / ■ Stop and the accessible name "Play 16 seconds"; no pressed look before playing.
4. **The header is a 17-link flat list** (Moderate). It takes 223 px of a phone screen and uses opaque corpus names. Group it into about 5 items, give the data sets plain names, and use a phone menu.
5. **No skip link and no `<main>`/`<header>`** (Major for accessibility). 17 Tab stops before content.
6. **The "↑ Top" pill covers text on a phone** (Moderate) on every long page in the group.
7. **Compare page**: no "lower is better", a formula-style WER definition, and tables cut off on a phone with no scroll cue and no keyboard scrolling (Moderate).
8. **Section intros lead with method** ("Claude Code picked them from the rule's finds…", "Not the dull ones…"). Use one headline sentence and fold the rest, as already decided (Moderate).
9. **Card copy order**: the plain-English sentence should lead, and the provenance line ("Sonnet: opposite, severity 4 of 4") needs plain words. The Granite card's wall of yellow hides its negation error (Moderate).
10. **Footer and wayfinding**: the credits link points to the data page, not `licences.html`; there is a developer build line and a repeated licence essay; compare and licences are absent from the nav with no current-page indicator (Moderate/Minor).

What should survive any redesign: the H1 sentence, the reference/engine card anatomy with "who transcribed this", the words lighting up as the audio plays, the hover statistics' keyboard support and focus ring, the WER gloss in the compare lede, and the AI page's plain first-person voice and statement-style headings.

---

## The four data-set pages and the error card

### Design audit: the data-set pages (scotus, edacc, coraal, earnings22)

Reviewer group: **datasets**. Date: 14 Nov 2026. Live site: https://asrproject2026.pages.dev.

**Evidence.** Screenshots named `shots\<page>--...png` are the shared set. Everything else is
from my own Playwright runs (Edge, desktop 1366x860, phone 390x844 at 2x, dark and light,
683px wide for 200% zoom). Scripts: `design_audit\datasets\probe.py`, `probe2.py`. Raw numbers:
`datasets\probe.json`, `datasets\probe2.json`. Images: `datasets\img\` (for example
`card1-desk-light.png`, `card1-phone-dark.png`, `card-fact-dark.png`, `card1-earnings22-after-click.png`).
I looked at sources only to say where a fix would go: `web\widget\compare.js`, `listen.js`,
`cards.js`, `tokens.css`, `tools\site_page\site.js`, `site.css`, `dataset.html`.

The four pages share one template (`tools\site_page\dataset.html`), so the Supreme Court page
is reviewed in depth and the other three only where they differ.

---

### Design Critique: Supreme Court page (`scotus.html`)

#### Overall impression

The type and palette look calm and trustworthy. The serif headings and the navy ink suit a
"court record" theme, and the error card is a strong idea: one mistake, one engine, a
reference band and a clip whose words light up. The biggest opportunity is that **a newcomer
has to get through about 2,500px of scores, tables and source notes before the first Play
button** (the first card starts at y=2512 on desktop and y=3848 on a phone, 4.6 phone
screens down). Once they reach a card, it does not tell them what the yellow means, which
highlight is the point, or why the text is all lower case.

#### Usability

| Finding | Severity | Recommendation |
|---|---|---|
| **The cards come after the scores, against Noah's own order.** The page runs: hero, "The big picture" (WER bars and a per-hour table), "Who wrote the 'true' transcript" (a box of prose and links), then "Where it goes wrong". `site-decisions.md` (20 Oct) set the order as: one-sentence finding, **where it goes wrong (cards)**, scores, extras, how much is done. First Play button: y=2703 on desktop (third screen), 4.6 screens down on a phone (`probe.json` layout, phone). | Critical | Move `#wrong` to straight after the hero. Keep the one-line big-picture headline in the hero, and move the WER chart, the per-hour table and the "true transcript" box below the cards. Give the hero a primary button, "Hear the mistakes ↓", that jumps to `#wrong`. |
| **The explanation of the card comes after all 29 cards.** The only text that says what yellow means, that words light up and that a word can be clicked (`#wrong > .compare-key`) sits at y=10957, after every card. On the cards it is switched off (`Compare.lines(..., {key: false})` in `cards.js`). | Critical | Put a short key above the first card, and repeat a one-line key inside each card under "What the engine wrote": "Yellow: where this engine differs from the reference. Click a word to play from there." (see the Copy table). |
| **Every difference gets the same yellow, so the card's own error is lost.** In `card1-desk-light.png` the reference has one highlight ("would not"), but Whisper's line has four ("would", "increase", "things", "you"). Only the first is the point. The Earnings-22 card `card1-earnings22-after-click.png` has **22 highlighted words** for one error ("also" against "do not"), and the EdAcc card `card1-edacc.png` has about 30 for a lost "don't". | Critical | Keep the yellow highlighter, but make the card's own error stand out from the other differences. Give the error words the stronger highlight that already exists as `--mark-strong` (#ffb300) plus a 2px underline, and use the pale yellow, or only a dotted underline, for the other differences. The words are already flagged in the data (`off === 2` marks the passage in the reference); the engine's error words need the same flag. |
| **A deletion has no mark where the words went missing.** On "Whisper deleted 14 words that other engines wrote" (`card-skips-desk.png`) the reference shows 14 yellow words, but Whisper's line just runs on ("…the grave **and if** there…"). The yellow lands on the words *next to* the gap, not on the gap. The same happens on EdAcc's "Granite deleted 'DON'T'". | Moderate | Put a visible gap marker in the engine's line, such as a dashed box reading "[14 words missing]" (the `mark:empty` "nothing here" style in `site.css` already exists for the reference). For insertions, put a small caret (‸) in the reference at the point where the engine added text. |
| **On a phone the lit words scroll off screen, away from the controls.** On the 30-second view the first card is 1,458px tall, and the last word is 1,479px below the Play buttons (`probe2.json` phoneCardLong), almost two phone screens. Words light up out of sight, and to stop playback you have to scroll back up. | Moderate | On narrow screens make the card's `.listen-controls` `position: sticky; top: 0` inside the card while it is playing, with a Stop control. Or scroll the lit word into view gently, honouring `prefers-reduced-motion`. |
| **The Play buttons don't look like play buttons.** They read "16 seconds" and "30 seconds", after a 12px grey "Hear". The first one is drawn as pressed (blue fill, bold) before anything has played, so it looks as if it is already on. While a clip plays, the only sign is the small text "playing… press again to stop". On a phone that text wraps onto its own line and pushes the card down about 30px (`phone-after-tap-30s.png`). | Moderate | Label the buttons "▶ 16 s" and "▶ 30 s", which keeps the real lengths Noah asked for. While a clip plays, change that button to "■ Stop". Show which length is chosen with a quieter style than the "on" look, or drop the pre-pressed state, since the length choice also sets how much text shows. Give the playing message a fixed slot so nothing moves. |
| **The normalized text makes the card harder to read than its title.** The box is ticked by default (12 Nov decision), so the band shows "would **not**" while the title says "“would” for “wouldn't”". The Semantic card (`card-fact-dark.png`) titles "“$2000” for “$200,000”", but the text reads "makes 200000 dollars … granted 5 dollars 1000000 in stock based compensation 2 100 1000 plus 5 1000000". A newcomer cannot read that. With the box unticked (`card1-desk-light-written.png`) the same card reads clearly. | Moderate (evidence for Noah to weigh) | Within the decision: (a) quote the title in the form the band shows, or both forms ("“would” for “wouldn't” (would not)"); (b) put a visible, tappable gloss next to the box instead of hover-only text (see Accessibility); (c) consider opening the hero card on each page with the box unticked. This last one changes the 12 Nov default, so it is Noah's call. The screenshots above are the evidence. |
| **The faint "normalization" shade looks like a rendering fault.** The `--norm` shade (#ebe7f3 on #f5f7fa, 1.13:1) shows as small grey boxes in front of words: "that▒is" (from "that's"), "▒3 judge", "mi**ste**r", "covid▒19". Nothing on the card says what they are. | Minor | Either explain it on the card ("grey shading = letters the normalizer added") or drop the shade from the default view and keep it for the whole-recording pages, where the key is shown. |
| **"For comparison" is easy to miss.** The fold that holds the second engine is a 12px grey summary (`.compare-more > summary`), the same size as the footnotes. | Minor | Use 14px in the accent colour, with the reason in words: "Compare: Qwen3 got this right ▸". The note "wrote at least half of these reference words exactly" already says roughly that. |
| **"Show 4 more" drops keyboard focus.** After Enter, the button removes itself and focus falls back to `<body>` (`probe2.json` afterShowMore). A keyboard user is sent back to the top of the tab order. | Moderate | Move focus to the heading (`h3`/`h4`) of the first newly drawn card. Give that heading `tabindex="-1"` so it can take focus. |
| **The topic chips look like filters but are jump links.** "Negation errors 8", "Semantic errors 7" and the rest are pill-shaped, like filter chips, but they only scroll the page. | Minor | Keep them, but add a "Jump to:" label before the row, or make them real filters. As jump links they are fine once labelled. |
| **The table cuts off its last column without saying so.** "What the rules found, per hour of audio": the table wrapper is 564px wide in a 540px box (`probe2.json` tables), so "Hours" is clipped to "Hou" on desktop (`shots\scotus--desktop-light-2.png`). On a phone only 3 of 6 columns show (`phone-table.png`). There is no scroll cue. | Minor | Drop the "Hours" column (310 in every row says nothing), or let the table use the full width. On a phone, add a fade at the right edge and the words "scroll →". |
| **The floating "↑ Top" button covers text on a phone.** In `shots\scotus--phone-light-2/5/6.png` and `card1-phone-dark.png` it sits on table numbers and transcript words. | Minor | Hide it while a card's transcript is under it, or make it a small round icon button at least 44px across with a solid background, with bottom padding added to the page. |

#### Visual hierarchy

- **What draws the eye first:** the 54px serif H1, then the big pale-blue button "Go to
  the data set: supremecourt.gov: oral argument transcripts ↗". The H1 is right. The button
  is wrong: the strongest call to action on the page sends the visitor *off the site*
  before they have heard a clip. Make "Hear the mistakes ↓" the primary button and turn the
  source into a plain text link ("Source: supremecourt.gov transcripts ↗"). The source still
  gets credit in the "true transcript" box, as decided on 29 Oct.
- **Reading flow:** the hero, then a bold headline that is a league table ("Qwen3 gets the
  fewest words wrong here, 4.3%; Nemotron gets the most, 6.6%"), then three large numbers,
  a bar chart and a dense table. The page's real finding, that fluent transcripts can say
  the opposite of the record, does not appear until the "Negation errors" headline at
  y≈2,200. For the "editorial, opens with the finding" design Noah asked for (19 Oct),
  open with that finding and one card.
- **Emphasis inside a card** (`card1-desk-light.png`): the italic serif title and the
  15px explanation sentence are well weighted, and the explanation is the best line on the
  card. Under it, the small grey labels all sit at 12–13px: "Hear", the box label, the
  caps band label, "WHAT THE ENGINE WROTE", "For comparison", and the footer. They look
  like the same kind of thing. The Play buttons and the error highlight need more weight
  than they have, and the footer needs less.
- **Whitespace:** card rows in the two-column grid stretch to match the taller card, so a
  short card spreads its parts apart (the CORAAL card `card1-coraal.png` has visibly loose
  gaps between title, place and explanation). Add `align-content: start` to `.failure-card`.
- **Typography:** the type sizes form a clear ladder (54 / 32 / 22 / 15 / 12px). But 31% of
  the page's characters are under 14px (`measure.json`, scotus): the card footers, sources,
  hints and table notes. Long paragraphs run 82 characters per line (median), up to 173.

#### Consistency

| Element | Issue | Recommendation |
|---|---|---|
| Error-type colours | The 13 Oct decision colour-codes error types, and the palette exists (`--e-meaning`, `--e-fact`, `--e-invented`, `--e-skips`, `--e-edits` in `tokens.css`), but the data-set cards don't use it. Every card's border and label is the same red `--diff` rgb(180,35,24), whatever the kind (`probe.json` kindColours). Only the whole-recording pages use the colours. | Colour `.failure-card[data-kind]`'s left border, kind label and topic chip with the matching `--e-*` token, so the chip, the section and the card agree. |
| Error colours against engine colours | If the error colours are turned on, three of them nearly match engine colours: teal `--e-fact` #00796b against `--qwen3` #0e7c74, green `--e-invented` #4d7c0f against `--nemotron` #3f7d1c, purple `--e-edits` #6d3fc4 against `--parakeet` #6550c8. A teal "Semantic error" card holding a teal "Qwen3" dot would read as "the Qwen3 card". | Move one palette away from the other (for example, shades of warm red, orange and brown for error kinds and cool colours for engines). Or pair each error kind with a small icon or letter so colour is never the only cue. |
| Quoting in explanations | Some use double quotes ("I've already said that."), others single ('threat that S.B. 8 …', 'people that left here'). | Use curly double quotes for quoted speech throughout. |
| Near-identical cards | "Whisper inserted “Thank you, counsel.” in a pause" and "Whisper inserted “Thank you, Counsel.” in a pause" sit side by side, as do two cards titled "Qwen3 substituted “can” for “can't”". To a newcomer they look like a duplication bug. | Add the case or the speaker to the title ("…, Ruan v United States"), or show only one of a pair. |
| Card footers | "Rate this" shows on some cards and not on others, with no space or separator after "Open it in the whole recording". | Make them a row of two small buttons, or separate them with " · ". |
| Focus styles | Buttons, links and summaries get the 2px accent ring. The checkbox gets the browser's default 1px ring (`probe.json` tabOrder; `img\focus-checkbox.png`), because `input` is missing from the `:focus-visible` rule in `tokens.css`. | Add `input:focus-visible` to that rule. |

#### Accessibility (summary; full audit below)

- **Contrast:** text passes, as already checked. For things that aren't text: the yellow
  highlight on a white card is 1.3:1 and the spoken-word blue on white is 2.2:1. They stand
  out by hue, not by lightness. The unpressed Play button's border is 1.31:1 against the
  card, so it barely reads as a button.
- **Touch targets:** the Play buttons are 94x33 (good). The card checkbox is 13x13, though
  its label makes the real target 314x21 on a phone. "Open it in the whole recording" and
  "Rate this" are 14px tall and sit next to each other. Statistic buttons are 23px tall.
- **Text readability:** the transcript is 15px Courier Prime at 1.65 line height. Readable,
  but on a phone it fits about 30 characters per line. Card notes are 12–13px.

#### What works well (keep through any redesign)

- **The card's core idea:** a one-sentence plain-English explanation ("In the California
  prison case, the lawyer said cutting the prison population wouldn't increase crime;
  Whisper wrote that it would increase crime.") followed by proof you can hear. That
  sentence is the best piece of writing on the site.
- **The reference band:** a shaded band with a navy left rule, an "as transcribed by
  Alderson Reporting Company…" line, and the engine below under its own heading. It is
  clear which line is the yardstick (13 Nov decision, done well).
- **Words lighting up in time** (`card1-playing.png`) on the reference, the engine and the
  comparison at once. It is the thing that makes the cards feel alive.
- **One engine per card, with the comparison folded away**, works: the card reads as one
  finding.
- **Statistic boxes:** a keyboard user can open them (focus opens one, Esc closes it,
  `probe2.json`), they open above the line as decided, and on a phone a tap opens one at a
  readable size (`stat-tap-phone.png`).
- **Dark mode is complete:** every token has a dark value, the dark highlight (#8a6a00 with
  white text, 5.07:1) is legible, and engine colours are lightened to match
  (`card1-desk-dark.png`).
- **No sideways scrolling** at 390px or at 200% zoom (683px wide). The layout reflows
  properly.
- **Earnings-22's text-only cards** relabel the controls "Show: Shorter passage / Longer
  passage" rather than showing dead Play buttons. That is the right adaptation.

#### Priority recommendations

1. **Put the cards first and explain them where they are.** Reorder to hero, then cards,
   then scores (Noah's 20 Oct order), and put a three-line key above the first card.
2. **Make the card's own error stand out from the incidental differences**, mark the gaps
   left by deletions, and colour each card by its error type.
3. **Make the controls read as controls:** "▶ 16 s" / "■ Stop", sticky controls on a phone,
   a visible gloss for "Show normalized text", and a larger "For comparison" link.

---

### The error card, close up: what a newcomer gets in five seconds

Reading `card1-desk-light.png` from top to bottom as someone who has never heard of word
error rates:

1. "Negation errors" (13px red) and then *Whisper substituted “would” for “wouldn't”*
   (italic serif). **Understood:** a program wrote "would" for "wouldn't".
2. "Schwarzenegger v Plata, No. 09-1233, 2010 term, 1:12:19 into the recording".
   **Understood**, and it builds trust.
3. The explanation sentence. **Understood, and this is the hook.**
4. "Hear [16 seconds] [30 seconds]". **Half understood.** The first button already looks
   on, and there is no ▶.
5. "☑ Show normalized text". **Not understood.** The hover text cannot be reached on a
   phone, and the label has `cursor: help`, which suggests it is help rather than a control.
6. "REFERENCE TRANSCRIPT (“GROUND TRUTH”)", then lower-case text with no punctuation and
   grey boxes before "is" and "3". **Partly understood:** the visitor may think the court
   transcript really is written like that.
7. "WHAT THE ENGINE WROTE ● Whisper" with four yellow words. **Not understood:** which
   yellow is the error? Why are "things" and "you" yellow?
8. "▸ For comparison: Qwen3" (12px grey). **Likely missed.**
9. "Found by the rule for a lost or added “not” · explained by Claude (AI) after reading
   the text, not by ear · Sonnet: opposite, severity 4 of 4 / Not yet checked by ear."
   **Not understood:** "the rule", "Sonnet: opposite", "4 of 4", and "not by ear" twice.

On a phone (`card1-phone-light.png`) the same card is 1,161px tall, about 1.4 screens,
before the comparison is opened. Dark mode (`card1-phone-dark.png`, `card-fact-dark.png`)
holds up well. The dark highlight is an olive-brown (#8a6a00) that reads less like a
highlighter than the light-mode yellow, but it is clearly visible (3.2:1 against the card).
Many normalization shades on numbers ("5 dollars 1000000") make the dark card look patchy.

What would fix most of this in five seconds: a stronger highlight on the one error, a
one-line key, Play buttons with ▶, a gloss on the box that a phone can open, and a footer
in plain words.

---

### Design Critique: EdAcc, CORAAL, Earnings-22 (where they differ)

#### Overall impression

Same template, same strengths, same structural problem: the first card is at y≈2,485–2,552
on desktop on all three. What differs: what the reference looks like, how long the hero
text is, the section that only EdAcc has ("What makes a word go wrong", which the Supreme
Court page also has), and Earnings-22's lack of audio.

#### Usability

| Page | Finding | Severity | Recommendation |
|---|---|---|---|
| Earnings-22 | **The hero never says there is no audio.** The lede (`shots\earnings22--desktop-light-1.png`) talks about calls, accents and interpreters. The visitor learns there is no audio from the licence line in the "true transcript" box, or from the key at the end of all the cards. A visitor arriving from the Supreme Court page will look for Play buttons. | Moderate | Add a line to the hero: "There is no audio on this page: Rev, who published Earnings-22, has not licensed its recordings for reuse, so the cards show text only." On each card, put a small "Text only, no audio licence" note where the Play buttons usually sit. |
| Earnings-22 | **The cards drown in highlights.** The first card (`card1-earnings22-after-click.png`) highlights 22 words. Earnings calls are hard for every engine, so the background differences are dense, and with no audio there is no other way to find the point. | Moderate | Same fix as the main page (a strong highlight on the card's error, a light one on the rest), which matters most here. Default to the shorter passage. |
| EdAcc | **The reference is in capitals with no punctuation, and the titles copy that.** Titles read "Granite deleted “DON'T”", "Whisper substituted “shouldn't” for “SHOULD”" and "Canary substituted “11:45” for “QUARTER TO ELEVEN”", which looks like shouting. With the box unticked (`card1-edacc-written.png`) the band is a wall of capitals. | Moderate | Put the reference's words into normal case in titles ("Granite deleted “don't”"). Say once, above the cards, that the EdAcc reference is written in capitals with no punctuation. The lede already says so, but 2,500px earlier. |
| EdAcc | **The first card's error is buried.** The card is about a lost "don't", but Granite's line opens with about 25 highlighted words of an unrelated passage ("he is like he is like he is showing me your id…", `card1-edacc.png`). A newcomer will think that is the error. | Moderate | Choose a lead card whose engine line has fewer incidental differences, or start the shorter view closer to the error. With the strong-highlight fix, this card would work. |
| EdAcc, CORAAL | **Recording IDs written as places.** "EdAcc conversation EDACC-C50 (dev split)" and "Washington DC interview DCB_se1_ag1_m_01_1". "Dev split" and the code strings mean nothing to the public. | Minor | "A conversation in the EdAcc collection, 7:07 in" and "Washington DC interview (2015–17), 1:11 in". Keep the ID in a `title` attribute or behind the "Open it in the whole recording" link. |
| CORAAL | **The lede is 90 words, mostly a list of places and years** (`shots\coraal--desktop-light-1.png`). It pushes the big-picture headline below the first screen. | Minor | "Interviews with African American speakers in eight communities, recorded between 1966 and 2019. The transcripts keep the speakers' own grammar, so they show when an engine rewrites it." Fold the list of places into "More about this". |
| CORAAL | **The headline needs a caveat to make sense:** "Nemotron gets the fewest words wrong here, 12.4% (it leads only because we count every spelling of “hm” as a filler)". A newcomer cannot work out what this means. | Minor | Lead with the finding that matters on this page, engines rewriting African American English as standard English (the Non-verbatim cards, such as "Whisper standardized “I be” to “I've been”"). Move the WER caveat into the WER chart's note. |
| EdAcc, Earnings-22 | **Empty sections show an internal status.** "Non-verbatim transcription: none yet" in the chips, then "No cards yet: the AI judge has not read these cases, so none has been picked to show." | Minor | Hide empty sections on public pages, or say "No examples on this page yet." without the pipeline detail. |
| Earnings-22 | The reference-doubt line says the reference "looks wrong in 25%" of the flagged cases, against 1–3% elsewhere. That is a striking fact buried in the middle of a paragraph. | Minor | Pull it into its own headline sentence in the box: "Here the reference itself is often wrong: about 1 flagged case in 4." That follows the "one headline sentence, detail smaller" rule. |

#### Visual hierarchy, consistency, accessibility

- Hierarchy matches the Supreme Court page, and so do its strengths and faults. The three
  heroes have different lede lengths (CORAAL 90 words, Earnings-22 60, EdAcc about 45), so
  the "big picture" starts at a different height on each. A fixed-length lede (two
  sentences at most) would make the template feel deliberate.
- Consistency: the card widget is identical on all four pages, which is good. The one
  deliberate difference, the Earnings-22 "Show" controls, is well handled.
- Accessibility: the same issues as the Supreme Court page, and no new ones.

#### What works well

- The "Who wrote the 'true' transcript" boxes are honest and specific: EdAcc ("the paper
  does not say who"), CORAAL (three rounds, with the user guide's "not to make an exact,
  textually accurate representation"), Earnings-22 ("verbatim … fillers, false starts and
  repeats included"). They are good material, just in the wrong place on the page.
- The CORAAL Non-verbatim cards ("Whisper standardized “I be” to “I've been”") are the
  site's most distinctive content for a general audience. They deserve to be first on that
  page.

---

### UX Copy: the data-set pages and the error card

The terms of art are kept, each with a short explanation. Rewrites are ranked by how much
they help a newcomer.

| # | Element (where) | Current | Recommended | Why |
|---|---|---|---|---|
| 1 | Key above the first card (new; replaces the end-of-section `.compare-key`) | (at the end of the section) "Each card plays a shorter and a longer stretch, cut between sentences where possible; the longer one also shows more of the text. The word being spoken lights up; click a word to play from it. A yellow highlight marks an engine's word that differs from the record once both are normalized; the highlighted words in the record are the ones in question." | **How to read a card.** Top: what was really said (the reference transcript). Below: what the engine wrote. **Strong yellow** = the error the card is about; pale yellow = other small differences. Press ▶ to listen; words light up as they're spoken, and you can click any word to play from there. | Tells the visitor what they need before the first card, in reading order. |
| 2 | Play buttons (`listen.js` `controls`) | Hear [16 seconds] [30 seconds] | Listen: [▶ 16 s] [▶ 30 s] (while playing, that button reads [■ Stop]) | Starts with a verb or symbol, as a call to action should, and keeps the real lengths. |
| 3 | Playing message | playing… press again to stop | (drop it; the button itself says ■ Stop) | Less text, no layout shift. |
| 4 | Card footer (`cards.js`) | Found by the rule for a lost or added “not” · explained by Claude (AI) after reading the text, not by ear · Sonnet: opposite, severity 4 of 4 / Not yet checked by ear. | **How we found it:** a search for a lost or added “not”. An AI (Claude Sonnet) read the text and rated it **4 out of 4**: it reverses the meaning. No person has listened to check it yet. | Explains the scale, says "not by ear" once, and names the AI once. |
| 5 | Card footer, deletions | … · Given that minute alone as a fresh clip, Whisper wrote 100% of the missing words · … | When we gave Whisper just this minute again, it wrote every missing word, so this was a slip on the long recording, not speech too hard to hear. | Gives the conclusion, not the procedure. |
| 6 | Card checkbox and its hover text | Show normalized text (hover only) | Show normalized text **(?)**, with the (?) opening the existing statistic-style box: "Normalized text is what the error rate is scored on: lower case, no punctuation, no “uh”/“um”, “don't” → “do not”, numbers as digits. Grey shading marks letters the normalizer added. Untick to read the transcript as written." | Keeps the term and gives it a gloss that works on touch and keyboard. |
| 7 | Page-level box hint (`site.js` `normalizedToggle`) | The text as scored: lower case, no punctuation, speaker labels or fillers; a faint shade marks what normalization wrote in. Each card also has its own box. Hover for more. | Cards show **normalized text**, the version the error rate is scored on (lower case, no punctuation or “um”s). Untick to read every card as written. | "Hover for more" can't be done on a phone, and "the text as scored … speaker labels or fillers" doesn't parse. |
| 8 | Section intro, Where it goes wrong (`wrongIntro`) | Sorted by an AI judge, Claude Sonnet, which read every case the searches list and rates 23 of 29 cards below as a wrong detail or worse. None of these cards has been checked by ear yet. | Each card is one real mistake by one engine, with the clip so you can hear it. An AI (Claude Sonnet) rated 23 of these 29 as getting a detail wrong or worse. No person has listened to check them yet. | Says what a card *is* first; "the searches list" is internal. |
| 9 | Hero button (`#home-link`) | Go to the data set: supremecourt.gov: oral argument transcripts ↗ | Primary: **Hear the mistakes ↓**. Secondary text link: Source: supremecourt.gov transcripts ↗ | The main call to action should keep visitors on the site. The double colon reads badly. |
| 10 | Deletion titles | Whisper deleted 14 words that other engines wrote | Whisper deleted 14 words: the speaker said them, and the other engines wrote them | "Words that other engines wrote" sounds as if the other engines' words were deleted. |
| 11 | EdAcc titles | Granite deleted “DON'T” / substituted “11:45” for “QUARTER TO ELEVEN” | Granite deleted “don't” / substituted “11:45” for “quarter to eleven” | Capitals look like shouting; the capitals come from the corpus format, not from the speaker. |
| 12 | Card place line (EdAcc, CORAAL, Earnings-22) | EdAcc conversation EDACC-C50 (dev split), 7:07 into the recording / Washington DC interview DCB_se1_ag1_m_01_1 | A conversation in EdAcc, 7:07 in / Washington DC interview (2015–17), 1:11 in | IDs and "dev split" are internal. |
| 13 | Earnings-22 controls and hero | Show [Shorter passage] [Longer passage] (no mention of audio in the hero) | Hero: "There's no audio on this page: Rev hasn't licensed the recordings for reuse, so the cards are text only." Card: Text only (no audio licence): [Shorter] [Longer] | Sets expectations before the visitor goes looking for a Play button. |
| 14 | Statistic box source line (`site.js` `statMark` detail) | Counted from findings/the cards on this page and judge/answers-claude-sonnet-5-5-full-v1.csv. The rows counted. | Source: the AI judge's ratings of the cards on this page. **See the rows (CSV)** | File paths read as noise to the public; "findings/the cards on this page" is garbled. |
| 15 | WER chart note | Substitutions, deletions and insertions over every reference word, in percent, scored on normalized text (the benchmark rule: case, punctuation and fillers ignored). Lower is better. | **Word error rate (WER):** out of every 100 words in the reference, how many the engine got wrong, by swapping a word (substitution), leaving one out (deletion) or adding one (insertion). Capitals, punctuation and “um”s don't count. Lower is better. | Explains the term of art in everyday words. |
| 16 | Per-hour table title and note | What the rules found, per hour of audio / Counted by the Python rules, before any judge or ear has looked, so these are upper bounds. | How often each kind of error turns up, per hour of audio / Counted automatically by search rules before any AI or person checked them, so the true numbers are probably lower. | "The Python rules" and "upper bounds" are insider terms. |
| 17 | Reference-doubt paragraph | Claude Sonnet, reading each case the searches found here, says the reference itself looks wrong in 2% of them, and maybe wrong in another 5%. | The reference isn't perfect either. An AI reading the flagged spots thinks it is wrong in about 2 of every 100 here, and maybe wrong in 5 more. | Plainer, with the same numbers. |
| 18 | "For comparison" fold | ▸ For comparison: Qwen3 (wrote at least half of these reference words exactly) | ▸ Compare with Qwen3, which got most of this passage right | Says why you would open it. |
| 19 | Empty state | No cards yet: the AI judge has not read these cases, so none has been picked to show. | (hide the section) or: No examples on this page yet. | An empty state should not show the pipeline's status. |
| 20 | How much is done | Every term of arguments on disk, and how far each of the four default engines has got. | Which years of arguments each engine has transcribed so far. | "On disk" and "default engines" are lab-notebook words. |

**Localization notes:** use "s" for seconds in the buttons (it reads in most languages), avoid the
idiom "ground truth" without its gloss (already glossed as "reference transcript"), and keep the
curly quotes consistent.

---

### Accessibility Audit: data-set pages (scotus, edacc, coraal, earnings22)

**Standard:** WCAG 2.1 AA (plus 2.2's 2.5.8 target size) | **Date:** 14 Nov 2026

#### Summary

**Issues found:** 16 | **Critical:** 2 | **Major:** 7 | **Minor:** 7

#### Findings

##### Perceivable

| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 1 | Differing words are marked **only by background colour** (`.word.off` is a plain `<span>`, `probe2.json` highlightSemantics). People who can't see the yellow, and screen reader users, get no sign of which words differ. This is the core information of the card. | 1.4.1 Use of Color; 1.3.1 Info and Relationships | Critical | Add a non-colour cue (an underline, or the strong-highlight underline proposed above). Wrap the words in `<mark>` or add visually hidden text ("differs from reference: "). For a deletion, add hidden text "[14 words missing here]". |
| 2 | The yellow highlight against a white card is 1.3:1 (1.21:1 against the reference band). The spoken-word blue `--now` against white is 2.19:1, and 2.92:1 in dark mode. The highlight is recognised by its hue; low-vision users and bright, washed-out screens lose it. | 1.4.11 Non-text Contrast | Major | Give highlights a darker 1px edge (for example `box-shadow: 0 0 0 1px #c9a400`) or an underline at 3:1 or better. Darken `--now` slightly in light mode (#5b9bf0 against white is about 2.8:1, so pair it with an underline). |
| 3 | The unpressed Play button and other `.btn`s have a border at 1.31:1 against the card (#dce1ea on #fff), with a fill of `--bg` (#f5f7fa). The button's outline barely shows (see "30 seconds" in `card1-desk-light.png`). | 1.4.11 Non-text Contrast | Major | Use a border of `--faint` (#8a93a8, about 3.2:1) or darker for `.btn`. |
| 4 | Headings are out of order: card titles are `<h3>`, the same level as their section ("H3 Negation errors", then "H3 Whisper substituted…", `probe2.json` headingTree). Screen reader heading navigation flattens the structure. | 1.3.1 Info and Relationships | Minor | Make card titles `<h4>`. |
| 5 | The "faint shade" for normalized characters is 1.13:1 and carries meaning that is explained nowhere on the card. | 1.4.1 / 1.4.11 | Minor | Explain it on the card, or drop it from the default card view. |

##### Operable

| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 6 | "Click a word to play from it" works only with a mouse: 0 of 4,238 card words can take focus (`probe.json` wordsFocusable). The fixed-length buttons cover the main use, but playing from a chosen word has no keyboard route. | 2.1.1 Keyboard | Major | Make the error words (not every word) focusable buttons with `aria-label="Play from 'would'"`, or add a "▶ From the error" button that starts 2 s before the highlighted word. |
| 7 | "Show N more" removes itself on activation and focus falls to `<body>` (`probe2.json` afterShowMore). | 2.4.3 Focus Order | Major | Move focus to the first newly revealed card's heading. |
| 8 | Tap targets under 24px with no spacing: "Open it in the whole recording" (167x14) placed directly against "Rate this" (50x14) in every card footer. Statistic buttons are 23px tall, and "More about this" is 22px. | 2.5.8 Target Size (Minimum, 2.2) | Major | Pad footer links to at least 24px tall (`display:inline-block; padding:5px 0`), with a gap of 12px or more between them. Give `button.stat` `padding-block: 2px`. |
| 9 | On a phone the controls and the lit words end up far apart (1,479px). A user with low vision who zooms in cannot follow the playback and reach Stop at the same time. | 2.2.2 Pause, Stop, Hide (spirit); usability | Minor | Make the controls sticky with a Stop button while playing. |
| 10 | The floating "↑ Top" button covers content on a phone (`shots\scotus--phone-light-5.png`). | 2.4.11 Focus Not Obscured (2.2), for content under it | Minor | Add bottom padding to the page, and hide the button while it would cover focused content. |
| 11 | There is no skip link and no `<main>` landmark (`probe2.json` landmarks). On a phone the navigation is 203px of 12 links before the content, and a keyboard user has to tab through them all. | 2.4.1 Bypass Blocks | Major | Add `<main id="main">` and a "Skip to content" link. |
| 12 | The checkbox focus ring is the browser default (1px auto), not the site's 2px accent ring. | 2.4.7 Focus Visible | Minor | Add `input:focus-visible` to the shared rule in `tokens.css`. |

##### Understandable

| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 13 | The explanation of "Show normalized text" is in a `title` attribute only (`compare.js` `TIP`, `site.js` `NORMALIZED_TIP`). It can't be reached by touch, keyboard, or most screen readers, and the page tells phone users to "Hover for more". | 3.3.2 Labels or Instructions; 1.4.13 | Critical | Use the existing statistic-box component (a (?) button that opens the same text). It already works on touch and with the keyboard and closes with Esc. |
| 14 | The card key (what yellow means, what clicking a word does) comes after all the cards. | 3.3.2 Labels or Instructions | Major | Put it before the first card (see Copy #1). |
| 15 | Earnings-22: the controls look like the audio buttons on the other pages but play nothing. The "no audio" reason only appears far away. | 3.2.4 Consistent Identification | Minor | Put "Text only (no audio licence)" in the controls row. |

##### Robust

| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 16 | The Play buttons are announced as "16 seconds, toggle button, pressed" inside a group named "Hear" (`probe2.json` btnName). The name does not say "play", and "pressed" before anything plays is misleading. | 4.1.2 Name, Role, Value | Minor | Name: "Play 16 seconds". Use `aria-pressed` only while playing, or switch to a radio group for the length choice plus one Play/Stop button. |

#### Color Contrast Check (things that aren't text; text is already checked before each deploy)

| Element | Foreground | Background | Ratio | Required | Pass? |
|---|---|---|---|---|---|
| Error highlight, light | #ffe066 | #ffffff card | 1.30:1 | 3:1 if it is the only cue | Fail (hue only) |
| Error highlight, light, reference band | #ffe066 | #f5f7fa | 1.21:1 | 3:1 | Fail (hue only) |
| Error highlight, dark | #8a6a00 | #152036 | 3.21:1 | 3:1 | Pass |
| Text on highlight, dark | #ffffff | #8a6a00 | 5.07:1 | 4.5:1 | Pass |
| Spoken word, light | #7fb2f5 | #ffffff | 2.19:1 | 3:1 | Fail |
| Spoken word, dark | #2563d0 | #152036 | 2.92:1 | 3:1 | Borderline fail |
| Normalization shade, light | #ebe7f3 | #f5f7fa | 1.13:1 | 3:1 if meaningful | Fail |
| Play button border | #dce1ea | #ffffff | 1.31:1 | 3:1 | Fail |
| Play button border, dark | #26324a | #152036 | 1.27:1 | 3:1 | Fail |
| Focus ring, light / dark | #1f4e8c / #8db4ee | card | 8.31 / 7.66:1 | 3:1 | Pass |
| Statistic dotted underline | #1f4e8c | #f5f7fa | 7.74:1 | 3:1 | Pass |

#### Keyboard Navigation (first card, Supreme Court page; `probe.json` tabOrder)

| Element | Tab Order | Enter/Space | Escape | Arrow Keys |
|---|---|---|---|---|
| Topic chips (jump links) | 1–5 | Jumps to the section | – | – |
| Statistic "often", "6 in 10" | 6, 8 (each followed by its "The rows counted" link, even while the box is shut) | Pins the box open | Closes | – |
| "Which differences are beyond chance" | 10 | Opens the findings page | – | – |
| "16 seconds" / "30 seconds" | 11–12 | Plays; pressing again stops | Does not stop | – |
| Card checkbox | 13 | Space toggles | – | – |
| "For comparison" summary | 14 | Opens (checked: works) | – | – |
| "Open it in the whole recording", "Rate this" | 15–16 | Opens in a new tab (no warning) | – | – |
| Card words | not reachable | – | – | – |
| "Show 4 more" | after the 4th card | Draws the cards; **focus lost to body** | – | – |

The "The rows counted" link inside a *closed* statistic box still takes a tab stop,
because the box is `hidden` but the link stays focusable after the box has been opened
once. Worth checking: the order above shows a "rows counted" stop right after each
statistic button.

#### Screen Reader

| Element | Announced As | Issue |
|---|---|---|
| Play button | "Hear, group. 16 seconds, toggle button, pressed" | No "play"; "pressed" before playing |
| Highlighted word | "would" (plain text) | That it differs is not announced |
| Deleted words (engine line) | nothing | The gap is invisible to everyone |
| Reference band head | "Reference transcript (“ground truth”) as transcribed by …" | Good |
| Statistic | "23 of 29, button, collapsed", with the description from the tooltip | Good |
| Playing status | "playing… press again to stop" (polite live region) | Fine |

#### Priority Fixes

1. **Make the card's information work without colour or hover:** a non-colour cue and
   hidden text for differing and missing words, and a (?) gloss for "Show normalized text"
   that works on touch and keyboard. This affects screen reader, colour-blind and phone
   users, who otherwise can't read the card's point.
2. **Keyboard and target fixes:** a skip link and `<main>`, focus kept after "Show more",
   24px footer links, and a 3:1 border on `.btn`.
3. **Polish:** `<h4>` card titles, the checkbox focus ring, Play buttons named "Play 16
   seconds", and the "↑ Top" overlap.

---

### Two kinds of fix

**Right whatever the visual style** (structure, wording, size, behaviour):
- Order on each page: hero, cards, scores, "true transcript", extras, how much is done
  (Noah's 20 Oct order). Primary hero button "Hear the mistakes ↓".
- Card key before the first card. A strong highlight for the card's error, a light one for
  the other differences. Gap markers for deletions and a caret for insertions.
- Play/Stop labels with ▶ and ■, sticky controls on a phone, and a fixed slot for the
  playing message.
- A (?) gloss for normalized text that works on touch, and title quotes that match the
  band.
- Card footer rewritten in plain words. 24px footer links. "For comparison" at 14px.
- Skip link, `<main>`, `<h4>` card titles, focus kept after "Show more", input focus
  ring, `.btn` border at 3:1.
- Plain place names instead of recording IDs, normal case in EdAcc titles, Earnings-22's
  "no audio" in the hero.
- `align-content: start` on cards. Drop the "Hours" column or let the table scroll with a
  cue. Fold "How much is done" and the long "What makes a word go wrong" notes behind
  "More about this".

**Matters of visual style** (palette, typefaces, layout):
- Error-type colours on cards (`--e-*`), and moving them away from the engine colours (teal,
  green and purple clash).
- The transcript typeface: Courier Prime is on-theme ("certified transcript") but makes
  15px text wide (about 30 characters per line on a phone). A narrower monospace, or a
  proportional face for the engine line, would fit more per line.
- The dark-mode highlight (#8a6a00) reads as olive-brown, not as a highlighter. A
  slightly brighter amber with dark text (like `--mark-strong` #ffd23f with #1a1300) would
  keep the highlighter feel.
- Hero layout: a more editorial opening, with one large featured card next to the H1 on
  desktop, as the front page's `.feature` layout already does.

---

### Top 10 for your pages (ranked by impact on a newcomer)

1. **Cards first** (Critical). The first Play button is 2,700px down on desktop and 4.6
   screens down on a phone, behind scores and source prose. Reorder to hero, cards, scores
   (Noah's own 20 Oct order) and make the hero button "Hear the mistakes ↓" instead of the
   off-site link.
2. **Make the card's own error stand out** (Critical). One yellow covers both the error
   and every incidental difference: 4 highlights on the first Supreme Court card, 22 on
   Earnings-22's first, about 30 on EdAcc's. Use `--mark-strong` plus an underline for the
   card's error and pale yellow for the rest.
3. **Put the key before the cards** (Critical). What yellow means and that words can be
   clicked is explained only after all 29 cards (y=10957). Put a three-line "How to read a
   card" above the first card.
4. **Don't rely on colour or hover** (Critical, accessibility). Differing words are
   coloured spans with no other cue. The normalized-text help is a `title` tooltip that
   phones can't open ("Hover for more"). Add an underline and hidden text, and a (?) box.
5. **Mark deletions and insertions where they happen** (Moderate). The engine line shows
   no gap where 14 words went missing.
6. **Play controls that read as play controls** (Moderate). "▶ 16 s" and "■ Stop", no
   pre-pressed look, and sticky controls on a phone, where the lit words end 1,479px below
   the buttons.
7. **Normalized text versus titles** (Moderate). The titles quote "wouldn't" and "$200,000";
   the band shows "would not" and "200000 dollars … 5 dollars 1000000". Match the forms,
   and give Noah this evidence on the default.
8. **Plain-word card footers, plain place names and an Earnings-22 "no audio" line**
   (Moderate). Rewrite "Sonnet: opposite, severity 4 of 4", the recording IDs, "dev split",
   and the capitalised EdAcc titles.
9. **Turn on the error-type colours** (Moderate). Every card is the same red whatever its
   type, against the 13 Oct decision. Use `--e-*`, moved away from the teal, green and
   purple engine colours.
10. **Keyboard and target basics** (Moderate). A skip link and `<main>`, focus kept after
    "Show N more", 24px footer links, a 3:1 border on Play buttons, `<h4>` card titles, and
    "↑ Top" no longer covering text on a phone.

---

## Smoothing, findings and models

### Design and UX audit: the "findings" group (smoothing, findings, models)

Reviewer 3 of 4. Pages: `smoothing.html`, `findings.html`, `models.html` on https://asrproject2026.pages.dev, built from
`asr-capstone/tools/site_page/{smoothing,findings,models}.html`, `tools/site_page/site.css`, `site.js`,
`tools/smoothing_page.py`, `tools/findings_page.py`, `tools/models_page.py`.

**Evidence.** The shared screenshots (`shots/smoothing--*`, `shots/findings--*`, `shots/models--*`), plus my own
Playwright runs in Edge (scripts and images in `design_audit/findings_group/`). Those runs covered:

- the deep sections the shared screenshots don't reach;
- phone, 200% zoom (683 px) and dark mode;
- a Tab walk of 30 stops on each page;
- the statistic box on hover, keyboard and tap;
- table widths against their containers;
- a count of charts, audio, `<details>` and buttons after scripts ran.

Raw output is in `findings_group/probe.json`, `probe2.json` and `probe3.json`. Screenshots I took are in
`findings_group/shots/` and named below.

**Headline facts from the probes.**

| | Smoothing | Findings | Models |
|---|---|---|---|
| Words | 6,466 | 3,693 | 5,265 |
| Height: desktop / phone (px) | 17,055 / 36,837 (44 phone screens) | 9,359 / 16,461 (20) | 16,673 / 29,266 (35) |
| Charts (`svg` / `canvas`) | **0** | **0** | **0** |
| Folded sections (`<details>`) | **0** | **0** | **0** |
| Audio | **0 players on 35 example cards** | none | none |
| Section contents bar | **none** (27 headings) | yes (6 links) | partial: the engine names in "At a glance" link down |
| Tables wider than the phone | 4 of 8 | 8 of 8 | 1 (glance, 832 px in 358 px) |
| Lede | 129 words, 10 lines desktop | 13 words | 11 words |
| Nav link size | 15 px | **13 px** (a CSS leak, see Consistency) | 15 px |

---

### Design Critique: Language-model smoothing (`smoothing.html`)

#### Overall Impression
The page asks one good, concrete question: does a big language model tidy what people said? It also has the
best material on the site for answering it. The 35 example cards ("dictating" vs "dictators", "mens rea" vs
"mensreo") show the idea in five seconds.

The trouble is the order. The cards start 9.5 phone screens down and then run for 32 screens (73% of the page).
Before them come a 129-word lede, a confound box, seven tables and a method paragraph. A newcomer leaves before the
payoff, and anyone who reaches the cards has no way to jump between them.

#### Usability
| Finding | Severity | Recommendation |
|---|---|---|
| **No way to navigate 44 phone screens.** 27 headings, no contents bar, no folds. The only aid is "↑ Top". The findings page already has a contents bar (`nav.toc`), but this page doesn't use it. | Critical | Reuse the findings `nav.toc` under the lede: The engines · Read this first · How often · What the judge said · Examples · Limits. On desktop, make it sticky at the top. On phone, put it in a `<details>` labelled "On this page". |
| **The payoff comes last.** The first card is at 5,431 px on desktop and 8,025 px on phone (`s-examples-1.png`). This goes against the "open with the finding" decision (19 Oct). | Critical | Directly under the lede, show **two cards**: one "the language model recovered it" (e.g. *dictating / dictators*) and one "the language model overrode it". Then add the line "35 more examples below ↓". Show first, then tell. |
| **35 cards in one unbroken run**, 4 data sets × A/B, plus 7 in list C (`s-C-list.png`). | Critical | Add a data-set switcher (Supreme Court · EdAcc · CORAAL · Earnings-22) that shows **2 A and 2 B cards** for the chosen set, with a "Show all 9" button. Move list C into a fold: "Places where only Parakeet differs (7)". The page drops from about 44 to about 15 phone screens. |
| **"Places to listen to" with nothing to press.** No card has audio (`card_buttons: 0`), but heading C promises listening, and Limits says "None of these cards has been checked by ear yet." Every other card on the site has a clip. | Moderate | The whole-recording explorer already takes deep links (`#r-<set>-<seconds>-<id>`, `tools/explorer_page/explorer.js:17`). Cheapest fix: a "Listen at 20:39 ↗" link on `.card-where`. Better: the standard clip button, with its real length in seconds. |
| **Seven tables before any picture.** Tables A and B (spots per 1,000 words, 5 engines × 4 sets) are the page's main comparison, and they're shown as bare numbers. | Moderate | One chart: for each engine, paired dots for "recovered" (A) and "overrode" (B) on each data set. Put the two tables behind "Show the numbers". The five judge tables can each become a single stacked bar (literal / smoothed / other / matches). |
| **The A / B / C letters must be held in memory** across 13,000 px. Headings reuse them at three levels: "A: Parakeet differs…", "A: the language model recovered it", and the H4s under each data set. | Moderate | Drop the letters from headings and keep the short names: "Recovered", "Overrode", "Parakeet alone". Give each a small coloured tag that is the same in the tables, the judge section and the cards. |
| **Sortable headers no one can see.** The 5-row tables have sort buttons in their headers. The buttons have no icon, use muted text, and are 21 px tall. | Minor | Remove sorting from tables of 6 rows or fewer. Elsewhere, add a ↕ icon and make the hit area at least 24 px. |
| The floating "↑ Top" button (64×40) covers table cells and body text on phone (`smoothing--phone-light-2/3/5.png`). | Minor | Add `padding-bottom: 56px` to `main` on phone, or shrink the button to an icon of at least 44 px placed in the bottom-right margin. |

#### Visual Hierarchy
- **What draws the eye first.** The H1, then a 10-line block of 19 px muted serif (the lede). That block is the
  second-largest text on the page and also the longest paragraph. The decision says one headline sentence in
  larger type; this is a whole paragraph in larger type.
- **Reading flow.** The eye goes lede → a big gap → "The engines" → table → a **red-bordered box**
  ("Read this first", `.confound`). The red box is the loudest thing above the fold on screen 2, so a caveat
  outranks the finding.
- **Emphasis.** The cards are the strongest visual element, but they arrive late. The tables are all one
  weight, so nothing says which number matters.

#### Consistency
| Element | Issue | Recommendation |
|---|---|---|
| Highlighter in the cards | **The correct version gets the same yellow as the error.** In `s-examples-1.png`, "dictating" in the reference, "dictators," from Parakeet and "dictating," from Qwen3 are all yellow. Elsewhere on the site, yellow means "differs from the record" (`tokens.css` `--mark`). A newcomer can't tell which engine was wrong without reading the note. | Keep yellow for versions that **differ** from the reference. Mark the reference spot with an outline or underline only. Show a version that **matches** with no fill and a small "matches" tick. |
| Red left rule on every card (`.failure-card`) | Red (`--diff`) means "differs from the record". Here it borders cards where one engine got it right. | On this page, use a neutral rule, or the colour of the engine the card is about. |
| Heading fonts | H3 "Supreme Court" is a 22 px serif, and the H4 under it is 15 px bold sans. The judge section's H3s are serif. Readers don't feel any clear levels. | One rule site-wide: H2 serif, H3 sans semibold, H4 not used. |
| "Text side" | A label this page coins ("This page calls the second part the text side"). It is a softened stand-in for the term of art. | Use the term of art with a gloss: "decoder (the part that writes the words)". Use "language model" where that is what is meant. |

#### Accessibility
- **Colour contrast.** Text passes the automated check. Two non-text items fail; see the audit below
  ("nothing here" 1.85:1, the highlighter edge 1.3:1).
- **Touch targets.** Sort buttons are 21 px. Statistic buttons are 26–29 px (good).
- **Text readability.** Body text is 15 px. The median line is 65 characters, which is good. But the lede is
  19 px muted serif across 10 lines, and the source lines are 12 px monospace file paths.

#### What Works Well
- **The cards are excellent teaching material.** Each has a reference block marked "Reference transcript
  ('ground truth')" and named for its transcriber, then "What the engines wrote", then "Claude Sonnet's reason".
  That is a clear three-step story. Keep this card exactly as it is, apart from the highlight rule above.
- **The "Read this first" confound box** is honest and well written. It just needs to sit lower, or be folded
  to its first sentence.
- **Statistics in sentences** (`button.stat`) are real buttons with `aria-expanded` and `aria-describedby` and a
  visible 2 px focus ring. Tab moves into the box's link, and the box opens above the line
  (`smoothing-stat-hover.png`).
- Desktop line length is good: median 65 characters.

#### Priority Recommendations
1. **Examples first, then fold.** Two cards under the lede, a data-set switcher showing 2+2 cards with "Show
   all", and list C folded. This turns 44 phone screens into about 15.
2. **A contents bar** (the same component as findings), sticky on desktop and folded on phone.
3. **A one-sentence lede**, the highlight fix, and one chart in place of tables A and B.

---

### Design Critique: Findings (`findings.html`)

#### Overall Impression
The page has the right structure: each finding is one bold sentence, then detail, then a table, then sources. The
contents bar works, and section intros ("Which engine is most accurate, and which errors each one makes") are
good plain signposts.

But there are **no charts at all** (0 `svg`/`canvas`). Every comparison is a comma list inside a table cell, and
the key statistical idea, "within chance", is defined once in a jargon sentence at the top and then shown only as
a bare phrase in a column with no header. A newcomer can't *see* that Earnings-22's 0.78-point lead "might be
luck" while CORAAL's 0.45-point lead "is not".

#### Usability
| Finding | Severity | Recommendation |
|---|---|---|
| **"Within chance" can't be followed by a newcomer.** It is defined once, in the intro: "the gap comes with a 95% range from resampling recordings; a range that includes zero is called 'within chance'." Then it appears in the tables as `0.78 points (-0.01 to 1.34)` / `within chance` (`findings--desktop-light-2.png`). The reader has to remember the definition, spot the minus sign, and know what "resampling" means. | Critical | (a) **One chart per finding**: a dot for the gap with a horizontal bar for its 95% range, and a vertical line at zero. When the bar crosses zero, draw it grey and label it "could be luck"; otherwise draw it solid and label it "real gap". A newcomer gets this in two seconds. (b) Gloss the term where it first appears in each finding, using the existing statistic box or a term box (copy table #4). |
| **No chart anywhere**, despite the site's own rule of "one clear chart rather than several styled ones". The word error rate cell packs 4–6 engines into one string ("Qwen3 10.97%, Parakeet 12.79%, Nemotron 12.83%, Whisper 13.93%, Canary 15.46%, Granite 17.87%"), so rows can't be compared by eye. | Critical | For the first finding, use a dot plot: one row per data set, one dot per engine in its site colour (`--qwen3`, `--whisper`… already in `tokens.css`), with the range bar on the leader's gap. Keep the table behind "Show the numbers". Use the same chart pattern for the reversal and garbled findings. |
| **Headlines are 25–45-word compound sentences** with two semicolons. For example: "Qwen3 has the lowest word error rate on 3 of the four data sets; on CORAAL Nemotron does, but only under our 'hm' rule; on Earnings-22 Parakeet is within chance of it." The bold 24 px type makes this 3–4 heavy lines (`findings--desktop-light-1.png`). | Moderate | One plain claim per headline. Move the exceptions into the first detail line (copy table #5–#7). This needs a fact-check pass afterwards, because the wording changes. |
| **The opening is method, not finding.** Under the lede comes a 78-word paragraph about build-time computation, the literature table's date, resampling and fact-check rows (`findings-phone-top.png`). On phone, the first finding starts on screen 2. | Moderate | Replace the paragraph with an **"In short" list of 3 findings**, each a link to its section. Fold the method paragraph into a "How to read this page" `<details>` that also explains "within chance". |
| **The provenance lines are loud and cryptic.** For example: "Fact-checked: site-14 **(was wrong, corrected here)**, site-16 **(was wrong, corrected here)**", in red bold, after nearly every finding. Next to it are monospace paths such as `findings/judge/answers-claude-sonnet-5-5-full-v1.csv`. To a newcomer, red "was wrong" reads as "this finding is wrong". | Moderate | Collapse them into one quiet line: "Sources and fact-checks (8) ▸", which opens a `<details>` holding the IDs, verdicts and file paths. In the open fold, show the verdicts in neutral ink; red is for errors in transcripts. |
| **The literature table is broken on phone.** It is 602 px wide in a 358 px box, and the visible cells leave large blank areas because the clipped columns are much longer (`f-phone-literature.png`). It takes 8 of the page's 20 phone screens. | Moderate | Below 600 px, show each study as a card: **Study** (bold) / What they found / What we see / How comparable / **So:** "we see it weaker". Lead with the "So" verdict as a coloured tag. |
| Column headers like "Written only once: lead of the lowest keeper over the next (95% range)", and cells like "Whisper +12,808 over Parakeet (+11,887 to +13,645)", give no unit. | Moderate | Header: "Whisper's lead in repeats dropped (95% range)"; unit in the cell: "12,808 more repeats dropped than Parakeet". |
| "The big picture" is a heading followed by a link, "Open the big picture →". The label doesn't say where it goes. | Minor | "See all four data sets side by side →". |

#### Visual Hierarchy
- **What draws the eye first.** The H1 "Findings", then the bold 24 px sans headlines. That is the right
  emphasis, but their length makes them read as paragraphs.
- **Reading flow.** Headline → muted 15 px detail → table → red provenance. The red is the only colour on the
  page, so the eye jumps to "was wrong" (`findings--desktop-light-3.png`, `findings-dark-table.png`).
- **Emphasis.** The "beyond chance / within chance" verdict is the most important cell in each table. It sits in
  the last column, with no header, in plain 14 px. Move it next to the gap and style it as a tag.

#### Consistency
| Element | Issue | Recommendation |
|---|---|---|
| Top navigation | **The nav is 13 px here and 15 px on every other page.** The page CSS rule `.links { font-size: 13px; … }` in `tools/site_page/findings.html` line 18 was written for each finding's link row. It also matches `<span class="links">`, which `siteNav()` creates. So the shared nav shrinks, fits on one row, and loses tap height (21 px). | Rename the page class to `.finding-links`, or scope it as `.finding .links`. |
| Table text | Tables are 14 px with 13 px headers; detail text is 15 px; the provenance line is 13 px. | Use one table style on all three pages (smoothing uses the `sortable` widget, findings and models use bare tables). |
| Empty header cells | 3 tables have a blank `<th>` over the chance verdict. | Name it "Real gap or luck?" or "Chance test". |

#### Accessibility
- **Colour contrast.** Text passes. The red "was wrong" carries meaning by colour, but the words carry it too,
  so it is fine on that count.
- **Touch targets.** 40 of 43 targets are under 24 px on phone, mostly the shrunken 13 px nav and the "The rows
  behind it (CSV)" links.
- **Text readability.** The paragraph median is 87 characters and the maximum 173; the provenance lines run the
  full 1,120 px width. Cap them at the same `--measure` as the body.

#### What Works Well
- **The one-finding, one-sentence, one-table pattern** is the right skeleton, and the headline → detail →
  evidence order is good practice.
- **The contents bar** (`nav.toc`) is clear and should be reused on smoothing and models.
- **Honesty is built into the structure**: every finding has its rows, its sources and its checks. Fold this;
  don't lose it.
- The statistic box works by tap on phone, opens above the line, and has a visible "The rows counted" link
  (`findings-phone-stat-tap.png`).

#### Priority Recommendations
1. **One chart per comparison finding**, showing the 95% range against zero, labelled "real gap" or "could be
   luck", in engine colours. Tables go behind "Show the numbers".
2. **Gloss "within chance" where it is used**, and replace the method paragraph with an "In short" list plus a
   folded "How to read this page".
3. **Fold the provenance lines** and fix the `.links` CSS leak.

---

### Design Critique: The models (`models.html`)

#### Overall Impression
It's a careful reference page, and every claim has a source. As a thing to scan, though, it's a wall: an 8-column
table whose rows are 3–6 lines tall, then about 600 words of quoted "philosophies", then eight identical blocks.
Each block is an 11-row spec table, quoted blockquotes with raw arXiv URLs, and a benchmark list.

A newcomer who wants "what's the difference between Whisper and Parakeet?" has no one-line answer anywhere. The
jargon (transducer, LoRA, mixture of experts, pseudo-labelled, 65,536-token context, AuT encoder, LID) is never
explained.

#### Usability
| Finding | Severity | Recommendation |
|---|---|---|
| **There is no one-line takeaway per engine.** The "Design" cells are 20–50 words, for example "Transducer: a large audio encoder plus a very small next-token network; it steps through the audio and writes a token or moves on. TDT also predicts…" (`models--desktop-light-1/2.png`). | Critical | Add a short "In one line" for each engine, in plain words, as the first thing in its row and its section. For example: "Whisper: OpenAI's widely used engine, trained on web captions." Keep the long design text in the section below. |
| **"At a glance" is not glanceable.** It has 8 columns and a minimum width of 52 rem. On phone you see 2.5 columns, and the Design column is clipped mid-word with no scroll cue (`models--phone-light-2.png`). | Moderate | Cut it to Engine (with a colour dot) · Maker · Size · Kind (one or two words: "Transducer", "Encoder-decoder", "Audio + language model") · Used on (data-set chips). Move release date, licence and audio limit into each engine's section. On phone, make the Engine column sticky. |
| **The jargon is never glossed**: transducer, encoder-decoder, LoRA, mixture of experts, pseudo-labels, token, LID, parameters (M/B). | Moderate | Add a "Words used on this page" `<details>` under the lede with 8–10 one-line glosses, and link each first use to it. Keep the terms of art. |
| **The spec tables are cramped on phone.** The label column is fixed at `width: 11rem` (`.model th`), which leaves about 170 px for values. "Trained on" wraps to 16 lines (`m-phone-qwen.png`). | Moderate | Below 600 px, stack the label above the value (`display: block` on `th, td`). |
| **The source links are raw URLs**, e.g. "https://arxiv.org/abs/2601.21337 (section 1)", in 12 px text and 14 px tall. 88 of 109 targets are under 24 px. | Moderate | Link text should name the source, as in "Qwen3-ASR report, §1". Make the hit area at least 24 px (`display: inline-block; padding: 4px 0`). |
| **Eight identical blocks with no way to compare.** Scrolling from Qwen3 to Nemotron means passing 5,000 px of quotes. | Moderate | Collapse each engine's three quote groups ("What the makers say it is for", "…about hallucination and limits", "Benchmarks…") into `<details>`, leaving one design line and the spec table visible. The page drops from 35 to about 12 phone screens. |
| "The philosophies, in the makers' words" is 4 dense paragraphs of about 150 words with nested quotes (`models--desktop-light-3.png`). | Minor | Start each paragraph with its bold one-liner, which already exists ("Whisper: learn from the internet, as it is."), and fold the quotes beneath. |

#### Visual Hierarchy
- **What draws the eye first.** The H1, then the 8-column table. That's right in principle, but the table is too
  dense to read at a glance.
- **Reading flow.** The H2s alternate between Libre Caslon serif ("At a glance", "Where the sources disagree") and
  700-weight Public Sans (each engine name, `.model h2`). They look like two different kinds of heading at the
  same level.
- **Emphasis.** The engines' site colours (`--qwen3` teal, `--whisper` amber, `--parakeet` violet…) are used on
  every card elsewhere and appear nowhere here. That is a missed link between "the engine on this card" and "what
  that engine is".

#### Consistency
| Element | Issue | Recommendation |
|---|---|---|
| H2 style | The engine H2s are bold sans 26 px; the other H2s are serif 32 px. | Keep the serif for all H2s, or demote the engine names to a styled H3 inside an "Engines" H2. |
| Engine colour | Not used on this page. | Add a colour dot before each engine name in the glance table and section headings, the same `.compare-who` dot as on the cards. |
| "Where the sources disagree" list | It has no `max-width`, so lines run about 170 characters (`m-disagree.png`; the measured maximum is 155). | Wrap it in `.philosophy`, or give the list `max-width: var(--measure)`. |

#### Accessibility
- **Colour contrast.** Text passes.
- **Touch targets.** 88 of 109 are under 24 px on desktop and 63 on phone, mostly the 14 px-tall source URLs.
- **Text readability.** The median line is 93 characters, above the comfortable 60–75. The spec values are 14 px.

#### What Works Well
- **Sourcing discipline.** "Not stated" is shown, not hidden, and the "Where the sources disagree" section is a
  model of honest reference writing.
- **The anchor links from the glance table to each engine's section** are a good way in. Keep them, and add "Back
  to the table" at the end of each section.
- **The per-engine meta line** ("Alibaba (Qwen team) · released 2026-01-29 · `Qwen/Qwen3-ASR-1.7B-hf` · used here on…")
  is compact and scannable. More of the page should look like this.

#### Priority Recommendations
1. **An "In one line" summary per engine**, plus a trimmed glance table with engine colour dots.
2. **Fold the quote groups** in each engine section, and stack the spec tables on phone.
3. **A glossary fold** for the terms of art.

---

### UX Copy: findings group (the 18 most important rewrites)

The terms of art are kept, with a gloss added. Any rewrite that changes a claim's wording needs Noah's fact-check
pass again.

| # | Where | Current | Recommended | Why |
|---|---|---|---|---|
| 1 | Smoothing lede (`.lede`) | "Five of these six engines write their words with a text side many times larger than Parakeet's; three of them are built on a large language model… The data cannot show that the language model is the cause." (129 words) | **"Engines built on a large language model more often write tidier text than the speaker said, while Parakeet, with a small one, more often writes a sound-alike, but this text-only check can't prove the language model is the cause."** The rest moves into smaller detail text. | The decision is one headline sentence in large type. |
| 2 | Smoothing H2 | "How often each direction happens" | "How often each engine recovers or overrides a word" | "Direction" is undefined at that point. |
| 3 | Smoothing H3s | "A: Parakeet differs, this engine matches the reference (spots per 1,000 reference words)" | "Recovered: Parakeet got it wrong, this engine got it right" + caption "per 1,000 words of the reference" | Drops the letter code; the unit becomes a caption. |
| 4 | Findings, first use per finding | "within chance" (bare) | "within chance" with a dotted gloss: **"The gap is smaller than the wobble we'd see from a different pick of recordings, so it could be luck."** | Glosses the term of art where it's used. |
| 5 | Findings intro | "Where two engines are compared, the gap comes with a 95% range from resampling recordings; a range that includes zero is called 'within chance'." | "Every gap between two engines comes with a 95% range: the spread we'd expect if we had picked a different set of recordings. If that range includes zero, the gap could be luck, and we call it **within chance**." | "Resampling" is jargon; this states the idea. |
| 6 | Findings H3 (engines) | "Qwen3 has the lowest word error rate on 3 of the four data sets; on CORAAL Nemotron does, but only under our 'hm' rule; on Earnings-22 Parakeet is within chance of it." | **"Qwen3 makes the fewest word errors on most data sets."** Detail: "On CORAAL, Nemotron is lower, but only because of how we count 'hm'. On Earnings-22, Parakeet is within chance of Qwen3." | One claim per headline. |
| 7 | Findings H3 (philosophies) | "Of the four engines that ran on every data set, Whisper keeps the fewest repeated words on each one (6 to 46%, against 43 to 75% for the others, beyond chance on each): it tidies speech more than the others." | **"Whisper tidies speech the most: it drops repeated words ('I, I think') that the other engines keep."** Numbers go in the detail. | 45 words cut to 15; the example does the explaining. |
| 8 | Findings table header | "" (empty) | "Real gap or luck?", with cells "Real gap" / "Could be luck (within chance)" | Empty headers fail screen readers and newcomers. |
| 9 | Findings table header | "Lead of the best over the next (95% range)" | "How far ahead the best is (95% range)" | Plainer. |
| 10 | Findings provenance | "Fact-checked: site-14 (was wrong, corrected here), site-16 (was wrong, corrected here), paper-10 (holds)…" | Collapsed: **"Checked against the data: 8 fact-checks ▸"**. Inside: "site-14: the first draft was wrong; this page shows the corrected number." | Red "was wrong" reads as "this finding is wrong". |
| 11 | Findings, "The big picture" link | "Open the big picture →" | "See all four data sets side by side →" | Says where it goes. |
| 12 | Findings literature "So" column | "we see it weaker" / "not comparable" | Tags: "Same, weaker here" / "Not seen here" / "Can't compare" | Scannable verdicts. |
| 13 | Models lede | "The speech-recognition engines in this study, as their makers describe them." | "The eight speech-to-text engines we tested: what each is, who made it, and what its makers claim." | Says what you'll get. |
| 14 | Models glance "Design" (Parakeet) | "Transducer: a large audio encoder plus a very small next-token network; it steps through the audio and writes a token or moves on…" | Glance cell: **"Transducer: writes as it listens, with a tiny language model."** The full text moves to the section. | Glanceable. |
| 15 | Models source links | "https://arxiv.org/abs/2601.21337 (section 1)" | "Qwen3-ASR technical report, §1" | Link text should name the destination. |
| 16 | Statistic box text (all pages) | "…Counted from findings/judge/full-v1.csv and answers-claude-sonnet-5-5-full-v1.csv. The rows counted." | "…Counted from the AI judge's answers. **See the rows (CSV)**" | File paths are developer-facing; the link already provides them. |
| 17 | Smoothing example intro | "These are chosen by a rule in the code, so the page rebuilds the same way; 6 that the rule picked were then read and taken out, each with a reason. The rule: …" (80 words) | Visible: **"Clear cases picked by a fixed rule, not typical ones. None has been checked by ear yet."** The rule goes in a "How these were chosen" fold. | Puts the caveat in front of the reader and folds the method. |
| 18 | Smoothing C heading | "C: Parakeet alone against the reference (places to listen to)" | "Parakeet alone: did the transcriber leave something out? Listen and decide" (with a Listen link per card) | Matches the promise to an action. |

**Localization notes.** Avoid "wobble" and "luck" if the site is ever translated; "could be chance" is the safer
fallback. Keep the numbers out of headings so translations don't break the sentence order.

---

### Accessibility Audit: smoothing, findings, models
**Standard:** WCAG 2.1 AA (plus 2.2's 2.5.8) | **Date:** 2026-11-14

#### Summary
**Issues found:** 12 | **Critical:** 2 | **Major:** 6 | **Minor:** 4

#### Findings

##### Perceivable
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 1 | **The "nothing here" placeholder text fails contrast.** It is generated by `.failure-card mark:empty::before` (`site.css` line 69–70) in `--gap` `#b6bfcd` on white, which is **1.85:1** at 12 px (dark: `#4f5b73` on `#152036`, **2.38:1**). Pseudo-element text is often skipped by automated checks, which is likely why the pre-deploy check passed it. It marks an omission, the very thing the card is about (`s-C-list.png`). | 1.4.3 Contrast | Critical | Use `--muted` for the text and keep the dashed border in `--gap`, or put the text on `--norm`. Aim for at least 4.5:1. |
| 2 | **The highlighter is the only cue for the error spot, and its edge is 1.3:1 against the white card** (`#ffe066` on `#fff`; 1.21:1 on the reference's `#f5f7fa` block). In dark mode it is 3.21:1, which is fine. | 1.4.11 Non-text contrast | Major | Keep the yellow (it's a decision). Add `box-shadow: inset 0 -2px 0 #b38600` (an amber underline) in light mode so the marker reaches 3:1, and so it still shows on low-quality screens and when printed. |
| 3 | **Tables carry the findings with blank header cells** (3 on findings) and no caption on the bare tables. The `sortable` widget gives an `sr-only` caption; findings and models tables have none. | 1.3.1 Info and relationships | Major | Name every `<th>` and add `<caption>` (visible or `sr-only`) with the finding headline. |
| 4 | Charts are absent, so there is no alt-text issue. When charts are added, each needs a text alternative (the table behind "Show the numbers" serves as one if it is linked by `aria-describedby`). | 1.1.1 | (future) | Plan for this. |
| 5 | Meaning by colour: the card's left rule is red (`--diff`) on cards where the engine matched, and the "was wrong" verdicts are red. Words carry the meaning in both cases. | 1.4.1 Use of colour | Minor | No change is needed for compliance; see the consistency notes. |

##### Operable
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 6 | **No skip link.** On all three pages the first 17 Tab stops are the site name, 12 nav links and 4 "Whole recordings" links before any content (`probe2.json` `*_focus`). On smoothing, a keyboard user then has 19 more stops to reach the examples, with no contents bar. | 2.4.1 Bypass blocks (A) | Critical | Add `<a class="skip" href="#main">Skip to content</a>` as the first element, visible on focus, in the shared `siteNav()` (`site.js`). |
| 7 | **Scrollable tables can't be reached by keyboard in Safari or Firefox.** `.find-table`, `.glance`, `.table-wrap` and `.specs` are `overflow-x: auto` without `tabindex`. 8 of 8 findings tables overflow on phone. | 2.1.1 Keyboard | Major | Add `tabindex="0" role="region" aria-label="<table name>"` to each scroll wrapper, plus a right-edge fade as a visual scroll cue. |
| 8 | **Target size.** Findings phone: 40 of 43 targets under 24 px (the 13 px nav is 21 px tall; "The rows behind it (CSV)"). Models: source links are 14 px tall and stand on their own lines, so the inline exception doesn't apply. Smoothing: sort buttons are 21 px. | 2.5.8 Target size (2.2 AA) / 2.5.5 (AAA, the plugin's 44 px) | Major | Fix the `.links` leak (nav back to 15 px). Give block-level links and buttons at least 24 px of height (`padding-block: 3px`). The nav likely passes 2.5.8 by its spacing exception, but is far below 44 px. |
| 9 | Focus is **visible and consistent**: a 2 px solid `--accent` outline (7.7:1 light, 8.5:1 dark). The order is logical, and Tab from a statistic moves into its box's link while the box is open. | 2.4.7 / 2.4.3 | Pass | Keep. |
| 10 | The floating "↑ Top" button covers content on phone. It's not a trap, but it hides table cells and text under it. | 2.4.11 Focus not obscured (2.2) is close | Minor | Add bottom padding to `main`, or hide the button while a table is in view. |

##### Understandable
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 11 | Unexplained jargon on models (LoRA, mixture of experts, pseudo-label, LID, token context) and findings ("resampling recordings", "95% range"). | 3.1.3 Unusual words (AAA, advisory) | Major (for this audience) | A glossary `<details>` and inline glosses (copy #4, #5, #14). |

##### Robust
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 12 | **The statistic box is `role="tooltip"` but contains a link** ("The rows counted"). A tooltip must not hold interactive content, and some screen readers won't let users reach it. The button also has `aria-describedby` but no `aria-controls`. | 4.1.2 Name, role, value | Major | Drop `role="tooltip"` and treat it as a disclosure: the button gets `aria-controls` plus `aria-expanded` (already there), and the box gets `role="group"` with an `aria-label`. Escape should close it and return focus. |

#### Color Contrast Check (non-text and missed text only; body text is already checked before deploy)
| Element | Foreground | Background | Ratio | Required | Pass? |
|---|---|---|---|---|---|
| "nothing here" placeholder text, light | #b6bfcd | #ffffff | 1.85:1 | 4.5:1 | No |
| "nothing here" placeholder text, dark | #4f5b73 | #152036 | 2.38:1 | 4.5:1 | No |
| Highlighter fill vs card, light | #ffe066 | #ffffff | 1.30:1 | 3:1 (as the indicator) | No |
| Highlighter fill vs reference block, light | #ffe066 | #f5f7fa | 1.21:1 | 3:1 | No |
| Highlighter fill vs card, dark | #8a6a00 | #152036 | 3.21:1 | 3:1 | Yes |
| Focus ring, light / dark | #1f4e8c / #8db4ee | #f5f7fa / #0d1626 | 7.74 / 8.53:1 | 3:1 | Yes |
| Statistic dotted underline | #1f4e8c | #f5f7fa | 7.74:1 | 3:1 | Yes |
| Table rules (decorative) | #dce1ea | #f5f7fa | 1.22:1 | n/a | n/a (decorative) |
| "↑ Top" button vs page, light | #ffffff | #f5f7fa | 1.07:1 | 3:1 for its edge | Borderline: it relies on a shadow; add a 1 px `--rule` border |

#### Keyboard Navigation
| Element | Tab Order | Enter/Space | Escape | Arrow Keys |
|---|---|---|---|---|
| Site nav (17 links) | First, with no skip link | Follows | n/a | n/a |
| Findings contents bar | After the nav, before content | Jumps to section | n/a | n/a |
| Statistic button | In reading order | Opens the box above | Not verified, should close | n/a |
| Link inside the statistic box | Right after its button | Opens the CSV | n/a | n/a |
| Sort header buttons (smoothing) | In order | Sorts, sets `aria-sort` | n/a | n/a |
| Scrolling table regions | **Not focusable** | n/a | n/a | Can't scroll without a mouse (Safari/Firefox) |

#### Screen Reader
| Element | Announced As | Issue |
|---|---|---|
| Statistic, e.g. "three" | "three, button, collapsed" plus the description | Good. But the description is a tooltip holding a link (#12). |
| Findings chance column | "beyond chance", with no column header | Empty `<th>` (#3). |
| Models source link | "h t t p s colon slash slash arxiv…" | Raw URL as link text (copy #15). |
| Smoothing card "nothing here" | Generated `::before` content, read inconsistently | Put real text in the DOM (`<span class="sr-only">nothing written here</span>`). |

#### Priority Fixes
1. **Skip link**: affects every keyboard and screen-reader user on every page.
2. **"Nothing here" contrast, and the highlighter edge**: affects low-vision readers on the exact thing each card is showing.
3. **Focusable scroll regions, named headers and table captions**: so the findings tables can be reached and understood.
4. **The statistic box role** (tooltip → disclosure), and target heights.

---

### Which fixes hold whatever the visual style, and which are matters of style

**Right whatever the style (do these regardless of any redesign):**
- Smoothing: examples first; a data-set switcher with "Show all"; list C folded; a contents bar; a one-sentence lede.
- Smoothing cards: yellow only on versions that differ; a "matches" style for correct versions; a Listen link or clip per card.
- Findings: one range-against-zero chart per comparison finding; "within chance" glossed where used; short headlines; no empty headers.
- Findings: the provenance and fact-check lines folded into "Sources and fact-checks (n)".
- Findings: the `.links` → `.finding-links` CSS fix, which puts the nav back to 15 px.
- Models: a one-line summary per engine; a trimmed glance table; quote groups folded; specs stacked on phone; a glossary fold; named source links.
- Phone tables: stacked cards (literature, glance) or a sticky first column, plus a scroll fade and `tabindex` regions.
- Accessibility: a skip link; "nothing here" contrast; the highlighter edge; the statistic box role; target heights; bottom padding for the Top button.
- Line length: cap the provenance lines and the "Where the sources disagree" list at `--measure`.

**Matters of visual style (for the redesign to decide):**
- The serif/sans heading mix. Pick one H2 face; the models engine H2s currently differ.
- Whether the red "Read this first" box stays red, or becomes a neutral "Caveat" panel.
- The engine colour dots on models and in the charts. Recommended, but the palette is a style choice.
- The chart styling (dot plot vs bars), as long as there is one clear chart per finding.
- Card left-rule colour on the smoothing page: neutral or engine-coloured.

---

### Top 10 for your pages (ranked by impact on a newcomer)

1. **Smoothing: put the examples first and fold the rest.** Two cards under the lede, a data-set switcher showing
   2+2 cards with "Show all", and list C folded. That takes the page from 44 phone screens to about 15, and the
   cards are currently 73% of it.
2. **Findings: one chart per comparison** showing the 95% range against a zero line, labelled "real gap" or
   "could be luck", in engine colours. There are no charts on any of the three pages today.
3. **Gloss "within chance" where it is used**, and replace the 78-word method intro with an "In short" list of 3
   findings plus a folded "How to read this page".
4. **Smoothing: a contents bar** (reuse findings' `nav.toc`), sticky on desktop and folded on phone. Add a skip
   link on all pages; today there are 17 Tab stops before any content.
5. **Shorten the headlines** to one claim each. The smoothing lede goes from 129 words to one sentence; the
   findings H3s go from 25–45 words to about 10–15, with the exceptions moved to the detail. Re-check the facts
   afterwards.
6. **Smoothing cards: yellow only where an engine differs.** Today the correct "dictating" is highlighted the same
   as the wrong "dictators". Add a Listen link per card; the explorer already takes `#r-<set>-<seconds>-<id>`
   links, and heading C promises "places to listen to".
7. **Models: a one-line plain summary per engine**, a 5-column glance table with engine colour dots, quote groups
   folded, and a glossary fold for transducer, LoRA, mixture of experts and the like.
8. **Phone tables:** the findings literature table becomes stacked cards (it now leaves large blank areas over 8
   screens), the models glance table gets a sticky first column, and every scroll wrapper gets `tabindex="0"` and
   a fade cue.
9. **Fold the provenance lines on findings.** The red "(was wrong, corrected here)" and monospace file paths go
   into a quiet "Sources and fact-checks (n) ▸" fold. Statistic boxes should say "the AI judge's answers", not
   `answers-claude-sonnet-5-5-full-v1.csv`.
10. **Small fixes that are clearly bugs:**
    - The `.links` CSS leak shrinks the findings nav to 13 px (`tools/site_page/findings.html:18`).
    - The "nothing here" placeholder is 1.85:1 (`site.css:69-70`).
    - The highlighter edge is 1.3:1 in light mode.
    - The statistic box is `role="tooltip"` but contains a link.
    - Three findings tables have empty header cells.
    - The floating Top button covers content on phone.

---

## The tools: search the data, whole-recording player, rating, account

### Design and UX audit: the tool pages

**Pages:** `data.html` (Search the data), `recordings/scotus/` (the recordings list and the whole-recording player), `rate.html` (signed out), `account.html` (signed out, nothing submitted).
**Reviewer group:** tools. **Date:** 14 Nov 2026.
**Evidence:** the brief's screenshots in `design_audit\shots\` (prefixes `data--`, `recordings_scotus--`, `rate--`, `account--`), plus my own Playwright runs (Edge) in `design_audit\tools\`. My screenshots are in `design_audit\tools\img\`. Tab-order logs are `img\*-tabs.json`, and the scripts are `probe*.py`. I played audio for at most 4 seconds. I did not sign in or submit any form. The error messages below come from reading `public\js\backend.js`, `account.js` and `rate.js`.

Severity scale: **Critical** means a newcomer is blocked or lost. **Moderate** means they can get through, but with friction or confusion. **Minor** is polish.

---

### Design Critique: Search the data (`data.html`)

#### Overall Impression
The page has the site's best raw material: 3,508 serious errors, each with a Play button. But a newcomer cannot see the two things that make a row interesting, what was said and what the engine wrote. Both columns are hidden off to the right of a box half the width of the screen. The page opens with about 150 words of dense method prose before the search box, so on first sight it looks like a database admin screen.

#### Usability
| Finding | Severity | Recommendation |
|---|---|---|
| **The words are hidden.** The table is 1,772 px wide inside a 638 px scroll box (measured). The visible columns are `corpus, recording, engine, kind, subkind`, which are all codes. `record` and `engine_wrote` (what was said / what the engine wrote) are the 9th and 10th columns, off screen. The horizontal scrollbar sits at the bottom of 50 rows, thousands of pixels down. When you press Play (`img\data-after-play.png`) you hear 17 s of audio and see only "coraal · DCA_se2_ag1_f_02_1 · Whisper · meaning · word". Proof that the words exist: `img\data-scrolled-right.png`. | Critical | Put the reference words and the engine's words directly after Play/Open, as the 3rd and 4th columns, in 15–16 px type with the changed words highlighted as on the cards. Move `corpus`/`recording`/`subkind` to the end, or into "Columns shown" (off by default). Source: the `shown` list in `tools\site_page\data.html:399`. |
| **Half the desktop screen is empty.** The tab panel is capped at 40rem (640 px) by `.panel { max-width: 40rem }` in `tools\public_page\public.css:24`, a rule written for the account panels. It also hits the data page's `class="panel"` tab panels (`tools\site_page\data.html:17,71`), which never meant to be narrow. Screens 2–5 (`data--desktop-light-2..5.png`) show the right 50% of the page blank. | Critical (together with the row above) | Rename one of the two `.panel` classes, or give the data panels `max-width: none`. With the full ~1,300 px width, the words columns fit without scrolling. |
| Rows are 74–94 px tall and show one line of text (`data--desktop-light-3.png`). The height comes from the hidden `sonnet_reason` column wrapping out of sight, so the table looks broken: big white gaps under every row. | Moderate | Fixed by the two rows above. Also clamp `sonnet_reason` to 2 lines, with "more" on hover or tap. |
| The intro (`#panel-errors` first paragraphs) is 2 paragraphs, ~150 words at 15 px, full of internal terms ("failure searches", "voice detector", "restart deletions", "not_counted", "291 breakdowns", "Qwen 3.8"). The search box starts at y = 840, below the first desktop screen. | Moderate | Follow the site's own rule: one headline sentence ("Every error we found, with 17 seconds of audio for the serious ones. Press Play, then read what was said and what the engine wrote."), then the search box, then the detail in a fold ("About this table"). |
| Column headers are raw CSV field names: `engine_wrote`, `sonnet_meaning`, `sonnet_severity`, `sonnet_reason`, `not_counted`, `found_by`, `sonnet_story_score` (also in "Filter by column", `img\data-filter-open.png`). | Moderate | Show plain headers ("What was said", "What the engine wrote", "AI judge: meaning", "AI judge: severity (0–4)", "AI judge: why"). Keep the field names in the CSV download and in "What the columns mean". |
| **No empty state.** Searching "zzqqxx" leaves an empty table, "0 of 48,268 rows match" and "Rows 0–0", even though the "Only rows with a clip" box, still ticked, is part of the reason. | Moderate | Write "No rows match "zzqqxx" with the filters you've set. [Clear the search] · [Show rows without a clip too]". |
| "Open" opens a new tab (`target="_blank"`, `data.html` row link) with no sign of it. Elsewhere the site marks new-tab links with ↗. | Minor | Use "Open recording ↗" (or "Open in player ↗"). |
| A "Rate this" link appears on some rows only, in bold, next to "Open". Nothing explains it. | Minor | Give it a hover or title text: "Help us check this one by ear". Better still, mark these rows with a small chip. |

#### Visual Hierarchy
- **What draws the eye first:** the H1 "The data", then a wall of 15 px prose. That's wrong: the Play buttons and the words should come first.
- **Reading flow:** title, then tabs, then a long paragraph, then search, three closed folds, and finally a table of codes. The thing worth doing (press Play, compare words) is reached last and is half invisible.
- **Emphasis:** the dotted-underline statistics ("2 in 10", "9 in 10", "17 seconds") get more visual weight than the search box.

#### Consistency
| Element | Issue | Recommendation |
|---|---|---|
| Page width | Only the data page uses the left-aligned 2,560 px wrap (28 px margin). Rate, account and recordings are centred at ~1,120 px (`data--desktop-light-1` vs `rate--desktop-light-1`). Because of the 40rem cap, the data page ends up the narrowest of all. | Pick one wrap for the tool pages. |
| Error vocabulary | Kinds here are lower-case codes (`meaning`, `invented`, `edits`, `skips`). On the recordings player the same things are coloured chips ("Semantic errors", "Deletions", "Substitution (a plain mishearing)"). | Use the player's coloured chips in the `kind` column so the colour code carries over. |

#### Accessibility
- **Contrast:** the text passes. Non-text: the table and panel borders (`--rule #dce1ea` on white) are about 1.3:1. Fine for decoration, but they are the only edge of the scroll box.
- **Touch targets:** Play 57×24 is OK. "Open" is a 32×16 text link, the sort headers are 21 px tall, and the "Only rows with a clip" checkbox is 13×13 (the measurements report 110 phone targets under 24 px).
- **Text readability:** 53% of the text is under 14 px, almost all of it the 13 px table. In a tool whose point is reading words closely, the words should be the largest text in the table.

#### What Works Well
- Play becomes "■ Stop" with `aria-pressed`, the result count is in an `aria-live` region, sort headers set `aria-sort`, the tabs are real `role="tab"` with `aria-controls`, and every filter control has a label. The underlying engineering is sound.
- "Only rows with a clip" is on by default: a good newcomer default.
- "What the columns mean" is a good glossary (`img\data-columns-mean.png`). It just needs to be needed less.
- The focus ring (2 px navy, offset) is clear on buttons and links (`img\data-focus-play.png`).

#### Priority Recommendations
1. **Words first:** reference and engine text as columns 3–4, at full width (fixes both Critical rows).
2. **Headline, then search, then fold:** move the method prose below the table or into a fold.
3. **Plain column names and an empty state.**

---

### Design Critique: Every Supreme Court recording (`recordings/scotus/`, list and player)

#### Overall Impression
The player is the strongest tool on the site. One word lights up across the reference and all four engines' lines as the audio plays (`img\rec-playing-desk.png`), and "Next error" jumps straight to a highlighted deletion (`img\rec-next-error-desk.png`). But a newcomer has to get past a jargon-heavy list page, then scroll through 6 desktop screens (9 on a phone) of a failure-case table before reaching the transcript. On a phone the sticky player covers a third of the screen.

#### Usability
| Finding | Severity | Recommendation |
|---|---|---|
| **The transcript starts at y = 5,262 px (desktop) and 7,514 px (phone)** of a 25,000–28,000 px page (measured, Williamson v. Mazda). Above it sit the facts, the word-error-rate table, the player and the "Failure cases found here" table, which is **open by default** with 32 rows (`explorer.js:500`, `open: cases.length ? "" : null`). A newcomer who presses Play sees words lighting up somewhere far below, out of sight, unless "Keep the words in view" scrolls them there. | Critical | Close the failure-case list by default ("32 errors found here, show list"). That puts the transcript directly under the player. Or put the transcript first and the table after it. |
| **The sticky player is 166 px on desktop, 304 px of 844 on a phone (36%), and 195 of 430 at 200% zoom (45%)** (`img\rec-player-phone-3.png`, `img\zoom200-rec.png`). On a phone it leaves about half the screen for the words. | Moderate | On narrow screens, make only the first row sticky (Play, −10, +10, time, slider) and move Step through / Speed / engine ticks / key hints into a "Settings" fold. |
| On a phone, the failure-case table hides the "Record, then what the engine wrote" column off to the right, the same problem as on the data page (`img\rec-player-phone-3.png`: rows of empty white with only the time, a chip and "Qwer…"). | Moderate | Below ~560 px, stack each case as a card: time · chip · engine on one line, the words underneath. |
| Opening a recording doesn't move focus (`document.activeElement` stays `BODY`) and doesn't change the tab title (it stays "Supreme Court Recordings" for all 258; `explorer.js` never sets `document.title`). Screen reader users get no cue that the view changed, and history/bookmarks all read the same. | Moderate | On open: `document.title = row.title + " · Supreme Court recordings"`, and move focus to the H1 (`tabindex="-1"`). On "← All recordings", return focus to the row's link. |
| "Show normalized text" is **on by default**, so a first-time visitor reads lower-case, unpunctuated text with faint shaded letters ("m*iste*r", "did n*o*t"). The shaded letters mean "normalization wrote these in". To a newcomer they look like a rendering glitch (`img\rec-transcript-desk.png`). | Moderate | Default to the text as written. Rename the box (see UX Copy). Explain the shading in one line at the point of use rather than in the 120-word key above the transcript. |
| The list page: the "Full audio only" box and the "Audio: full" column do nothing on the Supreme Court list (all 258 have full audio), yet the lede tells you to tick it. The "On the website" column is mostly blank. Every row repeats the docket number ("08-1314 · No. 08-1314, argued …"). | Minor | Hide controls and columns that don't change anything for this data set (shared template). Show "No. 08-1314 · argued 3 Nov 2010" once. |
| Single-key shortcuts J and K (and Space, ←, →) are always on, with no way to turn them off (`explorer.js:741–755`). | Minor (but see WCAG 2.1.4) | Add "Keyboard shortcuts on/off" next to the key hint, or require focus inside the player. |

#### Visual Hierarchy
- **What draws the eye first:** the case title in 54 px serif, then four big facts (57:54 / 9,681 / 4 / 32). Good, editorial, opens with the subject.
- **Reading flow:** the facts and the WER table are fine. Then the player, then a 32-row table of codes ("word: record 'constraint', engine 'of restraint'; 3 of 3 others right Sonnet: changed, severity 1 of 4"). The transcript, the payoff, comes last.
- **Emphasis:** the error chips (yellow "Substitution", magenta "Deletions", green "Semantic errors") are clear and well coloured. The transcript highlighting (yellow, bright yellow when every engine erred, magenta for deletions, blue for the current word) is the best visual on the site.

#### Consistency
| Element | Issue | Recommendation |
|---|---|---|
| Main nav order | Recordings pages: Home, Supreme Court, EdAcc, CORAAL, Earnings-22, **Findings**, Models… Every other page: Home, **Findings**, Supreme Court… (`recordings_scotus--desktop-light-1` vs `data--desktop-light-1`). | One nav order, generated from one list. |
| Chip labels | "Substitution (a plain mishearing)" (singular, glossed) next to "Semantic errors" and "Deletions" (plural, not glossed), all labelling single rows. | Singular and glossed throughout: "Deletion (words left out)", "Semantic error (meaning changed)", "Insertion (words added)". |
| Two tables, two layouts | The list page table and the failure-case table use the same 13 px muted style but different header weights ("Record, then what the engine wrote" is bold, the others aren't). | Minor: make them the same. |

#### Accessibility
- **Contrast:** the text passes. The current-word blue (`--now #7fb2f5`) behind navy text is fine. In dark mode `--mark #8a6a00` behind white text should be checked as a highlight.
- **Touch targets:** 176 of 201 targets on the phone player are under 24 px: time-stamp jump buttons 30×21, engine tick boxes 13×13, header sort buttons 21 px, the Position slider 16 px tall.
- **Text readability:** the transcript is Courier Prime at ~15 px with generous line height. Very readable. The case explanations are 13 px muted grey.

#### What Works Well
- Word-by-word highlighting across all five lines at once. It makes "machines and humans disagree here" visible in a second. Keep it in any redesign.
- "Previous error / Next error" with "Step through: the serious ones" is a great guided tour for a newcomer.
- The engine colours are carried into the transcript labels and the tick boxes. The keyboard hint is printed under the player.
- The focus ring on the player buttons is clear. All controls are labelled ("Position" slider, "Which errors to step through", "Speed").

#### Priority Recommendations
1. **Close the failure-case list by default**, so the transcript sits under the player.
2. **Smaller sticky bar on phones** (one row), and stack the case table into cards.
3. **Set the page title and focus on open**, and default to the text as written.

---

### Design Critique: Rate clips (`rate.html`, signed out)

#### Overall Impression
The core task is well designed: four blind versions, four plain-English answers, real clip lengths ("3 seconds / 13 seconds"). It's the most approachable tool here. The signed-out experience undercuts it: two warning boxes up top, then a visitor answers four versions and only then is told to sign in, and the answers are lost when they do.

#### Usability
| Finding | Severity | Recommendation |
|---|---|---|
| **Signed-out visitors find out after the work.** `save()` checks for missing answers first, and only then for `!user` (`rate.js` `save`: "Please choose an answer for …" then "Please sign in to save your answers."). Following "Sign in to save" goes to `account.html?next=…`. Nothing keeps the answers (no session storage), so they are gone on return. | Critical (for anyone who tries) | When signed out, change the primary button to "Sign in to save these answers". Keep the draft in `sessionStorage` keyed by spot id and restore it after sign-in. Or say plainly in the button row: "Practice mode: answers aren't saved". |
| Two notices compete above the clip (`rate--desktop-light-1.png`). A blue one says "You can listen without an account…", and a red-ruled one says "Saving answers is open only to invited testers… your answers won't be saved yet". Together they read as "this page doesn't work". | Moderate | Merge them into one calm notice (see UX Copy), styled as info rather than warning red. |
| The instructions that matter most ("Judge the words against what you hear. Capitals and punctuation are hidden on purpose… The underlined words are where the versions differ.") are 13 px muted hint text, the smallest on the page (`#instructions`). | Moderate | Make it body size, or 3 short bullet points next to the first version. |
| "☆ Best" is one radio group (`name="best"`) shared across all versions. Keyboard users reach it only once (Tab goes Right(A) → Best(A) → Right(B) → Right(C), `img\rate-tabs.json`). **ArrowDown on Best(A) moves the star to version B** (verified: `[False, True, False]`). Clearing a star depends on a second *click* (`rate.js` `dataset.was`), which the keyboard can't do. | Moderate | Make "Best" a checkbox per version (the script keeps only one ticked), or a separate "Which is closest?" radio group after all versions, with a "None" option. |
| The card label "CORAAL · clip s1f7ca0b15" shows an internal id and an unexplained acronym. | Minor | "CORAAL · African American English interviews". Drop the id, or move it into a small "Clip id" for bug reports. |
| The empty "Your answers" state is a bullet: "• Sign in to see the clips you have answered." | Minor | A plain sentence with a link: "Sign in to see the clips you've answered." |

#### Visual Hierarchy
- **What draws the eye first:** "Rate clips" and the lede. Then the red-ruled gate notice pulls attention to the negative.
- **Reading flow:** good once the clip card is reached: play, read A–D, answer, save.
- **Emphasis:** the four answer pills per version get equal weight. Good: no answer is nudged.

#### Consistency
- The pill buttons here are a different widget from the "Play" buttons on the cards and the data page (`3 seconds` / `13 seconds` with `aria-pressed="true"` before anything has played). The brief says reusable widgets should look the same everywhere. The clip-length buttons should match the cards' clip buttons.
- The page is centred at 1,120 px, while the data page is left-aligned (see above).

#### Accessibility
- **Focus visible:** buttons and links have the 2 px navy ring. **Radio buttons and checkboxes do not:** they fall back to the browser's 1 px "auto" ring on a 13 px control. It's faint in light mode (`img\rate-focus-radio.png`) and **effectively invisible in dark mode** (`img\rate-dark-focus-radio.png`: focus is on "Right" for version A, and nothing shows). The shared rule in `tokens.css:68` lists `button, summary, a, select, textarea` but not `input`.
- **Touch targets:** the pills are ~30 px tall and the whole pill is the label. Fine. On a phone they wrap to 4 rows per version (`rate--phone-light-2.png`), so 3–4 versions make a long scroll.
- **Text readability:** 38–42% of text is under 14 px, mostly instructions and hints.

#### What Works Well
- The answer wording ("Right / Small slip, harmless / Wrong, changes the meaning / Can't make out the audio") is plain, ordered by severity, and covers "can't tell". Keep it.
- Each version's answers have `role="radiogroup"` with `aria-label="Version A"`. The status line is `role="status"`. The error "Please choose an answer for A, B." names exactly what's missing.
- The CORAAL-only hint ("CORAAL bleeps names and places: leave those out") appears only where it applies.

#### Priority Recommendations
1. **Tell signed-out visitors before they work, and keep their draft through sign-in.**
2. **One merged notice,** and instructions at body size.
3. **Fix the Best control** and give radios and checkboxes the site's focus ring.

---

### Design Critique: Your account (`account.html`, signed out)

#### Overall Impression
A clean, well-built form: real `<label>`s, correct `autocomplete` values (`email`, `current-password`, `new-password`, `nickname`), `fieldset`/`legend` for the yes/no question, and plain-English error messages. The weak points are small: 13 px hints, two equal panels when most visitors are new, and a couple of puzzling field explanations.

#### Usability
| Finding | Severity | Recommendation |
|---|---|---|
| "Sign in" and "Make an account" get equal weight side by side, with sign-in on the left (first in reading and Tab order). Almost every visitor arriving from "Sign in to save" on the rate page is new. | Moderate | Put "Make an account" first, or use a two-tab switch ("New here? Make an account" / "Sign in"), defaulting to make. |
| "Display name — Shown only to you. Please don't use your real name." If only you see it, the warning reads as a contradiction. | Moderate | See UX Copy. |
| "Are you a court reporter?" (and a hidden follow-up, "Are you a transcriptionist?") is asked with no reason. A newcomer may hesitate or worry that "No" disqualifies them. | Moderate | One hint line saying why it's asked. Noah to supply the reason. |
| Errors appear in one status line under each form (`#in-say`, `#up-say`, `role="status"`), not next to the field, and fields aren't marked `aria-invalid`. For example, "Please use a password of at least 15 characters." shows under the button, not the password box. | Minor | For field-specific errors (email, password), also set `aria-invalid="true"` and `aria-describedby` on the field and put the message under it. |
| Unmapped backend errors fall through raw: `wrap()` in `backend.js` returns `e.message` (e.g. a Firebase string). "permission-denied" becomes "The database said no to that." | Minor | Add a generic fallback (see UX Copy). |
| The licence paragraph ("What you submit here… CC BY-NC-SA 4.0…") sits *below* the "Make my account" button at 13 px, so people agree before they read it. | Minor | Move it above the button, next to the terms checkbox, or link it as "what you agree to". |
| "Email me a link to reset it" is a full-width grey button. The other buttons are content-width (`account--desktop-light-1.png`). | Minor | Content-width, like the rest. |

#### Visual Hierarchy
- **What draws the eye first:** "Your account", then the lede. The lede is a good one: what an account is for and what happens to your email.
- **Reading flow:** clear. Two cards, top to bottom.
- **Emphasis:** both primary buttons are navy and equal. Fine once one panel leads.

#### Consistency
- The checkbox and radio controls are the browser's default 13 px ones, while the rate page wraps the same controls in pills. Pick one look for choices.

#### Accessibility
- **Contrast:** passes. The input fill (`#f5f7fa`-ish on a white card) gives a field edge of about 1.1:1, and the 1 px border is light too. At WCAG 1.4.11 the field boundary should reach 3:1. Darken the input border.
- **Touch targets:** inputs are 40 px tall (good). The Yes/No radios and the two checkboxes are 13×13 inside labels of about 20 px. The labels are clickable, but the whole row should be ≥ 24 px.
- **Text readability:** 65% of text under 14 px (hints, labels, the licence paragraph, the footer).
- 200% zoom (683 px): no horizontal scroll; the panels stack.

#### What Works Well
- The error messages are already in plain words, and most follow the "what happened + what to do" pattern ("There is already an account with that email. Try signing in, or reset the password."). The reset message doesn't leak whether an account exists. Model copy, worth keeping.
- The password hint ("At least 15 characters. A few ordinary words strung together is fine.") is friendly, modern advice.
- Tab order is exactly the visual order (`img\account-tabs.json`).

#### Priority Recommendations
1. Lead with "Make an account".
2. Fix the display-name and court-reporter copy.
3. Field-level errors, plus a visible focus ring and borders on inputs.

---

### UX Copy: the tool pages (the 18 rewrites that matter most)

| # | Where | Current | Rewrite | Why |
|---|---|---|---|---|
| 1 | data, lede of "Every error case" | "One row per case the failure searches list: semantic errors (kind "meaning"), insertions in pauses where the voice detector hears no speech ("invented"), …" (~150 words) | **Headline:** "Every error we found, 48,268 of them. The serious ones have 17 seconds of audio: press Play, then compare what was said with what the engine wrote." Everything else goes in a fold, "About this table". | One headline sentence, then the tool. Keeps the terms, but in the fold. |
| 2 | data, column headers | `record`, `engine_wrote`, `sonnet_meaning`, `sonnet_severity`, `sonnet_reason` | "What was said", "What the engine wrote", "AI judge: meaning", "AI judge: severity (0–4)", "AI judge: why" | Field names are for the CSV, not for people. |
| 3 | data, empty result | "0 of 48,268 rows match … Rows 0–0" | "No rows match "{query}" with these filters. Clear the search, or untick "Only rows with a clip"." | Empty state: what happened, why, how to fix. |
| 4 | data, row link | "Open" | "Open recording ↗" | Says where it goes, and that it opens a new tab. |
| 5 | data, Play button (accessible name) | "▶ Play" ×50, identical | Visible: "▶ 17 s". `aria-label`: "Play 17 seconds around this error (Whisper, CORAAL DCA_se2_ag1_f_02_1)" | Real lengths are a site rule. Screen readers need to tell the buttons apart. |
| 6 | recordings list, lede | "Open one to read the reference and every engine's words side by side, with each possible meaning change, insertion and left-out stretch the searches found highlighted before you reach it (restart deletions are counted, not marked)." | "Pick a case to hear the whole argument while the court's transcript and four speech engines' versions scroll along with it. Every error is highlighted." Detail in a fold. | One headline sentence. |
| 7 | recordings list, under the filters | "Error rates are the benchmark rule. "On the website" counts the cards about it there." | "The percentages are each engine's word error rate (the share of words it got wrong). "On the website": how many example cards on this site come from this case." | Glosses the term of art. |
| 8 | player, case row detail | "word: record 'constraint', engine 'of restraint'; 3 of 3 others right Sonnet: changed, severity 1 of 4" | "Qwen3 wrote "of restraint" for "constraint". The other 3 engines got it right. AI judge (Sonnet): meaning changed, severity 1 of 4." | A sentence, not a log line. Also fixes the missing full stop before "Sonnet". |
| 9 | player, chips | "Semantic errors", "Deletions", "Substitution (a plain mishearing)" | "Semantic error (meaning changed)", "Deletion (words left out)", "Substitution (misheard word)" | Singular for one row. Every term glossed the same way. |
| 10 | player, case-list intro | "Every case the four failure searches found in this recording (findings/failures/), with what the AI judge…" | "The errors found in this recording, with what an AI judge (Claude Sonnet) said about each. Not yet checked by a person." | Drops the repo path. Shorter. |
| 11 | player, tick box | "Show normalized text" (on by default) | "Show text as scored (lower case, no punctuation)" (off by default) | Says what you'll see. The newcomer starts with readable text. |
| 12 | player, case-list summary | "Failure cases found here 32" | "32 errors found in this recording (show list)" | The count reads as part of the sentence. Invites the click when the list is closed by default. |
| 13 | rate, two notices | "You can listen without an account. To save answers, sign in or make an account." + "Saving answers is open only to invited testers until CUNY's research office has reviewed the study. If you are not one, your answers won't be saved yet; you can still listen and look around." | One notice: "Anyone can listen and try the questions. Saving answers is for invited testers for now, while CUNY's research office reviews the study. Invited? Sign in to save." | One message, positive first, one action. |
| 14 | rate, save row when signed out | "Save and next" / "Save" / "Sign in to save" → after answering: "Please sign in to save your answers." | Signed out: one button, "Sign in to save (your answers are kept)". | Tells them before the work, and promises not to lose it (once the draft is kept). |
| 15 | rate, clip card label | "CORAAL · clip s1f7ca0b15" | "CORAAL · interviews in African American English" | Ids mean nothing to a visitor. |
| 16 | account, display name hint | "Shown only to you. Please don't use your real name." | "Only you will see this. A nickname is best: please don't use your real name." | Removes the apparent contradiction. |
| 17 | account, court reporter question | "Are you a court reporter?" (no hint) | Add a hint under the legend: "We ask so we can compare answers from people who transcribe for a living with everyone else's. Either answer is fine." (Noah to confirm the reason.) | People answer more readily when they know why. |
| 18 | account/rate, fallback errors | "The database said no to that." / raw backend message | "That didn't go through. Please sign out and in again; if it keeps happening, tell us with the Contact link at the bottom of the page." | Every error should say what to do next. |

**Localization note:** all of the copy is UK-leaning English ("licence", "normalized"). Fine, but use one spelling of "normalized/normalised" throughout.

---

### Accessibility Audit: the tool pages
**Standard:** WCAG 2.1 AA, plus 2.2's 2.5.8 Target Size (Minimum). **Date:** 14 Nov 2026.

#### Summary
**Issues found:** 16 | **Critical:** 2 | **Major:** 8 | **Minor:** 6

#### Findings

##### Perceivable
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 1 | The data table's key content (what was said / what the engine wrote) sits in a scroll box whose scrollbar is ~4,000 px below. At desktop width it is never in view. | 1.3.2 Meaningful Sequence / 1.4.10 Reflow (spirit) | Critical | Reorder the columns and use full width (see the data critique). |
| 2 | Input field borders and pill borders (`--rule`) are about 1.1–1.3:1 against the card. In dark mode the pills nearly vanish (`img\rate-dark-focus-radio.png`). | 1.4.11 Non-text Contrast | Major | Give interactive borders their own token at ≥ 3:1 (e.g. `--control-edge`), in both themes. |
| 3 | No `<main>` landmark on any of the four pages (`document.querySelector('main')` is null). | 1.3.1 Info and Relationships | Minor | Wrap the page body in `<main>` in the shared shell. |
| 4 | The data table has no `<caption>`. | 1.3.1 | Minor | `<caption class="sr-only">Every error case, 50 rows per page</caption>`. |

##### Operable
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 5 | Radio buttons and checkboxes have no site focus style. The browser default is faint in light mode and invisible in dark mode (rate page, account page, player engine ticks, data "Only rows with a clip"). | 2.4.7 Focus Visible | Critical | Add `input:focus-visible` to the shared rule in `web\widget\tokens.css:68`, and give `.pill:has(input:focus-visible)` a 2 px accent outline around the whole pill. |
| 6 | No skip link: 17 Tab stops of navigation before the content on every page (`img\data-tabs.json`). | 2.4.1 Bypass Blocks | Major | "Skip to content" as the first focusable element, visible on focus. |
| 7 | "☆ Best" is one radio group across versions. ArrowDown on Best(A) stars B. Keyboard can't un-star. | 2.1.1 Keyboard / 3.2.2 On Input (predictability) | Major | Per-version checkbox or a separate "closest version" group with "None". |
| 8 | Single-character shortcuts J and K on the player, with no off switch (`explorer.js:753–754`). | 2.1.4 Character Key Shortcuts (A) | Major | Add an on/off toggle, or make them active only while focus is in the player. |
| 9 | Opening a recording leaves focus on `<body>` and the title unchanged. | 2.4.3 Focus Order / 2.4.2 Page Titled | Major | Focus the H1. Set `document.title` per recording. |
| 10 | Targets under 24 px on phone: player 176/201, data 110/203, rate 28/48, account 16/38. The worst are the 13×13 checkboxes in the player bar, the 30×21 time-stamp jumps, the 21 px sort headers and the 16 px case-name links on the list. | 2.5.8 Target Size (2.2 AA) | Major | `min-height: 44px` (or padding) on phones for `.jump`, `th button`, nav links, label-wrapped checkboxes. On the list page, make the whole row tappable. |
| 11 | The floating "↑ Top" button covers content on phones: account terms text, the rate "Your answers" line, player rows (`account--phone-light-2`, `rate--phone-light-3`, `rec-player-phone-3`). | 2.4.11 Focus Not Obscured (2.2) / usability | Minor | Add bottom padding equal to its height, or show it only after scrolling up. |
| 12 | The sticky player takes 36% of a phone screen and 45% at 200% zoom. | 1.4.10 Reflow (spirit) | Major | One sticky row on small screens. The rest goes in a fold. |

##### Understandable
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 13 | Rate page: signed-out users are told to sign in only after answering, and answers are lost through sign-in. | 3.3.4 Error Prevention (spirit) / 3.2 Predictable | Major | Say it up front. Keep the draft in `sessionStorage`. |
| 14 | Account errors aren't tied to their field (`aria-invalid`, `aria-describedby`). | 3.3.1 Error Identification | Minor | Associate field errors with fields. |
| 15 | "Open" opens a new window with no warning (data rows). | 3.2.5 (AAA) / good practice | Minor | Add ↗ and "(opens in a new tab)" to the accessible name. |

##### Robust
| # | Issue | WCAG Criterion | Severity | Recommendation |
|---|---|---|---|---|
| 16 | 50 Play buttons, all named "▶ Play", and 50 "Open" links (titles differ, but titles are not reliably announced). The "☆" in "☆ Best" is read aloud as "white star". | 4.1.2 Name, Role, Value / 2.4.6 | Minor | Give each a specific `aria-label`. Hide the star glyph with `aria-hidden`. |

#### Color Contrast Check (non-text only; text is checked at deploy)
| Element | Foreground | Background | Ratio (approx.) | Required | Pass? |
|---|---|---|---|---|---|
| Focus ring, buttons/links (light) | `#1f4e8c` | `#f5f7fa` | ~7.9:1 | 3:1 | Yes |
| Focus ring, buttons/links (dark) | `#8db4ee` | `#0d1626` | ~8.9:1 | 3:1 | Yes |
| Focus ring, radios/checkboxes (dark) | browser default, ~1 px dark | `#152036` | not visible in screenshot | 3:1 | No |
| Pill / input / table border (light) | `#dce1ea` | `#ffffff` | ~1.3:1 | 3:1 for control edges | No |
| Pill border (dark) | `#26324a` | `#152036` | ~1.3:1 | 3:1 | No |
| Current-word highlight | `#7fb2f5` fill, navy text | – | text ≥ 7:1 | 4.5:1 | Yes |

#### Keyboard Navigation
| Element | Tab Order | Enter/Space | Escape | Arrow Keys |
|---|---|---|---|---|
| Site nav (all pages) | 17 stops first, no skip link | follows link | – | – |
| Data tabs | all 3 in Tab order (`role="tab"`) | switches panel | – | not tested as roving; fine as-is |
| Data search, filters, sort headers | logical | sort toggles, `aria-sort` updates | – | – |
| Data Play / Open | per row, in visual order | play/stop, `aria-pressed` | – | – |
| Player bar | Play, −10, +10, slider, Prev/Next error, menus, ticks: logical | works; Space also plays from anywhere outside controls | – | ←/→ seek page-wide (prevents scrolling) |
| Player time-stamp buttons | one per case row, in time order (32 here) | jump and play | – | – |
| Rate answers | Right(A), Best(A), Right(B), Right(C)… | selects | – | moves within a version; **Best: moves the star to another version** |
| Account forms | exactly the visual order | submits (not tested) | – | Yes/No radios |

Focus is **visible** on every button, link, summary and select (2 px navy ring, offset 2 px). It is **weak or invisible** on radios, checkboxes, text inputs and the slider, which all use the browser default.

#### Screen Reader (from markup, not tested with NVDA/VoiceOver)
| Element | Announced As | Issue |
|---|---|---|
| Data row Play | "▶ Play, toggle button, not pressed" ×50 | Can't tell rows apart |
| Rate version group | "Version A, radio group" containing 4 answers + "white star Best" | The Best radio belongs to a different group than its container says |
| Player after opening a case | nothing (focus stays on body) | View change not announced |
| Account hints | read as part of the label ("Display name Shown only to you…") | OK, but long. `aria-describedby` would be cleaner |

#### Priority Fixes
1. **Focus ring on inputs and pills** (2.4.7). Blocks keyboard users in dark mode on the rating task.
2. **Words-first data table at full width.** Without it, the data page's main content is effectively hidden.
3. **Skip link + `<main>`**, plus **title and focus on opening a recording**.
4. **Target sizes on phones** for the player and table controls.
5. **J/K shortcut toggle and the Best control.**

---

### Fixes that are right whatever the visual style
- Reorder the data columns (words first) and remove the 40rem cap on the data panels.
- Close "Failure cases found here" by default. One-row sticky player on phones. Case rows stacked as cards on phones.
- Focus ring on `input`, and on pills via `:has(input:focus-visible)`. Skip link, `<main>`, `document.title` and focus on opening a recording.
- 24 px minimum targets (44 px on phones where possible). Bottom padding for "↑ Top".
- Instructions at body size. Field-level errors. An empty state for the data search.
- All the copy rewrites above, especially plain column names, sentence-form case details, a single rate notice, and telling signed-out raters before they work.
- Signed-out drafts kept through sign-in.

### Matters of visual style
- One wrap width for every tool page (centred ~1,120 px, or full width for the two table tools).
- Whether answer choices are pills (rate page) or plain radios (account). Pick one.
- Whether the data table's `kind` column borrows the player's coloured chips. I recommend it, for colour-code continuity.
- The intro typography (serif lede vs sans body) works. The dense 13 px grey hint style is overused on these pages and is the main source of the "utilitarian" feel.

---

### Top 10 for your pages (ranked by impact on a newcomer)

1. **Data: show the words.** Put "What was said" and "What the engine wrote" right after Play, and lift the 40rem `.panel` cap (`public.css:24` colliding with `data.html:71`). Today they are columns 9–10 of 1,772 px in a 638 px box, while half the screen is empty. (Critical)
2. **Player: transcript under the player.** Close "Failure cases found here" by default (`explorer.js:500`). The transcript currently starts 6 desktop / 9 phone screens down. (Critical)
3. **Focus ring for radios, checkboxes, inputs and pills.** Invisible in dark mode on the rating task. Add `input:focus-visible` to `tokens.css:68`, plus `.pill:has(input:focus-visible)`. (Critical)
4. **Rate: tell signed-out visitors before they work, and keep their draft.** They currently answer four versions, then get "Please sign in", and lose everything. (Critical for anyone who tries)
5. **Phone player: one sticky row.** It now covers 36% of the screen (45% at 200% zoom). Stack case rows into cards. (Major)
6. **Plain-language copy in the tools:** column headers instead of field names, case details as sentences, singular glossed chips, a one-sentence headline instead of a 150-word method paragraph on the data page. (Moderate)
7. **Tap targets on phones:** time-stamp jumps, sort headers, 13 px tick boxes, case-name links (176 of 201 player targets are under 24 px). Pad "↑ Top" so it stops covering text. (Major)
8. **Opening a recording sets the page title and moves focus to the H1.** Add a skip link and `<main>` site-wide. (Major)
9. **Rate page: one calm notice instead of two, instructions at body size, a fixed "Best" control** (arrow keys currently move the star to another version). (Moderate)
10. **Keyboard shortcuts J/K need an off switch (WCAG 2.1.4), and the shared template should hide controls that do nothing** ("Full audio only" / "Audio: full" on the Supreme Court list). The nav order on the recordings pages should match the rest of the site. (Minor–Major)

**Keep in any redesign:** the word-by-word highlighting across all five transcript lines, "Next error / Step through: the serious ones", the rate page's four plain answers and real clip lengths, the account page's plain-English error messages, and the 2 px navy focus ring on buttons.

---
