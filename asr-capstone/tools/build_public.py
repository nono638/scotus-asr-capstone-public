"""Build the public version of the website into public/, ready to upload to
Cloudflare Pages (hosting/SETUP.md).

The private build stays as it is: tools/build_site.py writes site/ and
tools/build_explorer.py writes explorer/<data set>/, both published as claude.ai
artifacts. This script only reads what they wrote, and writes a normal static site
beside them:

    public/index.html, scotus.html, ... data.html, ai.html   the site's pages
    public/recordings/<data set>/                            the whole-recording pages
    public/rate.html, account.html, admin.html               ratings and accounts
    public/privacy.html, terms.html, licences.html           the notices
    public/clips/, data/, rate/, js/, css/, config.js        what they load
    public/404.html, robots.txt, favicon.svg                 for any web host
    public/_headers, _routes.json, _worker.js, _redirects    read by Cloudflare Pages

What changes on the way: links between artifacts (the claude.ai addresses in
tools/explorer_page/published.json, and the #go-... links the whole-recording pages
used to reach the home page) become relative links; each card and each serious row
of the data page gets a "Rate this" link; every page gets the licence line, the
account link and, on localhost without a Firebase config, the test-mode banner.
Earnings-22 stays text only. Only the clips the pages use are copied. Every page
gets a description and the site's icon, and its inline scripts are moved into
js/inline/, so the Content-Security-Policy in _headers can refuse inline scripts.

Cloudflare Pages answers a request for part of a file with the whole file, so on
its own a browser could not jump inside a clip. _routes.json sends the audio, and
only the audio, through _worker.js (tools/public_page/_worker.js), which answers
with just the part asked for (hosting/cloudflare-readiness.md).

The rating page's spots (public/rate/spots.json) come from findings/spots/spots.json,
made by tools/build_spots.py, with each spot's audio file added. Who wrote each
version and what the AI judges said (findings/spots/transcript-sources.json) never goes into
public/: it is uploaded to Firestore from the admin page, where the database rules
show it to a rater only 24 hours after they answered. A card or a data-page row gets
a "Rate this" link when its case is part of a spot on the rating page.

    python tools/build_site.py && python tools/build_explorer.py   # first, as usual
    python tools/build_spots.py                                    # the rating page's spots
    python tools/build_public.py                                   # then this
    python tools/check_public.py                                   # and check it

Fill in hosting/firebase-config.js first for a real deploy; without it the pages
run in test mode on localhost. No GPU, no corpora: it reads only site/, explorer/ and findings/spots/.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import math
import re
import shutil
import sys
from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
SITE = CAPSTONE / "site"
EXPLORER = CAPSTONE / "explorer"
OUT = CAPSTONE / "public"
WIDGETS = CAPSTONE / "web" / "widget"
SITE_PAGE = CAPSTONE / "tools" / "site_page"
PUBLIC_PAGE = CAPSTONE / "tools" / "public_page"
CONFIG = CAPSTONE / "hosting" / "firebase-config.js"
SPOTS = CAPSTONE / "findings" / "spots"

import catalog  # noqa: E402
CORPORA = catalog.CORPORA
#: Data sets whose audio may be played (Earnings-22's has no stated licence).
WITH_AUDIO = catalog.WITH_AUDIO
SITE_PAGES = ["index.html", "scotus.html", "edacc.html", "coraal.html", "earnings22.html",
              "compare.html", "smoothing.html", "normalizer.html", "severity.html", "audio.html", "charts.html", "findings.html", "models.html", "data.html", "ai.html",
              "about.html", "basics.html", "explore.html", "how.html"]
#: Pages build_site.py writes and the local preview shows (with their menu link), but that are
#: NOT published: this build leaves the page out and takes every link to it out of the menu and
#: the Findings list, and tools/check_public.py fails if a trace is left. The audio page waited
#: here until Noah had read and approved it (site-decisions.md, 11 Dec 2026). To publish a
#: page, move its name from this list into SITE_PAGES, and add it to check_public.ALL_PAGES.
PREVIEW_ONLY = []   # the audio page was here until Noah approved it (11 Dec 2026, "publish the audio page")
#: Cloudflare Pages: 20,000 files and 25 MiB a file; its dashboard upload takes 1,000 files.
MAX_FILES, MAX_FILE_MB, DASHBOARD_FILES = 20000, 25, 1000

#: The new pages: file, title, body, script.
NEW_PAGES = [
    ("rate.html", "Rate Clips", "rate.html", "rate.js"),
    ("account.html", "Your Account", "account.html", "account.js"),
    ("admin.html", "Admin", "admin.html", "admin.js"),
    ("privacy.html", "Privacy", "privacy.html", "static.js"),
    ("terms.html", "Contributor Terms", "terms.html", "static.js"),
    ("licences.html", "Credits and Licences", "licences.html", "static.js"),
]

#: One line for search results and link previews, for every page.
DESCRIPTIONS = {
    "index.html": "Where speech-recognition engines get real speech wrong: court arguments, video calls and "
                  "interviews, with the clips to hear and the official transcript beside each engine's.",
    "scotus.html": "Supreme Court oral arguments: the speech-recognition errors that matter most, with clips to hear.",
    "edacc.html": "EdAcc video calls in many accents of English: the speech-recognition errors that matter most, with clips to hear.",
    "coraal.html": "CORAAL interviews in African American Language: the speech-recognition errors that matter most, with clips to hear.",
    "earnings22.html": "Earnings-22 company calls: the speech-recognition errors that matter most, side by side with the transcript.",
    "compare.html": "The four data sets side by side: how often each speech engine is wrong, and in what way.",
    "smoothing.html": "Does a speech engine with a large language model write what was said, or what people usually say? Counts, an AI judge's labels and example pairs.",
    "normalizer.html": "Where the standard way of scoring speech recognition, OpenAI's text normalizer, counts the "
                       "same words written two ways as an error: the problems, how often, and examples to hear.",
    "severity.html": "How serious speech engines' errors are: an AI judge's ratings of a random sample of error sentences, "
                     "from 0 to 4, by engine and data set, with ranges, and where the human transcript itself may be wrong.",
    "audio.html": "Where in the audio speech engines make their errors: overlapping speech and speaker changes are a small share "
                  "of the words and a large share of the errors, and background noise matters less than it first appears.",
    "charts.html": "Every chart from the study, drawn in the page: hover for a value, and filter by speech engine or data set. Word error rates, where in the audio the errors are, how serious they are, and how the scoring rule changes the number.",
    "findings.html": "The study's main results in one sentence each, worked out from the data, with the rows behind every number and the fact-checks.",
    "basics.html": "What a transcript is, what verbatim and tidied mean, how speech recognition is scored, and what the score misses.",
    "explore.html": "Listen to speech-recognition errors in four collections of real speech, read whole recordings, or search every error.",
    "how.html": "How this study of speech recognition was done: the engines, the scoring rule, the human transcripts, the data and where AI was used.",
    "models.html": "The speech-recognition engines in this study as their makers describe them: design, size, training, intended use and release date.",
    "data.html": "Search every error the study found, download the tables, and see how they were made.",
    "ai.html": "How AI tools were used in this project, and how their work was checked.",
    "about.html": "About this capstone on speech recognition: how far the work has got, and the tool that is planned.",
    "rate.html": "Listen to a few seconds of speech and judge each version of what was said: the human reference transcript's and the speech engines', shown without saying whose is whose.",
    "account.html": "Make an account to save ratings, change your display name, or delete your account and ratings.",
    "admin.html": "The site admin's page: screen spots, export the answers, upload the reveals, publish the tallies.",
    "privacy.html": "What this site keeps about you, why, and how to have it deleted.",
    "terms.html": "What happens to the ratings and corrections you submit, and the licence they are shared under.",
    "licences.html": "Who made the recordings and transcripts on this site, and the licence each one is under.",
    "404.html": "That page isn't here.",
}
RECORDING_DESCRIPTION = "Whole {name} recordings, with the reference transcript and each speech engine's text, word by word."
#: Pages search engines should leave out of their results.
NOINDEX = {"admin.html", "404.html"}
#: Until a date is written into tools/public_page/privacy.html, the build says so.
RETENTION_PLACEHOLDER = "[date not set yet]"

#: Audio types, for the worker in front of the audio (tools/public_page/_worker.js).
AUDIO = (".mp3", ".ogg")


def patch(text: str, old: str, new: str, where: str) -> str:
    """Replace `old` once; stop if it isn't there, so a change to a template can't
    slip a claude.ai-only piece through to the public site unnoticed."""
    if old not in text:
        raise SystemExit(f"build_public: expected text not found in {where}:\n  {old[:120]}")
    return text.replace(old, new)


def json_after(text: str, marker: str) -> tuple[dict, int, int]:
    """The JSON value right after `marker`, and where it starts and ends."""
    at = text.index(marker) + len(marker)
    value, end = json.JSONDecoder().raw_decode(text, at)
    return value, at, end


def replace_json(text: str, marker: str, value) -> str:
    _, a, b = json_after(text, marker)
    return text[:a] + json.dumps(value, ensure_ascii=False) + text[b:]


def as_document(text: str) -> str:
    """The private pages leave the document skeleton to claude.ai; a normal host needs it."""
    text = text.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
    if text.lstrip().lower().startswith("<!doctype"):
        return text.replace("<!doctype html>\n", '<!doctype html>\n<html lang="en">\n', 1)
    return ('<!doctype html>\n<html lang="en">\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n' + text)


# ---------------------------------------------------------------------------
# The rating page's spots
# ---------------------------------------------------------------------------

def card_cases(pages: dict[str, dict], errors: pd.DataFrame) -> dict[tuple, str]:
    """Each card's case id, found by data set, recording, engine, kind and time."""
    index: dict[tuple, list] = {}
    for r in errors.itertuples():
        if r.start != "":
            index.setdefault((r.corpus, r.recording, r.engine, r.kind), []).append((float(r.start), r.case))
    out = {}
    for d in pages.values():
        for c in all_cards(d):
            got = [case for s, case in index.get((c["corpus"], str(c["recording"]), c["engine"], c["kind"]), [])
                   if abs(s - float(c["start"])) < 0.02]
            if got:
                out[card_key(c)] = got[0]
    return out


