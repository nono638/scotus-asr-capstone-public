"""How far each engine's version of a sentence moved from the record's meaning.

Word error rate counts wrong words; it cannot tell "the court would not" from "the
court would". This scores meaning instead: each sentence of the reference, and the
engine's version of it, are turned into vectors by an embedding model, and the
distance between them (1 - cosine) is the score. Chosen by the pilot of 14 Nov 2026
(findings/semantic/pilot/): EmbeddingGemma-300m with its STS prompt, float32, on the
processor, on text normalized the way the scoring is, with numbers read as whole phrases
(the standard_numbers rule: "sixty four percent" and "64%" are the same text; 15 Nov,
after the first full run showed Nemotron's spoken-out numbers flagged as changes).

The unit is the reference's own sentences (engines' punctuation is ignored), mapped
onto the engine through the word alignment line_up() already made. An engine word
is owned by the reference word it lines up with; a word the engine added belongs to
the reference word before it, so an insertion at a sentence boundary goes to the
sentence before. Sentences end at . ? ! and at a change of speaker; ones over 60
words are cut at the comma nearest every 40 words.

Each sentence gets a status:
    same       the engine's words are the reference's after normalizing: distance 0
    deleted    the engine wrote nothing for it: no distance (reported apart; some
               deletions are our pipeline's, 72bea02)
    compared   embedded and scored; "mostly_deleted" marks ones where the engine
               wrote under half as many words
and two flags the pilot showed the model needs beside it, which can be checked by eye:
    negation   a "not", "no", "never"... on one side only (as sets: "no no" = "no")
    number     the numbers differ (digits and number words, as sets)

Embedding models put a sentence and its negation close together, and once a "not"
differs Gemma's distance hardly tells a reversal from a harmless change (negation
pilot, 15 Nov 2026: AUC 0.55 on such pairs). So every compared sentence with the
negation flag is also read by an NLI model, which reads both texts together and says
whether they contradict (cross-encoder/nli-deberta-v3-base: AUC 0.87 there):
    contradiction   the chance they contradict, the larger of the two directions
                    (empty where not checked)
A flagged sentence past CONTRADICTION_LINE counts as contradicting the reference. By
hand (25 EdAcc sentences, 15 Nov): about half are reversals ("he cannot stop" -> "he can
stop"), most of the rest other real changes of meaning, a few minor ("yeah" for "no").

Never the GPU: the card is hidden before torch loads, and the process runs at below
normal priority on 12 threads, so the speech jobs on the card and their processor
work come first. Every engine in the line-up is scored (Whisper was left out from
14 Nov to 4 Dec 2026, while it was re-run; see SKIP_ENGINES).

    python tools/semantic_distance.py [corpus ...] [--dry-run] [--refresh]

Writes one file per recording to D:/scotus-corpus/experiments/semantic/<corpus>/,
skipping recordings already done, so it can be stopped and started again. With
--refresh, recordings already done are worked out again, reusing the distance and
contradiction score of every (reference, engine_text) pair that has not changed.
"""
from __future__ import annotations

import os

# Before torch is imported anywhere. "-1", not "": on Windows an empty value deletes
# the variable, and torch then sees the card (found when the assert below fired).
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

import argparse
import bisect
import re
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lineup  # noqa: E402
from scotus_asr.scoring.harmonise import join_compounds  # noqa: E402
from scotus_asr.scoring.normalize import normalize_tokens  # noqa: E402

MODEL_ID, PROMPT = "google/embeddinggemma-300m", "STS"
NLI_ID = "cross-encoder/nli-deberta-v3-base"
#: Pilot (normalized text): with Gemma's line it catches 94% of Sonnet's reversals
#: against 82.5% for Gemma alone, for 0.8 points more false alarms (29.6% vs 28.8%).
CONTRADICTION_LINE = 0.5
THREADS = 12
#: Engines left out of the run. Empty now: Whisper was here from 14 Nov to 4 Dec 2026,
#: while it was re-run.
SKIP_ENGINES: set[str] = set()
OUT = Path(r"D:\scotus-corpus\experiments\semantic")
LONG, PIECE = 60, 40

ABBREV = {"mr", "mrs", "ms", "dr", "st", "v", "vs", "no", "jr", "sr", "inc", "co", "corp", "ltd",
          "gen", "sen", "rep", "gov", "prof", "e.g", "i.e", "u.s", "u.k", "a.m", "p.m"}
END = re.compile(r"[.?!][\"')\]]*$")
NEGATION = {"not", "no", "never", "nor", "nothing", "nobody", "none", "neither", "nowhere",
            "ain't", "aint", "cannot"}
NUMBER_WORDS = set("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                   "fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty "
                   "sixty seventy eighty ninety hundred thousand million billion trillion "
                   "first second third fourth fifth half percent".split())


def ends_sentence(word: str) -> bool:
    if not END.search(word):
        return False
    bare = re.sub(r"[^\w.]", "", word).lower().rstrip(".")
    return bare not in ABBREV and not (len(bare) <= 3 and "." in bare)


