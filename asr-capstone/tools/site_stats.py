"""Every statistic the website quotes in its sentences, worked out from findings/ at build time.

Written 14 November 2026 for the claims audit (findings/audit/claims-2026-11-14.csv). The
earlier fact-checks found that most wrong claims were numbers typed into sentences that had
gone stale, and the audit found generalities ("most", "often") with no number behind them.
So a sentence on the site that states a number or a quantity takes it from here:

    import site_stats as S
    f"Where Parakeet differs it {S.get('parakeet-garble').mark('mostly')} writes a non-word"

`mark()` writes the statistic into the sentence as [[shown|detail|id]], which the pages'
rich() (tools/site_page/site.js) shows with a dotted underline and a box with the detail on
hover, focus or tap. `inline()` gives the short number to write into the sentence itself.
Each statistic writes the rows it counted to site/data/stat-<id>.csv, so a reader can check
it, and lives in STATS below with the file it comes from.

Inline or hover (site-decisions.md, 14 Nov): the number goes in the sentence when it is
the point and is short ("7 in 10", "0.4 an hour"), above all in headlines; otherwise a word
carries the sentence and the number sits in the hover box, with what it is out of and where
it was counted.

    python tools/site_stats.py          # work out every statistic and print it
"""

from __future__ import annotations

import functools
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

CAPSTONE = Path(__file__).resolve().parents[1]
FINDINGS = CAPSTONE / "findings"
DATA = CAPSTONE / "site" / "data"


@dataclass
class Stat:
    """One statistic: `n` of `of` (or a value), what was counted, and where."""
    id: str
    what: str                      # what was counted, as a phrase: "pairs where only Parakeet differs"
    source: str                    # the file(s) it was counted from, relative to findings/
    n: float | None = None         # the count, or the value of a rate
    of: float | None = None        # what it is out of (None for a rate)
    unit: str = ""                 # for a rate: "an hour", "points" ...
    note: str = ""                 # anything a reader needs: the chance test, a caveat
    rows: pd.DataFrame | None = field(default=None, repr=False)

    @property
    def share(self) -> float | None:
        return None if self.n is None or not self.of else self.n / self.of

    def pct(self, digits: int = 0) -> str:
        return f"{100 * self.share:.{digits}f}%"

    def in_ten(self) -> str:
        """"7 in 10": the share rounded to tenths, for a headline."""
        k = round(10 * self.share)
        return "almost none" if k == 0 else "nearly all" if k == 10 else f"{k} in 10"

    def count(self) -> str:
        """The full count, for the hover box: "3,006 of 2,285,399 word errors ... (0.13%)"."""
        n = f"{self.n:,.0f}" if self.n is not None and float(self.n).is_integer() else f"{self.n:,.2f}"
        if self.of is None:
            return f"{n} {self.unit}".strip()
        return f"{n} of {self.of:,.0f} ({self.pct(2 if self.share < 0.01 else 0)}): {self.what}"

    def detail(self) -> str:
        text = f"{self.count()}" + ("" if self.of is not None else f": {self.what}")
        text += f". Counted from findings/{self.source}"
        if self.note:
            text += f". {self.note}"
        text += "."
        return text.replace("|", "/").replace("]]", "] ]")

    def in_words(self) -> str:
        """A rate per hour in whole numbers, for a sentence: "once every 3 hours", "twice an
        hour", "46 times an hour" (3 Dec 2026: the research on number formats advises against
        decimals below 1 in running text; the exact rate stays in the box). Every such rate
        on the site is per hour of audio, and the words say so. The sentence says "about"
        before it."""
        r = float(self.n)
        if r >= 2.5:
            return f"{round(r):,} times in an hour of audio"
        if r >= 1.75:
            return "twice in an hour of audio"
        if r >= 1.25:
            return "once or twice in an hour of audio"
        if r >= 0.75:
            return "once in an hour of audio"
        if r >= 0.58:
            return "twice in every 3 hours of audio"
        return f"once in every {round(1 / r):,} hours of audio"

    def inline(self, style: str = "pct") -> str:
        if self.of is None:
            return self.in_words() if style == "words" and self.unit == "an hour" else self.count()
        return {"pct": self.pct(), "ten": self.in_ten(), "count": f"{self.n:,.0f} of {self.of:,.0f}",
                "one": f"1 in {round(self.of / self.n / 10) * 10 if self.of / self.n > 100 else round(self.of / self.n):,}"}[style]

    def mark(self, shown: str | None = None, style: str = "pct") -> str:
        """The statistic as it goes into a sentence: `shown` (default: the number itself),
        with the detail in the hover box and a link to the rows."""
        shown = shown or self.inline(style)
        return f"[[{shown}|{self.detail()}|{self.id}]]" if self.rows is not None else f"[[{shown}|{self.detail()}]]"


