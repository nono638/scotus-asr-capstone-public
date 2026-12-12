"""Audio conditions and errors, all conditions together: "controlling for everything else,
overlap gives an error rate of ...".

Noah, 10 Dec 2026: "Do a clustered test of all the conditions together ... I also want to make
an analysis where we can say things like 'controlling for everything else, overlap gives an
error rate of ...' ... accented speech, controlling for other variables, yields this type of
WER."

The first look (master_tables.py --first-look) compared seconds with and without one condition
at a time. Conditions come together (overlap, speaker changes and laughter share moments), and
seconds of one recording are not independent. This script answers both.

Run it in the tables environment (pandas, pyarrow, statsmodels; never the project .venv):
    D:\\audio-labels-env\\venvs\\tables\\Scripts\\python.exe tools/audio_conditions/condition_model.py
    ... --boot 300     recordings resampled this many times for the intervals (default 300)
Reads MASTER/seconds.parquet and MASTER/words.parquet (D:, see master_tables.py) and EdAcc's
linguistic_background.csv. Writes findings/audio-conditions/adjusted.csv and prints it.

THE MODEL
  Unit: within one recording and one engine, all seconds that share the same set of conditions
  and the same kind of speaker are added up into one cell: errors (substituted + deleted +
  inserted tokens) and reference tokens (correct + substituted + deleted). Adding up loses
  nothing: a Poisson model of counts gives the same answer on the cells as on the seconds, and
  it keeps insertions that fall in a second with no reference token.
  Model: Poisson regression with a log link, errors as the outcome, log(reference tokens) as
  the offset, so what is modelled is errors per reference token (the word error rate). Every
  condition is in the model at once, with the engine and the speaker's group, so each
  condition's coefficient is its effect with the others held fixed. exp(coefficient) is a rate
  ratio: 2.0 means twice the error rate.
  Clustering: standard errors are cluster-robust by recording (errors in one recording go up
  and down together; counting every second as independent would make every p-value tiny).
  These standard errors also cover counts more spread out than a Poisson's.
  Adjusted error rates: the fitted model predicts the errors of every cell twice, once with the
  condition switched on everywhere and once switched off, everything else left as it was. The
  two totals over the reference tokens are the adjusted rates "with" and "without". Their
  intervals come from resampling whole recordings (a cluster bootstrap), refitting each time.

  Terms:
    turn-taking, one four-way term: one speaker and no change (the comparison) / speaker change
    only / overlap only / overlap and speaker change. Two separate yes/no terms would assume
    the two multiply; they do not (Supreme Court: 39% errors in overlap alone, 38% in overlap
    with a change), and that model understated overlap;
    the other conditions of the first look, a second having one when its label covers half of it;
    a condition is left out of a data set's model when fewer than MIN_TOKENS reference tokens
    or MIN_RECORDINGS recordings have it (it stays in the "without" group);
    engine (Whisper is the comparison);
    the speaker who has most of the second's reference tokens (a second with none takes the
    last speaker's), as a group:
      Supreme Court  justice / advocate
      CORAAL         interviewee woman / interviewee man / interviewer / other; all interviewees
                     speak African American English, so CORAAL has no accent comparison inside it
      EdAcc          first language(s) from the speaker's own survey answer: English only /
                     English and another / another language; and gender
      Earnings-22    the call's language region (the data set's own grouping), per recording
  Four kinds of model, the `model` column:
    "data set"          one model per data set, the four engines every data set has
    "within recording"  the same plus one term per recording, so conditions are compared only
                        with other seconds of the same recording (nothing fixed about a
                        recording, its speakers or its microphone can explain the result);
                        terms that never vary inside a recording drop out
    "engine"            one model per data set and engine (EdAcc's six)
    "all data sets"     the four data sets together with a term per data set, conditions only

WHAT IT CANNOT SAY
  It is observational. A rate ratio says errors are more frequent under the condition, other
  measured things equal; an unmeasured cause that travels with the condition is still in it.
  An "error" is a difference from the reference: in overlap some are the reference's
  (overlap_listening.py). The labels are thresholds on tool scores, not ground truth, so
  mislabelled seconds pull every ratio towards 1.
"""
from __future__ import annotations

