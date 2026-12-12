"""Every sentence a visitor can read on the public site, for the claims fact-check.

Serves public/ the way Cloudflare Pages does (check_public.serve_like_pages), opens each
page in Edge, opens every folded section, and writes one row per sentence to
findings/audit/site-text.csv:

    page, section, where (heading, card, hover, ...), sentence, id, source

The id is a hash of the sentence with every run of digits replaced by "#", so a sentence
keeps its id when the site is rebuilt with new numbers but gets a new one when its words
change. `source` is the first file and line where a fixed part of the sentence (its
longest run of words without a number in it) appears in the page sources, or empty.

Written 14 November 2026 for the claims audit (findings/audit/README.md, "Claims carry
their numbers"). check_page.py uses rows() to warn about sentences nobody has checked.

    python tools/site_text.py                 # writes findings/audit/site-text.csv
    python tools/site_text.py --out other.csv
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

CAPSTONE = Path(__file__).resolve().parents[1]
PUBLIC = CAPSTONE / "public"
OUT = CAPSTONE / "findings" / "audit" / "site-text.csv"

PAGES = ["index", "scotus", "edacc", "coraal", "earnings22", "compare", "smoothing", "normalizer", "findings",
         "models", "data", "ai", "about", "rate", "licences",
         "recordings/scotus/", "recordings/edacc/", "recordings/coraal/", "recordings/earnings22/"]

#: Where the words on the pages are written.
SOURCES = ([CAPSTONE / "tools" / f for f in ("build_site.py", "findings_page.py", "smoothing_page.py",
                                              "models_page.py", "build_data.py", "build_explorer.py")]
           + sorted((CAPSTONE / "tools" / "site_page").glob("*.html")) + sorted((CAPSTONE / "tools" / "site_page").glob("*.js"))
           + sorted((CAPSTONE / "tools" / "public_page").glob("*.*")) + sorted((CAPSTONE / "tools" / "explorer_page").glob("*.*"))
           + sorted((CAPSTONE / "web" / "widget").glob("*.js")) + sorted((CAPSTONE / "findings" / "models").glob("*.*")))

# Groups the page's text by its nearest block-level box, in document order. Table cells,
# the transcripts on the cards and the page menus are left out: they are data, not claims.
GRAB = r"""
() => {
  document.querySelectorAll("details").forEach(d => d.open = true);
  const SKIP = "script,style,noscript,template,nav,table,svg,.compare-text,.compare-line .ctx,.compare-who,.word,select,option,input,textarea,audio,video,.stat-tip,#test-banner";
  const isBlock = e => { const d = getComputedStyle(e).display; return !(d.startsWith("inline") || d === "contents"); };
  const blockOf = n => { let e = n.parentElement; while (e && e !== document.body && !isBlock(e)) e = e.parentElement; return e || document.body; };
  const out = new Map(); let section = ""; const order = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const p = n.parentElement;
    if (!p || p.closest(SKIP)) continue;
    const t = n.textContent.replace(/\s+/g, " ");
    if (!t.trim()) continue;
    const b = blockOf(n);
    if (!out.has(b)) {
      const h = b.closest("h1,h2,h3") || [...document.querySelectorAll("h1,h2,h3")].filter(x => x.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING).pop();
      const where = b.closest(".failure-card") ? "card" : b.closest("footer") ? "footer" : /^H[1-3]$/.test(b.tagName) ? "heading"
        : b.classList.contains("headline") || b.classList.contains("lede") ? "headline" : b.closest("summary") ? "summary" : "text";
      out.set(b, { section: h ? h.textContent.replace(/\s+/g, " ").trim() : "", where, text: "",
                   stats: [...b.querySelectorAll("button.stat")].map(x => x.textContent) });
      order.push(b);
    }
    out.get(b).text += t;
  }
  const rows = order.map(b => out.get(b));
  document.querySelectorAll(".stat-tip").forEach(e => rows.push({ section: "", where: "hover", text: e.textContent }));
  document.querySelectorAll("[title]").forEach(e => { if (!e.closest("script,style") && e.title.trim()) rows.push({ section: "", where: "hover", text: e.title }); });
  return rows;
}
"""

SENTENCE_END = re.compile(r"(?<=[.!?…])[”\")]?\s+(?=[A-Z“\"(‘0-9])")


def sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    return [s.strip() for s in SENTENCE_END.split(text) if s.strip()]


def sentence_id(s: str) -> str:
    key = re.sub(r"\d[\d,.]*", "#", s.lower())
    key = re.sub(r"\s+", " ", key).strip()
    return hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]


_source_text: dict[Path, list[str]] | None = None


def source_of(s: str) -> str:
    global _source_text
    if _source_text is None:
        _source_text = {f: f.read_text(encoding="utf-8", errors="replace").splitlines() for f in SOURCES if f.is_file()}
    runs = [r.strip() for r in re.split(r"[^A-Za-z’'\- ]+", s)]
    runs = sorted((r for r in runs if len(r.split()) >= 3), key=len, reverse=True)
    for run in runs[:3]:
        for f, lines in _source_text.items():
            for i, line in enumerate(lines, 1):
                if run in line:
                    return f"{f.relative_to(CAPSTONE).as_posix()}:{i}"
    return ""


def rows(root: Path = PUBLIC) -> pd.DataFrame:
    import check_public
    from playwright.sync_api import sync_playwright

    server, port = check_public.serve_like_pages(root)
    out = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="msedge", headless=True)
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            for name in PAGES:
                url = f"http://127.0.0.1:{port}/{name}"
                page.goto(url, wait_until="networkidle", timeout=120000)
                page.wait_for_timeout(1500)
                seen = set()
                for r in page.evaluate(GRAB):
                    for s in sentences(r["text"]):
                        if len(s) < 3 or (r["where"], s) in seen:
                            continue
                        seen.add((r["where"], s))
                        out.append({"page": name.rstrip("/"), "section": r["section"], "where": r["where"],
                                    "sentence": s, "id": sentence_id(s),
                                    "has_stat": any(x in s for x in r.get("stats") or [])})
                print(f"{name}: {sum(1 for o in out if o['page'] == name.rstrip('/'))} sentences", flush=True)
            browser.close()
    finally:
        server.shutdown()
    t = pd.DataFrame(out)
    # A sentence repeated on many cards ("Found by the rule for ...") is one claim.
    t["copies"] = t.groupby(["page", "id"])["id"].transform("size")
    t = t.drop_duplicates(["page", "id"]).reset_index(drop=True)
    t["source"] = [source_of(s) for s in t.sentence]
    return t


#: Words that claim a quantity. A sentence with one should carry its number (14 Nov 2026).
QUANTITY = re.compile(r"\b(most|mostly|often|usually|rarely|seldom|nearly all|almost all|almost never|many|"
                      r"few|majority|typically|commonly|frequently|largely|far more|far fewer|much more)\b", re.I)
AUDIT = CAPSTONE / "findings" / "audit"


def checked() -> pd.DataFrame:
    """Every sentence a claims fact-check has looked at, newest verdict first."""
    files = sorted(AUDIT.glob("claims-20*.csv"), reverse=True)
    if not files:
        return pd.DataFrame(columns=["id", "verdict"])
    t = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in files])
    if "final" in t:   # the verdict after the second opinion, where there was one
        t["verdict"] = t["final"].where(t["final"] != "", t["verdict"])
    return t.drop_duplicates("id")[["id", "verdict"]]


def warnings(t: pd.DataFrame) -> list[str]:
    """Sentences to look at before publishing: new text no fact-check has seen, and
    quantity words with no statistic that no check accepted as they are. Credits,
    citations and the licences page are left out, as in the audit."""
    seen = checked().set_index("id")["verdict"]
    t = t[(t.page != "licences") & ~((t["where"] == "footer") & ~t.sentence.str.contains("number|built|AI|Claude", case=False))]
    out = []
    for r in t.itertuples():
        if r.id not in seen.index:
            if len(r.sentence) >= 40 or any(c.isdigit() for c in r.sentence):
                out.append(f"not fact-checked: {r.page}: {r.sentence[:140]}")
        elif QUANTITY.search(r.sentence) and not r.has_stat and seen[r.id] not in ("holds", "not-a-claim"):
            out.append(f"quantity word with no number: {r.page}: {r.sentence[:140]}")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    t = rows()
    t.to_csv(args.out, index=False, encoding="utf-8")
    print(f"{len(t)} sentences on {t.page.nunique()} pages -> {args.out}")
    print(t.groupby(["page", "where"]).size().unstack(fill_value=0).to_string())
    notes = warnings(t)
    for n in notes[:60]:
        print(n)
    print(f"{len(notes)} sentences to fact-check" if notes else "every sentence has been fact-checked")
    return 0


if __name__ == "__main__":
    sys.exit(main())
