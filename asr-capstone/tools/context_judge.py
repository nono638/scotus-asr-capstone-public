"""How far does the surrounding text alone settle a disputed spot? (Noah, 24 Nov 2026)

Noah asked whether bigger LLMs will get better than people at using the whole context of what
was said. This asks an LLM about the 195 listening spots (tools/whose_error.py) and sets its
answers beside his.

For each spot it sees one engine's transcript with the disputed words blank, and the two
versions as A and B. It is not told which is the record's, and it hears nothing. It answers A,
B or cannot_tell, with a one-sentence reason. Each spot is asked with four amounts of text
(tools/spot_context.py): the page's longer clip (7 s each side), what Noah reads before his
second answer (45 s), 3 minutes, and the whole recording. Each is asked twice, A and B
swapped; two answers that don't agree count as cannot_tell.

`report` covers only spots Noah has finished, so running it never gives one away. Please don't
open answers.csv before the listening is done.

    python tools/context_judge.py show 3       # print three questions; sends nothing
    python tools/context_judge.py price        # an estimate of the cost; sends nothing
    python tools/context_judge.py run --send   # send them (half-price batch) and wait; spends money
    python tools/context_judge.py report

A stopped run is collected, not sent again, the next time `run` is used. Writes
findings/context-judge/.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import re
import sys
import time
import urllib.error
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import judge_failures as jf  # noqa: E402  (the Claude API calls, batch prices and key handling)
import spot_context  # noqa: E402
import whose_error  # noqa: E402

OUT = whose_error.CAPSTONE / "findings" / "context-judge"
ANSWERS, BATCH = OUT / "answers.csv", OUT / "batch.json"
MODEL = "claude-sonnet-5-5"
PROMPT = "1.0"
FIELDS = ["item", "size", "order", "answer", "verdict", "reason", "stop", "tokens_in", "tokens_out", "model", "prompt", "at"]
#: For the estimate only, on the high side: tokens per word of transcript, the rest of a
#: question, and a reply with its thinking.
TOKENS_PER_WORD, TOKENS_AROUND, TOKENS_REPLY = 1.6, 600, 350
NOTHING = "(nothing: no word here)"
SETTING = {"scotus": "an oral argument at the United States Supreme Court",
           "edacc": "a conversation in English between two people with different accents",
           "coraal": "a sociolinguistic interview with a speaker of African American English",
           "earnings22": "a company's earnings call"}
SYSTEM = """You will read part of a recording's transcript, made by speech recognition, so it has mistakes of its own. One spot is left blank, shown as ____. Two transcripts of that spot disagree; what each has there is given as A and B.

You cannot hear the recording. From the text alone, say which words the speaker most likely said at the blank. People misspeak, start over, hesitate and use dialect: choose what was said, not what would have been better to say. If the text does not point to one more than the other, answer cannot_tell.

[?], if it appears, marks another place where the same two versions disagree.

Give a one-sentence reason, then your answer."""
SCHEMA = {"type": "object", "properties": {"reason": {"type": "string"},
                                           "answer": {"type": "string", "enum": ["A", "B", "cannot_tell"]}},
          "required": ["reason", "answer"]}
VERDICTS = ["record", "engines", "cannot_tell"]


def versions(row) -> dict[str, str]:
    """The disputed words on each side. Capitals and closing punctuation would show which
    words were in the record's sentence, so they go, unless they are all that differs."""
    raw = {"record": " ".join(spot_context.parts(row.record_context)[1]),
           "engines": " ".join(spot_context.parts(row.engine_context)[1])}
    plain = {k: re.sub(r"^[^\w$]+|[^\w%]+$", "", v).lower() for k, v in raw.items()}
    use = plain if plain["record"] != plain["engines"] else raw
    return {k: v or NOTHING for k, v in use.items()}


def questions() -> dict[str, dict]:
    """{id: {item, size, order, user}}. order 0: A is the record's version; 1: B is."""
    texts, out = spot_context.load(), {}
    for item, row in whose_error.queue().sort_index().iterrows():
        v = versions(row)
        for size in spot_context.SIZES:
            for order in (0, 1):
                a, b = ("record", "engines") if order == 0 else ("engines", "record")
                user = (f"The recording: {SETTING[row.corpus]}.\n\n<transcript>\n{spot_context.text(texts[item][size])}\n"
                        f"</transcript>\n\nWhat was said at ____ ?\nA: {v[a]}\nB: {v[b]}")
                out[f"{item}-{size}-{order}"] = {"item": item, "size": size, "order": order, "user": user}
    return out


