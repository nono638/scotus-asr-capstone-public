"""Check the public site (tools/build_public.py -> public/) before uploading it.

Two kinds of check:

- On the files: every link and every file a page or its data names is in public/;
  no claude.ai address is left; every spot on the rating page has its audio, and
  nothing in public/ says who wrote which version; nothing is over Cloudflare
  Pages' limits.
- In Edge, in the pages' TEST MODE (a pretend backend in the browser; there is no
  Firebase project to talk to): make an account, confirm the email, sign out and
  in, reset a password; answer a spot with the gate closed (refused), then as an
  allowlisted tester (saved), change the answer (saved again, still one); nothing
  says who wrote what; after a pretend 24 hours the answer locks and the account
  page reveals who wrote each version and, with four raters, the others' counts;
  the admin page refuses a non-admin, sets the verified mark, publishes tallies
  and exports a CSV of the right shape; cards and data-page rows whose case is in a
  spot have "Rate this" links; the whole-recording pages load; every link
  drawn on each page leads to a file that exists. Clips play (tools/check_page.py's
  player check).

- The hosting files: _headers parses, stays inside Cloudflare's limits and has the
  security headers; its Content-Security-Policy allows every outside script and
  stylesheet the pages name and no inline script; _routes.json sends every audio
  file, and nothing else, through _worker.js; 404.html, robots.txt and the icon
  are there; no page has an inline script left.
- Every page: a title of its own, a description, a language, one main heading,
  labels on every form field, alt text on every image, names on buttons and
  links, and the footer's links to the credits, privacy, contributor terms and
  contact. The sign-up form links the privacy notice.

Served from a local port the way Cloudflare Pages serves it: the headers from
_headers on every response, /page for /page.html, 404.html with status 404 for any
missing address, and a request for part of a file answered with the whole file.
public/_worker.js is run in Edge as a service worker in front of the audio, as Pages
runs it, so the clips' jumps go through the same code. Any Content-Security-Policy
refusal on any page is a failure. A second run puts the pages in Firebase mode
against a stand-in config: the real SDK loads from gstatic, and calls to Google's
sign-in and database addresses are answered locally, so nothing reaches a real
project; it checks the policy lets those calls out (desktop, and as an iPhone, where
sign-in also opens a hidden frame).

    python tools/check_public.py [--show]
    python tools/check_public.py --serve 8000     # just serve public/ to try it by hand
    python tools/check_public.py --live https://asr-errors.pages.dev   # after uploading

--live checks the real site from outside, with Python alone: the headers arrive,
/no-such-page gives the 404 page with status 404, a clip answers a range with 206,
each file type has the right Content-Type, and _headers is not served. It also asks
GitHub for the per-second table the data page links to (tools/seconds_release.json):
the release page, the two files and the column guide each answer 200, and the two
files have the sizes the page states. A missing file is a failure; GitHub refusing
for now (a rate limit, a server error, no connection) is a warning, not a failure.

Prints one line per check and exits 1 if any failed. What it cannot check: Firebase
itself and the Firestore rules (hosting/firestore.rules), which need a real project.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import functools
import re
import socketserver
import sys
import threading
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse, unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_page  # noqa: E402  (its server, check() and player check)
from check_page import check  # noqa: E402

from playwright.sync_api import Page, TimeoutError as PlaywrightTimeout, sync_playwright  # noqa: E402


def _wait_for_function(self, expression, arg=None, timeout=30000, polling=None):
    """Page.wait_for_function, by asking again and again. Playwright's own version
    runs its test through eval inside the page, which the site's
    Content-Security-Policy refuses (rightly); page.evaluate is not affected."""
    end = time.monotonic() + (timeout or 30000) / 1000
    while True:
        if self.evaluate(expression, arg) if arg is not None else self.evaluate(expression):
            return True
        if time.monotonic() > end:
            raise PlaywrightTimeout(f"Timeout {timeout}ms exceeded waiting for: {expression[:100]}")
        time.sleep(0.05)


Page.wait_for_function = _wait_for_function   # also used by check_page.play_and_watch

CAPSTONE = Path(__file__).resolve().parent.parent
PUBLIC = CAPSTONE / "public"
FINDING_FILES = sorted(p.name for p in PUBLIC.glob("finding-*.html"))   # one page per finding (tools/finding_pages.py)
TEXT = {".html", ".js", ".json", ".css", ".csv", ".txt"}
#: The admin page's CSV (tools/public_page/admin.js).
COLUMNS = ["evaluation_id", "uid", "spot", "corpus", "licence", "guidelines", "came_from", "order",
           *[c for n in range(1, 6) for c in (f"shown_{n}", f"answer_{n}")], "best", "answers_json",
           "punct", "punct_note", "typed", "played", "seconds", "difference", "interest", "comment", "hearing", "fits", "ambiguous", "created", "updated",
           "court_reporter", "transcriptionist", "verified", "mine"]
#: The test accounts' password: 15 characters or more, as the form asks.
PASSWORD = "a-long-test-password"


def target(root: Path, base: str, href: str) -> Path | None:
    """The file in public/ an address on page `base` points to, or None if it leaves the site.
    /page means page.html, as on Cloudflare Pages."""
    url = urljoin(base, href)
    p = urlparse(url)
    if p.scheme not in ("http", "https") or p.netloc != urlparse(base).netloc:
        return None
    path = unquote(p.path).lstrip("/")
    f = root / path
    if not path or path.endswith("/"):
        return f / "index.html"
    if not f.exists() and f.with_name(f.name + ".html").exists():
        return f.with_name(f.name + ".html")
    return f


# ---------------------------------------------------------------------------
# Cloudflare Pages' files, and a local server that behaves like Pages
# ---------------------------------------------------------------------------

AUDIO = (".mp3", ".ogg")
HOSTING = {"_headers", "_routes.json", "_worker.js", "_redirects"}


def read_headers(path: Path) -> list[tuple[str, list[tuple[str, str]]]]:
    """public/_headers as [(path pattern, [(name, value), ...]), ...]. A name starting
    with "! " removes that header, as on Pages."""
    rules: list[tuple[str, list[tuple[str, str]]]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            rules.append((line.strip(), []))
        elif rules:
            name, _, value = line.strip().partition(":")
            rules[-1][1].append((name.strip(), value.strip()))
    return rules


def pattern_regex(pattern: str) -> re.Pattern:
    """A _headers or _routes.json path: * matches anything, :name one path segment."""
    out = ""
    for part in re.split(r"(\*|:[A-Za-z]\w*)", pattern):
        out += ".*" if part == "*" else "[^/]+" if part.startswith(":") and len(part) > 1 else re.escape(part)
    return re.compile(out)


def headers_for(rules, path: str) -> dict[str, str]:
    """The headers Pages adds to `path`: every matching rule, the same header joined with commas."""
    got: dict[str, list[str]] = {}
    for pattern, items in rules:
        if pattern_regex(pattern).fullmatch(path):
            for name, value in items:
                if name.startswith("!"):
                    got.pop(name[1:].strip().lower(), None)
                else:
                    got.setdefault(name.lower(), []).append(value)
    return {k: ", ".join(v) for k, v in got.items()}


def csp_of(headers: dict[str, str]) -> dict[str, list[str]]:
    out = {}
    for part in headers.get("content-security-policy", "").split(";"):
        bits = part.split()
        if bits:
            out[bits[0]] = bits[1:]
    return out


def csp_allows(sources: list[str], url: str) -> bool:
    """Whether a CSP source list lets `url` load (host, and path when the source has one)."""
    u = urlparse(url)
    for s in sources:
        if s in ("*",) or s == f"{u.scheme}:":
            return True
        if not s.startswith("https://"):
            continue
        h = urlparse(s)
        host_ok = u.hostname == h.hostname or (h.hostname.startswith("*.") and u.hostname.endswith(h.hostname[1:]))
        path = h.path or "/"
        path_ok = path == "/" or (u.path.startswith(path) if path.endswith("/") else u.path == path)
        if host_ok and path_ok:
            return True
    return False


def routes_hit(routes: dict, path: str) -> bool:
    hit = lambda rules: any(pattern_regex(r).fullmatch(path) for r in rules)
    return hit(routes.get("include", [])) and not hit(routes.get("exclude", []))


SERVICE_WORKER = """// Only for tools/check_public.py: runs public/_worker.js in front of the audio, as
// Cloudflare Pages does, with Pages' assets standing behind it.
import worker from "/__check_worker.js";
const INCLUDE = %s, EXCLUDE = %s;   // _routes.json, as patterns
const hit = (p, rules) => rules.some(r => new RegExp("^(?:" + r + ")$").test(p));
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (u.origin !== location.origin || !hit(u.pathname, INCLUDE) || hit(u.pathname, EXCLUDE)) return;
  e.respondWith(worker.fetch(e.request, { ASSETS: { fetch: r => fetch(r) } }));
});
"""


def service_worker(root: Path) -> bytes:
    routes = json.loads((root / "_routes.json").read_text(encoding="utf-8"))
    pats = lambda key: json.dumps([pattern_regex(r).pattern for r in routes.get(key, [])])
    return (SERVICE_WORKER % (pats("include"), pats("exclude"))).encode("utf-8")


class PagesHandler(check_page.RangeHandler):
    """Serves public/ as Cloudflare Pages does (hosting/cloudflare-readiness.md):
    _headers on every response; /page.html redirected to /page and /dir/index.html to
    /dir/; /page served from page.html; 404.html with status 404 for anything missing;
    the hosting files not served; the redirects in _redirects; and, unless `ranges` is
    set (for --serve), a Range request answered with the whole file and 200."""

    ranges = False
    root = PUBLIC

    def send_head(self):
        self._left = None
        self._extra = headers_for(self._rules(), urlparse(self.path).path)
        path = unquote(urlparse(self.path).path)
        if path == "/__check_sw.js":
            return self._bytes(200, "text/javascript", service_worker(self.root))
        if path == "/__check_worker.js":
            return self._bytes(200, "text/javascript", (self.root / "_worker.js").read_bytes())
        for line in self._redirects():
            src, dest, *code = line.split()
            if path == src:
                return self._redirect(dest, int(code[0]) if code else 302)
        name = path.rsplit("/", 1)[-1]
        if path.count("/") == 1 and name in HOSTING:
            return self._not_found()
        if path.endswith("/index.html"):
            return self._redirect(path[:-len("index.html")], 308)
        if path.endswith(".html") and path != "/404.html":
            return self._redirect(path[:-len(".html")], 308)
        # Pages knows files, not folders: /x is x.html, or x/index.html after a redirect
        # to /x/. (So /rate is rate.html, though rate/spots.json sits beside it.)
        f = self.root / path.lstrip("/")
        page = self.root / (path.strip("/") + ".html")
        if path.endswith("/"):
            if (f / "index.html").is_file():
                f = f / "index.html"
            elif path != "/" and page.is_file():
                return self._redirect(path.rstrip("/"), 308)
            else:
                return self._not_found()
        elif not f.is_file():
            if page.is_file():
                f = page
            elif (f / "index.html").is_file():
                return self._redirect(path + "/", 308)
            else:
                return self._not_found()
        self.path = "/" + f.relative_to(self.root).as_posix()
        if not self.ranges and "Range" in self.headers:
            del self.headers["Range"]
        return super().send_head()

    def _rules(self):
        h = self.root / "_headers"
        return read_headers(h) if h.exists() else []

    def _redirects(self):
        r = self.root / "_redirects"
        return [l for l in r.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")] if r.exists() else []

    def _bytes(self, status: int, kind: str, data: bytes):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        return io.BytesIO(data)

    def _redirect(self, where: str, status: int):
        query = urlparse(self.path).query
        self.send_response(status)
        self.send_header("Location", where + ("?" + query if query else ""))
        self.send_header("Content-Length", "0")
        self.end_headers()
        return None

    def _not_found(self):
        page = self.root / "404.html"
        return self._bytes(404, "text/html; charset=utf-8", page.read_bytes() if page.exists() else b"Not found")

    def end_headers(self):
        for k, v in getattr(self, "_extra", {}).items():
            self.send_header(k, v)
        super().end_headers()


def serve_like_pages(root: Path, port: int = 0, ranges: bool = False):
    handler = functools.partial(type("Handler", (PagesHandler,), {"root": root, "ranges": ranges}), directory=str(root))
    server = socketserver.ThreadingTCPServer(("127.0.0.1", port), handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, server.server_address[1]


def check_hosting(root: Path) -> None:
    """The files Cloudflare Pages reads, and what every page needs from them."""
    for name in ("_headers", "_routes.json", "_worker.js", "404.html", "robots.txt", "favicon.svg"):
        check((root / name).is_file(), f"public/{name} is there")
    text = (root / "_headers").read_text(encoding="utf-8")
    rules = read_headers(root / "_headers")
    check(0 < len(rules) <= 100, f"_headers: {len(rules)} rules (Pages takes up to 100)")
    long = [l[:60] for l in text.splitlines() if len(l) > 2000]
    check(not long, "_headers: no line over 2,000 characters" + (f": {long}" if long else ""))
    check(all(p.startswith("/") and items for p, items in rules), "_headers: every rule is a path with at least one header")
    check(all(re.fullmatch(r"!?\s?[A-Za-z0-9-]+", n) and v for _, items in rules for n, v in items),
          "_headers: every line is 'Name: value'")
    check(all(p.count("*") <= 1 for p, _ in rules), "_headers: at most one * in each path, as Pages allows")
    # A file taken off the site has a redirect, and no file, at its old address
    # (build_public.GONE: Cloudflare would serve its kept copy for a week otherwise).
    for src, dest in removed_files(root):
        check(not (root / src.lstrip("/")).exists() and (root / (dest.strip("/") + ".html")).is_file(),
              f"_redirects: {src} is not in the site and goes to a page that is ({dest})")
    page = headers_for(rules, "/scotus")
    for name in ("content-security-policy", "strict-transport-security", "x-content-type-options",
                 "referrer-policy", "permissions-policy", "x-frame-options"):
        check(name in page, f"_headers: pages get {name}")
    check(page.get("x-content-type-options") == "nosniff", "_headers: nosniff")
    check(page.get("referrer-policy") in ("strict-origin-when-cross-origin", "strict-origin"),
          "_headers: the referrer policy still sends the site's address to Firebase (an API key limited to the site needs it)")
    check("max-age=" in page.get("strict-transport-security", ""), "_headers: HSTS has a max-age")
    csp = csp_of(page)
    check(page.get("content-security-policy", "").count("default-src") == 1, "_headers: exactly one Content-Security-Policy applies to a page")
    check(csp.get("object-src") == ["'none'"] and csp.get("frame-ancestors") == ["'none'"] and csp.get("base-uri") == ["'self'"],
          "CSP: no plugins, no framing by other sites, no outside <base>")
    script = csp.get("script-src", [])
    check(script and not any(s in script for s in ("'unsafe-inline'", "'unsafe-eval'", "*", "https:", "data:")),
          f"CSP: scripts only from named places, no inline scripts or eval")
    check(not any(s in ("https://www.gstatic.com", "https://cdnjs.cloudflare.com") for s in script),
          "CSP: shared script hosts (gstatic, cdnjs) are allowed by exact path, not whole")
    version = re.search(r'FIREBASE_VERSION = "([\d.]+)"', (root / "js" / "backend.js").read_text(encoding="utf-8")).group(1)
    check(csp_allows(script, f"https://www.gstatic.com/firebasejs/{version}/firebase-auth.js"), f"CSP: the Firebase SDK {version} may load")
    for need in ("https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword", "https://securetoken.googleapis.com/v1/token",
                 "https://firestore.googleapis.com/google.firestore.v1.Firestore/Listen/channel"):
        check(csp_allows(csp.get("connect-src", []), need), f"CSP: the pages may reach {urlparse(need).hostname}")
    # Every outside script and stylesheet any page names is allowed.
    outside, inline = [], []
    for f in root.rglob("*.html"):
        t = f.read_text(encoding="utf-8")
        rel = f.relative_to(root).as_posix()
        for u in re.findall(r'<script[^>]*\ssrc="(https?://[^"]+)"', t):
            if not csp_allows(script, u):
                outside.append(f"{rel}: {u}")
        for u in re.findall(r'<link rel="stylesheet" href="(https?://[^"]+)"', t):
            if not csp_allows(csp.get("style-src", []), u):
                outside.append(f"{rel}: {u}")
        if re.search(r"<script(?![^>]*\ssrc=)[^>]*>\s*\S", t) or re.search(r"\son[a-z]+=\"", t):
            inline.append(rel)
    check(not outside, "CSP: allows every outside script and stylesheet the pages name" + (f": {outside[:3]}" if outside else ""))
    check(not inline, "no page has an inline script or onclick= left (the CSP would refuse it)" + (f": {inline[:4]}" if inline else ""))
    # _routes.json: every audio file through the worker, nothing else.
    routes = json.loads((root / "_routes.json").read_text(encoding="utf-8"))
    rules_n = len(routes.get("include", [])) + len(routes.get("exclude", []))
    check(routes.get("version") == 1 and routes.get("include") and rules_n <= 100
          and all(len(r) <= 100 and r.startswith("/") for r in routes["include"] + routes.get("exclude", [])),
          f"_routes.json: version 1, {rules_n} rules, within Pages' limits")
    files = ["/" + p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()]
    audio = [f for f in files if f.endswith(AUDIO)]
    missed = [f for f in audio if not routes_hit(routes, f)]
    extra = [f for f in files if routes_hit(routes, f) and not f.endswith(AUDIO)]
    check(not missed, f"_routes.json: all {len(audio)} audio files go through the worker (so they can jump)" + (f": {missed[:3]}" if missed else ""))
    check(not extra, "_routes.json: nothing but audio goes through it (the rest stays free and unlimited)" + (f": {extra[:3]}" if extra else ""))
    # Deployed with wrangler (20,000 files, checked below); the dashboard's drag-and-drop
    # upload takes only 1,000, which every recording's audio (12 Nov) goes past.
    if len(files) > 1000:
        print(f"note  {len(files)} files: too many for the dashboard's drag-and-drop upload (1,000); deploy with wrangler")
    check(b"Allow: /" in (root / "robots.txt").read_bytes(), "robots.txt lets search engines in")
    check('<base href="/">' in (root / "404.html").read_text(encoding="utf-8"),
          "404.html takes its links from the top of the site (it is shown at any depth)")


# ---------------------------------------------------------------------------
# The files
# ---------------------------------------------------------------------------

def with_scripts(root: Path, page: str) -> str:
    """A page and the scripts build_public.py moved out of it (js/inline/), as one text."""
    text = (root / page).read_text(encoding="utf-8")
    for src in re.findall(r'<script src="((?:\.\./)*js/inline/[0-9a-f]+\.js)"', text):
        text += "\n" + (root / Path(page).parent / src).resolve().read_text(encoding="utf-8")
    return text


def check_files(root: Path) -> None:
    files = [p for p in root.rglob("*") if p.is_file()]
    check(bool(files), f"public/ has {len(files)} files")
    check(len(files) <= 20000, f"under Cloudflare Pages' 20,000 files ({len(files)}; the dashboard upload takes 1,000)")
    big = [p for p in files if p.stat().st_size > 25 * 2**20]
    check(not big, "no file over 25 MiB" + (f": {big[:3]}" if big else ""))
    left = []
    for p in files:
        if p.suffix in TEXT and re.search(r"https?://claude\.ai|claude\.ai/(artifact|code)", p.read_text(encoding="utf-8", errors="replace")):
            left.append(str(p.relative_to(root)))
    check(not left, "no claude.ai addresses left" + (f": {left[:5]}" if left else ""))
    check(not list(root.rglob("local-audio.json")), "the laptop's own audio list is not published")
    # Pages held back for the preview (build_public.PREVIEW_ONLY): no file and no link.
    import build_public  # noqa: PLC0415
    for name in build_public.PREVIEW_ONLY:
        named = [str(p.relative_to(root)) for p in files
                 if p.suffix in TEXT and name in p.read_text(encoding="utf-8", errors="replace")]
        check(not (root / name).exists() and not named,
              f"{name} is preview-only: not published, and nothing links to it" + (f": {named[:5]}" if named else ""))

    # Static src= and href= in the pages.
    missing = []
    for page in root.rglob("*.html"):
        base = "http://site/" + page.relative_to(root).as_posix()
        for href in re.findall(r'(?:src|href)="([^"]+)"', page.read_text(encoding="utf-8")):
            if "${" in href or href.startswith(("#", "mailto:")):
                continue
            f = target(root, base, href)
            if f is not None and not f.exists():
                missing.append(f"{page.relative_to(root)} -> {href}")
    check(not missing, "every static link and script in the pages exists" + (f": {missing[:5]}" if missing else ""))

    # The rating page's spots, and the whole-recording pages' audio.
    spots = json.loads((root / "rate" / "spots.json").read_text(encoding="utf-8"))
    gone = sorted({s["clip"] for s in spots["spots"] if not (root / s["clip"]).exists()})
    check(not gone, f"all {len(spots['spots'])} spots on the rating page have their audio" + (f": {gone[:3]}" if gone else ""))
    check(all(s["c"] in ("scotus", "edacc", "coraal") for s in spots["spots"]), "no Earnings-22 audio on the rating page")
    leaked = sorted({k for s in spots["spots"] for k in s if k not in ("id", "c", "clip", "views", "rows")}
                    | {k for s in spots["spots"] for r in s["rows"] for k in r if k not in ("v", "w", "u")})
    check(not leaked, "rate/spots.json says nothing about who wrote which version" + (f": {leaked}" if leaked else ""))
    # reveals.json: its name until 24 Nov 2026.
    check(not [q for n in ("transcript-sources.json", "reveals.json") for q in root.rglob(n)],
          "transcript-sources.json (where each version came from) is not in public/")
    ids = {s["id"] for s in spots["spots"]}
    check(set(spots["targeted"]) | set(spots["ordinary"]) | set(spots["checks"]) <= ids, "every spot the pools name is on the page")
    check(all(2 <= len(s["rows"]) <= 5 and all(len(r["w"]) == len(r["u"]) for r in s["rows"]) for s in spots["spots"]),
          "each spot has two to five versions, with an underline mark for every word")
    for c in ("scotus", "edacc", "coraal", "earnings22"):
        cat = json.loads((root / "recordings" / c / "catalog.json").read_text(encoding="utf-8"))
        no = [r["audio"] for r in cat if r.get("audio") and not (root / "recordings" / c / r["audio"]).exists()]
        shards = [r["shard"] for r in cat if not (root / "recordings" / c / r["shard"]).exists()]
        check(not no and not shards, f"recordings/{c}: every catalogued audio file and transcript exists")
        check(c != "earnings22" or not list((root / "recordings" / c).glob("audio/*")), f"recordings/{c}: no audio" if c == "earnings22" else f"recordings/{c}: ok")
    rows = json.loads((root / "data" / "row-clips.json").read_text(encoding="utf-8"))
    check(all((root / f).exists() for f in rows["files"]), "the data page's row clips exist")
    for page in ("scotus.html", "edacc.html", "coraal.html", "index.html"):
        text = with_scripts(root, page)
        clips = set(re.findall(r'"clip": ?"(clips/[^"]+)"', text))
        check(all((root / c).exists() for c in clips), f"{page}: all {len(clips)} card clips exist")


# ---------------------------------------------------------------------------
# In the browser
# ---------------------------------------------------------------------------

def links_on(page, root: Path, label: str) -> None:
    """Every link drawn on the page that stays on the site leads to a file."""
    hrefs = page.eval_on_selector_all("a[href]", "as => as.map(a => a.href)")
    bad = sorted({h for h in hrefs if (f := target(root, page.url, h)) is not None and not f.exists()})
    check(not bad, f"{label}: all {len(hrefs)} links lead somewhere" + (f": {bad[:4]}" if bad else ""))


def test_state(page) -> dict:
    return page.evaluate("JSON.parse(localStorage.getItem('site.testBackend') || '{}')")


def check_account(page, url: str) -> None:
    page.goto(f"{url}/account.html")
    page.wait_for_selector("#test-banner")
    check("TEST MODE" in page.inner_text("#test-banner"), "account: the test-mode banner shows")
    page.click("[data-test=wipe]")
    page.wait_for_selector("#signup-form", state="visible")
    # A short password is refused before anything is made.
    page.fill("#up-name", "Tester")
    page.fill("#up-email", "tester@example.com")
    page.fill("#up-password", "short")
    check(not page.is_visible("#up-tr-box"), "account: the transcriptionist question waits for the first answer")
    page.check("input[name=up-cr][value=no]")
    check(page.is_visible("#up-tr-box"), "account: not a court reporter, so it asks about transcription")
    page.check("input[name=up-tr][value=yes]")
    page.check("#up-adult"); page.check("#up-agree"); page.check("#up-terms")
    page.evaluate("document.querySelector('#up-password').removeAttribute('minlength')")
    page.click("#signup-form button[type=submit]")
    page.wait_for_function("document.querySelector('#up-say').textContent.includes('15 characters')", timeout=3000)
    check(True, "account: a password under 15 characters is refused")
    page.fill("#up-password", PASSWORD)
    page.click("#signup-form button[type=submit]")
    page.wait_for_selector("#verify", state="visible")
    check(page.is_visible("#verify"), "account: after sign-up it asks to confirm the email")
    try:
        page.wait_for_function("document.querySelector('#nav').textContent.includes('Account (Tester)')", timeout=5000)
    except Exception:
        pass
    check("Account (Tester)" in page.locator("#nav").text_content(), "account: the bar shows the display name")
    check("check your address" in page.inner_text("#test-banner"), "account: a (pretend) verification email was sent")
    prof = list(test_state(page)["profiles"].values())[0]
    check(prof.get("court_reporter") is False and prof.get("transcriptionist") is True and "background" not in prof,
          f"account: the two questions are saved and nothing else about the person ({prof})")
    page.click("[data-test=verify]")
    page.click("#verify-done")
    page.wait_for_selector("#verify", state="hidden")
    check(True, "account: after the link is clicked the email counts as confirmed")
    # A saved profile shows as a sentence with an Edit button, not as the questions again
    # (Noah, 16 Nov: it "shouldn't be asking me on my login page every time").
    page.wait_for_selector("#profile-view", state="visible")
    check(not page.is_visible("#profile-form")
          and "You're a transcriptionist, not a court reporter." in page.inner_text("#profile-view")
          and "Tester" in page.inner_text("#me-name-shown"),
          "account: a saved profile is shown as a sentence, and the questions are not asked again")
    page.click("#profile-edit")
    page.wait_for_selector("#profile-form", state="visible")
    check(page.input_value("#me-name") == "Tester"
          and page.is_checked("input[name=me-cr][value=no]") and page.is_checked("input[name=me-tr][value=yes]"),
          "account: Edit opens the questions with the saved answers filled in")
    page.click("#profile-cancel")
    check(page.is_visible("#profile-view") and not page.is_visible("#profile-form"), "account: Cancel goes back to the sentence")
    page.click("#profile-edit")
    page.fill("#me-name", "Tester Two")
    page.check("input[name=me-cr][value=yes]")
    check(not page.is_visible("#me-tr-box"), "account: a court reporter isn't asked about transcription")
    page.click("#profile-form button[type=submit]")
    page.wait_for_function("document.querySelector('#me-say').textContent === 'Saved.'")
    prof = list(test_state(page)["profiles"].values())[0]
    check(prof["displayName"] == "Tester Two" and prof["court_reporter"] is True and "transcriptionist" not in prof,
          f"account: the profile is saved; a court reporter has no transcriptionist answer ({prof})")
    check(page.is_visible("#profile-view") and not page.is_visible("#profile-form")
          and "You're a court reporter." in page.inner_text("#profile-view")
          and page.inner_text("#me-name-shown") == "Tester Two",
          "account: after saving, the new answer shows as a sentence")
    check("tester@example.com" not in json.dumps(test_state(page)["profiles"]), "account: the profile has no email in it")
    page.reload()
    page.wait_for_selector("#profile-view", state="visible")
    check(not page.is_visible("#profile-form") and "You're a court reporter." in page.inner_text("#profile-view"),
          "account: signing in again shows the saved answer, without asking")
    page.click("#signout")
    page.wait_for_selector("#signin-form", state="visible")
    check(True, "account: sign out")
    page.fill("#in-email", "tester@example.com"); page.fill("#in-password", "wrong-password")
    page.click("#signin-form button[type=submit]")
    page.wait_for_function("document.querySelector('#in-say').textContent.includes(\"don't match\")")
    check(True, "account: a wrong password is refused")
    page.fill("#in-password", PASSWORD)
    page.click("#signin-form button[type=submit]")
    page.wait_for_selector("#signed-in", state="visible")
    check(True, "account: sign in")
    page.click("#signout")
    page.wait_for_selector("#reset-form", state="visible")
    page.fill("#reset-email", "tester@example.com")
    page.click("#reset-form button[type=submit]")
    page.wait_for_function("document.querySelector('#reset-say').textContent.includes('on its way')")
    check("reset your password" in page.inner_text("#test-banner"), "account: password reset sends a (pretend) email")
    page.fill("#in-email", "tester@example.com"); page.fill("#in-password", PASSWORD)
    page.click("#signin-form button[type=submit]")
    page.wait_for_selector("#signed-in", state="visible")


def answer_spot(page, first: str = "right") -> int:
    """Answer every version of the spot on screen: the first `first`, the rest
    "wrong"; star the first; tick punctuation; type a formula-like text."""
    rows = page.eval_on_selector_all("#versions .version", "vs => vs.map(v => v.dataset.v)")
    for i, v in enumerate(rows):
        page.check(f'#versions input[name="ans-{v}"][value="{first if i == 0 else "wrong"}"]')
    if not page.is_checked(f'#versions input[name="best"][value="{rows[0]}"]'):
        page.click(f'#versions input[name="best"][value="{rows[0]}"]')
    page.check("#punct")
    page.fill("#punct-note", "a question?")
    page.fill("#typed", "=1+1 a test, with a comma")
    page.check('#interest input[value="4"]')
    page.check('#difference input[value="writing"]')
    page.fill("#comment", "worth a second listen")
    page.check('#hearing input[value="difficult"]')
    page.check('#fits input[value="yes"]')
    return len(rows)


def check_rate(page, url: str) -> str:
    page.goto(f"{url}/rate.html")
    page.wait_for_selector("#spot .failure-card")
    page.wait_for_selector("#gate", state="visible", timeout=5000)
    check(page.is_visible("#gate"), "rate: the gate notice shows while the site is closed to the public")
    spot = page.evaluate("current.id")
    check(page.evaluate("cameFrom") == "targeted" or page.evaluate("cameFrom") in ("ordinary", "check"),
          f"rate: the first clip comes from a pool ({page.evaluate('cameFrom')})")
    shown = page.inner_text("#spot") + page.inner_text("#versions")
    named = [w for w in ("Nemotron", "Qwen", "Whisper", "Parakeet", "record", "Sonnet") if w in shown]
    check(not named, "rate: nothing says who wrote which version" + (f" ({named})" if named else ""))
    letters = page.eval_on_selector_all("#versions .version-letter", "ls => ls.map(l => l.textContent)")
    check(letters == list("ABCDE"[:len(letters)]) and 2 <= len(letters) <= 5, f"rate: the versions are lettered A, B, ... ({letters})")
    check(page.locator("#versions u").count() > 0, "rate: the words that differ are underlined")
    check(page.locator("#versions .version").first.locator("input[type=radio]").count() == 4,
          "rate: each version has the three answers and the Best star")
    # Play the clip.
    button = page.locator("#spot .listen-controls button").first
    check_page.play_and_watch(page, button, "rate: the clip")
    n = answer_spot(page)
    page.click("#save")
    page.wait_for_function("document.querySelector('#say').textContent.includes('invited testers')")
    check(not test_state(page).get("evaluations"), "rate: with the gate closed and not on the allowlist, nothing is saved")
    page.check("[data-test=allowlist]")
    page.wait_for_timeout(300)
    # The research agreement (22 Nov 2026): an account without it is asked, and nothing is saved until it is ticked.
    check(all(p.get("agreed") == "1.0" for p in test_state(page).get("profiles", {}).values()) and not page.is_visible("#agree"),
          "rate: an account that ticked the research agreement at sign-up is not asked again")
    page.uncheck("[data-test=agreed]")
    page.wait_for_selector("#agree", state="visible")
    page.wait_for_selector("#spot .failure-card")
    answer_spot(page)
    page.click("#save")
    page.wait_for_function("document.querySelector('#say').textContent.includes('research agreement')")
    check(not test_state(page).get("evaluations"), "rate: without the research agreement, nothing is saved")
    page.click("#agree-go")
    page.wait_for_function("document.querySelector('#agree-say').textContent.includes('tick the box')")
    page.check("#agree-tick")
    page.click("#agree-go")
    page.wait_for_selector("#agree", state="hidden")
    check(all(p.get("agreed") == "1.0" for p in test_state(page).get("profiles", {}).values()), "rate: ticking the research agreement is recorded on the profile")
    # A version left without an answer is pointed out.
    page.wait_for_selector("#spot .failure-card")
    first_v = page.eval_on_selector("#versions .version", "v => v.dataset.v")
    page.evaluate(f"document.querySelectorAll('#versions input[name=\"ans-{first_v}\"]').forEach(i => i.checked = false)")
    page.click("#save")
    page.wait_for_function("document.querySelector('#say').textContent.includes('Please choose an answer for A')")
    check(True, "rate: a version without an answer is pointed out, by its letter")
    # The two questions asked once for the clip (24 Nov 2026).
    page.evaluate("document.querySelectorAll('#hearing input').forEach(i => { i.checked = false; })")
    page.click("#save")
    page.wait_for_function("document.querySelector('#say').textContent.includes('how clearly')")
    answer_spot(page)
    page.evaluate("document.querySelectorAll('#fits input').forEach(i => { i.checked = false; })")
    page.click("#save")
    page.wait_for_function("document.querySelector('#say').textContent.includes('fit more than one')")
    check(not test_state(page).get("evaluations"), "rate: how clearly, and could it fit more than one, must both be answered")
    for bad in ({"hearing": "clear", "fits": "no", "answers": {}}, {"fits": "no"}, {"hearing": "clear"},
                {"hearing": "cant", "answers": {first_v: "cant_hear"}}):
        got = page.evaluate("b => Backend.saveEvaluation(current.id, current.c, { ...answer(), hearing: undefined, fits: undefined, ...b })"
                            ".then(() => 'saved', e => e.code)", bad)
        check(got == "invalid", f"rate: the backend refuses an answer with {bad} ({got})")
    n = answer_spot(page)
    page.click("#save")
    page.wait_for_function("document.querySelector('#say').textContent.includes('Saved')")
    check("Sonnet" not in page.inner_text("#spot") + page.inner_text("#versions") and "who wrote" not in page.inner_text("#say"),
          "rate: nothing is revealed on saving")
    s = test_state(page)
    r = list(s["evaluations"].values())
    check(len(r) == 1 and r[0]["spot"] == spot, "rate: on the allowlist, the answer is saved, one per person per spot")
    e = r[0] if r else {}
    check(len(e.get("order", [])) == n and len(e.get("answers", {})) == n and e.get("best") == e["order"][0]
          and e["answers"][e["order"][0]] == "right" and e.get("punct") is True and e.get("played")
          and isinstance(e.get("seconds"), int) and e.get("licence") and e.get("guidelines") == "1.3",
          f"rate: the answer is stored as given ({e})")
    check(e.get("interest") == 4 and e.get("difference") == "writing" and e.get("comment") == "worth a second listen",
          f"rate: how interesting, real difference or writing, and the comment are stored ({e.get('interest')}, {e.get('difference')})")
    check(e.get("hearing") == "difficult" and e.get("fits") == "yes" and "ambiguous" not in e,
          f"rate: how clearly, and could it fit more than one, are stored ({e.get('hearing')}, {e.get('fits')})")
    check(not s.get("coverage") and not s.get("tallies"), "rate: saving writes nothing shared (no counter)")
    first = e
    # Change the answer.
    page.wait_for_timeout(50)
    page.check(f'#versions input[name="ans-{e["order"][0]}"][value="harmless"]')
    page.fill("#typed", "what I heard")
    page.click("#save")
    page.wait_for_function("document.querySelector('#say').textContent.includes('changes are saved')")
    r = list(test_state(page)["evaluations"].values())
    check(len(r) == 1 and r[0]["answers"][r[0]["order"][0]] == "harmless" and r[0]["typed"] == "what I heard"
          and r[0]["created"] == first["created"] and r[0]["order"] == first["order"],
          "rate: changing the answer updates the same one, in the same order")
    check(spot in page.inner_text("#mine"), "rate: the clip is listed under Your answers")
    # Save and next moves on; coming back fills the form in, in the same order.
    page.click("#save-next")
    page.wait_for_function(f"current && current.id !== '{spot}'")
    check(page.evaluate("!mine.has(current.id)"), "rate: Save and next moves on to a clip not yet answered")
    page.click(f"#mine a[href*='{spot}']")
    page.wait_for_function(f"current && current.id === '{spot}'")
    check(page.is_checked(f'#versions input[name="ans-{e["order"][0]}"][value="harmless"]') and page.input_value("#typed") == "what I heard"
          and page.evaluate("order") == first["order"], "rate: going back to an answered clip shows the saved answer")
    check(page.is_checked('#interest input[value="4"]') and page.is_checked('#difference input[value="writing"]')
          and page.input_value("#comment") == "worth a second listen" and page.is_checked('#hearing input[value="difficult"]')
          and page.is_checked('#fits input[value="yes"]'),
          "rate: the optional answers are filled in again too")
    # After 24 hours the answer locks, on the page and in the backend.
    page.check("[data-test=later]")
    page.wait_for_function("document.querySelector('#say').textContent.includes('locked')", timeout=5000)
    check(page.is_disabled("#save") and page.is_disabled("#typed"), "rate: after 24 hours the answer is locked on the page")
    got = page.evaluate(f"""Backend.saveEvaluation('{spot}', current.c, {{order: {json.dumps(first['order'])}, answers: {{}}, hearing: 'cant', fits: '', best: '',
        punct: false, punct_note: '', typed: '', played: [], seconds: 1, came_from: 'mine'}}).then(() => 'saved', e => e.code)""")
    check(got == "locked", f"rate: after 24 hours the backend refuses a change ({got})")
    page.uncheck("[data-test=later]")
    page.wait_for_timeout(200)
    # The pools.
    ok = page.evaluate("Array.from({length: 20}, () => (next(), !!current && !mine.has(current.id) && !!poolOf[current.id])).every(Boolean)")
    check(ok, "rate: twenty times, the next clip is one not yet answered, from a pool")
    pools = page.evaluate("[data.targeted.length, data.ordinary.length, data.checks.length]")
    check(pools[0] > 0 and pools[1] > 0, f"rate: targeted and ordinary pools are there ({pools})")
    # Someone who can't make the words out saves without judging the versions; then this pretend
    # answer is taken out again, so the checks that follow still count one.
    before = test_state(page)["evaluations"]
    page.evaluate("next()")
    unheard = page.evaluate("current.id")
    page.check('#hearing input[value="cant"]')
    check(page.is_visible("#cant-note"), "rate: \"I can't make them out\" says the versions can be left")
    page.click("#save")
    page.wait_for_function("document.querySelector('#say').textContent.includes('Saved')")
    e = [x for x in test_state(page)["evaluations"].values() if x["spot"] == unheard]
    check(len(e) == 1 and e[0]["hearing"] == "cant" and e[0]["answers"] == {} and e[0]["fits"] == "",
          f"rate: an answer of \"I can't make them out\" is saved without the versions ({e})")
    page.evaluate("""kept => { const db = JSON.parse(localStorage.getItem('site.testBackend')); db.evaluations = kept;
        localStorage.setItem('site.testBackend', JSON.stringify(db)); }""", before)
    # Skip does not come back to a skipped clip, and Enter in the note does not save.
    page.evaluate("next()")
    seen = [page.evaluate("current.id")]
    for _ in range(3):
        page.click("#skip")
        page.wait_for_timeout(100)
        seen.append(page.evaluate("current.id"))
    check(len(set(seen)) == 4, f"rate: Skip moves on each time and does not come back ({seen})")
    saved = len(test_state(page)["evaluations"])
    page.focus("#punct-note")
    page.keyboard.press("Enter")
    page.wait_for_timeout(300)
    check(page.evaluate("current.id") == seen[-1] and len(test_state(page)["evaluations"]) == saved,
          "rate: Enter in the note box does not save the clip or move on")
    check(page.locator("#guide details").count() == 1 and "who is speaking" in page.inner_text("#guide"),
          "rate: the note on what to judge is under the form, with a fold for more")
    # A half-done answer survives a reload.
    v0 = page.eval_on_selector("#versions .version", "v => v.dataset.v")
    page.check(f'#versions input[name="ans-{v0}"][value="wrong"]')
    page.wait_for_timeout(100)
    page.reload()
    page.wait_for_function(f"current && current.id === '{seen[-1]}'")
    page.wait_for_timeout(500)
    check(page.is_checked(f'#versions input[name="ans-{v0}"][value="wrong"]'), "rate: a half-done answer is still there after a reload")
    coraal = page.evaluate("data.spots.find(s => s.c === 'coraal').id")
    page.goto(f"{url}/rate.html#spot={coraal}&from=link")
    page.wait_for_function(f"current && current.id === '{coraal}'")
    check("bleeps" in page.inner_text("#typed-hint"), "rate: on CORAAL, it asks not to fill in bleeped names")
    check(page.evaluate("cameFrom") == "link", "rate: a link opens that clip, marked as from a link")
    links_on(page, PUBLIC, "rate")
    return spot


def check_signed_out_rate(page, url: str) -> None:
    page.click("[data-test=wipe]") if page.is_visible("[data-test=wipe]") else None
    page.goto(f"{url}/rate.html#spot=nope")
    page.wait_for_selector("#spot .notice")
    check("isn't on the rating page" in page.inner_text("#spot"), "rate: an unknown clip says so")


def check_admin(page, url: str, out: Path) -> None:
    page.goto(f"{url}/admin.html")
    page.wait_for_selector("#not-admin", state="visible")
    check("isn't one" in page.inner_text("#not-admin"), "admin: a non-admin is turned away")
    page.check("[data-test=admin]")
    page.wait_for_selector("#admin", state="visible")
    # The dashboard: totals, one row per account, day by day; names, never emails.
    page.click("#dash-go")
    page.wait_for_selector("#dash .dash-tile")
    tiles = page.locator("#dash .dash-tile b").all_inner_texts()
    check(len(tiles) == 4 and all(t.replace(",", "").isdigit() for t in tiles), f"admin: the dashboard's four totals ({tiles})")
    dash = page.inner_text("#dash")
    check("Tester Two" in dash and "@" not in dash, "admin: the dashboard lists accounts by display name, with no email")
    check(page.locator("#dash table").count() == 2, "admin: the dashboard has the accounts table and the day-by-day table")
    # The verified mark.
    page.click("#people-go")
    page.wait_for_selector("#people table")
    check("Tester Two" in page.inner_text("#people"), "admin: the raters' list shows display names")
    check("@" not in page.inner_text("#people"), "admin: and no email address")
    page.check("#people table input[type=checkbox]")
    page.fill("#people table input[type=text]", "checked by phone")
    page.click("#people table button")
    page.wait_for_function("document.querySelector('#people-say').textContent.includes('Saved')")
    v = list(test_state(page).get("verified", {}).values())
    check(len(v) == 1 and v[0]["verified"] is True and v[0]["note"] == "checked by phone", "admin: the verified mark is saved")
    with page.expect_download() as got:
        page.click("#admin button[data-licence='']")
    path = out / "answers-test.csv"
    got.value.save_as(path)
    text = path.read_text(encoding="utf-8")
    rows = list(csv.reader(io.StringIO(text)))
    check(rows[0] == COLUMNS, f"admin: the CSV has the expected columns ({rows[0]})")
    check(len(rows) == 2, f"admin: one row per answer ({len(rows) - 1})")
    check("@" not in text, "admin: no email address anywhere in the CSV")
    row = dict(zip(rows[0], rows[1])) if len(rows) > 1 else {}
    check(row.get("uid", "").startswith("test") and row.get("licence") in ("CC BY 4.0", "CC BY-SA 4.0", "CC BY-NC-SA 4.0"),
          "admin: each row has the uid and the licence of its recording")
    check(row.get("answer_1") in ("right", "harmless", "wrong") and row.get("shown_1", "").startswith("v"),
          "admin: the answers are spread out one column per position shown")
    check(row.get("court_reporter") == "true" and row.get("verified") == "true", "admin: the profile answers and verified mark are joined in")
    import read_ratings
    t = read_ratings.load(path)
    check(len(t) == 1 and t.typed.iloc[0] == "what I heard" and bool(t.court_reporter.iloc[0]),
          "admin: tools/read_ratings.py reads the CSV back")
    check(t.hearing.iloc[0] == "difficult" and t.fits.iloc[0] == "yes" and bool(t.ambiguous.iloc[0]),
          "admin: and how clearly, and could it fit more than one")
    lng = read_ratings.long(t)
    check(len(lng) == len(t.order.iloc[0]) and lng.is_record.sum() == 1, "admin: read_ratings.long gives one row per version, one of them the record's")
    page.uncheck("[data-test=admin]")


def check_dashboard(page, url: str, spot: str) -> None:
    """The reveal waits 24 hours; then the account page shows who wrote what, and
    the tallies once four people have answered."""
    reveals = json.loads((CAPSTONE / "findings" / "spots" / "transcript-sources.json").read_text(encoding="utf-8"))
    page.goto(f"{url}/account.html")
    page.wait_for_selector("#signed-in", state="visible")
    page.check("[data-test=admin]")
    page.wait_for_timeout(200)
    page.evaluate("r => Backend.uploadReveals(r)", {spot: reveals[spot]})
    page.uncheck("[data-test=admin]")
    page.wait_for_timeout(200)
    check(page.evaluate(f"Backend.getReveal('{spot}')") is None, "dashboard: before 24 hours, the reveal can't be read")
    page.reload()
    page.wait_for_function("document.querySelector('#dash-summary').textContent.includes('waiting')")
    check(page.locator("#dash .reveal").count() == 0, "dashboard: before 24 hours, it says the answer is waiting")
    # Three more raters on the same spot, then the admin publishes the tallies.
    page.evaluate("""spot => {
        const db = JSON.parse(localStorage.getItem('site.testBackend'));
        const mine = Object.values(db.evaluations)[0];
        ['testother1', 'testother2', 'testother3'].forEach(uid => {
          db.evaluations[uid + '__' + spot] = { ...mine, uid, answers: Object.fromEntries(mine.order.map(v => [v, 'wrong'])), best: '' };
        });
        localStorage.setItem('site.testBackend', JSON.stringify(db));
      }""", spot)
    page.check("[data-test=admin]")
    page.wait_for_timeout(200)
    got = page.evaluate("Backend.publishTallies()")
    check(got == {"spots": 1, "tallies": 1}, f"admin: publishing tallies counts the spot's four raters ({got})")
    check(test_state(page)["coverage"].get(spot) == 4, "admin: and writes how many raters the spot has")
    page.uncheck("[data-test=admin]")
    page.check("[data-test=later]")
    page.reload()
    page.wait_for_selector("#dash .reveal table", timeout=10000)
    text = page.inner_text("#dash .reveal")
    check("the official record" in text and "Who wrote it" in text, "dashboard: after 24 hours, it shows who wrote each version")
    check("How clearly you could hear" in text and "fit more than one version" in text,
          "dashboard: and the rater's own two answers about the clip")
    check("Claude Sonnet said" in text, "dashboard: and what the AI judge said")
    check("wrong, and the meaning changes 3" in text, "dashboard: and what the three other raters said, as counts")
    page.uncheck("[data-test=later]")
    page.wait_for_timeout(200)


def check_delete(page, url: str) -> None:
    page.goto(f"{url}/account.html")
    page.wait_for_selector("#delete-form", state="visible")
    uid = test_state(page)["session"]
    page.fill("#del-password", PASSWORD)
    page.check("#del-sure")
    page.click("#delete-form button[type=submit]")
    page.wait_for_selector("#signup-form", state="visible")
    s = test_state(page)
    check(not any(e["uid"] == uid for e in s["evaluations"].values()) and not s["users"] and not s["profiles"],
          "account: deleting removes the account, profile and every answer")


def check_pages(page, url: str) -> None:
    page.goto(f"{url}/scotus.html")
    page.wait_for_selector(".failure-card")
    rate = page.locator(".failure-card a.rate-link")
    check(rate.count() > 0, f"scotus: cards have a Rate this link ({rate.count()} shown)")
    href = rate.first.get_attribute("href")
    check(bool(re.fullmatch(r"rate\.html#spot=s[0-9a-f]{9}&from=link", href or "")), f"scotus: the link names a spot ({href})")
    check("Credits and licences" in page.inner_text("footer"), "scotus: the footer has the licence line")
    links_on(page, PUBLIC, "scotus")
    page.click(".failure-card a.rate-link >> nth=0")
    page.wait_for_selector("#spot .failure-card")
    check(page.evaluate("cameFrom") == "link" and page.evaluate("current.id") in href, "rate: a card's link opens that spot, marked as from a link")
    for name in ("index.html", "basics.html", "explore.html", "how.html", *FINDING_FILES, "edacc.html", "coraal.html", "earnings22.html", "compare.html", "smoothing.html", "findings.html", "models.html", "ai.html", "about.html",
                 "privacy.html", "terms.html", "licences.html", "404.html"):
        page.goto(f"{url}/{name}")
        page.wait_for_load_state("networkidle")
        check(page.locator("footer .licence-line").count() == 1, f"{name}: the licence line is in the footer")
        links_on(page, PUBLIC, name)
    page.goto(f"{url}/earnings22.html")
    check(page.locator(".failure-card a.rate-link").count() == 0, "earnings22: no Rate links (no audio)")
    page.goto(f"{url}/data.html")
    page.wait_for_selector("#viewer-errors table", timeout=60000)
    page.wait_for_timeout(500)
    n = page.locator("#viewer-errors a.rate-link").count()
    linked = page.evaluate("Object.keys(RATE_SPOT).length")
    hrefs = page.eval_on_selector_all("#viewer-errors a.rate-link", "as => as.map(a => a.getAttribute('href'))")
    check(linked > 0 and all(re.fullmatch(r"rate\.html#spot=s[0-9a-f]{9}&from=link", h) for h in hrefs),
          f"data: rows whose case is in a spot get a Rate this link ({linked} cases; {n} on this page of rows)")
    links_on(page, PUBLIC, "data")
    for c in ("scotus", "edacc", "coraal", "earnings22"):
        page.goto(f"{url}/recordings/{c}/")
        page.wait_for_selector("#view a, #view button", timeout=20000)
        check(page.locator("#nav a[href$='rate.html']").count() >= 1, f"recordings/{c}: the bar links to the rating page")
        links_on(page, PUBLIC, f"recordings/{c}")
    # A card's moment in the whole recording.
    page.goto(f"{url}/scotus.html")
    page.wait_for_selector(".failure-card")
    whole = page.locator(".failure-card a", has_text="See this in context of the full audio").first
    if whole.count():
        href = whole.get_attribute("href")
        page.goto(urljoin(f"{url}/scotus.html", href))
        page.wait_for_selector(".word.m-here", timeout=20000)
        check("recordings/scotus/#r-scotus-" in page.url, f"scotus: a card opens its moment in the whole recording, the error ringed ({href})")


# ---------------------------------------------------------------------------
# The worker in front of the audio, every page's basics, and Firebase mode
# ---------------------------------------------------------------------------

def start_worker(page, url: str) -> bool:
    """Put public/_worker.js in front of the audio, as Pages does, and say whether it took."""
    page.goto(f"{url}/")
    page.evaluate("""async () => {
        await navigator.serviceWorker.register('/__check_sw.js', { type: 'module', scope: '/' });
        await navigator.serviceWorker.ready; }""")
    page.reload()
    page.wait_for_function("!!navigator.serviceWorker.controller", timeout=10000)
    on = page.evaluate("!!navigator.serviceWorker.controller")
    check(on, "the audio worker (public/_worker.js) runs in front of the audio, as on Pages")
    return on


RANGES = """async clip => {
  const get = async range => {
    const r = await fetch(clip, { headers: range ? { Range: range } : {}, cache: 'no-store' });
    return { status: r.status, bytes: Array.from(new Uint8Array(await r.arrayBuffer())), range: r.headers.get('Content-Range'),
             accept: r.headers.get('Accept-Ranges'), type: r.headers.get('Content-Type'), keep: r.headers.get('Cache-Control') };
  };
  const whole = await get(null);
  const n = whole.bytes.length;
  const out = { n, whole: { ...whole, bytes: null }, parts: {} };
  for (const r of ['bytes=100-199', `bytes=${n - 50}-`, 'bytes=-30', `bytes=${n}-`, 'bytes=0-1,5-6', `bytes=7-${n + 99}`]) {
    const g = await get(r);
    out.parts[r] = { ...g, bytes: null, len: g.bytes.length, same: g.bytes.join() === (g.status === 206 ? whole.bytes.slice(
      Number(/bytes (\\d+)-/.exec(g.range || 'bytes 0-')[1]), Number(/-(\\d+)\\//.exec(g.range || '-0/')[1]) + 1) : g.status === 200 ? whole.bytes : []).join() };
  }
  const plainRange = await fetch('/js/site.js', { headers: { Range: 'bytes=0-9' }, cache: 'no-store' });
  out.static = plainRange.status;
  return out;
}"""


def check_worker(page, url: str, clip: str) -> None:
    """Ask the worker for parts of a clip, as a browser jumping inside it does."""
    page.goto(f"{url}/")
    got = page.evaluate(RANGES, "/" + clip)
    n, p = got["n"], got["parts"]
    check(got["static"] == 200, "the local server answers a range on a plain file with the whole file, as Pages does")
    check(got["whole"]["status"] == 200 and got["whole"]["accept"] == "bytes" and (got["whole"]["type"] or "").startswith("audio/"),
          f"worker: the whole clip, with Accept-Ranges and an audio type ({got['whole']['type']})")
    check("max-age=86400" in (got["whole"]["keep"] or ""), "worker: audio is kept a day")
    a = p["bytes=100-199"]
    check(a["status"] == 206 and a["len"] == 100 and a["same"] and a["range"] == f"bytes 100-199/{n}", f"worker: bytes=100-199 gives those 100 bytes (206, {a['range']})")
    b = p[f"bytes={n - 50}-"]
    check(b["status"] == 206 and b["len"] == 50 and b["same"], "worker: bytes=N- gives the rest of the file")
    c = p["bytes=-30"]
    check(c["status"] == 206 and c["len"] == 30 and c["same"], "worker: bytes=-30 gives the last 30 bytes")
    d = p[f"bytes={n}-"]
    check(d["status"] == 416 and d["range"] == f"bytes */{n}", "worker: a range past the end gets 416")
    e = p["bytes=0-1,5-6"]
    check(e["status"] == 200 and e["len"] == n, "worker: several ranges at once get the whole file")
    f = p[f"bytes=7-{n + 99}"]
    check(f["status"] == 206 and f["len"] == n - 7 and f["same"], "worker: a range running past the end is cut at the end")


def check_seeking(page, url: str, spots: dict) -> None:
    """Through the worker, a clip starts where its view starts, not at 0: a spot far
    into a whole recording, and a card."""
    far = next((s for s in spots["spots"] if s["views"][0]["from"] > 120), None)
    if far is None:
        check(False, "rate: no spot far into a whole recording, to check jumping")
    else:
        page.goto(f"{url}/rate.html#spot={far['id']}")
        page.wait_for_selector("#spot .failure-card")
        v = far["views"][0]
        check_page.play_and_watch(page, page.locator(f'#spot [data-play="{v["key"]}"]').first,
                                  f"rate, {v['from']:.0f} s into {far['clip'].rsplit('/', 1)[-1]}, through the worker", (v["from"], v["to"]))
        page.evaluate("Listen.stop()")
    page.goto(f"{url}/scotus.html")
    page.wait_for_selector(".failure-card")
    views = page.evaluate("D.failures.flatMap(k => k.cards.slice(0, 4))")
    n = next((i for i, c in enumerate(views) if c.get("clip") and max(v["from"] for v in c["views"]) > 2), None)
    check(n is not None, "scotus: a card whose clip starts after 2 s, to check jumping")
    if n is not None:
        card = page.locator("#kinds .failure-card").nth(n)
        card.scroll_into_view_if_needed()
        v = max(views[n]["views"], key=lambda v: v["from"])
        check_page.play_and_watch(page, card.locator(f'[data-play="{v["key"]}"]'), f"scotus card {n + 1}, {v['key']}, through the worker", (v["from"], v["to"]))
        page.evaluate("Listen.stop()")


ALL_PAGES = ["index.html", "basics.html", "explore.html", "how.html", *FINDING_FILES, "scotus.html", "edacc.html", "coraal.html", "earnings22.html", "compare.html", "smoothing.html", "normalizer.html", "severity.html", "audio.html", "charts.html", "findings.html", "models.html", "data.html",
             "ai.html", "about.html", "rate.html", "account.html", "admin.html", "privacy.html", "terms.html", "licences.html",
             "recordings/scotus/", "recordings/edacc/", "recordings/coraal/", "recordings/earnings22/"]

BASICS = """() => {
  const text = n => (n.getAttribute('aria-label') || n.getAttribute('title') || n.textContent || '').trim()
    || [...n.querySelectorAll('img[alt], [aria-label]')].map(i => i.getAttribute('alt') || i.getAttribute('aria-label')).join('').trim();
  const shown = n => !!(n.offsetWidth || n.offsetHeight || n.getClientRects().length);
  const labelled = n => (n.labels && n.labels.length) || n.getAttribute('aria-label') || n.getAttribute('aria-labelledby') || n.getAttribute('title');
  const fields = [...document.querySelectorAll('input:not([type=hidden]), select, textarea')];
  return {
    lang: document.documentElement.lang, title: document.title,
    description: (document.querySelector('meta[name=description]') || {}).content || '',
    h1: document.querySelectorAll('h1').length,
    unlabelled: fields.filter(n => !labelled(n)).map(n => n.id || n.outerHTML.slice(0, 60)),
    noAlt: [...document.querySelectorAll('img')].filter(n => !n.hasAttribute('alt')).map(n => n.src.slice(-40)),
    buttons: [...document.querySelectorAll('button')].filter(n => shown(n) && !text(n)).map(n => n.outerHTML.slice(0, 80)),
    links: [...document.querySelectorAll('a[href]')].filter(n => shown(n) && !text(n)).map(n => n.outerHTML.slice(0, 80)),
    footer: [...document.querySelectorAll('footer a')].map(a => a.getAttribute('href').replace(/^(\\.\\.\\/)+/, '')),
  };
}"""

# Text and its background, for every element with its own words on screen (WCAG AA:
# 4.5 to 1, or 3 to 1 for large text). Backgrounds are found by walking up to the
# first element with a solid colour; text over pictures isn't checked.
CONTRAST = """() => {
  const rgb = s => { const m = s.match(/[\\d.]+/g); return m ? m.map(Number) : null; };
  const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
                     return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const bg = n => { for (; n; n = n.parentElement) { const c = rgb(getComputedStyle(n).backgroundColor); if (c && (c.length < 4 || c[3] > 0.9)) return c; } return [255, 255, 255]; };
  const low = [];
  for (const n of document.querySelectorAll('body *')) {
    if (![...n.childNodes].some(t => t.nodeType === 3 && t.textContent.trim())) continue;
    const s = getComputedStyle(n);
    if (s.visibility === 'hidden' || !(n.offsetWidth || n.offsetHeight) || Number(s.opacity) === 0) continue;
    if (n.closest('svg, #test-banner, [aria-hidden=true]') || n.disabled || n.closest(':disabled')) continue;
    const fg = rgb(s.color), b = bg(n);
    if (!fg) continue;
    const a = fg.length > 3 ? fg[3] : 1;
    const mix = [0, 1, 2].map(i => fg[i] * a + b[i] * (1 - a));
    const [l1, l2] = [lum(mix), lum(b)].sort((x, y) => y - x);
    const ratio = (l1 + 0.05) / (l2 + 0.05);
    const size = parseFloat(s.fontSize), bold = Number(s.fontWeight) >= 700;
    const need = size >= 24 || (bold && size >= 18.66) ? 3 : 4.5;
    if (ratio < need - 0.05) low.push(`${n.tagName.toLowerCase()}${n.className && typeof n.className === 'string' ? '.' + n.className.split(' ')[0] : ''} ${ratio.toFixed(2)}: ${n.textContent.trim().slice(0, 30)}`);
  }
  return [...new Set(low)];
}"""


def check_basics(page, url: str) -> None:
    """Titles, descriptions, headings, labels, alt text, names, the footer's links and contrast, page by page."""
    titles = {}
    for name in ALL_PAGES:
        page.goto(f"{url}/{name}")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(300)
        b = page.evaluate(BASICS)
        titles[name] = b["title"]
        check(b["lang"] == "en" and b["title"] and len(b["description"]) > 20, f"{name}: has a language, a title and a description")
        check(b["h1"] == 1, f"{name}: one main heading ({b['h1']})")
        check(not b["unlabelled"], f"{name}: every form field has a label" + (f": {b['unlabelled'][:4]}" if b["unlabelled"] else ""))
        check(not b["noAlt"], f"{name}: every image has alt text" + (f": {b['noAlt'][:3]}" if b["noAlt"] else ""))
        check(not b["buttons"] and not b["links"], f"{name}: every button and link has a name"
              + (f": {(b['buttons'] + b['links'])[:3]}" if b["buttons"] or b["links"] else ""))
        need = {"licences.html", "privacy.html", "terms.html", "privacy.html#contact-us"}
        check(need <= set(b["footer"]), f"{name}: the footer links the credits, privacy, contributor terms and contact"
              + (f" (missing {sorted(need - set(b['footer']))})" if not need <= set(b["footer"]) else ""))
        for scheme in ("light", "dark"):
            page.emulate_media(color_scheme=scheme)
            page.wait_for_timeout(100)
            low = page.evaluate(CONTRAST)
            check(not low, f"{name}: text contrast, {scheme} ({len(low)} too faint)" + (f": {low[:4]}" if low else ""))
        page.emulate_media(color_scheme="light")
    same = {t for t in titles.values() if list(titles.values()).count(t) > 1}
    check(not same, "every page has a title of its own" + (f": {sorted(same)}" if same else ""))
    page.goto(f"{url}/account.html")
    page.wait_for_selector("#signup-form", state="attached")
    check(page.locator("#signup-form a[href='privacy.html']").count() == 1, "account: the sign-up form links the privacy notice")
    # Keyboard: Tab reaches the rating page's play button and Save.
    page.goto(f"{url}/rate.html")
    page.wait_for_selector("#spot .failure-card")
    reached = set()
    for _ in range(80):
        page.keyboard.press("Tab")
        reached.add(page.evaluate("(document.activeElement.id || '') + '|' + (document.activeElement.dataset.play || '')"))
    check(any(r.endswith("|short") for r in reached) and "save|" in reached, "rate: the keyboard alone reaches a play button and Save")
    # The 404 page, at any depth.
    for missing in ("no-such-page", "recordings/scotus/deep/no-such-page"):
        r = page.goto(f"{url}/{missing}")
        page.wait_for_load_state("networkidle")
        ok = r.status == 404 and "That page isn't here" in page.inner_text("h1") and page.locator("footer .licence-line").count() == 1
        check(ok, f"/{missing}: the 404 page, with status 404, its bar and footer ({r.status})")
        links_on(page, PUBLIC, f"404 at /{missing}")


IPHONE = ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) "
          "Version/18.0 Mobile/15E148 Safari/604.1")


def stand_in_config() -> tuple[str, str]:
    """A Firebase config that points nowhere real, and its authDomain. A real
    authDomain from hosting/firebase-config.js is kept (calls to it are answered
    locally), so the policy is tested against the address it will meet."""
    real = re.search(r'authDomain:\s*"([^"]+)"', (CAPSTONE / "hosting" / "firebase-config.js").read_text(encoding="utf-8"))
    domain = real.group(1) if real else "csp-check.firebaseapp.com"
    cfg = {"apiKey": "check-public-stand-in", "authDomain": domain, "projectId": "csp-check",
           "storageBucket": "", "messagingSenderId": "0", "appId": "1:0:web:0"}
    return f"window.SITE_CONFIG = {{ firebase: {json.dumps(cfg)}, contactEmail: '' }};", domain


def check_firebase_mode(browser, url: str, phone: bool) -> None:
    """The pages in Firebase mode, against a stand-in: the policy lets the SDK reach
    Google's sign-in and database, and on a phone the sign-in frame too."""
    label = "firebase mode" + (" (iPhone)" if phone else "")
    opts = {"service_workers": "block"}
    if phone:
        opts |= {"user_agent": IPHONE, "viewport": {"width": 390, "height": 844}, "is_mobile": True, "has_touch": True}
    ctx = browser.new_context(**opts)
    config, domain = stand_in_config()
    seen, refused = [], []
    cors = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*", "Access-Control-Allow-Methods": "GET, POST, OPTIONS"}

    def google(route):
        u = route.request.url
        seen.append(u)
        if "accounts:signInWithPassword" in u:
            body = {"error": {"code": 400, "message": "INVALID_LOGIN_CREDENTIALS",
                              "errors": [{"message": "INVALID_LOGIN_CREDENTIALS", "domain": "global", "reason": "invalid"}]}}
            return route.fulfill(status=400, headers=cors, content_type="application/json", body=json.dumps(body))
        if "getProjectConfig" in u or "/projects" in u:
            return route.fulfill(status=200, headers=cors, content_type="application/json",
                                 body=json.dumps({"projectId": "csp-check", "authorizedDomains": ["localhost", "127.0.0.1"]}))
        return route.fulfill(status=403, headers=cors, content_type="application/json",
                             body=json.dumps({"error": {"code": 403, "message": "stand-in", "status": "PERMISSION_DENIED"}}))

    ctx.route(re.compile(r"^http://127\.0\.0\.1:\d+/(.*/)?config\.js$"), lambda r: r.fulfill(content_type="text/javascript", body=config))
    ctx.route(re.compile(r"^https://[a-z]+\.googleapis\.com/"), google)
    ctx.route(f"https://{domain}/**", lambda r: (seen.append(r.request.url),
                                                r.fulfill(content_type="text/html", body="<!doctype html><title>stand-in</title>")))
    page = ctx.new_page()
    # Google's sign-in script now and then sends a usage ping to apis.google.com/js/gen_204.
    # The policy refusing it is wanted (sign-in works without it), so it is not a failure
    # (18 Nov 2026: it failed one run in three, and the runs between passed).
    page.on("console", lambda m: refused.append(f"{page.url}: {m.text[:160]}")
            if "Content Security Policy" in m.text and "apis.google.com/js/gen_204" not in m.text else None)
    page.goto(f"{url}/account.html")
    page.wait_for_selector("#signin-form", state="visible", timeout=30000)
    check(page.evaluate("Backend.mode") == "firebase", f"{label}: the pages talk to (stand-in) Firebase")
    page.fill("#in-email", "nobody@example.com")
    page.fill("#in-password", "not-a-real-password")
    page.click("#signin-form button[type=submit]")
    try:
        page.wait_for_function("document.querySelector('#in-say').textContent.includes(\"don't match\")", timeout=20000)
        said = True
    except Exception:
        said = False
    check(said, f"{label}: a sign-in reaches Google's sign-in address and its answer is shown ({page.inner_text('#in-say')[:80]})")
    check(any("identitytoolkit.googleapis.com" in u for u in seen), f"{label}: the policy lets sign-in out")
    for name in ("rate.html", "scotus.html", "data.html", "recordings/coraal/"):
        page.goto(f"{url}/{name}")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1500)
    page.goto(f"{url}/rate.html")
    page.wait_for_timeout(4000)
    check(any("firestore.googleapis.com" in u for u in seen), f"{label}: the policy lets the database calls out")
    if phone:
        check(any(u.startswith(f"https://{domain}/__/auth/iframe") for u in seen),
              f"{label}: sign-in's hidden frame from {domain} may open")
    check(not refused, f"{label}: nothing refused by the Content-Security-Policy" + (f": {refused[:3]}" if refused else ""))
    ctx.close()


# ---------------------------------------------------------------------------
# After uploading: the real site, from outside
# ---------------------------------------------------------------------------

def removed_files(root: Path) -> list[tuple[str, str]]:
    """The (old address, where it goes) pairs in _redirects, apart from the icon's."""
    r = root / "_redirects"
    lines = [l.split() for l in r.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")] if r.exists() else []
    return [(l[0], l[1]) for l in lines if l[0] != "/favicon.ico"]


SECONDS_RELEASE = CAPSTONE / "tools" / "seconds_release.json"


def check_seconds_release() -> None:
    """The per-second table is a release on GitHub, not a file of this site (12 Dec 2026). The
    data page's four addresses for it each answer 200 from outside, after GitHub's redirect
    to its file store, and the two big files have the sizes the page states. Asked with HEAD,
    so nothing is downloaded.

    GitHub is not ours: a rate limit (403 with none left, 429), a server error (5xx) or a
    failed connection says nothing about the page, so it is printed as a warning and does
    not fail the deploy. Any other answer, 404 above all, is a failure: the link is broken."""
    import urllib.error
    import urllib.request
    release = json.loads(SECONDS_RELEASE.read_text(encoding="utf-8"))
    for what, url, size in (("the release page", release["release"], None),
                            ("the Parquet file", release["parquet"]["url"], release["parquet"]["bytes"]),
                            ("the gzipped CSV", release["csv_gz"]["url"], release["csv_gz"]["bytes"]),
                            ("the column guide", release["column_guide"]["url"], None)):
        label = f"live: the per-second table, {what}, answers 200 at {url}"
        request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "check_public.py"})
        try:
            with urllib.request.urlopen(request, timeout=60) as r:   # follows the redirect to the file store
                status, length = r.status, r.headers.get("Content-Length")
        except urllib.error.HTTPError as e:
            limited = e.code == 429 or e.code >= 500 or (e.code == 403 and e.headers.get("x-ratelimit-remaining") == "0")
            if limited:
                print(f"warn  {label}: GitHub would not say for now ({e.code}); not counted as a failure, check again later", flush=True)
            else:
                check(False, f"{label} ({e.code})")
            continue
        except OSError as e:   # no connection, a timeout: URLError is one
            print(f"warn  {label}: GitHub could not be reached ({str(e)[:120]}); not counted as a failure, check again later", flush=True)
            continue
        check(status == 200, f"{label} ({status})")
        if size is not None:
            check(length == str(size), f"live: the per-second table, {what}, is {size:,} bytes, as the data page says (GitHub: {length})")


