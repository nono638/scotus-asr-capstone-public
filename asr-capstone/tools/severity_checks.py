"""Three more checks on the severity work (plans: hypothesis-tests.md, "Five more checks on the
severity work", 7 Dec 2026). Each command reads what tools/severity.py already made and writes
one or two small tables into findings/severity/.

    python -I tools/severity_checks.py hats D:/scotus-corpus/hats-en/from-HATS-en/hats-en-systems.csv
    python tools/severity_checks.py baselines
    python tools/severity_checks.py weighted

hats       HATS-en: for each of 1,000 comparisons, does a measure pick the transcript people
           picked? Word and character error rate, embedding distance, MiniCheck. The data file
           is a download, so it is read with `python -I` and its path is an argument.
baselines  Plain error rates of a sentence against Sonnet's level for it, beside embedding
           distance and MiniCheck (area under the curve).
weighted   A weighted error rate: each wrong word counts for the weight of its sentence's level.
noah       Plan 1 (8 Dec 2026): Noah's levels on his held-out sentences against Sonnet's and
           Qwen's, beside Sonnet against itself and Sonnet against Qwen. Prints totals, tables and
           ranges, never a sentence's levels. Writes noah-vs-judges.csv and noah-vs-judges-tables.csv.

Everything runs on the processor. Nothing here changes the frozen model.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # `python -I` leaves this folder off the path

import numpy as np
import pandas as pd

import severity as sv

OUT = sv.OUT
#: Weights for levels 0, 1, 2, 3, 4, fixed in the plan before anything was counted.
WEIGHTS = {"caption-style (0, 0.25, 0.5, 1, 1)": [0, 0.25, 0.5, 1, 1],
           "LASER-style (0, 0.5, 1, 1, 1)": [0, 0.5, 1, 1, 1],
           "serious only (0, 0, 0, 1, 1)": [0, 0, 0, 1, 1]}
NAME = {"scotus": "Supreme Court", "coraal": "CORAAL", "edacc": "EdAcc", "earnings22": "Earnings-22"}


# ---------------------------------------------------------------- hats

def embedding_distance(pairs: list[tuple[str, str]]) -> np.ndarray:
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(sv.MODEL_ID, device="cpu")
    texts = sorted({t for pair in pairs for t in pair}, key=len)
    vectors = model.encode(texts, prompt_name=sv.PROMPT, batch_size=64, normalize_embeddings=True,
                           show_progress_bar=False)
    at = {t: i for i, t in enumerate(texts)}
    a, b = vectors[[at[p[0]] for p in pairs]], vectors[[at[p[1]] for p in pairs]]
    return 1 - np.einsum("ij,ij->i", a, b)


def hats(path: str) -> None:
    import jiwer
    data = pd.read_csv(path, dtype=str, keep_default_na=False)
    votes1, votes2 = data.h1_votes.astype(int).to_numpy(), data.h2_votes.astype(int).to_numpy()
    assert len(data) == 1000 and ((votes1 + votes2) == 3).all(), "not the file the notes describe"
    people_pick_1 = votes1 > votes2
    unanimous = (votes1 == 3) | (votes2 == 3)
    print(f"{len(data):,} comparisons, {int(unanimous.sum())} unanimous", flush=True)

    # Each measure as "badness": the transcript with the lower number is the one it picks.
    bad: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    sides = [list(zip(data.reference, data[h])) for h in ("h1_text", "h2_text")]
    bad["word error rate"] = tuple(np.array([jiwer.wer(r, h) if h.strip() else 1.0 for r, h in s]) for s in sides)
    bad["character error rate"] = tuple(np.array([jiwer.cer(r, h) if h.strip() else 1.0 for r, h in s]) for s in sides)
    both = embedding_distance(sides[0] + sides[1])
    bad["embedding distance"] = (both[:len(data)], both[len(data):])
    for which, label in [("roberta", "MiniCheck RoBERTa"), ("deberta", "MiniCheck DeBERTa"), ("flan-t5", "MiniCheck Flan-T5")]:
        lower = []
        for s in sides:
            forward = sv.minicheck_scores(s, which=which, joined=True)                    # is the transcript supported by the reference
            back = sv.minicheck_scores([(h, r) for r, h in s], which=which, joined=True)  # is the reference supported by the transcript
            lower.append(np.minimum(forward, back))
        bad[label] = (1 - lower[0], 1 - lower[1])

    # Per comparison: 1 the measure picks what people picked, 0 it picks the other, and a tie.
    right, tie = {}, {}
    for name, (b1, b2) in bad.items():
        tie[name] = np.isclose(b1, b2, rtol=0, atol=1e-9)
        right[name] = np.where(tie[name], np.nan, ((b1 < b2) == people_pick_1).astype(float))

    def share(name: str, rows: np.ndarray, tie_counts: float) -> float:
        return float(np.where(tie[name][rows], tie_counts, right[name][rows]).mean())

    # The paper's two figures on the unanimous comparisons decide how a tie counts.
    paper = {"word error rate": 75.5, "character error rate": 86.3}
    fits = {}
    for rule, value in [("a tie is wrong", 0.0), ("a tie is half", 0.5)]:
        got = {name: 100 * share(name, unanimous, value) for name in paper}
        fits[rule] = max(abs(got[name] - paper[name]) for name in paper)
        print(f"{rule}: " + ", ".join(f"{name} {got[name]:.1f}% (paper {paper[name]})" for name in paper), flush=True)
    rule = min(fits, key=fits.get)
    reproduced = fits[rule] < 0.15
    if not reproduced:
        rule = "a tie is half"
    tie_counts = 0.0 if rule == "a tie is wrong" else 0.5
    print(f"main rule: {rule}; the paper's figures {'are' if reproduced else 'are NOT'} reproduced", flush=True)

    rng = np.random.default_rng(sv.SEED)
    agreement, differences = [], []
    for label, rows in [("the 481 unanimous", np.flatnonzero(unanimous)), ("all 1,000", np.arange(len(data)))]:
        picks = rng.integers(0, len(rows), size=(sv.BOOT, len(rows)))
        per = {name: np.where(tie[name][rows], tie_counts, right[name][rows]) for name in bad}
        for name in bad:
            low, high = sv.span(per[name][picks].mean(axis=1))
            agreement.append({"comparisons": label, "measure": name, "agreement": per[name].mean(), "low": low, "high": high,
                              "ties": int(tie[name][rows].sum()),
                              "agreement, a tie is wrong": share(name, rows, 0.0),
                              "agreement, a tie is half": share(name, rows, 0.5),
                              "agreement, ties left out": float(np.nanmean(right[name][rows]))})
            for base in ("word error rate", "character error rate"):
                if name != base:
                    low, high = sv.span((per[name][picks] - per[base][picks]).mean(axis=1))
                    differences.append({"comparisons": label, "measure": name, "minus": base,
                                        "difference": (per[name] - per[base]).mean(), "low": low, "high": high})
    table = pd.DataFrame(agreement)
    table.insert(2, "tie rule", rule)
    table.insert(3, "paper's figures reproduced", reproduced)
    table.round(4).to_csv(OUT / "hats-en-agreement.csv", index=False)
    pd.DataFrame(differences).round(4).to_csv(OUT / "hats-en-differences.csv", index=False)
    print(table[["comparisons", "measure", "agreement", "low", "high", "ties"]].round(3).to_string(index=False))


# ---------------------------------------------------------------- baselines

def judged() -> pd.DataFrame:
    rows = sv.sample_rows()
    rows = rows[(rows.source == "sample") & rows.sonnet_severity.notna()].reset_index(drop=True)
    rows["words_wrong"] = rows.n_sub + rows.n_del + rows.n_ins
    return rows


def baselines() -> None:
    import jiwer
    rows = judged()
    left_out = (rows.status == "deleted").to_numpy()
    ref, eng = rows.reference.fillna("").astype(str), rows.engine_text.fillna("").astype(str)
    rows["word error rate of the sentence"] = np.where(left_out, 1.0, rows.words_wrong / rows.ref_words)
    rows["character error rate of the sentence"] = [
        1.0 if out or not e.strip() or not r.strip() else jiwer.cer(r, e) for r, e, out in zip(ref, eng, left_out)]
    rows["count of wrong words"] = rows.words_wrong
    rows["embedding distance"] = rows.distance.where(~left_out, 1.0).fillna(1.0)
    mc = pd.read_csv(OUT / "minicheck-sample-roberta.csv")
    rows = rows.merge(mc[["case", "mc_lower"]], on="case", how="left", validate="one_to_one")
    rows["MiniCheck (RoBERTa, joined, lower of two)"] = 1 - rows.mc_lower      # as "badness", like the others
    scores = ["word error rate of the sentence", "character error rate of the sentence", "count of wrong words",
              "embedding distance", "MiniCheck (RoBERTa, joined, lower of two)"]
    tasks = {"levels 3 and 4 from level 2": [2], "levels 3 and 4 from all others": [0, 1, 2],
             "level 2 and up from levels 0 and 1": None}
    out = []
    for which, table in [("all judged sentences", rows), ("not left out wholly", rows[~left_out])]:
        for task, others in tasks.items():
            if others is None:
                sub = table.assign(truth=table.sonnet_severity >= 2)
            else:
                sub = table[table.sonnet_severity.isin([*others, 3, 4])].assign(truth=lambda d: d.sonnet_severity >= 3)
            for name in scores:
                if sub[name].isna().any():          # MiniCheck has no score for a sentence left out wholly
                    continue
                s = sub.assign(score=sub[name].astype(float))
                value, low, high = sv.with_range(s, lambda r, m: sv.weighted_auc(
                    r.score.to_numpy(), r.truth.to_numpy(), (m * r.weight).to_numpy()))
                out.append({"sentences": which, "task": task, "measure": name, "n": len(s),
                            "of them in the higher group": int(s.truth.sum()), "auc": value, "low": low, "high": high})
    table = pd.DataFrame(out)
    table.round(4).to_csv(OUT / "baselines-auc.csv", index=False)
    print(table.round(3).to_string(index=False))


# ---------------------------------------------------------------- weighted

def weighted() -> None:
    model, chosen = sv.frozen()
    print(f"frozen model: {chosen['model']}", flush=True)

    # By the model: every error sentence of every engine, summed per recording.
    parts, pooled_wer = [], {}
    for corpus in sv.CORPORA:
        t = sv.read_sentences(corpus)
        t["words_wrong"] = t.n_sub + t.n_del + t.n_ins
        totals = t.groupby(["corpus", "recording", "engine"], sort=False)[["ref_words", "words_wrong"]].sum().reset_index()
        errors = t[t.status != "same"]
        p = sv.chances(model, sv.factors(errors).to_numpy())
        frame = errors[["corpus", "recording", "engine"]].copy()
        for name, w in WEIGHTS.items():
            frame[name] = errors.words_wrong.to_numpy() * (p @ np.array(w, dtype=float))
        sums = frame.groupby(["corpus", "recording", "engine"], sort=False).sum().reset_index()
        parts.append(totals.merge(sums, on=["corpus", "recording", "engine"], how="left").fillna(0.0))
        main = totals[totals.engine.isin(sv.MAIN)]
        pooled_wer[corpus] = 100 * main.words_wrong.sum() / main.ref_words.sum()
    rec = pd.concat(parts, ignore_index=True)
    main = rec[rec.engine.isin(sv.MAIN)]
    pooled_wer["all four"] = 100 * main.words_wrong.sum() / main.ref_words.sum()

    out = []
    for (corpus, engine), g in main.groupby(["corpus", "engine"], sort=False):
        wer, wer_lo, wer_hi = sv.pooled(g, "words_wrong", "ref_words", 100)
        for name in WEIGHTS:
            value, low, high = sv.pooled(g, name, "ref_words", 100)
            share, share_lo, share_hi = sv.pooled(g, name, "words_wrong", 100)
            out.append({"level from": "the model", "corpus": corpus, "engine": engine, "weights": name,
                        "word error rate": wer, "word error rate lo": wer_lo, "word error rate hi": wer_hi,
                        "weighted error rate": value, "weighted lo": low, "weighted hi": high,
                        "share of word error rate left, %": share, "share lo": share_lo, "share hi": share_hi})

    # By the judged sample: Sonnet's own level, weighted back; the engines together.
    rows = judged()
    for corpus in [*sv.CORPORA, "all four"]:
        g = rows if corpus == "all four" else rows[rows.corpus == corpus]
        for name, w in WEIGHTS.items():
            weight_of = np.array(w, dtype=float)[g.sonnet_severity.astype(int).to_numpy()]
            s = g.assign(kept=weight_of * g.words_wrong, wrong=g.words_wrong)
            share, low, high = sv.with_range(s, lambda r, m: 100 * (m * r.weight * r.kept).sum() / (m * r.weight * r.wrong).sum())
            wer = pooled_wer[corpus]
            out.append({"level from": "Sonnet, the judged sample", "corpus": corpus, "engine": "the four engines together",
                        "weights": name, "word error rate": wer,
                        "weighted error rate": wer * share / 100, "weighted lo": wer * low / 100, "weighted hi": wer * high / 100,
                        "share of word error rate left, %": share, "share lo": low, "share hi": high})
    table = pd.DataFrame(out)
    table.round(3).to_csv(OUT / "weighted-error-rate.csv", index=False)
    show = table[table["level from"] != "the model"]
    print(show[["corpus", "weights", "word error rate", "weighted error rate", "share of word error rate left, %",
                "share lo", "share hi"]].round(2).to_string(index=False))


# ---------------------------------------------------------------- noah (plan 1)

NOAH_SHEET = OUT / "noah-100.csv"
NOAH_PHONE = OUT / "noah-100-phone.csv"
DRAWS = 2000


def quadratic_kappa(a: np.ndarray, b: np.ndarray) -> float:
    """Cohen's kappa with quadratic weights on levels 0 to 4: disagreements cost the square of
    the distance, so 0 against 4 counts sixteen times 0 against 1."""
    k = 5
    seen = np.zeros((k, k))
    np.add.at(seen, (a, b), 1)
    seen /= seen.sum()
    expected = np.outer(seen.sum(1), seen.sum(0))
    cost = (np.subtract.outer(np.arange(k), np.arange(k)) ** 2) / (k - 1) ** 2
    denominator = (cost * expected).sum()
    return float(1 - (cost * seen).sum() / denominator) if denominator else float("nan")


def agreement(a: np.ndarray, b: np.ndarray, seed: int = 2026) -> dict:
    """The plan's statistics for two raters on the same sentences, with 95% ranges from
    resampling the sentences. No sentence's levels are returned."""
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, len(a), size=(DRAWS, len(a)))

    def ranged(stat) -> tuple[float, float, float]:
        boot = np.array([stat(a[i], b[i]) for i in pick])
        return stat(a, b), *np.nanpercentile(boot, [2.5, 97.5])

    same = ranged(lambda x, y: float(np.mean(x == y)))
    within = ranged(lambda x, y: float(np.mean(np.abs(x - y) <= 1)))
    kappa = ranged(quadratic_kappa)
    diff = ranged(lambda x, y: float(np.mean(x - y)))
    s_a, s_b = a >= 3, b >= 3
    both, only_a, only_b = int((s_a & s_b).sum()), int((s_a & ~s_b).sum()), int((~s_a & s_b).sum())
    out = {"sentences": len(a)}
    for name, (v, lo, hi) in [("same level", same), ("within one level", within),
                              ("quadratic kappa", kappa), ("mean of first minus second", diff)]:
        out |= {name: round(v, 3), f"{name}, low": round(lo, 3), f"{name}, high": round(hi, 3)}
    return out | {"first higher": int((a > b).sum()), "second higher": int((a < b).sum()),
                  "serious: both": both, "serious: first only": only_a, "serious: second only": only_b,
                  "serious: positive specific agreement":
                      round(2 * both / (2 * both + only_a + only_b), 3) if (both + only_a + only_b) else float("nan")}


