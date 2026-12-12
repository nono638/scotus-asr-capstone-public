"""Overnight 2, part A: do CORAAL, EdAcc and Earnings-22 stay worse than the Supreme Court
once measured audio quality is held equal?

THE QUESTION
  The four engines' word error rates are about 4% to 5.5% on the Supreme Court and 10% to 16%
  on the other three data sets. The audio-condition labels of 9-10 December measure, second by
  second, the signal-to-noise ratio (Brouhaha, capped at 30 dB), reverberation (Brouhaha C50),
  two quality scorers (DNSMOS overall; SQUIM STOI, PESQ and SI-SDR, per 10-second window) and
  narrowband audio, and separately the turn-taking conditions (overlap, speaker change). This
  script asks whether the gap between data sets is still there (a) inside the same band of each
  measure, (b) on seconds that are good by every measure with one speaker, (c) when each data
  set is re-weighted to the Supreme Court's own mix of quality, and (d) in a Poisson regression
  with a term per data set and the quality terms. Post hoc: nothing here was planned before the
  results were seen. It can say "the gap holds (or not) with measured quality held equal"; it
  cannot say what causes the gap.

HOW TO RUN (tables environment; reads D: read-only; no GPU, no network; about 15 minutes)
    D:\\audio-labels-env\\venvs\\tables\\Scripts\\python.exe tools/overnight2_dataset_gap.py
    ... --boot 300        recordings resampled this many times for the re-weighted comparison
    ... --no-speakers     skip the check that leaves CORAAL's interviewers out (it reads words.parquet)
    ... --regression-only write only A-regression.csv (the other three tables take most of the time)

WHAT IT READS
  D:/scotus-corpus/experiments/audio-conditions/full/master/seconds.parquet (and words.parquet,
  only to find who speaks in each CORAAL second), through tools/audio_conditions/master_tables.py's
  CONDITIONS rules and condition_model.py's main_speakers(). It changes none of them.

WHAT IT WRITES (all under findings/overnight-2/, names starting "A-")
  A-support.csv        seconds, seconds with reference words, and reference tokens of each data
                       set in each band of each measure, with shares (common support)
  A-matched.csv        per measure band (all seconds, and single-speaker seconds only): each
                       engine's errors, reference tokens and error rate per data set, and the
                       ratio to the Supreme Court's rate in the same band; also the "clean" and
                       "good by every measure" subsets
  A-standardised.csv   each data set's error rate re-weighted to the Supreme Court's mix of
                       quality strata (direct standardisation over the strata both have), with
                       the share of each side's tokens the common strata cover and a
                       recording-bootstrap interval
  A-regression.csv     data-set rate ratios against the Supreme Court: raw, with quality terms,
                       with quality and turn-taking, and checks; 95% intervals from standard
                       errors clustered by recording; four engines together and each alone

DEFINITIONS
  error rate    (substituted + deleted + inserted) / (correct + substituted + deleted) tokens,
                added up over the seconds in the group (pooled, not a mean of recordings).
  quality score a 10-second window's DNSMOS / SQUIM score is given to each of its ten seconds;
                a window with under 5 s of speech goes in its own band (the scorers were not
                meant for silence).
  "poor quality" label: NOT used anywhere here. The README marks it "do not use" (DNSMOS and
                SQUIM never agreed on a poor window). The continuous scores are used instead.
  clean         one speaker, no speaker change, and none of: low SNR, music, laughter, not
                English, reverberant speaker. (condition_followups.py's "clean" also removes
                "poor quality" seconds; this one does not, for the reason above.)
  good by every measure   clean, and SNR 20 dB or more, STOI 0.95 or more, SI-SDR 15 dB or
                more, DNSMOS overall 2.75 or more, C50 30 dB or more, not narrowband.
"""
from __future__ import annotations

import argparse
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "audio_conditions"))
from master_tables import CONDITIONS, MASTER  # noqa: E402

