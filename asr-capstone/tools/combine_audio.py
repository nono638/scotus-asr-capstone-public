"""Hypothesis 16: does a combining model do better when it can also hear the audio?

The plan is hypothesis-tests.md, "Hypothesis 16" (written 13 Dec 2026, before this ran). Noah's
idea (12 and 13 Dec): the models that combine the engines never saw the audio quality; some
engines may do better under some conditions, and a model might find that out. A quick table on
12 Dec suggested a small gain but fitted nothing. This fits the model.

What is compared
----------------
Two models, built by the recipe of hypothesis 14 (tools/combine_model.py: the same candidates
at every slot where the four engines disagree, the same grid of settings, the same folds, the
same seed) on the same recordings:

  text    sees the 24 features of hypothesis 14 (the engines' words and Qwen3's word times)
  audio   sees those and AUDIO below: what the audio-condition tools measured in the second
          the slot falls in, and over the five seconds around it

Neither reads the record. The audio values come from the audio alone
(findings/audio-conditions/README.md). A slot's time is the start of Qwen3's word there (at a
gap, of its next word); where Qwen3's word has no time, it is filled in from its neighbours.

The candidates are built afresh for both models, not taken from hypothesis 14's cache: five of
the 130 explore-half recordings give different candidates today (Nemotron's transcripts were
repaired on 8 Dec), and the comparison has to be like for like.

The sets
--------
  explore          the Supreme Court explore half: training, with cross-validation inside it
  ot2016, ot2018   October Terms 2016 and 2018 together: the test, once
  confirm          reported as "already seen", not a test

Steps
-----
  python tools/combine_audio.py seconds          the audio columns of the two per-second tables,
                                                 Supreme Court only (cached outside the repository)
  python tools/combine_audio.py build explore    the candidates, each with its time and its audio
  python tools/combine_audio.py cv               5-fold cross-validation, whole recordings in a
                                                 fold; every setting of combine_model.GRID and
                                                 MARGINS, for each of the two feature lists
  python tools/combine_audio.py fit              the best setting of each list, refitted on the
                                                 whole explore half, saved with its hash
  python tools/combine_audio.py describe         what a forest with the audio leans on
  python tools/combine_audio.py build ot2016     (and ot2018, confirm), then
  python tools/combine_audio.py apply ot2016     the two frozen models scored (and ot2018, confirm)
  python tools/combine_audio.py report           the test and the descriptions (result.csv)
  python tools/combine_audio.py same-family      added after the result: each kind of model with and
                                                 without the audio (same-family.csv; a description)

Writes findings/combine-audio/: word-counts.json, fill.json, cv.csv, cv-recordings.csv,
chosen.json, importances.csv, recordings-<set>.csv, result.csv, same-family.csv. The two fitted models are kept
beside the cached candidates, outside the repository (they hold the record, and are tens of
MB); chosen.json holds their hashes and `fit` rebuilds them from the seed.
"""
from __future__ import annotations

import os

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"       # processor only

import argparse
import json
import math
import pickle
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import combine  # noqa: E402
import combine_model as cm  # noqa: E402
import lineup  # noqa: E402

OUT = lineup.FINDINGS / "combine-audio"
SEED = cm.SEED
FOLDS = cm.FOLDS

#: Which per-second table holds each set's audio (tools/audio_conditions/master_tables.py).
TABLE_OF = {"explore": "full", "confirm": "full", "ot2016": "heldout", "ot2018": "heldout"}
TEST = ["ot2016", "ot2018"]
SEEN = ["confirm"]

