"""Errors in overlapping speech: whose are they, the engine's or the reference's?

Noah, 10 Dec 2026: "... and the listening sample of overlap errors."

Seconds where two people talk at once have three to ten times the error rate
(condition_model.py). An "error" is only a difference from the reference, and transcribers
often leave crosstalk out, so some of these could be the reference's gaps and not the engine's
mistakes. Two ways to find out:

  --types   what can be counted without listening
            (findings/audio-conditions/overlap-error-types.csv):
            per data set and kind of second (one speaker / speaker change / overlap), the error
            rate split into substituted, deleted and inserted tokens. If the reference left the
            second voice out and the engines wrote it, the extra errors would be INSERTIONS; if
            the engines lost words the reference has, DELETIONS. Also: of the reference tokens
            at least one engine deleted, the share all four deleted (a word no engine heard;
            each token is counted once, over all its rows, and given one kind of second: see
            types()), and of inserted words, the share at least three engines inserted in the same second
            (a word probably said that the reference lacks).
  --sample  a listening sample (default 15 errors per data set, 60 in all): errors drawn at
            random, one per recording, from the four common engines' errors in overlap seconds.
            Cuts a clip (4 s before to 5 s after) from the 16 kHz copies, and writes a local
            page, D:/scotus-corpus/experiments/audio-conditions/full/overlap-listening/listen.html
            (not published anywhere, audio stays on D:), showing the reference and each engine's
            words for the clip with the drawn error marked. The page keeps the answers in the
            browser and has a button to download them as a CSV. The drawn errors (ids, times,
            the one token) are listed in findings/audio-conditions/overlap-sample.csv.
  --score FILE   count the downloaded answers (totals per data set only).

Run in the tables environment:
    D:\\audio-labels-env\\venvs\\tables\\Scripts\\python.exe tools/audio_conditions/overlap_listening.py --types
"""
from __future__ import annotations

import argparse
import html
import sys
import wave
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from master_tables import MASTER  # noqa: E402

FULL = MASTER.parent
FINDINGS = Path(__file__).resolve().parents[2] / "findings" / "audio-conditions"
OUT = FULL / "overlap-listening"
COMMON = ["Whisper", "Qwen3", "Parakeet", "Nemotron"]
BEFORE, AFTER = 4.0, 5.0
SEED = 20261210
ANSWERS = ["ref", "hyp", "both", "neither", "unclear"]


def kinds() -> pd.DataFrame:
    """Each second's kind: one speaker / speaker change / overlap (overlap wins)."""
    s = pd.read_parquet(MASTER / "seconds.parquet",
                        columns=["corpus", "recording", "second", "lab_speakers_overlap", "n_speaker_changes"])
    s["second"] = s["second"].astype("int64")
    s["kind"] = np.where(s["lab_speakers_overlap"] >= 0.5, "overlap",
                         np.where(s["n_speaker_changes"] > 0, "speaker change", "one speaker"))
    return s[["corpus", "recording", "second", "kind"]]


def words(columns: list[str]) -> pd.DataFrame:
    import pyarrow.compute as pc  # noqa: PLC0415
    import pyarrow.dataset as ds  # noqa: PLC0415
    w = ds.dataset(MASTER / "words.parquet").to_table(
        columns=columns, filter=pc.field("engine").isin(COMMON)).to_pandas()
    w = w.dropna(subset=["start"])
    w["second"] = np.floor(w["start"]).astype("int64")
    return w


def types() -> None:
    w = words(["corpus", "recording", "engine", "op", "ref_i", "hyp", "start"])
    w = w.merge(kinds()[["recording", "second", "kind"]], on=["recording", "second"], how="left")
    w["kind"] = w["kind"].fillna("one speaker")
    # A deleted reference token has no time of its own in an engine's output: each engine's row
    # carries its own estimate, so one token's four rows often fall in different seconds and
    # kinds. Counting the engines inside one kind (as this did until 11 Dec 2026) split such a
    # token up and understated "deleted by all four" by about half. So: count the engines that
    # deleted each token over ALL its rows, and give the token one kind, the kind of its
    # earliest time among the engines that wrote something for it (correct or substituted, the
    # engine's own time), or, where no engine did, of its earliest estimated time.
    ref = w[w["op"] != "I"]
    deleters = ref[ref["op"] == "D"].groupby(["recording", "ref_i"], observed=True)["engine"].nunique().rename("deleters")
    order = ref.assign(estimated=ref["op"] == "D").sort_values(["estimated", "start"])
    token = order.drop_duplicates(["recording", "ref_i"])[["corpus", "recording", "ref_i", "kind"]]
    token = token.merge(deleters.reset_index(), on=["recording", "ref_i"])
    rows = []
    for (corpus, kind), g in w.groupby(["corpus", "kind"], observed=True):
        n = int((g["op"] != "I").sum())
        c = g["op"].value_counts()
        row = {"corpus": corpus, "kind": kind, "ref_tokens": n}
        for op, name in zip("SDI", ["substituted", "deleted", "inserted"]):
            row[f"{name}_pct"] = round(100 * c.get(op, 0) / n, 2)
        row["wer_pct"] = round(100 * (len(g) - c.get("C", 0)) / n, 2)
        # reference tokens some engine deleted: how many engines deleted each
        d = token[(token["corpus"] == corpus) & (token["kind"] == kind)]["deleters"]
        row["deleted_ref_tokens"] = int(len(d))
        row["deleted_by_all_4_pct"] = round(100 * (d == 4).mean(), 1) if len(d) else None
        # inserted words: how many engines inserted the same word in the same second
        i = g[g["op"] == "I"].groupby(["recording", "second", "hyp"], observed=True)["engine"].nunique()
        row["inserted_words"] = int(len(i))
        row["inserted_by_3_or_4_pct"] = round(100 * (i >= 3).mean(), 1) if len(i) else None
        rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv(FINDINGS / "overlap-error-types.csv", index=False)
    pd.set_option("display.width", 220)
    print(out.to_string(index=False))


