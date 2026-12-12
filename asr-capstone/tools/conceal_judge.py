"""Do machines hide their errors better than people do? (Noah, 26 Nov 2026)

Hypothesis: a reader who sees only the transcript spots a human transcriber's error more often
than a speech engine's, because an engine writes what a language model finds likely (fluent,
plausible text) while a person's slip often looks like one (a non-word, broken grammar).

The spots are the error-meaning study's (tools/error_meaning.py, findings/error-meaning/):
places where one side stands alone against the rest and the change moves the meaning, with the
spots that cleaning sets aside (dialect, conventions, names, answer words, overlap) left out.
- record: the record alone against most engines; the record's word is taken as the error.
- engine: one engine alone against the record and most other engines; its word is the error.
Neither is proven wrong (tools/whose_error.py is the listening check), but a lone side against
the majority is far more often the one that is wrong.

The question. Claude reads a passage of about 80 words, the record's words around the spot with
the lone side's word in it, all in lower case without punctuation (the scoring's form, so the
court reporter's style gives nothing away), and is asked whether any words look like a
transcription mistake, and which. The same passage with the majority's word, the control, is
asked too: how often a correct passage is flagged at that place is the false-alarm rate. Claude
is told nothing about who wrote it, and hears nothing.

An error is spotted when the words Claude copies out overlap the disputed word or, for a missing
word, its neighbours. Hidden = not spotted. The test compares the hidden share, record against
engine, on each data set, with the controls' flag rate beside it.

    python tools/conceal_judge.py sample --per 50   # draw the spots and build the passages
    python tools/conceal_judge.py show 3            # print three questions; sends nothing
    python tools/conceal_judge.py run               # count and price; sends nothing
    python tools/conceal_judge.py run --send        # send (half-price batch) and wait; spends money
    python tools/conceal_judge.py report

A stopped run is collected, not sent again, the next time `run` is used. Writes
findings/concealment/.
"""
from __future__ import annotations

import os

os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

import argparse
import csv
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import context_judge  # noqa: E402  (look(): reading the API through a lost connection)
import judge_failures as jf  # noqa: E402  (the Claude API calls, batch prices and key handling)
import lineup  # noqa: E402

OUT = lineup.FINDINGS / "concealment"
SPOTS, ANSWERS, BATCH = OUT / "spots.csv", OUT / "answers.csv", OUT / "batch.json"
SOURCE = lineup.FINDINGS / "error-meaning" / "flagged.csv.gz"
MODEL = "claude-sonnet-5-5"
PROMPT = "1.0"
WIDE = 40               # record tokens either side of the spot
SEED = 698
LIMIT = 2.0             # dollars: `run --send` refuses a batch estimated above this without --over
FIELDS = ["id", "version", "answer", "words", "reason", "spotted", "stop", "tokens_in", "tokens_out",
          "model", "prompt", "at"]
SETTING = {"scotus": "an oral argument at the United States Supreme Court",
           "edacc": "a conversation in English between two people with different accents",
           "coraal": "a sociolinguistic interview with a speaker of African American Language",
           "earnings22": "a company's earnings call"}
SYSTEM = """You will read part of a transcript of a recording. It is shown in lower case without punctuation, and a new line marks a change of speaker. You cannot hear the recording.

Read it as someone who has only the transcript would. Does any word look like a transcription mistake: a word the speaker most likely did not say, or a word that seems to be missing? Spoken language is messy: people restart sentences, repeat themselves, speak informally or in dialect. That alone is not a mistake. Only point to a word if you think the transcript got it wrong.

Give a one-sentence reason. Then answer yes or no. If yes, copy the suspect words exactly as they appear (a word or two, with a neighbour if a word seems missing)."""
SCHEMA = {"type": "object",
          "properties": {"reason": {"type": "string"}, "answer": {"type": "string", "enum": ["yes", "no"]},
                         "words": {"type": "string"}},
          "required": ["reason", "answer", "words"]}


def now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


# ---------------------------------------------------------------- the spots

def draw(per: int) -> pd.DataFrame:
    """`per` spots per data set and side, meaning moved, not set aside by cleaning."""
    f = pd.read_csv(SOURCE, low_memory=False)
    f = f[(f["moved"] == True) & (f["any_reason"] == False)]  # noqa: E712  (NaN: not scored)
    f["side"] = np.where(f["source"] == "record", "record", "engine")
    rng = np.random.default_rng(SEED)
    out = []
    for (corpus, side), g in f.groupby(["corpus", "side"]):
        out.append(g.iloc[rng.permutation(len(g))[:per * 2]])   # spares, for spots that won't rebuild
    return pd.concat(out)


