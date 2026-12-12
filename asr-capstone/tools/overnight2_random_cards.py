"""A random set of cards, so that ratings on cards can speak for a typical error (overnight 2, part B).

The question: the site's cards were picked because they looked interesting (the failure
searches, then the card models' scores), so ratings on them say nothing about a typical error.
What does a set of cards drawn at random look like, for the Supreme Court, CORAAL and EdAcc?

The population is every "sentence pair with an error" in the severity tables of 5 Dec 2026
(D:/scotus-corpus/experiments/severity/sentences-<data set>.csv.gz, made by tools/severity.py
build): one sentence of the reference as one of the four main engines (Qwen3, Whisper,
Parakeet, Nemotron) wrote it, wherever the two differ under the scoring rule. Nothing is left
out for being dull, faint, cross-talk or a name.

The only score that exists for all of that population is the frozen severity model's
(findings/severity/model.joblib): for each sentence pair, the chance that Sonnet would call the
error serious (level 3 or 4). The card models' "interest" score (findings/screening/
card-scores.csv) covers only the 1,335 spots the searches and the judge put forward, so it is
not used. Within each data set the sentence pairs are put in order of the severity score and cut
into five bands of equal size; PER_BAND are drawn from each band with a fixed seed. A drawn
sentence's weight is its band's size over the number kept from the band.

A drawn sentence whose words in today's transcripts are no longer the table's (some Nemotron
transcripts were repaired on 8 Dec) is "stale": it is skipped, listed, and the next one in the
band's random order is taken (the same test as tools/severity.py sample-more).

Each kept sentence becomes a card laid out as tools/build_site.py make_card() lays one out (the
same clip window, loudness, word marks, waveform), on a page that carries copies of the site's
own card code and styles (web/widget/, tools/site_page/site.css and site.js).

    python tools/overnight2_random_cards.py build    # score, draw, cut the clips, write everything
    python tools/overnight2_random_cards.py page     # only the page again, from cards-data.js
    python tools/overnight2_random_cards.py serve    # http://127.0.0.1:8811/ (or just open index.html)

Writes:
    findings/overnight-2/B-random-cards-sample.csv    one row per card: where, band, weight, seed
    findings/overnight-2/B-random-cards-skipped.csv   drawn but stale, with the reason
    findings/overnight-2/B-random-cards-bands.csv     each band's score range, pool and weight
    findings/overnight-2/random-cards/index.html      the page (not published)
    findings/overnight-2/random-cards/cards-data.js   the cards' words, times and waveforms
    D:/scotus-corpus/experiments/overnight-2/random-cards/<data set>/*.mp3   the clips (not in git)

Reads the line-ups' cache but never writes it; changes no existing file; no network, no GPU.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
CAPSTONE = TOOLS.parent
OUT = CAPSTONE / "findings" / "overnight-2"
PAGE_DIR = OUT / "random-cards"
AUDIO = Path(r"D:\scotus-corpus\experiments\overnight-2\random-cards")
WIDGETS = CAPSTONE / "web" / "widget"
SITE_PAGE = CAPSTONE / "tools" / "site_page"

CORPORA = ["scotus", "coraal", "edacc"]          # never Earnings-22: its audio has no licence
NAMES = {"scotus": "Supreme Court", "coraal": "CORAAL", "edacc": "EdAcc"}
MAIN = ["Qwen3", "Whisper", "Parakeet", "Nemotron"]
SEED = 20261211
BANDS, PER_BAND = 5, 20
BARS = 60                                         # the waveform's bars, as build_site.CARD_BARS
PORT = 8811


# ---------------------------------------------------------------- score and bands

def scored(corpus: str, model) -> pd.DataFrame:
    """Every sentence pair with an error (four main engines), with the severity model's chance
    of a serious error and its band (1 = lowest fifth of the scores, 5 = highest)."""
    import severity
    t = severity.read_sentences(corpus)
    t = t[t.engine.isin(MAIN) & (t.status != "same")].copy()
    p = severity.chances(model, severity.factors(t).to_numpy())
    t["score"] = p[:, 3] + p[:, 4]
    # Ties in the score are split by a fixed order, so the five bands are the same size.
    t = t.sort_values(["score", "recording", "engine", "sentence"], kind="stable").reset_index(drop=True)
    t["band"] = np.arange(len(t)) * BANDS // len(t) + 1
    return t


def fine_engines(corpus: str, picked: pd.DataFrame) -> dict:
    """For each drawn sentence, the main engines that wrote it with no error (status "same")."""
    import severity
    t = severity.read_sentences(corpus, usecols=["recording", "engine", "sentence", "status"])
    t = t[t.engine.isin(MAIN) & (t.status == "same")]
    want = set(zip(picked.recording, picked.sentence))
    out: dict = {}
    for rec, eng, sen in zip(t.recording, t.engine, t.sentence):
        if (rec, sen) in want:
            out.setdefault((rec, sen), []).append(eng)
    return out


# ---------------------------------------------------------------- one card

def load_lined(job: dict) -> dict:
    """The saved line-up when it is fresh; worked out again, and not saved, when it is not
    (lineup.load would write the cache, and this tool changes no existing file)."""
    import gzip
    import pickle
    import lineup
    path = lineup.CACHE / job["corpus"] / job["term"] / f"{job['docket']}.pkl.gz"
    if lineup.fresh(path, job):
        lined = pickle.loads(gzip.decompress(path.read_bytes()))
        if list(lined) == [m.name for m in job["models"]]:
            return lined
    return lineup.line_up(job["models"], job["docket"])


def shared(now: list[str], then: str) -> float:
    a, b = set(now), set(str(then).split())
    return len(a & b) / len(a | b) if a | b else 1.0


def errors_inside(alignment, w0: int, w1: int) -> int:
    """Differences in today's alignment that touch the reference words w0..w1."""
    rs = alignment.reference.source_index
    n = 0
    for c in alignment.chunks:
        if c.kind == "equal":
            continue
        if c.ref_start < c.ref_end:
            lo, hi = rs[c.ref_start], rs[c.ref_end - 1]
        else:  # an insertion: it sits before the reference token at ref_start
            at = rs[c.ref_start] if c.ref_start < len(rs) else (rs[-1] + 1 if rs else 0)
            lo = hi = at
        if lo < w1 + 1 and hi >= w0 - 1:
            n += 1
    return n


