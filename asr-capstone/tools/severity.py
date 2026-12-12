"""How serious are the errors? Two measures beside word error rate.

The plan, with every definition and cut-off, is in hypothesis-tests.md ("How serious are
the errors?", 4 Dec 2026) and the formulas are in hypothesis-math.md. Noah's idea; the
definitions, the sample and the check are Claude's.

The unit is one sentence of the reference as one engine wrote it (a "sentence pair"), as
tools/semantic_distance.py makes them.

  Measure 1, changed sentences: the engine wrote nothing, or the embedding distance is past
    the project's line (0.0917), or a negation differs and the NLI model says the two
    versions contradict (over 0.5). Nothing is fitted.
  Measure 2, the severity profile: a small model gives every sentence with an error a chance
    of sitting at each level of the judges' 0-4 scale, from factors that need no judge.

Steps, in order:

  python tools/severity.py build [corpus ...]   one table per data set: every sentence pair
                                                with its factors, and the passages
  python tools/severity.py passages             embeds each passage (a speaker turn, cut at
                                                sentence ends to 150 words at most)
  python tools/severity.py measure1             Measure 1 for everything
  python tools/severity.py sample               draws the sample for the judges, the
                                                controls and Noah's 100
  python tools/severity.py sample-more          a second draw: each data set x engine up to
                                                --per-cell sentences (sentences-v2), weights for both
  python tools/severity.py larger               both draws together once Sonnet has answered
                                                the second (judged-profile-v2.csv and two more)
  python tools/severity.py fit                  cross-validation on the explore half, then
                                                the chosen model fitted and frozen
  python tools/severity.py score                the frozen model on every sentence, and the
                                                check on the confirm part of the sample
  python tools/severity.py summary              the small tables the notebook reads
  python tools/severity.py levels               the judged sample described level by level
  python tools/severity.py context-sample       draws the sentences judged again with less and more context
  python tools/severity.py context               Sonnet's level with less and more context, once the answers are in
  python tools/severity.py minicheck            a fact-checking model's scores on the sample, against the levels
  python tools/severity.py own-family           plan 2: does the Qwen judge go easier on the Qwen3 engine?

The big tables are on D:/scotus-corpus/experiments/severity/ (not in git); the small ones
are in findings/severity/. The notebook (notebooks/error-severity.ipynb) reads only those.

`build` and `sample` import the line-up, which hides the graphics card from the process (as
semantic_distance.py does on purpose). `passages` does not import it, so it can use the card.
"""
from __future__ import annotations

import argparse
import bisect
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
CAPSTONE = TOOLS.parent
FINDINGS = CAPSTONE / "findings"
OUT = FINDINGS / "severity"
JUDGE = FINDINGS / "judge"
BIG = Path(r"D:\scotus-corpus\experiments\severity")
SEMANTIC = Path(r"D:\scotus-corpus\experiments\semantic")

CORPORA = ["scotus", "coraal", "edacc", "earnings22"]
CORPUS_NAME = {"scotus": "Supreme Court", "coraal": "CORAAL", "edacc": "EdAcc", "earnings22": "Earnings-22"}
MAIN = ["Qwen3", "Whisper", "Parakeet", "Nemotron"]
LINE = 0.0917          # the embedding line, from the November pilot; not refitted
CONTRADICTION = 0.5    # the NLI model's chance of a contradiction
PASSAGE_WORDS = 150
SEED, BOOT, FOLDS = 1201, 2000, 5
MODEL_ID, PROMPT = "google/embeddinggemma-300m", "STS"

#: The sample: sentence pairs drawn in each cell (data set x engine) and half, by group.
GROUPS = {"A": 22, "B": 15, "C": 25, "D": 32}
GROUP_NAME = {"A": "a contradiction, or a number on one side only",
              "B": "the engine left it out, wholly or mostly",
              "C": "past the embedding line",
              "D": "the rest"}
CONTROLS = 25          # per data set, sentence pairs with no error
NOAH = {"A": 6, "B": 6, "C": 6, "D": 7}   # per data set, from the confirm part
SAMPLE_NAME = "sentences-v1"
CONTEXT = 6            # raw words either side of the sentence in a case's context
PRONOUNS = {"i", "i'm", "i'll", "i've", "i'd"}


def halves() -> pd.DataFrame:
    return pd.read_csv(FINDINGS / "human-value" / "halves.csv", dtype=str)


def sentence_file(corpus: str) -> Path:
    return BIG / f"sentences-{corpus}.csv.gz"


def passage_file(corpus: str) -> Path:
    return BIG / f"passages-{corpus}.csv.gz"


def read_sentences(corpus: str, **kw) -> pd.DataFrame:
    return pd.read_csv(sentence_file(corpus), keep_default_na=False,
                       na_values={"distance": [""], "contradiction": [""], "passage_distance": [""]},
                       dtype={"recording": str, "reference": str, "engine_text": str}, **kw)


# ---------------------------------------------------------------- build

def looks_like_name(raw: str, first: bool) -> bool:
    """A capitalised word that does not start the sentence and is not "I"."""
    word = raw.strip("\"'([{-")
    return bool(word[:1].isupper()) and not first and word.lower().rstrip(".,;:?!") not in PRONOUNS


def all_capitals(words: list[str]) -> bool:
    """Whether a text is written in capitals throughout (EdAcc's reference is), so that a
    capital letter says nothing about names."""
    real = [w for w in words if len(w) > 1 and any(ch.isalpha() for ch in w)]
    return bool(real) and sum(w.isupper() for w in real) > 0.5 * len(real)


def candidates(corpus: str) -> dict:
    """What the failure searches found, as {(recording, engine): [(kind, start, end)]}."""
    out: dict = {}
    for kind in ("invented", "skips", "edits", "breakdown"):
        path = FINDINGS / "failures" / kind / "candidates.csv"
        rows = pd.read_csv(path, usecols=["corpus", "recording", "engine", "start", "end"],
                           dtype={"recording": str})
        for r in rows[rows.corpus == corpus].itertuples():
            out.setdefault((r.recording, r.engine), []).append((kind, float(r.start), float(r.end)))
    return out


def extras(job: dict, lined: dict, sd, is_content) -> tuple[list[dict], list[dict]]:
    """Per sentence pair, what the per-sentence file lacks; and the passage pairs.

    The walk is the same as semantic_distance.rows_for, so (engine, sentence) are its keys.
    """
    first = lined[next(iter(lined))]
    transcript, ref_words, alignment0, _ = first
    ref_tokens, rs = alignment0.reference.tokens, alignment0.reference.source_index
    turns = lineup.word_turns(transcript)
    sents = sd.sentences(ref_words, turns)
    passage_of, p, size, last_turn = [], -1, 0, None
    for w0, w1 in sents:
        if turns[w0] != last_turn or size + (w1 - w0) > PASSAGE_WORDS:
            p, size = p + 1, 0
        size, last_turn = size + (w1 - w0), turns[w0]
        passage_of.append(p)
    sentence_start = {w0 for w0, _ in sents}
    ref_names = not all_capitals(ref_words)
    rows, passages = [], []
    for name, (_, _, al, eng_words) in lined.items():
        hyp, hs = al.hypothesis.tokens, al.hypothesis.source_index
        eng_names = not all_capitals([w.text.strip() for w in eng_words])
        own = sd.owners(al)
        n_ref, n_hyp = len(ref_tokens), len(hyp)
        sub, dele, sub_c, del_c, name_r = (np.zeros(n_ref + 1, dtype=int) for _ in range(5))
        ins, ins_c, name_h = (np.zeros(n_hyp + 1, dtype=int) for _ in range(3))
        for c in al.chunks:
            if c.kind == "equal":
                continue
            for i in range(c.ref_start, c.ref_end):
                flag, content = (sub, sub_c) if c.kind == "substitute" else (dele, del_c)
                flag[i + 1] = 1
                content[i + 1] = is_content(ref_tokens[i])
                name_r[i + 1] = ref_names and looks_like_name(ref_words[rs[i]], rs[i] in sentence_start)
            for j in range(c.hyp_start, c.hyp_end):
                if c.kind == "insert":
                    ins[j + 1] = 1
                    ins_c[j + 1] = is_content(hyp[j])
                k = hs[j]
                before = eng_words[k - 1].text.strip() if k else "."
                name_h[j + 1] = eng_names and looks_like_name(eng_words[k].text.strip(),
                                                              before.endswith((".", "?", "!")))
        sub, dele, sub_c, del_c, name_r = (np.cumsum(a) for a in (sub, dele, sub_c, del_c, name_r))
        ins, ins_c, name_h = (np.cumsum(a) for a in (ins, ins_c, name_h))

        def engine_range(h0: int, h1: int) -> tuple[int, int]:
            """The engine's own words that tokens h0 to h1 came from. Up to and including
            the last token's word: several tokens can come from one written word."""
            if h0 >= h1:
                e0 = hs[h0] if h0 < len(hs) else len(eng_words)
                return e0, e0
            return hs[h0], hs[h1 - 1] + 1

        spans: dict = {}
        for n, (w0, w1) in enumerate(sents):
            t0, t1 = bisect.bisect_left(rs, w0), bisect.bisect_left(rs, w1)
            if t0 == t1:
                continue
            h0, h1 = bisect.bisect_left(own, t0), bisect.bisect_left(own, t1)
            e0, e1 = engine_range(h0, h1)
            rows.append({
                "engine": name, "sentence": n, "w0": w0, "w1": w1, "e0": e0, "e1": e1,
                "turn": turns[w0], "passage": passage_of[n],
                "n_sub": int(sub[t1] - sub[t0]), "n_del": int(dele[t1] - dele[t0]),
                "n_ins": int(ins[h1] - ins[h0]),
                "c_sub": int(sub_c[t1] - sub_c[t0]), "c_del": int(del_c[t1] - del_c[t0]),
                "c_ins": int(ins_c[h1] - ins_c[h0]),
                "name": bool(name_r[t1] - name_r[t0] or name_h[h1] - name_h[h0])})
            a = spans.setdefault(passage_of[n], [w0, w1, t0, t1])
            a[1], a[3] = w1, t1
        for p, (w0, w1, t0, t1) in spans.items():
            h0, h1 = bisect.bisect_left(own, t0), bisect.bisect_left(own, t1)
            r, h = ref_tokens[t0:t1], hyp[h0:h1]
            if sd.numbers(r) != sd.numbers(h):
                e0, e1 = engine_range(h0, h1)
                r, h = sd.texts(ref_words[w0:w1], [w.text for w in eng_words[e0:e1]])
            status = "same" if r == h else ("deleted" if not h else "compared")
            passages.append({"corpus": job["corpus"], "recording": job["docket"], "engine": name, "passage": p,
                             "ref_words": len(r), "status": status,
                             "reference": " ".join(r), "engine_text": " ".join(h)})
    return rows, passages


def build(corpora: list[str]) -> None:
    global lineup
    import find_skips
    import lineup
    import semantic_distance as sd
    BIG.mkdir(parents=True, exist_ok=True)
    half = halves().set_index(["corpus", "recording"]).half
    for corpus in corpora:
        found = candidates(corpus)
        started = time.monotonic()
        tables, passage_rows = [], []
        jobs = lineup.recordings(corpus)
        for k, job in enumerate(jobs, 1):
            docket = job["docket"]
            old = pd.read_csv(SEMANTIC / corpus / f"{docket}.csv.gz", keep_default_na=False,
                              na_values={"distance": [""], "contradiction": [""]},
                              dtype={"recording": str, "reference": str, "engine_text": str})
            rows, passages = extras(job, lineup.load(job), sd, find_skips.is_content)
            extra = pd.DataFrame(rows)
            table = old.merge(extra, on=["engine", "sentence"], how="left", validate="one_to_one")
            if len(extra) != len(old) or table.w0.isna().any():
                raise SystemExit(f"{corpus} {docket}: the per-sentence file has {len(old)} rows and the "
                                 f"line-up gives {len(extra)}. Refresh semantic_distance.py first.")
            for kind in ("invented", "skips", "edits", "breakdown"):
                table[f"f_{kind}"] = False
            for engine, g in table.groupby("engine", sort=False):
                starts = g.start.to_numpy()
                index = g.index.to_numpy()
                for kind, a, b in found.get((docket, engine), []):
                    lo = max(0, int(np.searchsorted(starts, a, "right")) - 1)
                    hi = max(lo, int(np.searchsorted(starts, b, "right")) - 1)
                    table.loc[index[lo:hi + 1], f"f_{kind}"] = True
            table["half"] = half.get((corpus, docket), "")
            tables.append(table)
            passage_rows += passages
            if k % 25 == 0 or k == len(jobs):
                print(f"{corpus} [{k}/{len(jobs)}] {(time.monotonic() - started) / 60:.1f} min", flush=True)
        whole = pd.concat(tables, ignore_index=True)
        for name in ("w0", "w1", "e0", "e1", "turn", "passage", "n_sub", "n_del", "n_ins", "c_sub", "c_del", "c_ins"):
            whole[name] = whole[name].astype(int)
        whole.to_csv(sentence_file(corpus), index=False, compression="gzip")
        pd.DataFrame(passage_rows).to_csv(passage_file(corpus), index=False, compression="gzip")
        print(f"{corpus}: {len(whole):,} sentence pairs, {len(passage_rows):,} passage pairs; "
              f"{(whole.status != 'same').sum():,} sentence pairs with an error", flush=True)


# ---------------------------------------------------------------- passages

