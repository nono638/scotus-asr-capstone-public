"""The presentation charts, redrawn on the website so a reader can hover and filter them.

The question
    Noah, 11 December 2026: the charts in final-paper/final-visualizations "belong on the site",
    drawn into the website "to be interactive and have filtering". Can every one of them be shown
    there without drawing each a second time by hand?

How it works
    Each chart function in tools/final_visualizations.py is run as it stands, but instead of
    saving a PNG the finished matplotlib figure is read back: every bar, dot, line, label and
    legend entry, with its place on the page and the value it stands for. The browser redraws
    those shapes (web/widget/figure.js) and adds the hover and the filter chips. So the site's
    charts and the PNGs come from the same code and the same files under findings/, and no
    number is typed in. Three charts that the two newest finding pages need, and that the
    presentation set does not have, are drawn here in the same style (the `x_` functions).

How to run (from asr-capstone; no GPU, no network, about a minute):
    ..\\.venv\\Scripts\\python.exe tools\\site_charts.py            # lists every chart and its size
    ..\\.venv\\Scripts\\python.exe tools\\site_charts.py 27 x1      # only these

What it writes
    Nothing on its own. tools/build_site.py calls page_data() for site/charts.html and
    figures() for the finding pages that show a chart; flags() and bar() are the numbers in
    those pages' sentences (tools/finding_pages.py).
"""
from __future__ import annotations

import re
import sys

import matplotlib
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection, PathCollection, PolyCollection
from matplotlib.colors import to_hex, to_rgba
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.text import Annotation

import final_visualizations as fv

W, H = 1280, 720          # the figure in pixels: 12.8 x 7.2 inches at 100 dots an inch
PX = 100 / 72             # points to pixels


# ---------------------------------------------------------------- reading a figure back

def _series_of(rgb) -> tuple[str, str] | None:
    """(name, kind) when a colour is an engine's or a data set's, or a paler tint of an engine's."""
    c = np.array(rgb[:3])
    for kind, table in (("engine", fv.ENGINE_COLOUR), ("set", fv.SET_COLOUR)):
        for name, hexv in table.items():
            b = np.array(matplotlib.colors.to_rgb(hexv))
            if np.abs(c - b).max() < 0.012:
                return (fv.SET_NAME.get(name, name), kind)
    for name, hexv in fv.ENGINE_COLOUR.items():     # tint(): 1 - keep * (1 - colour)
        b = np.array(matplotlib.colors.to_rgb(hexv))
        ch = (1 - b) > 0.08
        t = (1 - c[ch]) / (1 - b[ch])
        if len(t) and 0.15 < t.mean() < 1 and np.ptp(t) < 0.05 and np.abs(1 - c[~ch]).max(initial=0) < 0.05:
            return (name, "engine")
    return None


def _colour(c) -> tuple[str | None, float]:
    r, g, b, a = to_rgba(c)
    return (None, 0.0) if a == 0 else (to_hex((r, g, b)), round(a, 3))


def _num(v: float) -> str:
    a = abs(v)
    s = f"{v:,.0f}" if a >= 100 else f"{v:.2f}"
    return s.rstrip("0").rstrip(".") if "." in s else s