def read_answers() -> pd.DataFrame:
    if not ANSWERS.exists():
        return pd.DataFrame(columns=FIELDS)
    a = pd.read_csv(ANSWERS, keep_default_na=False, dtype=str)
    return a[(a["model"] == MODEL) & (a["prompt"] == PROMPT)].drop_duplicates(["item", "size", "order"], keep="last")


def left() -> dict[str, dict]:
    a = read_answers()
    a = a[a["verdict"].isin(VERDICTS)]      # a failed one is asked again
    done = set(a["item"] + "-" + a["size"] + "-" + a["order"])
    return {k: q for k, q in questions().items() if k not in done}


def price(todo: dict) -> float:
    into, out_of = jf.BATCH_PRICES[MODEL]
    total = 0.0
    for size in spot_context.SIZES:
        qs = [q for q in todo.values() if q["size"] == size]
        tokens = sum(len(q["user"].split()) * TOKENS_PER_WORD + TOKENS_AROUND for q in qs)
        cost = (tokens * into + len(qs) * TOKENS_REPLY * out_of) / 1e6
        total += cost
        print(f"  {size:8} {len(qs):5} questions, about {tokens / 1e6:5.2f}M tokens to read: ${cost:.2f}")
    print(f"  about ${total:.2f} in all, {MODEL}, half-price batch (an estimate, on the high side)")
    return total


def send(todo: dict) -> None:
    requests = [{"custom_id": k, "params": jf.claude_body(MODEL, SYSTEM, q["user"], SCHEMA, True)} for k, q in todo.items()]
    reply = json.loads(jf.claude_call(jf.CLAUDE_BATCHES, {"requests": requests}))
    BATCH.write_text(json.dumps({"id": reply["id"], "sent": whose_error.now(), "requests": len(requests),
                                 "model": MODEL, "prompt": PROMPT, "collected": False}, indent=1), encoding="utf-8")
    print(f"sent {reply['id']}: {len(requests)} questions", flush=True)


def look(url: str) -> str:
    """Read from the API, waiting out a lost connection (24 Nov 2026: one stopped the first
    run while it waited). For reading only: sending again could pay twice."""
    for _ in range(120):
        try:
            return jf.claude_call(url)
        except urllib.error.HTTPError:
            raise
        except (urllib.error.URLError, OSError) as e:
            print(f"  {time.strftime('%H:%M')} no connection ({e}); trying again", flush=True)
            time.sleep(jf.BATCH_CHECK_SECONDS)
    raise RuntimeError("no connection for two hours; run this again to collect")


def collect() -> None:
    state = json.loads(BATCH.read_text(encoding="utf-8"))
    while True:
        status = json.loads(look(f"{jf.CLAUDE_BATCHES}/{state['id']}"))
        print(f"  {time.strftime('%H:%M')} {status['processing_status']} {status['request_counts']}", flush=True)
        if status["processing_status"] == "ended":
            break
        time.sleep(jf.BATCH_CHECK_SECONDS)
    lines = look(status["results_url"]).splitlines()
    new, bad = not ANSWERS.exists(), 0
    with ANSWERS.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        for line in lines:
            if not line.strip():
                continue
            got = json.loads(line)
            item, size, order = got["custom_id"].rsplit("-", 2)
            answer, meta = None, {}
            if got["result"]["type"] == "succeeded":
                answer, meta = jf.read_claude(got["result"]["message"], True, 0)
            said = (answer or {}).get("answer", "")
            verdict = {"A": VERDICTS[int(order)], "B": VERDICTS[1 - int(order)], "cannot_tell": "cannot_tell"}.get(said, "failed")
            bad += verdict == "failed"
            w.writerow({"item": item, "size": size, "order": order, "answer": said, "verdict": verdict,
                        "reason": (answer or {}).get("reason", "").replace("\n", " "),
                        "stop": meta.get("done", got["result"]["type"]), "tokens_in": meta.get("tokens_in", 0),
                        "tokens_out": meta.get("tokens_out", 0), "model": state["model"], "prompt": state["prompt"],
                        "at": whose_error.now()})
    state["collected"] = True
    BATCH.write_text(json.dumps(state, indent=1), encoding="utf-8")
    a = read_answers()
    into, out_of = jf.BATCH_PRICES[MODEL]
    cost = (a.tokens_in.astype(int).sum() * into + a.tokens_out.astype(int).sum() * out_of) / 1e6
    print(f"collected {state['requests']} answers, {bad} failed; ${cost:.2f} for all answers so far")


def run(go: bool) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    if BATCH.exists() and not json.loads(BATCH.read_text(encoding="utf-8"))["collected"]:
        print("a batch already sent has not been collected: collecting it, sending nothing new")
        collect()
        return 0
    todo = left()
    if not todo:
        print("every question has an answer")
        return 0
    price(todo)
    if not go:
        print("nothing sent: add --send to send these")
        return 0
    send(todo)
    collect()
    return 0


