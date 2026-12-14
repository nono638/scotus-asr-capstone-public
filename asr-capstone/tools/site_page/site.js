// Small helpers shared by the front page and every data-set page.
const $ = s => document.querySelector(s);
function el(tag, attrs = {}, ...kids) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  for (const k of kids) n.append(k);
  return n;
}
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const pct = v => (v === null || v === undefined) ? "–" : v.toFixed(1) + "%";
const pct2 = v => (v === null || v === undefined) ? "–" : v.toFixed(2) + "%";

// The whole-recording pages (tools/build_explorer.py), one per data set: each is
// its own page, since one page cannot hold the audio of them all.
const EXPLORERS = /*EXPLORERS*/{};

// What each data set is, under its name on the home page.
const DATASET_WHAT = { scotus: "oral arguments", edacc: "accented speech", coraal: "African American Language",
                       earnings22: "earnings calls" };

// The bar across the top (web/widget/menu.js), the skip link, back to top and the AI note.
function siteNav(root, pages, current) {
  Menu.draw(root, { current });
  // Skip the menu: the first stop for a keyboard (WCAG 2.4.1).
  const main = document.querySelector("h1");
  if (main && !document.querySelector(".skip-link")) {
    if (!main.id) main.id = "content";
    main.setAttribute("tabindex", "-1");
    document.body.prepend(el("a", { class: "skip-link", href: "#" + main.id }, "Skip to content"));
  }
  backToTop();
  aiNote();
}

// A line at the foot of every page: AI did much of the work, and where to read how.
function aiNote() {
  const foot = document.querySelector("footer");
  if (!foot || foot.querySelector(".ai-note")) return;
  foot.append(el("p", { class: "ai-note" }, "This site was built with a lot of help from AI: the speech engines, the judges that labelled the errors, and the assistant that wrote most of the code. ",
    el("a", { href: "ai.html" }, "How AI was used"), "."));
}

// A button in the corner that takes you back to the top, shown once you have
// scrolled down a screen or so.
function backToTop() {
  const b = el("button", { type: "button", class: "to-top", "aria-label": "Back to top" }, "↑ Top");
  b.hidden = true;
  b.addEventListener("click", () => window.scrollTo({ top: 0, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" }));
  document.body.append(b);
  const check = () => { b.hidden = window.scrollY < window.innerHeight * 0.8; };
  window.addEventListener("scroll", check, { passive: true });
  check();
}

// A switch of buttons (role group); calls pick(key) and marks the pressed one.
function switchOf(root, options, chosen, pick) {
  options.forEach(([key, label]) => {
    const b = el("button", { type: "button", "data-mode": key, "aria-pressed": String(key === chosen) }, label);
    b.addEventListener("click", () => {
      root.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x === b)));
      pick(key);
    });
    root.append(b);
  });
}

// The address of a moment on a whole-recording page, 5 seconds before `start`.
// claude.ai passes only letters, digits and hyphens from a link to the page, so in the
// recording's name "-" is written "-h" and "_" "-u"; explorer.js reads it back.
function recordingHash(corpus, recording, start) {
  const id = String(recording).replace(/-/g, "-h").replace(/_/g, "-u");
  return `r-${corpus}-${Math.max(0, Math.floor(start - 5))}-${id}`;
}

// A link into the whole-recording page at a moment, when that recording has audio there.
function hearLink(c) {
  const url = EXPLORERS[c.corpus];
  return url && c.recording ? `${url}#${recordingHash(c.corpus, c.recording, c.start)}` : "";
}

// The "Show normalized text" box, for a page with cards: it sets every card, and each
// card has its own box too (Compare.toggle). Unticked to begin with (14 Nov 2026): the
// cards show each transcript as written; ticked, as the error rate compares it. The
// reader's choice is kept in the browser where it lets us; where storage is blocked the
// box still works, and just starts unticked on the next visit.
const NORMALIZED_TIP = "Normalized text is what the word error rate is computed on. Before scoring, the reference transcript and " +
  "every engine's transcript go through the same text normalizer (the Whisper paper's, also used by the Open ASR " +
  "Leaderboard, plus one rule of ours: every spelling of “hm”, such as “hm” and “hmmm”, is a filler too): lower case, no punctuation, no speaker " +
  "labels, fillers such as “uh” and “um” removed, " +
  "contractions spelled out (“don't” becomes “do not”), numbers written as digits, American spellings. A difference " +
  "that normalization removes is not counted as an error. Untick to see the orthographic text: each transcript as it was written.";