class _Axis:
    """What one axis of a panel shows: named places (an engine, a data set) or numbers, and
    how its numbers are written (a % sign, a multiplication sign)."""

    def __init__(self, axis, lo, hi):
        ticks = [(float(loc), lab.get_text().split("\n")[0].strip())
                 for loc, lab in zip(axis.get_majorticklocs(), axis.get_majorticklabels())
                 if lab.get_text().strip() and min(lo, hi) - 1e-9 <= loc <= max(lo, hi) + 1e-9]
        self.ticks = ticks
        numeric = [bool(re.fullmatch(r"[-+−]?[\d.,]+\s*(%|×|x| dB)?", t.replace("−", "-"))) for _, t in ticks]
        self.named = bool(ticks) and not all(numeric)
        self.suffix = next((s for s in ("%", "×") if ticks and all(t.endswith(s) for _, t in ticks)), "")
        self.label = axis.get_label().get_text().replace("\n", " ").strip()
        if not self.suffix and not self.named:
            # A panel that shares its neighbour's axis has no tick labels of its own: ask the axis
            # how it writes a number.
            try:
                shown = str(axis.get_major_formatter()(10.0, 0))
            except Exception:
                shown = ""
            self.suffix = next((s for s in ("%", "×") if shown.endswith(s)), "")
        if not self.suffix and "%" in self.label:
            self.suffix = "%"

    def name_at(self, v: float) -> str:
        if not self.named:
            return ""
        loc, text = min(self.ticks, key=lambda t: abs(t[0] - v))
        return text if abs(loc - v) <= 0.6 else ""

    def say(self, v: float) -> str:
        return _num(v) + self.suffix


def _flip(xy) -> list[list[float]]:
    xy = np.asarray(xy, dtype=float).reshape(-1, 2)
    return [[round(float(x), 1), round(H - float(y), 1)] for x, y in xy]


def _text(t, rend, **more) -> dict | None:
    s = t.get_text()
    if not s.strip() or not t.get_visible():
        return None
    box = t.get_window_extent(rend)
    rot = round(float(t.get_rotation())) % 360
    ha = "center" if rot else t.get_ha()
    x = {"left": box.x0, "right": box.x1}.get(ha, (box.x0 + box.x1) / 2)
    fill, _ = _colour(t.get_color())
    out = {"s": s, "x": round(x, 1), "y0": round(H - box.y1, 1), "y1": round(H - box.y0, 1), "a": ha[0],
           "z": round(t.get_fontsize() * PX, 1), "c": fill}
    if t.get_fontweight() in ("bold", "semibold", 600, 700, 800):
        out["b"] = 1
    if t.get_fontstyle() == "italic":
        out["i"] = 1
    if rot:
        out["r"] = rot
    return out | more


