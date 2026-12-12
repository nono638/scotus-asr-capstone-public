# Design and usability audit of the public site, 14 November 2026

Noah's brief: the site is "utilitarian but a bit ugly", and newcomers to speech recognition
may find it "daunting". He asked for an audit for design, ease of use and best practice,
then a redesign.

**How it was done.** Claude Code took 176 screenshots of 15 pages on the live site, at
laptop width (1,366 px) and phone width (390 px), in light and dark mode. It also measured
each page's type sizes, tap-target sizes, line lengths and word counts. Four Claude
sub-agents reviewed one group of pages each. Each one applied the three review frameworks
in Anthropic's `design` plugin (`design-critique`, `ux-copy`, `accessibility-review`;
WCAG 2.1 AA plus 2.2's 24 px target rule), and ran its own checks in a browser: keyboard
use, 200% zoom, hover boxes and folded sections. Claude merged and ranked their findings.
Text contrast was not re-audited, because `tools/check_public.py` already checks it in both
modes before every deploy. Scripts, screenshots and the sub-agents' evidence are in the
session scratchpad and not kept; this file is the record.

## The measurements

| Page | Words | Text under 14 px | Paragraph line length, median/max (characters) | Phone taps under 24 px |
|---|---|---|---|---|
| Front | 1,942 | 30% | 36 / 155 | 73 of 111 |
| Supreme Court | 5,394 | 31% | 82 / 173 | 76 of 179 |
| EdAcc | 5,124 | 32% | 82 / 173 | 67 of 160 |
| CORAAL | 6,105 | 30% | 82 / 115 | 78 of 181 |
| Earnings-22 | 3,448 | 30% | 82 / 115 | 57 of 125 |
| Big picture (compare) | 453 | 47% | 100 / 173 | 14 of 40 |
| Smoothing | 6,466 (44 phone screens) | 22% | 65 / 173 | 16 of 41 |
| Findings | 3,693 | 15% | 87 / 173 | 40 of 43 |
| Models | 5,265 (35 phone screens) | 14% | 93 / 155 | 63 of 109 |
| Search the data | 2,622 | 53% | 94 / 104 | 110 of 203 |
| Whole recording (Supreme Court) | 5,276 | 40% | 100 / 155 | 199 of 298 |
| Rate clips | 570 | 38% | 100 / 124 | 28 of 48 |
| Account | 307 | 65% | 100 / 104 | 16 of 38 |

Comfortable reading is about 60–75 characters a line. WCAG 2.2 asks for tap targets of at
least 24 px.

## Ranked findings

### 1. The payoff comes last, on almost every page (critical)
Each reviewer found the same thing on their own pages: a visitor reads a long way before they hear anything.
- **Front page.** The first Play button is 2.1 laptop screens down and 3.2 phone screens down, after 412 words. In between sit a directory of 12 data-set links and two navigation buttons.
- **Data-set pages.** The first card is 2,700 px down (4.6 phone screens), after the scores and the "true transcript" box. This also breaks the 20 Oct decision, whose order is: finding, cards, scores, extras, progress.
- **Smoothing page.** The 35 example cards start 9.5 phone screens down, then fill 32 screens, with no contents list.
- **Whole-recording player.** The transcript starts 6 laptop screens down (9 on a phone), because the 32-row case list is open by default (`explorer.js:500`).
- **Search the data.** The reference words and the engine's words are columns 9 and 10 of a 1,772 px table squeezed into a 638 px box, so a visitor presses Play next to a row of codes.

