"""Overnight audit, 10-11 Dec 2026, items 6 and 7 (findings/overnight-audit/BRIEF.md).

The questions.
  Item 6: the paper says "word error rate barely predicts seriousness: AUC 0.58" (and "the count of
    wrong words 0.79", and "per recording 0.64 to 0.92"). What are the unit, the predictor, the label
    and the weights of each, do they come out again, and how much of the 0.58 is sentence length?
  Item 7: how well does the frozen severity model (findings/severity/model.joblib, never refitted
    here) match Sonnet's judged shares, level by level, per engine and data set, on the first draw
    (which it was trained and checked on) and on the second draw (12,885 sentences judged on 10 Dec
    that no model has seen)?

How to run (processor only, about three minutes; needs the sentence tables on D:/):
    .venv/Scripts/python.exe asr-capstone/tools/audit_overnight_wer_seriousness.py

What it reads: findings/severity/sample-weights.csv, sample-weights-v2.csv, sample-counts-v2.csv,
  by-recording.csv, profile-by-engine.csv, judged-per-hour.csv, model.joblib, chosen.json,
  noah-100.csv (totals only: no sentence's level is printed); findings/judge/answers-claude-sonnet-5-5-
  sentences-v1.csv and -v2.csv; site/data/stat-serious-hour-*.csv (row counts only);
  D:/scotus-corpus/experiments/severity/sentences-<data set>.csv.gz.
What it writes, and nothing else:
    findings/overnight-audit/06-auc.csv            every AUC of item 6, weighted and unweighted
    findings/overnight-audit/06-auc-by-length.csv  the same within bins of sentence length
    findings/overnight-audit/06-per-recording.csv  the per-recording rank correlations
    findings/overnight-audit/07-calibration.csv    the model's share against Sonnet's, per cell and level
    findings/overnight-audit/07-reliability.csv    Sonnet's serious share by the model's serious chance
It fits no severity model, sends nothing and changes no existing file.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
import severity as sv  # noqa: E402  (read only: the tables, the factors, the judges' answers)

AUDIT = sv.FINDINGS / "overnight-audit"
BOOT = 400
SEED = 20261210
LEVELS = [0, 1, 2, 3, 4]
BINS = [(1, 3), (4, 7), (8, 15), (16, 30), (31, 10_000)]


def auc(score, truth, w=None) -> float:
    truth = np.asarray(truth)
    if truth.min() == truth.max():
        return float("nan")
    return float(roc_auc_score(truth, score, sample_weight=w))


def load() -> pd.DataFrame:
    """Every judged error sentence of both draws: its factors from the 5 Dec tables, Sonnet's answer,
    and three weights (first draw alone, second draw alone, both together)."""
    drawn = pd.read_csv(sv.OUT / "sample-weights-v2.csv", dtype={"recording": str})
    drawn = drawn[drawn.source == "sample"].rename(columns={"weight": "w_both"})
    first = pd.read_csv(sv.OUT / "sample-weights.csv").set_index("case").weight
    drawn["w_first"] = drawn.case.map(first)
    counts = pd.read_csv(sv.OUT / "sample-counts-v2.csv")
    counts["w_second"] = counts.pool / (counts.drawn_now - counts.stale).where(counts.drawn_now > counts.stale)
    key = ["corpus", "engine", "half", "group"]
    drawn = drawn.merge(counts[key + ["w_second"]], on=key, how="left")
    parts = []
    for corpus in sv.CORPORA:
        t = sv.read_sentences(corpus)
        parts.append(drawn[drawn.corpus == corpus].merge(
            t, on=["corpus", "part", "recording", "engine", "sentence", "half"], how="left", validate="one_to_one"))
    rows = pd.concat(parts, ignore_index=True)
    got = pd.concat([sv.answers("sonnet"), sv.answers("sonnet", "sentences-v2")])
    assert not got.case.duplicated().any()
    rows = rows.merge(got, on="case", how="inner")
    rows["sonnet_severity"] = rows.severity
    rows["words_wrong"] = rows.n_sub + rows.n_del + rows.n_ins
    rows["left_out"] = rows.status == "deleted"
    rows["wer"] = np.where(rows.left_out, 1.0, rows.words_wrong / rows.ref_words)   # as severity_checks.baselines
    rows["serious"] = rows.severity >= 3
    rows["site"] = rows.serious & rows.meaning.isin(["changed", "opposite"])
    rows["rec"] = pd.factorize(rows.corpus + "|" + rows.recording)[0]
    return rows


def boot_times(rows: pd.DataFrame, n: int = BOOT) -> np.ndarray:
    n_rec = rows.rec.max() + 1
    rng = np.random.default_rng(SEED)
    return np.stack([np.bincount(rng.integers(0, n_rec, n_rec), minlength=n_rec) for _ in range(n)])


# ---------------------------------------------------------------- item 6

def item6(rows: pd.DataFrame, times: np.ndarray) -> None:
    samples = {"first draw (3,008)": (rows[rows.draw == 1], "w_first"),
               "second draw (12,885)": (rows[rows.draw == 2], "w_second"),
               "both draws (15,893)": (rows, "w_both")}
    tasks = {"level 3 or 4 from all others": lambda d: (d, d.serious),
             "the site's rule (3 or 4 and changed/opposite) from all others": lambda d: (d, d.site),
             "level 2 and up from 0 and 1": lambda d: (d, d.severity >= 2),
             "level 3 or 4 from level 2": lambda d: (d[d.severity >= 2], d[d.severity >= 2].serious)}
    scores = {"word error rate of the sentence (wrong words / reference words)": "wer",
              "count of wrong words": "words_wrong",
              "length of the sentence (reference words)": "ref_words"}
    subsets = {"all judged error sentences": lambda d: d,
               "not left out wholly": lambda d: d[~d.left_out],
               "4 or more reference words": lambda d: d[d.ref_words >= 4],
               "4 or more words and not left out wholly": lambda d: d[(d.ref_words >= 4) & ~d.left_out]}
    out = []
    for sname, (sample, wcol) in samples.items():
        for subname, pick in subsets.items():
            sub = pick(sample)
            for tname, task in tasks.items():
                d, truth = task(sub)
                truth = truth.to_numpy()
                w = d[wcol].to_numpy()
                for scname, col in scores.items():
                    s = d[col].to_numpy(dtype=float)
                    row = {"sample": sname, "sentences": subname, "task": tname, "score": scname, "n": len(d),
                           "in the higher group": int(truth.sum()),
                           "auc_weighted": auc(s, truth, w), "auc_unweighted": auc(s, truth)}
                    main = subname == "all judged error sentences" and tname in (
                        "level 3 or 4 from all others", "the site's rule (3 or 4 and changed/opposite) from all others")
                    if main:        # a range from resampling whole recordings
                        rec = d.rec.to_numpy()
                        vals = []
                        for m in times:
                            ww = w * m[rec]
                            keep = ww > 0
                            vals.append(auc(s[keep], truth[keep], ww[keep]))
                        row["weighted_lo"], row["weighted_hi"] = np.nanpercentile(vals, [2.5, 97.5])
                    out.append(row)
    table = pd.DataFrame(out)
    table.round(4).to_csv(AUDIT / "06-auc.csv", index=False)
    show = table[(table.task == "level 3 or 4 from all others")]
    pd.set_option("display.width", 250, "display.max_colwidth", 60)
    print("\n== ITEM 6: AUC, level 3 or 4 from all others ==")
    print(show.drop(columns="task").round(3).to_string(index=False))
    print("\n== the site's rule, and the other tasks, all judged error sentences ==")
    print(table[(table.task != "level 3 or 4 from all others") & (table.sentences == "all judged error sentences")]
          .drop(columns="sentences").round(3).to_string(index=False))

    # Within bins of sentence length (both draws, weighted and not), and the pooled within-bin figure:
    # only pairs of sentences from the same bin are compared.
    by = []
    for sname, (sample, wcol) in samples.items():
        for scname, col in scores.items():
            top = bottom = top_u = bottom_u = 0.0
            for lo, hi in BINS:
                d = sample[sample.ref_words.between(lo, hi)]
                w, truth = d[wcol].to_numpy(), d.serious.to_numpy()
                a, a_u = auc(d[col].to_numpy(dtype=float), truth, w), auc(d[col].to_numpy(dtype=float), truth)
                pairs = w[truth].sum() * w[~truth].sum()
                pairs_u = truth.sum() * (~truth).sum()
                if not np.isnan(a):
                    top, bottom, top_u, bottom_u = top + a * pairs, bottom + pairs, top_u + a_u * pairs_u, bottom_u + pairs_u
                by.append({"sample": sname, "score": scname, "reference words": f"{lo} to {hi}" if hi < 9999 else f"{lo} or more",
                           "n": len(d), "serious judged": int(truth.sum()),
                           "share of error sentences (weighted)": w.sum() / sample[wcol].sum(),
                           "serious share (weighted)": (w * truth).sum() / w.sum(),
                           "left out wholly (weighted share)": (w * d.left_out).sum() / w.sum(),
                           "auc_weighted": a, "auc_unweighted": a_u})
            by.append({"sample": sname, "score": scname, "reference words": "pairs within the same bin only",
                       "n": len(sample), "serious judged": int(sample.serious.sum()),
                       "auc_weighted": top / bottom, "auc_unweighted": top_u / bottom_u})
    by = pd.DataFrame(by)
    by.round(4).to_csv(AUDIT / "06-auc-by-length.csv", index=False)
    print("\n== by sentence length, both draws ==")
    print(by[by["sample"] == "both draws (15,893)"].drop(columns="sample").round(3).to_string(index=False))
    print("\n== pairs within the same length bin only ==")
    print(by[by["reference words"] == "pairs within the same bin only"][["sample", "score", "auc_weighted", "auc_unweighted"]]
          .round(3).to_string(index=False))

    # Length held equal another way: a two- or three-term logistic regression, scored on recordings it
    # did not see (5 folds over whole recordings). This is a description of the baselines, not the
    # frozen severity model, which is untouched.
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import GroupKFold
    d = rows
    y, w, g = d.serious.to_numpy(), d.w_both.to_numpy(), d.rec.to_numpy()
    designs = {"length only": ["loglen"], "length + word error rate": ["loglen", "wer"],
               "length + count of wrong words": ["loglen", "logcount"],
               "length + rate + left out wholly": ["loglen", "wer", "lo"],
               "count of wrong words + left out wholly": ["logcount", "lo"]}
    X = pd.DataFrame({"loglen": np.log(d.ref_words), "wer": d.wer.clip(upper=3), "logcount": np.log1p(d.words_wrong),
                      "lo": d.left_out.astype(float)})
    print("\n== length held equal by a small logistic regression (both draws, weighted, 5 folds over recordings) ==")
    for name, cols in designs.items():
        p = np.zeros(len(d))
        for tr, te in GroupKFold(5).split(X, y, g):
            m = LogisticRegression(max_iter=2000).fit(X.iloc[tr][cols], y[tr], sample_weight=w[tr] / w[tr].mean())
            p[te] = m.predict_proba(X.iloc[te][cols])[:, 1]
        print(f"  {name:42s} AUC {auc(p, y, w):.3f}")

    # Per recording: what the README's "0.64 to 0.92" is, and two readings beside it.
    from scipy.stats import spearmanr
    rec = pd.read_csv(sv.OUT / "by-recording.csv", dtype={"recording": str})
    rec = rec[rec.engine.isin(sv.MAIN)]
    rec["serious_share_of_error_sentences"] = rec.serious / rec.error_sentences.where(rec.error_sentences > 0)
    rec["error_sentences_per_hour"] = rec.error_sentences / rec.hours
    # Sonnet's own answers per recording and engine, weighted: a noisy estimate (a few sentences each).
    j = rows.assign(ws=rows.w_both * rows.serious).groupby(["corpus", "recording", "engine"])[["ws", "w_both"]].sum().reset_index()
    j = j.merge(rows.groupby(["corpus", "recording", "engine"]).size().rename("judged").reset_index())
    rec = rec.merge(j, on=["corpus", "recording", "engine"], how="left")
    rec["judged_serious_per_hour"] = rec.ws.fillna(0) / rec.hours
    per = []
    for (corpus, engine), gq in rec.groupby(["corpus", "engine"], sort=False):
        ok = gq.serious_share_of_error_sentences.notna()
        per.append({"corpus": corpus, "engine": engine, "recordings": len(gq),
                    "spearman: WER with the model's serious per hour (the README's figure)":
                        spearmanr(gq.word_error_rate, gq.serious_per_hour).statistic,
                    "spearman: WER with error sentences per hour":
                        spearmanr(gq.word_error_rate, gq.error_sentences_per_hour).statistic,
                    "spearman: WER with the model's serious share of error sentences":
                        spearmanr(gq.word_error_rate[ok], gq.serious_share_of_error_sentences[ok]).statistic,
                    "spearman: WER with Sonnet's judged serious per hour (noisy)":
                        spearmanr(gq.word_error_rate, gq.judged_serious_per_hour).statistic,
                    "judged sentences per recording (mean)": gq.judged.fillna(0).mean()})
    per = pd.DataFrame(per)
    per.round(3).to_csv(AUDIT / "06-per-recording.csv", index=False)
    print("\n== per recording (Spearman rank correlations, not AUCs) ==")
    print(per.round(3).to_string(index=False))
    print("min and max of each column:")
    print(per.iloc[:, 3:].agg(["min", "max"]).round(3).to_string())


# ---------------------------------------------------------------- item 7

def item7(rows: pd.DataFrame, times: np.ndarray) -> None:
    import joblib
    model, chosen = sv.frozen()            # loads model.joblib and checks it against the frozen hash; fits nothing
    print(f"\n== ITEM 7: frozen model {chosen['model']}, trained on {chosen['training']} "
          f"({chosen['explore_sentences']} sentences), frozen {chosen['frozen']} ==")
    p = sv.chances(model, sv.factors(rows).to_numpy())
    for k in LEVELS:
        rows[f"p{k}"] = p[:, k]
    rows["p_serious"] = rows.p3 + rows.p4
    rows["level"] = p.argmax(1)

    samples = {"first draw, explore half (the model was trained on these)": (rows[(rows.draw == 1) & (rows.half == "explore")], "w_first"),
               "first draw, confirm half (the model's one check)": (rows[(rows.draw == 1) & (rows.half == "confirm")], "w_first"),
               "first draw, all": (rows[rows.draw == 1], "w_first"),
               "second draw (fresh: no model has seen it)": (rows[rows.draw == 2], "w_second"),
               "both draws": (rows, "w_both")}
    population = pd.read_csv(sv.OUT / "profile-by-engine.csv")
    out = []
    for sname, (sample, wcol) in samples.items():
        groups = [("all", "all", sample), *((c, "all", g) for c, g in sample.groupby("corpus", sort=False)),
                  *((c, e, g) for (c, e), g in sample.groupby(["corpus", "engine"], sort=False))]
        for corpus, engine, g in groups:
            w = g[wcol].to_numpy()
            m = np.vstack([np.ones(len(g)), times[:, g.rec.to_numpy()]]) * w
            for k in (*LEVELS, "serious"):
                hit = (g.serious if k == "serious" else g.severity == k).to_numpy(dtype=float)
                pk = (g.p_serious if k == "serious" else g[f"p{k}"]).to_numpy()
                judged = (m * hit).sum(1) / m.sum(1)
                modelled = (m * pk).sum(1) / m.sum(1)
                diff = modelled - judged
                j_lo, j_hi = np.nanpercentile(judged[1:], [2.5, 97.5])
                d_lo, d_hi = np.nanpercentile(diff[1:], [2.5, 97.5])
                row = {"sample": sname, "corpus": corpus, "engine": engine, "level": k, "sentences": len(g),
                       "judged at this level (count)": int(hit.sum()),
                       "sonnet_share": judged[0], "sonnet_lo": j_lo, "sonnet_hi": j_hi,
                       "model_share": modelled[0], "model_minus_sonnet": diff[0], "difference_lo": d_lo, "difference_hi": d_hi,
                       "model_over_sonnet": modelled[0] / judged[0] if judged[0] > 0 else np.nan,
                       "difference_range_excludes_zero": bool(d_lo > 0 or d_hi < 0)}
                if engine != "all":      # the figure the README reports: the model on every error sentence
                    pop = population[(population.corpus == corpus) & (population.engine == engine)].iloc[0]
                    row["model_share_on_every_error_sentence"] = (
                        pop.serious_per_100_errors / 100 if k == "serious" else pop[f"share_level_{k}"])
                out.append(row)
    table = pd.DataFrame(out)
    table.round(5).to_csv(AUDIT / "07-calibration.csv", index=False)

    pd.set_option("display.width", 260)
    show = ["sample", "sentences", "judged at this level (count)", "sonnet_share", "sonnet_lo", "sonnet_hi", "model_share",
            "model_minus_sonnet", "difference_lo", "difference_hi", "difference_range_excludes_zero"]
    print("\nall data, each level, each sample (shares in %):")
    t = table[(table.corpus == "all")].copy()
    for c in show[3:10]:
        t[c] = 100 * t[c]
    print(t[["level", *show]].round(2).to_string(index=False))
    for sname in ("second draw (fresh: no model has seen it)", "both draws", "first draw, all"):
        t = table[(table["sample"] == sname) & (table.level == "serious")].copy()
        for c in [*show[3:10], "model_share_on_every_error_sentence"]:
            t[c] = 100 * t[c]
        print(f"\nserious share (levels 3 and 4), {sname}, % :")
        print(t[["corpus", "engine", *show[1:], "model_share_on_every_error_sentence"]].round(2).to_string(index=False))
        cells = t[t.engine != "all"]
        inside = ((cells.model_share >= cells.sonnet_lo) & (cells.model_share <= cells.sonnet_hi)).sum()
        print(f"  cells where the model's share is inside Sonnet's range: {inside} of 16; "
              f"difference range excludes zero in {int(cells.difference_range_excludes_zero.sum())}; "
              f"model above Sonnet in {(cells.model_minus_sonnet > 0).sum()}; "
              f"mean absolute gap {cells.model_minus_sonnet.abs().mean():.2f} points; "
              f"spread of the 16 shares (sd): Sonnet {cells.sonnet_share.std():.2f}, model {cells.model_share.std():.2f}; "
              f"correlation across cells {np.corrcoef(cells.sonnet_share, cells.model_share)[0, 1]:.2f}")
    fresh = table[(table["sample"] == "second draw (fresh: no model has seen it)") & (table.engine != "all")]
    print("\nsecond draw, per level, over the 16 cells (points):")
    for k in (*LEVELS, "serious"):
        c = fresh[fresh.level == k]
        print(f"  level {k}: mean model minus Sonnet {100 * c.model_minus_sonnet.mean():+.2f}, mean absolute "
              f"{100 * c.model_minus_sonnet.abs().mean():.2f}, largest {100 * c.model_minus_sonnet.abs().max():.2f}, "
              f"difference range excludes zero in {int(c.difference_range_excludes_zero.sum())} of 16")

    # How the model does sentence by sentence, on each sample.
    print("\nsentence by sentence:")
    for sname, (sample, wcol) in samples.items():
        w, y = sample[wcol].to_numpy(), sample.severity.to_numpy()
        pp = sample[[f"p{k}" for k in LEVELS]].to_numpy()
        print(f"  {sname:58s} n {len(sample):6d}  serious-or-not AUC weighted {auc(sample.p_serious, sample.serious, w):.3f} "
              f"unweighted {auc(sample.p_serious, sample.serious):.3f}  log loss {sv.log_loss(pp, y, w):.3f}  "
              f"within one level {(w * (np.abs(sample.level - y) <= 1)).sum() / w.sum():.3f}  "
              f"same level {(w * (sample.level == y)).sum() / w.sum():.3f}  "
              f"most likely level is 3 or 4 for {int((sample.level >= 3).sum())} sentences "
              f"({int(((sample.level >= 3) & sample.serious).sum())} of them judged serious; {int(sample.serious.sum())} judged serious)")

    # Reliability: Sonnet's serious share among sentences the model gives each chance of being serious.
    rel = []
    edges = [0, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.4, 1.0001]
    for sname in ("second draw (fresh: no model has seen it)", "first draw, all"):
        sample, wcol = samples[sname]
        cut = pd.cut(sample.p_serious, edges, right=False)
        for b, g in sample.groupby(cut, observed=True):
            w = g[wcol].to_numpy()
            rel.append({"sample": sname, "model's serious chance": str(b), "sentences": len(g),
                        "share of error sentences (weighted)": w.sum() / sample[wcol].sum(),
                        "model's mean chance": (w * g.p_serious).sum() / w.sum(),
                        "sonnet's serious share": (w * g.serious).sum() / w.sum(), "judged serious (count)": int(g.serious.sum())})
    rel = pd.DataFrame(rel)
    rel.round(4).to_csv(AUDIT / "07-reliability.csv", index=False)
    print("\nreliability:")
    print(rel.round(4).to_string(index=False))

    # Per hour: the model's and the judged, all four data sets.
    hour = pd.read_csv(sv.OUT / "judged-per-hour.csv").set_index("corpus")
    rec = pd.read_csv(sv.OUT / "by-recording.csv", dtype={"recording": str})
    rec = rec[rec.engine.isin(sv.MAIN)]
    print("\nper hour of audio for each engine (engine-hours):")
    print(f"  engine-hours {rec.hours.sum():.1f}; error sentences {int(rec.error_sentences.sum()):,} "
          f"({rec.error_sentences.sum() / rec.hours.sum():.2f} an hour; judged-per-hour.csv says {hour.error_sentences_per_hour['all']:.2f})")
    print(f"  the model, every error sentence: {rec.serious.sum() / rec.hours.sum():.2f} serious an hour "
          f"({100 * rec.serious.sum() / rec.error_sentences.sum():.2f}% of error sentences)")
    for corpus, g in rec.groupby("corpus", sort=False):
        print(f"    {corpus}: model {g.serious.sum() / g.hours.sum():.2f} an hour, {100 * g.serious.sum() / g.error_sentences.sum():.2f}%")
    for sname, wcol in (("first draw", "w_first"), ("second draw", "w_second"), ("both draws", "w_both")):
        s = rows[rows[wcol].notna()] if sname != "second draw" else rows[rows.draw == 2]
        s = s if sname != "first draw" else rows[rows.draw == 1]
        w = s[wcol].to_numpy()
        a, b = (w * s.serious).sum() / w.sum(), (w * s.site).sum() / w.sum()
        rate = hour.error_sentences_per_hour["all"]
        print(f"  Sonnet, {sname}: level 3 or 4 {100 * a:.2f}% = {a * rate:.2f} an hour; the site's rule {100 * b:.2f}% = {b * rate:.2f} an hour; "
              f"without Nemotron {100 * (w * s.serious * (s.engine != 'Nemotron')).sum() / (w * (s.engine != 'Nemotron')).sum():.2f}%")
    site = sv.CAPSTONE / "site" / "data"
    n_now = {c: len(pd.read_csv(site / f"stat-serious-hour-{c}.csv")) for c in sv.CORPORA}
    hours = rec.groupby("corpus").hours.sum()
    print(f"  searched-for serious cases in site/data today: {n_now}, total {sum(n_now.values())}; over {hours.sum():.1f} engine-hours "
          f"= {sum(n_now.values()) / hours.sum():.3f} an hour (judged-per-hour.csv, written 7 Dec: {hour.searched_for_serious_per_hour['all']:.4f})")
    for c in sv.CORPORA:
        print(f"    {c}: today {n_now[c] / hours[c]:.3f}, the 7 Dec file {hour.searched_for_serious_per_hour[c]:.4f}")

    # The stale sentences of the second draw, and Nemotron in the first.
    allw = pd.read_csv(sv.OUT / "sample-weights-v2.csv")
    print("\nsecond draw left out as stale, by engine:", allw[allw.source == "stale"].engine.value_counts().to_dict())
    print("first draw, Nemotron sentences judged:", int(((rows.draw == 1) & (rows.engine == "Nemotron")).sum()),
          "; marked as a breakdown by the 5 Dec searches:", int(((rows.draw == 1) & (rows.engine == "Nemotron") & rows.f_breakdown.astype(bool)).sum()))


def kappa_totals() -> None:
    """Noah against Sonnet, totals only. No sentence's level is printed."""
    import severity_checks as sc
    sheet = pd.read_csv(sv.OUT / "noah-100.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    rated = sheet[sheet.severity_0_to_4.str.strip() != ""]
    got = sv.answers("sonnet").set_index("case").severity
    a, b = rated.severity_0_to_4.astype(int).to_numpy(), got[rated.case].to_numpy()
    print(f"\n== Noah against Sonnet, totals: {len(rated)} rated of {len(sheet)}; quadratic kappa {sc.quadratic_kappa(a, b):.3f}; "
          f"same level {np.mean(a == b):.3f}; within one {np.mean(np.abs(a - b) <= 1):.3f}; "
          f"serious by Noah {int((a >= 3).sum())}, by Sonnet {int((b >= 3).sum())}, both {int(((a >= 3) & (b >= 3)).sum())}; "
          f"unweighted kappa on serious-or-not {_kappa2(a >= 3, b >= 3):.3f}")


def _kappa2(x: np.ndarray, y: np.ndarray) -> float:
    po = np.mean(x == y)
    pe = x.mean() * y.mean() + (1 - x.mean()) * (1 - y.mean())
    return float((po - pe) / (1 - pe))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    AUDIT.mkdir(parents=True, exist_ok=True)
    rows = load()
    print(f"{len(rows):,} judged error sentences: first draw {(rows.draw == 1).sum():,}, second {(rows.draw == 2).sum():,}; "
          f"{rows.rec.nunique()} recordings; serious {int(rows.serious.sum())} (first {int(rows.serious[rows.draw == 1].sum())})")
    times = boot_times(rows)
    item6(rows, times)
    item7(rows, times)
    kappa_totals()
    return 0


if __name__ == "__main__":
    sys.exit(main())