def steady() -> pd.DataFrame:
    """One answer per spot and size: the two orders' answer where they agree, else cannot_tell."""
    a = read_answers()
    wide = a.pivot(index=["item", "size"], columns="order", values="verdict").dropna()
    wide = wide[wide.isin(VERDICTS).all(axis=1)]
    wide["llm"] = wide["0"].where(wide["0"] == wide["1"], "cannot_tell")
    wide["swayed"] = (wide["0"] != wide["1"])
    return wide.reset_index()[["item", "size", "llm", "swayed"]]


def noah() -> pd.DataFrame:
    """His answers on the spots he has finished: by ear, after the text, and whether the
    speaker misspoke. Old spots have only the first."""
    done = {i["item"] for i in whose_error.items() if i["stage"] == "done"}
    q = whose_error.queue().reset_index()[["item", "corpus", "stratum"]]
    a = whose_error.answers()[["item", "verdict"]].rename(columns={"verdict": "ear"})
    b = whose_error.second_answers()[["item", "verdict", "misspoke"]].rename(columns={"verdict": "text"})
    return q.merge(a, on="item").merge(b, on="item", how="left").fillna({"text": "", "misspoke": ""}).query("item in @done")


def table(rows: pd.DataFrame, against: str, title: str) -> None:
    """How the LLM's answers fall against one of Noah's, by amount of text."""
    print(f"\n{title}")
    for size in spot_context.SIZES:
        g = rows[rows["size"] == size]
        if len(g):
            same, none = (g.llm == g[against]).sum(), (g.llm == "cannot_tell").sum()
            print(f"  {size:8} {len(g):4} spots: same as Noah {same}, the other version {len(g) - same - none}, cannot tell {none}")


def report() -> int:
    got = steady()
    if got.empty:
        print("no answers yet")
        return 1
    n = noah().merge(got, on="item")
    sure = ("record", "engines")
    print(f"{n['item'].nunique()} finished spots; text alone, {MODEL}. 'Cannot tell' includes the pairs where "
          "swapping A and B changed the answer:")
    for size in spot_context.SIZES:
        g = n[n["size"] == size]
        print(f"  {size:8} {g.llm.value_counts().reindex(VERDICTS, fill_value=0).to_dict()}, swayed by the order {g.swayed.sum()}")
    ear = n[n.ear.isin(sure)]
    table(ear, "ear", "Where Noah was sure by ear:")
    for c in n.corpus.unique():
        table(ear[ear.corpus == c], "ear", f"  ... {whose_error.NAMES[c]}")
    table(ear[ear.ear == "engines"], "ear", "Where he was sure the record is wrong:")
    table(ear[ear.ear == "record"], "ear", "Where he was sure the record is right:")
    table(n[~n.ear.isin(sure) & n.text.isin(sure)], "text", "Where only the text settled it for Noah (against his second answer):")
    unsure = n[n.ear.isin(("ambiguous", "inaudible")) & ~n.text.isin(sure)]
    print(f"\nWhere Noah never settled it ({unsure['item'].nunique()} spots; old ones have no second answer):")
    for size in spot_context.SIZES:
        print(f"  {size:8} {unsure[unsure['size'] == size].llm.value_counts().reindex(VERDICTS, fill_value=0).to_dict()}")
    slips = n[n.misspoke == "yes"]
    table(slips, "text", f"Where Noah says the speaker misspoke ({slips['item'].nunique()} spots; "
                         "'the other version' is the LLM writing what was meant):")
    w = n[n["size"] == "whole"]
    last = w.text.where(w.text.isin(sure), w.ear)
    again = sorted(w[last.isin(sure) & w.llm.isin(sure) & (w.llm != last)]["item"])
    print(f"\nTo hear again (Noah and the LLM, with the whole recording, each chose and differ): {len(again)}: {' '.join(again)}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show")
    s.add_argument("n", type=int, nargs="?", default=2)
    sub.add_parser("price")
    r = sub.add_parser("run")
    r.add_argument("--send", action="store_true")
    sub.add_parser("report")
    args = ap.parse_args()
    if args.cmd == "show":
        # Only spots Noah has finished: printing one he hasn't would show him its text.
        done = sorted(noah()["item"])
        for k in random.Random(698).sample(done, min(args.n, len(done))):
            q = questions()[f"{k}-page-0"]
            print(f"\n===== {k}, page\n{q['user']}")
        print(f"\n===== instructions\n{SYSTEM}")
        return 0
    if args.cmd == "price":
        price(left())
        return 0
    return run(args.send) if args.cmd == "run" else report()


if __name__ == "__main__":
    sys.exit(main())
