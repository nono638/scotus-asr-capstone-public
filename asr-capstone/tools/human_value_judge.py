"""Hypotheses 4 and 7: the local judge (Qwen 3.8 through Ollama, free, needs the card).

The plan is hypothesis-tests.md, "Hypotheses 4 to 7". The spots come from tools/human_value.py.

Sets of questions
-----------------
  controls         hypothesis 4's check of the judge. Places in the explore half where the
                   record and every engine wrote the same word of a sound-alike pair. The
                   judge is offered that word and its sound-alike and should pick it. The
                   pairs are drawn as often as they turn up among the explore half's disputed
                   spots, so the controls have the same mix of common and rare words.
  sound-explore    a small pilot on the explore half's disputed sound-alike spots.
  sound-confirm    every disputed sound-alike spot of the confirm half (names left out).
  shared-noah      hypothesis 7, part B: the listening sample's spots (findings/whose-error),
                   asked as tools/context_judge.py asked Sonnet, to learn how often this judge
                   agrees with Noah's ear.
  shared-confirm   hypothesis 7, part B: a random sample of the confirm half's one-word runs
                   where the record stands alone.

What the judge reads
--------------------
The passage tools/spot_context.py builds for the listening page: about 45 seconds of one
engine's words either side, the line itself from the record with the disputed word blank.
For the sound-alike sets every other use of either candidate is shown as [?], so neither
transcript vouches for itself. The two candidates are given in lower case, in an order drawn
at random per spot (seed below). The judge never sees which transcript wrote which.

Answers are saved one at a time in findings/human-value/answers-<set>.csv, so a stopped run
carries on where it stopped.

    python tools/human_value_judge.py controls --limit 40      # try it
    python tools/human_value_judge.py sound-confirm
    python tools/human_value_judge.py controls --report
"""
from __future__ import annotations

import argparse
import csv
import random
import re
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lineup  # noqa: E402
import spot_context  # noqa: E402

OUT = lineup.FINDINGS / "human-value"
MODEL = "qwen3.8:27b"
SEED = 1201
SECONDS = 45.0          # of text either side, as the listening page's second answer
LINE = 8                # record words kept either side of the blank
N_CONTROLS = 200
N_SHARED = 400
SETTING = {"scotus": "an oral argument at the United States Supreme Court",
           "edacc": "a conversation in English between two people with different accents",
           "coraal": "a sociolinguistic interview with a speaker of African American English",
           "earnings22": "a company's earnings call"}
SOUND_SYSTEM = """You will read part of a recording's transcript, made by speech recognition, so it has mistakes of its own. One word is left blank, shown as ____. Two transcripts have different words there, given as A and B.

The two words are said the same way, so the sound cannot decide between them. Only the meaning of the passage can. Say which word belongs at the blank.

If A and B are one word in two spellings (such as "judgment" and "judgement"), answer same_word. If the passage does not point to one more than the other, answer cannot_tell.

[?], if it appears, marks another place where one of the two words was written. It is hidden so that it cannot give the answer away.

Give a one-sentence reason, then your answer."""
SOUND_SCHEMA = {"type": "object", "properties": {
    "reason": {"type": "string"},
    "answer": {"type": "string", "enum": ["A", "B", "same_word", "cannot_tell"]}},
    "required": ["reason", "answer"]}
FIELDS = ["id", "answer", "picked", "a", "b", "reason", "seconds", "tokens_in", "tokens_out",
          "done", "model", "think", "at"]


# ---------------------------------------------------------------- building the questions

_JOBS: dict = {}
_RECS: dict = {}


def recording(corpus: str, name: str) -> spot_context.Recording:
    if not _JOBS:
        for c in lineup.PARTS:
            for j in lineup.recordings(c):
                _JOBS[(c, j["docket"])] = j
    key = (corpus, str(name))
    if key not in _RECS:
        if len(_RECS) > 3:
            _RECS.clear()                       # a recording's line-up is large; keep a few
        _RECS[key] = spot_context.Recording(_JOBS[key])
    return _RECS[key]


def passage(corpus: str, name: str, pos: int, hide: tuple[str, str]) -> str:
    """The text around record token `pos`, the word there blank, both candidates hidden."""
    rec = recording(corpus, name)
    first = next(iter(rec.lined.values()))
    w = first[2].reference.source_index[pos]            # the record's written word
    line = (max(w - LINE, 0), w, w + 1, min(w + 1 + LINE, len(rec.words)))
    text = spot_context.text(rec.passage(rec.pick(line), line, SECONDS))
    either = "|".join(re.escape(h) for h in hide)
    return re.sub(rf"(?<![\w'’])(?:{either})(?![\w'’])", spot_context.AGAIN, text, flags=re.IGNORECASE)


