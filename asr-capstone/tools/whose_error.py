"""Whose error is it? A blind listening sample of places where the engines and the human
record disagree (21 Nov 2026).

Noah (20-21 Nov): where most engines agree against the record, the record may be the one
that slipped, and the human errors look like typos: steno slips (a correctly spelled but
wrong word, one key off: "grand injuries" for "grand juries") on the Supreme Court, and
ordinary keyboard typos on the typed data sets. Text alone cannot settle who is right, so
Noah listens. And "there needs to be an option for legitimately ambiguous, because that
happens too".

The page is blind: it shows two versions of the line, A and B, in a random order, and does
not say which is the human record until after the answer. Noah is a court reporter, so a
labelled record would invite the charge that the study leans toward the human side.

Answers
-------
    a / b        that version is what was said
    ambiguous    legitimately ambiguous: the audio is clear enough but fits either
    both_right   the same word: spelling or style only (premier / premiere)
    neither      neither version is what was said
    inaudible    can't make out the audio
    bug          our bug: the clip or the timing is wrong
Saved resolved to who was right: "record" or "engines" in place of a / b. When the record
is wrong, an optional follow-up asks what kind of slip (record_kind): a slip of the
fingers (typo or mis-stroke), a mishearing, or something else.

A second answer (Noah, 24 Nov 2026)
-----------------------------------
"More context than is given on the clip, even the longer version, might settle some." So each
spot not answered before 24 Nov is answered twice: by ear, then again after reading about 45
seconds of text either side (tools/spot_context.py: one engine's words, the disputed ones
blank). Which version is the record's shows only after the second; the server does not send
it, or the text, before then. "both_right" and "bug" need no second answer, and the 77 spots
answered before keep the one they have (their record version was already shown). The second
answers are in context-answers.csv; misspoke = "they said it, but meant the other".

The sample (strata, each drawn at random with a known chance, so counts become rates)
----------
    steno_scotus    Supreme Court pairs one steno key apart (find_typos group steno_one_key)
    steno_typed     the same test on the typed data sets: the control
    misspelt_typed  typed data sets, the record's word not a word (not_a_word), lower case
                    (not a name) and not a cut-off of the engines' word
    disputed_cards  the cards taken off the site on 20 Nov because most other engines wrote
                    what the card's engine wrote (findings/audit/record-disputed-cards.csv)
    baseline        any other clean one-word swap every engine agrees on (one_letter,
                    sound_alike, other_word), all four data sets
The first three and the baseline come from tools/find_typos.py (findings/typos/candidates.csv).
Added 22 Nov 2026 (add-negation), from tools/error_meaning.py's cleaned spots: a clause
negation ("not", "never", "no" in a clause) on one side only, where the NLI model says the
two versions contradict.
    negation_record  the record stands alone; most engines wrote the other version
    negation_engine  one engine stands alone; most other engines wrote the record's words
In both, "engines" in answers.csv means the non-record version (for negation_engine, the
one engine's), so "record" is always "the record was right".

Runs on this laptop only (127.0.0.1); the audio is on D:/. Earnings-22 is included: Noah
listening here is not passing its audio on.

    python tools/whose_error.py build      # draw the sample (kept; --rebuild draws anew)
    python tools/whose_error.py add-negation   # add the two negation strata, once
    python tools/whose_error.py serve      # then open http://127.0.0.1:8767/
    python tools/whose_error.py summary    # answers so far, by stratum
    python tools/whose_error.py tally      # laid out as the FJC's 1983 study: findings/whose-error/tally.csv
    python tools/whose_error.py by-maker   # the same counts split by who made the reference transcript:
                                           # findings/whose-error/tally-by-reference-maker.csv

A word on "record" (Noah, 12 Dec 2026): in the file names, columns and answers here "record"
means the human reference transcript of any data set. In anything written for a reader, "the
record" is only the Supreme Court's transcript, made by court reporters; CORAAL's, EdAcc's
and Earnings-22's are "reference transcripts".
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import sys
import webbrowser
from datetime import datetime, timezone
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CAPSTONE / "tools"))
import clips  # noqa: E402
import explore_local  # noqa: E402
import lineup  # noqa: E402
import spot_context  # noqa: E402

OUT = CAPSTONE / "findings" / "whose-error"
QUEUE = OUT / "queue.csv"
ANSWERS = OUT / "answers.csv"
SECOND = OUT / "context-answers.csv"
SECOND_FIELDS = ["item", "verdict", "misspoke", "record_kind", "note", "at", "chose"]
#: Spots answered before this had their record version shown at once: they keep one answer.
SECOND_FROM = "2026-11-24T00:00:00+00:00"
NO_SECOND = ("both_right", "bug")
PAGE = Path(__file__).resolve().parent / "whose_error_page.html"
CLIPS = lineup.scotus_root() / "experiments" / "whose-error-clips"
TYPOS = CAPSTONE / "findings" / "typos" / "candidates.csv"
DISPUTED = CAPSTONE / "findings" / "audit" / "record-disputed-cards.csv"

SEED = 2026
SIZES = {"steno_scotus": 30, "steno_typed": 15, "misspelt_typed": 30, "baseline": 20}
#: Seconds of audio either side of the spot: the short clip, and the longer one for context.
PAD = {"short": 2.0, "long": 7.0}
#: A typo candidate has the word's start only; its end is taken as this much later.
WORD = 0.6
TYPED = ("coraal", "edacc", "earnings22")
NAMES = {"scotus": "Supreme Court", "edacc": "EdAcc", "coraal": "CORAAL", "earnings22": "Earnings-22"}
VERDICTS = ("a", "b", "ambiguous", "both_right", "neither", "inaudible", "bug")
RECORD_KINDS = ("slip", "misheard", "other", "")


# ---------------------------------------------------------------------------
# The sample
# ---------------------------------------------------------------------------

def _typo_rows() -> pd.DataFrame:
    t = pd.read_csv(TYPOS, keep_default_na=False)
    t = t.drop_duplicates(["corpus", "recording", "time"])
    # The engines' word as they wrote it (case and punctuation), not find_typos's normalised
    # form: a lower-case "stewart" beside the record's "Stuart." would give the record away.
    def raw(words: str, fallback: str) -> str:
        got = [w.split(":", 1)[1].strip() for w in str(words).split(" | ") if ":" in w]
        got = [w for w in got if w]
        return max(set(got), key=lambda w: (got.count(w), w)) if got else fallback
    t["engines"] = [raw(w, e) for w, e in zip(t.engine_words, t.engines)]
    t["engine_context"] = [swap(c, w, e) for c, w, e in zip(t.record_context, t.record_word, t.engines)]
    return t


def swap(context: str, record: str, engines: str) -> str:
    """The record's line with its bracketed words replaced by the engines': both versions
    then share every other word, so only the disputed words tell them apart (blind). An
    insertion has no record words: its line marks the spot with "^" (record_line() makes
    that an empty bracket, which the page shows as "nothing")."""
    if f"[{record}]" in context:
        return context.replace(f"[{record}]", f"[{engines}]", 1)
    return context.replace("^", f"[{engines}]", 1) if "[" not in context else context


def record_line(context: str) -> str:
    return context.replace("^", "[]", 1) if "[" not in context else context


def _misspelt(t: pd.DataFrame) -> pd.Series:
    """not_a_word, lower case (not a name), and not a cut-off of the engines' word."""
    w = t.record_word.astype(str)
    return ((t.group == "not_a_word") & w.str[:1].str.islower()
            & ~pd.Series([e.lower().startswith(r.lower()) for r, e in zip(w, t.engines)], index=t.index))


