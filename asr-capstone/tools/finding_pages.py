"""The findings as statements, each on a page of its own (Noah, 25 Nov 2026).

Findings are statements, not questions; a page opens with something to hear, then the graphs,
then the writing. The numbers and charts still come from tools/findings_page.py: a page here
says which of those findings it shows and adds the words around them. Numbers in these words
are worked out below or are {stat:...} tokens (site_stats.py), never typed in.

In a text, [words](page.html) is a link.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

import examples
import findings_page

CAPSTONE = Path(__file__).resolve().parent.parent
FINDINGS = CAPSTONE / "findings"

#: The cards a page opens with: the first choices still on the site (a rebuild can retire a
#: card), else the top cards of the section named last.
CARDS = {
    "opposite": (["scotus-001", "scotus-039"], ("scotus", "opposite")),
    "best-engine": (["scotus-002"], ("scotus", "opposite")),
    "speech-types": (["coraal-010"], ("coraal", "opposite")),
    "tidying": (["coraal-028"], ("coraal", "edits")),     # after the "done changed" moment
}
#: "See more examples" (Noah, 1 Dec 2026: "each finding should have a see more examples button ...
#: The cards should be a little bit from each dataset, and they should be the best examples of what's
#: being said"). Which card sections fit each finding, and why. The cards are those the data-set pages
#: show (fact-checked, past card_quality), in their order there (the ranking trained on Noah's ratings),
#: at most MORE_EACH from each data set; never a card the page opens with, nor one Noah rated 1-2.
MORE = {
    # A negation error is the plainest case of a transcript that says the opposite.
    "opposite": {"sections": ["opposite"],
                 "intro": "More negation errors, where the engine says the opposite of what the human transcriber heard."},
    # Each data set's own lowest-error engine still makes these errors, and it is not the same engine everywhere.
    "best-engine": {"sections": ["opposite", "fact", "invented", "edits"], "best_engine": True},
    # What goes wrong differs with the kind of speech: each data set's top cards, each of a different kind.
    "speech-types": {"sections": ["opposite", "fact", "invented", "edits"], "one_per_section": True,
                     "intro": "{each} from each kind of speech, each a different kind of error."},
    # Non-verbatim transcription is the tidying itself. Only CORAAL has such cards (no restart cards elsewhere).
    "tidying": {"sections": ["edits"],
                "intro": "More non-verbatim transcription: where the human transcript keeps the speech word for word, the engine tidies it."},
}
#: Left without a button, because no shown card exemplifies them: "normalization" (no card is about the
#: scoring rule), "human-errors" (a card is shown only when most engines back the human transcript,
#: 20 Nov), "disagreement" (cards are not picked for ambiguity; its examples are moments Noah left open)
#: and "other-studies" (the literature).
MORE_EACH = 2
#: Noah's ratings that put a card below the rest (build_site.RATING_SHIFT): not among the best examples.
LOW_RATINGS = {"1", "2"}
#: The sentence that makes the first finding's point, and what each lost word does there.
SENTENCES = {
    "scotus-001": "Losing the “and” changes nothing: the speaker said it twice. Losing the “not” says the opposite.",
    "scotus-025": "One word is missing, and it's the “not”.",
    "scotus-030": "One word is missing, and it's the “not”.",
}

#: How far apart people's transcripts of the same speech are (literature/true-and-accurate-transcripts/report.md).
HUMANS = [
    ("Careful transcripts of phone calls", 4.1, 4.5, "Glenn et al. 2010", "http://www.lrec-conf.org/proceedings/lrec2010/pdf/849_Paper.pdf"),
    ("Professionals, phone calls between strangers", 5.9, 5.9, "Xiong et al. 2016", "https://arxiv.org/abs/1610.05256"),
    ("Quick transcripts of phone calls", 9.63, 9.63, "Glenn et al. 2010", "http://www.lrec-conf.org/proceedings/lrec2010/pdf/849_Paper.pdf"),
    ("Professionals, phone calls between family", 11.3, 11.3, "Xiong et al. 2016", "https://arxiv.org/abs/1610.05256"),
]


def all_cards(pages: dict) -> dict[str, dict]:
    return {c["share"][len("card-"):-len(".html")]: c for p in pages.values() for k in p["failures"] for c in k["cards"] if c.get("share")}


def cards_for(slug: str, pages: dict, cards: dict) -> list[dict]:
    want, (corpus, section) = CARDS[slug]
    got = [cards[w] for w in want if w in cards]
    if len(got) < len(want):
        print(f"  finding {slug}: {[w for w in want if w not in cards]} no longer shown; the top {corpus} cards stand in")
        top = next(k["cards"] for k in pages[corpus]["failures"] if k["kind"] == section)
        got += [c for c in top if c not in got and c.get("clip")][:len(want) - len(got)]
    return got


def more_cards(slug: str, pages: dict, opening: list[dict], best: dict) -> dict | None:
    """The cards behind a finding's "See more examples" button (MORE), by data set; None for a finding
    with no fitting cards, or when none is left."""
    spec = MORE.get(slug)
    if not spec:
        return None
    already = {c.get("share") for c in opening if c.get("share")}
    groups = []
    for corpus, page in pages.items():
        pool = [c for k in page["failures"] if k["kind"] in spec["sections"] for c in k["cards"]
                if c.get("clip") and c.get("share") and c["share"] not in already and str(c.get("rating", "")) not in LOW_RATINGS]
        if spec.get("best_engine"):
            pool = [c for c in pool if c.get("engine") == best[corpus]["engine"]]
        picked = []
        for c in sorted(pool, key=lambda c: -c["rank"]):   # stable: a section's own order stands at equal rank
            if spec.get("one_per_section") and any(p["section"] == c["section"] for p in picked):
                continue
            picked.append(c)
            if len(picked) == MORE_EACH:
                break
        if picked:
            groups.append({"corpus": corpus, "name": page["name"], "cards": picked})
    if not groups:
        print(f"  finding {slug}: no cards for \"See more examples\"; no button")
        return None
    intro = spec.get("intro")
    if intro and "{each}" in intro:   # "Two cards from each": only while every data set has that many
        sizes = {len(g["cards"]) for g in groups}
        intro = intro.replace("{each}", {1: "One card", 2: "Two cards", 3: "Three cards"}.get(min(sizes), f"{min(sizes)} cards")
                              if len(sizes) == 1 else "The top cards")
    if spec.get("best_engine"):   # "Qwen3 on the Supreme Court and EdAcc, and Nemotron on CORAAL", from the rates
        on = lambda g: ("the " if g["corpus"] == "scotus" else "") + g["name"]
        by: dict[str, list[str]] = {}
        for g in groups:
            by.setdefault(best[g["corpus"]]["engine"], []).append(on(g))
        parts = [f"{e} on {' and '.join(names)}" for e, names in by.items()]
        intro = ("The engine with the fewest word errors on each data set still makes errors like these: "
                 + (", ".join(parts[:-1]) + ", and " + parts[-1] if len(parts) > 1 else parts[0]) + ".")
    n = sum(len(g["cards"]) for g in groups)
    shown = {g["corpus"] for g in groups}
    if len(shown) == 1:
        notes = [f"Only {groups[0]['name']} has cards of this kind so far."]
    else:
        notes = [f"{pages[c]['name']} has no cards, because its audio can't be published." for c in pages
                 if c not in shown and not any(x.get("clip") for k in pages[c]["failures"] for x in k["cards"])]
    notes.append("Taken from the top of each data set's cards, in the order its page shows them, leaving out cards the author rated low by ear.")
    return {"label": "See one more example" if n == 1 else f"See {n} more examples", "intro": intro, "notes": notes, "groups": groups}


def the_sentence(cards: dict, skip: str | None = None) -> dict:
    """The first of SENTENCES still on the site; with `skip`, another one if there is one (Transcription
    basics shows a different sentence from the home page's, Noah 25 Nov: "some duplication")."""
    for name, why in SENTENCES.items():
        if name != skip and name in cards and (s := examples.sentence(cards[name])):
            return s | {"why": why, "card": name}
    if skip:
        return the_sentence(cards)
    raise SystemExit("finding_pages: none of SENTENCES is a card any more; choose another (tools/examples.py, sentence)")


def two_transcribers() -> float:
    """How far apart Rev's two transcripts of the same ten earnings calls are (benchmark rule)."""
    t = pd.read_csv(FINDINGS / "earnings22" / "subset10-two-references.csv")
    g = t[(t.who == "Clean transcriber") & (t.reference == "verbatim") & (t.rule == "standard")]
    return 100 * g.errors.sum() / g.ref_words.sum()


def build(findings: dict, pages: dict) -> tuple[list[dict], dict]:
    """The pages in order, and the moments used elsewhere (Transcription basics)."""
    F = {f["id"]: f for s in findings["sections"] for f in s["findings"]}
    cards = all_cards(pages)
    moments = examples.build()
    sentence = the_sentence(cards)
    best = {c: min(p["big"]["rates"], key=lambda r: r["rate"]) for c, p in pages.items()}
    rate = lambda c: f"{best[c]['rate']:.1f}%"
    wer = {r["engine"]: r["rate"] for r in pages["scotus"]["big"]["rates"]}
    reversed_ = {c["engine"]: int(c["values"]["count"]) for c in F["reversals"]["chart"]["cells"] if c["dataset"] == "scotus"}
    lit = findings["literature"]
    seen = {v: sum(r["verdict"] == v for r in lit) for v in ("we see it", "we see it weaker", "we do not see it", "not comparable")}
    apart = two_transcribers()
    BASICS = ["Transcription basics", "basics.html"]
    AI, RULE = ["How AI was used", "ai.html"], ["How words are compared", "normalizer.html"]
    bars = sorted([{"label": f"{n} ({s})", "value": (lo + hi) / 2, "text": f"{lo}–{hi}%" if lo != hi else f"{lo:.1f}%", "href": u} for n, lo, hi, s, u in HUMANS]
                  + [{"label": "Earnings-22: one person word for word, one tidied up (counted here)", "value": round(apart, 1), "text": f"{apart:.1f}%"}],
                  key=lambda b: b["value"])
    out = [
        {"slug": "opposite", "title": f"A sentence can have {sentence['share']}% of its words right and say the opposite of what the speaker said",
         "short": "Mistakes differ in kind, not only in number. One lost “not” turns a sentence around, and one wrong word can change the point.",
         "cards": cards_for("opposite", pages, cards), "scored": sentence, "findings": ["reversals", "garbled"],
         "write": [f"Two engines can have the same score and do different harm. On the Supreme Court, Parakeet and Whisper have almost the same word error rate: "
                   f"{wer['Parakeet']:.2f}% and {wer['Whisper']:.2f}%. But Parakeet reversed the meaning {reversed_['Parakeet']} times, and Whisper {reversed_['Whisper']}."],
         "limits": ["An AI judge counted the reversals by reading the text. Most haven't been checked by ear.",
                    "The sentence above is one example, chosen because it's clear. Most mistakes change little."],
         "how": [BASICS, AI]},
        {"slug": "best-engine", "title": "No engine has the lowest word error rate on all four data sets",
         "short": F["error-rates"]["headline"].replace("have the lowest word error rate", "make the fewest word errors"),
         "note": "Even the engine with the fewest errors in the Supreme Court makes mistakes like this one.",
         "cards": cards_for("best-engine", pages, cards), "findings": ["error-rates"],
         "limits": ["Not every engine ran everywhere. Canary and Granite ran only on EdAcc.",
                    "The score treats the human transcript as right, and [sometimes it isn't](finding-human-errors.html).",
                    "Counting words another way [can pick another winner](finding-normalization.html)."],
         "how": [BASICS, ["What each engine is", "models.html"], RULE]},
        {"slug": "speech-types",
         "title": f"The best engine's word error rate is {rate('scotus')} on Supreme Court speech, {rate('edacc')} on accented speech and {rate('coraal')} on African American Language",
         "short": f"On company earnings calls it is {rate('earnings22')}. " + F["datasets"]["headline"],
         "cards": cards_for("speech-types", pages, cards), "findings": ["datasets"],
         "limits": ["The four collections differ in many ways at once: recording quality, accent, formality, and how carefully the human transcript was made. "
                    "This can't say which of them causes the difference."],
         "how": [["The four data sets", "explore.html"], BASICS]},
        {"slug": "tidying", "title": "When engines tidy up speech, they sometimes change its meaning",
         "short": "{stat:tidy-meaning-machine:one} of the tidy-ups we checked changed the meaning. Nothing in the transcript shows where it happened.",
         "note": "Leaving out an “um” is harmless in meeting notes. Here two engines rewrite how a man talks, and “it done changed too much” (it has already changed) becomes “it doesn't change too much”.",
         "cards": [moments["done-changed"]] + cards_for("tidying", pages, cards), "findings": ["restarts"],
         "write": ["Tidying sounds helpful, and often it is. It becomes a problem when a transcript is used as a record of what someone said. [Why that matters](basics.html#tidying)"],
         "limits": ["The chart counts one kind of tidying: words said twice and written once. It doesn't say whether each one matters.",
                    "Engines differ in design and in training, and this data can't separate the two."],
         "how": [["Language-model smoothing, with more to hear", "smoothing.html"], BASICS]},
        {"slug": "normalization", "title": "Normalization choices can change which engine has the lowest word error rate",
         "short": "Before counting errors, a rule rewrites both transcripts so that the same words match. The usual rule reads “gonna” as “going to”, so either is right. "
                  "It also reads “I'd” as “I would”, even where the speaker meant “I had”.",
         "cards": [moments["gonna"], moments["id-heard"]], "findings": ["flip", "normalizer"],
         "write": ["No rule can be neutral. “I'd” could stand for “I would” or “I had”, so a rule that spells it out has to guess. Leaving it alone means an engine that writes “I had” "
                   "for “I'd” is marked wrong for the same words.",
                   "The rule also decides whether capitals, punctuation and “um” count at all. In the Supreme Court, that choice changes the winner in most arguments, as the first chart shows."],
         "limits": ["The first chart compares only Qwen3 and Whisper, and only in the Supreme Court."],
         "how": [["The scoring rule, with examples to hear", "normalizer.html"], BASICS]},
        {"slug": "human-errors", "title": "The human transcript can be wrong too", "short": "Reading the text, an AI judge doubts the human transcript in "
         "{stat:reference-doubt-scotus} of the cases it read on the Supreme Court, and in {stat:reference-doubt-earnings22} on Earnings-22.",
         "cards": [moments["grand-injuries"]], "findings": ["reference-doubt"],
         "limits": ["The judge reads text and hears nothing. Its doubts haven't been checked by ear."],
         "how": [BASICS, AI]},
        {"slug": "disagreement", "title": "People can reasonably disagree about what was said, so no engine can be held to one person's version",
         "short": "Sometimes the sound supports more than one reading. Play these and decide for yourself.",
         "cards": [moments[k] for k in ("have-disputed", "unpaid-leave", "in-cite", "turkeys")], "findings": [],
         "bars": {"title": "How far apart people are", "intro": "Words on which one person's transcript differs from another's, for every 100 words.", "rows": bars,
                  "note": "The studies counted in different ways, so compare them loosely. The Earnings-22 pair differ mostly in style: one transcriber kept the false starts, the other left them out."},
         "write": ["In Glenn and colleagues' careful transcripts, 95% of the differences were judgment calls: contractions, fast speech and false starts. So an engine "
                   "marked against one person's transcript can hardly be expected to do better than a second careful person would."],
         "limits": ["These four were picked because the author listened and found them ambiguous. They show that it happens, not how often.",
                    "One listener isn't enough to call a moment ambiguous. [Raters' answers](rate.html) will show more."],
         "how": [BASICS, ["The human transcript can be wrong too", "finding-human-errors.html"]]},
        {"slug": "other-studies", "title": "Most of what other studies found shows up here too", "literature": True, "findings": [],
         "short": f"Of {len(lit)} findings from published studies, we see {seen['we see it']} in our data too, {seen['we see it weaker']} more weakly and "
                  f"{seen['we do not see it']} not at all; {seen['not comparable']} can't be compared.", "how": []},
    ]
    for p in out:
        p["file"] = f"finding-{p['slug']}.html"
        p["more"] = more_cards(p["slug"], pages, p.get("cards", []), best)
    return out, {"sentence": sentence, "other_sentence": the_sentence(cards, skip=sentence["card"]), "moments": moments, "cards": cards}


#: Where an old link to one finding on findings.html now leads.
def moved(pages: list[dict]) -> dict[str, str]:
    out = {f: p["file"] for p in pages for f in p.get("findings", [])}
    return out | {"literature": "finding-other-studies.html", "big-picture": "compare.html"}


#: One line on each data set, for Listen and explore.
DATASET_TEXT = {
    "scotus": "Oral arguments, with the official record as the human transcript.",
    "edacc": "Friends talking on video calls, in many accents of English.",
    "coraal": "Interviews in African American Language.",
    "earnings22": "Company earnings calls, in accented English. Text only, because its audio can't be published.",
}


def pair(card: dict | None) -> dict | None:
    """One real sentence, verbatim and tidied, with its audio: the false start in scotus-002's clip."""
    if not card:
        return None
    line = {w["who"]: w.get("w") or [] for w in card["lines"]}

    def span(words: list, first: list[str], last: str) -> list | None:
        text = [w[0] for w in words]
        a = next((i for i in range(len(text)) if text[i:i + len(first)] == first), None)
        b = next((i for i in range(a, len(text)) if text[i] == last), None) if a is not None else None
        return None if b is None else [[*w[:3], 0] for w in words[a:b + 1]]
    human = span(line.get("Record", []), ["I", "--", "I", "understand"], "Ginsburg.")
    machine = span(line.get("Whisper", []), ["I", "understand"], "Ginsburg.")
    if not human or not machine:
        print("  basics: the verbatim and tidied pair is no longer in scotus-002; left out")
        return None
    import build_site     # here, not at the top: build_site imports this module
    a, b = round(max(0.0, human[0][1] - 0.3), 2), round(max(human[-1][2], machine[-1][2]) + 0.4, 2)
    # 4 Dec 2026: in the same card as every other clip, so it has a waveform and says where it is from.
    return {"clip": card["clip"], "from": a, "to": b,
            "lines": [["Verbatim, by the court reporter", human], ["Tidied, by Whisper", machine]],
            "peaks": build_site.card_peaks({"clip": card["clip"], "view": "pair", "views": [{"key": "pair", "from": a, "to": b}]}),
            "where": card.get("where", ""), "corpus": card["corpus"], "recording": card["recording"], "start": card["start"],
            "share": card.get("share")}


def basics(shared: dict, pages: dict) -> dict:
    cards = shared["cards"]
    top = lambda corpus, section: next((f"{pages[corpus]['file']}#{k['kind']}" for k in pages[corpus]["failures"] if k["kind"] == section), None)
    share = lambda name: cards[name]["share"] if name in cards else None
    return {
        "pair": pair(cards.get("scotus-002")), "tidyCards": [shared["moments"]["done-changed"]], "scored": shared["other_sentence"],
        "names": [
            ["Substitution", "One word written as another: “interstate” for “intrastate”.", share("scotus-039") or top("scotus", "fact")],
            ["Deletion", "A word left out: “That's our position” for “That's not our position”.", share("scotus-024") or top("scotus", "opposite")],
            ["Insertion", "A word added. When whole phrases appear that nobody said, it's called a hallucination.", top("scotus", "invented")],
            ["Negation error", "A “not” lost or added, so the sentence says the opposite.", top("scotus", "opposite")],
            ["Semantic error", "A wrong word that changes a fact: a number, a place, who did what.", top("scotus", "fact")],
            ["Non-verbatim transcription", "Speech tidied or reworded without saying so.", top("coraal", "edits")],
            ["Normalization", "Rewriting both transcripts by a rule before counting, so that “gonna” and “going to” match.", "finding-normalization.html"],
        ],
    }