#: id -> function returning a Stat.
STATS: dict[str, Callable[[], Stat]] = {}
import catalog  # noqa: E402  (the data sets and engines: one list, tools/catalog.py)
CORPORA = catalog.CORPORA
NAMES = catalog.NAMES
#: The engines that ran on every data set, worked out from findings/recordings.csv (23 Nov 2026;
#: typed as Qwen3, Whisper, Parakeet, Nemotron before), so an engine run on all of them joins.
MAIN = catalog.main_engines()
#: Engine and data set pairs whose deletion rates stay held back (17 Nov 2026). Deletion
#: rates came back once Whisper and Parakeet were run again with our faults fixed, but
#: Noah's rule (14 Nov) holds a result even partly caused by our pipeline, and the skip
#: audit (findings/audit/skips.csv) still finds most of these pairs' deletions at our
#: joins or depending on piece length (counted on the site by the held-skips-* statistics
#: below; the figures here are as of 17 Nov): Nemotron on Earnings-22 70 of 105, Canary on
#: EdAcc 8 of 8, Granite on EdAcc 17 of 32.
#: Nemotron on the Supreme Court added 8 Dec 2026 (Noah: "Yes"): the audit had not seen its
#: spliced runs since 16 Nov; fixed, it finds 73 of 107 depending on piece length and 10
#: lost joining pieces (findings/integrity/README.md, "A blind spot found by the rebuild").
DELETIONS_HELD = {("earnings22", "Nemotron"), ("scotus", "Nemotron"), ("edacc", "Canary"), ("edacc", "Granite")}
#: Said in every statistic that rests on the AI judge.
JUDGE = "as judged by Claude Sonnet from the text, not by ear"


def stat(fn: Callable[..., Stat]) -> Callable[..., Stat]:
    """Registers fn as a statistic. A function that takes a data set is registered once
    per data set, as <name>-<corpus>."""
    import inspect
    name = fn.__name__.replace("_", "-")
    if inspect.signature(fn).parameters:
        for c in CORPORA:
            STATS[f"{name}-{c}"] = functools.partial(fn, c)
    else:
        STATS[name] = fn
    return fn


@functools.cache
def get(id: str) -> Stat:
    s = STATS[id]()
    if s is None:
        raise KeyError(f"{id}: no data")
    s.id = id
    if s.rows is not None:
        DATA.mkdir(parents=True, exist_ok=True)
        s.rows.to_csv(DATA / f"stat-{id}.csv", index=False, encoding="utf-8")
    return s


# ---------------------------------------------------------------------------
# The statistics. Each says what it counts and where; the rows go to site/data.
# ---------------------------------------------------------------------------

def _bs():
    import build_site
    return build_site


def _engine_hours(corpus: str | None = None) -> float:
    t = pd.read_csv(FINDINGS / "failures" / "meaning" / "counts.csv")
    t = t[t.engine.isin(MAIN)]
    if corpus:
        t = t[t.corpus == corpus]
    return float(t.hours.sum())


def _main_cases(corpus: str | None = None) -> pd.DataFrame:
    t = _bs().own_cases()
    t = t[t.engine.isin(MAIN)]
    return t[t.corpus == corpus] if corpus else t


def _serious(t: pd.DataFrame) -> pd.Series:
    """A serious change of meaning: the judge says the words change or reverse the meaning
    (not garbled, not the same) and rates it 3 or 4 of 4 ("4 reverses or loses the point")."""
    return t.s_meaning.isin(["changed", "opposite"]) & (t.s_severity >= 3)


ROW_COLS = ["corpus", "recording", "engine", "kind", "subkind", "start", "record", "engine_wrote",
            "s_meaning", "s_severity", "s_follow_up", "s_reference_doubt"]


def _paths() -> dict:
    import yaml
    return yaml.safe_load((CAPSTONE / "local-paths.yaml").read_text(encoding="utf-8"))


@stat
def serious() -> Stat:
    """Front page: how many word errors are a serious change of meaning."""
    hit = _main_cases()
    hit = hit[_serious(hit)]
    rec = pd.read_csv(FINDINGS / "recordings.csv")
    rec = rec[rec.engine.isin(MAIN) & rec.corpus.isin(CORPORA)]
    errors = int((rec.substituted + rec.dropped + rec.added).sum())
    return Stat("", "word errors that the AI judge says change or reverse the meaning and rates serious (3 or 4 of 4), for Qwen3, "
                    f"Whisper, Parakeet and Nemotron on all four data sets; {JUDGE}. Only the spots the searches list "
                    "were judged, so names and other errors the searches skip are not in the count",
                "judge/answers-claude-sonnet-5-5-full-v1.csv and recordings.csv", n=len(hit), of=errors,
                rows=hit[ROW_COLS])


