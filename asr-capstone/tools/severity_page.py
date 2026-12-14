"""The website's severity page (site/severity.html): how serious the engines' errors are, as an
AI judge rated a random sample of them, with the error profile's three charts (Noah, 8 Dec 2026:
"get it on the public site somewhere").

    Called by tools/build_site.py:  severity_page.page_data(built) -> dict for site_page/severity.html
    python asr-capstone/tools/severity_page.py      # print the numbers the page's sentences use

Since 11 Dec 2026 the page shows the larger sample (Noah: "The website should have the latest
verified correct figures"): the Sonnet judge's rows are both draws together, 15,893 sentences
(findings/severity/judged-profile-v2.csv, judged-per-hour-v2.csv and engine-pairs-v2.csv, made by
`tools/severity.py larger`). Only Sonnet judged the second draw, so the Qwen judge's rows are still
the first draw (judged-profile.csv, through build_error_profile.profile_data(), which also gives
the level names, the notes on each data set and each data set's recordings). How many serious
errors an hour the searches found comes from judged-per-hour.csv; it does not depend on the sample.
Every number in the page's sentences is worked out here, never typed into the template. The first
draw's charts alone, outside the site: findings/severity/error-profile.html
(tools/build_error_profile.py).
"""
import csv
import sys
from pathlib import Path

import build_error_profile

HERE = Path(__file__).resolve().parent
SEVERITY = HERE.parent / "findings" / "severity"
BOTH = "both draws"
TEXT = ("judge", "corpus", "engine")
WHOLE = ("sentences", "recordings", "serious_sentences_judged")


def table(name: str) -> list[dict]:
    with open(SEVERITY / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def larger_profile() -> list[dict]:
    """The Sonnet judge's rows on both draws together, in the shape of profile_data()'s rows."""
    rows = [r for r in table("judged-profile-v2.csv") if r["sample"] == BOTH]
    if not rows:
        raise SystemExit("STOP: judged-profile-v2.csv has no 'both draws' rows; run `severity.py larger` first")
    return [{k: (v if k in TEXT else int(v) if k in WHOLE else float(v)) for k, v in r.items() if k != "sample"}
            for r in rows]


def per_hour() -> dict:
    """All four data sets together: serious errors per hour of audio for each engine, by the
    site's own rule, on both draws, and as the searches found them."""
    row = next(r for r in table("judged-per-hour-v2.csv") if r["sample"] == BOTH and r["corpus"] == "all")
    searched = next(r for r in table("judged-per-hour.csv") if r["corpus"] == "all")
    key = "serious, the site's rule, per hour"
    level = "severity 3 or 4, per hour"   # the other definition: every sentence rated 3 or 4, whatever its label
    return {"sample": float(row[key]), "lo": float(row[key + " lo"]), "hi": float(row[key + " hi"]),
            "level": float(row[level]), "levelLo": float(row[level + " lo"]), "levelHi": float(row[level + " hi"]),
            "searched": float(searched["searched_for_serious_per_hour"])}


def author() -> dict:
    """The author's and the Sonnet judge's serious share on the sentences both rated, weighted back
    to all error sentences (totals only; findings/overnight-2/E-weighted-serious.csv)."""
    import csv
    with open(SEVERITY.parent / "overnight-2" / "E-weighted-serious.csv", encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["scope"] == "all four data sets" and r["weighting"] == "product of the two sampling steps"]
    one = lambda who: next(r for r in rows if r["figure"] == f"{who}: serious share")
    a, s = one("Noah"), one("Sonnet")
    return {"sentences": int(a["sentences"]), "author": float(a["value"]), "lo": float(a["low"]), "hi": float(a["high"]),
            "judge": float(s["value"]), "judgeLo": float(s["low"]), "judgeHi": float(s["high"])}


def pairs() -> dict:
    """Each pair of engines within a data set, on both draws: how many there are, and the ones
    whose difference in serious share has a range that leaves out zero (lower share first)."""
    rows = table("engine-pairs-v2.csv")
    apart = []
    for r in rows:
        if r["range_excludes_zero"] != "True":
            continue
        a, b = (r["engine_a"], float(r["serious_a"])), (r["engine_b"], float(r["serious_b"]))
        low, high = sorted([a, b], key=lambda x: x[1])
        apart.append({"corpus": r["corpus"], "low": low[0], "lowShare": low[1], "high": high[0], "highShare": high[1]})
    return {"total": len(rows), "apart": apart, "chance": round(len(rows) * 0.05)}


def judges_agree() -> dict:
    """How often the two judges give the same level, on every error sentence of the first draw
    that both rated (14 Dec 2026). The page said "about three sentences in four", which is the
    figure for the check half of the sample only (findings/severity/README.md); this counts all
    of them, unweighted, from the judges' own answer files."""
    import json
    judge = SEVERITY.parent / "judge"

    def levels(file: str) -> dict:
        out = {}
        with open(judge / file, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if r["ask"] == "meaning" and r["valid"] == "True":
                    try:
                        out[r["case"]] = int(json.loads(r["answer"])["severity"])   # the latest valid answer
                    except (ValueError, KeyError, TypeError):
                        pass
        return out

    sample = build_error_profile.SAMPLE
    with open(judge / f"{sample}.csv", encoding="utf-8", newline="") as f:
        cases = [r["case"] for r in csv.DictReader(f) if r["source"] == "sample"]
    a, b = levels(f"answers-claude-sonnet-5-5-{sample}.csv"), levels(f"answers-qwen3.8-27b-{sample}.csv")
    both = [(a[c], b[c]) for c in cases if c in a and c in b]
    if not both:
        raise SystemExit("STOP: no sentence of the severity sample has both judges' answers")
    return {"sentences": len(both), "same": sum(x == y for x, y in both) / len(both),
            "withinOne": sum(abs(x - y) <= 1 for x, y in both) / len(both),
            "qwenHigher": sum(y > x for x, y in both), "sonnetHigher": sum(x > y for x, y in both),
            "seriousSonnet": sum(x >= 3 for x, _ in both), "seriousQwen": sum(y >= 3 for _, y in both)}


def page_data(built: dict) -> dict:
    data = build_error_profile.profile_data()
    first = next(r for r in data["profile"] if r["judge"] == "sonnet" and r["corpus"] == "all" and r["engine"] == "all")
    larger = larger_profile()
    data["profile"] = larger + [r for r in data["profile"] if r["judge"] != "sonnet"]
    every = next(r for r in larger if r["corpus"] == "all" and r["engine"] == "all")
    cells = [r for r in larger if r["corpus"] != "all" and r["engine"] != "all"]
    return {"built": built["date"], "pages": built["pages"], **data,
            "headline": {"sentences": every["sentences"], "recordings": every["recordings"],
                         "recordingsTotal": data["recordings_total"]["all"],
                         "low": every["share_0"] + every["share_1"], "serious": every["share_serious"],
                         "seriousLo": every["share_serious_lo"], "seriousHi": every["share_serious_hi"],
                         "level4": every["share_4"], "hour": per_hour(), "author": author(), "first": first["sentences"],
                         "cellMin": min(r["sentences"] for r in cells), "cellMax": max(r["sentences"] for r in cells),
                         "seriousMin": min(r["serious_sentences_judged"] for r in cells),
                         "seriousMax": max(r["serious_sentences_judged"] for r in cells),
                         "pairs": pairs(), "agree": judges_agree()}}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    h = page_data({"date": "", "pages": []})["headline"]
    print({k: v for k, v in h.items()})