def peaks(path: Path, views: list[dict]) -> dict | None:
    """The clip's waveform for each length, as build_site.card_peaks() works it out."""
    import soundfile as sf
    x, rate = sf.read(path, always_2d=True)
    x = x.mean(axis=1)
    raw = {}
    for v in views:
        part = x[int(v["from"] * rate):int(v["to"] * rate)]
        if part.size < BARS:
            return None
        raw[v["key"]] = np.array([np.sqrt(np.mean(np.square(c))) for c in np.array_split(part, BARS)])
    top = max(r.max() for r in raw.values()) or 1
    return {k: [round(float(v), 2) for v in np.sqrt(r / top)] for k, r in raw.items()}


def make_card(r, job: dict, lined: dict, others_fine: list[str], card_id: str) -> tuple[dict | None, str]:
    """(card, "") for a sentence pair that is still as the table has it; (None, reason) if stale.
    The layout follows build_site.make_card(); the clip goes under AUDIO, not the site."""
    import build_site
    import clips
    import lineup
    import reference_by
    import semantic_distance
    import soundfile as sf

    _, ref_words, alignment, words = lined[r.engine]
    w0, w1, e0, e1 = int(r.w0), int(r.w1), int(r.e0), int(r.e1)
    eng = [w.text.strip() for w in words]
    ref_now, eng_now = semantic_distance.texts(ref_words[w0:w1], eng[e0:e1])
    overlap = min(shared(ref_now, r.reference), shared(eng_now, r.engine_text))
    if overlap < 0.5:
        return None, f"today's words share {overlap:.2f} of their tokens with the table's"
    if errors_inside(alignment, w0, w1) == 0:
        return None, "no difference in today's alignment"

    start, end = float(r.start), float(r.end)
    other = [e for e in others_fine if e in lined and e != r.engine][:1] or \
            [e for e in MAIN if e in lined and e != r.engine][:1]
    shown = [r.engine] + other
    duration = sf.info(job["audio"]).duration
    breaks = clips.sentence_breaks([lined[e][3] for e in shown])
    long_a, long_b = clips.snap_window(start, end, clips.LONG, breaks, duration)
    short_a, short_b = clips.snap_window(start, end, clips.SHORT, breaks, duration)
    a, b = min(long_a, short_a), max(long_b, short_b)

    name = f"{r.corpus}/{card_id}.mp3"
    path = AUDIO / name
    clips.cut_clip(job["audio"], a, b, path)
    loud = clips.normalize_clip(path)

    only_added = int(r.n_sub) == 0 and int(r.n_del) == 0 and r.status != "deleted"

    def line(engine: str) -> dict:
        _, _, al, ws = lined[engine]
        hs = al.hypothesis.source_index
        off = {hs[h] for c in al.chunks if c.kind != "equal" for h in range(c.hyp_start, c.hyp_end)}
        timed = []
        for i, w in enumerate(ws):
            if w.start is None or w.end is None or not (a <= w.start < b) or not w.text.strip():
                continue
            item = [w.text.strip(), round(w.start - a, 2), round(w.end - a, 2)]
            if i in off:
                # Words only added: the engine's own added words carry the card's mark (2), as
                # make_card does for an insertion, since the reference has nothing to circle.
                item.append(2 if engine == r.engine and only_added and e0 <= i < e1 else 1)
            timed.append(item)
        return {"who": engine, "w": clips.join_hyphen_pieces(timed) if engine == "Whisper" else timed}

    times = lineup.reference_times(lined)
    record = reference_by.reference_line(r.corpus, job["docket"], job.get("term"),
                                         w=clips.timed_reference(ref_words, times, a, b, set(range(w0, w1))))
    short_from, short_to, long_to = round(short_a - a, 2), round(short_b - a, 2), round(b - a, 2)
    views = [{"key": "short", "label": f"{round(short_to - short_from)} seconds", "from": short_from, "to": short_to},
             {"key": "long", "label": f"{round(long_to)} seconds", "from": 0.0, "to": long_to}]
    counts = f"{int(r.n_sub)} substituted, {int(r.n_del)} left out, {int(r.n_ins)} added"
    if r.status == "deleted":
        counts = "the engine wrote none of this sentence"
    card = {
        "id": card_id, "kind": "random", "kindLabel": "Randomly drawn error",
        "title": f"{r.engine}, one sentence: {counts}",
        "where": build_site.card_where(r.corpus, job, start),
        "explanation": "Drawn at random from every sentence where one of the four engines differs from the "
                       "reference. Not picked for being interesting.",
        "notes": [f"Random draw (seed {SEED}), score band {int(r.band)} of {BANDS}",
                  f"the severity model's chance of a serious error: {r.score:.3f}",
                  f"words in the sentence by the scoring rule: {counts}"],
        "said": "Not checked by ear.", "about": "More about this draw",
        "clip": name, "view": "short", "views": views,
        "lines": [build_site.with_normalized(ln) for ln in
                  [record, line(r.engine)] + [line(e) | ({"note": "no error in this sentence"} if e in others_fine else {})
                                              for e in other]],
        "peaks": peaks(path, views),
        "corpus": r.corpus, "part": r.part, "recording": r.recording, "engine": r.engine,
        "start": round(start, 2), "band": int(r.band), "weight": None,
        "at": [round(start - a, 2), round(end - a, 2)],
        "_clip": [round(a, 2), round(b, 2)], "_loud": loud,
    }
    return card, ""