def read_figure(fig, name: str) -> dict:
    """One matplotlib figure, made by fv.frame(), as shapes the browser can draw."""
    fig.set_dpi(100)
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    head = [t.get_text() for t in fig.texts[:4]]
    source = next((h[len("Source: "):] for h in head if h.startswith("Source: ")), "")
    rest = [h for h in head if not h.startswith("Source: ")]
    unwrap = lambda s: " ".join(s.split())
    out = {"id": name.split("-")[0], "file": name, "title": unwrap(rest[0]), "sub": unwrap(rest[1]) if len(rest) > 1 else "",
           "note": unwrap(rest[2]) if len(rest) > 2 else "", "source": source,
           "panels": [], "marks": [], "texts": [], "rules": [], "legend": []}
    marks, texts, legend_colours = out["marks"], out["texts"], {}
    top, bottom = H, 0.0

    def legend_of(leg):
        if leg is None:
            return
        for h, t in zip(leg.legend_handles, leg.get_texts()):
            entry = {"label": t.get_text().replace("\n", " ")}
            if isinstance(h, Line2D):
                col, _ = _colour(h.get_color())
                mark = h.get_marker() not in (None, "None", "", " ")
                entry |= {"c": col, "kind": "dot" if mark and h.get_linestyle() in ("None", "", " ") else "line"}
                if h.get_linestyle() in ("--", ":", "-."):
                    entry["dash"] = 1
                if mark and to_rgba(h.get_markerfacecolor())[3] == 0:
                    entry["hollow"] = 1
            else:
                face, _ = _colour(h.get_facecolor())
                edge, _ = _colour(h.get_edgecolor())
                entry |= {"c": face or edge, "kind": "box"}
                if face is None:
                    entry["hollow"] = 1
                if h.get_hatch():
                    entry["hatch"] = 1
            out["legend"].append(entry)
            legend_colours.setdefault((entry.get("c"), bool(entry.get("hollow"))), entry["label"])

    for leg in fig.legends:
        legend_of(leg)
    for ax in fig.axes:
        legend_of(ax.get_legend())

    for p, ax in enumerate(fig.axes):
        if not ax.get_visible():
            continue
        box = ax.get_window_extent(rend)
        tight = ax.get_tightbbox(rend)
        if tight is not None:
            top, bottom = min(top, H - tight.y1), max(bottom, H - tight.y0)
        title = " ".join(t.get_text() for t in (ax._left_title, ax.title, ax._right_title) if t.get_text()).strip()
        out["panels"].append({"title": title.replace("\n", " "), "x0": round(box.x0, 1), "x1": round(box.x1, 1),
                              "y0": round(H - box.y1, 1), "y1": round(H - box.y0, 1)})
        xa, ya = _Axis(ax.xaxis, *ax.get_xlim()), _Axis(ax.yaxis, *ax.get_ylim())
        panel_name = next((n for n in [fv.SET_NAME[c] for c in fv.SETS] + list(fv.ENGINES) if title.startswith(n)), "")
        data = ax.transData

        def named(col, hollow=False):
            return legend_colours.get((col, hollow)) or legend_colours.get((col, not hollow))

        def tip_for(x, y, col, hollow=False, value=None, along="y"):
            """The words shown on hover: whose mark, where, and its value."""
            who = _series_of(matplotlib.colors.to_rgb(col)) if col else None
            parts = [panel_name, who[0] if who else "", named(col, hollow) or ""]
            if along == "y" and ya.named and not xa.named:      # a dot on a named row: the row, then its value
                parts += [ya.name_at(y), xa.say(x)]
            elif along == "y":
                parts += [xa.name_at(x), ya.say(value if value is not None else y) if not ya.named else ya.name_at(y)]
                if not xa.named and value is None:
                    parts.insert(2, (xa.label + " " if xa.label else "") + xa.say(x))
            else:
                parts += [ya.name_at(y), xa.say(value if value is not None else x)]
            seen, keep = set(), []
            for s in parts:
                if s and s not in seen:
                    seen.add(s)
                    keep.append(s)
            return " · ".join(keep)

        def base(col, alpha=1.0):
            m = {"p": p}
            who = _series_of(matplotlib.colors.to_rgb(col)) if col else None
            if who:
                m["g"] = who[0]
            if alpha < 1:
                m["o"] = alpha
            return m

        # Grid lines and the axis line, as plain rules.
        for axis, horizontal in ((ax.yaxis, True), (ax.xaxis, False)):
            if not axis._major_tick_kw.get("gridOn"):
                continue
            lo, hi = sorted(ax.get_ylim() if horizontal else ax.get_xlim())
            for v in axis.get_majorticklocs():
                if lo - 1e-9 <= v <= hi + 1e-9:
                    a, b = (data.transform((ax.get_xlim()[0], v)), data.transform((ax.get_xlim()[1], v))) if horizontal else \
                           (data.transform((v, ax.get_ylim()[0])), data.transform((v, ax.get_ylim()[1])))
                    out["rules"].append({"d": _flip([a, b]), "c": fv.GRID, "p": p})
        for side in ("bottom", "left"):
            sp = ax.spines[side]
            if sp.get_visible():
                ends = [(box.x0, box.y0), (box.x1, box.y0)] if side == "bottom" else [(box.x0, box.y0), (box.x0, box.y1)]
                out["rules"].append({"d": _flip(ends), "c": fv.AXIS, "p": p})

        horizontal_bars = {id(r) for c in ax.containers if getattr(c, "orientation", "") == "horizontal" for r in c}
        for r in ax.patches:
            if not r.get_visible():
                continue
            face, fa = _colour(r.get_facecolor())
            edge, _ = _colour(r.get_edgecolor())
            poly = r.get_transform().transform_path(r.get_path()).to_polygons(closed_only=False)
            if not poly:
                continue
            m = base(face or edge, fa if face else 1.0) | {"t": "poly", "d": _flip(poly[0]), "f": face}
            if edge and (face is None or r.get_linewidth() > 0 and edge != face):
                m |= {"k": edge, "w": round(r.get_linewidth() * PX, 1)}
            if r.get_hatch():
                m["hatch"] = 1
            if isinstance(r, Rectangle):
                if id(r) in horizontal_bars:
                    m["tip"] = tip_for(r.get_x() + r.get_width(), r.get_y() + r.get_height() / 2, face or edge, face is None, r.get_width(), "x")
                else:
                    m["tip"] = tip_for(r.get_x() + r.get_width() / 2, r.get_y() + r.get_height(), face or edge, face is None, r.get_height())
            marks.append(m)

        for ln in ax.lines:
            if not ln.get_visible():
                continue
            xy = np.asarray(ln.get_xydata(), dtype=float)
            if not len(xy) or np.isnan(xy).all():
                continue
            pts = ln.get_transform().transform(xy)
            col, alpha = _colour(ln.get_color())
            marker, style = ln.get_marker(), ln.get_linestyle()
            in_data = ln.get_transform() == data
            if style not in ("None", "", " ", None) and len(xy) > 1:
                m = base(col, ln.get_alpha() or alpha) | {"t": "line", "d": _flip(pts), "k": col, "w": round(ln.get_linewidth() * PX, 1)}
                if style in ("--", ":", "-."):
                    m["dash"] = {"--": "6 4", ":": "2 3", "-.": "6 3 2 3"}[style]
                marks.append(m)
            if marker in ("_", "|"):
                half = ln.get_markersize() * PX / 2
                for x, y in pts:
                    ends = [(x - half, y), (x + half, y)] if marker == "_" else [(x, y - half), (x, y + half)]
                    marks.append(base(col) | {"t": "line", "d": _flip(ends), "k": col, "w": round(ln.get_markeredgewidth() * PX, 1)})
            elif marker not in (None, "None", "", " "):
                fc, _ = _colour(ln.get_markerfacecolor())
                ec, _ = _colour(ln.get_markeredgecolor())
                m = base(col, ln.get_alpha() or 1.0) | {"t": "pts", "r": round(ln.get_markersize() * PX / 2, 1), "f": fc, "shape": marker,
                                                        "d": [[*q, tip_for(x, y, col, fc is None) if in_data else ""] for q, (x, y) in zip(_flip(pts), xy)]}
                if ec and ec != fc:
                    m |= {"k": ec, "w": round(ln.get_markeredgewidth() * PX, 1)}
                marks.append(m)

        for coll in ax.collections:
            if not coll.get_visible():
                continue
            if isinstance(coll, PathCollection):
                off = np.asarray(coll.get_offsets(), dtype=float)
                if not len(off):
                    continue
                pts = coll.get_offset_transform().transform(off)
                fcs, ecs, sizes = coll.get_facecolors(), coll.get_edgecolors(), coll.get_sizes()
                shape = "^" if len(coll.get_paths()[0].vertices) <= 5 else "o"
                groups: dict[tuple, list] = {}
                for i, (q, (x, y)) in enumerate(zip(_flip(pts), off)):
                    fc = fcs[i % len(fcs)] if len(fcs) else (0, 0, 0, 0)
                    ec = ecs[i % len(ecs)] if len(ecs) else (0, 0, 0, 0)
                    face, fa = _colour(fc)
                    edge, ea = _colour(ec)
                    r = round(float(np.sqrt(sizes[i % len(sizes)])) * PX / 2, 1)
                    key = (face, edge if edge != face else None, fa if face else ea, r)
                    groups.setdefault(key, []).append([*q, tip_for(x, y, face or edge, face is None)
                                                       if coll.get_offset_transform() == data else ""])
                lw = round(float(coll.get_linewidths()[0]) * PX, 1) if len(coll.get_linewidths()) else 1
                for (face, edge, alpha, r), d in groups.items():
                    m = base(face or edge, alpha) | {"t": "pts", "r": r, "f": face, "shape": shape, "d": d}
                    if edge:
                        m |= {"k": edge, "w": lw}
                    marks.append(m)
            elif isinstance(coll, LineCollection):
                cols, lws = coll.get_colors(), coll.get_linewidths()
                for i, seg in enumerate(coll.get_segments()):
                    col, alpha = _colour(cols[i % len(cols)])
                    marks.append(base(col, alpha) | {"t": "line", "d": _flip(coll.get_transform().transform(seg)), "k": col,
                                                     "w": round(float(lws[i % len(lws)]) * PX, 1)})
            elif isinstance(coll, PolyCollection):
                fcs = coll.get_facecolors()
                for i, path in enumerate(coll.get_paths()):
                    face, fa = _colour(fcs[i % len(fcs)]) if len(fcs) else (None, 0)
                    for poly in coll.get_transform().transform_path(path).to_polygons(closed_only=False):
                        marks.append(base(face, fa) | {"t": "poly", "d": _flip(poly), "f": face})

        for tick in [*ax.xaxis.get_major_ticks(), *ax.yaxis.get_major_ticks()]:
            lab = tick.label1
            lo, hi = sorted(ax.get_xlim() if tick in ax.xaxis.majorTicks else ax.get_ylim())
            if tick.label1.get_visible() and lo - 1e-9 <= tick.get_loc() <= hi + 1e-9 and (t := _text(lab, rend, p=p)):
                texts.append(t)
        for t in (ax.xaxis.label, ax.yaxis.label, ax._left_title, ax.title, ax._right_title):
            if (d := _text(t, rend, p=p)):
                texts.append(d)
        for t in ax.texts:
            if (d := _text(t, rend, p=p)):
                texts.append(d | {"own": 1})
                arrow = getattr(t, "arrow_patch", None) if isinstance(t, Annotation) else None
                if arrow is not None:
                    for poly in arrow.get_transform().transform_path(arrow.get_path()).to_polygons(closed_only=False):
                        marks.append({"p": p, "t": "line", "d": _flip(poly), "k": fv.INK2, "w": 1})

    # A label that sits on one mark (the value over a bar) fades with it when a filter fades the mark.
    anchors = []
    for m in marks:
        if m["t"] == "poly":
            xs, ys = [q[0] for q in m["d"]], [q[1] for q in m["d"]]
            anchors.append((m["p"], min(xs), max(xs), min(ys), max(ys), m.get("g")))
    for t in texts:
        if not t.get("own"):
            continue
        cy = (t["y0"] + t["y1"]) / 2
        # Over or inside an upright bar, or just to the right of a sideways one.
        near = [a for a in anchors if a[0] == t["p"] and (
            (a[1] - 4 <= t["x"] <= a[2] + 4 and a[3] - 34 <= cy <= a[4])
            or (t["a"] == "l" and a[3] <= cy <= a[4] and a[2] <= t["x"] <= a[2] + 70))]
        who = {a[5] for a in near}
        if len(who) == 1 and None not in who:
            t["g"] = who.pop()
    for t in texts:
        t.pop("own", None)

    for t in fig.texts[4 if len(head) == 4 and any(h.startswith("Source: ") for h in head[:4]) and len(rest) > 2 else 3:]:
        if (d := _text(t, rend)):
            texts.append(d)
            top, bottom = min(top, d["y0"]), max(bottom, d["y1"])
    out["crop"] = [round(max(0, top - 8)), round(min(H, bottom + 8))]

    # The filter chips: the engines and data sets whose colours are on the chart, and the data
    # sets or engines that panels are named for.
    engines, sets = list(fv.ENGINES), [fv.SET_NAME[c] for c in fv.SETS]
    on_marks = {m["g"] for m in marks if "g" in m}
    for i, pan in enumerate(out["panels"]):
        hit = next((n for n in sets + engines if pan["title"].startswith(n)), None)
        if hit:
            pan["g"] = hit
    on_panels = {pan["g"] for pan in out["panels"] if "g" in pan}
    out["filters"] = [{"label": label, "names": [n for n in names if n in on_marks or n in on_panels]}
                      for label, names in (("Engines", engines), ("Data sets", sets))]
    out["filters"] = [f for f in out["filters"] if len(f["names"]) > 1]
    out["colours"] = {**fv.ENGINE_COLOUR, **{fv.SET_NAME[c]: v for c, v in fv.SET_COLOUR.items()}}
    return out


