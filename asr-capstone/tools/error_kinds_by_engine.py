"""Hypothesis 2b: do the engines' errors differ in kind, by engine and by engine design?

The plan is hypothesis-tests.md, "Hypothesis 2b" (written 30 Nov 2026, before this ran).
Hypothesis 2 (tools/error_kinds.py) compared the record with the engines taken together. This
compares the engines with each other, grouped by how they are built (engine-architectures.md):

  transducer                 Parakeet
  attention encoder-decoder  Whisper, Canary
  LLM-based                  Qwen3, Nemotron, Granite

The spots and the labels
------------------------
Only the engine side of the meaning study's cleaned spots (findings/error-meaning/flagged.csv.gz,
any_reason False): one engine alone has a different word from the record and the other engines.
The labels (not_a_word, one_letter, plover_close, word_form, other_swap, omitted, added) and the
known-word list come from error_kinds.py itself, so the rules are the same word for word. Slips
are not_a_word + one_letter, as a share of all the engine's spots. (Until 30 Nov 2026 they also
took in plover_close, then called steno_one_key; see error_kinds.py for why it was dropped.) The GPT-2
score l of each swap comes from error_kinds.py's cache (l > 0: the engine's word makes the
passage more likely, the "fluent word").

The tests, per data set (Supreme Court main, the other three replications, Holm across four)
-------------------------------------------------------------------------------------------
- Mix of kinds: chi-square of engine against kind, and of design against kind. p from 10,000
  shuffles of the engine labels among the engine spots of each recording. Cramer's V =
  sqrt(X2 / (n (min(rows, 7) - 1))).
- Fluent word, one-sided: LLM-based (swaps pooled) above Parakeet (the primary test); LLM-based
  above encoder-decoder; encoder-decoder above Parakeet.
- Slips, one-sided: Parakeet above LLM-based (pooled).
- Every pair of engines, fluent word and slips: two-sided, Holm across the pairs in a data set.
  Description, not a planned test.
- EdAcc only: chi-square among Whisper and Canary, and among Qwen3, Nemotron and Granite.

How the share tests are shuffled. For a 0/1 measure (slip or not, fluent or not) and two groups,
shuffling the group labels inside a recording only changes how many of that recording's 1s land
in group A. That number follows a hypergeometric distribution (drawing group A's spots without
replacement from the recording's spots), independently in each recording. So instead of
shuffling 10,000 times, the tool draws those numbers directly: the same test, much faster.
The chi-square tests really shuffle. p = (1 + shuffles at least as extreme) / (1 + 10,000).
Two-sided pair p-values are twice the smaller one-sided p (at most 1).

Ranges are 95% from resampling whole recordings 2,000 times. Seed 6982.

Run:  python tools/error_kinds_by_engine.py [--b 10000] [--boot 2000]
Writes findings/error-kinds-by-engine/ (counts.csv, tests.csv, summary.txt).
"""

from __future__ import annotations

import argparse
import itertools
import math
import sys
import time
from pathlib import Path

import jellyfish
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import error_kinds as ek  # noqa: E402
import find_typos as ft  # noqa: E402
import lineup  # noqa: E402

OUT = lineup.FINDINGS / "error-kinds-by-engine"
SEED = 6982
KINDS = ek.KINDS
DESIGN = {"Parakeet": "transducer", "Whisper": "encoder-decoder", "Canary": "encoder-decoder",
          "Qwen3": "LLM-based", "Nemotron": "LLM-based", "Granite": "LLM-based"}
DESIGNS = ["transducer", "encoder-decoder", "LLM-based"]
ENGINES = ["Parakeet", "Whisper", "Canary", "Qwen3", "Nemotron", "Granite"]


# ---------------------------------------------------------------- the spots, labelled

def labelled_spots() -> pd.DataFrame:
    """All cleaned spots with error_kinds.py's labels and GPT-2 scores (from its caches)."""
    d = ek.spots()
    outlines = ft.load_plover()
    known = ek.known_words(ek.vocab(set(d.unit)), outlines)
    memo: dict = {}
    d["label"] = [ek.label(k, str(w), str(r), known, outlines, memo)
                  for k, w, r in zip(d.kind, d.wrong, d.right)]
    d["slip"] = d.label.isin(ek.SLIPS).astype(int)
    d["sound"] = [int(k == "swap" and lab != "word_form" and jellyfish.metaphone(str(w)) == jellyfish.metaphone(str(r)))
                  for k, lab, w, r in zip(d.kind, d.label, d.wrong, d.right)]
    d["slip_strict"] = (d.slip.astype(bool) & ~d["sound"].astype(bool)).astype(int)
    d["l"] = ek.lm_scores(d)   # reads the cache; scores with GPT-2 only if a swap is missing
    d["fluent"] = (d.l > 0).astype(float).where(d.l.notna())
    return d


