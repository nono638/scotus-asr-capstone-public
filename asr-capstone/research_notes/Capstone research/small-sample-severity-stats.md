# Is the severity sample big enough? Small-sample stats for the ASR capstone

As of December 7, 2026. Numbers come from the repo at commit b9ed45f (findings files as of Dec 6), rerun with the script at the end.

## Bottom line

The current severity sample can't rank the four engines on serious errors, by any honest method. Each engine has only 5 to 17 rated serious sentences per data set, and none of the 24 engine pairs within a data set separates.

About 6,000 more ratings would detect gaps of roughly 1.5 to 2.5 points per data set, or about 1 point pooled over data sets. Pooled over data sets, the engines now differ by under 1 point, so that run can bound differences but probably won't find one.

The "not" reversals are a different story. Parakeet makes significantly more than each of the other three engines, even after correcting for six comparisons. Qwen3, Nemotron and Whisper can't be told apart.

What to do: report the serious share with honest intervals, phrase engine differences as "no gap larger than X," and if you buy more ratings, rate the same sentences for every engine and spend them where the serious errors are.

## Two figures to correct first

- **Reversal counts.** The counts in your notes (146/121/80 and 121/94/48) come from the midterm miscount that the repo fixed on Nov 12 (WHERE-I-LEFT-OFF.md). Rerun from today's findings files: Parakeet 126, Qwen3 92, Nemotron 87, Whisper 81 on 258 arguments. The repo's Nov 12 note gives 124, 93, 89, 81; a few cases differ, so check which filter the paper uses. Either way Qwen3 is no longer the top engine for reversals, so the "low WER but most reversals" trade-off flagged on your annotated midterm no longer holds.
- **"About 4 serious of 188."** That is the weighted share (about 2%) times 188, not a count. The raw counts are 5 to 17 rated serious sentences per engine per data set, 175 in all. The real gap is where they sit: group D holds 58% of error sentences but only 6 of the 175, so the biggest group's contribution rests on 6 cases.

## Reversals: only Parakeet stands out

Parakeet makes 1.4 to 1.6 times as many "not" reversals as each other engine, and that holds after a Holm correction over the six pairs. The other three engines are within chance of each other. Counts are each engine's own cases on the 258 Supreme Court arguments, compared argument by argument.

| Pair | Reversals | Rate ratio (95%, clustered by argument) | Extra reversals, paired bootstrap (95%) | p, Holm-adjusted |
| --- | --- | --- | --- | --- |
| Parakeet vs Whisper | 126 vs 81 | 1.56 (1.21 to 2.00) | 20 to 70 | 0.004 |
| Parakeet vs Nemotron | 126 vs 87 | 1.45 (1.15 to 1.82) | 15 to 63 | 0.008 |
| Parakeet vs Qwen3 | 126 vs 92 | 1.37 (1.09 to 1.72) | 10 to 59 | 0.032 |
| Qwen3 vs Whisper | 92 vs 81 | 1.14 (0.86 to 1.50) | -12 to 35 | 1.0 |
| Nemotron vs Whisper | 87 vs 81 | 1.07 (0.80 to 1.45) | -19 to 31 | 1.0 |
| Qwen3 vs Nemotron | 92 vs 87 | 1.06 (0.81 to 1.38) | -19 to 29 | 1.0 |

The p values come from a sign-flip permutation test on per-argument differences. A Poisson GEE clustered by argument agrees: Parakeet's rate is 1.56 times Whisper's (1.21 to 1.99). Per-argument counts are close to Poisson (variance/mean 1.08 to 1.13), so a negative binomial model adds nothing. The p of about 0.08 or 0.14 quoted earlier for Qwen3 vs Parakeet used the old counts and ignored pairing; drop it.

## Severity sample: what it can and can't show

None of the 24 engine pairs within a data set has a 95% interval for the difference that excludes zero. Serious means Sonnet levels 3 and 4; the share is of each engine's error sentences, weighted back to the pool.