OUT = HERE.parent / "findings" / "overnight-2"
ENGINES = ["Qwen3", "Nemotron", "Parakeet", "Whisper"]
CORPORA = ["scotus", "coraal", "earnings22", "edacc"]
NAMES = {"scotus": "Supreme Court", "coraal": "CORAAL", "earnings22": "Earnings-22", "edacc": "EdAcc"}
TURNS_REF = "one speaker, no change"
MIN_STRATUM = 500  # reference tokens a stratum needs on both sides to count as common


def band(x: pd.Series, edges: list[float], labels: list[str], missing: str) -> pd.Series:
    out = pd.cut(x, [-np.inf, *edges, np.inf], labels=labels, right=False).astype(object)
    return out.where(x.notna(), missing)


#: measure -> (column, edges, labels, name for a missing value). Bands are [low, high).
BANDS = {
    "snr": ("nz_snr_db_agreed", [5, 10, 15, 20, 25, 29.995],
            ["under 5 dB", "5 to 10", "10 to 15", "15 to 20", "20 to 25", "25 to 30", "30 (the cap)"],
            "no SNR (no agreed speech)"),
    "c50": ("nz_c50_db", [10, 20, 30, 40, 50],
            ["under 10 dB", "10 to 20", "20 to 30", "30 to 40", "40 to 50", "50 or more"], "no C50"),
    "dnsmos": ("q_dnsmos_ovrl", [2.25, 2.5, 2.75, 3.0, 3.25],
               ["under 2.25", "2.25 to 2.5", "2.5 to 2.75", "2.75 to 3.0", "3.0 to 3.25", "3.25 or more"],
               "window under 5 s speech"),
    "stoi": ("q_squim_stoi", [0.8, 0.9, 0.95, 0.98],
             ["under 0.8", "0.8 to 0.9", "0.9 to 0.95", "0.95 to 0.98", "0.98 or more"],
             "window under 5 s speech"),
    "sisdr": ("q_squim_si_sdr", [0, 10, 15, 20],
              ["under 0 dB", "0 to 10", "10 to 15", "15 to 20", "20 or more"], "window under 5 s speech"),
    "pesq": ("q_squim_pesq", [1.5, 2.0, 2.5, 3.0],
             ["under 1.5", "1.5 to 2.0", "2.0 to 2.5", "2.5 to 3.0", "3.0 or more"], "window under 5 s speech"),
    "above4k": ("vc_above4k_db", [-60, -40, -25, -15],
                ["under -60 dB", "-60 to -40", "-40 to -25", "-25 to -15", "-15 or more"], "no value"),
    "band_hz": ("vc_recording_band_hz", [4000, 8000, 12000, 16000],
                ["under 4 kHz", "4 to 8 kHz", "8 to 12 kHz", "12 to 16 kHz", "16 kHz or more"], "no value"),
    "level": ("vc_speech_level_lufs", [-40, -30, -25, -20],
              ["under -40 LUFS", "-40 to -30", "-30 to -25", "-25 to -20", "-20 or more"], "no value"),
}
QUALITY = ["snr", "c50", "dnsmos", "stoi", "sisdr", "pesq", "narrowband", "reverberant speaker"]
WIDER = [*QUALITY, "above4k", "level"]
OTHER = ["music", "laughter", "not English", "fast speech", "slow speech"]


# ---------------------------------------------------------------- the frame