def _disputed() -> pd.DataFrame:
    import build_site
    d = pd.read_csv(DISPUTED, keep_default_na=False)
    j = build_site.judged()
    rows = []
    for r in d.itertuples():
        engine = r.title.split(" ", 1)[0]
        # Within half a second: the timing repairs moved some starts after the cards were listed.
        m = j[(j.corpus == r.corpus) & (j.recording == r.recording) & ((j.start - float(r.start)).abs() < 0.5)]
        m = m[m.engine == engine] if (m.engine == engine).any() else m
        m = m.iloc[(m.start - float(r.start)).abs().argsort()]
        if m.empty:
            print(f"  no judge row for disputed card {r.corpus} {r.recording} {r.start}")
            continue
        x = m.iloc[0]
        rows.append({"corpus": r.corpus, "part": x.part, "recording": r.recording, "start": float(x.start),
                     "end": float(x.end), "speaker": "", "record_word": x.record, "engines": x.engine_wrote,
                     "record_context": x.record_context,
                     "engine_context": swap(x.record_context, x.record, x.engine_wrote),
                     "group": f"card: {r.section}", "detail": f"{r.title}; {r.others_with_record} of "
                                                              f"{r.other_engines} other engines wrote the record's words"})
    return pd.DataFrame(rows)


def build(rebuild: bool) -> int:
    if QUEUE.exists() and not rebuild:
        print(f"{QUEUE} exists; --rebuild draws a new sample (answers are kept, by item).")
        return 0
    rng = random.Random(SEED)
    t = _typo_rows()
    pools = {
        "steno_scotus": t[(t.corpus == "scotus") & (t.group == "steno_one_key")],
        "steno_typed": t[t.corpus.isin(TYPED) & (t.group == "steno_one_key")],
        "misspelt_typed": t[t.corpus.isin(TYPED) & _misspelt(t)],
        "baseline": t[t.group.isin(["one_letter", "sound_alike", "other_word"])],
    }
    parts = []
    for name, pool in pools.items():
        n = min(SIZES[name], len(pool))
        pick = pool.sample(n, random_state=rng.randrange(2**31)).copy()
        pick["stratum"], pick["pool"], pick["p_pick"] = name, len(pool), n / len(pool)
        pick["start"], pick["end"] = pick.time.astype(float), pick.time.astype(float) + WORD
        pick["detail"] = ("steno keys apart: " + pick.steno_keys.astype(str) + "; spelling distance: "
                          + pick.spelling_distance.astype(str) + "; " + pick.n_engines.astype(str) + " engines agree")
        parts.append(pick)
        print(f"{name}: {n} of {len(pool)}")
    d = _disputed()
    d["stratum"], d["pool"], d["p_pick"] = "disputed_cards", len(d), 1.0
    parts.append(d)
    print(f"disputed_cards: {len(d)} of {len(d)}")
    cols = ["stratum", "pool", "p_pick", "corpus", "part", "recording", "start", "end", "speaker", "group",
            "record_word", "engines", "record_context", "engine_context", "detail"]
    q = pd.concat([p[cols] for p in parts], ignore_index=True)
    q["record_word"], q["engines"] = q.record_word.astype(str), q.engines.astype(str)
    q.insert(0, "item", [f"w{i:03d}" for i in range(1, len(q) + 1)])
    # The order on the page: shuffled, so no stratum comes in a block; and which side the
    # record is shown on, A or B, at random.
    order = list(range(len(q)))
    rng.shuffle(order)
    q["order"] = [order.index(i) + 1 for i in range(len(q))]
    q["record_is_a"] = [rng.random() < 0.5 for _ in range(len(q))]
    OUT.mkdir(parents=True, exist_ok=True)
    q.sort_values("order").to_csv(QUEUE, index=False)
    print(f"{len(q)} items -> {QUEUE}")
    missing = [it for it in q.item if clip(it, "short") is None]
    print("clips: all made" if not missing else f"clips: {len(missing)} could not be made: {missing}")
    return 1 if missing else 0