import argparse
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from master_tables import CONDITIONS, MASTER  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "findings" / "audio-conditions" / "adjusted.csv"
EDACC_BACKGROUND = Path("D:/asr-corpora/edacc/unpacked/edacc_v1.0/linguistic_background.csv")
COMMON = ["Whisper", "Qwen3", "Parakeet", "Nemotron"]
ALL_ENGINES = [*COMMON, "Canary", "Granite"]
CORPORA = ["scotus", "coraal", "earnings22", "edacc"]
MIN_TOKENS = 5000      # reference tokens (over the engines in the model) a term needs
MIN_RECORDINGS = 5     # recordings a term needs
#: the comparison (left-out) level of each speaker grouping
TURNS_REF = "one speaker, no change"
#: overlap and speaker change go in as one four-way term, not two yes/no terms: they do not
#: multiply (Supreme Court: overlap alone 39% errors, overlap with a change 38%), so two
#: separate terms fitted badly and understated overlap.
MODEL_CONDITIONS = [k for k in CONDITIONS if k not in ("overlap", "speaker change")]
REFERENCE = {"turns": {k: TURNS_REF for k in ("scotus", "coraal", "earnings22", "edacc", "all")},
             "who": {"scotus": "advocate", "coraal": "interviewee woman"},
             "first_language": {"edacc": "English only"},
             "gender": {"edacc": "woman"},
             "region": {"earnings22": "English"}}


# ---------------------------------------------------------------- the analysis frame

def main_speakers() -> pd.DataFrame:
    """The speaker with the most reference tokens in each second (ties: first by name)."""
    import pyarrow.compute as pc  # noqa: PLC0415
    import pyarrow.dataset as ds  # noqa: PLC0415
    w = ds.dataset(MASTER / "words.parquet").to_table(
        columns=["recording", "start", "speaker"],
        filter=(pc.field("op") != "I") & pc.field("engine").isin(COMMON)).to_pandas()
    w = w.dropna(subset=["start"])
    w["second"] = np.floor(w["start"]).astype("int64")
    n = w.groupby(["recording", "second", "speaker"], observed=True).size().rename("n").reset_index()
    n = n.sort_values(["recording", "second", "n", "speaker"], ascending=[True, True, False, True])
    return n.drop_duplicates(["recording", "second"])[["recording", "second", "speaker"]]


def edacc_groups() -> pd.DataFrame:
    b = pd.read_csv(EDACC_BACKGROUND, encoding="latin-1")
    first = next(c for c in b.columns if "first language" in c)
    gender = next(c for c in b.columns if "gender" in c)
    lang = b[first].fillna("").str.lower()
    english = lang.str.contains("english")
    only = lang.str.strip().isin(["english"])
    return pd.DataFrame({
        "speaker": b["PARTICIPANT_ID"],
        "first_language": np.where(only, "English only",
                                   np.where(english, "English and another", "another language")),
        "gender": b[gender].map({"Female": "woman", "Male": "man"}).fillna("other"),
    })


def frame() -> pd.DataFrame:
    """One row per second: the conditions as 0/1, the speaker's group, each engine's counts."""
    counts = [f"{e}_{k}" for e in ALL_ENGINES for k in "CSDI"]
    needed = ["recording", "corpus", "part", "second", "n_speaker_changes", *counts,
              *[c for c in _label_columns()]]
    s = pd.read_parquet(MASTER / "seconds.parquet", columns=needed)
    for name, rule in CONDITIONS.items():
        s[name] = rule(s).astype("int8")
    s["turns"] = np.select(
        [(s["overlap"] == 1) & (s["speaker change"] == 1), s["overlap"] == 1, s["speaker change"] == 1],
        ["overlap and speaker change", "overlap only", "speaker change only"], TURNS_REF)
    s = s.drop(columns=[c for c in s.columns if c.startswith("lab_")] + ["n_speaker_changes"])
    s["second"] = s["second"].astype("int64")
    s = s.merge(main_speakers(), on=["recording", "second"], how="left")
    s = s.sort_values(["recording", "second"], kind="stable").reset_index(drop=True)
    s["speaker"] = s.groupby("recording", observed=True)["speaker"].transform(lambda x: x.ffill().bfill())
    s["speaker"] = s["speaker"].fillna("").astype(str)

    sp, corpus = s["speaker"], s["corpus"].astype(str)
    who = pd.Series("", index=s.index)
    who[corpus == "scotus"] = np.where(sp[corpus == "scotus"].str.contains("JUSTICE"), "justice", "advocate")
    c = corpus == "coraal"
    low = sp[c].str.lower()
    who[c] = np.where(low.str.contains("_int_"), "interviewer",
                      np.where(low.str.contains("_f_"), "interviewee woman",
                               np.where(low.str.contains("_m_"), "interviewee man", "other")))
    s["who"] = who
    s = s.merge(edacc_groups(), on="speaker", how="left")
    e = corpus == "edacc"
    s.loc[e, "first_language"] = s.loc[e, "first_language"].fillna("another language")  # checked below
    s.loc[e, "gender"] = s.loc[e, "gender"].fillna("other")
    s["region"] = np.where(corpus == "earnings22", s["part"].astype(str), None)
    unknown = int((e & ~s["speaker"].isin(edacc_groups()["speaker"])).sum())
    print(f"frame: {len(s):,} seconds; EdAcc seconds whose speaker is not in the survey: {unknown:,}")
    return s


