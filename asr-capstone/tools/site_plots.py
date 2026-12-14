"""The site's charts as data: one small spec per chart, drawn in the browser by web/widget/plot.js.

The question
    Noah, 12 December 2026: the charts should let a reader click a point and land on the right
    audio, say what a point is on hover, rescale when something is filtered out, and be "implemented
    in a way that allows for future data to be added", for more engines or data sets later.

How it works
    Each function below reads a result file under findings/ and returns rows of data and a few
    settings (the form of chart, the axis, what a colour stands for). It draws nothing. The browser
    lays the rows out, so taking an engine or a data set out lays them out again and rescales.

Adding an engine or a data set later
    Nothing here names an engine's place on a chart. The engines and data sets are whatever the
    result files hold, kept to the lists in tools/final_visualizations.py (ENGINES, SETS) and drawn
    in that order. So: add the name and a colour there, make the result files again, rebuild.
    A new engine then has its own bar, dot, line and filter button on every chart whose file has it.
    A chart whose file was made for one analysis (the held-out test, the two human references)
    changes only when that analysis is run again.

How to run (from asr-capstone; no GPU, about a second a chart):
    ..\\.venv\\Scripts\\python.exe tools\\site_plots.py          # lists every chart, its form and rows

A chart whose title is about the Supreme Court opens with only that data set switched on
("start"); the buttons switch the others on.

What it writes
    Nothing. tools/site_charts.py calls spec() for each chart and adds the chart's title and small
    print, which tools/final_visualizations.py works out from the same files.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

import final_visualizations as fv

CAPSTONE = Path(__file__).resolve().parent.parent
ENGINES, SETS, NAME = fv.ENGINES, fv.SETS, fv.SET_NAME
PAGE = {"scotus": "scotus.html", "coraal": "coraal.html", "earnings22": "earnings22.html", "edacc": "edacc.html"}
#: For an engine or a data set that has no colour of its own yet.
SPARE = ["#8a5cf6", "#d9480f", "#0b7285", "#c2255c", "#5c940d", "#495057"]
GO_SET = "Click for this data set's page, with clips to hear"


def engine_colour(name: str) -> str:
    """The site's own colour for an engine (web/widget/tokens.css), else the presentation's, else a spare."""
    key = re.sub(r"^qwen3.*", "qwen3", re.sub(r"[^a-z0-9].*$", "", name.lower()))
    spare = SPARE[(ENGINES.index(name) if name in ENGINES else len(name)) % len(SPARE)]
    return f"var(--{key}, {fv.ENGINE_COLOUR.get(name, spare)})"


def set_colour(corpus: str) -> str:
    return "var(--ink)" if corpus == "scotus" else fv.SET_COLOUR.get(corpus, SPARE[len(corpus) % len(SPARE)])


def engines_in(frame: pd.DataFrame, column: str = "engine") -> list[str]:
    """The engines a table holds, in the site's order."""
    return [e for e in ENGINES if e in set(frame[column])]


def sets_in(frame: pd.DataFrame, column: str = "corpus") -> list[str]:
    return [c for c in SETS if c in set(frame[column])]


_CATALOG: dict[str, dict] = {}


def recording(corpus: str, rec: str) -> dict:
    """What the whole-recording page knows about one recording: its name, a line about it, and
    whether its audio can be played (explorer/<data set>/catalog-public.json)."""
    if corpus not in _CATALOG:
        path = CAPSTONE / "explorer" / corpus / "catalog-public.json"
        if not path.exists():
            path = CAPSTONE / "explorer" / corpus / "catalog.json"
        rows = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        _CATALOG[corpus] = {str(r["id"]): r for r in rows}
    return _CATALOG[corpus].get(str(rec), {})


class Recs:
    """The recordings a chart's dots stand for, said once and pointed to by each row."""

    def __init__(self):
        self.rows, self.at = [], {}

    def of(self, corpus: str, rec, more: str = "") -> int:
        key = (corpus, str(rec))
        if key not in self.at:
            r = recording(corpus, rec)
            self.at[key] = len(self.rows)
            self.rows.append([corpus, str(rec), r.get("title") or str(rec), r.get("sub") or NAME[corpus], 1 if r.get("audio") else 0, more])
        return self.at[key]


def pc(v: float, d: int = 1) -> str:
    return f"{v:.{d}f}%"


# ---------------------------------------------------------------- the charts

def p01():
    r = fv.rd("recordings.csv")
    one = r[r.engine == engines_in(r)[0]]
    rows = []
    for c in sets_in(one):
        g = one[one.corpus == c]
        rows.append({"c": NAME[c], "s": NAME[c], "d": NAME[c], "y": g.minutes.sum() / 60,
                     "tip": [f"{len(g)} recordings", f"{g.reference_words.sum() / 1e6:.2f} million words of human transcript", fv.SET_KIND.get(c, "")],
                     "href": PAGE.get(c), "go": GO_SET})
    return {"form": "bars", "rows": rows, "value": {"label": "Hours of audio", "digits": 0, "suffix": " hours"}}


def p02():
    b = fv.rd("overnight-2/C-wer-switches.csv")
    b = b[b.rule == "benchmark"]
    rows = []
    for c in sets_in(b):
        g = b[b.corpus == c]
        for e in engines_in(g):
            r = g[g.engine == e].iloc[0]
            rows.append({"f": NAME[c], "c": e, "s": e, "e": e, "d": NAME[c], "y": float(r.wer_pooled), "best": bool(r.wer_pooled == g[g.engine.isin(ENGINES)].wer_pooled.min()),
                         "tip": [f"{int(r.errors):,} word errors in {int(r.reference_words):,} words", f"{int(r.recordings)} recordings"],
                         "href": PAGE.get(c), "go": GO_SET})
    return {"form": "bars", "rows": rows, "value": {"label": "Word error rate (WER)", "suffix": "%", "digits": 2}}


def p04():
    r = fv.rd("recordings.csv")
    recs, rows = Recs(), []
    for c in sets_in(r):
        for e in engines_in(r[r.corpus == c]):
            for q in r[(r.corpus == c) & (r.engine == e)].itertuples():
                rows.append({"f": NAME[c], "c": e, "s": e, "e": e, "d": NAME[c], "y": float(q.error_rate),
                             "r": recs.of(c, q.recording, f"{q.minutes:.0f} minutes, {int(q.reference_words):,} words")})
    return {"form": "dots", "rows": rows, "recs": recs.rows, "medians": True, "height": 470,
            "swap": [("The black bar, and the figure under each engine's name, is the middle recording (the median). The number of recordings is in brackets.",
                      "The dark bar, and the figure under each engine's name, is the middle recording (the median).")],
            "value": {"label": "Word error rate (WER) of each recording", "suffix": "%", "digits": 1, "cap": 40}}