@stat
def serious_hour(corpus: str) -> Stat:
    """Serious changes of meaning per hour of audio, per engine."""
    t = _main_cases(corpus)
    hit = t[_serious(t)]
    hours = _engine_hours(corpus)
    return Stat("", f"serious changes of meaning (severity 3 or 4 of 4) per hour of audio for each engine on {NAMES[corpus]}: "
                    f"{len(hit):,} in {hours:,.0f} engine-hours; {JUDGE}",
                "judge/answers-claude-sonnet-5-5-full-v1.csv", n=round(len(hit) / hours, 2), unit="an hour",
                rows=hit[ROW_COLS])


@stat
def serious_hour_all() -> Stat:
    hit = _main_cases()
    hit = hit[_serious(hit)]
    hours = _engine_hours()
    by = ", ".join(f"{NAMES[c]} {get(f'serious-hour-{c}').n:.1f}" for c in CORPORA)
    return Stat("", f"serious changes of meaning per hour of audio for each engine, all four data sets: {len(hit):,} in "
                    f"{hours:,.0f} engine-hours ({by}); {JUDGE}",
                "judge/answers-claude-sonnet-5-5-full-v1.csv", n=round(len(hit) / hours, 1), unit="an hour")


@stat
def reads_smoothly() -> Stat:
    """Of the reversals the judge was asked about, how many it says read naturally."""
    t = _bs().counted()
    t = t[(t.s_meaning == "opposite") & (t.story_reads_naturally != "")]
    yes = t[t.story_reads_naturally == "yes"]
    maybe = int((t.story_reads_naturally == "maybe").sum())
    return Stat("", f"reversals that the AI judge says still read naturally (another {maybe} maybe), of the ones it was asked "
                    f"about; {JUDGE}", "judge/answers-claude-sonnet-5-5-full-v1.csv (the story question)",
                n=len(yes), of=len(t), rows=t[ROW_COLS + ["story_reads_naturally"]])


@stat
def reads_smoothly_changed() -> Stat:
    """Of the changed-meaning substitutions the judge was asked about, how many read naturally."""
    t = _bs().counted()
    t = t[(t.kind == "meaning") & (t.s_meaning == "changed") & (t.story_reads_naturally != "")]
    yes = t[t.story_reads_naturally == "yes"]
    maybe = int((t.story_reads_naturally == "maybe").sum())
    return Stat("", f"substitutions that change the meaning which the AI judge says still read naturally (another {maybe} "
                    f"maybe), of the ones it was asked about; {JUDGE}",
                "judge/answers-claude-sonnet-5-5-full-v1.csv (the story question)",
                n=len(yes), of=len(t), rows=t[ROW_COLS + ["story_reads_naturally"]])


@stat
def gap_hidden_all() -> Stat:
    t = _main_cases()
    t = t[(t.kind == "skips") & (t.s_follow_up != "")]
    hit = t[t.s_follow_up == "content lost, gap hidden"]
    return Stat("", f"left-out stretches on all four data sets where the AI judge says the text reads on with no sign of "
                    f"the gap; {JUDGE}", "judge/answers-claude-sonnet-5-5-full-v1.csv", n=len(hit), of=len(t),
                rows=t[ROW_COLS])


@stat
def opposite_share(corpus: str) -> Stat:
    """Of the rule's lost-or-added "not" cases, how many the judge says reverse the meaning."""
    t = _main_cases(corpus)
    t = t[(t.kind == "meaning") & (t.subkind == "negation") & (t.s_meaning != "")]
    hit = t[t.s_meaning == "opposite"]
    return Stat("", f"of the negation rule's finds on {NAMES[corpus]} that the AI judge says really reverse the meaning; {JUDGE}",
                "judge/answers-claude-sonnet-5-5-full-v1.csv", n=len(hit), of=len(t), rows=t[ROW_COLS])


@stat
def fact_hour(corpus: str) -> Stat:
    """Serious word or number substitutions per hour, per engine."""
    t = _main_cases(corpus)
    hit = t[(t.kind == "meaning") & t.subkind.isin(["number", "word"]) & _serious(t)]
    hours = _engine_hours(corpus)
    return Stat("", f"word or number substitutions the AI judge rates a serious change of meaning (severity 3 or 4), per hour "
                    f"of audio for each engine on {NAMES[corpus]}: {len(hit):,} in {hours:,.0f} engine-hours; {JUDGE}",
                "judge/answers-claude-sonnet-5-5-full-v1.csv", n=round(len(hit) / hours, 2), unit="an hour",
                rows=hit[ROW_COLS])


