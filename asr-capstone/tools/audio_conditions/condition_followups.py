"""Audio conditions and errors: nine follow-up analyses on the master tables.

Noah, 10 Dec 2026, after the all-conditions model (condition_model.py): "do each of those
analyses you mentioned". Each step answers one question and writes one small table in
findings/audio-conditions/. All are descriptions made after seeing the first results, not
pre-registered tests.

Run in the tables environment (pandas, pyarrow, statsmodels), all steps or some by name:
    D:\\audio-labels-env\\venvs\\tables\\Scripts\\python.exe tools/audio_conditions/condition_followups.py
    ... condition_followups.py serious clean

  serious    Do the errors that matter happen in bad audio? Every sentence pair of the severity
             work (tools/severity.py, D:/scotus-corpus/experiments/severity/) gets the audio of
             its seconds; then, by kind of audio, Measure 1's changed sentences per 100, and
             for the 3,008 sentences Sonnet rated, the share rated serious (3 or 4), weighted as
             the sample was drawn. Totals only. -> serious-by-audio.csv
  clean      Each engine's error rate on "clean" seconds, and how much of the data set that
             is. Clean = one speaker, no speaker change, not low SNR, not poor quality, no
             music or laughter, English, not a reverberant speaker. -> clean-audio.csv
  shares     What share of all errors falls in each kind of second, against its share of the
             words; and the errors beyond what the clean rate would give. -> error-shares.csv
  insertions Do engines add words where nobody speaks? Inserted tokens per minute in seconds
             with speech, some speech and none (Silero), in long silences and in music.
             -> insertions-by-speech.csv
  dose       Error rate against the continuous scores, in steps: pyannote's overlap
             probability and Brouhaha's SNR. A steady rise means the result does not hang on
             where a threshold was put. -> dose-response.csv
  engines    Is one engine hurt more than another by overlap, a speaker change or noise? The
             data-set model with engine-by-condition terms (Whisper the comparison),
             clustered by recording. -> engine-robustness.csv
  speakers   How much does the error rate vary by person, audio conditions held fixed?
             Observed errors over the errors the model (conditions and engine, no speaker
             term) expects, per speaker. Supreme Court justices by name; everyone else as a
             spread, without names. -> speakers.csv
  accents    EdAcc with finer first-language groups in the model. -> accent-edacc.csv
  labels     Checks of the labels that need no listening: the syllable counter against the
             reference's own syllables; the "uncertain language" spans; the "music" and
             "vehicle" labels in Supreme Court audio. -> label-checks.csv
             Also cuts 50 clips of doubtful labels to a local page for Noah
             (D:/.../full/label-listening/listen.html).
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import condition_model as cm  # noqa: E402
from master_tables import MASTER  # noqa: E402

FULL = MASTER.parent
CAPSTONE = Path(__file__).resolve().parents[2]
OUT = CAPSTONE / "findings" / "audio-conditions"
SEVERITY = Path("D:/scotus-corpus/experiments/severity")
COMMON = cm.COMMON
BAD = ["low or very low SNR", "poor quality", "music", "laughter", "not English", "reverberant speaker"]
KINDS = ["clean", "speaker change", "overlap", "other flagged"]
pd.set_option("display.width", 250)
_frame = None


def frame() -> pd.DataFrame:
    """condition_model's frame (one row per second) plus `kind`, a four-way split:
    overlap / speaker change (no overlap) / other flagged (a BAD condition, one speaker) / clean."""
    global _frame
    if _frame is None:
        s = cm.frame()
        flagged = s[BAD].sum(axis=1) > 0
        s["kind"] = np.select([s["overlap"] == 1, s["speaker change"] == 1, flagged],
                              ["overlap", "speaker change", "other flagged"], "clean")
        s["err4"] = sum(s[f"{e}_{k}"] for e in COMMON for k in "SDI")
        s["n4"] = sum(s[f"{e}_{k}"] for e in COMMON for k in "CSD")
        _frame = s
    return _frame


def pct(a, b) -> float | None:
    return round(100 * a / b, 2) if b else None


# ---------------------------------------------------------------- 1. serious errors

def serious() -> None:
    s = frame()[["corpus", "recording", "second", "overlap", "speaker change", *BAD]].copy()
    s["flag"] = (s[BAD].sum(axis=1) > 0).astype(int)
    s = s.sort_values(["recording", "second"]).reset_index(drop=True)
    first = s.groupby("recording", sort=False)["second"].agg(["idxmin", "size"])
    cum = {k: np.concatenate([[0], s[k].to_numpy().cumsum()]) for k in ["overlap", "speaker change", "flag"]}

    def kinds_of(t: pd.DataFrame) -> np.ndarray:
        off = t["recording"].map(first["idxmin"]).to_numpy()
        size = t["recording"].map(first["size"]).to_numpy()
        a = np.clip(np.floor(t["start"].to_numpy()).astype(int), 0, size - 1)
        b = np.clip(np.floor(t["end"].to_numpy()).astype(int), a, size - 1)
        got = {k: cum[k][off + b + 1] - cum[k][off + a] for k in cum}
        return np.select([got["overlap"] > 0, got["speaker change"] > 0, got["flag"] >= (b - a + 1) / 2],
                         ["overlap", "speaker change", "other flagged"], "clean")

    rows, located = [], []
    cols = ["corpus", "recording", "engine", "sentence", "start", "end", "status", "short", "negation",
            "distance", "contradiction"]
    for corpus in cm.CORPORA:
        t = pd.read_csv(SEVERITY / f"sentences-{corpus}.csv.gz", usecols=cols, dtype={"recording": str})
        t = t[t["engine"].isin(COMMON) & t["recording"].isin(first.index)].dropna(subset=["start", "end"])
        t["kind"] = kinds_of(t)
        reversal = t["negation"].astype(bool) & (t["contradiction"] > 0.5)
        t["changed"] = (t["status"] == "deleted") | (t["distance"] > 0.0917) | reversal
        located.append(t[["corpus", "recording", "engine", "sentence", "kind"]])
        long = t[~t["short"].astype(bool)]
        for kind, g in long.groupby("kind"):
            rows.append({"what": "all sentences of 4+ words (Measure 1)", "corpus": corpus, "kind": kind,
                         "sentences": len(g), "share_of_sentences_pct": pct(len(g), len(long)),
                         "with_an_error_pct": pct((g["status"] != "same").sum(), len(g)),
                         "changed_per_100": pct(g["changed"].sum(), len(g)),
                         "left_out_per_100": pct((g["status"] == "deleted").sum(), len(g))})
    located = pd.concat(located, ignore_index=True)

    # the judged sample: Sonnet's level for 3,008 error sentences drawn with known chances
    w = pd.read_csv(CAPSTONE / "findings" / "severity" / "sample-weights.csv", dtype={"recording": str})
    w = w[w["source"] == "sample"]
    a = pd.read_csv(CAPSTONE / "findings" / "judge" / "answers-claude-sonnet-5-5-sentences-v1.csv", dtype=str,
                    keep_default_na=False)

    def level(text: str):
        try:
            return int(json.loads(text)["severity"])
        except Exception:  # noqa: BLE001
            return None
    # The same rows as severity.answers("sonnet"): the latest valid answer to the meaning question
    # for each case (copied, not imported: severity.py's other imports are not in this environment).
    # Until 11 Dec 2026 this kept a case's first answer and did not filter; the two agreed then
    # (no case had two answers) and would part once a case was asked again.
    a = a[(a["ask"] == "meaning") & (a["valid"] == "True")].drop_duplicates("case", keep="last").copy()
    a["level"] = a["answer"].map(level)
    a = a.dropna(subset=["level"])
    j = w.merge(a[["case", "level"]], on="case").merge(located, on=["corpus", "recording", "engine", "sentence"])
    j["serious"] = j["level"] >= 3
    rng = np.random.default_rng(1210)
    for corpus, g in [("all", j), *j.groupby("corpus")]:
        total_w, serious_w = g["weight"].sum(), g.loc[g["serious"], "weight"].sum()
        for kind in KINDS:
            k = g[g["kind"] == kind]
            if not len(k):
                continue
            row = {"what": "judged sample of error sentences (Sonnet)", "corpus": corpus, "kind": kind,
                   "sentences": len(k), "rated_serious": int(k["serious"].sum()),
                   "share_of_error_sentences_pct": pct(k["weight"].sum(), total_w),
                   "share_of_serious_errors_pct": pct(k.loc[k["serious"], "weight"].sum(), serious_w),
                   "serious_pct_of_error_sentences": pct(k.loc[k["serious"], "weight"].sum(), k["weight"].sum())}
            if corpus == "all":
                idx = rng.integers(0, len(k), size=(2000, len(k)))
                wt, se = k["weight"].to_numpy()[idx], k["serious"].to_numpy()[idx]
                lo, hi = np.percentile(100 * (wt * se).sum(1) / wt.sum(1), [2.5, 97.5])
                row.update(serious_pct_lo=round(lo, 2), serious_pct_hi=round(hi, 2))
            rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "serious-by-audio.csv", index=False)
    print(out.to_string(index=False))
    print(f"judged sentences located: {len(j)} of {len(w)}")


# ---------------------------------------------------------------- 2, 3. clean audio; shares

def clean() -> None:
    s = frame()
    rows = []
    for corpus, g in s.groupby("corpus", observed=True):
        c = g["kind"] == "clean"
        for engine in cm.ALL_ENGINES:
            if g[f"{engine}_C"].isna().all():
                continue
            err = g[f"{engine}_S"] + g[f"{engine}_D"] + g[f"{engine}_I"]
            n = g[f"{engine}_C"] + g[f"{engine}_S"] + g[f"{engine}_D"]
            rows.append({"corpus": corpus, "engine": engine,
                         "clean_share_of_words_pct": pct(n[c].sum(), n.sum()),
                         "clean_share_of_seconds_with_words_pct": pct((c & (n > 0)).sum(), (n > 0).sum()),
                         "wer_all": pct(err.sum(), n.sum()), "wer_clean": pct(err[c].sum(), n[c].sum()),
                         "wer_not_clean": pct(err[~c].sum(), n[~c].sum()),
                         "errors_outside_clean_pct": pct(err[~c].sum(), err.sum())})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "clean-audio.csv", index=False)
    print(out.to_string(index=False))


def shares() -> None:
    s = frame()
    rows = []
    for corpus, g in [*s.groupby("corpus", observed=True), ("all", s)]:
        c = g["kind"] == "clean"
        base = g.loc[c, "err4"].sum() / g.loc[c, "n4"].sum()
        E, N = g["err4"].sum(), g["n4"].sum()

        def add(split: str, name: str, m) -> None:
            e, n = g.loc[m, "err4"].sum(), g.loc[m, "n4"].sum()
            rows.append({"corpus": corpus, "split": split, "seconds": name,
                         "share_of_words_pct": pct(n, N), "share_of_errors_pct": pct(e, E),
                         "wer": pct(e, n), "errors_beyond_clean_rate_pct_of_all_errors": pct(e - n * base, E)})
        for kind in KINDS:
            add("four kinds (add up to 100)", kind, g["kind"] == kind)
        for name in ["overlap", "speaker change", *BAD, "fast speech", "slow speech", "narrowband"]:
            add("each condition alone (they overlap)", name, g[name] == 1)
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "error-shares.csv", index=False)
    print(out[out["split"].str.startswith("four")].to_string(index=False))


# ---------------------------------------------------------------- 4. insertions and silence

def insertions() -> None:
    cols = ["corpus", "recording", "second", "sp_speech_prob_mean", "lab_pause_long_silence",
            "lab_pause_long_pause", "lab_events_music", "ref_tokens",
            *[f"{e}_{k}" for e in cm.ALL_ENGINES for k in "CSDI"]]
    s = pd.read_parquet(MASTER / "seconds.parquet", columns=cols)
    p = s["sp_speech_prob_mean"]
    s["state"] = np.select([p >= 0.5, p >= 0.1], ["speech", "some speech"], "no speech")
    groups = {"speech (Silero >= 0.5)": s["state"] == "speech",
              "some speech (0.1 to 0.5)": s["state"] == "some speech",
              "no speech (< 0.1)": s["state"] == "no speech",
              "long silence (5 s or more)": s["lab_pause_long_silence"] >= 0.5,
              "long pause (2 to 5 s)": s["lab_pause_long_pause"] >= 0.5,
              "music": s["lab_events_music"] >= 0.5}
    rows = []
    for corpus, g in s.groupby("corpus", observed=True):
        for engine in cm.ALL_ENGINES:
            if g[f"{engine}_C"].isna().all():
                continue
            ins = g[f"{engine}_I"].fillna(0)
            for name, mask in groups.items():
                m = mask.loc[g.index]
                # a burst: three or more inserted tokens in a second that has no reference token
                burst = (ins >= 3) & (g["ref_tokens"].fillna(0) == 0) & m
                rows.append({"corpus": corpus, "engine": engine, "seconds": name,
                             "hours": round(m.sum() / 3600, 2), "share_of_time_pct": pct(m.sum(), len(g)),
                             "inserted_tokens": int(ins[m].sum()),
                             "share_of_insertions_pct": pct(ins[m].sum(), ins.sum()),
                             "inserted_per_minute": round(60 * ins[m].sum() / m.sum(), 3) if m.sum() else None,
                             "bursts_3plus_no_reference": int(burst.sum()),
                             "bursts_per_hour": round(3600 * burst.sum() / m.sum(), 2) if m.sum() else None})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "insertions-by-speech.csv", index=False)
    show = out[out["seconds"].str.startswith(("speech", "no speech", "long silence"))]
    print(show.pivot_table(index=["corpus", "seconds"], columns="engine", values="inserted_per_minute").to_string())
    print(show.pivot_table(index=["corpus", "seconds"], columns="engine", values="share_of_insertions_pct").to_string())


# ---------------------------------------------------------------- 5. continuous scores

def dose() -> None:
    cols = ["corpus", "recording", "second", "pya_pya_overlap_prob_mean", "nz_snr_db_agreed",
            *[f"{e}_{k}" for e in COMMON for k in "CSDI"]]
    s = pd.read_parquet(MASTER / "seconds.parquet", columns=cols)
    s["err"] = sum(s[f"{e}_{k}"] for e in COMMON for k in "SDI")
    s["n"] = sum(s[f"{e}_{k}"] for e in COMMON for k in "CSD")
    f = frame()[["recording", "second", "kind"]]
    s = s.merge(f, on=["recording", "second"], how="left")
    rows = []
    specs = [("overlap probability (pyannote)", "pya_pya_overlap_prob_mean",
              [0, 0.01, 0.03, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 1.0001], None),
             ("SNR in dB (Brouhaha, where speech; capped at 30)", "nz_snr_db_agreed",
              [-100, 0, 5, 10, 15, 20, 25, 29.99, 100], None),
             ("SNR in dB, clean and other-flagged seconds only (no overlap, no speaker change)",
              "nz_snr_db_agreed", [-100, 0, 5, 10, 15, 20, 25, 29.99, 100],
              s["kind"].isin(["clean", "other flagged"]))]
    for score, col, edges, keep in specs:
        t = s if keep is None else s[keep]
        t = t.dropna(subset=[col])
        b = pd.cut(t[col], edges, right=False)
        for (corpus, step), g in t.groupby(["corpus", b], observed=True):
            if g["n"].sum() < 2000:
                continue
            rows.append({"score": score, "corpus": corpus, "from": round(step.left, 2),
                         "to": round(step.right, 2), "seconds": len(g), "ref_tokens": int(g["n"].sum()),
                         "wer": pct(g["err"].sum(), g["n"].sum())})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "dose-response.csv", index=False)
    for score, g in out.groupby("score", sort=False):
        print(score)
        print(g.pivot_table(index=["from", "to"], columns="corpus", values="wer").to_string())


# ---------------------------------------------------------------- 6. engines

def engines() -> None:
    s = frame()
    rows = []
    for corpus in cm.CORPORA:
        g = s[s["corpus"] == corpus]
        c = cm.cells(g, COMMON, cm.GROUPS[corpus])
        X, meaning, _ = cm.design(c, cm.GROUPS[corpus], corpus)
        feats = {"overlap": c["turns"].str.startswith("overlap"),
                 "speaker change only": c["turns"] == "speaker change only",
                 "low or very low SNR": c["low or very low SNR"] == 1}
        added = {}
        for name, mask in feats.items():
            if not any(t == ("turns" if "SNR" not in name else name) or t == name
                       for t, _ in meaning.values()) or c.loc[mask, "n"].sum() < 4 * cm.MIN_TOKENS:
                continue
            for engine in ["Qwen3", "Parakeet", "Nemotron"]:
                col = f"{engine} x {name}"
                X[col] = ((c["engine"] == engine) & mask).astype(float).to_numpy()
                added[col] = (engine, name)
        res = cm.fit(X, c)
        names, ci = list(X.columns), res.conf_int()
        for col, (engine, name) in added.items():
            i = names.index(col)
            rows.append({"corpus": corpus, "condition": name, "engine": engine, "against": "Whisper",
                         "extra_ratio": round(float(np.exp(res.params[i])), 3),
                         "lo": round(float(np.exp(ci[i][0])), 3), "hi": round(float(np.exp(ci[i][1])), 3),
                         "p": float(f"{res.pvalues[i]:.3g}")})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "engine-robustness.csv", index=False)
    print(out.to_string(index=False))


# ---------------------------------------------------------------- 7. speakers

JUSTICE_FIX = {"CHIEF JUSTICE ROBERT": "CHIEF JUSTICE ROBERTS", "CHIEF JUSTICE": "CHIEF JUSTICE ROBERTS",
               "JUSTICE SOTOYMAYOR": "JUSTICE SOTOMAYOR", "JUSTICE BREY ER": "JUSTICE BREYER"}


def speakers() -> None:
    s = frame()
    rows = []
    rng = np.random.default_rng(1210)
    for corpus in cm.CORPORA:
        g = s[s["corpus"] == corpus].copy()
        sp = g["speaker"].replace(JUSTICE_FIX)
        # Earnings-22 numbers its speakers afresh in every call
        g["person"] = (g["recording"].astype(str) + ":" + sp) if corpus == "earnings22" else sp
        c = cm.cells(g, COMMON, ["turns", "person"])
        X, _, _ = cm.design(c, ["turns"], corpus)
        res = cm.fit(X, c)
        c["expected"] = c["n"].to_numpy() * np.exp(X.to_numpy() @ res.params)
        per = c.groupby(["person", "recording"], observed=True)[["err", "n", "expected"]].sum().reset_index()
        tot = per.groupby("person")[["err", "n", "expected"]].sum()
        tot["recordings"] = per.groupby("person")["recording"].nunique()
        tot["wer"] = 100 * tot["err"] / tot["n"]
        tot["ratio"] = tot["err"] / tot["expected"]
        big = tot[(tot["n"] >= 4 * 3000) & (tot.index != "") & ~tot.index.str.lower().isin(["misc"])]

        def spread(name: str, t: pd.DataFrame) -> None:
            q = t["ratio"].quantile([0.1, 0.25, 0.5, 0.75, 0.9])
            rows.append({"corpus": corpus, "who": name, "speakers": len(t),
                         "ratio_min": round(t["ratio"].min(), 2), "ratio_p10": round(q[0.1], 2),
                         "ratio_p25": round(q[0.25], 2), "ratio_median": round(q[0.5], 2),
                         "ratio_p75": round(q[0.75], 2), "ratio_p90": round(q[0.9], 2),
                         "ratio_max": round(t["ratio"].max(), 2)})
        if corpus == "scotus":
            justices = big[big.index.str.contains("JUSTICE")]
            for name, r in justices.sort_values("ratio").iterrows():
                p = per[per["person"] == name]
                idx = rng.integers(0, len(p), size=(1000, len(p)))
                b = p["err"].to_numpy()[idx].sum(1) / p["expected"].to_numpy()[idx].sum(1)
                lo, hi = np.percentile(b, [2.5, 97.5])
                rows.append({"corpus": corpus, "who": name.title(), "speakers": 1,
                             "recordings": int(r["recordings"]), "ref_tokens": int(r["n"] / 4),
                             "wer": round(r["wer"], 2), "ratio": round(r["ratio"], 3),
                             "ratio_lo": round(lo, 3), "ratio_hi": round(hi, 3)})
            spread("justices (3,000+ words each)", justices)
            spread("advocates (3,000+ words each)", big[~big.index.str.contains("JUSTICE")])
        elif corpus == "coraal":
            spread("interviewees (3,000+ words each)", big[~big.index.str.lower().str.contains("_int_")])
            spread("interviewers (3,000+ words each)", big[big.index.str.lower().str.contains("_int_")])
        else:
            spread("speakers (3,000+ words each)", big)
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "speakers.csv", index=False)
    print(out.to_string(index=False))


# ---------------------------------------------------------------- 8. EdAcc accent groups

L1_GROUPS = [
    ("South Asian", ["hindi", "urdu", "sinhalese", "nepali", "marathi", "punjabi", "konkani"]),
    ("East and Southeast Asian", ["vietnamese", "mandarin", "chinese", "korean", "japanese", "indonesian",
                                  "bahasa", "hokkien", "filipino", "tagalog"]),
    ("Romance", ["italian", "spanish", "catalan", "french", "romanian", "portuguese"]),
    ("Slavic and Baltic", ["bulgarian", "polish", "lithuanian", "russian", "czech", "macedonia", "montenegrin"]),
    ("other European", ["german", "dutch", "icelandic", "maltese", "greek"]),
    ("African", ["igbo", "yoruba", "twi", "fante", "shona", "swahili"]),
    ("Caribbean", ["creole", "patois"]),
    ("Arabic and Hebrew", ["arabic", "hebrew"]),
]


def l1_group(text: str) -> str:
    low = str(text).lower()
    for name, keys in L1_GROUPS:
        if any(k in low for k in keys):
            return name
    return "English only" if low.strip() == "english" else "other"


def accents() -> None:
    b = pd.read_csv(cm.EDACC_BACKGROUND, encoding="latin-1")
    first = next(c for c in b.columns if "first language" in c)
    b["l1_group"] = b[first].fillna("").map(l1_group)
    print(b["l1_group"].value_counts().to_string())
    s = frame()
    g = s[s["corpus"] == "edacc"].merge(b[["PARTICIPANT_ID", "l1_group"]], left_on="speaker",
                                        right_on="PARTICIPANT_ID", how="left")
    g["l1_group"] = g["l1_group"].fillna("other")
    cm.REFERENCE["l1_group"] = {"edacc": "English only"}
    c = cm.cells(g, COMMON, ["turns", "l1_group", "gender"])
    rows = cm.run_model(c, ["turns", "l1_group", "gender"], "edacc", "data set", "4 engines", reps=300,
                        rng=np.random.default_rng(1210))
    out = pd.DataFrame(rows)
    out = out[out["term"] == "l1_group"].drop(columns=["model", "engine", "term"])
    n = b.groupby("l1_group").size().rename("speakers")
    out = out.merge(n, left_on="level", right_index=True)
    out.to_csv(OUT / "accent-edacc.csv", index=False)
    print(out.to_string(index=False))


# ---------------------------------------------------------------- 9. label checks

def syllables(word: str) -> int:
    """A rough count of a written word's syllables: groups of vowels, a final silent e dropped."""
    w = re.sub(r"[^a-z]", "", str(word).lower())
    if not w:
        return 0
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and not w.endswith(("le", "ee")) and n > 1:
        n -= 1
    return max(n, 1)