def _label_columns() -> list[str]:
    import pyarrow.parquet as pq  # noqa: PLC0415
    names = pq.ParquetFile(MASTER / "seconds.parquet").schema.names
    return [n for n in names if n.startswith("lab_") and not n.endswith("_sure")]


GROUPS = {"scotus": ["turns", "who"], "coraal": ["turns", "who"],
          "edacc": ["turns", "first_language", "gender"], "earnings22": ["turns", "region"]}


def cells(s: pd.DataFrame, engines: list[str], groups: list[str]) -> pd.DataFrame:
    """Add seconds up into cells: recording x engine x conditions x speaker group."""
    keys = ["corpus", "recording", *MODEL_CONDITIONS, *groups]
    parts = []
    for engine in engines:
        if s[f"{engine}_C"].isna().all():
            continue
        t = s[keys].copy()
        t["err"] = (s[f"{engine}_S"] + s[f"{engine}_D"] + s[f"{engine}_I"]).fillna(0).to_numpy()
        t["n"] = (s[f"{engine}_C"] + s[f"{engine}_S"] + s[f"{engine}_D"]).fillna(0).to_numpy()
        t["engine"] = engine
        parts.append(t.groupby([*keys, "engine"], observed=True, dropna=False)[["err", "n"]].sum().reset_index())
    out = pd.concat(parts, ignore_index=True)
    lost = out.loc[out["n"] == 0, "err"].sum()
    if lost:
        print(f"  {int(lost)} errors sit in cells with no reference token and are left out "
              f"({100 * lost / out['err'].sum():.3f}% of errors)")
    return out[out["n"] > 0].reset_index(drop=True)


# ---------------------------------------------------------------- the model

def design(c: pd.DataFrame, groups: list[str], corpus: str, *, fixed: str | None = None,
           by_corpus: bool = False) -> tuple[pd.DataFrame, dict[str, tuple[str, str]], list[str]]:
    """The model's columns. Returns them, {column: (term, level)}, and what was left out."""
    cols, meaning, dropped = {"const": np.ones(len(c))}, {}, []

    def enough(mask) -> bool:
        return c.loc[mask, "n"].sum() >= MIN_TOKENS and c.loc[mask, "recording"].nunique() >= MIN_RECORDINGS

    def varies_within(mask) -> bool:
        share = pd.DataFrame({"r": c["recording"], "x": mask.astype(float), "n": c["n"]})
        g = share.groupby("r", observed=True)
        return bool(((g["x"].min() == 0) & (g["x"].max() == 1)).sum() >= MIN_RECORDINGS)

    for name in MODEL_CONDITIONS:
        mask = c[name] == 1
        if not enough(mask) or not enough(~mask) or (fixed and not varies_within(mask)):
            dropped.append(name)
            continue
        cols[name] = mask.astype(float).to_numpy()
        meaning[name] = (name, "yes")
    for g in groups:
        ref = REFERENCE[g][corpus]
        for level in sorted(set(c[g].dropna()) - {ref}):
            mask = c[g] == level
            if not enough(mask) or (fixed and not varies_within(mask)):
                dropped.append(f"{g}={level}")
                continue
            cols[f"{g}={level}"] = mask.astype(float).to_numpy()
            meaning[f"{g}={level}"] = (g, level)
    for engine in sorted(set(c["engine"]) - {"Whisper"}):
        if c["engine"].nunique() > 1:
            cols[f"engine={engine}"] = (c["engine"] == engine).astype(float).to_numpy()
            meaning[f"engine={engine}"] = ("engine", engine)
    if by_corpus:
        for k in CORPORA[1:]:
            cols[f"corpus={k}"] = (c["corpus"] == k).astype(float).to_numpy()
    X = pd.DataFrame(cols, index=c.index)
    if fixed:
        d = pd.get_dummies(c[fixed].astype(str), prefix="rec", drop_first=True, dtype=float)
        X = pd.concat([X, d], axis=1)
    return X, meaning, dropped