def embed_passages(corpora: list[str], device: str, batch: int) -> None:
    """Distance between each passage and the engine's version of it, written into the
    passage file and joined onto the sentence table as `passage_distance`."""
    import torch
    from sentence_transformers import SentenceTransformer
    if device == "cuda" and not torch.cuda.is_available():
        raise SystemExit("No graphics card is visible to this process; use --device cpu.")
    model = SentenceTransformer(MODEL_ID, device=device)
    for corpus in corpora:
        started = time.monotonic()
        table = pd.read_csv(passage_file(corpus), keep_default_na=False, na_values={"distance": [""]},
                            dtype={"recording": str, "reference": str, "engine_text": str})
        table["distance"] = np.where(table.status == "same", 0.0, np.nan)
        todo = table[table.status == "compared"]
        texts = sorted(set(todo.reference) | set(todo.engine_text), key=len)
        print(f"{corpus}: {len(table):,} passage pairs, {len(todo):,} to compare, {len(texts):,} texts", flush=True)
        vectors = model.encode(texts, prompt_name=PROMPT, batch_size=batch, normalize_embeddings=True,
                               show_progress_bar=False)
        at = {t: i for i, t in enumerate(texts)}
        a = vectors[[at[t] for t in todo.reference]]
        b = vectors[[at[t] for t in todo.engine_text]]
        table.loc[todo.index, "distance"] = np.round(1 - np.einsum("ij,ij->i", a, b), 5)
        table.to_csv(passage_file(corpus), index=False, compression="gzip")
        sent = read_sentences(corpus)
        sent = sent.drop(columns=[c for c in ("passage_distance", "passage_status") if c in sent])
        key = table.rename(columns={"distance": "passage_distance", "status": "passage_status"})
        sent = sent.merge(key[["recording", "engine", "passage", "passage_distance", "passage_status"]],
                          on=["recording", "engine", "passage"], how="left", validate="many_to_one")
        sent.to_csv(sentence_file(corpus), index=False, compression="gzip")
        print(f"{corpus}: done in {(time.monotonic() - started) / 60:.1f} min", flush=True)


# ---------------------------------------------------------------- shared reading

def changed(table: pd.DataFrame) -> pd.Series:
    """Measure 1's rule for each sentence pair."""
    reversal = table.negation & (table.contradiction > CONTRADICTION)
    return (table.status == "deleted") | (table.distance > LINE) | reversal


def draws(n: int) -> np.ndarray:
    return np.random.default_rng(SEED).integers(0, n, size=(BOOT, n))


def span(values: np.ndarray) -> tuple[float, float]:
    low, high = np.nanpercentile(values, [2.5, 97.5])
    return float(low), float(high)


def recordings() -> pd.DataFrame:
    """Hours of audio and the word error rate's parts, per recording and engine."""
    rec = pd.read_csv(FINDINGS / "recordings.csv", dtype={"recording": str})
    rec["hours"] = rec.minutes / 60
    rec["word_errors"] = rec.substituted + rec.dropped + rec.added
    return rec[["corpus", "recording", "engine", "hours", "reference_words", "word_errors"]]


def pooled(rec: pd.DataFrame, top: str, bottom: str, scale: float = 1.0) -> tuple[float, float, float]:
    """A pooled ratio over recordings, with a 95% range from resampling recordings."""
    a, b = rec[top].to_numpy(dtype=float), rec[bottom].to_numpy(dtype=float)
    pick = draws(len(rec))
    low, high = span(scale * a[pick].sum(axis=1) / b[pick].sum(axis=1))
    return scale * a.sum() / b.sum(), low, high


# ---------------------------------------------------------------- measure 1

def measure1() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cols = ["corpus", "recording", "engine", "status", "short", "negation", "distance", "contradiction"]
    parts = []
    for corpus in CORPORA:
        t = read_sentences(corpus, usecols=cols)
        t["is_changed"] = changed(t)
        left_out = t.status == "deleted"
        counts = pd.DataFrame({
            "corpus": t.corpus, "recording": t.recording, "engine": t.engine,
            "sentences": ~t.short, "changed": t.is_changed & ~t.short, "left_out": left_out & ~t.short,
            "short_sentences": t.short, "short_changed": t.is_changed & t.short,
            "short_left_out": left_out & t.short})
        parts.append(counts.groupby(["corpus", "recording", "engine"], sort=False).sum().reset_index())
    rec = pd.concat(parts, ignore_index=True).merge(recordings(), on=["corpus", "recording", "engine"],
                                                    how="left", validate="one_to_one")
    if rec.hours.isna().any():
        raise SystemExit("Some recordings are missing from findings/recordings.csv.")
    rec["changed_per_100"] = 100 * rec.changed / rec.sentences
    rec["changed_per_hour"] = (rec.changed / rec.hours).round(2)
    rec["word_error_rate"] = (100 * rec.word_errors / rec.reference_words).round(3)
    rec.round(3).to_csv(OUT / "measure1-by-recording.csv", index=False)
    out = []
    for (corpus, engine), g in rec.groupby(["corpus", "engine"], sort=False):
        row = {"corpus": corpus, "engine": engine, "recordings": len(g), "sentences": int(g.sentences.sum()),
               "hours": round(g.hours.sum(), 1)}
        for name, top, bottom, scale in [
                ("word_error_rate", "word_errors", "reference_words", 100),
                ("changed_per_100", "changed", "sentences", 100),
                ("changed_per_hour", "changed", "hours", 1),
                ("left_out_per_100", "left_out", "sentences", 100),
                ("short_changed_per_100", "short_changed", "short_sentences", 100),
                ("short_changed_per_hour", "short_changed", "hours", 1)]:
            value, low, high = pooled(g, top, bottom, scale)
            row |= {name: value, f"{name}_lo": low, f"{name}_hi": high}
        row["short_sentences"] = int(g.short_sentences.sum())
        out.append(row)
    table = pd.DataFrame(out)
    table["order"] = table.corpus.map({c: i for i, c in enumerate(CORPORA)})
    table = table.sort_values(["order", "changed_per_100"]).drop(columns="order")
    table.round(3).to_csv(OUT / "measure1-by-engine.csv", index=False)
    pd.set_option("display.width", 220)
    print(table[["corpus", "engine", "recordings", "sentences", "word_error_rate", "changed_per_100",
                 "changed_per_hour", "left_out_per_100", "short_changed_per_100"]].round(2).to_string(index=False))


# ---------------------------------------------------------------- the sample

def group_of(table: pd.DataFrame) -> pd.Series:
    """A, B, C or D for each sentence pair with an error; a pair fitting several goes to
    the first of B (left out wholly or mostly), A, C."""
    left_out = (table.status == "deleted") | table.mostly_deleted
    a = (table.negation & (table.contradiction > CONTRADICTION)) | table.number
    c = table.distance > LINE
    return pd.Series(np.select([left_out, a, c], ["B", "A", "C"], "D"), index=table.index)


def case_rows(corpus: str, picked: pd.DataFrame) -> list[dict]:
    """The picked sentence pairs as rows of a judge case list (the columns of full-v1.csv)."""
    global lineup
    import lineup
    jobs = {j["docket"]: j for j in lineup.recordings(corpus)}
    out = []
    for docket, g in picked.groupby("recording", sort=False):
        lined = lineup.load(jobs[docket])
        ref_words = lined[next(iter(lined))][1]
        for r in g.itertuples():
            eng = [w.text.strip() for w in lined[r.engine][3]]
            w0, w1, e0, e1 = int(r.w0), int(r.w1), int(r.e0), int(r.e1)
            record, wrote = " ".join(ref_words[w0:w1]), " ".join(eng[e0:e1])
            kind = "skips" if r.status == "deleted" else "sentence"
            subkind = ("whole-sentence" if r.status == "deleted" else
                       "negation" if r.negation and r.contradiction > CONTRADICTION else
                       "number" if r.number else "")
            out.append({
                "case": r.case, "corpus": corpus, "part": r.part, "recording": docket, "engine": r.engine,
                "kind": kind, "subkind": subkind, "start": r.start, "end": r.end,
                "record": record, "engine_wrote": wrote,
                "record_context": " ".join([*ref_words[max(0, w0 - CONTEXT):w0], f"[{record}]",
                                            *ref_words[w1:w1 + CONTEXT]]),
                "engine_context": " ".join([*eng[max(0, e0 - CONTEXT):e0], f"[{wrote}]", *eng[e1:e1 + CONTEXT]]),
                "others_right": "", "evidence": "", "source": r.source, "interest": "", "clarity": "",
                "explanation": "", "expect": "same" if r.source == "control" else "", "not_counted": ""})
    return out


def sample() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cases_file, weights_file = JUDGE / f"{SAMPLE_NAME}.csv", OUT / "sample-weights.csv"
    if cases_file.exists():
        raise SystemExit(f"{cases_file} exists: the sample is drawn once and kept.")
    rng = np.random.default_rng(SEED)
    keep = ["corpus", "part", "recording", "engine", "sentence", "start", "end", "status", "mostly_deleted",
            "short", "negation", "number", "distance", "contradiction", "w0", "w1", "e0", "e1", "half"]
    picked, counts = [], []
    for corpus in CORPORA:
        t = read_sentences(corpus, usecols=keep)
        t = t[t.engine.isin(MAIN) & t.half.isin(["explore", "confirm"])]
        errors = t[t.status != "same"].copy()
        errors["group"] = group_of(errors)
        for engine in MAIN:
            for half in ("explore", "confirm"):
                cell = errors[(errors.engine == engine) & (errors.half == half)]
                spare = 0
                for group in "ABCD":        # D last, so it takes what the others could not fill
                    pool = cell[cell.group == group]
                    want = GROUPS[group] + (spare if group == "D" else 0)
                    n = min(want, len(pool))
                    spare += GROUPS[group] - n if group != "D" else 0
                    take = pool.loc[rng.choice(pool.index.to_numpy(), size=n, replace=False)] if n else pool
                    picked.append(take.assign(source="sample", pool=len(pool), drawn=n,
                                              weight=len(pool) / n if n else np.nan))
                    counts.append({"corpus": corpus, "engine": engine, "half": half, "group": group,
                                   "pool": len(pool), "drawn": n})
        same = t[t.status == "same"]
        take = same.loc[rng.choice(same.index.to_numpy(), size=CONTROLS, replace=False)]
        picked.append(take.assign(source="control", group="control", pool=len(same), drawn=CONTROLS, weight=np.nan))
    chosen = pd.concat(picked, ignore_index=True)
    chosen = chosen.loc[rng.permutation(len(chosen))].reset_index(drop=True)   # case ids in a random order
    chosen["case"] = [f"t{n:05d}" for n in range(1, len(chosen) + 1)]

    # Noah's 100: from the confirm part, a fixed number per data set and group, any engine.
    noah = []
    for corpus in CORPORA:
        for group, n in NOAH.items():
            pool = chosen[(chosen.corpus == corpus) & (chosen.half == "confirm") & (chosen.group == group)]
            noah += list(rng.choice(pool.case.to_numpy(), size=min(n, len(pool)), replace=False))
    chosen["noah"] = chosen.case.isin(noah)

    rows = []
    for corpus in CORPORA:
        rows += case_rows(corpus, chosen[chosen.corpus == corpus])
    cases = pd.DataFrame(rows).sort_values("case")
    cases.to_csv(cases_file, index=False)
    chosen[["case", "corpus", "part", "recording", "engine", "sentence", "half", "source", "group",
            "pool", "drawn", "weight", "noah"]].sort_values("case").to_csv(weights_file, index=False)
    pd.DataFrame(counts).to_csv(OUT / "sample-counts.csv", index=False)

    # Noah's sheet: the two texts, no engine name, no judge's answer, in a random order.
    sheet = cases[cases.case.isin(noah)].merge(chosen[["case"]], on="case")
    sheet = sheet.loc[rng.permutation(sheet.index.to_numpy())]
    pd.DataFrame({"number": range(1, len(sheet) + 1), "case": sheet.case.to_numpy(),
                  "data_set": sheet.corpus.map(CORPUS_NAME).to_numpy(),
                  "reference_in_context": sheet.record_context.to_numpy(),
                  "engine_in_context": sheet.engine_context.to_numpy(),
                  "severity_0_to_4": ""}).to_csv(OUT / "noah-100.csv", index=False)
    summary = pd.DataFrame(counts).groupby(["corpus", "group"])[["pool", "drawn"]].sum().unstack("group")
    print(summary.to_string())
    print(f"{len(cases):,} cases written to {cases_file.name} "
          f"({(chosen.source == 'sample').sum():,} sampled, {(chosen.source == 'control').sum()} controls); "
          f"{len(noah)} set aside for Noah in noah-100.csv")