#: Read in the second the slot falls in. Fixed in the plan. Nothing here comes from the record:
#: the per-second table's error counts and its ref_tokens column are never read.
AT = [
    "pya_pya_overlap_prob_mean",    # pyannote: chance two people are speaking at once
    "pya_pya_overlap_prob_max",
    "pya_pya_count_mean",           # pyannote: expected number of people speaking
    "pya_pya_speech_prob_mean",     # pyannote: chance anyone is speaking
    "spk_overlap_s",                # seconds of the second in overlapping turns
    "spk_speakers_active",          # speakers with a turn in the second
    "n_speaker_changes",            # speaker changes that start in the second
    "sp_speech_prob_mean",          # Silero: chance of speech
    "sp_level_vs_recording_db",     # loudness against the recording's own level
    "nz_snr_db",                    # Brouhaha: speech against background, dB
    "nz_c50_db",                    # Brouhaha: echo (lower is more reverberant)
    "nz_other_speech",              # Brouhaha hears speech the other tools do not
    "vc_syllable_rate_5s",          # syllables a second over five seconds
    "vc_f0_median_hz",              # pitch
    "vc_above4k_db",                # energy above 4 kHz (low on telephone-band audio)
    "vc_speech_level_vs_recording_db",
    "q_dnsmos_ovrl",                # DNSMOS overall quality, per 10 s window
    "q_squim_stoi",                 # SQUIM's estimate of intelligibility, per 10 s window
    "q_squim_si_sdr",               # SQUIM's estimate of speech against distortion, per 10 s window
    "ev_laughter",                  # PANNs sound events
    "ev_cough",
    "ev_music_any",
    "lg_english_prob",              # chance the language is English
]
#: Also read as the mean over the five seconds centred on the slot's second.
NEAR = [
    "pya_pya_overlap_prob_mean",
    "pya_pya_count_mean",
    "n_speaker_changes",
    "sp_speech_prob_mean",
    "nz_snr_db",
]
#: Measured once per 10 s window and written on the window's first second: spread forward.
WINDOWED = ["q_dnsmos_ovrl", "q_squim_stoi", "q_squim_si_sdr"]

AUDIO = [f"at_{c}" for c in AT] + [f"near_{c}" for c in NEAR]
ARMS = {"text": list(cm.FEATURES), "audio": list(cm.FEATURES) + AUDIO}
ARM_NAMES = {"text": "text only (hypothesis 14's features)", "audio": "text and audio"}

WORTH_IT = 0.02     # the smallest gain over the text-only model worth the added complexity, set beforehand


def cache_dir() -> Path:
    return lineup.scotus_root() / "experiments" / "combine-audio"


def seconds_csv(table: str) -> Path:
    return lineup.scotus_root() / "experiments" / "audio-conditions" / table / "master" / "seconds.csv.gz"


# ---------------------------------------------------------------- the audio, per second

def seconds_step() -> None:
    """The audio columns of the two per-second tables, Supreme Court rows only, one array per
    recording: row s is second s. Windowed values are spread forward over their window."""
    cache_dir().mkdir(parents=True, exist_ok=True)
    for table in sorted(set(TABLE_OF.values())):
        started = time.monotonic()
        t = pd.read_csv(seconds_csv(table), usecols=["corpus", "part", "recording", "second"] + AT,
                        dtype={"recording": str, "part": str, "corpus": str}, low_memory=False)
        t = t[t.corpus == "scotus"]
        got = {}
        for (part, recording), g in t.groupby(["part", "recording"], observed=True):
            g = g.sort_values("second")
            second = g["second"].to_numpy().astype(int)
            values = np.full((second.max() + 1, len(AT)), np.nan)
            values[second] = g[AT].to_numpy(dtype=float)
            frame = pd.DataFrame(values, columns=AT)
            frame[WINDOWED] = frame[WINDOWED].ffill(limit=9)
            near = frame[NEAR].rolling(5, center=True, min_periods=1).mean()
            got[part, recording] = np.hstack([frame.to_numpy(), near.to_numpy()])
        with open(cache_dir() / f"seconds-{table}.pkl", "wb") as stream:
            pickle.dump(got, stream)
        print(f"{table}: {len(got)} recordings, {sum(len(v) for v in got.values()):,} seconds, "
              f"{len(AUDIO)} audio values ({(time.monotonic() - started) / 60:.1f} min)", flush=True)


# ---------------------------------------------------------------- the candidates, with a time

def slot_times(job: dict) -> np.ndarray:
    """The time of every slot of one recording, in the order combine_model.candidates numbers
    its places: the start of Qwen3's word there (at a gap, of the word after it)."""
    lined, tokens, _ = combine.four(job)
    al, timed = lined[combine.PIVOT][2], lined[combine.PIVOT][3]
    start = np.array([timed[k].start if timed[k].start is not None else np.nan
                      for k in al.hypothesis.source_index], dtype=float)
    n = len(start)
    known = np.isfinite(start)
    if known.any() and not known.all():
        start = np.interp(np.arange(n), np.flatnonzero(known), start[known])
    elif not known.any():
        start = np.zeros(n)
    return np.array([start[min(i, n - 1)] for _, i, _ in combine.slots(tokens)])