def p05():
    p = fv.rd("accuracy-bars/per-recording.csv")
    # Three engines, as on the PNG: this file is from 2 December, before Nemotron's repair.
    p = p[(p.corpus == "scotus") & p.engine.isin(["Qwen3", "Parakeet", "Whisper"])]
    recs, rows = Recs(), []
    for rule, col in (("Benchmark rule: capitals, punctuation and fillers ignored", "benchmark"), ("Scored exactly as the record is written", "verbatim")):
        for e in engines_in(p):
            for q in p[p.engine == e].itertuples():
                rows.append({"f": rule, "c": e, "s": e, "e": e, "y": float(getattr(q, col)),
                             "r": recs.of("scotus", q.recording, f"{q.minutes:.0f} minutes, {int(q.reference_words):,} words")})
    return {"form": "dots", "rows": rows, "recs": recs.rows, "medians": True, "height": 470, "refs": [{"v": 95, "label": "95% accurate"}],
            "swap": [("Solid dots: the benchmark rule", "Left: the benchmark rule"), ("Hollow dots: every word", "Right: every word")],
            "value": {"label": "Accuracy of the transcript of one argument", "suffix": "%", "digits": 1, "zero": False}}


def p06():
    a = fv.rd("overnight-2/A-regression.csv")
    a = a[(a["sample"] == "all seconds") & (a.engine == "4 engines")]
    rows = []
    for c in [c for c in sets_in(a) if c != "scotus"]:
        for model, v in (("raw (data set + engine)", "raw"), ("quality + turn-taking", "adj")):
            r = a[(a.model == model) & (a.corpus == c)].iloc[0]
            rows.append({"c": NAME[c], "g": v, "v": v, "s": NAME[c], "d": NAME[c], "y": float(r.rate_ratio_vs_scotus), "lo": float(r.ratio_lo), "hi": float(r.ratio_hi),
                         "tip": [f"{int(r.errors):,} errors in {int(r.ref_tokens):,} words, {int(r.recordings)} recordings"], "href": PAGE.get(c), "go": GO_SET})
    return {"form": "ranges", "rows": rows, "refs": [{"v": 1, "label": "the same as the Supreme Court"}],
            "variants": {"raw": {"label": "as measured", "style": "hollow"}, "adj": {"label": "measured audio quality held equal", "style": "solid"}},
            "key": [{"label": "as measured", "style": "hollow", "kind": "dot"}, {"label": "measured audio quality held equal", "kind": "dot"}],
            "value": {"label": "Error rate as a multiple of the Supreme Court's", "suffix": "×", "digits": 2}}


def p07():
    a = fv.rd("overnight-2/A-matched.csv")
    a = a[(a.subset == "all seconds") & (a.measure == "snr") & (a.engine == "4 engines")]
    rows = [{"c": b, "s": NAME[c], "d": NAME[c], "y": float(q.wer_pct), "tip": [f"{int(q.errors):,} errors in {int(q.ref_tokens):,} words"], "href": "audio.html", "go": "Click for where in the audio the errors are"}
            for c in sets_in(a) for b in fv.SNR_BANDS for q in a[(a.corpus == c) & (a.band == b)].itertuples()]
    return {"form": "lines", "rows": rows, "cats": fv.SNR_BANDS, "xLabel": "Signal-to-noise ratio of the second of audio, in decibels (noisy on the left, clean on the right)",
            "value": {"label": "Word error rate (WER)", "suffix": "%", "digits": 1}}


def p08():
    s = fv.rd("overnight-2/A-support.csv")
    s = s[s.measure == "snr"]
    bands = fv.SNR_BANDS + ["no SNR (no agreed speech)"]
    short = dict(zip(bands, ["under 5", "5 to 10", "10 to 15", "15 to 20", "20 to 25", "25 to 30", "30 (the cap)", "none"]))
    rows = [{"f": NAME[c], "c": short[b], "s": NAME[c], "d": NAME[c], "y": float(q.share_of_ref_tokens_pct), "tip": [f"{int(q.ref_tokens):,} words"]}
            for c in sets_in(s) for b in bands for q in s[(s.corpus == c) & (s.band == b)].itertuples()]
    return {"form": "bars", "rows": rows, "cats": list(short.values()), "xLabel": "Signal-to-noise band (decibels)",
            "value": {"label": "Share of the data set's words", "suffix": "%", "digits": 1}}


def _turns():
    a = fv.rd("audio-conditions/adjusted.csv")
    return a[(a.model == "data set") & (a.engine == "4 engines")]


STATE = {"speaker change only": "A speaker change, no overlap", "overlap only": "Overlap, no speaker change",
         "overlap and speaker change": "Overlap and a speaker change", "one speaker, no change": "One speaker, no change"}
GO_AUDIO = "Click for where in the audio the errors are"


def p09():
    t = _turns()
    t = t[(t.corpus == "scotus") & (t.term == "turns")].set_index("level")
    rows = [{"c": STATE["one speaker, no change"], "s": "Supreme Court", "y": float(t.raw_wer_without.iloc[0]), "href": "audio.html", "go": GO_AUDIO}]
    for lev in ("speaker change only", "overlap only", "overlap and speaker change"):
        rows.append({"c": STATE[lev], "s": "Supreme Court", "y": float(t.raw_wer_with[lev]), "tip": [f"{int(t.ref_tokens_with[lev]):,} words spoken in seconds like this"],
                     "href": "audio.html", "go": GO_AUDIO})
    return {"form": "bars", "rows": rows, "value": {"label": "Word error rate (WER)", "suffix": "%", "digits": 1}}


def p10():
    e = fv.rd("audio-conditions/error-shares.csv")
    e = e[e.split.str.startswith("four kinds")]
    kinds = [("clean", "Clean: one speaker, nothing flagged", "#b6bfcd", False), ("other flagged", "Other flag (noise, music, poor quality)", "#00b894", False),
             ("speaker change", "The speaker changes", "#257de0", True), ("overlap", "Two people talking at once", "#f47230", True)]
    rows = []
    for c in sets_in(e):
        g = e[e.corpus == c].set_index("seconds")
        for cat, col in (("words", "share_of_words_pct"), ("errors", "share_of_errors_pct")):
            for k, label, _, dark in kinds:
                rows.append({"c": f"{NAME[c]}: {cat}", "s": label, "d": NAME[c], "y": float(g[col][k]), "dark": dark, "n": f"{NAME[c]} · {cat} · {label}",
                             "tip": [f"Word error rate in these seconds: {g.wer[k]:.1f}%"], "href": "audio.html", "go": GO_AUDIO})
    return {"form": "stack", "rows": rows, "order": [k[1] for k in kinds], "colours": {k[1]: k[2] for k in kinds},
            "key": [{"label": k[1], "c": k[2]} for k in kinds], "value": {"suffix": "%", "digits": 1, "fixed": [0, 100]}, "start": {"d": ["Supreme Court"]}}


