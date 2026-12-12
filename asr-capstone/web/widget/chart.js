// Chart: interactive charts drawn by hand in SVG and HTML (no library to load).
//
// Chart.scatter - one dot per item, x against y, with a diagonal. The modes are
// alternative values for every dot (the scoring rules); switching mode slides the
// dots to their new places. Hover or focus a dot to see what it is; click to pick it.
//
//   const fig = Chart.scatter(root, {
//     points: [{id, group, x: {benchmark: 5.7, verbatim: 14.5}, y: {...}}],
//     mode: "benchmark", groups: {OT2010: "var(--k-overlap)"},
//     xLabel: "Whisper error rate (%)", yLabel: "Qwen3 error rate (%)",
//     below: "Qwen3 better", above: "Whisper better",
//     tip: p => "text", label: p => "accessible name", onPick: p => {},
//   });
//   fig.setMode("verbatim"); fig.filter(p => p.group === "OT2021"); fig.pick(id);
//
// Chart.bars - one horizontal bar per row on a log scale from 1, with a 95%
// interval; the modes switch every bar at once (the terms of the error model).
//
//   const bars = Chart.bars(root, {rows: [{key, label}], mode, value: (row, mode) => ({v, lo, hi}), tip});
//   bars.setMode("OT2021");

const Chart = (() => {
  const NS = "http://www.w3.org/2000/svg";
  function svg(tag, attrs = {}, ...kids) {
    const n = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    for (const k of kids) n.append(k);
    return n;
  }
  function el(tag, attrs = {}, ...kids) {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    for (const k of kids) n.append(k);
    return n;
  }
  function niceTicks(lo, hi, n = 5) {
    const step0 = (hi - lo) / n;
    const mag = Math.pow(10, Math.floor(Math.log10(step0)));
    const step = [1, 2, 2.5, 5, 10].map(m => m * mag).find(s => s >= step0);
    const out = [];
    for (let t = Math.ceil(lo / step) * step; t <= hi + 1e-9; t += step) out.push(+t.toFixed(6));
    return out;
  }

  function tipBox(root) {
    const tip = el("div", { class: "chart-tip", hidden: "" });
    root.append(tip);
    return {
      // above: y is the top of what is pointed at, and the box sits over it, so it
      // never covers the lines below (13 Oct 2026, site-decisions.md).
      show(html, x, y, above = false) {
        tip.innerHTML = html;
        tip.hidden = false;
        const w = root.clientWidth, tw = tip.offsetWidth;
        tip.style.left = Math.min(Math.max(0, x + 12), w - tw) + "px";
        tip.style.top = (above ? y - tip.offsetHeight - 8 : y + 12) + "px";
      },
      hide() { tip.hidden = true; },
    };
  }

  function scatter(root, o) {
    const W = 560, H = 560, M = { l: 54, r: 16, t: 16, b: 46 };
    root.classList.add("chart");
    const plot = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": o.ariaLabel || "" });
    const axisX = svg("g", { class: "axis" }), axisY = svg("g", { class: "axis" });
    const diag = svg("line", { class: "diagonal" });
    const below = svg("text", { class: "zone", "text-anchor": "end" });
    const above = svg("text", { class: "zone" });
    const dots = svg("g");
    plot.append(axisX, axisY, diag, below, above, dots,
      svg("text", { class: "axis-label", x: (M.l + W - M.r) / 2, y: H - 6, "text-anchor": "middle", fill: "var(--muted)", "font-size": 13 }, o.xLabel),
      svg("text", { class: "axis-label", transform: `translate(14 ${(M.t + H - M.b) / 2}) rotate(-90)`, "text-anchor": "middle", fill: "var(--muted)", "font-size": 13 }, o.yLabel));
    root.append(plot);
    const tip = tipBox(root);
    let mode = o.mode, keep = () => true, picked = null;
    const nodes = new Map();

    o.points.forEach(p => {
      const g = svg("g", { class: "dot", tabindex: "-1", role: "button", "aria-label": o.label ? o.label(p) : p.id });
      g.append(svg("circle", { r: 5, fill: o.groups[p.group] || "var(--accent)", "fill-opacity": 0.78 }));
      const show = e => {
        const r = root.getBoundingClientRect();
        tip.show(o.tip(p, mode), e.clientX - r.left, e.clientY - r.top);
      };
      g.addEventListener("mouseenter", show);
      g.addEventListener("mousemove", show);
      g.addEventListener("mouseleave", () => tip.hide());
      g.addEventListener("click", () => pick(p.id));
      g.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(p.id); } });
      dots.append(g);
      nodes.set(p.id, [g, p]);
    });

    function scale() {
      const shown = o.points.filter(keep);
      const all = (shown.length ? shown : o.points).flatMap(p => [p.x[mode], p.y[mode]]);
      let lo = Math.min(...all), hi = Math.max(...all);
      const pad = (hi - lo) * 0.06 || 1;
      lo = Math.max(0, lo - pad); hi = hi + pad;
      const sx = v => M.l + (v - lo) / (hi - lo) * (W - M.l - M.r);
      const sy = v => H - M.b - (v - lo) / (hi - lo) * (H - M.t - M.b);
      return { lo, hi, sx, sy };
    }

    function draw() {
      const { lo, hi, sx, sy } = scale();
      axisX.textContent = ""; axisY.textContent = "";
      for (const t of niceTicks(lo, hi)) {
        axisX.append(svg("line", { x1: sx(t), x2: sx(t), y1: H - M.b, y2: H - M.b + 5 }),
          svg("text", { x: sx(t), y: H - M.b + 19, "text-anchor": "middle" }, t + ""));
        axisY.append(svg("line", { x1: M.l - 5, x2: M.l, y1: sy(t), y2: sy(t) }),
          svg("text", { x: M.l - 8, y: sy(t) + 4, "text-anchor": "end" }, t + ""));
      }
      axisX.append(svg("line", { x1: M.l, x2: W - M.r, y1: H - M.b, y2: H - M.b }));
      axisY.append(svg("line", { x1: M.l, x2: M.l, y1: M.t, y2: H - M.b }));
      diag.setAttribute("x1", sx(lo)); diag.setAttribute("y1", sy(lo));
      diag.setAttribute("x2", sx(hi)); diag.setAttribute("y2", sy(hi));
      below.setAttribute("x", W - M.r - 6); below.setAttribute("y", H - M.b - 10); below.textContent = o.below || "";
      above.setAttribute("x", M.l + 8); above.setAttribute("y", M.t + 14); above.textContent = o.above || "";
      for (const [g, p] of nodes.values()) {
        g.style.transform = `translate(${sx(p.x[mode]).toFixed(1)}px, ${sy(p.y[mode]).toFixed(1)}px)`;
        g.classList.toggle("hidden", !keep(p));
        g.setAttribute("tabindex", keep(p) ? "0" : "-1");
      }
    }

    function pick(id) {
      if (picked) { const n = nodes.get(picked); if (n) n[0].classList.remove("picked"); }
      picked = id;
      const n = nodes.get(id);
      if (!n) return;
      n[0].classList.add("picked");
      if (o.onPick) o.onPick(n[1]);
    }

    draw();
    return {
      setMode(m) { mode = m; tip.hide(); draw(); },
      filter(fn) { keep = fn || (() => true); tip.hide(); draw(); },
      pick,
      get mode() { return mode; },
      count(fn) { return o.points.filter(p => keep(p) && fn(p, mode)).length; },
      shown() { return o.points.filter(keep).length; },
    };
  }

  function bars(root, o) {
    root.classList.add("chart", "bars");
    let mode = o.mode;
    const max = o.max || 20;
    const pos = v => Math.log(Math.max(v, 1)) / Math.log(max) * 100;
    const tip = tipBox(root);
    const list = el("div", { class: "bar-list", role: "list" });
    const rows = o.rows.map(r => {
      const bar = el("div", { class: "bar-fill" });
      const ci = el("div", { class: "bar-ci" });
      const value = el("span", { class: "bar-value" });
      const track = el("div", { class: "bar-track" }, bar, ci);
      const row = el("div", { class: "bar-row", role: "listitem", tabindex: "0" },
        el("span", { class: "bar-label" }, r.label), track, value);
      const show = e => {
        const box = root.getBoundingClientRect();
        const at = e.clientX ? [e.clientX - box.left, e.clientY - box.top] : [row.offsetLeft + 40, row.offsetTop + 10];
        tip.show(o.tip(r, mode), at[0], at[1]);
      };
      row.addEventListener("mouseenter", show);
      row.addEventListener("mousemove", show);
      row.addEventListener("focus", show);
      row.addEventListener("mouseleave", () => tip.hide());
      row.addEventListener("blur", () => tip.hide());
      list.append(row);
      return { r, bar, ci, value };
    });
    const scaleRow = el("div", { class: "bar-row bar-scale", "aria-hidden": "true" }, el("span", { class: "bar-label" }, ""),
      el("div", { class: "bar-track" }, ...[1, 2, 5, 10, 20].filter(t => t <= max).map(t => {
        const s = el("span", {}, t === 1 ? "1 (no change)" : t + "×");
        s.style.left = pos(t) + "%";
        if (t === 1) s.style.transform = "none";   // the first sits at the edge, not centred on it
        return s;
      })), el("span", { class: "bar-value" }, ""));
    list.append(scaleRow);
    root.append(list);
    function draw() {
      for (const { r, bar, ci, value } of rows) {
        const d = o.value(r, mode);
        if (!d) { bar.style.width = "0"; ci.style.width = "0"; value.textContent = "–"; continue; }
        bar.style.width = pos(d.v) + "%";
        ci.style.left = pos(d.lo) + "%";
        ci.style.width = Math.max(0.4, pos(d.hi) - pos(d.lo)) + "%";
        value.textContent = d.v.toFixed(1) + "×";
      }
    }
    draw();
    return { setMode(m) { mode = m; tip.hide(); draw(); }, get mode() { return mode; } };
  }

  // Plain bars on a straight scale, one per row, coloured per row:
  //   Chart.plain(root, {rows: [{label, value, colour}], fmt: v => v + "%", max})
  function plain(root, o) {
    root.classList.add("chart", "plain-bars");
    const max = o.max || Math.max(...o.rows.map(r => r.value || 0)) * 1.1 || 1;
    const fmt = o.fmt || (v => String(v));
    const list = el("div", { class: "bar-list", role: "list" });
    o.rows.forEach(r => {
      const bar = el("div", { class: "bar-fill" });
      bar.style.width = (r.value === null || r.value === undefined ? 0 : 100 * r.value / max) + "%";
      if (r.colour) bar.style.background = r.colour;
      list.append(el("div", { class: "bar-row", role: "listitem" },
        el("span", { class: "bar-label" }, r.label), el("div", { class: "bar-track" }, bar),
        el("span", { class: "bar-value" }, r.value === null || r.value === undefined ? "–" : fmt(r.value))));
    });
    root.append(list);
  }

  // Small multiples of plain bars with their filters in one row above (17 Nov 2026,
  // the compare page: Noah wanted one chart he could filter, "by dataset and/or
  // model(s)", in place of tabs over a table). One cell per data set and engine;
  // "Group by" swaps which of the two makes the panels. Every panel shares one
  // scale, fixed per measure whatever is filtered, and items keep a fixed order,
  // so nothing jumps; switching measure slides the bars to their new lengths.
  //
  //   Chart.facets(root, {
  //     cells: [{dataset: "scotus", engine: "Qwen3", values: {wer: 4.3}, ...}],
  //     datasets: [{key, name, href}], engines: ["Qwen3", ...],
  //     colour: engine => "var(--qwen3)",
  //     measures: [{key, label, fmt, note}],   // two or more add a "Show" switch
  //     tip: (cell, measure) => ["a line", ...],   // plain text, under the value
  //     missing: (cell, measure) => "held back" or null,   // said instead of a value
  //   });
  //
  // Since 24 Nov 2026 (Noah: "I want the different visuals to be interactive so you can
  // filter by dataset and/or models"; "I also am wondering if some of these should be
  // different visualization and graph types") every chart of engines is one of these, and
  // it can be drawn two ways: "dots" (a row per data set, every engine a lettered dot on
  // one scale, so a gap between data sets and a gap between engines read off the same
  // picture) or "bars" (the panels above). More options:
  //     filters: Chart.filterBar(...)      one bar for the whole page, instead of its own chips
  //     view: "dots" | "bars"              to begin with, when the chart has its own controls
  //     engineFilter: false                the "engines" are another kind of series; always all shown
  //     letter: e => "Q"                   the letter in an engine's dot (its initial by default)
  //     ends: true                         dots: only the lowest and the highest of each row
  //     names: {datasets: "Terms", engines: "Engines", dataset: "Term", engine: "Engine"}
  //     cell.lead                          ringed as a dot, bold as a bar
  function facets(root, o) {
    root.classList.add("chart", "facets");
    const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
    const name = Object.fromEntries(o.datasets.map(d => [d.key, d.name]));
    const own = !o.filters;
    const state = o.filters || { by: "dataset", view: o.view || "bars",
                                 engines: new Set(o.engines), datasets: new Set(o.datasets.map(d => d.key)) };
    // Word error rate can also be drawn as each row's gap to its best engine. Across data sets
    // that comes first: the rates there are too far apart to show the gaps between engines.
    const wer = o.measures.length === 1 && o.measures[0].key === "wer" ? o.measures[0] : null;
    if (wer && !o.ends && o.engines.length > 1 && o.engineFilter !== false) {
      const gap = { ...wer, label: "Behind the best", gap: true }, rate = { ...wer, label: "Error rate" };
      o = { ...o, measures: o.filters ? [gap, rate] : [rate, gap] };
    }
    let measure = o.measures[0];
    const names = { datasets: "Data sets", engines: "Engines", dataset: "Data set", engine: "Engine", ...(o.names || {}) };
    const letter = o.letter || (e => e[0]);
    const engineOn = e => o.engineFilter === false || state.engines.has(e);
    const by = () => o.engineFilter === false ? "dataset" : state.by;
    const widths = new Map();   // last drawn width per bar, so a redraw slides from there

    const controls = el("div", { class: "facet-controls" });
    const note = el("p", { class: "facet-note" });
    const grid = el("div", { class: "facet-grid" });
    root.append(controls, note, grid);
    const tip = tipBox(root);

    function group(label, ...kids) {
      return el("div", { class: "facet-group", role: "group", "aria-label": label },
        el("span", { class: "facet-label" }, label), ...kids);
    }
    function single(options, chosen, pick, chips = false) {   // one of several, like switchOf
      const box = el("div", { class: chips ? "facet-chips facet-one" : "switch" });
      options.forEach(([key, label]) => {
        const b = el("button", { type: "button", class: chips ? "facet-chip" : "", "aria-pressed": String(key === chosen) }, label);
        b.addEventListener("click", () => {
          box.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x === b)));
          pick(key);
        });
        box.append(b);
      });
      return box;
    }
    function toggles(options, set, swatch) {   // any of several; the last one stays on
      const box = el("div", { class: "facet-chips" });
      options.forEach(([key, label]) => {
        const b = el("button", { type: "button", class: "facet-chip", "aria-pressed": "true" });
        if (swatch) { const s = el("i", { "aria-hidden": "true" }); s.style.setProperty("--c", swatch(key)); b.append(s); }
        b.append(label);
        b.addEventListener("click", () => {
          if (set.has(key) && set.size === 1) return;
          set.has(key) ? set.delete(key) : set.add(key);
          b.setAttribute("aria-pressed", String(set.has(key)));
          draw();
        });
        box.append(b);
      });
      return box;
    }

    if (o.measures.length > 1) {
      controls.append(group("Show", single(o.measures.map(m => [m.label, m.label]), measure.label, label => {
        measure = o.measures.find(m => m.label === label);
        draw();
      }, true)));
    }
    if (own) {
      if (o.datasets.length > 1) controls.append(
        group("Draw as", single([["dots", "Dots"], ["bars", "Bars"]], state.view, v => { state.view = v; draw(); })),
        group("Group by", single([["dataset", names.dataset], ["engine", names.engine]], "dataset", b => { state.by = b; draw(); })));
      controls.append(group(names.engines, toggles(o.engines.map(e => [e, e]), state.engines, o.colour)));
      if (o.datasets.length > 1) controls.append(group(names.datasets, toggles(o.datasets.map(d => [d.key, d.name]), state.datasets)));
    } else {
      state.on(() => draw());
    }
    controls.hidden = !controls.children.length;

    // The tip over a bar or a dot: the value, whose it is, and the chart's own lines.
    function tipFor(node, c, m, valueText) {
      const show = e => {
        const box = root.getBoundingClientRect(), r = node.getBoundingClientRect();
        const at = [e && e.clientX ? e.clientX - box.left : r.left - box.left + 12, r.top - box.top];
        const lines = (o.tip ? o.tip(c, m) : c.tip || []).map(t => `<span class="tip-line">${esc(t)}</span>`).join("");
        tip.show(`<b class="tip-value">${esc(valueText)}</b><span class="tip-what">${esc(c.engine)}${o.engineFilter === false ? "," : " on"} ${esc(name[c.dataset])}</span>${lines}`, at[0], at[1], true);
      };
      node.addEventListener("mouseenter", show);
      node.addEventListener("mousemove", show);
      node.addEventListener("focus", () => show());
      node.addEventListener("mouseleave", () => tip.hide());
      node.addEventListener("blur", () => tip.hide());
    }

    // Dots: one thin line per panel, small see-through dots on it, so engines that score
    // alike overlap instead of stacking (25 Nov 2026, Noah: "I don't like the rows within
    // rows ... translucent and smaller circles", "the x axis makes things confusing and
    // doesn't highlight difference"). No axis: the lowest and the highest are named with
    // their values, the ones between are named where there is room, and the scale fits the
    // data. "Behind the best" starts every row at its own lowest value.
    let dotRows = [];
    function layout() {
      for (const { track, pts } of dotRows) {
        const w = track.clientWidth;
        if (!w) continue;
        const lanes = { above: [], below: [] };
        pts.forEach(p => {
          if (!p.label) return;
          const x = p.at / 100 * w, half = p.label.offsetWidth / 2 + 4;
          const lane = ["above", "below"].find(k => lanes[k].every(([a, b]) => x + half < a || x - half > b));
          p.label.classList.toggle("is-below", lane === "below");
          p.label.style.visibility = lane ? "" : "hidden";
          if (lane) lanes[lane].push([x - half, x + half]);
        });
      }
    }
    function drawDots(panels, m) {
      grid.classList.add("dot-grid");
      dotRows = [];
      const seen = new Set(), pending = [], isEngine = by() === "dataset", gapped = m.gap && isEngine;
      const has = c => c.values[m.key] !== null && c.values[m.key] !== undefined && !(o.missing && o.missing(c, m));
      const low = cells => Math.min(...cells.map(c => c.values[m.key])), high = cells => Math.max(...cells.map(c => c.values[m.key]));
      // The scale belongs to the measure, not to what is shown, so filtering never rescales it.
      const groups = o.datasets.map(d => o.cells.filter(c => c.dataset === d.key && has(c))).filter(g => g.length);
      const lo = gapped ? 0 : low(groups.flat()), hi = gapped ? Math.max(...groups.map(g => high(g) - low(g))) : high(groups.flat());
      const place = v => hi > lo ? 100 * (v - lo) / (hi - lo) : 50;
      const nameOf = c => isEngine ? c.engine : name[c.dataset];
      for (const p of panels) {
        let cells = p.cells.filter(has).sort((a, b) => a.values[m.key] - b.values[m.key]);
        const gaps = p.cells.filter(c => !cells.includes(c));
        if (o.ends && cells.length > 2) cells = [cells[0], cells[cells.length - 1]];
        const base = cells.length ? cells[0].values[m.key] : 0;
        const said = c => gapped && c !== cells[0] ? "+" + m.fmt(c.values[m.key] - base).replace("%", "") : m.fmt(c.values[m.key]);
        const head = el("h3", { class: "facet-title" });
        if (p.engine) { const s = el("i", { "aria-hidden": "true" }); s.style.setProperty("--c", o.colour(p.engine)); head.append(s); }
        head.append(p.href ? el("a", { href: p.href }, p.title) : p.title);
        const track = el("div", { class: "dot-track", role: "list" });
        const range = el("span", { class: "dot-range", "aria-hidden": "true" });
        track.append(range);
        const pts = cells.map((c, i) => {
          const v = c.values[m.key], at = place(gapped ? v - base : v);
          const d = el("span", { class: "dot-pt" + (c.lead ? " lead" : ""), role: "listitem", tabindex: "0", "aria-label": `${c.engine}, ${name[c.dataset]}: ${m.fmt(v)}` });
          d.style.setProperty("--c", o.colour(c.engine));
          const id = `${c.dataset}|${c.engine}`;
          d.style.left = (widths.has(id) ? widths.get(id) : at) + "%";
          pending.push([d, at]);
          widths.set(id, at);
          tipFor(d, c, m, m.fmt(v));
          track.append(d);
          seen.add(isEngine ? c.engine : c.dataset);
          const first = i === 0, last = i === cells.length - 1;
          const text = el("span", { class: "dot-name" + (last ? " is-last" : first ? " is-first" : ""), "aria-hidden": "true" }, el("b", {}, nameOf(c)), " " + said(c));
          text.style.setProperty("--c", o.colour(c.engine));
          text.style.left = at + "%";
          track.append(text);
          return { at, node: d, label: first || last ? null : text };
        });
        range.hidden = cells.length < 2;
        if (cells.length > 1) {
          range.style.left = pts[0].at + "%";
          range.style.width = (pts[pts.length - 1].at - pts[0].at) + "%";
        }
        // On a phone there is no room beside the dots, so the two ends are said beside the title.
        const tell = c => `${nameOf(c)} ${said(c)}`;
        const ends = !cells.length ? (gaps.length && o.missing && o.missing(gaps[0], m)) || "none of the chosen engines ran here"
          : cells.length === 1 ? tell(cells[0]) : `${tell(cells[0])} to ${tell(cells[cells.length - 1])}`;
        grid.append(el("div", { class: "facet-panel dot-row" }, head, track, el("span", { class: "dot-said" + (cells.length ? "" : " none") }, ends)));
        dotRows.push({ track, pts });
      }
      if (isEngine) {
        const legend = el("ul", { class: "dot-legend", "aria-label": "Key" });
        o.engines.filter(e => seen.has(e)).forEach(e => { const i = el("i", { "aria-hidden": "true" }); i.style.setProperty("--c", o.colour(e)); legend.append(el("li", {}, i, e)); });
        grid.append(legend);
      }
      grid.append(el("p", { class: "dot-scale" }, gapped
        ? "Each row starts at its best engine. The further right, the more extra errors in every 100 words."
        : `The dots run from ${m.fmt(lo)} to ${m.fmt(hi)}, not from zero, so that the differences show.`));
      layout();
      requestAnimationFrame(() => requestAnimationFrame(() => pending.forEach(([n, at]) => { n.style.left = at + "%"; })));
    }
    if (window.ResizeObserver) new ResizeObserver(() => layout()).observe(grid);

    function draw() {
      const m = measure;
      tip.hide();
      note.textContent = m.note || "";
      note.hidden = !m.note;
      // The scale belongs to the measure, not to what is shown, so filtering never rescales.
      const all = o.cells.map(c => c.values[m.key]).filter(v => v !== null && v !== undefined);
      const top = Math.max(...all, 1e-9) * (state.view === "dots" ? 1.03 : 1), ticks = niceTicks(0, top);
      const step = ticks.length > 1 ? ticks[1] - ticks[0] : top;
      const max = Math.ceil(top * 1.02 / step) * step;   // rounded up to a whole step, so the longest bar fits
      const shownDatasets = o.datasets.filter(d => d.always || state.datasets.has(d.key));
      const shownEngines = o.engines.filter(engineOn);
      const panels = by() === "dataset"
        ? shownDatasets.map(d => ({ key: d.key, title: d.name, href: d.href,
            cells: shownEngines.map(e => o.cells.find(c => c.dataset === d.key && c.engine === e)).filter(Boolean) }))
        : shownEngines.map(e => ({ key: e, title: e, engine: e,
            cells: shownDatasets.map(d => o.cells.find(c => c.dataset === d.key && c.engine === e)).filter(Boolean) }));
      grid.textContent = "";
      grid.classList.remove("dot-grid");
      dotRows = [];
      const full = panels.filter(p => p.cells.length);
      if (!full.length) { grid.append(el("p", { class: "facet-note" }, "None of the chosen engines ran on the chosen data sets. Switch one back on above.")); return; }
      if (state.view === "dots") {
        drawDots(full, m);
        return;
      }
      const pending = [];
      for (const p of full) {
        const head = el("h3", { class: "facet-title" });
        if (p.engine) { const s = el("i", { "aria-hidden": "true" }); s.style.setProperty("--c", o.colour(p.engine)); head.append(s); }
        head.append(p.href ? el("a", { href: p.href }, p.title) : p.title);
        const list = el("div", { class: "bar-list", role: "list" });
        for (const c of p.cells) {
          const v = c.values[m.key];
          const gap = (o.missing && o.missing(c, m)) || (v === null || v === undefined ? "–" : null);
          const label = by() === "dataset" ? c.engine : name[c.dataset];
          const fill = el("div", { class: "bar-fill" });
          fill.style.background = o.colour(c.engine);
          const id = `${c.dataset}|${c.engine}`;
          const target = gap ? 0 : 100 * v / max;
          fill.style.width = (widths.has(id) ? widths.get(id) : target) + "%";
          pending.push([fill, target]);
          widths.set(id, target);
          const nameBox = el("span", { class: "bar-label" });
          if (by() === "dataset") { const s = el("i", { "aria-hidden": "true" }); s.style.setProperty("--c", o.colour(c.engine)); nameBox.append(s); }
          nameBox.append(label);
          const valueText = gap || m.fmt(v);
          const track = el("div", { class: "bar-track" }, fill);
          if (gap) track.append(el("span", { class: "bar-gap" }, gap));
          const row = el("div", { class: "bar-row" + (gap ? " is-missing" : "") + (c.lead ? " lead" : ""), role: "listitem", tabindex: "0",
            "aria-label": `${c.engine}, ${name[c.dataset]}: ${valueText}` },
            nameBox, track, el("span", { class: "bar-value" }, gap ? "" : valueText));
          tipFor(row, c, m, valueText);
          list.append(row);
        }
        grid.append(el("div", { class: "facet-panel" }, head, list));
      }
      requestAnimationFrame(() => requestAnimationFrame(() => pending.forEach(([fill, w]) => { fill.style.width = w + "%"; })));
    }
    draw();
    return { draw, state };
  }

  // One filter bar for every chart on a page: it stays at the top while you scroll, and each
  // chart given it (facets' `filters`, or its own on()) redraws when it changes. The last
  // engine or data set can't be switched off.
  //
  //   const filters = Chart.filterBar(root, {engines, datasets: [{key, name}], colour, view: "dots", note: "..."});
  //   filters.on(() => redraw());   filters.engines.has("Qwen3")
  function filterBar(root, o) {
    const subs = [];
    const f = { engines: new Set(o.engines), datasets: new Set(o.datasets.map(d => d.key)), by: "dataset",
                view: o.view || "dots", on: fn => subs.push(fn) };
    const said = el("span", { class: "filter-said", "aria-live": "polite" });
    const box = el("div", { class: "facet-controls" });
    const bar = el("details", { class: "filter-bar no-tags" }, el("summary", {}, el("b", {}, "Filter the charts"), said), box);
    if (window.matchMedia("(min-width: 62rem)").matches) bar.open = true;
    const group = (label, ...kids) => el("div", { class: "facet-group", role: "group", "aria-label": label }, el("span", { class: "facet-label" }, label), ...kids);
    const pressed = [];
    function fire() {
      const part = (set, all, what) => set.size === all.length ? `all ${what}` : all.filter(a => set.has(a.key)).map(a => a.name).join(", ");
      said.textContent = part(f.engines, o.engines.map(e => ({ key: e, name: e })), "engines") + " on " + part(f.datasets, o.datasets, "data sets");
      reset.hidden = f.engines.size === o.engines.length && f.datasets.size === o.datasets.length;
      pressed.forEach(fn => fn());
      subs.forEach(fn => fn());
    }
    function chips(options, set, swatch) {
      const out = el("div", { class: "facet-chips" });
      options.forEach(([key, label]) => {
        const b = el("button", { type: "button", class: "facet-chip" });
        if (swatch) { const s = el("i", { "aria-hidden": "true" }); s.style.setProperty("--c", swatch(key)); b.append(s); }
        b.append(label);
        pressed.push(() => b.setAttribute("aria-pressed", String(set.has(key))));
        b.addEventListener("click", () => {
          if (set.has(key) && set.size === 1) return;
          set.has(key) ? set.delete(key) : set.add(key);
          fire();
        });
        out.append(b);
      });
      return out;
    }
    function one(options, get, set) {
      const out = el("div", { class: "switch" });
      options.forEach(([key, label]) => {
        const b = el("button", { type: "button" }, label);
        pressed.push(() => b.setAttribute("aria-pressed", String(get() === key)));
        b.addEventListener("click", () => { set(key); fire(); });
        out.append(b);
      });
      return out;
    }
    const reset = el("button", { type: "button", class: "filter-reset" }, "Show all");
    reset.addEventListener("click", () => { o.engines.forEach(e => f.engines.add(e)); o.datasets.forEach(d => f.datasets.add(d.key)); fire(); });
    box.append(group("Engines", chips(o.engines.map(e => [e, e]), f.engines, o.colour)),
               group("Data sets", chips(o.datasets.map(d => [d.key, d.name]), f.datasets)));
    if (o.views !== false) box.append(group("Draw as", one([["dots", "Dots"], ["bars", "Bars"]], () => f.view, v => { f.view = v; })),
               group("Group by", one([["dataset", "Data set"], ["engine", "Engine"]], () => f.by, v => { f.by = v; })));
    box.append(reset);
    if (o.note) box.append(el("p", { class: "facet-note" }, o.note));
    root.append(bar);
    fire();
    return f;
  }

  return { scatter, bars, plain, facets, filterBar };
})();