def clips_in(value) -> set[str]:
    """Every clip a page's data names (clips/....mp3 or .ogg), wherever it sits."""
    if isinstance(value, dict):
        return set().union(*(clips_in(v) for v in value.values())) if value else set()
    if isinstance(value, list):
        return set().union(*(clips_in(v) for v in value)) if value else set()
    return {value} if isinstance(value, str) and re.fullmatch(r"clips/[\w./-]+\.(?:mp3|ogg)", value) else set()


def all_cards(d: dict) -> list[dict]:
    one = [d["card"]] if d.get("card") else []   # a card's own page (card-<id>.html)
    return one + list(d.get("opposite", [])) + [c for k in d.get("failures", []) for c in k["cards"]]


def card_description(d: dict) -> str:
    """A card page's description, which link previews show under its title: the caption."""
    if d.get("card"):
        return d["card"].get("explanation") or d["card"]["title"]
    return f"A card that is no longer shown on the {d['dataset']['name']} page of this site."


def card_key(c: dict) -> tuple:
    return (c["corpus"], str(c["recording"]), c["engine"], c["kind"], round(float(c["start"]), 2))


def rating_spots(catalogs: dict) -> tuple[dict, dict]:
    """(rate/spots.json, {case id: spot id}) for the rating page and its links.

    Each spot gets the path of its recording's audio on this site; the recording's
    name stays out of what the page shows. Only spots on the page are linked to."""
    spots = json.loads((SPOTS / "spots.json").read_text(encoding="utf-8"))
    audio_of = {(c, r["id"]): r["audio"] for c, cat in catalogs.items() for r in cat if r.get("audio")}
    out = []
    for s in spots["spots"]:
        key = (s["c"], s["rec"])
        if s["c"] not in WITH_AUDIO or key not in audio_of:
            raise SystemExit(f"build_public: spot {s['id']} has no audio that may be played here")
        out.append({"id": s["id"], "c": s["c"], "clip": f"recordings/{s['c']}/{audio_of[key]}",
                    "views": s["views"], "rows": s["rows"]})
    on_page = {s["id"] for s in out}
    table = pd.read_csv(SPOTS / "spots.csv", dtype=str, keep_default_na=False, usecols=["id", "cases"])
    spot_of = {case: sid for sid, cases in zip(table.id, table.cases) if sid in on_page for case in cases.split()}
    return ({"spots": out, "targeted": spots["targeted"], "ordinary": spots["ordinary"], "checks": spots["checks"]},
            spot_of)


