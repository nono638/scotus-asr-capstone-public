"""Agreement among severity raters (humans and LLM judges) on an ordinal 0-4 scale.

Input: a long table with one row per rating: unit (sentence or clip id), rater, level (0-4).
Missing ratings are simply absent rows. Needs numpy, pandas, krippendorff (>=0.8), scikit-learn.

Primary:   Krippendorff's alpha, ordinal metric, all raters, with a unit bootstrap CI.
Secondary: Gwet's AC2 with quadratic weights (more stable when most ratings sit at 0-1).
Also:      exact and within-one agreement, serious-level (3-4) specific agreement,
           and pairwise quadratic-weighted Cohen's kappa for human-vs-LLM pairs.
"""
from __future__ import annotations

import itertools

import krippendorff
import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score

LEVELS = np.arange(5)          # 0..4; declare all of them, even ones nobody used
SERIOUS = 3                    # levels 3 and 4 count as serious


def wide(long: pd.DataFrame, raters=None) -> pd.DataFrame:
    """Raters x units matrix, NaN where a rater did not rate a unit."""
    m = long.pivot_table(index="rater", columns="unit", values="level", aggfunc="first")
    return m if raters is None else m.loc[list(raters)]


def alpha(m: pd.DataFrame, level: str = "ordinal") -> float:
    return float(krippendorff.alpha(reliability_data=m.to_numpy(float),
                                    level_of_measurement=level, value_domain=LEVELS))


def _weights(kind: str) -> np.ndarray:
    k = LEVELS[:, None].astype(float); l = LEVELS[None, :].astype(float)
    span = LEVELS.max() - LEVELS.min()
    if kind == "identity":
        return (k == l).astype(float)
    if kind == "quadratic":
        return 1 - (k - l) ** 2 / span ** 2
    if kind == "linear":
        return 1 - np.abs(k - l) / span
    raise ValueError(kind)


def gwet_ac2(m: pd.DataFrame, weights: str = "quadratic") -> float:
    """Gwet's AC1 (weights='identity') / AC2 for any number of raters, missing allowed.
    Formulas as in Gwet's Handbook of Inter-Rater Reliability and the irrCAC package."""
    w = _weights(weights)
    x = m.to_numpy(float).T                      # units x raters
    x = x[~np.all(np.isnan(x), axis=1)]
    q = len(LEVELS)
    r = np.stack([(x == c).sum(axis=1) for c in LEVELS], axis=1).astype(float)  # units x q
    ri = r.sum(axis=1)
    rstar = r @ w.T
    two = ri >= 2
    pa = np.mean((r[two] * (rstar[two] - 1)).sum(axis=1) / (ri[two] * (ri[two] - 1)))
    pi = (r / ri[:, None]).mean(axis=0)
    pe = w.sum() / (q * (q - 1)) * np.sum(pi * (1 - pi))
    return float((pa - pe) / (1 - pe))


def percent_agreement(m: pd.DataFrame, within: int = 0) -> float:
    """Share of rater pairs (within units) whose levels differ by <= within."""
    agree = total = 0
    for _, col in m.items():
        v = col.dropna().to_numpy()
        for a, b in itertools.combinations(v, 2):
            total += 1
            agree += abs(a - b) <= within
    return agree / total if total else float("nan")


def serious_agreement(m: pd.DataFrame) -> dict:
    """Positive specific agreement on 'serious' (level >= 3), pooled over rater pairs:
    2a / (2a + b + c), where a = pairs where both said serious and b + c = pairs where only one did."""
    both = one_or_more = 0
    for _, col in m.items():
        v = col.dropna().to_numpy() >= SERIOUS
        for a, b in itertools.combinations(v, 2):
            both += a and b
            one_or_more += a or b
    psa = 2 * both / (both + one_or_more) if one_or_more else float("nan")
    return {"pairs_both_serious": int(both), "pairs_only_one_serious": int(one_or_more - both),
            "positive_agreement": psa}


def confusion(m: pd.DataFrame, a: str, b: str) -> pd.DataFrame:
    """Rows: rater a's level; columns: rater b's level (units both rated). Shows leniency at a glance."""
    ok = m.loc[a].notna() & m.loc[b].notna()
    return pd.crosstab(m.loc[a, ok].astype(int).rename(a), m.loc[b, ok].astype(int).rename(b))


def pairwise_weighted_kappa(m: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for a, b in itertools.combinations(m.index, 2):
        ok = m.loc[a].notna() & m.loc[b].notna()
        ya, yb = m.loc[a, ok].astype(int), m.loc[b, ok].astype(int)
        rows.append({"pair": f"{a} vs {b}", "n": int(ok.sum()),
                     "kappa_quadratic": cohen_kappa_score(ya, yb, weights="quadratic", labels=LEVELS),
                     "alpha_ordinal": alpha(m.loc[[a, b]]),
                     "exact": float((ya == yb).mean())})
    return pd.DataFrame(rows)


def bootstrap(m: pd.DataFrame, stat, n_boot: int = 2000, seed: int = 698, minimum: float | None = None) -> dict:
    """Resample units (clips/sentences) with replacement, keeping each unit's ratings together."""
    rng = np.random.default_rng(seed)
    cols = m.columns.to_numpy()
    vals = []
    for _ in range(n_boot):
        pick = rng.choice(len(cols), size=len(cols), replace=True)
        sample = m.iloc[:, pick]
        sample.columns = range(len(pick))        # duplicates must stay separate units
        v = stat(sample)
        if np.isfinite(v):
            vals.append(v)
    vals = np.array(vals)
    out = {"estimate": stat(m), "low": float(np.percentile(vals, 2.5)),
           "high": float(np.percentile(vals, 97.5)), "draws_used": len(vals)}
    if minimum is not None:
        out[f"P(below {minimum})"] = float(np.mean(vals < minimum))
    return out


def report(long: pd.DataFrame, raters=None, n_boot: int = 2000) -> None:
    m = wide(long, raters)
    print(f"units rated by 2+ raters: {(m.notna().sum() >= 2).sum()} of {m.shape[1]}; raters: {list(m.index)}")
    print("level counts by rater:\n", m.apply(lambda r: r.value_counts().reindex(LEVELS, fill_value=0), axis=1))
    print("primary   alpha (ordinal):", bootstrap(m, alpha, n_boot, minimum=0.667))
    print("secondary AC2 (quadratic):", bootstrap(m, gwet_ac2, n_boot))
    print("sensitivity alpha (interval):", round(alpha(m, "interval"), 3))
    print("exact agreement:", round(percent_agreement(m), 3),
          " within one level:", round(percent_agreement(m, within=1), 3))
    print("serious (3-4):", serious_agreement(m))
    print(pairwise_weighted_kappa(m).round(3).to_string(index=False))


if __name__ == "__main__":
    import sys
    df = pd.read_csv(sys.argv[1])          # columns: unit, rater, level
    report(df)