# ---------------------------------------------------------------- site-only charts

def _confirm() -> pd.DataFrame:
    return fv.rd("combine/recordings-confirm.csv")


def flags() -> dict:
    """Where another engine disagrees with Qwen3: how much of its text that marks, and how many
    of its errors are there. Per data set on the confirm half, and on the 2018 term kept aside."""
    def one(g):
        return {"recordings": len(g), "words": int(g.qwen3_words.sum()), "errors": int(g.errors.sum()),
                "flagged": 100 * g.flag_any.sum() / g.qwen3_words.sum(), "caught": 100 * g.caught_any.sum() / g.errors.sum(),
                "flagged_two": 100 * g.flag_two.sum() / g.qwen3_words.sum(), "caught_two": 100 * g.caught_two.sum() / g.errors.sum(),
                "work": 100 * (g.flag_any.sum() + g.gaps_any.sum()) / g.qwen3_words.sum(),
                "rate": 100 * g.errors.sum() / g.words.sum(),
                "rate_left": 100 * (g.errors.sum() - g.caught_any.sum()) / (g.qwen3_words.sum() - g.flag_any.sum())}
    r = _confirm()
    out = {c: one(r[r.corpus == c]) for c in fv.SETS}
    out["ot2018"] = one(fv.rd("combine/recordings-ot2018.csv"))
    return out