def fit(X: pd.DataFrame, c: pd.DataFrame, *, cluster: bool = True, start=None):
    import statsmodels.api as sm  # noqa: PLC0415
    model = sm.GLM(c["err"].to_numpy(), X.to_numpy(), family=sm.families.Poisson(),
                   offset=np.log(c["n"].to_numpy()))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if cluster:
            groups = pd.factorize(c["recording"])[0]
            return model.fit(cov_type="cluster", cov_kwds={"groups": groups}, start_params=start, maxiter=100)
        return model.fit(start_params=start, maxiter=100)


def adjusted(params: np.ndarray, X: pd.DataFrame, n: np.ndarray, meaning: dict) -> dict[str, tuple[float, float]]:
    """For each column: the error rate predicted with it on everywhere and off everywhere.
    For a speaker group, "off" is the comparison level (all of the group's columns off)."""
    names = list(X.columns)
    A = X.to_numpy()
    base = A @ params
    out = {}
    for col, (term, _level) in meaning.items():
        j = names.index(col)
        siblings = [names.index(k) for k, (t, _) in meaning.items() if t == term]
        off = base - A[:, siblings] @ params[siblings]
        out[col] = (float((n * np.exp(off + params[j])).sum() / n.sum()),
                    float((n * np.exp(off)).sum() / n.sum()))
    return out


def bootstrap(c: pd.DataFrame, X: pd.DataFrame, meaning: dict, start: np.ndarray, reps: int,
              rng: np.random.Generator) -> dict[str, np.ndarray]:
    """Resample whole recordings; refit; return each column's adjusted rates (reps x 2)."""
    rows = {r: g.to_numpy() for r, g in pd.Series(np.arange(len(c))).groupby(c["recording"].to_numpy())}
    recordings = list(rows)
    A, err, n = X.to_numpy(), c["err"].to_numpy(), c["n"].to_numpy()
    import statsmodels.api as sm  # noqa: PLC0415
    got = {col: [] for col in meaning}
    for _ in range(reps):
        pick = np.concatenate([rows[recordings[i]] for i in rng.integers(0, len(recordings), len(recordings))])
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                p = sm.GLM(err[pick], A[pick], family=sm.families.Poisson(),
                           offset=np.log(n[pick])).fit(start_params=start, maxiter=50).params
        except Exception:  # noqa: BLE001  a resample with an empty column
            continue
        if not np.all(np.isfinite(p)):
            continue
        a = adjusted(p, X.iloc[pick], n[pick], meaning)
        for col, pair in a.items():
            got[col].append(pair)
    return {col: np.array(v) for col, v in got.items()}


def run_model(c: pd.DataFrame, groups: list[str], corpus: str, label: str, engine: str, *,
              reps: int, rng, fixed: str | None = None, by_corpus: bool = False) -> list[dict]:
    X, meaning, dropped = design(c, groups, corpus, fixed=fixed, by_corpus=by_corpus)
    res = fit(X, c)
    names = list(X.columns)
    ci = res.conf_int()
    adj = adjusted(res.params, X, c["n"].to_numpy(), meaning)
    boot = bootstrap(c, X, meaning, res.params, reps, rng) if reps else {}
    rows = []
    for col, (term, level) in meaning.items():
        if term == "engine" and label != "data set":
            continue
        j = names.index(col)
        mask = X[col] == 1
        if term in MODEL_CONDITIONS:
            other = ~mask
        elif term == "engine":
            other = c["engine"] == "Whisper"
        else:
            other = c[term] == REFERENCE[term][corpus]
        row = {"model": label, "corpus": corpus, "engine": engine, "term": term, "level": level,
               "recordings_with": int(c.loc[mask, "recording"].nunique()),
               "ref_tokens_with": int(c.loc[mask, "n"].sum()),
               "raw_wer_with": round(100 * c.loc[mask, "err"].sum() / c.loc[mask, "n"].sum(), 2),
               "raw_wer_without": round(100 * c.loc[other, "err"].sum() / c.loc[other, "n"].sum(), 2),
               "adj_wer_with": round(100 * adj[col][0], 2), "adj_wer_without": round(100 * adj[col][1], 2),
               "rate_ratio": round(float(np.exp(res.params[j])), 3),
               "ratio_lo": round(float(np.exp(ci[j][0])), 3), "ratio_hi": round(float(np.exp(ci[j][1])), 3),
               "p": float(f"{res.pvalues[j]:.3g}")}
        row["raw_ratio"] = round(row["raw_wer_with"] / row["raw_wer_without"], 3) if row["raw_wer_without"] else None
        b = boot.get(col)
        if b is not None and len(b) >= 50:
            lo, hi = np.percentile(100 * b, [2.5, 97.5], axis=0)
            row.update(adj_with_lo=round(lo[0], 2), adj_with_hi=round(hi[0], 2),
                       adj_without_lo=round(lo[1], 2), adj_without_hi=round(hi[1], 2), boot_reps=len(b))
        rows.append(row)
    print(f"  {label} / {corpus} / {engine}: {len(c):,} cells, {c['recording'].nunique()} recordings, "
          f"{int(c['n'].sum()):,} reference tokens; left out: {', '.join(dropped) or 'nothing'}")
    return rows