# ---------------------------------------------------------------------------
# The pages
# ---------------------------------------------------------------------------

def public_site_js() -> str:
    """The menu and tools/site_page/site.js, with the whole-recording pages as relative links."""
    js = (WIDGETS / "menu.js").read_text(encoding="utf-8") + "\n" + (SITE_PAGE / "site.js").read_text(encoding="utf-8")
    return patch(js, "const EXPLORERS = /*EXPLORERS*/{};",
                 "const EXPLORERS = " + json.dumps({c: f"recordings/{c}/" for c in CORPORA}) + ";", "site.js")


def site_page(name: str, text: str, cards: dict, spot_of: dict) -> str:
    """One of build_site.py's pages, made public."""
    text = as_document(text)
    text = replace_json(text, "const EXPLORERS = ", {c: f"recordings/{c}/" for c in CORPORA})
    # Each card's spot, for its "Rate this" link (public.js draws the link).
    d, _, _ = json_after(text, "const D = ")
    for c in all_cards(d):
        cid = cards.get(card_key(c))
        if cid in spot_of:
            c["rateSpot"] = spot_of[cid]
    text = replace_json(text, "const D = ", d)
    text = patch(text, "</style>", '</style>\n<link rel="stylesheet" href="css/public.css">', name)
    scripts = '<script src="config.js"></script>\n<script src="js/backend.js"></script>\n<script src="js/public.js"></script>\n'
    if name == "data.html":
        scripts += "<script>const RATE_SPOT = " + json.dumps(dict(sorted(spot_of.items()))) + ";</script>\n"
        text = patch(text, 'link: which === "errors" ? hearAt : null,',
                     'link: which === "errors" ? hearAt : null,\n    rate: which === "errors" ? (r => RATE_SPOT[r.case] ? `rate.html#spot=${RATE_SPOT[r.case]}&from=link` : "") : null,',
                     name)
        text = patch(text, '"Open") : ""));',
                     '"Open") : ""));\n        if (opts.rate && opts.rate(r)) tr.lastChild.append(" ", el("a", { href: opts.rate(r), class: "rate-link" }, "Rate this"));',
                     name)
    return patch(text, "<script>\nconst D = ", scripts + "<script>\nconst D = ", name)


