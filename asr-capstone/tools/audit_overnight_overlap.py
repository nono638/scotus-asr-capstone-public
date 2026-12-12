"""Overnight audit, item 1 (10-11 Dec 2026): how much of "errors are about 8 times as frequent
in overlapping speech" could come from the line-up or from where a word was put in time?

The question. The audio-condition figures (findings/audio-conditions/) put every engine token in a
second and call the second "overlap" when pyannote's overlap label covers half of it. A deleted
word has no engine time: 60% are spread evenly over the engine's gap. This script recomputes the
headline figures and then asks what is left of them under checks that do not lean on those
estimated times.

How to run (tables environment; it reads, and writes only under findings/overnight-audit/):
    D:\\audio-labels-env\\venvs\\tables\\Scripts\\python.exe tools/audit_overnight_overlap.py refit
    D:\\audio-labels-env\\venvs\\tables\\Scripts\\python.exe tools/audit_overnight_overlap.py timing
    ... audit_overnight_overlap.py interaction   (model-cells.csv.gz only: is low SNR's effect the same
                                                  with one speaker as in overlap? -> 01-overlap-snr-interaction.csv)
    ... audit_overnight_overlap.py heldout       (both second tables on D:: raw overlap rates per engine,
                                                  original and held-out terms -> 01-overlap-heldout-by-engine.csv)

  refit    needs only findings/audio-conditions/model-cells.csv.gz. Refits the Poisson model per data
           set (four engines pooled, then each engine alone, then with no other condition in it) and
           the raw rates. Writes findings/overnight-audit/01-overlap-refit.csv.
  timing   needs D:/scotus-corpus/experiments/audio-conditions/full/master/{words,seconds}.parquet.
           Writes findings/overnight-audit/01-overlap-timing-checks.csv, one row per number:
             types        errors per 100 reference tokens by kind of second, deletions split by how
                          their time was found ("other engine" = a real word time; "neighbours" = spread)
             anchored     only reference words at least one of the four engines got right, each put
                          in the second where that engine heard it: the share the other engines missed
             corroborated of an engine's missed or changed reference words, the share another engine
                          wrote as the reference has it (so the word was very probably said)
             reordered    of deleted words (4+ letters), the share the same engine wrote as an inserted
                          word within 5 s (the engine heard it, the line-up put it elsewhere)
             distance     error rate by distance in seconds from the nearest overlap second (errors
                          misplaced by a second or two would show up next door)
             runs         how long the runs of deleted words are that reach into overlap seconds
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
FIND = HERE.parent / "findings" / "audio-conditions"
OUT = HERE.parent / "findings" / "overnight-audit"
MASTER = Path("D:/scotus-corpus/experiments/audio-conditions/full/master")
COMMON = ["Whisper", "Qwen3", "Parakeet", "Nemotron"]
CORPORA = ["scotus", "coraal", "edacc", "earnings22"]
TURNS = ["speaker change only", "overlap only", "overlap and speaker change"]
REF_TURN = "one speaker, no change"
CONDS = ["low or very low SNR", "reverberant speaker", "music", "laughter", "not English", "fast speech",
         "slow speech", "narrowband", "poor quality"]
GROUPS = {"scotus": {"who": "advocate"}, "coraal": {"who": "interviewee woman"},
          "edacc": {"first_language": "English only", "gender": "woman"}, "earnings22": {"region": "English"}}


# ------------------------------------------------------------------ refit
def collapse(c: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    return c.groupby(keys, observed=True, dropna=False)[["err", "n"]].sum().reset_index()


def fit_turns(c: pd.DataFrame, corpus: str, *, conditions: bool, groups: bool) -> dict:
    """Poisson, log link, offset log(n), cluster-robust by recording; returns the turns ratios."""
    import statsmodels.api as sm
    cols = {"const": np.ones(len(c))}

    def enough(m) -> bool:
        return c.loc[m, "n"].sum() >= 5000 and c.loc[m, "recording"].nunique() >= 5

    for t in TURNS:
        m = c["turns"] == t
        if enough(m):
            cols[t] = m.astype(float).to_numpy()
    if conditions:
        for k in CONDS:
            m = c[k] == 1
            if enough(m) and enough(~m):
                cols[k] = m.astype(float).to_numpy()
    if groups:
        for g, ref in GROUPS[corpus].items():
            for level in sorted(set(c[g].dropna()) - {ref}):
                m = c[g] == level
                if enough(m):
                    cols[f"{g}={level}"] = m.astype(float).to_numpy()
    for e in sorted(set(c["engine"]) - {"Whisper"}):
        if c["engine"].nunique() > 1:
            cols[f"engine={e}"] = (c["engine"] == e).astype(float).to_numpy()
    X = pd.DataFrame(cols)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = sm.GLM(c["err"].to_numpy(), X.to_numpy(), family=sm.families.Poisson(),
                     offset=np.log(c["n"].to_numpy())).fit(
            cov_type="cluster", cov_kwds={"groups": pd.factorize(c["recording"])[0]}, maxiter=100)
    ci = res.conf_int()
    out = {}
    for name in [*TURNS, "low or very low SNR"]:
        if name in cols:
            j = list(cols).index(name)
            out[name] = (float(np.exp(res.params[j])), float(np.exp(ci[j][0])), float(np.exp(ci[j][1])))
    return out


def refit() -> None:
    cells = pd.read_csv(FIND / "model-cells.csv.gz")
    cells = cells[cells["n"] > 0]
    rows = []
    for corpus in CORPORA:
        g = cells[cells["corpus"] == corpus]
        keys = ["recording", "engine", "turns", *CONDS, *GROUPS[corpus]]
        c4 = collapse(g, keys)
        variants = [("4 engines", c4, "all conditions and speaker group (the paper's model)", True, True),
                    ("4 engines", c4, "turn-taking and engine only", False, False)]
        for e in COMMON:
            variants.append((e, c4[c4["engine"] == e].reset_index(drop=True),
                             "all conditions and speaker group (the paper's model)", True, True))
        for engine, c, what, conditions, groups in variants:
            got = fit_turns(c.reset_index(drop=True), corpus, conditions=conditions, groups=groups)
            base = c[c["turns"] == REF_TURN]
            rest = c[c["turns"] != "overlap only"]
            for term, (r, lo, hi) in got.items():
                if term in TURNS:
                    m = c["turns"] == term
                    raw_with = 100 * c.loc[m, "err"].sum() / c.loc[m, "n"].sum()
                    raw_base = 100 * base["err"].sum() / base["n"].sum()
                else:
                    m = c[term] == 1
                    raw_with = 100 * c.loc[m, "err"].sum() / c.loc[m, "n"].sum()
                    raw_base = 100 * c.loc[~m, "err"].sum() / c.loc[~m, "n"].sum()
                rows.append({"corpus": corpus, "engine": engine, "model": what, "term": term,
                             "ref_tokens_with": int(c.loc[m, "n"].sum()),
                             "raw_wer_with": round(raw_with, 2), "raw_wer_comparison": round(raw_base, 2),
                             "raw_ratio": round(raw_with / raw_base, 2),
                             "rate_ratio": round(r, 3), "lo": round(lo, 3), "hi": round(hi, 3)})
            # all overlap (with or without a change) against ALL other audio, raw
            ov = c["turns"].str.startswith("overlap")
            a = 100 * c.loc[ov, "err"].sum() / c.loc[ov, "n"].sum()
            b = 100 * c.loc[~ov, "err"].sum() / c.loc[~ov, "n"].sum()
            if what.startswith("all"):
                rows.append({"corpus": corpus, "engine": engine, "model": "raw, no model",
                             "term": "any overlap against all other audio",
                             "ref_tokens_with": int(c.loc[ov, "n"].sum()), "raw_wer_with": round(a, 2),
                             "raw_wer_comparison": round(b, 2), "raw_ratio": round(a / b, 2)})
            del rest
        # the median recording's own raw ratio (pooled against per-recording)
        r = collapse(g, ["recording", "turns"]).pivot(index="recording", columns="turns", values=["err", "n"])
        ov_e = r["err"][["overlap only", "overlap and speaker change"]].sum(axis=1)
        ov_n = r["n"][["overlap only", "overlap and speaker change"]].sum(axis=1)
        ok = ov_n >= 200
        ratio = (ov_e / ov_n)[ok] / (r["err"][REF_TURN] / r["n"][REF_TURN])[ok]
        rows.append({"corpus": corpus, "engine": "4 engines", "model": "raw, per recording (200+ overlap tokens)",
                     "term": f"any overlap against one speaker: median of {int(ok.sum())} recordings",
                     "raw_ratio": round(float(ratio.median()), 2), "lo": round(float(ratio.quantile(0.1)), 2),
                     "hi": round(float(ratio.quantile(0.9)), 2)})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "01-overlap-refit.csv", index=False)
    pd.set_option("display.width", 250, "display.max_rows", 500, "display.max_colwidth", 60)
    print(out.to_string(index=False))


# ------------------------------------------------------------------ timing
def kinds() -> pd.DataFrame:
    cols = ["corpus", "recording", "second", "lab_speakers_overlap", "n_speaker_changes",
            *[f"{e}_{k}" for e in COMMON for k in "CSDI"]]
    s = pd.read_parquet(MASTER / "seconds.parquet", columns=cols)
    s["recording"] = s["recording"].astype(str)
    s["corpus"] = s["corpus"].astype(str)
    s["second"] = s["second"].astype("int64")
    s["kind"] = np.where(s["lab_speakers_overlap"] >= 0.5, "overlap",
                         np.where(s["n_speaker_changes"] > 0, "speaker change", "one speaker"))
    return s


def timing() -> None:
    import pyarrow.compute as pc
    import pyarrow.dataset as ds
    s = kinds()
    rows = []

    def add(check, corpus, group, measure, value, n=None):
        rows.append({"check": check, "corpus": corpus, "group": group, "measure": measure,
                     "value": None if value is None else round(float(value), 3), "n": n})

    # distance from the nearest overlap second (second table only)
    s = s.sort_values(["recording", "second"], kind="stable").reset_index(drop=True)
    dist = np.full(len(s), 99, dtype=np.int64)
    for _, idx in s.groupby("recording", sort=False).indices.items():
        sec = s["second"].to_numpy()[idx]
        ov = sec[(s["kind"].to_numpy()[idx] == "overlap")]
        if len(ov):
            j = np.clip(np.searchsorted(ov, sec), 0, len(ov) - 1)
            d = np.minimum(np.abs(sec - ov[j]), np.abs(sec - ov[np.maximum(j - 1, 0)]))
            dist[idx] = d
    s["dist"] = dist
    s["err4"] = sum(s[f"{e}_{k}"].fillna(0) for e in COMMON for k in "SDI")
    s["n4"] = sum(s[f"{e}_{k}"].fillna(0) for e in COMMON for k in "CSD")
    s["band"] = pd.cut(s["dist"], [-1, 0, 1, 2, 5, 1000], labels=["0 (overlap)", "1", "2", "3 to 5", "6 or more"])
    for corpus, g in s.groupby("corpus"):
        t = g.groupby("band", observed=True)[["err4", "n4"]].sum()
        far = t.loc["6 or more", "err4"] / t.loc["6 or more", "n4"]
        for band, r in t.iterrows():
            add("distance", corpus, f"seconds from nearest overlap second: {band}", "errors per 100 reference tokens",
                100 * r["err4"] / r["n4"], int(r["n4"]))
            add("distance", corpus, f"seconds from nearest overlap second: {band}",
                "errors above the far rate, % of all the data set's errors",
                100 * (r["err4"] - far * r["n4"]) / t["err4"].sum(), int(r["err4"]))
    kind_of = s[["recording", "second", "kind"]]

    for corpus in CORPORA:
        recs = sorted(set(s.loc[s["corpus"] == corpus, "recording"]))
        w = ds.dataset(MASTER / "words.parquet").to_table(
            columns=["recording", "engine", "op", "ref_i", "ref", "hyp", "start", "time_from"],
            filter=pc.field("engine").isin(COMMON) & pc.field("recording").isin(recs)).to_pandas()
        for c in ["recording", "engine", "op", "time_from"]:
            w[c] = w[c].astype(str)
        w = w.dropna(subset=["start"]).reset_index(drop=True)
        w["second"] = np.floor(w["start"].astype("float64")).astype("int64")
        w = w.merge(kind_of, on=["recording", "second"], how="left")
        w["kind"] = w["kind"].fillna("one speaker")
        isref = w["op"].isin(["C", "S", "D"])

        # types: per 100 reference tokens, deletions split by where their time came from
        for kind, g in w.groupby("kind"):
            n = int(g["op"].isin(["C", "S", "D"]).sum())
            d = g[g["op"] == "D"]
            parts = {"substituted": (g["op"] == "S").sum(), "inserted": (g["op"] == "I").sum(),
                     "deleted, time from another engine's correct word": (d["time_from"] == "other engine").sum(),
                     "deleted, time spread over the gap": (d["time_from"] == "neighbours").sum()}
            for name, v in parts.items():
                add("types", corpus, kind, f"{name}, per 100 reference tokens", 100 * v / n, n)
            add("types", corpus, kind, "all errors, per 100 reference tokens", 100 * (g["op"] != "C").sum() / n, n)
            spread = parts["deleted, time spread over the gap"]
            add("types", corpus, kind, "errors per 100 reference tokens with the spread deletions left out of both",
                100 * ((g["op"] != "C").sum() - spread) / (n - spread), n - spread)
            add("types", corpus, kind, "substitutions and insertions only, per 100 correct-or-substituted tokens",
                100 * (parts["substituted"] + parts["inserted"]) / g["op"].isin(["C", "S"]).sum(),
                int(g["op"].isin(["C", "S"]).sum()))

        # anchored: reference words some engine got right, placed where that engine heard them
        ref = w[isref]
        right = ref[ref["op"] == "C"].groupby(["recording", "ref_i"]).agg(anchor=("start", "min"), n_right=("start", "size"))
        ref = ref.merge(right, on=["recording", "ref_i"], how="left")
        ref["n_right"] = ref["n_right"].fillna(0).astype(int)
        anch = ref[ref["n_right"] > 0].copy()
        anch["second_a"] = np.floor(anch["anchor"].astype("float64")).astype("int64")
        anch = anch.merge(kind_of.rename(columns={"second": "second_a", "kind": "kind_a"}),
                          on=["recording", "second_a"], how="left")
        anch["kind_a"] = anch["kind_a"].fillna("one speaker")
        anch["wrong"] = anch["op"] != "C"
        for kind, g in anch.groupby("kind_a"):
            add("anchored", corpus, kind, "4 engines: % of engine-tokens wrong (missed or changed), among words at least one engine got right",
                100 * g["wrong"].mean(), len(g))
            for e, ge in g.groupby("engine"):
                add("anchored", corpus, kind, f"{e}: % wrong, among words at least one engine got right", 100 * ge["wrong"].mean(), len(ge))
        tok = ref.drop_duplicates(["recording", "ref_i"])
        add("anchored", corpus, "all", "% of reference words no engine got right (no audio-anchored time)",
            100 * (tok["n_right"] == 0).mean(), len(tok))

        # corroborated: an engine's missed/changed reference word that another engine wrote as the reference has it
        bad = ref[ref["op"].isin(["S", "D"])]
        for kind, g in bad.groupby("kind"):
            add("corroborated", corpus, kind, "% of missed or changed reference words that another engine got right",
                100 * (g["n_right"] > 0).mean(), len(g))
            for op, go in g.groupby("op"):
                add("corroborated", corpus, kind, f"% of {'deleted' if op == 'D' else 'substituted'} reference words that another engine got right",
                    100 * (go["n_right"] > 0).mean(), len(go))
            for k in (0, 1, 2, 3):
                add("corroborated", corpus, kind, f"% of missed or changed reference words that {k} other engines got right",
                    100 * (g["n_right"] == k).mean(), len(g))

        # reordered: a deleted word (4+ letters) the same engine wrote as an insertion within 5 s
        ins = w[(w["op"] == "I") & (w["hyp"].str.len() >= 4)][["recording", "engine", "hyp", "start"]]
        ins = ins.rename(columns={"hyp": "ref", "start": "ins_start"})
        dele = w[(w["op"] == "D") & (w["ref"].str.len() >= 4)][["recording", "engine", "ref", "start", "kind"]].reset_index()
        m = dele.merge(ins, on=["recording", "engine", "ref"], how="inner")
        near = set(m.loc[(m["ins_start"] - m["start"]).abs() <= 5.0, "index"])
        dele["near"] = dele["index"].isin(near)
        for kind, g in dele.groupby("kind"):
            add("reordered", corpus, kind, "% of deleted words (4+ letters) the same engine inserted within 5 s",
                100 * g["near"].mean(), len(g))

        # runs: the runs of deleted words (in line-up order) that put a token in an overlap second
        w["run"] = (w["op"] != "D").groupby([w["recording"], w["engine"]]).cumsum()
        d = w[w["op"] == "D"]
        size = d.groupby(["recording", "engine", "run"])["start"].agg(["size", "min", "max"]).reset_index()
        d = d.merge(size, on=["recording", "engine", "run"])
        for kind, g in d.groupby("kind"):
            for lo, hi, name in [(1, 1, "1"), (2, 3, "2 or 3"), (4, 10, "4 to 10"), (11, 10**9, "11 or more")]:
                add("runs", corpus, kind, f"% of deleted tokens in a run of {name} deleted words",
                    100 * g["size"].between(lo, hi).mean(), len(g))
            add("runs", corpus, kind, "% of deleted tokens whose run spans more than 2 s", 100 * ((g["max"] - g["min"]) > 2).mean(), len(g))
            add("runs", corpus, kind, "% of deleted tokens whose run spans more than 5 s", 100 * ((g["max"] - g["min"]) > 5).mean(), len(g))
        print(corpus, "done", flush=True)
        del w, ref, anch, bad, d

    out = pd.DataFrame(rows)
    out.to_csv(OUT / "01-overlap-timing-checks.csv", index=False)
    pd.set_option("display.width", 250, "display.max_rows", 2000, "display.max_colwidth", 110)
    print(out.to_string(index=False))


def interaction() -> None:
    """Does low SNR multiply the error rate by the same amount with one speaker as in overlap? The
    paper's model assumes so. This fits it with a separate low-SNR term for each turn-taking state
    (same other terms, clustered by recording) and prints the raw rates in each of the eight cells.
    Writes findings/overnight-audit/01-overlap-snr-interaction.csv."""
    import statsmodels.api as sm
    cells = pd.read_csv(FIND / "model-cells.csv.gz")
    cells = cells[cells["n"] > 0]
    rows = []
    for corpus in ["scotus", "coraal", "edacc"]:
        c = collapse(cells[cells["corpus"] == corpus], ["recording", "engine", "turns", *CONDS, *GROUPS[corpus]])
        snr = c["low or very low SNR"] == 1
        cols = {"const": np.ones(len(c))}
        for t in TURNS:
            cols[t] = (c["turns"] == t).astype(float).to_numpy()
        for t in [REF_TURN, *TURNS]:
            cols[f"low SNR within: {t}"] = ((c["turns"] == t) & snr).astype(float).to_numpy()
        for k in CONDS[1:]:
            m = c[k] == 1
            if c.loc[m, "n"].sum() >= 5000 and c.loc[m, "recording"].nunique() >= 5 and c.loc[~m, "n"].sum() >= 5000:
                cols[k] = m.astype(float).to_numpy()
        for g, ref in GROUPS[corpus].items():
            for level in sorted(set(c[g].dropna()) - {ref}):
                m = c[g] == level
                if c.loc[m, "n"].sum() >= 5000 and c.loc[m, "recording"].nunique() >= 5:
                    cols[f"{g}={level}"] = m.astype(float).to_numpy()
        for e in COMMON[1:]:
            cols[f"engine={e}"] = (c["engine"] == e).astype(float).to_numpy()
        X = pd.DataFrame(cols)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res = sm.GLM(c["err"].to_numpy(), X.to_numpy(), family=sm.families.Poisson(),
                         offset=np.log(c["n"].to_numpy())).fit(
                cov_type="cluster", cov_kwds={"groups": pd.factorize(c["recording"])[0]}, maxiter=100)
        ci = res.conf_int()
        for j, name in enumerate(cols):
            if name in TURNS or name.startswith("low SNR within"):
                rows.append({"corpus": corpus, "what": "model with a low-SNR term per turn-taking state",
                             "term": name + (" (at ordinary SNR)" if name in TURNS else ""),
                             "rate_ratio": round(float(np.exp(res.params[j])), 3),
                             "lo": round(float(np.exp(ci[j][0])), 3), "hi": round(float(np.exp(ci[j][1])), 3)})
        for t in [REF_TURN, *TURNS]:
            for flag, label in [(False, "ordinary SNR"), (True, "low or very low SNR")]:
                m = (c["turns"] == t) & (snr == flag)
                rows.append({"corpus": corpus, "what": "raw", "term": f"{t}; {label}",
                             "ref_tokens": int(c.loc[m, "n"].sum()), "recordings": int(c.loc[m, "recording"].nunique()),
                             "raw_wer": round(100 * c.loc[m, "err"].sum() / max(c.loc[m, "n"].sum(), 1), 2)})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "01-overlap-snr-interaction.csv", index=False)
    pd.set_option("display.width", 220, "display.max_rows", 500, "display.max_colwidth", 70)
    print(out.to_string(index=False))


def heldout() -> None:
    """Raw error rates by kind of second and engine on the held-out terms (October Terms 2016 and
    2018) beside the original four terms. Writes findings/overnight-audit/01-overlap-heldout-by-engine.csv."""
    rows = []
    for name, folder in [("original 258", MASTER), ("held out 135", Path(str(MASTER).replace("/full/", "/heldout/").replace("\\full\\", "\\heldout\\")))]:
        cols = ["corpus", "recording", "second", "lab_speakers_overlap", "n_speaker_changes",
                *[f"{e}_{k}" for e in COMMON for k in "CSDI"]]
        s = pd.read_parquet(folder / "seconds.parquet", columns=cols)
        s = s[s["corpus"].astype(str) == "scotus"]
        s["kind"] = np.where(s["lab_speakers_overlap"] >= 0.5, "overlap",
                             np.where(s["n_speaker_changes"] > 0, "speaker change", "one speaker"))
        for engines, label in [*[([e], e) for e in COMMON], (COMMON, "4 engines"),
                               (["Whisper", "Qwen3", "Parakeet"], "3 engines, no Nemotron")]:
            err = sum(s[f"{e}_{k}"].fillna(0) for e in engines for k in "SDI")
            n = sum(s[f"{e}_{k}"].fillna(0) for e in engines for k in "CSD")
            rate = {k: 100 * err[s["kind"] == k].sum() / n[s["kind"] == k].sum() for k in ("one speaker", "speaker change", "overlap")}
            rows.append({"terms": name, "engine": label, "wer_all": round(100 * err.sum() / n.sum(), 2),
                         "wer_one_speaker": round(rate["one speaker"], 2), "wer_speaker_change": round(rate["speaker change"], 2),
                         "wer_overlap": round(rate["overlap"], 2), "raw_overlap_ratio": round(rate["overlap"] / rate["one speaker"], 2),
                         "overlap_share_of_tokens_pct": round(100 * n[s["kind"] == "overlap"].sum() / n.sum(), 2)})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "01-overlap-heldout-by-engine.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step == "heldout":
        heldout()
    elif step == "interaction":
        interaction()
    elif step == "refit":
        refit()
    elif step == "timing":
        timing()
    else:
        sys.exit(__doc__)