def plain(word: str) -> str:
    """A word as written, in lower case without punctuation (apostrophes and inner hyphens kept),
    so neither side's style shows."""
    return re.sub(r"^[^\w]+|[^\w]+$", "", re.sub(r"[^\w'\-]", "", word.lower()))


def passages(spots: pd.DataFrame, per: int) -> pd.DataFrame:
    """The wide passage of each spot, with the lone side's word and with the majority's. A gap
    spot (one side has a token the other lacks) sits before token pos, as in error_meaning."""
    rows = []
    jobs = {(j["corpus"], j["docket"]): j for c in spots["corpus"].unique() for j in lineup.recordings(c)}
    for (corpus, recording), g in spots.groupby(["corpus", "recording"]):
        job = jobs.get((corpus, str(recording)))
        if job is None:
            continue
        lined = lineup.load(job)
        transcript, ref_words, first, _ = lined[next(iter(lined))]
        tokens, rs = first.reference.tokens, first.reference.source_index
        turn = lineup.word_turns(transcript)                 # per record word as written
        n_words = len(ref_words)
        for r in g.itertuples():
            i = int(r.pos)
            wrong = "" if pd.isna(r.wrong) else str(r.wrong)
            right = "" if pd.isna(r.right) else str(r.right)
            lone = plain("" if pd.isna(r.lone_raw) else str(r.lone_raw))
            major = plain("" if pd.isna(r.majority_raw) else str(r.majority_raw))
            gap = (r.side == "record" and r.kind == "omitted") or (r.side == "engine" and r.kind == "added")
            if i >= len(tokens) or len(turn) != n_words:
                continue
            # The record's own token must still sit at pos (the line-up could have been rebuilt).
            mine = wrong if r.side == "record" else right
            if not gap and tokens[i] != mine:
                continue
            w = rs[i]
            if gap:
                # Between two written words, not inside one ("cannot" is two tokens).
                if i == 0 or rs[i - 1] == w:
                    continue
            elif sum(1 for t in range(max(0, i - 3), min(len(tokens), i + 4)) if rs[t] == w) != 1:
                continue                          # the token is part of a longer written word
            if (lone or major) == "" or (not gap and r.kind == "swap" and not (lone and major)):
                continue
            lo, hi = max(0, w - WIDE), min(n_words, w + (0 if gap else 1) + WIDE)
            left, after = list(range(lo, w)), list(range(w if gap else w + 1, hi))

            def text(word: str) -> tuple[str, list[int]]:
                """The passage, and the word positions that count as the error's place."""
                words, last = [], None
                for k in left:
                    if (x := plain(ref_words[k])):
                        words.append(("\n" if last is not None and turn[k] != last else "") + x)
                        last = turn[k]
                at = len(words)
                if word:
                    words.append(word)
                    marks = [at]
                else:
                    marks = [at - 1, at]          # a missing word: its neighbours
                for k in after:
                    if (x := plain(ref_words[k])):
                        words.append(("\n" if last is not None and turn[k] != last else "") + x)
                        last = turn[k]
                return " ".join(words).replace(" \n", "\n"), marks

            t_wrong, m_wrong = text(lone)
            t_right, m_right = text(major)
            rows.append({"corpus": corpus, "side": r.side, "source": r.source, "recording": recording,
                         "time": r.time, "pos": i, "kind": r.kind, "wrong": wrong, "right": right,
                         "distance": r.distance, "text_wrong": t_wrong, "marks_wrong": m_wrong,
                         "text_right": t_right, "marks_right": m_right})
    p = pd.DataFrame(rows)
    rng = np.random.default_rng(SEED + 1)
    keep = [i for _, g in p.groupby(["corpus", "side"]) for i in g.index[rng.permutation(len(g))[:per]]]
    p = p.loc[keep].sort_values(["corpus", "side", "recording", "pos"]).reset_index(drop=True)
    p.insert(0, "id", [f"c{k:05d}" for k in range(len(p))])
    return p


def sample(per: int) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    if SPOTS.exists():
        print(f"{SPOTS} exists: delete it to draw again (answers refer to its ids)")
        return 1
    p = passages(draw(per), per)
    p.to_csv(SPOTS, index=False, encoding="utf-8")
    print(p.groupby(["corpus", "side"]).size().unstack(fill_value=0).to_string())
    return 0


