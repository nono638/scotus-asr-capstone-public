"""Numbers for findings/literature-vs-ours: each literature finding against our closest measure.

Reads only saved files (no GPU). Run with the project's .venv python.
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(r"C:/Users/noahc/code/Fall-2026/asr-capstone")
FIND = ROOT / "findings"
EDACC = Path(r"D:/asr-corpora/edacc")
rng = np.random.default_rng(2026)
N = 4000
OUT = {}


def wer(d):
    return 100 * (d.substituted + d.dropped + d.added).sum() / d.reference_words.sum()


def boot_groups(a, b, n=N):
    """Pooled WER of group a minus group b, resampling recordings within each group."""
    ea, ra = (a.substituted + a.dropped + a.added).to_numpy(), a.reference_words.to_numpy()
    eb, rb = (b.substituted + b.dropped + b.added).to_numpy(), b.reference_words.to_numpy()
    ia = rng.integers(0, len(a), (n, len(a)))
    ib = rng.integers(0, len(b), (n, len(b)))
    d = 100 * ea[ia].sum(1) / ra[ia].sum(1) - 100 * eb[ib].sum(1) / rb[ib].sum(1)
    return wer(a) - wer(b), np.percentile(d, 2.5), np.percentile(d, 97.5)


def boot_paired(x, y, n=N):
    """x, y: arrays of (numerator, denominator) per recording, same recordings. Pooled x - y."""
    k = len(x[0])
    i = rng.integers(0, k, (n, k))
    d = 100 * x[0][i].sum(1) / x[1][i].sum(1) - 100 * y[0][i].sum(1) / y[1][i].sum(1)
    pt = 100 * x[0].sum() / x[1].sum() - 100 * y[0].sum() / y[1].sum()
    return pt, np.percentile(d, 2.5), np.percentile(d, 97.5)


def fmt(t):
    p, lo, hi = t
    tag = "within chance" if lo <= 0 <= hi else "beyond chance"
    return f"{p:+.2f} points (95% range {lo:+.2f} to {hi:+.2f}; {tag})"


rec = pd.read_csv(ROOT / "site/data/recordings.csv")
rec["errors"] = rec.substituted + rec.dropped + rec.added
ENG4 = ["Qwen3", "Whisper", "Parakeet", "Nemotron"]

# ------------------------------------------------------------- pooled WER by corpus
print("== Pooled WER by corpus x engine")
for (c, e), d in rec.groupby(["corpus", "engine"]):
    print(f"{c:11s} {e:9s} n={len(d):3d} wer={wer(d):6.2f} dropped={100*d.dropped.sum()/d.reference_words.sum():5.2f}")

# ------------------------------------------------------------- CORAAL
co = rec[rec.corpus == "coraal"].copy()
co["sex"] = co.recording.str.extract(r"_ag\d_([fm])_")[0]
print("\nCORAAL recordings by sex (Whisper rows):", co[co.engine == "Whisper"].sex.value_counts(dropna=False).to_dict())
print("\n== CORAAL by component (pooled WER)")
tab = co.pivot_table(index="part", columns="engine", values=["errors", "reference_words"], aggfunc="sum")
byp = (100 * tab["errors"] / tab["reference_words"]).round(2)
byp["recordings"] = co[co.engine == "Whisper"].groupby("part").size()
print(byp)
OUT["coraal_by_part"] = byp.reset_index().to_dict("records")

print("\n== CORAAL men - women (pooled WER, bootstrap over recordings)")
for e in ENG4:
    d = co[co.engine == e]
    m, f = d[d.sex == "m"], d[d.sex == "f"]
    r = boot_groups(m, f)
    print(f"{e:9s} men {wer(m):.2f} women {wer(f):.2f} diff {fmt(r)}")
    OUT[f"coraal_sex_{e}"] = (wer(m), wer(f), *r)

# Koenecke's site comparison: PRV and DC vs ROC
print("\n== CORAAL PRV - ROC and DC(A+B) - ROC")
for e in ENG4:
    d = co[co.engine == e]
    r1 = boot_groups(d[d.part == "PRV"], d[d.part == "ROC"])
    r2 = boot_groups(d[d.part.isin(["DCA", "DCB"])], d[d.part == "ROC"])
    print(f"{e:9s} PRV-ROC {fmt(r1)} | DC-ROC {fmt(r2)}")
    OUT[f"coraal_prv_roc_{e}"] = r1
    OUT[f"coraal_dc_roc_{e}"] = r2

ANALOG = ["DCA", "DTA", "PRV"]
print("\n== CORAAL analog tape (DCA, DTA, PRV) - digital (ATL, DCB, LES, ROC, VLD)")
for e in ENG4:
    d = co[co.engine == e]
    a, g = d[d.part.isin(ANALOG)], d[~d.part.isin(ANALOG)]
    r = boot_groups(a, g)
    r2 = boot_groups(d[d.part.isin(["DCA", "PRV"])], g)
    print(f"{e:9s} analog {wer(a):.2f} digital {wer(g):.2f} diff {fmt(r)} | DCA+PRV only {fmt(r2)}")
    OUT[f"coraal_analog_{e}"] = (wer(a), wer(g), *r)

# ------------------------------------------------------------- Earnings-22 regions
print("\n== Earnings-22 by region")
ea = rec[rec.corpus == "earnings22"]
tab = ea.pivot_table(index="part", columns="engine", values=["errors", "reference_words"], aggfunc="sum")
byr = (100 * tab["errors"] / tab["reference_words"]).round(2)
byr["calls"] = ea[ea.engine == "Whisper"].groupby("part").size()
byr["mean4"] = byr[ENG4].mean(1).round(2)
print(byr.sort_values("mean4"))
OUT["e22_by_region"] = byr.reset_index().to_dict("records")
for e in ENG4:
    d = ea[ea.engine == e]
    eng = d[d.part == "English"]
    for reg in ["Asian", "Other Romance", "Spanish/Portuguese", "Germanic", "African", "Slavic"]:
        r = boot_groups(d[d.part == reg], eng)
        OUT[f"e22_{reg}_minus_English_{e}"] = r
        print(f"{e:9s} {reg:18s} - English {fmt(r)}")
    # ranks of regions for this engine
    print("   rank:", " < ".join(byr[e].sort_values().index))

# ------------------------------------------------------------- EdAcc
print("\n== EdAcc dev/test pooled")
ed = rec[rec.corpus == "edacc"]
for (p, e), d in ed.groupby(["part", "engine"]):
    print(f"{p:5s} {e:9s} {wer(d):.2f}")
# conversation-level mean (paper reports conversation-level WER; check both)
w = ed[ed.engine == "Whisper"].copy()
w["wer"] = 100 * w.errors / w.reference_words
print("Whisper mean of per-conversation WER:", w.groupby("part").wer.mean().round(2).to_dict())

recs = [json.loads(l) for l in open(EDACC / "recordings.jsonl")]
lab = {}
for r in recs:
    tags = [v.split(",")[1] for v in r["extra"]["speakers"].values()]
    lab[r["id"]] = "both L1" if all(t == "l1" for t in tags) else ("both L2" if all(t == "l2" for t in tags) else "mixed")
ed = ed.assign(l1=ed.recording.map(lab))
print("EdAcc conversations by L1 tag:", ed[ed.engine == "Whisper"].l1.value_counts().to_dict())
bg = pd.read_csv(EDACC / "unpacked/edacc_v1.0/linguistic_background.csv", dtype=str, encoding="cp1252")
bg = bg.rename(columns={bg.columns[19]: "accent", bg.columns[12]: "l1"})
pat = re.compile(r"jamaica|nigeria|kenya|indonesia", re.I)
flag_conv = set(bg[bg.accent.fillna("").str.contains(pat) | bg.l1.fillna("").str.contains(pat)].CONVERSATION_ID)
print("conversations with a Jamaican/Nigerian/Kenyan/Indonesian speaker:", sorted(flag_conv))
ed = ed.assign(flag=ed.recording.str.replace(r"_P\d$", "", regex=True).isin(flag_conv))
for e in ["Qwen3", "Whisper", "Parakeet", "Nemotron", "Canary", "Granite"]:
    d = ed[ed.engine == e]
    r = boot_groups(d[d.l1 == "both L2"], d[d.l1 == "both L1"])
    r2 = boot_groups(d[d.flag], d[~d.flag])
    print(f"{e:9s} bothL2 {wer(d[d.l1=='both L2']):.2f} bothL1 {wer(d[d.l1=='both L1']):.2f} diff {fmt(r)}"
          f" | flagged {wer(d[d.flag]):.2f} ({d.flag.sum()}) vs rest {wer(d[~d.flag]):.2f}: {fmt(r2)}")
    OUT[f"edacc_L2_L1_{e}"] = (wer(d[d.l1 == 'both L2']), wer(d[d.l1 == 'both L1']), *r)
    OUT[f"edacc_flag_{e}"] = (wer(d[d.flag]), wer(d[~d.flag]), int(d.flag.sum()), *r2)
# spread across conversations: coefficient of variation per engine
for e in ["Qwen3", "Whisper", "Parakeet", "Nemotron"]:
    d = ed[ed.engine == e]
    x = 100 * d.errors / d.reference_words
    print(f"{e:9s} per-conversation WER sd {x.std():.2f}, mean {x.mean():.2f}, max/min {x.max():.1f}/{x.min():.1f}")

# ------------------------------------------------------------- deletions by engine (Heuser)
print("\n== Deletion share: Whisper vs each other engine (paired bootstrap over recordings)")
for c in ["scotus", "coraal", "earnings22", "edacc"]:
    d = rec[rec.corpus == c].pivot_table(index="recording", columns="engine", values=["dropped", "reference_words"])
    for e in ["Qwen3", "Parakeet", "Nemotron"]:
        r = boot_paired((d["dropped"]["Whisper"].to_numpy(), d["reference_words"]["Whisper"].to_numpy()),
                        (d["dropped"][e].to_numpy(), d["reference_words"][e].to_numpy()))
        OUT[f"del_{c}_Whisper_minus_{e}"] = r
        print(f"{c:11s} Whisper dropped - {e:9s} dropped: {fmt(r)}")

# ------------------------------------------------------------- Earnings-22 subset 10, two references
print("\n== Earnings-22 Subset 10: two human references")
s10 = pd.read_csv(FIND / "earnings22/subset10-two-references.csv")
print(s10.who.unique())
g = s10.groupby(["who", "reference", "rule"])[["errors", "ref_words"]].sum()
g["wer"] = (100 * g.errors / g.ref_words).round(2)
print(g.wer.unstack(["reference"]).to_string())
OUT["s10"] = g.wer.reset_index().to_dict("records")

# ------------------------------------------------------------- invented words (insertions in silence)
print("\n== Insertions in silence (findings/failures/invented/candidates.csv)")
cand = pd.read_csv(FIND / "failures/invented/candidates.csv")
counts = pd.read_csv(FIND / "failures/invented/counts.csv")
hours = counts.groupby(["corpus", "engine"]).hours.sum()


def words(t):
    return re.findall(r"[a-z']+", str(t).lower())


cand["lone_hm"] = cand.engine_wrote.map(lambda t: set(words(t)) <= {"hm"} and len(words(t)) > 0)
print("lone hm rows by corpus/engine:", cand[cand.lone_hm].groupby(["corpus", "engine"]).size().to_dict())
c2 = cand[~cand.lone_hm]
# reindex on every corpus x engine with hours, so a pair with no cases still counts its hours
# (fix 8 Dec 2026: Whisper on EdAcc now has none, and its 35.6 hours were being left out)
tab = c2.groupby(["corpus", "engine"]).size().rename("cases").to_frame().reindex(hours.index)
tab["phrase"] = c2[c2.subkind == "phrase"].groupby(["corpus", "engine"]).size()
tab["alone"] = c2[c2.shared_with.isna()].groupby(["corpus", "engine"]).size()
tab["all_incl_hm"] = cand.groupby(["corpus", "engine"]).size()
tab = tab.fillna(0).astype(int)
tab["hours"] = hours
tab["per_hour"] = (tab.cases / tab.hours).round(3)
tab["phrase_per_hour"] = (tab.phrase / tab.hours).round(3)
print(tab.to_string())
OUT["invented"] = tab.reset_index().to_dict("records")
tot = tab.groupby("engine")[["cases", "phrase", "alone", "hours"]].sum()
tot["per_hour"] = tot.cases / tot.hours
tot["phrase_per_hour"] = tot.phrase / tot.hours
print(tot)
OUT["invented_tot"] = tot.reset_index().to_dict("records")
# Koenecke's rate in the same unit: 1.4% of ~10 s segments -> per hour of segment audio
print("Koenecke 1.4%% of 10 s segments = %.1f per hour of audio if one per segment" % (0.014 * 360))

# by corpus, all engines: conversation sets vs court
byc = tab.groupby("corpus")[["cases", "hours"]].sum()
byc["per_engine_hour"] = byc.cases / byc.hours
print(byc)

# Cards fact-check, invented section
cards = pd.read_csv(FIND / "audit/cards.csv")
inv = cards[cards.section == "invented"]
print("invented cards verdicts:", inv.verdict.value_counts().to_dict(), "keep:", inv.keep.value_counts().to_dict())
OUT["invented_cards"] = inv.verdict.value_counts().to_dict()

# ------------------------------------------------------------- judged cases
a = pd.read_csv(FIND / "judge/answers-claude-sonnet-5-5-full-v1.csv")
a = a[(a.ask == "meaning") & (a.valid.astype(str) == "True")].drop_duplicates("case", keep="last")
got = a.answer.map(json.loads)
for k in ["meaning", "severity", "reference_doubt"]:
    a[k] = got.map(lambda d: d.get(k))
cases = pd.read_csv(FIND / "judge/full-v1.csv", dtype=str, keep_default_na=False)
cases = cases[cases.not_counted.str.strip() == ""]
j = cases.merge(a[["case", "meaning", "severity", "reference_doubt"]], on="case", how="inner")
own = j[j.source != "all-agree"].copy()
print("\njudged counted:", len(j), "own:", len(own))

# invented judged, lone hm out
iv = own[own.kind == "invented"].copy()
iv["lone_hm"] = iv.engine_wrote.map(lambda t: set(words(t)) <= {"hm"} and len(words(t)) > 0)
print("judged invented:", len(iv), "lone hm:", int(iv.lone_hm.sum()))
iv = iv[~iv.lone_hm]
print(iv.meaning.value_counts().to_dict())
print("severity:", iv.severity.value_counts().sort_index().to_dict())
iv["serious"] = iv.severity >= 3
iv["changed"] = iv.meaning.isin(["changed", "opposite"])
s = iv.groupby("engine").agg(n=("case", "size"), serious=("serious", "mean"), changed=("changed", "mean"))
print(s)
print("all engines: n=%d serious(sev>=3)=%.3f changed/opposite=%.3f sev>=2=%.3f" % (
    len(iv), iv.serious.mean(), iv.changed.mean(), (iv.severity >= 2).mean()))
# bootstrap over recordings for the serious share (all engines)
recs_iv = iv.groupby("recording").agg(k=("serious", "sum"), n=("serious", "size"))
i = rng.integers(0, len(recs_iv), (N, len(recs_iv)))
sh = recs_iv.k.to_numpy()[i].sum(1) / recs_iv.n.to_numpy()[i].sum(1)
print("serious share 95%% range %.3f-%.3f" % tuple(np.percentile(sh, [2.5, 97.5])))
recs_iv = iv.groupby("recording").agg(k=("changed", "sum"), n=("changed", "size"))
sh = recs_iv.k.to_numpy()[i].sum(1) / recs_iv.n.to_numpy()[i].sum(1)
print("changed share 95%% range %.3f-%.3f" % tuple(np.percentile(sh, [2.5, 97.5])))
OUT["invented_judged"] = dict(n=len(iv), serious=iv.serious.mean(), changed=iv.changed.mean(),
                              by_meaning=iv.meaning.value_counts().to_dict())

# ------------------------------------------------------------- WER vs meaning changes (Ellis)
print("\n== WER vs judged meaning changes")
mc = own[(own.kind == "meaning") & own.meaning.isin(["changed", "opposite"])]
cnt = mc.groupby(["recording", "engine"]).size().rename("mchg")
opp = own[own.meaning == "opposite"].groupby(["recording", "engine"]).size().rename("opp")
r2 = rec.set_index(["recording", "engine"]).join(cnt).join(opp).fillna({"mchg": 0, "opp": 0}).reset_index()
r2["wer"] = 100 * r2.errors / r2.reference_words
r2["mchg_per_10k"] = 1e4 * r2.mchg / r2.reference_words
for c in ["scotus", "coraal", "earnings22", "edacc"]:
    d = r2[(r2.corpus == c) & r2.engine.isin(ENG4)]
    rho = d[["wer", "mchg_per_10k"]].corr("spearman").iloc[0, 1]
    eng = d.groupby("engine").agg(err=("errors", "sum"), ref=("reference_words", "sum"), m=("mchg", "sum"), o=("opp", "sum"))
    eng["wer"] = 100 * eng.err / eng.ref
    eng["mchg_per_10k"] = 1e4 * eng.m / eng.ref
    eng["opp"] = eng.o
    print(f"{c}: Spearman(recording x engine WER, meaning changes per 10k words) = {rho:.2f} over {len(d)} rows")
    print(eng[["wer", "mchg_per_10k", "m", "opp"]].sort_values("wer").round(2).to_string())
    OUT[f"ellis_{c}"] = dict(rho=rho, engines=eng[["wer", "mchg_per_10k", "m", "opp"]].round(2).reset_index().to_dict("records"))
    # share of all errors that the judge called a meaning change
    print(f"   meaning changes per 100 errors: {100*eng.m.sum()/eng.err.sum():.2f}")

# Within each engine: does recording WER predict meaning-change rate? (avoid engine mix)
for c in ["scotus", "coraal", "earnings22", "edacc"]:
    rr = []
    for e in ENG4:
        d = r2[(r2.corpus == c) & (r2.engine == e)]
        rr.append(d[["wer", "mchg_per_10k"]].corr("spearman").iloc[0, 1])
    print(c, "within-engine Spearman:", dict(zip(ENG4, np.round(rr, 2))))
    OUT[f"ellis_within_{c}"] = dict(zip(ENG4, rr))

Path(r"C:/Users/noahc/AppData/Local/Temp/claude/7a7e27a7f0cce1d9/4e337cc9-12d1-448d-a4c4-61a6a8eef0cd/scratchpad/litcheck/out.json").write_text(
    json.dumps(OUT, default=float, indent=1))

# ------------------------------------------------------------- added 8 Dec 2026
# Kept at the end so the random draws above stay as they were. These replace checks that
# were made by hand on 14 Nov and typed straight into claims.csv.
print("\n== Added 8 Dec: exact figures for the CORAAL rows")
for e in ENG4:
    d = co[co.engine == e]
    m, f = d[d.sex == "m"], d[d.sex == "f"]
    print(f"{e:9s} WER {wer(d):.3f}  words right (100 - WER) {100 - wer(d):.3f}  "
          f"men/women - 1 = {100 * (wer(m) / wer(f) - 1):.1f}%")
print("\n== Added 8 Dec: EdAcc deletions, Whisper minus Canary and Granite (paired bootstrap)")
d = rec[rec.corpus == "edacc"].pivot_table(index="recording", columns="engine", values=["dropped", "reference_words"])
for e in ["Canary", "Granite"]:
    r = boot_paired((d["dropped"]["Whisper"].to_numpy(), d["reference_words"]["Whisper"].to_numpy()),
                    (d["dropped"][e].to_numpy(), d["reference_words"][e].to_numpy()))
    print(f"edacc       Whisper dropped - {e:9s} dropped: {fmt(r)}")