def sample_more(per_cell: int) -> None:
    """A second draw for the judges (Noah, 10 Dec 2026: "do 1,000 for all four data sets"): more
    sentence pairs with an error from the same tables, cells, halves and groups as `sample`, never
    one already drawn, until each cell (data set x engine) has `per_cell`. The groups keep their
    shares (22:15:25:32). Two draws without replacement from one pool are one draw of the two
    sizes together, so every sentence's weight becomes pool / (drawn the first time + drawn now).
    Writes the new cases only (judge/sentences-v2.csv) and the weights of both draws together
    (sample-weights-v2.csv); the first sample's files are left as they are. No controls, none for Noah.

    The sentence tables are of 5 Dec 2026 and some Nemotron transcripts were repaired on 8 Dec. A drawn
    sentence whose words in today's transcripts are not the table's is "stale": it is left out of the
    case list, kept in the weights file with source "stale", and the rest of its group stand for it."""
    name = "sentences-v2"
    cases_file = JUDGE / f"{name}.csv"
    if cases_file.exists():
        raise SystemExit(f"{cases_file} exists: the sample is drawn once and kept.")
    rng = np.random.default_rng(SEED + 1)
    first = pd.read_csv(OUT / "sample-weights.csv")
    old = first[first.source == "sample"]
    per_half, base = per_cell // 2, sum(GROUPS.values())
    target = {g: round(n * per_half / base) for g, n in GROUPS.items()}
    target["D"] += per_half - sum(target.values())
    keep = ["corpus", "part", "recording", "engine", "sentence", "start", "end", "status", "mostly_deleted",
            "short", "negation", "number", "distance", "contradiction", "w0", "w1", "e0", "e1", "half",
            "reference", "engine_text"]
    picked, counts = [], []
    for corpus in CORPORA:
        t = read_sentences(corpus, usecols=keep)
        t = t[t.engine.isin(MAIN) & t.half.isin(["explore", "confirm"])]
        errors = t[t.status != "same"].copy()
        errors["group"] = group_of(errors)
        had = set(zip(old[old.corpus == corpus].recording, old[old.corpus == corpus].engine, old[old.corpus == corpus].sentence))
        errors["had"] = [k in had for k in zip(errors.recording, errors.engine, errors.sentence)]
        for engine in MAIN:
            for half in ("explore", "confirm"):
                cell = errors[(errors.engine == engine) & (errors.half == half)]
                was = old[(old.corpus == corpus) & (old.engine == engine) & (old.half == half)]
                spare = 0
                for group in "ABCD":        # D last, so it takes what the others could not fill
                    pool = cell[cell.group == group]
                    before = was[was.group == group]
                    if len(before) and int(before.pool.iloc[0]) != len(pool):
                        raise SystemExit(f"{corpus} {engine} {half} {group}: the pool was {int(before.pool.iloc[0])} "
                                         f"at the first draw and is {len(pool)} now; the sentence tables have changed.")
                    if int(pool.had.sum()) != len(before):
                        raise SystemExit(f"{corpus} {engine} {half} {group}: {len(before)} drawn before, {int(pool.had.sum())} found.")
                    rest = pool[~pool.had]
                    want = max(0, target[group] - len(before)) + (spare if group == "D" else 0)
                    n = min(want, len(rest))
                    spare += want - n if group != "D" else 0
                    take = rest.loc[rng.choice(rest.index.to_numpy(), size=n, replace=False)] if n else rest.iloc[:0]
                    picked.append(take.assign(source="sample", pool=len(pool)))
                    counts.append({"corpus": corpus, "engine": engine, "half": half, "group": group, "pool": len(pool),
                                   "drawn_first": len(before), "drawn_now": n})
    chosen = pd.concat(picked, ignore_index=True)
    chosen = chosen.loc[rng.permutation(len(chosen))].reset_index(drop=True)
    start = int(first.case.str[1:].astype(int).max()) + 1
    chosen["case"] = [f"t{n:05d}" for n in range(start, start + len(chosen))]
    chosen["noah"] = False

    rows = []
    for corpus in CORPORA:
        rows += case_rows(corpus, chosen[chosen.corpus == corpus])
    cases = pd.DataFrame(rows).sort_values("case")
    # Stale or not: the case's raw words, normalized as the tables' text was, must share at least
    # half their distinct tokens with the table's text (a sentence edge can move a token or two; a
    # transcript that was run again shares next to none).
    import semantic_distance
    table = chosen.set_index("case")
    table = table.assign(reference=table.reference.fillna(""), engine_text=table.engine_text.fillna(""))

    def shared(now: list[str], then: str) -> float:
        a, b = set(now), set(then.split())
        return len(a & b) / len(a | b) if a | b else 1.0

    overlap = []
    for r in cases.itertuples():
        ref_now, eng_now = semantic_distance.texts(r.record.split(), r.engine_wrote.split())
        overlap.append(min(shared(ref_now, table.reference[r.case]), shared(eng_now, table.engine_text[r.case])))
    cases["_overlap"] = overlap
    print("share of tokens the case and the table have in common, by engine (counts):")
    print(pd.crosstab(cases.engine, pd.cut(cases._overlap, [-0.01, 0.25, 0.5, 0.75, 0.99, 1.0])).to_string())
    fresh = list(cases._overlap >= 0.5)
    cases = cases.drop(columns="_overlap")
    stale = set(cases.case[[not ok for ok in fresh]])
    chosen.loc[chosen.case.isin(stale), "source"] = "stale"
    cases = cases[~cases.case.isin(stale)]
    cases.to_csv(cases_file, index=False)

    key = ["corpus", "engine", "half", "group"]
    c = pd.DataFrame(counts)
    c = c.merge(chosen[chosen.source == "stale"].groupby(key).size().rename("stale").reset_index(), on=key, how="left")
    c["stale"] = c.stale.fillna(0).astype(int)
    c["drawn"] = c.drawn_first + c.drawn_now - c.stale
    c["weight"] = (c.pool / c.drawn).where(c.drawn > 0)
    c.to_csv(OUT / "sample-counts-v2.csv", index=False)
    columns = ["case", "corpus", "part", "recording", "engine", "sentence", "half", "source", "group",
               "pool", "drawn", "weight", "noah"]
    again = first[first.source == "sample"].drop(columns=["drawn", "weight"]).merge(c[key + ["drawn", "weight"]], on=key)
    now = chosen.merge(c[key + ["drawn", "weight"]], on=key)
    both = pd.concat([again[columns].assign(draw=1), first[first.source != "sample"].assign(draw=1),
                      now[columns].assign(draw=2)]).sort_values("case")
    both.to_csv(OUT / "sample-weights-v2.csv", index=False)
    print(c.groupby(["corpus", "engine"])[["drawn_first", "drawn_now", "stale", "drawn"]].sum().to_string())
    by = chosen.assign(stale=chosen.source == "stale").groupby("engine").stale.agg(["sum", "size"])
    print("stale by engine (stale, drawn now):", by.to_dict("index"))
    print(f"{len(cases):,} new cases written to {cases_file.name} ({len(stale)} stale left out); with the first draw, "
          f"{int(c.drawn.sum()):,} sentence pairs with an error")


def larger() -> None:
    """Both draws together, Sonnet's answers (plan: hypothesis-tests.md, "A larger judged sample",
    10 Dec 2026). Writes judged-profile-v2.csv (the columns of judged-profile.csv, for the first
    draw alone and for both), judged-per-hour-v2.csv and engine-pairs-v2.csv (each pair of engines
    within a data set: the difference in serious share with its range). Ranges from resampling
    whole recordings, as everywhere. The first draw's own files are not touched."""
    drawn = pd.read_csv(OUT / "sample-weights-v2.csv", dtype={"recording": str})
    drawn = drawn[drawn.source == "sample"]
    first_weight = pd.read_csv(OUT / "sample-weights.csv").set_index("case").weight
    got = pd.concat([answers("sonnet"), answers("sonnet", "sentences-v2")])
    rows = drawn.merge(got, on="case", how="inner")
    rows["rec"] = pd.factorize(rows.corpus + "|" + rows.recording)[0]
    rows["serious"] = rows.severity >= 3
    rows["site"] = rows.serious & rows.meaning.isin(["changed", "opposite"])
    n_rec = rows.rec.max() + 1
    rng = np.random.default_rng(SEED)
    times = np.stack([np.bincount(rng.integers(0, n_rec, n_rec), minlength=n_rec) for _ in range(BOOT)])

    def share(g: pd.DataFrame, hit: np.ndarray, weight: np.ndarray) -> np.ndarray:
        """The weighted share, then every resample's (a recording drawn k times counts k times)."""
        m = np.vstack([np.ones(len(g)), times[:, g.rec.to_numpy()]])
        return (m * weight * hit).sum(axis=1) / (m * weight).sum(axis=1)

    def three(values: np.ndarray) -> tuple[float, float, float]:
        return (float(values[0]), *span(values[1:]))

    profile, cells = [], {}
    for which in ("first draw", "both draws"):
        have = rows[rows.draw == 1] if which == "first draw" else rows
        weight_of = (lambda g: first_weight[g.case].to_numpy()) if which == "first draw" else (lambda g: g.weight.to_numpy())
        groups = [("all", "all", have), *((c, "all", g) for c, g in have.groupby("corpus", sort=False)),
                  *((c, e, g) for (c, e), g in have.groupby(["corpus", "engine"], sort=False))]
        for corpus, engine, g in groups:
            w = weight_of(g)
            row = {"sample": which, "judge": "sonnet", "corpus": corpus, "engine": engine, "sentences": len(g),
                   "recordings": g.rec.nunique(), "serious_sentences_judged": int(g.serious.sum())}
            for k in (*LEVELS, "serious", "site"):
                hit = (g.serious if k == "serious" else g.site if k == "site" else g.severity == k).to_numpy()
                values = share(g, hit, w)
                if k == "serious" and which == "both draws" and engine != "all":
                    cells[(corpus, engine)] = values
                value, low, high = three(values)
                row |= {f"share_{k}": value, f"share_{k}_lo": low, f"share_{k}_hi": high}
            for name, flag in (("doubt_yes", g.reference_doubt == "yes"), ("doubt_yes_or_maybe", g.reference_doubt.isin(["yes", "maybe"]))):
                value, low, high = three(share(g, flag.to_numpy(), w))
                row |= {f"share_{name}": value, f"share_{name}_lo": low, f"share_{name}_hi": high}
            profile.append(row)
    profile = pd.DataFrame(profile)
    profile.round(4).to_csv(OUT / "judged-profile-v2.csv", index=False)

    # Per hour of audio: the share times the data set's error sentences per hour (judged-per-hour.csv).
    rate = pd.read_csv(OUT / "judged-per-hour.csv").set_index("corpus").error_sentences_per_hour
    hour = profile[profile.engine == "all"][["sample", "corpus", "sentences"]].copy()
    for k, name in (("serious", "severity 3 or 4"), ("site", "serious, the site's rule")):
        for end in ("", "_lo", "_hi"):
            hour[f"{name}, per hour{end.replace('_', ' ')}"] = (
                profile.loc[hour.index, f"share_{k}{end}"].to_numpy() * rate[hour.corpus].to_numpy())
    hour.round(4).to_csv(OUT / "judged-per-hour-v2.csv", index=False)

    # Each pair of engines within a data set: the difference in serious share on both draws, with
    # its range from the same resamples (so a recording both engines share moves them together).
    pairs = []
    for corpus in CORPORA:
        for i, a in enumerate(MAIN):
            for b in MAIN[i + 1:]:
                d = cells[(corpus, a)] - cells[(corpus, b)]
                low, high = span(d[1:])
                pairs.append({"corpus": corpus, "engine_a": a, "engine_b": b, "serious_a": cells[(corpus, a)][0],
                              "serious_b": cells[(corpus, b)][0], "difference": d[0], "lo": low, "hi": high,
                              "range_excludes_zero": bool(low > 0 or high < 0)})
    pairs = pd.DataFrame(pairs)
    pairs.round(4).to_csv(OUT / "engine-pairs-v2.csv", index=False)

    pd.set_option("display.width", 250)
    show = ["sample", "corpus", "engine", "sentences", "recordings", "serious_sentences_judged", "share_serious", "share_serious_lo", "share_serious_hi"]
    print(profile[show].round(4).to_string(index=False))
    print(hour.round(2).to_string(index=False))
    print(pairs.round(4).to_string(index=False))


# ---------------------------------------------------------------- the judges' answers

JUDGES = {"sonnet": "claude-sonnet-5-5", "qwen": "qwen3.8-27b"}
CHANGED_LABELS = {"changed", "opposite", "garbled"}


def answers(judge: str, sample_name: str = SAMPLE_NAME) -> pd.DataFrame:
    """The latest valid meaning answer per case: case, meaning, severity, reference_doubt."""
    path = JUDGE / f"answers-{JUDGES[judge]}-{sample_name}.csv"
    if not path.exists():
        return pd.DataFrame(columns=["case", "meaning", "severity", "reference_doubt"])
    rows = pd.read_csv(path, dtype=str, keep_default_na=False)
    rows = rows[(rows.ask == "meaning") & (rows.valid == "True")].drop_duplicates("case", keep="last")
    parsed = rows.answer.map(json.loads)
    return pd.DataFrame({"case": rows.case.to_numpy(),
                         "meaning": [a.get("meaning", "") for a in parsed],
                         "severity": [int(a["severity"]) for a in parsed],
                         "reference_doubt": [a.get("reference_doubt", "") for a in parsed]})


def sample_rows() -> pd.DataFrame:
    """The sampled sentence pairs with their factors and whatever the judges have answered."""
    drawn = pd.read_csv(OUT / "sample-weights.csv", dtype={"recording": str})
    parts = []
    for corpus in CORPORA:
        t = read_sentences(corpus)
        parts.append(drawn[drawn.corpus == corpus].merge(
            t, on=["corpus", "part", "recording", "engine", "sentence", "half"], how="left", validate="one_to_one"))
    rows = pd.concat(parts, ignore_index=True)
    for judge in JUDGES:
        a = answers(judge).rename(columns={"meaning": f"{judge}_meaning", "severity": f"{judge}_severity",
                                           "reference_doubt": f"{judge}_doubt"})
        rows = rows.merge(a, on="case", how="left")
    return rows


def old_cases(half: str) -> tuple[pd.DataFrame, dict]:
    """The searched-for cases Sonnet already judged, each attached to the sentence pair it
    sits in (the highest severity if a sentence has several), for one half's recordings."""
    cases = pd.read_csv(JUDGE / "full-v1.csv", dtype=str, keep_default_na=False)
    cases = cases[(cases.not_counted == "") & cases.engine.isin(MAIN)]
    cases = cases.merge(answers("sonnet", "full-v1"), on="case")
    in_half = halves()
    in_half = in_half[in_half.half == half]
    cases = cases.merge(in_half[["corpus", "recording"]], on=["corpus", "recording"])
    cases["start"] = cases.start.astype(float)
    parts, told = [], {"cases": len(cases), "no sentence": 0, "sentence has no error": 0}
    for corpus in CORPORA:
        t = read_sentences(corpus)
        t = t[t.engine.isin(MAIN) & (t.half == half)]
        index = {key: g for key, g in t.groupby(["recording", "engine"], sort=False)}
        for (recording, engine), g in cases[cases.corpus == corpus].groupby(["recording", "engine"], sort=False):
            s = index.get((recording, engine))
            if s is None:
                told["no sentence"] += len(g)
                continue
            at = np.searchsorted(s.start.to_numpy(), g.start.to_numpy(), "right") - 1
            hit = s.iloc[np.clip(at, 0, len(s) - 1)].copy()
            hit["severity"] = g.severity.to_numpy()
            hit["meaning"] = g.meaning.to_numpy()
            told["sentence has no error"] += int((hit.status == "same").sum())
            hit = hit[hit.status != "same"].sort_values("severity").drop_duplicates(["sentence"], keep="last")
            parts.append(hit)
    out = pd.concat(parts, ignore_index=True)
    told["sentences labelled"] = len(out)
    return out, told