def timed_candidates(job: dict) -> dict:
    res = cm.candidates(job)
    times = slot_times(job)
    assert len(times) == len(res["outputs"]), (job["docket"], len(times), len(res["outputs"]))
    rows = res["rows"].sort_values(["slot", "letter"], kind="stable").reset_index(drop=True)
    rows["time"] = times[rows.place.to_numpy()]
    res["rows"] = rows
    return res


def build(which: str, workers: int) -> None:
    jobs = cm.jobs_for(which)
    print(f"{which}: {len(jobs)} recordings", flush=True)
    started = time.monotonic()
    got = []
    with ProcessPoolExecutor(workers) as pool:
        for k, res in enumerate(pool.map(timed_candidates, jobs, chunksize=2), 1):
            got.append(res)
            if k % 20 == 0:
                print(f"  {k}/{len(jobs)}  {(time.monotonic() - started) / 60:.1f} min", flush=True)
    with open(cache_dir() / f"seconds-{TABLE_OF[which]}.pkl", "rb") as stream:
        audio = pickle.load(stream)
    outside = 0
    for r in got:
        values = audio[r["part"], r["recording"]]            # a KeyError here means no audio labels
        second = np.floor(r["rows"]["time"].to_numpy()).astype(int)
        outside += int(((second < 0) | (second >= len(values))).sum())
        picked = values[second.clip(0, len(values) - 1)]
        r["rows"] = pd.concat([r["rows"], pd.DataFrame(picked, columns=AUDIO)], axis=1)
    cache_dir().mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    if which == "explore":
        counts: Counter = Counter()
        for r in got:
            counts.update(r["qwen3_counts"])
        (OUT / "word-counts.json").write_text(json.dumps(dict(counts.most_common()), ensure_ascii=False),
                                              encoding="utf-8")
        every = pd.concat([r["rows"][AUDIO] for r in got])
        fill = {c: float(every[c].median()) for c in AUDIO}
        missing = {c: float(every[c].isna().mean()) for c in AUDIO}
        (OUT / "fill.json").write_text(json.dumps({"median": fill, "share_missing_explore": missing}, indent=1),
                                       encoding="utf-8")
    with open(cache_dir() / f"{which}.pkl", "wb") as stream:
        pickle.dump(got, stream)
    rows = sum(len(r["rows"]) for r in got)
    slots = sum(r["rows"].slot.nunique() for r in got)
    print(f"{which}: {slots:,} disputed slots, {rows:,} candidates, {outside:,} timed outside the audio table "
          f"-> {cache_dir() / (which + '.pkl')}")


def read(which: str) -> tuple[list[dict], pd.DataFrame]:
    """The cached recordings and one table of all their candidates, with the word-count
    features, and the audio's missing values filled with the explore half's medians."""
    with open(cache_dir() / f"{which}.pkl", "rb") as stream:
        recs = pickle.load(stream)
    counts = json.loads((OUT / "word-counts.json").read_text(encoding="utf-8"))
    fill = json.loads((OUT / "fill.json").read_text(encoding="utf-8"))["median"]
    parts = []
    for k, r in enumerate(recs):
        t = r["rows"].copy()
        t["rec"] = k
        parts.append(t)
    table = pd.concat(parts, ignore_index=True)
    table["common"] = [math.log1p(counts.get(w, 0)) for w in table["first"]]
    table["qwen3_common"] = [math.log1p(counts.get(w, 0)) for w in table["qwen3_text"]]
    table[AUDIO] = table[AUDIO].fillna(fill)
    return recs, table


# ---------------------------------------------------------------- cross-validation

