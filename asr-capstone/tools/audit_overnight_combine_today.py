"""Overnight audit, 10-11 Dec 2026, items 2 and 3: are the confirm-half figures stale?

The question
------------
Hypotheses 4 (sound-alike words, 1 Dec) and 8, 9 and 9b (several engines combined, 2 Dec) were
counted on the confirm half before Nemotron's transcripts were repaired on 8 Dec. Thirteen of
the 128 Supreme Court confirm-half arguments were repaired, among them the three (20-1143,
21-439, 10-76) that hypothesis 9's failure was put down to. What do the same frozen rules give
on the line-ups as they are today?

What it does
------------
It reads today's saved line-ups (findings/failures/cache/, read only) for the confirm half and
calls the project's own functions on them, changing nothing:

  combine.measure()     the frozen trust table (findings/combine/table-<data set>.csv) and the
                        frozen lines (findings/combine/lines.csv), as `combine.py apply confirm`
                        does, without writing its files
  human_value.one()     the sound-alike spots, as `human_value.py extract confirm` finds them,
                        without writing its files

A recording whose saved line-up is not fresh is skipped, never lined up again, because
lining it up would write into findings/failures/cache/. No judge is run: a sound-alike spot
that is new today has no answer and is only counted.

How to run it (processor only, a few minutes; needs D:/scotus-corpus):

    .venv/Scripts/python.exe asr-capstone/tools/audit_overnight_combine_today.py

What it writes (new files only, under findings/overnight-audit/):

    03-combine-today-confirm.csv     per confirm-half recording: today's counts beside the saved
    03-combine-today-summary.csv     hypotheses 8, 9 and 9b per data set, saved against today
    02-soundalike-today.csv          hypothesis 4 per data set: saved spots against today's, and
                                     the rates with the saved answers on the spots still there
"""
from __future__ import annotations

import os

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import combine  # noqa: E402
import human_value  # noqa: E402
import human_value_tests as hvt  # noqa: E402
import lineup  # noqa: E402

F = HERE.parent / "findings"
OUT = F / "overnight-audit"
NAMES = hvt.NAMES
pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 200)


def is_fresh(job: dict) -> bool:
    path = lineup.CACHE / job["corpus"] / job["term"] / f"{job['docket']}.pkl.gz"
    return not job.get("not_cached") and lineup.fresh(path, job)


def one(job: dict):
    """Today's combine row and sound-alike spots for one recording, or None if its saved
    line-up is stale (so nothing is ever written)."""
    if not is_fresh(job):
        return None
    table = combine.read_table(job["corpus"])
    row = combine.measure(job, table)["recordings"][0]
    sound = human_value.one(job)["sound"]
    return row, sound


def flips(d: np.ndarray, seed: int = 1201, n: int = 10_000) -> float:
    rng = np.random.default_rng(seed)
    s = rng.choice([-1.0, 1.0], size=(n, len(d)))
    return float((1 + ((s * d).mean(axis=1) >= d.mean() - 1e-12).sum()) / (1 + n))


