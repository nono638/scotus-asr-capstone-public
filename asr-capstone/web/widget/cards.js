// Cards: one failure to hear, drawn the same way on every page. Uses Listen and
// Compare, so load those first.
//
//   Cards.failure(grid, {
//     kindLabel: "negation error", kindTip: "A “not” lost or added, ...",   // "Error type: negation error", the tip on hover
//     title: "Whisper deleted “not”",
//     where: "Rochester interview ROC_se0_ag1_f_01_1, 12:03 in",
//     explanation: "One plain sentence.", heard: false,
//     notes: ["Found by the rule for negation", "Sonnet: opposite, severity 4"],
//     clip: "clips/failures/coraal/meaning-....mp3",     // null: no audio, text only
//     views: [{key: "short", label: "16 seconds", from, to}, {key: "long", label: "31 seconds", from, to}],
//     view: "short",
//     lines: [{who: "Record", w: [[word, start, end, 2], ...], n: {"3": "do not"}},   // n: see compare.js
//             {who: "Whisper", w: [[word, start, end, off], ...], n: {}},          // the card's engine
//             {who: "Qwen3", w: [...], n: {}, note: "..."}],                       // behind a click
//     hear: "https://...#rec=...&t=723",                 // optional: the whole recording
//     peaks: {short: [0.4, ...], long: [...]},           // optional: the waveform, per view
//   });
//
// Each card is an <article class="failure-card">; the page lays out the grid.

// 25 Nov 2026 (Noah: "the cards should lead with as little writeup as possible", and "a link that
// says see this in context of the full audio"): title, player, the two transcripts, two buttons;
// the rest folds under "About this error".
//
// 4 Dec 2026 (Noah: "all audio players should be cards that are playable and standardized so
// that the user gets familiar with it quickly"; "each card should say 'error type: ...' ...
// Each error type should have a standardized hover text that explains what it is"): every clip
// on the site sits in the one frame below (Cards.clip), whatever it shows under the waveform,
// and a card's top line names its error type, with the type's definition in a box on hover,
// tap or keyboard focus (the same box the underlined numbers use).