def cross_validate(workers: int) -> None:
    recs, table = read("explore")
    y = table["right"].to_numpy()
    fold = cm.folds(len(recs))
    row_fold = fold[table.rec.to_numpy()]
    print(f"explore: {len(recs)} recordings, {table.slot.groupby(table.rec).nunique().sum():,} disputed slots, "
          f"{len(table):,} candidates, {y.mean():.3f} of them right", flush=True)
    results, per_recording = [], []
    with ProcessPoolExecutor(workers) as pool:
        qwen3 = cm.score(recs, table.iloc[:0][["rec", "place", "text"]], pool)
        per_recording.append(qwen3.assign(arm="-", model="Qwen3 alone", margin=np.nan))
        results.append({"arm": "-", "family": "Qwen3 alone", "model": "Qwen3 alone", "margin": np.nan,
                        "error_rate": cm.rate(qwen3), "changed": 0})
        print(f"Qwen3 alone {cm.rate(qwen3):.4f}", flush=True)
        for arm, features in ARMS.items():
            X = table[features].to_numpy(dtype=float)
            for family, settings in cm.GRID.items():
                for setting in settings:
                    started = time.monotonic()
                    chance = np.zeros(len(table))
                    for f in range(FOLDS):
                        model = cm.make(family, setting).fit(X[row_fold != f], y[row_fold != f])
                        chance[row_fold == f] = model.predict_proba(X[row_fold == f])[:, 1]
                    name = cm.name_of(family, setting)
                    loss = float(-np.mean(np.where(y == 1, np.log(chance.clip(1e-9)), np.log((1 - chance).clip(1e-9)))))
                    for margin in cm.MARGINS:
                        s = cm.score(recs, cm.choose(table, chance, margin), pool)
                        per_recording.append(s.assign(arm=arm, model=name, margin=margin))
                        results.append({"arm": arm, "family": family, "model": name, "margin": margin,
                                        "error_rate": cm.rate(s), "changed": int(s.changed.sum()), "log_loss": loss})
                        print(f"{arm:5s} {name:34s} margin {margin:4.2f}  {cm.rate(s):.4f}  "
                              f"changed {int(s.changed.sum()):,}", flush=True)
                    print(f"   ({(time.monotonic() - started) / 60:.1f} min)", flush=True)
    pd.DataFrame(results).to_csv(OUT / "cv.csv", index=False)
    pd.concat(per_recording).drop(columns="rec").to_csv(OUT / "cv-recordings.csv", index=False)


# ---------------------------------------------------------------- the two chosen models

def best_of(cv: pd.DataFrame, arm: str) -> pd.Series:
    """The arm's setting with the lowest cross-validated error rate (ties: the earlier row)."""
    models = cv[cv.arm == arm]
    return models.loc[models.error_rate.idxmin()]


def model_path(arm: str) -> Path:
    return cache_dir() / f"model-{arm}.joblib"


def fit() -> None:
    import joblib
    recs, table = read("explore")
    y = table["right"].to_numpy()
    cv = pd.read_csv(OUT / "cv.csv")
    note = {"trained_on": "Supreme Court explore half", "recordings": len(recs),
            "candidates": int(len(table)), "seed": SEED, "audio_features": AUDIO}
    for arm, features in ARMS.items():
        row = best_of(cv, arm)
        family, setting = cm.setting_of(row.model)
        X = table[features].to_numpy(dtype=float)
        model = cm.make(family, setting).fit(X, y)
        joblib.dump(model, model_path(arm), compress=3)
        note[arm] = {"name": row.model, "family": family, "setting": setting, "margin": float(row.margin),
                     "features": features, "cross_validated_error_rate": float(row.error_rate),
                     "file": model_path(arm).name, "in_repository": False,
                     "sha256": cm.sha(model_path(arm)),
                     "megabytes": round(model_path(arm).stat().st_size / 1e6, 2),
                     "explore_predictions_sha256": cm.chances_sha(model.predict_proba(X)[:, 1])}
        print(f"{arm}: {row.model}, margin {row.margin}, cross-validated {row.error_rate:.4f}, "
              f"{note[arm]['megabytes']} MB, sha256 {note[arm]['sha256'][:12]}")
    note["word_counts_sha256"] = cm.sha(OUT / "word-counts.json")
    note["fill_sha256"] = cm.sha(OUT / "fill.json")
    (OUT / "chosen.json").write_text(json.dumps(note, indent=1), encoding="utf-8")