def load() -> pd.DataFrame:
    import pyarrow.parquet as pq  # noqa: PLC0415
    names = pq.ParquetFile(MASTER / "seconds.parquet").schema.names
    labels = [n for n in names if n.startswith("lab_") and not n.endswith("_sure")]
    counts = [f"{e}_{k}" for e in ENGINES for k in "CSDI"]
    raw = sorted({v[0] for v in BANDS.values()} | {"q_speech_s", "q_window_s", "vc_narrowband"})
    s = pd.read_parquet(MASTER / "seconds.parquet",
                        columns=["recording", "corpus", "second", "ref_tokens", "n_speaker_changes",
                                 *counts, *raw, *labels])
    s["corpus"] = s["corpus"].astype(str)
    s["recording"] = s["recording"].astype(str)
    s["second"] = s["second"].astype("int64")
    s = s.sort_values(["recording", "second"], kind="stable").reset_index(drop=True)
    for name, rule in CONDITIONS.items():
        s[name] = rule(s).astype("int8")
    s["turns"] = np.select(
        [(s["overlap"] == 1) & (s["speaker change"] == 1), s["overlap"] == 1, s["speaker change"] == 1],
        ["overlap and speaker change", "overlap only", "speaker change only"], TURNS_REF)
    s = s.drop(columns=[*labels, "n_speaker_changes"])
    # A 10-second window's scores sit on the window's first second: give them to all ten.
    window = s["second"] // 10
    for col in ["q_speech_s", "q_dnsmos_ovrl", "q_squim_stoi", "q_squim_pesq", "q_squim_si_sdr"]:
        s[col] = s.groupby([s["recording"], window], sort=False)[col].transform("first")
    thin = ~(s["q_speech_s"] >= 5)
    for col in ["q_dnsmos_ovrl", "q_squim_stoi", "q_squim_pesq", "q_squim_si_sdr"]:
        s.loc[thin, col] = np.nan
    for name, (col, edges, labs, missing) in BANDS.items():
        s[name] = band(s[col], edges, labs, missing)
    s["narrowband"] = np.where(s["vc_narrowband"].fillna(False).astype(bool), "narrowband", "not narrowband")
    for e in ENGINES:
        s[f"err_{e}"] = (s[f"{e}_S"] + s[f"{e}_D"] + s[f"{e}_I"]).fillna(0)
        s[f"n_{e}"] = (s[f"{e}_C"] + s[f"{e}_S"] + s[f"{e}_D"]).fillna(0)
    s["single"] = s["turns"] == TURNS_REF
    s["clean"] = (s["single"] & (s[["low or very low SNR", "music", "laughter", "not English",
                                    "reverberant speaker"]].sum(axis=1) == 0))
    s["good"] = (s["clean"] & (s["nz_snr_db_agreed"] >= 20) & (s["q_squim_stoi"] >= 0.95)
                 & (s["q_squim_si_sdr"] >= 15) & (s["q_dnsmos_ovrl"] >= 2.75) & (s["nz_c50_db"] >= 30)
                 & (s["narrowband"] == "not narrowband"))
    s["reverberant speaker"] = np.where(s["reverberant speaker"] == 1, "yes", "no")
    for k in OTHER:
        s[k] = np.where(s[k] == 1, "yes", "no")
    print(f"frame: {len(s):,} seconds, {s['recording'].nunique()} recordings")
    return s


def coraal_interviewers(s: pd.DataFrame) -> pd.Series:
    """True for a CORAAL second whose main speaker is not an interviewee (condition_model's rule)."""
    from condition_model import main_speakers  # noqa: PLC0415
    m = main_speakers()
    m["recording"] = m["recording"].astype(str)
    t = s[["recording", "second"]].merge(m, on=["recording", "second"], how="left")
    sp = t.groupby("recording", sort=False)["speaker"].transform(lambda x: x.ffill().bfill()).fillna("").astype(str)
    low = sp.str.lower().to_numpy()
    interviewee = np.char.find(low.astype(str), "_int_") < 0
    known = (np.char.find(low.astype(str), "_f_") >= 0) | (np.char.find(low.astype(str), "_m_") >= 0)
    return pd.Series((s["corpus"].to_numpy() == "coraal") & ~(interviewee & known), index=s.index)


# ---------------------------------------------------------------- 1. support