def p11():
    v = fv.rd("audio-conditions/heldout/verdicts.csv").iloc[:8]
    names = ["Overlap, no speaker change", "Overlap and a speaker change", "A speaker change, no overlap", "Low signal-to-noise ratio",
             "A justice speaking (against an advocate)", "\"Poor quality\" label", "Fast speech", "Slow speech"]
    rows = []
    for name, r in zip(names, v.itertuples()):
        rows.append({"c": name, "g": "a", "v": "a", "s": "Supreme Court", "y": float(r.original), "lo": float(r.original_lo), "hi": float(r.original_hi),
                     "tip": ["The arguments the findings came from"], "href": "audio.html", "go": GO_AUDIO})
        rows.append({"c": name, "g": "b", "v": "b", "s": "Supreme Court", "y": float(r.heldout), "lo": float(r.heldout_lo), "hi": float(r.heldout_hi),
                     "tip": [f"{int(r.heldout_recordings)} arguments from two terms kept aside", f"Verdict: {r.verdict}"], "href": "audio.html", "go": GO_AUDIO})
    return {"form": "ranges", "rows": rows, "refs": [{"v": 1, "label": "no difference"}],
            "variants": {"a": {"label": "the original arguments", "style": "solid"}, "b": {"label": "two held-out terms", "style": "hollow"}},
            "key": [{"label": "the original arguments", "kind": "dot"}, {"label": "two held-out terms", "style": "hollow", "kind": "dot"}],
            "value": {"label": "Error rate with the condition, as a multiple of the rate without it (a ratio scale)", "suffix": "×", "digits": 2, "log": True,
                      "ticks": [0.75, 1, 1.5, 2, 3, 4, 6, 8]}}


def p12():
    a = fv.rd("audio-conditions/adjusted.csv")
    a = a[(a.model == "engine") & (a.corpus == "scotus") & (a.term == "turns") & (a.level == "overlap only")]
    rows = []
    for e in engines_in(a):
        r = a[a.engine == e].iloc[0]
        rows.append({"c": e, "g": "one", "v": "one", "s": e, "e": e, "y": float(r.raw_wer_without), "href": "audio.html", "go": GO_AUDIO})
        rows.append({"c": e, "g": "over", "v": "over", "s": e, "e": e, "y": float(r.raw_wer_with), "href": "audio.html", "go": GO_AUDIO,
                     "tip": [f"{r.rate_ratio:.1f} times higher with the other conditions held equal (95% range {r.ratio_lo:.1f} to {r.ratio_hi:.1f})",
                             f"{int(r.ref_tokens_with):,} words in overlap"]})
    return {"form": "bars", "rows": rows, "variants": {"one": {"label": "one speaker", "style": "pale"}, "over": {"label": "overlap", "style": "solid"}},
            "key": [{"label": "one speaker", "style": "pale"}, {"label": "two people talking at once"}],
            "swap": [("Left: word error rate (WER) where one person speaks (pale) and where two people overlap (solid). Right: how many times higher the error rate is in overlap, "
                      "other labelled conditions held equal, with 95% ranges.",
                      "Word error rate (WER) where one person speaks (pale) and where two people overlap (solid). Point at a solid bar for how many times higher the error rate "
                      "is in overlap with the other labelled conditions held equal, and its 95% range.")],
            "value": {"label": "Word error rate (WER)", "suffix": "%", "digits": 1}}


def p13():
    a = _turns()
    a = a[a.term == "turns"]
    rows = []
    for c in sets_in(a):
        for lev, v in (("overlap only", "over"), ("speaker change only", "change")):
            g = a[(a.corpus == c) & (a.level == lev)]
            if len(g):
                r = g.iloc[0]
                rows.append({"c": NAME[c], "g": v, "v": v, "s": NAME[c], "d": NAME[c], "y": float(r.rate_ratio), "lo": float(r.ratio_lo), "hi": float(r.ratio_hi),
                             "tip": [f"{r.raw_wer_with:.0f}% of words differ from the human transcript, against {r.raw_wer_without:.0f}% with one speaker"], "href": "audio.html", "go": GO_AUDIO})
    return {"form": "ranges", "rows": rows, "refs": [{"v": 1, "label": "no difference"}],
            "variants": {"over": {"label": "overlapping speech", "style": "solid"}, "change": {"label": "a speaker change, no overlap", "style": "hollow"}},
            "key": [{"label": "overlapping speech", "kind": "dot"}, {"label": "a speaker change, no overlap", "style": "hollow", "kind": "dot"}],
            "value": {"label": "Error rate as a multiple of the one-speaker rate in the same data set", "suffix": "×", "digits": 1}}


def p14():
    d = fv.rd("audio-conditions/dose-response.csv")
    d = d[d.score.str.startswith("overlap probability")]
    band = lambda q: f"{q['from']:g} to {q['to']:g}"
    cats = [band(q) for _, q in d[d.corpus == "scotus"].iterrows()]
    rows = [{"c": band(q), "s": NAME[c], "d": NAME[c], "y": float(q.wer), "tip": [f"{int(q.ref_tokens):,} words"], "href": "audio.html", "go": GO_AUDIO}
            for c in sets_in(d) for _, q in d[d.corpus == c].iterrows()]
    return {"form": "lines", "rows": rows, "cats": cats, "xLabel": "The overlap detector's score for the second",
            "value": {"label": "Word error rate (WER)", "suffix": "%", "digits": 1}}


def p15():
    t = fv.rd("overnight-audit/01-overlap-timing-checks.csv")
    t = t[(t.check == "distance") & (t.corpus == "scotus") & (t.measure == "errors per 100 reference tokens")]
    nice = {"0 (overlap)": "In the overlap", "1": "1 second away", "2": "2 seconds away"}
    rows = [{"c": nice.get(q.group.split(": ")[1], q.group.split(": ")[1] + " seconds away"), "s": "Supreme Court", "y": float(q.value),
             "tip": [f"{int(q.n):,} words"] if pd.notna(q.n) else [], "href": "audio.html", "go": GO_AUDIO} for q in t.itertuples()]
    return {"form": "bars", "rows": rows, "value": {"label": "Word error rate (WER)", "suffix": "%", "digits": 1}}