def summary(r: pd.DataFrame, label: str) -> list[dict]:
    lines = pd.read_csv(F / "combine" / "lines.csv")
    rows = []
    for corpus, g in r.groupby("corpus"):
        q = g[["qwen3_wrong", "qwen3_left_out", "qwen3_added"]].sum(axis=1)
        c = g[["combined_wrong", "combined_left_out", "combined_added"]].sum(axis=1)
        v = g[["vote_wrong", "vote_left_out", "vote_added"]].sum(axis=1)
        y = q / g.words * 100
        row = {"version": label, "data set": NAMES[corpus], "recordings": len(g),
               "Qwen3 alone": q.sum() / g.words.sum() * 100, "trust table": c.sum() / g.words.sum() * 100,
               "fewer errors": 1 - c.sum() / q.sum(), "plain vote": v.sum() / g.words.sum() * 100,
               "table better in": int((c < q).sum()),
               "H8 p": flips(((q - c) / g.words * 100).to_numpy())}
        for flag in ("any", "two"):
            ln = lines[(lines.flag == flag) & (lines.corpus == corpus)].iloc[0]
            x = (g[f"flag_{flag}"] + g[f"gaps_{flag}"]) / g.qwen3_words
            off_line, off_mean = (y - (ln.a + ln.b * x)).abs(), (y - ln.mean_error_rate).abs()
            row |= {f"{flag}: average off by": off_mean.mean(), f"{flag}: line off by": off_line.mean(),
                    f"{flag}: p": flips((off_mean - off_line).to_numpy()),
                    f"{flag}: rank correlation": x.corr(y, method="spearman"),
                    f"{flag}: highest share disputed": x.max()}
        rows.append(row)
    return rows


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = combine.jobs_for("confirm")
    print(f"confirm half: {len(jobs)} recordings", flush=True)
    with ProcessPoolExecutor(6) as pool:
        got = list(pool.map(one, jobs, chunksize=4))
    stale = [j["docket"] for j, g in zip(jobs, got) if g is None]
    print(f"skipped because the saved line-up is not fresh: {len(stale)} {stale[:20]}")
    today = pd.DataFrame([g[0] for g in got if g is not None])
    today["recording"] = today.recording.astype(str)
    saved = pd.read_csv(F / "combine" / "recordings-confirm.csv", dtype={"recording": str})
    saved = saved[saved.recording.isin(today.recording)]

    both = saved.merge(today, on=["corpus", "part", "recording"], suffixes=(" saved", " today"))
    cols = ["words", "qwen3_words", "changed", "qwen3_wrong", "qwen3_left_out", "qwen3_added",
            "combined_wrong", "combined_left_out", "combined_added", "flag_any", "flag_two", "gaps_any", "gaps_two"]
    both["moved"] = sum((both[f"{c} saved"] != both[f"{c} today"]).astype(int) for c in cols) > 0
    both.to_csv(OUT / "03-combine-today-confirm.csv", index=False)
    print("recordings whose combine counts moved:", both.groupby("corpus").moved.sum().to_dict(),
          "of", both.groupby("corpus").size().to_dict())
    t = pd.DataFrame(summary(saved, "saved (2 Dec)") + summary(today, "today's line-ups"))
    t = t.sort_values(["data set", "version"])
    t.to_csv(OUT / "03-combine-today-summary.csv", index=False)
    print(t.set_index(["data set", "version"]).T.round(4).to_string())
    three = both[both.recording.isin(["20-1143", "21-439", "10-76"])]
    print(three[["recording", "words saved", "qwen3_words saved", "flag_any saved", "flag_any today",
                 "gaps_any saved", "gaps_any today", "flag_two saved", "flag_two today"]].to_string())

    # Hypothesis 4: today's spots against the saved ones.
    now = pd.DataFrame([s for g in got if g is not None for s in g[1]])
    now["recording"] = now.recording.astype(str)
    now = now[~now.name].copy()
    now["id"] = now.corpus + "|" + now.recording + "|" + now.pos.astype(str)
    old = hvt.h4_spots("confirm")
    old = old[old.recording.isin(today.recording)]
    ans = old.set_index("id")[["answer", "picked", "record_word", "other_word"]]
    j = now.join(ans, on="id", rsuffix=" saved")
    same_pair = (j["record_word"] == j["record_word saved"]) & (j["other_word"] == j["other_word saved"])
    w = hvt.words("confirm")
    rows = []
    for c in hvt.CORPORA:
        o, n = old[old.corpus == c], j[j.corpus == c]
        kept = n[same_pair[n.index]]
        wrong_old = hvt.h4_wrong(o)
        wrong_new = hvt.h4_wrong(kept)
        co, ww = hvt.per_recording(wrong_old, w, c)
        cn, _ = hvt.per_recording(wrong_new, w, c)
        po, pn = co.sum() / ww.sum() * 1e5, cn.sum() / ww.sum() * 1e5
        eng = [k for k in co.columns if k != "record"]
        changed = 0
        if len(kept):
            m = kept.merge(o[["id"] + [f"wrote_{e}" for e in eng]], on="id", suffixes=("", " saved"))
            changed = int(sum((m[f"wrote_{e}"] != m[f"wrote_{e} saved"]).sum() for e in eng))
        rows.append({"data set": NAMES[c], "judged spots, saved": len(o), "spots today": len(n),
                     "of them with a saved answer": len(kept), "new today, no answer": len(n) - len(kept),
                     "saved spots gone today": len(o) - len(kept),
                     "engine columns that changed on kept spots": changed,
                     "record, saved": po["record"], "record, today (kept spots)": pn["record"],
                     "average engine, saved": po[eng].mean(), "average engine, today (kept spots)": pn[eng].mean(),
                     "Nemotron, saved": po.get("Nemotron", np.nan), "Nemotron, today (kept spots)": pn.get("Nemotron", np.nan)})
    h = pd.DataFrame(rows).set_index("data set")
    h.to_csv(OUT / "02-soundalike-today.csv")
    print(h.T.round(3).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
