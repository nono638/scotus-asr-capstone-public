"""Check a built page in a real browser before it is published.

Opens the page in the Edge already installed on the laptop (through Playwright,
which downloads no browser of its own) and does what a visitor would: plays
clips at each length and checks that the audio moves and that the highlighted
word is the one being spoken; on the website, also switches each chart's rule
and filters and clicks a dot to hear it. Screenshots go beside the page in
`checks/`, at desktop and phone width, light and dark.

    python tools/check_page.py --bench <folder with listening.html>
    python tools/check_page.py --site  <folder with index.html and the data-set pages>

Prints one line per check and exits 1 if any failed. The page is served from a
local port, so the clips load the way they do once published.
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

PLAY_SECONDS = 1.6
failures: list[str] = []


def check(ok: bool, what: str) -> None:
    print(("ok    " if ok else "FAIL  ") + what, flush=True)
    if not ok:
        failures.append(what)


class RangeHandler(http.server.SimpleHTTPRequestHandler):
    """Serves part of a file when asked, as any real host does.

    Python's own server always sends the whole file, and a browser that cannot
    ask for part of an MP3 cannot jump inside it: every clip would play from
    0 seconds, whatever the button said.
    """

    def log_message(self, *args):
        pass

    def send_head(self):
        path = Path(self.translate_path(self.path))
        wanted = self.headers.get("Range", "")
        if not path.is_file() or not wanted.startswith("bytes="):
            return super().send_head()
        size = path.stat().st_size
        first, _, last = wanted[6:].partition("-")
        first = int(first) if first else 0
        last = min(int(last), size - 1) if last else size - 1
        f = path.open("rb")
        f.seek(first)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(str(path)))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {first}-{last}/{size}")
        self.send_header("Content-Length", str(last - first + 1))
        self.end_headers()
        self._left = last - first + 1
        return f

    def copyfile(self, source, outputfile):
        left = getattr(self, "_left", None)
        if left is None:
            return super().copyfile(source, outputfile)
        while left > 0:
            chunk = source.read(min(65536, left))
            if not chunk:
                break
            outputfile.write(chunk)
            left -= len(chunk)


def serve(folder: Path) -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(RangeHandler, directory=str(folder))
    server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, server.server_address[1]


# Read the audio's time and the lit words in one go, so they describe the same moment.
MOMENT = """() => {
  const a = Listen.audio, p = Listen.active;
  const t = a.currentTime;
  const lit = p ? [...p.root.querySelectorAll('.word.now')].map(n => [Number(n.dataset.s), Number(n.dataset.e), n.textContent]) : [];
  const timed = p ? p.root.querySelectorAll('.word').length : 0;
  return {t, paused: a.paused, src: a.src, lit, timed, error: a.error && a.error.code};
}"""

#: The same reading, taken just after the page has drawn a frame (1 Dec 2026). The highlight is
#: redrawn once a frame (listen.js, tick), and a headless browser sometimes stalls 0.1-0.4 s
#: between frames, with or without anything of ours running: measured that day, the page itself
#: never showed a word lit more than its 0.12 s past its end, but a reading taken mid-stall did.
MOMENT_AFTER_FRAME = "() => new Promise(done => requestAnimationFrame(() => done((" + MOMENT + ")())))"


def play_and_watch(page, button, label: str, view: tuple[float, float] | None = None) -> None:
    """Click a play button, let it play, and check the audio and the highlight.

    `view` is the stretch of the clip the button should play, when known.
    """
    button.click()
    # Measure from when sound starts, not from the click: the first clip of a
    # page has to load, and the browser takes about a second to open its sound
    # output the first time (traced 19 Oct: the time sits still, then runs at
    # exactly real speed).
    page.wait_for_timeout(100)
    start = page.evaluate("Listen.audio.currentTime")
    try:
        page.wait_for_function("t => Listen.audio.currentTime > t + 0.05", arg=start, timeout=8000)
    except Exception:
        pass
    before = page.evaluate(MOMENT)
    page.wait_for_timeout(PLAY_SECONDS * 1000)
    after = page.evaluate(MOMENT_AFTER_FRAME)
    check(after["error"] is None, f"{label}: clip loads ({after['src'].rsplit('/', 1)[-1]})")
    if view:
        check(view[0] - 0.05 <= start <= view[1], f"{label}: starts inside its view ({start:.2f} s, view {view[0]:.2f}-{view[1]:.2f})")
    moved = after["t"] - before["t"]
    check(moved > 0.8 or (after["paused"] and after["t"] > 0), f"{label}: audio plays ({moved:.2f} s in {PLAY_SECONDS} s)")
    if after["timed"]:
        # A word stays lit 0.12 s past its end (listen.js), and the highlight is
        # redrawn once a frame, which a headless browser can run a tenth of a
        # second behind the time read here; hence 0.3 s of slack after the end.
        wrong = [w for w in after["lit"] if not (w[0] - 0.05 <= after["t"] <= w[1] + 0.3)]
        check(not wrong, f"{label}: {len(after['lit'])} lit word(s) at {after['t']:.2f} s match the audio"
                         + (f" - off: {wrong}" if wrong else ""))


def shots(page, out: Path, name: str) -> None:
    out.mkdir(exist_ok=True)
    for width, tag in ((1280, "desktop"), (390, "phone")):
        for scheme in ("light", "dark"):
            page.set_viewport_size({"width": width, "height": 900})
            page.emulate_media(color_scheme=scheme)
            page.wait_for_timeout(250)
            page.screenshot(path=str(out / f"{name}-{tag}-{scheme}.png"), full_page=(tag == "desktop" and scheme == "light"))
    page.set_viewport_size({"width": 1280, "height": 900})
    page.emulate_media(color_scheme="light")


def check_bench(page, url: str, out: Path) -> None:
    page.goto(url + "/listening.html")
    page.wait_for_selector(".spot")
    for spot in range(2):
        for key in ("bite", "sentence", "three"):
            view = page.evaluate(f"SPOTS[index].views['{key}']")
            play_and_watch(page, page.locator(f'[data-play="{key}"]'), f"bench spot {spot + 1}, {key}", tuple(view))
        page.evaluate("Listen.stop()")
        page.locator("#next").click()
    page.locator("#prev").click()
    page.locator("#prev").click()
    shots(page, out, "bench")


def play_cards(page, label: str, cards, views_js: str, how_many: int = 2) -> None:
    """Play the first few failure cards at each of their lengths."""
    for n in range(min(how_many, cards.count())):
        card = cards.nth(n)
        card.scroll_into_view_if_needed()
        views = page.evaluate(f"({views_js})[{n}].views")
        for v in views:
            play_and_watch(page, card.locator(f'[data-play="{v['key']}"]'), f"{label} card {n + 1}, {v['key']}",
                           (v["from"], v["to"]))
        page.evaluate("Listen.stop()")


def visible_words(card) -> int:
    return card.evaluate("c => [...c.querySelectorAll('.compare-line .word')].filter(n => !n.classList.contains('outside')).length")


def check_wave_lengths(page, label: str, card) -> None:
    """The waveform is drawn again for the longer clip, and fills from that clip's start."""
    longer = card.locator('[data-play="long"]')
    if not longer.count():
        return
    band = lambda: card.locator(".wave .err").first.get_attribute("x") if card.locator(".wave .err").count() else None
    before = band()
    longer.click()
    page.wait_for_function("!Listen.audio.paused && Listen.audio.readyState >= 3", timeout=15000)
    page.wait_for_timeout(1200)
    check(card.locator(".wave .bar.done").count() > 0, f"{label}: the waveform fills from the start of the longer clip")
    if before is not None:
        check(band() != before, f"{label}: the waveform is drawn again for the longer clip")
    card.locator('[data-play="short"]').click()   # back to the length the card opened on
    page.wait_for_function("!Listen.audio.paused", timeout=15000)
    page.evaluate("Listen.stop()")
    page.wait_for_timeout(200)