def sound_question(corpus, name, pos, word_1, word_2, rng) -> dict:
    a, b = (word_1, word_2) if rng.random() < 0.5 else (word_2, word_1)
    user = (f"The recording: {SETTING[corpus]}.\n\n<transcript>\n{passage(corpus, name, pos, (a, b))}\n"
            f"</transcript>\n\nWhich word belongs at ____ ?\nA: {a}\nB: {b}")
    return {"a": a, "b": b, "user": user, "system": SOUND_SYSTEM, "schema": SOUND_SCHEMA}


def spots(half: str) -> pd.DataFrame:
    s = pd.read_csv(OUT / f"soundalike-{half}.csv", keep_default_na=False, dtype={"recording": str})
    s = s[~s.name].copy()
    s["id"] = s.corpus + "|" + s.recording + "|" + s.pos.astype(str)
    return s.sort_values("id").reset_index(drop=True)


def controls() -> pd.DataFrame:
    """N_CONTROLS agreed places, their pairs drawn as the explore half's disputed spots have
    them. Saved the first time, so the draw never moves."""
    path = OUT / "controls.csv"
    if path.exists():
        return pd.read_csv(path, keep_default_na=False, dtype={"recording": str})
    rng = random.Random(SEED)
    disputed = spots("explore")
    agreed = pd.read_csv(OUT / "agreed-explore.csv.gz", keep_default_na=False, dtype={"recording": str})
    by_word = {w: g for w, g in agreed.groupby("word")}
    seen_among = disputed.groupby(["record_word", "other_word"]).size()
    rows, used = [], set()
    while len(rows) < N_CONTROLS:
        d = disputed.iloc[rng.randrange(len(disputed))]
        truth, partner = (d.record_word, d.other_word) if rng.random() < 0.5 else (d.other_word, d.record_word)
        pool = by_word.get(truth)
        if pool is None:
            continue
        same = pool[pool.corpus == d.corpus]
        pick = (same if len(same) else pool).iloc[rng.randrange(len(same) if len(same) else len(pool))]
        key = (pick.corpus, pick.recording, int(pick.pos))
        if key in used:
            continue
        used.add(key)
        pair = (d.record_word, d.other_word)
        rows.append({"id": f"control|{pick.corpus}|{pick.recording}|{pick.pos}", "corpus": pick.corpus,
                     "recording": pick.recording, "pos": int(pick.pos), "truth": truth,
                     "partner": partner, "pair_spots": int(seen_among[pair])})
    out = pd.DataFrame(rows)
    out.to_csv(path, index=False)
    return out


def shared_sample() -> pd.DataFrame:
    """N_SHARED of the confirm half's one-word runs where the record stands alone, drawn at
    random within each data set in proportion to its number of them. Saved the first time."""
    path = OUT / "shared-sample.csv"
    if path.exists():
        return pd.read_csv(path, keep_default_na=False, dtype={"recording": str})
    r = pd.read_csv(OUT / "runs-confirm.csv.gz", keep_default_na=False, low_memory=False,
                    dtype={"recording": str})
    r = r[(r.side == "record") & r.keep & (r.length == 1)]
    out = r.sample(N_SHARED, random_state=SEED).sort_values(["corpus", "recording", "pos"])
    out.insert(0, "id", "shared|" + out.corpus + "|" + out.recording + "|" + out.pos.astype(str)
               + "|" + out.kind)
    out.to_csv(path, index=False)
    return out


def shared_question(corpus, name, pos, kind, record_word, other_word, rng) -> dict:
    """As context_judge.py asks: what was most likely said at the blank?"""
    import context_judge as cj
    rec = recording(corpus, name)
    first = next(iter(rec.lined.values()))
    rs = first[2].reference.source_index
    w = rs[min(pos, len(rs) - 1)]
    # The record lacks the word ("omitted"): the blank sits between two record words.
    line = ((max(w - LINE, 0), w, w, min(w + LINE, len(rec.words))) if kind == "omitted"
            else (max(w - LINE, 0), w, w + 1, min(w + 1 + LINE, len(rec.words))))
    text = spot_context.text(rec.passage(rec.pick(line), line, SECONDS))
    versions = {"record": record_word or cj.NOTHING, "engines": other_word or cj.NOTHING}
    first_side = "record" if rng.random() < 0.5 else "engines"
    second_side = "engines" if first_side == "record" else "record"
    user = (f"The recording: {SETTING[corpus]}.\n\n<transcript>\n{text}\n</transcript>\n\n"
            f"What was said at ____ ?\nA: {versions[first_side]}\nB: {versions[second_side]}")
    return {"a": first_side, "b": second_side, "user": user, "system": cj.SYSTEM, "schema": cj.SCHEMA}


