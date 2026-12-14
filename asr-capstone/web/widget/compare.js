// Compare: the reference transcript's words beside one or more engines', marked the same way on
// every page. Pairs with Listen: engine words carry times, so they light up as
// the clip plays, and a word that differs from the record is highlighted.
//
//   card.append(Compare.lines(player, [
//     {who: "Record", label: "Reference transcript (...)", by: "as transcribed by ...",
//      before: "...", mark: "the passage", after: "..."},          // label/by: tools/reference_by.py
//     {who: "Qwen3", w: [[word, start, end, off], ...]},
//   ]));
//
// "Show normalized text": a line that also carries `n` (tools/build_site.py) can show
// each word as the error rate compares it. Text as written is the default (14 Nov 2026,
// replacing normalized-by-default: normalized cards contradicted their own titles). Each
// .compare box keeps its own choice: Compare.toggle(box) is the box's own checkbox,
// and Compare.setNormalized(on) sets every box on the page (the page's box).
// While normalized text shows, the characters normalization wrote in ("iste" in
// "mister" for "Mr.") get a faint shade, which the error highlight covers.
//
// Lines after the reference and the first engine sit behind a click when
// lines(..., {focus: true}): a card is about one engine, and a second engine at
// the same size read as a second finding (Noah, 13 Nov 2026).