def support(s: pd.DataFrame) -> pd.DataFrame:
    rows = []
    s = s.assign(has_ref=(s["ref_tokens"] > 0).astype(int), one=1)
    measures = [*BANDS, "narrowband", "reverberant speaker", "turns"]
    flags = {"low or very low SNR (label)": s["low or very low SNR"] == 1, "clean": s["clean"],
             "good by every measure": s["good"]}
    for m in measures:
        g = s.groupby(["corpus", m], observed=True)[["one", "has_ref", "ref_tokens"]].sum().reset_index()
        g = g.rename(columns={m: "band"})
        g.insert(0, "measure", m)
        rows.append(g)
    for name, mask in flags.items():
        g = s.assign(band=np.where(mask, "yes", "no")).groupby(["corpus", "band"])[["one", "has_ref", "ref_tokens"]].sum().reset_index()
        g.insert(0, "measure", name)
        rows.append(g)
    out = pd.concat(rows, ignore_index=True).rename(columns={"one": "seconds", "has_ref": "seconds_with_ref"})
    tot = out.groupby(["measure", "corpus"])[["seconds", "ref_tokens"]].transform("sum")
    out["share_of_seconds_pct"] = (100 * out["seconds"] / tot["seconds"]).round(2)
    out["share_of_ref_tokens_pct"] = (100 * out["ref_tokens"] / tot["ref_tokens"]).round(2)
    order = {m: i for i, m in enumerate([*measures, *flags])}
    lab = {m: {b: i for i, b in enumerate([*BANDS[m][2], BANDS[m][3]])} for m in BANDS}
    out["_m"] = out["measure"].map(order)
    out["_b"] = [lab.get(m, {}).get(b, 0) for m, b in zip(out["measure"], out["band"])]
    out["_c"] = out["corpus"].map({c: i for i, c in enumerate(CORPORA)})
    return out.sort_values(["_m", "_b", "band", "_c"]).drop(columns=["_m", "_b", "_c"]).reset_index(drop=True)


# ---------------------------------------------------------------- 2. matched

