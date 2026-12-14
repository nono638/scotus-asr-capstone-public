// Menu: the bar across the top of every page (25 Nov 2026, Noah: the four groups, named by
// what is in them, so that readers of any depth can find their way). A row of groups, then a
// row of the group's own pages; on a phone both fold behind one button.
// 4 Dec 2026 (Noah: "the home page isn't called home"): the first group is "Home", not "The
// story", so the word is in the top row of every page.
//
//   Menu.draw(document.querySelector("#nav"), { current: "scotus.html" });
//   Menu.draw(nav, { current: "recordings/scotus/", base: "../../" });   // a page in a folder
//
// The rating and account pages exist only on the public site, which loads config.js first.

const Menu = (() => {
  const GROUPS = [
    { name: "Home", pages: [["Home", "index.html"], ["Transcription basics", "basics.html"]] },
    { name: "Findings", pages: [["All findings", "findings.html"], ["Overall accuracy", "compare.html"], ["Which engines tidy speech", "smoothing.html"], ["How serious the errors are", "severity.html"], ["Where in the audio the errors are", "audio.html"], ["All the charts", "charts.html"]] },
    { name: "Listen and explore", pages: [["Overview", "explore.html"], ["Supreme Court", "scotus.html"], ["EdAcc", "edacc.html"], ["CORAAL", "coraal.html"],
      ["Earnings-22", "earnings22.html"], ["Whole recordings", "explore.html#recordings", "recordings/"], ["Search every error", "data.html"], ["Rate clips", "rate.html"]] },
    { name: "How it was done", pages: [["Overview", "how.html"], ["The engines", "models.html"], ["The scoring rule", "normalizer.html"],
      ["How AI was used", "ai.html"], ["About the project", "about.html"]] },
  ];
  const PUBLIC_ONLY = ["rate.html", "account.html"];

  function el(tag, attrs = {}, ...kids) {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    for (const k of kids) n.append(k);
    return n;
  }

  // Which page of which group this is. Cards belong with the data sets, findings with Findings.
  function place(current) {
    const of = (g, p) => ({ group: GROUPS[g], page: p });
    for (let g = 0; g < GROUPS.length; g++)
      for (const p of GROUPS[g].pages)
        if (p[1] === current || (p[2] && current.startsWith(p[2]))) return of(g, p);
    if (current.startsWith("card-")) return of(2, null);
    if (current.startsWith("finding-")) return of(1, null);
    return { group: null, page: null };
  }

  function draw(root, { current = "", base = "" } = {}) {
    const onPublic = typeof window.SITE_CONFIG !== "undefined";
    const here = place(current);
    const link = p => {
      const a = el("a", { href: base + p[1] }, p[0]);
      if (p === here.page) a.setAttribute("aria-current", "page");
      return el("li", {}, a);
    };
    const shown = g => g.pages.filter(p => onPublic || !PUBLIC_ONLY.includes(p[1]));
    const account = () => el("a", { href: base + "account.html" }, "Sign in");

    const groups = el("ul", { class: "nav-groups" }, ...GROUPS.map(g => {
      const a = el("a", { href: base + g.pages[0][1] }, g.name);
      if (g === here.group) a.setAttribute("aria-current", "true");
      return el("li", {}, a);
    }));
    const toggle = el("button", { type: "button", class: "menu-toggle", "aria-expanded": "false", "aria-controls": "nav-all" }, "Menu");
    toggle.addEventListener("click", () => toggle.setAttribute("aria-expanded", String(root.classList.toggle("open"))));
    const all = el("div", { class: "nav-all", id: "nav-all" });
    GROUPS.forEach(g => all.append(el("p", {}, g.name), el("ul", {}, ...shown(g).map(link))));
    const top = el("div", { class: "nav-top" }, el("a", { class: "home", href: base + "index.html" }, "Writing down speech is harder than it sounds"), groups);
    if (onPublic) { top.append(el("span", { class: "nav-sign" }, account())); all.append(el("p", {}, account())); }
    top.append(toggle);
    root.replaceChildren(top, all);
    if (here.group) {
      const row = el("ul", { class: "nav-pages" }, ...shown(here.group).map(link));
      root.append(el("div", { class: "nav-row" }, row));
      // On a phone the row scrolls sideways: bring the page you are on into it.
      const at = row.querySelector("[aria-current]");
      if (at) row.scrollLeft = at.offsetLeft - row.offsetLeft - 60;
    }
  }

  return { draw, GROUPS };
})();