def questions(name: str) -> dict[str, dict]:
    rng = random.Random(f"{SEED}-{name}")
    out = {}
    if name == "controls":
        for c in controls().itertuples():
            out[c.id] = sound_question(c.corpus, c.recording, c.pos, c.truth, c.partner, rng)
    elif name in ("sound-explore", "sound-confirm"):
        s = spots(name.split("-")[1])
        if name == "sound-explore":
            s = s.sample(60, random_state=SEED).sort_values("id")
        for d in s.itertuples():
            out[d.id] = sound_question(d.corpus, d.recording, d.pos, d.record_word, d.other_word, rng)
    elif name == "shared-confirm":
        for d in shared_sample().itertuples():
            out[d.id] = shared_question(d.corpus, d.recording, d.pos, d.kind, d.record_words,
                                        d.other_words, rng)
    elif name == "shared-noah":
        import context_judge as cj
        import whose_error
        texts = spot_context.load()
        for item, row in whose_error.queue().sort_index().iterrows():
            v = cj.versions(row)
            a, b = ("record", "engines") if rng.random() < 0.5 else ("engines", "record")
            user = (f"The recording: {SETTING[row.corpus]}.\n\n<transcript>\n"
                    f"{spot_context.text(texts[item]['page'])}\n</transcript>\n\n"
                    f"What was said at ____ ?\nA: {v[a]}\nB: {v[b]}")
            out[item] = {"a": a, "b": b, "user": user, "system": cj.SYSTEM, "schema": cj.SCHEMA}
    else:
        raise SystemExit(f"unknown set {name}")
    return out


# ---------------------------------------------------------------- asking

def answers(name: str) -> pd.DataFrame:
    path = OUT / f"answers-{name}.csv"
    if not path.exists():
        return pd.DataFrame(columns=FIELDS)
    return pd.read_csv(path, keep_default_na=False, dtype=str).drop_duplicates("id", keep="last")


def run(name: str, limit: int | None, think: bool, show: int) -> None:
    import judge_failures as jf
    qs = questions(name)
    have = set(answers(name).id)
    todo = [k for k in qs if k not in have][:limit]
    print(f"{name}: {len(qs)} questions, {len(have)} answered, asking {len(todo)}", flush=True)
    for k in todo[:show]:
        print("-" * 70, "\n", qs[k]["user"], sep="")
    path = OUT / f"answers-{name}.csv"
    new = not path.exists()
    started = time.monotonic()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS)
        if new:
            w.writeheader()
        for n, k in enumerate(todo, 1):
            q = qs[k]
            reply, meta = jf.ask(MODEL, q["system"], q["user"], q["schema"], 8192, think)
            ans = (reply or {}).get("answer", "invalid")
            picked = q["a"] if ans == "A" else q["b"] if ans == "B" else ans
            w.writerow({"id": k, "answer": ans, "picked": picked, "a": q["a"], "b": q["b"],
                        "reason": (reply or {}).get("reason", ""), "seconds": meta.get("seconds"),
                        "tokens_in": meta.get("tokens_in"), "tokens_out": meta.get("tokens_out"),
                        "done": meta.get("done"), "model": MODEL, "think": think,
                        "at": time.strftime("%Y-%m-%d %H:%M:%S")})
            f.flush()
            if n % 25 == 0 or n == len(todo):
                mins = (time.monotonic() - started) / 60
                print(f"  {n}/{len(todo)}  {mins:.1f} min  ({mins / n * 60:.1f} s each)", flush=True)


def report(name: str) -> None:
    a = answers(name)
    print(f"{name}: {len(a)} answers")
    print(a.answer.value_counts().to_string())
    if name == "controls":
        c = controls().merge(a, on="id")
        c["right"] = c.picked == c.truth
        c["common"] = c.pair_spots >= c.pair_spots.median()
        print(f"right: {c.right.sum()} of {len(c)} ({c.right.mean():.1%})")
        print(c.groupby("common").right.agg(["sum", "size", "mean"]).round(3).to_string())
        print(c[~c.right][["truth", "partner", "answer", "reason"]].to_string())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("set")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--think", action="store_true")
    ap.add_argument("--show", type=int, default=0, help="print the first few questions")
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()
    if args.report:
        report(args.set)
    else:
        run(args.set, args.limit, args.think, args.show)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
