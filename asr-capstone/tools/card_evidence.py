"""Everything a fact-checker needs for each card the site would show, in one text file per data set.

Written on 12 November 2026 for step 3 of the audit (findings/audit/). A card blames an
engine for an error. Before it is shown, someone has to check that the blame is fair: that
the engine made the error, not our cutting, joining or timing of the audio, and that the
card's title and caption say only what the evidence supports.

For every case tools/build_site.py would put on a data set's page (with the holds switched
off, so held sections are checked too), this writes:

- the card's title, caption and the judges' answers;
- the reference around the spot, the spot in [[ ]];
- what every engine wrote from 20 s before to 20 s after, with a time every few words and
  a mark wherever two of that engine's pieces join;
- how far the spot is from the nearest join of the card's own engine, and from any stretch
  of the reference that is set aside from scoring;
- for a left-out stretch, its rows in findings/audit/skips.csv (signs of our handling) and
  probe.csv (was it written when that minute was decoded alone?).

It also makes the checks a script can make by itself, as `flags`:

    stale            a hand-picked row with no current case behind it
    not counted      the case is marked as not counted in the case list
    near join        the spot is within NEAR seconds of a join of the card's engine
    near set-aside   within NEAR seconds of a stretch set aside from scoring
    ours             the skip audit found the words in the engine's own output
    piece length     Nemotron wrote the words at one piece length and not the other
    recovered alone  the engine wrote the words when the minute was decoded alone

    python tools/card_evidence.py            # D:/scotus-corpus/experiments/cards/<data set>.md
                                             # and findings/audit/cards-auto.csv
    python tools/card_evidence.py --new      # only cards that would be shown but have no
                                             # verdict in cards.csv: <data set>-new.md, ids
                                             # <data set>-n01..., holds left on (18 Nov 2026)
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
sys.path.insert(0, str(CAPSTONE / "pipeline"))

import build_site  # noqa: E402
import lineup  # noqa: E402
import piece_map  # noqa: E402

OUT = Path("D:/scotus-corpus/experiments/cards")
AUDIT = CAPSTONE / "findings" / "audit"
CORPORA = ["scotus", "edacc", "coraal", "earnings22"]
AROUND, NEAR = 20.0, 10.0


def near_row(table: pd.DataFrame, corpus: str, recording: str, engine: str, start: float):
    t = table[(table.corpus == corpus) & (table.recording == recording) & (table.engine == engine)]
    t = t[(t.start.astype(float) - start).abs() < 0.5]
    return t.iloc[0] if len(t) else None


def engine_text(words, joins, lo: float, hi: float) -> str:
    parts, marks, n = [], sorted(t for t, _ in joins if lo <= t <= hi), 0
    for w in words:
        if w.start is None or not lo <= w.start <= hi:
            continue
        while marks and marks[0] <= w.start:
            parts.append(f"<<JOIN {marks.pop(0):.1f}>>")
        if n % 8 == 0:
            parts.append(f"({w.start:.1f})")
        parts.append(w.text.strip())
        n += 1
    parts += [f"<<JOIN {t:.1f}>>" for t in marks]
    return " ".join(parts) if n else "(no words in these seconds)"


def unchecked_top(corpus: str, plan: dict) -> dict:
    """The cards with no verdict yet that would make a section's top PER_SECTION if they passed."""
    out = {}
    for section, picks in plan.items():
        if section in build_site.HELD_SECTIONS.get(corpus, set()):
            out[section] = []
            continue
        keep, shown = [], 0
        for p in sorted(picks, key=lambda p: -p[3]):
            if shown >= build_site.PER_SECTION:
                break
            _, r, explanation, _, j = p
            if not build_site.record_backed(corpus, r, j):   # never shown (20 Nov), so not checked
                continue
            key = (corpus, section, str(r.recording), r.engine, round(float(r.start), 2))
            if build_site.card_verdicts().get(key) is None:
                keep.append(p)
                shown += 1
            elif build_site.passed(corpus, section, r, explanation) is not None:
                shown += 1
        out[section] = keep
    return out