def draw(per_corpus: int) -> pd.DataFrame:
    w = words(["corpus", "recording", "engine", "op", "ref_i", "ref", "hyp", "start"])
    k = kinds()
    w = w.merge(k[k["kind"] == "overlap"][["recording", "second"]], on=["recording", "second"])
    err = w[w["op"] != "C"].sort_values(["corpus", "recording", "engine", "start", "ref_i"]).reset_index(drop=True)
    rng = np.random.default_rng(SEED)
    picks = []
    for corpus, g in err.groupby("corpus", observed=True):
        g = g.iloc[rng.permutation(len(g))].drop_duplicates("recording").head(per_corpus)
        picks.append(g)
    return pd.concat(picks, ignore_index=True)


def cut(file: str, a: float, b: float, name: str) -> None:
    with wave.open(str(FULL / "audio" / f"{file}_16k.wav"), "rb") as src:
        rate = src.getframerate()
        src.setpos(max(0, int(a * rate)))
        frames = src.readframes(int((b - max(0.0, a)) * rate))
        with wave.open(str(OUT / "clips" / name), "wb") as dst:
            dst.setnchannels(src.getnchannels())
            dst.setsampwidth(src.getsampwidth())
            dst.setframerate(rate)
            dst.writeframes(frames)


def line(tokens: pd.DataFrame, picked: tuple | None, clip_start: float) -> str:
    """One engine's words in the clip: correct plain, substitution as ref->hyp, deletion struck
    through, insertion in [+ ]. The drawn error gets a yellow background. Every token carries
    its time into the clip (data-t), so the page can light it up as the clip plays."""
    out = []
    for r in tokens.itertuples():
        mark = " pick" if picked == (r.op, r.ref_i, round(r.start, 3)) else ""
        ref, hyp = html.escape(str(r.ref or "")), html.escape(str(r.hyp or ""))
        if r.op == "C":
            body = ref
        elif r.op == "S":
            body = f"<s>{ref}</s>&rarr;<b>{hyp}</b>"
        elif r.op == "D":
            body = f"<s>{ref}</s>"
        else:
            body = f"<b>[+{hyp}]</b>"
        out.append(f"<span class='w{mark}' data-t='{r.start - clip_start:.2f}'>{body}</span>")
    return " ".join(out)


def in_order(g: pd.DataFrame) -> pd.DataFrame:
    """One engine's rows in the order of the transcript, not of the clock. Reference tokens go
    by their position in the reference (ref_i). A deleted token has only an estimated time, so
    sorting by time scrambled the reference wherever an engine dropped several words (the first
    version of the page did that). An inserted token has no position; it goes after the last
    token the engine wrote before it."""
    g = g.sort_values(["start", "ref_i"]).copy()
    written = g["ref_i"].where(g["op"].isin(["C", "S"]))
    g["place"] = np.where(g["op"] == "I", written.ffill().fillna(g["ref_i"].where(g["ref_i"] >= 0).min() - 1),
                          g["ref_i"])
    g["after"] = (g["op"] == "I").astype(int)
    return g.sort_values(["place", "after", "start"], kind="stable")