def rates(g: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Errors, reference tokens and recordings per group, long by engine plus the four pooled."""
    cols = [f"{k}_{e}" for e in ENGINES for k in ("err", "n")]
    a = g.groupby(keys, observed=True)[cols].sum()
    recs = g[g["ref_tokens"] > 0].groupby(keys, observed=True)["recording"].nunique().rename("recordings")
    parts = []
    for e in [*ENGINES, "4 engines"]:
        if e == "4 engines":
            err = sum(a[f"err_{x}"] for x in ENGINES)
            n = sum(a[f"n_{x}"] for x in ENGINES)
        else:
            err, n = a[f"err_{e}"], a[f"n_{e}"]
        t = pd.DataFrame({"errors": err, "ref_tokens": n}).join(recs).reset_index()
        t["engine"] = e
        parts.append(t)
    out = pd.concat(parts, ignore_index=True)
    out["recordings"] = out["recordings"].fillna(0).astype(int)
    out["wer_pct"] = (100 * out["errors"] / out["ref_tokens"].where(out["ref_tokens"] > 0)).round(2)
    return out


def matched(s: pd.DataFrame) -> pd.DataFrame:
    rows = []
    subsets = {"all seconds": s, "single speaker, no change": s[s["single"]]}
    for sub, g in subsets.items():
        for m in [*BANDS, "narrowband"]:
            t = rates(g, ["corpus", m]).rename(columns={m: "band"})
            t.insert(0, "measure", m)
            t.insert(0, "subset", sub)
            rows.append(t)
    for sub, g in {"all seconds": s, "single speaker, no change": s[s["single"]], "clean": s[s["clean"]],
                   "good by every measure": s[s["good"]]}.items():
        t = rates(g, ["corpus"])
        t["band"] = "all"
        t.insert(0, "measure", "whole subset")
        t.insert(0, "subset", sub)
        rows.append(t)
    out = pd.concat(rows, ignore_index=True)
    base = out[out["corpus"] == "scotus"][["subset", "measure", "band", "engine", "wer_pct", "ref_tokens"]]
    base = base.rename(columns={"wer_pct": "scotus_wer_pct", "ref_tokens": "scotus_ref_tokens"})
    out = out.merge(base, on=["subset", "measure", "band", "engine"], how="left")
    out["ratio_to_scotus"] = (out["wer_pct"] / out["scotus_wer_pct"]).round(2)
    thin = (out["ref_tokens"] < 5000) | (out["scotus_ref_tokens"].fillna(0) < 5000) | (out["recordings"] < 5)
    out["thin"] = np.where(thin, "yes", "")  # under 5,000 tokens on either side, or under 5 recordings
    out[["errors", "ref_tokens"]] = out[["errors", "ref_tokens"]].astype("int64")
    return out


# ---------------------------------------------------------------- 2b. re-weighted to the Supreme Court's mix

def standardised(s: pd.DataFrame, reps: int, rng: np.random.Generator) -> pd.DataFrame:
    """Direct standardisation. Strata = the joint bands. For each other data set, keep the strata
    where it and the Supreme Court both have MIN_STRATUM reference tokens; weight its stratum error
    rates by the Supreme Court's tokens there; compare with the Supreme Court on the same strata."""
    schemes = {
        "SNR": ["snr"],
        "SNR x STOI x SI-SDR": ["snr", "stoi", "sisdr"],
        "all quality measures": QUALITY,
        "all quality measures x turn-taking": [*QUALITY, "turns"],
    }
    rows = []
    for scheme, keys in schemes.items():
        s["_st"] = s[keys].astype(str).agg("|".join, axis=1) if len(keys) > 1 else s[keys[0]].astype(str)
        cols = [f"{k}_{e}" for e in ENGINES for k in ("err", "n")]
        a = s.groupby(["corpus", "recording", "_st"], observed=True)[cols].sum().reset_index()
        a["err_4 engines"] = a[[f"err_{e}" for e in ENGINES]].sum(axis=1)
        a["n_4 engines"] = a[[f"n_{e}" for e in ENGINES]].sum(axis=1)
        for engine in ["4 engines", *ENGINES]:
            ec, nc = f"err_{engine}", f"n_{engine}"
            div = 4 if engine == "4 engines" else 1
            tot = a.groupby(["corpus", "_st"])[[ec, nc]].sum().unstack("corpus").fillna(0)
            sc = a[a["corpus"] == "scotus"]
            for corpus in CORPORA[1:]:
                common = tot.index[(tot[(nc, "scotus")] >= MIN_STRATUM * div) & (tot[(nc, corpus)] >= MIN_STRATUM * div)]
                idx = {k: i for i, k in enumerate(common)}

                def mats(d: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
                    d = d[d["_st"].isin(idx)]
                    recs = {r: i for i, r in enumerate(sorted(d["recording"].unique()))}
                    E = np.zeros((len(recs), len(idx)))
                    N = np.zeros_like(E)
                    ri = d["recording"].map(recs).to_numpy()
                    si = d["_st"].map(idx).to_numpy()
                    np.add.at(E, (ri, si), d[ec].to_numpy())
                    np.add.at(N, (ri, si), d[nc].to_numpy())
                    return E, N

                Es, Ns = mats(sc)
                Eo, No = mats(a[a["corpus"] == corpus])

                def stat(Es, Ns, Eo, No) -> tuple[float, float, float]:
                    w = Ns.sum(0)
                    no = No.sum(0)
                    ok = (w > 0) & (no > 0)
                    w = w[ok] / w[ok].sum()
                    ro = (Eo.sum(0)[ok] / no[ok] * w).sum()
                    rs = (Es.sum(0)[ok] / Ns.sum(0)[ok] * w).sum()
                    return 100 * ro, 100 * rs, ro / rs

                ro, rs, ratio = stat(Es, Ns, Eo, No)
                boots = []
                for _ in range(reps if engine == "4 engines" else 0):
                    i = rng.integers(0, len(Es), len(Es))
                    j = rng.integers(0, len(Eo), len(Eo))
                    boots.append(stat(Es[i], Ns[i], Eo[j], No[j]))
                row = {"strata": scheme, "engine": engine, "corpus": corpus,
                       "common_strata": len(common), "strata_scotus_has": int((tot[(nc, "scotus")] > 0).sum()),
                       "strata_other_has": int((tot[(nc, corpus)] > 0).sum()),
                       "scotus_tokens_covered_pct": round(100 * Ns.sum() / tot[(nc, "scotus")].sum(), 1),
                       "other_tokens_covered_pct": round(100 * No.sum() / tot[(nc, corpus)].sum(), 1),
                       "raw_wer_pct": round(100 * tot[(ec, corpus)].sum() / tot[(nc, corpus)].sum(), 2),
                       "raw_scotus_wer_pct": round(100 * tot[(ec, "scotus")].sum() / tot[(nc, "scotus")].sum(), 2),
                       "wer_at_scotus_mix_pct": round(ro, 2), "scotus_wer_same_strata_pct": round(rs, 2),
                       "ratio": round(ratio, 2)}
                row["raw_ratio"] = round(row["raw_wer_pct"] / row["raw_scotus_wer_pct"], 2)
                if boots:
                    b = np.array(boots)
                    row["ratio_lo"], row["ratio_hi"] = (round(float(x), 2) for x in np.percentile(b[:, 2], [2.5, 97.5]))
                    row["boot_reps"] = len(b)
                rows.append(row)
        print(f"  re-weighted: {scheme} done")
    s.drop(columns="_st", inplace=True)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- 3. regression

def cells(g: pd.DataFrame, keys: list[str], engines: list[str]) -> pd.DataFrame:
    cols = [f"{k}_{e}" for e in engines for k in ("err", "n")]
    a = g.groupby(["corpus", "recording", *keys], observed=True)[cols].sum().reset_index()
    parts = []
    for e in engines:
        t = a[["corpus", "recording", *keys]].copy()
        t["err"], t["n"], t["engine"] = a[f"err_{e}"].to_numpy(), a[f"n_{e}"].to_numpy(), e
        parts.append(t)
    c = pd.concat(parts, ignore_index=True)
    return c[c["n"] > 0].reset_index(drop=True)


def fit_gap(g: pd.DataFrame, keys: list[str], engines: list[str], label: str, sample: str) -> list[dict]:
    """Poisson, log link, offset log(reference tokens); a term per data set (Supreme Court the
    comparison), per engine (Whisper the comparison) and per band of each key (the Supreme Court's
    commonest band the comparison); standard errors clustered by recording."""
    import statsmodels.api as sm  # noqa: PLC0415
    c = cells(g, keys, engines)
    cols = {"const": np.ones(len(c))}
    for k in CORPORA[1:]:
        cols[f"corpus={k}"] = (c["corpus"] == k).to_numpy(float)
    for e in engines:
        if e != "Whisper" and len(engines) > 1:
            cols[f"engine={e}"] = (c["engine"] == e).to_numpy(float)
    seen = set()
    for key in keys:
        sc = c[c["corpus"] == "scotus"].groupby(key)["n"].sum()
        ref = sc.idxmax()
        for level in sorted(set(c[key]) - {ref}):
            mask = (c[key] == level).to_numpy()
            if c.loc[mask, "n"].sum() < 2000 or c.loc[mask, "recording"].nunique() < 5:
                continue  # too thin for its own term: it stays with the comparison band
            mark = hash(mask.tobytes())
            if mark in seen:
                continue  # the same seconds as a term already in (the four window scores share
            seen.add(mark)  # one "window under 5 s speech" band): one term, not four
            cols[f"{key}={level}"] = mask.astype(float)
    X = pd.DataFrame(cols)
    model = sm.GLM(c["err"].to_numpy(), X.to_numpy(), family=sm.families.Poisson(), offset=np.log(c["n"].to_numpy()))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = model.fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(c["recording"])[0]}, maxiter=100)
    ci = res.conf_int()
    names = list(X.columns)
    rows = []
    for k in CORPORA[1:]:
        j = names.index(f"corpus={k}")
        m = c["corpus"] == k
        rows.append({"model": label, "sample": sample, "engine": engines[0] if len(engines) == 1 else "4 engines",
                     "corpus": k, "rate_ratio_vs_scotus": round(float(np.exp(res.params[j])), 3),
                     "ratio_lo": round(float(np.exp(ci[j][0])), 3), "ratio_hi": round(float(np.exp(ci[j][1])), 3),
                     "errors": int(c.loc[m, "err"].sum()), "ref_tokens": int(c.loc[m, "n"].sum()),
                     "recordings": int(c.loc[m, "recording"].nunique()),
                     "scotus_errors": int(c.loc[c["corpus"] == "scotus", "err"].sum()),
                     "scotus_ref_tokens": int(c.loc[c["corpus"] == "scotus", "n"].sum()),
                     "scotus_recordings": int(c.loc[c["corpus"] == "scotus", "recording"].nunique()),
                     "cells": len(c), "terms": len(names), "converged": bool(res.converged)})
    print(f"  {label} / {sample} / {rows[0]['engine']}: {len(c):,} cells, {len(names)} terms; "
          + "; ".join(f"{r['corpus']} {r['rate_ratio_vs_scotus']} ({r['ratio_lo']}-{r['ratio_hi']})" for r in rows))
    return rows