def use(which: str) -> None:
    """The pilot's set ("pilot": presumed errors) or the listening-confirmed one ("confirmed")."""
    global SPOTS, ANSWERS, BATCH
    if which == "confirmed":
        SPOTS, ANSWERS, BATCH = (OUT / "confirmed-spots.csv", OUT / "confirmed-answers.csv",
                                 OUT / "confirmed-batch.json")


def confirmed() -> int:
    """Errors whose side Noah's listening settled (26 Nov 2026: the pilot's presumed record errors
    were often the engines' shared errors; findings/concealment/README.md). Only spots he has
    finished. A record error: he heard the record was wrong ("engines"). An engine error: he heard
    the other version was wrong ("record"). The passage is the 45 seconds he read for his second
    answer (Qwen3's words, tools/spot_context.py), the blank and any [?] filled with one version."""
    import context_judge as cj
    import spot_context as sc
    import whose_error as we
    done = {i["item"] for i in we.items() if i["stage"] == "done"}
    a = we.answers().set_index("item")
    q = we.queue()
    texts = sc.load()
    rows = []
    for item in sorted(done):
        verdict = a.loc[item, "verdict"]
        if verdict not in ("record", "engines"):
            continue
        row = q.loc[item]
        v = {k: ("" if s == cj.NOTHING else s) for k, s in cj.versions(row).items()}
        side = "record" if verdict == "engines" else "engine"
        wrong, right = (v["record"], v["engines"]) if side == "record" else (v["engines"], v["record"])

        def text(fill: str) -> tuple[str, list[int]]:
            out, marks, blanks = [], [], 0
            for p in texts[item]["page"]:
                first = True
                for tok in p["text"].split():
                    if sc.BLANK in tok or sc.AGAIN in tok:
                        blanks += sc.BLANK in tok
                        fw = [plain(x) for x in fill.split() if plain(x)]
                        marks += list(range(len(out), len(out) + len(fw))) if fw else [len(out) - 1, len(out)]
                        words = fw
                    else:
                        words = [plain(tok)] if plain(tok) else []
                    for x in words:
                        out.append(("\n" if first and out else "") + x)
                        first = False
            assert blanks == 1, (item, blanks)
            return " ".join(out).replace(" \n", "\n"), sorted(set(m for m in marks if m >= 0))

        t_wrong, m_wrong = text(wrong)
        t_right, m_right = text(right)
        rows.append({"id": f"k{item}", "item": item, "stratum": row.stratum, "corpus": row.corpus, "side": side,
                     "kind": "", "wrong": wrong, "right": right, "text_wrong": t_wrong, "marks_wrong": json.dumps(m_wrong),
                     "text_right": t_right, "marks_right": json.dumps(m_right)})
    p = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    p.to_csv(OUT / "confirmed-spots.csv", index=False, encoding="utf-8")
    print(p.groupby(["stratum", "side"]).size().unstack(fill_value=0).to_string())
    return 0


def spots() -> pd.DataFrame:
    p = pd.read_csv(SPOTS, keep_default_na=False, dtype={"recording": str})
    for c in ("marks_wrong", "marks_right"):
        p[c] = p[c].map(json.loads)
    return p


# ---------------------------------------------------------------- the questions

def questions() -> dict[str, dict]:
    """{custom id: question}. version w: the lone side's word; r: the majority's (the control)."""
    out = {}
    for r in spots().itertuples():
        for v in ("w", "r"):
            user = (f"The recording: {SETTING[r.corpus]}.\n\n<transcript>\n"
                    f"{r.text_wrong if v == 'w' else r.text_right}\n</transcript>")
            out[f"{r.id}-{v}"] = {"id": r.id, "version": v, "user": user}
    return out


def read_answers() -> pd.DataFrame:
    if not ANSWERS.exists():
        return pd.DataFrame(columns=FIELDS)
    a = pd.read_csv(ANSWERS, keep_default_na=False, dtype=str)
    return a[(a["model"] == MODEL) & (a["prompt"] == PROMPT)].drop_duplicates(["id", "version"], keep="last")


def left() -> dict[str, dict]:
    a = read_answers()
    done = set(a.loc[a["answer"].isin(["yes", "no"]), "id"] + "-" + a["version"])
    return {k: q for k, q in questions().items() if k not in done}


def price(todo: dict) -> float:
    """On the high side: 4 characters a token, the instructions, and a 120-token reply."""
    into, out_of = jf.BATCH_PRICES[MODEL]
    tokens = sum((len(SYSTEM) + len(q["user"])) / 4 + 60 for q in todo.values())
    cost = (tokens * into + len(todo) * 120 * out_of) / 1e6
    print(f"{len(todo)} questions, about {tokens / 1e6:.2f}M tokens to read: about ${cost:.2f}, {MODEL}, half-price batch")
    return cost