#: Negation strata (22 Nov 2026), from tools/error_meaning.py's cleaned spots: a clause
#: negation one side has and the other lacks, where the NLI model says the two versions
#: contradict. Tests Noah's hypothesis that the human record rarely negates a sentence.
NEGATION_SIZES = {"negation_record": 40, "negation_engine": 40}
FLAGGED = CAPSTONE / "findings" / "error-meaning" / "flagged.csv.gz"
CONTEXT_WORDS = 8


def _negation_versions(s, lined_cache: dict) -> tuple[str, str]:
    """The record's line and the other version, built from the record's own words. The
    disputed word, and any word it shares a written word with ("isn't" is "is" + "not"),
    is shown in the scoring's lower-case form on both sides, so neither gives itself away."""
    key = (s.corpus, s.part, s.recording)
    if key not in lined_cache:
        job = next(j for j in lineup.recordings(s.corpus) if j["docket"] == s.recording and j["term"] == s.part)
        lined_cache[key] = lineup.load(job)
    _, ref_words, al, _ = next(iter(lined_cache[key].values()))
    tokens, rs = al.reference.tokens, al.reference.source_index
    pos = int(s.pos)
    lone_is_record = s.source == "record"
    # A gap between record words: the record left a word out, or an engine added one.
    gap = (lone_is_record and s.kind == "omitted") or (not lone_is_record and s.kind == "added")
    anchor = pos - 1 if gap else pos
    words = {rs[anchor]}
    t0 = min(t for t in range(len(tokens)) if rs[t] in words)
    t1 = max(t for t in range(len(tokens)) if rs[t] in words) + 1
    region = list(tokens[t0:t1])
    other = list(region)
    alt = s.right if lone_is_record else s.wrong       # the non-record side's token
    if s.kind == "swap":
        other[pos - t0] = alt
    elif gap:
        other.insert(pos - t0, alt)
    else:
        del other[pos - t0]
    w0, w1 = rs[t0], rs[t1 - 1] + 1
    left = " ".join(ref_words[max(0, w0 - CONTEXT_WORDS):w0])
    right = " ".join(ref_words[w1:w1 + CONTEXT_WORDS])
    return f"{left} [{' '.join(region)}] {right}", f"{left} [{' '.join(other)}] {right}"