def apply(which: str, workers: int) -> None:
    """Qwen3 alone, the frozen trust table and the two frozen models on one set."""
    import joblib
    recs, table = read(which)
    note = json.loads((OUT / "chosen.json").read_text(encoding="utf-8"))
    out = pd.DataFrame({"recording": [r["recording"] for r in recs], "part": [r["part"] for r in recs],
                        "words": [len(r["ref"]) for r in recs]})
    with ProcessPoolExecutor(workers) as pool:
        ways = {"qwen3": table.iloc[:0][["rec", "place", "text"]],
                "table": cm.table_choice(table, combine.read_table("scotus"))}
        for arm, features in ARMS.items():
            assert cm.sha(model_path(arm)) == note[arm]["sha256"], f"the {arm} model is not the frozen one"
            assert features == note[arm]["features"]
            chance = joblib.load(model_path(arm)).predict_proba(table[features].to_numpy(dtype=float))[:, 1]
            ways[arm] = cm.choose(table, chance, note[arm]["margin"])
        for label, chosen in ways.items():
            s = cm.score(recs, chosen, pool)
            for k in ["wrong", "left_out", "added"]:
                out[f"{label}_{k}"] = s[k].to_numpy()
            out[f"{label}_changed"] = s.changed.to_numpy()
            print(f"{which}: {label:6s} {cm.rate(s):.4f}", flush=True)
    out.to_csv(OUT / f"recordings-{which}.csv", index=False)


def describe() -> None:
    """What a forest that can see the audio leans on (description, not a test): the forest's
    own importances, fitted on the whole explore half with hypothesis 14's forest setting."""
    recs, table = read("explore")
    features = ARMS["audio"]
    forest = cm.make("forest", {"min_samples_leaf": 50}).fit(table[features].to_numpy(dtype=float),
                                                             table["right"].to_numpy())
    imp = pd.DataFrame({"feature": features, "kind": ["audio" if f in AUDIO else "text" for f in features],
                        "forest_importance": forest.feature_importances_})
    imp.to_csv(OUT / "importances.csv", index=False)
    print(imp.sort_values("forest_importance", ascending=False).head(20).to_string(index=False))
    print(imp.groupby("kind").forest_importance.sum())


# ---------------------------------------------------------------- the test (reads findings only)

WAYS = {"qwen3": "Qwen3 alone", "table": "trust table", "text": "model, text only", "audio": "model, text and audio"}


def recordings(sets: list[str]) -> pd.DataFrame:
    r = pd.concat([pd.read_csv(OUT / f"recordings-{s}.csv", dtype={"recording": str}).assign(set=s) for s in sets],
                  ignore_index=True)
    for way in WAYS:
        r[way] = r[[f"{way}_wrong", f"{way}_left_out", f"{way}_added"]].sum(axis=1)
    return r


def h16(sets: list[str], way: str = "audio", against: str = "text") -> dict:
    """One way against another on some sets: errors per 100 record words, the paired difference
    with its range and one-sided p (sign flips), and the relative gain with its range."""
    from human_value_tests import BOOT, sign_flip_p
    r = recordings(sets)
    a, b, w = r[against].to_numpy(), r[way].to_numpy(), r.words.to_numpy()
    d = 100 * (a - b) / w
    i = np.random.default_rng(SEED).integers(0, len(r), size=(BOOT, len(r)))
    low, high = np.percentile(d[i].mean(axis=1), [2.5, 97.5])
    g_low, g_high = np.percentile(1 - b[i].sum(axis=1) / a[i].sum(axis=1), [2.5, 97.5])
    return {"sets": "+".join(sets), "way": WAYS[way], "against": WAYS[against], "recordings": len(r),
            "against_rate": 100 * a.sum() / w.sum(), "way_rate": 100 * b.sum() / w.sum(),
            "difference": d.mean(), "low": low, "high": high, "p": sign_flip_p(d),
            "fewer_errors": 1 - b.sum() / a.sum(), "fewer_low": g_low, "fewer_high": g_high,
            "better_in": int((d > 0).sum()), "worse_in": int((d < 0).sum()),
            "way_changed_per_1000": 1000 * r[f"{way}_changed"].sum() / w.sum()}


