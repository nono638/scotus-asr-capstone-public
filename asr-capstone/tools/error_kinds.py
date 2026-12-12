"""Hypothesis 2: do the record's errors and the engines' errors differ in kind?

The plan is hypothesis-tests.md and the formulas are hypothesis-math.md (26 Nov 2026). Noah
predicted that a person's errors are mostly slips (a mis-stroke, a typo) and an engine's are
more often a language model's guess: a fluent, likely word in place of what was said.

The spots
---------
The meaning study's spots (findings/error-meaning/flagged.csv.gz): one side, the record or a
single engine, stands alone against the rest on a one-word change. Only cleaned spots are used
(any_reason False: no dialect, conventions, names, answer words or overlapping speech). The
lone side's word is "wrong" and the majority's word is "right". That is presumed, not heard.

The labels, the same rules for both sides
-----------------------------------------
omitted / added come from the spot itself. A swap gets the first of these that fits, using the
measures in tools/find_typos.py:
  word_form      the same word in another form ("say"/"said", "cost"/"costs")
  not_a_word     the lone word is not a known word, the right one is, spelled within 2
  one_letter     both words, spelled 1 apart, not sounding alike
  plover_close   both words, 4+ letters, 0-1 keys apart in Plover's steno dictionary
  other_swap     any other swap: a different, real word (a real-word swap)
Slips are not_a_word and one_letter: neither depends on anyone's steno dictionary.

Correction, 30 Nov 2026 (Noah). The label plover_close was steno_one_key and counted as a slip.
It no longer is. Plover is one open dictionary, not a reference: every court reporter builds
their own, and many of its entries are briefs (arbitrary short forms), so "one key apart in
Plover" says little about what was one key apart on the reporter's machine. It also catches
sound-alikes, since much of steno is written by sound. It is kept as a description only, and
one_letter now comes before it, so a pair that fits both is a one-letter slip. The first run's
results are in findings/error-kinds/superseded-plover-slips-2026-11-30/.

A known word is in Plover's dictionary, or was written by at least two different transcripts
(the record or an engine) at least three times in all. Counting every transcript, not only the
engines as find_typos.py does, so neither side vouches for its own spellings. A spelling only
one transcriber ever uses stays unknown, whichever side it is.

The tests, per data set (Supreme Court the main test, the other three replications, Holm)
-----------------------------------------------------------------------------------------
- Mix of kinds: chi-square of side against kind. p from 10,000 permutations that shuffle the
  side labels among the spots of each recording. Cramer's V for size.
- Slips: D = slip share of the record's spots minus the engines'. One-sided permutation p.
- More likely word: GPT-2 (run on the processor) scores each swap's passage with the lone word
  and with the majority's word; l = log P(with lone) - log P(with majority). D_l = share of
  engine swaps with l > 0 minus the record's. One-sided permutation p.
Ranges are 95% from resampling whole recordings (2,000 times).

Run:  python tools/error_kinds.py [--b 10000]
Writes findings/error-kinds/ (counts.csv, tests.csv, summary.txt); caches in its cache/.
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import pickle
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import jellyfish
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import find_typos as ft  # noqa: E402
import lineup  # noqa: E402

FLAGGED = lineup.FINDINGS / "error-meaning" / "flagged.csv.gz"
OUT = lineup.FINDINGS / "error-kinds"
CACHE = OUT / "cache"
VOCAB = CACHE / "vocab.pkl.gz"
LM_SCORES = CACHE / "gpt2-scores.csv.gz"
LM = "openai-community/gpt2"
SEED = 698
KINDS = ["not_a_word", "one_letter", "plover_close", "word_form", "other_swap", "omitted", "added"]
SLIPS = {"not_a_word", "one_letter"}
CORPORA = ["scotus", "coraal", "edacc", "earnings22"]
NAMES = {"scotus": "Supreme Court", "coraal": "CORAAL", "edacc": "EdAcc", "earnings22": "Earnings-22"}
KEY = ["corpus", "part", "recording", "pos", "source", "kind"]


# ---------------------------------------------------------------- the spots

def spots() -> pd.DataFrame:
    d = pd.read_csv(FLAGGED, low_memory=False, dtype={"recording": str, "part": str},
                    keep_default_na=False, na_values={"weight": [""], "distance": [""], "moved": [""],
                                                      "contradiction": [""]})
    for c in ("any_reason", "repeated", "word_form"):
        d[c] = d[c].astype(str).eq("True")
    d = d[~d.any_reason].reset_index(drop=True)
    d["unit"] = d.corpus + "/" + d.part + "/" + d.recording
    return d


# ---------------------------------------------------------------- known words

def _count(job: dict) -> dict[str, Counter]:
    lined = lineup.load(job)
    names = list(lined)
    first = lined[names[0]][2]
    out = {"record": Counter(first.reference.tokens)}
    for n in names:
        out[n] = Counter(lined[n][2].hypothesis.tokens)
    return out


def vocab(units: set[str], workers: int = 6) -> dict[str, dict[str, int]]:
    """Per word, how often each transcript (record, each engine) wrote it, over the recordings
    the spots come from. Cached."""
    if VOCAB.exists():
        return pickle.loads(gzip.decompress(VOCAB.read_bytes()))
    jobs = [j for c in CORPORA for j in lineup.recordings(c)
            if f"{j['corpus']}/{j['term']}/{j['docket']}" in units]
    by_word: dict[str, Counter] = defaultdict(Counter)
    started = time.monotonic()
    with ProcessPoolExecutor(workers) as pool:
        for i, counts in enumerate(pool.map(_count, jobs, chunksize=4), 1):
            for source, c in counts.items():
                for w, n in c.items():
                    by_word[w][source] += n
            if i % 100 == 0 or i == len(jobs):
                print(f"  counted {i}/{len(jobs)} recordings, {(time.monotonic() - started) / 60:.1f} min",
                      flush=True)
    out = {w: dict(c) for w, c in by_word.items()}
    CACHE.mkdir(parents=True, exist_ok=True)
    VOCAB.write_bytes(gzip.compress(pickle.dumps(out), 3))
    return out


def known_words(counts: dict[str, dict[str, int]], outlines: dict) -> set[str]:
    extra = {w for w, c in counts.items() if len(c) >= 2 and sum(c.values()) >= 3}
    return set(outlines) | extra


# ---------------------------------------------------------------- labels

def label(kind: str, wrong: str, right: str, known: set[str], outlines: dict, memo: dict) -> str:
    if kind != "swap":
        return kind
    k = (wrong, right)
    if k in memo:
        return memo[k]
    a, b = wrong, right
    spell = jellyfish.damerau_levenshtein_distance(a, b)
    sound = jellyfish.metaphone(a) == jellyfish.metaphone(b)
    a_word, b_word = a in known, b in known
    if ft.word_form(a, b):
        out = "word_form"
    elif not a_word and b_word and spell <= 2:
        out = "not_a_word"
    elif a_word and b_word and spell == 1 and not sound:
        out = "one_letter"
    elif (a_word and b_word and min(len(a), len(b)) >= 4
          and (s := ft.steno_distance(a, b, outlines)) is not None and s <= 1):
        out = "plover_close"
    else:
        out = "other_swap"
    memo[k] = out
    return out


# ---------------------------------------------------------------- GPT-2

def lm_scores(d: pd.DataFrame, batch: int = 64) -> pd.Series:
    """l for every swap, cached by spot key."""
    swaps = d[d.kind == "swap"]
    have = pd.read_csv(LM_SCORES, dtype={"recording": str, "part": str}, keep_default_na=False) \
        if LM_SCORES.exists() else pd.DataFrame(columns=KEY + ["l"])
    have["pos"] = have.pos.astype(int) if len(have) else have.pos
    merged = swaps[KEY].merge(have, on=KEY, how="left")
    todo = swaps[merged.l.isna().to_numpy()]
    if len(todo):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        torch.set_num_threads(8)
        tok = AutoTokenizer.from_pretrained(LM)
        model = AutoModelForCausalLM.from_pretrained(LM).eval()
        bos = tok.bos_token_id

        def logp(texts: list[str]) -> list[float]:
            ids = [[bos] + tok.encode(" " + t) for t in texts]
            n = max(map(len, ids))
            x = torch.full((len(ids), n), bos)
            m = torch.zeros((len(ids), n), dtype=torch.long)
            for i, s in enumerate(ids):
                x[i, :len(s)] = torch.tensor(s)
                m[i, :len(s)] = 1
            with torch.inference_mode():
                lp = torch.log_softmax(model(input_ids=x, attention_mask=m).logits[:, :-1].float(), -1)
            got = lp.gather(2, x[:, 1:, None])[..., 0] * m[:, 1:]
            return got.sum(1).tolist()

        texts = list(todo.window_wrong) + list(todo.window_right)
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        scores = [0.0] * len(texts)
        started = time.monotonic()
        for k in range(0, len(order), batch):
            idx = order[k:k + batch]
            for i, s in zip(idx, logp([texts[i] for i in idx])):
                scores[i] = s
            if (k // batch) % 200 == 0:
                print(f"  GPT-2 {k}/{len(order)} passages, {(time.monotonic() - started) / 60:.1f} min",
                      flush=True)
        n = len(todo)
        new = todo[KEY].copy()
        new["l"] = [round(scores[i] - scores[n + i], 4) for i in range(n)]
        have = pd.concat([have, new], ignore_index=True)
        CACHE.mkdir(parents=True, exist_ok=True)
        have.to_csv(LM_SCORES, index=False, encoding="utf-8")
        merged = swaps[KEY].merge(have, on=KEY, how="left")
    return pd.Series(merged.l.astype(float).to_numpy(), index=swaps.index)


# ---------------------------------------------------------------- statistics

def chi2(table: np.ndarray) -> float:
    table = table[:, table.sum(0) > 0]
    e = table.sum(1, keepdims=True) * table.sum(0, keepdims=True) / table.sum()
    return float(((table - e) ** 2 / e).sum())


def within(units: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """A permutation that shuffles positions only among rows of the same unit. Rows must be
    sorted by unit."""
    return np.lexsort((rng.random(len(units)), units))


def perm_test(d: pd.DataFrame, B: int, rng: np.random.Generator) -> dict:
    """Chi-square and slip-share difference, with within-recording permutation p-values."""
    d = d.sort_values("unit", kind="stable")
    u = pd.factorize(d.unit)[0]
    side = (d.side.to_numpy() == "engine").astype(int)   # 0 record, 1 engine
    k = pd.Categorical(d.label, KINDS).codes
    slip = np.isin(d.label.to_numpy(), list(SLIPS))
    K = len(KINDS)

    def stats(s: np.ndarray) -> tuple[float, float]:
        t = np.bincount(s * K + k, minlength=2 * K).reshape(2, K).astype(float)
        nr, ne = (s == 0).sum(), (s == 1).sum()
        return chi2(t), slip[s == 0].sum() / nr - slip[s == 1].sum() / ne

    x_obs, d_obs = stats(side)
    ge_x = ge_d = 0
    for _ in range(B):
        s = side[within(u, rng)]
        x, dd = stats(s)
        ge_x += x >= x_obs - 1e-9
        ge_d += dd >= d_obs - 1e-12
    return {"n": len(d), "chi2": x_obs, "p_chi2": (1 + ge_x) / (1 + B), "V": math.sqrt(x_obs / len(d)),
            "D_slip": d_obs, "p_slip": (1 + ge_d) / (1 + B)}


def perm_share(d: pd.DataFrame, col: str, B: int, rng: np.random.Generator, lean: str = "record") -> dict:
    """One-sided within-recording permutation test that a 0/1 column's share is higher on the
    side `lean`. Exploratory variants (26 Nov 2026), not part of the planned tests."""
    d = d.sort_values("unit", kind="stable")
    u = pd.factorize(d.unit)[0]
    side = (d.side.to_numpy() == "engine").astype(int)
    v = d[col].to_numpy().astype(bool)
    sign = 1 if lean == "record" else -1

    def stat(s: np.ndarray) -> float:
        return sign * (v[s == 0].mean() - v[s == 1].mean())

    obs = stat(side)
    ge = sum(stat(side[within(u, rng)]) >= obs - 1e-12 for _ in range(B))
    return {"record": v[side == 0].mean(), "engine": v[side == 1].mean(), "p": (1 + ge) / (1 + B)}


def perm_lm(d: pd.DataFrame, B: int, rng: np.random.Generator) -> dict:
    d = d.dropna(subset=["l"]).sort_values("unit", kind="stable")
    u = pd.factorize(d.unit)[0]
    side = (d.side.to_numpy() == "engine").astype(int)
    up = d.l.to_numpy() > 0

    def stat(s: np.ndarray) -> float:
        return up[s == 1].mean() - up[s == 0].mean()

    obs = stat(side)
    ge = sum(stat(side[within(u, rng)]) >= obs - 1e-12 for _ in range(B))
    return {"n_swaps": len(d), "more_likely_engine": up[side == 1].mean(),
            "more_likely_record": up[side == 0].mean(), "D_l": obs, "p_l": (1 + ge) / (1 + B),
            "mean_l_engine": d.l[side == 1].mean(), "mean_l_record": d.l[side == 0].mean()}


def boot_ci(d: pd.DataFrame, value: str, B: int, rng: np.random.Generator) -> tuple[float, float]:
    """95% range of (record share - engine share) of a 0/1 column, resampling whole recordings.
    For the LM measure the sign is flipped by the caller."""
    g = d.groupby(["unit", "side"])[value].agg(["sum", "count"]).unstack(fill_value=0)
    s_r, n_r = g[("sum", "record")].to_numpy(), g[("count", "record")].to_numpy()
    s_e, n_e = g[("sum", "engine")].to_numpy(), g[("count", "engine")].to_numpy()
    out = []
    for _ in range(B):
        w = np.bincount(rng.integers(0, len(g), len(g)), minlength=len(g))
        out.append((w @ s_r) / (w @ n_r) - (w @ s_e) / (w @ n_e))
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))


def holm(ps: list[float]) -> list[float]:
    """Holm-adjusted p-values: reject where adjusted p <= alpha."""
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    adj, run = [0.0] * m, 0.0
    for j, i in enumerate(order):
        run = max(run, min(1.0, (m - j) * ps[i]))
        adj[i] = run
    return adj


def steno_vs_typists(d: pd.DataFrame, B: int, rng: np.random.Generator) -> dict:
    """The record's mix on the Supreme Court (stenographers) against the other three records
    (typists). Whole recordings are shuffled between the two groups."""
    r = d[d.side == "record"]
    units = r.unit.unique()
    steno = np.array([x.startswith("scotus/") for x in units])
    k = pd.Categorical(r.label, KINDS).codes
    ui = pd.Categorical(r.unit, units).codes
    per = np.zeros((len(units), len(KINDS)))
    np.add.at(per, (ui, k), 1)

    def stat(g: np.ndarray) -> float:
        return chi2(np.vstack([per[g].sum(0), per[~g].sum(0)]))

    obs = stat(steno)
    ge = sum(stat(rng.permutation(steno)) >= obs - 1e-9 for _ in range(B))
    share = lambda g: per[g].sum(0) / per[g].sum()  # noqa: E731
    return {"chi2": obs, "p": (1 + ge) / (1 + B), "V": math.sqrt(obs / per.sum()),
            "steno": dict(zip(KINDS, share(steno))), "typists": dict(zip(KINDS, share(~steno)))}


# ---------------------------------------------------------------- the listening check

def listened(known: set[str], outlines: dict, memo: dict) -> pd.DataFrame:
    """The same labels on the spots Noah's listening settled (findings/whose-error/)."""
    import context_judge as cj
    import whose_error as we
    done = {i["item"] for i in we.items() if i["stage"] == "done"}
    a = we.answers().set_index("item")
    q = we.queue()
    rows = []
    for item in sorted(done):
        verdict = a.loc[item, "verdict"]
        if verdict not in ("record", "engines"):
            continue
        v = {s: ("" if t == cj.NOTHING else t) for s, t in cj.versions(q.loc[item]).items()}
        side = "record" if verdict == "engines" else "engine"
        wrong, right = (v["record"], v["engines"]) if side == "record" else (v["engines"], v["record"])
        w, r = ft.as_compared(wrong) if wrong else [], ft.as_compared(right) if right else []
        if len(w) == 1 and len(r) == 1:
            lab = label("swap", w[0], r[0], known, outlines, memo)
        elif not w and len(r) == 1:
            lab = "omitted"
        elif len(w) == 1 and not r:
            lab = "added"
        else:
            lab = "longer"
        rows.append({"item": item, "stratum": q.loc[item, "stratum"], "corpus": q.loc[item, "corpus"],
                     "side": side, "wrong": wrong, "right": right, "label": lab,
                     "heard_as": a.loc[item, "record_kind"] or ""})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- main