| Data set | Engine | Rated serious (of 188) | Weighted share, plug-in | 95% interval, Jeffreys |
| --- | --- | --- | --- | --- |
| Supreme Court | Qwen3 | 5 | 0.33% | 0.6 to 5.2% |
| Supreme Court | Whisper | 10 | 1.05% | 1.1 to 5.9% |
| Supreme Court | Parakeet | 10 | 2.02% | 1.5 to 7.5% |
| Supreme Court | Nemotron | 6 | 1.57% | 1.3 to 6.6% |
| CORAAL | Qwen3 | 11 | 1.30% | 1.3 to 6.6% |
| CORAAL | Whisper | 17 | 3.13% | 2.5 to 9.0% |
| CORAAL | Parakeet | 12 | 2.28% | 2.0 to 7.5% |
| CORAAL | Nemotron | 5 | 1.46% | 1.3 to 6.5% |
| EdAcc | Qwen3 | 15 | 2.69% | 2.1 to 8.1% |
| EdAcc | Whisper | 10 | 1.77% | 1.5 to 7.1% |
| EdAcc | Parakeet | 10 | 0.88% | 1.2 to 5.4% |
| EdAcc | Nemotron | 7 | 1.72% | 1.5 to 6.5% |
| Earnings-22 | Qwen3 | 14 | 4.17% | 3.1 to 9.7% |
| Earnings-22 | Whisper | 15 | 2.73% | 2.4 to 7.6% |
| Earnings-22 | Parakeet | 17 | 4.67% | 3.5 to 10.2% |
| Earnings-22 | Nemotron | 11 | 2.41% | 2.0 to 7.1% |

The plug-in estimate counts a stratum with 0 serious out of 15 to 32 rated as exactly 0%. A bootstrap inherits that, which is why intervals built that way look narrow. The Jeffreys version gives each stratum a Beta(x + 0.5, n - x + 0.5) posterior and combines them with the sample weights.

Even the level depends on that choice. For Supreme Court Qwen3 the plug-in (0.33%) sits below the Jeffreys interval, and a uniform prior moves every interval up by about 1 to 2.5 points. That is the data saying it can't pin the big groups down, not a flaw in either method.

Pooled over the four data sets, serious errors per hour of audio are Qwen3 12.0 (7.5 to 19.4), Whisper 17.6 (11.2 to 27.3), Parakeet 17.0 (11.3 to 25.2) and Nemotron 12.6 (7.9 to 19.5). Every pairwise rate ratio interval includes 1; for example Qwen3/Whisper is 0.68 (0.36 to 1.32).

## Methods that fit counts this small

Use methods that stay honest at 0 to 2 events per stratum and respect the pairing by argument or sentence. The table lists what to use and what to drop.

