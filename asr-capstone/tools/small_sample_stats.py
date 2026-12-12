"""Is the severity sample big enough to rank the engines, and do the engines differ on reversals?
Statistics made for small counts: 5 to 17 sentences rated serious per engine and data set.

    python asr-capstone/tools/small_sample_stats.py

From Noah's research note `research_notes/Capstone research/small-sample-severity-stats.md`
(pasted in on 6 Dec 2026, made with an AI research assistant outside this repository), which
holds the script and its 6 Dec output. Moved here on 8 Dec 2026 with the logic unchanged; only
the paths (found from this file's place, not the folder it is run from) and the saved copy of
the report are new. A description and a check, not a planned test: the reversal counts and
the severity shares were seen before it was written (see findings/severity/README.md).

Reads:
  findings/severity/sample-weights.csv, sample-counts.csv, profile-by-engine.csv
  findings/judge/answers-claude-sonnet-5-5-sentences-v1.csv   (severity sample, Sonnet)
  findings/judge/full-v1.csv, answers-claude-sonnet-5-5-full-v1.csv, findings/recordings.csv  (reversals)
Prints a report and writes the same text to findings/severity/small-sample-stats.txt, and each
engine's serious share and Jeffreys interval, unrounded, to findings/severity/small-sample-serious.csv
(for the paper's figure 3, tools/paper_figures.py).
Sections: each engine's serious share per data set with Jeffreys intervals (a Beta posterior per
stratum, combined with the sample weights); the 24 engine pairs within a data set; serious errors
per hour pooled; the smallest gap a bigger run could detect; the paired design; and the
Supreme Court reversals by engine, compared argument by argument with a Holm correction.
Random draws use a fixed seed (2026).
"""
import contextlib, io, itertools, json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.api as sm, statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parent.parent   # asr-capstone/
OUT = ROOT / "findings" / "severity" / "small-sample-stats.txt"
SEV, JUDGE = ROOT / "findings" / "severity", ROOT / "findings" / "judge"
ENG = ["Qwen3", "Whisper", "Parakeet", "Nemotron"]
COR = ["scotus", "coraal", "edacc", "earnings22"]
NAME = {"scotus": "Supreme Court", "coraal": "CORAAL", "edacc": "EdAcc", "earnings22": "Earnings-22"}
S = 40000                      # posterior draws
rng = np.random.default_rng(2026)
pd.set_option("display.width", 250)


def pct(v):
    return np.percentile(v, [50, 2.5, 97.5])


# ------------------------------------------------------------------ 1. the severity sample

def severity_sample():
    """Sonnet's level for each sampled sentence, with the stratum it was drawn from."""
    w = pd.read_csv(SEV / "sample-weights.csv", dtype={"recording": str})
    a = pd.read_csv(JUDGE / "answers-claude-sonnet-5-5-sentences-v1.csv", dtype=str, keep_default_na=False)
    a = a[(a.ask == "meaning") & (a.valid == "True")].drop_duplicates("case", keep="last")
    a["severity"] = [int(json.loads(x)["severity"]) for x in a.answer]
    d = w.merge(a[["case", "severity"]], on="case", how="left")
    d = d[d.source == "sample"].copy()
    d["serious"] = (d.severity >= 3).astype(int)          # levels 3 and 4
    return d


def strata(d):
    return (d.groupby(["corpus", "engine", "half", "group"])
             .agg(n=("serious", "size"), x=("serious", "sum"), pool=("pool", "first")).reset_index())


def posterior(st, a=0.5, b=0.5):
    """Each stratum's serious rate ~ Beta(x + a, n - x + b) (Jeffreys when a = b = 0.5); a cell's
    serious share is the pool-weighted sum. Unlike a plug-in or a bootstrap, a stratum with 0 serious
    of 32 rated is not treated as exactly 0."""
    out = {}
    for (c, e), g in st.groupby(["corpus", "engine"]):
        p = rng.beta(g.x.to_numpy() + a, (g.n - g.x).to_numpy() + b, size=(S, len(g)))
        count = (p * g.pool.to_numpy()).sum(axis=1)
        out[(c, e)] = {"share": count / g.pool.sum(), "count": count}
    return out