def save_cells() -> None:
    """The model's input, small enough for git: findings/audio-conditions/model-cells.csv.gz.
    One row per recording x engine (the four common ones) x set of conditions x speaker group,
    with its errors and reference tokens. notebooks/audio-conditions.ipynb refits the model from
    this file alone, so the claims can be checked without the big tables on D:."""
    import condition_followups as cf  # noqa: PLC0415
    s = frame()
    b = pd.read_csv(EDACC_BACKGROUND, encoding="latin-1")
    first = next(c for c in b.columns if "first language" in c)
    b["l1_group"] = b[first].fillna("").map(cf.l1_group)
    s = s.merge(b[["PARTICIPANT_ID", "l1_group"]], left_on="speaker", right_on="PARTICIPANT_ID", how="left")
    s.loc[(s["corpus"] == "edacc") & s["l1_group"].isna(), "l1_group"] = "other"
    groups = ["who", "first_language", "gender", "region", "l1_group"]
    for g in groups:
        s[g] = s[g].fillna("").replace("", "-")
    c = cells(s, COMMON, ["turns", *groups])
    c[["err", "n"]] = c[["err", "n"]].astype(int)
    out = OUT.with_name("model-cells.csv.gz")
    c.to_csv(out, index=False, compression="gzip")
    print(f"wrote {out}: {len(c):,} cells, {int(c['n'].sum()):,} reference tokens, {out.stat().st_size / 1e6:.2f} MB")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--boot", type=int, default=300, help="bootstrap resamples of recordings")
    parser.add_argument("--save-cells", action="store_true",
                        help="only write the model's input table for the notebook")
    args = parser.parse_args()
    if args.save_cells:
        return save_cells()
    rng = np.random.default_rng(20261210)
    s = frame()
    rows = []
    for corpus in CORPORA:
        g = s[s["corpus"] == corpus]
        print(corpus)
        c = cells(g, COMMON, GROUPS[corpus])
        rows += run_model(c, GROUPS[corpus], corpus, "data set", "4 engines", reps=args.boot, rng=rng)
        rows += run_model(c, GROUPS[corpus], corpus, "within recording", "4 engines", reps=0, rng=rng,
                          fixed="recording")
        for engine in ALL_ENGINES:
            if g[f"{engine}_C"].isna().all():
                continue
            ce = cells(g, [engine], GROUPS[corpus])
            rows += run_model(ce, GROUPS[corpus], corpus, "engine", engine, reps=0, rng=rng)
    print("all data sets")
    c = cells(s, COMMON, ["turns"])
    rows += run_model(c, ["turns"], "all", "all data sets", "4 engines", reps=args.boot, rng=rng, by_corpus=True)
    out = pd.DataFrame(rows)
    first = ["model", "corpus", "engine", "term", "level", "recordings_with", "ref_tokens_with",
             "raw_wer_with", "raw_wer_without", "raw_ratio", "adj_wer_with", "adj_with_lo", "adj_with_hi",
             "adj_wer_without", "adj_without_lo", "adj_without_hi", "rate_ratio", "ratio_lo", "ratio_hi", "p",
             "boot_reps"]
    out = out[[k for k in first if k in out.columns]]
    out.to_csv(OUT, index=False)
    pd.set_option("display.width", 250)
    show = out[out["model"].isin(["data set", "all data sets"])].drop(columns=["model", "engine", "boot_reps"])
    print(show.to_string(index=False))
    print(f"wrote {OUT} ({len(out)} rows)")


if __name__ == "__main__":
    main()
