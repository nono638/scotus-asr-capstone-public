r"""Overnight audit, item 8: the scoring rule, and the accent and African American English claims.

The question. (A) How much does each engine's word error rate move between the scoring rules
(OpenAI's normaliser alone, the project's benchmark rule, lower case with fillers kept, verbatim),
and does any engine gain or lose by the choice? (B) Do the figures behind the claims about CORAAL
(by part, tape against digital, men against women, African American English grammar rewritten)
and about accents (EdAcc, Earnings-22 regions) recompute from the CSVs, and how do they change
when the interviewer, the noisy seconds or a few odd recordings are taken out?

How to run it (processor only, about two minutes; reads, never rewrites, existing results):

    ..\.venv\Scripts\python.exe tools\audit_overnight_verbatim_accents.py

It reads `findings/recordings.csv`, `findings/normalizer/counts.csv`, `findings/flip/per-argument.csv`,
`findings/failures/edits/`, `findings/audio-conditions/model-cells.csv.gz`, and, when the 5090
laptop's D: drive is there, each line-up run's stored `results/scores.csv` and `asr/*.json`.

What it writes (new files only, all under `findings/overnight-audit/`):

    08-wer-by-rule.csv        pooled error rate per data set, engine and rule
    08-restarts-cost.csv      words lost to restarts written once, as points of error rate
    08-hm-tokens.csv          how many "hm"-type words each engine wrote (the project's own filler rule)
    08-coraal-groups.csv      CORAAL by part, tape/digital and sex, with speakers and recordings
    08-coraal-contrasts.csv   CORAAL contrasts with ranges resampled by recording and by speaker
    08-coraal-clean.csv       CORAAL contrasts again: interviewee only, and interviewee in clean seconds
    08-earnings-regions.csv   Earnings-22 by region, with and without the Korean and truncated calls
    08-aae-rates.csv          African American English features kept or standardised, several cuts
"""

from __future__ import annotations

import glob
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent.parent
F = HERE / "findings"
OUT = F / "overnight-audit"
MAIN = ["Qwen3", "Nemotron", "Parakeet", "Whisper"]
ROOTS = {"scotus": Path("D:/scotus-corpus"), "coraal": Path("D:/asr-corpora/coraal"),
         "earnings22": Path("D:/asr-corpora/earnings22"), "edacc": Path("D:/asr-corpora/edacc")}
RNG = np.random.default_rng(2026)
DRAWS = 2000


def pooled(d: pd.DataFrame) -> float:
    return 100 * (d.substituted + d.dropped + d.added).sum() / d.reference_words.sum()


def boot_diff(d: pd.DataFrame, flag: pd.Series, cluster: str, ratio: bool = False):
    """Pooled rate of flag rows minus (or over) the rest, resampling whole clusters."""
    d = d.assign(err=d.substituted + d.dropped + d.added, flag=flag.values)
    g = d.groupby([cluster, "flag"]).agg(e=("err", "sum"), n=("reference_words", "sum")).reset_index()
    a = g[g.flag].set_index(cluster)
    b = g[~g.flag].set_index(cluster)
    ae, an, be, bn = a.e.values, a.n.values, b.e.values, b.n.values
    out = []
    for _ in range(DRAWS):
        i = RNG.integers(0, len(ae), len(ae))
        j = RNG.integers(0, len(be), len(be))
        x, y = 100 * ae[i].sum() / an[i].sum(), 100 * be[j].sum() / bn[j].sum()
        out.append(x / y if ratio else x - y)
    x, y = 100 * ae.sum() / an.sum(), 100 * be.sum() / bn.sum()
    lo, hi = np.percentile(out, [2.5, 97.5])
    return x, y, (x / y if ratio else x - y), lo, hi, len(ae), len(be)