def bar() -> dict:
    """The share of Supreme Court arguments on which each engine reaches an accuracy bar, by rule."""
    d = fv.rd("overnight-2/D-wer-per-recording.csv")
    d = d[d.corpus == "scotus"]
    out = {"arguments": int(d.recording.nunique())}
    for rule in ("benchmark", "ncra"):
        acc = 100 - 100 * d[f"{rule}_errors"] / d[f"{rule}_words"]
        out[rule] = {t: {e: 100 * float((acc[d.engine == e] >= t).mean()) for e in fv.ENGINES} for t in range(90, 100)}
    a = fv.rd("accuracy-bars/per-recording.csv")
    a = a[(a.corpus == "scotus") & a.engine.isin(["Qwen3", "Parakeet", "Whisper"])]
    out["written"] = {"best": float(a.verbatim.max()), "reached": int((a.verbatim >= 95).sum()), "of": len(a)}
    return out


def x1_flags_by_set():
    f = flags()
    sc = f["scotus"]
    fig, axes = fv.frame(
        f"Where another engine disagrees with Qwen3 is {sc['flagged']:.1f}% of its Supreme Court words "
        f"and {sc['caught']:.1f}% of its errors",
        "Pale bar: the share of Qwen3's words where at least one of the other three engines wrote something else. "
        "Dark bar: the share of Qwen3's errors that fall on those words.",
        "Counted by a Python script that lines the four engines' transcripts up word by word; no judge. An error is a difference from the human "
        f"transcript. Half of each data set's recordings, chosen before counting ({sum(f[c]['recordings'] for c in fv.SETS)} in all). "
        "Counted on 2 December, before Nemotron's transcripts were repaired on 8 December.",
        "findings/combine/recordings-confirm.csv", ncols=4, sharey=True)
    for ax, c in zip(axes[0], fv.SETS):
        v = [f[c]["flagged"], f[c]["caught"]]
        ax.bar([0, 1], v, width=0.62, color=[fv.tint(fv.SET_COLOUR[c], 0.45), fv.SET_COLOUR[c]])
        for i, x in enumerate(v):
            ax.text(i, x + 1.2, f"{x:.1f}%", ha="center", fontsize=12)
        fv.set_title(ax, c)
        ax.set_xticks([0, 1], ["of its words", "of its errors"], fontsize=11)
        ax.set_xlim(-0.6, 1.6)
        fv.ygrid(ax, top=100)
    axes[0, 0].set_ylabel("Share where another engine disagrees")
    return fig, "x1-where-engines-disagree.png"


