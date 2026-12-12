"""Hypothesis 1: do people make fewer negation errors than engines?

The plan is hypothesis-tests.md and the formulas are hypothesis-math.md, "Hypothesis 1"
(26 Nov 2026). This script follows them; it does not change the test.

    Null:        the record's rate of real negation errors is the same as or higher than an
                 engine's.
    Alternative: the record's rate is lower. One-sided, alpha = 0.05.

The spots (text only, from the meaning study)
---------------------------------------------
findings/error-meaning/flagged.csv.gz, cleaned spots only (any_reason False), with a clause
negation on one side only (clause_negation) that the NLI model says contradicts (contradicts).
  N_R   spots where the record stands alone (source == "record").
  M_e   spots where engine e stands alone.
  S_e   record spots where engine e was one of the majority against the record. The file has
        only how many engines backed each spot, so who they were is worked out again from the
        line-ups (tools/lineup.py, the same rules as tools/error_meaning.py) and checked
        against that count. Saved to findings/negation-errors/backers.csv, so the test runs
        without the line-ups (on either laptop) once that file exists.
The average engine is over the four engines run on every data set (K = 4: Nemotron, Parakeet,
Qwen3, Whisper): M_bar = mean of M_e, S_bar = mean of S_e. Canary and Granite ran on EdAcc only;
their spots are in the engine pool (1,023) but not in the average or the per-engine tests.

The listening (findings/whose-error/, tools/whose_error.py)
-----------------------------------------------------------
Two strata, each a random draw from its pool. The latest answer for a spot counts (the second,
text-and-sound answer when there is one).
  negation_record  "engines" = the record was wrong (x_R); "record" = the record was right (y_R).
  negation_engine  "record" = the engine was wrong (x_E).
n is the number answered in each stratum. Run 1: ambiguous, both right, can't make out
(inaudible), our bug, and neither count as "not an error". Run 2: those are dropped from n.

The test
--------
  p_R = x_R/n_R, r_R = y_R/n_R, q = x_E/n_E
  R = N_R p_R                     the record's real negation errors
  E = M q + S r_R                 an engine's (M, S: M_bar, S_bar or one engine's M_e, S_e)
  theta = ln E - ln R             0 means the same; H1: theta > 0
  Var(p) = p(1-p)/n * f, f = (N-n)/(N-1) (finite population; N = the stratum's pool)
  Cov(p_R, r_R) = -p_R r_R / n_R * f_R
  Var(ln R) = Var(p_R)/p_R^2
  Var(ln E) = (M^2 Var(q) + S^2 Var(r_R)) / E^2
  Cov(ln E, ln R) = S/(E p_R) * Cov(r_R, p_R)
  SE = sqrt(Var(ln E) + Var(ln R) - 2 Cov),  z = theta/SE,  p = 1 - Phi(z)
  95% range for the ratio E/R: exp(theta +- 1.96 SE)
  Bootstrap check: resample each stratum's answers with replacement 20,000 times; p_boot is
  the share of resamples with theta* <= 0.
Per engine: the same with M_e and S_e, Holm-corrected across the four engines.
Per data set: counts only, no test (2-18 answered spots per data set per stratum).

Run (processor only):
    CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python.exe -X utf8 asr-capstone/tools/negation_test.py
    ... --rebuild-backers   work out who backed each record spot again from the line-ups
Writes findings/negation-errors/ (results.csv, by-data-set.csv, backers.csv, summary.txt).
"""
from __future__ import annotations

import os

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"       # processor only

import argparse
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lineup  # noqa: E402

FLAGGED = lineup.FINDINGS / "error-meaning" / "flagged.csv.gz"
OUT = lineup.FINDINGS / "negation-errors"
BACKERS = OUT / "backers.csv"
ENGINES = ["Nemotron", "Parakeet", "Qwen3", "Whisper"]      # the K = 4 on every data set
ALL_ENGINES = ENGINES + ["Canary", "Granite"]               # EdAcc has these two as well
CORPORA = ["scotus", "coraal", "edacc", "earnings22"]
NAMES = {"scotus": "Supreme Court", "coraal": "CORAAL", "edacc": "EdAcc", "earnings22": "Earnings-22"}
NOT_AN_ERROR = ["ambiguous", "both_right", "inaudible", "bug", "neither"]
DRAWS = 20_000
SEED = 698
ALPHA = 0.05