def choices(number: int, op: str, ref: str, hyp: str) -> str:
    """The answers, naming the drawn word. Values: ref (the reference's word is what was said),
    hyp (the engine's is), both, neither, unclear."""
    ref, hyp = html.escape(str(ref)), html.escape(str(hyp))
    if op == "D":
        options = [("ref", f"I hear <b>{ref}</b> said (the engine missed it)"),
                   ("hyp", f"I do not hear <b>{ref}</b> (the reference has a word that was not said)"),
                   ("both", f"<b>{ref}</b> is said, but by a second voice under the main speaker"),
                   ("unclear", "cannot tell")]
    elif op == "I":
        options = [("hyp", f"I hear <b>{hyp}</b> said (the reference left it out)"),
                   ("ref", f"I do not hear <b>{hyp}</b> (the engine made it up or misheard)"),
                   ("both", f"<b>{hyp}</b> is said, but by a second voice under the main speaker"),
                   ("unclear", "cannot tell")]
    else:
        options = [("ref", f"I hear <b>{ref}</b> (the reference is right)"),
                   ("hyp", f"I hear <b>{hyp}</b> (the engine is right)"),
                   ("both", f"both are said, by different voices"),
                   ("neither", "I hear something else"),
                   ("unclear", "cannot tell")]
    return "".join(f"<label><input type='radio' name='q{number}' value='{v}'> {text}</label>" for v, text in options)


