"""Noah's screening of rating-page spots: interesting, boring, or our bug (15 Nov 2026).

Before a spot goes to other raters, Noah listens and says whether it is worth their time.
How the queue is drawn follows findings/screening/committee-research.md:

- **top**: the highest "worth asking" scores from tools/build_spots.py, at most
  PER_RECORDING from one recording, so the queue is not one recording's errors.
- **explore**: about 1 in 5, drawn at random from the eligible spots below the top, at a
  known chance (`p_pick`). Without it, his labels could only ever confirm what the score
  already shows, and the score could never learn what it misses.
- **suspect**: about 1 in 10, drawn at random from the spots build_spots.py holds back as
  possibly our pipeline (`suspect`), not marked as such on the page. His "our bug" answers
  on these, against the rest, say whether that check catches real bugs.

Each block of ten holds 7 top (in score order), 2 explore and 1 suspect, shuffled within
the block. The queue is written once and kept, so the chances stay true while he works
through it; `--rebuild` draws a new one (labels are kept, by spot).

Only Supreme Court, EdAcc and CORAAL: Earnings-22 audio may not be played to others, so
screening it would pass nothing on.

The page runs on this laptop only (127.0.0.1). Each clip is cut from the recording on D:/
and its speech brought to -20 dBFS (tools/clips.py normalize_clip, as the website's cards;
Noah, 15 Nov: the first clip was too faint), cached in CLIPS.

Answers (15 Nov, Noah asked for "more granularity"): interest 1-5, or "our bug", or "can't
make out the audio". They go to findings/screening/labels.csv (one line per answer; the
last one for a spot counts) with `label` derived: 4-5 interesting, 3 maybe, 1-2 boring,
bug, inaudible. tools/build_spots.py reads it for the rating page's pools.

    python tools/screen_spots.py build          # draw the queue
    python tools/screen_spots.py build --rebuild --cards   # the website's cards first
    python tools/screen_spots.py serve          # then open http://127.0.0.1:8766/
    python tools/screen_spots.py summary        # what has been screened so far
    python tools/screen_spots.py export         # clips + screening.json for the admin page
    python tools/screen_spots.py pull           # answers downloaded from the admin page
"""
from __future__ import annotations

import argparse
import csv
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

SPOTS = CAPSTONE / "findings" / "spots"
OUT = CAPSTONE / "findings" / "screening"
QUEUE = OUT / "queue.csv"
LABELS = OUT / "labels.csv"
#: Where answered spots went when a rebuild of the spots changed their ids.
MOVES = OUT / "spot-moves.csv"
#: The blind batch (20 Nov 2026): new random card candidates, and early spots rated again, with
#: the engine names and the judges' panel hidden on the page. The re-rates live in their own
#: file, so queue.csv keeps one row per spot; their answers are kept apart (rerates()).
RANDOM_PICK, RERATE_PICK = "blind-random", "blind-rerate"
BLIND = (RANDOM_PICK, RERATE_PICK)
RERATE = OUT / "rerate.csv"
SCREENING = OUT / "screening.json"
PAGE = Path(__file__).resolve().parent / "screen_page.html"
CLIPS = lineup.scotus_root() / "experiments" / "screening-clips"
#: Seconds of audio either side of the spot, for the two clip lengths.
PAD = {"short": 1.0, "long": 6.0}

SIZE = 300
BLOCK = {"top": 7, "explore": 2, "suspect": 1}
PER_RECORDING = 2
SEED = 2026
#: Each data set's share of every draw: as build_spots.SHARE (Noah, 15 Nov 2026: "majority
#: supreme court, but a narrow majority"). The first queue (queue-2026-11-15-v1.csv) was
#: drawn without it and was 14% Supreme Court.
SHARE = {"scotus": 0.55, "edacc": 0.225, "coraal": 0.225}
LABEL_NAMES = ("interesting", "maybe", "boring", "bug", "inaudible")


def label_for(interest: str, other: str) -> str:
    """The coarse label build_spots.py uses, from a 1-5 interest or one of the other answers."""
    if other in ("bug", "inaudible"):
        return other
    n = int(interest)
    return "interesting" if n >= 4 else "maybe" if n == 3 else "boring"