def labels() -> None:
    import pyarrow.compute as pc  # noqa: PLC0415
    import pyarrow.dataset as ds  # noqa: PLC0415
    rows = []

    def add(check: str, corpus: str, what: str, value, note: str = "") -> None:
        rows.append({"check": check, "corpus": corpus, "what": what, "value": value, "note": note})

    # (a) the syllable counter against the reference's own syllables, in clean seconds
    w = ds.dataset(MASTER / "words.parquet").to_table(
        columns=["recording", "ref", "start"],
        filter=(pc.field("engine") == "Whisper") & (pc.field("op") != "I")).to_pandas().dropna(subset=["start"])
    w["second"] = np.floor(w["start"]).astype("int64")
    w["syl"] = w["ref"].map(syllables)
    per = w.groupby(["recording", "second"], observed=True)["syl"].sum().rename("ref_syllables").reset_index()
    v = pd.read_parquet(MASTER / "seconds.parquet",
                        columns=["corpus", "recording", "second", "vc_syllable_rate_5s", "vc_syllables"])
    v["second"] = v["second"].astype("int64")
    v = v.merge(per, on=["recording", "second"], how="left").fillna({"ref_syllables": 0})
    v = v.sort_values(["recording", "second"])
    v["ref_rate_5s"] = v.groupby("recording", observed=True)["ref_syllables"].transform(
        lambda x: x.rolling(5, center=True, min_periods=5).mean())
    f = frame()[["recording", "second", "kind", "fast speech", "slow speech"]]
    v = v.merge(f, on=["recording", "second"])
    for corpus, g in v.groupby("corpus", observed=True):
        k = g[(g["kind"] == "clean")].dropna(subset=["vc_syllable_rate_5s", "ref_rate_5s"])
        k = k[k["ref_rate_5s"] > 0]
        add("syllable counter", corpus, "Spearman correlation, counter's rate against the reference's (5 s, clean seconds)",
            round(k["vc_syllable_rate_5s"].corr(k["ref_rate_5s"], method="spearman"), 3), f"{len(k):,} seconds")
        add("syllable counter", corpus, "median syllables a second: counter / reference",
            f"{k['vc_syllable_rate_5s'].median():.2f} / {k['ref_rate_5s'].median():.2f}")
        for name, m in [("fast speech", k["fast speech"] == 1), ("slow speech", k["slow speech"] == 1),
                        ("neither", (k["fast speech"] == 0) & (k["slow speech"] == 0))]:
            add("syllable counter", corpus, f"reference syllables a second where labelled {name}",
                round(k.loc[m, "ref_rate_5s"].mean(), 2), f"{int(m.sum()):,} seconds")

    # (b) "uncertain language" spans
    lang = pd.read_csv(FULL / "spans-language.csv.gz", dtype={"recording": str})
    corp = pd.read_csv(FULL / "list.csv", dtype={"recording": str}).set_index("recording")["corpus"]
    lang["corpus"] = lang["recording"].map(corp)
    lang["s"] = lang["end"] - lang["start"]
    hours = frame().groupby("corpus", observed=True).size() / 3600
    sec = pd.read_parquet(MASTER / "seconds.parquet",
                          columns=["corpus", "recording", "second", "lab_language_uncertain_language"])
    sec["second"] = sec["second"].astype("int64")
    sec = sec.merge(frame()[["recording", "second", "kind", "err4", "n4"]], on=["recording", "second"])
    for corpus, g in lang[lang["label"] == "uncertain language"].groupby("corpus"):
        add("uncertain language", corpus, "spans / seconds / share of the audio",
            f"{len(g):,} / {g['s'].sum():,.0f} s / {100 * g['s'].sum() / 3600 / hours[corpus]:.1f}%")
        add("uncertain language", corpus, "most frequent top languages",
            ", ".join(f"{k} {n}" for k, n in g["value"].value_counts().head(6).items()))
        k = sec[(sec["corpus"] == corpus) & (sec["kind"] == "clean")]
        m = k["lab_language_uncertain_language"] >= 0.5
        add("uncertain language", corpus, "WER in clean seconds: uncertain language / not",
            f"{pct(k.loc[m, 'err4'].sum(), k.loc[m, 'n4'].sum())} / {pct(k.loc[~m, 'err4'].sum(), k.loc[~m, 'n4'].sum())}",
            f"{int(m.sum()):,} seconds uncertain")

    # (c) "music" and "vehicle" in Supreme Court audio
    ev = pd.read_csv(FULL / "spans-events.csv.gz", dtype={"recording": str})
    ev["corpus"] = ev["recording"].map(corp)
    length = frame().groupby("recording", observed=True)["second"].max()
    for label in ["music", "vehicle"]:
        g = ev[(ev["corpus"] == "scotus") & (ev["label"] == label)].copy()
        g["s"] = g["end"] - g["start"]
        g["where"] = g["start"] / g["recording"].map(length)
        add(f"Supreme Court '{label}'", "scotus", "spans / seconds / recordings with any",
            f"{len(g):,} / {g['s'].sum():,.0f} s / {g['recording'].nunique()} of 258")
        add(f"Supreme Court '{label}'", "scotus", "confident spans (peak 0.5 or more)", int((~g["uncertain"]).sum()))
        add(f"Supreme Court '{label}'", "scotus", "spans in the first 30 s / the last 30 s of the recording",
            f"{int((g['start'] < 30).sum())} / {int((g['start'] > g['recording'].map(length) - 30).sum())}")
        top = g.groupby("recording")["s"].sum().sort_values(ascending=False)
        add(f"Supreme Court '{label}'", "scotus", "share of its seconds in the 10 recordings with most",
            f"{100 * top.head(10).sum() / top.sum():.0f}%")
        add(f"Supreme Court '{label}'", "scotus", "median span length, seconds", round(g["s"].median(), 1))
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "label-checks.csv", index=False)
    print(out.to_string(index=False))
    label_clips(lang, ev)


