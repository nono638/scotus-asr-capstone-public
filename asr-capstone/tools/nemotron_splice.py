"""Put Nemotron's re-transcribed broken stretches into its line-up transcripts.

Noah (16 Nov): "Do your suggestion." Nemotron's line-up runs give it whole recordings in
55-minute pieces; in some minutes the transcript broke down (findings/integrity/README.md).
Each broken stretch was transcribed again on its own on RunPod
(experiments/integrity/run-broken-nemotron) and comes out at about a sixth of the error.
This writes new run folders, `<run>-spliced` (then -spliced-2, ...), with those stretches put
in; the run it starts from is not touched. All four data sets since 8 Dec 2026; before that
Supreme Court and CORAAL only.

8 Dec 2026: incremental. It starts from the run tools/lineup.py uses now and puts in only the
stretches, from every pass (broken_stretches.redo_runs), that the transcript does not list yet,
so a second pass never splices a stretch twice. The 16 Nov pass missed most of each long hole:
broken_stretches.window_errors booked a whole hole on its first minute (fixed the same day).
Three guards added the same day: a stretch goes in only if its second transcript scored fewer
errors than the old one (held_back; run broken_stretches.py redo-score first); a stretch where
the old transcript kept no word goes in by the alignment, not by time (insertion_point); and a
data set that fails half way leaves no half-written run folder.

What comes out of the old transcript is every word the line-up's alignment ties to the
broken minutes (by the record's times), extra words included; what goes in is the new
transcript's words timed inside those minutes. The new words
go inside the old transcript's own pieces (segments), because the loader drops words that
two neighbouring pieces both wrote, and a new piece would look like a neighbour. Every
join is logged in findings/integrity/splice-log.csv (16 Nov) or
splice-log-<engine>-<date>.csv (later), with the stretches held back.

    python tools/nemotron_splice.py          # write the -spliced runs
    python tools/nemotron_splice.py Granite edacc   # another engine and data set (17 Nov 2026)
    python tools/rescore_runs.py <each -spliced run>
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import broken_stretches as bs  # noqa: E402
import lineup  # noqa: E402
from scotus_asr.stages import _load_asr_result  # noqa: E402

CAPSTONE = Path(__file__).resolve().parents[1]
LOG = CAPSTONE / "findings" / "integrity" / "splice-log.csv"  # the 16 Nov pass; later ones add -<engine>-<date>
#: Earnings-22 and EdAcc joined on 8 Dec 2026: their minutes had been left because "a gap in Rev's
#: record would look the same", but a minute is broken only when another engine is fine there.
CORPORA = ["scotus", "coraal", "earnings22", "edacc"]
#: Granite (17 Nov 2026): its EdAcc run looped in 26 pieces; the stretches were read again
#: in 30 s pieces (broken_stretches.py redo-local) and go in the same way.
ENGINE = "Nemotron"
#: Engines whose own word times can be trusted to say where a word is. Granite's come from a
#: forced aligner and are sound; where it dropped speech, the line-up alignment pairs the
#: record's words with Granite words from minutes later, and following the alignment alone
#: took out real speech (EDACC-C60: words at 397-411 s for the stretch 300-360 s). For these,
#: a word comes out only if it is also timed within TIME_SLACK of the stretch. Nemotron's times
#: collapse in a broken stretch, so it keeps the alignment alone.
TRUST_TIMES = {"Granite"}
TIME_SLACK = 5.0
GRAM = 3


def key(text: str) -> str:
    return re.sub(r"[^\w']", "", text.lower())


def grams(words: list[dict], i: int) -> tuple:
    return tuple(key(w["text"]) for w in words[i:i + GRAM])


def first_at(words: list[dict], t: float) -> int:
    return next((i for i, w in enumerate(words) if w["start"] is not None and w["start"] >= t), len(words))


def splice(old: list[dict], new: list[dict], lo: float, hi: float, s: float, e: float) -> tuple[list, dict]:
    """old with [s, e) replaced by new (absolute times); joins by matching words in the run-up."""
    log = {}
    # Left join: the latest new position in the run-up [lo, s) whose next three words the
    # old transcript also has there.
    left = None
    old_l = {grams(old, j): j for j in range(len(old)) if old[j]["start"] is not None
             and lo - 10 <= old[j]["start"] < s and len(grams(old, j)) == GRAM}
    for k in range(len(new)):
        if new[k]["start"] >= s:
            break
        g = grams(new, k)
        if len(g) == GRAM and all(g) and g in old_l:
            left = (old_l[g], k)
    # Right join: the earliest new position in the run-out [e, hi) the old one also has.
    right = None
    old_r = {}
    for j in range(len(old)):
        if old[j]["start"] is not None and e <= old[j]["start"] < hi + 10:
            g = grams(old, j)
            if len(g) == GRAM and all(g):
                old_r.setdefault(g, j)
    for k in range(len(new)):
        if new[k]["start"] < e:
            continue
        g = grams(new, k)
        if len(g) == GRAM and all(g) and g in old_r:
            right = (old_r[g], k)
            break
    jl, kl = left if left else (first_at(old, s), first_at(new, s))
    jr, kr = right if right else (first_at(old, e), first_at(new, e))
    if jr < jl or kr < kl:  # joins crossed: fall back to time at both ends
        left = right = None
        jl, kl, jr, kr = first_at(old, s), first_at(new, s), first_at(old, e), first_at(new, e)
    log.update(left_join="words" if left else "time", right_join="words" if right else "time",
               left_at=round(new[kl]["start"], 2) if kl < len(new) else None,
               right_at=round(new[kr]["start"], 2) if kr < len(new) else None,
               old_words_out=jr - jl, new_words_in=kr - kl)
    return old[:jl] + new[kl:kr] + old[jr:], log


def aligned_block(lined: dict, times: list[float], s: float, e: float) -> tuple[int, int] | None:
    """The line-up words (indices into its word list) that the alignment ties to the record's
    words timed in [s, e), extra words included. By alignment, not by the words' own times,
    which in a broken stretch can collapse (16-980: ~2,900 words stamped in minute 45 that
    sit, in the text, beside minute 49)."""
    _, _, al, _ = lined[ENGINE]
    rs, hs = al.reference.source_index, al.hypothesis.source_index
    inside = lambda k: 0 <= k < len(rs) and s <= times[rs[k]] < e
    picked = []
    for ch in al.chunks:
        if ch.hyp_end == ch.hyp_start:
            continue
        if ch.ref_end > ch.ref_start:
            # Matched or substituted: word by word (jiwer pairs them one to one), so a long
            # correct run that only touches the stretch does not come out with it.
            picked += [hs[j] for i, j in zip(range(ch.ref_start, ch.ref_end), range(ch.hyp_start, ch.hyp_end))
                       if inside(i)]
        elif inside(min(ch.ref_start, len(rs) - 1)):
            picked += [hs[j] for j in range(ch.hyp_start, ch.hyp_end)]  # extra words
    if ENGINE in TRUST_TIMES:
        words = lined[ENGINE][3]
        picked = [j for j in picked if words[j].start is None or s - TIME_SLACK <= words[j].start < e + TIME_SLACK]
    return (min(picked), max(picked) + 1) if picked else None


def insertion_point(lined: dict, times: list[float], s: float) -> int:
    """Where a stretch with nothing to take out goes: before the first line-up word the
    alignment ties to a record word timed at s or later (len of the word list if none).

    Until 8 Dec this went by the old words' own times, which a hole scrambles: in Earnings-22
    4430051, Nemotron has nothing aligned to 120-240 s, and its first word timed after 120 s
    (120.6 s) is tied by the alignment to the record's first minute, inside the 0-60 s
    stretch's block. The alignment runs in order, so this place never falls inside the block
    of an earlier stretch."""
    _, _, al, _ = lined[ENGINE]
    rs, hs = al.reference.source_index, al.hypothesis.source_index
    for ch in al.chunks:
        if ch.hyp_end == ch.hyp_start:
            continue
        if ch.ref_end > ch.ref_start:
            for i, j in zip(range(ch.ref_start, ch.ref_end), range(ch.hyp_start, ch.hyp_end)):
                if times[rs[i]] >= s:
                    return hs[j]
        elif ch.ref_start < len(rs) and times[rs[ch.ref_start]] >= s:
            return hs[ch.hyp_start]  # extra words just before a record word at s or later
    return len(lined[ENGINE][3])


def next_name(src: Path) -> Path:
    """The folder a splice of `src` goes to: run-x -> run-x-spliced -> run-x-spliced-2 -> ..."""
    m = re.fullmatch(r"(.*-spliced)(?:-(\d+))?", src.name)
    if not m:
        return src.parent / f"{src.name}-spliced"
    return src.parent / f"{m.group(1)}-{int(m.group(2) or 1) + 1}"


def main() -> int:
    """Splice into the run the line-up uses now every stretch, from every pass, that its
    transcripts do not have yet. Each transcript lists the stretches put into it
    (data["spliced"]["stretches"]), so a stretch never goes in twice and a run spliced before
    (Supreme Court and CORAAL, 16 Nov) gets only the new ones (8 Dec 2026)."""
    done = [d for d in bs.done_stretches(ENGINE) if d["corpus"] in CORPORA]
    logs = []
    for corpus in CORPORA:
        jobs = {str(j["docket"]): j for j in lineup.recordings(corpus)}
        first = next(iter(jobs.values()))
        src = Path(next(m for m in first["models"] if m.name == ENGINE).asr_file(first["docket"])).parent.parent
        by_rec: dict = {}
        for d in done:
            if d["corpus"] == corpus and d["recording"] in jobs:
                by_rec.setdefault(d["recording"], []).append(d)
        todo = {}
        for recording, stretches in by_rec.items():
            path = next((src / "asr").glob(f"{recording}.*.json"))
            already = set(json.loads(path.read_text(encoding="utf-8")).get("spliced", {}).get("stretches", []))
            better, held = held_back([d for d in stretches if d["docket"] not in already])
            logs += held
            if better:
                todo[recording] = better
        if not todo:
            print(f"{corpus}: {src.name} has every stretch worth putting in; nothing to do")
            continue
        dst = next_name(src)
        if dst.exists():
            print(f"{dst} exists; delete it to write it again")
            return 1
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("superseded-*"))
        try:
            logs += splice_corpus(corpus, jobs, dst, todo)
        except BaseException:
            shutil.rmtree(dst)  # no half-written run left behind to block the next try
            raise
        print(f"{corpus}: {dst} written; {len(todo)} recordings spliced")
    if not logs:
        return 0
    t = pd.DataFrame(logs)
    t.to_csv(LOG.with_name(f"splice-log-{ENGINE.lower()}-{date.today().isoformat()}.csv"), index=False)
    put = t[t.action == "spliced"]
    print(f"{len(put)} stretches spliced; old words out {int(put.old_words_out.sum())}, "
          f"new words in {int(put.new_words_in.sum())}; {len(t) - len(put)} held back (redo no better)")
    return 0


def held_back(done: list[dict]) -> tuple[list[dict], list[dict]]:
    """Keep only the stretches whose second transcript scored fewer errors, in the broken
    minutes, than the line-up transcript (broken_stretches.py redo-score); log the rest.

    Added 8 Dec 2026. A minute is called broken by the whole-recording alignment, which can tie
    the record's words to a repeated copy of them elsewhere and leave the real ones as extra
    words; redo-score compares the stretch on its own. Of the 16 Nov stretches never spliced
    until now (Earnings-22, EdAcc), 12 were no better, among them EDACC-C59 at 120 s, whose
    second transcript drifted into Chinese and kept no word in the minute; of the 8 Dec pass,
    10. Two 16 Nov Supreme Court stretches went in before this check although no better
    (17-43 at 540 s, 24-1234 at 4440 s); they stay in."""
    tables, keep, logs = {}, [], []
    for d in done:
        if d["score"] is None:
            raise SystemExit(f"{d['run'].name}: no redo-score table; run broken_stretches.py redo-score first")
        t = tables.setdefault(d["score"], pd.read_csv(d["score"]))
        row = t[t.stretch == d["docket"]]
        new = int(row.new_errors.iloc[0]) if len(row) else None
        old = int(row[f"{ENGINE}_errors"].iloc[0]) if len(row) else None
        if new is not None and new < old:
            keep.append(d)
            continue
        logs.append({"corpus": d["corpus"], "recording": d["recording"], "stretch": d["docket"],
                     "pass": d["run"].name, "broken_from": d["s"], "broken_to": d["e"],
                     "action": "held back: not scored" if new is None
                     else f"held back: {new} errors again against {old} before"})
    return keep, logs


def splice_corpus(corpus: str, jobs: dict, dst: Path, todo: dict) -> list[dict]:
    """Splice each recording's new stretches into its transcript in dst; the log rows."""
    logs = []
    for recording, stretches in todo.items():
        lined = lineup.load(jobs[recording])
        times = lineup.reference_times(lined)
        lwords = lined[ENGINE][3]
        path = next((dst / "asr").glob(f"{recording}.*.json"))
        data = json.loads(path.read_text(encoding="utf-8"))
        raw = [dict(w, _seg=i) for i, seg in enumerate(data["segments"]) for w in seg.get("words", [])]
        # Each line-up word back to its place in the file (the loader drops some words).
        to_raw, r = [], 0
        for w in lwords:
            while r < len(raw) and not (raw[r]["text"] == w.text and raw[r]["start"] == w.start):
                r += 1
            to_raw.append(r)
            r += 1
        if r > len(raw):
            print(f"{recording}: could not map the line-up's words to the file; skipped")
            continue
        # Where each stretch sits in the file, worked out before anything moves.
        planned = []
        for d in stretches:
            s, e, lo = d["s"], d["e"], d["lo"]
            block = aligned_block(lined, times, s, e)
            if block is None:  # a whole hole: nothing to take out, only words to put in
                j = insertion_point(lined, times, s)
                a = z = to_raw[j] if j < len(to_raw) else len(raw)
            else:
                a, z = to_raw[block[0]], to_raw[block[1] - 1] + 1
            redo = next((d["run"] / "asr").glob(f"{d['docket']}.*.json"), None)
            if redo is None:
                raise SystemExit(f"{d['docket']}: no answer in {d['run']}; transcribe it first")
            new = [{"text": w.text, "start": round(lo + w.start, 3), "end": round(lo + w.end, 3),
                    "probability": None}
                   for w in _load_asr_result(redo).words if w.start is not None and s <= lo + w.start < e]
            planned.append((a, z, d, new))
        planned.sort(key=lambda p: (p[0], p[1]))
        for (_, z0, d0, _), (a1, _, d1, _) in zip(planned, planned[1:]):
            if a1 < z0:
                raise SystemExit(f"{recording}: stretches {d0['docket']} and {d1['docket']} take out "
                                 "overlapping words; join them into one stretch and transcribe it again")
        # Latest stretch first, so earlier positions stay valid.
        for a, z, d, new in reversed(planned):
            seg = raw[a - 1]["_seg"] if a > 0 else raw[a]["_seg"]
            gone = raw[a:z]
            raw[a:z] = [dict(w, _seg=seg) for w in new]
            logs.append({"corpus": corpus, "recording": recording, "stretch": d["docket"],
                         "pass": d["run"].name, "broken_from": d["s"], "broken_to": d["e"],
                         "action": "spliced", "old_words_out": len(gone),
                         "old_times": f"{gone[0]['start']}-{gone[-1]['start']}" if gone else "",
                         "new_words_in": len(new)})
        segs = data["segments"]
        for sg in segs:
            sg["words"] = []
        for w in raw:
            segs[w.pop("_seg")]["words"].append(w)
        for sg in segs:
            sg["text"] = "".join(w["text"] if w["text"].startswith(" ") else " " + w["text"]
                                 for w in sg["words"]).strip()
        data["word_count"] = len(raw)
        before = data.get("spliced", {})
        sources = before.get("from", [])
        sources = [sources] if isinstance(sources, str) else sources
        data["spliced"] = {"from": sorted(set(sources) | {f"experiments/integrity/{d['run'].name}"
                                                         for d in stretches}),
                           "stretches": before.get("stretches", []) + sorted(d["docket"] for d in stretches),
                           "by": "tools/nemotron_splice.py"}
        path.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    return logs


if __name__ == "__main__":
    if sys.argv[1:]:
        ENGINE, CORPORA = sys.argv[1], sys.argv[2:] or CORPORA
    sys.exit(main())