# ---------------------------------------------------------------- the spots

def negation_spots() -> pd.DataFrame:
    """The cleaned clause-negation spots the NLI model says contradict."""
    f = pd.read_csv(FLAGGED, keep_default_na=False,
                    dtype={"recording": str, "part": str, "wrong": str, "right": str})
    for col in ("any_reason", "clause_negation", "contradicts"):
        f[col] = f[col].astype(str) == "True"
    f = f[~f.any_reason & f.clause_negation & f.contradicts].copy()
    f["pos"] = f.pos.astype(int)
    f["backers"] = f.backers.astype(int)
    return f


def find_backers(record: pd.DataFrame) -> pd.DataFrame:
    """Which engines made up the majority at each record spot, from the line-ups.

    The same rules as tools/error_meaning.py: an engine backs a swap if it wrote the
    majority's token there with its neighbours matching the record; an "added" spot (the
    record has a token the majority lacks) if it dropped that token the same way; an
    "omitted" spot if it added the majority's token in that gap and nothing else around it.
    """
    import error_meaning as em
    rows = []
    for corpus in CORPORA:
        here = record[record.corpus == corpus]
        jobs = {(j["term"], j["docket"]): j for j in lineup.recordings(corpus)}
        for (part, rec), spots in here.groupby(["part", "recording"]):
            lined = lineup.load(jobs[(part, rec)])
            names = list(lined)
            tokens = lined[names[0]][2].reference.tokens
            states, added = {}, {}
            for name in names:
                states[name], added[name], _ = em.engine_states(lined[name][2], len(tokens))

            def eq(name, i):
                return 0 <= i < len(tokens) and states[name][i][0] == "equal"

            def calm(name, i):
                return eq(name, i - 1) and eq(name, i + 1) and i not in added[name] and i + 1 not in added[name]

            def gap_calm(name, i):
                return eq(name, i - 1) and eq(name, i) and i - 1 not in added[name] and i + 1 not in added[name]

            for s in spots.itertuples():
                i = s.pos
                if s.kind == "swap":
                    assert tokens[i] == s.wrong, (corpus, rec, i)
                    who = [e for e in names if states[e][i][0] == "sub" and states[e][i][1] == s.right and calm(e, i)]
                elif s.kind == "added":
                    assert tokens[i] == s.wrong, (corpus, rec, i)
                    who = [e for e in names if states[e][i][0] == "del" and calm(e, i)]
                else:
                    who = [e for e in names if added[e].get(i) == [s.right] and gap_calm(e, i)]
                if len(who) != s.backers:
                    raise SystemExit(f"{corpus} {rec} pos {i}: {len(who)} backers found, "
                                     f"{s.backers} in flagged.csv.gz; the line-ups have changed")
                rows.append({"corpus": corpus, "part": part, "recording": rec, "pos": i, "kind": s.kind,
                             "backers": s.backers, "backed_by": "|".join(who)})
    return pd.DataFrame(rows)


def pool_counts(rebuild: bool) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Per data set: N_R, each engine's M_e and S_e. Returns (counts, record spots with backers)."""
    f = negation_spots()
    record = f[f.source == "record"]
    if rebuild or not BACKERS.exists():
        b = find_backers(record)
        OUT.mkdir(parents=True, exist_ok=True)
        b.to_csv(BACKERS, index=False)
    b = pd.read_csv(BACKERS, keep_default_na=False, dtype={"recording": str, "part": str})
    assert len(b) == len(record), "backers.csv does not match flagged.csv.gz: run with --rebuild-backers"
    rows = []
    for corpus in CORPORA:
        row = {"corpus": corpus, "N_R": int((record.corpus == corpus).sum())}
        here = b[b.corpus == corpus].backed_by.str.split("|")
        for e in ALL_ENGINES:
            row[f"M_{e}"] = int(((f.corpus == corpus) & (f.source == e)).sum())
            row[f"S_{e}"] = int(sum(e in who for who in here))
        rows.append(row)
    return pd.DataFrame(rows), b


# ---------------------------------------------------------------- the listening