function normalizedToggle() {
  let on = false;
  try { on = localStorage.getItem("site.normalized") === "1"; } catch (e) { /* storage blocked: start unticked */ }
  const box = el("input", { type: "checkbox", id: "show-normalized" });
  box.checked = on;
  Compare.setNormalized(on);
  box.addEventListener("change", () => {
    Compare.setNormalized(box.checked);
    try { localStorage.setItem("site.normalized", box.checked ? "1" : "0"); } catch (e) { /* not remembered */ }
  });
  return el("p", { class: "column norm-row" },
    el("label", { class: "norm-toggle", for: "show-normalized", title: NORMALIZED_TIP }, box, "Show normalized text on every card"),
    el("span", { class: "norm-hint", title: NORMALIZED_TIP },
      "Tick it to see the text as the error rate scores it: lower case, with no punctuation, speaker labels or fillers. Each card also has its own box."));
}

// A grid of failure cards, the first `shown` visible and a button for the rest.
// 13 Dec 2026: two to begin with (it was four). With four of each kind the Supreme Court page was
// about thirty phone screens long; two is one row on a laptop.
function cardGrid(root, cards, shown = 2) {
  const grid = el("div", { class: "cards" });
  root.append(grid);
  const draw = c => Cards.failure(grid, { ...c, hear: hearLink(c) });
  cards.slice(0, shown).forEach(draw);
  if (cards.length > shown) {
    const more = el("button", { type: "button", class: "more-cards" }, `Show ${cards.length - shown} more`);
    more.addEventListener("click", () => { cards.slice(shown).forEach(draw); more.remove(); });
    root.append(more);
  }
}

// Columns from the data can't carry functions; "digits" asks for a fixed number of decimals.
function withFormats(columns) {
  return columns.map(c => c.digits === undefined ? c :
    { ...c, fmt: v => (v === null || v === undefined) ? "–" : Number(v).toFixed(c.digits) });
}