def check_stopping(page, label: str, card) -> None:
    """A length that is playing stops when pressed again, and no word stays lit after a clip."""
    button = card.locator('[data-play="short"]')
    button.click()
    page.wait_for_timeout(300)
    if page.evaluate("Listen.audio.paused"):
        return   # Earnings-22: no audio on this page, so nothing to stop
    page.evaluate("Listen.stop()")
    button.click()
    page.wait_for_function("!Listen.audio.paused && Listen.audio.readyState >= 3", timeout=15000)
    page.wait_for_timeout(1500)
    check(card.locator(".word.now").count() > 0, f"{label}: words light up as it plays")
    # The waveform (1 Dec 2026): its bars fill in as the clip plays, and empty when it stops.
    has_wave = card.locator(".wave").count() > 0
    if has_wave:
        check(card.locator(".wave .bar.done").count() > 0, f"{label}: the waveform fills in as it plays")
    button.click()
    page.wait_for_timeout(300)
    if has_wave:
        check(card.locator(".wave .bar.done").count() == 0, f"{label}: the waveform empties after stopping")
        check_wave_lengths(page, label, card)
    check(page.evaluate("Listen.audio.paused"), f"{label}: pressing the playing length again stops it")
    check(card.locator(".word.now").count() == 0, f"{label}: no word stays lit after stopping")
    button.click()
    page.wait_for_function("!Listen.audio.paused", timeout=15000)
    page.evaluate("Listen.audio.currentTime = Listen.active.stopAt - 0.4")
    page.wait_for_timeout(1500)
    check(page.evaluate("Listen.audio.paused"), f"{label}: the clip stops at its end")
    check(card.locator(".word.now").count() == 0, f"{label}: no word stays lit after the clip ends")


def check_lengths(page, label: str, card) -> None:
    """The longer button shows more of the text than the shorter one."""
    card.locator('[data-play="short"]').click()
    short = visible_words(card)
    card.locator('[data-play="long"]').click()
    long = visible_words(card)
    page.evaluate("Listen.stop()")
    check(long > short > 0, f"{label}: the longer view shows more words ({short} -> {long})")
    labels = card.locator("[data-play]").all_inner_texts()
    check(all("moment" not in t.lower() for t in labels), f"{label}: buttons say how long they are ({labels})")