def one_corpus(corpus: str, skips: pd.DataFrame, probe: pd.DataFrame, new: bool = False) -> tuple[str, list[dict]]:
    plan = build_site.card_plan(corpus)
    if new:
        plan = unchecked_top(corpus, plan)
    jobs = {(j["term"], str(j["docket"])): j for j in lineup.recordings(corpus)}
    text, rows = [f"# Cards for {corpus}\n"], []
    number = 0
    for section, picks in plan.items():
        for source, r, explanation, score, j in picks:
            number += 1
            rec, start, end = str(r.recording), float(r.start), float(r.end)
            job = jobs.get((r.part, rec))
            flags = []
            if j is None:
                flags.append("stale")
            elif str(j.not_counted):
                flags.append(f"not counted ({j.not_counted})")
            card_id = f"{corpus}-{'n' if new else ''}{number:02d}"
            title = build_site.card_title(r.kind, r)
            head = [f"\n## {card_id}  [{section}]  {r.engine}  {rec}  {start:.2f}-{end:.2f} s  ({source}-picked)",
                    f"TITLE: {title}",
                    f"CAPTION: {explanation}",
                    f"FINDER: kind {r.kind}, subkind {r.subkind}; reference has \"{r.record}\"; "
                    f"engine wrote \"{r.engine_wrote}\"; others right: {r.others_right}"]
            if j is not None:
                head.append(f"JUDGES: Sonnet {j.s_meaning} severity {j.s_severity} ({j.s_reason}); "
                            f"Qwen {j.q_meaning or 'not read yet'}")
            body = []
            if job is None:
                flags.append("recording not in the line-up")
            else:
                lined = lineup.load(job)
                lo, hi = start - AROUND, end + AROUND
                ref_words, times = lined[next(iter(lined))][1], lineup.reference_times(lined)
                ref = []
                for w, t in zip(ref_words, times):
                    if lo <= t <= hi:
                        ref.append(f"[[{w}]]" if start - 0.05 <= t <= end + 0.05 else w)
                body.append("REFERENCE (words timed inside the spot are in [[ ]]; reference times are borrowed "
                            "from the engines, so trust FINDER for the exact words):\n" + " ".join(ref))
                seconds = max((lined[e][3][-1].end or 0.0) for e in lined if lined[e][3])
                for run in job["models"]:
                    if run.name not in lined:
                        continue
                    joins = piece_map.joins(run, rec, seconds)
                    mark = "  <-- THE ENGINE THIS CARD IS ABOUT" if run.name == r.engine else ""
                    body.append(f"{run.name}{mark}:\n" + engine_text(lined[run.name][3], joins, lo, hi))
                    if run.name == r.engine:
                        distance, kind = piece_map.nearest(joins, start, end)
                        body.append(f"NEAREST JOIN of {run.name}: "
                                    + (f"{distance:.1f} s away ({kind})" if distance is not None else "none"))
                        if distance is not None and distance <= NEAR:
                            flags.append("near join")
                spans = [(a, b) for a, b in build_site.set_aside_spans(corpus, rec)
                         if a - NEAR <= end and start <= b + NEAR]
                if spans:
                    flags.append("near set-aside")
                    body.append("SET ASIDE FROM SCORING nearby: " + ", ".join(f"{a:.1f}-{b:.1f}" for a, b in spans))
            if r.kind == "skips":
                a = near_row(skips, corpus, rec, r.engine, start)
                p = near_row(probe, corpus, rec, r.engine, start)
                if a is not None:
                    body.append(f"SKIP AUDIT: verdict \"{a.verdict}\"; found elsewhere at {a.found_at or 'nowhere'}; "
                                f"Nemotron piece used {a.get('nemotron_used', '')}, in long reply "
                                f"{a.get('in_long_reply', '')}, in short reply {a.get('in_short_reply', '')}; "
                                f"engine words around {a.words_around} against others' {a.others_words_around}")
                    if str(a.verdict).startswith("ours"):
                        flags.append("ours")
                    if a.verdict == "depends on piece length":
                        flags.append("piece length")
                else:
                    body.append("SKIP AUDIT: no row (the skip search no longer finds this stretch)")
                    flags.append("stale")
                if p is not None:
                    body.append(f"DECODED ALONE (two 60 s clips): recovered in {p.recovered}; "
                                f"shares {p.share_a} and {p.share_b}.\n  clip A: {str(p.text_a)[:600]}")
                    if p.recovered in ("both", "one"):
                        flags.append("recovered alone")
                else:
                    body.append("DECODED ALONE: not probed (Nemotron runs on a rented card, or the stretch is new)")
            flags = sorted(set(flags))
            text.append("\n".join(head + [f"FLAGS: {', '.join(flags) or 'none'}"] + body))
            rows.append({"card": card_id, "corpus": corpus, "section": section, "source": source, "recording": rec,
                         "engine": r.engine, "kind": r.kind, "start": round(start, 2), "end": round(end, 2),
                         "title": title, "flags": "; ".join(flags)})
    return "\n".join(text) + "\n", rows


def main() -> int:
    new = "--new" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--new"]
    if not new:
        build_site.HELD_SECTIONS, build_site.HELD_NEAR_SET_ASIDE = {}, set()
    read = lambda name: pd.read_csv(AUDIT / name, keep_default_na=False, dtype={"recording": str})
    skips, probe = read("skips.csv"), read("probe.csv")
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    # Earnings-22 has no cards on the site (its audio has no stated licence).
    for corpus in args or ([c for c in CORPORA if c != "earnings22"] if new else CORPORA):
        text, got = one_corpus(corpus, skips, probe, new)
        (OUT / f"{corpus}{'-new' if new else ''}.md").write_text(text, encoding="utf-8")
        rows += got
        print(f"{corpus}: {len(got)} cards, {len(text) // 1000} kB")
    t = pd.DataFrame(rows)
    if not args and not new:
        t.to_csv(AUDIT / "cards-auto.csv", index=False)
    if t.empty:   # --new with every card already checked
        print("no cards to check")
        return 0
    flagged = t.assign(flag=t["flags"].str.split("; ")).explode("flag")
    print(flagged[flagged.flag != ""].groupby(["corpus", "section", "flag"]).size().to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