@stat
def invented_hour(corpus: str) -> Stat:
    """Insertions where the voice detector hears no speech, per hour, per engine."""
    t = pd.read_csv(FINDINGS / "failures" / "invented" / "counts.csv")
    t = t[(t.corpus == corpus) & t.engine.isin(MAIN)]
    return Stat("", f"insertions where the voice detector hears no speech and the reference has nothing, per hour of audio "
                    f"for each engine on {NAMES[corpus]}: {int(t.candidates.sum()):,} in {t.hours.sum():,.0f} engine-hours, "
                    "found by the rule, not checked by ear", "failures/invented/counts.csv",
                n=round(t.candidates.sum() / t.hours.sum(), 2), unit="an hour", rows=t)


@stat
def opposite_hour(corpus: str) -> Stat:
    """Reversals of meaning per hour, per engine, as the judge counts them."""
    t = _main_cases(corpus)
    hit = t[(t.kind == "meaning") & (t.s_meaning == "opposite")]
    hours = _engine_hours(corpus)
    return Stat("", f"substitutions the AI judge says reverse the meaning, per hour of audio for each engine on "
                    f"{NAMES[corpus]}: {len(hit):,} in {hours:,.0f} engine-hours; {JUDGE}",
                "judge/answers-claude-sonnet-5-5-full-v1.csv", n=round(len(hit) / hours, 2), unit="an hour",
                rows=hit[ROW_COLS])


@stat
def opposite_by_negation(corpus: str) -> Stat:
    """Of the reversals behind opposite_hour(), how many the negation rule found (14 Dec 2026)."""
    t = _main_cases(corpus)
    t = t[(t.kind == "meaning") & (t.s_meaning == "opposite")]
    hit = t[t.subkind == "negation"]
    return Stat("", f"of the places on {NAMES[corpus]} where the AI judge says the meaning is reversed, found by the rule for "
                    f"a lost or added negation; the others were found by the rule for a substituted word or number; {JUDGE}",
                "judge/answers-claude-sonnet-5-5-full-v1.csv", n=len(hit), of=len(t), rows=t[ROW_COLS])


def _rule_hour(corpus: str, kind: str, cols: list[str], what: str, leave_out=(), note: str = "") -> Stat:
    t = pd.read_csv(FINDINGS / "failures" / kind / "counts.csv")
    t = t[(t.corpus == corpus) & t.engine.isin(MAIN) & ~t.engine.isin(leave_out)]
    n = float(t[cols].sum().sum())
    return Stat("", f"{what} per hour of audio for each engine on {NAMES[corpus]}{note}: {n:,.0f} in {t.hours.sum():,.0f} "
                    f"engine-hours, found by the rule, not checked by ear", f"failures/{kind}/counts.csv",
                n=round(n / t.hours.sum(), 2), unit="an hour", rows=t)


@stat
def skips_hour(corpus: str) -> Stat:
    held = sorted(e for c, e in DELETIONS_HELD if c == corpus and e in MAIN)
    note = f" ({' and '.join(held)} left out: held back)" if held else ""
    return _rule_hour(corpus, "skips", ["candidates"], "left-out stretches of five words or more that another engine wrote",
                      leave_out=held, note=note)


def _skips_audit(corpus: str, engines: list[str]) -> pd.DataFrame:
    t = pd.read_csv(FINDINGS / "audit" / "skips.csv")
    return t[(t.corpus == corpus) & t.engine.isin(engines)]


@stat
def held_skips_ours() -> Stat:
    """Why Nemotron's Earnings-22 deletions stay held back (DELETIONS_HELD; typed as "70 of 105"
    on 17 Nov and stale after the 22 Nov rebuild, so counted here since 23 Nov 2026)."""
    return _held_nemotron_ours("earnings22")


@stat
def held_skips_piece() -> Stat:
    return _held_nemotron_piece("earnings22")


# The Supreme Court's, held back since 8 Dec 2026 (DELETIONS_HELD).
@stat
def held_skips_scotus() -> Stat:
    return _held_nemotron_ours("scotus")


@stat
def held_skips_scotus_piece() -> Stat:
    return _held_nemotron_piece("scotus")


def _held_nemotron_ours(corpus: str) -> Stat:
    t = _skips_audit(corpus, ["Nemotron"])
    ours = t[t.verdict != "no sign of our handling"]
    where = ("the " if corpus == "scotus" else "") + NAMES[corpus]
    return Stat("", f"Nemotron's left-out stretches on {where} that show a sign of our handling (near a join "
                    "between pieces, depending on piece length, the engine going quiet, the words written elsewhere)",
                "audit/skips.csv", n=len(ours), of=len(t), rows=ours)


