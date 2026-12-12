"""Overnight audit, 10-11 Dec 2026, items 2 and 3: the record against the engines.

The question
------------
Do three sets of figures in the hypothesis notes and the technical record match the CSVs
under findings/, and what exactly do they count?

  item 2   hypothesis 4, sound-alike words: "record 4.8, average engine 11.6 wrong picks per
           100,000 words" on the Supreme Court, and the reversal on the other data sets.
  item 3   hypothesis 2, the slip share "4.7% vs 6.2%"; hypotheses 8, 9, 9b and 14 (several
           engines combined, scored against the record).

It only reads. It reads findings/human-value/, findings/error-kinds/,
findings/error-kinds-by-engine/, findings/combine/ and (for one total) findings/whose-error/.
It does not open the line-ups, so it cannot say what the 8 Dec repair of Nemotron's transcripts
would change; it reports the figures as the saved CSVs have them.

How to run it (processor only, about a minute):

    .venv/Scripts/python.exe asr-capstone/tools/audit_overnight_record_vs_engines.py

What it writes (new files only, all under findings/overnight-audit/):

    02-soundalike-recomputed.csv    hypothesis 4 per data set: counts, words, pooled rates,
                                    mean and median of per-recording rates, per engine
    02-soundalike-judge-answers.csv the judge's answers per data set (picked the record's word,
                                    picked the other word, same word, cannot tell)
    02-soundalike-top-pairs.csv     the commonest pairs behind each side's wrong picks
    02-soundalike-controls.csv      the judge's known-answer controls per data set
    02-soundalike-detection.csv     at the spots, how many engines wrote which word
    02-soundalike-sensitivity.csv   hypothesis 4 with spelling variants, capitalised engine
                                    words and Parakeet left out (a check, not a new test)
    03-slip-share-recomputed.csv    hypothesis 2: slips over spots, per side and per engine
    03-combine-recomputed.csv       hypotheses 8 and 14: pooled errors per 100 words per set
    03-h9-recomputed.csv            hypotheses 9 and 9b: how far off the line and the average are
and prints the same to the screen.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import human_value_tests as hvt  # noqa: E402  (reads findings/human-value/ only)

F = HERE.parent / "findings"
OUT = F / "overnight-audit"
NAMES = hvt.NAMES
pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 200)


def say(title: str, table=None) -> None:
    print(f"\n=== {title}")
    if table is not None:
        print(table.to_string())


# ---------------------------------------------------------------- item 2: hypothesis 4

def h4() -> None:
    saved = pd.read_csv(F / "human-value" / "result-h4.csv").set_index("data set")
    again = hvt.h4("confirm")
    say("H4, result-h4.csv against a fresh run of human_value_tests.h4('confirm')")
    both = pd.DataFrame({"saved record": saved["record"], "again record": again["record"],
                         "saved engines": saved["average engine"], "again engines": again["average engine"],
                         "saved p": saved["p"], "again p": again["p"]})
    print(both.round(4).to_string())
    say("H4, each pair once per recording", hvt.h4("confirm", once_per_recording=True)[
        ["record", "average engine", "ratio", "p"]].round(3))
    say("H4, without the data set's commonest pair", hvt.h4("confirm", without_top_pair=True)[
        ["record", "average engine", "ratio", "p"]].round(3))

    spots, w = hvt.h4_spots("confirm"), hvt.words("confirm")
    all_spots = pd.read_csv(F / "human-value" / "soundalike-confirm.csv", keep_default_na=False,
                            dtype={"recording": str})
    rows, answers, pairs, detect = [], [], [], []
    for c in hvt.CORPORA:
        s = spots[spots.corpus == c]
        wrong = hvt.h4_wrong(s)
        counts, ww = hvt.per_recording(wrong, w, c)
        eng = [k for k in counts.columns if k != "record"]
        rate = counts.div(ww, axis=0) * 1e5
        pooled = counts.sum() / ww.sum() * 1e5
        row = {"data set": NAMES[c], "recordings": len(ww), "record words": int(ww.sum()),
               "spots found": int((all_spots.corpus == c).sum()),
               "of them names, left out": int(((all_spots.corpus == c) & all_spots.name).sum()),
               "judged": len(s),
               "record wrong picks (count)": int(counts["record"].sum()),
               "record, pooled": pooled["record"],
               "record, mean of recordings": rate["record"].mean(),
               "record, median of recordings": rate["record"].median(),
               "engines, mean of the engines' pooled rates": pooled[eng].mean(),
               "engines, median of the engines' pooled rates": pooled[eng].median(),
               "engines, sum over engines": pooled[eng].sum(),
               "engines, mean of recordings": rate[eng].mean(axis=1).mean(),
               "engines, median of recordings": rate[eng].mean(axis=1).median(),
               "recordings where the record has none": int((counts["record"] == 0).sum()),
               "recordings where the record is lower": int((rate["record"] < rate[eng].mean(axis=1)).sum()),
               "recordings where the record is higher": int((rate["record"] > rate[eng].mean(axis=1)).sum())}
        for e in eng:
            row[f"{e} wrong picks (count)"] = int(counts[e].sum())
            row[f"{e}, pooled"] = pooled[e]
        rows.append(row)

        picked_record = (s.picked == s.record_word)
        picked_other = (s.picked == s.other_word)
        answers.append({"data set": NAMES[c], "judged": len(s),
                        "picked the record's word": int(picked_record.sum()),
                        "picked the other word": int(picked_other.sum()),
                        "same word": int((s.answer == "same_word").sum()),
                        "cannot tell": int((s.answer == "cannot_tell").sum()),
                        "other word, share of decided": picked_other.sum() / max(1, (picked_record | picked_other).sum())})

        for side, g in wrong.groupby("side"):
            top = g.groupby(["record_word", "other_word"]).size().sort_values(ascending=False).head(8)
            for (a, b), k in top.items():
                pairs.append({"data set": NAMES[c], "side charged": side, "record wrote": a,
                              "other word": b, "wrong picks": int(k), "of the side's": len(g)})

        dec = s[picked_record | picked_other]
        for who, g in (("judge picked the other word (record charged)", dec[dec.picked == dec.other_word]),
                       ("judge picked the record's word (engines charged)", dec[dec.picked == dec.record_word])):
            n = g.n_engines.astype(int)
            detect.append({"data set": NAMES[c], "spots": who, "n": len(g),
                           "mean engines that wrote the other word": g.n_other.astype(int).mean(),
                           "mean engines that wrote the record's word": g.n_record.astype(int).mean(),
                           "all engines wrote the other word": int((g.n_other.astype(int) == n).sum()),
                           "one engine wrote the other word": int((g.n_other.astype(int) == 1).sum())})

    t = pd.DataFrame(rows).set_index("data set")
    t.to_csv(OUT / "02-soundalike-recomputed.csv")
    say("H4, counts and the three ways of averaging", t.T.round(2))
    a = pd.DataFrame(answers).set_index("data set")
    a.to_csv(OUT / "02-soundalike-judge-answers.csv")
    say("H4, the judge's answers", a.round(3))
    p = pd.DataFrame(pairs)
    p.to_csv(OUT / "02-soundalike-top-pairs.csv", index=False)
    say("H4, commonest pairs behind the record's wrong picks", p[p["side charged"] == "record"])
    say("H4, commonest pairs behind Parakeet's wrong picks", p[p["side charged"] == "Parakeet"])
    d = pd.DataFrame(detect)
    d.to_csv(OUT / "02-soundalike-detection.csv", index=False)
    say("H4, who wrote what at the decided spots", d.round(2))

    # The controls, per data set.
    con = pd.read_csv(F / "human-value" / "controls.csv", keep_default_na=False, dtype=str)
    ans = pd.read_csv(F / "human-value" / "answers-controls.csv", keep_default_na=False, dtype=str)
    con = con.merge(ans.drop_duplicates("id", keep="last")[["id", "answer", "picked"]], on="id")
    con["right"] = con.picked == con.truth
    con["wrong"] = con.picked == con.partner
    g = con.groupby("corpus").agg(controls=("id", "size"), right=("right", "sum"), wrong=("wrong", "sum"),
                                  same_word=("answer", lambda x: (x == "same_word").sum()),
                                  cannot_tell=("answer", lambda x: (x == "cannot_tell").sum()))
    g.loc["all"] = g.sum()
    g["right of decided"] = g.right / (g.right + g.wrong)
    g.to_csv(OUT / "02-soundalike-controls.csv")
    say("H4, the judge's controls", g.round(3))

    # What the judge's own error rate does to each side's count: if the judge picks the wrong
    # word in a share e of decided spots whoever is right, then of the D decided spots with
    # R charged to the record, the true number T solves R = T(1-e) + (D-T)e.
    e = float(1 - g.loc["all", "right of decided"])
    say(f"H4, the record's count corrected for the judge's own error rate on the controls ({e:.3f})")
    for c in hvt.CORPORA:
        r = a.loc[NAMES[c]]
        D = r["picked the record's word"] + r["picked the other word"]
        R = r["picked the other word"]
        T = (R - D * e) / (1 - 2 * e)
        print(f"  {NAMES[c]:14} decided {int(D):4}, charged to the record {int(R):4} "
              f"({R / D:.1%}); corrected {T:6.1f} ({T / D:.1%})")

    sensitivity(spots, w)
    say("H7 part B (totals only), human_value_tests.h7_by_judge()")
    r = hvt.h7_by_judge()
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})


#: One word in two accepted spellings. The auditing agent's own hand list (11 Dec 2026), read
#: off the pairs the judge was shown; nobody else has checked it. The judge was told to answer
#: "same word" for these and often picked a side instead.
VARIANTS = {frozenset(p.split("/")) for p in """til/till dike/dyke dikes/dykes advisers/advisors
adviser/advisor cargoes/cargos acknowledgement/acknowledgment sizable/sizeable mama/momma
forego/forgo yay/yea empaneled/impaneled combating/combatting flier/flyer fliers/flyers
moneys/monies whiskey/whisky sh/shh through/thru tho/though boney/bony fueled/fuelled
benefited/benefitted blond/blonde ok/okay harkens/hearkens transferable/transferrable
bused/bussed aneurism/aneurysm kiddie/kiddy gee/jee geez/jeez specialities/specialties
totaled/totalled totaling/totalling protesters/protestors barbecue/barbeque conveyer/conveyor
pizazz/pizzazz judgement/judgment""".split()}


def capital(word: str) -> bool:
    """human_value.capital, but with the space in front of an engine's word taken off first."""
    w = word.strip().strip("\"'“”‘’([-")
    low = w.lower()
    return bool(w) and w[0].isupper() and not w.isupper() and low != "i" and not low.startswith(("i'", "i’"))