MODELS = {
    "raw (data set + engine)": [],
    "SNR bands only": ["snr"],
    "quality": QUALITY,
    "turn-taking only": ["turns"],
    "quality + turn-taking": [*QUALITY, "turns"],
    "quality + turn-taking + other labels": [*QUALITY, "turns", *OTHER],
    "wider quality (+ energy above 4 kHz, speech level) + turn-taking": [*WIDER, "turns"],
}


def regression(s: pd.DataFrame, skip_speakers: bool) -> pd.DataFrame:
    rows = []
    for label, keys in MODELS.items():
        rows += fit_gap(s, keys, ENGINES, label, "all seconds")
    for label in ["raw (data set + engine)", "quality", "quality + turn-taking"]:
        for e in ENGINES:
            rows += fit_gap(s, MODELS[label], [e], label, "all seconds")
    single = s[s["single"]]
    rows += fit_gap(single, [], ENGINES, "raw (data set + engine)", "single speaker, no change")
    rows += fit_gap(single, QUALITY, ENGINES, "quality", "single speaker, no change")
    clean = s[s["clean"]]
    rows += fit_gap(clean, [], ENGINES, "raw (data set + engine)", "clean")
    rows += fit_gap(clean, QUALITY, ENGINES, "quality", "clean")
    rows += fit_gap(s[s["good"]], [], ENGINES, "raw (data set + engine)", "good by every measure")
    for e in ENGINES:
        rows += fit_gap(s[s["good"]], [], [e], "raw (data set + engine)", "good by every measure")
    if not skip_speakers:
        keep = s[~coraal_interviewers(s)]
        name = "all seconds, CORAAL interviewees only"
        rows += fit_gap(keep, [], ENGINES, "raw (data set + engine)", name)
        rows += fit_gap(keep, [*QUALITY, "turns"], ENGINES, "quality + turn-taking", name)
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--boot", type=int, default=300)
    parser.add_argument("--no-speakers", action="store_true")
    parser.add_argument("--regression-only", action="store_true", help="write only A-regression.csv")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 250, "display.max_rows", 500, "display.max_columns", 30)
    s = load()

    if args.regression_only:
        reg = regression(s, args.no_speakers)
        reg.to_csv(OUT / "A-regression.csv", index=False)
        print(f"wrote A-regression.csv ({len(reg)} rows)")
        return

    sup = support(s)
    sup.to_csv(OUT / "A-support.csv", index=False)
    print(f"wrote A-support.csv ({len(sup)} rows)")

    mat = matched(s)
    mat.to_csv(OUT / "A-matched.csv", index=False)
    print(f"wrote A-matched.csv ({len(mat)} rows)")
    print(mat[(mat["measure"] == "whole subset")].to_string(index=False))

    std = standardised(s, args.boot, np.random.default_rng(20261211))
    std.to_csv(OUT / "A-standardised.csv", index=False)
    print(std.to_string(index=False))

    reg = regression(s, args.no_speakers)
    reg.to_csv(OUT / "A-regression.csv", index=False)
    print(f"wrote A-regression.csv ({len(reg)} rows)")


if __name__ == "__main__":
    main()