def add_negation() -> int:
    """Add the two negation strata to the existing sample, keeping every item there."""
    q = pd.read_csv(QUEUE, keep_default_na=False, dtype={"recording": str})
    if q.stratum.isin(list(NEGATION_SIZES)).any():
        print("The negation strata are already in the sample.")
        return 0
    f = pd.read_csv(FLAGGED, keep_default_na=False, dtype={"recording": str, "part": str, "wrong": str, "right": str})
    flag = {c: f[c].astype(str) == "True" for c in ("any_reason", "clause_negation", "contradicts")}
    f = f[~flag["any_reason"] & flag["clause_negation"] & flag["contradicts"]]
    if f.empty:
        print(f"No negation spots in {FLAGGED}: run tools/error_meaning.py clean first.")
        return 1
    rng = random.Random(SEED + 698)
    pools = {"negation_record": f[f.source == "record"], "negation_engine": f[f.source != "record"]}
    lined_cache: dict = {}
    parts = []
    for name, pool in pools.items():
        n = min(NEGATION_SIZES[name], len(pool))
        pick = pool.sample(n, random_state=rng.randrange(2**31)).copy()
        rows = []
        for s in pick.itertuples():
            rec, eng = _negation_versions(s, lined_cache)
            change = {"swap": f"wrote '{s.wrong}' for '{s.right}'", "added": f"added '{s.wrong}'",
                      "omitted": f"left out '{s.right}'"}[s.kind]
            if s.source == "record":
                detail = (f"The record alone {change}; {s.backers} of {s.others} engines wrote the other version. "
                          f"NLI contradiction {float(s.contradiction):.2f}.")
            else:
                detail = (f"{s.source} alone {change}; {s.backers} of {s.others} other engines wrote the record's "
                          f"words. NLI contradiction {float(s.contradiction):.2f}.")
            rows.append({"stratum": name, "pool": len(pool), "p_pick": n / len(pool), "corpus": s.corpus,
                         "part": s.part, "recording": s.recording, "start": float(s.time),
                         "end": float(s.time) + WORD, "speaker": "", "group": f"{s.source} {s.kind}",
                         "record_word": s.wrong if s.source == "record" else s.right,
                         "engines": s.right if s.source == "record" else s.wrong,
                         "record_context": rec, "engine_context": eng, "detail": detail})
        parts.append(pd.DataFrame(rows))
        print(f"{name}: {n} of {len(pool)}")
    new = pd.concat(parts, ignore_index=True)
    first = max(int(i[1:]) for i in q.item) + 1
    new.insert(0, "item", [f"w{i:03d}" for i in range(first, first + len(new))])
    new["record_is_a"] = [rng.random() < 0.5 for _ in range(len(new))]
    both = pd.concat([q, new], ignore_index=True)
    # Shuffle the new items in among the old. Answered items keep their place at the front.
    done = set(answers().item)
    fixed = both[both.item.isin(done)].sort_values("order").item.tolist()
    rest = both[~both.item.isin(done)].item.tolist()
    rng.shuffle(rest)
    place = {it: k + 1 for k, it in enumerate(fixed + rest)}
    both["order"] = both.item.map(place)
    both.sort_values("order").to_csv(QUEUE, index=False)
    print(f"{len(new)} items added; {len(both)} in all -> {QUEUE}")
    missing = [it for it in new.item if clip(it, "short") is None or clip(it, "long") is None]
    print("clips: all made" if not missing else f"clips: {len(missing)} could not be made: {missing}")
    return 1 if missing else 0