SIGNALS = ["dialect_edit", "feature_lost", "smoothed", "llm_smooth", "words_added", "negation",
           "far_meaning", "embed_vs_judge", "engines_split", "meaning_changed", "all_against",
           "doubt", "repair", "record_wrong_cause", "judges_disagree", "number_or_name", "short_word"]


def spots() -> pd.DataFrame:
    t = pd.read_csv(SPOTS / "spots.csv", keep_default_na=False)
    return t[t.left_out == ""]


#: The cards' turn in the queue (Noah, 18 Nov 2026: "Sure, I can screen cards as well"),
#: for the model that ranks the website's cards (findings/screening/card-model.md): every
#: spot behind a card shown now, then the top candidates by Sonnet's weight and severity
#: up to CARD_TOP, and CARD_EXPLORE drawn at random from the rest at a known chance, so
#: the model can learn what the current order misses.
CARD_TOP = 110
CARD_EXPLORE = 40
CARD_IDS = CAPSTONE / "findings" / "site" / "card-ids.csv"
STAKES = CAPSTONE / "findings" / "judge" / "stakes-v1.csv"


def card_rows(every: pd.DataFrame, answered: set, rng: random.Random) -> list[tuple]:
    """(pick, p_pick, spot) for the cards' block of the queue. `every` is spots.csv with
    the left-out spots too: a card can sit in one (a skip always does)."""
    import build_site  # the judge's answers, as the site reads them
    j = build_site.judged()
    cand = j[j.case.isin(pd.read_csv(STAKES, dtype=str).case) & j.corpus.isin(SHARE)]
    holder = {c: i for i, cs in zip(every.id, every.cases) for c in str(cs).split()}
    show = set(json.loads((SPOTS / "details.json").read_text(encoding="utf-8")))
    cand = cand.assign(spot=cand.case.map(holder)).dropna(subset=["spot"])
    cand = cand[cand.spot.isin(show) & ~cand.spot.isin(answered)]
    # The cards on the site now, matched to their case as build_site keeps their pages.
    ids = pd.read_csv(CARD_IDS, dtype=str, keep_default_na=False)
    ids = ids[ids.last_shown == ids.last_shown.max()]
    shown = set()
    for r in ids.itertuples():
        m = cand[(cand.corpus == r.corpus) & (cand.recording == r.recording) & (cand.engine == r.engine)
                 & ((cand.start - float(r.start)).abs() <= 1.0)]
        shown |= set(m.spot)
    per = cand.groupby("spot").agg(corpus=("corpus", "first"), recording=("recording", "first"),
                                   weight=("w_weight", "max"), severity=("s_severity", "max"))
    per = per.fillna({"weight": 1.0, "severity": 0}).sort_values(["weight", "severity"], ascending=False)
    rows = [("card-shown", 1.0, s) for s in sorted(shown)]
    top, used = [], {}
    for c, share in SHARE.items():
        mine = per[(per.corpus == c) & ~per.index.isin(shown)]
        want = round((CARD_TOP - len(shown)) * share)
        for s, r in mine.iterrows():
            if sum(1 for x in top if per.at[x, "corpus"] == c) >= want:
                break
            if used.get(r.recording, 0) < PER_RECORDING:
                top.append(s)
                used[r.recording] = used.get(r.recording, 0) + 1
    rows += [("card-top", 1.0, s) for s in top]
    for c, share in SHARE.items():
        below = sorted(set(per[per.corpus == c].index) - shown - set(top))
        drawn = rng.sample(below, min(round(CARD_EXPLORE * share), len(below)))
        rows += [("card-explore", round(len(drawn) / max(1, len(below)), 5), s) for s in drawn]
    # Shuffled, so a shown card can't be told from a random one.
    rng.shuffle(rows)
    print(f"cards: {len(shown)} shown, {len(top)} top, {len(rows) - len(shown) - len(top)} at random "
          f"(of {len(per)} card spots not yet answered)")
    return rows


#: The held-out test of the card model (20 Nov 2026): card candidates drawn purely at random
#: from every one not yet rated, so a ranking found on the earlier ratings can be checked on
#: spots it never saw (findings/screening/card-model-log.md).
CARD_TEST = 40


