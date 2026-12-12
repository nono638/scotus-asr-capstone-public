"""Overnight audit, 10-11 Dec 2026, items 4 and 5: recompute the paper's figures from the CSVs.

The question: do the figures for hypotheses 10 to 13, the reporting-firm result and the
Supreme Court reversal counts (126 / 92 / 87 / 81) come out of the files under findings/?

Item 4
  legal terms   plain error rates behind the odds ratio of 10.0, per engine and per word of the
                list (needs the word table on D:, 5090 laptop only; skipped if it is not there)
  hypothesis 10 the proofreading flag: work, catch, what is left, and how often a flagged slot
                holds an error, from findings/combine/recordings-<half>.csv
  hypothesis 12 the case word list, from findings/combine/wordlist-<half>.csv
  hypothesis 13 speed bands, all words and calm words, as ratios, from findings/speed-bands/
  firms         words the record lacks per 100,000, OT2016 against OT2017, from
                findings/only-one-right/scripts/an8_ot2016_per_recording.csv
Item 5
  reversals     Sonnet's "opposite" label on each engine's own cases, from findings/judge/
                full-v1.csv and answers-claude-sonnet-5-5-full-v1.csv, against the
                judged_opposite column of findings/recordings.csv; the paired sign-flip test

Run from asr-capstone:

    ..\\.venv\\Scripts\\python.exe tools\\audit_overnight_terms_negation.py

Prints everything, and writes five small tables into findings/overnight-audit/:
04-legal-term-rates.csv, 04-legal-term-by-word.csv, 04-legal-term-by-frequency.csv,
04-speed-ratios.csv,
05-reversals-recount.csv. It reads the judges' answers in totals only and changes no
existing file.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
F = ROOT / "findings"
OUT = F / "overnight-audit"
WORD_TABLE = Path("D:/scotus-corpus/word-tables/four-engines-all-four.csv.gz")
ENGINES = ["Qwen3", "Whisper", "Parakeet", "Nemotron"]
rng = np.random.default_rng(1211)


def head(title: str) -> None:
    print(f"\n{'=' * 8} {title}")


# ------------------------------------------------------------------ legal terms

def legal_terms() -> None:
    head("Legal terms (hypothesis 11): the plain rates behind the odds ratio")
    if not WORD_TABLE.exists():
        print("  word table not on this machine; skipped")
        return
    t = pd.read_csv(WORD_TABLE, dtype={"recording": str})
    ok = [f"ok_{e}" for e in ENGINES]
    print(f"  {len(t):,} record words, {t.recording.nunique()} arguments")
    rows = []
    for wt in ["legal", "content", "name", "function", "number"]:
        s = t[t.word_type == wt]
        row = {"word_type": wt, "words": len(s), "arguments": s.recording.nunique()}
        for e in ENGINES:
            row[f"wrong_pct_{e}"] = round(100 * (1 - s[f"ok_{e}"].mean()), 2)
        row["wrong_pct_pooled"] = round(100 * (1 - s[ok].to_numpy().mean()), 2)
        rows.append(row)
    r = pd.DataFrame(rows).set_index("word_type")
    print(r.to_string())
    base = r.loc["content"]
    leg = r.loc["legal"]
    ratio_rows = []
    for col in [f"wrong_pct_{e}" for e in ENGINES] + ["wrong_pct_pooled"]:
        p1, p0 = leg[col] / 100, base[col] / 100
        ratio_rows.append({"engine": col.replace("wrong_pct_", ""), "legal_pct": leg[col], "content_pct": base[col],
                           "times_as_often": round(p1 / p0, 2),
                           "plain_odds_ratio": round((p1 / (1 - p1)) / (p0 / (1 - p0)), 2)})
    rr = pd.DataFrame(ratio_rows)
    print(rr.to_string(index=False))
    rr.to_csv(OUT / "04-legal-term-rates.csv", index=False)

    L = t[t.word_type == "legal"]
    g = L.groupby("token")[ok].agg(lambda s: round(100 * (1 - s.mean()), 1))
    g.columns = [c.replace("ok_", "wrong_pct_") for c in g.columns]
    g.insert(0, "arguments", L.groupby("token").recording.nunique())
    g.insert(0, "words", L.token.value_counts())
    g = g.sort_values("words", ascending=False)
    g.to_csv(OUT / "04-legal-term-by-word.csv")
    print(f"  the list's words that occur: {len(g)}; the five commonest hold "
          f"{100 * g.words.head(5).sum() / g.words.sum():.0f}% of the legal words")
    pooled = L.assign(wrong=4 - L[ok].sum(axis=1)).groupby("token").wrong.sum() / (4 * L.token.value_counts())
    print(f"  pooled wrong share by word of the list: median {100 * pooled.median():.1f}%, "
          f"{(pooled < 0.0295).sum()} of {len(pooled)} words below the content-word rate of 2.95%")
    # How sure is the ratio if the list's words, not the recordings, are what is resampled?
    words = L.token.value_counts()
    wrong = L.assign(wrong=4 - L[ok].sum(axis=1)).groupby("token").wrong.sum().reindex(words.index)
    w, x = words.to_numpy(), wrong.to_numpy()
    i = rng.integers(0, len(w), size=(5000, len(w)))
    boot = (x[i].sum(axis=1) / (4 * w[i].sum(axis=1))) / (base["wrong_pct_pooled"] / 100)
    print(f"  pooled 'times as often', resampling the list's {len(w)} words: "
          f"{np.percentile(boot, 2.5):.1f} to {np.percentile(boot, 97.5):.1f}")
    # Is it "legal", or just "rare"? Content words as rare as the list's words, bin by bin.
    t["times_said"] = t.groupby("token").token.transform("size")
    edges = [0, 1, 5, 20, 100, 700, np.inf]
    labels = ["1", "2-5", "6-20", "21-100", "101-700", "over 700"]
    t["how_common"] = pd.cut(t.times_said, edges, labels=labels)
    t["wrong4"] = 4 - t[ok].sum(axis=1)
    fr = []
    for b in labels:
        row = {"times_the_word_occurs": b}
        for wt in ["legal", "content"]:
            s = t[(t.word_type == wt) & (t.how_common == b)]
            row[f"{wt}_words"] = len(s)
            row[f"{wt}_wrong_pct"] = round(100 * s.wrong4.sum() / (4 * len(s)), 2) if len(s) else None
        fr.append(row)
    fr = pd.DataFrame(fr)
    print(fr.to_string(index=False))
    fr.to_csv(OUT / "04-legal-term-by-frequency.csv", index=False)
    have = fr[fr.legal_words > 0]
    matched = (have.legal_words * have.content_wrong_pct).sum() / have.legal_words.sum()
    print(f"  content words as rare as the legal ones would be wrong {matched:.2f}% of the time; "
          f"legal {leg['wrong_pct_pooled']}%: {leg['wrong_pct_pooled'] / matched:.2f} times as often")
    cases = {"printz", "chevron", "auer", "cronic", "schor"}
    c = L[L.token.isin(cases)]
    rest = L[~L.token.isin(cases)]
    print(f"  the five case names: {len(c)} words, pooled wrong {100 * (1 - c[ok].to_numpy().mean()):.1f}%; "
          f"the rest: {len(rest)} words, {100 * (1 - rest[ok].to_numpy().mean()):.1f}%")


# ------------------------------------------------------------------ hypothesis 10

def h10() -> None:
    head("Hypothesis 10: the proofreading flag (Supreme Court)")
    for half in ["explore", "confirm", "ot2018"]:
        r = pd.read_csv(F / "combine" / f"recordings-{half}.csv", dtype={"recording": str})
        r = r[r.corpus == "scotus"]
        n, err = r.qwen3_words.sum(), r.errors.sum()
        for flag in ["any", "two"]:
            f, g, c = r[f"flag_{flag}"].sum(), r[f"gaps_{flag}"].sum(), r[f"caught_{flag}"].sum()
            print(f"  {half:8s} flag {flag}: {len(r)} arguments; words flagged {100 * f / n:.2f}% "
                  f"(with gaps {100 * (f + g) / n:.2f}%); errors caught {100 * c / err:.1f}% ({c:,} of {err:,}); "
                  f"left {100 * (err - c) / (n - f):.2f} per 100; all {100 * err / n:.2f}; "
                  f"errors per flagged slot {c / (f + g):.2f}")
    r = pd.read_csv(F / "combine" / "recordings-confirm.csv", dtype={"recording": str})
    for corpus, d in r.groupby("corpus"):
        print(f"  confirm {corpus}: flag any marks {100 * d.flag_any.sum() / d.qwen3_words.sum():.1f}%, "
              f"holds {100 * d.caught_any.sum() / d.errors.sum():.1f}%")


# ------------------------------------------------------------------ hypothesis 12

def h12() -> None:
    head("Hypothesis 12: one mistake repeated (Supreme Court unless said)")
    for half in ["explore", "confirm", "ot2018"]:
        w = pd.read_csv(F / "combine" / f"wordlist-{half}.csv", dtype={"recording": str})
        s = w[w.corpus == "scotus"]
        for e in ENGINES:
            m = s[s.engine == e]
            nm, ot = m[m.name], m[~m.name]
            print(f"  {half:8s} {e:9s} wrong words {m.swaps.sum():6,}  repeated {100 * m.repeated.sum() / m.swaps.sum():.1f}%"
                  f"  names {100 * nm.repeated.sum() / max(nm.swaps.sum(), 1):.0f}% of {nm.swaps.sum():,}"
                  f"  other {100 * ot.repeated.sum() / max(ot.swaps.sum(), 1):.0f}% of {ot.swaps.sum():,}")
        if half == "confirm":
            for corpus in ["coraal", "earnings22", "edacc"]:
                m = w[(w.corpus == corpus) & (w.engine == "Qwen3")]
                print(f"  confirm  Qwen3 on {corpus}: {100 * m.repeated.sum() / m.swaps.sum():.1f}%")
    p = pd.read_csv(F / "combine" / "pairs-confirm.csv", dtype={"recording": str}, keep_default_na=False)
    p = p[p.corpus == "scotus"]
    print("  top pairs:", p.sort_values("times", ascending=False).head(4)[["record", "written", "times"]].values.tolist())
    r = pd.read_csv(F / "combine" / "recordings-confirm.csv", dtype={"recording": str})
    r = r[r.corpus == "scotus"]
    w = pd.read_csv(F / "combine" / "wordlist-confirm.csv", dtype={"recording": str})
    q = w[(w.corpus == "scotus") & (w.engine == "Qwen3")]
    print(f"  as a share of all Qwen3's errors on the confirm half: repeated {q.repeated.sum():,} of "
          f"{r.errors.sum():,} = {100 * q.repeated.sum() / r.errors.sum():.1f}%")


# ------------------------------------------------------------------ hypothesis 13

def h13() -> None:
    head("Hypothesis 13: speed bands")
    c = pd.read_csv(F / "speed-bands" / "counts.csv", dtype={"recording": str})
    bands = ["under 180", "180-200", "200-225", "225-260", "260 and over"]
    g = c.groupby("band").sum(numeric_only=True).reindex(bands)
    print(f"  words in the bands: {int(g.words.sum()):,} (the word table has 3,272,196)")
    print("  share of words:", (100 * g.words / g.words.sum()).round(1).to_dict())
    print("  share calm:", (100 * g.calm / g.words).round(0).to_dict())
    rows = []
    for e in ENGINES:
        allr = 100 * g[f"wrong_{e}"] / g.words
        calm = 100 * g[f"calmwrong_{e}"] / g.calm
        rows.append({"engine": e, "all_under_180": round(allr.iloc[0], 2), "all_260_plus": round(allr.iloc[-1], 2),
                     "all_ratio": round(allr.iloc[-1] / allr.iloc[0], 2),
                     "calm_under_180": round(calm.iloc[0], 2), "calm_260_plus": round(calm.iloc[-1], 2),
                     "calm_ratio": round(calm.iloc[-1] / calm.iloc[0], 2)})
    r = pd.DataFrame(rows)
    print(r.to_string(index=False))
    r.to_csv(OUT / "04-speed-ratios.csv", index=False)


# ------------------------------------------------------------------ firms

def firms() -> None:
    head("Reporting firms: places where all three engines wrote the same words the record lacks")
    t = pd.read_csv(F / "only-one-right" / "scripts" / "an8_ot2016_per_recording.csv", dtype={"rec": str})
    firm = {"OT2010": "Alderson", "OT2016": "Alderson", "OT2017": "Heritage", "OT2021": "Heritage", "OT2025": "Heritage"}
    for term, d in t.groupby("term"):
        per = 1e5 * d.om / d.w
        print(f"  {term} {firm[term]:8s} {len(d)} arguments, {d.w.sum():,} words: {d.om.sum():,} places, "
              f"{1e5 * d.om.sum() / d.w.sum():.1f} per 100,000 (per argument: median {per.median():.0f}, "
              f"{per.min():.0f} to {per.max():.0f}); swaps {1e5 * d.sw.sum() / d.w.sum():.1f}")
    a, h = t[t.term == "OT2016"], t[t.term == "OT2017"]
    obs = (a.om.sum() / a.w.sum()) / (h.om.sum() / h.w.sum())
    both = pd.concat([a, h], ignore_index=True)
    n = len(a)
    more = 0
    for _ in range(20000):
        i = rng.permutation(len(both))
        x, y = both.iloc[i[:n]], both.iloc[i[n:]]
        more += abs(np.log((x.om.sum() / x.w.sum()) / (y.om.sum() / y.w.sum()))) >= abs(np.log(obs))
    ra = (1e5 * a.om / a.w).to_numpy()
    rh = (1e5 * h.om / h.w).to_numpy()
    print(f"  OT2016 over OT2017: {obs:.2f} times; shuffling the term label over the {len(both)} arguments, "
          f"p = {(more + 1) / 20001:.5f}; OT2016 arguments above OT2017's highest: {(ra > rh.max()).sum()} of {len(ra)}; "
          f"above OT2017's median: {(ra > np.median(rh)).sum()}")
    f = pd.read_csv(F / "scotus-transcript-firms.csv")
    print("  firm by term in scotus-transcript-firms.csv:")
    print(pd.crosstab(f.term, f.firm).to_string())


# ------------------------------------------------------------------ reversals

def sonnet_meaning() -> pd.DataFrame:
    a = pd.read_csv(F / "judge" / "answers-claude-sonnet-5-5-full-v1.csv", dtype=str, keep_default_na=False,
                    usecols=["case", "ask", "answer", "valid"])
    a = a[(a.ask == "meaning") & (a.valid == "True")]
    rows = []
    for c, x in zip(a.case, a.answer):
        try:
            j = json.loads(x)
        except json.JSONDecodeError:
            continue
        rows.append({"case": c, "meaning": j.get("meaning", ""), "severity": str(j.get("severity", "")),
                     "doubt": j.get("reference_doubt", "")})
    return pd.DataFrame(rows).drop_duplicates("case", keep="last")


def qwen_meaning() -> pd.DataFrame:
    path = F / "judge" / "answers-qwen3.8-27b-full-v1.csv"
    a = pd.read_csv(path, dtype=str, keep_default_na=False, usecols=["case", "ask", "answer", "valid"])
    a = a[(a.ask == "meaning") & (a.valid == "True")]
    rows = []
    for c, x in zip(a.case, a.answer):
        try:
            rows.append({"case": c, "qwen": json.loads(x).get("meaning", "")})
        except json.JSONDecodeError:
            pass
    return pd.DataFrame(rows).drop_duplicates("case", keep="last")


def reversals() -> None:
    head("Reversals: Sonnet's 'opposite' on each engine's own cases")
    full = pd.read_csv(F / "judge" / "full-v1.csv", dtype=str, keep_default_na=False)
    t = full.merge(sonnet_meaning(), on="case", how="left").merge(qwen_meaning(), on="case", how="left")
    print(f"  cases in full-v1.csv: {len(t):,}; with a Sonnet meaning: {t.meaning.notna().sum():,}")
    print("  not_counted:", t.not_counted.value_counts().head(8).to_dict())
    print("  source:", t.source.value_counts().to_dict())
    live = t[t.not_counted == ""]
    own = live[live.source != "all-agree"]
    rec = pd.read_csv(F / "recordings.csv", dtype={"recording": str})
    names = {"scotus": "Supreme Court", "coraal": "CORAAL", "earnings22": "Earnings-22", "edacc": "EdAcc"}
    rows = []
    for corpus in names:
        o = own[own.corpus == corpus]
        r = rec[rec.corpus == corpus]
        for e in ENGINES:
            mine = o[o.engine == e]
            opp = mine[mine.meaning == "opposite"]
            re_ = r[r.engine == e]
            hours = re_.minutes.sum() / 60
            errors = int(re_.substituted.sum() + re_.dropped.sum() + re_.added.sum())
            neg = mine[mine.subkind == "negation"]
            rows.append({
                "data_set": names[corpus], "engine": e, "recordings": re_.recording.nunique(),
                "hours": round(hours, 1), "record_words": int(re_.reference_words.sum()), "errors": errors,
                "own_cases": len(mine), "own_cases_unjudged": int(mine.meaning.isna().sum()),
                "negation_candidates": len(neg),
                "opposite": len(opp), "recordings_csv_judged_opposite": int(re_.judged_opposite.sum()),
                "opposite_from_negation_rule": int((opp.subkind == "negation").sum()),
                "opposite_other_rules": int((opp.subkind != "negation").sum()),
                "opposite_severity_3_4": int(opp.severity.isin(["3", "4"]).sum()),
                "opposite_qwen_judge_agrees": int((opp.qwen == "opposite").sum()),
                "opposite_qwen_judged": int(opp.qwen.notna().sum()),
                "opposite_sonnet_doubts_record_yes": int((opp.doubt == "yes").sum()),
                "per_hour": round(len(opp) / hours, 3),
                "per_million_words": round(1e6 * len(opp) / re_.reference_words.sum(), 1),
                "per_10000_errors": round(1e4 * len(opp) / errors, 1),
                "share_of_negation_candidates_opposite": round((neg.meaning == "opposite").mean(), 3) if len(neg) else None,
            })
    R = pd.DataFrame(rows)
    R.to_csv(OUT / "05-reversals-recount.csv", index=False)
    print(R[R.data_set == "Supreme Court"].T.to_string())
    print(R[["data_set", "engine", "opposite", "recordings_csv_judged_opposite", "per_hour"]].to_string(index=False))

    sc = live[live.corpus == "scotus"]
    aa = sc[sc.source == "all-agree"]
    print(f"  Supreme Court all-agree spots (every engine wrote the same against the record; in no engine's count): "
          f"{len(aa):,}, of which Sonnet says opposite: {(aa.meaning == 'opposite').sum()}")
    o = own[(own.corpus == "scotus") & (own.meaning == "opposite")]
    print("  Supreme Court opposites by kind/subkind:", o.groupby(["kind", "subkind"]).size().to_dict())
    print("  by term and engine:")
    print(o.groupby(["part", "engine"]).size().unstack("engine").reindex(columns=ENGINES).fillna(0).astype(int).to_string())
    spot = o.groupby(["recording", "start"]).engine.nunique()
    print(f"  distinct places (recording, start time): {len(spot)}; with one engine {int((spot == 1).sum())}, "
          f"two {int((spot == 2).sum())}, three {int((spot == 3).sum())}")
    dropped = t[(t.not_counted != "") & (t.corpus == "scotus") & (t.meaning == "opposite") & (t.source != "all-agree")]
    print("  Supreme Court opposites among cases no longer counted:", dropped.groupby(["engine", "not_counted"]).size().to_dict())

    args = sorted(rec[rec.corpus == "scotus"].recording.unique())
    order = ["Parakeet", "Qwen3", "Nemotron", "Whisper"]
    X = o.groupby(["recording", "engine"]).size().unstack("engine").reindex(index=args, columns=order).fillna(0).astype(int)
    print("  totals:", X.sum().to_dict(), "arguments:", len(X), " arguments with none for any engine:",
          int((X.sum(axis=1) == 0).sum()))
    ps = []
    for a, b in itertools.combinations(order, 2):
        d = (X[a] - X[b]).to_numpy()
        null = (rng.choice([-1, 1], size=(20000, len(d))) * d).sum(axis=1)
        p = (np.sum(np.abs(null) >= abs(d.sum())) + 1) / 20001
        ps.append((a, b, int(X[a].sum()), int(X[b].sum()), p))
    p = np.array([x[4] for x in ps])
    adj = np.empty_like(p)
    run = 0.0
    for k, i in enumerate(np.argsort(p)):
        run = max(run, min(1.0, (len(p) - k) * p[i]))
        adj[i] = run
    for (a, b, na, nb, pv), h in zip(ps, adj):
        print(f"    {a} vs {b}: {na} vs {nb}, ratio {na / nb:.2f}, sign-flip p {pv:.4f}, Holm {h:.4f}")
    # the same comparison per 10,000 of each engine's own errors
    r = rec[rec.corpus == "scotus"]
    err = (r.substituted + r.dropped + r.added).groupby(r.engine).sum()
    print("  per 10,000 of the engine's own errors:", {e: round(1e4 * X[e].sum() / err[e], 1) for e in order})


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    legal_terms()
    h10()
    h12()
    h13()
    firms()
    reversals()
    return 0


if __name__ == "__main__":
    sys.exit(main())