def label_clips(lang: pd.DataFrame, ev: pd.DataFrame) -> None:
    """50 clips of labels nobody has heard, on a local page for Noah."""
    from overlap_listening import cut  # noqa: PLC0415
    import overlap_listening as ol  # noqa: PLC0415
    out_dir = FULL / "label-listening"
    (out_dir / "clips").mkdir(parents=True, exist_ok=True)
    ol.OUT = out_dir
    voice = pd.read_csv(FULL / "spans-voice.csv.gz", dtype={"recording": str})
    corp = pd.read_csv(FULL / "list.csv", dtype={"recording": str}).set_index("recording")
    voice["corpus"] = voice["recording"].map(corp["corpus"])
    picks = []
    for name, table, n in [
            ("music", ev[(ev["corpus"] == "scotus") & (ev["label"] == "music")], 10),
            ("vehicle", ev[(ev["corpus"] == "scotus") & (ev["label"] == "vehicle")], 10),
            ("not English", lang[(lang["label"] == "not English")], 10),
            ("uncertain language", lang[lang["label"] == "uncertain language"], 10),
            ("fast speech", voice[voice["label"] == "fast speech"], 5),
            ("slow speech", voice[voice["label"] == "slow speech"], 5)]:
        t = table.sample(frac=1, random_state=1210).drop_duplicates("recording").head(n).copy()
        t["question"] = name
        picks.append(t)
    picks = pd.concat(picks, ignore_index=True).sample(frac=1, random_state=1211).reset_index(drop=True)
    blocks = []
    for i, r in enumerate(picks.to_dict("records"), 1):
        a, b = max(0.0, r["start"] - 1.5), min(r["end"] + 1.5, r["start"] + 12)
        cut(corp.loc[r["recording"], "file"], a, b, f"{i:02d}.wav")
        radios = "".join(f"<label><input type='radio' name='q{i}' value='{v}'> {v}</label> "
                         for v in ["right", "wrong", "partly", "cannot tell"])
        blocks.append(
            f"<section><h2>{i}. {html.escape(r['question'])}</h2><p>{html.escape(str(corp.loc[r['recording'], 'corpus']))} "
            f"{html.escape(r['recording'])}, {r['start']:.1f} to {r['end']:.1f} s. Value: {html.escape(str(r['value']))}."
            f"</p><audio controls preload='none' src='clips/{i:02d}.wav'></audio>"
            f"<p class='why'>{html.escape(str(r['reason']))}</p><div>Is the label right? {radios}"
            f"<input type='text' name='n{i}' size='40' placeholder='what you hear'></div></section>")
    picks.insert(0, "clip", range(1, len(picks) + 1))
    picks[["clip", "question", "recording", "start", "end", "value", "confidence"]].to_csv(
        OUT / "label-sample.csv", index=False)
    script = """
const KEY='label-listening-v1',N=%d;const saved=JSON.parse(localStorage.getItem(KEY)||'{}');
function store(){const a={};for(let i=1;i<=N;i++){const r=document.querySelector(`input[name=q${i}]:checked`);
a[i]={answer:r?r.value:'',note:document.querySelector(`input[name=n${i}]`).value};}
localStorage.setItem(KEY,JSON.stringify(a));document.getElementById('done').textContent=
Object.values(a).filter(x=>x.answer).length+' of '+N+' answered';return a;}
for(const [i,v] of Object.entries(saved)){document.querySelectorAll(`input[name=q${i}]`).forEach(r=>{if(r.value===v.answer)r.checked=true;});
const n=document.querySelector(`input[name=n${i}]`);if(n)n.value=v.note||'';}
document.addEventListener('change',store);store();
document.getElementById('save').onclick=()=>{const a=store();let csv='clip,answer,note\\n';
for(let i=1;i<=N;i++)csv+=`${i},${a[i].answer},"${a[i].note.replace(/"/g,'""')}"\\n`;
const l=document.createElement('a');l.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));
l.download='label-answers.csv';l.click();};""" % len(picks)
    (out_dir / "listen.html").write_text(
        "<!doctype html><meta charset='utf-8'><title>Audio labels to check by ear</title><style>"
        "body{font:15px system-ui;margin:2em auto;max-width:900px;line-height:1.5}section{border-top:2px solid #999;"
        "padding:1em 0}.why{color:#555;font-size:13px}#bar{position:sticky;top:0;background:#fff;padding:8px 0}"
        "</style><h1>Audio labels to check by ear</h1><p>50 labels the tools made that nobody has heard, drawn at "
        "random. Each clip has a second and a half either side (12 s at most). Say whether the label is right.</p>"
        "<div id='bar'><button id='save'>Download answers (CSV)</button> <span id='done'></span></div>"
        + "".join(blocks) + f"<script>{script}</script>", encoding="utf-8")
    print(f"{len(picks)} clips -> {out_dir / 'listen.html'}")


STEPS = {"serious": serious, "clean": clean, "shares": shares, "insertions": insertions, "dose": dose,
         "engines": engines, "speakers": speakers, "accents": accents, "labels": labels}


def main() -> None:
    names = sys.argv[1:] or list(STEPS)
    for name in names:
        if name not in STEPS:
            sys.exit(f"unknown step {name!r}; steps: {', '.join(STEPS)}")
    for name in names:
        print(f"\n===== {name} =====")
        STEPS[name]()


if __name__ == "__main__":
    main()