| Method | Use it for | Notes |
| --- | --- | --- |
| Jeffreys or Wilson interval per stratum, combined with sample weights | Serious share per engine and data set | Good coverage near 0 (Brown, Cai & DasGupta 2001, https://doi.org/10.1214/ss/1009213286). Clopper-Pearson is valid but wide. |
| Monte Carlo difference of weighted posteriors, plus P(A > B) | Engine vs engine on serious share | What the script does. Report the interval, not just a p value. |
| Hierarchical beta-binomial or logistic model, strata as random effects | Borrowing strength across engines in the big groups | Worth it once groups C and D have more serious cases; on today's data the group D fit collapses to one shared rate. |
| Poisson rate ratio; conditional exact binomial test for two counts | Serious errors per hour, reversals per argument | Gu et al. 2008, https://doi.org/10.1002/bimj.200710403; statsmodels `test_poisson_2indep`. Ignores pairing, so use it as a check. |
| Sign-flip permutation or paired bootstrap over arguments | Per-argument counts such as reversals | Uses the pairing; no distribution assumption. |
| Poisson GEE clustered by argument | Same, with all four engines in one model | Liang & Zeger 1986, https://doi.org/10.1093/biomet/73.1.13; robust errors per Cameron & Miller 2015, https://doi.org/10.3368/jhr.50.2.317. Prefer it to a mixed model with 5 to 17 events per cell, which often won't converge. |
| McNemar mid-p | Two engines rated on the same sentences | Fagerland, Lydersen & Laake 2013, https://doi.org/10.1186/1471-2288-13-91. Only applies if you switch to a paired design. |
| Drop: Wald intervals, plain bootstrap on empty strata, Fisher's exact on weighted counts | Anything here | Wald and the bootstrap give zero-width answers at 0 events; Fisher assumes a simple random sample. |
| Drop: post-hoc ("observed") power | Explaining a non-significant result | It only restates the p value (Hoenig & Heisey 2001, https://doi.org/10.1198/000313001300339897). Report the interval instead. |

## Would about 6,000 more ratings be enough?

Not for ranking engines within a data set; about 6,000 more would let you bound differences at roughly 1 point pooled. The table gives the smallest gap between two engines that a test would catch 80% of the time (two-sided, alpha .05), in percentage points of serious share.

| Ratings per engine per data set | Per data set, one test | Per data set, Holm over 6 pairs | Pooled over data sets, one test / Holm |
| --- | --- | --- | --- |
| Now: 188 | 2.7 to 4.4 | 3.3 to 5.4 | 1.7 to 1.8 / 2.1 to 2.3 |
| +6,000: 563 | 1.5 to 2.5 | 1.9 to 3.1 | about 1.0 / 1.2 to 1.3 |
| +18,000: 1,313 | 1.0 to 1.7 | 1.3 to 2.1 | 0.6 to 0.7 / 0.8 to 0.85 |

Ranges span the four data sets and two ways of splitting ratings across groups. The projection assumes each group's true serious rate equals today's rate pooled over engines. The observed engine averages run from 1.8% (Nemotron) to 2.5% (Parakeet), a gap of 0.7 points, so even 18,000 more barely reaches it.

Four things would make extra ratings count for more:

1. **Put them where the serious errors are, by group.** Group A (likely-serious) is only 3.7% of error sentences and already has 126 rated serious cases, so a run made up mostly of likely-serious sentences adds little. The efficient split (Neyman allocation, https://doi.org/10.2307/2342192) sends about half of a cell's ratings to group D for the Supreme Court and EdAcc and 44% to group C for CORAAL. Today's split is A 23%, B 16%, C 27%, D 34%. The gain is modest: the detectable gap shrinks by about 4 to 10%.
2. **Rate the same sentences for every engine.** Align each engine's output to the same reference sentence and rate all four. The measure becomes "share of spoken sentences with a serious error," which is what a reader cares about, and each comparison only uses the sentences where engines disagree. Detecting 2% vs 4% then takes 713 to 1,144 sentences per pair, and 2% vs 3% takes 2,329 to 3,828, depending on how correlated engines' errors are (Connor 1987, https://doi.org/10.2307/2531961).
3. **Slice the big groups with a score, if a good one exists.** A score that separates serious from not with AUC 0.85 would cut the ratings needed to about 0.7 times; at 0.75 only to 0.87 times. Your best MiniCheck factor so far (about 0.68 for serious vs level 2) would save little. Prediction-powered inference (https://doi.org/10.1126/science.adi6000) is the formal way to combine a cheap score with a smaller rated sample.
4. **Fix the judge before buying volume.** Sonnet re-asked changed its level on 12.5% of sentences, and the serious share moved from 2.0% to 2.6% on the re-read. That wobble is about as big as the engine gaps. The human check sheet (noah-100.csv, 0 of 100 filled) is the cheapest way to learn whether Sonnet's "serious" matches a court reporter's.

If the pooled engines turn out close, an equivalence test such as TOST (Lakens 2017, https://doi.org/10.1177/1948550617697177) lets you claim "no engine differs from another by more than about 1 point" instead of just "not significant."

## Multiple comparisons

Four data sets times six engine pairs is 24 comparisons, so at alpha .05 you'd expect about one false positive even if the engines were identical. Three habits keep that honest:

- **Name one primary comparison before you look.** For a court-reporting paper the natural one is the Supreme Court set, or serious errors per hour pooled over data sets. Test it at .05 and call everything else descriptive.
- **Use Holm within a family.** Holm adjusts the six pairs in a data set and is never less powerful than Bonferroni, with no independence assumption (Holm 1979, https://www.jstor.org/stable/4615733). The reversal table above uses it.
- **Use the explore and confirm halves you already built.** Pick the hypothesis on the explore half and test it once on the confirm half. Say in the paper that the 24 descriptive intervals are unadjusted.

## Wording for the paper

Say what the data rule out, not that engines are equal. These sentences fit the numbers above and can be adapted:

- "With 5 to 17 sentences rated serious per engine and data set, the sample cannot distinguish the engines on serious-error share; every pairwise 95% interval includes zero."
- "Within the Supreme Court set, the intervals for engine differences run from about -6 to +5 percentage points, so differences of a few points cannot be ruled out."
- "A non-significant difference here is not evidence that the engines are equally safe; the study was not powered to detect gaps under about 3 to 4 points per data set."
- "Parakeet produced 126 'not' reversals across 258 arguments, 1.4 to 1.6 times as many as each other engine (Holm-adjusted p of .03 or less, paired by argument). Qwen3, Nemotron and Whisper did not differ."
- "Severity levels come from a single LLM judge whose level changed on 12.5% of re-asked sentences; validation against human ratings is in progress."

Avoid ranking engines by plug-in share ("Qwen3 has the fewest serious errors, 0.33%"), quoting post-hoc power, or calling 0.05 < p < 0.10 "marginally significant" (ASA statement on p-values, https://doi.org/10.1080/00031305.2016.1154108). With small samples, a difference that does reach significance is likely to be overstated in size (Gelman & Carlin 2014, https://doi.org/10.1177/1745691614551642), so report the interval next to it.

## Sources

- Agresti, A. & Coull, B. A. (1998). Approximate is better than "exact" for interval estimation of binomial proportions. *The American Statistician* 52(2). https://doi.org/10.1080/00031305.1998.10480550
- Angelopoulos, A. N. et al. (2023). Prediction-powered inference. *Science* 382(6671). https://doi.org/10.1126/science.adi6000
- Brown, L. D., Cai, T. T. & DasGupta, A. (2001). Interval estimation for a binomial proportion. *Statistical Science* 16(2). https://doi.org/10.1214/ss/1009213286
- Cameron, A. C. & Miller, D. L. (2015). A practitioner's guide to cluster-robust inference. *Journal of Human Resources* 50(2). https://doi.org/10.3368/jhr.50.2.317
- Clopper, C. J. & Pearson, E. S. (1934). The use of confidence or fiducial limits illustrated in the case of the binomial. *Biometrika* 26(4). https://doi.org/10.1093/biomet/26.4.404
- Connor, R. J. (1987). Sample size for testing differences in proportions for the paired-sample design. *Biometrics* 43(1). https://doi.org/10.2307/2531961
- Fagerland, M. W., Lydersen, S. & Laake, P. (2013). The McNemar test for binary matched-pairs data: mid-p and asymptotic are better than exact conditional. *BMC Medical Research Methodology* 13:91. https://doi.org/10.1186/1471-2288-13-91
- Gelman, A. & Carlin, J. (2014). Beyond power calculations: assessing Type S and Type M errors. *Perspectives on Psychological Science* 9(6). https://doi.org/10.1177/1745691614551642
- Gu, K., Ng, H. K. T., Tang, M. L. & Schucany, W. R. (2008). Testing the ratio of two Poisson rates. *Biometrical Journal* 50(2). https://doi.org/10.1002/bimj.200710403
- Hoenig, J. M. & Heisey, D. M. (2001). The abuse of power: the pervasive fallacy of power calculations for data analysis. *The American Statistician* 55(1). https://doi.org/10.1198/000313001300339897
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics* 6(2). https://www.jstor.org/stable/4615733
- Lakens, D. (2017). Equivalence tests: a practical primer for t tests, correlations, and meta-analyses. *Social Psychological and Personality Science* 8(4). https://doi.org/10.1177/1948550617697177
- Liang, K.-Y. & Zeger, S. L. (1986). Longitudinal data analysis using generalized linear models. *Biometrika* 73(1). https://doi.org/10.1093/biomet/73.1.13
- Neyman, J. (1934). On the two different aspects of the representative method. *Journal of the Royal Statistical Society* 97(4). https://doi.org/10.2307/2342192
- Wasserstein, R. L. & Lazar, N. A. (2016). The ASA statement on p-values: context, process, and purpose. *The American Statistician* 70(2). https://doi.org/10.1080/00031305.2016.1154108
- Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *JASA* 22(158). https://doi.org/10.1080/01621459.1927.10502953
- statsmodels docs: test_poisson_2indep https://www.statsmodels.org/stable/generated/statsmodels.stats.rates.test_poisson_2indep.html ; GEE https://www.statsmodels.org/stable/gee.html ; proportion_confint https://www.statsmodels.org/stable/generated/statsmodels.stats.proportion.proportion_confint.html

## Code

Save the script below as `severity_small_sample_stats.py` (a copy sits next to this file) and run it from the `asr-capstone` folder:

```
python severity_small_sample_stats.py
```

It reads only files already in the repo, writes nothing back, and needs numpy, pandas, scipy and statsmodels (tested with scipy 1.18.1 and statsmodels 0.15.0). Random draws use a fixed seed (2026), so intervals reproduce to within rounding. The output it printed on Dec 6 follows the script.

```python
"""Small-sample statistics for the DATA 698 severity and reversal results.

Run from the asr-capstone folder:   python severity_small_sample_stats.py
Reads only files already in the repo:
  findings/severity/sample-weights.csv, sample-counts.csv, profile-by-engine.csv
  findings/judge/answers-claude-sonnet-5-5-sentences-v1.csv   (severity sample, Sonnet)
  findings/judge/full-v1.csv, answers-claude-sonnet-5-5-full-v1.csv, findings/recordings.csv  (reversals)
Needs numpy, pandas, scipy, statsmodels. Nothing is written back to the repo.
"""
import itertools, json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.api as sm, statsmodels.formula.api as smf

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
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
    rows = []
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
    print(pd.DataFrame(rows).to_string(index=False))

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


if __name__ == "__main__":
    d = severity_report()
    power_report(d)
    design_report()
    reversal_report()
```

### Output (Dec 6 run)

```

== Severity sample: serious (levels 3-4) share of error sentences, per data set and engine
     data set   engine  rated  serious rated  plug-in %  Jeffreys median % 95% Jeffreys 95% uniform prior    serious per hour
Supreme Court    Qwen3    188              5       0.33               1.83   0.6 to 5.2        1.5 to 7.6   4.3 (1.5 to 12.1)
Supreme Court  Whisper    188             10       1.05               2.54   1.1 to 5.9        2.0 to 8.4   6.9 (3.1 to 16.1)
Supreme Court Parakeet    188             10       2.02               3.50   1.5 to 7.5        2.5 to 9.8   9.9 (4.2 to 21.4)
Supreme Court Nemotron    188              6       1.57               3.11   1.3 to 6.6        2.3 to 8.9   7.6 (3.2 to 16.1)
       CORAAL    Qwen3    188             11       1.30               3.13   1.3 to 6.6        2.5 to 9.1  22.6 (9.5 to 47.7)
       CORAAL  Whisper    188             17       3.13               4.91   2.5 to 9.0       3.7 to 11.4 41.3 (20.7 to 75.9)
       CORAAL Parakeet    188             12       2.28               4.10   2.0 to 7.5        3.2 to 9.9 30.1 (14.7 to 54.9)
       CORAAL Nemotron    188              5       1.46               3.24   1.3 to 6.5        2.5 to 8.8  22.6 (9.3 to 45.2)
        EdAcc    Qwen3    188             15       2.69               4.21   2.1 to 8.1       3.2 to 10.2  14.5 (7.3 to 27.9)
        EdAcc  Whisper    188             10       1.77               3.46   1.5 to 7.1        2.6 to 9.3  13.0 (5.8 to 26.4)
        EdAcc Parakeet    188             10       0.88               2.55   1.2 to 5.4        2.2 to 7.9   9.5 (4.5 to 20.3)
        EdAcc Nemotron    188              7       1.72               3.21   1.5 to 6.5        2.5 to 8.7  11.7 (5.4 to 23.6)
  Earnings-22    Qwen3    188             14       4.17               5.39   3.1 to 9.7       4.0 to 11.7  14.4 (8.1 to 25.9)
  Earnings-22  Whisper    188             15       2.73               4.07   2.4 to 7.6        3.2 to 9.8  11.8 (6.9 to 21.9)
  Earnings-22 Parakeet    188             17       4.67               5.91  3.5 to 10.2       4.4 to 12.1 16.9 (10.1 to 29.1)
  Earnings-22 Nemotron    188             11       2.41               3.78   2.0 to 7.1        2.9 to 9.3  10.2 (5.5 to 19.1)

== Pairs within a data set (difference in points; 95% interval; P(first > second))
     data set                pair  diff         95%  P(first>second)  excludes 0
Supreme Court     Qwen3 - Whisper -0.68 -4.2 to 2.8             0.32       False
Supreme Court    Qwen3 - Parakeet -1.57 -5.9 to 2.2             0.18       False
Supreme Court    Qwen3 - Nemotron -1.19 -4.9 to 2.4             0.22       False
Supreme Court  Whisper - Parakeet -0.89 -5.2 to 2.9             0.30       False
Supreme Court  Whisper - Nemotron -0.51 -4.2 to 3.2             0.37       False
Supreme Court Parakeet - Nemotron  0.39 -3.6 to 4.8             0.58       False
       CORAAL     Qwen3 - Whisper -1.73 -6.3 to 2.4             0.20       False
       CORAAL    Qwen3 - Parakeet -0.93 -4.8 to 3.0             0.31       False
       CORAAL    Qwen3 - Nemotron -0.09 -3.8 to 3.8             0.48       False
       CORAAL  Whisper - Parakeet  0.81 -3.3 to 5.4             0.65       False
       CORAAL  Whisper - Nemotron  1.66 -2.4 to 6.2             0.79       False
       CORAAL Parakeet - Nemotron  0.85 -3.0 to 4.7             0.68       False
        EdAcc     Qwen3 - Whisper  0.75 -3.4 to 5.1             0.65       False
        EdAcc    Qwen3 - Parakeet  1.61 -1.9 to 5.7             0.83       False
        EdAcc    Qwen3 - Nemotron  0.99 -2.8 to 5.2             0.70       False
        EdAcc  Whisper - Parakeet  0.85 -2.5 to 4.7             0.70       False
        EdAcc  Whisper - Nemotron  0.23 -3.5 to 4.2             0.55       False
        EdAcc Parakeet - Nemotron -0.62 -4.1 to 2.6             0.34       False
  Earnings-22     Qwen3 - Whisper  1.29 -2.8 to 5.9             0.75       False
  Earnings-22    Qwen3 - Parakeet -0.51 -5.4 to 4.4             0.41       False
  Earnings-22    Qwen3 - Nemotron  1.57 -2.4 to 6.2             0.79       False
  Earnings-22  Whisper - Parakeet -1.81 -6.4 to 2.3             0.17       False
  Earnings-22  Whisper - Nemotron  0.30 -3.4 to 4.1             0.57       False
  Earnings-22 Parakeet - Nemotron  2.10 -2.0 to 6.7             0.86       False
pairs whose interval excludes 0: 0 of 24

== All four data sets: serious errors per hour, and rate ratios
  Qwen3      12.0 per hour (95% 7.5 to 19.4)
  Whisper    17.6 per hour (95% 11.2 to 27.3)
  Parakeet   17.0 per hour (95% 11.3 to 25.2)
  Nemotron   12.6 per hour (95% 7.9 to 19.5)
  Qwen3/Whisper: 0.68 (95% 0.36 to 1.32)
  Qwen3/Parakeet: 0.71 (95% 0.38 to 1.32)
  Qwen3/Nemotron: 0.96 (95% 0.51 to 1.85)
  Whisper/Parakeet: 1.04 (95% 0.57 to 1.88)
  Whisper/Nemotron: 1.39 (95% 0.74 to 2.66)
  Parakeet/Nemotron: 1.35 (95% 0.74 to 2.47)

== Where the serious errors are (plug-in estimate of each group's share of all serious error sentences)
  share of serious: {'A': 0.33, 'B': 0.13, 'C': 0.39, 'D': 0.14}
  share of error sentences: {'A': 0.037, 'B': 0.196, 'C': 0.189, 'D': 0.579}
  rated: {'A': 704, 'B': 480, 'C': 800, 'D': 1024}  rated serious: {'A': 126, 'B': 10, 'C': 33, 'D': 6}

== Smallest gap between two engines (points) detectable with 80% power
                          ratings      data set        mix  one test  Holm, 6 pairs
now (188 per engine per data set) Supreme Court   same mix      2.89           3.59
now (188 per engine per data set) Supreme Court Neyman mix      2.67           3.32
now (188 per engine per data set)        CORAAL   same mix      3.67           4.56
now (188 per engine per data set)        CORAAL Neyman mix      3.30           4.10
now (188 per engine per data set)         EdAcc   same mix      3.45           4.29
now (188 per engine per data set)         EdAcc Neyman mix      3.31           4.11
now (188 per engine per data set)   Earnings-22   same mix      4.37           5.43
now (188 per engine per data set)   Earnings-22 Neyman mix      4.11           5.11
                     +6,000 (563) Supreme Court   same mix      1.67           2.08
                     +6,000 (563) Supreme Court Neyman mix      1.54           1.92
                     +6,000 (563)        CORAAL   same mix      2.12           2.64
                     +6,000 (563)        CORAAL Neyman mix      1.91           2.37
                     +6,000 (563)         EdAcc   same mix      2.00           2.48
                     +6,000 (563)         EdAcc Neyman mix      1.91           2.37
                     +6,000 (563)   Earnings-22   same mix      2.53           3.14
                     +6,000 (563)   Earnings-22 Neyman mix      2.38           2.95
                  +18,000 (1,313) Supreme Court   same mix      1.10           1.36
                  +18,000 (1,313) Supreme Court Neyman mix      1.01           1.26
                  +18,000 (1,313)        CORAAL   same mix      1.39           1.73
                  +18,000 (1,313)        CORAAL Neyman mix      1.25           1.55
                  +18,000 (1,313)         EdAcc   same mix      1.31           1.62
                  +18,000 (1,313)         EdAcc Neyman mix      1.25           1.55
                  +18,000 (1,313)   Earnings-22   same mix      1.66           2.06
                  +18,000 (1,313)   Earnings-22 Neyman mix      1.56           1.93

  Averaged over the four data sets (one test / Holm):
   now (188 per engine per data set)    same mix   1.82 / 2.26 points
   now (188 per engine per data set)    Neyman mix 1.69 / 2.1 points
   +6,000 (563)                         same mix   1.05 / 1.31 points
   +6,000 (563)                         Neyman mix 0.98 / 1.22 points
   +18,000 (1,313)                      same mix   0.69 / 0.85 points
   +18,000 (1,313)                      Neyman mix 0.64 / 0.8 points

  Neyman mix by group (share of a cell's ratings):
    Supreme Court {'A': 0.09, 'B': 0.21, 'C': 0.21, 'D': 0.49}  now: {'A': 0.23, 'B': 0.16, 'C': 0.27, 'D': 0.34}
    CORAAL {'A': 0.1, 'B': 0.22, 'C': 0.44, 'D': 0.24}  now: {'A': 0.23, 'B': 0.16, 'C': 0.27, 'D': 0.34}
    EdAcc {'A': 0.14, 'B': 0.13, 'C': 0.27, 'D': 0.46}  now: {'A': 0.23, 'B': 0.16, 'C': 0.27, 'D': 0.34}
    Earnings-22 {'A': 0.25, 'B': 0.04, 'C': 0.26, 'D': 0.45}  now: {'A': 0.23, 'B': 0.16, 'C': 0.27, 'D': 0.34}
  Observed engine averages over the four data sets (plug-in, %): {'Qwen3': 2.12, 'Whisper': 2.17, 'Parakeet': 2.46, 'Nemotron': 1.79}

== Paired design: sentences per engine pair for 80% power
  2% vs 4%: {'phi=0': 1144, 'phi=0.2': 929, 'phi=0.4': 713}
  2% vs 3%: {'phi=0': 3828, 'phi=0.2': 3079, 'phi=0.4': 2329}
  15% vs 25%: {'phi=0': 253, 'phi=0.2': 205, 'phi=0.4': 156}

== Screening-score slices: ratings needed relative to plain stratification
  AUC 0.75: x0.87
  AUC 0.85: x0.71
  AUC 0.9: x0.60

== Reversals ('opposite of the record'), Supreme Court, each engine's own cases
  totals: {'Parakeet': 126, 'Qwen3': 92, 'Nemotron': 87, 'Whisper': 81}  arguments: 258
  variance/mean per argument (1 = Poisson): {'Parakeet': 1.1, 'Qwen3': 1.13, 'Nemotron': 1.08, 'Whisper': 1.09}
                pair    counts paired bootstrap 95% of diff rate ratio (cluster 95%)  p exact binomial (ignores pairing)  p sign-flip (paired)  p Holm
   Parakeet vs Qwen3 126 vs 92                     10 to 59      1.37 (1.09 to 1.72)                              0.0252                0.0081  0.0324
Parakeet vs Nemotron 126 vs 87                     15 to 63      1.45 (1.15 to 1.82)                              0.0091                0.0015  0.0075
 Parakeet vs Whisper 126 vs 81                     20 to 70      1.56 (1.21 to 2.00)                              0.0022                0.0006  0.0036
   Qwen3 vs Nemotron  92 vs 87                    -19 to 29      1.06 (0.81 to 1.38)                              0.7651                0.7460  1.0000
    Qwen3 vs Whisper  92 vs 81                    -12 to 35      1.14 (0.86 to 1.50)                              0.4472                0.4145  1.0000
 Nemotron vs Whisper  87 vs 81                    -19 to 31      1.07 (0.80 to 1.45)                              0.6998                0.6986  1.0000
  Poisson GEE by argument, rate ratio against Whisper: {'Nemotron': '1.07 (0.80 to 1.45)', 'Qwen3': '1.14 (0.86 to 1.50)', 'Parakeet': '1.56 (1.21 to 1.99)'}  within-argument correlation: 0.26
```