def check_live(base: str) -> int:
    """The deployed site's headers, 404, ranges and types, with Python alone."""
    import http.client
    base = base.rstrip("/")
    site = urlparse(base)

    def get(path: str, headers: dict | None = None) -> tuple[int, dict, bytes]:
        conn = (http.client.HTTPSConnection if site.scheme == "https" else http.client.HTTPConnection)(site.netloc, timeout=60)
        conn.request("GET", path, headers={"User-Agent": "check_public.py", **(headers or {})})
        r = conn.getresponse()
        body = r.read()
        conn.close()
        return r.status, {k.lower(): v for k, v in r.getheaders()}, body

    want = headers_for(read_headers(PUBLIC / "_headers"), "/")
    status, h, body = get("/")
    check(status == 200 and b"Writing Down Speech Is Harder Than It Sounds" in body, f"live /: the home page ({status})")
    for name in ("content-security-policy", "strict-transport-security", "x-content-type-options", "referrer-policy",
                 "permissions-policy", "x-frame-options"):
        check(h.get(name) == want.get(name), f"live /: {name} as in _headers" + ("" if h.get(name) == want.get(name) else f" (got {h.get(name)!r:.120})"))
    status, h, _ = get("/scotus.html")
    check(status in (301, 308) and h.get("location", "").endswith("/scotus"), f"live: /scotus.html redirects to /scotus ({status})")
    status, h, body = get("/scotus")
    check(status == 200 and "content-security-policy" in h, f"live /scotus: served, with the policy ({status})")
    status, _, body = get("/no-such-page-check-public")
    check(status == 404 and b"That page isn" in body, f"live: a missing page gets the 404 page with status 404 ({status})")
    for hidden in ("/_headers", "/_routes.json", "/_worker.js"):
        status, _, body = get(hidden)
        check(status == 404 or b"That page isn" in body, f"live: {hidden} is not served ({status})")
    status, h, _ = get("/favicon.ico")
    check(status in (301, 302, 308) and h.get("location", "").endswith("/favicon.svg"), f"live: /favicon.ico goes to the icon ({status})")
    for src, dest in removed_files(PUBLIC):
        status, h, body = get(src)
        check(status in (301, 302) and h.get("location", "").endswith(dest) and len(body) < 2000,
              f"live: {src}, taken off the site, redirects to {dest} and sends no file ({status}, {len(body)} bytes)")
    rows = json.loads((PUBLIC / "data" / "row-clips.json").read_text(encoding="utf-8"))
    mp3 = next(f for f in rows["files"] if f.startswith("clips/") and f.endswith(AUDIO))
    whole = json.loads((PUBLIC / "rate" / "spots.json").read_text(encoding="utf-8"))["spots"][0]["clip"]
    for path in (mp3, whole):
        size = (PUBLIC / path).stat().st_size
        status, h, body = get("/" + path, {"Range": f"bytes={size // 2}-{size // 2 + 99}"})
        check(status == 206 and len(body) == 100 and body == (PUBLIC / path).read_bytes()[size // 2:size // 2 + 100]
              and h.get("content-range") == f"bytes {size // 2}-{size // 2 + 99}/{size}",
              f"live /{path}: a range in the middle gives those 100 bytes ({status}, {h.get('content-range')})")
        check(h.get("content-type", "").startswith("audio/") and h.get("accept-ranges") == "bytes",
              f"live /{path}: an audio type and Accept-Ranges ({h.get('content-type')})")
    for path, kind in (("/data/tables-rates.json", "application/json"), ("/data/errors.csv", "text/csv"),
                       ("/recordings/scotus/rec/001.txt", "text/plain"), ("/js/site.js", "javascript"),
                       ("/css/site.css", "text/css"), ("/favicon.svg", "image/svg+xml"), ("/robots.txt", "text/plain")):
        status, h, _ = get(path)
        check(status == 200 and kind in h.get("content-type", ""), f"live {path}: {h.get('content-type')}")
    status, _, body = get("/config.js")
    check(status == 200 and re.search(rb'apiKey:\s*"[^"]+"', body), "live /config.js: the Firebase config is filled in")
    # The data page as served names the per-second table's four addresses, and GitHub answers at each.
    status, _, body = get("/data")
    served = body.decode("utf-8", "replace")
    for src in re.findall(r'<script src="(js/inline/[0-9a-f]+\.js)"', served):
        served += get("/" + src)[2].decode("utf-8", "replace")
    release = json.loads(SECONDS_RELEASE.read_text(encoding="utf-8"))
    missing = [u for u in (release["release"], release["parquet"]["url"], release["csv_gz"]["url"], release["column_guide"]["url"])
               if u not in served]
    check(status == 200 and not missing, f"live /data: the page names the per-second table's release and its three files ({status})"
          + (f": not there: {missing}" if missing else ""))
    check_seconds_release()
    print(f"\n{len(check_page.failures)} failed")
    return 1 if check_page.failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--show", action="store_true", help="open a visible window")
    parser.add_argument("--serve", type=int, metavar="PORT", help="just serve public/ on this port (with byte ranges, so clips can seek) until Ctrl+C")
    parser.add_argument("--live", metavar="URL", help="check the uploaded site from outside (headers, 404, ranges, types)")
    args = parser.parse_args()
    if args.live:
        return check_live(args.live)
    if args.serve:
        serve_like_pages(PUBLIC, args.serve, ranges=True)
        print(f"http://localhost:{args.serve}/  (served as Cloudflare Pages serves it, but with ranges; Ctrl+C to stop)")
        threading.Event().wait()
    check_files(PUBLIC)
    check_hosting(PUBLIC)
    server, port = serve_like_pages(PUBLIC)
    url = f"http://127.0.0.1:{port}"
    out = CAPSTONE / "site" / "checks"
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=not args.show,
                                    args=["--autoplay-policy=no-user-gesture-required"])
        context = browser.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
        page = context.new_page()
        errors, refused = [], []
        page.on("pageerror", lambda e: errors.append(f"{page.url}: {e}"))
        # Google's sign-in script now and then sends a usage ping to apis.google.com/js/gen_204.
        # The policy refusing it is wanted (sign-in works without it), so it is not a failure
        # (18 Nov 2026: it failed one run in three, and the runs between passed).
        page.on("console", lambda m: refused.append(f"{page.url}: {m.text[:160]}")
                if "Content Security Policy" in m.text and "apis.google.com/js/gen_204" not in m.text else None)
        spots = json.loads((PUBLIC / "rate" / "spots.json").read_text(encoding="utf-8"))
        clip = next(f for f in json.loads((PUBLIC / "data" / "row-clips.json").read_text(encoding="utf-8"))["files"]
                    if f.startswith("clips/"))
        rated = {}
        page.goto(f"{url}/account.html")
        # Test mode even though the real Firebase config is filled in: the backend switches
        # to it on localhost when asked (?test), and remembers that for the tab.
        page.evaluate("localStorage.clear(); sessionStorage.clear(); sessionStorage.setItem('site.test', '1')")
        for name, step in [("worker", lambda: start_worker(page, url) and check_worker(page, url, clip)),
                           ("seeking", lambda: check_seeking(page, url, spots)),
                           ("account", lambda: check_account(page, url)),
                           ("rate", lambda: rated.update(spot=check_rate(page, url))),
                           ("admin", lambda: check_admin(page, url, out)),
                           ("dashboard", lambda: check_dashboard(page, url, rated["spot"])),
                           ("delete", lambda: check_delete(page, url)),
                           ("signed-out rate", lambda: check_signed_out_rate(page, url)),
                           ("pages", lambda: check_pages(page, url)),
                           ("basics", lambda: check_basics(page, url))]:
            try:
                step()
            except Exception as e:   # one stuck step shouldn't hide the rest
                check(False, f"{name}: stopped with {type(e).__name__}: {str(e).splitlines()[0][:200]}")
        page.set_viewport_size({"width": 390, "height": 844})
        page.goto(f"{url}/rate.html")
        page.wait_for_selector("#spot .failure-card")
        check_page.no_sideways_scroll(page, "rate (phone)")
        page.screenshot(path=str(out / "public-rate-phone.png"), full_page=False)
        page.goto(f"{url}/account.html")
        check_page.no_sideways_scroll(page, "account (phone)")
        # The per-second table's tab on a phone: its links are there and nothing runs off the side.
        page.set_viewport_size({"width": 390, "height": 844})
        page.goto(f"{url}/data.html")
        page.locator("#tab-seconds").click()
        check(page.locator("#panel-seconds").is_visible() and page.locator("#seconds-files a").count() == 3
              and page.locator("#seconds-release").get_attribute("href").startswith("https://github.com/"),
              "data (phone): the per-second table's tab shows its three downloads and the release link")
        page.screenshot(path=str(out / "public-data-seconds-phone.png"), full_page=False)
        check_page.no_sideways_scroll(page, "data, the per-second table (phone)")
        check(not errors, "no script errors" + (f": {errors[:3]}" if errors else ""))
        check(not refused, "test mode: nothing on any page refused by the Content-Security-Policy" + (f": {refused[:3]}" if refused else ""))
        context.close()
        for phone in (False, True):
            try:
                check_firebase_mode(browser, url, phone)
            except Exception as e:
                check(False, f"firebase mode{' (iPhone)' if phone else ''}: stopped with {type(e).__name__}: {str(e).splitlines()[0][:200]}")
        browser.close()
    server.shutdown()
    # Claims (14 Nov 2026): a warning, not a failure, so a typo fix never blocks a
    # deploy. New sentences go through a claims fact-check (findings/audit/claims-*.csv).
    import site_text
    notes = site_text.warnings(site_text.rows(PUBLIC))
    for n in notes[:60]:
        print("warn  " + n)
    print(f"warn  {len(notes)} sentences to fact-check (tools/site_text.py)" if notes else "ok    every sentence has been fact-checked")
    # The numbers (23 Nov 2026): made from the current transcripts, scoring and judgements, or the
    # site would publish stale ones. tools/rebuild.py keeps the record; without the corpus drive
    # (the other laptop) it cannot tell, and says so.
    import rebuild
    problems = rebuild.status()
    if problems and problems[0].startswith("cannot tell"):
        print("warn  " + problems[0])
    else:
        check(not problems, "the numbers are from the current transcripts, scoring and judgements"
              + (": " + "; ".join(problems) if problems else ""))
    print(f"\n{len(check_page.failures)} failed")
    return 1 if check_page.failures else 0


if __name__ == "__main__":
    sys.exit(main())