def card_test(n: int = CARD_TEST) -> int:
    """Draw n unrated card candidates at random (split by SHARE, chance in p_pick, pick
    "card-test") and put them first among the queue's unanswered spots."""
    import build_site
    q = pd.read_csv(QUEUE, keep_default_na=False)
    if (q.pick == "card-test").any():
        print("the queue already has its card-test spots")
        return 1
    every = pd.read_csv(SPOTS / "spots.csv", keep_default_na=False)
    answered = set(labels().spot)
    j = build_site.judged()
    cand = j[j.case.isin(pd.read_csv(STAKES, dtype=str).case) & j.corpus.isin(SHARE)]
    holder = {c: i for i, cs in zip(every.id, every.cases) for c in str(cs).split()}
    show = set(json.loads((SPOTS / "details.json").read_text(encoding="utf-8")))
    cand = cand.assign(spot=cand.case.map(holder)).dropna(subset=["spot"])
    cand = cand[cand.spot.isin(show) & ~cand.spot.isin(answered)]
    pool = cand.groupby("spot").corpus.first()
    rng = random.Random(SEED + 20)
    by_id = every.set_index("id")
    rows = []
    for c, share in SHARE.items():
        mine = sorted(pool[pool == c].index)
        drawn = rng.sample(mine, min(round(n * share), len(mine)))
        rows += [{"spot": s, "pick": "card-test", "p_pick": round(len(drawn) / max(1, len(mine)), 5),
                  "score": by_id.at[s, "score"], "corpus": c, "recording": by_id.at[s, "recording"],
                  "start": by_id.at[s, "start"], "end": by_id.at[s, "end"]} for s in drawn]
        print(f"  {c}: {len(drawn)} of {len(mine)} unrated card candidates")
    rng.shuffle(rows)
    test = pd.DataFrame(rows)
    done = q[q.spot.isin(answered)]
    rest = q[~q.spot.isin(answered) & ~q.spot.isin(test.spot)]
    out = pd.concat([done, test, rest], ignore_index=True)
    out["order"] = range(1, len(out) + 1)
    out[q.columns].to_csv(QUEUE, index=False)
    print(f"{len(test)} card-test spots put at {len(done) + 1}-{len(done) + len(test)} of {len(out)}")
    return 0


#: The blind batch's size: new random card candidates, and early spots rated again (drawn from
#: the first EARLIEST spots Noah rated).
BLIND_RANDOM, BLIND_RERATE, EARLIEST = 40, 30, 100