def _held_nemotron_piece(corpus: str) -> Stat:
    t = _skips_audit(corpus, ["Nemotron"])
    ours = t[t.verdict != "no sign of our handling"]
    piece = ours[ours.verdict == "depends on piece length"]
    return Stat("", "of those, the ones that come and go with how long a piece of audio Nemotron was given",
                "audit/skips.csv", n=len(piece), of=len(ours), rows=piece)


@stat
def held_skips_join() -> Stat:
    t = _skips_audit("edacc", ["Canary", "Granite"])
    join = t[t.verdict == "near a join"]
    return Stat("", "Canary's and Granite's left-out stretches on EdAcc that sit near a join between the pieces we "
                    "cut the recordings into", "audit/skips.csv", n=len(join), of=len(t), rows=join)


@stat
def edits_hour(corpus: str) -> Stat:
    cols = ["dialect_changed", "restarts_dropped"] if corpus == "coraal" else ["restarts_dropped"]
    return _rule_hour(corpus, "edits", cols, "restarts written only once" + (
        " and African American Language grammar written as standard English" if corpus == "coraal" else ""))


@stat
def invented_talk(corpus: str) -> Stat:
    """How the judge reads insertions: the talk carrying on, a stock phrase, unrelated."""
    t = _bs().counted()
    t = t[(t.corpus == corpus) & (t.kind == "invented") & (t.s_follow_up != "")]
    shares = t.s_follow_up.value_counts()
    rest = ", ".join(f"{k} {v}" for k, v in shares.items() if k != "continues the talk")
    return Stat("", f"insertions on {NAMES[corpus]} that the AI judge reads as the talk carrying on (the others: {rest}); "
                    f"{JUDGE}", "judge/answers-claude-sonnet-5-5-full-v1.csv",
                n=int(shares.get("continues the talk", 0)), of=len(t), rows=t[ROW_COLS])


def _stray_name() -> pd.DataFrame:
    """Parakeet's stray speaker name, counted in the saved transcripts by
    findings/invented-words/parakeet-speaker-labels/names_by_engine.py."""
    return pd.read_csv(FINDINGS / "invented-words" / "parakeet-speaker-labels" / "names-by-engine.csv")


_STRAY_SOURCE = "invented-words/parakeet-speaker-labels/names-by-engine.csv"


@stat
def stray_name_times() -> Stat:
    """How many times Parakeet wrote the name "Burrus" on the Supreme Court recordings."""
    t = _stray_name()
    court = t[t.data_set == "Supreme Court"]
    p = court[court.engine == "Parakeet"].iloc[0]
    others = court[court.engine != "Parakeet"]
    return Stat("", f"the name “Burrus” in Parakeet's transcripts of the {int(p.files)} Supreme Court recordings, a name "
                    f"nobody says in them; the other engines ({', '.join(others.engine)}) wrote it "
                    f"{int(others['Burrus, times'].sum())} times. Counted in the text, not checked by ear",
                _STRAY_SOURCE, n=int(p["Burrus, times"]), unit="times", rows=t)


@stat
def stray_name_recordings() -> Stat:
    t = _stray_name()
    p = t[(t.data_set == "Supreme Court") & (t.engine == "Parakeet")].iloc[0]
    return Stat("", "Supreme Court recordings where Parakeet's transcript has the name “Burrus” at least once",
                _STRAY_SOURCE, n=int(p["Burrus, files with it"]), of=int(p.files), rows=t)


@stat
def stray_name_hour() -> Stat:
    t = _stray_name()
    p = t[(t.data_set == "Supreme Court") & (t.engine == "Parakeet")].iloc[0]
    return Stat("", f"times an hour Parakeet wrote the name “Burrus” on the Supreme Court recordings: "
                    f"{int(p['Burrus, times'])} in {p.hours:,.0f} hours of audio",
                _STRAY_SOURCE, n=round(p["Burrus, times"] / p.hours, 2), unit="an hour", rows=t)


@stat
def stray_name_elsewhere() -> Stat:
    t = _stray_name()
    rest = t[(t.data_set != "Supreme Court") & (t.engine == "Parakeet")]
    return Stat("", f"the name “Burrus” in Parakeet's transcripts of {', '.join(rest.data_set)} "
                    f"({int(rest.files.sum()):,} transcript files, every Parakeet run of them)",
                _STRAY_SOURCE, n=int(rest["Burrus, times"].sum()), unit="times", rows=t)