def p16():
    t = fv.rd("overnight-audit/01-overlap-snr-interaction.csv")
    t = t[(t.corpus == "scotus") & (t.what == "raw")]
    rows = []
    for state, name in STATE.items():
        for snr, v in (("ordinary SNR", "calm"), ("low or very low SNR", "noisy")):
            g = t[t.term == f"{state}; {snr}"]
            if len(g):
                rows.append({"c": name, "g": v, "v": v, "s": "Supreme Court", "y": float(g.raw_wer.iloc[0]), "tip": [f"{int(g.ref_tokens.iloc[0]):,} words"],
                             "href": "audio.html", "go": GO_AUDIO})
    order = ["One speaker, no change", "A speaker change, no overlap", "Overlap, no speaker change", "Overlap and a speaker change"]
    return {"form": "bars", "rows": rows, "cats": order,
            "variants": {"calm": {"label": "ordinary signal-to-noise ratio", "style": "pale"}, "noisy": {"label": "low signal-to-noise ratio (noisy)", "style": "solid"}},
            "key": [{"label": "ordinary signal-to-noise ratio", "style": "pale"}, {"label": "low signal-to-noise ratio (noisy)"}],
            "value": {"label": "Word error rate (WER)", "suffix": "%", "digits": 1}}


def _by_engine_and_set(frame, pairs, tip=None):
    """Bars for each engine in each data set, one bar per (column, variant) pair."""
    rows = []
    for c in sets_in(frame):
        for e in engines_in(frame[frame.corpus == c]):
            r = frame[(frame.corpus == c) & (frame.engine == e)].iloc[0]
            for col, v in pairs:
                rows.append({"f": NAME[c], "c": e, "g": v, "v": v, "s": e, "e": e, "d": NAME[c], "y": float(r[col]),
                             "tip": tip(r, v) if tip else [], "href": PAGE.get(c), "go": GO_SET})
    return rows


def p17():
    d = fv.rd("audio-conditions/clean-audio.csv")
    rows = _by_engine_and_set(d, [("wer_clean", "clean"), ("wer_all", "all")], lambda r, v: [f"Clean seconds hold {r.clean_share_of_words_pct:.0f}% of the words"])
    return {"form": "bars", "rows": rows, "variants": {"clean": {"label": "clean seconds only", "style": "solid"}, "all": {"label": "all audio", "style": "pale"}},
            "key": [{"label": "clean seconds only"}, {"label": "all audio", "style": "pale"}],
            "swap": [("Bars, with the figure in percent: word error rate", "Solid bars: word error rate"), ("Black line: the same engine", "Pale bars: the same engine")], "value": {"label": "Word error rate (WER)", "suffix": "%", "digits": 1}}


def p18():
    d = fv.rd("audio-conditions/insertions-by-speech.csv")
    rows = []
    for c in sets_in(d):
        for e in engines_in(d[d.corpus == c]):
            for start, v in (("speech (", "speech"), ("no speech", "silence")):
                g = d[(d.corpus == c) & (d.engine == e) & d.seconds.str.startswith(start)]
                if len(g):
                    r = g.iloc[0]
                    rows.append({"f": NAME[c], "c": e, "g": v, "v": v, "s": e, "e": e, "d": NAME[c], "y": float(r.inserted_per_minute),
                                 "tip": [f"{int(r.inserted_tokens):,} added words in {r.hours:.0f} hours"], "href": PAGE.get(c), "go": GO_SET})
    return {"form": "bars", "rows": rows, "variants": {"speech": {"label": "someone is speaking", "style": "pale"}, "silence": {"label": "nobody is speaking", "style": "solid"}},
            "key": [{"label": "someone is speaking", "style": "pale"}, {"label": "nobody is speaking"}], "value": {"label": "Added words per minute of audio", "digits": 2}}


LEVELS = [("0  nothing a reader would care about", "#dfe3ea", False), ("1  a slip a reader would read past", "#b9c0cc", False), ("2  a wrong detail", "#8a93a3", True),
          ("3  a wrong fact", "#4d5669", True), ("4  reverses or loses the point", "#14213d", True)]
GO_SEVERITY = "Click for how serious the errors are"


def _profile():
    p = fv.rd("severity/judged-profile-v2.csv")
    return p[(p["sample"] == "both draws") & (p.engine == "all")].set_index("corpus")


def p19():
    p = _profile()
    rows = []
    for c in ["all"] + [c for c in SETS if c in p.index]:
        name = "All four data sets" if c == "all" else NAME[c]
        for i, (label, _, dark) in enumerate(LEVELS):
            rows.append({"c": name, "s": label, "y": 100 * float(p.loc[c, f"share_{i}"]), "dark": dark, "n": f"{name} · level {label}",
                         "tip": [f"95% range {100 * p.loc[c, f'share_{i}_lo']:.1f}% to {100 * p.loc[c, f'share_{i}_hi']:.1f}%", f"{int(p.loc[c, 'sentences']):,} sentences rated"],
                         "href": "severity.html", "go": GO_SEVERITY} | ({} if c == "all" else {"d": NAME[c]}))
    return {"form": "stack", "rows": rows, "order": [k[0] for k in LEVELS], "colours": {k[0]: k[1] for k in LEVELS},
            "key": [{"label": k[0], "c": k[1]} for k in LEVELS], "value": {"suffix": "%", "digits": 1, "fixed": [0, 100]},
            "sub": "Sentences that have at least one error, by how serious the judge rated the change in meaning, from level 0 to level 4. The next chart gives the share rated serious."}