def x2_flags_per_recording():
    r = _confirm()
    more = int((r.caught_any / r.errors > r.flag_any / r.qwen3_words).sum())
    fig, ax = fv.frame(
        f"In {'every one' if more == len(r) else more} of {len(r)} recordings, the places where engines disagree "
        "hold a larger share of the errors than of the words",
        "One dot per recording. Across: the share of Qwen3's words where another engine wrote something else. "
        "Up: the share of Qwen3's errors on those words. On the dashed line the two would be equal.",
        f"Counted by a Python script; no judge. {len(r)} recordings, half of each data set, chosen before counting. "
        "Counted on 2 December, before Nemotron's transcripts were repaired on 8 December.",
        "findings/combine/recordings-confirm.csv", left=0.08, xlabel_room=0.07)
    for c in fv.SETS:
        g = r[r.corpus == c]
        ax.scatter(100 * g.flag_any / g.qwen3_words, 100 * g.caught_any / g.errors, s=20, color=fv.SET_COLOUR[c], alpha=0.6, linewidths=0)
    ax.plot([0, 60], [0, 60], color=fv.GREY, linewidth=1.2, linestyle="--")
    ax.set_xlim(0, 60)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}%")
    ax.set_xlabel("Share of Qwen3's words where another engine disagrees")
    ax.set_ylabel("Share of Qwen3's errors on those words")
    fv.ygrid(ax, top=100)
    fv.legend_patches(ax, [(fv.SET_NAME[c], fv.SET_COLOUR[c]) for c in fv.SETS], loc="lower right", ncols=2)
    return fig, "x2-disagreement-per-recording.png"