def blind_batch() -> int:
    """Draw the blind batch and put it first among the unanswered spots, shuffled together:
    BLIND_RANDOM unrated card candidates at random (queue.csv, pick blind-random, chance in
    p_pick, split by SHARE) and BLIND_RERATE of the EARLIEST rated spots (rerate.csv, pick
    blind-rerate). The page hides the engine names and the judges' panel for both."""
    import build_site
    q = pd.read_csv(QUEUE, keep_default_na=False)
    if (q.pick == RANDOM_PICK).any() or RERATE.exists():
        print("the blind batch is already drawn")
        return 1
    every = pd.read_csv(SPOTS / "spots.csv", keep_default_na=False)
    by_id = every.set_index("id")
    show = set(json.loads((SPOTS / "details.json").read_text(encoding="utf-8")))
    lab = labels()
    answered = set(lab.spot)
    rng = random.Random(SEED + 21)

    j = build_site.judged()
    cand = j[j.case.isin(pd.read_csv(STAKES, dtype=str).case) & j.corpus.isin(SHARE)]
    holder = {c: i for i, cs in zip(every.id, every.cases) for c in str(cs).split()}
    cand = cand.assign(spot=cand.case.map(holder)).dropna(subset=["spot"])
    cand = cand[cand.spot.isin(show) & ~cand.spot.isin(answered)]
    pool = cand.groupby("spot").corpus.first()
    fresh = []
    for c, share in SHARE.items():
        mine = sorted(pool[pool == c].index)
        drawn = rng.sample(mine, min(round(BLIND_RANDOM * share), len(mine)))
        fresh += [{"spot": s, "pick": RANDOM_PICK, "p_pick": round(len(drawn) / max(1, len(mine)), 5),
                   "score": by_id.at[s, "score"], "corpus": c, "recording": by_id.at[s, "recording"],
                   "start": by_id.at[s, "start"], "end": by_id.at[s, "end"]} for s in drawn]
        print(f"  random {c}: {len(drawn)} of {len(mine)} unrated card candidates")

    first = lab[lab.interest.isin(list("12345")) & lab.spot.isin(show) & lab.spot.isin(by_id.index)]
    first = first.sort_values("at").head(EARLIEST)
    again = rng.sample(sorted(first.spot), BLIND_RERATE)
    print(f"  re-rate: {len(again)} of the {len(first)} earliest rated spots "
          f"({first['at'].min()[:10]} to {first['at'].max()[:10]})")
    redo = [{"spot": s, "pick": RERATE_PICK, "p_pick": round(len(again) / len(first), 5),
             "score": by_id.at[s, "score"], "corpus": by_id.at[s, "corpus"], "recording": by_id.at[s, "recording"],
             "start": by_id.at[s, "start"], "end": by_id.at[s, "end"]} for s in again]

    batch = fresh + redo
    rng.shuffle(batch)
    done = q[q.spot.isin(answered)]
    rest = q[~q.spot.isin(answered) & ~q.spot.isin([r["spot"] for r in fresh])]
    # The random spots take whole places right after the answered ones; each re-rate sits just
    # after the place before it, so the two kinds stay mixed.
    place, k, fresh_rows, redo_rows = len(done), 0, [], []
    for r in batch:
        if r["pick"] == RANDOM_PICK:
            place += 1
            k = 0
            fresh_rows.append({**r, "order": place})
        else:
            k += 1
            redo_rows.append({**r, "order": place + 0.5 + k / 100})
    rest = rest.assign(order=range(place + 1, place + 1 + len(rest)))
    out = pd.concat([done.assign(order=range(1, len(done) + 1)), pd.DataFrame(fresh_rows), rest], ignore_index=True)
    out[q.columns].to_csv(QUEUE, index=False)
    pd.DataFrame(redo_rows)[q.columns].to_csv(RERATE, index=False)
    print(f"blind batch: {len(fresh_rows)} random + {len(redo_rows)} re-rates, after the {len(done)} answered")
    return 0