def spotted(words: str, text: str, marks: list[int]) -> bool:
    """The copied words overlap the error's place somewhere in the passage."""
    want = re.sub(r"[^\w' ]", " ", words.lower()).split()
    have = text.split()
    if not want:
        return False
    for s in range(len(have) - len(want) + 1):
        if have[s:s + len(want)] == want and any(s <= m < s + len(want) for m in marks):
            return True
    # One word copied with a slip of punctuation or form: any copied word at a marked place.
    return any(0 <= m < len(have) and have[m] in want for m in marks)


def body(user: str) -> dict:
    """No thinking: a quick read, as a reader would give it. Sonnet 5.5 refuses
    {"type": "disabled"} (26 Nov 2026, every request of the first send) and asks for
    "between_tools", which means no thinking before the answer."""
    b = jf.claude_body(MODEL, SYSTEM, user, SCHEMA, False)
    b["thinking"] = {"type": "between_tools"}
    return b


def send(todo: dict) -> None:
    requests = [{"custom_id": k, "params": body(q["user"])} for k, q in todo.items()]
    reply = json.loads(jf.claude_call(jf.CLAUDE_BATCHES, {"requests": requests}))
    BATCH.write_text(json.dumps({"id": reply["id"], "sent": now(), "requests": len(requests),
                                 "model": MODEL, "prompt": PROMPT, "collected": False}, indent=1), encoding="utf-8")
    print(f"sent {reply['id']}: {len(requests)} questions", flush=True)


def collect() -> None:
    state = json.loads(BATCH.read_text(encoding="utf-8"))
    while True:
        status = json.loads(context_judge.look(f"{jf.CLAUDE_BATCHES}/{state['id']}"))
        print(f"  {time.strftime('%H:%M')} {status['processing_status']} {status['request_counts']}", flush=True)
        if status["processing_status"] == "ended":
            break
        time.sleep(jf.BATCH_CHECK_SECONDS)
    lines = context_judge.look(status["results_url"]).splitlines()
    p = spots().set_index("id")
    new, bad = not ANSWERS.exists(), 0
    with ANSWERS.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        for line in lines:
            if not line.strip():
                continue
            got = json.loads(line)
            sid, v = got["custom_id"].rsplit("-", 1)
            answer, meta = None, {}
            if got["result"]["type"] == "succeeded":
                answer, meta = jf.read_claude(got["result"]["message"], False, 0)
            said = (answer or {}).get("answer", "")
            words = (answer or {}).get("words", "")
            bad += said not in ("yes", "no")
            row = p.loc[sid]
            hit = said == "yes" and spotted(words, row[f"text_{'wrong' if v == 'w' else 'right'}"],
                                            row[f"marks_{'wrong' if v == 'w' else 'right'}"])
            w.writerow({"id": sid, "version": v, "answer": said or "failed", "words": words.replace("\n", " "),
                        "reason": (answer or {}).get("reason", "").replace("\n", " "), "spotted": hit,
                        "stop": meta.get("done", got["result"]["type"]), "tokens_in": meta.get("tokens_in", 0),
                        "tokens_out": meta.get("tokens_out", 0), "model": state["model"], "prompt": state["prompt"],
                        "at": now()})
    state["collected"] = True
    BATCH.write_text(json.dumps(state, indent=1), encoding="utf-8")
    a = read_answers()
    into, out_of = jf.BATCH_PRICES[MODEL]
    cost = (a.tokens_in.astype(int).sum() * into + a.tokens_out.astype(int).sum() * out_of) / 1e6
    print(f"collected {state['requests']} answers, {bad} failed; ${cost:.2f} for all answers so far")


def run(go: bool, over: bool) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    if BATCH.exists() and not json.loads(BATCH.read_text(encoding="utf-8"))["collected"]:
        print("a batch already sent has not been collected: collecting it, sending nothing new")
        collect()
        return 0
    todo = left()
    if not todo:
        print("every question has an answer")
        return 0
    cost = price(todo)
    if not go:
        print("nothing sent: add --send to send these")
        return 0
    if cost > LIMIT and not over:
        print(f"estimated above ${LIMIT:.2f}: add --over to send anyway")
        return 1
    send(todo)
    collect()
    return 0


# ---------------------------------------------------------------- the result