def p19s():
    p = _profile()
    rows = []
    for c in ["all"] + [c for c in SETS if c in p.index]:
        name = "All four data sets" if c == "all" else NAME[c]
        rows.append({"c": name, "s": name, "y": 100 * float(p.loc[c, "share_serious"]), "lo": 100 * float(p.loc[c, "share_serious_lo"]), "hi": 100 * float(p.loc[c, "share_serious_hi"]),
                     "tip": [f"{int(p.loc[c, 'serious_sentences_judged'])} of {int(p.loc[c, 'sentences']):,} rated sentences, weighted back to all error sentences"],
                     "href": "severity.html", "go": GO_SEVERITY} | ({} if c == "all" else {"d": NAME[c]}))
    a = p.loc["all"]
    return {"form": "ranges", "rows": rows, "colours": {"All four data sets": "var(--muted)"}, "value": {"label": "Share of error sentences rated serious (level 3 or 4)", "suffix": "%", "digits": 1},
            "title": f"About {100 * a.share_serious:.0f} in 100 error sentences are rated serious, by an AI judge's standard, in every data set",
            "sub": "The share of sentences with an error that the judge rated level 3 or 4 (a wrong fact, or the point reversed or lost), with 95% ranges.",
            "note": f"Counted: a random sample of {int(a.sentences):,} error sentences from {int(a.recordings)} recordings, weighted back to all error sentences. Judged by Claude Sonnet 5.5 "
                    "reading the two versions of the sentence as text; it did not hear the audio. This is the judge's standard: the author, rating a small set of the same sentences, "
                    "called many more serious.",
            "source": "findings/severity/judged-profile-v2.csv (both draws, all engines)"}


def p20():
    d = fv.rd("followup-11dec/engine-per-hour.csv")
    k = "severity 3 or 4, per hour"
    rows = []
    for c in sets_in(d):
        for e in engines_in(d[d.corpus == c]):
            r = d[(d.corpus == c) & (d.engine == e)].iloc[0]
            rows.append({"f": NAME[c], "c": e, "s": e, "e": e, "d": NAME[c], "y": float(r[k]), "lo": float(r[k + " lo"]), "hi": float(r[k + " hi"]),
                         "tip": [f"{int(r.serious_sentences_judged)} of {int(r.sentences):,} rated sentences were serious", f"{r.error_sentences_per_hour:.0f} sentences with an error in an hour"],
                         "href": "severity.html", "go": GO_SEVERITY})
    return {"form": "bars", "rows": rows, "value": {"label": "Serious errors per hour of audio", "digits": 1}}


def p21():
    d = fv.rd("audio-conditions/serious-by-audio.csv")
    d = d[d.what.str.startswith("judged") & (d.corpus == "all")].set_index("kind")
    names = {"clean": "Clean audio, one speaker", "speaker change": "A speaker change", "overlap": "Overlapping speech", "other flagged": "Other flagged audio"}
    rows = [{"c": names[k], "s": "all", "y": float(d.serious_pct_of_error_sentences[k]), "lo": float(d.serious_pct_lo[k]), "hi": float(d.serious_pct_hi[k]),
             "tip": [f"{int(d.rated_serious[k])} serious of {int(d.sentences[k]):,} rated sentences"], "href": "severity.html", "go": GO_SEVERITY} for k in names if k in d.index]
    return {"form": "ranges", "rows": rows, "colours": {"all": "var(--accent)"}, "value": {"label": "Share of error sentences rated serious", "suffix": "%", "digits": 1}}


def p22():
    e = fv.rd("overnight-2/E-weighted-serious.csv")
    e = e[(e.scope == "all four data sets") & (e.weighting == "product of the two sampling steps") & e.figure.str.endswith(": serious share")]
    e = e.set_index(e.figure.str.split(":").str[0])
    who = [("Noah", "The author (a court reporter)"), ("Sonnet", "Claude Sonnet 5.5 (AI judge)"), ("Qwen", "Qwen 3.8 27B (AI judge)")]
    rows = [{"c": lab, "s": "author" if k == "Noah" else "judge", "y": 100 * float(e.value[k]), "lo": 100 * float(e.low[k]), "hi": 100 * float(e.high[k]),
             "tip": [f"{e.serious_sentences[k]:.0f} of the {int(e.sentences[k])} sentences rated serious, before weighting"], "href": "severity.html", "go": GO_SEVERITY}
            for k, lab in who if k in e.index]
    return {"form": "ranges", "rows": rows, "colours": {"author": "var(--ink)", "judge": "var(--muted)"},
            "value": {"label": "Share of all error sentences rated serious, weighted", "suffix": "%", "digits": 1}}


def p23():
    q = fv.rd("overnight-audit/06-auc.csv")
    q = q[q["sample"].str.startswith("first draw") & (q.task == "level 3 or 4 from all others")]
    wer = "word error rate of the sentence (wrong words / reference words)"
    want = [("The sentence's own error rate, all error sentences", "all judged error sentences", wer, "rate"),
            ("The sentence's own error rate, sentences of 4 or more words", "4 or more reference words", wer, "rate"),
            ("The plain count of wrong words, all error sentences", "all judged error sentences", "count of wrong words", "count"),
            ("The plain count of wrong words, sentences of 4 or more words", "4 or more reference words", "count of wrong words", "count")]
    rows = []
    for lab, s, sc, colour in want:
        r = q[(q.sentences == s) & (q.score == sc)].iloc[0]
        row = {"c": lab, "s": colour, "y": float(r.auc_weighted), "tip": [f"{int(r.n):,} sentences"], "href": "severity.html", "go": GO_SEVERITY}
        if pd.notna(r.weighted_lo):
            row |= {"lo": float(r.weighted_lo), "hi": float(r.weighted_hi)}
        rows.append(row)
    return {"form": "ranges", "rows": rows, "colours": {"rate": "var(--ink)", "count": "var(--muted)"}, "refs": [{"v": 0.5, "label": "a coin toss"}],
            "value": {"label": "How well the score picks out the serious sentences (0.5 is a coin toss, 1 is perfect)", "digits": 2, "fixed": [0, 1]}}


def p24():
    q = fv.rd("overnight-audit/06-auc-by-length.csv")
    q = q[q["sample"].str.startswith("first draw") & (q["reference words"] != "pairs within the same bin only")]
    bins = ["1 to 3", "4 to 7", "8 to 15", "16 to 30", "31 or more"]
    rows = []
    for start, lab in (("word error rate", "The sentence's own error rate"), ("count of wrong words", "The count of wrong words")):
        for b in bins:
            g = q[q.score.str.startswith(start) & (q["reference words"] == b)]
            if len(g):
                rows.append({"c": b, "s": lab, "y": float(g.auc_weighted.iloc[0]), "tip": [f"{int(g.n.iloc[0]):,} sentences, {int(g['serious judged'].iloc[0])} of them serious"],
                             "href": "severity.html", "go": GO_SEVERITY})
    return {"form": "lines", "rows": rows, "cats": bins, "xLabel": "Words in the sentence, in the human transcript", "refs": [{"v": 0.5, "label": "a coin toss"}],
            "colours": {"The sentence's own error rate": "var(--ink)", "The count of wrong words": "var(--muted)"},
            "key": [{"label": "The sentence's own error rate", "c": "var(--ink)", "kind": "line"}, {"label": "The count of wrong words", "c": "var(--muted)", "kind": "line"}],
            "swap": [("error rate (black)", "error rate (dark)")],
            "value": {"label": "How well the score picks out the serious sentences", "digits": 2, "fixed": [0, 1]}}