def build(rebuild: bool, cards: bool = False) -> int:
    if QUEUE.exists() and not rebuild:
        print(f"{QUEUE} already exists; --rebuild to draw a new one")
        return 1
    every = pd.read_csv(SPOTS / "spots.csv", keep_default_na=False)
    t = spots()
    # Spots already answered stay at the front, as they were drawn (pick and chance from
    # the old queue), and are not drawn again.
    old = pd.read_csv(QUEUE, keep_default_na=False).set_index("spot") if QUEUE.exists() else pd.DataFrame()
    moved = moves()
    old = old.rename(index=lambda s: moved.get(s, s)) if len(old) else old
    old = old[~old.index.duplicated(keep="last")] if len(old) else old
    answered = [s for s in labels().spot if s in set(every.id)]
    first = card_rows(every, set(answered), random.Random(SEED + 18)) if cards else []
    answered += [i for _, _, i in first]
    fine = t[(t.suspect == "") & ~t.id.isin(answered)].sort_values(["score", "id"], ascending=[False, True])
    sus = t[(t.suspect != "") & ~t.id.isin(answered)]
    answered = answered[:len(answered) - len(first)]
    blocks = SIZE // sum(BLOCK.values())
    want = {k: v * blocks for k, v in BLOCK.items()}
    rng = random.Random(SEED)

    # Each draw is split by data set (SHARE), so `p_pick` is the chance within the spot's
    # own data set and draw: a stratified sample, weighted back by 1 / p_pick.
    drawn: dict[str, list] = {"top": [], "explore": [], "suspect": []}
    chance: dict = {}
    for c, share in SHARE.items():
        mine = fine[fine.corpus == c]
        top, per = [], {}
        for r in mine.itertuples():
            if len(top) == round(want["top"] * share):
                break
            if per.get(r.recording, 0) < PER_RECORDING:
                top.append(r.id)
                per[r.recording] = per.get(r.recording, 0) + 1
        below = sorted(set(mine.id) - set(top))
        explore = rng.sample(below, min(round(want["explore"] * share), len(below)))
        held = sorted(sus[sus.corpus == c].id)
        check = rng.sample(held, min(round(want["suspect"] * share), len(held)))
        chance[c] = {"top": 1.0, "explore": len(explore) / max(1, len(below)),
                     "suspect": len(check) / max(1, len(held)), "below": len(below), "held": len(held)}
        # Interleave the data sets: each spot's place is its rank within its own data set
        # over that data set's count, so every stretch of the queue keeps the shares.
        for pick, ids in (("top", top), ("explore", explore), ("suspect", check)):
            drawn[pick] += [((k + 0.5) / len(ids), c, i) for k, i in enumerate(ids)]
    for pick in drawn:
        drawn[pick] = [(c, i) for _, c, i in sorted(drawn[pick])]

    rows = [(old.at[s, "pick"] if s in old.index else "earlier",
             float(old.at[s, "p_pick"]) if s in old.index else 1.0, s) for s in answered]
    rows += first
    for b in range(blocks):
        block = [(pick, round(chance[c][pick], 5), i) for pick in BLOCK
                 for c, i in drawn[pick][b * len(drawn[pick]) // blocks:(b + 1) * len(drawn[pick]) // blocks]]
        rng.shuffle(block)
        rows += block
    by_id = every.set_index("id")
    out = pd.DataFrame([{"order": k + 1, "spot": i, "pick": pick, "p_pick": p,
                         "score": by_id.at[i, "score"], "corpus": by_id.at[i, "corpus"],
                         "recording": by_id.at[i, "recording"], "start": by_id.at[i, "start"],
                         "end": by_id.at[i, "end"]} for k, (pick, p, i) in enumerate(rows)])
    OUT.mkdir(parents=True, exist_ok=True)
    out.to_csv(QUEUE, index=False)
    print(f"queue of {len(out)} ({len(answered)} already answered, kept first): "
          + ", ".join(f"{k} {v}" for k, v in out.pick.value_counts().items()))
    for c, ch in chance.items():
        print(f"  {c}: explore chance {ch['explore']:.3f} of {ch['below']} below its top, "
              f"suspect {ch['suspect']:.3f} of {ch['held']}")
    print(out.groupby(["pick", "corpus"]).size().unstack(fill_value=0).to_string())
    print(out.corpus.value_counts(normalize=True).round(3).to_string())
    return 0


def now() -> str:
    """UTC, as the admin page writes it, so answers from both places sort together."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def moves() -> dict[str, str]:
    """Old spot id -> the spot that holds it now, following a chain of rebuilds
    (written by build_spots.record_moves())."""
    if not MOVES.exists():
        return {}
    t = pd.read_csv(MOVES, dtype=str, keep_default_na=False)
    step = dict(zip(t.old, t.new))
    out = {}
    for old, new in step.items():
        seen = {old}
        while new in step and new not in seen:
            seen.add(new)
            new = step[new]
        out[old] = new
    return out


def labels() -> pd.DataFrame:
    """The latest answer for each spot, wherever it was given (the laptop's page or the
    site), under the spot's current id. The answer as given is kept in `answered_as`."""
    if not LABELS.exists():
        return pd.DataFrame(columns=["spot", "label", "interest", "note", "at", "pick", "answered_as"])
    t = pd.read_csv(LABELS, dtype=str, keep_default_na=False)
    moved = moves()
    t["answered_as"] = t.spot
    t["spot"] = t.spot.map(lambda s: moved.get(s, s))
    # A blind re-rate is a measurement of how Noah's taste moved, not a new answer: it never
    # replaces the spot's answer here (rerates() has them).
    t = t[t.pick != RERATE_PICK]
    return t.sort_values("at", kind="stable").drop_duplicates("spot", keep="last")


def rerates() -> pd.DataFrame:
    """The latest blind re-rate of each spot (pick blind-rerate), under the spot's current id."""
    if not LABELS.exists():
        return pd.DataFrame(columns=["spot", "label", "interest", "note", "at", "pick"])
    t = pd.read_csv(LABELS, dtype=str, keep_default_na=False)
    moved = moves()
    t["spot"] = t.spot.map(lambda s: moved.get(s, s))
    t = t[t.pick == RERATE_PICK]
    return t.sort_values("at", kind="stable").drop_duplicates("spot", keep="last")


def save_label(spot: str, label: str, interest: str, note: str, pick: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    new = not LABELS.exists()
    with LABELS.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["spot", "label", "interest", "note", "at", "pick"])
        w.writerow([spot, label, interest, note.replace("\n", " ").strip(),
                    now(), pick])


def clip(spot: str, kind: str) -> Path | None:
    """The spot's clip, cut and levelled once, then served from CLIPS."""
    out = CLIPS / f"{spot}-{kind}.mp3"
    if out.exists():
        return out
    t = pd.read_csv(SPOTS / "spots.csv", keep_default_na=False).set_index("id")
    if spot not in t.index or kind not in PAD:
        return None
    s = t.loc[spot]
    audio = audio_files().get(s.corpus, {}).get(str(s.recording))
    if not audio:
        return None
    tmp = out.with_name(out.stem + ".part.mp3")
    clips.cut_clip(Path(audio), max(0.0, float(s.start) - PAD[kind]), float(s.end) + PAD[kind], tmp)
    clips.normalize_clip(tmp)
    tmp.replace(out)
    return out


def items() -> list[dict]:
    """The queue with what the page shows for each spot."""
    q = pd.read_csv(QUEUE, keep_default_na=False)
    t = pd.read_csv(SPOTS / "spots.csv", keep_default_na=False).set_index("id")
    details = json.loads((SPOTS / "details.json").read_text(encoding="utf-8"))
    # The blind re-rates join the queue at their own (fractional) places, as second rows for
    # spots already answered; they show as open until re-rated.
    if RERATE.exists():
        q = pd.concat([q, pd.read_csv(RERATE, keep_default_na=False)], ignore_index=True).sort_values("order", kind="stable")
    # A rebuild of the spots can give a queued spot a new id; follow it (22 Nov 2026).
    moved = moves()
    q["spot"] = [i if i in t.index else moved.get(i, i) for i in q.spot]
    done = labels().set_index("spot")
    again = rerates().set_index("spot")
    out = []
    for r in q.itertuples():
        if r.spot not in details or r.spot not in t.index:
            continue
        s = t.loc[r.spot]
        why = {k: float(s[k]) for k in SIGNALS if k in s and s[k] not in ("", 0, 0.0) and float(s[k]) != 0}
        ans = again if r.pick == RERATE_PICK else done
        out.append({"order": r.order, "spot": r.spot, "pick": r.pick, "corpus": s.corpus, "recording": s.recording,
                    "part": s.part, "start": float(s.start), "end": float(s.end), "score": float(s.score),
                    "distance": s.distance, "contradiction": s.contradiction, "why": why,
                    "suspect": s.suspect, **details[r.spot], "blind": r.pick in BLIND,
                    "label": ans.at[r.spot, "label"] if r.spot in ans.index else "",
                    "interest": ans.at[r.spot, "interest"] if r.spot in ans.index else "",
                    "note": ans.at[r.spot, "note"] if r.spot in ans.index else ""})
    return out


class Handler(explore_local.Handler):
    audio_by_corpus: dict = {}

    def do_GET(self):
        url = urlparse(self.path)
        if url.path in ("/", "/index.html"):
            body = PAGE.read_bytes()
            return self.reply(body, "text/html; charset=utf-8")
        if url.path == "/api/queue":
            return self.reply(json.dumps(items(), ensure_ascii=False).encode("utf-8"), "application/json")
        if url.path.startswith("/clip/"):
            spot, _, kind = unquote(url.path[len("/clip/"):]).removesuffix(".mp3").partition("/")
            path = clip(spot, kind)
            return self.send_file(path) if path else self.send_error(404, f"No clip for {spot}")
        return self.send_error(404)

    def do_POST(self):
        if urlparse(self.path).path != "/api/label":
            return self.send_error(404)
        got = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        interest, other = str(got.get("interest", "")), str(got.get("other", ""))
        if not got.get("spot") or not (interest in list("12345") or other in ("bug", "inaudible")):
            return self.send_error(400, "give an interest of 1-5, or bug, or inaudible")
        save_label(got["spot"], label_for(interest, other), "" if other else interest,
                   str(got.get("note", "")), str(got.get("pick", "")))
        return self.reply(b'{"ok":true}', "application/json")

    def reply(self, body: bytes, kind: str):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


_audio: dict = {}


def audio_files() -> dict:
    """Each recording's audio on D:/, by data set (the explorer's local-audio.json)."""
    if not _audio:
        _audio.update({c: json.loads((CAPSTONE / "explorer" / c / "local-audio.json").read_text(encoding="utf-8"))
                       for c in ("scotus", "edacc", "coraal")})
    return _audio


def export() -> int:
    """For the admin page (15 Nov, Noah: screen on the live site): cut and level every
    queue spot's two clips into CLIPS (tools/build_public.py copies them to
    public/clips/screen/), and write SCREENING for upload from admin.html. SCREENING names
    the engines and holds the judges' verdicts, so it never goes into public/."""
    got = items()
    missing = 0
    for it in got:
        for kind in PAD:
            if clip(it["spot"], kind) is None:
                missing += 1
    keep = ["pick", "corpus", "recording", "part", "start", "end", "score", "distance", "contradiction", "why",
            "suspect", "rows", "texts", "reveal"]
    out = {"items": {it["spot"]: {"order": int(it["order"]), "data": json.dumps({k: it[k] for k in keep}, ensure_ascii=False)}
                     for it in got},
           "answers": {r.spot: {"interest": r.interest, "label": r.label, "note": r.note, "at": r.at, "pick": r.pick}
                       for r in labels().itertuples()}}
    SCREENING.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(got)} spots, {len(out['answers'])} answers from this laptop -> {SCREENING} "
          f"({SCREENING.stat().st_size / 1e6:.1f} MB); clips in {CLIPS}" + (f"; {missing} clips could not be made" if missing else ""))
    print("Next: python tools/build_public.py, deploy, then upload screening.json on the admin page.")
    return 1 if missing else 0


