"""How far do the two AI judges agree on "does this change the meaning?" (prompt 0.4)?

Claude Sonnet answered every case in full-v1. Qwen 3.8 27B, run on the local card,
answered a target list drawn on 30 October 2026 (findings/judge/qwen-targets-v1.csv):
every case Sonnet then called "changed" or "opposite", and a random 10% of the rest.
So the cases both judges read are not a fair draw of all cases. To speak about all
cases, each case in the random part counts for about ten (one over its sampling rate).

The target list was drawn from the 37,261 cases full-v1 had on 30 October (ids up to
f37261). Cases added since, such as every Nemotron case, are not on it, so the weighted
figures describe the old cases that are still counted, not the newer ones.

Results go to findings/judge/qwen-vs-sonnet.md (written by hand from this output).

    python tools/qwen_vs_sonnet.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

JUDGE = Path(__file__).resolve().parent.parent / "findings" / "judge"
LABELS = ["same", "reworded", "garbled", "changed", "opposite"]
MATTERS = ["changed", "opposite"]          # the site's "change of meaning"
LAST_OLD_CASE = 37261                      # full-v1 had f00001-f37261 when targets were drawn
SEED = 2026
REPS = 1000


def answers(path: Path, tag: str) -> pd.DataFrame:
    """One judge's valid meaning answers: label, severity and reason per case."""
    a = pd.read_csv(path, dtype=str, keep_default_na=False)
    a = a[(a.ask == "meaning") & (a.valid == "True")]
    j = a.answer.map(json.loads)
    return pd.DataFrame({"case": a.case.values,
                         f"{tag}": j.map(lambda x: x.get("meaning")).values,
                         f"{tag}_sev": pd.to_numeric(j.map(lambda x: x.get("severity")), errors="coerce").values,
                         f"{tag}_why": j.map(lambda x: x.get("reason", "")).values}).set_index("case")


def load() -> pd.DataFrame:
    cases = pd.read_csv(JUDGE / "full-v1.csv", dtype=str, keep_default_na=False)
    cases = cases[~cases.not_counted.str.startswith("gone")].set_index("case")
    t = cases.join(answers(JUDGE / "answers-claude-sonnet-5-5-full-v1.csv", "s"))
    t = t.join(answers(JUDGE / "answers-qwen3.8-27b-full-v1.csv", "q"))
    targets = pd.read_csv(JUDGE / "qwen-targets-v1.csv", dtype=str).set_index("case")
    t["why"] = targets.why.reindex(t.index)
    t["old"] = t.index.str[1:].astype(int) <= LAST_OLD_CASE
    return t