// Statistics inside sentences (14 Nov 2026: "claims carry their numbers"). The builder
// writes a statistic into a sentence as [[shown|detail|id]]: `shown` is what the sentence
// says ("7 in 10", or a word such as "mostly"), `detail` is the count behind it, out of
// what, and where it was counted, and the optional `id` names site/data/stat-<id>.csv,
// the rows counted. rich(node, text) fills node with the sentence; each statistic is
// underlined with dots, and hovering, focusing or tapping it opens a small box above the
// line (above, so it does not cover the text below; it drops below only at the top of
// the screen). Everything else in the text stays plain text, never HTML.
const STAT = /\[\[([^|\]]+)\|([^|\]]+)(?:\|([a-z0-9-]+))?\]\]/g;
const HAS_STAT = new RegExp(STAT.source);   // no "g": a test that keeps no position between calls
function rich(node, text) {
  node.textContent = "";
  let last = 0;
  text = String(text ?? "");
  for (const m of text.matchAll(new RegExp(STAT.source, "g"))) {
    node.append(text.slice(last, m.index), statMark(m[1], m[2], m[3]));
    last = m.index + m[0].length;
  }
  node.append(text.slice(last));
  return node;
}
const plainText = text => String(text ?? "").replace(STAT, "$1");
let statOpen = null, statCount = 0;
function statMark(shown, detail, id) {
  const tipId = `stat-tip-${++statCount}`;
  const b = el("button", { type: "button", class: "stat", "aria-describedby": tipId, "aria-expanded": "false" }, shown);
  const tip = el("span", { class: "stat-tip", role: "tooltip", id: tipId }, detail);
  if (id) tip.append(" ", el("a", { href: `data/stat-${id}.csv` }, "The rows counted"), ".");
  tip.hidden = true;
  const place = () => {
    const r = b.getBoundingClientRect(), w = Math.min(352, window.innerWidth - 32);
    tip.style.width = w + "px";
    const h = tip.offsetHeight;
    tip.style.left = Math.max(16, Math.min(r.left + r.width / 2 - w / 2, window.innerWidth - w - 16)) + "px";
    tip.style.top = (r.top - h - 8 >= 8 ? r.top - h - 8 : r.bottom + 8) + "px";
  };
  const show = () => { if (statOpen && statOpen !== hide) statOpen(); tip.hidden = false; place(); b.setAttribute("aria-expanded", "true"); statOpen = hide; };
  const hide = () => { tip.hidden = true; b.setAttribute("aria-expanded", "false"); if (statOpen === hide) statOpen = null; };
  let pinned = false, over = false;
  b.addEventListener("mouseenter", () => { over = true; show(); });
  b.addEventListener("mouseleave", () => { over = false; setTimeout(() => { if (!pinned && !over && !tip.matches(":hover")) hide(); }, 150); });
  tip.addEventListener("mouseleave", () => { if (!pinned && !over) hide(); });
  b.addEventListener("focus", show);
  b.addEventListener("blur", () => setTimeout(() => { if (!pinned && !tip.contains(document.activeElement)) hide(); }, 150));
  b.addEventListener("click", e => { e.stopPropagation(); pinned = tip.hidden || !pinned; pinned ? show() : hide(); });
  b.addEventListener("keydown", e => { if (e.key === "Escape") { pinned = false; hide(); } });
  document.addEventListener("click", e => { if (!tip.hidden && !tip.contains(e.target) && e.target !== b) { pinned = false; hide(); } });
  window.addEventListener("scroll", () => { if (!tip.hidden) place(); }, { passive: true });
  return el("span", { class: "stat-wrap" }, b, tip);
}
// Any text on the page that carries [[...]] gets its statistics, wherever a page script
// wrote it (textContent, el(...), cards added by "Show more"), so no page has to call
// rich() itself. Runs once the page's scripts have run, then on every change.
function richText(root) {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const hits = [];
  for (let n = walker.nextNode(); n; n = walker.nextNode())
    if (n.textContent.includes("[[") && !n.parentElement?.closest("script,style,textarea,.stat-wrap")) hits.push(n);
  hits.forEach(n => { if (HAS_STAT.test(n.textContent)) { const s = rich(el("span"), n.textContent); if (s.querySelector(".stat-wrap")) n.replaceWith(...s.childNodes); } });
  document.querySelectorAll("[title*='[[']").forEach(e => e.title = plainText(e.title));
}
// The data sets and the speech engines, tinted wherever they are named in the text, so a
// reader can tell at a glance which is which (Noah, 18 Nov 2026): data sets a pale
// blue-grey, engines a pale sand with a dot in the engine's own chart colour. Not in
// transcripts (a speaker saying "Supreme Court" is not the data set), controls, charts or
// the rows of a data table. Case-sensitive, so "whisper" the verb is left alone; "Qwen 3.8"
// and "qwen3.8" (the AI judge) are not the engine Qwen3.
const NAME_TAGS = [
  [/\b(?:Supreme Court|EdAcc|CORAAL|Earnings-22)\b/, "dataset"],
  [/\b(?:Nemotron|Qwen3(?:-ASR)?(?![.\d])|Whisper(?: large-v3(?:-turbo)?)?|Parakeet|Granite|Canary(?:-Qwen-2\.5B)?)\b/, "engine"],
];
const NAME_RE = new RegExp(NAME_TAGS.map(([re]) => `(${re.source})`).join("|"), "g");
const NO_TAGS = "script,style,textarea,input,select,option,button,svg,code,pre,h1,nav,.site-nav,.name-tag," +
  ".compare-text,.compare-who,.compare-ref-head,.chip,.facet-chips,.listen-button,.source-button,.dataset-card .name," +
  ".table-wrap tbody,.stat-tip,.no-tags,[contenteditable]";
