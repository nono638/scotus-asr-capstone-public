"""The findings page: each result in one sentence, its numbers, and links to the rows behind it.

Written on 13 November 2026, after two fact-checks (findings/audit/claims-site.csv and
claims-paper.csv) found that most wrong claims on the site and in the draft were numbers
typed into text that had gone stale, or counts that charged one engine with spots every
engine shared. So in the findings nothing is typed in: every number is worked out here, from
the data files, each time the site is built (two dated exceptions say where they come from;
the literature table, findings/literature-vs-ours/claims.csv, is typed in and says so). A comparison between engines comes with a
95% range from resampling recordings (bootstrap: draw the recordings again with
replacement, 2,000 times, and recount), and the headline says "within chance" when that
range includes zero.

Each finding also writes the rows it counts to site/data/finding-<id>.csv, so a reader
can check the count, and names the fact-check rows that looked at it.

Since 20 November 2026 (Noah: "too much text, not enough diagrams") each finding is a
headline, a short second line (`sub`) and a small chart of the same numbers (`chart`, drawn
by tools/site_page/findings.html); the detail, the table and the links fold away under it.

    import findings_page; findings_page.page_data()   # called by tools/build_site.py
"""

from __future__ import annotations

import functools
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

from site_stats import Stat, put

CAPSTONE = Path(__file__).resolve().parents[1]
FINDINGS = CAPSTONE / "findings"
DATA = CAPSTONE / "site" / "data"
import catalog  # noqa: E402
NAMES = catalog.NAMES
UNITS = {"scotus": "arguments", "edacc": "conversations", "coraal": "interviews", "earnings22": "calls"}
DRAWS = 2000
#: Engines left out of the judge-based comparisons while their runs are being redone. Canary
#: and Granite were held here until their EdAcc re-decode (findings/audit/README.md point 5)
#: was judged; empty since 13 Nov 2026.
PENDING: set[str] = set()


def engines_of(corpus: str) -> list[str]:
    import build_site
    return [e for e in build_site.DATASETS[corpus]["engines"] if e not in PENDING]


def bootstrap(per: pd.DataFrame, stat, draws: int = DRAWS, seed: int = 1) -> tuple[float, float]:
    """95% range of stat(table) when the table's rows (recordings) are drawn again."""
    rng = np.random.default_rng(seed)
    n = len(per)
    vals = [stat(per.iloc[rng.integers(0, n, n)]) for _ in range(draws)]
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def verdict(lo: float, hi: float) -> str:
    return "within chance" if lo <= 0 <= hi else "beyond chance"


def only_hm(text: str) -> bool:
    """A case whose engine words are only "hm" in some spelling: no longer an error under
    the benchmark rule's "hm" rule, though the searches that found it have not run again."""
    import re
    words = [re.sub(r"[^a-z]", "", w.lower()) for w in str(text).split()]
    return bool(words) and all(re.fullmatch(r"h+m+|m{2,}|m+h+m+", w) for w in words)