def severity_report():
    d = severity_sample(); st = strata(d)
    prof = pd.read_csv(SEV / "profile-by-engine.csv").set_index(["corpus", "engine"])
    J, U = posterior(st), posterior(st, 1, 1)
    print("\n== Severity sample: serious (levels 3-4) share of error sentences, per data set and engine")
    rows, numbers = [], []
    for c in COR:
        for e in ENG:
            g = d[(d.corpus == c) & (d.engine == e)]
            m, lo, hi = 100 * pct(J[(c, e)]["share"]); _, lo1, hi1 = 100 * pct(U[(c, e)]["share"])
            ph = pct(J[(c, e)]["count"] / prof.loc[(c, e), "hours"])
            rows.append({"data set": NAME[c], "engine": e, "rated": len(g), "serious rated": int(g.serious.sum()),
                         "plug-in %": round(100 * (g.weight * g.serious).sum() / g.weight.sum(), 2),
                         "Jeffreys median %": round(m, 2), "95% Jeffreys": f"{lo:.1f} to {hi:.1f}",
                         "95% uniform prior": f"{lo1:.1f} to {hi1:.1f}",
                         "serious per hour": f"{ph[0]:.1f} ({ph[1]:.1f} to {ph[2]:.1f})"})
            numbers.append({"corpus": c, "engine": e, "rated": len(g), "serious_rated": int(g.serious.sum()),
                            "plugin_pct": rows[-1]["plug-in %"], "jeffreys_median_pct": round(m, 3),
                            "jeffreys_lo_pct": round(lo, 3), "jeffreys_hi_pct": round(hi, 3)})
    print(pd.DataFrame(rows).to_string(index=False))
    # The same numbers unrounded for a chart (8 Dec 2026: the paper's figure 3); the logic is unchanged.
    pd.DataFrame(numbers).to_csv(SEV / "small-sample-serious.csv", index=False)

    print("\n== Pairs within a data set (difference in points; 95% interval; P(first > second))")
    pr = []
    for c in COR:
        for a, b in itertools.combinations(ENG, 2):
            dd = 100 * (J[(c, a)]["share"] - J[(c, b)]["share"]); m, lo, hi = pct(dd)
            pr.append({"data set": NAME[c], "pair": f"{a} - {b}", "diff": round(m, 2),
                       "95%": f"{lo:.1f} to {hi:.1f}", "P(first>second)": round((dd > 0).mean(), 2),
                       "excludes 0": bool(lo > 0 or hi < 0)})
    pr = pd.DataFrame(pr); print(pr.to_string(index=False))
    print("pairs whose interval excludes 0:", int(pr["excludes 0"].sum()), "of", len(pr))

    print("\n== All four data sets: serious errors per hour, and rate ratios")
    hours = prof.groupby("engine").hours.sum()
    tot = {e: sum(J[(c, e)]["count"] for c in COR) / hours[e] for e in ENG}
    for e in ENG:
        m, lo, hi = pct(tot[e]); print(f"  {e:9s} {m:5.1f} per hour (95% {lo:.1f} to {hi:.1f})")
    for a, b in itertools.combinations(ENG, 2):
        r = tot[a] / tot[b]; m, lo, hi = pct(r)
        print(f"  {a}/{b}: {m:.2f} (95% {lo:.2f} to {hi:.2f})")

    print("\n== Where the serious errors are (plug-in estimate of each group's share of all serious error sentences)")
    st["est"] = st.pool * st.x / st.n
    print("  share of serious:", (st.groupby("group").est.sum() / st.est.sum()).round(2).to_dict())
    print("  share of error sentences:", (st.groupby("group").pool.sum() / st.pool.sum()).round(3).to_dict())
    print("  rated:", st.groupby("group").n.sum().to_dict(), " rated serious:", st.groupby("group").x.sum().to_dict())
    return d


# ------------------------------------------------------------------ 2. power for a larger run