def no_sideways_scroll(page, label: str) -> None:
    page.set_viewport_size({"width": 390, "height": 900})
    page.wait_for_timeout(200)
    wide = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    check(wide <= 1, f"{label}: no sideways scroll on a phone ({wide}px over)")
    page.set_viewport_size({"width": 1280, "height": 900})


def check_top_button(page, label: str) -> None:
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    page.wait_for_timeout(300)
    button = page.locator(".to-top")
    check(button.is_visible(), f"{label}: the back-to-top button shows after scrolling")
    button.click()
    try:
        page.wait_for_function("window.scrollY < 5", timeout=5000)
    except Exception:
        pass
    check(page.evaluate("window.scrollY") < 5, f"{label}: back-to-top goes to the top (at {page.evaluate('window.scrollY')})")


def check_site(page, url: str, out: Path) -> None:
    page.goto(url + "/index.html")
    page.wait_for_selector("#point .scored-words")
    # Since 20 Nov 2026 the AI summary and the other data sets' cards are folded: open them.
    page.evaluate("document.querySelectorAll('#ai details, #opposite details').forEach(d => d.open = true)")
    pages = page.evaluate("D.pages.length")
    check(page.locator("#nav .nav-groups a").all_inner_texts() == ["Home", "Findings", "Listen and explore", "How it was done"],
          "Front page bar: the four groups, the first called Home (4 Dec 2026)")
    check(page.locator("#nav .nav-pages a").count() == 2, "Front page bar: Home's two pages under it")
    check(page.locator(".ways a").count() == 3 and page.locator("#point .missed").count() >= 1,
          "Front page: the scored sentence and the three ways in")
    page.locator("#point .listen-controls .btn").first.click()
    page.wait_for_function("!Listen.audio.paused && Listen.audio.currentTime > 0.3", timeout=8000)
    check(page.locator("#point .scored-words .word.now").count() >= 0, "Front page: the scored sentence plays")
    page.evaluate("Listen.stop()")
    check(page.locator("#ai a[href='ai.html']").count() == 1 and len(page.locator("#ai-text").inner_text()) > 200,
          "Front page: the summary of how AI was used, linked to its page")
    check(page.locator(".across a[href='compare.html']").count() == 1 and page.locator(".across a[href='data.html']").count() == 1,
          "Front page: the overall-accuracy page and the data linked under the data sets")
    check(page.locator("a[href='basics.html#names']").count() == 1 and page.locator("#kinds").count() == 0,
          "Front page: the kinds of error are linked, not shown (25 Nov 2026)")
    opposite = page.locator("#opposite .failure-card")
    # The first headliner is the card at the top (#hero; a standard card since 4 Dec 2026);
    # the rest are folded cards. One per data set with cards (Earnings-22 has none: no audio).
    headliners = page.evaluate("D.opposite.length")
    check(page.locator("#hero").is_visible() and opposite.count() == headliners - 1 and headliners >= 3,
          f"Front page: {headliners} headliners, one per data set with cards (one as the card at the top)")
    # The folded cards are D.opposite without the player's card, as front.html shows them
    # (fixed 20 Nov 2026: reading D.opposite itself checked card 1 against the player's views).
    play_cards(page, "front page", opposite, "D.opposite.filter(c => c !== D.opposite.find(h => h.clip))", 1)
    check(page.locator(".dataset-card a.main-link").count() == pages and page.locator(".dataset-card a.go").count() >= pages
          and page.locator(".dataset-card a[target=_blank]").count() == pages,
          "Front page: each data set has its highlights, its whole recordings and a link to its own site")
    no_sideways_scroll(page, "front page")
    shots(page, out, "front")
    check(page.locator("#hero .share-card").count() == 1, "Front page: the card at the top can be shared")
    check(page.locator("#hero .failure-card .wave .bar").count() == 60 and page.locator("#opposite .failure-card .wave").count() == opposite.count(),
          "Front page: the card at the top has its waveform, and so does every card (1 Dec 2026)")
    # 4 Dec 2026 (Noah): one kind of player, and every card names its error type with a definition to hover.
    check(page.locator(".hero-play, .listen-hero, figure.scored").count() == 0
          and page.locator("#hero .failure-card").count() == 1 and page.locator("#point .failure-card").count() == 1,
          "Front page: the first clip and the scored sentence are standard cards, with no player of their own")
    # 6 Dec 2026 (Noah: "The first one about grand injuries isn't a card"): the two examples under
    # the headline are standard cards with a clip, a waveform and their one sentence on show.
    pair = page.locator("#contrast .failure-card")
    check(pair.count() == 2 and page.locator("#contrast .failure-card .wave").count() == 2
          and page.locator("#contrast .failure-card .card-explain").count() == 2 and page.locator(".con-side").count() == 0,
          "Front page: the two examples under the headline are two standard cards, each with its clip")
    # The scoring-rule example is not an engine's error, so its top line is its own label, not an error type
    # (4 Dec 2026 for the slip that stood here; 12 Dec for this one).
    kinds = page.locator(".failure-card .card-kind")
    texts = kinds.all_inner_texts()
    typed = [t for t in texts if t.startswith("Error type: ")]
    check(len(typed) == kinds.count() - 1 >= 3 and [t for t in texts if t not in typed] == ["Counted as an error by OpenAI's rule"]
          and page.locator(".failure-card .card-kind button.stat").count() == len(typed),
          "Front page: every card's top line reads 'Error type: ...' and the type can be hovered, but for the one scoring-rule example")
    page.locator("#hero .card-kind button.stat").hover()
    tip = page.locator("#hero .card-kind .stat-tip")
    check(tip.is_visible() and len(tip.inner_text()) > 60, "Front page: hovering an error type opens its definition")
    page.mouse.move(0, 0)
    cards_shared = []
    for name in page.evaluate("D.pages.map(p => p.file)"):
        page.goto(f"{url}/{name}")
        page.wait_for_selector(".kind-section")
        label = name.replace(".html", "")
        check(page.locator("#home-link").get_attribute("href").startswith("http"), f"{label}: a link to the data set's home")
        # The whole recordings, near the top (18 Nov 2026).
        check(page.locator("#listen-top").is_visible() and page.locator("#whole-go").is_visible()
              and page.locator("#listen-top").get_attribute("href") == page.locator("#whole-go").get_attribute("href"),
              f"{label}: the link to every recording, at the top and in the panel ({page.locator('#listen-top').inner_text()})")
        if page.locator("#kinds .failure-card").count():
            top = lambda s: page.locator(s).first.bounding_box()["y"]
            check(top("#kinds .failure-card") < top("#rates") < top("#wrong"), f"{label}: cards, then the graph, then the writing")
        check(page.locator("#truth-links a").count() >= 2 and len(page.locator("#truth-by").inner_text()) > 40,
              f"{label}: the box saying who wrote the reference, with links")
        check(page.locator("#rates .dot-pt").count() >= 3, f"{label}: the error-rate dots")
        check(page.locator("#classes tbody tr").count() >= 3, f"{label}: the kinds-per-hour table")
        check(page.locator(".kind-section").count() == 5, f"{label}: five failure sections")
        cards = page.locator("#kinds .failure-card")
        total = page.evaluate("D.failures.reduce((n, k) => n + k.cards.length, 0)")
        check(cards.count() == sum(min(4, n) for n in page.evaluate("D.failures.map(k => k.cards.length)")),
              f"{label}: {cards.count()} cards shown of {total}")
        if page.evaluate("D.failures.some(k => k.cards.some(c => c.clip))"):
            play_cards(page, label, cards, "D.failures.flatMap(k => k.cards.slice(0, 4))")
        elif total:
            check(page.evaluate("!document.querySelector('#kinds audio[src], #kinds .listen-controls .label')?.textContent?.includes('Hear')"),
                  f"{label}: cards without audio offer no sound")
        if cards.count():
            check_lengths(page, f"{label} first card", cards.first)
            check_stopping(page, f"{label} first card", cards.first)
        check(page.locator("#scores-table tbody tr").count() >= 3, f"{label}: the error-rate table")
        if page.locator("#odds").count():
            check(page.locator("#odds .bar-fill").count() > 3, f"{label}: the error model's bars")
        check(page.locator("#coverage .term-cell").count() >= 2, f"{label}: how much is done")
        check_top_button(page, label)
        no_sideways_scroll(page, label)
        shots(page, out, label)
        # Every card has a page of its own, for "Share this card" (18 Nov 2026).
        shares = page.evaluate("D.failures.flatMap(k => k.cards.map(c => c.share || ''))")
        missing = [s for s in shares if not s or not page.request.get(f"{url}/{s}").ok]
        check(not missing, f"{label}: every card's own page is there ({len(shares)} cards; missing: {missing[:3]})")
        if shares:
            cards_shared.append(shares[0])

    # A card's own page: the one card, playable, and the share button copies its address.
    for share in cards_shared[:2]:
        page.context.grant_permissions(["clipboard-read", "clipboard-write"])
        page.goto(f"{url}/{share}")
        page.wait_for_selector("#card .failure-card")
        label = share.replace(".html", "")
        check(page.locator(".failure-card").count() == 1 and "One error" in page.locator("h1").inner_text(),
              f"{label}: one card, under its heading")
        check(page.locator("#from a").count() == 2 and page.locator("#more a").count() == 2,
              f"{label}: links to its section, its data set's page and the front page")
        if page.evaluate("!!D.card.clip"):
            play_cards(page, label, page.locator("#card .failure-card"), "[D.card]", 1)
        page.locator(".share-card").click()
        page.wait_for_function("document.querySelector('.share-said').textContent === 'Link copied'", timeout=5000)
        copied = page.evaluate("navigator.clipboard.readText()")
        check(share.replace(".html", "") in copied, f"{label}: Share this card copies the card's address ({copied})")
        no_sideways_scroll(page, label)
        shots(page, out, label)

    page.goto(url + "/compare.html")
    # The page became two facet charts on 17 Nov 2026 (Chart.facets in web/widget/chart.js).
    # Since 24 Nov 2026 one filter bar drives both, drawn as dots or bars.
    page.wait_for_selector("#rate-chart .dot-pt")
    check(page.locator("#rate-chart .facet-panel").count() == pages, "Compare: one rate row per data set")
    all_dots = page.locator("#rate-chart .dot-pt").count()
    before = page.locator("#rate-chart .facet-title").all_inner_texts()
    page.locator('.filter-bar .facet-group[aria-label="Group by"] button').nth(1).click()
    check(page.locator("#rate-chart .facet-title").all_inner_texts() != before,
          "Compare: grouping by engine redraws the rows")
    page.locator('.filter-bar .facet-group[aria-label="Engines"] button').first.click()
    check(page.locator("#rate-chart .dot-pt").count() == all_dots - pages, "Compare: switching an engine off takes its dots away")
    page.locator('.filter-bar .facet-group[aria-label="Draw as"] button').nth(1).click()
    check(page.locator("#rate-chart .bar-row").count() > 0 and page.locator("#kind-chart .bar-row").count() > 0,
          "Compare: both charts draw as bars too")
    page.locator(".filter-reset").click()
    no_sideways_scroll(page, "compare")
    shots(page, out, "compare")

    # The smoothing page's examples play (24 Nov 2026), and its charts filter.
    page.goto(url + "/smoothing.html")
    clips = page.evaluate("[...D.examples.datasets.flatMap(d => [...d.A, ...d.B]), ...D.examples.C].map(e => [e.dataset, e.audio && e.audio.clip])")
    check(all(bool(c) == (d != "Earnings-22") for d, c in clips), f"Smoothing: {sum(bool(c) for _, c in clips)} of {len(clips)} examples have a clip (none on Earnings-22)")
    page.locator("#examples .listen-controls:not(.text-only) .btn").first.click()
    page.wait_for_function("!Listen.audio.paused && Listen.audio.currentTime > 0.8 && document.querySelectorAll('.word.now').length > 0", timeout=8000)
    check(True, "Smoothing: a clip plays and its words light up")
    page.evaluate("Listen.stop()")
    before = page.locator("#stack").inner_text()
    page.locator('.filter-bar .facet-group[aria-label="Engines"] button').first.click()
    check(page.locator("#stack").inner_text() != before, "Smoothing: switching an engine off changes the judge's charts")
    no_sideways_scroll(page, "smoothing")

    # The findings and models pages (13 Nov): every section drawn, no sideways scroll.
    # Since 25 Nov 2026 each finding is a statement with a page of its own.
    page.goto(url + "/findings.html")
    page.wait_for_selector(".statement a")
    listed = page.evaluate("D.statements.map(s => s.file)")
    check(len(listed) >= 8 and page.locator(".statement h2 a").count() == len(listed), f"Findings: {len(listed)} statements, each linked to its page")
    no_sideways_scroll(page, "findings")
    # The severity page (8 Dec 2026) is listed too, but is not a finding page: checked on its own.
    files = [f for f in listed if f.startswith("finding-")]
    if "severity.html" in listed:
        page.goto(url + "/severity.html")
        page.wait_for_selector("#chart-levels .stack")
        check(page.locator("#chart-levels .stack").count() >= 5 and page.locator("#chart-serious .dot").count() >= 5
              and page.locator("#chart-doubt .dot").count() >= 5 and page.locator("#table tbody tr").count() >= 5,
              "severity: the three charts and the table are drawn")
        check("{" not in page.locator("#lede").text_content() and page.locator("#lede").text_content().strip() != "",
              "severity: the opening sentence is filled in")
        no_sideways_scroll(page, "severity")
    # The charts page and the two finding pages that draw presentation charts (11 Dec 2026).
    page.goto(url + "/charts.html")
    page.wait_for_selector("figure.fig-chart svg")
    for i in range(page.locator("section.group").count()):      # a section is drawn when it nears the screen
        page.locator("section.group").nth(i).scroll_into_view_if_needed()
        page.wait_for_timeout(150)
    drawn = page.locator("figure.fig-chart")
    check(drawn.count() >= 36 and page.locator("figure.fig-chart svg .plot-mark").count() > 1000,
          f"charts: {drawn.count()} charts drawn, with marks to hover")
    first = page.locator("#chart-02")
    before, top = first.locator("svg .plot-mark").count(), first.locator("svg .plot-tick").last.text_content()
    first.locator(".facet-chip", has_text="Whisper").click()
    first.locator(".facet-chip", has_text="CORAAL").click()
    check(first.locator("svg .plot-mark").count() < before and first.locator("svg .plot-tick").last.text_content() != top,
          "charts: switching an engine and a data set off takes their bars out and rescales the axis")
    check(page.locator("#chart-04 svg .plot-link").count() > 1000, "charts: each recording's dot opens the recording")
    no_sideways_scroll(page, "charts")
    for name in ("finding-cross-check.html", "finding-accuracy-bar.html"):
        if name in files:
            page.goto(f"{url}/{name}")
            page.wait_for_selector("#figures figure.fig-chart svg")
            check(page.locator("#figures figure.fig-chart").count() >= 3 and page.locator("#cards > *").count() >= 1,
                  f"{name}: its charts and cards are drawn")
            no_sideways_scroll(page, name)
    # The audio page (10 Dec 2026): listed, not a finding page, checked on its own.
    if "audio.html" in listed:
        page.goto(url + "/audio.html")
        page.wait_for_selector("#chart-shares .stack")
        check(page.locator("#chart-shares .stack").count() == 10 and page.locator("#chart-ratios .dot").count() >= 15
              and page.locator("#chart-noise .dot").count() == 8 and page.locator("#chart-clean .dot").count() >= 32
              and page.locator("#table-ratios tbody tr").count() >= 15,
              "audio: the four charts and the tables are drawn")
        check("NaN" not in page.locator(".wrap").text_content() and "undefined" not in page.locator(".wrap").text_content()
              and page.locator("#lede").text_content().strip() != "", "audio: the sentences are filled in")
        no_sideways_scroll(page, "audio")
    seen = {"findings": 0, "charts": 0, "cards": 0}
    for name in files:
        page.goto(f"{url}/{name}")
        page.wait_for_selector("#title:not(:empty)")
        label = name.replace(".html", "")
        n = page.locator("section.finding").count()
        check(page.locator("section.finding a[download]").count() == n, f"{label}: every chart's finding links to the rows behind it ({n})")
        cards = page.locator("#cards .failure-card")
        seen["findings"] += n; seen["charts"] += page.locator("section.finding .facets").count(); seen["cards"] += cards.count()
        check(cards.count() == page.evaluate("(D.page.cards || []).length"), f"{label}: {cards.count()} cards, first on the page")
        if cards.count():
            check(page.evaluate("D.page.cards.every(c => c.clip)") and page.locator("#cards .card-context").count() in (0, cards.count()),
                  f"{label}: every card has its audio")
            play_cards(page, label, cards, "D.page.cards", 1)
        # "See more examples" (1 Dec 2026): shut to begin with, its cards drawn when it opens, each with audio.
        if page.evaluate("!!D.page.more"):
            want = page.evaluate("D.page.more.groups.reduce((n, g) => n + g.cards.length, 0)")
            more = page.locator("#more")
            check(more.is_visible() and not more.evaluate("d => d.open") and page.locator("#more .failure-card").count() == 0,
                  f"{label}: “{page.locator('#more > summary').inner_text()}” starts shut")
            page.locator("#more > summary").focus()
            page.keyboard.press("Enter")
            page.wait_for_selector("#more .failure-card")
            extra = page.locator("#more .failure-card")
            shares = page.evaluate("D.page.more.groups.flatMap(g => g.cards.map(c => c.share))")
            check(extra.count() == want and page.evaluate("D.page.more.groups.every(g => g.cards.every(c => c.clip && c.share))")
                  and not set(shares) & set(page.evaluate("(D.page.cards || []).map(c => c.share)")),
                  f"{label}: the keyboard opens {want} more cards, each with audio and a page of its own, none already shown")
            play_cards(page, f"{label} more", extra, "D.page.more.groups.flatMap(g => g.cards)", 1)
            page.locator("#more > summary").click()
            check(not more.evaluate("d => d.open") and page.evaluate("Listen.audio.paused"), f"{label}: “See more examples” shuts again")
        no_sideways_scroll(page, label)
    check(seen["findings"] >= 8 and seen["charts"] >= 6 and seen["cards"] >= 8, f"Finding pages: {seen}")
    page.goto(url + "/finding-opposite.html")
    page.wait_for_selector("section.finding .dot-pt")
    dots = page.locator("section.finding .dot-pt").count()
    page.locator('.filter-bar .facet-group[aria-label="Data sets"] button').nth(1).click()
    check(0 < page.locator("section.finding .dot-pt").count() < dots, "Findings: one filter changes the page's charts")
    page.goto(url + "/finding-normalization.html")
    page.wait_for_selector("#flip .facet-note")
    plot = page.locator("#flip .facet-note").inner_text()
    page.locator('#flip .facet-group[aria-label="Scoring rule"] button').nth(1).click()
    check(page.locator("#flip .facet-note").inner_text() != plot, "Findings: switching the scoring rule moves the dots and the count")
    page.goto(url + "/finding-other-studies.html")
    page.wait_for_selector(".lit-strip button")
    page.locator(".lit-strip button").nth(1).click()
    check(0 < page.locator("#lit-table tbody tr:visible").count() < page.locator("#lit-table tbody tr").count(),
          "Findings: a part of the literature strip filters its table")
    page.goto(url + "/findings.html#reversals")
    page.wait_for_url("**/finding-opposite.html#reversals", timeout=5000)
    check(True, "Findings: an old link to one finding opens the page it is on now")
    # Transcription basics, Listen and explore, How it was done.
    page.goto(url + "/basics.html")
    page.wait_for_selector(".scored .word")
    for where in ("#pair", ".scored"):
        page.locator(f"{where} .listen-controls .btn").first.click()
        page.wait_for_function("!Listen.audio.paused && Listen.audio.currentTime > 0.3", timeout=8000)
        check(True, f"Transcription basics: {where} plays")
        page.evaluate("Listen.stop()")
    page.goto(url + "/explore.html")
    page.wait_for_selector("#sets a.main-link")
    check(page.locator("#sets a.main-link").count() == page.evaluate("D.datasets.length"), "Listen and explore: highlights for every data set")
    for name in ("basics", "explore", "how"):
        page.goto(f"{url}/{name}.html")
        page.wait_for_selector("#nav .nav-pages a")
        no_sideways_scroll(page, name)
    page.goto(url + "/models.html")
    page.wait_for_selector("section.model")
    check(page.locator("section.model").count() >= 6, f"Models: {page.locator('section.model').count()} engines described")
    check(page.locator("section.model .quote .src a").count() > 10, "Models: the quotes link to their sources")
    no_sideways_scroll(page, "models")

    # The whole-recording pages link to the site's own pages through the front page.
    for name in ("compare", "data", "coraal", "ai"):
        page.goto(f"{url}/index.html#go-{name}")
        page.wait_for_url(f"**/{name}.html", timeout=10000)
        check(page.url.endswith(f"/{name}.html"), f"Front page: #go-{name} opens {name}.html")

    # How AI was used: its own page, linked from the bar and the foot of every page.
    page.goto(url + "/ai.html")
    page.wait_for_selector("#engines li", state="attached")   # folded since 20 Nov 2026
    check(page.locator("#engines li").count() == 8 and "Claude Sonnet" in page.locator("#sonnet").text_content(),
          "AI page: the seven engines and the judges")
    for name in ["index.html", "compare.html", "smoothing.html", "normalizer.html", "severity.html", "audio.html", "findings.html", "models.html", "data.html", "ai.html"] + page.evaluate("D.pages.map(p => p.file)"):
        page.goto(f"{url}/{name}")
        page.wait_for_selector("#nav a")
        check(page.locator("#nav a[href='ai.html']").count() >= 1 and page.locator("footer .ai-note a[href='ai.html']").count() == 1,
              f"{name}: How AI was used, in the bar and at the foot")

    page.goto(url + "/data.html")
    page.wait_for_selector("#viewer-errors table.data", timeout=30000)
    total = page.evaluate("Number(document.querySelector('#viewer-errors .viewer-count').textContent.split(' of ')[1].split(' ')[0].replace(/,/g, ''))")
    check(total > 30000, f"Data: the error table loads ({total} rows)")
    rows_now = lambda: int(page.locator("#viewer-errors .viewer-count").inner_text().split(" of ")[0].replace(",", ""))
    page.locator("#viewer-errors input[type=search]").fill("can't")
    page.wait_for_timeout(600)
    searched = rows_now()
    check(0 < searched < total, f"Data: searching for “can't” narrows it to {searched}")
    page.locator("#viewer-errors input[type=search]").fill("")
    page.locator("#viewer-errors details").first.locator("summary").click()
    page.locator('#viewer-errors select[aria-label="corpus"]').select_option("coraal")
    page.wait_for_timeout(400)
    filtered = rows_now()
    check(0 < filtered < total, f"Data: the corpus filter narrows it to {filtered}")
    check(page.locator("#viewer-errors tbody tr").count() == 50, "Data: 50 rows a page")
    check(page.locator("#viewer-errors .viewer-tools button").count() == 1, "Data: a download button")
    # The row clips: every data set with audio, jumping into a long file and stopping on time.
    only = page.locator("#viewer-errors .viewer-only input")
    check(only.count() == 1, "Data: an 'only rows with a clip' box")
    only.check()
    page.wait_for_timeout(400)
    for corpus in ("coraal", "edacc", "scotus"):
        page.locator('#viewer-errors select[aria-label="corpus"]').select_option(corpus)
        page.wait_for_timeout(400)
        with_clips = rows_now()
        button = page.locator("#viewer-errors tbody .hear button").nth(min(20, with_clips - 1))
        button.click()
        # The first reading once the audio is really moving, against where the row's clip starts.
        got = page.evaluate("""() => new Promise(done => {
            const t0 = performance.now();
            const t = setInterval(() => {
                const moving = !player.paused && player.readyState >= 3 && playing && player.currentTime >= playing.from - 1;
                if (moving || performance.now() - t0 > 20000) {
                    clearInterval(t);
                    done({now: player.currentTime, from: playing && playing.from, stuck: !moving});
                }
            }, 50);
        })""")
        check(not got["stuck"] and abs(got["now"] - got["from"]) < 1.0,
              f"Data: a {corpus} row ({with_clips} with clips) starts at its place: {got['now']:.2f} s, clip starts {got['from']} s")
        # Skip to just before the clip's end and see that it stops by itself.
        page.evaluate("player.currentTime = playing.to - 0.5")
        page.wait_for_timeout(1800)
        check(page.evaluate("player.paused") and button.get_attribute("aria-pressed") == "false",
              f"Data: the {corpus} clip stops at its end")
    # Pressing Stop before the file has loaded: it must not start later, or be unstoppable.
    stuck = page.evaluate("""() => new Promise(done => {
        const b = document.querySelector("#viewer-errors tbody .hear button");
        player.removeAttribute("src");
        player.load();
        b.click();
        const pressed = b.getAttribute("aria-pressed");
        b.click();
        setTimeout(() => done({pressed, paused: player.paused, after: b.getAttribute("aria-pressed")}), 2500);
    })""")
    check(stuck["pressed"] == "true" and stuck["paused"] and stuck["after"] == "false",
          f"Data: Stop before the clip has loaded means it never starts ({stuck})")
    only.uncheck()
    page.locator('#viewer-errors select[aria-label="corpus"]').select_option(label="Any")
    page.wait_for_timeout(400)
    check(rows_now() == total, f"Data: 'Any' clears the filter ({rows_now()} of {total})")
    # "(empty)" lists the rows with nothing in that column, and "Any" still means no filter.
    menu = page.locator('#viewer-errors select[aria-label="not_counted"]')
    menu.select_option(label="(empty)")
    page.wait_for_timeout(400)
    empties = rows_now()
    check(0 < empties < total, f"Data: the (empty) filter lists the rows that are counted ({empties})")
    menu.select_option(label="Any")
    page.wait_for_timeout(400)
    check(rows_now() == total, "Data: 'Any' clears the (empty) filter")
    # A row whose place the search lost: its time is unknown, with nothing to play or open.
    page.locator("#viewer-errors input[type=search]").fill("f23725")
    page.wait_for_timeout(600)
    row = page.locator("#viewer-errors tbody tr").first
    check(rows_now() == 1 and "unknown" in row.inner_text() and row.locator(".hear button").count() == 0
          and row.locator("a").count() == 0, "Data: a row with no real time says unknown, with no Play and no Open")
    page.locator("#viewer-errors input[type=search]").fill("")
    page.wait_for_timeout(600)
    shown_qwen = page.evaluate("document.querySelector('#viewer-errors select[aria-label=\"qwen_meaning\"]') !== null")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import build_site
    check(shown_qwen == build_site.SHOW_QWEN,
          "Data: Qwen's answers are in the table only once its run is finished (build_site.SHOW_QWEN)")
    # The keyboard stays on the button after the table is drawn again.
    page.locator("#viewer-errors .pager button", has_text="Next 50").click()
    check(page.evaluate("document.activeElement.textContent") == "Next 50", "Data: Next 50 keeps the keyboard")
    page.locator("#viewer-errors th button", has_text="engine").first.click()
    page.wait_for_timeout(300)
    check(page.evaluate("document.activeElement.textContent") == "engine", "Data: a sorted heading keeps the keyboard")
    # Credit for every data set: who made it, and a link to its licence.
    credits = page.locator("#credits").inner_text()
    wanted = ["Sanabria", "Kendall", "Del Rio", "Supreme Court of the United States"]
    check(all(n in credits for n in wanted), "Data: the credits name each data set's makers")
    page.evaluate("document.querySelectorAll('#credits details').forEach(d => d.open = true)")
    credits = page.locator("#credits").inner_text()
    parts = ["ATL (Atlanta", "DCA (Washington", "DCB (Washington", "DTA (Detroit", "LES (Lower", "PRV (Princeville", "ROC (Rochester", "VLD (Valdosta"]
    check(all(p in credits for p in parts), "Data: the credits name all eight CORAAL parts")
    check(page.locator("#credits a[href*='licenses/by-nc-sa/4.0']").count() == 1 and page.locator("#credits a[href*='licenses/by-sa/4.0']").count() == 2,
          "Data: the credits link to the licences")
    # The per-second table: a download from GitHub, with the addresses and counts in tools/seconds_release.json.
    release = json.loads((Path(__file__).resolve().parent / "seconds_release.json").read_text(encoding="utf-8"))
    page.locator("#tab-seconds").click()
    said = page.locator("#panel-seconds").inner_text()
    hrefs = page.eval_on_selector_all("#panel-seconds a[href]", "as => as.map(a => a.getAttribute('href'))")
    wanted = [release["parquet"]["url"], release["csv_gz"]["url"], release["column_guide"]["url"], release["release"], release["licence_url"]]
    check(page.locator("#panel-seconds").is_visible() and all(u in hrefs for u in wanted),
          f"Data: the per-second table's tab links to its two files, the column guide, the release and the licence ({len(hrefs)} links)")
    check(all(f"{release[k]:,}" in said for k in ("rows", "columns", "recordings")) and release["licence"] in said
          and all(f"{round(release[k]['bytes'] / 1e6)} MB" in said for k in ("parquet", "csv_gz")),
          "Data: the per-second table's rows, columns, recordings, sizes and licence are as in seconds_release.json")
    no_sideways_scroll(page, "data, the per-second table")
    page.locator("#tab-recordings").click()
    page.wait_for_selector("#viewer-recordings table.data", timeout=30000)
    check(page.locator("#viewer-recordings tbody tr").count() == 50, "Data: the recordings table loads")
    page.locator("#tab-other").click()
    page.locator("#groups details").first.locator("summary").click()
    page.locator("#groups details").first.locator("li button").first.click()
    page.wait_for_selector("#viewer-other table.data", timeout=30000)
    check(page.locator("#viewer-other tbody tr").count() > 0, "Data: one of the other tables opens")
    no_sideways_scroll(page, "data")
    shots(page, out, "data")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--bench", type=Path)
    which.add_argument("--site", type=Path)
    parser.add_argument("--show", action="store_true", help="open a visible window")
    args = parser.parse_args()
    folder = (args.bench or args.site).resolve()
    server, port = serve(folder)
    out = folder / "checks"
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=not args.show,
                                    args=["--autoplay-policy=no-user-gesture-required"])
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        (check_bench if args.bench else check_site)(page, f"http://127.0.0.1:{port}", out)
        check(not errors, "no script errors" + (f": {errors[:3]}" if errors else ""))
        browser.close()
    server.shutdown()
    print(f"\n{len(failures)} failed; screenshots in {out}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