# ---------------------------------------------------------------- tests

def share_test(d: pd.DataFrame, in_a: np.ndarray, value: str, B: int, rng: np.random.Generator) -> dict:
    """Group A (rows where in_a) against group B (the other rows of d) on a 0/1 column.
    Within-recording shuffle, drawn as hypergeometric counts per recording. Returns both
    one-sided p-values: p_a_higher and p_a_lower."""
    v = d[value].to_numpy().astype(int)
    g = pd.DataFrame({"unit": d.unit.to_numpy(), "a": in_a.astype(int), "v": v})
    per = g.groupby("unit").agg(n=("v", "size"), ones=("v", "sum"), m=("a", "sum"))
    per = per[(per.m > 0) & (per.m < per.n)]          # recordings with only one group can't move
    fixed = int(v[in_a].sum()) - int(g[g.unit.isin(per.index) & (g.a == 1)].v.sum())
    n_a, n_b = int(in_a.sum()), int((~in_a).sum())
    total = int(v.sum())
    s_obs = int(v[in_a].sum())
    draws = rng.hypergeometric(per.ones.to_numpy(), (per.n - per.ones).to_numpy(), per.m.to_numpy(),
                               size=(B, len(per))).sum(1) + fixed
    share_a, share_b = s_obs / n_a, (total - s_obs) / n_b
    return {"n_a": n_a, "n_b": n_b, "share_a": share_a, "share_b": share_b, "diff": share_a - share_b,
            "p_a_higher": (1 + (draws >= s_obs).sum()) / (1 + B),
            "p_a_lower": (1 + (draws <= s_obs).sum()) / (1 + B)}


def chi2_test(d: pd.DataFrame, groups: list[str], B: int, rng: np.random.Generator,
              also: dict[str, str] | None = None) -> dict:
    """Chi-square of group (column 'source') against kind, rows of d limited to `groups`.
    p from B real shuffles of the group labels within each recording. `also` maps each
    engine to a coarser group (its design); that table is tested on the same shuffles."""
    x = d[d.source.isin(groups)].sort_values("unit", kind="stable")
    u = pd.factorize(x.unit)[0].astype(float)
    g = pd.Categorical(x.source, groups).codes
    k = pd.Categorical(x.label, KINDS).codes
    K, G = len(KINDS), len(groups)
    tables = [("", np.arange(G), G)]
    if also:
        coarse = sorted(set(also[e] for e in groups), key=DESIGNS.index)
        tables.append(("design_", np.array([coarse.index(also[e]) for e in groups]), len(coarse)))

    def stats(gs: np.ndarray) -> list[float]:
        return [ek.chi2(np.bincount(m[gs] * K + k, minlength=r * K).reshape(r, K).astype(float))
                for _, m, r in tables]

    obs = stats(g)
    ge = np.zeros(len(tables))
    for _ in range(B):
        ge += np.array(stats(g[np.argsort(u + rng.random(len(u)))])) >= np.array(obs) - 1e-9
    out = {"n": len(x)}
    for (name, _, r), o, e in zip(tables, obs, ge):
        out[f"{name}chi2"] = o
        out[f"{name}p"] = (1 + e) / (1 + B)
        used = int((np.bincount(k, minlength=K) > 0).sum())   # kinds that occur in x
        out[f"{name}V"] = math.sqrt(o / (len(x) * (min(r, used) - 1)))
        out[f"{name}rows"] = r
    return out


def boot_range(d: pd.DataFrame, in_a: np.ndarray, value: str, B: int, rng: np.random.Generator,
               in_b: np.ndarray | None = None) -> tuple[float, float]:
    """95% range of group A's share (or A's share minus B's), resampling whole recordings."""
    v = d[value].to_numpy().astype(float)
    units = pd.factorize(d.unit)[0]
    R = units.max() + 1
    sa, na = np.bincount(units, v * in_a, R), np.bincount(units, in_a.astype(float), R)
    if in_b is not None:
        sb, nb = np.bincount(units, v * in_b, R), np.bincount(units, in_b.astype(float), R)
    out = np.empty(B)
    for i in range(B):
        w = np.bincount(rng.integers(0, R, R), minlength=R)
        out[i] = (w @ sa) / (w @ na) - ((w @ sb) / (w @ nb) if in_b is not None else 0)
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))