# ---------------------------------------------------------------------------
# Clips and answers
# ---------------------------------------------------------------------------

_audio: dict = {}


def audio_files() -> dict:
    if not _audio:
        _audio.update({c: json.loads((CAPSTONE / "explorer" / c / "local-audio.json").read_text(encoding="utf-8"))
                       for c in NAMES})
    return _audio


def queue() -> pd.DataFrame:
    return pd.read_csv(QUEUE, keep_default_na=False, dtype={"recording": str}).set_index("item")


def clip(item: str, kind: str) -> Path | None:
    """The item's clip, cut and levelled once (as the cards and the screening page do).

    The file name carries where the clip comes from, not only the item id: a redrawn sample
    reuses the ids, and on 21 Nov the old clips were served for the new spots (Noah, 23 Nov).
    """
    q = queue()
    if item not in q.index or kind not in PAD:
        return None
    s = q.loc[item]
    where = f"{s.corpus}|{s.part}|{s.recording}|{float(s.start):.2f}|{float(s.end):.2f}"
    out = CLIPS / f"{item}-{kind}-{hashlib.sha1(where.encode()).hexdigest()[:10]}.mp3"
    if out.exists():
        return out
    audio = audio_files().get(s.corpus, {}).get(str(s.recording))
    if not audio:
        return None
    CLIPS.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.stem + ".part.mp3")
    clips.cut_clip(Path(audio), max(0.0, float(s.start) - PAD[kind]), float(s.end) + PAD[kind], tmp)
    clips.normalize_clip(tmp)
    tmp.replace(out)
    return out


def answers() -> pd.DataFrame:
    """The last answer for each item."""
    if not ANSWERS.exists():
        return pd.DataFrame(columns=["item", "verdict", "record_kind", "note", "at", "chose"])
    a = pd.read_csv(ANSWERS, keep_default_na=False, dtype=str)
    return a.drop_duplicates("item", keep="last")


def second_answers() -> pd.DataFrame:
    """The last second answer, after reading the text, for each item."""
    if not SECOND.exists():
        return pd.DataFrame(columns=SECOND_FIELDS)
    return pd.read_csv(SECOND, keep_default_na=False, dtype=str).drop_duplicates("item", keep="last")


def answered_before() -> set[str]:
    """The items answered before the second answer existed, whatever was changed since."""
    if not ANSWERS.exists():
        return set()
    a = pd.read_csv(ANSWERS, keep_default_na=False, dtype=str)
    return set(a[a["at"] < SECOND_FROM]["item"])


def resolve(item: str, chose: str) -> str:
    record_is_a = str(queue().at[item, "record_is_a"]) == "True"
    return {"a": "record" if record_is_a else "engines",
            "b": "engines" if record_is_a else "record"}.get(chose, chose)


def append(path: Path, fields: list[str], row: list) -> None:
    new = not path.exists()
    OUT.mkdir(parents=True, exist_ok=True)
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(fields)
        w.writerow(row)


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def save(item: str, chose: str, record_kind: str, note: str) -> None:
    verdict = resolve(item, chose)
    append(ANSWERS, ["item", "verdict", "record_kind", "note", "at", "chose"],
           [item, verdict, record_kind if verdict in ("engines", "neither") else "",
            note.replace("\n", " ").strip(), now(), chose])


def save_second(item: str, chose: str, misspoke: bool, record_kind: str, note: str) -> None:
    verdict = resolve(item, chose)
    append(SECOND, SECOND_FIELDS,
           [item, verdict, "yes" if misspoke else "", record_kind if verdict in ("engines", "neither") else "",
            note.replace("\n", " ").strip(), now(), chose])