def design(t: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """The cases Qwen read from the target list, each with its weight."""
    old = t[t.old]
    census = old[old.why == "Sonnet: changed or opposite"]
    rest_all = old[old.why != "Sonnet: changed or opposite"]          # the stratum the 10% came from
    drawn = old[old.why == "random 10% of the rest"]
    targets = pd.read_csv(JUDGE / "qwen-targets-v1.csv", dtype=str)
    n_census = (targets.why == "Sonnet: changed or opposite").sum()
    n_drawn = (targets.why == "random 10% of the rest").sum()
    info = {"rate_at_draw": n_drawn / (LAST_OLD_CASE - n_census),
            "rate_now": len(drawn) / len(rest_all),
            "census": len(census), "drawn": len(drawn), "rest": len(rest_all), "old": len(old)}
    d = pd.concat([census, drawn]).copy()
    assert d.q.notna().all() and d.s.notna().all(), "a target case is missing an answer"
    d["w"] = np.where(d.why == "random 10% of the rest", 1 / info["rate_now"], 1.0)
    return d, info


# --- weighted shares, with a bootstrap over recordings --------------------------------

def share(d: pd.DataFrame, num: pd.Series, den: pd.Series) -> tuple[float, int, float, float]:
    """Weighted share num/den over d, the unweighted count in den, and a 95% interval
    from resampling whole recordings (cases from one recording rise and fall together)."""
    w = d.w.to_numpy()
    rec = d.recording.to_numpy()
    num, den = num.to_numpy(dtype=bool), den.to_numpy(dtype=bool)
    nu = pd.Series(w * (num & den)).groupby(rec).sum()
    de = pd.Series(w * den).groupby(rec).sum()
    est = nu.sum() / de.sum()
    rng = np.random.default_rng(SEED)
    pick = rng.multinomial(len(nu), np.full(len(nu), 1 / len(nu)), size=REPS)
    boot = (pick @ nu.to_numpy()) / (pick @ de.to_numpy())
    lo, hi = np.nanpercentile(boot, [2.5, 97.5])
    return est, int(den.sum()), lo, hi


def kappa(m: np.ndarray) -> float:
    m = m / m.sum()
    po = np.trace(m)
    pe = (m.sum(1) * m.sum(0)).sum()
    return (po - pe) / (1 - pe)


def confusion(d: pd.DataFrame, weighted: bool) -> pd.DataFrame:
    vals = d.w if weighted else pd.Series(1.0, index=d.index)
    m = pd.crosstab(d.s, d.q, values=vals, aggfunc="sum").reindex(index=LABELS, columns=LABELS).fillna(0)
    return m


def kappa_ci(d: pd.DataFrame, labels: list, s: pd.Series, q: pd.Series) -> tuple[float, float, float]:
    """Cohen's kappa on the weighted table of s against q, with a recording bootstrap."""
    k = len(labels)
    idx = s.map({l: i for i, l in enumerate(labels)}) * k + q.map({l: i for i, l in enumerate(labels)})
    per = np.zeros((d.recording.nunique(), k * k))
    recs = {r: i for i, r in enumerate(d.recording.unique())}
    np.add.at(per, (d.recording.map(recs).to_numpy(), idx.to_numpy()), d.w.to_numpy())
    est = kappa(per.sum(0).reshape(k, k))
    rng = np.random.default_rng(SEED)
    pick = rng.multinomial(len(per), np.full(len(per), 1 / len(per)), size=REPS)
    boot = [kappa(row.reshape(k, k)) for row in pick @ per]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return est, lo, hi


def pct(x: tuple) -> str:
    est, n, lo, hi = x
    return f"{est:.0%} ({lo:.0%}-{hi:.0%}), n={n:,}"


def md(df: pd.DataFrame, fmt="{:,.0f}") -> str:
    cols = [str(c) for c in df.columns]
    out = ["| " + (df.index.name or "") + " | " + " | ".join(cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for i, row in df.iterrows():
        out.append(f"| {i} | " + " | ".join(fmt.format(v) if isinstance(v, (int, float, np.integer, np.floating)) else str(v) for v in row) + " |")
    return "\n".join(out)


def main() -> int:
    t = load()
    d, info = design(t)
    both = t.s.notna() & t.q.notna()
    print("## Coverage\n")
    print(f"counted cases {len(t):,}; Sonnet answered {t.s.notna().sum():,}; Qwen {t.q.notna().sum():,}; both {both.sum():,}")
    print(f"old cases (on the 30 Oct list's universe) still counted {info['old']:,}; newer {(~t.old).sum():,}, "
          f"of which Qwen read {(~t.old & t.q.notna()).sum():,}")
    print(f"design: census {info['census']:,} + random {info['drawn']:,} of a rest of {info['rest']:,}; "
          f"rate at draw {info['rate_at_draw']:.4f}, rate among the cases still counted {info['rate_now']:.4f}")
    print(f"Qwen also read {(t.old & t.q.notna() & t.why.isna()).sum():,} old cases off the target list (before 30 Oct, and 4-9 Nov)")
    print("newer cases by engine:", t[~t.old].engine.value_counts().to_dict())

    s_m, q_m = d.s.isin(MATTERS), d.q.isin(MATTERS)
    s_ser = s_m & (d.s_sev >= 3)
    q_ser = q_m & (d.q_sev >= 3)
    one = pd.Series(True, index=d.index)

    print("\n## Confusion, as drawn (Sonnet rows, Qwen columns)\n")
    raw = confusion(d, False)
    raw.index.name = "Sonnet \\ Qwen"
    print(md(raw))
    for why, g in d.groupby("why"):
        print(f"\n{why}: same label {(g.s == g.q).mean():.1%} of {len(g):,}")
    print("\n## Confusion, weighted to all old counted cases\n")
    wt = confusion(d, True)
    wt.index.name = "Sonnet \\ Qwen"
    print(md(wt))
    print("\nexact label agreement:", pct(share(d, d.s == d.q, one)))
    print("change / no change agreement:", pct(share(d, s_m == q_m, one)))
    print("serious / not agreement:", pct(share(d, s_ser == q_ser, one)))
    k5 = kappa_ci(d, LABELS, d.s, d.q)
    k2 = kappa_ci(d, [True, False], s_m, q_m)
    k3 = kappa_ci(d, [True, False], s_ser, q_ser)
    print(f"kappa, five labels {k5[0]:.2f} ({k5[1]:.2f}-{k5[2]:.2f}); change/no change {k2[0]:.2f} ({k2[1]:.2f}-{k2[2]:.2f}); "
          f"serious/not {k3[0]:.2f} ({k3[1]:.2f}-{k3[2]:.2f})")
    g_s, g_q = d.s.isin(MATTERS + ["garbled"]), d.q.isin(MATTERS + ["garbled"])
    kg = kappa_ci(d, [True, False], g_s, g_q)
    print(f"counting garbled as a change too: agreement {share(d, g_s == g_q, one)[0]:.0%}, "
          f"kappa {kg[0]:.2f} ({kg[1]:.2f}-{kg[2]:.2f})")
    print(f"as drawn, unweighted: same label {(d.s == d.q).mean():.1%}, kappa {kappa(raw.to_numpy()):.2f}")
    print(f"Sonnet calls changed/opposite (weighted) {(d.w * s_m).sum():,.0f}; Qwen {(d.w * q_m).sum():,.0f}; "
          f"Sonnet serious {(d.w * s_ser).sum():,.0f}; Qwen serious {(d.w * q_ser).sum():,.0f}")

    print("\n## Checks that matter for the site (weighted shares, 95% recording bootstrap)\n")
    rows = {
        "Sonnet changed/opposite -> Qwen changed/opposite": (q_m, s_m),
        "Sonnet serious -> Qwen changed/opposite": (q_m, s_ser),
        "Sonnet serious -> Qwen serious": (q_ser, s_ser),
        "Sonnet opposite -> Qwen opposite": (d.q == "opposite", d.s == "opposite"),
        "Sonnet opposite -> Qwen changed/opposite": (q_m, d.s == "opposite"),
        "Qwen changed/opposite -> Sonnet changed/opposite": (s_m, q_m),
        "Qwen serious -> Sonnet serious": (s_ser, q_ser),
    }
    for name, (num, den) in rows.items():
        print(f"- {name}: {pct(share(d, num, den))}")

    r = d[d.why == "random 10% of the rest"]
    rn = r[~r.s.isin(MATTERS)]
    print(f"\nRandom check of the rest: {len(r):,} cases, of which Sonnet (now) calls {len(rn):,} not changed/opposite")
    print("- Qwen changed/opposite where Sonnet did not:", pct(share(rn, rn.q.isin(MATTERS), pd.Series(True, index=rn.index))))
    print("- Qwen serious where Sonnet did not:", pct(share(rn, rn.q.isin(MATTERS) & (rn.q_sev >= 3), pd.Series(True, index=rn.index))))
    print(md(pd.crosstab(rn.s, rn.q).reindex(index=["same", "reworded", "garbled"], columns=LABELS).fillna(0)))
    missed = (rn.w * rn.q.isin(MATTERS)).sum()
    missed_ser = (rn.w * (rn.q.isin(MATTERS) & (rn.q_sev >= 3))).sum()
    print(f"scaled up: about {missed:,.0f} cases Qwen would call a change that Sonnet did not "
          f"({missed / (d.w * s_m).sum():.0%} of Sonnet's {(d.w * s_m).sum():,.0f}); serious {missed_ser:,.0f} "
          f"against Sonnet's {(d.w * s_ser).sum():,.0f} serious")

    print("\n## Severity where both call it changed/opposite\n")
    bm = d[s_m & q_m]
    gap = bm.q_sev - bm.s_sev
    print(f"n={len(bm):,} (as drawn): same severity {(gap == 0).mean():.0%}, within one {(gap.abs() <= 1).mean():.0%}, "
          f"Qwen minus Sonnet mean {gap.mean():+.2f}")
    print(md(pd.crosstab(bm.s_sev.astype(int), bm.q_sev.astype(int)).rename_axis("Sonnet sev \\ Qwen sev")))
    print(f"both serious {((bm.s_sev >= 3) & (bm.q_sev >= 3)).sum():,}; Sonnet only {((bm.s_sev >= 3) & (bm.q_sev < 3)).sum():,}; "
          f"Qwen only {((bm.s_sev < 3) & (bm.q_sev >= 3)).sum():,}")

    print("\n## Breakdowns (groups with at least 100 cases in the denominator)\n")
    for col in ["corpus", "kind", "engine"]:
        out = []
        for key, g in d.groupby(col):
            gm, gq = g.s.isin(MATTERS), g.q.isin(MATTERS)
            gs = gm & (g.s_sev >= 3)
            gr = g[(g.why == "random 10% of the rest") & ~g.s.isin(MATTERS)]
            row = {col: key}
            for name, num, den in [("agree (weighted)", g.s == g.q, pd.Series(True, index=g.index)),
                                   ("S change -> Q agrees", gq, gm),
                                   ("S serious -> Q change", gq, gs),
                                   ("S opposite -> Q opposite", g.q == "opposite", g.s == "opposite")]:
                row[name] = pct(share(g, num, den)) if den.sum() >= 100 else f"(n={int(den.sum())})"
            row["random: Q adds change"] = (pct(share(gr, gr.q.isin(MATTERS), pd.Series(True, index=gr.index)))
                                            if len(gr) >= 100 else f"(n={len(gr)})")
            out.append(row)
        print(md(pd.DataFrame(out).set_index(col)))
        print()

    print("\n## All cases both read (not a fair draw; for comparison)\n")
    b = t[both]
    bm2, qm2 = b.s.isin(MATTERS), b.q.isin(MATTERS)
    print(f"n={len(b):,}: same label {(b.s == b.q).mean():.1%}; change/no change {(bm2 == qm2).mean():.1%}; "
          f"kappa {kappa(pd.crosstab(b.s, b.q).reindex(index=LABELS, columns=LABELS).fillna(0).to_numpy()):.2f}; "
          f"Sonnet change -> Qwen agrees {qm2[bm2].mean():.1%}; Sonnet not -> Qwen change {qm2[~bm2].mean():.1%}")

    print("\n## Example disagreements (drawn at random within each pattern, seed fixed)\n")
    pats = {
        "Sonnet opposite, Qwen changed": (d.s == "opposite") & (d.q == "changed"),
        "Sonnet opposite, Qwen same/reworded": (d.s == "opposite") & d.q.isin(["same", "reworded"]),
        "Sonnet changed, Qwen reworded/same": (d.s == "changed") & d.q.isin(["same", "reworded"]),
        "Sonnet changed, Qwen garbled": (d.s == "changed") & (d.q == "garbled"),
        "Sonnet serious, Qwen severity <= 1": s_ser & q_m & (d.q_sev <= 1),
        "Sonnet garbled, Qwen changed": (d.s == "garbled") & q_m,
        "Sonnet same/reworded, Qwen changed/opposite": d.s.isin(["same", "reworded"]) & q_m,
        "Sonnet changed sev<=2, Qwen opposite": (d.s == "changed") & (d.q == "opposite"),
    }
    for name, mask in pats.items():
        g = d[mask]
        print(f"### {name}: {len(g):,} as drawn")
        for case, x in g.sample(min(3, len(g)), random_state=SEED).iterrows():
            print(f"- {case} {x.corpus}/{x.engine}/{x.kind}: REF {x.record_context!r}\n  ENG {x.engine_context!r}\n"
                  f"  Sonnet {x.s} {x.s_sev:.0f}: {x.s_why}\n  Qwen {x.q} {x.q_sev:.0f}: {x.q_why}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