def noah() -> None:
    """Plan 1: Noah's levels against the judges', with the bars plan 1 names. Prints totals, tables
    and ranges only. Decisions of 8 Dec (hypothesis-tests.md, plan 1): the laptop's answers count,
    and the sentences with no level are left out and listed."""
    sheet = pd.read_csv(NOAH_SHEET, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    unrated = sheet[sheet.severity_0_to_4.str.strip() == ""]
    rated = sheet[sheet.severity_0_to_4.str.strip() != ""].copy()
    rated["noah"] = rated.severity_0_to_4.astype(int)
    rows = sv.sample_rows()
    rows = rated.merge(rows[["case", "corpus", "status", "sonnet_severity", "qwen_severity", "sonnet_doubt"]],
                       on="case", how="left", validate="one_to_one")
    if rows.sonnet_severity.isna().any() or rows.qwen_severity.isna().any():
        raise SystemExit("STOP: a rated sentence lacks a judge's answer")
    noah_l = rows.noah.to_numpy()
    sonnet_l = rows.sonnet_severity.astype(int).to_numpy()
    qwen_l = rows.qwen_severity.astype(int).to_numpy()
    print(f"Noah rated {len(rows)} of {len(sheet)}; could not rate {len(unrated)}: "
          + "; ".join(f"{r.number} ({r.notes.strip() or 'no note'})" for r in unrated.itertuples()))

    # The bar: Sonnet against itself, the two one-minute readings of the context sentences drawn by level.
    ctx = sv.context_rows()
    ctx = ctx[ctx.drawn_as != "short and left out"]
    pairs = {"Noah against Sonnet": (noah_l, sonnet_l), "Noah against Qwen": (noah_l, qwen_l),
             "Sonnet against Qwen, the same sentences": (sonnet_l, qwen_l),
             "Sonnet against itself (two one-minute readings, context sample)":
                 (ctx["first"].astype(int).to_numpy(), ctx["minute"].astype(int).to_numpy())}
    table = pd.DataFrame([{"comparison": k, **agreement(*v)} for k, v in pairs.items()])
    table.to_csv(OUT / "noah-vs-judges.csv", index=False)
    show = ["comparison", "sentences", "same level", "within one level", "quadratic kappa",
            "quadratic kappa, low", "quadratic kappa, high", "mean of first minus second", "first higher",
            "second higher"]
    print("\nAgreement (first = the rater named first; ranges in noah-vs-judges.csv):")
    print(table[show].to_string(index=False))
    print("\nSerious (levels 3 and 4), counts:")
    print(table[["comparison", "serious: both", "serious: first only", "serious: second only",
                 "serious: positive specific agreement"]].to_string(index=False))

    # The 5 by 5 tables: counts of sentences, Noah's level down, the judge's across.
    tables = []
    for judge, levels in [("sonnet", sonnet_l), ("qwen", qwen_l)]:
        t = pd.crosstab(pd.Series(noah_l, name="noah"), pd.Series(levels, name=judge)).reindex(
            index=range(5), columns=range(5), fill_value=0)
        tables.append(t.reset_index().assign(judge=judge))
        print(f"\nNoah (rows) against {judge} (columns):")
        print(t.to_string())
    pd.concat(tables).to_csv(OUT / "noah-vs-judges-tables.csv", index=False)

    # The prediction about sentences the engine left out wholly, and the per-data-set split.
    rows["noah_minus_sonnet"] = noah_l - sonnet_l
    left = rows.status == "deleted"
    print(f"\nLeft out wholly: {int(left.sum())} sentences, mean Noah minus Sonnet "
          f"{rows.noah_minus_sonnet[left].mean():+.2f}; the rest {int((~left).sum())}, "
          f"{rows.noah_minus_sonnet[~left].mean():+.2f}")
    print("By data set, within one level of Sonnet:",
          {sv.CORPUS_NAME[c]: f"{np.mean(np.abs(g.noah_minus_sonnet) <= 1):.0%} of {len(g)}"
           for c, g in rows.groupby("corpus")})

    # The optional columns, as description.
    two_up = rows[rows.noah >= 2]
    said = two_up.reader_would_notice_y_n.isin(["y", "n"])
    print(f"\nOf {len(two_up)} sentences Noah rated 2 or more, he answered 'would a reader notice' on "
          f"{int(said.sum())}: yes on {int((two_up.reader_would_notice_y_n == 'y').sum())}")
    marked = rows.record_looks_wrong_y == "y"
    print(f"Record looks wrong: Noah marked {int(marked.sum())}. Sonnet's answer on those: "
          f"{rows.sonnet_doubt[marked].value_counts().to_dict()}; on the rest: "
          f"{rows.sonnet_doubt[~marked].value_counts().to_dict()}")

    # Noah against himself: the sentences he rated on the phone and again on the laptop.
    phone = pd.read_csv(NOAH_PHONE, dtype=str, keep_default_na=False)
    both = phone.merge(sheet[["number", "severity_0_to_4"]], on="number", suffixes=("_phone", "_laptop"))
    both = both[(both.severity_0_to_4_phone.str.strip() != "") & (both.severity_0_to_4_laptop.str.strip() != "")]
    p, l = both.severity_0_to_4_phone.astype(int).to_numpy(), both.severity_0_to_4_laptop.astype(int).to_numpy()
    print(f"\nNoah against himself (phone, then laptop): {len(both)} sentences, same level on "
          f"{int((p == l).sum())}, within one on {int((np.abs(p - l) <= 1).sum())}, "
          f"mean laptop minus phone {np.mean(l - p):+.2f}. Description only.")
    print(f"\nwrote {OUT / 'noah-vs-judges.csv'} and {OUT / 'noah-vs-judges-tables.csv'}")


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in ("hats", "baselines", "weighted", "noah"):
        print(__doc__)
        return 2
    if sys.argv[1] == "hats":
        if len(sys.argv) != 3:
            print("hats needs the path of hats-en-systems.csv")
            return 2
        hats(sys.argv[2])
    elif sys.argv[1] == "baselines":
        baselines()
    elif sys.argv[1] == "noah":
        noah()
    else:
        weighted()
    return 0


if __name__ == "__main__":
    sys.exit(main())