RULES = [("benchmark", "Benchmark rule"), ("no_contractions", "Contractions left as written"), ("fillers_kept", "Fillers such as \"uh\" counted"),
         ("ncra", "Rule built from the court reporters' grading guide")]


def _rules() -> pd.DataFrame:
    c = fv.rd("overnight-2/C-wer-switches.csv")
    d = fv.rd("overnight-2/D-wer-by-rule.csv")
    return pd.concat([c[c.rule != "ncra"], d[d.rule == "ncra"]], ignore_index=True)


def p25():
    t = _rules()
    rows = []
    for c in sets_in(t):
        for e in engines_in(t[t.corpus == c]):
            for rule, lab in RULES:
                g = t[(t.corpus == c) & (t.engine == e) & (t.rule == rule)]
                if len(g):
                    rows.append({"f": NAME[c], "c": lab, "s": e, "e": e, "d": NAME[c], "y": float(g.wer_pooled.iloc[0]),
                                 "tip": [f"{int(g.errors.iloc[0]):,} errors in {int(g.reference_words.iloc[0]):,} words"], "href": "normalizer.html", "go": "Click for the scoring rule, with examples to hear"})
    return {"form": "lines", "rows": rows, "cats": [r[1] for r in RULES], "value": {"label": "Word error rate (WER)", "suffix": "%", "digits": 2, "zero": False},
            "start": {"d": ["Supreme Court"]}}


def p26():
    d = fv.rd("overnight-2/D-wer-by-rule.csv")
    w = d.pivot_table(index=["corpus", "engine"], columns="rule", values="wer_pooled").reset_index()
    rows = _by_engine_and_set(w, [("benchmark", "bench"), ("ncra", "ncra")])
    return {"form": "bars", "rows": rows, "variants": {"bench": {"label": "benchmark rule", "style": "solid"}, "ncra": {"label": "reporters' guide rule", "style": "pale"}},
            "key": [{"label": "benchmark rule"}, {"label": "rule built from the court reporters' grading guide", "style": "pale"}],
            "value": {"label": "Word error rate (WER)", "suffix": "%", "digits": 2}}


def _passes(bar: int | None = 95) -> list[dict]:
    """For each data set, engine and rule: the share of recordings at least `bar` accurate (every bar from 90 to 99 when None)."""
    p = fv.rd("overnight-2/D-wer-per-recording.csv")
    rows = []
    for c in sets_in(p):
        for e in engines_in(p[p.corpus == c]):
            g = p[(p.corpus == c) & (p.engine == e)]
            for rule, v in (("benchmark", "bench"), ("ncra", "ncra")):
                acc = 100 - 100 * g[f"{rule}_errors"] / g[f"{rule}_words"]
                for t in ([bar] if bar else range(90, 100)):
                    n = int((acc >= t).sum())
                    rows.append({"f": NAME[c], "c": e if bar else f"{t}%", "g": v, "v": v, "s": e, "e": e, "d": NAME[c], "y": 100 * n / len(g),
                                 "tip": [f"{n} of {len(g)} recordings are at least {t}% accurate"], "href": "finding-accuracy-bar.html", "go": "Click for the finding this belongs to"})
    return rows


BAR_VARIANTS = {"bench": {"label": "benchmark rule", "style": "solid"}, "ncra": {"label": "reporters' guide rule", "style": "pale"}}


def p27():
    return {"form": "bars", "rows": _passes(95), "variants": BAR_VARIANTS,
            "key": [{"label": "benchmark rule"}, {"label": "rule built from the court reporters' grading guide", "style": "pale"}],
            "value": {"label": "Share of recordings that reach 95% accuracy", "suffix": "%", "digits": 0, "fixed": [0, 100]}, "start": {"d": ["Supreme Court"]}}


def px3():
    return {"form": "lines", "rows": _passes(None), "cats": [f"{t}%" for t in range(90, 100)],
            "variants": {"bench": {"label": "benchmark rule", "style": "solid"}, "ncra": {"label": "reporters' guide rule", "style": "hollow"}},
            "key": [{"label": "benchmark rule", "kind": "line"}, {"label": "rule built from the court reporters' grading guide", "kind": "line", "style": "dash"}],
            "xLabel": "The bar: accuracy of the transcript of one recording, at least",
            "value": {"label": "Share of recordings that reach the bar", "suffix": "%", "digits": 0, "fixed": [0, 100]}, "start": {"d": ["Supreme Court"]}}


def p28():
    t = fv.rd("followup-11dec/earnings22-two-references.csv")
    rows = [{"c": lab, "s": e, "e": e, "y": float(g.error_rate.iloc[0]), "tip": [f"{int(g.calls.iloc[0])} earnings calls"], "href": "earnings22.html", "go": "Click for the Earnings-22 page"}
            for e in engines_in(t, "who") for ref, lab in (("verbatim", "Against the word-for-word human transcript"), ("clean", "Against the tidied human transcript"))
            for g in [t[(t.who == e) & (t.reference == ref)]] if len(g)]
    both = t[(t.who == "Clean transcriber") & (t.reference == "verbatim")]
    refs = [{"v": float(both.error_rate.iloc[0]), "label": "the two human transcripts against each other"}] if len(both) else []
    return {"form": "lines", "rows": rows, "refs": refs, "swap": [("(the black line)", "(the line across the chart)")],
            "value": {"label": "Word error rate (WER)", "suffix": "%", "digits": 2, "zero": False}}