def x3_bar_by_threshold():
    b = bar()
    fig, ax = fv.frame(
        f"Whether a transcript passes depends on where the bar is set and on how words are counted: "
        f"at 95%, Qwen3 passes {b['benchmark'][95]['Qwen3']:.0f}% of arguments under one rule and {b['ncra'][95]['Qwen3']:.0f}% under another",
        "The share of Supreme Court arguments on which each engine is at least as accurate as the bar across the bottom. "
        "Solid line: the benchmark rule. Dashed line: a rule built from the court reporters' grading guide.",
        f"Counted by Python scoring rules on {b['arguments']} arguments; no judge. Accuracy is 100 minus the word error rate. Both rules ignore "
        "punctuation, capitals and speaker names. The second rule is this project's reading of the NCRA guide, not an NCRA grade, "
        "and neither is a certification test.",
        "findings/overnight-2/D-wer-per-recording.csv", left=0.08, xlabel_room=0.07)
    xs = list(range(90, 100))
    for e in fv.ENGINES:
        ax.plot(xs, [b["benchmark"][t][e] for t in xs], color=fv.ENGINE_COLOUR[e], linewidth=2, marker="o", markersize=6)
        ax.plot(xs, [b["ncra"][t][e] for t in xs], color=fv.ENGINE_COLOUR[e], linewidth=2, linestyle="--", marker="o", markersize=6,
                markerfacecolor="white")
    ax.set_xticks(xs, [f"{t}%" for t in xs])
    ax.set_xlabel("The bar: accuracy of the transcript of one argument, at least")
    ax.set_ylabel("Share of arguments that reach the bar")
    fv.ygrid(ax, top=105)
    fv.legend_patches(ax, [(e, fv.ENGINE_COLOUR[e]) for e in fv.ENGINES]
                      + [("benchmark rule", Line2D([], [], color=fv.INK2, linewidth=2, label="benchmark rule")),
                         ("reporters' guide rule", Line2D([], [], color=fv.INK2, linewidth=2, linestyle="--", label="reporters' guide rule"))],
                      loc="upper right")
    return fig, "x3-accuracy-bar-by-threshold.png"


