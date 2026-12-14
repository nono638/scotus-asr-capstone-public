"""The error profile as an interactive page: how serious each engine's errors are, and how
often the judge thinks the human transcript itself looks wrong, filtered by judge, data set
and engine.

    python asr-capstone/tools/build_error_profile.py [--out PATH]

Reads findings/severity/judged-profile.csv (written by `severity.py summary`: the
judged random sample of error sentences, weighted back to all of them, with 95% ranges from
resampling whole recordings; Noah's 100 held-out sentences are not in it), and, for how many
recordings each row's sentences come from, the sample itself (findings/judge/sentences-v1.csv,
its "sample" rows) and findings/recordings.csv (each data set's total). Writes one
self-contained HTML page (template: error_profile_page.html), by default
findings/severity/error-profile.html, which opens in any browser with nothing installed.
Run it again after `severity.py summary`.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

import judge_failures

HERE = Path(__file__).resolve().parent
SEVERITY = HERE.parent / "findings" / "severity"
TEMPLATE = HERE / "error_profile_page.html"
SAMPLE = "sentences-v1"   # the judged sample, as in severity.py's SAMPLE_NAME


def level_names() -> dict[int, str]:
    """The judge's own short words for each level, from its guide: "  3  a wrong fact: ..." -> "a wrong fact"."""
    names = {}
    for line in judge_failures.SEVERITY_GUIDE.splitlines():
        m = re.match(r"^\s+(\d)\s+(.*)$", line)
        if m:
            names[int(m.group(1))] = re.split(r"[:.(]", m.group(2))[0].strip()
    return names


#: A short line under each data set's name, and a longer note on hover (Noah, 8 Dec 2026). The
#: counts of recordings and hours are filled in from findings/recordings.csv.
ABOUT = {
    "scotus": ("Court hearings",
               "{n} U.S. Supreme Court oral arguments, about {h} hours, from the Court's October Terms of 2010, 2017, 2021 and 2025. "
               "The human transcript is the Court's official record, made by a court reporting firm: careful, "
               "word for word, with “‑‑” where someone breaks off."),
    "coraal": ("African American Language",
               "{n} interviews, about {h} hours, from the Corpus of Regional African American Language (University "
               "of Oregon): speakers in Washington DC, Atlanta, Detroit, Rochester, New York's Lower East Side, "
               "Princeville (NC) and Valdosta (GA), recorded between 1966 and 2019. The transcript keeps each "
               "speaker's own grammar word for word."),
    "edacc": ("Accented English conversations",
              "{n} recorded video calls, about {h} hours, from the Edinburgh International Accents of English "
              "Corpus: two people talking, with English accents from around the world. Transcribed by hand for the "
              "data set, in capitals with little punctuation."),
    "earnings22": ("Company earnings calls",
                   "{n} earnings calls, about {h} hours, from companies in 27 countries, so many accents. Rev's paid "
                   "transcribers wrote the transcript word for word, but sometimes left stretches out, so it can lack "
                   "words that were said."),
}


def profile_data() -> dict:
    """The judged profile with, for each row, how many recordings its sentences come from;
    each data set's total recordings; the level names; and the note on each data set. Used by
    this page and by the website's severity page (tools/severity_page.py)."""
    with open(SEVERITY / "judged-profile.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    need = ["share_doubt_yes", "share_doubt_yes_or_maybe", "share_serious", "share_4"]
    if not rows or any(c not in rows[0] for c in need):
        raise SystemExit("STOP: judged-profile.csv lacks the doubt or level columns; run `severity.py summary` first")
    profile = [{k: (v if k in ("judge", "corpus", "engine") else (int(v) if k == "sentences" else float(v)))
                for k, v in r.items()} for r in rows]
    # How many recordings each row's sentences come from, so "188 sentences" cannot be read
    # as 188 recordings. Both judges read the same sample, so one count serves both.
    sample_rec: dict[tuple[str, str], set] = {}
    with open(HERE.parent / "findings" / "judge" / f"{SAMPLE}.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["source"] != "sample":
                continue
            for key in ((r["corpus"], r["engine"]), (r["corpus"], "all"), ("all", "all")):
                sample_rec.setdefault(key, set()).add((r["corpus"], r["recording"]))
    total_rec: dict[str, set] = {}
    minutes: dict[tuple[str, str], float] = {}
    with open(HERE.parent / "findings" / "recordings.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            for key in (r["corpus"], "all"):
                total_rec.setdefault(key, set()).add((r["corpus"], r["recording"]))
            minutes.setdefault((r["corpus"], r["recording"]), float(r["minutes"]))
    for r in profile:
        r["recordings"] = len(sample_rec.get((r["corpus"], r["engine"]), ()))
    hours = {c: round(sum(m for (k, _), m in minutes.items() if k == c) / 60) for c in ABOUT}
    about = {c: [short, long.format(n=len(total_rec.get(c, ())), h=hours[c])] for c, (short, long) in ABOUT.items()}
    return {"profile": profile, "level_names": level_names(),
            "recordings_total": {k: len(v) for k, v in total_rec.items()}, "about": about}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=SEVERITY / "error-profile.html")
    args = ap.parse_args()
    data = profile_data() | {
            "source": "Source: findings/severity/judged-profile.csv, made by tools/severity.py summary; "
                      "page built by tools/build_error_profile.py. Judges: Claude Sonnet 5.5 and Qwen 3.8 27B, "
                      "one reading each, the same prompt."}
    text = json.dumps(data, ensure_ascii=False).replace("<", "\u003c")
    page = TEMPLATE.read_text(encoding="utf-8")
    if page.count("__DATA__") != 1:
        raise SystemExit("STOP: the template must hold __DATA__ exactly once")
    args.out.write_text(page.replace("__DATA__", text), encoding="utf-8")
    judges = sorted({r["judge"] for r in data["profile"]})
    print(f"wrote {args.out}: {len(data['profile'])} rows, judges {', '.join(judges)}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