@stat
def invented_doubt(corpus: str) -> Stat:
    """Insertions where the judge thinks the reference may have missed real speech."""
    t = _bs().doubt_cases()
    t = t[(t.corpus == corpus) & (t.kind == "invented")]
    hit = t[t.s_reference_doubt.isin(["yes", "maybe"])]
    return Stat("", f"insertions on {NAMES[corpus]} where the AI judge says the reference may have left out words that were "
                    f"said (yes or maybe); {JUDGE}", "judge/answers-claude-sonnet-5-5-full-v1.csv",
                n=len(hit), of=len(t), rows=t[ROW_COLS])


@stat
def gap_hidden(corpus: str) -> Stat:
    """Deletions where the text reads on as if nothing were missing."""
    t = _main_cases(corpus)
    t = t[(t.kind == "skips") & (t.s_follow_up != "")]
    hit = t[t.s_follow_up == "content lost, gap hidden"]
    return Stat("", f"left-out stretches on {NAMES[corpus]} where the AI judge says the text reads on with no sign of the gap; "
                    f"{JUDGE}", "judge/answers-claude-sonnet-5-5-full-v1.csv", n=len(hit), of=len(t), rows=t[ROW_COLS])


@stat
def probe(corpus: str) -> Stat:
    """Left-out stretches the engine wrote in full when given the minute alone."""
    p, _ = _bs().probe_rows()
    p = p[p.corpus == corpus]
    if p.empty:
        return None
    full = p[p.outcome == "written in full"]
    again = int((p.outcome == "left out again").sum())
    return Stat("", f"left-out stretches on {NAMES[corpus]} that the same engine wrote in full (85% of the words or more) when "
                    f"given that minute alone as a fresh clip; it left out {again} again (under 40%). Nemotron, run on a "
                    "rented card, was not probed", "audit/probe.csv", n=len(full), of=len(p), rows=p)


@stat
def probe_all() -> Stat:
    p, _ = _bs().probe_rows()
    full = p[p.outcome == "written in full"]
    again = int((p.outcome == "left out again").sum())
    from findings_page import bootstrap
    per = p.assign(full=(p.outcome == "written in full").astype(int)).groupby(["corpus", "recording"]).full.agg(["sum", "count"])
    lo, hi = bootstrap(per, lambda d: d["sum"].sum() / d["count"].sum())
    return Stat("", f"left-out stretches that the same engine wrote in full (85% of the words or more) when given that minute "
                    f"alone; it left out {again} again (under 40%). 95% range {100 * lo:.0f} to {100 * hi:.0f}%, resampling "
                    "recordings. Nemotron was not probed", "audit/probe.csv", n=len(full), of=len(p), rows=p)


@stat
def restarts_once(corpus: str) -> Stat:
    """The engine that writes the most of the reference's restarts only once."""
    t = pd.read_csv(FINDINGS / "failures" / "edits" / "restart-rates.csv")
    t = t[t.corpus == corpus].sort_values("dropped_pct", ascending=False)
    top = t.iloc[0]
    others = ", ".join(f"{r.engine} {r.dropped_pct:.0f}%" for r in t.iloc[1:].itertuples())
    s = Stat("", f"restarts in the reference (a word or short phrase written twice in a row) that {top.engine} writes only "
                 f"once on {NAMES[corpus]}; the others: {others}", "failures/edits/restart-rates.csv",
             n=int(top.dropped), of=int(top.in_record), rows=t)
    s.note = ""
    s.engine = top.engine
    return s


@stat
def edacc_second_language() -> Stat:
    root = Path(_paths()["asr_corpora"]) / "edacc" / "unpacked" / "edacc_v1.0"
    t = pd.read_csv(root / "linguistic_background.csv")
    col = next(c for c in t.columns if c.startswith("What is/are your first language"))
    t = t[["PARTICIPANT_ID", col]].rename(columns={col: "first_languages"}).drop_duplicates("PARTICIPANT_ID")
    l2 = t[~t.first_languages.fillna("").str.contains("english", case=False)]
    return Stat("", "EdAcc speakers whose first languages (learned before age 5) do not include English",
                "EdAcc's linguistic_background.csv (the speakers' own answers)", n=len(l2), of=len(t), rows=t)


@stat
def earnings22_abroad() -> Stat:
    root = Path(_paths()["asr_corpora"]) / "earnings22"
    t = pd.read_csv(root / "metadata.csv")
    away = t[t["Language Family + Area Based"] != "English"]
    return Stat("", f"calls from companies based outside the English-speaking countries (Australia, Canada, South Africa, "
                    f"the UK and the US), as Earnings-22 groups them; {t['Country by Ticker'].nunique()} countries in all. "
                    "The data has no record of each speaker's own language",
                "Earnings-22's metadata.csv", n=len(away), of=len(t),
                rows=t[["File ID", "Ticker Symbol", "Country by Ticker", "Language Family + Area Based"]])