def sensitivity(spots: pd.DataFrame, w: pd.DataFrame) -> None:
    """Hypothesis 4 again with three things changed, one at a time and together. Not a new
    test: the confirm half has been seen. It shows how far the published figures lean on them."""
    s = spots.copy()
    s["variant"] = [frozenset((a, b)) in VARIANTS for a, b in zip(s.record_word, s.other_word)]
    s["engine_capital"] = s.other_raw.map(capital)
    rows = []
    for label, keep, drop in (
            ("as published", s.index == s.index, []),
            ("spelling variants left out (hand list)", ~s.variant, []),
            ("spots where the engine's word is capitalised left out", ~s.engine_capital, []),
            ("both left out", ~s.variant & ~s.engine_capital, []),
            ("as published, Parakeet not in the average", s.index == s.index, ["Parakeet"]),
            ("both left out, Parakeet not in the average", ~s.variant & ~s.engine_capital, ["Parakeet"])):
        for c in hvt.CORPORA:
            g = s[keep & (s.corpus == c)]
            wrong = hvt.h4_wrong(g)
            wrong = wrong[~wrong.side.isin(drop)]
            counts, ww = hvt.per_recording(wrong, w, c)
            r = hvt.paired(counts, ww)
            rows.append({"version": label, "data set": NAMES[c], "judged spots": len(g),
                         "record wrong picks": int(counts["record"].sum()), "record": r["record"],
                         "average engine": r["average engine"], "ratio": r["ratio"],
                         "ratio low": r["ratio low"], "ratio high": r["ratio high"], "p": r["p"]})
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "02-soundalike-sensitivity.csv", index=False)
    say("H4, sensitivity (not a new test)", t.round(3))
    v = s[s.variant].groupby("corpus").size()
    print("spots on a spelling-variant pair:", v.to_dict(),
          "; spots where the engine's word is capitalised:", s[s.engine_capital].groupby("corpus").size().to_dict())


