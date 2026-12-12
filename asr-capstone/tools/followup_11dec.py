r"""Two short checks asked for by Noah on 11 Dec 2026, after the two overnight jobs.

Question 1: on the Supreme Court, Whisper has the lowest share of serious errors among its error
sentences (findings/severity/engine-pairs-v2.csv). A share depends on how many error sentences an
engine has, and the scoring rule sets that. Does Whisper still come out lowest per hour of audio?

Question 2: part A of the second overnight job found Earnings-22 at about 2 times the Supreme
Court's error rate. The main Earnings-22 reference is the verbatim one. Ten calls also have a
clean reference. How much of the gap is left against the clean reference?

Run from asr-capstone:  ..\.venv\Scripts\python.exe tools\followup_11dec.py
Question 1 reads only findings/. Question 2 runs tools/literature_vs_ours/litcheck4.py, which
rescores the ten calls on today's engine runs (it needs D:/asr-corpora/earnings22 and the runs on
D:, a few minutes on the processor) and reads what it prints, because the stored table
findings/earnings22/subset10-two-references.csv is from 1 Nov, before several re-runs.
Writes findings/followup-11dec/engine-per-hour.csv and earnings22-two-references.csv.
No judge, no model, no graphics card.
"""
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

F = Path(__file__).resolve().parents[1] / "findings"
OUT = F / "followup-11dec"


def per_hour() -> pd.DataFrame:
    # Serious per hour = the judge's weighted serious share (both draws) times the engine's error
    # sentences per hour, the way severity.py does it for a whole data set.
    prof = pd.read_csv(F / "severity" / "judged-profile-v2.csv")
    prof = prof[(prof["sample"] == "both draws") & (prof.engine != "all") & (prof.corpus != "all")]
    eng = pd.read_csv(F / "severity" / "profile-by-engine.csv")[["corpus", "engine", "hours", "error_sentences"]]
    t = prof.merge(eng, on=["corpus", "engine"])
    t["error_sentences_per_hour"] = t.error_sentences / t.hours
    rows = t[["corpus", "engine", "sentences", "serious_sentences_judged", "error_sentences_per_hour"]].copy()
    for name, col in (("severity 3 or 4", "share_serious"), ("serious, the site's rule", "share_site")):
        rows[f"{name}, share"] = t[col]
        for end in ("", "_lo", "_hi"):
            rows[f"{name}, per hour{end.replace('_', ' ')}"] = t[col + end] * t.error_sentences_per_hour
    return rows.round(4)


def two_references() -> pd.DataFrame:
    tool = Path(__file__).resolve().parent / "literature_vs_ours" / "litcheck4.py"
    printed = subprocess.run([sys.executable, str(tool)], capture_output=True, text=True, check=True).stdout
    rows, who = [], None
    for line in printed.splitlines():
        m = re.match(r"^(.*?)\s*(lowercase_nopunct|standard_numbers|standard|verbatim)\s+([\d.]+)\s+([\d.]+)\s+[\d.]+\s*$", line)
        if not m:
            continue
        who = m.group(1).strip() or who
        if m.group(2) == "standard":  # the benchmark rule
            rows += [{"who": who, "reference": "clean", "error_rate": float(m.group(3))},
                     {"who": who, "reference": "verbatim", "error_rate": float(m.group(4))}]
    g = pd.DataFrame(rows)
    assert len(g) == 10, printed
    switches = pd.read_csv(F / "overnight-2" / "C-wer-switches.csv")
    switches = switches[switches.rule == "benchmark"]
    court = switches[switches.corpus == "scotus"].set_index("engine").wer_pooled
    whole = switches[switches.corpus == "earnings22"].set_index("engine").wer_pooled
    g["calls"] = 10
    g["supreme_court_error_rate"] = g.who.map(court)
    g["ratio_to_supreme_court"] = g.error_rate / g.supreme_court_error_rate
    g["all_125_calls_error_rate_verbatim_reference"] = g.who.map(whole)
    four = g[g.who.isin(court.index)]
    for ref, part in four.groupby("reference"):  # every engine has the same reference words, so the mean is the pooled rate
        g.loc[len(g)] = {"who": "four engines", "reference": ref, "error_rate": part.error_rate.mean(), "calls": 10,
                         "supreme_court_error_rate": court.mean(),
                         "ratio_to_supreme_court": part.error_rate.mean() / court.mean(),
                         "all_125_calls_error_rate_verbatim_reference": whole.mean()}
    return g.round(3)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    one, two = per_hour(), two_references()
    one.to_csv(OUT / "engine-per-hour.csv", index=False)
    two.to_csv(OUT / "earnings22-two-references.csv", index=False)
    pd.set_option("display.width", 250)
    print(one.to_string(index=False))
    print(two.to_string(index=False))
