"""Extra checks: pauses vs insertions in silence (CORAAL), severity of phrase-length
insertions, and WER rank vs meaning-change rank with bootstrap ranges.

Since 8 Dec 2026 the pause split is also given per hour of non-speech time (time inside the
transcript not covered by a reference turn), as a control for the built-in opportunity effect."""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(r"C:/Users/noahc/code/Fall-2026/asr-capstone")
FIND = ROOT / "findings"
rng = np.random.default_rng(7)
N = 4000


def words(t):
    return re.findall(r"[a-z']+", str(t).lower())


# --- non-speech share per CORAAL recording, from the timed reference
recs = [json.loads(l) for l in open(r"D:/asr-corpora/coraal/recordings.jsonl")]
rows = []
for r in recs:
    t = pd.read_csv(r["extra"]["transcript"], sep="\t", dtype=str, quoting=3)
    t["s"] = pd.to_numeric(t.StTime, errors="coerce")
    t["e"] = pd.to_numeric(t.EnTime, errors="coerce")
    t = t.dropna(subset=["s", "e"])
    speech = t[~t.Content.fillna("").str.match(r"^\s*\(pause [\d.]+\)\s*$")].sort_values("s")
    # union of speech intervals
    tot, cur_s, cur_e = 0.0, None, None
    for s, e in zip(speech.s, speech.e):
        if cur_e is None or s > cur_e:
            if cur_e is not None:
                tot += cur_e - cur_s
            cur_s, cur_e = s, e
        else:
            cur_e = max(cur_e, e)
    if cur_e is not None:
        tot += cur_e - cur_s
    span = t.e.max() - t.s.min()
    # gap_hours: time inside the transcript's span not covered by a reference speech turn,
    # the only time where the silence test can fire (added 8 Dec 2026 for the control below)
    rows.append(dict(recording=r["id"], hours=r["duration"] / 3600, nonspeech=1 - tot / span,
                     gap_hours=(span - tot) / 3600))
ns = pd.DataFrame(rows)
print("CORAAL non-speech share (reference turns): median %.3f, IQR %.3f-%.3f" % (
    ns.nonspeech.median(), ns.nonspeech.quantile(.25), ns.nonspeech.quantile(.75)))

cand = pd.read_csv(FIND / "failures/invented/candidates.csv")
cand["lone_hm"] = cand.engine_wrote.map(lambda t: set(words(t)) <= {"hm"} and len(words(t)) > 0)
c = cand[(cand.corpus == "coraal") & ~cand.lone_hm]
out = {}
for eng in [None, "Nemotron", "Parakeet", "Qwen3", "Whisper"]:
    cc = c if eng is None else c[c.engine == eng]
    k = cc.groupby("recording").size().rename("k")
    d = ns.set_index("recording").join(k).fillna({"k": 0})
    d["rate"] = d.k / d.hours
    rho = d[["nonspeech", "rate"]].corr("spearman").iloc[0, 1]
    hi = d[d.nonspeech >= d.nonspeech.median()]
    lo = d[d.nonspeech < d.nonspeech.median()]
    # bootstrap the difference in pooled rate (per hour) between the halves
    ih = rng.integers(0, len(hi), (N, len(hi)))
    il = rng.integers(0, len(lo), (N, len(lo)))
    diff = hi.k.to_numpy()[ih].sum(1) / hi.hours.to_numpy()[ih].sum(1) - lo.k.to_numpy()[il].sum(1) / lo.hours.to_numpy()[il].sum(1)
    ratio_pt = (hi.k.sum() / hi.hours.sum()) / max(lo.k.sum() / lo.hours.sum(), 1e-9)
    print(f"{eng or 'all four'}: Spearman {rho:.2f}; more-pause half {hi.k.sum()/hi.hours.sum():.3f}/h "
          f"vs less-pause half {lo.k.sum()/lo.hours.sum():.3f}/h (x{ratio_pt:.2f}); diff 95% range "
          f"{np.percentile(diff, 2.5):+.3f} to {np.percentile(diff, 97.5):+.3f}")
    out[eng or "all"] = dict(rho=rho, hi=hi.k.sum() / hi.hours.sum(), lo=lo.k.sum() / lo.hours.sum(),
                             lo95=np.percentile(diff, 2.5), hi95=np.percentile(diff, 97.5))
    # Control (8 Dec 2026): the same split, but per hour of time NOT covered by a reference
    # turn, so that more gaps do not give the test more room by construction. Same resamples.
    g_hi, g_lo = hi.k.sum() / hi.gap_hours.sum(), lo.k.sum() / lo.gap_hours.sum()
    gdiff = hi.k.to_numpy()[ih].sum(1) / hi.gap_hours.to_numpy()[ih].sum(1) - lo.k.to_numpy()[il].sum(1) / lo.gap_hours.to_numpy()[il].sum(1)
    print(f"   per non-speech hour: more-pause half {g_hi:.3f}/h vs less-pause half {g_lo:.3f}/h "
          f"(x{g_hi / max(g_lo, 1e-9):.2f}); diff 95% range {np.percentile(gdiff, 2.5):+.3f} to "
          f"{np.percentile(gdiff, 97.5):+.3f} (non-speech hours {hi.gap_hours.sum():.1f} vs {lo.gap_hours.sum():.1f})")
    out[eng or "all"].update(g_hi=g_hi, g_lo=g_lo, g_lo95=np.percentile(gdiff, 2.5), g_hi95=np.percentile(gdiff, 97.5))