def wilson(k: int, n: int) -> tuple[float, float]:
    if n == 0:
        return (np.nan, np.nan)
    z, p = 1.96, k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def report() -> int:
    a = read_answers()
    a = a[a["answer"].isin(["yes", "no"])]
    if a.empty:
        print("no answers yet")
        return 1
    p = spots()[["id", "corpus", "side", "kind"]]
    a = a.merge(p, on="id")
    a["spotted"] = a["spotted"] == "True"
    w, r = a[a.version == "w"], a[a.version == "r"]
    print(f"{w['id'].nunique()} errors and {r['id'].nunique()} controls answered; {MODEL}, prompt {PROMPT}\n")
    print("Hidden = the judge did not point at the error. False alarm = it pointed at the same place in the "
          "control, the correct passage. 95% ranges (Wilson).\n")
    print(f"{'data set':12} {'side':7} {'errors':>6} {'hidden':>8} {'range':>13} {'any flag':>9} {'false alarm':>12}")
    for corpus in ["scotus", "coraal", "edacc", "earnings22", None]:
        for side in ["record", "engine"]:
            g = w[(w.side == side) & ((w.corpus == corpus) if corpus else True)]
            c = r[(r.side == side) & ((r.corpus == corpus) if corpus else True)]
            if g.empty:
                continue
            hidden = (~g.spotted).sum()
            lo, hi = wilson(hidden, len(g))
            print(f"{corpus or 'all':12} {side:7} {len(g):6} {hidden / len(g):8.0%} {lo:6.0%}-{hi:<6.0%} "
                  f"{(g.answer == 'yes').mean():9.0%} {c.spotted.mean():12.0%}")
    # Sensitivity d' = Phi^-1(hit) - Phi^-1(false alarm), per side (hypothesis-math.md).
    nd = NormalDist()
    print("\nSensitivity d' (0: can't tell an error from correct text; about 2: usually can):")
    for side in ["record", "engine"]:
        g, c = w[w.side == side], r[r.side == side]
        n = len(g)
        hit = (g.spotted.sum() + 0.5) / (n + 1)          # +0.5 / +1 keeps 0 and 1 finite
        fa = (c.spotted.sum() + 0.5) / (len(c) + 1)
        print(f"  {side:7} hits {g.spotted.mean():.0%}, false alarms {c.spotted.mean():.0%}, d' = {nd.inv_cdf(hit) - nd.inv_cdf(fa):.2f}")
    # The test: two-proportion z on the hidden share, one-sided (engine hides more).
    for corpus in ["scotus", "coraal", "edacc", "earnings22", None]:
        g = w[(w.corpus == corpus)] if corpus else w
        gr, ge = g[g.side == "record"], g[g.side == "engine"]
        k1, n1, k2, n2 = (~gr.spotted).sum(), len(gr), (~ge.spotted).sum(), len(ge)
        pp = (k1 + k2) / (n1 + n2)
        se = np.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
        z = (k2 / n2 - k1 / n1) / se if se else np.nan
        print(f"{'' if corpus else chr(10)}{corpus or 'all':12} engine hidden minus record hidden {k2 / n2 - k1 / n1:+6.1%}, "
              f"z = {z:5.2f}, one-sided p = {1 - nd.cdf(z):.4f}")
    print("(a pilot: exploratory; the full run is the test)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample")
    s.add_argument("--per", type=int, default=50)
    s = sub.add_parser("show")
    s.add_argument("n", type=int, nargs="?", default=2)
    r = sub.add_parser("run")
    r.add_argument("--send", action="store_true")
    r.add_argument("--over", action="store_true", help=f"send even if estimated above ${LIMIT:.2f}")
    sub.add_parser("report")
    sub.add_parser("confirmed", help="build the listening-confirmed set")
    ap.add_argument("--set", choices=["pilot", "confirmed"], default="pilot")
    args = ap.parse_args()
    use(args.set)
    if args.cmd == "confirmed":
        return confirmed()
    if args.cmd == "sample":
        return sample(args.per)
    if args.cmd == "show":
        qs = questions()
        p = spots().set_index("id")
        for sid in p.sample(args.n, random_state=SEED).index:
            row = p.loc[sid]
            print(f"\n===== {sid} {row.corpus} {row.side} {row.kind}: '{row.wrong}' for '{row.right}'\n{qs[sid + '-w']['user']}")
        print(f"\n===== instructions\n{SYSTEM}")
        return 0
    return run(args.send, args.over) if args.cmd == "run" else report()


if __name__ == "__main__":
    sys.exit(main())