def items() -> list[dict]:
    """What the page may know. Nothing that says which version is the record's until an item
    is done: not even the verdict, which is the answer already resolved. Stages: "open" (no
    answer), "second" (heard, text still to be read), "done"."""
    q = queue().reset_index().sort_values("order")
    firsts = {r["item"]: r for r in answers().to_dict("records")}
    seconds = {r["item"]: r for r in second_answers().to_dict("records")}
    before = answered_before()
    out = []
    for r in q.itertuples():
        first, second = firsts.get(r.item), seconds.get(r.item)
        stage = ("open" if first is None else
                 "done" if second or r.item in before or first["verdict"] in NO_SECOND else "second")
        a_is_record = str(r.record_is_a) == "True"
        rec, eng = record_line(r.record_context), r.engine_context
        last = second or first or {}
        got = {"item": r.item, "order": int(r.order), "corpus": NAMES[r.corpus], "recording": r.recording,
               "speaker": r.speaker, "start": float(r.start), "stage": stage,
               "a": rec if a_is_record else eng, "b": eng if a_is_record else rec,
               "chose": first["chose"] if first else "", "chose2": second["chose"] if second else "",
               "misspoke": bool(second and second["misspoke"]),
               "note": last.get("note") or (first or {}).get("note", "")}
        if stage == "done":
            got |= {"verdict": last["verdict"], "record_kind": last["record_kind"],
                    "reveal": {"record": "a" if a_is_record else "b", "stratum": r.stratum, "group": r.group,
                               "detail": r.detail}}
        out.append(got)
    return out


def one(item: str) -> dict:
    return next(i for i in items() if i["item"] == item)