const Cards = (() => {
  function el(tag, attrs = {}, ...kids) {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    for (const k of kids) n.append(k);
    return n;
  }

  // The button into the whole recording, at this card's moment.
  function context(href) {
    return el("a", { class: "card-context", href, target: "_blank", rel: "noopener" }, "See this in context of the full audio");
  }

  // The clip as a waveform (1 Dec 2026, Noah: the front page's waveform on every card): the
  // loudness of equal slices of the length in use (tools/build_site.py, card_peaks()), the
  // record's words in question shaded yellow, and what has played filled in. Redrawn when
  // the length changes, so the longer clip gets its own bars. Clicking plays from that point.
  function wave(player, c, peaks) {
    const SVG = "http://www.w3.org/2000/svg";
    const box = el("div", { class: "wave" });
    const svg = document.createElementNS(SVG, "svg");
    svg.setAttribute("preserveAspectRatio", "none");
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "The clip's waveform. The yellow band is where the engine goes wrong; click to play from a point.");
    box.append(svg);
    let bars = [], view = null, filled = 0;
    const current = () => c.views.find(v => v.key === player.view) || c.views[0];
    function draw() {
      const v = current();
      if (v === view) return;
      view = v;
      svg.replaceChildren();
      filled = 0;
      const heights = peaks[v.key] || [], W = 10 * heights.length || 600, span = v.to - v.from;
      svg.setAttribute("viewBox", `0 0 ${W} 100`);
      const marked = l => ((l || {}).w || []).filter(w => w[3] === 2 && w[2] > v.from && w[1] < v.to);
      // The record's words in question; for an insertion it has none, so the engine's own (6 Dec 2026).
      let passage = marked((c.lines || []).find(l => l.who === "Record"));
      if (!passage.length) passage = marked((c.lines || []).find(l => l.who !== "Record"));
      if (passage.length) {
        const a = (Math.min(...passage.map(w => w[1])) - v.from) / span * W;
        const b = (Math.max(...passage.map(w => w[2])) - v.from) / span * W;
        const band = document.createElementNS(SVG, "rect");
        band.setAttribute("class", "err");
        band.setAttribute("x", Math.max(0, a - 6)); band.setAttribute("width", Math.max(12, b - a + 12));
        band.setAttribute("y", 0); band.setAttribute("height", 100); band.setAttribute("rx", 6);
        svg.append(band);
      }
      bars = heights.map((p, i) => {
        const h = Math.max(4, p * 92);
        const r = document.createElementNS(SVG, "rect");
        r.setAttribute("class", "bar");
        r.setAttribute("x", i * 10 + 1.5); r.setAttribute("width", 7);
        r.setAttribute("y", (100 - h) / 2); r.setAttribute("height", h); r.setAttribute("rx", 3);
        svg.append(r);
        return [r, v.from + span * i / heights.length];
      });
    }
    // Only the bars that change are touched: this runs every frame while a clip plays.
    function paint(t) {
      let n = 0;
      while (t >= 0 && n < bars.length && bars[n][1] <= t) n++;
      for (let i = Math.min(n, filled); i < Math.max(n, filled); i++) bars[i][0].classList.toggle("done", i < n);
      filled = n;
    }
    svg.addEventListener("click", e => {
      const b = svg.getBoundingClientRect(), v = current();
      player.playFrom(v.from + (v.to - v.from) * (e.clientX - b.left) / b.width);
    });
    // Joined onto whatever the page already asked the player to tell it.
    const o = player.opts, { onPlayed, onTime, onState } = o;
    o.onPlayed = key => { draw(); if (onPlayed) onPlayed(key); };
    o.onTime = t => { paint(t); if (onTime) onTime(t); };
    o.onState = on => { if (!on) paint(-1); if (onState) onState(on); };
    draw();
    return box;
  }

  // The top line. An error type says so and carries its definition; any other label stands alone.
  function kindLine(c) {
    const p = el("p", { class: "card-kind" });
    if (!c.kindTip) { p.append(c.kindLabel || ""); return p; }
    // statMark (tools/site_page/site.js) draws the box; without it the browser's own tooltip.
    const term = typeof statMark === "function" ? statMark(c.kindLabel, c.kindTip) : el("span", { title: c.kindTip }, c.kindLabel);
    term.classList.add("kind-term");
    p.append("Error type: ", term);
    return p;
  }

  // The frame every clip sits in: top line, title, the play buttons, the waveform, then what this
  // clip shows (body(player) returns { nodes, about }), the two buttons, and the rest folded.
  function clip(grid, c, body) {
    const card = el("article", { class: "failure-card", "data-kind": c.kind || "" });
    // 13 Dec 2026: a card that shows no engine's error (how words are counted, a moment that is hard
    // to settle, a person's slip) is not red: red is kept for "an engine got this wrong".
    if (c.tone) card.dataset.tone = c.tone;
    card.append(kindLine(c), el("h3", {}, c.title));
    const player = Listen.create(card, { clip: c.clip || null, views: c.views, view: c.view });
    const parts = body(player) || {};
    const waveform = c.clip && c.peaks ? wave(player, c, c.peaks) : null;
    if (waveform) waveform.classList.add("card-wave");
    card.append(player.controls(c.clip ? "" : "Show"), ...(waveform ? [waveform] : []), ...(parts.nodes || []));
    player.fit();
    // 6 Dec 2026 (Noah: "the card should have perhaps a one-sentence explanation of what is going
    // on with this error and then perhaps a caret where they can read a few more sentences about
    // it, like what Sonnet thought about it"): the sentence is on the card, under the transcripts;
    // the fold holds the rest, each part named. Before this the sentence was inside the fold (25 Nov).
    if (c.explanation) card.append(el("p", { class: "card-explain" }, c.explanation));
    const row = el("div", { class: "card-actions" });
    if (c.hear) row.append(context(c.hear));
    if (c.share) row.append(...share(c));
    if (row.childNodes.length) card.append(row);
    const about = el("details", { class: "card-about" }, el("summary", {}, c.about || "More about this error"));
    const part = (label, text) => about.append(el("p", { class: "card-where" }, el("b", {}, label + ": "), text));
    const notes = c.notes || [], judged = notes.filter(n => /^(Sonnet|Qwen)\b/.test(n));
    const found = notes.filter(n => !judged.includes(n));
    if (judged.length) part("What the AI judges said, from the text", judged.join(" · "));
    if (found.length) part("How it was found", found.join(" · "));
    if (c.where) part("Where", c.where);
    about.append(...(parts.about || []));
    if (c.share) about.append(el("p", { class: "card-where" }, el("a", { href: c.share }, "This card's own page")));
    if (about.childNodes.length > 1) card.append(about);
    const said = c.said === undefined ? (c.heard ? "Checked by ear." : "Not yet checked by ear.") : c.said.trim();
    if (said) card.append(el("p", { class: "card-heard" }, said));
    grid.append(card);
    return card;
  }

  function failure(grid, c) {
    return clip(grid, c, player => {
      const lines = Compare.lines(player, c.lines, { key: false, focus: !c.all });
      return { nodes: [lines], about: [Compare.toggle(lines)] };
    });
  }

  // "Share this card": on a phone the share sheet; elsewhere it copies the address.
  function share(c) {
    const button = el("button", { type: "button", class: "share-card" }, "Share this card");
    const said = el("span", { class: "share-said", "aria-live": "polite" });
    const tidy = location.protocol.startsWith("http") && !location.pathname.endsWith(".html");
    const url = () => { const u = new URL(c.share, location.href).href; return tidy ? u.replace(/\.html$/, "") : u; };
    button.addEventListener("click", async () => {
      const data = { title: c.title, text: c.explanation || c.title, url: url() };
      if (navigator.share && matchMedia("(pointer: coarse)").matches) {
        try { await navigator.share(data); return; } catch (e) { if (e.name === "AbortError") return; }
      }
      try {
        await navigator.clipboard.writeText(data.url);
        said.textContent = "Link copied";
        setTimeout(() => { said.textContent = ""; }, 2500);
      } catch (e) {
        location.href = data.url;
      }
    });
    return [button, said];
  }

  return { failure, clip, context, share, wave };
})();