print("median non-speech share in halves: %.3f vs %.3f" % (
    ns[ns.nonspeech >= ns.nonspeech.median()].nonspeech.mean(), ns[ns.nonspeech < ns.nonspeech.median()].nonspeech.mean()))
# how quiet the flagged spans are, by data set (added 8 Dec 2026; the claims cite CORAAL vs Court)
print("median dB below the recording of the flagged spans:",
      cand[~cand.lone_hm].groupby("corpus").level_vs_recording_db.median().to_dict())

# --- judged insertions in silence: phrase-length only
a = pd.read_csv(FIND / "judge/answers-claude-sonnet-5-5-full-v1.csv")
a = a[(a.ask == "meaning") & (a.valid.astype(str) == "True")].drop_duplicates("case", keep="last")
got = a.answer.map(json.loads)
for k in ["meaning", "severity", "reference_doubt"]:
    a[k] = got.map(lambda d: d.get(k))
cases = pd.read_csv(FIND / "judge/full-v1.csv", dtype=str, keep_default_na=False)
cases = cases[cases.not_counted.str.strip() == ""]
j = cases.merge(a[["case", "meaning", "severity", "reference_doubt"]], on="case", how="inner")
own = j[j.source != "all-agree"].copy()
iv = own[own.kind == "invented"].copy()
iv = iv[~iv.engine_wrote.map(lambda t: set(words(t)) <= {"hm"} and len(words(t)) > 0)]
ph = iv[iv.subkind == "phrase"]
print("\nphrase-length insertions judged:", len(ph), ph.meaning.value_counts().to_dict(),
      "severity", ph.severity.value_counts().sort_index().to_dict())
print("severity>=2 share %.3f, >=3 share %.3f" % ((ph.severity >= 2).mean(), (ph.severity >= 3).mean()))
print("reference_doubt on invented:", iv.reference_doubt.value_counts().to_dict())
print(ph.sort_values("severity", ascending=False)[["corpus", "engine", "engine_wrote", "severity", "meaning"]].head(12).to_string())

# --- WER vs meaning-change rank with bootstrap, paired over recordings
rec = pd.read_csv(ROOT / "site/data/recordings.csv")
rec["errors"] = rec.substituted + rec.dropped + rec.added
mc = own[(own.kind == "meaning") & own.meaning.isin(["changed", "opposite"])]
cnt = mc.groupby(["recording", "engine"]).size().rename("m")
r2 = rec.set_index(["recording", "engine"]).join(cnt).fillna({"m": 0}).reset_index()


def paired(corpus, e1, e2, col):
    d = r2[r2.corpus == corpus].pivot_table(index="recording", columns="engine", values=[col, "reference_words"])
    x, rx = d[col][e1].to_numpy(), d["reference_words"][e1].to_numpy()
    y, ry = d[col][e2].to_numpy(), d["reference_words"][e2].to_numpy()
    i = rng.integers(0, len(x), (N, len(x)))
    scale = 100 if col == "errors" else 1e4
    diff = scale * (x[i].sum(1) / rx[i].sum(1) - y[i].sum(1) / ry[i].sum(1))
    pt = scale * (x.sum() / rx.sum() - y.sum() / ry.sum())
    return pt, np.percentile(diff, 2.5), np.percentile(diff, 97.5)


print()
for corpus, e1, e2 in [("scotus", "Nemotron", "Qwen3"), ("earnings22", "Nemotron", "Qwen3"),
                       ("earnings22", "Parakeet", "Whisper"), ("scotus", "Parakeet", "Whisper"),
                       ("coraal", "Parakeet", "Whisper"), ("edacc", "Parakeet", "Whisper"),
                       ("scotus", "Parakeet", "Qwen3"), ("coraal", "Nemotron", "Whisper")]:
    w = paired(corpus, e1, e2, "errors")
    m = paired(corpus, e1, e2, "m")
    print(f"{corpus:11s} {e1}-{e2}: WER {w[0]:+.2f} ({w[1]:+.2f} to {w[2]:+.2f}); meaning changes per 10k words "
          f"{m[0]:+.2f} ({m[1]:+.2f} to {m[2]:+.2f})")