@stat
def audio_hours() -> Stat:
    """Front page: hours of audio across the four data sets, as each data-set page counts them."""
    bs = _bs()
    t = pd.read_csv(FINDINGS / "corpus" / "terms.csv")
    rows = [{"corpus": "scotus", "hours": float(t[t.term.isin(bs.TERMS)].audio_hours.sum())}]
    for c in CORPORA[1:]:
        p = pd.read_csv(FINDINGS / c / "engines-by-part.csv").drop_duplicates("part")
        rows.append({"corpus": c, "hours": float(p.audio_hours.sum())})
    rows = pd.DataFrame(rows)
    by = ", ".join(f"{NAMES[r.corpus]} {r.hours:,.0f}" for r in rows.itertuples())
    return Stat("", f"hours of audio in the four data sets ({by})",
                "corpus/terms.csv and <data set>/engines-by-part.csv", n=round(rows.hours.sum()),
                unit="hours", rows=rows)


def _tidy_cases() -> pd.DataFrame:
    """The smoothing study's sample v2 with Sonnet's answers (findings/smoothing/), one row per
    case drawn, the swapped repeats left out."""
    import json
    s = pd.read_csv(FINDINGS / "smoothing" / "judge-sample-v2.csv")
    a = pd.read_csv(FINDINGS / "smoothing" / "answers-claude-sonnet-5-5-smoothing-v2.csv")
    a = a[a.valid.astype(str) == "True"]
    j = pd.json_normalize(a.answer.map(json.loads).tolist()).rename(columns={"engine_1": "label_1", "engine_2": "label_2"})
    j["case"] = a.case.values
    return s[s.swap_of.isna()].merge(j, on="case")


TIDY_COLS = ["case", "corpus", "recording", "start", "record", "text_1", "text_2", "engine_1", "engine_2",
             "smoothing_type", "meaning_changed", "reference_looks_tidied_or_wrong", "reason"]


@stat
def tidy_meaning_machine() -> Stat:
    """Front page: of the places a language-model engine tidied speech that Parakeet and the
    reference transcript both kept, how many change the meaning."""
    t = _tidy_cases()
    t = t[t.direction == "lm_overrode"].copy()
    t["lm_label"] = t.label_2.where(t.parakeet_is == 1, t.label_1)
    t = t[t.lm_label == "smoothed"]
    hit = t[t.meaning_changed == "yes"]
    return Stat("", "places where a language-model engine (Whisper, Qwen3, Nemotron, Canary or Granite) tidied what "
                    "Parakeet and the reference transcript both kept, which change the meaning; a sample drawn across the four data "
                    f"sets, not weighted to their sizes; {JUDGE}",
                "smoothing/judge-sample-v2.csv and answers-claude-sonnet-5-5-smoothing-v2.csv",
                n=len(hit), of=len(t), rows=t[TIDY_COLS])


@stat
def tidy_meaning_human() -> Stat:
    """Front page: of the places the reference transcript tidied (or looks wrong) where Parakeet wrote the
    words as spoken, how many change the meaning."""
    t = _tidy_cases()
    t = t[(t.direction == "parakeet_alone_vs_reference") & (t.reference_looks_tidied_or_wrong == "yes")]
    hit = t[t.meaning_changed == "yes"]
    return Stat("", "places where the human reference transcript looks tidied (mostly a repeated word left out) and Parakeet wrote "
                    "the words as spoken, which change the meaning; this sees only tidying the other engines also did, "
                    f"so it is not an audit of the human transcripts; {JUDGE}",
                "smoothing/judge-sample-v2.csv and answers-claude-sonnet-5-5-smoothing-v2.csv",
                n=len(hit), of=len(t), rows=t[TIDY_COLS])


@stat
def reference_doubt(corpus: str) -> Stat:
    """Data-set pages (20 Nov 2026), the box on who wrote the reference: of the cases the judge
    read on a data set, how many it says the reference itself looks wrong (build_site.reference_doubt()
    gives the same share, with "maybe", in the folded detail)."""
    t = _bs().doubt_cases()
    t = t[t.corpus == corpus]
    hit = t[t.s_reference_doubt == "yes"]
    maybe = int((t.s_reference_doubt == "maybe").sum())
    return Stat("", f"cases the searches found on {NAMES[corpus]} where the AI judge says the reference itself looks "
                    f"wrong (another {maybe} maybe); {JUDGE}", "judge/answers-claude-sonnet-5-5-full-v1.csv",
                n=len(hit), of=len(t), rows=t[ROW_COLS])