def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--b", type=int, default=10_000, help="permutations")
    ap.add_argument("--boot", type=int, default=2_000, help="resamples of recordings")
    ap.add_argument("--no-lm", action="store_true")
    args = ap.parse_args()
    rng = np.random.default_rng(SEED)
    started = time.monotonic()

    d = spots()
    print(f"{len(d):,} cleaned spots in {d.unit.nunique():,} recordings", flush=True)
    outlines = ft.load_plover()
    counts = vocab(set(d.unit))
    known = known_words(counts, outlines)
    print(f"known words: {len(known):,} ({len(outlines):,} from Plover)", flush=True)
    memo: dict = {}
    d["label"] = [label(k, str(w), str(r), known, outlines, memo)
                  for k, w, r in zip(d.kind, d.wrong, d.right)]
    d["slip"] = d.label.isin(SLIPS).astype(int)
    # Exploratory (26 Nov 2026, after the first look): a swap whose two words sound alike
    # (Metaphone codes match) is a hearing as much as a slip; "council" for "counsel" is one
    # steno key apart but is an engine's homophone. Strict slips leave sound-alikes out.
    d["sound"] = [int(k == "swap" and lab != "word_form" and jellyfish.metaphone(str(w)) == jellyfish.metaphone(str(r)))
                  for k, lab, w, r in zip(d.kind, d.label, d.wrong, d.right)]
    d["slip_strict"] = (d.slip.astype(bool) & ~d["sound"].astype(bool)).astype(int)
    if not args.no_lm:
        d["l"] = lm_scores(d)
        d["up"] = (d.l > 0).astype(float).where(d.l.notna())
    print(f"labelled, {(time.monotonic() - started) / 60:.1f} min", flush=True)

    OUT.mkdir(parents=True, exist_ok=True)
    counts_t = d.groupby(["corpus", "side", "label"]).size().unstack(fill_value=0)[KINDS]
    counts_t.to_csv(OUT / "counts.csv", encoding="utf-8")

    rows = []
    for c in CORPORA:
        x = d[d.corpus == c]
        row = {"corpus": c, **perm_test(x, args.b, rng)}
        row["slip_record"] = x[x.side == "record"].slip.mean()
        row["slip_engine"] = x[x.side == "engine"].slip.mean()
        row["D_slip_lo"], row["D_slip_hi"] = boot_ci(x, "slip", args.boot, rng)
        sw = x[x.kind == "swap"]
        row["slip_of_swaps_record"] = sw[sw.side == "record"].slip.mean()
        row["slip_of_swaps_engine"] = sw[sw.side == "engine"].slip.mean()
        for name, col, lean in (("strict", "slip_strict", "record"), ("sound", "sound", "engine")):
            row.update({f"{name}_{k}": v for k, v in perm_share(x, col, args.b, rng, lean).items()})
        nr = x[~x.repeated]
        row.update({f"{k}_norepeat": v for k, v in perm_test(nr, args.b, rng).items()
                    if k in ("chi2", "p_chi2", "V", "D_slip", "p_slip")})
        if not args.no_lm:
            row.update(perm_lm(sw, args.b, rng))
            lo, hi = boot_ci(sw.dropna(subset=["up"]), "up", args.boot, rng)
            row["D_l_lo"], row["D_l_hi"] = -hi, -lo
        rows.append(row)
        print(f"  {c}: tested, {(time.monotonic() - started) / 60:.1f} min", flush=True)
    t = pd.DataFrame(rows)
    for col in ("p_chi2", "p_slip", "p_l"):
        if col in t:
            t[col + "_holm"] = holm(t[col].tolist())
    t.to_csv(OUT / "tests.csv", index=False, encoding="utf-8")

    sv = steno_vs_typists(d, args.b, rng)
    chk = listened(known, outlines, memo)
    chk.to_csv(OUT / "listened.csv", index=False, encoding="utf-8")

    # ------------------------------------------------------------ summary
    L = [f"Hypothesis 2, error kinds by side ({time.strftime('%d %b %Y')}). "
         f"{len(d):,} cleaned spots; {args.b:,} permutations within recordings; one-sided where "
         f"directional; Holm across the four data sets.", ""]
    for c in CORPORA:
        L.append(f"{NAMES[c]}: share of each side's spots")
        sub = counts_t.loc[c]
        share = sub.div(sub.sum(axis=1), axis=0)
        L.append("  " + "".join(f"{k:>15}" for k in ["side", "n"] + KINDS))
        for s in ("record", "engine"):
            L.append("  " + f"{s:>15}{int(sub.loc[s].sum()):>15,}" + "".join(f"{pct(v):>15}" for v in share.loc[s]))
        L.append("")
    L.append("Tests")
    for _, r in t.iterrows():
        L.append(f"  {NAMES[r.corpus]}: chi2 {r.chi2:,.0f}, p {r.p_chi2:.4f} (Holm {r.p_chi2_holm:.4f}), "
                 f"V {r.V:.3f}")
        L.append(f"    slips: record {pct(r.slip_record)}, engines {pct(r.slip_engine)}, "
                 f"D {100 * r.D_slip:+.1f} points [{100 * r.D_slip_lo:+.1f}, {100 * r.D_slip_hi:+.1f}], "
                 f"p {r.p_slip:.4f} (Holm {r.p_slip_holm:.4f}); of swaps only: record "
                 f"{pct(r.slip_of_swaps_record)}, engines {pct(r.slip_of_swaps_engine)}")
        L.append(f"    without repeated pairs: chi2 {r.chi2_norepeat:,.0f}, p {r.p_chi2_norepeat:.4f}, "
                 f"V {r.V_norepeat:.3f}; D {100 * r.D_slip_norepeat:+.1f} points, p {r.p_slip_norepeat:.4f}")
        L.append(f"    exploratory: strict slips (sound-alikes out) record {pct(r.strict_record)}, engines "
                 f"{pct(r.strict_engine)}, p {r.strict_p:.4f}; sound-alike swaps record {pct(r.sound_record)}, "
                 f"engines {pct(r.sound_engine)}, p (engines more) {r.sound_p:.4f}")
        if "p_l" in r:
            L.append(f"    more likely word ({int(r.n_swaps):,} swaps): engines {pct(r.more_likely_engine)}, "
                     f"record {pct(r.more_likely_record)}, D {100 * r.D_l:+.1f} points "
                     f"[{100 * r.D_l_lo:+.1f}, {100 * r.D_l_hi:+.1f}], p {r.p_l:.4f} (Holm {r.p_l_holm:.4f}); "
                     f"mean l engines {r.mean_l_engine:+.2f}, record {r.mean_l_record:+.2f}")
    L += ["", f"Stenographer (Supreme Court record) against typists (the other three records): chi2 "
          f"{sv['chi2']:,.0f}, p {sv['p']:.4f} (whole recordings shuffled), V {sv['V']:.3f}",
          "  " + "".join(f"{k:>15}" for k in ["", *KINDS]),
          "  " + f"{'steno':>15}" + "".join(f"{pct(sv['steno'][k]):>15}" for k in KINDS),
          "  " + f"{'typists':>15}" + "".join(f"{pct(sv['typists'][k]):>15}" for k in KINDS), ""]
    L.append(f"Listening check: {len(chk)} spots whose side Noah's listening settled")
    if len(chk):
        L.append(chk.groupby(["side", "label"]).size().unstack(fill_value=0).to_string())
        rk = chk[(chk.side == "record") & (chk.heard_as != "")]
        if len(rk):
            L.append("Record errors: Noah's 'slip / misheard' against the label")
            L.append(pd.crosstab(rk.label, rk.heard_as).to_string())
    text = "\n".join(L)
    (OUT / "summary.txt").write_text(text + "\n", encoding="utf-8")
    print(text)
    print(f"\ndone in {(time.monotonic() - started) / 60:.1f} min")
    return 0


if __name__ == "__main__":
    sys.exit(main())