def report() -> None:
    rows = []
    for role, sets in [("the test", TEST), ("one test term", TEST[:1]), ("one test term", TEST[1:]),
                       ("already seen", SEEN)]:
        for way, against in [("audio", "text"), ("audio", "table"), ("text", "table"), ("audio", "qwen3"),
                             ("text", "qwen3"), ("table", "qwen3")]:
            rows.append({"role": role if (way, against) == ("audio", "text") else "description", **h16(sets, way, against)})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "result.csv", index=False)
    pd.set_option("display.width", 250)
    print(out.round(4).to_string(index=False))
    test = out.iloc[0]
    verdict = ("worth it" if test.fewer_errors >= WORTH_IT and test.p < 0.05
               else "works, not worth the added complexity" if test.p < 0.05 else "no gain shown")
    print(f"\nThe test: {test.fewer_errors:.2%} fewer errors than the text-only model "
          f"[{test.fewer_low:.2%}, {test.fewer_high:.2%}], p {test.p:.4f}; the bar was {WORTH_IT:.0%}. Verdict: {verdict}.")


def same_family(workers: int) -> None:
    """Added after the test result was seen (13 Dec 2026), so a description and not a test.

    The two chosen models are of different kinds (a forest and boosted trees), so the test
    alone cannot say whether a difference is the audio or the kind of model. Here each of
    those two kinds is fitted on the explore half with and without the audio (the chosen
    settings, margin 0) and scored on the same sets. Writes same-family.csv.
    """
    from human_value_tests import BOOT, sign_flip_p
    kinds = [("forest", {"min_samples_leaf": 50}), ("boosted", {"max_leaf_nodes": 31})]
    recs, table = read("explore")
    y = table["right"].to_numpy()
    models = {(family, arm): cm.make(family, setting).fit(table[ARMS[arm]].to_numpy(dtype=float), y)
              for family, setting in kinds for arm in ARMS}
    errors = {}
    with ProcessPoolExecutor(workers) as pool:
        for which in TEST + SEEN:
            recs, table = read(which)
            for (family, arm), model in models.items():
                chance = model.predict_proba(table[ARMS[arm]].to_numpy(dtype=float))[:, 1]
                sc = cm.score(recs, cm.choose(table, chance, 0.0), pool)
                errors[which, family, arm] = (sc.wrong + sc.left_out + sc.added).to_numpy(), sc.words.to_numpy()
                print(f"{which}: {family:8s} {arm:5s} {cm.rate(sc):.4f}", flush=True)
    rows = []
    for sets in [TEST, TEST[:1], TEST[1:], SEEN]:
        for family, _ in kinds:
            a = np.concatenate([errors[w, family, "text"][0] for w in sets])
            b = np.concatenate([errors[w, family, "audio"][0] for w in sets])
            w = np.concatenate([errors[x, family, "text"][1] for x in sets])
            d = 100 * (a - b) / w
            i = np.random.default_rng(SEED).integers(0, len(d), size=(BOOT, len(d)))
            low, high = np.percentile(1 - b[i].sum(axis=1) / a[i].sum(axis=1), [2.5, 97.5])
            rows.append({"sets": "+".join(sets), "family": family, "recordings": len(d),
                         "text_rate": 100 * a.sum() / w.sum(), "audio_rate": 100 * b.sum() / w.sum(),
                         "fewer_errors": 1 - b.sum() / a.sum(), "fewer_low": low, "fewer_high": high,
                         "p": sign_flip_p(d), "better_in": int((d > 0).sum()), "worse_in": int((d < 0).sum())})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "same-family.csv", index=False)
    print(out.round(4).to_string(index=False))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["seconds", "build", "cv", "fit", "apply", "describe", "report", "same-family"])
    ap.add_argument("which", nargs="?", choices=list(TABLE_OF))
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.what in ("build", "apply") and not args.which:
        ap.error(f"{args.what} needs a set")
    if args.what == "seconds":
        seconds_step()
    elif args.what == "build":
        build(args.which, args.workers)
    elif args.what == "cv":
        cross_validate(args.workers)
    elif args.what == "fit":
        fit()
    elif args.what == "describe":
        describe()
    elif args.what == "apply":
        apply(args.which, args.workers)
    elif args.what == "same-family":
        same_family(args.workers)
    else:
        report()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