def main() -> None:
    r = pd.read_csv(F / "recordings.csv", dtype={"recording": str})
    r4 = r[r.engine.isin(MAIN)]

    # ---------- A. error rate by rule ----------
    rows = []
    for (c, e), d in r.groupby(["corpus", "engine"]):
        rows.append(dict(corpus=c, engine=e, rule="benchmark (recordings.csv, today)", recordings=len(d),
                         ref_words=d.reference_words.sum(), wer_pooled=round(pooled(d), 2),
                         wer_mean_of_recordings=round(d.error_rate.mean(), 2)))
    n = pd.read_csv(F / "normalizer" / "counts.csv")
    for _, x in n.iterrows():
        rows.append(dict(corpus=x.corpus, engine=x.engine, rule="OpenAI alone + hm + number phrases (normalizer/counts.csv)",
                         ref_words=x.words_openai, wer_pooled=round(100 * x.errors_openai / x.words_openai, 2)))
        rows.append(dict(corpus=x.corpus, engine=x.engine, rule="benchmark (normalizer/counts.csv)",
                         ref_words=x.words_ours, wer_pooled=round(100 * x.errors_ours / x.words_ours, 2)))
    runs = r.groupby(["corpus", "engine"]).run.unique()
    for (c, e), names in runs.items():
        parts = []
        for name in names:
            p = ROOTS[c] / "runs" / name / "results" / "scores.csv"
            if p.exists():
                s = pd.read_csv(p, dtype={"docket": str})
                keep = set(r[(r.corpus == c) & (r.engine == e) & (r.run == name)].recording)
                parts.append(s[s.docket.isin(keep)].drop_duplicates(["docket", "normalizer"], keep="last"))
        if not parts:
            continue
        s = pd.concat(parts)
        for rule, d in s.groupby("normalizer"):
            errs = d.substitutions + d.deletions + d.insertions
            rows.append(dict(corpus=c, engine=e, rule=f"stored scores.csv: {rule}", recordings=d.docket.nunique(),
                             ref_words=d.reference_tokens.sum(), wer_pooled=round(100 * errs.sum() / d.reference_tokens.sum(), 2),
                             wer_mean_of_recordings=round(d.wer_percent.mean(), 2),
                             deletions_pct=round(100 * d.deletions.sum() / d.reference_tokens.sum(), 2),
                             insertions_pct=round(100 * d.insertions.sum() / d.reference_tokens.sum(), 2)))
    w = pd.DataFrame(rows)
    w.to_csv(OUT / "08-wer-by-rule.csv", index=False)
    print("== pooled error rate by rule")
    print(w.pivot_table(index=["corpus", "engine"], columns="rule", values="wer_pooled").round(2).to_string())

    # ---------- A. the flip ----------
    f = pd.read_csv(F / "flip" / "per-argument.csv")
    qb, wb = f.Qwen3_benchmark < f.Whisper_benchmark, f.Whisper_benchmark < f.Qwen3_benchmark
    wv, qv = f.Whisper_verbatim < f.Qwen3_verbatim, f.Qwen3_verbatim < f.Whisper_verbatim
    print(f"\n== flip: arguments {len(f)}; Qwen3 better benchmark {qb.sum()}; Whisper better verbatim {wv.sum()}; "
          f"Qwen3 better verbatim {qv.sum()}; ties verbatim {(~wv & ~qv).sum()}; both (flip) {(qb & wv).sum()}"
          f" = {100 * (qb & wv).mean():.1f}%; mean verbatim Qwen3 {f.Qwen3_verbatim.mean():.2f} Whisper {f.Whisper_verbatim.mean():.2f};"
          f" mean benchmark Qwen3 {f.Qwen3_benchmark.mean():.2f} Whisper {f.Whisper_benchmark.mean():.2f}")
    ab = pd.read_csv(F / "accuracy-bars" / "per-recording.csv")
    print("accuracy-bars mean verbatim WER (100 - accuracy), by corpus and engine:")
    print((100 - ab.groupby(["corpus", "engine"]).verbatim.mean()).round(2).unstack().to_string())
    sc = ab[ab.corpus == "scotus"]
    print("scotus share of arguments at >=95% benchmark:",
          (sc.groupby("engine").benchmark.apply(lambda s: round(100 * (s >= 95).mean(), 1))).to_dict(),
          "; verbatim:", (sc.groupby("engine").verbatim.apply(lambda s: round(100 * (s >= 95).mean(), 1))).to_dict())

    # ---------- A. restarts written once: what they cost ----------
    rd = pd.read_csv(F / "failures" / "edits" / "restarts-dropped.csv.gz", dtype=str,
                     usecols=["corpus", "engine", "record_tokens", "engine_tokens"])
    rd["lost"] = rd.record_tokens.fillna("").str.split().str.len() - rd.engine_tokens.fillna("").str.split().str.len()
    words = r.groupby(["corpus", "engine"]).reference_words.sum()
    cost = rd.groupby(["corpus", "engine"]).agg(restarts_written_once=("lost", "size"), words_lost=("lost", "sum"))
    cost["ref_words"] = words
    cost["points_of_wer"] = (100 * cost.words_lost / cost.ref_words).round(2)
    cost["wer_pooled"] = r.groupby(["corpus", "engine"]).apply(pooled).round(2)
    cost["wer_without_those"] = (cost.wer_pooled - cost.points_of_wer).round(2)
    cost.to_csv(OUT / "08-restarts-cost.csv")
    print("\n== restarts written once, as points of benchmark error rate")
    print(cost.to_string())

    # ---------- A. the project's own "hm" rule ----------
    hm = re.compile(r"^(?:h+m+|m{2,}|m+h+m+)$")
    openai_drops = {"hmm", "mm", "mhm", "mmm"}
    strip = re.compile(r"[^\w']")
    rows = []
    for (c, e), names in runs.items():
        if e not in MAIN:
            continue
        n_all = n_extra = n_files = 0
        for name in names:
            keep = set(r[(r.corpus == c) & (r.engine == e) & (r.run == name)].recording)
            for path in glob.glob(str(ROOTS[c] / "runs" / name / "asr" / "*.json")):
                if Path(path).name.split(".")[0] not in keep:
                    continue
                n_files += 1
                with open(path, encoding="utf-8") as fh:
                    d = json.load(fh)
                for seg in d.get("segments", []):
                    for tok in seg.get("text", "").lower().split():
                        for piece in strip.sub(" ", tok).split():
                            if hm.match(piece):
                                n_all += 1
                                n_extra += piece not in openai_drops
        if n_files:
            ref = words[(c, e)]
            rows.append(dict(corpus=c, engine=e, files=n_files, hm_type_words=n_all,
                             dropped_only_by_project_rule=n_extra,
                             as_points_of_wer_if_all_were_insertions=round(100 * n_extra / ref, 2)))
    h = pd.DataFrame(rows)
    h.to_csv(OUT / "08-hm-tokens.csv", index=False)
    print("\n== 'hm' words the engines wrote (raw transcripts, before seam clean-up)")
    print(h.to_string(index=False))

    # ---------- B. CORAAL groups ----------
    co = r4[r4.corpus == "coraal"].copy()
    co["speaker"] = co.recording.str.replace(r"_\d+$", "", regex=True)
    co["sex"] = co.recording.str.extract(r"_([mf])_")[0]
    co["tape"] = co.part.isin(["DCA", "DTA", "PRV"])
    rows = []
    for label, col in [("part", "part"), ("tape", "tape"), ("sex", "sex")]:
        for (e, g), d in co.groupby(["engine", col]):
            rows.append(dict(cut=label, group=g, engine=e, recordings=len(d), speakers=d.speaker.nunique(),
                             hours=round(d.minutes.sum() / 60, 1), ref_words=d.reference_words.sum(),
                             wer_pooled=round(pooled(d), 2), wer_mean=round(d.error_rate.mean(), 2)))
    g = pd.DataFrame(rows)
    g.to_csv(OUT / "08-coraal-groups.csv", index=False)
    print("\n== CORAAL pooled error rate by part")
    print(g[g.cut == "part"].pivot(index="group", columns="engine", values="wer_pooled").join(
        g[(g.cut == "part") & (g.engine == "Whisper")].set_index("group")[["recordings", "speakers", "hours"]]).to_string())
    print(g[g.cut != "part"].pivot(index=["cut", "group"], columns="engine", values="wer_pooled").join(
        g[(g.cut != "part") & (g.engine == "Whisper")].set_index(["cut", "group"])[["recordings", "speakers"]]).to_string())
    print("sex by tape (Whisper rows): ", co[co.engine == "Whisper"].groupby(["tape", "sex"]).size().to_dict())
    print("sex by part (Whisper rows): ", co[co.engine == "Whisper"].groupby(["part", "sex"]).size().unstack().to_dict())

    rows = []
    contrasts = {
        "PRV minus ROC": (co[co.part.isin(["PRV", "ROC"])], lambda d: d.part == "PRV"),
        "DCA+DCB minus ROC": (co[co.part.isin(["DCA", "DCB", "ROC"])], lambda d: d.part != "ROC"),
        "DCB minus ROC": (co[co.part.isin(["DCB", "ROC"])], lambda d: d.part == "DCB"),
        "tape minus digital": (co, lambda d: d.tape),
        "men minus women": (co, lambda d: d.sex == "m"),
        "men minus women, digital parts only": (co[~co.tape], lambda d: d.sex == "m"),
        "men minus women, tape parts only": (co[co.tape], lambda d: d.sex == "m"),
    }
    for name, (d0, fn) in contrasts.items():
        for e in MAIN:
            d = d0[d0.engine == e]
            for cluster in ["recording", "speaker"]:
                x, y, diff, lo, hi, na, nb = boot_diff(d, fn(d), cluster)
                rows.append(dict(contrast=name, engine=e, clustered_by=cluster, a=round(x, 2), b=round(y, 2),
                                 diff_points=round(diff, 2), lo=round(lo, 2), hi=round(hi, 2),
                                 relative_pct=round(100 * (x / y - 1), 1), clusters_a=na, clusters_b=nb))
    cc = pd.DataFrame(rows)
    cc.to_csv(OUT / "08-coraal-contrasts.csv", index=False)
    print("\n== CORAAL contrasts (points; 95% range)")
    print(cc.to_string(index=False))

    # ---------- B. CORAAL again: interviewee only, clean seconds only ----------
    m = pd.read_csv(F / "audio-conditions" / "model-cells.csv.gz", dtype={"recording": str})
    flags = ["low or very low SNR", "reverberant speaker", "music", "laughter", "not English", "fast speech",
             "slow speech", "narrowband", "poor quality"]
    m["clean"] = (m[flags].sum(axis=1) == 0) & (m.turns == "one speaker, no change")
    mc = m[m.corpus == "coraal"].copy()
    mc["part"] = mc.recording.str[:3]
    mc["speaker"] = mc.recording.str.replace(r"_\d+$", "", regex=True)
    mc["tape"] = mc.part.isin(["DCA", "DTA", "PRV"])
    mc["sex"] = mc.recording.str.extract(r"_([mf])_")[0]
    mc = mc.rename(columns={"err": "substituted", "n": "reference_words"}).assign(dropped=0, added=0)
    print("\nCORAAL share of reference words spoken by interviewers:",
          round(100 * mc[mc.who == "interviewer"].reference_words.sum() / mc.reference_words.sum(), 1), "%;",
          "by part:", (100 * mc[mc.who == "interviewer"].groupby("part").reference_words.sum()
                       / mc.groupby("part").reference_words.sum()).round(1).to_dict())
    print("CORAAL share of words in clean seconds by part:",
          (100 * mc[mc.clean].groupby("part").reference_words.sum() / mc.groupby("part").reference_words.sum()).round(1).to_dict())
    print("CORAAL share of words in low-SNR seconds by part:",
          (100 * mc[mc["low or very low SNR"] == 1].groupby("part").reference_words.sum()
           / mc.groupby("part").reference_words.sum()).round(1).to_dict())
    rows = []
    subsets = {"all words": mc, "interviewee only": mc[mc.who.str.startswith("interviewee")],
               "interviewee, clean seconds": mc[mc.who.str.startswith("interviewee") & mc.clean],
               "interviewer only": mc[mc.who == "interviewer"]}
    cs = {"PRV / ROC": (["PRV", "ROC"], lambda d: d.part == "PRV"),
          "DCB / ROC": (["DCB", "ROC"], lambda d: d.part == "DCB"),
          "tape / digital": (None, lambda d: d.tape),
          "men / women": (None, lambda d: d.sex == "m")}
    for sname, sub in subsets.items():
        for cname, (parts, fn) in cs.items():
            d0 = sub if parts is None else sub[sub.part.isin(parts)]
            for e in MAIN + ["4 engines"]:
                d = d0 if e == "4 engines" else d0[d0.engine == e]
                x, y, ratio, lo, hi, na, nb = boot_diff(d, fn(d), "speaker", ratio=True)
                rows.append(dict(words=sname, contrast=cname, engine=e, a=round(x, 2), b=round(y, 2),
                                 diff_points=round(x - y, 2), ratio=round(ratio, 2), ratio_lo=round(lo, 2),
                                 ratio_hi=round(hi, 2), speakers_a=na, speakers_b=nb))
    cl = pd.DataFrame(rows)
    cl.to_csv(OUT / "08-coraal-clean.csv", index=False)
    print("\n== CORAAL contrasts on subsets of words (ratio, range resampled by speaker)")
    print(cl[cl.engine == "4 engines"].to_string(index=False))
    print(cl[(cl.engine != "4 engines") & cl.contrast.isin(["PRV / ROC", "tape / digital"])].to_string(index=False))
    who = mc.groupby("who").agg(e=("substituted", "sum"), n=("reference_words", "sum"))
    print((100 * who.e / who.n).round(2).to_dict())

    # EdAcc from the model's cells: raw rates by first-language group, all and clean
    me = m[m.corpus == "edacc"]
    for label, d in [("all", me), ("clean", me[me.clean])]:
        t = d.groupby("l1_group").agg(e=("err", "sum"), n=("n", "sum"), recordings=("recording", "nunique"))
        t["wer"] = (100 * t.e / t.n).round(2)
        t["ratio_to_english_only"] = (t.wer / t.wer["English only"]).round(2)
        print(f"\nEdAcc raw rate by first-language group, four engines, {label} seconds:")
        print(t[["recordings", "n", "wer", "ratio_to_english_only"]].to_string())
    t = me.groupby("first_language").agg(e=("err", "sum"), n=("n", "sum"), recordings=("recording", "nunique"))
    print((100 * t.e / t.n).round(2).to_dict(), t.recordings.to_dict())

    # ---------- B. EdAcc and Earnings-22 ----------
    ed = r[r.corpus == "edacc"]
    print("\n== EdAcc pooled by split")
    print(ed.groupby(["engine", "part"]).apply(pooled).round(2).unstack().to_string())
    ea = r4[r4.corpus == "earnings22"]
    odd = {"4430051", "4463693", "4481766", "4481967", "4453076"}
    rows = []
    for e in MAIN:
        d = ea[ea.engine == e]
        eng = d[d.part == "English"]
        for part, dp in d.groupby("part"):
            dq = dp[~dp.recording.isin(odd)]
            rows.append(dict(engine=e, region=part, calls=len(dp), wer_pooled=round(pooled(dp), 2),
                             ratio_to_english=round(pooled(dp) / pooled(eng), 2),
                             calls_without_odd=len(dq), wer_without_odd=round(pooled(dq), 2),
                             ratio_without_odd=round(pooled(dq) / pooled(eng[~eng.recording.isin(odd)]), 2)))
        rows.append(dict(engine=e, region="all", calls=len(d), wer_pooled=round(pooled(d), 2),
                         calls_without_odd=len(d[~d.recording.isin(odd)]),
                         wer_without_odd=round(pooled(d[~d.recording.isin(odd)]), 2)))
    er = pd.DataFrame(rows)
    er.to_csv(OUT / "08-earnings-regions.csv", index=False)
    print("\n== Earnings-22 by region (odd = four Korean-interpretation calls and the truncated reference)")
    print(er.to_string(index=False))
    print("odd calls' regions:", ea[(ea.engine == "Qwen3") & ea.recording.isin(odd)][["recording", "part", "error_rate"]].to_dict("records"))

    # ---------- B. African American English features ----------
    dr = pd.read_csv(F / "failures" / "edits" / "dialect-rates.csv")
    a = dr[dr.component == "all"].groupby("engine")[["in_record", "kept", "standardised", "other"]].sum()
    a["kept_pct"] = (100 * a.kept / a.in_record).round(1)
    a["standardised_pct"] = (100 * a.standardised / a.in_record).round(1)
    a["standardised_of_kept_or_standardised_pct"] = (100 * a.standardised / (a.kept + a.standardised)).round(1)
    print("\n== AAE features, component 'all' of dialect-rates.csv")
    print(a.to_string())
    di = pd.read_csv(F / "failures" / "edits" / "dialect-instances.csv",
                     usecols=["part", "recording", "engine", "subkind", "outcome", "speaker", "interviewer", "sides_right"])
    di["is_std"] = di.outcome == "standardised"
    di["tape"] = di.part.isin(["DCA", "DTA", "PRV"])
    w_ = di[di.engine == "Whisper"]
    print(f"places {len(w_)}; recordings with one {w_.recording.nunique()}; speakers {w_.speaker.nunique()};"
          f" interviewer's {int(w_.interviewer.sum())}; by part {w_.part.value_counts().to_dict()}")
    rows = []
    cuts = {"all places": di, "interviewee only": di[~di.interviewer], "interviewer only": di[di.interviewer],
            "words either side right": di[di.sides_right.astype(str) == "True"],
            "tape parts": di[di.tape], "digital parts": di[~di.tape]}
    for name, d in cuts.items():
        for e in MAIN:
            x = d[d.engine == e]
            by = x.groupby("speaker").agg(s=("is_std", "sum"), n=("is_std", "size"))
            draws = []
            for _ in range(DRAWS):
                i = RNG.integers(0, len(by), len(by))
                draws.append(100 * by.s.values[i].sum() / by.n.values[i].sum())
            lo, hi = np.percentile(draws, [2.5, 97.5])
            rows.append(dict(cut=name, engine=e, places=len(x), speakers=len(by), standardised=int(x.is_std.sum()),
                             standardised_pct=round(100 * x.is_std.mean(), 1), lo=round(lo, 1), hi=round(hi, 1),
                             kept_pct=round(100 * (x.outcome == "kept").mean(), 1)))
    # Whisper minus Nemotron, paired on the same speakers
    piv = di.pivot_table(index="speaker", columns="engine", values="is_std", aggfunc=["sum", "size"])
    for e1, e2 in [("Whisper", "Nemotron"), ("Whisper", "Qwen3"), ("Parakeet", "Qwen3"), ("Whisper", "Parakeet")]:
        s1, s2, nn = piv[("sum", e1)].values, piv[("sum", e2)].values, piv[("size", e1)].values
        draws = []
        for _ in range(DRAWS):
            i = RNG.integers(0, len(nn), len(nn))
            draws.append(100 * (s1[i].sum() - s2[i].sum()) / nn[i].sum())
        lo, hi = np.percentile(draws, [2.5, 97.5])
        rows.append(dict(cut=f"{e1} minus {e2} (points, paired by speaker)", engine=e1, places=int(nn.sum()),
                         speakers=len(nn), standardised_pct=round(100 * (s1.sum() - s2.sum()) / nn.sum(), 1),
                         lo=round(lo, 1), hi=round(hi, 1)))
    aa = pd.DataFrame(rows)
    aa.to_csv(OUT / "08-aae-rates.csv", index=False)
    print(aa.to_string(index=False))
    rr = pd.read_csv(F / "failures" / "edits" / "restart-rates.csv")
    print("\n== restarts kept (restart-rates.csv)")
    print(rr.pivot(index="corpus", columns="engine", values="kept_pct").to_string())


if __name__ == "__main__":
    main()