# ---------------------------------------------------------------- build

def existing_cards() -> pd.DataFrame:
    return pd.read_csv(CAPSTONE / "findings" / "site" / "card-ids.csv", dtype={"recording": str})


def build() -> None:
    import lineup
    import severity
    model, chosen = severity.frozen()
    print(f"frozen severity model: {chosen['model']}")
    OUT.mkdir(parents=True, exist_ok=True)
    old = existing_cards()
    rows, skipped, bands, cards = [], [], [], []
    for ci, corpus in enumerate(CORPORA):
        t = scored(corpus, model)
        jobs = {j["docket"]: j for j in lineup.recordings(corpus)}
        print(f"{corpus}: {len(t):,} sentence pairs with an error, {t.recording.nunique()} recordings", flush=True)
        # The random order of every band first, so the draw does not depend on what is stale.
        orders = {band: np.random.default_rng([SEED, ci, band]).permutation(t.index[t.band == band].to_numpy())
                  for band in range(1, BANDS + 1)}
        # Enough of each order to find which engines wrote the same sentence with no error.
        head = pd.concat([t.loc[o[:PER_BAND * 3]] for o in orders.values()])
        fine = fine_engines(corpus, head)
        was = old[old.corpus == corpus]
        for band, order in orders.items():
            pool = t[t.band == band]
            kept = 0
            for place, i in enumerate(order, 1):
                if kept == PER_BAND:
                    break
                r = t.loc[i]
                card_id = f"{corpus}-b{band}-{place:03d}"
                job = jobs.get(r.recording)
                if job is None:
                    skipped.append({"id": card_id, "corpus": corpus, "recording": r.recording, "engine": r.engine,
                                    "sentence": r.sentence, "band": band, "order": place,
                                    "reason": "recording not in today's line-up"})
                    continue
                card, why = make_card(r, job, load_lined(job), fine.get((r.recording, r.sentence), []), card_id)
                if card is None:
                    skipped.append({"id": card_id, "corpus": corpus, "recording": r.recording, "engine": r.engine,
                                    "sentence": r.sentence, "band": band, "order": place, "reason": why})
                    continue
                kept += 1
                near = was[(was.recording == r.recording) & (was.engine == r.engine)
                           & (was.start >= float(r.start) - 1) & (was.start <= float(r.end) + 1)]
                a, b = card.pop("_clip")
                loud = card.pop("_loud")
                card["weight"] = round(len(pool) / PER_BAND, 2)
                cards.append(card)
                rows.append({
                    "id": card_id, "corpus": corpus, "part": r.part, "recording": r.recording, "engine": r.engine,
                    "sentence": r.sentence, "start": round(float(r.start), 2), "end": round(float(r.end), 2),
                    "clip_start": a, "clip_end": b, "score": round(float(r.score), 5), "band": band,
                    "band_pool": len(pool), "band_drawn": PER_BAND, "weight": round(len(pool) / PER_BAND, 2),
                    "seed": SEED, "order_in_band": place, "status": r.status,
                    "n_sub": int(r.n_sub), "n_del": int(r.n_del), "n_ins": int(r.n_ins),
                    "speech_dbfs_before": loud["before"], "gain_db": loud["gain"], "clip_bytes": loud["bytes"],
                    "existing_card": " ".join(near.id), "clip_file": str(AUDIO / card["clip"]).replace("\\", "/"),
                })
                print(f"  {card_id}  {r.recording} {r.engine} {float(r.start):.1f}s", flush=True)
            bands.append({"corpus": corpus, "band": band, "score_low": round(float(pool.score.min()), 5),
                          "score_high": round(float(pool.score.max()), 5), "pool": len(pool), "drawn": kept,
                          "looked_at": place if kept < PER_BAND else place - 1,
                          "weight": round(len(pool) / kept, 2) if kept else None})
        del t
    pd.DataFrame(rows).to_csv(OUT / "B-random-cards-sample.csv", index=False)
    pd.DataFrame(skipped, columns=["id", "corpus", "recording", "engine", "sentence", "band", "order", "reason"]) \
        .to_csv(OUT / "B-random-cards-skipped.csv", index=False)
    pd.DataFrame(bands).to_csv(OUT / "B-random-cards-bands.csv", index=False)
    PAGE_DIR.mkdir(parents=True, exist_ok=True)
    (PAGE_DIR / "cards-data.js").write_text(
        "// Written by tools/overnight2_random_cards.py build. The random cards' words, times and waveforms.\n"
        "const RANDOM_CARDS = " + json.dumps(cards, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    page()
    clips_made = sorted(AUDIO.rglob("*.mp3"))
    print(f"{len(rows)} cards, {len(skipped)} skipped as stale; {len(clips_made)} clips, "
          f"{sum(p.stat().st_size for p in clips_made) / 1e6:.1f} MB under {AUDIO}")


# ---------------------------------------------------------------- the page

PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Random cards (not published)</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible+Next:ital,wght@0,400;0,600;0,700;0,800;1,400&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&display=swap">
<style>
/* Copies of web/widget/tokens.css and tools/site_page/site.css, put in when the page is built. */
/*TOKENS*/
/*SITECSS*/
.pick { display: flex; flex-wrap: wrap; gap: 8px; margin: 14px 0 4px; align-items: center; }
.pick .label { color: var(--muted); font-size: 14px; margin-right: 4px; }
.pick button[aria-pressed="true"] { font-weight: 700; outline: 2px solid var(--ink); }
#count { color: var(--muted); font-size: 14px; }
</style>
</head>
<body>
<div class="wrap">
  <h1 style="margin-top: 18px">Random cards</h1>
  <p class="about">Not published. /*COUNT*/ error sentences drawn at random (seed /*SEED*/) from every sentence where
    Qwen3, Whisper, Parakeet or Nemotron differs from the reference: /*PER*/ from each fifth of the severity
    model's score, in each of the Supreme Court, CORAAL and EdAcc. Nothing was left out for being dull, faint
    or cross-talk. The yellow band and the highlighted reference words are the whole drawn sentence. The list,
    with each card's weight, is in <code>findings/overnight-2/B-random-cards-sample.csv</code>.</p>
  <div class="pick" id="pick-corpus"><span class="label">Data set</span></div>
  <div class="pick" id="pick-band"><span class="label">Score band</span></div>
  <p id="count"></p>
  <div id="norm"></div>
  <div class="cards" id="cards"></div>
  <p><button type="button" class="more-cards" id="more" hidden></button></p>
</div>
<script>
/*LISTEN*/
</script>
<script>
/*COMPARE*/
</script>
<script>
/*CARDS*/
</script>
<script>
/*SITEJS*/
</script>
<script src="cards-data.js"></script>
<script>
// Opened as a file, the clips are read straight from D:; through "serve" they come from audio/.
const AUDIO = location.protocol === "file:" ? "/*AUDIOFILE*/" : "audio/";
const NAMES = /*NAMES*/{};
const STEP = 10;
let corpus = Object.keys(NAMES)[0], band = 0, shown = STEP;
const grid = $("#cards");
function chosen() { return RANDOM_CARDS.filter(c => c.corpus === corpus && (!band || c.band === band)); }
function draw(from) {
  const list = chosen();
  list.slice(from, shown).forEach(c => Cards.failure(grid, { ...c, clip: AUDIO + c.clip,
    where: `${c.where} · card ${c.id} · weight ${c.weight}` }));
  $("#count").textContent = `${Math.min(shown, list.length)} of ${list.length} cards shown, in the order they were drawn within each band.`;
  const more = $("#more"), left = list.length - shown;
  more.hidden = left <= 0;
  more.textContent = `Show ${Math.min(STEP, left)} more`;
}
function reset() { grid.replaceChildren(); shown = STEP; draw(0); }
$("#more").addEventListener("click", () => { const from = shown; shown += STEP; draw(from); });
function buttons(root, options, current, pick) {
  options.forEach(([key, label]) => {
    const b = el("button", { type: "button", class: "btn", "aria-pressed": String(key === current) }, label);
    b.addEventListener("click", () => {
      root.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x === b)));
      pick(key); reset();
    });
    root.append(b);
  });
}
buttons($("#pick-corpus"), Object.entries(NAMES), corpus, k => { corpus = k; });
buttons($("#pick-band"), [[0, "All"], [1, "1 (lowest)"], [2, "2"], [3, "3"], [4, "4"], [5, "5 (highest)"]], band, k => { band = k; });
$("#norm").append(normalizedToggle());
reset();
</script>
</body>
</html>
"""


def page() -> None:
    """index.html: the template above with copies of the site's own card code and styles."""
    data = (PAGE_DIR / "cards-data.js").read_text(encoding="utf-8")
    count = len(re.findall(r'"kind":"random"', data))
    html = PAGE
    for name in ("listen", "compare", "cards"):
        html = html.replace(f"/*{name.upper()}*/", (WIDGETS / f"{name}.js").read_text(encoding="utf-8"))
    site_js = (WIDGETS / "menu.js").read_text(encoding="utf-8") + "\n" + (SITE_PAGE / "site.js").read_text(encoding="utf-8")
    html = (html.replace("/*TOKENS*/", (WIDGETS / "tokens.css").read_text(encoding="utf-8"))
                .replace("/*SITECSS*/", (SITE_PAGE / "site.css").read_text(encoding="utf-8"))
                .replace("/*SITEJS*/", site_js)
                .replace("/*EXPLORERS*/{}", "{}")
                .replace("/*NAMES*/{}", json.dumps(NAMES))
                .replace("/*AUDIOFILE*/", "file:///" + str(AUDIO).replace("\\", "/") + "/")
                .replace("/*COUNT*/", str(count)).replace("/*SEED*/", str(SEED)).replace("/*PER*/", str(PER_BAND)))
    PAGE_DIR.mkdir(parents=True, exist_ok=True)
    (PAGE_DIR / "index.html").write_text(html, encoding="utf-8")
    print(f"{PAGE_DIR / 'index.html'}: {len(html) / 1e3:.0f} KB, {count} cards")