@stat
def card_model_rated() -> Stat:
    """Data-set pages (20 Nov 2026, Noah: say the cards are picked by a model trained on his
    ratings): how many rated spots the card-picking ensemble was fitted on. tools/card_scores.py
    --report writes the counts to card-model-ensemble.json when it fits (21 Nov 2026: read as
    data, not parsed out of the report's prose, so a wording change there cannot break the build)."""
    path = FINDINGS / "screening" / "card-model-ensemble.json"
    if not path.exists():
        return None
    counts = json.loads(path.read_text(encoding="utf-8"))
    # 12 Dec 2026 (Noah: "Those were interest-screening ratings used only to pick and order cards,
    # not severity ratings"): the hover says what they are, and what they are not.
    return Stat("", "error spots the author screened by ear, marking each from 1 to 5 for how interesting it would "
                    "be to show. These are interest-screening marks, used only to pick and order the cards. They are "
                    "not severity ratings, and they are separate from the author's severity ratings (severity page), "
                    "the listening to errors in overlapping speech (audio page) and the blind listening on who was "
                    "right. The four card-picking models (logistic regression, a random forest and two "
                    "gradient-boosted models, averaged) were fitted to them, with “marked 4 or 5” as the target "
                    f"({counts['rated_4_5']} were)",
                "screening/card-model-ensemble.md", n=int(counts["rated"]))


#: What a word may stand for when it carries a statistic in a sentence ({stat:id=often}), as
#: (lowest, highest) share, or for a rate, (lowest, highest) value. fill() stops the build when a
#: rebuild moves the number outside its word's range, so a sentence cannot quietly turn false;
#: a word not listed here stops it too, until it is given a range (23 Nov 2026, Noah: one place
#: for the numbers, so a change to the data cannot break the site's sentences).
WORDS = {
    "often": (0.25, 0.75),
    "usually": (0.6, 0.9),
    "most": (0.5, 1.0),
    "most of them": (0.5, 1.0),
    "mostly": (0.5, 1.0),
    "minor": (0.0, 0.2),              # {stat:serious=minor}: the serious share of all errors
    "once an hour": (0.7, 1.4),       # a rate per hour
}


def check_word(s: Stat, shown: str) -> None:
    """Stops the build when the word shown for a statistic no longer fits it."""
    word = shown.strip().lower()
    if word not in WORDS:
        raise ValueError(f"{{stat:{s.id}={shown}}}: “{shown}” has no range in site_stats.WORDS; add one, so a "
                         "rebuild that changes the number cannot leave the word wrong")
    lo, hi = WORDS[word]
    value = s.share if s.of is not None else s.n
    if value is None or not lo <= value <= hi:
        raise ValueError(f"{{stat:{s.id}={shown}}}: the number is now {value:.3g}, outside “{shown}” "
                         f"({lo:g} to {hi:g}). Reword the sentence, or show the number.")


#: A statistic named in a page's text: {stat:id}, {stat:id:style} or {stat:id=shown words}.
#: ":words" writes a rate per hour in whole numbers (Stat.in_words).
TOKEN = __import__("re").compile(r"\{stat:([a-z0-9-]+)(?::(pct|ten|count|one|words|bare))?(?:=([^{}]+))?\}")


def fill(value):
    """Every {stat:...} token in a string, or in the strings inside a dict or list, replaced
    by the statistic with its hover box ([[...]]). ":bare" writes the number alone, for
    pages that do not load site.js. The page builders call this last, on each page's data
    and template, so a sentence can name its statistic wherever it is written."""
    if isinstance(value, str):
        def one(m):
            s = get(m.group(1))
            style = m.group(2) or "pct"
            if style == "bare":
                return s.inline()
            if m.group(3):
                check_word(s, m.group(3))
            if style == "words" and not m.group(3):
                # Only the count is underlined: the box's button cannot wrap, and a long one
                # broke the line badly on a phone.
                shown, tail = s.inline("words"), " of audio"
                if shown.endswith(tail):
                    return s.mark(shown[:-len(tail)]) + tail
            return s.mark(m.group(3), style)
        return TOKEN.sub(one, value) if "{stat:" in value else value
    if isinstance(value, dict):
        return {k: fill(v) for k, v in value.items()}
    if isinstance(value, list):
        return [fill(v) for v in value]
    return value


def put(s: Stat) -> Stat:
    """A statistic worked out elsewhere (by the page builder, from its own cards), written
    out like the rest."""
    if s.rows is not None:
        DATA.mkdir(parents=True, exist_ok=True)
        s.rows.to_csv(DATA / f"stat-{s.id}.csv", index=False, encoding="utf-8")
    return s


def main() -> int:
    for id in STATS:
        s = get(id)
        print(f"{id}: {s.inline()}  —  {s.detail()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