def sentences(words: list[str], turns: list[int]) -> list[tuple[int, int]]:
    """Reference word ranges [start, end) of each sentence."""
    out, start = [], 0
    for i, w in enumerate(words):
        last = i == len(words) - 1
        if last or ends_sentence(w) or turns[i + 1] != turns[i]:
            out.append((start, i + 1))
            start = i + 1
    split = []
    for a, b in out:
        while b - a > LONG:
            target = a + PIECE
            commas = [k for k in range(a + 20, min(b - 10, a + LONG)) if words[k].endswith((",", ";", ":"))]
            cut = (min(commas, key=lambda k: abs(k - target)) + 1) if commas else target
            split.append((a, cut))
            a = cut
        split.append((a, b))
    return split


def owners(alignment) -> list[int]:
    """For each engine token, the reference token it belongs to."""
    own = [0] * len(alignment.hypothesis.tokens)
    for c in alignment.chunks:
        nref, nhyp = c.ref_end - c.ref_start, c.hyp_end - c.hyp_start
        for k in range(nhyp):
            own[c.hyp_start + k] = (c.ref_start + min(nref - 1, k * nref // nhyp)) if nref else max(c.ref_start - 1, 0)
    return own


#: Tokens the scoring normalizer makes from ordinary words: "oh" -> 0, "to"/"too" -> 2.
NOT_NUMBERS = {"0", "2"}


def numbers(tokens: list[str]) -> set[str]:
    """Digits and number words, as a set (see flags)."""
    return {t for t in tokens if t not in NOT_NUMBERS and (any(ch.isdigit() for ch in t) or t in NUMBER_WORDS)}


def flags(reference: str, engine: str) -> tuple[bool, bool]:
    """(negation, number): a negation word, or a number, on one side and not the other.

    By set, not count, so "no no" against "no no no" is not a negation change (EdAcc's
    rate fell from 48-73 to 34-48 per 1,000 sentences; 15 Nov). Numbers are compared
    after rows_for has normalized them as whole phrases, which took Nemotron's number
    flag from 194 to 65 per 1,000 on Earnings-22 (others 48-56). A flag points at sentences to
    read; it is not a count of wrong negations or numbers.
    """
    r, h = reference.split(), engine.split()
    return ({t for t in r if t in NEGATION} != {t for t in h if t in NEGATION}, numbers(r) != numbers(h))


def texts(reference: list[str], engine: list[str]) -> tuple[list[str], list[str]]:
    """Both sides normalized as the scoring's standard_numbers rule does, with split
    compounds joined using the words either side has (as align_words does)."""
    r = normalize_tokens(reference, "standard_numbers", harmonise=True)
    h = normalize_tokens(engine, "standard_numbers", harmonise=True)
    vocabulary = set(r.tokens) | set(h.tokens)
    return (join_compounds(r.tokens, r.source_index, vocabulary)[0],
            join_compounds(h.tokens, h.source_index, vocabulary)[0])


def rows_for(job: dict, lined: dict) -> list[dict]:
    names = [n for n in lined if n not in SKIP_ENGINES]
    first = lined[next(iter(lined))]
    transcript, ref_words, alignment, _ = first
    ref_tokens, rs = alignment.reference.tokens, alignment.reference.source_index
    times = lineup.reference_times(lined)
    turns = lineup.word_turns(transcript)
    rows = []
    for name in names:
        al = lined[name][2]
        hyp = al.hypothesis.tokens
        own = owners(al)
        matched = [False] * len(ref_tokens)
        for c in al.chunks:
            if c.kind == "equal":
                for i in range(c.ref_start, c.ref_end):
                    matched[i] = True
        hs, engine_words = al.hypothesis.source_index, lined[name][3]
        for n, (w0, w1) in enumerate(sentences(ref_words, turns)):
            t0, t1 = bisect.bisect_left(rs, w0), bisect.bisect_left(rs, w1)
            if t0 == t1:
                continue                        # nothing scored in it (set aside, or laughter)
            h0, h1 = bisect.bisect_left(own, t0), bisect.bisect_left(own, t1)
            hits = sum(matched[t0:t1])
            # The texts compared: the line-up's own tokens for the sentence. Where either
            # side has a number the other lacks, the words are normalized again with numbers
            # read as whole phrases (standard_numbers, findings/numbers/), so "sixty four
            # percent" and "64%" are the same text. Only there: rebuilding from whole
            # words moves a contraction or compound split by a sentence edge ("it's" ->
            # "it" | "is") wholly to one side, which makes false differences.
            r, h = ref_tokens[t0:t1], hyp[h0:h1]
            if numbers(r) != numbers(h):
                eng_end = hs[h1] if h1 < len(hs) else len(engine_words)
                eng_source = [w.text for w in engine_words[hs[h0]:eng_end]] if h0 < h1 else []
                r, h = texts(ref_words[w0:w1], eng_source)
            status = "same" if r == h else ("deleted" if h0 == h1 or not h else "compared")
            rows.append({
                "corpus": job["corpus"], "part": job["term"], "recording": job["docket"], "engine": name,
                "sentence": n, "start": round(times[w0], 2), "end": round(times[w1 - 1], 2),
                "ref_words": len(r), "engine_words": len(h), "matched": hits,
                "errors": (len(r) - hits) + max(0, len(h) - hits),
                "status": status, "mostly_deleted": status == "compared" and len(h) < 0.5 * len(r),
                "short": len(r) < 4,
                **dict(zip(("negation", "number"), flags(" ".join(r), " ".join(h)))),
                "reference": " ".join(r), "engine_text": " ".join(h)})
    return rows


def load_model():
    import psutil
    import torch
    try:
        psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    except (AttributeError, psutil.Error):
        os.nice(10) if hasattr(os, "nice") else None
    torch.set_num_threads(THREADS)
    assert not torch.cuda.is_available(), "the card should be hidden from this process"
    from sentence_transformers import CrossEncoder, SentenceTransformer
    return SentenceTransformer(MODEL_ID, device="cpu"), CrossEncoder(NLI_ID, device="cpu")


def contradictions(nli, rows: list[dict], known: dict | None = None) -> None:
    """The NLI check on compared rows with the negation flag; `known` maps
    (reference, engine_text) to a score already worked out. Other rows get NaN."""
    known = known or {}
    check = [r for r in rows if r["status"] == "compared" and r["negation"]]
    todo = [r for r in check if (r["reference"], r["engine_text"]) not in known]
    if todo:
        labels = {v.lower(): int(k) for k, v in nli.config.id2label.items()}
        c = labels["contradiction"]
        pairs = [(r["reference"], r["engine_text"]) for r in todo]
        probs = nli.predict(pairs + [(b, a) for a, b in pairs], batch_size=32, apply_softmax=True)
        for r, f, b in zip(todo, probs[:len(todo)], probs[len(todo):]):
            known[(r["reference"], r["engine_text"])] = round(float(max(f[c], b[c])), 4)
    checked = {id(r) for r in check}
    for r in rows:
        r["contradiction"] = known[(r["reference"], r["engine_text"])] if id(r) in checked else np.nan


def score(model, rows: list[dict], known: dict | None = None) -> None:
    """Distances for the compared rows; `known` maps (reference, engine_text) to a
    distance already worked out, so a refresh embeds only texts that changed."""
    known = known or {}
    for r in rows:
        if r["status"] == "compared" and (r["reference"], r["engine_text"]) in known:
            r["distance"] = known[(r["reference"], r["engine_text"])]
    todo = [r for r in rows if r["status"] == "compared" and "distance" not in r]
    texts = sorted({t for r in todo for t in (r["reference"], r["engine_text"])}, key=len)
    vectors = {}
    if texts:
        e = model.encode(texts, prompt_name=PROMPT, batch_size=64, normalize_embeddings=True)
        vectors = dict(zip(texts, e))
    for r in rows:
        if r["status"] == "same":
            r["distance"] = 0.0
        elif r["status"] == "deleted":
            r["distance"] = np.nan
        elif "distance" not in r:
            r["distance"] = round(float(1 - np.dot(vectors[r["reference"]], vectors[r["engine_text"]])), 5)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("corpora", nargs="*", default=list(lineup.PARTS))
    ap.add_argument("--dry-run", action="store_true", help="count sentences and texts to embed, then stop")
    ap.add_argument("--refresh", action="store_true",
                    help="redo recordings already done, reusing every distance whose texts are unchanged")
    args = ap.parse_args()
    model, nli = (None, None) if args.dry_run else load_model()
    started = time.monotonic()
    totals = Counter()
    for corpus in args.corpora:
        jobs = lineup.recordings(corpus)
        for k, job in enumerate(jobs, 1):
            out = OUT / corpus / f"{job['docket']}.csv.gz"
            known, known_c = {}, {}
            if out.exists() and not args.dry_run:
                if not args.refresh:
                    continue
                old = pd.read_csv(out, keep_default_na=False, na_values={"distance": [""], "contradiction": [""]})
                old = old[old.status == "compared"]
                known = dict(zip(zip(old.reference, old.engine_text), old.distance))
                if "contradiction" in old:
                    have = old[old.contradiction.notna()]
                    known_c = dict(zip(zip(have.reference, have.engine_text), have.contradiction))
            rows = rows_for(job, lineup.load(job))
            todo = {t for r in rows if r["status"] == "compared" and (r["reference"], r["engine_text"]) not in known
                    for t in (r["reference"], r["engine_text"])}
            totals.update({"recordings": 1, "rows": len(rows), "texts": len(todo),
                           **Counter(r["status"] for r in rows)})
            if args.dry_run:
                continue
            t = time.monotonic()
            score(model, rows, known)
            contradictions(nli, rows, known_c)
            out.parent.mkdir(parents=True, exist_ok=True)
            part = out.with_suffix(".part")
            pd.DataFrame(rows).to_csv(part, index=False, compression="gzip")
            os.replace(part, out)
            print(f"{corpus} [{k}/{len(jobs)}] {job['docket']}: {len(rows)} sentence-engine pairs, "
                  f"{len(todo)} texts in {time.monotonic() - t:.0f}s; "
                  f"{(time.monotonic() - started) / 60:.0f} min so far", flush=True)
        print(corpus, dict(totals), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