def plain_text(text: str) -> str:
    """A sentence without its statistics' hover boxes ([[shown|detail]])."""
    return re.sub(r"\[\[([^|\]]*)\|[^\]]*\]\]", r"\1", text)


def public_meta(meta: dict) -> dict:
    """A whole-recording page's settings, with relative links in place of claude.ai's."""
    return meta | {"siteUrl": "../../index.html", "explorers": {c: f"../{c}/" for c in meta.get("explorers", {})}}


def explorer_page(corpus: str, text: str) -> str:
    """A whole-recording page, made a page of this site at recordings/<data set>/."""
    where = f"explorer/{corpus}/index.html"
    text = as_document(text)
    meta, _, _ = json_after(text, "const META = ")
    text = replace_json(text, "const META = ", public_meta(meta))
    # The laptop-only mode plays files from tools/explore_local.py; never on the public site.
    text = patch(text, 'const LOCAL = ["localhost", "127.0.0.1"].includes(location.hostname) && !location.search.includes("web");',
                 "const LOCAL = false;", where)
    text = patch(text, 'el("a", { href: `${META.siteUrl}#go-ai`, target: "_blank", rel: "noopener" }, "How AI was used")',
                 'el("a", { href: "../../ai.html" }, "How AI was used")', where)
    text = patch(text, 'Full audio is here for as many recordings as the page can hold; the local copy on the 5090 laptop (tools/explore_local.py) plays every one.',
                 "Full audio is here for some of the recordings; the others are text only.", where)
    text = patch(text, "</style>", '</style>\n<link rel="stylesheet" href="../../css/public.css">', where)
    scripts = ('<script>window.SITE_ROOT = "../../";</script>\n<script src="../../config.js"></script>\n'
               '<script src="../../js/backend.js"></script>\n<script src="../../js/public.js"></script>\n')
    return patch(text, "<script>\nconst META = ", scripts + "<script>\nconst META = ", where)


def new_page(file: str, title: str, body: str, script: str, pages: list) -> str:
    shell = (PUBLIC_PAGE / "shell.html").read_text(encoding="utf-8")
    return (shell.replace("/*TITLE*/", title)
                 .replace("/*BODY*/", (PUBLIC_PAGE / body).read_text(encoding="utf-8"))
                 .replace("/*PAGEJS*/", script)
                 .replace("/*DATA*/{}", json.dumps({"pages": pages, "current": file})))


def head_extras(text: str, description: str, root: str, noindex: bool = False) -> str:
    """A description for search results, the site's icon, and noindex where wanted,
    right after the page's title."""
    title = re.search(r"<title>[^<]*</title>\n?", text)
    if not title:
        raise SystemExit("build_public: a page has no <title>")
    # The title and description again for link previews in messages and posts
    # (Open Graph; 18 Nov 2026, when cards became shareable).
    name = html.unescape(title.group(0).strip()[len("<title>"):-len("</title>")])
    extra = (f'<meta name="description" content="{html.escape(description, quote=True)}">\n'
             f'<meta property="og:title" content="{html.escape(name, quote=True)}">\n'
             f'<meta property="og:description" content="{html.escape(description, quote=True)}">\n'
             '<meta property="og:type" content="website">\n'
             '<meta property="og:site_name" content="Writing Down Speech Is Harder Than It Sounds">\n'
             '<meta name="twitter:card" content="summary">\n'
             f'<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">\n')
    if noindex:
        extra += '<meta name="robots" content="noindex">\n'
    if not title.group(0).endswith("\n"):
        extra = "\n" + extra
    return text[:title.end()] + extra + text[title.end():]