def sample(per_corpus: int) -> None:
    import pyarrow.compute as pc  # noqa: PLC0415
    import pyarrow.dataset as ds  # noqa: PLC0415
    (OUT / "clips").mkdir(parents=True, exist_ok=True)
    picks = draw(per_corpus)
    files = pd.read_csv(FULL / "list.csv", dtype={"recording": str, "file": str}).set_index("recording")["file"]
    data = ds.dataset(MASTER / "words.parquet")
    blocks, listing = [], []
    order = np.random.default_rng(SEED + 1).permutation(len(picks))
    for number, idx in enumerate(order, 1):
        p = picks.iloc[idx]
        a, b = max(0.0, p["start"] - BEFORE), p["start"] + AFTER
        clip = f"{number:02d}.wav"
        cut(files[p["recording"]], a, b, clip)
        t = data.to_table(filter=(pc.field("recording") == p["recording"]) & pc.field("engine").isin(COMMON)
                          & (pc.field("start") >= a) & (pc.field("start") < b)).to_pandas()
        t = t.sort_values(["engine", "start", "ref_i"])
        ref = t[(t["engine"] == p["engine"]) & (t["op"] != "I")].sort_values("ref_i")
        ref_line, last = [], None
        for r in ref.itertuples():
            if r.speaker != last:
                ref_line.append(f"<i>[{html.escape(str(r.speaker))}]</i>")
                last = r.speaker
            ref_line.append(f"<span class='w' data-t='{r.start - a:.2f}'>{html.escape(str(r.ref))}</span>")
        rows = [f"<tr><th>reference</th><td>{' '.join(ref_line)}</td></tr>"]
        for engine in COMMON:
            g = in_order(t[t["engine"] == engine])
            picked = (p["op"], p["ref_i"], round(p["start"], 3)) if engine == p["engine"] else None
            rows.append(f"<tr><th>{engine}</th><td>{line(g, picked, a)}</td></tr>")
        what = {"S": f"wrote <b>{html.escape(str(p['hyp']))}</b> where the reference has <b>{html.escape(str(p['ref']))}</b>",
                "D": f"wrote nothing where the reference has <b>{html.escape(str(p['ref']))}</b>",
                "I": f"wrote <b>{html.escape(str(p['hyp']))}</b> where the reference has nothing"}[p["op"]]
        radios = choices(number, p["op"], p["ref"], p["hyp"])
        blocks.append(
            f"<section id='c{number}'><h2>{number}. {html.escape(p['corpus'])} {html.escape(p['recording'])}, "
            f"{p['start']:.1f} s</h2><audio controls preload='none' src='clips/{clip}'></audio>"
            f"<p>The drawn error (yellow, about {p['start'] - a:.0f} s into the clip): {p['engine']} {what}.</p>"
            f"<table>{''.join(rows)}</table><div class='q'>{radios}</div>"
            f"<div class='q'><label><input type='checkbox' name='o{number}'> I do NOT hear two people at once here</label>"
            f" <input type='text' name='n{number}' size='50' placeholder='note (optional)'></div></section>")
        listing.append({"clip": number, "corpus": p["corpus"], "recording": p["recording"], "engine": p["engine"],
                        "op": p["op"], "ref_i": int(p["ref_i"]), "ref": p["ref"], "hyp": p["hyp"],
                        "start": round(float(p["start"]), 2), "clip_start": round(a, 2), "clip_end": round(b, 2)})
    pd.DataFrame(listing).to_csv(FINDINGS / "overlap-sample.csv", index=False)
    script = """
const KEY='overlap-listening-v2', N=%d;
const saved=JSON.parse(localStorage.getItem(KEY)||'{}');
function store(){const a={};for(let i=1;i<=N;i++){const r=document.querySelector(`input[name=q${i}]:checked`);
 a[i]={answer:r?r.value:'',no_overlap:document.querySelector(`input[name=o${i}]`).checked,
 note:document.querySelector(`input[name=n${i}]`).value};}
 localStorage.setItem(KEY,JSON.stringify(a));
 document.getElementById('done').textContent=Object.values(a).filter(x=>x.answer).length+' of '+N+' answered';return a;}
for(const [i,v] of Object.entries(saved)){if(v.answer){const r=document.querySelector(`input[name=q${i}][value=${v.answer}]`);if(r)r.checked=true;}
 const o=document.querySelector(`input[name=o${i}]`);if(o)o.checked=!!v.no_overlap;
 const n=document.querySelector(`input[name=n${i}]`);if(n)n.value=v.note||'';}
document.addEventListener('change',store);store();
document.getElementById('save').onclick=()=>{const a=store();
 let csv='clip,answer,no_overlap,note\\n';for(let i=1;i<=N;i++)csv+=`${i},${a[i].answer},${a[i].no_overlap},"${a[i].note.replace(/"/g,'""')}"\\n`;
 const l=document.createElement('a');l.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));
 l.download='overlap-answers.csv';l.click();};
// light each line's current word as the clip plays
document.querySelectorAll('section').forEach(sec=>{const au=sec.querySelector('audio');
 const rows=[...sec.querySelectorAll('tr')].map(tr=>[...tr.querySelectorAll('.w')].map(w=>[parseFloat(w.dataset.t),w]));
 function tick(){const now=au.currentTime;rows.forEach(ws=>{let cur=null;
  ws.forEach(([s,w])=>{w.classList.remove('now');if(s<=now+0.05)cur=(cur&&cur[0]>s)?cur:[s,w];});
  if(cur&&now-cur[0]<1.5)cur[1].classList.add('now');});
  if(!au.paused&&!au.ended)requestAnimationFrame(tick);}
 au.addEventListener('play',()=>requestAnimationFrame(tick));au.addEventListener('seeked',tick);});
""" % len(listing)
    (OUT / "listen.html").write_text(
        "<!doctype html><meta charset='utf-8'><title>Overlap errors: whose are they?</title><style>"
        "body{font:15px system-ui;margin:2em auto;max-width:980px;line-height:1.5}section{border-top:2px solid #999;"
        "padding:1em 0}th{text-align:left;vertical-align:top;padding-right:1em;white-space:nowrap}"
        "td{padding:3px 0}.pick{background:#ffe45c}.now{outline:2px solid #1a73e8;border-radius:3px;background:#d6e6ff}.pick.now{background:#ffe45c}s{color:#a33}.q label{display:block;margin:2px 0}"
        "#bar{position:sticky;top:0;background:#fff;padding:8px 0;border-bottom:1px solid #ccc}</style>"
        "<h1>Overlap errors: whose are they?</h1>"
        f"<p>{len(listing)} errors drawn at random from seconds the audio labels mark as two people talking at "
        "once. Play the clip and listen for the one yellow word; the answers are only about that word. A blue "
        "box follows the words as the clip plays (times are the engines' own, so it can run a little early "
        "or late, and a struck word's time is an estimate). <s>Struck</s> words are the "
        "reference's; <b>bold</b> words are the engine's; [+word] is a word the engine added. The other "
        "engines' lines are there for comparison. Answers stay in this browser; press the button to "
        "download them, and tell Claude where the file is.</p>"
        "<div id='bar'><button id='save'>Download answers (CSV)</button> <span id='done'></span></div>"
        + "".join(blocks) + f"<script>{script}</script>", encoding="utf-8")
    print(pd.DataFrame(listing).groupby(["corpus", "op"]).size().unstack(fill_value=0).to_string())
    print(f"{len(listing)} clips -> {OUT / 'listen.html'}")


def score(path: str) -> None:
    a = pd.read_csv(path).merge(pd.read_csv(FINDINGS / "overlap-sample.csv"), on="clip")
    a = a[a["answer"].notna() & (a["answer"] != "")]
    t = a.groupby(["corpus", "answer"]).size().unstack(fill_value=0)
    # every kind of answer gets a column, also one nobody gave (the site's audio page reads them by name)
    t = t.reindex(columns=ANSWERS + [c for c in t.columns if c not in ANSWERS], fill_value=0)
    t.loc["all"] = t.sum()
    print(t.to_string())
    print("no overlap heard:", int(a["no_overlap"].astype(str).str.lower().eq("true").sum()), "of", len(a))
    t.to_csv(FINDINGS / "overlap-listening-totals.csv")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--types", action="store_true")
    parser.add_argument("--sample", action="store_true")
    parser.add_argument("--per-corpus", type=int, default=15)
    parser.add_argument("--score", metavar="FILE")
    args = parser.parse_args()
    if args.types:
        types()
    if args.sample:
        sample(args.per_corpus)
    if args.score:
        score(args.score)
    if not (args.types or args.sample or args.score):
        parser.print_help()


if __name__ == "__main__":
    main()