def and_list(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def cell(corpus: str, engine: str, lead: bool = False, tip: list[str] | None = None, **values) -> dict:
    """One dot or bar of a finding's chart: an engine on a data set, with a value for each of
    the chart's measures, whether it is in the lead group (ringed, or bold as a bar) and any
    extra lines for its hover box (tools/site_page/findings.html, Chart.facets)."""
    out = {"dataset": corpus, "engine": engine, "values": {k: None if v is None or pd.isna(v) else round(float(v), 4)
                                                           for k, v in values.items()}}
    if lead:
        out["lead"] = True
    if tip:
        out["tip"] = tip
    return out


def measure(key: str, label: str, digits: int = 1, suffix: str = "") -> dict:
    return {"key": key, "label": label, "digits": digits, "suffix": suffix}


def facets(cells: list[dict], measures: list[dict], key: str, **more) -> dict:
    """A finding's chart (24 Nov 2026: every one can be filtered by engine and data set, and
    drawn as dots or bars)."""
    return {"kind": "facets", "cells": cells, "measures": measures, "key": key, **more}


def ranges_line(lead_in: str, rows: list[dict], column: str) -> str:
    """The gap behind a finding and its 95% range, for each data set, as a line for the chart's
    caption (3 Dec 2026). It was only in the folded table; a number with its range is the
    form readers understand best (van der Bles et al. 2020), and "within chance" then has
    its figures beside it."""
    parts = [f"{r['Data set']} {r[column]}" + (", within chance" if r.get("") == "within chance" else "")
             for r in rows if column in r]
    return f"{lead_in}: " + "; ".join(parts) + "." if parts else ""


def write_rows(fid: str, table: pd.DataFrame) -> str:
    DATA.mkdir(parents=True, exist_ok=True)
    table.to_csv(DATA / f"finding-{fid}.csv", index=False)
    return f"data/finding-{fid}.csv"


# --- 1. error rates ----------------------------------------------------------------------

def error_rates() -> dict:
    t = pd.read_csv(DATA / "recordings.csv")
    t["errors"] = t.substituted + t.dropped + t.added
    rows, lines, bests, ties, cells = [], [], [], [], []
    import build_site
    for corpus in NAMES:
        # Every engine: error rates need no judge, and Canary and Granite were decoded
        # again with the text join on 13 Nov (findings/audit/README.md, point 5).
        es = build_site.DATASETS[corpus]["engines"]
        s = t[(t.corpus == corpus) & t.engine.isin(es)]
        err = s.pivot_table(index="recording", columns="engine", values="errors", aggfunc="sum")
        words = s.pivot_table(index="recording", columns="engine", values="reference_words", aggfunc="sum")
        keep = err.dropna().index
        err, words = err.loc[keep], words.loc[keep]
        rate = (err.sum() / words.sum() * 100).sort_values()
        best, second = rate.index[0], rate.index[1]
        def gap(e):
            per = pd.DataFrame({"eb": err[best], "es": err[e], "wb": words[best], "ws": words[e]})
            return bootstrap(per, lambda p: 100 * (p.es.sum() / p.ws.sum() - p.eb.sum() / p.wb.sum()))
        lo, hi = gap(second)
        tied = [e for e in rate.index[1:] if verdict(*gap(e)) == "within chance"]
        rows.append({"Data set": NAMES[corpus], "Recordings": len(keep),
                     "Error rate, best first": ", ".join(f"{e} {r:.2f}%" for e, r in rate.items()),
                     f"Lead of the best over the next (95% range)": f"{rate[second] - rate[best]:.2f} points ({lo:.2f} to {hi:.2f})",
                     "": verdict(lo, hi)})
        lines.append(f"{NAMES[corpus]}: " + (best if not tied else and_list([best] + tied) + ", within chance of each other"))
        LEADERS[corpus] = {"best": best, "tied": tied, "rates": rate.to_dict(), "engines": list(rate.index)}
        cells += [cell(corpus, e, lead=e == best or e in tied, wer=r) for e, r in rate.items()]
        bests.append(best)
        ties.append(tied)
    path = write_rows("error-rates", t[["corpus", "part", "recording", "engine", "minutes", "reference_words",
                                        "substituted", "dropped", "added", "error_rate"]])
    head, sub = rates_headline(bests, ties)
    return {"id": "error-rates",
            "headline": head, "sub": sub,
            "chart": facets(cells, [measure("wer", "Word error rate", 1, "%")],
                            "Word error rate on each data set; lower is better. Ringed (bold as bars): the lowest, and any "
                            "engine within chance of it.",
                            ranges=ranges_line("The gap between the lowest rate and the next, with its 95% range", rows,
                                               "Lead of the best over the next (95% range)")),
            "detail": ["Word error rate counts the words an engine substituted, deleted or inserted, as a share of the "
                       "words in the human transcript. It is pooled over every recording and uses the benchmark rule, "
                       "which ignores capitals, punctuation and fillers.",
                       "Of these four data sets, Canary and Granite ran only on EdAcc, so they are in its rates and nowhere else.",
                       # 14 Dec 2026: from the 11 Dec rescoring with the rule off (hm_off()). Until then this
                       # was typed from a 13 Nov rescoring and said Qwen3 and Nemotron tie on CORAAL without the rule.
                       "One choice here is ours: we count every spelling of “hm” as a filler, which the OpenAI "
                       "normalizer does not. Nemotron writes “hm” where CORAAL writes “Mm”. " + hm_detail()],
            "table": rows, "rows": path,
            "sources": ["site/data/recordings.csv", "tools/build_data.py"],
            "checks": ["site-12", "site-14", "site-16", "paper-10", "fn-01", "fn-02", "fn-03", "fn-04"]}


#: Each data set's lowest error rate, filled by error_rates(): {corpus: {best, tied, rates}}.
LEADERS: dict = {}


def leader_line(corpus: str) -> str:
    """One sentence for the top of a data-set page: who gets the fewest words wrong there,
    whether that is beyond chance, and who gets the most. From error_rates(), so the
    data-set page and the findings page cannot disagree."""
    if corpus not in LEADERS:
        error_rates()
    got = LEADERS[corpus]
    best, tied, rates = got["best"], got["tied"], got["rates"]
    worst = got["engines"][-1]
    out = f"{best} gets the fewest words wrong here, {rates[best]:.1f}%"
    out += hm_note(corpus, best)
    out += f"; {worst} gets the most, {rates[worst]:.1f}%."
    if tied:
        # 3 Dec 2026: the term defined where it is used, and the plain consequence said
        # (Cochrane's wording for a result too close to call: "we cannot tell").
        out += (f" {best}'s lead over {and_list(tied)} is within chance, a gap small enough that it could be luck, "
                f"so these results cannot tell which of them is ahead.")
    return out


def rate_range(corpus: str) -> str:
    """The word error rate in a line for the top of a data-set page, before the first card
    (3 Dec 2026): the lowest and the highest engine's, with what the measure is."""
    if corpus not in LEADERS:
        error_rates()
    got = LEADERS[corpus]
    rates, best, worst = got["rates"], got["best"], got["engines"][-1]
    return (f"Word error rate here: {rates[best]:.1f}% ({best}) to {rates[worst]:.1f}% ({worst}) of the words wrong, "
            f"measured against the human transcript.")


#: The rescoring with our "hm" rule switched off (every spelling of "hm" is a filler), done on
#: 11 Dec 2026 over all 730 recordings (tools/overnight2_normalizer_quirks.py).
HM_FILE = FINDINGS / "overnight-2" / "C-wer-switches.csv"


@functools.cache
def hm_off() -> dict:
    """{corpus: {engine: (rate with our "hm" rule, rate with it off)}}, pooled, in %."""
    t = pd.read_csv(HM_FILE)
    out: dict = {}
    for c, g in t[t.rule.isin(["benchmark", "no_hm"])].groupby("corpus"):
        with_rule = g[g.rule == "benchmark"].set_index("engine").wer_pooled
        off = g[g.rule == "no_hm"].set_index("engine").wer_pooled
        out[c] = {e: (float(with_rule[e]), float(off[e])) for e in with_rule.index}
    return out


def hm_first(corpus: str) -> tuple[str, str, float, float]:
    """With the "hm" rule off: (the engine with the lowest rate, the next, their two rates)."""
    off = sorted(((r[1], e) for e, r in hm_off()[corpus].items()))
    return off[0][1], off[1][1], off[0][0], off[1][0]


def hm_moved(corpus: str, engine: str, least: float = 0.3) -> float | None:
    """How many points our "hm" rule takes off this engine's rate here, when that is `least` or more."""
    with_rule, off = hm_off().get(corpus, {}).get(engine, (0.0, 0.0))
    return off - with_rule if off - with_rule >= least else None


def hm_note(corpus: str, best: str) -> str:
    """A parenthesis for the data-set page's rate line, only where our "hm" rule moves the leader's
    rate. Until 14 Dec 2026 CORAAL's said Nemotron "leads only because" of the rule, from a
    13 Nov rescoring; the 11 Dec rescoring of every recording has it first without the rule too."""
    if hm_moved(corpus, best) is None:
        return ""
    first, second, a, b = hm_first(corpus)
    if first == best:
        return (f" (with our rule that every spelling of \u201chm\u201d is a filler switched off, it is "
                f"{a:.1f}%, still the lowest but only {b - a:.2f} of a point ahead of {second})")
    return (f" (it leads only because we count every spelling of \u201chm\u201d as a filler: with that rule off, "
            f"{first} is lowest at {a:.1f}%)")


def hm_detail() -> str:
    """The findings page's sentences on what the "hm" rule is worth, for every data set where it
    moves the leader or changes an engine's place."""
    out = []
    for c, got in LEADERS.items():
        for e, (with_rule, off) in hm_off().get(c, {}).items():
            if off - with_rule < 0.3:
                continue
            first, second, a, b = hm_first(c)
            order = sorted(hm_off()[c], key=lambda x: hm_off()[c][x][1])
            place = ["first", "second", "third", "last"][order.index(e)] if len(order) == 4 else f"number {order.index(e) + 1}"
            before = sorted(hm_off()[c], key=lambda x: hm_off()[c][x][0]).index(e)
            stays = "still " if before == order.index(e) else ""
            out.append(f"With our rule switched off, {e}'s rate on {NAMES[c]} is {off:.2f}%, {off - with_rule:.2f} points "
                       f"higher, and it is {stays}{place} of the four main engines there.")
    return " ".join(out) + " Rescored over every recording on 11 December 2026."


def hm_leads_only(name: str, best: str) -> bool:
    """Whether this data set's leader would not lead with the "hm" rule off."""
    corpus = next(c for c, n in NAMES.items() if n == name)
    return hm_moved(corpus, best) is not None and hm_first(corpus)[0] != best


WORDS = ["no", "one", "two", "three", "four", "five", "six"]


def rates_headline(bests: list[str], ties: list[list[str]]) -> tuple[str, str]:
    """('X has the lowest word error rate on n of the four data sets.', then each exception
    as a short sentence of its own)."""
    names = list(NAMES.values())
    n = max(bests.count(b) for b in bests)
    tops = [b for b in dict.fromkeys(bests) if bests.count(b) == n]
    if len(tops) > 1:
        # A tie is said as one. Until 24 Nov 2026 max() over a set picked one of the two at
        # random each build: Qwen3 and Nemotron each led two data sets, and the live page gave
        # Nemotron the headline without its "hm" caveat.
        where = []
        for top in tops:
            mine = [(name, t) for name, b, t in zip(names, bests, ties) if b == top]
            said = [("the " if name == "Supreme Court" else "") + name
                    + (f" (only because of how we count “hm”)" if hm_leads_only(name, top) else "")
                    + (f" (within chance of {and_list(t)})" if t else "") for name, t in mine]
            where.append(f"{top} on {and_list(said)}")
        how = f"on {WORDS[n]} of the four data sets" if n > 1 else "on one data set"
        return f"{and_list(tops)} each have the lowest word error rate {how}.", "; ".join(where) + "."
    top = tops[0]
    lead = f"{top} has the lowest word error rate on " + ("all four data sets." if n == 4 else f"{WORDS[n]} of the four data sets.")
    extra = []
    for name, b, t in zip(names, bests, ties):
        if b != top:
            extra.append(f"On {name}, {b} does, but only because of how we count \u201chm\u201d." if hm_leads_only(name, b)
                         else f"On {name}, {b} does.")
        elif t:
            extra.append(f"On {name}, {and_list(t)} {'is' if len(t) == 1 else 'are'} within chance of {top}.")
    return lead, " ".join(extra)


# --- 2. reversals of meaning -----------------------------------------------------------

def reversals() -> dict:
    import build_site
    own = build_site.own_cases()
    opp = own[(own.kind == "meaning") & (own.s_meaning == "opposite")]
    rows, lines, leads, cells = [], [], [], []
    for corpus in NAMES:
        es = engines_of(corpus)
        s = opp[(opp.corpus == corpus) & opp.engine.isin(es)]
        recs = pd.read_csv(DATA / "recordings.csv")
        recs = recs[recs.corpus == corpus]
        hours = recs.groupby("recording").minutes.first().sum() / 60
        recs = recs.recording.astype(str).unique()
        per = s.groupby([s.recording.astype(str), "engine"]).size().unstack(fill_value=0) \
            .reindex(index=recs, columns=es, fill_value=0)
        tot = per.sum().sort_values(ascending=False)
        top = tot.index[0]
        beaten, ranges = [], {}
        for e in tot.index[1:]:
            lo, hi = bootstrap(per, lambda p, e=e: p[top].sum() - p[e].sum())
            ranges[e] = (lo, hi)
            if lo > 0:
                beaten.append(e)
        nxt = tot.index[1]
        rows.append({"Data set": NAMES[corpus], "Recordings": len(recs),
                     "Reversals, most first": ", ".join(f"{e} {n}" for e, n in tot.items()),
                     "Lead over the next (95% range)": f"{int(tot[top] - tot[nxt])} over {nxt} "
                                                       f"({ranges[nxt][0]:+.0f} to {ranges[nxt][1]:+.0f})",
                     "Most, beyond chance over": ", ".join(beaten) or "none",
                     "": verdict(*ranges[nxt])})
        lead = [top] + [e for e in tot.index[1:] if e not in beaten]
        leads.append(lead)
        # Per hour, so the data sets can share a scale (the counts could not: 24 Nov 2026).
        cells += [cell(corpus, e, lead=e in lead, hour=n / hours, count=n,
                       tip=[f"{int(n):,} reversals in {hours:,.0f} hours of audio"]) for e, n in tot.items()]
        lines.append(f"{NAMES[corpus]}: " + (top if len(lead) == 1 else and_list(lead) + ", within chance of each other"))
    shared = build_site.counted()
    shared = shared[(shared.source == "all-agree") & (shared.s_meaning == "opposite")]
    cols = ["corpus", "part", "recording", "engine", "subkind", "start", "record", "engine_wrote", "record_context", "engine_context"]
    path = write_rows("reversals", opp[cols])
    counted = opp[opp.engine.isin(set().union(*(engines_of(c) for c in NAMES)))]
    neg = put(Stat("reversals-negation", "of the reversals counted here (each engine's own cases), the ones the negation "
                   "rule found: a “not” or other negation word lost or added",
                   "judge/full-v1.csv and answers-claude-sonnet-5-5-full-v1.csv",
                   n=int((counted.subkind == "negation").sum()), of=len(counted), rows=counted[cols]))
    head, sub = reversal_headline(leads)
    return {"id": "reversals",
            "headline": head, "sub": sub,
            "chart": facets(cells, [measure("hour", "Per hour of audio", 2), measure("count", "How many", 0)],
                            "Reversals of meaning in each engine's own errors. Ringed (bold as bars): the most on that data "
                            "set, and any engine within chance of it.",
                            ranges=ranges_line("The top engine's lead in reversals counted, with its 95% range", rows,
                                               "Lead over the next (95% range)")),
            "detail": ["A reversal is a spot where Claude Sonnet, reading the text, says the engine's words mean the "
                       f"opposite of the human transcript's. In {neg.mark(neg.in_ten())} of them, a “not” was lost or added. "
                       "They are judged from the text only, not yet checked by ear.",
                       f"We count each engine's own cases only. Left out: {len(shared)} spots where every engine wrote the "
                       "same thing against the human transcript. Those say more about the transcript than about any one engine."],
            "table": rows, "rows": path,
            "sources": ["findings/judge/full-v1.csv", "findings/judge/answers-claude-sonnet-5-5-full-v1.csv"],
            "checks": ["site-23", "site-24", "site-25", "paper-14", "paper-16", "fn-05", "fn-06"]}


def reversal_headline(leads: list[list[str]]) -> tuple[str, str]:
    """A headline and a second line from each data set's lead group (the top engine and any
    within chance of it)."""
    names = list(NAMES.values())
    every = set.intersection(*(set(l) for l in leads))
    if len(every) == 1:
        e = next(iter(every))
        clear = [("the " if names[i] == "Supreme Court" else "") + names[i] for i, l in enumerate(leads) if l == [e]]
        return (f"{e} reverses the meaning most often, or within chance of the most, on all four data sets.",
                f"It is clearly ahead of every other engine only on {and_list(clear)}." if clear else "")
    return "Most reversals of meaning: " + "; ".join(f"{n}: {and_list(l)}" for n, l in zip(names, leads)) + ".", ""


# --- 3. the rule decides between two engines ------------------------------------------------

def flip() -> dict:
    t = pd.read_csv(FINDINGS / "flip" / "per-argument.csv")
    t["qwen3_better_benchmark"] = t.Qwen3_benchmark < t.Whisper_benchmark
    t["whisper_better_verbatim"] = t.Whisper_verbatim < t.Qwen3_verbatim
    t["flip"] = t.qwen3_better_benchmark & t.whisper_better_verbatim
    n, k = len(t), int(t.flip.sum())
    lo, hi = bootstrap(t, lambda p: 100 * p.flip.mean())
    path = write_rows("flip", t)
    return {"id": "flip",
            # Noah, 25 Nov 2026: "The scoring rule picks the winner" was "so oversimplified to the point of
            # meaninglessness". It says which engines, where, and how often.
            "headline": f"In {100 * k / n:.0f}% of Supreme Court arguments, the rule decides whether Qwen3 or Whisper scores better.",
            "sub": f"In {k} of {n}, Qwen3 has the lower error rate on the benchmark rule, which ignores capitals, punctuation and "
                   "fillers, and Whisper on the verbatim rule, which counts them.",
            # Every argument as a dot, Whisper's rate against Qwen3's, with the rule as a switch
            # (24 Nov 2026; it was one square per argument): the cloud crosses the line.
            "chart": {"kind": "scatter", "modes": [["benchmark", "Benchmark rule"], ["verbatim", "Verbatim rule"]],
                      "x": "Whisper", "y": "Qwen3",
                      "points": [{"id": f"{r.docket} {r.term}", "name": f"No. {str(r.docket).split('_')[0]}", "group": r.term,
                                  "x": {"benchmark": round(r.Whisper_benchmark, 2), "verbatim": round(r.Whisper_verbatim, 2)},
                                  "y": {"benchmark": round(r.Qwen3_benchmark, 2), "verbatim": round(r.Qwen3_verbatim, 2)}}
                                 for r in t.itertuples()],
                      "key": "Each dot is one Supreme Court argument. Below the dashed line Qwen3 has the lower error rate; "
                             "above it, Whisper. Switch the rule and watch them cross. The engine and data set filters don't "
                             "apply here."},
            "detail": [f"95% range of that share, resampling arguments: {lo:.0f}% to {hi:.0f}%.",
                       "The benchmark rule ignores capitals, punctuation and fillers. The verbatim rule counts them as the "
                       "official transcript writes them.",
                       "Almost all the difference is punctuation and capitals. Ignore just those, still counting fillers "
                       "and restarts, and Qwen3 is closer to the record in about 238 of the 258 "
                       "(fact-check paper-11, 12 November)."],
            "table": [], "rows": path,
            "sources": ["findings/flip/per-argument.csv", "tools/flip.py"],
            "checks": ["paper-11", "paper-12", "fn-14", "fn-15"]}


# --- 4. garbled text ----------------------------------------------------------------------

def garbled() -> dict:
    import build_site
    own = build_site.own_cases()
    m = own[(own.kind == "meaning") & (own.s_meaning != "")]
    rows, wins, cells = [], 0, []
    for corpus in NAMES:
        s = m[(m.corpus == corpus) & m.engine.isin(engines_of(corpus))]
        g = s.assign(g=(s.s_meaning == "garbled").astype(int)).groupby([s.recording.astype(str), "engine"]).g \
            .agg(["sum", "count"]).unstack(fill_value=0)
        if "Parakeet" not in g["sum"] or "Qwen3" not in g["sum"]:
            continue
        per = pd.DataFrame({"pg": g["sum"]["Parakeet"], "pn": g["count"]["Parakeet"],
                            "qg": g["sum"]["Qwen3"], "qn": g["count"]["Qwen3"]})
        share = lambda a, b: 100 * a.sum() / max(b.sum(), 1)
        lo, hi = bootstrap(per, lambda p: share(p.pg, p.pn) - share(p.qg, p.qn))
        wins += lo > 0
        rows.append({"Data set": NAMES[corpus],
                     "Parakeet garbled": f"{share(per.pg, per.pn):.0f}% of {int(per.pn.sum()):,}",
                     "Qwen3 garbled": f"{share(per.qg, per.qn):.0f}% of {int(per.qn.sum()):,}",
                     "Difference (95% range)": f"{share(per.pg, per.pn) - share(per.qg, per.qn):.0f} points ({lo:.0f} to {hi:.0f})",
                     "": verdict(lo, hi)})
        # Every engine is drawn; the finding itself is the two it names.
        cells += [cell(corpus, e, lead=e in ("Parakeet", "Qwen3"), share=share(g["sum"][e], g["count"][e]),
                       tip=[f"{int(g['sum'][e].sum()):,} of {int(g['count'][e].sum()):,} judged errors"])
                  for e in engines_of(corpus) if e in g["sum"]]
    path = write_rows("garbled", m[["corpus", "part", "recording", "engine", "start", "record", "engine_wrote", "s_meaning"]])
    return {"id": "garbled",
            "headline": "Parakeet's errors are more often garbled than Qwen3's" +
                        (" on all four data sets, beyond chance on each." if wins == len(rows) == 4
                         else f", beyond chance on {wins} of {len(rows)} data sets."),
            "sub": "Garbled means the engine's words no longer make sense.",
            "chart": facets(cells, [measure("share", "Garbled", 0, "%")],
                            "Share of each engine's meaning errors that are garbled. Ringed (bold as bars): the two engines the "
                            "finding compares. The others are shown beside them, with no test of chance.",
                            ranges=ranges_line("Parakeet's garbled share minus Qwen3's, with its 95% range", rows,
                                               "Difference (95% range)")),
            "detail": ["Garbled: Claude Sonnet, reading the text, says the engine's words no longer make sense. The shares "
                       "are of each engine's own judged meaning cases.",
                       "Parakeet writes its words with a tiny language model, Qwen3 with a large one. This fits a large "
                       "language model rescuing unclear words, but it does not prove the cause.",
                       "Judged from the text only, not yet checked by ear."],
            "table": rows, "rows": path,
            "sources": ["findings/judge/full-v1.csv", "findings/judge/answers-claude-sonnet-5-5-full-v1.csv"],
            "checks": ["paper-26", "fn-13"]}


# --- 5. long deletions given back ---------------------------------------------------------

def probe() -> dict:
    import build_site
    # Only the stretches the skip search still finds; the same rows as the data-set pages.
    p, probed = build_site.probe_rows()
    rows = []
    for e, s in list(p.groupby("engine")) + [("All", p)]:
        c = s.outcome.value_counts(normalize=True) * 100
        rows.append({"Engine": e, "Stretches": len(s), "Written in full": f"{c.get('written in full', 0):.0f}%",
                     "Partly": f"{c.get('partly written', 0):.0f}%", "Left out again": f"{c.get('left out again', 0):.0f}%"})
    full = (p.outcome == "written in full").mean() * 100
    again = (p.outcome == "left out again").mean() * 100
    per = p.assign(full=(p.outcome == "written in full").astype(int)).groupby(["corpus", "recording"]).full.agg(["sum", "count"])
    lo, hi = bootstrap(per, lambda d: 100 * d["sum"].sum() / d["count"].sum())
    # "More than half" only when the whole range is above half.
    how_many = "More than half of the" if lo > 50 else "Many"
    path = write_rows("probe", p.drop(columns=["text_a", "text_b"], errors="ignore"))
    return {"id": "probe",
            "headline": f"{how_many} skipped stretches are not a failure to hear: given one again as a fresh one-minute "
                        f"clip, the same engine wrote it in full {full:.0f}% of the time and left it out again {again:.0f}%.",
            "detail": [f"95% range of the share written in full, resampling recordings: {lo:.0f}% to {hi:.0f}%.",
                       f"{len(p):,} stretches (of {probed:,} tested; the rest are no longer found after later repairs) where an "
                       f"engine wrote nothing for a run of words, typically {p.tokens.median():.0f}, that other engines wrote. Each was cut "
                       "again as two one-minute clips and decoded alone; the better clip counts. In full: at least "
                       f"{build_site.PROBE_FULL:.0%} of the missing words; left out again: under {build_site.PROBE_AGAIN:.0%}.",
                       "So many of these deletions depend on how the whole recording was transcribed, not on the audio alone; "
                       "the test does not say which step. Nemotron, which ran on a rented machine, is not in it."],
            "table": rows, "rows": path,
            "sources": ["findings/audit/probe.csv", "tools/probe_skips.py"],
            "checks": ["site-36", "fn-16", "fn-17"]}


# --- 6. when the reference itself is doubted -------------------------------------------

def reference_doubt() -> dict:
    import build_site
    t = build_site.doubt_cases()   # the one filter every doubt share uses (21 Nov 2026)
    rows, cells = [], []
    for corpus in NAMES:
        s = t[t.corpus == corpus]
        own, shared = s[s.source != "all-agree"], s[s.source == "all-agree"]
        pct = lambda x: f"{100 * (x.s_reference_doubt == 'yes').mean():.0f}%" if len(x) else "-"
        rows.append({"Data set": NAMES[corpus], "Cases": f"{len(s):,}", "Reference looks wrong": pct(s),
                     "In one engine's errors": pct(own), "Where every engine agrees against it": pct(shared)})
        val = lambda x: 100 * (x.s_reference_doubt == "yes").mean() if len(x) else None
        cells += [cell(corpus, label, share=val(x), tip=[f"{int((x.s_reference_doubt == 'yes').sum()):,} of {len(x):,} cases"])
                  for label, x in (("One engine wrong", own), ("All cases", s), ("Every engine agrees", shared))]
    path = write_rows("reference-doubt", t[["corpus", "part", "recording", "engine", "source", "start", "record",
                                             "engine_wrote", "s_reference_doubt"]])
    top = max(rows, key=lambda r: float(r["Reference looks wrong"].rstrip("%")))
    # The sub-line says which way the share moves, from the numbers (21 Nov 2026, code review:
    # it said "rises to" whatever they were, and printed "-" with no shared cases).
    t_top = t[t.corpus == next(c for c in NAMES if NAMES[c] == top["Data set"])]
    shared, own = t_top[t_top.source == "all-agree"], t_top[t_top.source != "all-agree"]
    share = lambda x: 100 * (x.s_reference_doubt == "yes").mean()
    in_own = f"in one engine's own errors, it is {top['In one engine' + chr(39) + 's errors']}."
    if len(shared) and len(own):
        way = "rises to" if share(shared) > share(t_top) else "falls to" if share(shared) < share(t_top) else "stays at"
        sub = f"Where every engine agrees against the transcript, that {way} " \
              f"{top['Where every engine agrees against it']}; {in_own}"
    else:
        sub = in_own[:1].upper() + in_own[1:]
    return {"id": "reference-doubt",
            "headline": f"The AI judge doubts the human transcript most on {top['Data set']}: in "
                        f"{top['Reference looks wrong']} of its cases.",
            "sub": sub,
            "chart": facets(cells, [measure("share", "Looks wrong", 0, "%")],
                            "Share of cases where the AI judge says the human transcript itself looks wrong. The engine filter "
                            "doesn't apply here.",
                            series={"One engine wrong": ["1", "var(--muted)"], "All cases": ["A", "var(--accent)"],
                                    "Every engine agrees": ["E", "var(--diff)"]}),
            "detail": ["For each case, Claude Sonnet was asked whether the human transcript itself looks wrong. Only "
                       "“yes” counts here; the “maybe” answers are in the rows.",
                       "A human transcript is one listener's judgment. Where every engine agrees against it, it is "
                       "worth a listen.",
                       "Judged from the text only. Cases where the engine wrote only "
                       "\u201chm\u201d are left out, as in the other findings."],
            "table": rows, "rows": path,
            "sources": ["findings/judge/full-v1.csv", "findings/judge/answers-claude-sonnet-5-5-full-v1.csv"],
            "checks": ["site-33", "site-34", "paper-22", "fn-08", "fn-09"]}


# --- 7. the data sets: how much harder conversation is ------------------------------------

def by_dataset() -> dict:
    t = pd.read_csv(DATA / "recordings.csv")
    t["errors"] = t.substituted + t.dropped + t.added
    rows, best, worst, cells = [], {}, {}, []
    for corpus in NAMES:
        s = t[(t.corpus == corpus) & t.engine.isin(engines_of(corpus))]
        g = s.groupby("engine")[["errors", "reference_words"]].sum()
        rate = (g.errors / g.reference_words * 100).sort_values()
        best[corpus], worst[corpus] = rate.iloc[0], rate.iloc[-1]
        cells += [cell(corpus, e, wer=r) for e, r in rate.items()]
        rows.append({"Data set": NAMES[corpus], "Hours": f"{s.groupby('recording').minutes.first().sum() / 60:.0f}",
                     "Best engine": f"{rate.index[0]} {rate.iloc[0]:.1f}%", "Worst engine": f"{rate.index[-1]} {rate.iloc[-1]:.1f}%"})
    easiest = min(best, key=best.get)
    ratios = sorted(best[c] / best[easiest] for c in NAMES if c != easiest)
    return {"id": "datasets",
            "headline": f"The best engine makes {ratios[0]:.1f} to {ratios[-1]:.1f} times as many errors on the other three data "
                        f"sets as on the {NAMES[easiest]}.",
            "chart": facets(cells, [measure("wer", "Word error rate", 1, "%")],
                            "Word error rate of the best and the worst engine on each data set (as bars, every engine), among "
                            "the engines chosen above.", ends=True),
            "detail": ["Best and worst engine on each data set, by word error rate on the benchmark rule.",
                       "The Court's arguments are formal, well-recorded speech with a professional transcript. The others "
                       "are conversations, accented speech or conference calls."],
            "table": rows, "rows": write_rows("datasets", t[["corpus", "recording", "engine", "minutes", "reference_words", "errors"]]),
            "sources": ["site/data/recordings.csv"], "checks": ["fn-07"]}


# --- 8. restarts: verbatim or tidy ----------------------------------------------------------

def restarts() -> dict:
    t = pd.read_csv(FINDINGS / "failures" / "edits" / "restart-rates.csv")
    # Each restart an engine wrote only once, by recording, so the lead can be tested by
    # resampling recordings like the other comparisons here. Only "dropped" is saved per
    # restart, so the test is on restarts written once, the mirror of "kept". That file is
    # kept out of git (24 MB unpacked), so on a laptop without it the table has no range.
    gz = FINDINGS / "failures" / "edits" / "restarts-dropped.csv.gz"
    once = pd.read_csv(gz, usecols=["corpus", "recording", "engine"]) if gz.exists() else None
    if once is None:
        print(f"findings_page: {gz.name} is missing (git-ignored); the restarts finding has no 95% range")
    recs = pd.read_csv(DATA / "recordings.csv", usecols=["corpus", "recording"]).astype({"recording": str})
    rows, lowest, kept, tests, cells = [], [], {}, {}, []
    everywhere = set.intersection(*(set(engines_of(c)) for c in NAMES))
    for corpus in NAMES:
        s = t[(t.corpus == corpus) & t.engine.isin(engines_of(corpus))].sort_values("kept_pct", ascending=False)
        if s.empty:
            continue
        main = s[s.engine.isin(everywhere)]
        low = main.engine.iloc[-1]
        lowest.append(low)
        kept[corpus] = main.set_index("engine").kept_pct
        # The low keeper against the engine that writes the most restarts once after it.
        nxt = main[main.engine != low].sort_values("dropped", ascending=False).engine.iloc[0]
        row = {"Data set": NAMES[corpus], "Restarts in the reference": f"{int(s.in_record.iloc[0]):,}",
               "Kept, most first": ", ".join(f"{r.engine} {r.kept_pct:.0f}%" for r in s.itertuples())}
        if once is not None:
            o = once[once.corpus == corpus]
            per = (o.groupby([o.recording.astype(str), "engine"]).size().unstack(fill_value=0)
                   .reindex(index=recs[recs.corpus == corpus].recording.unique(), columns=[low, nxt], fill_value=0))
            lo, hi = bootstrap(per, lambda p: p[low].sum() - p[nxt].sum())
            lead = int(per[low].sum() - per[nxt].sum())
            tests[corpus] = verdict(lo, hi)
            row["Written only once: lead of the lowest keeper over the next (95% range)"] = (
                f"{low} +{lead:,} over {nxt} ({lo:+,.0f} to {hi:+,.0f})")
            row[""] = verdict(lo, hi)
        rows.append(row)
        cells += [cell(corpus, r.engine, lead=r.engine == low, kept=r.kept_pct) for r in s.itertuples()]
    who = max(dict.fromkeys(lowest), key=lowest.count)
    mine = [k[who] for k in kept.values()]
    rest = [v for k in kept.values() for e, v in k.items() if e != who]
    beyond = sum(v == "beyond chance" for v in tests.values())
    return {"id": "restarts",
            "headline": f"{who} tidies speech more than the others: of the {WORDS[len(everywhere)]} engines that ran on "
                        f"every data set, it keeps the fewest repeated words" +
                        (" on each one." if lowest.count(who) == len(rows) else f" on {lowest.count(who)} of {len(rows)}."),
            "sub": f"It keeps {min(mine):.0f} to {max(mine):.0f}% of them; the others keep {min(rest):.0f} to {max(rest):.0f}%"
                   + ("." if not tests else ". The gap is beyond chance on each data set." if beyond == len(rows)
                      else f". The gap is beyond chance on {beyond} of {len(rows)} data sets."),
            "chart": facets(cells, [measure("kept", "Kept", 0, "%")],
                            "Share of the repeated words in the human transcript that each engine wrote too. Ringed (bold as "
                            "bars): the lowest of the engines that ran on every data set."),
            "detail": ["What we count: a word or phrase the human transcript writes twice in a row (“we we went”), and "
                       "whether the engine wrote the repeat too. The 95% range tests the lowest keeper's lead in repeats "
                       "written only once, resampling recordings.",
                       "Whisper and Qwen3 both have a sizeable text side. Whisper's learned only from transcripts; Qwen3's "
                       "is a pretrained language model. Yet they sit far apart: Qwen3 keeps "
                       + f"{min(k['Qwen3'] for k in kept.values()):.0f} to {max(k['Qwen3'] for k in kept.values()):.0f}%.",
                       "Whisper large-v3 learned from web transcripts and from 4 million hours written by an earlier "
                       "Whisper. Its makers don't say how tidy that text was, and Qwen3's don't say what its fine-tuning "
                       "text looked like (see the Models page).",
                       "From the edits search of 13 November, after the timing repairs, the “hm” rule and "
                       "Canary's and Granite's re-decode. Of these four data sets, Canary and Granite ran only on EdAcc, so "
                       "they are in its row and not in the headline."],
            "table": rows, "rows": write_rows("restarts", t),
            "sources": ["findings/failures/edits/restart-rates.csv", "findings/failures/edits/restarts-dropped.csv.gz",
                        "tools/find_edits.py"],
            "checks": ["fn-10", "fn-11", "fn-12"]}


#: The page's sections, in order: (id, title, one line, finding ids).
# --- 9. how OpenAI's normalizer counts the same words written two ways -----------------

#: What the problems are called in the finding (tools/normalizer_page.GROUPS has the full text).
NORMALIZER_GROUPS = {"parentheses": "section letters in parentheses", "compound": "hyphens and compounds",
                     "possessive": "possessives read as “is”"}


def normalizer() -> dict:
    """Where OpenAI's normalizer, the standard for scoring, counts the same words written two
    ways as an error (tools/normalizer_audit.py; the full page is site/normalizer.html)."""
    spots = pd.read_csv(FINDINGS / "normalizer" / "spots.csv", dtype=str, keep_default_na=False)
    import normalizer_audit
    spots = spots[~spots.group.isin(normalizer_audit.LEFT_OUT)]
    spots["errors"] = spots.errors.astype(int)
    counts = pd.read_csv(FINDINGS / "normalizer" / "counts.csv")
    by = spots.groupby(["corpus", "engine"]).errors.sum()
    counts["forgiven"] = [int(by.get((c, e), 0)) for c, e in zip(counts.corpus, counts.engine)]
    counts["share"] = 100 * counts.forgiven / counts.errors_openai
    lo, hi = {}, {}
    for c in NAMES:
        s = counts[counts.corpus == c]
        lo[c], hi[c] = s.share.min(), s.share.max()
    rest = [c for c in NAMES if c != "scotus"]
    top = spots[spots.corpus == "scotus"].groupby("group").errors.sum().sort_values(ascending=False)
    biggest = [NORMALIZER_GROUPS.get(g, g) for g in top.index[:3]]
    cells = [cell(r.corpus, r.engine, share=r.share, tip=[f"{r.forgiven:,} of {r.errors_openai:,} errors"])
             for c in NAMES for r in counts[counts.corpus == c].itertuples()]
    table = [{"Data set": NAMES[c], "Engine": r.engine, "Errors counted": f"{r.errors_openai:,}",
              "Same words written two ways": f"{r.forgiven:,}", "Share": f"{r.share:.1f}%"}
             for c in NAMES for r in counts[counts.corpus == c].sort_values("share", ascending=False).itertuples()]
    # Which near-tied pairs change places when these stretches are forgiven.
    swapped = []
    for c in NAMES:
        s = counts[counts.corpus == c]
        before = list(s.sort_values("errors_openai").engine)
        after = list(s.assign(left=s.errors_openai - s.forgiven).sort_values("left").engine)
        swapped += [f"{a} and {b} on {NAMES[c]}" for a, b in zip(before, before[1:]) if after.index(a) > after.index(b)]
    swaps = (f"Forgiving these stretches reverses {and_list(swapped)}, which were nearly tied." if swapped
             else "No two engines change places when these stretches are forgiven.")
    return {"id": "normalizer",
            "headline": f"OpenAI’s Whisper normalizer, the most widely used scoring rule, counts {lo['scotus']:.1f}% to "
                        f"{hi['scotus']:.1f}% of each engine’s Supreme Court errors on words that were only written "
                        "differently.",
            "sub": f"{min(lo[c] for c in rest):.1f}% to {max(hi[c] for c in rest):.1f}% on the other data sets. The largest "
                   f"causes on the Court: {and_list(biggest)}.",
            "link": {"href": "normalizer.html", "text": "Every problem, with examples to hear, and what would fix it"},
            "chart": facets(cells, [measure("share", "Same words", 1, "%")],
                            "Share of each engine’s errors under OpenAI’s normalizer that are the same words written two ways."),
            "detail": ["OpenAI’s text normalizer was released with Whisper and is widely used in papers; the Open ASR "
                       "Leaderboard began from it and has since changed its own copy. Every recording was scored with it alone and with our own rules after it; a stretch "
                       "counts here when it finds an error, our rules find the same words, and it still finds them different "
                       "when given the stretch whole, as the leaderboards give it whole texts.",
                       "The share differs between engines, so the rule shifts how engines compare, not only how many "
                       "errors they make. " + swaps],
            "table": table, "rows": write_rows("normalizer", counts[["corpus", "engine", "errors_openai", "forgiven"]]),
            "sources": ["findings/normalizer/spots.csv", "findings/normalizer/counts.csv"], "checks": []}


SECTIONS = [
    ("engines", "Between engines", "Which engine gets the most words right, and what kinds of mistakes each one makes.",
     ["error-rates", "reversals"]),
    ("datasets", "Between data sets", "How much the kind of speech, and the human transcript itself, change the picture.",
     ["datasets", "reference-doubt"]),
    ("philosophies", "Between design philosophies",
     "How an engine is built (around a small or a large language model) and how it was trained (on word-for-word or "
     "tidied text).",
     ["restarts", "garbled"]),
    ("measuring", "About the measuring itself", "How the scoring rule itself shapes every number on this page.",
     ["normalizer", "flip"]),   # "probe" (long deletions given back) held back since 14 Nov 2026
]


def page_data() -> dict:
    """Everything the page shows, worked out now."""
    # probe() (long deletions given back) is off since 14 Nov 2026: deletion results are held back
    # (findings/failures/skips/implementation-check-2026-11-14.md).
    findings = [error_rates(), reversals(), by_dataset(), reference_doubt(), restarts(), garbled(), normalizer(), flip()]
    # The fact-checks themselves, so a reader can see what each one found.
    verdicts = {}
    for name in ("claims-site", "claims-paper", "claims-new-pages"):
        src = FINDINGS / "audit" / f"{name}.csv"
        if src.exists():
            shutil.copyfile(src, DATA / f"fact-check-{name.split('-', 1)[1]}.csv")
            c = pd.read_csv(src, dtype=str, keep_default_na=False)
            verdicts.update(dict(zip(c.id, c.verdict)))
    for f in findings:
        f["checks"] = [{"id": i, "verdict": verdicts.get(i, "")} for i in f["checks"]]
    by_id = {f["id"]: f for f in findings}
    sections = [{"id": i, "title": t, "intro": line, "findings": [by_id[k] for k in ids]} for i, t, line, ids in SECTIONS]
    import build_site
    return {"names": NAMES, "engines": list(dict.fromkeys(e for c in NAMES for e in build_site.DATASETS[c]["engines"])),
            "sections": sections, "literature": literature(), "factChecks": ["data/fact-check-site.csv", "data/fact-check-paper.csv",
                                                                         "data/fact-check-new-pages.csv"]}


def literature() -> list[dict]:
    """What the literature found and whether we see it (findings/literature-vs-ours/claims.csv), when it exists."""
    path = FINDINGS / "literature-vs-ours" / "claims.csv"
    if not path.exists():
        return []
    shutil.copyfile(path, DATA / "literature-vs-ours.csv")
    t = pd.read_csv(path, dtype=str, keep_default_na=False)
    return t.to_dict("records")


if __name__ == "__main__":
    for f in (f for s in page_data()["sections"] for f in s["findings"]):
        print(f["headline"], f.get("sub", ""))
        for r in f["table"]:
            print("   ", json.dumps(r, ensure_ascii=False))
