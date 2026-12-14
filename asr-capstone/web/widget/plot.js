// Charts drawn in the page from plain rows of data (Noah, 12 Dec 2026: clicking a point "can take
// you to the right audio", hover text "telling you about the data point", "filtering out data does
// rescale the visualization", and "implemented in a way that allows for future data to be added").
//
//   Plot.draw(root, spec, { heading: "h3" });
//
// A spec is data, not a drawing: tools/site_charts.py writes one per chart.
//   form     "bars" | "dots" | "lines" | "ranges" | "scatter" | "stack"
//   rows     [{ f: panel, c: category, g: place within the category, s: what its colour stands for,
//               v: variant (a second rule, a held-out sample), y, lo, hi, x (scatter only),
//               e: engine, d: data set, n: name for the hover, tip: [lines], open: [corpus, recording],
//               href }]
//   colours  { key: CSS colour } for every s        variants { key: { label, style } }
//   value    { label, suffix, digits, zero, fixed: [lo, hi], cap, log, ticks }
//   xaxis    the same for a scatter's x             key: [{ label, c, style }]
//   refs     [{ v, label }] lines on the value axis diag, cross, medians: switches
// Nothing here knows an engine's or a data set's name. The buttons are whatever "e" and "d" values
// the rows hold, so a new engine or data set in the data shows up with its own button, bar and
// colour. Switching one off takes its rows out, and the panels, places and axis are worked out again.
//
// 13 Dec 2026: a chart is drawn to the width it has. Until then every chart was 1,000 units wide and
// never less than 760 pixels, so a phone showed its left half with nothing to say the rest was there.
// Under NARROW pixels one unit is one pixel, so the type keeps its size; the panels go one under
// another when they no longer fit side by side; and a chart of ranges or stacked bars writes each
// row's name over the row. A chart with too many places for the screen keeps the width it needs and
// says that it scrolls sideways.
const Plot = (() => {
  const NS = "http://www.w3.org/2000/svg";
  const S = (tag, attrs = {}, text) => {
    const n = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) if (v !== undefined && v !== null && v !== false) n.setAttribute(k, v);
    if (text !== undefined) n.textContent = text;
    return n;
  };
  const H = (tag, cls, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  };
  const uniq = a => [...new Set(a)];
  const WIDE = 1000, NARROW = 760;

  // Round steps for an axis: 1, 2, 2.5 or 5 times a power of ten.
  function ticks(lo, hi, want = 5) {
    const span = hi - lo || 1, raw = span / want, p = Math.pow(10, Math.floor(Math.log10(raw)));
    const step = [1, 2, 2.5, 5, 10].map(m => m * p).find(s => span / s <= want + 1) || 10 * p;
    const out = [];
    for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + step * 1e-9; v += step) out.push(+v.toFixed(10));
    return out;
  }
  const fmt = (a, v) => {
    const d = a.digits ?? (Math.abs(v) >= 100 ? 0 : Math.abs(v) >= 10 ? 1 : 2);
    return (a.prefix || "") + v.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d }) + (a.suffix || "");
  };
  const tickText = (a, v) => (a.prefix || "") + (+v.toFixed(6)).toLocaleString("en-US") + (a.suffix || "");

  function scale(a, values, px0, px1) {
    let lo, hi;
    if (a.fixed) [lo, hi] = a.fixed;
    else {
      const vs = values.filter(v => v !== null && v !== undefined && isFinite(v));
      lo = vs.length ? Math.min(...vs) : 0;
      hi = vs.length ? Math.max(...vs) : 1;
      if (a.cap) hi = Math.min(hi, a.cap);
      if (a.symmetric) { hi = Math.max(Math.abs(lo), Math.abs(hi)); lo = -hi; }
      if (a.log) { lo = lo / 1.15; hi = hi * 1.15; }
      else {
        const pad = (hi - lo || Math.abs(hi) || 1) * 0.08;
        lo = a.zero === false ? lo - pad : Math.min(0, lo);
        hi = a.cap && hi >= a.cap ? a.cap : hi + pad;
        if (a.symmetric) lo = -hi;
      }
    }
    const t = a.log ? (a.ticks || [0.5, 1, 2, 4, 8]).filter(v => v >= lo && v <= hi) : ticks(lo, hi);
    if (!a.log && !a.fixed && !a.cap) { lo = Math.min(lo, t[0]); hi = Math.max(hi, t[t.length - 1]); }
    const f = a.log ? v => (Math.log(v) - Math.log(lo)) / (Math.log(hi) - Math.log(lo)) : v => (v - lo) / (hi - lo);
    return { at: v => px0 + f(v) * (px1 - px0), ticks: t, lo, hi };
  }

  // Words on two lines when one is too long for its place.
  function wrap(text, chars) {
    if (text.length <= chars || !text.includes(" ")) return [text];
    const words = text.split(" ");
    let best = 1, gap = Infinity;
    for (let i = 1; i < words.length; i++) {
      const g = Math.abs(words.slice(0, i).join(" ").length - words.slice(i).join(" ").length);
      if (g < gap) { gap = g; best = i; }
    }
    return [words.slice(0, best).join(" "), words.slice(best).join(" ")];
  }
  // As many lines as it takes, for a narrow chart: each as long as fits.
  function fold(text, chars) {
    const out = [];
    for (const word of text.split(" ")) {
      if (out.length && (out[out.length - 1] + " " + word).length <= chars) out[out.length - 1] += " " + word;
      else out.push(word);
    }
    return out;
  }
  const jitter = i => { const x = Math.sin(i * 12.9898 + 4.1) * 43758.5453; return x - Math.floor(x) - 0.5; };
  const median = v => { const s = [...v].sort((a, b) => a - b), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };

  function draw(root, spec, o = {}) {
    // A dot that stands for a recording points into spec.recs: [data set, id, name, a line about it,
    // whether its audio plays, its length].
    if (spec.recs) spec.rows.forEach(r => {
      if (r.r === undefined || r.open) return;
      const q = spec.recs[r.r];
      r.n = q[2] + (r.e ? " · " + r.e : "");
      r.tip = [q[3], q[5], ...(r.tip || [])].filter(Boolean);
      r.open = [q[0], q[1]];
      r.go = q[4] ? "Click to open this recording and hear it" : "Click to open this recording's transcripts";
    });
    const fig = H("figure", "fig-chart plot no-tags");
    fig.id = "chart-" + spec.id;
    fig.append(H(o.heading || "h3", "fig-title", spec.title));
    if (spec.sub) fig.append(H("p", "fig-sub", spec.sub));
    const controls = H("div", "facet-controls"), box = H("div", "fig-box"), scroll = H("div", "fig-scroll");
    const sideways = H("p", "fig-sideways", "This chart is wider than the screen. Swipe it sideways to see the rest.");
    sideways.hidden = true;
    const axisSaid = H("p", "fig-sideways");
    axisSaid.hidden = true;
    let drawnFor = null;      // the width the chart was last drawn for: null is the full 1,000 units
    const room = () => { const w = scroll.clientWidth; return w && w < NARROW ? Math.max(300, Math.round(w)) : null; };
    const tip = H("div", "chart-tip");
    tip.hidden = true;
    const said = H("p", "facet-note");
    said.setAttribute("aria-live", "polite");
    box.append(scroll, tip);
    const col = k => spec.colours[k] || "var(--muted)";
    const vstyle = r => (spec.variants && spec.variants[r.v] && spec.variants[r.v].style) || "solid";
    const value = spec.value || {};
    const horizontal = spec.form === "ranges" || spec.form === "stack";

    // The filter buttons: one group for each of "e" (engines) and "d" (data sets) that the rows have.
    const off = { e: new Set(), d: new Set() };
    const groups = [["e", "Engines"], ["d", "Data sets"]].map(([field, label]) => ({ field, label, names: uniq(spec.rows.map(r => r[field]).filter(Boolean)) }))
      .filter(g => g.names.length > 1);
    // A chart may open with only some switched on (spec.start: { d: ["Supreme Court"] }).
    for (const g of groups) {
      const first = spec.start && spec.start[g.field];
      if (first && first.some(n => g.names.includes(n))) g.names.filter(n => !first.includes(n)).forEach(n => off[g.field].add(n));
    }
    for (const g of groups) {
      const group = H("div", "facet-group");
      group.setAttribute("role", "group");
      group.setAttribute("aria-label", g.label);
      group.append(H("span", "facet-label", g.label));
      const chips = H("div", "facet-chips");
      for (const name of g.names) {
        const b = H("button", "facet-chip");
        b.type = "button";
        b.setAttribute("aria-pressed", String(!off[g.field].has(name)));
        const i = H("i");
        i.setAttribute("aria-hidden", "true");
        i.style.setProperty("--c", spec.colours[name] || "var(--muted)");
        b.append(i, name);
        b.addEventListener("click", () => {
          const set = off[g.field];
          if (!set.has(name) && g.names.filter(n => !set.has(n)).length === 1) return;     // the last one stays on
          set.has(name) ? set.delete(name) : set.add(name);
          b.setAttribute("aria-pressed", String(!set.has(name)));
          render();
        });
        chips.append(b);
      }
      group.append(chips);
      controls.append(group);
    }
    if ((spec.key || []).length) {
      const group = H("div", "facet-group fig-key");
      for (const k of spec.key) {
        const item = H("span", "fig-key-item"), i = H("i", "fig-swatch fig-" + (k.kind || "box") + (k.style === "hollow" ? " hollow" : "") + (k.style === "dash" ? " dash" : "") + (k.style === "pale" ? " pale" : ""));
        i.style.setProperty("--c", k.c || "var(--muted)");
        item.append(i, k.label);
        group.append(item);
      }
      controls.append(group);
    }
    if (controls.children.length) fig.append(controls);
    fig.append(said, axisSaid, sideways, box);

    function mark(node, r) {
      node.__row = r;
      node.classList.add("plot-mark");
      node.setAttribute("tabindex", "0");
      const link = r.href || (r.open && typeof hearLink === "function" && hearLink({ corpus: r.open[0], recording: r.open[1], start: r.open[2] || 0 }));
      if (link) { node.__href = link; node.classList.add("plot-link"); node.setAttribute("role", "link"); }
      node.setAttribute("aria-label", (r.n || [r.f, r.c, r.s !== r.c ? r.s : ""].filter(Boolean).join(", ")) + ": " + said_value(r));
      return node;
    }
    const said_value = r => spec.form === "scatter" ? `${fmt(spec.xaxis, r.x)}, ${fmt(value, r.y)}` : fmt(value, r.y);

    function paint(g, r, shape) {       // a mark's fill and outline, by its variant
      const c = col(r.s), st = vstyle(r);
      if (st === "hollow") { shape.setAttribute("fill", "var(--card)"); shape.setAttribute("stroke", c); shape.setAttribute("stroke-width", 2.2); }
      else { shape.setAttribute("fill", c); if (st === "pale") shape.setAttribute("fill-opacity", 0.38); }
      g.append(mark(shape, r));
    }

    function render() {
      const rows = spec.rows.filter(r => !(r.e && off.e.has(r.e)) && !(r.d && off.d.has(r.d)));
      const facets = (spec.facets || uniq(spec.rows.map(r => r.f))).filter(f => rows.some(r => r.f === f));
      const cats = (spec.cats || uniq(spec.rows.map(r => r.c))).filter(c => rows.some(r => r.c === c));
      const slots = (spec.slots || uniq(spec.rows.map(r => r.g))).filter(g => rows.some(r => r.g === g));
      const nf = Math.max(1, facets.length);
      const hasTitles = facets.some(Boolean);
      drawnFor = room();
      const narrow = drawnFor !== null;
      let W = narrow ? drawnFor : WIDE;
      // On a narrow screen a row's name goes over the row, at the width of the chart.
      const above = narrow && horizontal, nameChars = above ? Math.max(12, Math.floor((W - 20) / 7.2)) : 30;
      const nameLines = above ? Math.max(...cats.map(c => wrap(String(c), nameChars).length), 1) : 0;
      const longest = Math.max(...cats.map(c => Math.max(...wrap(String(c), horizontal ? 30 : 99).map(s => s.length))), 4);
      const vals = rows.flatMap(r => [r.y, r.lo, r.hi]).concat((spec.refs || []).map(x => x.v));
      // Room on the left for the longest figure on the value axis ("300 hours" needs more than "5%").
      const widest = horizontal ? 0 : Math.max(...scale(value, vals, 0, 1).ticks.map(t => tickText(value, t).length));
      let left = above ? 10 : horizontal ? Math.min(330, 24 + longest * 7.4) : Math.max(narrow ? 50 : 62, (narrow ? 30 : 36) + widest * 7.4);
      const right = horizontal ? (narrow ? 64 : 76) : (narrow ? 10 : 16);
      const gap = 22;
      // How wide one panel has to be to hold its places, and so how many panels fit side by side.
      const need = horizontal ? 210 : spec.form === "scatter" ? 230
        : Math.max(150, cats.length * (spec.form === "bars" ? Math.max(1, slots.length) * 13 + 8 : spec.form === "dots" ? 30 : 26));
      const cols = narrow ? Math.max(1, Math.min(nf, Math.floor((W - left - right + gap) / (need + gap)))) : nf;
      const nrows = Math.ceil(nf / cols);
      const forced = narrow && cols === 1 && W - left - right < need;     // too many places: wider than the screen
      if (forced) W = Math.ceil(left + right + need);
      let pw = (W - left - right - gap * (cols - 1)) / cols;
      // Names under an upright chart are turned on their side when they would run into each other.
      const across = pw / Math.max(1, cats.length), fit = Math.max(6, Math.floor(across / 7));
      // A narrow chart folds a long name onto up to three lines before it turns the names on their side.
      const catLines = (c, chars) => narrow ? fold(String(c), chars) : wrap(String(c), chars);
      const turned = !horizontal && spec.form !== "scatter" && cats.some(c => catLines(c, fit).length > 3 || catLines(c, fit).some(s => s.length * 5.6 > across));
      const underLines = turned || horizontal ? 1 : Math.max(1, ...cats.map(c => catLines(c, fit).length));
      const titleChars = Math.max(10, Math.floor(pw / 7.6)), titleLines = narrow ? Math.max(1, ...facets.map(f => fold(String(f || ""), titleChars).length)) : 1;
      // A name turned on its side runs down to the left of its place: on a narrow chart the first one needs room there.
      if (turned && narrow && !forced) {
        const want = Math.min(W * 0.3, longest * 4.3 - across / 2 + 12);
        if (want > left) { left = want; pw = (W - left - right - gap * (cols - 1)) / cols; }
      }
      // On a narrow chart the name of the bottom scale is a line over the chart, as the left one's is: it is often longer than the chart is wide.
      const bottomName = spec.xLabel || (spec.xaxis && spec.xaxis.label) || (horizontal && value.label) || "";
      const top = (hasTitles ? 34 + (titleLines - 1) * 17 : 14) + (horizontal && (spec.refs || []).some(r => r.label) ? 16 : 0);
      const bottom = (horizontal || spec.form === "scatter" ? 30 : turned ? 22 + longest * 4.6 : 46 + (underLines - 1) * 15) + (bottomName && !narrow ? 24 : 0);
      const tall = horizontal && cats.some(c => wrap(String(c), 30).length > 1) ? 46 : 34;      // a name on two lines needs a taller row
      const nameRoom = above ? nameLines * 15 + 6 : 0;                                            // the name over its row
      const height = horizontal ? top + bottom + Math.max(1, cats.length) * (nameRoom + Math.max(above ? 30 : tall, 26 * Math.max(1, slots.length)))
        : (narrow ? Math.min(spec.height || 430, 360) : spec.height || 430) + (turned ? 30 : 0);
      const y0 = top, y1 = height - bottom;
      const svg = S("svg", { viewBox: `0 0 ${W} ${height * nrows}`, role: "group", "aria-label": spec.title });
      svg.style.minWidth = forced ? W + "px" : "0";
      sideways.hidden = !forced;
      const vs = horizontal ? null : scale(value, vals, y1, y0);

      facets.forEach((f, fi) => {
        // Panels fill a row from the left, then start the next row; each row is drawn as the first is.
        const at = fi % cols, firstCol = at === 0, lastCol = at === cols - 1 || fi === nf - 1;
        const x0 = left + at * (pw + gap), x1 = x0 + pw, mine = rows.filter(r => r.f === f);
        const g = S("g", { transform: fi >= cols ? `translate(0 ${Math.floor(fi / cols) * height})` : null });
        svg.append(g);
        if (f) (narrow ? fold(String(f), titleChars) : [f]).forEach((line, i) => g.append(S("text", { x: x0, y: 18 + i * 17, class: "plot-facet" }, line)));
        const band = (horizontal ? (y1 - y0) : pw) / Math.max(1, cats.length);
        // In a chart of rows with the names over them, the marks sit in what is left under the name.
        const centre = c => (horizontal ? y0 : x0) + band * (cats.indexOf(c) + 0.5) + nameRoom / 2;
        const inner = (band - nameRoom) * (spec.form === "bars" ? 0.74 : 0.6) / Math.max(1, slots.length);
        const place = r => centre(r.c) + (slots.indexOf(r.g) - (slots.length - 1) / 2) * inner * (horizontal ? -1 : 1);

        if (horizontal) {
          const hs = scale(value, spec.form === "stack" ? [0, 100] : mine.length ? vals : [0, 1], x0, x1);
          hs.ticks.forEach(t => {
            g.append(S("line", { x1: hs.at(t), x2: hs.at(t), y1: y0, y2: y1, class: "plot-grid" }));
            g.append(S("text", { x: hs.at(t), y: y1 + 18, class: "plot-tick", "text-anchor": "middle" }, tickText(value, t)));
          });
          if (value.label && !narrow) g.append(S("text", { x: (x0 + x1) / 2, y: height - 8, class: "plot-axis", "text-anchor": "middle" }, value.label));
          if (above) cats.forEach(c => wrap(String(c), nameChars).forEach((line, i) =>
            g.append(S("text", { x: x0, y: centre(c) - nameRoom / 2 - band / 2 + 13 + i * 15, class: "plot-cat over" }, line))));
          else if (fi === 0) cats.forEach(c => wrap(String(c), 30).forEach((line, i, all) =>
            g.append(S("text", { x: x0 - 12, y: centre(c) + (i - (all.length - 1) / 2) * 16, class: "plot-cat", "text-anchor": "end", "dominant-baseline": "central" }, line))));
          (spec.refs || []).forEach(ref => {
            g.append(S("line", { x1: hs.at(ref.v), x2: hs.at(ref.v), y1: y0, y2: y1, class: "plot-ref" }));
            if (ref.label) g.append(S("text", { x: hs.at(ref.v) + 5, y: above ? y0 - 5 : y0 + 4, class: "plot-note" }, ref.label));
          });
          if (spec.form === "stack") {
            cats.forEach(c => {
              let at = 0;
              const h = Math.min(30, (band - nameRoom) * 0.62);
              (spec.order || uniq(mine.map(r => r.s))).forEach(s => {
                const r = mine.find(q => q.c === c && q.s === s);
                if (!r) return;
                const a = hs.at(at), b = hs.at(at + r.y);
                paint(g, { ...r, v: null }, S("rect", { x: a + 1, y: centre(c) - h / 2, width: Math.max(0, b - a - 2), height: h, rx: 2 }));
                if (b - a > 42) g.append(S("text", { x: (a + b) / 2, y: centre(c), class: "plot-in" + (r.dark ? " dark" : ""), "text-anchor": "middle", "dominant-baseline": "central" }, fmt({ ...value, digits: 0 }, r.y)));
                at += r.y;
              });
            });
          } else {
            mine.forEach(r => {
              const y = place(r);
              if (r.lo !== undefined && r.lo !== null) g.append(S("line", { x1: hs.at(r.lo), x2: hs.at(r.hi), y1: y, y2: y, stroke: col(r.s), "stroke-width": 2.4, "stroke-linecap": "round" }));
              paint(g, r, S("circle", { cx: hs.at(r.y), cy: y, r: 7 }));
              // The figure goes after the range, or before it where a marked line would run through it.
              const label = fmt(value, r.y), after = Math.max(hs.at(r.hi ?? r.y), hs.at(r.y) + 7) + 8;
              const before = Math.min(hs.at(r.lo ?? r.y), hs.at(r.y) - 7) - 8;
              const crossed = (spec.refs || []).some(ref => hs.at(ref.v) > after - 4 && hs.at(ref.v) < after + label.length * 7.4)
                && before - label.length * 7.4 > x0;      // only where there is room before it
              g.append(S("text", { x: crossed ? before : after, y, class: "plot-value", "text-anchor": crossed ? "end" : null, "dominant-baseline": "central" }, label));
            });
          }
          return;
        }

        // Upright forms: the value axis is shared by every panel, and labelled on the first.
        vs.ticks.forEach(t => {
          g.append(S("line", { x1: x0, x2: x1, y1: vs.at(t), y2: vs.at(t), class: "plot-grid" }));
          if (firstCol) g.append(S("text", { x: x0 - 8, y: vs.at(t), class: "plot-tick", "text-anchor": "end", "dominant-baseline": "central" }, tickText(value, t)));
        });
        if (firstCol && value.label && !narrow) g.append(S("text", { x: 16, y: (y0 + y1) / 2, class: "plot-axis", "text-anchor": "middle", transform: `rotate(-90 16 ${(y0 + y1) / 2})` }, value.label));
        (spec.refs || []).forEach(ref => {
          g.append(S("line", { x1: x0, x2: x1, y1: vs.at(ref.v), y2: vs.at(ref.v), class: "plot-ref" }));
          if (ref.label && (narrow ? fi === nf - 1 : lastCol)) g.append(S("text", { x: x1 - 4, y: vs.at(ref.v) - 6, class: "plot-note", "text-anchor": "end" }, ref.label));
        });

        if (spec.form === "scatter") {
          const xs = scale(spec.xaxis, mine.map(r => r.x), x0, x1);
          xs.ticks.forEach(t => {
            g.append(S("line", { x1: xs.at(t), x2: xs.at(t), y1: y0, y2: y1, class: "plot-grid" }));
            g.append(S("text", { x: xs.at(t), y: y1 + 18, class: "plot-tick", "text-anchor": "middle" }, tickText(spec.xaxis, t)));
          });
          if (spec.xaxis.label && !narrow) g.append(S("text", { x: (x0 + x1) / 2, y: height - 8, class: "plot-axis", "text-anchor": "middle" }, spec.xaxis.label));
          if (spec.cross) {
            if (xs.lo < 0 && xs.hi > 0) g.append(S("line", { x1: xs.at(0), x2: xs.at(0), y1: y0, y2: y1, class: "plot-ref" }));
            if (vs.lo < 0 && vs.hi > 0) g.append(S("line", { x1: x0, x2: x1, y1: vs.at(0), y2: vs.at(0), class: "plot-ref" }));
          }
          if (spec.diag) {
            const a = Math.max(xs.lo, vs.lo), b = Math.min(xs.hi, vs.hi);
            g.append(S("line", { x1: xs.at(a), y1: vs.at(a), x2: xs.at(b), y2: vs.at(b), class: "plot-ref dash" }));
          }
          mine.forEach(r => paint(g, r, S("circle", { cx: xs.at(r.x), cy: vs.at(r.y), r: 4.5, "fill-opacity": 0.7 })));
          return;
        }

        g.append(S("line", { x1: x0, x2: x1, y1: y1, y2: y1, class: "plot-base" }));
        const chars = Math.max(6, Math.floor(band / 7));
        if (turned) cats.forEach(c => g.append(S("text", { x: centre(c) + 4, y: y1 + 14, class: "plot-cat small", "text-anchor": "end", transform: `rotate(-45 ${centre(c) + 4} ${y1 + 14})` }, String(c))));
        else cats.forEach(c => catLines(c, chars).forEach((line, i) =>
          g.append(S("text", { x: centre(c), y: y1 + 17 + i * 15, class: "plot-cat small", "text-anchor": "middle" }, line))));
        if (spec.xLabel && !narrow) g.append(S("text", { x: (x0 + x1) / 2, y: height - 8, class: "plot-axis", "text-anchor": "middle" }, spec.xLabel));

        if (spec.form === "bars") {
          const w = Math.min(64, inner * 0.9), few = rows.length <= 40 && w >= 34;     // a value over each bar only where it fits
          const close = rows.some(r => fmt(value, r.y).length * 7.3 > inner + 4);      // smaller figures where the bars are close together
          mine.forEach(r => {
            const x = place(r), a = vs.at(Math.max(0, vs.lo)), b = vs.at(r.y);
            paint(g, r, S("rect", { x: x - w / 2, y: Math.min(a, b), width: w, height: Math.abs(a - b), rx: 3 }));
            if (r.lo !== undefined && r.lo !== null) g.append(S("line", { x1: x, x2: x, y1: vs.at(r.lo), y2: vs.at(r.hi), class: "plot-whisker" }));
            const label = fmt(value, r.y);
            if (few) g.append(S("text", { x, y: vs.at(r.hi ?? r.y) - 6, class: "plot-value" + (r.best ? " best" : "") + (close ? " tight" : ""), "text-anchor": "middle" }, label));
          });
        } else if (spec.form === "dots") {
          const spread = Math.min(band * 0.62, 70), cap = value.cap;
          cats.forEach(c => {
            const here = mine.filter(r => r.c === c);
            if (!here.length) return;
            here.forEach((r, i) => {
              const x = centre(c) + jitter(spec.rows.indexOf(r)) * spread;
              if (cap && r.y > cap) paint(g, r, S("path", { d: `M${x} ${y0 + 1} l-5 9 h10 z` }));
              else paint(g, r, S("circle", { cx: x, cy: vs.at(r.y), r: 3.6, "fill-opacity": 0.55 }));
            });
            if (spec.medians) {
              const m = median(here.map(r => r.y));
              g.append(S("line", { x1: centre(c) - spread / 2 - 6, x2: centre(c) + spread / 2 + 6, y1: vs.at(m), y2: vs.at(m), class: "plot-median" }));
              g.append(S("text", { x: centre(c), y: y1 + 17 + underLines * 15, class: "plot-value" + (band < 110 ? " tight" : ""), "text-anchor": "middle" }, (band < 110 ? "" : "middle ") + fmt(value, m)));
            }
          });
        } else if (spec.form === "lines") {
          uniq(mine.map(r => r.s + "|" + (r.v || ""))).forEach(k => {
            const line = mine.filter(r => r.s + "|" + (r.v || "") === k).sort((a, b) => cats.indexOf(a.c) - cats.indexOf(b.c));
            g.append(S("polyline", { points: line.map(r => centre(r.c) + "," + vs.at(r.y)).join(" "), fill: "none", stroke: col(line[0].s), "stroke-width": 2.4,
                                     "stroke-dasharray": vstyle(line[0]) === "solid" ? null : "7 5", "stroke-linejoin": "round" }));
            line.forEach(r => paint(g, r, S("circle", { cx: centre(r.c), cy: vs.at(r.y), r: 5 })));
          });
        }
      });
      scroll.replaceChildren(svg);
      const lower = t => t.charAt(0).toLowerCase() + t.slice(1);
      axisSaid.textContent = !narrow ? "" : [!horizontal && value.label ? "The scale on the left: " + lower(value.label) + "." : "",
        bottomName ? "The scale along the bottom: " + lower(bottomName) + "." : ""].filter(Boolean).join(" ");
      axisSaid.hidden = !axisSaid.textContent;
      tip.hidden = true;
      const hidden = groups.flatMap(g => g.names.filter(n => off[g.field].has(n)));
      said.textContent = hidden.length ? `Left out: ${hidden.join(", ")}. The chart is drawn again to fit what is left.` : "";
      said.hidden = !hidden.length;
    }

    // Hover, keyboard focus, and a click that opens the recording or the page behind a mark.
    const show = (node, x, y) => {
      const r = node.__row;
      const what = r.n || [r.f, r.c, r.s !== r.c ? r.s : "", spec.variants && r.v ? spec.variants[r.v].label : ""].filter(Boolean).join(" · ");
      const parts = [H("span", "tip-value", said_value(r)), H("span", "tip-what", what)];
      if (r.lo !== undefined && r.lo !== null) parts.push(H("span", "tip-line", `95% range ${fmt(value, r.lo)} to ${fmt(value, r.hi)}`));
      (r.tip || []).forEach(t => parts.push(H("span", "tip-line", t)));
      if (node.__href) parts.push(H("span", "tip-line tip-go", r.go || "Click to open"));
      tip.replaceChildren(...parts);
      tip.hidden = false;
      const w = box.clientWidth, tw = tip.offsetWidth;
      tip.style.left = Math.min(Math.max(0, x + 14), Math.max(0, w - tw)) + "px";
      tip.style.top = Math.max(0, y - tip.offsetHeight - 12) + "px";
    };
    const rel = e => { const b = box.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top]; };
    scroll.addEventListener("pointermove", e => { const n = e.target.closest(".plot-mark"); n ? show(n, ...rel(e)) : (tip.hidden = true); });
    scroll.addEventListener("pointerleave", () => { tip.hidden = true; });
    scroll.addEventListener("focusin", e => {
      const n = e.target.closest(".plot-mark");
      if (!n) return;
      const a = n.getBoundingClientRect(), b = box.getBoundingClientRect();
      show(n, a.left + a.width / 2 - b.left, a.top - b.top);
    });
    scroll.addEventListener("focusout", () => { tip.hidden = true; });
    const go = n => { if (n && n.__href) window.location.href = n.__href; };
    scroll.addEventListener("click", e => go(e.target.closest(".plot-mark")));
    scroll.addEventListener("keydown", e => { if (e.key === "Enter") go(e.target.closest(".plot-mark")); });

    if (spec.note) fig.append(H("p", "fig-note", spec.note));
    const src = H("p", "fig-source");
    src.append("Source: ", H("code", "", spec.source));
    fig.append(src);
    root.append(fig);
    render();     // after it is in the page, so it knows how wide it is
    // Drawn again when the room changes: a phone turned on its side, a window made narrower, or a
    // chart inside a fold that has just been opened (it has no width until then).
    if ("ResizeObserver" in window) new ResizeObserver(() => {
      const now = room();
      if (now === drawnFor || (now !== null && drawnFor !== null && Math.abs(now - drawnFor) < 12)) return;
      render();
    }).observe(scroll);
    return fig;
  }

  return { draw };
})();