# ---------------------------------------------------------------- measure 2: the factors

FACTORS = ["distance", "passage_distance", "negation", "contradiction", "number", "name",
           "n_sub", "n_del", "n_ins", "c_sub", "c_del", "c_ins", "ref_words",
           "left_out", "mostly_left_out", "short", "f_invented", "f_skips", "f_edits", "f_breakdown",
           "is_scotus", "is_coraal", "is_edacc", "is_earnings22"]
PLAIN = {"distance": "sentence distance", "passage_distance": "passage distance",
         "negation": "a negation on one side only", "contradiction": "chance of a contradiction",
         "number": "a number on one side only", "name": "a name differs",
         "n_sub": "words swapped", "n_del": "words missing", "n_ins": "words added",
         "c_sub": "content words swapped", "c_del": "content words missing", "c_ins": "content words added",
         "ref_words": "length of the sentence", "left_out": "the engine wrote nothing",
         "mostly_left_out": "under half the words written", "short": "a sentence of 1 to 3 words",
         "f_invented": "words over silence", "f_skips": "a silent skip", "f_edits": "a dialect edit",
         "f_breakdown": "a breakdown", "is_scotus": "Supreme Court", "is_coraal": "CORAAL",
         "is_edacc": "EdAcc", "is_earnings22": "Earnings-22"}
LEVELS = [0, 1, 2, 3, 4]
#: A judge still at work is left out of the tables until it has answered this many of the
#: sentences in question (Qwen takes a day or two; the same commands add it when it is done).
ENOUGH = 300
GRID = [("tree", {"max_depth": 3}), ("tree", {"max_depth": 4}),
        ("logistic", {"C": 0.1}), ("logistic", {"C": 1.0})]
TRAINING = ["sample", "sample and old cases"]


def factors(t: pd.DataFrame) -> pd.DataFrame:
    left_out = t.status == "deleted"
    X = pd.DataFrame({
        "distance": t.distance.where(~left_out, 1.0).fillna(1.0),
        "passage_distance": t.passage_distance.fillna(1.0),
        "negation": t.negation, "contradiction": t.contradiction.fillna(0.0),
        "number": t.number, "name": t.name,
        **{c: t[c] for c in ("n_sub", "n_del", "n_ins", "c_sub", "c_del", "c_ins", "ref_words")},
        "left_out": left_out, "mostly_left_out": t.mostly_deleted, "short": t.short,
        "f_invented": t.f_invented, "f_skips": t.f_skips, "f_edits": t.f_edits, "f_breakdown": t.f_breakdown,
        **{f"is_{c}": t.corpus == c for c in ("scotus", "coraal", "edacc", "earnings22")}})
    return X[FACTORS].astype(float)


def make(kind: str, setting: dict):
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.tree import DecisionTreeClassifier
    if kind == "tree":
        return DecisionTreeClassifier(min_samples_leaf=50, random_state=SEED, **setting)
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000, **setting))


def train(kind: str, setting: dict, X: np.ndarray, y: np.ndarray, w: np.ndarray):
    model = make(kind, setting)
    if kind == "tree":
        model.fit(X, y, sample_weight=w)
    else:
        model.fit(X, y, logisticregression__sample_weight=w)
    return model


def chances(model, X: np.ndarray) -> np.ndarray:
    """A chance for each of the five levels, also when a level was never seen in training."""
    seen = list(model.classes_ if hasattr(model, "classes_") else model[-1].classes_)
    p = np.zeros((len(X), len(LEVELS)))
    p[:, [LEVELS.index(int(k)) for k in seen]] = model.predict_proba(X)
    return p