# ---------------------------------------------------------------- item 3: hypothesis 2

def h2() -> None:
    c = pd.read_csv(F / "error-kinds" / "counts.csv")
    kinds = [k for k in c.columns if k not in ("corpus", "side")]
    c["spots"] = c[kinds].sum(axis=1)
    c["slips"] = c.not_a_word + c.one_letter
    c["slip share"] = c.slips / c.spots
    c["swaps"] = c.spots - c.omitted - c.added
    c["slips of swaps"] = c.slips / c.swaps
    c["old slip share (with close in Plover)"] = (c.slips + c.plover_close) / c.spots
    rows = [{"data set": NAMES[r.corpus], "who": "the record" if r.side == "record" else "engines pooled",
             "spots": r.spots, "slips": r.slips, "slip share": r["slip share"],
             "slips of swaps": r["slips of swaps"], "not a word": r.not_a_word, "one letter": r.one_letter}
            for _, r in c.iterrows()]
    b = pd.read_csv(F / "error-kinds-by-engine" / "counts.csv")
    for _, r in b.iterrows():
        rows.append({"data set": NAMES[r.corpus], "who": r.engine, "spots": r.n,
                     "slips": r.not_a_word + r.one_letter, "slip share": (r.not_a_word + r.one_letter) / r.n,
                     "slips of swaps": (r.not_a_word + r.one_letter) / r.n_swaps,
                     "not a word": r.not_a_word, "one letter": r.one_letter})
    t = pd.DataFrame(rows)
    # The mean of the engines' own shares, beside the pooled share.
    main4 = t[t.who.isin(["Qwen3", "Whisper", "Parakeet", "Nemotron"])]
    for name, g in main4.groupby("data set"):
        rows.append({"data set": name, "who": "mean of the four engines' shares", "spots": g.spots.sum(),
                     "slips": g.slips.sum(), "slip share": g["slip share"].mean(),
                     "slips of swaps": g["slips of swaps"].mean()})
    t = pd.DataFrame(rows).sort_values(["data set", "who"])
    t.to_csv(OUT / "03-slip-share-recomputed.csv", index=False)
    say("H2, slip share recomputed from counts.csv (slips = not a word + one letter off)", t.round(4))
    tests = pd.read_csv(F / "error-kinds" / "tests.csv").set_index("corpus")
    say("H2, tests.csv as saved", tests[["n", "slip_record", "slip_engine", "D_slip", "D_slip_lo", "D_slip_hi",
                                         "p_slip", "p_slip_holm"]].round(4))
    # Spots per 100,000 record words, to show what a slip share is not.
    rec = pd.read_csv(F / "recordings.csv", low_memory=False)
    wcol = [k for k in rec.columns if k.lower() in ("words", "ref_words", "reference_words", "record_words")]
    print("recordings.csv columns:", list(rec.columns)[:30])
    if wcol:
        print("word column used:", wcol[0])


