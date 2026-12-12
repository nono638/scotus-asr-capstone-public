"""The website's audio page (site/audio.html): where in the audio the engines' errors are, from the
audio-condition labels (Noah, 10 Dec 2026: asked whether today's audio findings should go on the
site, "yes").

    Called by tools/build_site.py:  audio_page.page_data(built) -> dict for site_page/audio.html
    python asr-capstone/tools/audio_page.py      # print the numbers the page's sentences use

Reads only findings/audio-conditions/: error-shares.csv (each kind of second's share of the words
and of the errors), adjusted.csv (the one model's rate ratios, tools/audio_conditions/
condition_model.py), clean-audio.csv, overlap-listening-totals.csv and, when it exists,
heldout/verdicts.csv (hypothesis 15: the same model on two Supreme Court terms the findings were
not found on). Every number in the page's sentences is worked out here, never typed into the
template.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIO = HERE.parent / "findings" / "audio-conditions"

CORPORA = ["scotus", "coraal", "edacc", "earnings22"]
KINDS = ["clean", "speaker change", "overlap", "other flagged"]
#: The model's conditions the page charts, in the chart's order: (term, level, the page's words).
#: "Poor quality" is left out: the findings README marks that label "do not use" (its tools never agreed).
CONDITIONS = [("turns", "overlap only", "Two people talking at once"),
              ("turns", "overlap and speaker change", "Talking at once, as the speaker changes"),
              ("turns", "speaker change only", "The speaker changes"),
              ("low or very low SNR", "yes", "Speech not much louder than the background"),
              ("fast speech", "yes", "Fast speech"),
              ("slow speech", "yes", "Slow speech")]


def rows(name: str) -> list[dict]:
    with open(AUDIO / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def shares() -> list[dict]:
    """Each kind of second's share of the words and of the errors, per data set and for all four."""
    out = []
    for r in rows("error-shares.csv"):
        if r["split"].startswith("four kinds"):
            out.append({"corpus": r["corpus"], "kind": r["seconds"], "words": float(r["share_of_words_pct"]),
                        "errors": float(r["share_of_errors_pct"]), "wer": float(r["wer"])})
    return out


def ratios() -> list[dict]:
    """The data-set model's rate ratio for each charted condition: how many times the error rate
    where the condition holds is of the rate where it does not, the other conditions held equal."""
    table = {(r["corpus"], r["term"], r["level"]): r for r in rows("adjusted.csv") if r["model"] == "data set"}
    out = []
    for corpus in CORPORA:
        for term, level, words in CONDITIONS:
            r = table.get((corpus, term, level))
            if r is None:
                continue
            out.append({"corpus": corpus, "term": term, "level": level, "label": words,
                        "ratio": float(r["rate_ratio"]), "lo": float(r["ratio_lo"]), "hi": float(r["ratio_hi"]),
                        "raw": float(r["raw_ratio"]), "recordings": int(float(r["recordings_with"]))})
    return out


def clean() -> list[dict]:
    return [{"corpus": r["corpus"], "engine": r["engine"], "all": float(r["wer_all"]), "clean": float(r["wer_clean"]),
             "rest": float(r["wer_not_clean"]), "cleanWords": float(r["clean_share_of_words_pct"])}
            for r in rows("clean-audio.csv")]


def listening() -> dict:
    """Noah's answers on the overlap clips he has heard, all data sets together. In the file, "ref"
    means the reference's word was said (the engine was wrong) and "hyp" the engine's word was."""
    r = next(r for r in rows("overlap-listening-totals.csv") if r["corpus"] == "all")
    got = {k: int(r.get(k) or 0) for k in ("ref", "hyp", "both", "neither", "unclear")}   # a kind nobody gave is 0
    return {"engineWrong": got["ref"], "referenceWrong": got["hyp"], "both": got["both"], "other": got["neither"],
            "cannotTell": got["unclear"], "heard": sum(got.values())}


def heldout() -> list[dict] | None:
    """Hypothesis 15's verdicts, once tools/audio_conditions/heldout_test.py has written them."""
    path = AUDIO / "heldout" / "verdicts.csv"
    if not path.exists():
        return None
    with open(path, encoding="utf-8", newline="") as f:
        return [dict(r) for r in csv.DictReader(f)]


def snr_low() -> float:
    """The cut for "low SNR" in decibels, read from the tool that applies it
    (tools/audio_conditions/noise.py, SNR_LOW). That tool cannot be imported here: it needs
    its own environment."""
    import re  # noqa: PLC0415
    text = (Path(__file__).resolve().parent / "audio_conditions" / "noise.py").read_text(encoding="utf-8")
    return float(re.search(r"^SNR_LOW = ([\d.]+)", text, re.M).group(1))


def page_data(built: dict) -> dict:
    sh, rt = shares(), ratios()
    every = {r["kind"]: r for r in sh if r["corpus"] == "all"}

    def ratio(corpus, level_or_term):
        return next(r for r in rt if r["corpus"] == corpus and level_or_term in (r["level"], r["term"]))
    noise = ratio("scotus", "low or very low SNR")
    overlap = [ratio(c, "overlap only")["ratio"] for c in CORPORA if any(r["corpus"] == c and r["level"] == "overlap only" for r in rt)]
    return {"built": built["date"], "pages": built["pages"], "shares": sh, "ratios": rt, "clean": clean(),
            "listening": listening(), "heldout": heldout(),
            "headline": {"words": every["overlap"]["words"] + every["speaker change"]["words"],
                         "errors": every["overlap"]["errors"] + every["speaker change"]["errors"],
                         "cleanWords": every["clean"]["words"], "cleanErrors": every["clean"]["errors"],
                         "cleanWer": every["clean"]["wer"], "overlapWer": every["overlap"]["wer"],
                         "overlapLow": min(overlap), "overlapHigh": max(overlap),
                         "noiseRaw": noise["raw"], "noiseAdjusted": noise["ratio"],
                         "snrLow": snr_low()}}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    d = page_data({"date": "", "pages": []})
    print(d["headline"])
    print(d["listening"])
    print("held-out verdicts:", "not yet" if d["heldout"] is None else len(d["heldout"]))
