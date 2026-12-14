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
import site_charts

CAPSTONE = Path(__file__).resolve().parent.parent
FINDINGS = CAPSTONE / "findings"

#: The cards a page opens with: the first choices still on the site (a rebuild can retire a
#: card), else the top cards of the section named last.
CARDS = {
    "opposite": (["scotus-001", "scotus-039"], ("scotus", "opposite")),
    "best-engine": (["scotus-002"], ("scotus", "opposite")),
    "speech-types": (["coraal-010"], ("coraal", "opposite")),
    "tidying": (["coraal-028"], ("coraal", "edits")),     # after the "done changed" moment
    # Qwen3's own errors where most of the other engines wrote the record's word: the flagged case.
    "cross-check": (["scotus-039", "scotus-024"], ("scotus", "opposite")),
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
#: Left without a button, because no shown card exemplifies them: "normalization" and "accuracy-bar"
#: (no card is about the scoring rule), "cross-check" (the cards are not grouped by which engines agree), "human-errors" (a card is shown only when most engines back the human transcript,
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


def fv_table(name: str) -> list[dict]:
    """A results table under findings/, as rows."""
    return pd.read_csv(FINDINGS / name).to_dict("records")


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
    notes.append("Taken from the top of each data set's cards, in the order its page shows them, leaving out cards the author screened by ear and marked as not interesting to show.")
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
    CHARTS = ["All the charts", "charts.html"]
    import build_site     # here, not at the top: build_site imports this module
    doubted = build_site.doubt_cases()

    def doubt(corpus: str, every_engine: bool) -> str:
        """The share of a data set's cases where the judge says the human transcript looks wrong, among
        the places every engine agreed against it or among the rest."""
        g = doubted[(doubted.corpus == corpus) & ((doubted.source == "all-agree") == every_engine)]
        share = 100 * (g.s_reference_doubt == "yes").mean()
        return f"{share:.0f}%" if share >= 10 else f"{share:.1f}%"
    # Where the engines disagree (hypothesis 10) and the 95% bar: worked out in tools/site_charts.py.
    flag, passes = site_charts.flags(), site_charts.bar()
    sc, others = flag["scotus"], [flag[c] for c in ("coraal", "earnings22", "edacc")]
    span = lambda key: f"{min(o[key] for o in others):.0f}% to {max(o[key] for o in others):.0f}%"
    half = "More than half" if min(f["caught"] for f in [sc, *others]) > 50 else "About half"
    at = lambda rule, bar_, e: f"{passes[rule][bar_][e]:.0f}%"
    low90 = min(passes[r][90][e] for r in ("benchmark", "ncra") for e in passes[r][90])
    top98 = max(passes[r][98][e] for r in ("benchmark", "ncra") for e in passes[r][98])
    written = passes["written"]
    as_written = (f"none of the {written['of']} transcripts checked reaches 95%" if written["reached"] == 0
                  else f"{written['reached']} of the {written['of']} transcripts checked reach 95%")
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
                  "It reads the Roman numeral in “Article I” as the word “I”, so an engine that writes “Article One” is marked wrong.",
         "cards": [moments["gonna"], moments["article-one"]], "findings": ["flip", "normalizer"],
         "write": ["No rule can be neutral, and no rule can be complete. Our scoring adds a fix for a Roman numeral after “Article”, “Title”, “Chapter” or “Part”. "
                   "“Count II” against “Count 2” is still counted as an error, because nobody wrote a rule for it. Scoring can't catch every difference "
                   "in how the same words are written, so some of every engine's errors are formatting, not mistakes.",
                   "The rule also decides whether capitals, punctuation and “um” count at all. In the Supreme Court, that choice changes the winner in most arguments, as the first chart shows."],
         "limits": ["The first chart compares only Qwen3 and Whisper, and only in the Supreme Court."],
         "how": [["The scoring rule, with examples to hear", "normalizer.html"], BASICS]},
        {"slug": "human-errors", "title": "The human transcript can be wrong too",
         # 12 Dec 2026: like for like. The overall shares (3% and 24%) mixed two kinds of case, and
         # Earnings-22 has far more of the kind where every engine agrees against the transcript.
         "short": f"Where every engine agreed against the human transcript, an AI judge reading the text doubts the transcript in {doubt('scotus', True)} "
                  f"of the cases on the Supreme Court and {doubt('earnings22', True)} on Earnings-22. Where only some engines differed from it, "
                  f"the judge doubts it in {doubt('scotus', False)} and {doubt('earnings22', False)}.",
         "cards": [moments["grand-injuries"]], "findings": ["reference-doubt"],
         "limits": ["The judge reads text and hears nothing. Its doubts haven't been checked by ear.",
                    "These are places the searches turned up, not a random sample of the transcript. They say where the human transcript is "
                    "doubtful, not how often it is wrong."],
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
        {"slug": "cross-check", "title": f"{half} of an engine's errors are where another engine disagrees with it",
         "short": f"On the Supreme Court, another engine wrote something else on {sc['flagged']:.1f}% of Qwen3's words, and {sc['caught']:.1f}% of "
                  f"Qwen3's errors are on those words. On the other three data sets it is {span('flagged')} of the words and {span('caught')} of the errors.",
         "note": "In each of these, Qwen3 made the error and most of the other engines wrote what the human transcript has. "
                 "Someone checking only where the engines disagree would have been sent here.",
         "cards": cards_for("cross-check", pages, cards), "findings": [], "figures": site_charts.figures(["x1", "x2", "36"]),
         "write": ["For someone correcting a machine draft, this says where to look first. If a proofreader checked only those words on the Supreme Court "
                   f"and fixed every error there, {sc['rate_left']:.1f} errors in every 100 words would be left, against {sc['rate']:.1f} before.",
                   f"The other side matters as much. About {100 - sc['caught']:.0f} in 100 of Qwen3's errors there are in places where every engine wrote "
                   "the same thing, so comparing engines can't find them.",
                   "What counts as a disagreement, and which half of the recordings to count, were fixed before anything was counted. The same count on a "
                   f"Supreme Court term kept aside until the end (2018, {flag['ot2018']['recordings']} arguments) gave {flag['ot2018']['flagged']:.1f}% of "
                   f"the words and {flag['ot2018']['caught']:.1f}% of the errors.",
                   "The engines' transcripts can also be joined into one by a fixed rule. The last chart shows how many errors that removes."],
         "limits": ["An error here is a difference from the human transcript, and [sometimes the human transcript is the one that's wrong](finding-human-errors.html).",
                    "It measures one engine, Qwen3, against the other three.",
                    "It doesn't say how serious the flagged errors are. The cases the AI judge read were chosen by whether the engines agreed, so they can't answer that.",
                    f"Where another engine wrote words and Qwen3 wrote none is also a place to check. With those, the work on the Supreme Court is {sc['work']:.1f} places for every 100 words.",
                    "The counts are from 2 December, before Nemotron's transcripts were repaired on 8 December, and haven't been made again."],
         "how": [BASICS, ["What each engine is", "models.html"], CHARTS]},
        {"slug": "accuracy-bar",
         "title": f"At a 95% accuracy bar, the best engine passes {at('benchmark', 95, 'Qwen3')} of Supreme Court arguments under one scoring rule and {at('ncra', 95, 'Qwen3')} under another",
         "short": f"The same transcripts pass or fail depending on how the words are counted. Scored exactly as the Court's transcript is written, punctuation and capitals included, {as_written}.",
         "note": "How the words are counted decides cases like these. The benchmark rule treats “gonna” and “going to” as the same words. "
                 "A rule built from the court reporters' grading guide counts the difference as an error.",
         "cards": [moments["gonna"], moments["article-one"]], "findings": [], "figures": site_charts.figures(["27", "x3", "05", "25"]),
         "write": ["A figure such as “95% accurate” means little until it says how the words were counted, and on what recordings.",
                   f"Where the bar is set matters as much as the rule. At 90%, every engine passes at least {low90:.0f}% of the arguments under either rule. "
                   f"At 98%, no engine passes more than {top98:.1f}%.",
                   f"Parakeet falls furthest between the two rules, from {at('benchmark', 95, 'Parakeet')} of arguments to {at('ncra', 95, 'Parakeet')}. "
                   "It writes contractions out in full, and only the benchmark rule lets that pass."],
         "limits": ["This is not a certification test. Both rules ignore punctuation, capitals and who is speaking, and a court reporter is graded on all three.",
                    "The second rule is this project's reading of the court reporters' grading guide. It isn't the grade an examiner would give.",
                    "Accuracy is measured against the Court's transcript, [which has errors of its own](finding-human-errors.html).",
                    "The scored-as-written figures leave out Nemotron and are from 2 December."],
         "how": [RULE, BASICS, CHARTS]},
        {"slug": "other-studies", "title": "Most of what other studies found shows up here too", "literature": True, "findings": [],
         "short": f"Of {len(lit)} findings from published studies, we see {seen['we see it']} in our data too, {seen['we see it weaker']} more weakly and "
                  f"{seen['we do not see it']} not at all; {seen['not comparable']} can't be compared.", "how": []},
    ]
    # The home page's points under its headline (Noah, 6 Dec 2026: the headline says one measure
    # is not enough, "with smaller text under it as talking points", each linking to its page).
    import audio_page
    heard = audio_page.page_data({"date": "", "pages": []})["headline"]
    rated = fv_table("overnight-2/E-weighted-serious.csv")
    rated = {r["figure"].split(":")[0]: r for r in rated if r["scope"] == "all four data sets"
             and r["weighting"] == "product of the two sampling steps" and r["figure"].endswith(": serious share")}
    pc = lambda v: f"{100 * v:.1f}%"
    points = [
        {"text": f"Parakeet and Whisper score almost the same on Supreme Court arguments, {wer['Parakeet']:.2f}% and {wer['Whisper']:.2f}% of words wrong. "
                 f"An AI judge found {reversed_['Parakeet']} places where Parakeet reversed the meaning, and {reversed_['Whisper']} for Whisper.",
         "link": "Same score, different errors", "file": "finding-opposite.html"},
        {"text": f"Set the bar at 95% accurate. The best engine passes {at('benchmark', 95, 'Qwen3')} of Supreme Court arguments under one scoring rule "
                 f"and {at('ncra', 95, 'Qwen3')} under another.",
         "link": "The bar depends on the rule", "file": "finding-accuracy-bar.html"},
        {"text": f"Seconds where people talk at once, or the speaker changes, hold {heard['words']:.0f}% of the words and {heard['errors']:.0f}% of the errors.",
         "link": "Where in the audio the errors are", "file": "audio.html"},
        {"text": f"How many errors are serious depends on who is asked. On the same {int(rated['Noah']['sentences'])} sentences, an AI judge's ratings put "
                 f"{pc(rated['Sonnet']['value'])} of error sentences at serious, and the author's put {pc(rated['Noah']['value'])} "
                 f"(95% range {pc(rated['Noah']['low'])} to {pc(rated['Noah']['high'])}).",
         "link": "The author against the AI judges", "file": "charts.html#chart-22"},
    ]
    for p in out:
        p["file"] = f"finding-{p['slug']}.html"
        p["more"] = more_cards(p["slug"], pages, p.get("cards", []), best)
    return out, {"sentence": sentence, "other_sentence": the_sentence(cards, skip=sentence["card"]), "moments": moments, "cards": cards,
                 "points": points}