# ---------------------------------------------------------------- serve

def serve(port: int) -> None:
    """The page on this laptop only: / is the page's folder, /audio/ is the clips on D:.
    Answers byte ranges, which a browser needs to start a clip part-way in."""
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import unquote, urlparse

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            name = unquote(urlparse(self.path).path).lstrip("/") or "index.html"
            root, rest = (AUDIO, name[len("audio/"):]) if name.startswith("audio/") else (PAGE_DIR, name)
            path = (root / rest).resolve()
            if not path.is_relative_to(root.resolve()) or not path.is_file():
                body, kind, code = b"not found", "text/plain", 404
            else:
                body, code = path.read_bytes(), 200
                kind = "text/javascript" if path.suffix == ".js" else mimetypes.guess_type(path.name)[0] or "application/octet-stream"
            part = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", "")) if code == 200 else None
            if part and int(part[1]) < len(body):
                first, last = int(part[1]), min(int(part[2] or len(body) - 1), len(body) - 1)
                self.send_response(206)
                self.send_header("Content-Range", f"bytes {first}-{last}/{len(body)}")
                body = body[first:last + 1]
            else:
                self.send_response(code)
            self.send_header("Content-Type", kind + ("; charset=utf-8" if kind.startswith("text/") else ""))
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def handle(self):
            try:
                super().handle()
            except ConnectionError:
                pass

        def log_message(self, *args):
            pass

    print(f"Open http://127.0.0.1:{port}/   (Ctrl+C ends it)", flush=True)
    try:
        ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
    except KeyboardInterrupt:
        pass


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("step", choices=["build", "page", "serve"])
    p.add_argument("--port", type=int, default=PORT)
    a = p.parse_args()
    {"build": build, "page": page, "serve": lambda: serve(a.port)}[a.step]()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
