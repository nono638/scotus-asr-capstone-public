"""The text around each listening spot (tools/whose_error.py), with the disputed words blank.

For the second, text-and-sound answer on the listening page and for the LLM test
(tools/context_judge.py), so both read the same words (Noah, 24 Nov 2026).

The surrounding words are one engine's, not the record's: the record's own text could give
the record's answer away, and a machine transcript is what a real system would have. The
line itself (the eight or so words each side that the page already shows in both versions)
is kept as the page shows it, with "____" for the disputed words. Who is speaking comes
from the record's turns, shown as plain labels; no engine here labels speakers. Where the
engine disagrees with the record again about the very same words ("better recycling" for
"battery recycling", twice), the second place is shown as "[?]": it would give away which
version is the engine's, and its mishearing would count twice.

Engine: Qwen3, or the next in ENGINES where it wrote far too little or too much nearby.

Sizes, in seconds either side of the spot: "clip" (the page's longer clip), "page" (what the
page shows before the second answer), "minutes", and "whole" (the whole recording).

Kept on D:, not in git (whole recordings' transcripts): CONTEXT below.

    python tools/spot_context.py            # build, and print how it went
    python tools/spot_context.py --show 5   # and print five, to read
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lineup  # noqa: E402

CAPSTONE = Path(__file__).resolve().parent.parent
QUEUE = CAPSTONE / "findings" / "whose-error" / "queue.csv"
CONTEXT = lineup.scotus_root() / "experiments" / "whose-error-context" / "context.json"
BLANK = "____"
AGAIN = "[?]"
SIZES = {"clip": 7.0, "page": 45.0, "minutes": 180.0, "whole": None}
ENGINES = ["Qwen3", "Nemotron", "Whisper", "Parakeet"]
#: The engine's words within a minute of the spot, as a share of the record's: outside this, the next engine.
SHARE = (0.7, 1.4)


def parts(context: str) -> tuple[list[str], list[str], list[str]]:
    """The line's words before, inside and after the brackets ("^" marks an empty bracket)."""
    if "[" not in context:
        context = context.replace("^", "[]", 1)
    before, inside, after = re.fullmatch(r"(.*?)\[(.*?)\](.*)", context).groups()
    return before.split(), inside.split(), after.split()


def locate(words: list[str], context: str, times: list[float], start: float) -> tuple[int, int, int, int]:
    """Where the line is in the record's words: (line start, spot start, spot end, line end).
    The disputed words are written in the scoring's form in some lines, so only the words
    around them have to match; the place nearest the spot's time wins."""
    before, inside, after = parts(context)
    found = []
    for i in range(len(words) - len(before) + 1):
        if words[i:i + len(before)] != before:
            continue
        s = i + len(before)
        for n in range(len(inside) + 4):
            if words[s + n:s + n + len(after)] == after:
                exact = words[s:s + n] == inside
                found.append((abs(times[min(s, len(times) - 1)] - start), not exact, abs(n - len(inside)), i, s, s + n))
    if not found:
        raise ValueError(f"line not found: {context}")
    _, _, _, i, s, e = min(found)
    return i, s, e, e + len(after)


def labels(turns: list, corpus: str) -> dict:
    """Plain speaker labels. A Supreme Court record's are names; the rest are codes."""
    names = list(dict.fromkeys(t.speaker or "" for t in turns))
    if corpus == "scotus":
        return {n: n for n in names}
    out, speakers, asking = {}, 0, 0
    for n in names:
        if "_int_" in n:
            asking += 1
            out[n] = "INTERVIEWER" + (f" {asking}" if asking > 1 else "")
        else:
            speakers += 1
            out[n] = f"SPEAKER {speakers}"
    return out