const Compare = (() => {
  const COLOUR = { Record: "--record", Qwen3: "--qwen3", Whisper: "--whisper", Parakeet: "--parakeet", Nemotron: "--nemotron",
                   Canary: "--canary", Granite: "--granite" };

  function el(tag, attrs = {}, ...kids) {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    for (const k of kids) n.append(k);
    return n;
  }

  // ---- normalized text -----------------------------------------------------------
  // Each word keeps both of its forms on its span: data-o as written (orthographic)
  // and data-n normalized. Most words only lose capitals and punctuation, which
  // simple() does here; `n` lists the rest by position: "" for a filler that
  // normalizes to nothing, "do not" for "don't". A word with nothing left is hidden
  // but keeps its span, so the highlighting and the clip's word times still line up.
  const REFERENCE = "Reference transcript ([[“ground truth”|…according to a fallible human.]])";
  let normalized = false;  // the choice for a box that has not been set on its own
  const simple = w => w.toLowerCase().replace(/[^a-z0-9']/g, "");
  function both(span, written, norm) {
    span.dataset.o = written;
    span.dataset.n = norm;
  }

  // The normalized text with the characters normalization wrote in shaded. Capitals
  // and dropped punctuation are left out: normalization lower-cases every word, so
  // shading that would cover whole lines. Found by the longest common subsequence of
  // the written text (lower case, punctuation gone) and the normalized text.
  function shaded(written, norm) {
    const a = written.toLowerCase().replace(/[^\p{L}\p{N}' ]/gu, "").replace(/\s+/g, " ").trim();
    const b = norm;
    if (a === b || !b) return [b];
    if (a.length * b.length > 250000) return [b];   // too long to compare cheaply: unshaded
    const n = a.length, m = b.length, L = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
    for (let i = n - 1; i >= 0; i--)
      for (let j = m - 1; j >= 0; j--)
        L[i][j] = a[i] === b[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
    const added = new Array(m).fill(true);
    for (let i = 0, j = 0; i < n && j < m;) {
      if (a[i] === b[j]) { added[j] = false; i++; j++; }
      else if (L[i + 1][j] >= L[i][j + 1]) i++;
      else j++;
    }
    const out = [];
    for (let j = 0; j < m;) {
      let k = j;
      while (k < m && added[k] === added[j]) k++;
      out.push(added[j] ? el("span", { class: "norm-ch" }, b.slice(j, k)) : b.slice(j, k));
      j = k;
    }
    return out;
  }

  function isOn(node) {
    const box = node.closest && node.closest(".compare");
    return box && box.dataset.norm !== undefined ? box.dataset.norm === "1" : normalized;
  }
  function draw(root) {
    root.querySelectorAll("[data-n]").forEach(s => {
      const on = isOn(s);
      s.textContent = "";
      if (on && s.dataset.n) s.append(...shaded(s.dataset.o, s.dataset.n));
      else s.textContent = (on ? s.dataset.n : s.dataset.o) || (s.tagName === "MARK" ? "(nothing)" : "");
      s.classList.toggle("norm-gone", on && !s.dataset.n && s.tagName !== "MARK");
    });
  }
  function setBox(box, on) {
    box.dataset.norm = on ? "1" : "0";
    const tick = box.parentElement && box.parentElement.querySelector(":scope > .norm-card input");
    if (tick) tick.checked = on;
    draw(box);
  }
  function setNormalized(on) {
    normalized = Boolean(on);
    document.querySelectorAll(".compare").forEach(box => setBox(box, normalized));
    draw(document);
  }

  // A card's own "Show normalized text" box, for the .compare box that lines() made.
  const TIP = "Normalized text is what the word error rate is computed on: lower case, no punctuation, " +
    "no speaker labels, fillers such as “uh” removed, contractions spelled out, numbers as digits. " +
    "A faint shade marks the characters normalization wrote in. Untick to see this card's text as written.";
  function toggle(box) {
    const tick = el("input", { type: "checkbox" });
    tick.checked = isOn(box);
    tick.addEventListener("change", () => setBox(box, tick.checked));
    return el("label", { class: "norm-toggle norm-card", title: TIP }, tick, "Show normalized text");
  }

  function line(player, row) {
    const text = el("div", { class: "compare-text" });
    if (row.mark !== undefined) {
      const parts = { before: row.before ? el("span", { class: "ctx" }, row.before) : null,
                      mark: el("mark", {}, row.mark || "(nothing)"),
                      after: row.after ? el("span", { class: "ctx" }, row.after) : null };
      if (parts.before) text.append(parts.before, " ");
      text.append(parts.mark);
      if (parts.after) text.append(" ", parts.after);
      if (row.norm) for (const k of Object.keys(parts)) if (parts[k]) both(parts[k], row[k] || "", row.norm[k] || "");
    } else if (player && row.w) {
      text.append(...player.words(row));
    } else if (row.w) {
      // No clip (audio that may not be shared): the words alone, still marked.
      row.w.forEach(([word, , , off], i) => {
        if (i) text.append(" ");
        text.append(el("span", { class: "word" + (off ? " off" : "") }, word));
      });
    } else {
      text.append(row.t || "");
    }
    if (row.n && row.w) {
      const spans = text.querySelectorAll(".word");
      if (spans.length === row.w.length) spans.forEach((s, i) => {
        const written = row.w[i][0];
        both(s, written, row.n[i] !== undefined ? row.n[i] : simple(written));
      });
    }
    draw(text);
    // The reference line is the yardstick, not another engine: it spans the card in a
    // shaded band, under a heading that says what it is and who transcribed it.
    if (row.who === "Record") {
      const head = el("div", { class: "compare-ref-head" }, el("span", { class: "compare-ref-title" }, row.label || REFERENCE));
      if (row.by) head.append(el("span", { class: "compare-ref-by" }, row.by));
      return el("div", { class: "compare-line compare-ref", "data-who": "Record" }, head, text);
    }
    const colour = COLOUR[row.who];
    const who = el("div", { class: "compare-who" }, row.label || row.who);
    if (colour) who.style.setProperty("--who", "var(" + colour + ")");
    return el("div", { class: "compare-line" }, who, text);
  }

  // ---- the proofreader's circle (14 Nov 2026) --------------------------------------
  // A card circles its engine's error in red, the way a proofreader circles a wrong word,
  // and adds nothing to the engine's text: the right words are in the reference above.
  // Where the engine left words out there is nothing to circle, so a small red circle
  // marks the gap. (Replaces striking the word and writing the record's words after it:
  // a newcomer could not tell which words were the engine's.) The two lines are lined up
  // word by word on their normalized forms (as the error rate compares them), so "Mr."
  // and "mister" agree. Only the difference the card is about (the one touching the
  // record's highlighted passage, else the largest) is circled; smaller differences keep
  // a pale tint.
  function tokens(spans) {
    const out = [];
    spans.forEach((s, i) => {
      const n = s.dataset.n !== undefined ? s.dataset.n : simple(s.dataset.o || s.textContent);
      n.split(/\s+/).filter(Boolean).forEach(t => out.push([t, i]));
    });
    return out;
  }
  function runs(a, b) {
    const n = a.length, m = b.length;
    const L = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
    for (let i = n - 1; i >= 0; i--)
      for (let j = m - 1; j >= 0; j--)
        L[i][j] = a[i][0] === b[j][0] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
    const out = [], pairs = [];
    let run = { ref: new Set(), eng: new Set(), after: -1 }, lastEng = -1;
    const flush = () => { if (run.ref.size || run.eng.size) out.push(run); run = { ref: new Set(), eng: new Set(), after: lastEng }; };
    let i = 0, j = 0;
    while (i < n || j < m) {
      if (i < n && j < m && a[i][0] === b[j][0]) { flush(); pairs.push([a[i][1], b[j][1]]); lastEng = b[j][1]; run.after = lastEng; i++; j++; }
      else if (j >= m || (i < n && L[i + 1][j] >= L[i][j + 1])) { run.ref.add(a[i][1]); i++; }
      else { run.eng.add(b[j][1]); j++; }
    }
    flush();
    // A word only partly matched ("wouldn't" is "would not"; the engine wrote "would")
    // belongs to the difference whole: the engine's "would" is the word to strike.
    for (const r of out) {
      for (const [ri, ej] of pairs) {
        if (r.ref.has(ri)) r.eng.add(ej);
        if (r.eng.has(ej)) r.ref.add(ri);
      }
    }
    return out;
  }
  function proof(refText, engText) {
    const R = [...refText.querySelectorAll(".word")], E = [...engText.querySelectorAll(".word")];
    if (!R.length || !E.length) return false;
    const a = tokens(R), b = tokens(E);
    if (!a.length || !b.length || a.length * b.length > 400000) return false;
    const own = k => E[k].classList.contains("passage");
    const all = runs(a, b).filter(r => r.ref.size || [...r.eng].some(k => E[k].classList.contains("off") || own(k)));
    if (!all.length) return false;
    let main = all.filter(r => [...r.ref].some(k => R[k].classList.contains("passage")));
    // An insertion has no passage in the reference; the engine's own added words carry the
    // mark instead (6 Dec 2026). Before this the largest difference in the clip was circled,
    // which could be another one, outside the short clip, where the ring is not shown.
    if (!main.length) main = all.filter(r => [...r.eng].some(own));
    // 13 Dec 2026: a card about words the scoring counts as the same ("Article I" and "Article One")
    // has its words marked and no difference at them. Nothing is circled then. Until now the largest
    // other difference in the clip was, and on that card a red circle sat a line above the point.
    if (!main.length && (R.some(n => n.classList.contains("passage")) || E.some(own_ => own_.classList.contains("passage")))) return true;
    if (!main.length) main = [all.reduce((x, y) => (y.ref.size + y.eng.size > x.ref.size + x.eng.size ? y : x))];
    for (const r of main) {
      const eng = [...r.eng].sort((x, y) => x - y);
      if (eng.length) {
        // Circle the engine's words, the spaces between them included, in one ring.
        const first = E[eng[0]], last = E[eng[eng.length - 1]];
        const ring = el("span", { class: "proof-ring" });
        if (first.dataset.s !== undefined) ring.dataset.s = first.dataset.s;
        first.before(ring);
        for (let n = first; n;) { const next = n === last ? null : n.nextSibling; ring.append(n); n = next; }
        ring.prepend(el("span", { class: "sr-only" }, "circled, the engine's error: "));
        eng.forEach(k => E[k].classList.add("circled"));
      } else {
        // Words left out: a small circle in the gap, after the engine's last word before it.
        const anchor = r.after >= 0 ? E[r.after] : null;
        const gap = el("span", { class: "proof-gap", role: "img", "aria-label": "words left out here" });
        const t = anchor ? anchor.dataset.s : E[0].dataset.s;
        if (t !== undefined) gap.dataset.s = t;
        if (anchor) anchor.after(" ", gap); else E[0].before(gap, " ");
      }
    }
    return true;
  }

  function lines(player, rows, { key = true, focus = false } = {}) {
    const box = el("div", { class: "compare" });
    box.dataset.norm = normalized ? "1" : "0";
    const engines = rows.filter(r => r.who !== "Record");
    const lead = focus ? engines.slice(0, 1) : engines;
    rows.forEach((row, i) => {
      if (row.who !== "Record" && !lead.includes(row)) return;
      box.append(line(player, row));
      if (row.who === "Record" && i < rows.length - 1)
        box.append(el("p", { class: "compare-engines-head" }, lead.length > 1 ? "What the engines wrote" : "What the engine wrote"));
    });
    // Cards (focus) carry the proof mark on their one engine's line ("How to read a card" explains it).
    const refText = box.querySelector(".compare-ref .compare-text");
    const engLine = [...box.querySelectorAll(":scope > .compare-line")].find(n => !n.classList.contains("compare-ref"));
    if (focus && refText && engLine && proof(refText, engLine.querySelector(".compare-text"))) {
      box.classList.add("proofed");
    }
    const rest = engines.filter(r => !lead.includes(r));
    if (rest.length) {
      const names = rest.map(r => r.label || r.who).join(", ");
      const note = rest.length === 1 && rest[0].note ? ` (${rest[0].note})` : "";
      const more = el("details", { class: "compare-more" },
        el("summary", {}, `For comparison: ${names}`, el("span", { class: "compare-more-note" }, note)));
      rest.forEach(row => more.append(line(player, row)));
      box.append(more);
    }
    draw(box);
    if (!key) return box;
    return el("div", {}, box, el("p", { class: "compare-key" },
      "The word being spoken lights up as the clip plays; click a word to play from it. " +
      "A yellow highlight marks an engine's word that differs from the reference transcript."));
  }

  // shaded() is shared with the whole-recording pages (tools/explorer_page/explorer.js).
  return { lines, line, setNormalized, toggle, shaded };
})();