#: The list on findings.html, in groups (13 Dec 2026: it was one column of a dozen titles and paragraphs,
#: with nothing to hear). The first two groups are the two halves of the home page's headline. A finding
#: in no group stops the build, so a new one can't go missing from the list.
GROUPS = [
    ("Which errors matter", ["opposite", "severity", "tidying"]),
    ("How errors are counted", ["normalization", "accuracy-bar"]),
    ("How far the human transcript can be trusted", ["human-errors", "disagreement"]),
    ("Which engine, on which speech", ["best-engine", "speech-types", "audio", "cross-check"]),
    ("Against other studies", ["other-studies"]),
]


def hear(page: dict, used: set) -> dict | None:
    """The first clip a finding's page opens with, at its shorter length: the example its line in the list plays.
    Not a clip an earlier finding in the list already plays, while the page has another."""
    cards = [c for c in page.get("cards", []) if c.get("clip")]
    for c in [c for c in cards if c["clip"] not in used] or cards:
        view = next((v for v in c.get("views", []) if v["key"] == c.get("view", "short")), None)
        if view:
            used.add(c["clip"])
            return {"clip": c["clip"], "from": view["from"], "to": view["to"], "seconds": view["label"], "title": c["title"]}
    return None


def listed(stated: list[dict], others: dict[str, dict]) -> dict:
    """findings.html's statements in the order of GROUPS, each with its group and its example to play.
    `others` are the findings with pages of their own kind (severity, audio), by the name GROUPS uses."""
    pages = {p["slug"]: p for p in stated}
    by = {s: {k: p[k] for k in ("title", "short", "file")} for s, p in pages.items()} | others
    placed = [s for _, slugs in GROUPS for s in slugs]
    if sorted(placed) != sorted(by):
        raise SystemExit(f"finding_pages: GROUPS and the findings differ: {sorted(set(placed) ^ set(by))}. Put each finding in one group.")
    used: set = set()
    return {"groups": [t for t, _ in GROUPS],
            "statements": [by[s] | {"group": t, "hear": hear(pages[s], used) if s in pages else None} for t, slugs in GROUPS for s in slugs]}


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