# ---------------------------------------------------------------- main

def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--b", type=int, default=10_000, help="shuffles")
    ap.add_argument("--boot", type=int, default=2_000, help="resamples of recordings")
    args = ap.parse_args()
    rng = np.random.default_rng(SEED)
    started = time.monotonic()

    allspots = labelled_spots()
    d = allspots[allspots.side == "engine"].copy()
    d["design"] = d.source.map(DESIGN)
    assert d.design.notna().all(), d.source.unique()
    print(f"{len(d):,} cleaned engine spots, labelled, {(time.monotonic() - started) / 60:.1f} min", flush=True)

    # Sanity check: the engines pooled must give error_kinds.py's engine rows.
    old = pd.read_csv(ek.OUT / "counts.csv", index_col=[0, 1])
    new = d.groupby(["corpus", "label"]).size().unstack(fill_value=0)[KINDS]
    for c in ek.CORPORA:
        assert (old.loc[(c, "engine"), KINDS].to_numpy() == new.loc[c].to_numpy()).all(), c
    print("sanity check passed: pooled engine counts match findings/error-kinds/counts.csv", flush=True)

    OUT.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------ per engine
    rows = []
    for c in ek.CORPORA:
        x = d[d.corpus == c]
        sw = x[x.kind == "swap"]
        for e in [e for e in ENGINES if e in set(x.source)]:
            xe, se = x[x.source == e], sw[sw.source == e]
            row = {"corpus": c, "engine": e, "design": DESIGN[e], "n": len(xe)}
            row.update({k: int((xe.label == k).sum()) for k in KINDS})
            row.update({f"share_{k}": (xe.label == k).mean() for k in KINDS})
            row["slip"] = xe.slip.mean()
            row["slip_lo"], row["slip_hi"] = boot_range(x, (x.source == e).to_numpy(), "slip", args.boot, rng)
            row["slip_of_swaps"] = se.slip.mean()
            row["slip_strict"] = xe.slip_strict.mean()
            row["sound_alike_of_swaps"] = se["sound"].mean()
            row["n_swaps"] = len(se)
            row["fluent"] = se.fluent.mean()
            row["fluent_lo"], row["fluent_hi"] = boot_range(sw, (sw.source == e).to_numpy(), "fluent", args.boot, rng)
            row["mean_l"] = se.l.mean()
            row["median_l"] = se.l.median()
            rows.append(row)
    per = pd.DataFrame(rows)
    per.to_csv(OUT / "counts.csv", index=False, encoding="utf-8")
    print(f"per-engine shares, {(time.monotonic() - started) / 60:.1f} min", flush=True)

    # ------------------------------------------------------------ tests
    tests = []

    def add(corpus: str, test: str, a: str, b: str, planned: str, **kw) -> None:
        tests.append({"corpus": corpus, "test": test, "a": a, "b": b, "planned": planned, **kw})

    for c in ek.CORPORA:
        x = d[d.corpus == c]
        engines = [e for e in ENGINES if e in set(x.source)]
        r = chi2_test(x, engines, args.b, rng, also=DESIGN)
        add(c, "mix_engine", "engines", "", "planned", n=r["n"], chi2=r["chi2"], V=r["V"], p=r["p"])
        add(c, "mix_design", "designs", "", "planned", n=r["n"], chi2=r["design_chi2"], V=r["design_V"],
            p=r["design_p"])
        print(f"  {c}: chi-square done, {(time.monotonic() - started) / 60:.1f} min", flush=True)

        sw = x[x.kind == "swap"]
        directional = [("fluent", sw, "LLM-based", "transducer", "higher"),
                       ("fluent", sw, "LLM-based", "encoder-decoder", "higher"),
                       ("fluent", sw, "encoder-decoder", "transducer", "higher"),
                       ("slip", x, "transducer", "LLM-based", "higher")]
        for value, data, a, b, way in directional:
            y = data[data.design.isin([a, b])]
            in_a = (y.design == a).to_numpy()
            t = share_test(y, in_a, value, args.b, rng)
            lo, hi = boot_range(y, in_a, value, args.boot, rng, in_b=~in_a)
            add(c, value, a, b, "planned", n=t["n_a"] + t["n_b"], share_a=t["share_a"], share_b=t["share_b"],
                diff=t["diff"], lo=lo, hi=hi, p=t[f"p_a_{way}"], sided=f"a {way}")

        for value, data in (("fluent", sw), ("slip", x)):
            for a, b in itertools.combinations(engines, 2):
                y = data[data.source.isin([a, b])]
                in_a = (y.source == a).to_numpy()
                t = share_test(y, in_a, value, args.b, rng)
                add(c, f"{value}_pair", a, b, "description", n=t["n_a"] + t["n_b"], share_a=t["share_a"],
                    share_b=t["share_b"], diff=t["diff"],
                    p=min(1.0, 2 * min(t["p_a_higher"], t["p_a_lower"])), sided="two")

        if c == "edacc":
            for name, grp in (("mix_within_encoder-decoder", ["Whisper", "Canary"]),
                              ("mix_within_LLM-based", ["Qwen3", "Nemotron", "Granite"])):
                r = chi2_test(x, grp, args.b, rng)
                add(c, name, "+".join(grp), "", "EdAcc check", n=r["n"], chi2=r["chi2"], V=r["V"], p=r["p"])
            for name, grp in (("mix_between_designs_one_each", ["Parakeet", "Whisper", "Qwen3"]),):
                r = chi2_test(x, grp, args.b, rng)
                add(c, name, "+".join(grp), "", "EdAcc check", n=r["n"], chi2=r["chi2"], V=r["V"], p=r["p"])
        print(f"  {c}: tested, {(time.monotonic() - started) / 60:.1f} min", flush=True)

    t = pd.DataFrame(tests)
    t["p_holm"] = np.nan
    for (test, a, b, planned), grp in t.groupby(["test", "a", "b", "planned"]):
        if planned == "planned":                         # Holm across the four data sets
            t.loc[grp.index, "p_holm"] = ek.holm(grp.p.tolist())
    for (c, test), grp in t[t.planned == "description"].groupby(["corpus", "test"]):
        t.loc[grp.index, "p_holm"] = ek.holm(grp.p.tolist())   # Holm across the pairs
    t.to_csv(OUT / "tests.csv", index=False, encoding="utf-8")

    # ------------------------------------------------------------ exploratory: word pairs
    pairs = []
    for e in ENGINES:
        y = d[(d.corpus == "scotus") & (d.source == e) & (d.kind == "swap")]
        if not len(y):
            continue
        for what, z in (("slip", y[y.slip == 1]), ("other_swap", y[y.label == "other_swap"]),
                        ("fluent other_swap", y[(y.label == "other_swap") & (y.fluent == 1)])):
            top = z.groupby(["wrong", "right"]).size().sort_values(ascending=False).head(8)
            pairs.append(f"  {e:<9} {what:<18} " + ", ".join(f"{w}/{r} {n}" for (w, r), n in top.items()))

    # ------------------------------------------------------------ summary
    L = [f"Hypothesis 2b, error kinds by engine and design ({time.strftime('%d %b %Y')}). "
         f"{len(d):,} cleaned engine spots; {args.b:,} shuffles within recordings; ranges from "
         f"{args.boot:,} resamples of recordings; Holm across the four data sets for planned tests.",
         "Sanity check passed: the engines pooled reproduce findings/error-kinds/counts.csv.", ""]
    cols = ["n"] + [f"share_{k}" for k in KINDS] + ["slip", "fluent", "mean_l"]
    for c in ek.CORPORA:
        L.append(f"{ek.NAMES[c]}: share of each engine's spots (slip and fluent with 95% ranges)")
        L.append("  " + f"{'engine':<10}{'design':<17}{'n':>7}" + "".join(f"{k[:9]:>10}" for k in KINDS)
                 + f"{'slips':>22}{'fluent':>22}{'mean l':>8}")
        for _, r in per[per.corpus == c].iterrows():
            L.append("  " + f"{r.engine:<10}{r.design:<17}{r.n:>7,}"
                     + "".join(f"{pct(r[f'share_{k}']):>10}" for k in KINDS)
                     + f"{pct(r.slip):>7} [{pct(r.slip_lo)}, {pct(r.slip_hi)}]".rjust(22)
                     + f"{pct(r.fluent):>7} [{pct(r.fluent_lo)}, {pct(r.fluent_hi)}]".rjust(22)
                     + f"{r.mean_l:>+8.2f}")
        L.append("")
    L.append("Planned tests")
    for c in ek.CORPORA:
        L.append(f"  {ek.NAMES[c]}")
        for _, r in t[(t.corpus == c) & (t.planned == "planned")].iterrows():
            if r.test.startswith("mix"):
                L.append(f"    {r.test:<12} chi2 {r.chi2:,.0f}, V {r.V:.3f}, p {r.p:.4f} (Holm {r.p_holm:.4f})")
            else:
                L.append(f"    {r.test:<7} {r.a} vs {r.b}: {pct(r.share_a)} vs {pct(r.share_b)}, "
                         f"diff {100 * r['diff']:+.1f} points [{100 * r.lo:+.1f}, {100 * r.hi:+.1f}], "
                         f"p ({r.sided}) {r.p:.4f} (Holm {r.p_holm:.4f})")
    L += ["", "EdAcc: within a design and between designs (description)"]
    for _, r in t[t.planned == "EdAcc check"].iterrows():
        L.append(f"  {r.test:<32} {r.a:<24} n {r.n:>6,}  chi2 {r.chi2:>6,.0f}  V {r.V:.3f}  p {r.p:.4f}")
    L += ["", "Pairs of engines (description; two-sided, Holm across pairs within a data set)"]
    for c in ek.CORPORA:
        for test in ("fluent_pair", "slip_pair"):
            L.append(f"  {ek.NAMES[c]}, {test.replace('_pair', '')}")
            for _, r in t[(t.corpus == c) & (t.test == test)].iterrows():
                L.append(f"    {r.a:>9} {pct(r.share_a):>6} vs {r.b:<9} {pct(r.share_b):>6}  "
                         f"diff {100 * r['diff']:+5.1f}  p {r.p:.4f} (Holm {r.p_holm:.4f})")
    L += ["", "Exploratory, after the planned tests: strict slips (sound-alikes out) and sound-alike swaps"]
    for c in ek.CORPORA:
        L.append(f"  {ek.NAMES[c]}: " + "; ".join(
            f"{r.engine} {pct(r.slip_strict)} / {pct(r.sound_alike_of_swaps)}" for _, r in per[per.corpus == c].iterrows()))
    L += ["", "Exploratory, after the planned tests: the mix of the five swap kinds only (omitted and "
          "added left out), engine against kind"]
    for c in ek.CORPORA:
        x = d[(d.corpus == c) & (d.kind == "swap")]
        engines = [e for e in ENGINES if e in set(x.source)]
        r = chi2_test(x, engines, args.b, rng, also=DESIGN)
        line = (f"  {ek.NAMES[c]}: engines V {r['V']:.3f} (p {r['p']:.4f}); designs V {r['design_V']:.3f} "
                f"(p {r['design_p']:.4f})")
        if c == "edacc":
            for name, grp in (("within encoder-decoder", ["Whisper", "Canary"]),
                              ("within LLM-based", ["Qwen3", "Nemotron", "Granite"]),
                              ("one of each design", ["Parakeet", "Whisper", "Qwen3"])):
                q = chi2_test(x, grp, args.b, rng)
                line += f"; {name} V {q['V']:.3f} (p {q['p']:.4f})"
        L.append(line)
    L += ["", "Exploratory: the two primary directional tests without the swaps that recur in 3+ "
          "recordings (the 'repeated' flag, as in hypothesis 2)"]
    for c in ek.CORPORA:
        x = d[(d.corpus == c) & ~d.repeated]
        sw = x[x.kind == "swap"]
        parts = []
        for value, data, a, b in (("fluent", sw, "LLM-based", "transducer"), ("slip", x, "transducer", "LLM-based")):
            y = data[data.design.isin([a, b])]
            q = share_test(y, (y.design == a).to_numpy(), value, args.b, rng)
            parts.append(f"{value} {a} {pct(q['share_a'])} vs {b} {pct(q['share_b'])}, p {q['p_a_higher']:.4f}")
        L.append(f"  {ek.NAMES[c]}: " + "; ".join(parts))
    L += ["", "Exploratory: top word pairs per engine, Supreme Court (engine's word / majority's word, count)"]
    L += pairs
    text = "\n".join(L)
    (OUT / "summary.txt").write_text(text + "\n", encoding="utf-8")
    print(text)
    print(f"\ndone in {(time.monotonic() - started) / 60:.1f} min")
    return 0


if __name__ == "__main__":
    sys.exit(main())
