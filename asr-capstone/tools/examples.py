"""Single examples with audio, for the finding pages and Transcription basics (25 Nov 2026).

Noah: "we need to make sure, when possible, examples have audio". Two kinds:

- example(): a moment in a recording, named below, laid out like a card: the clip at two
  lengths, the reference and every engine's words, timed. For moments that are no card
  because nobody is clearly wrong there, or because the point is how words are counted.
- sentence(): one sentence of a card, word by word as the score counts it, with the times to
  play it.

Earnings-22 is never here: its audio has no stated licence. The laid-out examples are kept in
findings/site/examples.json, so the pages can be built on the laptop without the recordings.

    python tools/examples.py        # make them and list them
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(CAPSTONE / "pipeline"), str(CAPSTONE / "tools")]
FINDINGS = CAPSTONE / "findings"
SITE = CAPSTONE / "site"
SAVED = FINDINGS / "site" / "examples.json"
NOAH = "Checked by ear. The author's note: “{}”"
#: Top lines of cards where no engine is shown to be wrong: how the words are counted, a moment that is
#: hard to settle, a person's slip. Their cards are navy, not the red of an engine's error (13 Dec 2026).
NO_ENGINE_ERROR = {"Hard to settle", "Counted as the same", "Counted as an error by OpenAI's rule", "A slip by a person"}

#: Each moment: where it is, the reference's words it is about, the engine shown first, and
#: what its card says. `said` quotes Noah's own note from screening (findings/screening/labels.csv).
MOMENTS = {
    # People could disagree (Noah, 25 Nov): moments Noah had already listened to and found ambiguous.
    # Each note was checked against the words it was about (spots.csv as it was when he wrote it).
    "unpaid-leave": dict(corpus="scotus", recording="09-10876", start=1581.68, end=1582.4, record="unpaid", engine="Nemotron", all=True,
                         label="Hard to settle", title="The court reporter wrote “unpaid leave”; Nemotron wrote “paid leave”",
                         explanation="A lawyer describes an analyst who was put on leave. The other three engines wrote “unpaid”.",
                         said=NOAH.format("audio ambiguity, both transcriptions defensible")),
    "in-cite": dict(corpus="scotus", recording="10-290", start=1875.6, end=1876.4, record="in cite", engine="Whisper", all=True,
                    label="Hard to settle", title="The court reporter wrote “in cite”; all four engines wrote “insight”",
                    explanation="A lawyer compares a judge's explanation with a later Supreme Court opinion.",
                    said=NOAH.format("Need more context than even the longer audio clip provides to know the correct transcription. […] Unclear which is right.")),
    "have-disputed": dict(corpus="scotus", recording="25-1083", start=1240.32, end=1241.6, record="have disputed", engine="Whisper", all=True,
                          label="Hard to settle", title="The court reporter wrote “we have disputed that”; Whisper and Qwen3 wrote “we haven't”",
                          explanation="The other two engines wrote “have”, as the reporter did. The two readings say opposite things.",
                          said=NOAH.format("models and human transcriber disagree. It's really ambiguous.")),
    "turkeys": dict(corpus="coraal", recording="DTA_se1_ag4_f_01_1", start=1267.84, end=1268.64, record="turkeys", engine="Qwen3", all=True,
                    label="Hard to settle", title="The research assistant wrote “turkeys”; Qwen3 wrote “chickens”",
                    explanation="The other three engines wrote “turkeys”.",
                    said=NOAH.format("very ambiguous audio, that the models came up with anything intelligble is interesting")),
    # Tidying that changes what was said (Noah, 25 Nov: the "we be" card was "kind of lame"). From the
    # smoothing study's meaning-changing tidy-ups (B0314); not yet checked by ear.
    "done-changed": dict(corpus="coraal", recording="PRV_se0_ag3_m_02_1", start=730.8, end=731.6, record="done changed", engine="Whisper", all=True,
                         label="Non-verbatim transcription", title="The research assistant wrote “done changed”; Whisper and Qwen3 wrote “doesn't change”",
                         explanation="A man in Princeville, North Carolina, compares prices then and now: “feels like it done changed too much.” "
                                     "In African American Language, “done” marks something that has already happened. Whisper and Qwen3 rewrote it "
                                     "as standard English, and it now says the opposite. Parakeet and Nemotron kept “done changed”.",
                         said=" "),
    # Normalization: one pair the standard rule forgives, one it doesn't.
    # mark: the words of the first engine to highlight, where nothing counts as different.
    "gonna": dict(mark=["going", "to"], corpus="coraal", recording="DCB_se2_ag4_m_01_1", start=454.66, end=456.0, record="gonna", engine="Whisper",
                  label="Counted as the same", title="The research assistant wrote “gonna”; Whisper wrote “going to”",
                  explanation="The rule reads “gonna” as “going to”, so neither is an error.", said=" "),
    # 13 Dec 2026: "Article I" replaces the "I'd heard" moment (Noah: "I don't find that error particularly
    # interesting, and I'd like to replace that card", and of this one: "with a writeup that this shows that
    # we can't catch all formatting / normalizing errors in ASR evaluation"). From findings/normalizer/spots.csv
    # (group "roman"): OpenAI's normalizer counts it for all four engines; harmonise.py forgives a Roman numeral
    # after "Article", "Title", "Chapter" or "Part", and still charges "Count II" against "Count 2" (scored with
    # normalize_tokens on 13 Dec). Not checked by ear.
    "article-one": dict(mark=["one"], corpus="scotus", recording="20-603", start=737.68, end=737.92, record="I", engine="Qwen3",
                        label="Counted as an error by OpenAI's rule", title="The court reporter wrote “Article I”; the engines wrote “Article One” or “Article 1”",
                        explanation="OpenAI's scoring rule, the usual one, reads the court reporter's Roman numeral as the word “I”. So all four engines "
                                    "are marked wrong for writing the number the speaker said. Our scoring adds a rule for a Roman numeral after "
                                    "“Article” and counts no error here. It still counts “Count II” against “Count 2” as one. Each fix covers "
                                    "the cases someone thought of, and no list of rules catches every way of writing the same words.", said=" "),
    # A human slip (the home page's hook).
    "grand-injuries": dict(corpus="scotus", recording="16-1495", start=2246.72, end=2247.6, record="injuries", engine="Whisper",
                           label="A slip by a person", title="The court reporter wrote “grand injuries”; the speaker said “grand juries”",
                           # 6 Dec 2026: the sentence is on the card now, so it takes the wording Noah
                           # settled on 30 Nov (Plover is one dictionary, not the reporter's own).
                           explanation="A slip a stenographer could plausibly make: in a common steno dictionary the two are "
                                       "one key apart. All four engines wrote “grand juries”.", said=" "),
}


def check_not_being_tested() -> None:
    """None of these may be in the blind listening sample: a reader who saw one here, Noah
    included, would no longer be answering blind."""
    path = FINDINGS / "whose-error" / "queue.csv"
    if not path.exists():
        return
    q = pd.read_csv(path, dtype={"recording": str})
    for key, m in MOMENTS.items():
        if ((q.recording == m["recording"]) & ((q.start - m["start"]).abs() < 15)).any():
            raise SystemExit(f"examples: {key} is in the blind listening sample; take it out of MOMENTS")


def example(key: str, jobs: dict) -> dict | None:
    """A moment laid out as a card, or None without the recording."""
    import build_site
    import clips
    import lineup
    import reference_by
    import soundfile as sf

    m = MOMENTS[key]
    job = jobs.get(m["recording"])
    if job is None:
        return None
    lined = lineup.load(job)
    start, end = m["start"], m["end"]
    engines = [m["engine"]] + [e for e in lined if e != m["engine"]]
    duration = sf.info(job["audio"]).duration
    breaks = clips.sentence_breaks([lined[m["engine"]][3]])
    long_a, long_b = clips.snap_window(start, end, clips.LONG, breaks, duration)
    short_a, short_b = clips.snap_window(start, end, clips.SHORT, breaks, duration)
    a, b = min(long_a, short_a), max(long_b, short_b)
    clip = f"clips/examples/{key}.mp3"
    if not (SITE / clip).exists():
        (SITE / clip).parent.mkdir(parents=True, exist_ok=True)
        clips.cut_clip(Path(job["audio"]), a, b, SITE / clip)
        clips.normalize_clip(SITE / clip)

    def line(engine: str) -> dict:
        _, _, al, words = lined[engine]
        hs = al.hypothesis.source_index
        off = {hs[h] for c in al.chunks if c.kind != "equal" for h in range(c.hyp_start, c.hyp_end)}
        timed = clips.timed_words(words, a, b, off)
        want = m.get("mark") if engine == m["engine"] else None
        if want:
            plain = [build_site.plain(w[0]) for w in timed]
            hits = [i for i in range(len(plain)) if plain[i:i + len(want)] == want]
            at = min(hits, key=lambda i: abs(timed[i][1] + a - start), default=None)
            if at is None:
                raise SystemExit(f"examples: {key}: {engine} did not write “{' '.join(want)}” near {start}")
            for i in range(at, at + len(want)):
                timed[i] = [*timed[i][:3], 2]
        return build_site.with_normalized({"who": engine, "w": clips.join_hyphen_pieces(timed) if engine == "Whisper" else timed})

    ref_words = lined[m["engine"]][1]
    times = lineup.reference_times(lined)
    marked = build_site.find_passage(ref_words, times, m["record"], start)
    if not marked:
        raise SystemExit(f"examples: {key}: “{m['record']}” not found near {start} in {m['recording']}")
    record = build_site.with_normalized(reference_by.reference_line(
        m["corpus"], job["docket"], job.get("term"), w=clips.timed_reference(ref_words, times, a, b, marked)))
    short_from, short_to = round(short_a - a, 2), round(short_b - a, 2)
    card = {"kind": "example", "tone": "neutral" if m["label"] in NO_ENGINE_ERROR else "", **build_site.type_fields(m["label"]), "title": m["title"], "where": build_site.card_where(m["corpus"], job, start),
            "explanation": m["explanation"], "about": "About this moment", "notes": [], "said": m["said"], "heard": True, "all": bool(m.get("all")),
            "clip": clip, "view": "short",
            "views": [{"key": "short", "label": f"{round(short_to - short_from)} seconds", "from": short_from, "to": short_to},
                      {"key": "long", "label": f"{round(b - a)} seconds", "from": 0.0, "to": round(b - a, 2)}],
            "lines": [record] + [line(e) for e in engines],
            "corpus": m["corpus"], "recording": m["recording"], "engine": m["engine"], "start": round(start, 2)}
    return card | {"peaks": build_site.card_peaks(card)}


def build() -> dict[str, dict]:
    """Every moment, made again where the recordings are here, else as last saved."""
    check_not_being_tested()
    saved = json.loads(SAVED.read_text(encoding="utf-8")) if SAVED.exists() else {}
    import lineup
    out = {}
    for corpus in {m["corpus"] for m in MOMENTS.values()}:
        try:
            jobs = {job["docket"]: job for job in lineup.recordings(corpus)}
        except (FileNotFoundError, KeyError, SystemExit):
            jobs = {}
        for key, m in MOMENTS.items():
            if m["corpus"] == corpus:
                made = example(key, jobs) or saved.get(key)
                if made is None:
                    raise SystemExit(f"examples: {key} has no recording here and was never saved")
                out[key] = made
    SAVED.write_text(json.dumps({k: out[k] for k in MOMENTS}, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    return out


def sentence(card: dict) -> dict | None:
    """The sentence a card's error is in, word by word as the score counts it: which of the
    reference's words the engine has, with the times to play it. The site's own scoring rule."""
    import jiwer
    from scotus_asr.scoring.normalize import normalize_tokens

    import build_site

    line = {w["who"]: w.get("w") for w in card["lines"]}
    ref, eng = line["Record"], line[card["engine"]]
    hit = [i for i, w in enumerate(ref) if len(w) > 3 and w[3] == 2]
    if not hit:
        return None
    ends = lambda i: ref[i][0][-1:] in ".?!"
    a = next((i + 1 for i in range(hit[0] - 1, -1, -1) if ends(i)), 0)
    b = next((i for i in range(hit[-1], len(ref)) if ends(i)), len(ref) - 1)
    norm = lambda ws: normalize_tokens([w[0] for w in ws], "standard", harmonise=True)
    r, e = norm(ref), norm(eng)
    inside = [i for i, s in enumerate(r.source_index) if a <= s <= b]
    lo, hi = min(inside), max(inside)
    right, added = set(), 0
    for ch in jiwer.process_words(" ".join(r.tokens), " ".join(e.tokens)).alignments[0]:
        if ch.type == "insert":
            added += (ch.hyp_end_idx - ch.hyp_start_idx) if lo < ch.ref_start_idx <= hi else 0
        elif ch.type == "equal":
            right |= {i for i in range(ch.ref_start_idx, ch.ref_end_idx) if lo <= i <= hi}
    words = [[r.tokens[i], *ref[r.source_index[i]][1:3], int(i not in right)] for i in range(lo, hi + 1)]
    n = len(words)
    good = n - sum(w[3] for w in words) - added
    t0, t1 = max(0.0, words[0][1] - 0.35), words[-1][2] + 0.35
    # 4 Dec 2026: the sentence sits in the same card as every other clip (Cards.clip), so it
    # carries its card's top line, title and where, and its own waveform.
    peaks = build_site.card_peaks({"clip": card["clip"], "view": "sentence",
                                   "views": [{"key": "sentence", "from": round(t0, 2), "to": round(t1, 2)}]})
    return {"engine": card["engine"], "n": n, "right": good, "share": round(100 * good / n), "words": words,
            "missed": [w[0] for w in words if w[3]], "clip": card["clip"], "from": round(t0, 2), "to": round(t1, 2),
            "share_page": card.get("share"), "corpus": card["corpus"], "recording": card["recording"], "start": card["start"],
            "kind": card.get("section") or card.get("kind", ""), "kindLabel": card.get("kindLabel", ""),
            "kindTip": card.get("kindTip"), "title": card["title"], "where": card.get("where", ""),
            "heard": bool(card.get("heard")), "peaks": peaks}


if __name__ == "__main__":
    for key, c in build().items():
        print(f"{key:20} {c['where']}; {len(c['lines']) - 1} engines; {c['views'][0]['label']}, {c['views'][1]['label']}")