def training_rows(use: str, mine: pd.DataFrame, old: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Factors, severities and weights. The sample's weights are scaled to average 1; with
    the old cases added, those share between them the same total as the sample."""
    w = (mine.weight / mine.weight.mean()).to_numpy()
    X, y = factors(mine).to_numpy(), mine.sonnet_severity.to_numpy(dtype=int)
    if use == "sample" or not len(old):
        return X, y, w
    return (np.vstack([X, factors(old).to_numpy()]), np.concatenate([y, old.severity.to_numpy(dtype=int)]),
            np.concatenate([w, np.full(len(old), len(mine) / len(old))]))


def log_loss(p: np.ndarray, y: np.ndarray, w: np.ndarray) -> float:
    right = np.clip(p[np.arange(len(y)), y], 1e-6, 1.0)
    return float(-(w * np.log(right)).sum() / w.sum())


def explore_sample() -> pd.DataFrame:
    rows = sample_rows()
    rows = rows[(rows.source == "sample") & (rows.half == "explore")]
    missing = rows.sonnet_severity.isna().sum()
    if missing:
        print(f"{missing} explore sentences have no valid Sonnet answer and are left out")
    return rows[rows.sonnet_severity.notna()].reset_index(drop=True)


def fit() -> None:
    import joblib
    if (OUT / "chosen.json").exists():
        raise SystemExit("findings/severity/chosen.json exists: the model is frozen. Delete it only to refit "
                         "before the confirm part has been scored.")
    mine = explore_sample()
    old, told = old_cases("explore")
    print(f"explore half: {len(mine):,} sampled sentences with Sonnet's severity; old cases {told}")
    recs = sorted(set(zip(mine.corpus, mine.recording)) | set(zip(old.corpus, old.recording)))
    fold_of = dict(zip(recs, np.random.default_rng(SEED).permutation(len(recs)) % FOLDS))
    mine_fold = np.array([fold_of[k] for k in zip(mine.corpus, mine.recording)])
    old_fold = np.array([fold_of[k] for k in zip(old.corpus, old.recording)])
    w_all, y_all = mine.weight.to_numpy(), mine.sonnet_severity.to_numpy(dtype=int)
    results, kept = [], {}
    for use in TRAINING:
        for kind, setting in GRID:
            p = np.zeros((len(mine), len(LEVELS)))
            for f in range(FOLDS):
                X, y, w = training_rows(use, mine[mine_fold != f], old[old_fold != f])
                model = train(kind, setting, X, y, w)
                p[mine_fold == f] = chances(model, factors(mine[mine_fold == f]).to_numpy())
            name = f"{kind} {next(iter(setting))}={next(iter(setting.values()))}"
            serious = p[:, 3] + p[:, 4]
            results.append({"training": use, "model": name, "log_loss": log_loss(p, y_all, w_all),
                            "within_one": float((w_all * (np.abs(p.argmax(1) - y_all) <= 1)).sum() / w_all.sum()),
                            "serious_expected": float((w_all * serious).sum() / w_all.sum()),
                            "serious_judged": float((w_all * (y_all >= 3)).sum() / w_all.sum())})
            kept[(use, name)] = (kind, setting)
            print(f"  {use:22s} {name:22s} log loss {results[-1]['log_loss']:.4f}  "
                  f"within one level {results[-1]['within_one']:.3f}", flush=True)
    # The yardstick: every sentence given the explore half's own weighted profile.
    base = np.array([(w_all * (y_all == k)).sum() for k in LEVELS]) / w_all.sum()
    results.append({"training": "none", "model": "the same profile for every sentence",
                    "log_loss": log_loss(np.tile(base, (len(mine), 1)), y_all, w_all),
                    "within_one": float((w_all * (np.abs(base.argmax() - y_all) <= 1)).sum() / w_all.sum()),
                    "serious_expected": float(base[3] + base[4]), "serious_judged": float(base[3] + base[4])})
    table = pd.DataFrame(results)
    table.round(4).to_csv(OUT / "cv.csv", index=False)
    best = table[table.training != "none"].sort_values("log_loss").iloc[0]
    kind, setting = kept[(best.training, best.model)]
    X, y, w = training_rows(best.training, mine, old)
    model = train(kind, setting, X, y, w)
    joblib.dump(model, OUT / "model.joblib")
    # The tree is drawn whichever wins: the better of the two depths, on the chosen rows.
    trees = table[table.model.str.startswith("tree") & (table.training == best.training)].sort_values("log_loss")
    tree_kind, tree_setting = kept[(best.training, trees.iloc[0].model)]
    tree = train(tree_kind, tree_setting, X, y, w)
    joblib.dump(tree, OUT / "tree.joblib")
    from sklearn.tree import export_text
    (OUT / "tree.txt").write_text(export_text(tree, feature_names=[PLAIN[f] for f in FACTORS], show_weights=False),
                                  encoding="utf-8")
    p = chances(model, factors(mine).to_numpy())
    chosen = {"model": best.model, "training": best.training, "kind": kind, "setting": setting,
              "tree": trees.iloc[0].model, "factors": FACTORS, "explore_sentences": len(mine),
              "old_cases_used": int(len(old)) if best.training != "sample" else 0, "old_cases": told,
              "log_loss": round(float(best.log_loss), 4),
              "sha256_of_chances_on_explore_sample": hashlib.sha256(np.round(p, 6).tobytes()).hexdigest(),
              "frozen": time.strftime("%Y-%m-%d %H:%M")}
    (OUT / "chosen.json").write_text(json.dumps(chosen, indent=1), encoding="utf-8")
    print(f"chosen: {best.model}, trained on {best.training}; frozen in findings/severity/")


def frozen():
    import joblib
    chosen = json.loads((OUT / "chosen.json").read_text(encoding="utf-8"))
    model = joblib.load(OUT / "model.joblib")
    p = chances(model, factors(explore_sample()).to_numpy())
    if hashlib.sha256(np.round(p, 6).tobytes()).hexdigest() != chosen["sha256_of_chances_on_explore_sample"]:
        raise SystemExit("The model on disk does not give the frozen model's chances. Stopping.")
    return model, chosen


# ---------------------------------------------------------------- score

def carried_by(t: pd.DataFrame) -> pd.Series:
    """What is in the sentence, one answer each, the first that fits."""
    return pd.Series(np.select(
        [(t.status == "deleted") | t.mostly_deleted, t.negation, t.number, t.name, t.f_invented | (t.c_ins > 0)],
        ["left out, wholly or mostly", "a negation differs", "a number differs", "a name differs",
         "content words added"], "none of these"), index=t.index)


def weighted_auc(score: np.ndarray, truth: np.ndarray, w: np.ndarray) -> float:
    from sklearn.metrics import roc_auc_score
    if truth.min() == truth.max():
        return float("nan")
    return float(roc_auc_score(truth, score, sample_weight=w))


def with_range(rows: pd.DataFrame, stat) -> tuple[float, float, float]:
    """A statistic of the rows, with a 95% range from resampling whole recordings."""
    if not len(rows):
        return float("nan"), float("nan"), float("nan")
    codes, _ = pd.factorize(rows.corpus.astype(str) + "|" + rows.recording.astype(str))
    n = codes.max() + 1
    rng = np.random.default_rng(SEED)
    values = []
    for _ in range(BOOT):
        times = np.bincount(rng.integers(0, n, n), minlength=n)[codes]
        values.append(stat(rows, times))
    low, high = span(np.array(values, dtype=float))
    return float(stat(rows, np.ones(len(rows)))), low, high


def check(model) -> None:
    """The confirm part of the sample: the model against the judges, the judges against
    each other, and Measure 1 against the judges' meaning labels."""
    rows = sample_rows()
    rows = rows[(rows.source == "sample") & (rows.half == "confirm") & rows.sonnet_severity.notna()].reset_index(drop=True)
    p = chances(model, factors(rows).to_numpy())
    rows["level"], rows["serious_chance"] = p.argmax(1), p[:, 3] + p[:, 4]
    rows["is_changed"] = changed(rows)
    for k in LEVELS:
        rows[f"p{k}"] = p[:, k]
    out = []

    def add(what: str, against: str, subset: pd.DataFrame, stat) -> None:
        value, low, high = with_range(subset, stat)
        out.append({"what": what, "against": against, "sentences": len(subset),
                    "value": round(value, 4), "low": round(low, 4), "high": round(high, 4)})

    def share(flag: str):
        return lambda r, m: (m * r.weight * r[flag]).sum() / (m * r.weight).sum()

    for judge in JUDGES:
        sev = f"{judge}_severity"
        have = rows[rows[sev].notna()].copy()
        if len(have) < ENOUGH:
            continue
        have["within"] = (have.level - have[sev]).abs() <= 1
        have["exact"] = have.level == have[sev]
        have["truth"] = have[sev] >= 3
        add("model within one level", judge, have, share("within"))
        add("model on the same level", judge, have, share("exact"))
        add("model: serious or not, area under the curve", judge, have,
            lambda r, m: weighted_auc(r.serious_chance.to_numpy(), r.truth.to_numpy(), (m * r.weight).to_numpy()))
        add("serious errors, share of error sentences: model", judge, have, share("serious_chance"))
        add("serious errors, share of error sentences: judged", judge, have, share("truth"))
        label = have[f"{judge}_meaning"]
        add("Measure 1 counts, of the judge's changed/opposite/garbled", judge, have[label.isin(CHANGED_LABELS)],
            share("is_changed"))
        add("Measure 1 counts, of the judge's same/reworded", judge, have[~label.isin(CHANGED_LABELS)],
            share("is_changed"))
        have["judge_changed"] = label.isin(CHANGED_LABELS)
        add("of what Measure 1 counts, the judge calls changed/opposite/garbled", judge, have[have.is_changed],
            share("judge_changed"))
    both = rows[rows.qwen_severity.notna()].copy()
    if len(both) >= ENOUGH:
        both["within"] = (both.qwen_severity - both.sonnet_severity).abs() <= 1
        both["exact"] = both.qwen_severity == both.sonnet_severity
        both["same_call"] = (both.qwen_severity >= 3) == (both.sonnet_severity >= 3)
        add("Qwen within one level", "sonnet", both, share("within"))
        add("Qwen on the same level", "sonnet", both, share("exact"))
        add("Qwen: serious or not, same call", "sonnet", both, share("same_call"))
        both["truth"] = both.sonnet_severity >= 3
        both["model_call"] = both.serious_chance >= 0.5
        both["model_same_call"] = both.model_call == both.truth
        add("model: serious or not, same call (chance over 0.5)", "sonnet", both, share("model_same_call"))
    pd.DataFrame(out).to_csv(OUT / "check-confirm.csv", index=False)
    # The profile of the confirm part: judged, and the model's, per data set.
    prof = []
    for corpus, g in [("all", rows), *rows.groupby("corpus", sort=False)]:
        w = g.weight.to_numpy()
        for k in LEVELS:
            prof.append({"corpus": corpus, "level": k, "sentences": len(g),
                         "sonnet": float((w * (g.sonnet_severity == k)).sum() / w.sum()),
                         "qwen": float((w[g.qwen_severity.notna()] * (g.qwen_severity.dropna() == k)).sum()
                                       / w[g.qwen_severity.notna()].sum())
                         if rows.qwen_severity.notna().sum() >= ENOUGH else np.nan,
                         "model": float((w * g[f"p{k}"]).sum() / w.sum())})
    pd.DataFrame(prof).round(4).to_csv(OUT / "check-profile.csv", index=False)
    # A few sentences at each level, for the notebook (never one of Noah's 100).
    cases = pd.read_csv(JUDGE / f"{SAMPLE_NAME}.csv", dtype=str, keep_default_na=False)
    shown = rows[~rows.noah].merge(cases[["case", "record", "engine_wrote"]], on="case")
    shown = shown[shown.record.str.split().str.len().between(4, 30)]
    picks = pd.concat([g.sample(min(4, len(g)), random_state=SEED)
                       for _, g in shown.groupby("sonnet_severity", sort=True)])
    picks[["case", "corpus", "engine", "record", "engine_wrote", "sonnet_severity", "qwen_severity", "level",
           "serious_chance", "is_changed"]].round(3).to_csv(OUT / "examples.csv", index=False)
    print(pd.DataFrame(out).to_string(index=False))


def controls_check() -> None:
    rows = sample_rows()
    rows = rows[rows.source == "control"]
    out = []
    for judge in JUDGES:
        have = rows[rows[f"{judge}_severity"].notna()]
        if len(have):
            out.append({"judge": judge, "controls": len(have),
                        "called same": int((have[f"{judge}_meaning"] == "same").sum()),
                        "severity 0": int((have[f"{judge}_severity"] == 0).sum()),
                        "severity 2 or more": int((have[f"{judge}_severity"] >= 2).sum())})
    pd.DataFrame(out).to_csv(OUT / "controls.csv", index=False)
    print(pd.DataFrame(out).to_string(index=False))


def score() -> None:
    model, chosen = frozen()
    print(f"frozen model: {chosen['model']}, trained on {chosen['training']}")
    controls_check()
    check(model)
    parts = []
    for corpus in CORPORA:
        t = read_sentences(corpus)
        t = t[t.status != "same"]
        p = chances(model, factors(t).to_numpy())
        frame = pd.DataFrame({"corpus": t.corpus.to_numpy(), "recording": t.recording.to_numpy(),
                              "engine": t.engine.to_numpy(), "carried_by": carried_by(t).to_numpy(),
                              "error_sentences": 1, **{f"level_{k}": p[:, k] for k in LEVELS}})
        parts.append(frame.groupby(["corpus", "recording", "engine", "carried_by"], sort=False).sum().reset_index())
    pd.concat(parts, ignore_index=True).round(4).to_csv(OUT / "profile-by-recording.csv", index=False)
    print("profile-by-recording.csv written; now run: summary")


# ---------------------------------------------------------------- summary

def summary() -> None:
    from scipy.stats import spearmanr
    m1 = pd.read_csv(OUT / "measure1-by-recording.csv", dtype={"recording": str})
    cells = pd.read_csv(OUT / "profile-by-recording.csv", dtype={"recording": str})
    level_cols = [f"level_{k}" for k in LEVELS]
    rec = cells.groupby(["corpus", "recording", "engine"], sort=False)[["error_sentences", *level_cols]].sum().reset_index()
    rec["serious"] = rec.level_3 + rec.level_4
    rec["points"] = sum(k * rec[f"level_{k}"] for k in LEVELS)
    rec = m1.merge(rec, on=["corpus", "recording", "engine"], how="left", validate="one_to_one").fillna(0)
    rec["serious_per_hour"] = rec.serious / rec.hours
    rec.round(4).to_csv(OUT / "by-recording.csv", index=False)

    out = []
    for (corpus, engine), g in rec.groupby(["corpus", "engine"], sort=False):
        row = {"corpus": corpus, "engine": engine, "recordings": len(g), "hours": round(g.hours.sum(), 1),
               "error_sentences": int(g.error_sentences.sum())}
        for name, top, bottom, scale in [
                ("word_error_rate", "word_errors", "reference_words", 100),
                ("changed_per_100", "changed", "sentences", 100), ("changed_per_hour", "changed", "hours", 1),
                ("serious_per_hour", "serious", "hours", 1), ("serious_per_100_errors", "serious", "error_sentences", 100),
                ("mean_level", "points", "error_sentences", 1),
                *[(f"share_level_{k}", f"level_{k}", "error_sentences", 1) for k in LEVELS]]:
            value, low, high = pooled(g, top, bottom, scale)
            row |= {name: value, f"{name}_lo": low, f"{name}_hi": high}
        out.append(row)
    table = pd.DataFrame(out)
    table["order"] = table.corpus.map({c: i for i, c in enumerate(CORPORA)})
    table = table.sort_values(["order", "word_error_rate"]).drop(columns="order")
    table.round(4).to_csv(OUT / "profile-by-engine.csv", index=False)

    # What carries the severity.
    carried = cells.assign(serious=cells.level_3 + cells.level_4).groupby(
        ["corpus", "engine", "carried_by"], sort=False)[["error_sentences", "serious"]].sum().reset_index()
    totals = carried.groupby(["corpus", "engine"])[["error_sentences", "serious"]].transform("sum")
    carried["share_of_error_sentences"] = carried.error_sentences / totals.error_sentences
    carried["share_of_serious"] = carried.serious / totals.serious
    carried["serious_per_100"] = 100 * carried.serious / carried.error_sentences
    carried.round(4).to_csv(OUT / "factors.csv", index=False)

    # Against word error rate: ranks, the worst-to-best ratio, and the rank correlation.
    against = []
    main = table[table.engine.isin(MAIN)]
    for corpus, g in main.groupby("corpus", sort=False):
        for name in ("word_error_rate", "changed_per_100", "changed_per_hour", "serious_per_hour"):
            ranked = g.sort_values(name)
            against.append({"corpus": corpus, "measure": name, "order": " < ".join(ranked.engine),
                            "best": ranked.engine.iloc[0], "worst_over_best": ranked[name].iloc[-1] / ranked[name].iloc[0]})
    pd.DataFrame(against).round(3).to_csv(OUT / "against-wer-ranks.csv", index=False)
    corr = []
    for (corpus, engine), g in rec[rec.engine.isin(MAIN)].groupby(["corpus", "engine"], sort=False):
        for name in ("changed_per_100", "serious_per_hour"):
            corr.append({"corpus": corpus, "engine": engine, "measure": name, "recordings": len(g),
                         "spearman_with_word_error_rate": spearmanr(g.word_error_rate, g[name]).statistic})
    pd.DataFrame(corr).round(3).to_csv(OUT / "against-wer-correlation.csv", index=False)

    # Same word error rate, different severity: per data set, the pairs of recordings (one
    # engine each) within 0.2 points of each other with the widest gap in serious errors an hour.
    pairs = []
    for corpus, g in rec[rec.engine.isin(MAIN)].groupby("corpus", sort=False):
        g = g.sort_values("word_error_rate").reset_index(drop=True)
        wer, serious = g.word_error_rate.to_numpy(), g.serious_per_hour.to_numpy()
        best = []
        for i in range(len(g)):
            j = np.arange(i + 1, np.searchsorted(wer, wer[i] + 0.2, "right"))
            if len(j):
                k = j[np.abs(serious[j] - serious[i]).argmax()]
                best.append((abs(serious[k] - serious[i]), i, k))
        used: set = set()
        for gap, i, k in sorted(best, reverse=True):
            if len(used) >= 6 or g.recording[i] in used or g.recording[k] in used:
                continue                    # three pairs, no recording twice
            used |= {g.recording[i], g.recording[k]}
            lo, hi = (i, k) if serious[i] <= serious[k] else (k, i)
            pairs.append({"corpus": corpus,
                          "fewer": f"{g.recording[lo]} ({g.engine[lo]})", "fewer_wer": wer[lo], "fewer_serious_per_hour": serious[lo],
                          "more": f"{g.recording[hi]} ({g.engine[hi]})", "more_wer": wer[hi], "more_serious_per_hour": serious[hi]})
    pd.DataFrame(pairs).round(2).to_csv(OUT / "same-wer-pairs.csv", index=False)

    # Does the unit matter? Mean distance a sentence at a time and a passage at a time
    # (the mean over recordings of each recording's mean; left-out ones have no distance).
    units = []
    for corpus in CORPORA:
        s = read_sentences(corpus, usecols=["recording", "engine", "status", "short", "distance"])
        s = s[(s.status != "deleted") & ~s.short].groupby(["engine", "recording"]).distance.mean().groupby("engine").mean()
        q = pd.read_csv(passage_file(corpus), usecols=["recording", "engine", "status", "distance"], dtype={"recording": str})
        gone = q.assign(gone=q.status == "deleted").groupby(["engine", "recording"]).gone.mean().groupby("engine").mean()
        q = q[q.status != "deleted"].groupby(["engine", "recording"]).distance.mean().groupby("engine").mean()
        for engine in s.index:
            units.append({"corpus": corpus, "engine": engine, "sentence_distance": s[engine],
                          "passage_distance": q[engine], "passages_left_out": gone[engine]})
    units = pd.DataFrame(units)
    for name in ("sentence_distance", "passage_distance"):
        units[f"rank_by_{name}"] = units.groupby("corpus")[name].rank().astype(int)
    units.round(4).to_csv(OUT / "units.csv", index=False)

    # The judged profile of all error sentences, from the whole sample, with no model in it.
    rows = sample_rows()
    rows = rows[rows.source == "sample"]
    judged = []
    for judge in JUDGES:
        sev = f"{judge}_severity"
        have = rows[rows[sev].notna()].copy()
        if len(have) < ENOUGH:
            continue
        groups = [("all", "all", have), *((c, "all", g) for c, g in have.groupby("corpus", sort=False)),
                  *((c, e, g) for (c, e), g in have.groupby(["corpus", "engine"], sort=False))]
        for corpus, engine, g in groups:
            row = {"judge": judge, "corpus": corpus, "engine": engine, "sentences": len(g)}
            for k in (*LEVELS, "serious"):
                g["hit"] = (g[sev] >= 3) if k == "serious" else (g[sev] == k)
                value, low, high = with_range(g, lambda r, m: (m * r.weight * r.hit).sum() / (m * r.weight).sum())
                row |= {f"share_{k}": value, f"share_{k}_lo": low, f"share_{k}_hi": high}
            # Does the judge think the record itself looks wrong here, with the engine's words
            # making more sense (its reference_doubt answer)? "yes", and "yes" or "maybe".
            # Added 7 Dec 2026 as a description for the error-profile page; it tests nothing.
            doubt = g[f"{judge}_doubt"]
            for name, flag in (("doubt_yes", doubt == "yes"), ("doubt_yes_or_maybe", doubt.isin(["yes", "maybe"]))):
                g["hit"] = flag
                value, low, high = with_range(g, lambda r, m: (m * r.weight * r.hit).sum() / (m * r.weight).sum())
                row |= {f"share_{name}": value, f"share_{name}_lo": low, f"share_{name}_hi": high}
            judged.append(row)
    pd.DataFrame(judged).round(4).to_csv(OUT / "judged-profile.csv", index=False)

    # The judged sample as rates per hour of audio, with no model, beside the site's figure
    # from the searched-for cases (site/data/stat-serious-hour-<corpus>.csv, one row a case).
    # "serious, the site's rule" is the site's definition: the judge says changed or opposite
    # and rates it 3 or 4. "severity 3 or 4" also counts garbled sentences rated that high.
    have = rows[rows.sonnet_severity.notna()].copy()
    have["severity 3 or 4"] = have.sonnet_severity >= 3
    have["serious, the site's rule"] = have["severity 3 or 4"] & have.sonnet_meaning.isin(["changed", "opposite"])
    have["judge: changed, opposite or garbled"] = have.sonnet_meaning.isin(CHANGED_LABELS)
    have["Measure 1 counts it"] = changed(have)
    totals = table[table.engine.isin(MAIN)].groupby("corpus")[["error_sentences", "hours"]].sum()
    site_data = CAPSTONE / "site" / "data"
    per_hour = []
    for corpus, g in [*have.groupby("corpus", sort=False), ("all", have)]:
        which = CORPORA if corpus == "all" else [corpus]
        errors, hours = totals.error_sentences[which].sum(), totals.hours[which].sum()
        found = [site_data / f"stat-serious-hour-{c}.csv" for c in which]
        row = {"corpus": corpus, "sentences_judged": len(g), "error_sentences_per_hour": errors / hours,
               "searched_for_serious_per_hour": (sum(len(pd.read_csv(f)) for f in found) / hours
                                                 if all(f.exists() for f in found) else np.nan)}
        for name in ("severity 3 or 4", "serious, the site's rule", "judge: changed, opposite or garbled",
                     "Measure 1 counts it"):
            g = g.assign(hit=g[name])
            value, low, high = with_range(g, lambda r, m: (m * r.weight * r.hit).sum() / (m * r.weight).sum())
            row |= {f"{name}, share": value, f"{name}, share lo": low, f"{name}, share hi": high,
                    f"{name}, per hour": value * errors / hours, f"{name}, per hour lo": low * errors / hours,
                    f"{name}, per hour hi": high * errors / hours}
        per_hour.append(row)
    pd.DataFrame(per_hour).round(4).to_csv(OUT / "judged-per-hour.csv", index=False)
    pd.set_option("display.width", 250)
    print(table[["corpus", "engine", "word_error_rate", "changed_per_100", "serious_per_hour", "serious_per_100_errors",
                 "mean_level"]].round(2).to_string(index=False))
    print(pd.DataFrame(against).round(2).to_string(index=False))


# ---------------------------------------------------------------- command line

# ---------------------------------------------------------------- level by level

LEVEL_GROUPS = {"0": [0], "1": [1], "2": [2], "3": [3], "4": [4], "1 and 2": [1, 2], "3 and 4": [3, 4]}


def level_rows() -> pd.DataFrame:
    """The judged sample with a yes/no column for everything `levels` describes."""
    rows = sample_rows()
    rows = rows[(rows.source == "sample") & rows.sonnet_severity.notna()].reset_index(drop=True)
    raw = pd.read_csv(JUDGE / f"answers-{JUDGES['sonnet']}-{SAMPLE_NAME}.csv", dtype=str, keep_default_na=False)
    raw = raw[(raw.ask == "meaning") & (raw.valid == "True")].drop_duplicates("case", keep="last")
    follow = dict(zip(raw.case, raw.answer.map(lambda a: json.loads(a).get("follow_up", ""))))
    rows["follow_up"] = rows.case.map(follow).fillna("")
    # How many of the other three main engines also have an error in the same reference sentence.
    wrong = []
    for corpus in CORPORA:
        t = read_sentences(corpus, usecols=["corpus", "recording", "sentence", "engine", "status"])
        t = t[t.engine.isin(MAIN) & (t.status != "same")]
        wrong.append(t.groupby(["corpus", "recording", "sentence"]).size().rename("engines_wrong").reset_index())
    rows = rows.merge(pd.concat(wrong), on=["corpus", "recording", "sentence"], how="left", validate="many_to_one")
    rows["others_wrong"] = rows.engines_wrong - 1
    left_out = rows.status == "deleted"
    rows["words_wrong"] = rows.n_sub + rows.n_del + rows.n_ins
    flags = {
        "a negation differs": rows.negation,
        "a number differs": rows.number,
        "a name differs": rows.name,
        "left out wholly": left_out,
        "left out mostly": rows.mostly_deleted & ~left_out,
        "a short sentence (1 to 3 words)": rows.short,
        "past the embedding line": ~left_out & (rows.distance > LINE),
        "a contradiction (NLI over 0.5)": rows.contradiction.fillna(0) > CONTRADICTION,
        "a failure search found something there": rows.f_invented | rows.f_skips | rows.f_edits | rows.f_breakdown,
        "content words wrong, missing or added": (rows.c_sub + rows.c_del + rows.c_ins) > 0,
        "only one word wrong": rows.words_wrong == 1,
        "Measure 1 counts it": changed(rows),
        "no other main engine got it wrong": rows.others_wrong == 0,
        "all three other main engines got it wrong": rows.others_wrong == 3,
        "Sonnet doubts the reference": rows.sonnet_doubt.isin(["yes", "maybe"]),
        **{f"Sonnet's label: {m}": rows.sonnet_meaning == m for m in sorted(rows.sonnet_meaning.unique())},
        **{f"Sonnet's follow-up: {f}": rows.follow_up == f for f in sorted(rows.follow_up.unique()) if f},
    }
    for name, flag in flags.items():
        rows[name] = flag.astype(bool)
    rows.attrs["flags"] = list(flags)
    return rows


def levels() -> None:
    """Describes the sampled error sentences at each of Sonnet's levels (no model)."""
    rows = level_rows()
    flags = rows.attrs["flags"]
    means = {"words in the reference sentence": "ref_words", "words wrong, missing or added": "words_wrong",
             "words wrong (substituted)": "n_sub", "words missing": "n_del", "words added": "n_ins",
             "other main engines also wrong (of 3)": "others_wrong"}
    rec = pd.read_csv(OUT / "by-recording.csv", dtype={"recording": str})
    rec = rec[rec.engine.isin(MAIN)]
    hours = rec.groupby("corpus").hours.sum()
    w = rows.weight.to_numpy()
    out = []

    def wmedian(values: pd.Series, weight: np.ndarray) -> float:
        ok = values.notna().to_numpy()
        v, ww = values.to_numpy()[ok], weight[ok]
        order = np.argsort(v)
        return float(v[order][np.searchsorted(np.cumsum(ww[order]), ww.sum() / 2)]) if len(v) else float("nan")

    for name, ks in LEVEL_GROUPS.items():
        g = rows[rows.sonnet_severity.isin(ks)]
        gw = g.weight.to_numpy()
        row = {"level": name, "sampled": len(g), "share of error sentences": gw.sum() / w.sum(),
               "error sentences, estimated": gw.sum(), "per hour of audio": gw.sum() / hours.sum(),
               "share of all wrong words": (gw * g.words_wrong).sum() / (w * rows.words_wrong).sum()}
        for corpus in CORPORA:
            c = rows.corpus == corpus
            row[f"sampled, {CORPUS_NAME[corpus]}"] = int((g.corpus == corpus).sum())
            row[f"share, {CORPUS_NAME[corpus]}"] = g.weight[g.corpus == corpus].sum() / rows.weight[c].sum()
            row[f"per hour, {CORPUS_NAME[corpus]}"] = g.weight[g.corpus == corpus].sum() / hours[corpus]
        for label, column in means.items():
            row[f"mean: {label}"] = (gw * g[column]).sum() / gw.sum() if len(g) else np.nan
        row["middle sentence distance (not left out)"] = wmedian(g.distance.where(g.status != "deleted"), gw)
        row["middle passage distance"] = wmedian(g.passage_distance, gw)
        for flag in flags:
            row[f"share: {flag}"] = (gw * g[flag]).sum() / gw.sum() if len(g) else np.nan
        out.append(row)
    table = pd.DataFrame(out).set_index("level").T
    table.index.name = "what"
    table.round(4).to_csv(OUT / "levels.csv")

    # "3 and 4" against "1 and 2", with ranges from resampling whole recordings.
    two = rows[rows.sonnet_severity.between(1, 4)].copy()
    two["high"] = two.sonnet_severity >= 3

    def gap(column: str):
        def stat(r, m):
            ww = (m * r.weight).to_numpy()
            x, h = r[column].to_numpy(dtype=float), r.high.to_numpy()
            return (ww[h] * x[h]).sum() / ww[h].sum() - (ww[~h] * x[~h]).sum() / ww[~h].sum()
        return stat

    def one(column: str, high: bool):
        g = two[two.high == high]
        return float((g.weight * g[column].astype(float)).sum() / g.weight.sum())

    against = []
    for label, column in [*[(f"share: {f}", f) for f in flags], *[(f"mean: {k}", v) for k, v in means.items()]]:
        value, low, high = with_range(two, gap(column))
        against.append({"what": label, "levels 1 and 2": one(column, False), "levels 3 and 4": one(column, True),
                        "difference": value, "low": low, "high": high})
    pd.DataFrame(against).round(4).to_csv(OUT / "levels-34-against-12.csv", index=False)

    # Examples: up to 8 at each level, drawn evenly over the data sets, never one of Noah's 100.
    cases = pd.read_csv(JUDGE / f"{SAMPLE_NAME}.csv", dtype=str, keep_default_na=False)
    raw = pd.read_csv(JUDGE / f"answers-{JUDGES['sonnet']}-{SAMPLE_NAME}.csv", dtype=str, keep_default_na=False)
    raw = raw[(raw.ask == "meaning") & (raw.valid == "True")].drop_duplicates("case", keep="last")
    reason = dict(zip(raw.case, raw.answer.map(lambda a: json.loads(a).get("reason", ""))))
    shown = rows[~rows.noah].merge(cases[["case", "record", "engine_wrote"]], on="case")
    picks = pd.concat([g.sample(min(2, len(g)), random_state=SEED)
                       for _, g in shown.groupby(["sonnet_severity", "corpus"], sort=True)])
    picks["reason"] = picks.case.map(reason)
    picks[["case", "corpus", "engine", "sonnet_severity", "sonnet_meaning", "follow_up", "record", "engine_wrote",
           "reason"]].to_csv(OUT / "levels-examples.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 200, "display.float_format", "{:.3f}".format):
        print(table.to_string())
        print()
        print(pd.DataFrame(against).round(3).to_string(index=False))


# ---------------------------------------------------------------- context

CONTEXT_SAMPLE = "sentences-context-v1"
CONTEXT_PER = 15      # sentences per data set at each of Sonnet's levels 0 to 3 (every level 4)
CONTEXT_SHORT = 10    # more per data set: sentences of 1 to 3 words that the engine left out


def context_sample() -> None:
    """Draws the sentences that are judged again with less and with more context: by the
    level Sonnet gave with a minute of context, evenly over the data sets, never one of
    Noah's 100. Written as its own case list, so the answers go to their own file."""
    rows = sample_rows()
    rows = rows[(rows.source == "sample") & rows.sonnet_severity.notna() & ~rows.noah]
    picked = [rows[rows.sonnet_severity == 4].assign(drawn_as="level 4, every one")]
    for (level, corpus), g in rows[rows.sonnet_severity < 4].groupby(["sonnet_severity", "corpus"], sort=True):
        picked.append(g.sample(min(CONTEXT_PER, len(g)), random_state=SEED).assign(drawn_as=f"level {int(level)}"))
    so_far = pd.concat(picked)
    short = rows[rows.short & (rows.status == "deleted") & ~rows.case.isin(so_far.case)]
    for corpus, g in short.groupby("corpus", sort=True):
        picked.append(g.sample(min(CONTEXT_SHORT, len(g)), random_state=SEED).assign(drawn_as="short and left out"))
    picked = pd.concat(picked)
    cases = pd.read_csv(JUDGE / f"{SAMPLE_NAME}.csv", dtype=str, keep_default_na=False)
    cases[cases.case.isin(picked.case)].to_csv(JUDGE / f"{CONTEXT_SAMPLE}.csv", index=False)
    picked[["case", "corpus", "engine", "drawn_as", "sonnet_severity", "weight"]].sort_values("case").to_csv(
        OUT / "context-sample.csv", index=False)
    print(picked.groupby(["drawn_as", "corpus"]).size().unstack(fill_value=0).to_string())
    print(len(picked), "sentences")


CONTEXT_SIZES = {"first": "a minute, the first reading", "minute": "a minute, read again",
                 "line": "6 words either side", "whole": "a minute and the whole transcript"}
CONTEXT_PAIRS = [("first", "minute"), ("minute", "line"), ("minute", "whole"), ("line", "whole")]


def context_rows() -> pd.DataFrame:
    """One row per sentence of the context experiment, with Sonnet's level at each size."""
    drawn = pd.read_csv(OUT / "context-sample.csv", dtype=str)
    drawn["first"] = drawn.sonnet_severity.astype(float).astype(int)
    cases = pd.read_csv(JUDGE / f"{CONTEXT_SAMPLE}.csv", dtype=str, keep_default_na=False)
    drawn = drawn.merge(cases[["case", "recording", "record", "engine_wrote"]], on="case", validate="one_to_one")
    raw = pd.read_csv(JUDGE / f"answers-{JUDGES['sonnet']}-{CONTEXT_SAMPLE}.csv", dtype=str, keep_default_na=False)
    raw = raw[(raw.ask == "meaning") & (raw.valid == "True")].drop_duplicates(["case", "variant"], keep="last")
    raw["level"] = raw.answer.map(lambda a: int(json.loads(a)["severity"]))
    raw["meaning"] = raw.answer.map(lambda a: json.loads(a).get("meaning", ""))
    wide = raw.pivot(index="case", columns="variant", values="level")
    labels = raw.pivot(index="case", columns="variant", values="meaning").add_suffix("_meaning")
    rows = drawn.merge(wide, on="case", how="left").merge(labels, on="case", how="left")
    missing = rows[["line", "minute", "whole"]].isna().any(axis=1).sum()
    if missing:
        print(f"{missing} sentences lack an answer at one size or more and are left out")
    return rows.dropna(subset=["line", "minute", "whole"]).reset_index(drop=True)


def context() -> None:
    """Sonnet's level with less and with more context, against a second reading at a minute."""
    rows = context_rows()
    by_level = rows[rows.drawn_as != "short and left out"]
    groups = {"drawn by level (even over levels 0 to 3, every 4)": by_level,
              **{f"first reading level {k}": by_level[by_level["first"] == k] for k in LEVELS},
              "short and left out": rows[rows.drawn_as == "short and left out"],
              **{f"{CORPUS_NAME[c]}, drawn by level": by_level[by_level.corpus == c] for c in CORPORA}}

    def ranged(g: pd.DataFrame, stat) -> dict:
        value, low, high = with_range(g, stat)
        return {"value": value, "low": low, "high": high}

    def mean_of(column: str):
        return lambda r, m: (m * r[column]).sum() / m.sum()

    levels_out, changes = [], []
    for name, g in groups.items():
        for size, plain in CONTEXT_SIZES.items():
            levels_out.append({"group": name, "sentences": len(g), "context": plain,
                               **{k: v for k, v in zip(("mean level", "low", "high"), ranged(g, mean_of(size)).values())},
                               "serious (3 or 4)": int((g[size] >= 3).sum())})
        for a, b in CONTEXT_PAIRS:
            d = g.assign(differs=(g[a] != g[b]).astype(float), far=((g[a] - g[b]).abs() >= 2).astype(float),
                         shift=g[b] - g[a])
            row = {"group": name, "sentences": len(g), "from": CONTEXT_SIZES[a], "to": CONTEXT_SIZES[b]}
            for label, column in [("share with a different level", "differs"), ("share two or more levels apart", "far"),
                                  ("mean change in level", "shift")]:
                r = ranged(d, mean_of(column))
                row |= {label: r["value"], f"{label}, low": r["low"], f"{label}, high": r["high"]}
            row |= {"went up": int((d["shift"] > 0).sum()), "went down": int((d["shift"] < 0).sum()),
                    "became serious": int(((g[a] < 3) & (g[b] >= 3)).sum()),
                    "stopped being serious": int(((g[a] >= 3) & (g[b] < 3)).sum())}
            changes.append(row)
    pd.DataFrame(levels_out).round(4).to_csv(OUT / "context-levels.csv", index=False)
    pd.DataFrame(changes).round(4).to_csv(OUT / "context-changes.csv", index=False)

    # Is the extra movement from a change of context more than the judge's own wobble?
    extra = []
    for name, g in [("drawn by level", by_level), ("short and left out", groups["short and left out"])]:
        for a, b in [("minute", "line"), ("minute", "whole"), ("line", "whole")]:
            d = g.assign(more=(g[a] != g[b]).astype(float) - (g["first"] != g["minute"]).astype(float))
            r = ranged(d, mean_of("more"))
            extra.append({"group": name, "pair": f"{CONTEXT_SIZES[a]} against {CONTEXT_SIZES[b]}",
                          "share differing, less the share differing between the two minute readings": r["value"],
                          "low": r["low"], "high": r["high"]})
    pd.DataFrame(extra).round(4).to_csv(OUT / "context-extra.csv", index=False)

    # The serious share of all error sentences at each size, weighted back from the even draw.
    full = sample_rows()
    full = full[(full.source == "sample") & full.sonnet_severity.notna() & ~full.noah]
    stratum = full.groupby(["corpus", "sonnet_severity"]).weight.sum()
    n = by_level.groupby(["corpus", "first"]).size()
    back = by_level.assign(w=[stratum[(c, k)] / n[(c, k)] for c, k in zip(by_level.corpus, by_level["first"])])
    serious = []
    for size, plain in CONTEXT_SIZES.items():
        d = back.assign(hit=(back[size] >= 3).astype(float), two=(back[size] >= 2).astype(float))
        for label, column in [("serious (3 or 4)", "hit"), ("level 2 or more", "two")]:
            value, low, high = with_range(d, lambda r, m, c=column: (m * r.w * r[c]).sum() / (m * r.w).sum())
            serious.append({"context": plain, "what": label, "share of error sentences": value, "low": low, "high": high})
    pd.DataFrame(serious).round(4).to_csv(OUT / "context-serious.csv", index=False)

    moves = pd.crosstab(by_level["minute"].astype(int), [by_level["line"].astype(int)]).add_prefix("line ")
    moves_whole = pd.crosstab(by_level["minute"].astype(int), [by_level["whole"].astype(int)]).add_prefix("whole ")
    pd.concat([moves, moves_whole], axis=1).fillna(0).astype(int).to_csv(OUT / "context-moves.csv")
    # The sentences that moved most between the least and the most context, to read.
    far = rows.assign(shift=rows.whole - rows.line).sort_values("shift", key=lambda s: -s.abs()).head(40)
    far[["case", "corpus", "engine", "drawn_as", "first", "minute", "line", "whole", "record", "engine_wrote"]].to_csv(
        OUT / "context-examples.csv", index=False)
    with pd.option_context("display.width", 260, "display.max_rows", 300, "display.max_columns", 30,
                           "display.float_format", "{:.3f}".format):
        print(pd.DataFrame(levels_out).to_string(index=False)); print()
        print(pd.DataFrame(changes).drop(columns=[c for c in pd.DataFrame(changes).columns if c.endswith("low") or c.endswith("high")]).to_string(index=False)); print()
        print(pd.DataFrame(extra).to_string(index=False)); print()
        print(pd.DataFrame(serious).to_string(index=False)); print()
        print(pd.concat([moves, moves_whole], axis=1).fillna(0).astype(int).to_string())


# ---------------------------------------------------------------- MiniCheck

MINICHECK = "lytang/MiniCheck-RoBERTa-large"
MC_SCORES = ["mc_engine_supported", "mc_reference_supported", "mc_lower"]
MC_PLAIN = {"mc_engine_supported": "MiniCheck: engine's text supported by the reference",
            "mc_reference_supported": "MiniCheck: reference supported by the engine's text",
            "mc_lower": "MiniCheck: the lower of the two"}


MC_MODELS = {"roberta": "lytang/MiniCheck-RoBERTa-large", "deberta": "lytang/MiniCheck-DeBERTa-v3-Large",
             "flan-t5": "lytang/MiniCheck-Flan-T5-Large"}


def minicheck_scores(pairs: list[tuple[str, str]], batch: int = 32, which: str = "roberta",
                     joined: bool = False) -> np.ndarray:
    """The chance, for each (document, claim), that the claim is supported by the document.

    joined=False passes the two texts as a pair, as the first run (5 Dec) did. joined=True joins
    them into one string with the tokenizer's separator, as the authors' own code does
    (minicheck/inference.py in Liyan06/MiniCheck); Flan-T5 also gets "predict: " in front, and
    its answer is read from two entries of the first output step (3 not supported, 209 supported).
    """
    import torch
    from transformers import AutoModelForSeq2SeqLM, AutoModelForSequenceClassification, AutoTokenizer
    torch.set_num_threads(12)
    name, t5 = MC_MODELS[which], which == "flan-t5"
    tok = AutoTokenizer.from_pretrained(name)
    model = (AutoModelForSeq2SeqLM if t5 else AutoModelForSequenceClassification).from_pretrained(name).eval()
    longest = 512 if which == "roberta" else 2048
    order = sorted(range(len(pairs)), key=lambda i: len(pairs[i][0]) + len(pairs[i][1]))
    out = np.zeros(len(pairs))
    started = time.time()
    for at in range(0, len(order), batch):
        idx = order[at:at + batch]
        if joined:
            enc = tok([("predict: " if t5 else "") + tok.eos_token.join(pairs[i]) for i in idx],
                      return_tensors="pt", padding=True, truncation=True, max_length=longest)
        else:
            enc = tok([pairs[i][0] for i in idx], [pairs[i][1] for i in idx], return_tensors="pt", padding=True,
                      truncation=True, max_length=longest)
        with torch.no_grad():
            if t5:
                first = torch.zeros((len(idx), 1), dtype=torch.long)
                logits = model(input_ids=enc["input_ids"], attention_mask=enc["attention_mask"],
                               decoder_input_ids=first).logits[:, 0, :][:, [3, 209]]
            else:
                logits = model(**enc).logits
            out[idx] = torch.softmax(logits, -1)[:, 1].numpy()
        if (at // batch) % 20 == 0:
            print(f"  {which}: {at + len(idx):,} of {len(pairs):,} pairs, {time.time() - started:.0f} s", flush=True)
    return out


def minicheck_sample() -> pd.DataFrame:
    """MiniCheck's scores for the sample and the controls, computed once and kept."""
    path = OUT / "minicheck-sample.csv"
    if path.exists():
        return pd.read_csv(path)
    rows = sample_rows()
    cases = pd.read_csv(JUDGE / f"{SAMPLE_NAME}.csv", dtype=str, keep_default_na=False).set_index("case")

    def shown(text: str) -> str:
        return text.lower() if all_capitals(text.split()) else text

    forms = {"": [(shown(cases.record[c]), shown(cases.engine_wrote[c])) for c in rows.case],
             "_plain": list(zip(rows.reference.fillna(""), rows.engine_text.fillna("")))}
    out = pd.DataFrame({"case": rows.case})
    for suffix, texts in forms.items():
        have = [i for i, (a, b) in enumerate(texts) if a.strip() and b.strip()]
        forward = minicheck_scores([texts[i] for i in have])                    # reference, then the engine's text
        back = minicheck_scores([(texts[i][1], texts[i][0]) for i in have])     # the engine's text, then the reference
        for name, values in [("mc_engine_supported", forward), ("mc_reference_supported", back),
                             ("mc_lower", np.minimum(forward, back))]:
            column = np.full(len(rows), np.nan)
            column[have] = values
            out[name + suffix] = column
    out.round(5).to_csv(path, index=False)
    return out


def minicheck() -> None:
    rows = sample_rows().merge(minicheck_sample(), on="case", how="left", validate="one_to_one")
    controls = rows[rows.source == "control"]
    rows = rows[(rows.source == "sample") & rows.sonnet_severity.notna()].reset_index(drop=True)
    compared = rows[rows.status != "deleted"].reset_index(drop=True)
    measures = {**{k: k for k in MC_SCORES}, **{f"{k}, plain text": f"{k}_plain" for k in MC_SCORES},
                "sentence distance": "distance", "passage distance": "passage_distance",
                "NLI contradiction chance": "contradiction"}
    higher_is_worse = {"distance", "passage_distance", "contradiction"}

    def wmedian(values: pd.Series, weight: np.ndarray) -> float:
        ok = values.notna().to_numpy()
        v, ww = values.to_numpy()[ok], weight[ok]
        order = np.argsort(v)
        return float(v[order][np.searchsorted(np.cumsum(ww[order]), ww.sum() / 2)]) if len(v) else float("nan")

    # The middle score at each level (sentences the engine did not leave out wholly).
    by_level = []
    for name, ks in LEVEL_GROUPS.items():
        g = compared[compared.sonnet_severity.isin(ks)]
        row = {"level": name, "sentences": len(g)}
        for label, column in measures.items():
            row[label] = wmedian(g[column].fillna(0.0) if column == "contradiction" else g[column], g.weight.to_numpy())
        for column in MC_SCORES:
            row[f"share with {column} under 0.5"] = float((g.weight * (g[column] < 0.5)).sum() / g.weight.sum())
        by_level.append(row)
    by_level.append({"level": "controls (no error)", "sentences": len(controls),
                     **{label: float(controls[column].median()) for label, column in measures.items()},
                     **{f"share with {c} under 0.5": float((controls[c] < 0.5).mean()) for c in MC_SCORES}})
    table = pd.DataFrame(by_level).set_index("level").T
    table.index.name = "what"
    table.round(4).to_csv(OUT / "minicheck-levels.csv")

    # How well each score picks out the serious levels.
    tasks = {"levels 3 and 4 from level 2": [2], "levels 3 and 4 from levels 1 and 2": [1, 2],
             "levels 3 and 4 from all others": [0, 1, 2], "level 2 and up from levels 0 and 1": None}
    auc = []
    for task, others in tasks.items():
        if others is None:
            sub = compared.assign(truth=compared.sonnet_severity >= 2)
        else:
            sub = compared[compared.sonnet_severity.isin([*others, 3, 4])].assign(truth=lambda d: d.sonnet_severity >= 3)
        for label, column in measures.items():
            sign = 1.0 if column in higher_is_worse else -1.0
            s = sub.assign(score=sign * sub[column].fillna(0.0 if column == "contradiction" else sub[column].median()))
            value, low, high = with_range(s, lambda r, m: weighted_auc(r.score.to_numpy(), r.truth.to_numpy(),
                                                                       (m * r.weight).to_numpy()))
            auc.append({"task": task, "measure": label, "sentences": len(s), "of them serious": int(s.truth.sum()),
                        "auc": value, "low": low, "high": high})
    pd.DataFrame(auc).round(4).to_csv(OUT / "minicheck-auc.csv", index=False)

    # On the explore half: does adding the scores to the chosen model's factors lower the log loss?
    chosen = json.loads((OUT / "chosen.json").read_text(encoding="utf-8"))
    mine = rows[rows.half == "explore"].reset_index(drop=True)
    recs = sorted(set(zip(mine.corpus, mine.recording)))
    fold_of = dict(zip(recs, np.random.default_rng(SEED).permutation(len(recs)) % FOLDS))
    fold = np.array([fold_of[k] for k in zip(mine.corpus, mine.recording)])
    y, w = mine.sonnet_severity.to_numpy(dtype=int), mine.weight.to_numpy()
    base = factors(mine)
    extra = mine[MC_SCORES].fillna(0.0)          # left out wholly: nothing is supported
    sets = {"the frozen model's factors": base,
            "with MiniCheck added": pd.concat([base, extra], axis=1),
            "with MiniCheck, without the embedding distances": pd.concat(
                [base.drop(columns=["distance", "passage_distance"]), extra], axis=1),
            "MiniCheck's three scores alone": extra}
    cv = []
    for name, X in sets.items():
        X = X.to_numpy(dtype=float)
        p = np.zeros((len(mine), len(LEVELS)))
        for f in range(FOLDS):
            tr = fold != f
            model = train(chosen["kind"], chosen["setting"], X[tr], y[tr], w[tr] / w[tr].mean())
            p[~tr] = chances(model, X[~tr])
        serious = p[:, 3] + p[:, 4]
        cv.append({"factors": name, "log_loss": log_loss(p, y, w),
                   "within_one": float((w * (np.abs(p.argmax(1) - y) <= 1)).sum() / w.sum()),
                   "same_level": float((w * (p.argmax(1) == y)).sum() / w.sum()),
                   "auc_serious": weighted_auc(serious, y >= 3, w)})
    pd.DataFrame(cv).round(4).to_csv(OUT / "minicheck-cv.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 200, "display.float_format", "{:.3f}".format):
        print(table.to_string()); print()
        print(pd.DataFrame(auc).to_string(index=False)); print()
        print(pd.DataFrame(cv).to_string(index=False))


def minicheck_sample_joined(which: str) -> pd.DataFrame:
    """One model's scores for the sample and the controls, texts joined the authors' way; kept."""
    path = OUT / f"minicheck-sample-{which}.csv"
    if path.exists():
        return pd.read_csv(path)
    rows = sample_rows()
    cases = pd.read_csv(JUDGE / f"{SAMPLE_NAME}.csv", dtype=str, keep_default_na=False).set_index("case")

    def shown(text: str) -> str:
        return text.lower() if all_capitals(text.split()) else text

    texts = [(shown(cases.record[c]), shown(cases.engine_wrote[c])) for c in rows.case]
    have = [i for i, (a, b) in enumerate(texts) if a.strip() and b.strip()]
    forward = minicheck_scores([texts[i] for i in have], which=which, joined=True)
    back = minicheck_scores([(texts[i][1], texts[i][0]) for i in have], which=which, joined=True)
    out = pd.DataFrame({"case": rows.case})
    for name, values in [("mc_engine_supported", forward), ("mc_reference_supported", back),
                         ("mc_lower", np.minimum(forward, back))]:
        column = np.full(len(rows), np.nan)
        column[have] = values
        out[name] = column
    out.round(5).to_csv(path, index=False)
    return out


def minicheck_models() -> None:
    """The three small MiniCheck models side by side, against Sonnet's levels."""
    base_rows = sample_rows()
    runs = {"RoBERTa, texts as a pair (the first run)": minicheck_sample()[["case", *MC_SCORES]],
            "RoBERTa": minicheck_sample_joined("roberta"), "DeBERTa": minicheck_sample_joined("deberta"),
            "Flan-T5": minicheck_sample_joined("flan-t5")}
    tasks = {"levels 3 and 4 from level 2": [2], "levels 3 and 4 from levels 1 and 2": [1, 2],
             "levels 3 and 4 from all others": [0, 1, 2], "level 2 and up from levels 0 and 1": None}
    chosen = json.loads((OUT / "chosen.json").read_text(encoding="utf-8"))

    def wmedian(values: pd.Series, weight: np.ndarray) -> float:
        ok = values.notna().to_numpy()
        v, ww = values.to_numpy()[ok], weight[ok]
        order = np.argsort(v)
        return float(v[order][np.searchsorted(np.cumsum(ww[order]), ww.sum() / 2)]) if len(v) else float("nan")

    def cross_validated(mine: pd.DataFrame, X: pd.DataFrame) -> dict:
        recs = sorted(set(zip(mine.corpus, mine.recording)))
        fold_of = dict(zip(recs, np.random.default_rng(SEED).permutation(len(recs)) % FOLDS))
        fold = np.array([fold_of[k] for k in zip(mine.corpus, mine.recording)])
        y, w = mine.sonnet_severity.to_numpy(dtype=int), mine.weight.to_numpy()
        X = X.to_numpy(dtype=float)
        p = np.zeros((len(mine), len(LEVELS)))
        for f in range(FOLDS):
            tr = fold != f
            model = train(chosen["kind"], chosen["setting"], X[tr], y[tr], w[tr] / w[tr].mean())
            p[~tr] = chances(model, X[~tr])
        return {"log_loss": log_loss(p, y, w),
                "within_one": float((w * (np.abs(p.argmax(1) - y) <= 1)).sum() / w.sum()),
                "same_level": float((w * (p.argmax(1) == y)).sum() / w.sum()),
                "auc_serious": weighted_auc(p[:, 3] + p[:, 4], y >= 3, w)}

    levels, auc, cv, lower, explore_scores = [], [], [], {}, {}
    for label, scores in runs.items():
        rows = base_rows.merge(scores, on="case", how="left", validate="one_to_one")
        controls = rows[rows.source == "control"]
        rows = rows[(rows.source == "sample") & rows.sonnet_severity.notna()].reset_index(drop=True)
        compared = rows[rows.status != "deleted"].reset_index(drop=True)
        lower[label] = compared.set_index("case").mc_lower
        for what, value in [("middle of the lower score", lambda g, w: wmedian(g.mc_lower, w)),
                            ("share with the lower score under 0.5",
                             lambda g, w: float((w * (g.mc_lower < 0.5)).sum() / w.sum()))]:
            row = {"model": label, "what": what}
            for name in ["0", "1", "2", "3", "4"]:
                g = compared[compared.sonnet_severity.isin(LEVEL_GROUPS[name])]
                row[name] = value(g, g.weight.to_numpy())
            row["controls (no error)"] = value(controls, np.ones(len(controls)))
            levels.append(row)
        for task, others in tasks.items():
            if others is None:
                sub = compared.assign(truth=compared.sonnet_severity >= 2)
            else:
                sub = compared[compared.sonnet_severity.isin([*others, 3, 4])].assign(
                    truth=lambda d: d.sonnet_severity >= 3)
            for column in MC_SCORES:
                s = sub.assign(score=-sub[column].fillna(sub[column].median()))
                value, low, high = with_range(s, lambda r, m: weighted_auc(r.score.to_numpy(), r.truth.to_numpy(),
                                                                           (m * r.weight).to_numpy()))
                auc.append({"task": task, "model": label, "score": column, "sentences": len(s),
                            "of them serious": int(s.truth.sum()), "auc": value, "low": low, "high": high})
        mine = rows[rows.half == "explore"].reset_index(drop=True)
        extra = mine[MC_SCORES].fillna(0.0)          # left out wholly: nothing is supported
        if not cv:
            cv.append({"factors": "the frozen model's factors", **cross_validated(mine, factors(mine))})
        cv.append({"factors": f"with {label} added", **cross_validated(mine, pd.concat([factors(mine), extra], axis=1))})
        explore_scores[label] = extra.add_prefix(label + " ")
    three = [explore_scores[k] for k in ["RoBERTa", "DeBERTa", "Flan-T5"]]
    cv.append({"factors": "with all three models added", **cross_validated(mine, pd.concat([factors(mine), *three], axis=1))})

    # Added after the first results were seen (5 Dec 2026): is one score's lead on the hardest task
    # clear of chance, and how do the models score error-free sentences whose two texts are identical?
    wide = base_rows.copy()
    for label, scores in runs.items():
        wide = wide.merge(scores[["case", "mc_lower"]].rename(columns={"mc_lower": label}), on="case", how="left")
    hard = wide[(wide.source == "sample") & (wide.status != "deleted") & (wide.sonnet_severity >= 2)]
    hard = hard.assign(truth=hard.sonnet_severity >= 3).reset_index(drop=True)

    def one(r: pd.DataFrame, m: np.ndarray, column: str) -> float:
        sign = 1.0 if column in ("distance", "contradiction") else -1.0
        v = r[column].fillna(0.0 if column == "contradiction" else r[column].median())
        return weighted_auc((sign * v).to_numpy(), r.truth.to_numpy(), (m * r.weight).to_numpy())

    differences = []
    for a, b in [("Flan-T5", "RoBERTa"), ("Flan-T5", "DeBERTa"), ("Flan-T5", "distance"), ("Flan-T5", "contradiction"),
                 ("RoBERTa", "distance"), ("DeBERTa", "distance")]:
        value, low, high = with_range(hard, lambda r, m: one(r, m, a) - one(r, m, b))
        differences.append({"task": "levels 3 and 4 from level 2", "first": a, "second": b,
                            "difference in auc": value, "low": low, "high": high})
    differences = pd.DataFrame(differences)
    cases = pd.read_csv(JUDGE / f"{SAMPLE_NAME}.csv", dtype=str, keep_default_na=False).set_index("case")

    def shown(text: str) -> str:
        return (text.lower() if all_capitals(text.split()) else text).strip()

    plain = wide[wide.source == "control"].reset_index(drop=True)
    same = np.array([shown(cases.record[c]) == shown(cases.engine_wrote[c]) for c in plain.case])
    no_error = pd.DataFrame([{"model": label, "controls": len(plain), "under 0.5": int((plain[label] < 0.5).sum()),
                              "with identical texts": int(same.sum()),
                              "of those, under 0.5": int((plain[label][same] < 0.5).sum()),
                              "middle score, identical texts": float(plain[label][same].median())}
                             for label in runs])
    differences.round(4).to_csv(OUT / "minicheck-models-differences.csv", index=False)
    no_error.round(4).to_csv(OUT / "minicheck-models-controls.csv", index=False)

    levels = pd.DataFrame(levels)
    auc = pd.DataFrame(auc)
    agree = pd.DataFrame(lower).corr(method="spearman")
    levels.round(4).to_csv(OUT / "minicheck-models-levels.csv", index=False)
    auc.round(4).to_csv(OUT / "minicheck-models-auc.csv", index=False)
    pd.DataFrame(cv).round(4).to_csv(OUT / "minicheck-models-cv.csv", index=False)
    agree.round(4).to_csv(OUT / "minicheck-models-agree.csv")
    with pd.option_context("display.width", 250, "display.max_rows", 200, "display.float_format", "{:.3f}".format):
        print(levels.to_string(index=False)); print()
        print(auc.to_string(index=False)); print()
        print(pd.DataFrame(cv).to_string(index=False)); print()
        print(agree.to_string())
        print(); print(differences.to_string(index=False)); print()
        print(no_error.to_string(index=False))


def own_family() -> None:
    """Plan 2 (hypothesis-tests.md, "Five more checks", 7 Dec 2026): does the Qwen judge go
    easier on the Qwen3 engine than Sonnet does? For each sampled sentence both judges
    answered, Qwen's level minus Sonnet's; the figure is its mean on Qwen3's sentences minus
    its mean on the other three main engines' sentences. Below zero: Qwen is more lenient on
    its own family's engine. Also within each of Sonnet's levels, then averaged (weighted by
    how many sentences sit at each level), so a different mix of errors does not pass for
    leniency. Plain means, as the plan says, with ranges from resampling whole recordings."""
    rows = sample_rows()
    rows = rows[(rows.source == "sample") & rows.engine.isin(MAIN)
                & rows.sonnet_severity.notna() & rows.qwen_severity.notna()].reset_index(drop=True)
    rows["d"] = rows.qwen_severity - rows.sonnet_severity

    def mean_gap(r: pd.DataFrame, m: np.ndarray, at: np.ndarray | None = None) -> float:
        own = (r.engine == "Qwen3").to_numpy()
        d = r.d.to_numpy()
        at = np.ones(len(r), bool) if at is None else at
        a, b = at & own, at & ~own
        if m[a].sum() == 0 or m[b].sum() == 0:
            return float("nan")
        return (m[a] * d[a]).sum() / m[a].sum() - (m[b] * d[b]).sum() / m[b].sum()

    def by_level(r: pd.DataFrame, m: np.ndarray) -> float:
        total = weight = 0.0
        for k in LEVELS:
            at = (r.sonnet_severity == k).to_numpy()
            g = mean_gap(r, m, at)
            if not np.isnan(g):
                total, weight = total + m[at].sum() * g, weight + m[at].sum()
        return total / weight

    out = []
    for corpus, g in [("all", rows), *rows.groupby("corpus", sort=False)]:
        g = g.reset_index(drop=True)
        own = g.engine == "Qwen3"
        for what, stat in (("Qwen3's gap minus the other engines'", mean_gap),
                           ("the same, within Sonnet's levels", by_level)):
            value, low, high = with_range(g, stat)
            out.append({"corpus": corpus, "what": what, "sentences": len(g), "qwen3_sentences": int(own.sum()),
                        "qwen_minus_sonnet_on_qwen3": g.d[own].mean(), "qwen_minus_sonnet_on_others": g.d[~own].mean(),
                        "value": value, "low": low, "high": high})
    out = pd.DataFrame(out).round(4)
    out.to_csv(OUT / "judge-own-family.csv", index=False)
    print(out.to_string(index=False))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("step", choices=["build", "passages", "measure1", "sample", "sample-more", "larger", "fit", "score", "summary", "levels", "context-sample", "context", "minicheck", "minicheck-models", "own-family"])
    ap.add_argument("corpora", nargs="*", default=CORPORA)
    ap.add_argument("--device", default="cuda", choices=["cuda", "cpu"], help="passages: where to embed")
    ap.add_argument("--batch", type=int, default=64, help="passages: texts per batch")
    ap.add_argument("--per-cell", type=int, default=1000, help="sample-more: sentences per data set x engine, both draws together")
    args = ap.parse_args()
    if args.step == "build":
        build(args.corpora)
    elif args.step == "passages":
        embed_passages(args.corpora, args.device, args.batch)
    elif args.step == "measure1":
        measure1()
    elif args.step == "sample":
        sample()
    elif args.step == "larger":
        larger()
    elif args.step == "sample-more":
        sample_more(args.per_cell)
    elif args.step == "fit":
        fit()
    elif args.step == "score":
        score()
    elif args.step == "levels":
        levels()
    elif args.step == "context-sample":
        context_sample()
    elif args.step == "context":
        context()
    elif args.step == "minicheck":
        minicheck()
    elif args.step == "minicheck-models":
        minicheck_models()
    elif args.step == "own-family":
        own_family()
    else:
        summary()
    return 0


if __name__ == "__main__":
    sys.exit(main())