class Recording:
    def __init__(self, job: dict):
        self.lined = lineup.load(job)
        self.transcript, self.words, _, _ = next(iter(self.lined.values()))
        self.times = lineup.reference_times(self.lined)
        self.turn = lineup.word_turns(self.transcript)
        self.label = labels(self.transcript.turns, job["corpus"])

    def speaker(self, word: int) -> str:
        return self.label[self.transcript.turns[self.turn[word]].speaker or ""]

    def engine_words(self, engine: str) -> list[tuple[str, int]]:
        """Each of the engine's words and the record word it goes with."""
        _, _, al, words = self.lined[engine]
        rs, hs = al.reference.source_index, al.hypothesis.source_index
        with_ref: dict[int, int] = {}
        for c in al.chunks:
            for k, j in enumerate(range(c.hyp_start, c.hyp_end)):
                if c.ref_end > c.ref_start:
                    r = min(c.ref_start + k, c.ref_end - 1)
                else:
                    r = max(c.ref_start - 1, 0)
                with_ref.setdefault(hs[j], rs[min(r, len(rs) - 1)])
        out, last = [], 0
        for i, w in enumerate(words):
            last = max(last, with_ref.get(i, last))
            out.append((w.text.strip(), last))
        return out

    def same_dispute(self, engine: str, record: str, other: str) -> set[int]:
        """The engine's words that differ from the record as this spot's two versions do."""
        _, _, al, _ = self.lined[engine]
        want = tuple(tuple(lineup.normalize_tokens(t.split(), "standard", harmonise=True).tokens) for t in (record, other))
        a, b = len(want[0]), len(want[1])
        out: set[int] = set()
        if not a or not b:
            return out      # a word on one side only: nothing to look for that is this dispute's own
        hs = al.hypothesis.source_index
        for c in al.chunks:
            if c.kind == "equal" or c.kind == "insert":
                continue
            ref, hyp = al.reference.tokens[c.ref_start:c.ref_end], al.hypothesis.tokens[c.hyp_start:c.hyp_end]
            for i in range(len(ref) - a + 1):
                for j in range(len(hyp) - b + 1):
                    if tuple(ref[i:i + a]) == want[0] and tuple(hyp[j:j + b]) == want[1]:
                        out |= {hs[c.hyp_start + k] for k in range(j, j + b)}
        return out

    def split(self, engine: str, line: tuple[int, int, int, int], hide: set[int] = frozenset()) -> tuple[list, list]:
        """The engine's words before the line and after it: none of the engine's version of
        the line itself is in either."""
        _, _, al, _ = self.lined[engine]
        rs, hs = al.reference.source_index, al.hypothesis.source_index
        t0 = next((t for t, w in enumerate(rs) if w >= line[0]), len(rs))
        t1 = next((t for t, w in enumerate(rs) if w >= line[3]), len(rs))
        left, right = 0, len(hs)
        for c in al.chunks:
            if c.ref_end <= t0:
                left = max(left, c.hyp_end)
            elif c.ref_start < t0 and c.kind == "equal":
                left = max(left, c.hyp_start + t0 - c.ref_start)
        for c in reversed(al.chunks):
            if c.ref_start >= t1:
                right = min(right, c.hyp_start)
            elif c.ref_end > t1 and c.kind == "equal":
                right = min(right, c.hyp_start + t1 - c.ref_start)
        words = [(AGAIN if k in hide else t, r) for k, (t, r) in enumerate(self.engine_words(engine))]
        # A written word on the boundary ("it's" is two scored words) belongs to the line.
        end = hs[left] if left < len(hs) else len(words)
        begin = hs[right - 1] + 1 if right else 0
        return words[:min(end, begin)], words[max(end, begin):]

    def near(self, words: list, at: float, seconds: float | None, after: bool) -> list:
        """The words within so many seconds, unbroken outward from the line."""
        if seconds is None:
            return words
        out = []
        for text, r in (words if after else reversed(words)):
            if abs(self.times[r] - at) > seconds:
                break
            out.append((text, r))
        return out if after else out[::-1]

    def passage(self, engine: str, line: tuple[int, int, int, int], seconds: float | None,
                hide: set[int] = frozenset()) -> list[dict]:
        i, s, e, stop = line
        at = self.times[min(s, len(self.times) - 1)]
        left, right = self.split(engine, line, hide)
        shown = [(t, self.speaker(r)) for t, r in self.near(left, at, seconds, False)]
        own = [(w, self.speaker(k)) for k, w in enumerate(self.words[i:s], i)]
        own.append((BLANK, self.speaker(min(s, len(self.words) - 1) if e > s or s == i else s - 1)))
        own += [(w, self.speaker(k)) for k, w in enumerate(self.words[e:stop], e)]
        if all(w == w.upper() for w, _ in own):     # EdAcc's record is all capitals
            own = [(w.lower(), who) for w, who in own]
        shown += own + [(t, self.speaker(r)) for t, r in self.near(right, at, seconds, True)]
        out: list[dict] = []
        for word, who in shown:
            if not out or out[-1]["speaker"] != who:
                out.append({"speaker": who, "text": word})
            else:
                out[-1]["text"] += " " + word
        return out

    def pick(self, line: tuple[int, int, int, int]) -> str:
        at = self.times[min(line[1], len(self.times) - 1)]
        record = sum(abs(t - at) <= 60 for t in self.times)
        for name in ENGINES:
            if name in self.lined:
                n = sum(abs(self.times[r] - at) <= 60 for _, r in self.engine_words(name))
                if SHARE[0] <= n / max(record, 1) <= SHARE[1]:
                    return name
        return next(n for n in ENGINES if n in self.lined)


def build() -> dict:
    q = pd.read_csv(QUEUE, keep_default_na=False, dtype={"recording": str})
    jobs = {(j["corpus"], j["term"], j["docket"]): j for c in q.corpus.unique() for j in lineup.recordings(c)}
    out = {}
    for key, rows in q.groupby(["corpus", "part", "recording"]):
        rec = Recording(jobs[key])
        for s in rows.itertuples():
            line = locate(rec.words, s.record_context, rec.times, float(s.start))
            engine = rec.pick(line)
            hide = rec.same_dispute(engine, " ".join(parts(s.record_context)[1]), " ".join(parts(s.engine_context)[1]))
            out[s.item] = {"engine": engine, "corpus": s.corpus, "recording": s.recording,
                           **{size: rec.passage(engine, line, sec, hide) for size, sec in SIZES.items()}}
    return dict(sorted(out.items()))


def load() -> dict:
    return json.loads(CONTEXT.read_text(encoding="utf-8"))


def text(passage: list[dict]) -> str:
    return "\n".join(f"{p['speaker']}: {p['text']}" for p in passage)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--show", type=int, default=0)
    args = ap.parse_args()
    got = build()
    CONTEXT.parent.mkdir(parents=True, exist_ok=True)
    CONTEXT.write_text(json.dumps(got, ensure_ascii=False), encoding="utf-8")
    print(f"{len(got)} spots -> {CONTEXT}")
    print("engine:", pd.Series([v["engine"] for v in got.values()]).value_counts().to_dict())
    for size in SIZES:
        n = pd.Series([len(text(v[size]).split()) for v in got.values()])
        blanks = sum(text(v[size]).count(BLANK) != 1 for v in got.values())
        again = sum(AGAIN in text(v[size]) for v in got.values())
        print(f"  {size}: words median {n.median():.0f}, {n.min()}-{n.max()}; without exactly one blank: {blanks}; "
              f"with the same dispute again: {again}")
    for k in random.Random(1).sample(list(got), args.show):
        print(f"\n## {k} ({got[k]['engine']})\n{text(got[k]['page'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