def listening() -> tuple[pd.DataFrame, dict]:
    """The latest answer for every answered spot in the two negation strata, and the facts
    needed to say whether the answered spots are still a random sample."""
    import whose_error as we
    q = we.queue().reset_index()
    first = we.answers().set_index("item").verdict
    second = we.second_answers().set_index("item").verdict
    q["verdict"] = [second.get(i, first.get(i, "")) for i in q.item]
    answered = q[q.verdict != ""]
    # The page serves spots in queue order. If the answered ones are exactly the first n in
    # that (shuffled) order, they are a random subset of each stratum.
    orders = sorted(answered.order.astype(int))
    facts = {"answered_all_strata": len(answered),
             "answered_are_first_in_order": orders == list(range(1, len(orders) + 1))}
    neg = q[q.stratum.isin(["negation_record", "negation_engine"])]
    facts["pools"] = neg.groupby("stratum").pool.first().astype(int).to_dict()
    facts["drawn"] = neg.groupby("stratum").size().to_dict()
    return neg[neg.verdict != ""][["item", "stratum", "corpus", "verdict"]], facts


def answer_codes(a: pd.DataFrame, drop_unclear: bool) -> tuple[np.ndarray, np.ndarray]:
    """Record stratum: 1 = record wrong, 2 = record right, 0 = neither of those.
    Engine stratum: 1 = engine wrong, 0 = not. Run 2 drops the unclear answers from n."""
    if drop_unclear:
        a = a[~a.verdict.isin(NOT_AN_ERROR)]
    rec = a[a.stratum == "negation_record"].verdict
    eng = a[a.stratum == "negation_engine"].verdict
    rec_codes = np.select([rec == "engines", rec == "record"], [1, 2], 0)
    eng_codes = (eng == "record").astype(int).to_numpy()
    return rec_codes, eng_codes


# ---------------------------------------------------------------- the test

def phi(z: float) -> float:
    """The standard normal's cumulative distribution."""
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def delta_test(N_R, N_E, M, S, x_R, y_R, n_R, x_E, n_E) -> dict:
    """Ratio E/R, its log theta, the delta-method SE, z and one-sided p (hypothesis-math.md)."""
    p_R, r_R, q = x_R / n_R, y_R / n_R, x_E / n_E
    f_R, f_E = (N_R - n_R) / (N_R - 1), (N_E - n_E) / (N_E - 1)
    R, E = N_R * p_R, M * q + S * r_R
    theta = math.log(E) - math.log(R)
    var_p = p_R * (1 - p_R) / n_R * f_R
    var_r = r_R * (1 - r_R) / n_R * f_R
    var_q = q * (1 - q) / n_E * f_E
    cov_pr = -p_R * r_R / n_R * f_R
    var_lnR = var_p / p_R ** 2
    var_lnE = (M ** 2 * var_q + S ** 2 * var_r) / E ** 2
    cov_ln = S / (E * p_R) * cov_pr
    se = math.sqrt(var_lnE + var_lnR - 2 * cov_ln)
    z = theta / se
    return {"p_R": p_R, "r_R": r_R, "q": q, "R": R, "E": E, "ratio": E / R, "theta": theta, "se": se,
            "lo": math.exp(theta - 1.96 * se), "hi": math.exp(theta + 1.96 * se), "z": z, "p": 1 - phi(z)}


def bootstrap(N_R, M, S, rec_codes, eng_codes, rng) -> dict:
    """Resample each stratum's answers with replacement; p = share of theta* <= 0."""
    n_R, n_E = len(rec_codes), len(eng_codes)
    r = rec_codes[rng.integers(0, n_R, (DRAWS, n_R))]
    e = eng_codes[rng.integers(0, n_E, (DRAWS, n_E))]
    p_R, r_R, q = (r == 1).mean(1), (r == 2).mean(1), e.mean(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        theta = np.log(M * q + S * r_R) - np.log(N_R * p_R)
    # A resample with no record errors has theta = +inf (above 0); none for engines, -inf.
    theta = np.where(np.isnan(theta), 0.0, theta)
    lo, hi = np.percentile(theta, [2.5, 97.5])
    return {"p_boot": float((theta <= 0).mean()), "boot_lo": float(np.exp(lo)), "boot_hi": float(np.exp(hi))}


def holm(p: list[float]) -> list[float]:
    """Holm's step-down adjusted p-values."""
    order = np.argsort(p)
    m, out, running = len(p), [0.0] * len(p), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p[i]))
        out[i] = running
    return out