def p29():
    p = fv.rd("accuracy-bars/per-recording.csv")
    p = p[(p.corpus == "scotus") & p.engine.isin(["Qwen3", "Whisper"])]
    w = p.pivot(index="recording", columns="engine", values=["benchmark", "verbatim"])
    recs, rows = Recs(), []
    for rec in w.index:
        x = float(w["benchmark"]["Qwen3"][rec] - w["benchmark"]["Whisper"][rec])
        y = float(w["verbatim"]["Qwen3"][rec] - w["verbatim"]["Whisper"][rec])
        flip = (x > 0) != (y > 0)
        rows.append({"s": "The winner changes with the rule" if flip else "The same engine wins under both rules", "x": x, "y": y, "r": recs.of("scotus", rec),
                     "tip": [f"Benchmark rule: Qwen3 {w['benchmark']['Qwen3'][rec]:.1f}% accurate, Whisper {w['benchmark']['Whisper'][rec]:.1f}%",
                             f"As written: Qwen3 {w['verbatim']['Qwen3'][rec]:.1f}%, Whisper {w['verbatim']['Whisper'][rec]:.1f}%"]})
    cols = {"The winner changes with the rule": "var(--ink)", "The same engine wins under both rules": "var(--faint, #9aa3b2)"}
    return {"form": "scatter", "rows": rows, "recs": recs.rows, "cross": True, "colours": cols, "key": [{"label": k, "c": v, "kind": "dot"} for k, v in cols.items()],
            "xaxis": {"label": "Qwen3's lead over Whisper under the benchmark rule (points of accuracy)", "digits": 2, "symmetric": True, "zero": False},
            "value": {"label": "Qwen3's lead scored as written", "digits": 2, "symmetric": True, "zero": False}, "height": 520}


def p30():
    r = fv.rd("overnight-audit/05-reversals-recount.csv")
    names = {NAME[c]: c for c in SETS}
    rows = []
    for name in [n for n in names if n in set(r.data_set)]:
        for e in engines_in(r[r.data_set == name]):
            q = r[(r.data_set == name) & (r.engine == e)].iloc[0]
            rows.append({"f": name, "c": e, "s": e, "e": e, "d": name, "y": float(q.opposite),
                         "tip": [f"{q.per_hour:.2f} an hour of audio", f"{int(q.opposite_severity_3_4)} of them rated serious (3 or 4 of 4)", "Found by the searches and confirmed from text by an AI judge"],
                         "href": PAGE[names[name]] + "#opposite", "go": "Click to hear reversals of meaning from this data set"})
    return {"form": "bars", "rows": rows, "value": {"label": "Places where the engine's version says the opposite", "digits": 0}, "start": {"d": ["Supreme Court"]}}


def p31():
    t = fv.rd("overnight-audit/04-legal-term-rates.csv")
    rows = []
    for e in engines_in(t):
        r = t[t.engine == e].iloc[0]
        rows.append({"c": e, "g": "word", "v": "word", "s": e, "e": e, "y": float(r.content_pct), "href": "scotus.html", "go": GO_SET})
        rows.append({"c": e, "g": "legal", "v": "legal", "s": e, "e": e, "y": float(r.legal_pct), "tip": [f"{r.times_as_often:.1f} times as often as an ordinary content word"],
                     "href": "scotus.html", "go": GO_SET})
    return {"form": "bars", "rows": rows, "variants": {"word": {"label": "ordinary content words", "style": "pale"}, "legal": {"label": "legal terms", "style": "solid"}},
            "key": [{"label": "ordinary content words", "style": "pale"}, {"label": "legal terms on the list"}], "value": {"label": "Share of the words written wrong", "suffix": "%", "digits": 1}}


def p32():
    a = fv.rd("overnight-audit/08-aae-rates.csv")
    a = a[a.cut == "all places"]
    rows = [{"c": e, "s": e, "e": e, "y": float(r.standardised_pct), "lo": float(r.lo), "hi": float(r.hi),
             "tip": [f"{int(r.standardised):,} of {int(r.places):,} places, {int(r.speakers)} speakers", f"Kept as spoken: {r.kept_pct:.0f}%"],
             "href": "coraal.html#edits", "go": "Click to hear CORAAL speech an engine reworded"} for e in engines_in(a) for r in [a[a.engine == e].iloc[0]]]
    return {"form": "bars", "rows": rows, "value": {"label": "Share written in the standard English form", "suffix": "%", "digits": 1}}


def p33():
    g = fv.rd("overnight-audit/08-coraal-groups.csv")
    g = g[g.cut == "part"]
    order = g[g.engine.isin(ENGINES)].groupby("group").wer_pooled.mean().sort_values().index
    rows = [{"c": fv.CORAAL_PART.get(part, part), "g": e, "s": e, "e": e, "y": float(r.wer_pooled),
             "tip": [f"{int(r.recordings)} recordings, {int(r.speakers)} speakers, {r.hours:.0f} hours"], "href": "coraal.html", "go": GO_SET}
            for part in order for e in engines_in(g[g.group == part]) for r in [g[(g.group == part) & (g.engine == e)].iloc[0]]]
    return {"form": "bars", "rows": rows, "value": {"label": "Word error rate (WER)", "suffix": "%", "digits": 1}}


def p34():
    a = fv.rd("audio-conditions/accent-edacc.csv").sort_values("rate_ratio", ascending=False)
    rows = [{"c": f"{r.level} ({int(r.speakers)} speakers)", "s": "EdAcc", "v": "sure" if (r.ratio_lo > 1 or r.ratio_hi < 1) else "not",
             "y": float(r.rate_ratio), "lo": float(r.ratio_lo), "hi": float(r.ratio_hi),
             "tip": [f"{r.raw_wer_with:.1f}% of words wrong, against {r.raw_wer_without:.1f}% for speakers of English only", f"{int(r.recordings_with)} recordings"],
             "href": "edacc.html", "go": GO_SET} for r in a.itertuples()]
    return {"form": "ranges", "rows": rows, "refs": [{"v": 1, "label": "the same as English only"}],
            "variants": {"sure": {"label": "range leaves out 1", "style": "solid"}, "not": {"label": "range includes 1", "style": "hollow"}},
            "key": [{"label": "the range leaves out 1", "kind": "dot", "c": fv.SET_COLOUR["edacc"]}, {"label": "the range includes 1", "style": "hollow", "kind": "dot", "c": fv.SET_COLOUR["edacc"]}],
            "value": {"label": "Error rate as a multiple of English-only speakers'", "suffix": "×", "digits": 2}}


def p35():
    s = fv.rd("overnight-audit/04-speed-ratios.csv")
    rows = []
    for k, name in (("all", "All words"), ("calm", "Calm words only")):
        for e in engines_in(s):
            r = s[s.engine == e].iloc[0]
            rows.append({"f": name, "c": e, "g": "slow", "v": "slow", "s": e, "e": e, "y": float(r[f"{k}_under_180"]), "href": "scotus.html", "go": GO_SET})
            rows.append({"f": name, "c": e, "g": "fast", "v": "fast", "s": e, "e": e, "y": float(r[f"{k}_260_plus"]), "tip": [f"{r[f'{k}_ratio']:.1f} times the slow rate"],
                         "href": "scotus.html", "go": GO_SET})
    return {"form": "bars", "rows": rows, "variants": {"slow": {"label": "under 180 words a minute", "style": "pale"}, "fast": {"label": "260 or more words a minute", "style": "solid"}},
            "key": [{"label": "under 180 words a minute", "style": "pale"}, {"label": "260 or more words a minute"}], "value": {"label": "Word error rate (WER)", "suffix": "%", "digits": 2}}