class Handler(explore_local.Handler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path in ("/", "/index.html"):
            return self.reply(PAGE.read_bytes(), "text/html; charset=utf-8")
        if url.path == "/api/queue":
            return self.json(items())
        if url.path.startswith("/api/context/"):
            item = unquote(url.path[len("/api/context/"):])
            # Only once the by-ear answer is in: it has to be given without the text.
            if item not in queue().index or one(item)["stage"] == "open":
                return self.send_error(403, "Answer by ear first")
            return self.json(spot_context.load()[item]["page"])
        if url.path.startswith("/clip/"):
            item, _, kind = unquote(url.path[len("/clip/"):]).removesuffix(".mp3").partition("/")
            path = clip(item, kind)
            return self.send_file(path) if path else self.send_error(404, f"No clip for {item}")
        return self.send_error(404)

    def do_POST(self):
        path = urlparse(self.path).path
        if path not in ("/api/answer", "/api/second"):
            return self.send_error(404)
        got = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        item, chose, kind = str(got.get("item", "")), str(got.get("chose", "")), str(got.get("record_kind", ""))
        note = str(got.get("note", ""))
        if item not in queue().index or chose not in VERDICTS or kind not in RECORD_KINDS:
            return self.send_error(400, "give an item, an answer and (optionally) a kind of slip")
        at = one(item)
        if path == "/api/answer":
            if at["chose2"]:
                return self.send_error(409, "this spot has its second answer; the first is closed")
            save(item, chose, kind, note)
        else:
            if chose == "bug" or not (at["stage"] == "second" or at["chose2"]):
                return self.send_error(409, "no second answer is due for this spot")
            save_second(item, chose, bool(got.get("misspoke")), kind, note)
        return self.json(one(item))

    def json(self, value):
        return self.reply(json.dumps(value, ensure_ascii=False).encode("utf-8"), "application/json")

    def reply(self, body: bytes, kind: str):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def serve(port: int, browser: bool) -> int:
    if not QUEUE.exists():
        print("No sample yet: run `python tools/whose_error.py build` first.")
        return 1
    if not spot_context.CONTEXT.exists():
        print("No surrounding text yet: run `python tools/spot_context.py` first.")
        return 1
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print(f"Whose-error page at {url} (Ctrl+C to stop)", flush=True)
    if browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


def summary() -> int:
    q = queue().reset_index()
    a = answers()
    got = q.merge(a[["item", "verdict"]], on="item", how="left").fillna({"verdict": ""})
    waiting = sum(i["stage"] == "second" for i in items())
    print(f"answered {(got.verdict != '').sum()} of {len(q)} ({waiting} waiting for a second answer)")
    done = got[got.verdict != ""]
    if len(done):
        print(done.groupby(["stratum", "verdict"]).size().unstack(fill_value=0).to_string())
    both = a.merge(second_answers(), on="item", suffixes=("", "2"))
    if len(both):
        print(f"\nby ear (rows) and after reading the text (columns), {len(both)} spots; "
              f"misspoke: {(both.misspoke == 'yes').sum()}")
        print(both.groupby(["verdict", "verdict2"]).size().unstack(fill_value=0).to_string())
    return 0


#: The strata where the record stands alone against the engines; negation_engine is the reverse.
RECORD_ALONE = ("steno_scotus", "steno_typed", "misspelt_typed", "baseline", "disputed_cards", "negation_record")


def tally() -> int:
    """The answers laid out as the Federal Judicial Center's 1983 study laid out its own (8 Dec
    2026; suggested in research_notes/Capstone research/legal-asr-vs-court-reporters.md): each
    disagreement is the engines' side right, the record right, neither, or unresolved
    (ambiguous or can't make out). "Both right" is a spelling or style difference, not a
    disagreement, so it is listed but left out of the shares. The conservative version credits
    every unresolved spot to the record. Each stratum on its own line (each was drawn for a
    different reason), then the six where the record stands alone, counted together and NOT
    weighted by pool: those strata were drawn to find likely record errors, so the total is not
    a rate for all disagreements. Writes findings/whose-error/tally.csv. A description: the
    answers were seen before this layout was chosen."""
    from statsmodels.stats.proportion import proportion_confint
    q = queue().reset_index()
    a = answers()
    got = q.merge(a[["item", "verdict", "record_kind"]], on="item", how="inner")
    got = got[got.verdict != "bug"]

    def row(name: str, g: pd.DataFrame) -> dict:
        v = g.verdict.value_counts()
        right_eng, right_rec, neither = v.get("engines", 0), v.get("record", 0), v.get("neither", 0)
        unresolved = v.get("ambiguous", 0) + v.get("inaudible", 0)
        n = right_eng + right_rec + neither + unresolved
        kinds = g[g.verdict == "engines"].record_kind.value_counts()
        lo, hi = proportion_confint(right_eng, n, method="wilson") if n else (float("nan"),) * 2
        pct = (lambda k: round(100 * k / n, 1)) if n else (lambda k: float("nan"))
        return {"stratum": name, "pool": int(g["pool"].iloc[0]) if name in set(q.stratum) else "",
                "answered": len(g), "both_right": v.get("both_right", 0), "disagreements": n,
                "record_wrong": right_eng, "record_right": right_rec, "neither": neither,
                "unresolved": unresolved,
                "record_wrong_pct": pct(right_eng), "record_wrong_95lo": round(100 * lo, 1),
                "record_wrong_95hi": round(100 * hi, 1), "record_right_pct": pct(right_rec),
                "neither_pct": pct(neither), "unresolved_pct": pct(unresolved),
                "conservative_record_right_pct": pct(right_rec + unresolved),
                "record_wrong_slip": kinds.get("slip", 0), "record_wrong_misheard": kinds.get("misheard", 0),
                "record_wrong_other_or_blank": int(right_eng - kinds.get("slip", 0) - kinds.get("misheard", 0))}

    rows = [row(s, got[got.stratum == s]) for s in list(RECORD_ALONE) + ["negation_engine"]
            if (got.stratum == s).any()]
    rows.insert(len([r for r in rows if r["stratum"] in RECORD_ALONE]),
                row("record alone, six strata together (unweighted)", got[got.stratum.isin(RECORD_ALONE)]))
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "tally.csv", index=False)
    show = t[["stratum", "answered", "both_right", "disagreements", "record_wrong", "record_right", "neither",
              "unresolved", "record_wrong_pct", "record_wrong_95lo", "record_wrong_95hi",
              "conservative_record_right_pct"]]
    print(f"{len(got)} spots answered of {len(q)}. Shares are of disagreements (both_right left out); "
          "95% Wilson range for record_wrong; conservative = unresolved credited to the record.")
    print(show.to_string(index=False))
    print(f"wrote {OUT / 'tally.csv'}")
    return 0