def run(counts: pd.DataFrame, a: pd.DataFrame, pools: dict, drop_unclear: bool, rng) -> list[dict]:
    rec_codes, eng_codes = answer_codes(a, drop_unclear)
    n_R, n_E = len(rec_codes), len(eng_codes)
    x_R, y_R, x_E = int((rec_codes == 1).sum()), int((rec_codes == 2).sum()), int(eng_codes.sum())
    N_R = int(counts.N_R.sum())
    N_E = int(sum(counts[f"M_{e}"].sum() for e in ALL_ENGINES))
    assert N_R == pools["negation_record"] and N_E == pools["negation_engine"], "pools differ from the sample's"
    M = {e: int(counts[f"M_{e}"].sum()) for e in ENGINES}
    S = {e: int(counts[f"S_{e}"].sum()) for e in ENGINES}
    M["average engine"], S["average engine"] = np.mean(list(M.values())), np.mean(list(S.values()))
    label = "2: unclear answers dropped" if drop_unclear else "1: unclear answers = not an error"
    rows = []
    for who in ["average engine"] + ENGINES:
        d = delta_test(N_R, N_E, M[who], S[who], x_R, y_R, n_R, x_E, n_E)
        b = bootstrap(N_R, M[who], S[who], rec_codes, eng_codes, rng)
        rows.append({"run": label, "engine": who, "N_R": N_R, "N_E": N_E, "M": M[who], "S": S[who],
                     "n_R": n_R, "x_R": x_R, "y_R": y_R, "n_E": n_E, "x_E": x_E, **d, **b})
    for col in ("p", "p_boot"):
        adj = holm([r[col] for r in rows[1:]])
        rows[0][f"{col}_holm"] = np.nan
        for r, h in zip(rows[1:], adj):
            r[f"{col}_holm"] = h
    return rows


# ---------------------------------------------------------------- per data set (description)

def by_data_set(counts: pd.DataFrame, a: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for c in counts.itertuples():
        here = a[a.corpus == c.corpus]
        rec, eng = here[here.stratum == "negation_record"].verdict, here[here.stratum == "negation_engine"].verdict
        rows.append({"data_set": NAMES[c.corpus], "N_R": c.N_R,
                     **{f"M_{e}": getattr(c, f"M_{e}") for e in ALL_ENGINES},
                     "S_bar": sum(getattr(c, f"S_{e}") for e in ENGINES) / len(ENGINES),
                     "rec_heard": len(rec), "rec_record_wrong": int((rec == "engines").sum()),
                     "rec_record_right": int((rec == "record").sum()),
                     "eng_heard": len(eng), "eng_engine_wrong": int((eng == "record").sum()),
                     "eng_engine_right": int((eng == "engines").sum())})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--rebuild-backers", action="store_true",
                    help="work out who backed each record spot again from the line-ups")
    args = ap.parse_args()
    rng = np.random.default_rng(SEED)

    counts, _ = pool_counts(args.rebuild_backers)
    a, facts = listening()
    rows = run(counts, a, facts["pools"], False, rng) + run(counts, a, facts["pools"], True, rng)
    res = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    res.round(6).to_csv(OUT / "results.csv", index=False)
    ds = by_data_set(counts, a)
    ds.to_csv(OUT / "by-data-set.csv", index=False)

    lines = ["Hypothesis 1: people make fewer negation errors than engines",
             f"N_R = {int(counts.N_R.sum())}; engine pool = {facts['pools']['negation_engine']}; "
             + ", ".join(f"M_{e} = {int(counts[f'M_{e}'].sum())}" for e in ALL_ENGINES),
             "S_e (record spots where the engine was in the majority): "
             + ", ".join(f"{e} {int(counts[f'S_{e}'].sum())}" for e in ALL_ENGINES),
             f"answered spots are the first in the shuffled queue order: {facts['answered_are_first_in_order']}",
             "answers by stratum:",
             a.groupby(["stratum", "verdict"]).size().unstack(fill_value=0).to_string(), ""]
    show = ["engine", "n_R", "x_R", "y_R", "n_E", "x_E", "R", "E", "ratio", "lo", "hi", "z", "p", "p_boot",
            "p_holm", "p_boot_holm"]
    for label, g in res.groupby("run"):
        lines += [f"Run {label}", g[show].round(3).to_string(index=False), ""]
    lines += ["Per data set (description only, no test)", ds.to_string(index=False)]
    text = "\n".join(lines) + "\n"
    (OUT / "summary.txt").write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