# ---------------------------------------------------------------- item 3: hypotheses 8, 9, 14

def flips(d: np.ndarray, seed: int = 1201, n: int = 10_000) -> float:
    rng = np.random.default_rng(seed)
    s = rng.choice([-1.0, 1.0], size=(n, len(d)))
    return float((1 + ((s * d).mean(axis=1) >= d.mean() - 1e-12).sum()) / (1 + n))


def h8() -> None:
    rows = []
    for name in ("explore", "confirm", "ot2018"):
        r = pd.read_csv(F / "combine" / f"recordings-{name}.csv", dtype={"recording": str})
        for corpus, g in r.groupby("corpus"):
            w = g.words.sum()
            q = g[["qwen3_wrong", "qwen3_left_out", "qwen3_added"]].sum().sum()
            c = g[["combined_wrong", "combined_left_out", "combined_added"]].sum().sum()
            v = g[["vote_wrong", "vote_left_out", "vote_added"]].sum().sum()
            top = g[["ceiling_wrong", "ceiling_left_out", "ceiling_added"]].sum().sum()
            qr = g[["qwen3_wrong", "qwen3_left_out", "qwen3_added"]].sum(axis=1) / g.words * 100
            cr = g[["combined_wrong", "combined_left_out", "combined_added"]].sum(axis=1) / g.words * 100
            rows.append({"set": name, "data set": NAMES.get(corpus, corpus), "recordings": len(g),
                         "record words": int(w), "Qwen3 alone": q / w * 100, "trust table": c / w * 100,
                         "plain vote": v / w * 100, "ceiling": top / w * 100,
                         "fewer errors than Qwen3": 1 - c / q, "vote, fewer": 1 - v / q,
                         "ceiling, fewer": 1 - top / q,
                         "mean of recordings, Qwen3": qr.mean(), "mean of recordings, table": cr.mean(),
                         "recordings where the table is better": int((cr < qr).sum()),
                         "slots changed per 1,000 Qwen3 words": g.changed.sum() / g.qwen3_words.sum() * 1000,
                         "p (sign flips, my seed)": flips((qr - cr).to_numpy())})
    for name in ("confirm", "ot2018", "ot2016"):
        r = pd.read_csv(F / "combine" / "model" / f"recordings-{name}.csv", dtype={"recording": str})
        w = r.words.sum()
        tot = {k: r[[f"{k}_wrong", f"{k}_left_out", f"{k}_added"]].sum().sum() for k in ("qwen3", "table", "model", "tree")}
        per = {k: r[[f"{k}_wrong", f"{k}_left_out", f"{k}_added"]].sum(axis=1) / r.words * 100 for k in tot}
        rows.append({"set": f"model/{name}", "data set": "Supreme Court", "recordings": len(r),
                     "record words": int(w), "Qwen3 alone": tot["qwen3"] / w * 100,
                     "trust table": tot["table"] / w * 100, "forest": tot["model"] / w * 100,
                     "shallow tree": tot["tree"] / w * 100,
                     "fewer errors than Qwen3": 1 - tot["table"] / tot["qwen3"],
                     "forest, fewer than the table": 1 - tot["model"] / tot["table"],
                     "forest, fewer than Qwen3": 1 - tot["model"] / tot["qwen3"],
                     "recordings where the table is better": int((per["table"] < per["qwen3"]).sum()),
                     "recordings where the forest beats the table": int((per["model"] < per["table"]).sum()),
                     "recordings where the forest is worse than the table": int((per["model"] > per["table"]).sum()),
                     "p (sign flips, my seed)": flips((per["table"] - per["model"]).to_numpy())})
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "03-combine-recomputed.csv", index=False)
    say("H8 and H14, recomputed from findings/combine/", t.set_index(["set", "data set"]).T.round(4))

    # Hypotheses 9 and 9b: the frozen line against the explore half's average.
    lines = pd.read_csv(F / "combine" / "lines.csv")
    rows = []
    for name in ("confirm", "ot2018"):
        r = pd.read_csv(F / "combine" / f"recordings-{name}.csv", dtype={"recording": str})
        for corpus, g in r.groupby("corpus"):
            y = g[["qwen3_wrong", "qwen3_left_out", "qwen3_added"]].sum(axis=1) / g.words * 100
            for flag, cols in (("any", ("flag_any", "gaps_any")), ("two", ("flag_two", "gaps_two"))):
                ln = lines[(lines.flag == flag) & (lines.corpus == corpus)].iloc[0]
                x = (g[cols[0]] + g[cols[1]]) / g.qwen3_words
                off_line = (y - (ln.a + ln.b * x)).abs()
                off_mean = (y - ln.mean_error_rate).abs()
                rows.append({"set": name, "data set": NAMES.get(corpus, corpus), "flag": flag,
                             "recordings": len(g), "the average is off by": off_mean.mean(),
                             "the line is off by": off_line.mean(),
                             "difference": (off_mean - off_line).mean(),
                             "rank correlation": x.corr(y, method="spearman"),
                             "Qwen3 error rate, lowest": y.min(), "highest": y.max(),
                             "p (sign flips, my seed)": flips((off_mean - off_line).to_numpy())})
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "03-h9-recomputed.csv", index=False)
    say("H9 (flag any) and H9b (flag two), recomputed", t.round(4))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    h4()
    h2()
    h8()