def power_report(d):
    cnt = pd.read_csv(SEV / "sample-counts.csv")
    rate = d.groupby(["corpus", "group"]).serious.mean()       # projection truth: pooled over engines
    W = cnt.groupby(["corpus", "group"]).pool.sum() / cnt.groupby("corpus").pool.sum()
    now = pd.Series({"A": 44, "B": 30, "C": 50, "D": 64})

    def se(c, n_g):
        p, w = rate[c], W[c]; return float(np.sqrt(np.sum(w**2 * p * (1 - p) / n_g[p.index])))

    def neyman(c, n):
        p, w = rate[c], W[c]; k = w * np.sqrt(p * (1 - p)); return n * k / k.sum()

    z1 = stats.norm.ppf(0.975) + stats.norm.ppf(0.8)               # one test, 80% power
    zh = stats.norm.ppf(1 - 0.05 / 12) + stats.norm.ppf(0.8)       # Holm's first step over 6 pairs
    print("\n== Smallest gap between two engines (points) detectable with 80% power")
    rows, pooled = [], {}
    for n, label in [(188, "now (188 per engine per data set)"), (563, "+6,000 (563)"), (1313, "+18,000 (1,313)")]:
        ses = {}
        for c in COR:
            for how, alloc in [("same mix", now / now.sum() * n), ("Neyman mix", neyman(c, n))]:
                s1 = se(c, alloc); ses[(c, how)] = s1
                rows.append({"ratings": label, "data set": NAME[c], "mix": how,
                             "one test": round(100 * z1 * np.sqrt(2) * s1, 2),
                             "Holm, 6 pairs": round(100 * zh * np.sqrt(2) * s1, 2)})
        for how in ["same mix", "Neyman mix"]:
            s_avg = np.sqrt(sum(2 * ses[(c, how)] ** 2 for c in COR)) / len(COR)   # average over data sets
            pooled[(label, how)] = (round(100 * z1 * s_avg, 2), round(100 * zh * s_avg, 2))
    print(pd.DataFrame(rows).to_string(index=False))
    print("\n  Averaged over the four data sets (one test / Holm):")
    for k, v in pooled.items():
        print(f"   {k[0]:36s} {k[1]:10s} {v[0]} / {v[1]} points")
    print("\n  Neyman mix by group (share of a cell's ratings):")
    for c in COR:
        print("   ", NAME[c], {k: round(v, 2) for k, v in neyman(c, 1.0).items()}, " now:", (now / now.sum()).round(2).to_dict())
    print("  Observed engine averages over the four data sets (plug-in, %):",
          {e: round(float(np.mean([100 * (g.weight * g.serious).sum() / g.weight.sum()
                                   for _, g in d[d.engine == e].groupby("corpus")])), 2) for e in ENG})


def paired_n(p1, p2, phi, alpha=0.05, power=0.8):
    """Sentences, each rated for both engines, for a McNemar-type test (Connor 1987)."""
    p11 = p1 * p2 + phi * np.sqrt(p1 * (1 - p1) * p2 * (1 - p2))
    pdisc, delta = p1 + p2 - 2 * p11, p2 - p1
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    return int(np.ceil((za * np.sqrt(pdisc) + zb * np.sqrt(pdisc - delta**2)) ** 2 / delta**2))


def screen_gain(p, auc, top=0.2):
    """Ratings needed, relative to plain stratification, if a score with this AUC splits a group into
    its top-scoring slice and the rest, with Neyman allocation over the two (binormal score model)."""
    mu = np.sqrt(2) * stats.norm.ppf(auc)
    from scipy.optimize import brentq
    t = brentq(lambda t: p * stats.norm.sf(t - mu) + (1 - p) * stats.norm.sf(t) - top, -10, 10)
    hi, lo = p * stats.norm.sf(t - mu) / top, p * stats.norm.cdf(t - mu) / (1 - top)
    return (top * np.sqrt(hi * (1 - hi)) + (1 - top) * np.sqrt(lo * (1 - lo))) ** 2 / (p * (1 - p))


def design_report():
    print("\n== Paired design: sentences per engine pair for 80% power")
    for p1, p2 in [(0.02, 0.04), (0.02, 0.03), (0.15, 0.25)]:
        print(f"  {100*p1:.0f}% vs {100*p2:.0f}%:", {f"phi={phi}": paired_n(p1, p2, phi) for phi in (0, 0.2, 0.4)})
    print("\n== Screening-score slices: ratings needed relative to plain stratification")
    for auc in (0.75, 0.85, 0.9):
        print(f"  AUC {auc}: x{screen_gain(0.02, auc):.2f}")


# ------------------------------------------------------------------ 3. reversals on the Supreme Court