def externalise_scripts(text: str, root: str, w: "Writer") -> str:
    """Move each inline <script> into its own file under js/inline/, named by its
    content, so the Content-Security-Policy can refuse every inline script.

    Plain scripts share one set of top-level names whether inline or loaded from a
    file, and a file loaded with <script src> runs at the same point in the page, so
    the pages behave as before. Files with the same content are written once."""
    def move(m: re.Match) -> str:
        code = m.group(1)
        name = hashlib.sha256(code.encode("utf-8")).hexdigest()[:16]
        w.text(f"js/inline/{name}.js", code)
        return f'<script src="{root}js/inline/{name}.js"></script>'
    return re.sub(r"<script>(.*?)</script>", move, text, flags=re.S)


# ---------------------------------------------------------------------------
# The files Cloudflare Pages reads: _headers, _routes.json, _worker.js
# ---------------------------------------------------------------------------

def firebase_version() -> str:
    m = re.search(r'FIREBASE_VERSION = "([\d.]+)"', (PUBLIC_PAGE / "backend.js").read_text(encoding="utf-8"))
    if not m:
        raise SystemExit("build_public: can't find FIREBASE_VERSION in backend.js")
    return m.group(1)


def auth_domain() -> str:
    m = re.search(r'authDomain:\s*"([^"]*)"', CONFIG.read_text(encoding="utf-8"))
    return m.group(1).strip() if m else ""


def content_security_policy(pages: dict[str, str]) -> str:
    """The pages' Content-Security-Policy, built from what they load.

    External scripts and stylesheets are allowed by their exact address, taken from
    the pages themselves. The rest is what the Firebase SDK reaches (checked in its
    code, 12.19.0): sign-in at identitytoolkit and securetoken, the database at
    firestore; on phones and Safari, sign-in also opens a hidden frame from the
    project's authDomain, with a loader script from apis.google.com; when the
    database's connection fails it tests the network by loading one image from
    www.google.com. tools/check_public.py loads every page under this policy in Edge,
    in test mode and against a stand-in Firebase, and fails on any refusal."""
    scripts, styles = set(), set()
    for text in pages.values():
        scripts |= set(re.findall(r'<script[^>]*\ssrc="(https://[^"]+)"', text))
        styles |= {u.split("?")[0] for u in re.findall(r'<link rel="stylesheet" href="(https://[^"]+)"', text)}
    fonts = {"https://fonts.gstatic.com"} if any("fonts.googleapis.com" in s for s in styles) else set()
    domain = auth_domain()
    frame = f"https://{domain}" if domain else "https://*.firebaseapp.com"
    parts = [
        ("default-src", ["'self'"]),
        ("script-src", ["'self'", f"https://www.gstatic.com/firebasejs/{firebase_version()}/", "https://apis.google.com", *sorted(scripts)]),
        ("style-src", ["'self'", "'unsafe-inline'", *sorted(styles)]),
        ("font-src", ["'self'", *sorted(fonts)]),
        ("img-src", ["'self'", "data:", "https://www.google.com/images/cleardot.gif"]),
        ("media-src", ["'self'"]),
        ("connect-src", ["'self'", "https://identitytoolkit.googleapis.com", "https://securetoken.googleapis.com",
                         "https://firestore.googleapis.com"]),
        ("frame-src", [frame]),
        ("worker-src", ["'self'"]),
        ("object-src", ["'none'"]),
        ("base-uri", ["'self'"]),
        ("form-action", ["'self'"]),
        ("frame-ancestors", ["'none'"]),
    ]
    return "; ".join(f"{k} {' '.join(v)}" for k, v in parts)


# Files taken off the site whose old address must stop answering at once (12 Dec 2026).
# Cloudflare Pages keeps serving a file for up to a week after a deployment drops it
# ("asset preservation": `Cache-Control: public, s-maxage=604800`, `CF-Cache-Status: HIT`),
# from each of its data centres that served it before. That is Cloudflare's own behaviour,
# not a header of ours, and no setting turns it off. A redirect is looked at before any
# file, kept or not, so a line here displaces the kept copy. A line can go a week after
# the file was removed. Never publish a file at one of these addresses.
GONE = {
    "/data/tables-experiments.json": "/data",   # held five of Noah's ratings files until 12 Dec
    "/data/tables-judge.json": "/data",         # replaced by the tiered bundles the same night
}