def pull(path: Path | None) -> int:
    """Add the answers downloaded from the admin page ("Download my answers") to LABELS."""
    if path is None:
        found = sorted((Path.home() / "Downloads").glob("screening-answers-*.csv"), key=lambda q: q.stat().st_mtime)
        if not found:
            print("No screening-answers-*.csv in Downloads: press \"Download my answers\" on the admin page first.")
            return 1
        path = found[-1]
    new = pd.read_csv(path, dtype=str, keep_default_na=False)
    old = pd.read_csv(LABELS, dtype=str, keep_default_na=False) if LABELS.exists() else new.iloc[0:0]
    cols = ["spot", "label", "interest", "note", "at", "pick"]
    both = pd.concat([old[cols], new[cols]]).drop_duplicates()
    added = len(both) - len(old)
    OUT.mkdir(parents=True, exist_ok=True)
    both.sort_values("at", kind="stable").to_csv(LABELS, index=False)
    print(f"{path.name}: {len(new)} answers, {added} new -> {LABELS}")
    return 0


def serve(port: int, browser: bool) -> int:
    if not QUEUE.exists():
        print("No queue yet: run `python tools/screen_spots.py build` first.")
        return 1
    Handler.audio_by_corpus = audio_files()
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print(f"Screening page at {url} (Ctrl+C to stop)", flush=True)
    if browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


def summary() -> int:
    q = pd.read_csv(QUEUE, keep_default_na=False)
    got = q.merge(labels()[["spot", "label"]], on="spot", how="left").fillna({"label": ""})
    print(f"screened {(got.label != '').sum()} of {len(q)}")
    print(got[got.label != ""].groupby(["pick", "label"]).size().unstack(fill_value=0).to_string())
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=["build", "serve", "summary", "export", "pull", "test", "blind"])
    parser.add_argument("file", nargs="?", type=Path, help="pull: the downloaded CSV (default: newest in Downloads)")
    parser.add_argument("--rebuild", action="store_true", help="draw a new queue (labels are kept)")
    parser.add_argument("--cards", action="store_true",
                        help="build: the website's card candidates first (card_rows)")
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if args.action == "build":
        return build(args.rebuild, args.cards)
    if args.action == "test":
        return card_test()
    if args.action == "blind":
        return blind_batch()
    if args.action == "export":
        return export()
    if args.action == "pull":
        return pull(args.file)
    if args.action == "serve":
        return serve(args.port, not args.no_browser)
    return summary()


if __name__ == "__main__":
    raise SystemExit(main())