def p36():
    s = fv.rd("overnight-audit/03-combine-today-summary.csv")
    s = s[s.version == "today's line-ups"].set_index("data set")
    cols = [("Qwen3 alone", "Qwen3 alone"), ("plain vote", "Plain vote of the engines"), ("trust table", "Trust table")]
    rows = [{"f": NAME[c], "c": lab, "s": lab, "d": NAME[c], "y": float(s.loc[NAME[c], k]),
             "tip": [f"{int(s.recordings[NAME[c]])} recordings kept aside to test on", f"The trust table has {100 * s['fewer errors'][NAME[c]]:.1f}% fewer errors than Qwen3 alone"],
             "href": "finding-cross-check.html", "go": "Click for the finding this belongs to"} for c in SETS if NAME[c] in s.index for k, lab in cols]
    return {"form": "bars", "rows": rows, "colours": {"Qwen3 alone": engine_colour("Qwen3"), "Plain vote of the engines": "var(--faint, #9aa3b2)", "Trust table": "var(--ink)"},
            "value": {"label": "Word error rate (WER)", "suffix": "%", "digits": 2}}


def _confirm():
    return fv.rd("combine/recordings-confirm.csv")


def px1():
    r = _confirm()
    rows = []
    for c in sets_in(r):
        g = r[r.corpus == c]
        rows.append({"f": NAME[c], "c": "Of its words", "v": "words", "s": NAME[c], "d": NAME[c], "y": 100 * g.flag_any.sum() / g.qwen3_words.sum(),
                     "tip": [f"{int(g.flag_any.sum()):,} of {int(g.qwen3_words.sum()):,} words, {len(g)} recordings"], "href": PAGE.get(c), "go": GO_SET})
        rows.append({"f": NAME[c], "c": "Of its errors", "v": "errors", "s": NAME[c], "d": NAME[c], "y": 100 * g.caught_any.sum() / g.errors.sum(),
                     "tip": [f"{int(g.caught_any.sum()):,} of {int(g.errors.sum()):,} errors, {len(g)} recordings"], "href": PAGE.get(c), "go": GO_SET})
    return {"form": "bars", "rows": rows, "variants": {"words": {"label": "words", "style": "pale"}, "errors": {"label": "errors", "style": "solid"}},
            "value": {"label": "Share where another engine disagrees", "suffix": "%", "digits": 1, "fixed": [0, 100]}}


def px2():
    r = _confirm()
    recs, rows = Recs(), []
    for c in sets_in(r):
        for q in r[r.corpus == c].itertuples():
            rows.append({"s": NAME[c], "d": NAME[c], "x": 100 * q.flag_any / q.qwen3_words, "y": 100 * q.caught_any / q.errors, "r": recs.of(c, q.recording),
                         "tip": [f"{int(q.caught_any):,} of Qwen3's {int(q.errors):,} errors are where another engine disagrees", f"{int(q.flag_any):,} of its {int(q.qwen3_words):,} words"]})
    return {"form": "scatter", "rows": rows, "recs": recs.rows, "diag": True, "height": 500,
            "xaxis": {"label": "Share of Qwen3's words where another engine disagrees", "suffix": "%", "digits": 1},
            "value": {"label": "Share of Qwen3's errors on those words", "suffix": "%", "digits": 1, "fixed": [0, 100]}}


NATIVE = {"01": p01, "02": p02, "04": p04, "05": p05, "06": p06, "07": p07, "08": p08, "09": p09, "10": p10, "11": p11, "12": p12, "13": p13, "14": p14,
          "15": p15, "16": p16, "17": p17, "18": p18, "19": p19, "19s": p19s, "20": p20, "21": p21, "22": p22, "23": p23, "24": p24, "25": p25, "26": p26,
          "27": p27, "28": p28, "29": p29, "30": p30, "31": p31, "32": p32, "33": p33, "34": p34, "35": p35, "36": p36, "x1": px1, "x2": px2, "x3": px3}


def spec(cid: str, header: dict | None = None) -> dict:
    """One chart's data. `header` is its title, sub-title, small print and source, as
    tools/final_visualizations.py works them out; a chart with no PNG gives its own."""
    s = NATIVE[cid]()
    for k in ("title", "sub", "note", "source"):
        s.setdefault(k, (header or {}).get(k, ""))
    # Words in the PNG's sub-title or small print that describe how the PNG is drawn ("the black
    # line") are swapped for how the page draws it. A swap that finds nothing stops the build.
    for old, new in s.pop("swap", []) if header else []:
        where = [k for k in ("sub", "note") if old in s[k]]
        assert where, f"chart {cid}: the words to swap are not in its header: {old!r}"
        for k in where:
            s[k] = s[k].replace(old, new)
    s.pop("swap", None)
    s["id"], s["native"] = cid, True
    colours = dict(s.get("colours") or {})
    by_name = {NAME[c]: c for c in SETS}
    for r in s["rows"]:
        for k in ("y", "x", "lo", "hi"):
            if k in r:
                r[k] = round(r[k], 4)
        key = r.setdefault("s", "")
        if key not in colours:
            colours[key] = engine_colour(key) if key in ENGINES or r.get("e") == key else set_colour(by_name[key]) if key in by_name else "var(--accent)"
        for name in (r.get("e"), r.get("d")):
            if name and name not in colours:
                colours[name] = engine_colour(name) if name == r.get("e") else set_colour(by_name.get(name, name))
        r.setdefault("f", "")
        r.setdefault("c", "")
        r.setdefault("g", "")
    s["colours"] = colours
    return s


if __name__ == "__main__":
    total = 0
    for cid in sys.argv[1:] or NATIVE:
        s = spec(cid)
        size = len(json.dumps(s, ensure_ascii=False))
        total += size
        print(f"{cid:<4} {s['form']:<8} {len(s['rows']):>5} rows  {size / 1e3:>6.0f} kB  engines: {len({r.get('e') for r in s['rows']} - {None})}  "
              f"data sets: {len({r.get('d') for r in s['rows']} - {None})}  links: {sum(1 for r in s['rows'] if r.get('href') or 'r' in r)}")
    print(f"{total / 1e6:.2f} MB")