function engineKey(name) { return name.toLowerCase().replace(/[^a-z0-9].*$/, "").replace(/^qwen3.*/, "qwen3"); }
function nameTags(root) {
  if (root.nodeType === 1 && root.closest(NO_TAGS)) return;
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const hits = [];
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    NAME_RE.lastIndex = 0;
    if (NAME_RE.test(n.textContent) && !n.parentElement?.closest(NO_TAGS)) hits.push(n);
  }
  hits.forEach(n => {
    const text = n.textContent, parts = [];
    let last = 0;
    for (const m of text.matchAll(NAME_RE)) {
      parts.push(text.slice(last, m.index));
      const kind = m[1] ? "dataset" : "engine";
      const tag = el("span", { class: `name-tag ${kind}` }, m[0]);
      if (kind === "engine") tag.style.setProperty("--dot", `var(--${engineKey(m[0])}, var(--muted))`);
      parts.push(tag);
      last = m.index + m[0].length;
    }
    parts.push(text.slice(last));
    n.replaceWith(...parts.filter(p => p !== ""));
  });
}
// New text is tagged at most once a frame, and the observer drops the changes its own
// tagging makes: run straight from the observer, it froze the rating page in a loop
// with that page's own redrawing (18 Nov 2026, check_public.py).
const tagQueue = new Set();
let tagFrame = 0, tagWatch = null;
function queueTags(node) {
  if (node && node.nodeType === 1 && node.isConnected) tagQueue.add(node);
  if (!tagFrame) tagFrame = requestAnimationFrame(() => {
    tagFrame = 0;
    const roots = [...tagQueue].filter(n => n.isConnected && ![...tagQueue].some(o => o !== n && o.contains(n)));
    tagQueue.clear();
    roots.forEach(n => { NAME_RE.lastIndex = 0; if (NAME_RE.test(n.textContent)) nameTags(n); });
    if (tagWatch) tagWatch.takeRecords();   // our own changes: not new text
  });
}
// One line under the first statistic in plain view on a page, saying what the dotted
// underline is (3 Dec 2026: the box held the count, but nothing on most pages said it was there).
function statHint() {
  if (document.querySelector(".stat-hint")) return;
  // Not a card's error type: that box holds a definition, not a count.
  const first = [...document.querySelectorAll(".stat-wrap:not(.kind-term)")].find(s => !s.closest("details:not([open]), [hidden], footer"));
  if (!first) return;
  // Inside the same paragraph, on a line of its own in small type: a separate paragraph
  // pushed the first clip and the first card further down a phone's screen.
  const block = first.closest("p, li, figcaption, td, h2, h3");
  if (block) block.append(el("span", { class: "stat-hint" }, "Tap or hover over an underlined number for its count."));
}
document.addEventListener("DOMContentLoaded", () => {
  richText(document.body);
  statHint();
  nameTags(document.body);
  tagWatch = new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => {
    if (n.nodeType === 1 && !n.classList.contains("name-tag")) queueTags(n);
    else if (n.nodeType === 3 && n.parentNode && n.parentNode.nodeType === 1 && !n.parentNode.classList.contains("name-tag")) queueTags(n.parentNode);
  })));
  tagWatch.observe(document.body, { childList: true, subtree: true });
  new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => {
    if (n.nodeType === 3 ? n.textContent.includes("[[") : n.nodeType === 1 && n.textContent.includes("[[")) richText(n.nodeType === 3 ? n.parentNode : n);
  }))).observe(document.body, { childList: true, subtree: true });
});

// A paragraph whose text may hold links, written [words](page.html) by tools/finding_pages.py.
function prose(text, tag = "p") {
  const n = el(tag);
  String(text).split(/(?<!\[)\[([^\[\]]+)\]\(([^)\s]+)\)/).forEach((part, i, all) => {
    if (i % 3 === 0) n.append(part);
    else if (i % 3 === 1) n.append(el("a", { href: all[i + 1] }, part));
  });
  return n;
}

// One sentence, word by word as the score counts it, with its audio (tools/examples.py, sentence()).
// 4 Dec 2026 (Noah): in the same card as every other clip, so its top line, play button and
// waveform are where a reader has learned to find them.
function scored(root, s) {
  const grid = el("div", { class: "cards single scored" });
  root.append(grid);
  Cards.clip(grid, { kind: s.kind, kindLabel: s.kindLabel, kindTip: s.kindTip, title: s.title, where: s.where, heard: s.heard,
                     clip: s.clip, view: "sentence", peaks: s.peaks, hear: hearLink(s), share: s.share_page,
                     views: [{ key: "sentence", label: `${Math.round(s.to - s.from)} seconds`, from: s.from, to: s.to }] },
    player => {
      const words = el("p", { class: "scored-words" }, ...player.words({ w: s.words.map(w => [w[0], w[1], w[2], 0]) }));
      words.querySelectorAll(".word").forEach((n, i) => { if (s.words[i][3]) n.classList.add("missed"); });
      return { nodes: [
        el("p", { class: "scored-how" }, "As the score reads it: lower case, no punctuation, “wouldn't” as “would not”. Struck out: the words the engine missed."),
        words,
        el("div", { class: "scored-two" },
          el("p", {}, el("b", {}, `The score: ${s.share}% accurate`), `${s.engine} has ${s.right} of the ${s.n} words. It missed “${s.missed.join("” and “")}”, and each counts as one mistake.`),
          el("p", { class: "harm" }, el("b", {}, "The meaning: reversed"), s.why))] };
    });
}