def reversals():
    full = pd.read_csv(JUDGE / "full-v1.csv", dtype=str, keep_default_na=False)
    a = pd.read_csv(JUDGE / "answers-claude-sonnet-5-5-full-v1.csv", dtype=str, keep_default_na=False)
    a = a[(a.ask == "meaning") & (a.valid == "True")]
    rows = []
    for c, x in zip(a.case, a.answer):
        try:
            rows.append({"case": c, "meaning": json.loads(x).get("meaning", "")})
        except json.JSONDecodeError:
            pass
    t = full.merge(pd.DataFrame(rows).drop_duplicates("case", keep="last"), on="case", how="left")
    if "not_counted" not in t:
        t["not_counted"] = ""
    # build_site.own_cases(): counted cases that are one engine's own (not the shared "all-agree" spots)
    own = t[(t.not_counted == "") & (t.source != "all-agree")]
    s = own[(own.corpus == "scotus") & (own.meaning == "opposite")]
    rec = pd.read_csv(ROOT / "findings" / "recordings.csv", dtype={"recording": str})
    args = sorted(rec[rec.corpus == "scotus"].recording.unique())
    order = ["Parakeet", "Qwen3", "Nemotron", "Whisper"]
    return (s.groupby(["recording", "engine"]).size().unstack("engine")
             .reindex(index=args, columns=order).fillna(0).astype(int))


def reversal_report():
    X = reversals(); tot = X.sum()
    print("\n== Reversals ('opposite of the record'), Supreme Court, each engine's own cases")
    print("  totals:", tot.to_dict(), " arguments:", len(X))
    print("  variance/mean per argument (1 = Poisson):", (X.var() / X.mean()).round(2).to_dict())
    rows = []
    for a, b in itertools.combinations(X.columns, 2):
        na, nb = int(tot[a]), int(tot[b]); diff = (X[a] - X[b]).to_numpy()
        boot = diff[rng.integers(0, len(diff), size=(20000, len(diff)))].sum(axis=1)
        null = (rng.choice([-1, 1], size=(20000, len(diff))) * diff).sum(axis=1)
        p_perm = (np.sum(np.abs(null) >= abs(diff.sum())) + 1) / 20001
        ua, ub = X[a].to_numpy() / na, X[b].to_numpy() / nb
        v = len(diff) / (len(diff) - 1) * np.sum((ua - ub) ** 2)
        lo_rr, hi_rr = np.exp(np.log(na / nb) + np.array([-1.96, 1.96]) * np.sqrt(v))
        rows.append({"pair": f"{a} vs {b}", "counts": f"{na} vs {nb}",
                     "paired bootstrap 95% of diff": "{:.0f} to {:.0f}".format(*np.percentile(boot, [2.5, 97.5])),
                     "rate ratio (cluster 95%)": f"{na/nb:.2f} ({lo_rr:.2f} to {hi_rr:.2f})",
                     "p exact binomial (ignores pairing)": round(stats.binomtest(na, na + nb, 0.5).pvalue, 4),
                     "p sign-flip (paired)": round(p_perm, 4)})
    r = pd.DataFrame(rows)
    p = r["p sign-flip (paired)"].to_numpy(); o = np.argsort(p); adj = np.empty_like(p); run = 0.0
    for k, i in enumerate(o):
        run = max(run, min(1.0, (len(p) - k) * p[i])); adj[i] = run
    r["p Holm"] = adj.round(4)
    print(r.to_string(index=False))
    long = X.reset_index().melt(id_vars="recording", var_name="engine", value_name="n")
    long["engine"] = pd.Categorical(long.engine, ["Whisper", "Nemotron", "Qwen3", "Parakeet"])
    m = smf.gee("n ~ engine", groups="recording", data=long, family=sm.families.Poisson(),
                cov_struct=sm.cov_struct.Exchangeable()).fit()
    ci = np.exp(m.conf_int())
    print("  Poisson GEE by argument, rate ratio against Whisper:",
          {k.split("T.")[1].rstrip("]"): f"{np.exp(m.params[k]):.2f} ({ci.loc[k, 0]:.2f} to {ci.loc[k, 1]:.2f})"
           for k in m.params.index[1:]}, " within-argument correlation:", round(float(m.cov_struct.dep_params), 2))


class Tee(io.StringIO):
    """Keeps what is printed and passes it on to the screen."""
    def __init__(self, screen):
        super().__init__(); self.screen = screen

    def write(self, s):
        self.screen.write(s); return super().write(s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    tee = Tee(sys.stdout)
    with contextlib.redirect_stdout(tee):
        print("Made by tools/small_sample_stats.py (seed 2026). Severity: Sonnet's levels on sample "
              "sentences-v1; serious = levels 3 and 4.")
        d = severity_report()
        power_report(d)
        design_report()
        reversal_report()
    OUT.write_text(tee.getvalue(), encoding="utf-8")
    print(f"\nwrote {OUT}")