EXTRA = [x1_flags_by_set, x2_flags_per_recording, x3_bar_by_threshold]

#: The gallery's sections: a heading, and the charts under it, in the order of the presentation set.
SECTIONS = [
    ("The data and the overall error rates", ["01", "02", "04"]),
    ("Why the Supreme Court is easier", ["06", "07", "08", "17"]),
    ("Where in the audio the errors are", ["09", "10", "11", "12", "13", "14", "15", "16", "18", "35"]),
    ("How serious the errors are", ["19", "19s", "20", "21", "22", "23", "24", "30"]),
    ("The scoring rule decides the number", ["25", "26", "27", "x3", "05", "29", "28"]),
    ("Who is speaking, and about what", ["31", "32", "33", "34"]),
    ("Using several engines together", ["36", "x1", "x2"]),
]

#: Presentation charts the site leaves out, and why.
SKIPPED = {"03": "the same per-recording error rates as chart 04, which shows every recording as a dot that can be opened"}

_CACHE: dict[str, dict] = {}
_SPECS: dict[str, dict] = {}


def chart(cid: str) -> dict:
    """One chart for the site, by its number ("27") or its site-only name ("x1", "19s"): its data
    (tools/site_plots.py), under the title and small print the PNG's code works out."""
    if cid not in _SPECS:
        import site_plots
        header = picture(cid) if any(f.__name__.startswith(f"c{cid}_") for f in fv.CHARTS) or any(f.__name__.startswith(cid + "_") for f in EXTRA) else None
        _SPECS[cid] = site_plots.spec(cid, header)
    return _SPECS[cid]


def picture(cid: str) -> dict:
    """One chart read back from matplotlib as shapes: used for its title, sub-title, small print
    and source, which the chart's own code writes from the result files."""
    if cid in _CACHE:
        return _CACHE[cid]
    if cid.startswith("x"):
        fn = next(f for f in EXTRA if f.__name__.startswith(cid + "_"))
        fig, name = fn()
        got = read_figure(fig, name)
        fv.plt.close(fig)
    else:
        fn = next(f for f in fv.CHARTS if f.__name__.startswith(f"c{cid}_"))
        caught = {}

        def grab(fig, name):
            caught["chart"] = read_figure(fig, name)
            fv.plt.close(fig)
        keep, fv.save = fv.save, grab
        try:
            fn()
        finally:
            fv.save = keep
        got = caught["chart"]
    _CACHE[cid] = got
    return got


def figures(ids: list[str]) -> list[dict]:
    return [chart(i) for i in ids]


def page_data(built: dict) -> dict:
    ids = [i for _, group in SECTIONS for i in group]
    missing = {f.__name__[1:3] for f in fv.CHARTS} - set(ids) - set(SKIPPED)
    if missing:
        raise SystemExit(f"site_charts: charts {sorted(missing)} are in final_visualizations.py but in no section of SECTIONS")
    return {"built": built["date"], "pages": built["pages"],
            "sections": [{"title": t, "charts": figures(group)} for t, group in SECTIONS]}


if __name__ == "__main__":
    import json
    want = sys.argv[1:] or [i for _, g in SECTIONS for i in g]
    total = 0
    for i in want:
        c = chart(i)
        size = len(json.dumps(c, ensure_ascii=False))
        total += size
        print(f"{i:<4} {c['form']:<8} {len(c['rows']):>5} rows {size / 1e3:>6.0f} kB  {c['title'][:90]}")
    print(f"{len(want)} charts, {total / 1e6:.2f} MB")