def redirects_file(kept) -> str:
    """`kept`: the files this build wrote (Writer.kept)."""
    lines = ["# Made by tools/build_public.py; edit there (GONE), not here.",
             "# Browsers ask for /favicon.ico on their own.",
             "/favicon.ico /favicon.svg 301",
             "# Removed files: Cloudflare would go on serving its kept copy for a week."]
    for src, dest in GONE.items():
        if any(p.as_posix().endswith(src) for p in kept):
            raise SystemExit(f"build_public: {src} is listed as removed (GONE) but is in the site")
        lines.append(f"{src} {dest} 302")
    return "\n".join(lines) + "\n"


def headers_file(csp: str) -> str:
    """public/_headers: security headers on everything, and how long browsers keep files.

    Cloudflare Pages already sends nosniff and strict-origin-when-cross-origin; they
    are written here too so the file says everything in one place. HTML, data and
    transcripts keep Pages' default (check with the server each time, cheap thanks
    to ETags), so an update shows at once. The scripts moved out of the pages are
    named by their content and never change, so they are kept for a year. Audio is
    kept a day: its names don't change when a clip is re-cut."""
    return "\n".join([
        "# Made by tools/build_public.py; edit there, not here. Cloudflare Pages reads this",
        "# file and does not serve it. Limits: 100 rules, 2,000 characters a line.",
        "/*",
        f"  Content-Security-Policy: {csp}",
        "  Strict-Transport-Security: max-age=31536000",
        "  X-Content-Type-Options: nosniff",
        "  X-Frame-Options: DENY",
        "  Referrer-Policy: strict-origin-when-cross-origin",
        "  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=(), browsing-topics=()",
        "  Cross-Origin-Opener-Policy: same-origin",
        "",
        "/js/inline/*",
        "  Cache-Control: public, max-age=31536000, immutable",
        "",
        "/clips/*",
        "  Cache-Control: public, max-age=86400",
        "",
        "/recordings/:corpus/audio/*",
        "  Cache-Control: public, max-age=86400",
        "",
        "/recordings/:corpus/audio-public/*",
        "  Cache-Control: public, max-age=86400",
        "",
    ])


def routes_file() -> str:
    """public/_routes.json: send only the audio through _worker.js. Everything else is
    served by Pages directly, free and without counting against the worker's daily
    allowance."""
    include = ["/clips/*"] + [f"/recordings/{c}/{sub}/*" for c in WITH_AUDIO for sub in ("audio", "audio-public")]
    return json.dumps({"version": 1, "include": include, "exclude": []}, indent=2) + "\n"


def robots_file() -> str:
    return "# Everything here is public. Preview deployments are kept out of search by Cloudflare itself.\nUser-agent: *\nAllow: /\n"


FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">
<rect width="32" height="32" rx="6" fill="#14213d"/>
<path d="M6 16h3M11 10v12M15 6v20M19 11v10M23 13v6M26 16h0" stroke="#ffe066" stroke-width="2.4" stroke-linecap="round"/>
</svg>
"""


# ---------------------------------------------------------------------------

def without_preview_only(text: str, where: str) -> str:
    """A page or script with every link to a preview-only page taken out: its entry in the
    menu (["label", "page"]) and its statement in the Findings list ({..., "file": "page"}).
    Stops the build if the page is still named after that, so a new kind of link cannot slip
    through to the public site."""
    for name in PREVIEW_ONLY:
        if name not in text:
            continue
        q = re.escape(name)
        text = re.sub(r',\s*\[\s*"[^"\]]*"\s*,\s*"' + q + r'"\s*\]', "", text)
        text = re.sub(r',\s*\{[^{}]*"file"\s*:\s*"' + q + r'"\s*\}', "", text)
        if name in text:
            raise SystemExit(f"build_public: {where} still names {name}, which is preview-only (PREVIEW_ONLY). "
                             "Take the link out, or teach without_preview_only() about it.")
    return text


class Writer:
    """Writes public/, copying a file only when it changed, and removes what is no
    longer part of the site."""

    def __init__(self, root: Path):
        self.root, self.kept = root, set()

    def text(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix in (".html", ".js"):
            text = without_preview_only(text, rel)
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            path.write_text(text, encoding="utf-8", newline="\n")
        self.kept.add(path)

    def copy(self, rel: str, src: Path) -> None:
        if not src.is_file():
            raise SystemExit(f"build_public: a page needs {src}, which isn't there. Run the site's builders first.")
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        s = src.stat()
        if not path.exists() or path.stat().st_size != s.st_size or int(path.stat().st_mtime) != int(s.st_mtime):
            shutil.copy2(src, path)
        self.kept.add(path)

    def prune(self) -> int:
        gone = 0
        for p in sorted(self.root.rglob("*"), reverse=True):
            if p.is_file() and p not in self.kept:
                p.unlink()
                gone += 1
            elif p.is_dir() and not any(p.iterdir()):
                p.rmdir()
        return gone


#: Noah's screening queue and its levelled clips (tools/screen_spots.py export; 15 Nov 2026).
SCREEN_QUEUE = CAPSTONE / "findings" / "screening" / "queue.csv"
SCREEN_CLIPS = Path("D:/scotus-corpus/experiments/screening-clips")


def screening_clips(w: "Writer") -> None:
    """The admin page's screener plays clips/screen/<spot>-<short|long>.mp3. Only the audio
    goes here: the queue itself (who wrote what, the judges' verdicts) is uploaded to
    Firestore from the admin page. The clips are cut on the 5090 laptop; elsewhere the
    screener has no audio, which is said, not fatal."""
    if not SCREEN_QUEUE.exists():
        return
    # The ids the screener asks for: screen_spots.items() follows a rebuilt spot to its new
    # id and leaves out spots the rebuild removed, so do the same here (22 Nov 2026).
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import screen_spots
    spots = sorted({it["spot"] for it in screen_spots.items()})
    missing = 0
    for spot in spots:
        for kind in ("short", "long"):
            src = SCREEN_CLIPS / f"{spot}-{kind}.mp3"
            if src.is_file():
                w.copy(f"clips/screen/{src.name}", src)
            else:
                missing += 1
    if missing:
        print(f"Note: {missing} screening clips missing (run tools/screen_spots.py export on the 5090 laptop)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=OUT, help="where to write (default public/)")
    args = parser.parse_args()
    out = args.out.resolve()
    w = Writer(out)

    card_files = sorted(p.name for p in SITE.glob("card-*.html"))   # one page per card (build_site.card_pages)
    finding_files = sorted(p.name for p in SITE.glob("finding-*.html"))   # one page per finding (tools/finding_pages.py)
    texts = {name: (SITE / name).read_text(encoding="utf-8") for name in SITE_PAGES + finding_files + card_files}
    pages = {name: json_after(t, "const D = ")[0] for name, t in texts.items()}
    errors = pd.read_csv(SITE / "data" / "errors.csv", dtype=str, keep_default_na=False)
    # The public site's catalog lists every publishable recording's audio
    # (build_explorer.PUBLIC_MAX_AUDIO_MB); catalog.json is the artifacts' smaller set.
    def catalog_file(c: str) -> Path:
        public = EXPLORER / c / "catalog-public.json"
        return public if public.exists() else EXPLORER / c / "catalog.json"
    catalogs = {c: json.loads(catalog_file(c).read_text(encoding="utf-8")) for c in CORPORA}

    spots, spot_of = rating_spots(catalogs)
    cards = card_cases(pages, errors)
    w.text("rate/spots.json", json.dumps(spots, ensure_ascii=False, separators=(",", ":")))

    # Every page goes out through finish(): a description, the icon, and its inline
    # scripts moved to files (for the Content-Security-Policy).
    built: dict[str, str] = {}

    def finish(rel: str, text: str, description: str) -> None:
        root = "../" * rel.count("/")
        text = externalise_scripts(head_extras(text, description, root, Path(rel).name in NOINDEX and "/" not in rel), root, w)
        built[rel] = text
        w.text(rel, text)

    # The site's pages, and every clip and data file they use.
    used = set()
    for name, text in texts.items():
        finish(name, site_page(name, text, cards, spot_of),
               DESCRIPTIONS[name] if name in DESCRIPTIONS
               else plain_text(pages[name]["page"]["short"]) if name in finding_files else card_description(pages[name]))
        used |= clips_in(pages[name])
    rows = json.loads((SITE / "data" / "row-clips.json").read_text(encoding="utf-8"))
    used |= set(rows["files"])
    for rel in sorted(used):
        w.copy(rel, SITE / rel)
    for p in sorted((SITE / "data").iterdir()):
        if p.is_file():
            w.copy(f"data/{p.name}", p)
    screening_clips(w)

    # The whole-recording pages, without the laptop's own file list or screenshots.
    for c in CORPORA:
        src = EXPLORER / c
        meta = json.loads((src / "meta.json").read_text(encoding="utf-8"))
        name = (meta.get("names") or {}).get(c) or c
        finish(f"recordings/{c}/index.html", explorer_page(c, (src / "index.html").read_text(encoding="utf-8")),
               RECORDING_DESCRIPTION.format(name=name))
        w.copy(f"recordings/{c}/catalog.json", catalog_file(c))
        w.text(f"recordings/{c}/meta.json", json.dumps(public_meta(meta)))
        for sub in ("rec", "audio", "audio-public"):
            if c == "earnings22" and sub == "audio":
                continue
            for p in sorted((src / sub).glob("*")) if (src / sub).exists() else []:
                if p.name.endswith(".part.ogg"):   # still being encoded (build_explorer.encode)
                    continue
                w.copy(f"recordings/{c}/{sub}/{p.name}", p)

    # The public site's own pages and what they load.
    nav_pages = pages["index.html"]["pages"]
    for file, title, body, script in NEW_PAGES:
        finish(file, new_page(file, title, body, script, nav_pages), DESCRIPTIONS[file])
    w.text("css/site.css", "\n".join((p).read_text(encoding="utf-8") for p in
                                     (WIDGETS / "tokens.css", SITE_PAGE / "site.css", PUBLIC_PAGE / "public.css")))
    w.text("css/public.css", (PUBLIC_PAGE / "public.css").read_text(encoding="utf-8"))
    w.text("js/widgets.js", (WIDGETS / "listen.js").read_text(encoding="utf-8") + "\n" + (WIDGETS / "compare.js").read_text(encoding="utf-8"))
    w.text("js/site.js", public_site_js())
    for name in ("backend.js", "public.js", "rate.js", "account.js", "admin.js", "static.js"):
        w.text(f"js/{name}", (PUBLIC_PAGE / name).read_text(encoding="utf-8"))
    w.text("config.js", CONFIG.read_text(encoding="utf-8"))
    # Cloudflare serves 404.html at whatever address was missing, however deep, so
    # its links and scripts are taken from the top of the site.
    page404 = new_page("404.html", "Not Found", "404.html", "static.js", nav_pages)
    finish("404.html", patch(page404, "<title>", '<base href="/">\n<title>', "404.html"), DESCRIPTIONS["404.html"])

    # What Cloudflare Pages reads (hosting/cloudflare-readiness.md).
    w.text("_headers", headers_file(content_security_policy(built)))
    w.text("_routes.json", routes_file())
    w.text("_worker.js", (PUBLIC_PAGE / "_worker.js").read_text(encoding="utf-8"))
    w.text("robots.txt", robots_file())
    w.text("favicon.svg", FAVICON)
    w.text("_redirects", redirects_file(w.kept))

    gone = w.prune()
    # Who wrote what must never reach the public site: it would undo the blind.
    leaked = [q for q in out.rglob("*") if q.name in ("transcript-sources.json", "reveals.json", "screening.json", "details.json")]
    if leaked:
        raise SystemExit(f"build_public: {leaked[0]} must not be in the public site")
    files = [p for p in out.rglob("*") if p.is_file()]
    size = sum(p.stat().st_size for p in files)
    biggest = max(files, key=lambda p: p.stat().st_size)
    print(f"{out}: {len(files)} files, {size / 1e9:.2f} GB; largest {biggest.relative_to(out)} "
          f"({biggest.stat().st_size / 2**20:.1f} MiB); {gone} old files removed")
    print(f"rating page: {len(spots['spots'])} spots ({len(spots['targeted'])} targeted, {len(spots['ordinary'])} ordinary, "
          f"{len(spots['checks'])} checks); {sum(1 for n, d in pages.items() if n in SITE_PAGES for c in all_cards(d))} cards, "
          f"{sum(1 for c in cards.values() if c in spot_of)} with a Rate link")
    config = CONFIG.read_text(encoding="utf-8")
    configured = re.search(r'apiKey:\s*"[^"]+"', config)
    print("Firebase config: " + ("filled in" if configured else "EMPTY - the pages run in test mode on localhost only"))
    # What still needs a person before the site goes live (hosting/SETUP.md, go-live checklist).
    todo = []
    if not configured:
        todo.append("hosting/firebase-config.js: paste the Firebase web config (SETUP.md step 6)")
    if not re.search(r'contactEmail:\s*"[^"]+"', config):
        todo.append("hosting/firebase-config.js: contactEmail is empty, so the privacy page has no contact address")
    if RETENTION_PLACEHOLDER in (PUBLIC_PAGE / "privacy.html").read_text(encoding="utf-8"):
        todo.append(f"tools/public_page/privacy.html: the date email addresses are deleted is still {RETENTION_PLACEHOLDER}")
    for t in todo:
        print("Before going live: " + t)
    if len(files) > MAX_FILES or biggest.stat().st_size > MAX_FILE_MB * 2**20:
        print(f"WARNING: over Cloudflare Pages' limits ({MAX_FILES} files, {MAX_FILE_MB} MiB a file)")
        return 1
    if len(files) > DASHBOARD_FILES:
        print(f"Note: more than {DASHBOARD_FILES} files, so the dashboard's drag-and-drop upload won't take it; use wrangler (SETUP.md).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