#: Who made the reference transcript (12 Dec 2026). Only the Supreme Court's is a court
#: reporter's record; the other three are reference transcripts made by other people.
MAKERS = (("court reporters", ("scotus",)), ("others", TYPED))
BY_MAKER = OUT / "tally-by-reference-maker.csv"


def by_maker(write: bool = False) -> pd.DataFrame:
    """tally()'s counts split by who made the reference transcript: court reporters (the Supreme
    Court) against the others (CORAAL, EdAcc, Earnings-22). Noah, 12 Dec 2026: 'Say "the record"
    only for the Supreme Court, "reference transcript" otherwise', and one total over all four
    data sets hid which kind of transcript was found wrong. The same categories as tally():
    reference wrong (the answer "engines": the other version is what was said), reference right
    ("record"), neither, unresolved (ambiguous or can't make out); "both right" is listed but is
    not a disagreement; "our bug" is left out. One row for each stratum a group has answers in,
    then two totals a group: the strata where the reference stands alone (RECORD_ALONE), and
    negation_engine, where one engine does. Counts only, no shares: the spots were picked to
    find reference errors and the strata are added up without weights, so nothing here is a
    rate. Reads queue.csv and answers.csv; tally.csv has no data-set column, so it cannot give
    this split. `write` saves findings/whose-error/tally-by-reference-maker.csv."""
    q = queue().reset_index()
    got = q.merge(answers()[["item", "verdict"]], on="item", how="inner")
    got = got[got.verdict != "bug"]

    def row(maker: str, corpora: tuple, name: str, g: pd.DataFrame, drawn: int) -> dict:
        v = g.verdict.value_counts()
        wrong, right, neither = int(v.get("engines", 0)), int(v.get("record", 0)), int(v.get("neither", 0))
        unresolved = int(v.get("ambiguous", 0) + v.get("inaudible", 0))
        return {"reference_made_by": maker, "data_sets": ", ".join(NAMES[c] for c in corpora), "stratum": name,
                "drawn": drawn, "answered": len(g), "both_right": int(v.get("both_right", 0)),
                "disagreements": wrong + right + neither + unresolved, "reference_wrong": wrong,
                "reference_right": right, "neither": neither, "unresolved": unresolved}

    rows = []
    for maker, corpora in MAKERS:
        mine, drawn = got[got.corpus.isin(corpora)], q[q.corpus.isin(corpora)]
        for s in list(RECORD_ALONE) + ["negation_engine"]:
            if (drawn.stratum == s).any():
                rows.append(row(maker, corpora, s, mine[mine.stratum == s], int((drawn.stratum == s).sum())))
        alone = mine.stratum.isin(RECORD_ALONE)
        rows.append(row(maker, corpora, "reference alone, strata together (unweighted)", mine[alone],
                        int(drawn.stratum.isin(RECORD_ALONE).sum())))
        rows.append(row(maker, corpora, "one engine alone (negation_engine)", mine[~alone],
                        int((~drawn.stratum.isin(RECORD_ALONE)).sum())))
        rows.append(row(maker, corpora, "all strata together (unweighted)", mine, len(drawn)))
    t = pd.DataFrame(rows)
    if write:
        t.to_csv(BY_MAKER, index=False)
        print(f"{len(got)} spots answered of {len(q)}. Counts, not rates: the spots were picked to find "
              "reference errors, and the strata are added up without weights.")
        print(t.drop(columns="data_sets").to_string(index=False))
        print(f"wrote {BY_MAKER}")
    return t


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--rebuild", action="store_true")
    s = sub.add_parser("serve")
    s.add_argument("--port", type=int, default=8767)
    s.add_argument("--no-browser", action="store_true")
    sub.add_parser("summary")
    sub.add_parser("tally")
    sub.add_parser("by-maker")
    sub.add_parser("add-negation")
    args = ap.parse_args()
    if args.cmd == "tally":
        return tally()
    if args.cmd == "by-maker":
        by_maker(write=True)
        return 0
    if args.cmd == "build":
        return build(args.rebuild)
    if args.cmd == "add-negation":
        return add_negation()
    if args.cmd == "serve":
        return serve(args.port, not args.no_browser)
    return summary()


if __name__ == "__main__":
    sys.exit(main())