### 2. A newcomer can't read the error card unaided (critical)
- **Every difference gets the same yellow**, so the card's own error is lost: 4 highlights on the first Supreme Court card, about 30 on EdAcc's, 22 on Earnings-22's. The palette already has a stronger yellow (`--mark-strong`) for the main error.
- **The explanation comes after all 29 cards** (`#wrong > .compare-key`). On the cards themselves the key is switched off (`{key:false}` in `cards.js`).
- **A deletion has no marker where the words went missing.** The engine's line simply runs on.
- **The normalized text makes cards harder to read than their titles** (it's ticked by default, per 12 Nov). One title says "$2000" for "$200,000", while the text below reads "200000 dollars … 5 dollars 1000000". The faint shading (1.13:1) looks like a rendering fault, and its help text appears only on hover, which phones can't do.
- **The Play buttons don't look like play buttons.** "16 seconds" is drawn pressed before anything plays, and a screen reader says "16 seconds, toggle button, pressed".
- **The footers are hard going:** "Found by the rule … · Sonnet: opposite, severity 4 of 4 / Not yet checked by ear", which also says "not by ear" twice.
- **Error-type colours aren't used on the cards.** Every card is the same red, against the 13 Oct decision. Three error colours are also near-copies of engine colours (`--e-fact`/`--qwen3`, `--e-invented`/`--nemotron`, `--e-edits`/`--parakeet`).

### 3. Getting around (moderate)
- The header is a flat list of 13 links plus a row of 4 "whole recordings" links. On a phone it takes 223 of the first 844 px.
- The data-set names (EdAcc, CORAAL, Earnings-22) mean nothing to a newcomer.
- The recordings pages list the menu in a different order from the other pages.
- There is no "Skip to content" link (17 Tab presses to reach the content) and no `<main>` or `<header>` landmark on any page.
- The floating "↑ Top" button covers text on phones, on every page.

### 4. Too much small, wide, insider text (moderate)
- About 30% of the text is under 14 px, and the 12–13 px grey hint style is the main source of the "utilitarian" feel.
- Paragraphs run up to 173 characters a line.
- Section intros lead with method ("Claude Code picked them from the rule's finds…"); the smoothing intro alone is 129 words. This goes against the 13 Nov "one headline sentence" decision.
- Visitors see file paths (`findings/failures/<kind>/counts.csv`), field names (`engine_wrote`, `sonnet_severity`), recording IDs (`DCB_se1_ag1_m_01_1`, "dev split"), and pipeline status ("47 runs done; nothing is waiting in the queue", a tool roadmap).

### 5. Comparisons without pictures (moderate)
- The findings, smoothing and models pages have no charts at all. "Within chance" is defined once, in jargon, at the top of the findings page, then appears as a bare phrase in a column with no header.
- On a phone, wide tables are cut off with no sign that they scroll, and a keyboard can't scroll them (no `tabindex`).
- The models page never says in one line how Whisper differs from Parakeet, and never explains its jargon: transducer, LoRA, mixture of experts.

### 6. Accessibility beyond text contrast
- **Critical: no focus outline on radios, checkboxes, text fields or answer pills.** On the rating page in dark mode, focus is invisible. `input` is missing from the `:focus-visible` rule in `tokens.css`.
- **Critical: colour alone marks which words differ.** Nothing is underlined and nothing is hidden for screen readers.
- **Too faint for things that aren't text:**
  - the highlight's edge against the card, 1.30:1;
  - the spoken-word blue, 2.19:1;
  - the borders of buttons, fields and pills, about 1.3:1;
  - the "nothing here" label for a skipped word, 1.85:1 (`site.css:69-70`; the automatic check misses it because a style rule writes the text in).
- **Keyboard:**
  - "Show N more" drops focus.
  - Opening a recording doesn't set the page title or move focus.
  - J and K are single-key shortcuts with no off switch (WCAG 2.1.4).
  - On the rating page, the arrow keys move the "Best" star to another version, and a keyboard can't remove it.
  - The statistic box has `role="tooltip"` but contains a link.

## Plain bugs (fix whatever the design)
- The front-page footer's "Full credits and licences" link points to `data.html` instead of `licences.html` (`tools/site_page/front.html:126`).
- The findings page's own `.links { font-size: 13px }` rule (`tools/site_page/findings.html:18`) also shrinks the site navigation on that page.
- `.panel { max-width: 40rem }` in `tools/public_page/public.css:24`, written for the account page, also caps the data page's tables at half the screen.
- The Supreme Court per-hour table cuts off its last column ("Hou…").
- **Rating page:** a signed-out visitor answers all four versions before learning they must sign in, and loses the answers on the way through.
- **Earnings-22:** the page never says there's no audio. It should say the audio has *no stated licence*, not that Rev refused one.
- Empty sections show pipeline status ("No cards yet: the AI judge has not read these cases").
- Two near-identical cards sit side by side ("Thank you, counsel" ×2; "can" for "can't" ×2) and look like a bug.

## What works and should survive a redesign
- **The front-page headline:** "The transcript reads smoothly, and says something else."
- **The card's anatomy:** a plain-English sentence, the reference band naming its transcriber, one engine with the comparison folded away.
- **Words lighting up in time** on every line at once. On the whole-recording player, "Next error / Step through: the serious ones" works as a guided tour.
- **The statistic boxes:** real buttons that open above the line and work by keyboard and tap.
- **The rating page's four plain answers**, the account page's error messages, and the AI page's plain voice.
- **Completeness:** dark mode, no sideways scrolling at 390 px or 200% zoom, and a clear 2 px focus ring on buttons and links.

## Decisions this raises for Noah
1. **Normalized text, ticked by default (12 Nov).** The evidence above suggests opening cards as written, or at least the first card on each page and the whole-recording player. Untick-by-default would reverse a decision.
2. **Plain names for the data sets in the menu:** "Accents (EdAcc)", "African American English (CORAAL)", "Earnings calls (Earnings-22)".
3. **Moving pipeline status, roadmap and build notes** off the public pages to an About page.
4. **Copy rewrites that change a claim's wording** go back through the claims check; `check_public.py` will list them.
