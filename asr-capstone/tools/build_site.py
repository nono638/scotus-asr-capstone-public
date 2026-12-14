"""Build the project website from the findings: a front page, one page per data set,
a page comparing the data sets, and a data page.

The website leads with where speech recognition goes wrong in a way that matters,
sorted by what an error does to a reader, each named by the field's own term
(literature/error-terms-of-art.md): negation errors, semantic errors, insertions
and hallucinations, deletions, non-verbatim transcription.
The sorting leans on the machine judges' answers (findings/judge/) and is
preliminary. Every data set gets the same page, from one template: a link to the
data set, the big picture, who wrote its reference transcript, the cards, then the
numbers.

    python tools/build_data.py            # first: the data page's tables
    python tools/build_site.py            # the pages, reusing clips already cut
    python tools/build_site.py --clips    # cut the cards' clips again first

Writes site/index.html, site/<data set>.html, site/compare.html, site/smoothing.html, site/findings.html,
site/data.html and site/ai.html (how AI was used), assembled from the shared widgets in web/widget/ and the
templates in tools/site_page/, with one block of data each.

Cards: each plays about 15 and about 30 seconds, cut to fall between sentences
where it can (tools/clips.py, snap_window); clips go to site/clips/failures/ (not
in git). Supreme Court audio is public domain; EdAcc's is CC BY-SA 4.0 and
CORAAL's CC BY-NC-SA 4.0, and each page credits its corpus; Earnings-22's cards
are text only. Cutting needs the runs and the corpora on the 5090 laptop.
Published as a private claude.ai artifact, with the other pages, the clips and
site/data/ as files beside the front page. The whole-recording pages
(tools/build_explorer.py) are artifacts of their own, listed in
tools/explorer_page/published.json.
"""

from __future__ import annotations

import argparse
import io
import functools
import json
import re
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
FINDINGS = CAPSTONE / "findings"
FAILURES = FINDINGS / "failures"
SITE = CAPSTONE / "site"
WIDGETS = CAPSTONE / "web" / "widget"
PAGES = CAPSTONE / "tools" / "site_page"
CARD_CLIPS = SITE / "clips" / "failures"
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(CAPSTONE / "pipeline"))

import reference_by  # noqa: E402  (tools/, on the path above)
import catalog  # noqa: E402  (the data sets and engines: one list)
import site_stats  # noqa: E402  (every number quoted in a sentence: site_stats.fill)
import build_data  # noqa: E402  (the data page's sentence numbers: build_data.page_data)

TERMS = ["OT2010", "OT2017", "OT2021", "OT2025"]
ENGINE_NAMES = catalog.ENGINE_NAMES

#: What each data set's page says about itself. The rest of the page is the same
#: for all of them, filled from findings/.
DATASETS = {
    "scotus": {
        "name": "Supreme Court", "file": "scotus.html", "unit": "arguments",
        "engines": ["Qwen3", "Whisper", "Parakeet", "Nemotron"],
        "title": "The Supreme Court: the engines against the official record",
        # The lede is one or two sentences; "ledeMore" folds under "About this data set" (20 Nov 2026).
        "lede": "Oral arguments from four of the Court's terms (its working year, which starts each October), 2010 to 2025. Four engines transcribed them, and we checked every word against the Court's own transcript, made by a professional court reporter.",
        "ledeMore": [],
        "extras": ["odds"],
        "credit": "Supreme Court audio is public domain; the Court posts its transcripts free, with no licence stated.",
    },
    "edacc": {
        "name": "EdAcc", "file": "edacc.html", "unit": "conversations",
        "engines": ["Qwen3", "Whisper", "Parakeet", "Nemotron", "Canary", "Granite"],
        "title": "EdAcc: friends talking on video calls, in many accents of English",
        "lede": "Conversations from the Edinburgh International Accents of English Corpus. {stat:edacc-second-language:ten} of the speakers learned English as a second language.",
        "ledeMore": ["Its reference is all in capitals, with no punctuation, so only the benchmark rule is fair here."],
        "extras": ["odds"],
        "credit": "Audio: EdAcc, the Edinburgh International Accents of English Corpus (Sanabria et al. 2023), CC BY-SA 4.0, clipped.",
    },
    "coraal": {
        "name": "CORAAL", "file": "coraal.html", "unit": "interviews",
        "engines": ["Qwen3", "Whisper", "Parakeet", "Nemotron"],
        "title": "CORAAL: interviews in African American Language",
        "lede": "Sociolinguistic interviews from the Corpus of Regional African American Language, recorded in eight places and times. Its transcripts keep the speakers' own grammar, so they show when an engine rewrites it.",
        "ledeMore": ["The places and times: Rochester, New York (2016-17), Princeville, North Carolina (2003-04), Washington, DC (1968-69 and 2015-17), Detroit (1966), Atlanta (2017-18), Valdosta, Georgia (2017-19) and New York's Lower East Side (2008-09). The 1960s ones were recorded on reel-to-reel tape."],
        "extras": [],
        "credit": "Audio: CORAAL (Kendall & Farrington 2023; ROC: King et al. 2020; PRV: Rowe et al. 2018; DCB: Kendall et al. 2018), CC BY-NC-SA 4.0, clipped. Names and places are bleeped in the original recordings. Every part's authors are listed on the data page.",
    },
    "earnings22": {
        "name": "Earnings-22", "file": "earnings22.html", "unit": "calls",
        "engines": ["Qwen3", "Whisper", "Parakeet", "Nemotron"],
        "title": "Earnings-22: company earnings calls, in accented English",
        "lede": "Earnings calls from companies in 27 countries, {stat:earnings22-abroad:ten} of them outside the English-speaking world. There is no audio on this page: Rev, who made Earnings-22, states no licence for its audio.",
        "ledeMore": ["Some calls are over the phone. Rev's transcribers wrote the reference word for word, fillers and false starts included. "
                     "Four of the calls have Korean speech with an English interpreter, and the reference has only the English."],
        "extras": [],
        # Rev states no licence for the calls' audio, so no clips are cut from it.
        "clips": False,
        "credit": "Earnings-22 (Del Rio et al. 2022): transcripts CC BY-SA 4.0. Rev, who made Earnings-22, states no licence for its audio, so none of it is played here.",
    },
}
#: Where each data set comes from and who wrote its reference ("true") transcript,
#: shown in a box of its own on each page. Links checked on 29 Oct 2026.
SOURCES = {
    "scotus": {
        "home": ["supremecourt.gov: oral argument transcripts", "https://www.supremecourt.gov/oral_arguments/argument_transcript/2025"],
        "links": [["Argument audio", "https://www.supremecourt.gov/oral_arguments/argument_audio/2025"],
                  ["A transcript by Heritage (2026)", "https://www.supremecourt.gov/oral_arguments/argument_transcripts/2025/25-466_ec8f.pdf"],
                  ["A transcript by Alderson (2017)", "https://www.supremecourt.gov/oral_arguments/argument_transcripts/2016/16-399_3f14.pdf"],
                  ["Heritage Reporting Corporation", "https://www.hrcreporters.com/"]],
        # One line and a drawing of the steps up front; the quotes fold away (20 Nov 2026).
        "byShort": "Professional court reporters, from the firm the Court hires.",
        "steps": [["The argument", "heard in the courtroom"],
                  ["A court reporter", "from Heritage Reporting since the 2017 term, Alderson Reporting before"],
                  ["Posted the same day", "“considered official but subject to final review”"]],
        "by": "Professional court reporters under contract to the Court. The Court's transcripts page says: “Heritage Reporting Corporation provides the oral argument transcripts that are posted on this website on the same day an argument is heard.” Before the 2017 term it was Alderson Reporting Company; each transcript's cover page names the firm. Same-day transcripts are “considered official but subject to final review.”",
        "licence": "The audio is a U.S. government work and in the public domain. The transcripts are made by a court-reporting firm under contract and posted free by the Court, which states no licence for them.",
        "cite": "Supreme Court of the United States, oral argument audio and transcripts, 2010-2025 terms.",
    },
    "edacc": {
        "home": ["EdAcc at the University of Edinburgh", "https://groups.inf.ed.ac.uk/edacc/"],
        "links": [["Download (Edinburgh DataShare, v1.0)", "https://doi.org/10.7488/ds/7914"],
                  ["The paper (arXiv)", "https://arxiv.org/abs/2303.18110"]],
        "byShort": "Professional transcribers. The paper does not say who they were.",
        "steps": [["A video call", "friends talking, in many accents"],
                  ["Professional transcribers", "several of them, marking overlaps, noise, laughter and hesitations"],
                  ["Punctuation removed", "by the authors: the reference is all capitals"]],
        "by": "Professional transcribers; the paper does not say who. The paper says: “All conversations were manually transcribed by multiple professional transcribers,” with overlaps, noise, laughter and hesitations marked; the authors then removed punctuation. So the reference is in capitals with no punctuation, and only the benchmark rule is fair here.",
        "licence": "CC BY-SA 4.0.",
        "cite": "Sanabria, Bogoychev, Markl, Carmantini, Klejch and Bell (2023), The Edinburgh International Accents of English Corpus: Towards the Democratization of English ASR, ICASSP 2023.",
    },
    "coraal": {
        "home": ["CORAAL, the Corpus of Regional African American Language", "https://oraal.github.io/coraal"],
        "links": [["Download (University of Oregon)", "https://lingtools.uoregon.edu/coraal/"],
                  ["CORAAL user guide (PDF)", "https://lingtools.uoregon.edu/coraal/userguide/CORAALUserGuide_current.pdf"]],
        "byShort": "The CORAAL project's own team, in three rounds. They keep the grammar as spoken, not the pronunciation.",
        "steps": [["An undergraduate", "research assistant transcribes the file"],
                  ["A graduate student", "in linguistics listens to the whole file and corrects it"],
                  ["A third round", "marks names and places to be bleeped"]],
        "by": "The CORAAL project, in three rounds: an undergraduate research assistant transcribed each file, a graduate student in linguistics listened to the whole file and corrected it, and a third round marked names and places to be bleeped. The user guide says the aim is “not to make an exact, textually accurate representation of the speech”: grammar is kept as spoken (“was” for “were”), pronunciation is not.",
        "licence": "CC BY-NC-SA 4.0.",
        "cite": "Kendall and Farrington (2023), The Corpus of Regional African American Language, version 2023.06, Online Resources for African American Language Project, doi:10.7264/1ad5-6t35.",
    },
    "earnings22": {
        "home": ["Earnings-22 on GitHub (Rev)", "https://github.com/revdotcom/speech-datasets/tree/main/earnings22"],
        "links": [["The paper (arXiv)", "https://arxiv.org/abs/2203.15591"],
                  ["Rev on verbatim transcripts", "https://www.rev.com/resources/verbatim-transcription"]],
        "byShort": "Rev's own human transcribers, writing every word.",
        "steps": [["An earnings call", "a company talks investors through its results"],
                  ["Rev's transcribers", "write it verbatim: fillers, false starts and repeats included"],
                  ["Graders", "a separate group checks each transcript"]],
        "by": "Rev's own human transcription service. The paper says the files went to “our own human transcription platform”, each transcript was checked by “a separate group of graders”, and they “chose to produce verbatim transcriptions”: fillers, false starts and repeats included.",
        "licence": "Transcripts CC BY-SA 4.0. Rev, who made Earnings-22, states no licence for its audio, so none of it is played here.",
        "cite": "Del Rio, Ha, McNamara, Miller and Chandra (2022), Earnings-22: A Practical Benchmark for Accents in the Wild, arXiv:2203.15591.",
    },
}

#: Who to credit for what the pages show, and what was changed, as each licence asks.
#: CORAAL's and EdAcc's citations are the ones their own guide and data page give.
_SAME = "These and the reference text shown here are shared under the same licence."
CREDITS = {
    "scotus": {
        "name": "Supreme Court", "uses": "Audio and transcripts of oral arguments.",
        "licence": "the audio is a U.S. government work, in the public domain; the Court states no licence for the transcripts, which a court-reporting firm makes under contract",
        "licenceUrl": None, "source": ["supremecourt.gov", "https://www.supremecourt.gov/oral_arguments/"],
        "changed": "Audio cut into clips, joined into longer files or kept whole, and re-encoded at lower quality.",
        "cite": ["Supreme Court of the United States, oral argument audio and transcripts, 2010-2025 terms."],
    },
    "edacc": {
        "name": "EdAcc", "uses": "Audio and reference transcripts.",
        "licence": "CC BY-SA 4.0", "licenceUrl": "https://creativecommons.org/licenses/by-sa/4.0/",
        "source": ["Edinburgh DataShare", "https://doi.org/10.7488/ds/7914"],
        "changed": f"Audio cut into clips, joined into longer files or kept whole, and re-encoded at lower quality. {_SAME}",
        "cite": ["Sanabria, Ramon; Markl, Nina; Carmantini, Andrea; Klejch, Ondrej; Bell, Peter; Bogoychev, Nikolay. (2025). The Edinburgh International Accents of English Corpus, [dataset]. University of Edinburgh. School of Informatics. The Institute for Language, Cognition and Computation. The Centre for Speech Technology Research. https://doi.org/10.7488/ds/7914.",
                 "Sanabria, Bogoychev, Markl, Carmantini, Klejch and Bell (2023), The Edinburgh International Accents of English Corpus: Towards the Democratization of English ASR, ICASSP 2023."],
    },
    "coraal": {
        "name": "CORAAL", "uses": "Audio and reference transcripts, for non-commercial use.",
        "licence": "CC BY-NC-SA 4.0", "licenceUrl": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
        "source": ["The Online Resources for African American Language Project", "https://doi.org/10.7264/1ad5-6t35"],
        "changed": f"Audio cut into clips, joined into longer files or kept whole, and re-encoded at lower quality. Names and places are bleeped in the original recordings. {_SAME}",
        "cite": ["Kendall, Tyler and Charlie Farrington. 2023. The Corpus of Regional African American Language. Version 2023.06. Eugene, OR: The Online Resources for African American Language Project. https://doi.org/10.7264/1ad5-6t35."],
        "more": [
            "Farrington, Charlie, Tyler Kendall, Patrick Slay Brooks, Lucas Jenson, Chloe Tacata, and Jaidan McLean. 2020. The Corpus of Regional African American Language: ATL (Atlanta, GA 2017). Version 2020.05. Eugene, OR: The Online Resources for African American Language Project.",
            "Kendall, Tyler, Ralph Fasold, Charlie Farrington, Jason McLarty, Shelby Arnson, and Brooke Josler. 2018. The Corpus of Regional African American Language: DCA (Washington DC 1968). Version 2018.10.06. Eugene, OR: The Online Resources for African American Language Project.",
            "Fasold, Ralph. 1972. Tense marking in Black English: A linguistic and social analysis. Arlington, VA: Center for Applied Linguistics.",
            "Kendall, Tyler, Minnie Quartey, Charlie Farrington, Jason McLarty, Shelby Arnson, and Brooke Josler. 2018. The Corpus of Regional African American Language: DCB (Washington DC 2016). Version 2018.10.06. Eugene, OR: The Online Resources for African American Language Project.",
            "Shuy, Roger, Walt Wolfram, Charlie Farrington, Tyler Kendall, Jaidan McLean, and Chloe Tacata. 2023. The Corpus of Regional African American Language: DTA (Detroit, MI 1966). Version 2023.06. Eugene, OR: The Online Resources for African American Language Project.",
            "Shuy, Roger W., Walter A. Wolfram, and William K. Riley. 1967. Linguistic Correlates of Social Stratification in Detroit Speech. East Lansing, MI: Michigan State University.",
            "Shuy, Roger W., Walter A. Wolfram, and William K. Riley. 1968. Field Techniques in an Urban Language Study. Urban Language Series 3. Washington D.C.: Center for Applied Linguistics.",
            "Becker, Kara, Charlie Farrington, Tyler Kendall, Chloe Tacata, and Jaidan McLean. 2021. The Corpus of Regional African American Language: LES (Lower East Side, NY 2008). Version 2021.07. Eugene, OR: The Online Resources for African American Language Project.",
            "Becker, Kara. 2010. Regional dialect features on the Lower East Side of New York City: Sociophonetics, ethnicity, and identity. Ph.D. dissertation. New York, New York: New York University.",
            "Rowe, Ryan, Walt Wolfram, Tyler Kendall, Charlie Farrington, and Brooke Josler. 2018. The Corpus of Regional African American Language: PRV (Princeville, NC 2004). Version 2018.10.06. Eugene, OR: The Online Resources for African American Language.",
            "Rowe, Ryan. 2005. The development of African American English in the oldest Black town in America: Plural -s absence in Princeville, North Carolina. MA Thesis. Raleigh: North Carolina State University.",
            "King, Sharese, Charlie Farrington, Tyler Kendall, Emma Mullen, Shelby Arnson, and Lucas Jenson. 2020. The Corpus of Regional African American Language: ROC (Rochester, NY 2016). Version 2020.05. Eugene, OR: The Online Resources for African American Language Project.",
            "King, Sharese. 2018. Exploring social and linguistic diversity across African Americans from Rochester, New York. Ph.D. dissertation. Palo Alto, CA: Stanford University.",
            "Quartey, Minnie, Charlie Farrington, Tyler Kendall, Lucas Jenson, Chloe Tacata, and Jaidan McLean. 2020. The Corpus of Regional African American Language: VLD (Valdosta, GA 2017). Version 2021.07. Eugene, OR: The Online Resources for African American Language Project.",
        ],
    },
    "earnings22": {
        "name": "Earnings-22", "uses": "Reference transcripts only. Rev, who made Earnings-22, states no licence for its audio, so none of it is played here.",
        "licence": "CC BY-SA 4.0", "licenceUrl": "https://creativecommons.org/licenses/by-sa/4.0/",
        "source": ["Rev's speech-datasets on GitHub", "https://github.com/revdotcom/speech-datasets/tree/main/earnings22"],
        "changed": "The reference text is shown split by time, beside the engines' transcripts, and is shared under the same licence.",
        "cite": ["Del Rio, Ha, McNamara, Miller and Chandra (2022), Earnings-22: A Practical Benchmark for Accents in the Wild, arXiv:2203.15591."],
    },
}

#: Each data set's whole-recording page (tools/build_explorer.py), its own artifact.
EXPLORER_URLS = json.loads((CAPSTONE / "tools" / "explorer_page" / "published.json").read_text(encoding="utf-8"))     if (CAPSTONE / "tools" / "explorer_page" / "published.json").exists() else {}

PART_LABELS = {"test": "Test", "dev": "Dev", "ROC": "Rochester", "PRV": "Princeville", "DCB": "Washington DC",
               "DCA": "Washington DC 1968", "DTA": "Detroit", "ATL": "Atlanta", "VLD": "Valdosta", "LES": "Lower East Side",
               "Spanish/Portuguese": "Spanish and Portuguese"}

#: The four kinds of failure, in order of how much harm they could do to a record.
#: Named by the field's terms (literature/error-terms-of-art.md); the keys, which are
#: also folder names under findings/failures/, keep their old names.
KINDS = [
    ("meaning", "Semantic errors",
     "Substitutions that change the meaning. The engine writes something fluent that says something different from the reference transcript: a dropped “not”, a different number, another real word."),
    ("invented", "Insertions and hallucinations",
     "Insertions: words written in a pause, where the voice detector hears no speech and the reference transcript has nothing. One is a hallucination only once a listen confirms nothing was said there."),
    ("edits", "Non-verbatim transcription",
     "The engine standardizes the speech instead of writing it word for word: restarts deleted, and on CORAAL the grammar of African American Language written as standard English."),
    ("skips", "Deletions",
     "A run of deletions: a stretch of the reference transcript from one speaker left out. At least one other engine wrote it, and the voice detector hears speech there."),
]
KIND_TITLE = {k: t for k, t, _ in KINDS}


def r2(x: float) -> float:
    # Halves round up, as in the numbers pack (17.005 is 17.01, not 17.00).
    return round(x + 1e-9, 2)


def short_engine(name: str) -> str:
    """'whisper-large-v3' -> 'Whisper', as the pages name engines."""
    if name == "company":
        return "Commercial engine shipped with EdAcc"
    for short in ["Qwen3", "Whisper", "Parakeet", "Nemotron", "Canary", "Granite", "Voxtral"]:
        if name.lower().startswith(short.lower()):
            return short
    return name


def clock(seconds: float) -> str:
    h, m, s = int(seconds // 3600), int(seconds % 3600 // 60), int(seconds % 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


# ---------------------------------------------------------------------------
# The Supreme Court's own numbers, each from its file in findings/
# ---------------------------------------------------------------------------

def four_terms() -> list[dict]:
    """Each default engine's average in each term, on both rules."""
    frames = []
    # An engine can have several runs of a term, and the first found is kept. Parakeet's
    # -reread runs come first: its older runs are from before the full-stop fix.
    runs = sorted((FINDINGS / "harmonise").glob("run-*/before-after.csv"))
    rereads = [p for p in runs if "reread" in p.parent.name]
    for path in rereads + [FINDINGS / "harmonise" / "before-after.csv"] + [p for p in runs if p not in rereads]:
        t = pd.read_csv(path)
        if "term" not in t.columns:
            t["term"] = "OT2017"
            t["cases"] = 61
        frames.append(t)
    t = pd.concat(frames)
    t["engine"] = t.model.str.extract(r"^(Qwen3|Whisper|whisper|Parakeet|parakeet)", expand=False).str.capitalize()
    # A few early test runs scored only one or eight arguments.
    t = t[t.engine.notna() & t.term.isin(TERMS) & (t.cases > 20)].drop_duplicates(["engine", "term"])
    rows = []
    for rule, col in [("benchmark", "standard_after"), ("verbatim", "verbatim_after")]:
        for engine in ["Qwen3", "Whisper", "Parakeet"]:
            got = t[t.engine == engine].set_index("term")[col]
            rows.append({"engine": engine, "rule": rule, **{x: r2(got[x]) if x in got else None for x in TERMS}})
    return rows


ODDS_LABELS = {
    "word_type=legal": "A legal term",
    "near_dash": "A reporter's dash nearby (someone was cut off)",
    "word_type=name": "A name",
    "word_type=number": "A number",
    "word_type=filler": "A filler word",
    "word_type=function": "A small word (the, of, to)",
    "turn=0": "The first word after a new speaker starts",
    "turn=1-3": "1-3 words after a new speaker starts",
    "turn=4-10": "4-10 words after a new speaker starts",
    "disfluency_near": "A filler or repeated word nearby",
    "rate": "Each extra word per second of speech",
    "role=justice": "Spoken by a justice, not a lawyer",
}


def odds_label(key: str) -> str | None:
    """A plain label for a term of the error model; engines are against Qwen3."""
    if key.startswith("engine="):
        return f"{short_engine(key.split('=', 1)[1])} instead of Qwen3"
    return ODDS_LABELS.get(key)


def odds_table(t: pd.DataFrame) -> dict:
    t = t.set_index("term")
    return {k: {"v": round(t.loc[k, "odds_ratio"], 2), "lo": round(t.loc[k, "ci_low"], 2),
                "hi": round(t.loc[k, "ci_high"], 2)} for k in t.index if odds_label(k)}


def refit_date() -> str:
    """When the main error model was last fitted, from the first line of its README."""
    first = (FINDINGS / "error-model" / "README.md").read_text(encoding="utf-8").splitlines()[0]
    m = re.search(r"re-fitted (\d{1,2} \w+)", first)
    return m.group(1) if m else "November"


def refit_note() -> str:
    """The seven-engine Supreme Court fit (2017 term), done again on the repaired
    transcripts, and the same fit with Parakeet left out: one plain paragraph."""
    folder = FINDINGS / "error-model"
    odds = pd.read_csv(folder / "odds-ratios-scotus.csv").set_index("term").odds_ratio
    nopk = pd.read_csv(folder / "without-parakeet" / "odds-ratios-scotus.csv").set_index("term").odds_ratio
    r2s = pd.read_csv(folder / "variance-explained.csv")
    r2s = r2s[r2s.corpus == "scotus"].set_index("model").mcfadden_r2_beyond_recording
    keys = ["turn=0", "near_dash", "word_type=legal"]
    return (f"The bars are the three engines that ran every term, fitted on 23 October, before Nemotron joined "
            f"(it is not in the error model). The same model with all "
            f"seven engines on the 2017 term was fitted again on {refit_date()}, after the repairs to the "
            f"engines' transcripts, and the pattern held: the first word after a new speaker starts has "
            f"{odds['turn=0']:.1f} times the odds of a miss, a word near a reporter's dash {odds['near_dash']:.1f} times "
            f"and a legal term {odds['word_type=legal']:.1f} times, and what is going on around a word accounts for "
            f"{100 * r2s['conditions']:.0f}% of what the recording leaves unexplained, which engine wrote it "
            f"{100 * r2s['engine']:.1f}% (McFadden's pseudo R²). It holds with Parakeet "
            f"left out too (its old fault struck after full stops, often where a speaker changes): "
            f"{', '.join(f'{nopk[k]:.1f}' for k in keys[:2])} and {nopk[keys[2]]:.1f}. "
            f"From findings/error-model/odds-ratios-scotus.csv and without-parakeet/.")


def error_model(corpus: str) -> dict:
    """The odds-ratio bars: by term on the Supreme Court, one set on EdAcc."""
    refit = ""
    if corpus == "scotus":
        folder = FINDINGS / "error-model" / "three-engines-by-term"
        modes = [("all-four", "All four terms")] + [(t, t.replace("OT", "")) for t in TERMS]
        values = {m: odds_table(pd.read_csv(folder / f"odds-ratios-{m}.csv")) for m, _ in modes}
        r2s = pd.read_csv(folder / "variance-explained.csv")
        source = "Odds ratios with 95% intervals from findings/error-model/three-engines-by-term/. Association, not cause; the record decides what counts as a dash or a change of speaker. Fitted on 23 October, before the November repairs to some engines' transcripts; when the seven-engine 2017 model was fitted again after them, every headline figure moved by less than its own interval."
        refit = refit_note()
    else:
        modes = [(corpus, "Test split")]
        values = {corpus: odds_table(pd.read_csv(FINDINGS / "error-model" / f"odds-ratios-{corpus}.csv"))}
        r2s = pd.read_csv(FINDINGS / "error-model" / "variance-explained.csv")
        source = (f"Odds ratios with 95% intervals from findings/error-model/odds-ratios-{corpus}.csv, the test split. "
                  f"Association, not cause. First fitted on 16 October and again on {refit_date()}; not yet fitted again on "
                  f"the 13 November re-decodes of Canary and Granite. Nemotron is not in this model.")
    fit = {m: {row.model: row.mcfadden_r2_beyond_recording for row in r2s[r2s.corpus == m].itertuples()}
           for m, _ in modes}
    first = values[modes[0][0]]
    order = sorted(first, key=lambda k: -first[k]["v"])
    return {"rows": [{"key": k, "label": odds_label(k)} for k in order], "modes": modes,
            "values": values, "fit": fit, "source": source, "refit": refit}


# ---------------------------------------------------------------------------
# What every data set has: error rates, coverage, failures
# ---------------------------------------------------------------------------

def scores(corpus: str) -> dict:
    """Error rates by engine and part, in the same shape for every data set."""
    if corpus == "scotus":
        # Every engine from the one table the paper uses (tools/build_data.py), so
        # Nemotron, added 10 November, is scored exactly as the others are. The mean
        # over all arguments comes from the unrounded rates, not the term figures.
        t = pd.read_csv(FINDINGS / "recordings.csv", dtype={"recording": str})
        t = t[(t.corpus == "scotus") & t.part.isin(TERMS)]
        rows = []
        for engine in DATASETS["scotus"]["engines"]:
            got = t[t.engine == engine]
            # Errors over every reference word, as the chart's hint says and as the other data
            # sets are scored; it was a mean of the arguments' rates (Qwen3 4.45 against 4.35
            # pooled; fact-check 14 Nov 2026). Unrounded until shown, so 4.446 is not rounded twice.
            errs = got.substituted + got.dropped + got.added
            pooled = lambda m: 100 * errs[m].sum() / got.reference_words[m].sum()
            rows.append({"engine": engine, "rule": "benchmark",
                         **{x: r2(pooled(got.part == x)) if (got.part == x).any() else None for x in TERMS},
                         "all": r2(pooled(got.part.notna())) if len(got) else None})
        rows.sort(key=lambda r: (r["all"] is None, r["all"] or 0))
        return {"rules": [["benchmark", "Benchmark rule"]],
                "parts": [{"key": t, "label": t.replace("OT", "")} for t in TERMS] + [{"key": "all", "label": "All four"}],
                "rows": rows, "digits": 2,
                "intro": "Word error rate (WER): errors over every reference word, pooled over the arguments, in percent, by term, scored on normalized text (the benchmark rule: case, punctuation and fillers ignored). Click a heading to sort.",
                "source": "From findings/recordings.csv (tools/build_data.py), with the October scoring fixes."}
    # The same benchmark rule as the Supreme Court's, fixes included (tools/benchmark_tables.py).
    t = pd.read_csv(FINDINGS / corpus / "benchmark.csv")
    keys = [p for p in dict.fromkeys(t.part) if p != "all"]
    rows = []
    for engine in dict.fromkeys(t.engine):
        got = t[t.engine == engine].set_index("part").benchmark
        rows.append({"engine": engine, "rule": "benchmark",
                     **{p: r2(got[p]) if p in got else None for p in keys + ["all"]}})
    rows.sort(key=lambda r: (r["all"] is None, r["all"] or 0))
    labels = {**PART_LABELS, "test": "Test (as published)"} if corpus == "edacc" else PART_LABELS
    return {"rules": [["benchmark", "Benchmark rule"]],
            "parts": [{"key": p, "label": labels.get(p, p)} for p in keys]
                     + [{"key": "all", "label": "All"}],
            "rows": rows, "digits": 2,
            "intro": "Word error rate (WER): errors over every reference word, pooled, in percent, scored on normalized text (the benchmark rule: case, punctuation and fillers ignored). Click a heading to sort.",
            "source": f"From findings/{corpus}/benchmark.csv (tools/benchmark_tables.py), with the October scoring fixes."}


def scotus_coverage() -> list[dict]:
    """Every Supreme Court term, and how far each default engine has got through it."""
    import clips
    cases = [f for f in clips.cases_dir().iterdir() if f.is_dir() and f.name.startswith("OT")]
    per_term: dict[str, int] = {}
    for f in cases:
        per_term[f.name[:6]] = per_term.get(f.name[:6], 0) + 1
    # A re-argued case has a folder in each term it was argued in.
    terms_of: dict[str, set[str]] = {}
    for f in cases:
        terms_of.setdefault(f.name.split("_")[1], set()).add(f.name[:6])

    def done(run: str, engine_file: str) -> set[tuple[str, str]]:
        """(docket, term) for every finished transcript in a run."""
        asr = clips.runs_dir() / run / "asr"
        out = set()
        for p in asr.glob(f"*.{engine_file}*.json") if asr.exists() else []:
            name = p.name.split(".")[0]
            docket, _, term = name.partition("_")
            for t in ([term] if term else sorted(terms_of.get(docket, []))):
                out.add((docket, t))
        return out

    engines = {
        # Parakeet: the -reread runs (findings/parakeet-stall/).
        "Parakeet": done("run-scotus250-parakeet-reread", "parakeet") | done("run-20260924-064733-reread", "parakeet"),
        "Whisper": done("run-scotus250-whisper", "whisper") | done("run-20260918-035220", "whisper"),
        "Qwen3": done("run-scotus250-qwen3-reread", "Qwen3") | done("run-20260921-051927-reread", "Qwen3"),
        "Nemotron": done("run-scotus250-nemotron-3300s-fallback", "Nemotron"),
    }
    return [{"key": term, "label": term.replace("OT", ""), "n": per_term[term],
             "note": "by telephone" if term == "OT2020" else "",
             "done": {e: min(per_term[term], sum(1 for d, t in got if t == term)) for e, got in engines.items()}}
            for term in sorted(per_term)]


def coverage(corpus: str) -> dict:
    spec = DATASETS[corpus]
    if corpus == "scotus":
        return {"cells": scotus_coverage(), "engines": ["Parakeet", "Whisper", "Qwen3", "Nemotron"], "unit": "arguments",
                "clickable": True,
                "intro": "Every term of arguments on disk, and how far each of the four default engines has got."}
    import lineup
    root = lineup.corpus_root(corpus)
    index = [json.loads(line) for line in (root / "recordings.jsonl").read_text(encoding="utf-8").splitlines()]
    models = [lineup.model_run(name, root / "runs" / run) for name, run in lineup.OTHER_RUNS[corpus].items()]
    have = {m.name: m.recordings() for m in models}
    cells = []
    for part in dict.fromkeys(e["split"] for e in index):
        ids = {e["id"] for e in index if e["split"] == part}
        cells.append({"key": part, "label": PART_LABELS.get(part, part), "n": len(ids), "note": "",
                      "done": {m: len(ids & have[m]) for m in spec["engines"]}})
    return {"cells": cells, "engines": spec["engines"], "unit": spec["unit"], "clickable": False,
            "intro": f"Each part of {spec['name']} on disk, and how far each engine has got."}


#: Kinds whose counts mean different things by subkind are shown subkind by
#: subkind, per hour. Meaning changes: a lost "not" or a wrong number is nearly
#: always a real change of meaning; most "other word" swaps are plain mishearings
#: that leave the sentence garbled, so that column is an upper bound.
SUBKIND_COLUMNS = {
    "meaning": [("negation", "Negations lost or added"), ("number", "Number substitutions"),
                ("word", "Other substitutions (upper bound)")],
    "edits": [("dialect_changed", "African American Language grammar standardized"), ("restarts_dropped", "Restart deletions")],
}


def kind_counts(kind: str, corpus: str) -> dict | None:
    """Cases per hour by engine for one kind on one data set, pooled over its parts."""
    path = FAILURES / kind / "counts.csv"
    if not path.exists():
        return None
    t = pd.read_csv(path)
    t = t[t.corpus == corpus]
    if "candidates" not in t.columns and "skips" in t.columns:
        t = t.rename(columns={"skips": "candidates"})
    if t.empty or "candidates" not in t.columns:
        return None
    # A column only where this data set has something in it (no dialect features
    # are looked for outside CORAAL).
    subkinds = [(k, label) for k, label in SUBKIND_COLUMNS.get(kind, []) if t[k].sum() > 0]
    g = t.groupby("engine", sort=False)[["hours", "candidates"] + [k for k, _ in subkinds]].sum().reset_index()
    rows = []
    for r in g.to_dict("records"):
        row = {"engine": r["engine"], "hours": round(r["hours"], 1), "n": int(r["candidates"]),
               "perHour": round(r["candidates"] / r["hours"], 2)}
        row.update({k: round(r[k] / r["hours"], 2) for k, _ in subkinds})
        rows.append(row)
    if subkinds:
        columns = ([{"key": "engine", "label": "Engine"}]
                   + [{"key": k, "label": f"{label}, per hour", "num": True, "digits": 2} for k, label in subkinds]
                   + [{"key": "hours", "label": "Hours of audio", "num": True}])
        return {"columns": columns, "rows": rows, "sort": {"key": subkinds[0][0], "dir": -1}}
    return {"columns": [{"key": "engine", "label": "Engine"},
                        {"key": "n", "label": "Found by the rules", "num": True},
                        {"key": "hours", "label": "Hours of audio", "num": True},
                        {"key": "perHour", "label": "Per hour", "num": True, "digits": 1}],
            "rows": rows, "sort": {"key": "perHour", "dir": -1}}


#: The features of African American Language grammar the edits finder looks
#: for, in plain words, most common first. Features found fewer than 50 times
#: in the record are left off the page: too few for a rate.
FEATURES = {
    "zero-copula": "No “is” or “are”: “they working”",
    "negative-concord": "Double negative: “didn't do nothing”",
    "was-levelling": "“We was”, “they was”",
    "aint": "“Ain't”",
    "third-person-s": "Verb without -s: “she help”",
    "habitual-be": "Habitual be: “we be walking”",
}


def dialect_rates(corpus: str) -> dict | None:
    """On CORAAL, how often each engine rewrote each feature of the speakers' grammar."""
    path = FAILURES / "edits" / "dialect-rates.csv"
    if corpus != "coraal" or not path.exists():
        return None
    t = pd.read_csv(path)
    t = t[(t.component == "all") & t.feature.isin(FEATURES)]
    engines = DATASETS[corpus]["engines"]
    rows = []
    for feature, label in FEATURES.items():
        got = t[t.feature == feature].set_index("engine")
        if got.empty or got.in_record.max() < 50:
            continue
        rows.append({"feature": label, "n": int(got.in_record.max()),
                     **{e: float(got.loc[e, "standardised_pct"]) for e in engines if e in got.index}})
    return {"intro": "Where the reference transcript keeps a feature of African American Language grammar, how often each engine standardized it (wrote it as standard English), in percent. The rest of the time it kept it, or misheard the words altogether.",
            "columns": [{"key": "feature", "label": "In the reference transcript"},
                        {"key": "n", "label": "Times", "num": True}]
                       + [{"key": e, "label": f"{e} standardized", "num": True, "digits": 0} for e in engines],
            "rows": rows, "sort": None}


#: The rule counts behind each section, per hour: what the Python rules found,
#: before any judge or ear has looked. "Another word" is left out: most of those
#: are plain mishearings, so its count says little.
#: Runs of deletions were left out of the tables 14-17 Nov 2026: a check found many came
#: from how we ran Whisper and Parakeet (findings/failures/skips/implementation-check-2026-11-14.md),
#: and Noah's rule is that a result even partly caused by our pipeline is not shown. Back
#: once both were run again with the faults fixed, except site_stats.DELETIONS_HELD.
#: "Negations lost or added", not "errors" (17 Nov 2026): the rule counts negation words that
#: differ, and Sonnet calls about 6 in 10 of them reversals (Noah found the old label illogical).
CLASS_COLUMNS = [("opposite", "Negations lost or added"), ("fact", "Number substitutions"),
                 ("invented", "Insertions in silence"), ("skips", "Runs of deletions"),
                 ("edits", "Non-verbatim edits")]


def class_rates(corpus: str) -> dict:
    """Each engine's rule-found cases per hour, one column per section."""
    def per_engine(kind: str, cols: list[str]) -> pd.DataFrame:
        t = pd.read_csv(FAILURES / kind / "counts.csv")
        t = t[t.corpus == corpus]
        return t.groupby("engine", sort=False)[["hours"] + cols].sum()
    meaning = per_engine("meaning", ["negation", "number"])
    invented = per_engine("invented", ["candidates"])
    skips = per_engine("skips", ["candidates"])
    edits = per_engine("edits", ["dialect_changed", "restarts_dropped"])
    rows = []
    for engine in DATASETS[corpus]["engines"]:
        if engine not in meaning.index:
            continue
        hours = meaning.loc[engine, "hours"]
        row = {"engine": engine, "hours": round(hours, 1),
               "opposite": meaning.loc[engine, "negation"] / hours, "fact": meaning.loc[engine, "number"] / hours,
               "invented": invented.loc[engine, "candidates"] / hours if engine in invented.index else None,
               "skips": skips.loc[engine, "candidates"] / hours
               if engine in skips.index and (corpus, engine) not in site_stats.DELETIONS_HELD else None,
               "edits": (edits.loc[engine, "dialect_changed"] + edits.loc[engine, "restarts_dropped"]) / hours
               if engine in edits.index else None}
        rows.append({k: (round(v, 2) if isinstance(v, float) else v) for k, v in row.items()})
    return {"columns": [{"key": "engine", "label": "Engine"}]
                       + [{"key": k, "label": f"{label}, per hour", "num": True, "digits": 2} for k, label in CLASS_COLUMNS]
                       + [{"key": "hours", "label": "Hours", "num": True}],
            "rows": rows, "sort": {"key": "opposite", "dir": -1}}


def overall_rates(corpus: str) -> list[dict]:
    """One error rate per engine over the whole data set (the benchmark rule)."""
    s = scores(corpus)
    return [{"engine": r["engine"], "rate": r["all"]} for r in s["rows"] if r.get("all") is not None]


def chart_rates(corpus: str) -> list[dict]:
    """overall_rates(), from the same unrounded rates as the Findings page. The benchmark tables
    keep two decimals, and rounding those again put CORAAL's Qwen3 at 12.8% here against 12.7%
    on Findings (12.747%; 24 Nov 2026)."""
    import findings_page
    exact = findings_page.LEADERS.get(corpus, {}).get("rates", {})
    return [r | {"rate": round(float(exact[r["engine"]]), 4) if r["engine"] in exact else r["rate"]}
            for r in overall_rates(corpus)]


def opposite_share(corpus: str, engine: str | None = None) -> dict:
    """Of the rule's "not" cases Sonnet judged, how many it says reverse the meaning
    (one engine's own cases when engine is given)."""
    t = own_cases()
    t = t[(t.corpus == corpus) & (t.kind == "meaning") & (t.subkind == "negation") & (t.s_meaning != "")]
    if engine is not None:
        t = t[t.engine == engine]
    n = len(t)
    return {"n": n, "opposite": int((t.s_meaning == "opposite").sum()),
            "share": round(100 * (t.s_meaning == "opposite").mean(), 0) if n else None,
            # Every verdict, since "not a reversal" is mostly not "harmless" (17 Nov 2026).
            "verdicts": {v: int((t.s_meaning == v).sum()) for v in VERDICTS}}


#: Sonnet's meaning verdicts, from a reversal down to no change.
VERDICTS = ("opposite", "changed", "garbled", "reworded", "same")


#: Said after every count taken from the judge's answers.
BY_TEXT = "That is judged from the text by a language model, not yet checked by ear."


def and_list(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def opposite_tally(corpus: str, recordings: str) -> str:
    """How many meaning cases Sonnet called "opposite", engine by engine, over the
    whole data set (every engine on a page ran every recording), most first. Each
    engine's own cases only (own_cases)."""
    t = own_cases()
    t = t[(t.corpus == corpus) & (t.kind == "meaning") & (t.s_meaning == "opposite")]
    t = t[t.engine.isin(DATASETS[corpus]["engines"])]
    if t.empty:
        return ""
    every = t.groupby("engine").size().sort_values(ascending=False, kind="stable")
    nots = t[t.subkind == "negation"].groupby("engine").size().reindex(every.index, fill_value=0)
    counts = [f"{n} for {e}" if i else f"{n} times for {e}" for i, (e, n) in enumerate(every.items())]
    return (f"In all {recordings}, Claude Sonnet says the engine's words reverse the meaning {and_list(counts)}; "
            f"a lost or added “not” is {and_list([str(n) for n in nots])} of them. {BY_TEXT}")


def reference_doubt(corpus: str) -> str:
    """The share of judged cases where Sonnet says the reference itself looks wrong,
    here and on the other data sets. Every case doubt_cases() keeps, the shared spots included:
    they are where the reference is most often in doubt."""
    t = doubt_cases()
    share = lambda c, v: 100 * (t[t.corpus == c].s_reference_doubt == v).mean()
    others = [f"{DATASETS[c]['name']} {share(c, 'yes'):.0f}%" for c in DATASETS if c != corpus]
    return (f"Claude Sonnet, reading each case the searches found here, says the reference itself looks wrong in "
            f"{share(corpus, 'yes'):.0f}% of them, and maybe wrong in another {share(corpus, 'maybe'):.0f}%. "
            f"On the other data sets: {and_list(others)}. {BY_TEXT}")


# ---------------------------------------------------------------------------
# The failure cards: one shortlisted case each, with a clip to hear
# ---------------------------------------------------------------------------

def split_context(text: str, fallback: str) -> dict:
    """'before [the words] after' -> the reference line of a card."""
    m = re.match(r"^(.*?)\[(.*?)\](.*)$", text or "")
    if not m:
        return {"before": "", "mark": fallback, "after": ""}
    return {"before": m.group(1).strip(), "mark": m.group(2).strip(), "after": m.group(3).strip()}


def quote(text: str, most: int = 40) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= most else text[:most - 1].rstrip() + "…"


def card_title(kind: str, r) -> str:
    """Who wrote what, the human first (Noah, 20 Nov 2026).

    Titles used to say "Qwen3 substituted x for y", which takes the human transcript as a
    ground truth everyone would agree on. They now say what each side wrote, and leave the
    judging to the caption and the reader's ear.
    """
    record, wrote = quote(r.record), quote(r.engine_wrote)
    person = reference_by.who(str(getattr(r, "corpus", "")))
    Person = person[0].upper() + person[1:]
    if kind == "invented":
        return f"{r.engine} wrote “{wrote}” in a pause, where {person} wrote nothing"
    if kind in ("meaning", "edits"):
        if wrote and not record:   # a word added, e.g. "not" (18 Nov)
            return f"{r.engine} wrote “{wrote}”, where {person} wrote nothing"
        return f"{Person} wrote “{record}”; {r.engine} wrote “{wrote}”" if wrote else \
               f"{Person} wrote “{record}”; {r.engine} wrote nothing there"
    # "Clear": at least one other engine wrote 80% of the words and the voice detector hears
    # speech there (findings/failures/skips/README.md); nobody has checked it by ear.
    n = len(str(r.record).split())
    return f"{Person} and other engines wrote {n} words here; {r.engine} wrote none"


def card_where(corpus: str, job: dict, start: float) -> str:
    import clips
    at = f"{clock(start)} into the recording"
    if corpus == "scotus":
        docket = job["docket"].split("_")[0]
        return f"{clips.case_name(docket, job['term'])}, No. {docket}, {job['term'].replace('OT', '')} term, {at}"
    if corpus == "coraal":
        place = PART_LABELS.get(job["term"], job["term"])
        return f"{place} interview {job['docket']}, {at}"
    if corpus == "earnings22":
        return f"Earnings call {job['docket']} ({job['term']} region), {at}"
    return f"EdAcc conversation {job['docket']} ({job['term']} split), {at}"


def plain(word: str) -> str:
    return re.sub(r"[^a-z0-9']", "", word.lower())


def word_forms(words: list[str], tokens: list[str], source_index: list[int]) -> list[str]:
    """The normalized form of each word: its tokens, joined ("" where it has none)."""
    forms: list[list[str]] = [[] for _ in words]
    for token, i in zip(tokens, source_index):
        forms[i].append(token)
    return [" ".join(form) for form in forms]


def sparse_forms(words: list[str], tokens: list[str], source_index: list[int]) -> dict[str, str]:
    """Each word's normalized form, kept only where the page cannot work it out itself.

    The pages' "Show normalized text" box shows every word as the benchmark rule scores
    it. Most words only lose their capitals and punctuation, and the page does that on
    its own (the same rule as plain(), written again in compare.js and explorer.js).
    This lists the rest by the word's position: a filler that normalizes to nothing
    (""), "don't" as "do not", "twenty" as "20". A word with a letter outside plain
    ASCII is always listed, so the page's rule and Python's never have to agree on one.
    """
    forms = word_forms(words, tokens, source_index)
    return {str(i): form for i, (word, form) in enumerate(zip(words, forms))
            if not word.isascii() or form != plain(word)}


def normalized_forms(words: list[str]) -> dict[str, str]:
    """sparse_forms() for words as written, normalized the way the line-ups are
    (the benchmark rule with the harmonise fixes), one word at a time. The line-ups
    also join neighbours such as "health care" when another transcript of the same
    recording writes "healthcare"; a card does not have the recording's other words
    to hand, so that one step is left out here."""
    from scotus_asr.scoring.normalize import normalize_tokens
    got = normalize_tokens(words, "standard", harmonise=True)
    return sparse_forms(words, got.tokens, got.source_index)


def with_normalized(line: dict) -> dict:
    """A card's line with what "Show normalized text" needs: `n` beside timed words,
    `norm` beside a record line that is plain text (before, mark, after)."""
    from scotus_asr.scoring.normalize import normalize_tokens
    if "w" in line:
        return line | {"n": normalized_forms([item[0] for item in line["w"]])}
    if "mark" in line:
        text = lambda s: normalize_tokens(str(s).split(), "standard", harmonise=True).text
        return line | {"norm": {k: text(line.get(k, "")) for k in ("before", "mark", "after")}}
    return line


def find_passage(words: list[str], times: list[float], record: str, near: float) -> set[int]:
    """The indexes of the record's words a case is about, found by their text.

    The case gives the words (`record`) and the engine's time; the same words can
    come up more than once in a window, so the copy closest in time wins.
    """
    want = [plain(w) for w in str(record or "").split() if plain(w)]
    if not want:
        return set()
    flat = [plain(w) for w in words]
    hits = [i for i in range(len(flat) - len(want) + 1)
            if flat[i:i + len(want)] == want and abs(times[i] - near) < 40]
    if not hits:
        return set()
    best = min(hits, key=lambda i: abs(times[i] - near))
    return set(range(best, best + len(want)))


def make_card(kind: str, r, jobs: dict, explanation: str, score: float, notes: list[str] | None = None) -> dict | None:
    """Cut the clip for one case and lay out its card.

    The clip runs about LONG seconds and ends between sentences where it can
    (clips.snap_window); a shorter stretch of about SHORT seconds inside it is
    the first thing played. Both buttons say how long they really are.
    """
    import clips
    import lineup
    import soundfile as sf
    job = jobs.get((r.part, r.recording))
    if job is None:
        print(f"  card: {r.corpus} {r.recording} not found; left out")
        return None
    lined = lineup.load(job)
    start, end = float(r.start), float(r.end)
    right = [e for e in str(r.others_right or "").split() if e in lined and e != r.engine]
    other = right[:1] or [e for e in ("Qwen3", "Whisper", "Parakeet") if e in lined and e != r.engine][:1]
    shown = [r.engine] + other
    duration = sf.info(job["audio"]).duration
    breaks = clips.sentence_breaks([lined[e][3] for e in shown])
    long_a, long_b = clips.snap_window(start, end, clips.LONG, breaks, duration)
    short_a, short_b = clips.snap_window(start, end, clips.SHORT, breaks, duration)
    a, b = min(long_a, short_a), max(long_b, short_b)
    clip = None
    if DATASETS[r.corpus].get("clips", True):
        clip = f"clips/failures/{r.corpus}/{kind}-{r.recording}-{r.engine}-{int(start * 10)}.mp3"
        clips.cut_clip(job["audio"], a, b, SITE / clip)

    def line(engine: str) -> dict:
        _, _, al, words = lined[engine]
        hs = al.hypothesis.source_index
        off = {hs[h] for c in al.chunks if c.kind != "equal" for h in range(c.hyp_start, c.hyp_end)}
        if engine == r.engine:
            # The case's own words, too: "would" for "wouldn't" lines up as "would"
            # against "would not", so only the missing "not" counts as different.
            off |= {i for i, w in enumerate(words)
                    if w.start is not None and start - 0.05 <= w.start <= end + 0.05}
        timed = clips.timed_words(words, a, b, off)
        if engine == r.engine and not marked:
            # An insertion: the record has no words at the spot, so nothing in it can be the
            # passage. The engine's own added words are (item 2, as timed_reference marks the
            # record's), so the page circles them and not a bigger difference elsewhere in the
            # clip. 6 Dec 2026: the "Trevor Burrus" card circled the same name written five
            # seconds earlier, outside the short clip, and left its own words pale.
            for item in timed:
                if len(item) > 3 and start - 0.06 <= item[1] + a <= end + 0.06:
                    item[3] = 2
        return {"who": engine, "w": clips.join_hyphen_pieces(timed) if engine == "Whisper" else timed}

    ref_words = lined[r.engine][1]
    times = lineup.reference_times(lined)
    marked = find_passage(ref_words, times, r.record, start)
    # The reference line says what it is and who transcribed it (tools/reference_by.py).
    record = reference_by.reference_line(r.corpus, job["docket"], job.get("term"),
                                         w=clips.timed_reference(ref_words, times, a, b, marked))
    if not record["w"]:
        del record["w"]
        record.update(split_context(r.record_context, r.record))
    has_audio = clip is not None
    short_from, short_to, long_to = round(short_a - a, 2), round(short_b - a, 2), round(b - a, 2)
    short_label = f"{round(short_to - short_from)} seconds" if has_audio else "Shorter passage"
    long_label = f"{round(long_to)} seconds" if has_audio else "Longer passage"
    return {
        "kind": kind, **type_fields(kind), "title": card_title(kind, r),
        "where": card_where(r.corpus, job, start), "explanation": explanation,
        "notes": notes or [],
        "heard": str(getattr(r, "heard", "no")).lower() == "yes",
        "clip": clip, "view": "short",
        "views": [{"key": "short", "label": short_label, "from": short_from, "to": short_to},
                  {"key": "long", "label": long_label, "from": 0.0, "to": long_to}],
        # The card's own engine is shown; the engine for comparison sits behind a
        # click (Noah, 13 Nov: two engines side by side read as two findings).
        "lines": [record, line(r.engine)] + [line(e) | ({"note": "wrote at least half of these reference words exactly"}
                                                        if e in right else {}) for e in other],
        "score": score,
        "corpus": r.corpus, "part": r.part, "recording": r.recording, "engine": r.engine,
        "start": round(start, 2),
        # Where the card's own words are in the clip, in seconds from its start (6 Dec 2026).
        "at": [round(start - a, 2), round(end - a, 2)],
    }


#: A probed stretch is "written in full" when the better clip has at least this share of the missing
#: words, and "left out again" under PROBE_AGAIN (findings_page.py says both from here).
PROBE_FULL, PROBE_AGAIN = 0.85, 0.40


def probe_rows() -> tuple[pd.DataFrame, int]:
    """The re-decode probe's rows (findings/audit/probe.csv) for the stretches the skip
    search still finds, with `best` (the better clip's share of the missing words) and
    `outcome`; and how many were probed in all. Later repairs dropped some stretches, and
    a dropped one is no longer a deletion to explain (fact-check fn-17). A probe row
    matches a current stretch of the same recording and engine starting within 2 s: the
    timing repairs moved starts a little. Used by this page and tools/findings_page.py,
    so the two cannot disagree."""
    p = pd.read_csv(FINDINGS / "audit" / "probe.csv")
    probed = len(p)
    now = pd.read_csv(FAILURES / "skips" / "candidates.csv", usecols=["corpus", "recording", "engine", "start"])
    now["recording"] = now.recording.astype(str)
    p["recording"] = p.recording.astype(str)
    starts = now.groupby(["corpus", "recording", "engine"]).start.apply(np.array).to_dict()
    near = [len(starts.get((r.corpus, r.recording, r.engine), [])) > 0
            and np.abs(starts[(r.corpus, r.recording, r.engine)] - r.start).min() <= 2.0 for r in p.itertuples()]
    p = p[near].copy()
    p["best"] = p[["share_a", "share_b"]].max(axis=1)
    p["outcome"] = np.where(p.best >= PROBE_FULL, "written in full", np.where(p.best < PROBE_AGAIN, "left out again", "partly written"))
    return p, probed



#: How the cards are grouped: by what the error does to someone reading the
#: transcript. Preliminary: it leans on the machine judges' answers
#: (findings/judge/), and none of the cases has been checked by ear yet.
#: The titles are the field's terms; under each, a headline sentence in plain words
#: (shown large), the definition with its source (smaller), and the caveats (folded
#: under "More about this"). People found the pages too much reading (13 Nov), so the
#: headline alone should say what the error does to a reader. The sources are in
#: literature/error-terms-of-art.md. The keys are also the pages' #anchors.
SECTIONS = [
    # 14 Dec 2026: "Reversals of meaning", not "Negation errors" (Noah: "I'm OK with reversals of meaning.
    # To me, that's basically synonymous with negation errors"): some of what is counted has no "not" in it.
    ("opposite", "Reversals of meaning",
     "The engine says the opposite of what the human transcriber heard.",
     "A “not” dropped or added, or “can” for “can't”, {stat:reads-smoothly=often} in a sentence that still reads smoothly. "
     "Ellis and colleagues (2025) call it an error that changes “a positive to a negative, or vice-versa”. A rule finds the candidates, "
     "and Claude Sonnet, judging from the text, says {stat:opposite-share-{c}:ten} of them here reverse the meaning of the human transcript.",
     ""),
    ("fact", "Semantic errors",
     "A word or a number differs from the human transcript, and the engine's sentence can still read as if nothing were wrong.",
     "This is a substitution that changes the meaning: a different number, or another real word that changes what happened. "
     "The serious ones, as Claude Sonnet judges them from the text, come to {stat:fact-hour-{c}} for each engine.",
     ""),
    ("invented", "Insertions and hallucinations",
     "Words appear in a pause, where the voice detector, software that marks where someone is speaking, hears no speech. "
     "When nothing at all was said there, the added text is called a hallucination.",
     "An insertion is a word the engine wrote where the human transcript has nothing. The ones in a pause come to "
     "{stat:invented-hour-{c}} for each engine here. A hallucination is the serious kind: fluent text that “did not exist in any form in the underlying audio” "
     "(Koenecke et al. 2024).",
     "Claude Sonnet, judging from the text, reads {stat:invented-talk-{c}:ten} as the talk carrying on. It thinks the "
     "human transcript itself may have left out real speech in {stat:invented-doubt-{c}} of them. So we call none of them a "
     "hallucination until a listen confirms nothing was said there."),
    ("skips", "Deletions",
     "The engine leaves out a stretch the human transcript has, and in {stat:gap-hidden-{c}:ten} its text reads on with no sign of the gap.",
     "A deletion is a word in the human transcript that the engine did not write. These are runs of five or more, where at least "
     "one other engine wrote the words and the voice detector hears speech.",
     "Often they are not a failure to hear: given that minute alone as a fresh clip, the same engine wrote the words in "
     "full for {stat:probe-{c}} of the stretches tried here. So many of these deletions come from transcribing a long "
     "recording in one pass or in joined pieces, and each card says what the engine wrote when given its minute alone."),
    ("edits", "Non-verbatim transcription",
     "Where the human transcript keeps the speech word for word, the engine tidies it: {restart_engine} writes "
     "{stat:restarts-once-{c}:ten} of {the_reference}'s restarts only once.",
     "Restarts and fillers get deleted. On CORAAL, the grammar of African American Language gets rewritten as standard "
     "English (Heuser et al. 2024).",
     ""),
]
#: The same headlines on the front page, which covers every data set: its numbers are
#: per data set, beside each kind.
FRONT_HEADS = {
    "opposite": "The engine says the opposite of what the human transcriber heard.",
    "fact": "A word or a number differs from the human transcript, and the engine's sentence {stat:reads-smoothly-changed=often} still reads as if nothing were wrong.",
    "invented": "Words appear in a pause, where the voice detector hears no speech.",
    "skips": "The engine leaves out a stretch the human transcript has, and {stat:gap-hidden-all:ten} times its text reads on with no sign of the gap.",
    "edits": "Where the human transcript keeps the speech word for word, the engine tidies it.",
}


def for_corpus(text: str, corpus: str) -> str:
    """A section's sentence with this data set's statistics named in it."""
    if "{restart_engine}" in text:
        text = text.replace("{restart_engine}", site_stats.get(f"restarts-once-{corpus}").engine)
    # "the record" on the Supreme Court's page, "the reference transcript" on the others (12 Dec 2026).
    text = text.replace("{the_reference}", reference_by.name(corpus))
    return text.replace("-{c}", f"-{corpus}")


SECTION_TITLE = {k: t for k, t, *_ in SECTIONS}
#: 4 Dec 2026 (Noah: "each card should say 'error type: ...' and then the error type, like a
#: negation error. Each error type should have a standardized hover text that explains what
#: it is."). One name and one definition per type, the same on every card of that type; the
#: card's top line reads "Error type: negation error" and the definition opens on hover, tap
#: or keyboard focus (web/widget/cards.js, kindLine). The terms are the field's (11 Nov).
#: The words are Claude's, from the sections' own definitions above. The cards under
#: "Insertions and hallucinations" are typed "insertion": none is called a hallucination
#: until a listen confirms nothing was said there.
ERROR_TYPES = {
    "opposite": ("negation error",
                 "A “not” lost or added, or “can” written for “can't”, so the engine's sentence says the opposite of "
                 "the human transcript. A few of these cards are another word that turns the sentence around, with no "
                 "“not” involved. Ellis and colleagues (2025) call it an error that changes “a positive to a "
                 "negative, or vice-versa”."),
    "fact": ("semantic error",
             "A substitution that changes the meaning: the engine wrote a different number, or another real word "
             "that changes what happened."),
    "invented": ("insertion",
                 "Words the engine wrote where the human transcript has nothing. The ones on these cards fall in a "
                 "pause, where the voice detector hears no speech. An insertion is called a hallucination only when "
                 "nothing at all was said there (Koenecke et al. 2024)."),
    "skips": ("deletion",
              "Words in the human transcript that the engine did not write. The ones on these cards are runs of "
              "five or more words that at least one other engine wrote, where the voice detector hears speech."),
    "edits": ("non-verbatim transcription",
              "The engine tidies the speech instead of writing it word for word: a restart written once, a filler "
              "left out, or the grammar of African American Language rewritten as standard English."),
}
#: A card made without a section (KINDS) falls back to its kind's type.
KIND_TYPE = {"meaning": "fact", "invented": "invented", "edits": "edits", "skips": "skips"}


def type_fields(key_or_label: str) -> dict:
    """A card's top line: {"kindLabel", "kindTip"} for a section, a kind or a type's own name;
    for any other label (a finding page's "Hard to settle"), the label alone."""
    key = KIND_TYPE.get(key_or_label, key_or_label)
    if key not in ERROR_TYPES:
        key = next((k for k, (name, _) in ERROR_TYPES.items() if name == str(key_or_label).lower()), None)
    if key is None:
        return {"kindLabel": key_or_label}
    name, tip = ERROR_TYPES[key]
    return {"kindLabel": name, "kindTip": tip}
#: How often each kind happens on this data set, in a visible line under the kind's headline
#: (3 Dec 2026, Noah: "do the five changes"; reports/ASR site design research.md, 2 and 3).
#: The cards are picked to be striking, and readers judge how common a thing is from the
#: examples they see (Zillmann et al. 1996), so the rate sits beside the examples. Each line
#: says who counted or judged it, in the sentence and not only in the box. Rates are written
#: in whole numbers (site_stats.Stat.in_words); the box has the exact figure.
OFTEN = {
    # 14 Dec 2026: the rate is every reversal the judge found, and some were not found by the
    # negation rule; the line now says how many were.
    "opposite": "How often here: about {stat:opposite-hour-{c}:words} for each engine, as judged from the text by "
                "Claude Sonnet, an AI model. That counts every place it says the meaning is reversed: "
                "{stat:opposite-by-negation-{c}:count} were found by the rule for a lost or added “not”, the rest by the rule "
                "for a substituted word or number.",
    "fact": "How often here: a serious one about {stat:fact-hour-{c}:words} for each engine, as judged from the text by "
            "Claude Sonnet. Across the four data sets, it said the engine's sentence still read naturally in "
            "{stat:reads-smoothly-changed:count} such changes it was asked about.",
    "invented": "How often here: about {stat:invented-hour-{c}:words} for each engine, counted by a rule and not yet "
                "checked by ear.",
    "skips": "How often here: about {stat:skips-hour-{c}:words} for each engine{held}, counted by a rule. Whether the "
             "text reads on is Claude Sonnet's judgement from the text: {stat:gap-hidden-{c}:count} stretches.",
    "edits": "How often here: about {stat:edits-hour-{c}:words} for each engine, counted by a rule. A restart is a word "
             "or short phrase said twice in a row.",
}


def often(section: str, corpus: str) -> str:
    """A kind's "How often here" line for one data set."""
    # Deletion rates leave out an engine whose deletions are partly ours (site_stats.DELETIONS_HELD).
    held = section == "skips" and any(c == corpus for c, _ in site_stats.DELETIONS_HELD)
    return for_corpus(OFTEN[section].replace("{held}", " not held back" if held else ""), corpus)
#: The "Where it goes wrong" section's opening: headline, one line, a drawing of how a card
#: gets made (tools/site_page/dataset.html), the rest folded (20 Nov 2026).
WRONG_INTRO = {
    "head": "The likely errors that would change what a reader takes away from the transcript.",
    "detail": "Each card is a place where an engine and the human transcript disagree. The human transcript is the "
              "better bet there, not a certainty, so listen and judge.",
    # 3 Dec 2026: said before the first card, with the key to the marks (dataset.html).
    "picked": "The cards are picked to be clear and worth hearing, not as a random sample, so each kind says how "
              "often it happens.",
    "serious": "Claude Sonnet rates {serious} cards on this page as a wrong detail or worse.",
}
#: A data set whose audio may not be played has no cards (a card needs audio: Noah, 14 Nov 2026).
NO_AUDIO_INTRO = "No cards on this page: a card is for hearing an error, and Rev, who made Earnings-22, states no licence for its audio."
NO_AUDIO_MORE = ("Every case the searches list is in the data table, and every call can be read on the whole-call "
                 "text page.")
#: How the pages describe the judging and the picking, so every page says the same thing. Folded
#: under "How the cards were picked". Rewritten 20 Nov 2026: the order is now the card-picking
#: ensemble's, not weight first, and a card needs most other engines to agree with the record.
JUDGE_NOTE = [
    "An AI judge, Claude Sonnet, read every case the searches list (restart deletions are only counted). For each "
    "one it said what the difference does to the meaning, how serious that is, and how much rides on what the "
    "speaker was saying: money, a legal point or what happened to someone, before small talk. It judged the "
    "subject, never how casually something was said.",
    "A spot where nothing is at stake never becomes a card. Within a section, the order comes from a "
    "machine-learning model trained on the author's interest screening, by ear, of {stat:card-model-rated} error "
    "spots: four fitted models whose rankings are averaged. The author marked each spot from 1 to 5 for how "
    "interesting it would be to show. That screening only picks and orders the cards; it is not a rating of how "
    "serious an error is. A card the author has screened moves up or down with that mark. "
    "The author has listened to many of these cards; each says whether it has been checked by ear.",
    "A card is shown only when more than half of the other engines wrote what the human transcript has. Where most "
    "engines agree against it, the human may be the one who slipped, and we have not analysed those cases yet.",
    "On 12 November 2026 every card was fact-checked by AI against each engine's full text around the spot, to "
    "make sure the error is the engine's and not our own cutting, joining or timing of the audio; about a third "
    "were taken down. A second AI judge, Qwen 3.8, has read most of the cases but not all, so its answers are "
    "not used for these cards; its ratings of a random sample are on the severity page.",
    "The counts on this page include every error, weighty or not. Names spelled differently, missing speaker "
    "labels, capitals, punctuation and fillers (“uh”, “um”, “hm”) are left out on purpose.",
]
SUBKIND_LABELS = {"negation": "negation (a “not” lost or added)", "number": "a number substitution",
                  "word": "a word substitution", "dialect_changed": "African American Language grammar standardized",
                  "restarts_dropped": "restart deletion"}
JUDGE = FINDINGS / "judge"
CASE_KEY = ["corpus", "part", "recording", "engine", "kind", "subkind", "start"]
#: Cards per section on one page (four shown, the rest behind "Show more").
PER_SECTION = 12
#: At most this many of them from the hand-read shortlists, so every section also
#: shows what the judges found across all the cases (Sonnet has read every one).
HAND_MOST = 8
#: The judge's weight answer (prompt 0.7: how much rides on what is being said, 0-3).
#: A case with no answer counts as everyday talk; 0 (no content) is never a card.
UNKNOWN_WEIGHT = 1.0
#: The front page's headliners need at least this weight.
FRONT_MIN_WEIGHT = 2
#: Noah's own rating of a card's spot, by ear (tools/screen_spots.py), moves it within its
#: section (18 Nov 2026, findings/screening/card-model.md): 4 up half a weight step, 5 a
#: whole one, 1-2 below every card not rated down. "Our bug" or "can't make out the audio"
#: takes the card off. The weight shown and its floors stay Sonnet's. The cards he hasn't
#: heard are ordered by the card-picking ensemble (ensemble_score, 20 Nov 2026).
RATING_SHIFT = {"5": 100, "4": 50, "3": 0, "2": -1000, "1": -1000}
RATING_OFF = {"bug", "inaudible"}
_ratings: dict | None = None


def noah_rating(case: str | None) -> tuple[str, str]:
    """(interest 1-5 or "", label) Noah gave the spot holding this case, or ("", "")."""
    global _ratings
    if _ratings is None:
        import screen_spots
        sp = pd.read_csv(FINDINGS / "spots" / "spots.csv", dtype=str, keep_default_na=False, usecols=["id", "cases"])
        holder = {c: i for i, cs in zip(sp.id, sp.cases) for c in cs.split()}
        lab = screen_spots.labels().set_index("spot")
        _ratings = {c: (lab.at[s, "interest"], lab.at[s, "label"]) for c, s in holder.items() if s in lab.index}
    return _ratings.get(case or "", ("", ""))


#: The card-picking ensemble (20 Nov 2026, findings/screening/card-model-log.md): four
#: models fitted on Noah's ratings, each spot's percentile rank within its data set averaged
#: (tools/card_scores.py). It replaced weight-first ranking, which sat at chance within a data
#: set on 74 card candidates drawn at random. A case the ensemble has no score for (not a
#: card candidate) gets UNSCORED, below every scored one.
CARD_SCORES = FINDINGS / "screening" / "card-scores.csv"
UNSCORED = 0.0
_ensemble: dict | None = None


def ensemble_score(case: str | None) -> float:
    """The ensemble's score (0-1, within the data set) of the spot holding this case."""
    global _ensemble
    if _ensemble is None:
        t = pd.read_csv(CARD_SCORES, dtype={"cases": str}, keep_default_na=False) if CARD_SCORES.exists() else None
        _ensemble = {} if t is None else {c: float(e) for cs, e in zip(t.cases, t.ensemble) for c in cs.split()}
    return _ensemble.get(case or "", UNSCORED)
#: Whether the pages show the Qwen judge's answers. Off while its file holds only part of
#: full-v1's cases (tools/run_qwen_judge.ps1): a page would show them as if Qwen had read
#: everything. On 14 Dec 2026 the run is stopped, not going, with about 8,400 cases unread,
#: and the pages say "has read most of the cases but not all". With this off, judged()
#: never reads that file, so the cards, the data page and the whole-recording pages
#: all go by Sonnet alone. Turn it on once Qwen has read every case.
SHOW_QWEN = False
_judged = None


def read_growing_csv(path: Path) -> pd.DataFrame:
    """A CSV another program may be adding to (the Qwen judge runs for days): a
    last row caught half-written is left out rather than stopping the build."""
    text = path.read_text(encoding="utf-8")
    for _ in range(5):
        try:
            return pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)
        except pd.errors.ParserError:
            text = text[:text.rstrip("\r\n").rfind("\n") + 1]
    raise SystemExit(f"Can't read {path.name}, even without its last rows.")


def judge_answers(file: str, ask: str, prefix: str) -> pd.DataFrame:
    """One judge's answers to one question, a column per field, one row per case."""
    t = read_growing_csv(JUDGE / file)
    t = t[(t.ask == ask) & (t.valid == "True")]
    rows = []
    for c, a in zip(t.case, t.answer):
        try:
            rows.append({"case": c, **{prefix + k: v for k, v in json.loads(a).items()}})
        except json.JSONDecodeError:
            pass   # the last answer, cut off while being written
    return pd.DataFrame(rows).drop_duplicates("case", keep="last") if rows else pd.DataFrame({"case": []})


def judged() -> pd.DataFrame:
    """Every failure case (judge/full-v1.csv), with what Sonnet and Qwen said about it."""
    global _judged
    if _judged is None:
        import lineup
        full =pd.read_csv(JUDGE / "full-v1.csv", dtype=str, keep_default_na=False)
        if "not_counted" not in full:
            full["not_counted"] = ""
        # Whisper's split hyphens ("dope [-themed]"), joined back for showing.
        w = full.engine == "Whisper"
        full.loc[w, "engine_context"] = full.loc[w, "engine_context"].map(lineup.join_split_hyphens)
        piece = w & full.engine_wrote.str.match(r"-[\w$]")
        full.loc[piece, "engine_wrote"] = full.loc[piece, "engine_context"].str.extract(r"\[([^\]]*)\]", expand=False) \
            .fillna(full.loc[piece, "engine_wrote"])
        full.loc[w, "engine_wrote"] = full.loc[w, "engine_wrote"].map(lineup.join_split_hyphens)
        # The meaning search's engine_wrote kept only the words it lined up, so a word
        # inside the spot could drop out ("$2 billion," for "$2 .5 billion,"; fixed in
        # find_meaning_changes.py for its next run). engine_context has the whole spot
        # in [brackets]: shown instead wherever it holds every word of engine_wrote in order.
        full["engine_wrote"] = [whole_spot(wrote, context) for wrote, context in zip(full.engine_wrote, full.engine_context)]
        # Whisper's timings also split numbers: "$2 .5", "140 ,000", "28 %".
        for col in ("engine_wrote", "engine_context"):
            full.loc[w, col] = full.loc[w, col].map(join_number_pieces)
        asks = [("answers-claude-sonnet-5-5-full-v1.csv", "meaning", "s_"),
                ("answers-claude-sonnet-5-5-full-v1.csv", "story", "story_"),
                ("answers-claude-sonnet-5-5-full-v1.csv", "weight", "w_")]
        if SHOW_QWEN:
            asks.insert(1, ("answers-qwen3.8-27b-full-v1.csv", "meaning", "q_"))
        for file, ask, prefix in asks:
            full = full.merge(judge_answers(file, ask, prefix), on="case", how="left")
        if not SHOW_QWEN:
            full["q_meaning"] = ""
            full["q_severity"] = ""
        full["start"] = full.start.astype(float).round(2)
        full["s_severity"] = pd.to_numeric(full.s_severity, errors="coerce")
        full["story_example"] = pd.to_numeric(full.story_example, errors="coerce")
        full["w_weight"] = pd.to_numeric(full.get("w_weight"), errors="coerce")
        text = [c for c in full.columns if c not in ("start", "s_severity", "story_example", "w_weight")]
        full[text] = full[text].fillna("")
        _judged = full
    return _judged


def counted() -> pd.DataFrame:
    """The cases the searches still find: rows marked not_counted were dropped by later
    repairs (Nemotron joining, the set-aside fix, re-timing, the aligner repair) and are
    kept in full-v1.csv only so their answers are not lost."""
    t = judged()
    return t[t.not_counted == ""]


def doubt_cases() -> pd.DataFrame:
    """The cases every "the reference looks wrong" share counts over: counted cases the judge
    read, less engines still being judged and cases whose engine words are only "hm" (no
    longer errors under the "hm" rule). One filter for the findings page, the data-set
    pages' box and its folded detail (21 Nov 2026, code review: the three had drifted)."""
    import findings_page
    t = counted()
    return t[(t.s_meaning != "") & ~t.engine.isin(findings_page.PENDING) & ~t.engine_wrote.map(findings_page.only_hm)]


def own_cases() -> pd.DataFrame:
    """Counted cases that belong to one engine. A spot where every engine wrote the same
    thing against the reference (source "all-agree") is filed under one engine only so
    it is shown once; it is not that engine's error, so a count by engine leaves it out.
    Counting it made the lowest-error engine look like the one that reverses meaning most
    (Qwen3 on the Supreme Court, Whisper elsewhere; found 12 Nov 2026,
    findings/audit/claims-site.csv)."""
    t = counted()
    return t[t.source != "all-agree"]


def whole_spot(wrote: str, context: str) -> str:
    """The engine's words at a spot, taken from the [bracketed] part of its context
    when that has more words and every word of `wrote` in the same order."""
    m = re.search(r"\[([^\]]*)\]", context or "")
    if not m:
        return wrote
    spot, have = m.group(1).split(), str(wrote).split()
    if len(spot) <= len(have):
        return wrote
    rest = iter(spot)
    return " ".join(spot) if all(word in rest for word in have) else wrote


_NUMBER_PIECE = re.compile(r"(?<=\d) (?=[.,]\d)|(?<=\d) (?=%)")


def join_number_pieces(text: str) -> str:
    """Whisper text with its split numbers joined back: "$2 .5" is "$2.5", "28 %" is "28%"."""
    return _NUMBER_PIECE.sub("", str(text))


def section_of(kind: str, subkind: str, sonnet: str) -> str:
    if kind != "meaning":
        return kind
    if sonnet == "opposite" or (not sonnet and subkind == "negation"):
        return "opposite"
    return "fact"


#: What found a card, in words, by (kind, subkind): the searches' own short names
#: ("phrase", "short", "whole-turn") meant nothing to a reader, and an insertion's "word"
#: was shown as "a word substitution" (fact-check 14 Nov 2026).
RULE_LABELS = {
    ("meaning", "negation"): "a lost or added “not”", ("meaning", "number"): "a number substitution",
    ("meaning", "word"): "a word substitution", ("meaning", "dropped"): "a deleted word",
    ("meaning", "added"): "an added word",
    ("invented", "word"): "insertions in a pause (one or two words)",
    ("invented", "phrase"): "insertions in a pause (three words or more)",
    ("skips", "short"): "left-out speech (5 to 14 words, as scored)",
    ("skips", "long"): "left-out speech (15 words or more, as scored)",
    ("skips", "whole-turn"): "left-out speech (a whole turn)",
    ("edits", "restart"): "restarts written only once", ("edits", "restarts_dropped"): "restarts written only once",
    ("edits", "zero-copula"): "standardized grammar (a left-out “is” or “are” written in)",
    ("edits", "third-person-s"): "standardized grammar (a verb without -s given one)",
    ("edits", "aint"): "standardized grammar (“ain't” rewritten)",
    ("edits", "habitual-be"): "standardized grammar (habitual “be” rewritten)",
    ("edits", "negative-concord"): "standardized grammar (a double negative rewritten)",
    ("edits", "was-levelling"): "standardized grammar (“was” for “were” rewritten)",
    ("edits", "existential-it"): "standardized grammar (“it” for “there” rewritten)",
    ("edits", "completive-done"): "standardized grammar (completive “done” rewritten)",
    ("edits", "finna"): "standardized grammar (“finna” rewritten)",
}


def probe_note(r) -> str | None:
    """For a left-out stretch: what the same engine wrote when given that minute alone
    (findings/audit/probe.csv), so every deletion card says which kind it is."""
    p, _ = probe_rows()
    hit = p[(p.recording == str(r.recording)) & (p.engine == r.engine) & ((p.start - float(r.start)).abs() <= 2.0)]
    if hit.empty:
        return None
    best = float(hit.best.max())
    if best >= 0.85:
        return f"Given that minute alone as a fresh clip, {r.engine} wrote {100 * best:.0f}% of the missing words"
    if best < 0.40:
        return f"Given that minute alone as a fresh clip, {r.engine} left them out again (wrote {100 * best:.0f}%)"
    return f"Given that minute alone as a fresh clip, {r.engine} wrote {100 * best:.0f}% of the missing words"


def card_notes(r) -> list[str]:
    label = RULE_LABELS.get((r.kind, r.subkind), SUBKIND_LABELS.get(r.subkind, r.subkind.replace('_', ' ')))
    notes = [f"Found by the rule for {label}"]
    if r.kind == "skips" and (probe := probe_note(r)):
        notes.append(probe)
    if getattr(r, "s_meaning", ""):
        notes.append(f"Sonnet: {r.s_meaning}, severity {int(r.s_severity)} of 4")
    if getattr(r, "q_meaning", ""):
        notes.append(f"Qwen: {r.q_meaning}")
    return notes


#: Cases that must not be cards, whatever a judge said: (recording, engine, start, why).
#: All three are invented-words cases; another kind of case at the same spot can still be one.
NOT_CARDS = [
    ("EDACC-C18", "Qwen3", 112.5, "the last words of the read-aloud passage, said a few seconds earlier; its word times "
                                  "are spread evenly (findings/failures/invented/README.md)"),
    ("ATL_se0_ag1_f_01_1", "Parakeet", 1522.72, "shown as added in a pause, but it replaces the reference transcript's \"I don't be\""),
    ("DTA_se1_ag1_f_01_1", "Parakeet", 1481.84, "shown as added in a pause, but it replaces the reference transcript's \"There are lots of ways\""),
]


#: Parakeet writes a podcast host's name, "Trevor Burrus" (and now and then "Aaron Powell"), where
#: one speaker hands over to the next: a flaw of that one model, learned in training
#: (findings/invented-words/parakeet-speaker-labels/). Noah, 7 Dec 2026: not a card; it is noted
#: on the engines page (models.html, "A flaw we found only on court audio") instead.
STRAY_NAMES = re.compile(r"\b(Burrus|Aaron (Ross )?Powell)\b")


def not_a_card(recording: str, engine: str, start: float, kind: str = "invented", wrote: str = "") -> bool:
    if kind == "invented" and engine == "Parakeet" and STRAY_NAMES.search(str(wrote or "")):
        return True
    return kind == "invented" and any(recording == r and engine == e and abs(start - s) < 0.05 for r, e, s, _ in NOT_CARDS)


#: Sections taken off a page while their cases are checked again. 11 November 2026: the
#: scoring dropped an engine's words for a line set aside from scoring (CORAAL's
#: /uncertain words/, EdAcc's read-aloud passages) by the engine's word times, which drift,
#: so some words an engine got right were counted as added where nobody spoke. Fixed in
#: scoring/metrics.py (drop_set_aside); empty this once the searches and judges are redone.
#: 11 November 2026, later: every data set's left-out-speech section is held as well, while
#: each case is checked for whether the engine left the words out or our own handling of long
#: audio lost or misplaced them (findings/audit/). Nemotron's seams were being looked for
#: every 280 s when its pieces are 3,300 s, and its word times are often filled in.
#: 12 November 2026: both holds are lifted, because every card now needs a passing row in
#: findings/audit/cards.csv instead (see card_verdicts). Put a data set's sections back here
#: to take them down again.
#: Deletions are off the cards on every data set (Noah, 14 Nov 2026): listening, the speech an
#: engine "left out" is clear and the engine wrote the speech around it well, so these look
#: like faults of how long recordings are cut up and joined, not of speech recognition, and
#: they would show implementation kinks rather than what the technology gets wrong.
HELD_SECTIONS: dict = {c: {"skips"} for c in ("scotus", "edacc", "coraal")}   # Earnings-22 has no cards at all (no audio)
#: Data sets where a card near a set-aside line is held too (see HOLD_NEAR).
HELD_NEAR_SET_ASIDE: set = set()
#: One line shown, the reason folded under "Why" (20 Nov 2026).
SKIPS_HOLD_NOTICE = "No deletion cards: they point at how we cut up long recordings more than at the engines."
SKIPS_HOLD_WHY = ("Listening to them, the speech an engine left out was clear and the engine wrote the speech around "
                  "it well, which points at how a long recording is cut up and joined more than at the engine. "
                  "Deletions are shown only as rates.")
#: What the deletions section says above its rates (14 Nov 2026 held back; 17 Nov back, see
#: site_stats.DELETIONS_HELD).
SKIPS_HEAD = ("These rates were held back from 14 to 17 November while we fixed how we ran two of the engines. With "
              "both run again they are back, apart from "
              # Counted from the list since 8 Dec 2026 (Nemotron on the Supreme Court made it four).
              + {3: "three", 4: "four", 5: "five", 6: "six"}[len(site_stats.DELETIONS_HELD)]
              + " engine and data set pairs.")
SKIPS_MORE = ("On 14 November a check found that many deletions were ours. Whisper, with word times switched on, could "
              "start each 30-second window past the speech that followed; our second pass over Parakeet's blank "
              "stretches read only blanks of 4 seconds or more, starting exactly where it had stopped. Both were run "
              "again with these fixed: Whisper with word times off and its words timed by a forced aligner, and every "
              "blank of 2 seconds or more in Parakeet's transcripts read again, kept only when two readings agree. "
              # The fix's own before and after, dated; what is held back now is counted (site_stats, 23 Nov 2026).
              "Over all engines, the left-out stretches the rule finds fell from 1,267 to 811 with that fix (counted on "
              "17 November), and those showing any sign of our handling from 330 to 145. Still held back: Nemotron on "
              "Earnings-22, where {stat:held-skips-ours:count} show signs of our handling, {stat:held-skips-piece=most of them} "
              "depending on how long a piece of audio we gave it; Nemotron on the Supreme Court (since 8 December), "
              "where {stat:held-skips-scotus:count} show signs of our handling, {stat:held-skips-scotus-piece=most of them} "
              "depending on piece length; and Canary and Granite on EdAcc, where "
              "{stat:held-skips-join:count} sit near a join between pieces. The audit is in findings/audit/skips.csv.")
HOLD_NOTICE = ("No cards here for now. Listening to them, the speech an engine left out was clear and the "
                     "engine wrote the speech around it well, so we suspect our own pipeline: how a long recording "
                     "is cut into pieces for an engine, or how the pieces' transcripts are joined. We are checking that.")
HOLD_NOTICE = ("Taken down on 11 November 2026 while we check these cases again. A card here says an engine "
                     "left out speech. Before we show that, we are checking each one to make sure the engine was "
                     "given the right audio and that our own code did not lose or misplace the words when it joined "
                     "the pieces of a long recording. Cases that pass will be back.")
HOLD_NOTICE = ("Taken down on 11 November 2026 while we check these cases again. We found a mistake in our own "
               "scoring: next to lines the reference leaves out of scoring, some words an engine wrote correctly "
               "were counted as insertions. They will be back once the scoring is redone.")
#: While a data set has a held section, a card on its page within this many seconds of a
#: set-aside line is held back too, whatever its section: the same mistake could touch it.
HOLD_NEAR = 10.0


@functools.lru_cache(maxsize=None)
def set_aside_spans(corpus: str, recording: str) -> tuple:
    """The stretches of a recording its reference sets aside from scoring."""
    import lineup
    root = lineup.scotus_root() if corpus == "scotus" else lineup.corpus_root(corpus)
    for path in sorted((root / "runs").glob(f"run-*/reference/{recording}.json")):
        return tuple(tuple(span) for span in json.loads(path.read_text(encoding="utf-8")).get("ignore", []))
    return ()


def held(corpus: str, section: str, recording: str, start: float) -> bool:
    """Whether a card stays off the page while HELD_SECTIONS has its data set."""
    if section in HELD_SECTIONS.get(corpus, set()):
        return True
    if corpus not in HELD_NEAR_SET_ASIDE:
        return False
    return any(a - HOLD_NEAR <= start <= b + HOLD_NEAR for a, b in set_aside_spans(corpus, str(recording)))


@functools.lru_cache(maxsize=None)
def card_verdicts() -> dict:
    """The fact-check of each card: (data set, section, recording, engine, start) -> its row.

    findings/audit/cards.csv is written from the evidence tools/card_evidence.py lays out
    (findings/audit/README.md). A card is shown only when its row says keep "yes", or "fix"
    with a corrected caption. A card with no row has not been checked and is not shown.
    """
    path = FINDINGS / "audit" / "cards.csv"
    if not path.exists():
        return {}
    t = pd.read_csv(path, keep_default_na=False, dtype=str)
    return {(r.corpus, r.section, r.recording, r.engine, round(float(r.start), 2)): r for r in t.itertuples()}


def passed(corpus: str, section: str, r, explanation: str) -> str | None:
    """The caption to show for a card that passed its fact-check, or None when it must not be shown."""
    row = card_verdicts().get((corpus, section, str(r.recording), r.engine, round(float(r.start), 2)))
    if row is None or row.keep not in ("yes", "fix"):
        return None
    if row.keep == "fix":
        return row.suggested_caption or None
    return explanation


def record_backed(corpus: str, r, j=None) -> bool:
    """True when most of the other engines wrote what the record has at the card's spot.

    Noah, 20 Nov 2026: where most engines agree with each other against the record, the
    record may be the one in error, and which side erred, and how, is not yet analysed: a
    typist's mis-entry or a mishearing on the human side, a mishearing or a language
    model's guess at what was meant on the machine side (WHERE-I-LEFT-OFF.md, open work).
    Until that is done those cards stay off the site, however interesting.
    """
    others = len(DATASETS[corpus]["engines"]) - 1
    src = r if hasattr(r, "others_right") or j is None else j
    right = [e for e in str(getattr(src, "others_right", "") or "").split() if e != r.engine]
    return len(right) > others / 2


#: How far a hand-read shortlist row may sit from its judged case, in seconds. Re-timing
#: the transcripts moved some by a few hundredths (the band card, EDACC-C63, by 0.04 s),
#: so an exact match lost their judge answers (18 Nov 2026).
HAND_MATCH_SECONDS = 1.0


def hand_case(t: pd.DataFrame, corpus: str, recording: str, engine: str, kind: str, start: float):
    """The judged case a hand-read shortlist row is about: the nearest of its kind, or None."""
    m = t[(t.corpus == corpus) & (t.recording == recording) & (t.engine == engine) & (t.kind == kind)]
    gap = (m.start - start).abs()
    m = m[gap <= HAND_MATCH_SECONDS]
    return m.loc[gap[m.index].idxmin()] if len(m) else None


@functools.lru_cache(maxsize=None)
def search_rows(kind: str) -> pd.DataFrame:
    """What a search finds in today's transcripts (findings/failures/<kind>/candidates.csv)."""
    t = pd.read_csv(FAILURES / kind / "candidates.csv", dtype=str, keep_default_na=False,
                    usecols=["corpus", "recording", "engine", "start"])
    return t.assign(start=t.start.astype(float))


def still_found(corpus: str, recording: str, engine: str, kind: str, start: float) -> bool:
    """Whether the search still lists an error near this spot, for kinds the judges did not read."""
    t = search_rows(kind)
    t = t[(t.corpus == corpus) & (t.recording == recording) & (t.engine == engine)]
    return bool(((t.start - start).abs() <= HAND_MATCH_SECONDS).any())


def candidates(t: pd.DataFrame, section: str) -> pd.DataFrame:
    """The judged cases that could become a card in a section, before any ranking.
    Also lists the cases the weight question is asked about (tools/stakes_cases.py)."""
    good = t[(t.s_meaning != "") & (t.s_reference_doubt == "no") & (t.s_misspoke == "no") & (t.not_counted == "")]
    if section == "opposite":
        return good[(good.kind == "meaning") & (good.s_meaning == "opposite") & (good.s_severity >= 3)]
    if section == "fact":
        return good[(good.kind == "meaning") & (good.s_meaning == "changed") & (good.s_severity >= 3)
                    & ~good.s_follow_up.isin(["garble", "no change", "same thing", "meaning kept"])]
    return good[(good.kind == section) & (good.s_severity >= 2)]


def pick_judged(t: pd.DataFrame, section: str, taken: set, per_engine: int) -> list:
    """Judged cases for a section, the strongest first, spread over engines and recordings."""
    good = candidates(t, section)
    # Only a Qwen answer that disagrees counts against a case: Qwen has read a
    # quarter of them, mostly the ones Sonnet read first, so "Qwen agrees" would
    # keep picking from that old pool.
    good = good.assign(agree=((good.q_meaning == "") | (good.q_meaning == good.s_meaning)).astype(int))
    good = good.assign(weight=good.w_weight.fillna(UNKNOWN_WEIGHT))
    # Weight 1 or more stays the floor for a card. The order is the card-picking ensemble's
    # (20 Nov 2026), no longer weight first: on random candidates weight-first ranking was
    # at chance against Noah's ear.
    good = good[good.weight >= 1]
    good = good.assign(ens=good.case.map(ensemble_score))
    good = good.sort_values(["agree", "ens", "case"], ascending=[False, False, True])
    out, engines = [], {}
    verdicts = card_verdicts()
    for r in good.itertuples():
        if r.recording in taken or engines.get(r.engine, 0) >= per_engine or not_a_card(r.recording, r.engine, r.start, r.kind, r.engine_wrote):
            continue
        # A case its fact-check took down is never shown, so it must not use up one of its
        # engine's places either (23 Nov 2026: two taken-down Parakeet cases filled CORAAL's
        # invented-words places and pushed out a checked card).
        v = verdicts.get((r.corpus, section, str(r.recording), r.engine, round(float(r.start), 2)))
        if v is not None and v.keep == "no":
            continue
        taken.add(r.recording)
        engines[r.engine] = engines.get(r.engine, 0) + 1
        out.append(r)
    return out


def card_plan(corpus: str) -> dict[str, list]:
    """Which cases one data set's page shows, by section: (source, row, explanation, score, judged row).

    Apart from section_cards() so tools/card_evidence.py can list the same cases without
    cutting any audio.
    """
    t = judged()
    t = t[t.corpus == corpus]
    plan: dict[str, list] = {s: [] for s, *_ in SECTIONS}
    taken: set = set()
    # The hand-read shortlists first: each has a sentence written for it after reading it.
    for kind, _, _ in KINDS:
        path = FAILURES / kind / "shortlist.csv"
        rows = pd.read_csv(path, keep_default_na=False) if path.exists() else pd.DataFrame()
        rows = rows[rows.corpus == corpus] if len(rows) else rows
        if len(rows):   # the best first, so the cap keeps them
            rows = rows.assign(best=rows.interest.astype(float) + rows.clarity.astype(float)) \
                .sort_values("best", ascending=False, kind="stable")
        for r in rows.itertuples():
            if not_a_card(str(r.recording), r.engine, float(r.start), kind, r.engine_wrote):
                continue
            j = hand_case(t, corpus, str(r.recording), r.engine, kind, float(r.start))
            # Only while the searches still find the error in today's transcripts: a repair
            # since (Whisper run again, numbers read whole) took eight hand-read cards'
            # errors away, which made them our pipeline's faults, not the engine's (18 Nov).
            if j is not None and j.not_counted:
                continue
            if j is None and not still_found(corpus, str(r.recording), r.engine, kind, float(r.start)):
                continue
            sonnet = j.s_meaning if j is not None else ""
            section = section_of(kind, r.subkind, sonnet)
            if held(corpus, section, r.recording, float(r.start)):
                continue
            if len(plan[section]) >= HAND_MOST:
                continue
            weight = UNKNOWN_WEIGHT if j is None or pd.isna(j.w_weight) else float(j.w_weight)
            if weight < 1:
                continue
            # Weight decides the order; at equal weight a hand-read card (its caption
            # written after reading it) comes before the judge's picks.
            plan[section].append(
                ("hand", r, r.explanation, 100 * weight + 10 + float(r.interest) + float(r.clarity), j))
            taken.add(str(r.recording))
    engines = len(DATASETS[corpus]["engines"])
    for section in plan:
        # The judge's picks compete with the hand-read ones on score (weight first);
        # section_cards() keeps the best PER_SECTION of those that pass their fact-check.
        room = PER_SECTION
        if room > 0:
            judged_picks = [r for r in pick_judged(t, section, taken, max(2, -(-PER_SECTION // engines)))
                            if not held(corpus, section, r.recording, float(r.start))]
            for r in judged_picks[:room]:
                weight = UNKNOWN_WEIGHT if pd.isna(r.w_weight) else float(r.w_weight)
                score = 100 * weight + float(r.s_severity) + (float(r.story_example) if pd.notna(r.story_example) else 0)
                plan[section].append(("judge", r, f"The judge's reading: {r.s_reason}", score, r))
    return plan


def section_cards(corpus: str, rebuild: bool) -> dict[str, list[dict]]:
    """The cards on one data set's page, by section, each cut once and kept in site/clips/failures/."""
    import clips
    plan = card_plan(corpus)
    cache_file = CARD_CLIPS / "cards-v2.json"
    cache = json.loads(cache_file.read_text(encoding="utf-8")) if cache_file.exists() else {}
    jobs = None
    out: dict[str, list[dict]] = {}
    seen_titles: set[str] = set()
    for section, picks in plan.items():
        cards = []
        for source, r, explanation, score, j in picks:
            if not record_backed(corpus, r, j):   # the record may be the one in error (20 Nov)
                continue
            shown = passed(corpus, section, r, explanation)
            if shown is None:
                continue
            if shown != explanation:   # the fact-check rewrote the caption
                source, explanation = "hand", shown
            key = f"{r.kind}|{corpus}|{r.recording}|{r.engine}|{float(r.start):.2f}|{explanation}"
            # Insertion cards laid out before 6 Dec 2026 lack the mark on their own words
            # (make_card, "An insertion"), so they are laid out again once.
            stale = bool(cache.get(key)) and r.kind == "invented" and "at" not in cache[key]
            if rebuild or key not in cache or stale:
                if jobs is None:
                    import lineup
                    jobs = {(job["term"], job["docket"]): job for job in lineup.recordings(corpus)}
                print(f"  card: {section} {corpus} {r.recording} {r.engine} {r.start}", flush=True)
                cache[key] = make_card(r.kind, r, jobs, explanation, score)
            card = cache[key]
            if not card:
                continue
            # Cards cut before Whisper's split hyphens were joined (30 Oct) get it here.
            card = card | {"lines": [ln | {"w": clips.join_hyphen_pieces(ln["w"])} if ln["who"] == "Whisper" else ln
                                     for ln in card["lines"]]}
            # Worked out here, not when the card was cut, so cards cut earlier get them:
            # the title in today's terms, and what "Show normalized text" needs.
            card = card | {"title": card_title(r.kind, r), "lines": [with_normalized(ln) for ln in card["lines"]]}
            # 13 Dec 2026: the site's name for the variety (25 Nov) in the explanations too (Noah: "I'm OK with
            # changing African American English"). The stored answers and the data tables keep their wording.
            card["explanation"] = (card.get("explanation") or "").replace("African American English", "African American Language")
            # The reference line's heading and who transcribed it (tools/reference_by.py, 12 Nov).
            ref = reference_by.reference_line(corpus, card["recording"], card.get("part"))
            card["lines"] = [ln | {"label": ref["label"], "by": ref["by"]} if ln["who"] == "Record" else ln
                             for ln in card["lines"]]
            if card_quality(corpus, section, card):   # no audio, too quiet, or the error lost among others
                continue
            notes = card_notes(j if j is not None else r)
            if source == "hand":
                notes.insert(1, "explained by Claude (AI) after reading the text, not by ear")
            case = getattr(j if j is not None else r, "case", None)
            rating, label = noah_rating(case)
            ens = ensemble_score(case)
            if label in RATING_OFF:
                print(f"  off the site (Noah: {label}): {section} {corpus} {r.recording} {r.engine} {r.start}")
                continue
            cards.append(card | type_fields(section) | {"peaks": card_peaks(card), "section": section, "notes": notes,
                                 "score": score, "weight": score // 100, "rating": rating, "ens": round(ens, 4),
                                 # Noah rated it by ear on the rating page, so it has been heard
                                 # (Noah, 20 Nov 2026: "many of these have been checked by ear").
                                 "heard": bool(card.get("heard")) or bool(rating or label),
                                 # The ensemble orders the cards (0-100); Noah's own rating moves
                                 # a card as before: 5 by the whole range, 4 by half, 1-2 below all.
                                 "rank": 100 * ens + RATING_SHIFT.get(rating, 0),
                                 # Other engines that wrote the reference's word: the front page
                                 # prefers an error only this engine made (18 Nov).
                                 "othersRight": len(str(getattr(r, "others_right", "") or "").split())})
        # No two cards on a page with the same title (Noah, 20 Nov): the higher-ranked one
        # stays and the next card down takes the other's place.
        kept = []
        for c in sorted(cards, key=lambda c: -c["rank"]):
            if c["title"] not in seen_titles:
                seen_titles.add(c["title"])
                kept.append(c)
        out[section] = kept[:PER_SECTION]
        seen_titles -= {c["title"] for c in kept[PER_SECTION:]}
    CARD_CLIPS.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    return out


def failures(corpus: str, rebuild: bool) -> list[dict]:
    cards = section_cards(corpus, rebuild)
    out = []
    for section, title, head, why, more in SECTIONS:
        rates = dialect_rates(corpus) if section == "edits" else None
        on_hold = section in HELD_SECTIONS.get(corpus, set())
        empty = "Nothing of this kind clear enough to show here yet."
        if section == "edits" and corpus != "coraal":
            # Restart deletions are counted by the rule but were never sent to the judge,
            # and the hand-picked ones came down in the 12 Nov card check: no cards, not
            # nothing to show (fact-check 14 Nov 2026).
            empty = "No examples picked for this page yet."
        if not DATASETS[corpus].get("clips", True):
            # A card needs audio (Noah, 14 Nov 2026), and this data set's may not be played. The
            # page says so once, above the sections (NO_AUDIO_INTRO), not in each of them.
            empty = ""
        if section == "skips":   # the hold and what lifted it (14-17 Nov 2026), in place of the old probe text
            more = SKIPS_HEAD + " " + SKIPS_MORE
        out.append({"kind": section, "title": title, "head": for_corpus(head, corpus), "why": for_corpus(why, corpus),
                    "often": often(section, corpus),
                    "more": for_corpus(more, corpus),
                    "cards": cards[section], "counts": None,
                    "rates": rates,
                    "empty": (SKIPS_HOLD_NOTICE if section == "skips" else HOLD_NOTICE) if on_hold else
                    "" if cards[section] else empty,
                    "emptyMore": SKIPS_HOLD_WHY if on_hold and section == "skips" else "",
                    "bars": opposite_bars(corpus) if section == "opposite" else None,
                    "source": ""})
    return out


def opposite_bars(corpus: str) -> dict | None:
    """The negation section's chart (20 Nov 2026; it was only a sentence, opposite_tally()):
    how many times Claude Sonnet says each engine's words reverse the meaning, over the whole
    data set. The same count as opposite_tally(), every kind of case, each engine's own."""
    t = own_cases()
    t = t[(t.corpus == corpus) & (t.kind == "meaning") & (t.s_meaning == "opposite")]
    t = t[t.engine.isin(DATASETS[corpus]["engines"])]
    if t.empty:
        return None
    # By term or part too, and per hour (24 Nov 2026: the chart filters by both).
    recs = pd.read_csv(SITE / "data" / "recordings.csv", usecols=["corpus", "part", "recording", "minutes"])
    recs = recs[recs.corpus == corpus].drop_duplicates(["part", "recording"])
    engines = DATASETS[corpus]["engines"]
    cells = []
    for part in ["all", *dict.fromkeys(recs.part)]:
        hours = recs[(recs.part == part) | (part == "all")].minutes.sum() / 60
        n = t[(t.part == part) | (part == "all")].groupby("engine").size()
        cells += [{"dataset": part, "engine": e, "values": {"count": int(n.get(e, 0)), "hour": round(float(n.get(e, 0)) / hours, 4)},
                   "tip": [f"{int(n.get(e, 0)):,} in {hours:,.0f} hours of audio"]} for e in engines]
    return {"title": "Reversals of meaning, by engine,",
            "note": f"as found in all the {DATASETS[corpus]['unit']} by Claude Sonnet, an AI model used here as a judge, "
                    "from the text.", "cells": cells}


def serious_cards(corpus: str, page: list[dict]) -> site_stats.Stat:
    """How many of a page's cards the judge rates 2 of 4 or worse ("a wrong detail")."""
    rows = []
    for k in page:
        for c in k["cards"]:
            m = re.search(r"severity (\d) of 4", " ".join(c.get("notes") or []))
            rows.append({"section": k["kind"], "title": c.get("title", ""), "severity": int(m.group(1)) if m else None})
    t = pd.DataFrame(rows, columns=["section", "title", "severity"])
    judged = t[t.severity.notna()]
    s = site_stats.Stat(f"cards-serious-{corpus}", "of the judged cards on this page that Claude Sonnet, judging from the "
                        "text, rates 2 of 4 or worse (2 is a wrong detail, 4 reverses or loses the point); the rest are "
                        "0 or 1, shown for what they show about the engine", "the cards on this page and "
                        "judge/answers-claude-sonnet-5-5-full-v1.csv", n=int((judged.severity >= 2).sum()), of=len(judged),
                        rows=t)
    return site_stats.put(s)


# ---------------------------------------------------------------------------
# The front page and the work in progress
# ---------------------------------------------------------------------------

def roadmap() -> list[dict]:
    text = (CAPSTONE / "app-roadmap.md").read_text(encoding="utf-8")
    return [{"done": box == "x", "n": int(n), "title": title.rstrip(". ")}
            for box, n, title in re.findall(r"^- \[( |x)\] \*\*(\d+)\. ([^*]+)\*\*", text, re.M)]


def queue() -> dict:
    import overnight_watch as ow
    runs = ow.local_path("scotus_corpus") / "runs"
    rows, left, todo, done = [], 0.0, 0, 0
    for row in ow.queue_rows():
        if row["status"] == "done":
            done += 1
            continue
        if row["status"] != "todo":
            continue
        todo += 1
        p = ow.row_progress(row, runs)
        left += p["hours_left"] or 0
        if len(rows) < 10:
            rows.append({"engine": ow.row_label(row), "terms": row["terms"] or "all", "done": p["transcribed"],
                         "total": p["total"], "hours": round(p["hours_left"], 1) if p["hours_left"] is not None else None})
    return {"done": done, "todo": todo, "hours": round(left), "rows": rows}


def whole_recordings(corpus: str) -> dict:
    """What the whole-recording pages hold, for the buttons that lead to them (Noah, 18 Nov:
    "featured much more prominently"): recordings, how many play on the public site, hours.
    Counted from the public site's catalog (tools/build_explorer.py), which is what the
    button leads to."""
    path = CAPSTONE / "explorer" / corpus / "catalog-public.json"
    if not path.exists():
        path = CAPSTONE / "explorer" / corpus / "catalog.json"
    if not path.exists():
        return {}
    cat = json.loads(path.read_text(encoding="utf-8"))
    return {"n": len(cat), "audio": sum(1 for r in cat if r.get("audio")),
            "hours": round(sum(float(r.get("min") or 0) for r in cat) / 60), "unit": DATASETS[corpus]["unit"]}


def dataset_facts(corpus: str) -> list[dict]:
    if corpus == "scotus":
        t = pd.read_csv(FINDINGS / "corpus" / "terms.csv")
        done = t[t.term.isin(TERMS)]
        return [{"n": f"{int(done.arguments.sum())}", "what": "arguments, in four terms"},
                {"n": f"{done.audio_hours.sum():.0f}", "what": "hours of audio"},
                {"n": "4", "what": "engines on every term, eight on 2017"}]
    t = pd.read_csv(FINDINGS / corpus / "engines-by-part.csv")
    first = t.drop_duplicates("part")
    return [{"n": f"{int(first.recordings.sum())}", "what": DATASETS[corpus]["unit"]},
            {"n": f"{first.audio_hours.sum():.0f}", "what": "hours of audio"},
            {"n": f"{len(DATASETS[corpus]['engines'])}", "what": "engines"}]


@functools.lru_cache(maxsize=4)
def clip_audio(path: Path, rate: int = 16000) -> np.ndarray:
    """A whole clip, mono at `rate`. The last few are kept, since a card's quality check and
    its waveform read the same file one after the other."""
    import av  # PyAV, as tools/build_row_clips.py uses; only needed here
    with av.open(str(path)) as f:
        resampler = av.AudioResampler(format="flt", layout="mono", rate=rate)
        return np.concatenate([p.to_ndarray().ravel() for frame in f.decode(audio=0) for p in resampler.resample(frame)])


def card_audio(card: dict, rate: int = 16000, view: str | None = None) -> np.ndarray | None:
    """A card's clip, mono at `rate`, cut to one of its views (the one it opens on unless
    `view` names another). None without audio."""
    if not card or not card.get("clip"):
        return None
    path = SITE / card["clip"]
    if not path.is_file():
        return None
    v = next(v for v in card["views"] if v["key"] == (view or card.get("view", "short")))
    return clip_audio(path, rate)[int(v["from"] * rate):int(v["to"] * rate)]


# ---- card quality control (14 Nov 2026) ---------------------------------------------
# Noah, after three front-page cards failed by eye: a card is for a newcomer to hear an
# error quickly, so it must (1) have audio, (2) be loud enough to hear, and (3) differ
# from the reference mostly in the one error it is about. Checked on every card before
# it is shown; every card's measurements go to findings/audit/card-quality.csv.
#: The speech's level in the opening clip, dBFS: the energy average of the 50 ms frames
#: within 30 dB of the loudest. Supreme Court and EdAcc cards sit near -15 to -27, CORAAL
#: near -30 to -40; the faint 1960s-70s Washington DC tapes measured -44 to -58.
QC_MIN_SPEECH_DBFS = -42.0
#: Differences other than the card's own error, as a share of the reference's words in
#: the opening clip. The Granite card Noah flagged measured 0.61; most cards are under 0.3.
QC_MAX_OTHER_DIFF = 1 / 3
QC_ROWS: list[dict] = []
#: Each card clip's loudness record (tools/clips.py, normalize_clip()): read once, written
#: back with the card-quality list at the end of the build.
LOUDNESS: dict | None = None


def clip_gain(card: dict) -> float | None:
    """Normalize a card's clip to the common level, once, and return the gain applied (dB).
    A clip whose size no longer matches its record was cut again since, so is done afresh."""
    global LOUDNESS
    import clips
    if not card.get("clip") or not (SITE / card["clip"]).is_file():
        return None
    if LOUDNESS is None:
        LOUDNESS = clips.loudness_record(CARD_CLIPS)[1]
    path = SITE / card["clip"]
    rec = LOUDNESS.get(card["clip"])
    if rec is None or rec.get("bytes") != path.stat().st_size:
        rec = LOUDNESS[card["clip"]] = clips.normalize_clip(path)
    return rec["gain"]


def speech_dbfs(audio: np.ndarray, rate: int = 16000) -> float | None:
    hop = int(0.05 * rate)
    if audio is None or audio.size < hop * 4:
        return None
    frames = np.array([np.sqrt(np.mean(np.square(audio[i:i + hop]))) for i in range(0, audio.size - hop, hop)])
    db = 20 * np.log10(np.maximum(frames, 1e-9))
    active = db[db > db.max() - 30]
    return round(float(10 * np.log10(np.mean(10 ** (active / 10)))), 1)


def other_differences(card: dict) -> tuple[float, int]:
    """How much the engine's text differs from the reference's in the opening clip, apart
    from the card's own error: edits outside the block holding the reference's passage in
    question (the largest block when there is none, as for an insertion), over the
    reference's words. Words compared in their normalized forms, as the error rate does."""
    import difflib
    view = next(v for v in card["views"] if v["key"] == card.get("view", "short"))
    simple = lambda w: re.sub(r"[^a-z0-9' ]", "", w.lower())

    def words(line):
        if "w" not in line:   # a reference given as text, without times: all of it
            return " ".join(simple(line.get(k) or "") for k in ("before", "mark", "after")).split(), set()
        out, passage, n = [], set(), line.get("n") or {}
        for i, w in enumerate(line["w"]):
            if view["from"] - 0.05 <= w[1] < view["to"]:
                t = (n.get(str(i)) if str(i) in n else simple(w[0])).split()
                if len(w) > 3 and w[3] == 2:
                    passage.update(range(len(out), len(out) + len(t)))
                out += t
        return out, passage

    ref, passage = words(next(l for l in card["lines"] if l["who"] == "Record"))
    eng, _ = words(next(l for l in card["lines"] if l["who"] != "Record"))
    blocks = [(max(i2 - i1, j2 - j1), set(range(i1, max(i2, i1 + 1))))
              for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ref, eng, autojunk=False).get_opcodes() if op != "equal"]
    if not blocks:
        return 0.0, len(ref)
    main = [b for b in blocks if b[1] & passage] or [max(blocks, key=lambda b: b[0])]
    other = sum(b[0] for b in blocks) - sum(b[0] for b in main)
    return round(other / max(1, len(ref)), 3), len(ref)


def card_quality(corpus: str, section: str, card: dict) -> list[str]:
    """Why a card must not be shown (empty when it passes); logged for the audit."""
    why = []
    # Judged on the recording's own level, before the clip was normalized: turning a faint
    # tape up turns its hiss up too.
    gain = clip_gain(card)
    audio = card_audio(card)
    level = speech_dbfs(audio) if audio is not None else None
    if level is not None and gain:
        level = round(level - gain, 1)
    other, ref_words = other_differences(card)
    if audio is None:
        why.append("no audio")
    elif level is None or level < QC_MIN_SPEECH_DBFS:
        why.append(f"too quiet to hear ({level} dBFS speech; needs {QC_MIN_SPEECH_DBFS:.0f} or louder)")
    if other > QC_MAX_OTHER_DIFF:
        why.append(f"too many other differences ({other:.0%} of {ref_words} reference words besides its own error)")
    QC_ROWS.append({"corpus": corpus, "section": section, "recording": card.get("recording", ""),
                    "engine": next((l["who"] for l in card["lines"] if l["who"] != "Record"), ""),
                    "title": card.get("title", ""), "where": card.get("where", ""),
                    "speech_dbfs": level, "gain_db": gain, "other_differences": other, "reference_words": ref_words,
                    "shown": "no" if why else "yes", "why_not": "; ".join(why)})
    return why


#: Bars in a card's waveform, and in the front page's larger one (1 Dec 2026).
CARD_BARS = 60


def card_peaks(card: dict, bins: int = CARD_BARS) -> dict[str, list[float]] | None:
    """A card's clip as a waveform for each of its lengths: loudness in `bins` equal slices
    of each view, 0 to 1 (square-rooted, so quiet speech still shows). Both lengths share
    one scale, the loudest slice of either, so a bar's height means the same in each. Drawn
    by Cards.wave (web/widget/cards.js). None without audio. (1 Dec 2026, Noah: the front
    page's waveform on every card, and it must follow the longer clip too.)"""
    raw = {}
    for v in (card or {}).get("views", []):
        part = card_audio(card, view=v["key"])
        if part is None or part.size < bins:
            return None
        raw[v["key"]] = np.array([np.sqrt(np.mean(np.square(c))) for c in np.array_split(part, bins)])
    if not raw:
        return None
    top = max(r.max() for r in raw.values()) or 1
    return {k: [round(float(x), 2) for x in np.sqrt(r / top)] for k, r in raw.items()}


#: The human slip under the front page's headline: in 16-1495 (City of Hays v. Vogt) the
#: record has "grand injuries" where every engine wrote "grand juries", one key apart in
#: Plover (SKWR*EURS against SKWREURS). 30 Nov 2026 (Noah): Plover is one dictionary, not the
#: reporter's, so the site says "could plausibly make", not that it was a mis-stroke. Found by tools/find_typos.py; the time is the
#: record word's, borrowed from the engines (findings/typos/README.md).
SLIP = {"corpus": "scotus", "recording": "16-1495", "start": 2246.72,
        "label": "Listen: City of Hays v. Vogt, 37:27"}

#: The algorithm's side of the front page's pair (Noah, 3 Dec 2026: "we need to show a
#: counterexample ... of an ASR-type error where it smooths", as "a left and a right", not
#: a long sentence). A card Noah has heard and rated 4 of 5: Nemotron put a Detroit
#: speaker's double negative into standard English and changed the word after it; the
#: other three engines kept "wasn't no". The panel links to the card, found by its place.
SMOOTH = {"corpus": "coraal", "recording": "DTA_se1_ag3_m_01_1", "start": 486.64, "engine": "Nemotron",
          "label": "Listen: a Detroit interview, 8:06"}


#: A card's title, read back into who wrote what (card_title() writes them): the person and
#: their words, the engine and its words.
_TITLE_BOTH = re.compile(r"^(?P<who>.+?) wrote “(?P<ref>.*?)”; (?P<engine>\S+) wrote (?:“(?P<got>.*?)”|nothing there)$")
_TITLE_ADDED = re.compile(r"^(?P<engine>\S+) wrote “(?P<got>.*?)”(?: in a pause)?, where (?P<who>.+?) wrote nothing$")


def kind_example(pages: dict, section: str, shown: set = frozenset()) -> dict | None:
    """The front page's example of one kind of error (20 Nov 2026: a picture in place of
    prose): what the person and the engine wrote on that kind's top card, from the first
    data set that has one. None when no data set shows a card of that kind. `shown` holds the
    cards the front page already plays above, which are passed over (24 Nov 2026)."""
    for corpus, page in pages.items():
        for k in page["failures"]:
            if k["kind"] != section:
                continue
            c = next((c for c in k["cards"] if (c["corpus"], c["recording"], c["start"]) not in shown), None)
            if c is None:
                continue
            m = _TITLE_BOTH.match(c["title"]) or _TITLE_ADDED.match(c["title"])
            if not m:
                continue
            who = re.sub(r"^the ", "", m["who"], flags=re.I)
            return {"card": c, "who": who[:1].upper() + who[1:], "ref": m.groupdict().get("ref") or "",
                    "engine": m["engine"], "got": m["got"] or "", "name": DATASETS[corpus]["name"],
                    # The person's side reads "a pause" only when the title says the words
                    # fell in one (21 Nov 2026): an added "not" mid-speech is no pause.
                    "pause": bool(re.search(r"” in a pause, where ", c["title"])),
                    "href": c.get("share") or DATASETS[corpus]["file"]}
    return None


def kind_card(pages: dict, section: str) -> dict | None:
    """Any card of this kind to play on the front page, when none fits the picture above it
    (a deletion's title names no two versions): the first data set's first with audio."""
    return next((c for page in pages.values() for k in page["failures"] if k["kind"] == section
                 for c in k["cards"] if c.get("clip")), None)


def kind_rates(corpus: str, page: dict, section: str, st) -> dict:
    """One kind's rate per hour for each main engine, counted as the statistic that averages
    them is: the judge's cases for the two meaning kinds, the rules' finds for the rest."""
    if section in ("opposite", "fact"):
        hours = site_stats._engine_hours(corpus) / len(site_stats.MAIN)
        n = st.rows.groupby("engine").size()
        return {e: round(float(n.get(e, 0)) / hours, 3) for e in site_stats.MAIN}
    rows = {r["engine"]: r for r in page["big"]["classes"]["rows"]}
    return {e: rows[e].get(section) for e in site_stats.MAIN if e in rows and rows[e].get(section) is not None}


def smooth_card(pages: dict) -> dict | None:
    """The card behind the front page's smoothing example, or None if it is not shown."""
    for kind in pages[SMOOTH["corpus"]]["failures"]:
        for card in kind["cards"]:
            if (card["recording"], card["engine"]) == (SMOOTH["recording"], SMOOTH["engine"]) \
                    and abs(card["start"] - SMOOTH["start"]) < 1:
                return card
    print(f"front page: no card for the smoothing example ({SMOOTH['recording']}, {SMOOTH['start']}); left out")
    return None


def front(pages: dict, built: dict, moments: dict | None = None) -> dict:
    """The front page: one reversal from each data set, the five kinds across data sets, the doors."""
    import severity_page
    sample_hour = severity_page.per_hour()
    opposite = []
    for corpus, page in pages.items():
        # The data set's headliner: a negation error about something that matters (weight 2
        # or 3: Noah, 18 Nov, after the band card), else the top negation error whatever its
        # weight. Negation errors only since 20 Nov 2026: the section is headed "More negation
        # errors" (Noah), and a changed fact used to stand in where no weighty reversal was.
        by_kind = {k["kind"]: k["cards"] for k in page["failures"]}
        weighty = [c for c in by_kind.get("opposite", [])
                   if c.get("weight", 0) >= FRONT_MIN_WEIGHT and RATING_SHIFT.get(c.get("rating", ""), 0) >= 0]
        # 20 Nov 2026: the ensemble decides among them, after Noah's own rating. The old
        # tie-break (the error the most other engines got right) ran against his ratings.
        weighty.sort(key=lambda c: (-RATING_SHIFT.get(c.get("rating", ""), 0), -c.get("ens", 0), -c["score"]))
        # With no weighty one, the data set's top negation error stands in, but never one
        # Noah rated down (1-2), and the stakes sentence below then says so (21 Nov 2026,
        # code review: the fallback sat under a claim that "a lot rides" on every one).
        rest = [c for c in by_kind.get("opposite", []) if RATING_SHIFT.get(c.get("rating", ""), 0) >= 0]
        pick = (weighty or rest or [None])[0]
        if pick:
            opposite.append(pick | {"weighty": bool(weighty)})
    # The pair under the headline: a number error from CORAAL (until 13 Dec 2026, night, the "Article I" moment, which
    # stays on the normalization and accuracy-bar finding pages), and a Supreme Court negation error that is
    # not the card just below it (the first headliner).
    first = next((h for h in opposite if h.get("clip")), None)
    spot = lambda c: (c["corpus"], c["recording"], c["start"])
    reversal = next((c for k in pages["scotus"]["failures"] if k["kind"] == "opposite" for c in k["cards"]
                     if c.get("clip") and RATING_SHIFT.get(c.get("rating", ""), 0) >= 0 and (first is None or spot(c) != spot(first))), None)
    # 13 Dec 2026, night (Noah, of the "Article I" card: "of interest, but not worthy of the first card of the
    # homepage ... We need headliner interesting errors for the home page"). First now: the CORAAL number error he
    # rated 5 by ear. Named by its words, since the caption below describes it; the build stops if it goes.
    number = next((c for k in pages["coraal"]["failures"] if k["kind"] == "fact" for c in k["cards"]
                   if c.get("clip") and "forty-five" in c["title"] and c.get("engine") == "Parakeet"), None)
    if number is None and "coraal" in pages and any(k["cards"] for k in pages["coraal"]["failures"]):
        raise SystemExit("front page: the 'forty-five' / 'five' card is no longer among CORAAL's cards; "
                         "pick another first card and rewrite the caption under the pair")
    pair = [c for c in (number, reversal) if c]
    # The "How these were picked" stakes line, true of the cards actually shown.
    shown_sets = [c for c in opposite if c is not next((h for h in opposite if h.get("clip")), None)]
    light = [DATASETS[c["corpus"]]["name"] for c in shown_sets if not c["weighty"]]
    stakes = ("Each is a case where a lot rides on what the speaker was saying, from small talk up to a court's "
              "ruling. Claude Sonnet rated those stakes, and what the error does to the meaning, from the text alone.")
    if light:
        stakes = ("Where a data set has one, each is a case where a lot rides on what the speaker was saying, from "
                  "small talk up to a court's ruling. Claude Sonnet rated those stakes, and what the error does to the "
                  f"meaning, from the text alone. {and_list(light)} {'has' if len(light) == 1 else 'have'} no "
                  "negation error rated that high, so the top one there is shown.")
    kinds = []
    played = {(c["corpus"], c["recording"], c["start"]) for c in opposite}
    for section, title, head, _, _ in SECTIONS:
        per = []
        # Per hour of audio for each engine: the judge's count for the two meaning kinds
        # (the negation rule's finds are only half real, and the number rule missed word
        # changes: fact-check 14 Nov 2026), the rule's count for the rest.
        stat_of = {"opposite": "opposite-hour", "fact": "fact-hour", "invented": "invented-hour",
                   "skips": "skips-hour", "edits": "edits-hour"}[section]
        for corpus, page in pages.items():
            st = site_stats.get(f"{stat_of}-{corpus}")
            # 20 Nov 2026: the number alone beside a small bar; "an hour" heads the list once.
            text = st.mark(f"{st.n:.1f}" if st.n >= 0.1 else f"{st.n:.2f}")
            per.append({"name": DATASETS[corpus]["name"], "file": DATASETS[corpus]["file"], "text": text,
                        "n": round(float(st.n), 3), "corpus": corpus,
                        "byEngine": kind_rates(corpus, page, section, st)})
        example = kind_example(pages, section, played)
        # The card itself folds out under the definition (Noah, 24 Nov 2026).
        card = example.pop("card") if example else kind_card(pages, section)
        kinds.append({"kind": section, "title": title, "why": FRONT_HEADS[section], "perDataset": per,
                      "example": example, "card": card,
                      "noCard": "" if card else SKIPS_HOLD_NOTICE if section == "skips" else "No card of this kind is shown yet."})
    datasets = []
    for corpus, page in pages.items():
        facts = page["facts"]
        datasets.append({"name": DATASETS[corpus]["name"], "file": DATASETS[corpus]["file"], "corpus": corpus,
                         "span": f"{facts[0]['n']} {facts[0]['what']}, {facts[1]['n']} hours",
                         "headline": (lambda t: t[:1].upper() + t[1:])(DATASETS[corpus]["title"].split(": ", 1)[-1]) + ".",
                         "home": SOURCES[corpus]["home"], "whole": whole_recordings(corpus)})
    shown = sum(len(k["cards"]) for p in pages.values() for k in p["failures"])
    return {
        "built": built["date"], "pages": built["pages"],
        # Under the headline (12 Dec 2026, Noah: "get rid of the cards that support the old headline.
        # See if you can find cards that support this new headline"). Two cards where the score and
        # the meaning part ways, one each way: words the score counts as an error though the engines
        # wrote what was said, and a negation error the score counts as one wrong word. Until then
        # (19 Nov, 3 and 6 Dec) these were a person's slip and a machine's tidy-up.
        "contrast": {
            # 13 Dec 2026: one short line (it restated the headline), so the first play button is on a phone's first screen.
            # Noah, 13 Dec: "to hear" dropped, "because it's obvious from the play buttons and audiograms that they're playable".
            "intro": "Two real examples:",
            "cards": pair,
            "after": "In the first, a speaker says an ambulance took forty-five minutes to reach a shooting, and the engine writes “five”. "
                     "In the second, an engine gets nearly every word right and the sentence says the opposite of what was said. "
                     "To the accuracy score, each is a wrong word like any other. "
                     "These two were picked to be clear, not drawn at random.",
            "links": [{"file": "severity.html", "text": "Which errors change what the transcript says"},
                      {"file": "finding-opposite.html", "text": "Nearly all the words right, and the opposite meaning"}]},
        # What the site is and what it found, under the headline (3 Dec 2026; until then this was
        # the diagram's caption, about three screens down). A visitor decides in about ten seconds,
        # and the clip says nothing until it is played, so the sentence has to be readable
        # without sound. It names who judged the meaning (recommendation 3).
        "lede": "{stat:audio-hours} of real speech, transcribed by people and by algorithms, to read side by side and, "
                "where the licence allows, to hear. Most of what the algorithms get wrong is {stat:serious=minor}. But "
                # 12 Dec 2026: the random sample's figure (severity_page.per_hour), not the searches' floor
                # of about one an hour, which the sample shows to be about a fifth of them.
                # 13 Dec 2026: two sentences. The range and how the figure was reached are in the box behind the
                # underlined words (one sentence held a rate, a range and two qualifiers); who judged stays in the sentence.
                f"[[about {round(sample_hour['sample'])} times in an hour of audio|{sample_hour['sample']:.1f} an hour for each engine, on average "
                f"over the four data sets; 95% range {sample_hour['lo']:.1f} to {sample_hour['hi']:.1f}. Claude Sonnet, an AI model, read a random "
                "sample of the sentences where an engine differs from the human transcript and rated each from the text alone. Counted here: "
                "the ones it called a change or reversal of meaning and rated 3 or 4 out of 4. Counting every sentence rated 3 or 4, "
                f"whatever the judge called it, gives {sample_hour['level']:.1f} an hour ({sample_hour['levelLo']:.1f} to {sample_hour['levelHi']:.1f}); "
                "the project's paper counts that way. The severity page has the detail.]], "
                "an engine makes an error that changes what the transcript says, by an AI judge's rating.",
        # The diagram's caption: the four kinds of speech shown, the rest folded under "More".
        "caption": "The speech: Supreme Court arguments, friends on video calls in many accents, interviews in "
                   "African American Language, and company earnings calls.",
        "ledeMore": ["When an algorithm changes the meaning, {stat:reads-smoothly=often} the sentence still reads smoothly.",
                     "People tidy too, leaving out ums and false starts. But their tidying changed the meaning in "
                     "{stat:tidy-meaning-human:count} places we checked."],
        "ai": ai_use(built),
        "opposite": opposite, "oppositeStakes": stakes,
        "shown": shown,
        "kinds": kinds, "engines": list(site_stats.MAIN), "datasets": datasets,
        "queue": queue(), "roadmap": roadmap(),
        "credit": " ".join(DATASETS[c]["credit"] for c in pages),
    }


def compare(pages: dict, built: dict) -> dict:
    """Every data set side by side: error rates by engine, and the five kinds per hour."""
    engines = list(dict.fromkeys(e for c in DATASETS for e in DATASETS[c]["engines"]))
    rates = []
    for engine in engines:
        row = {"engine": engine}
        for corpus, page in pages.items():
            got = [r["rate"] for r in page["big"]["rates"] if r["engine"] == engine]
            row[corpus] = got[0] if got else None
        rates.append(row)
    # One row per engine and data set, for the compare page's chart (17 Nov 2026, Noah:
    # "by dataset and/or model(s)"): each kind per hour, and of the rule's negation
    # cases how many Sonnet read and the share it says really reverse the meaning.
    kinds = []
    for corpus, page in pages.items():
        for row in page["big"]["classes"]["rows"]:
            share = opposite_share(corpus, row["engine"])
            out = {"dataset": corpus, "engine": row["engine"], "hours": row["hours"],
                   **{k: row.get(k) for k, _ in CLASS_COLUMNS},
                   "judged": share["n"], "share": share["share"], "verdicts": share["verdicts"]}
            out["reversals"] = (round(row["opposite"] * share["share"] / 100, 2)
                                if share["share"] is not None and row.get("opposite") is not None else None)
            if (corpus, row["engine"]) in site_stats.DELETIONS_HELD:
                out["held"] = ["skips"]
            kinds.append(out)
    return {"built": built["date"], "pages": built["pages"],
            "datasets": [{"key": c, "name": DATASETS[c]["name"], "file": DATASETS[c]["file"]} for c in pages],
            "engines": engines, "rates": rates, "kinds": kinds,
            "classColumns": [{"key": k, "label": label} for k, label in CLASS_COLUMNS]}


def smoothing(pages: dict, built: dict) -> dict:
    """Which engines tidy speech (until 14 Dec 2026 "Language-model smoothing"): rates, the judge's tables and example pairs (tools/smoothing_page.py)."""
    import smoothing_page
    return {"built": built["date"], "pages": built["pages"], **smoothing_page.page_data(clips=True)}


#: Who made each engine, for the page on how AI was used (engine-architectures.md).
MAKERS = {"Qwen3": "Alibaba", "Whisper": "OpenAI", "Parakeet": "NVIDIA", "Canary": "NVIDIA",
          "Voxtral": "Mistral", "Granite": "IBM", "Granite Plus": "IBM", "Nemotron": "NVIDIA"}


def commit_counts() -> dict:
    """How many of the project's git commits name Claude as a co-author."""
    import subprocess
    try:
        log = subprocess.run(["git", "log", "--format=%x1e%B"], cwd=CAPSTONE, capture_output=True,
                             text=True, encoding="utf-8", check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return {"total": 0, "claude": 0}
    commits = [c for c in log.split("\x1e") if c.strip()]
    return {"total": len(commits), "claude": sum("Co-Authored-By: Claude" in c for c in commits)}


def ai_use(built: dict) -> dict:
    """The facts on the page about how AI was used, counted rather than typed in."""
    return {"built": built["date"], "pages": built["pages"],
            "engines": [{"name": ENGINE_NAMES[e], "maker": MAKERS[e]} for e in ENGINE_NAMES],
            "cases": int((counted().s_meaning != "").sum()), "commits": commit_counts()}


# ---------------------------------------------------------------------------

def restart_total() -> int:
    """Restart deletions counted by the edits search, every engine and data set, to the thousand."""
    path = FINDINGS / "failures" / "edits" / "counts.csv"
    if not path.exists():
        return 0
    return int(round(pd.read_csv(path).restarts_dropped.sum(), -3))


# ---------------------------------------------------------------------------
# A page for each card, so one card can be shared (Noah, 18 Nov 2026)

#: Every card ever published, with the number in its address: card-<data set>-<number>.html.
#: Kept from build to build so a shared link keeps working. A card matches an entry of the
#: same data set, recording and engine starting within CARD_MATCH_SECONDS (the timing
#: repairs move a start a little); a card no longer shown keeps its page, with a note.
CARD_IDS = FINDINGS / "site" / "card-ids.csv"
CARD_ID_COLUMNS = ["id", "corpus", "recording", "engine", "kind", "start", "title", "first_shown", "last_shown"]
CARD_MATCH_SECONDS = 1.0


def load_card_ids() -> list[dict]:
    if not CARD_IDS.exists():
        return []
    return pd.read_csv(CARD_IDS, dtype=str, keep_default_na=False).to_dict("records")


def assign_card_ids(corpus: str, sections: list[dict], ids: list[dict], today: str) -> None:
    """Give each of a data set's cards its lasting number and its page's address (`share`)."""
    for section in sections:
        for c in section["cards"]:
            hit = next((r for r in ids if not r.get("_now") and r["corpus"] == corpus
                        and r["recording"] == str(c["recording"]) and r["engine"] == c["engine"]
                        and abs(float(r["start"]) - float(c["start"])) <= CARD_MATCH_SECONDS), None)
            if hit is None:
                number = 1 + max((int(r["id"].rsplit("-", 1)[1]) for r in ids if r["corpus"] == corpus), default=0)
                hit = {"id": f"{corpus}-{number:03d}", "corpus": corpus, "recording": str(c["recording"]),
                       "engine": c["engine"], "first_shown": today}
                ids.append(hit)
            hit.update({"kind": c["kind"], "start": f"{float(c['start']):.2f}", "title": c["title"],
                        "last_shown": today, "_now": (section["kind"], section["title"], c)})
            c["share"] = f"card-{hit['id']}.html"


def card_pages(ids: list[dict], built: dict) -> int:
    """Write site/card-<id>.html for every card ever published, and the list of them."""
    for old in SITE.glob("card-*.html"):
        old.unlink()
    for r in ids:
        corpus = r["corpus"]
        data = {"built": built["date"], "pages": built["pages"],
                "dataset": {"name": DATASETS[corpus]["name"], "file": DATASETS[corpus]["file"]},
                "credit": DATASETS[corpus]["credit"]}
        if r.get("_now"):
            kind, title, c = r["_now"]
            data |= {"card": c, "section": {"kind": kind, "title": title}}
        else:
            data |= {"retired": {"title": r["title"], "first": r["first_shown"], "last": r["last_shown"]}}
        page = fill("card.html", data, f"{r['title']}: Writing Down Speech Is Harder Than It Sounds")
        (SITE / f"card-{r['id']}.html").write_text(page, encoding="utf-8")
    CARD_IDS.parent.mkdir(exist_ok=True)
    pd.DataFrame([{k: r.get(k, "") for k in CARD_ID_COLUMNS} for r in ids]).to_csv(CARD_IDS, index=False, encoding="utf-8")
    shown = sum(1 for r in ids if r.get("_now"))
    print(f"card pages: {shown} shown, {len(ids) - shown} no longer shown (findings/site/card-ids.csv)")
    return shown


#: The severity page in the Findings list (8 Dec 2026). Its numbers are on the page itself.
SEVERITY_STATEMENT = {"title": "Most machine errors barely matter, and a few change the facts",
                      "short": "An AI judge rated a random sample of the engines' errors from 0 (nothing a reader would care "
                               "about) to 4 (the meaning reversed or lost). Charts by engine and data set.",
                      "file": "severity.html"}


#: The audio page in the Findings list (10 Dec 2026). Its numbers are on the page itself.
AUDIO_STATEMENT = {"title": "A small part of the audio holds a large part of the errors",
                   "short": "Seconds where people talk at once or the speaker changes are a small share of the words and "
                            "a large share of the errors. Background noise matters less than it first appears.",
                   "file": "audio.html"}


def fill(template: str, data: dict, title: str = "") -> str:
    # {stat:...} tokens in the template's own sentences become statistics too (site_stats.fill).
    page = site_stats.fill((PAGES / template).read_text(encoding="utf-8"))
    menu = (WIDGETS / "menu.js").read_text(encoding="utf-8")
    for name in ("listen", "compare", "chart", "table", "cards", "credits", "plot"):
        page = page.replace(f"/*{name.upper()}*/", (WIDGETS / f"{name}.js").read_text(encoding="utf-8"))
    return (page.replace("/*TOKENS*/", (WIDGETS / "tokens.css").read_text(encoding="utf-8"))
                .replace("/*SITECSS*/", (PAGES / "site.css").read_text(encoding="utf-8"))
                .replace("/*SITEJS*/", menu + "\n" + (PAGES / "site.js").read_text(encoding="utf-8"))
                .replace("/*EXPLORERS*/{}", json.dumps(EXPLORER_URLS))
                .replace("/*TITLE*/", title)
                .replace("/*DATA*/{}", json.dumps(site_stats.fill(data), ensure_ascii=False)))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--clips", action="store_true", help="cut the failure cards' clips again")
    args = parser.parse_args()
    built = {"date": date.today().isoformat(),
             "pages": [{"file": s["file"], "name": s["name"], "corpus": c} for c, s in DATASETS.items()]}
    SITE.mkdir(exist_ok=True)
    import findings_page   # every number worked out from the data now (tools/findings_page.py)
    # Worked out first: each data-set page's headline comes from the same calculation.
    findings = findings_page.page_data()
    card_ids = load_card_ids()
    pages = {}
    for corpus, spec in DATASETS.items():
        # The headline's rates (findings_page, from recordings.csv) and the chart's (the
        # benchmark tables) must agree: on 18 Nov the CORAAL headline said 12.2% over a
        # chart saying 12.4%, because benchmark.csv was not made again after the re-runs.
        lead = findings_page.LEADERS.get(spec["name"]) or findings_page.LEADERS.get(corpus)
        if lead:
            chart = {r["engine"]: r["rate"] for r in overall_rates(corpus)}
            off = {e: (round(r, 2), chart.get(e)) for e, r in lead["rates"].items()
                   if chart.get(e) is not None and abs(r - chart[e]) > 0.015}
            if off:
                raise SystemExit(f"STOP: {corpus}'s headline and chart rates disagree (headline, chart): {off}. "
                                 "Run tools/benchmark_tables.py after tools/build_data.py.")
        facts = dataset_facts(corpus)
        wrong = failures(corpus, args.clips)
        has_audio = spec.get("clips", True)
        serious = serious_cards(corpus, wrong) if has_audio else None
        data = {
            "built": built["date"], "pages": built["pages"], "file": spec["file"], "corpus": corpus,
            "refName": reference_by.name(corpus),   # "the record" or "the reference transcript"
            "name": spec["name"], "title": spec["title"], "lede": spec["lede"], "ledeMore": spec.get("ledeMore", []),
            "facts": facts, "source": SOURCES[corpus],
            "big": {"rates": chart_rates(corpus), "classes": class_rates(corpus),
                    "opposite": opposite_share(corpus)},
            # One line shown, the rest under "How the cards were picked" (20 Nov 2026).
            "wrongIntro": {"head": WRONG_INTRO["head"],
                           "detail": WRONG_INTRO["detail"] if has_audio else NO_AUDIO_INTRO,
                           "picked": WRONG_INTRO["picked"] if has_audio else "",
                           "more": ([WRONG_INTRO["serious"].replace("{serious}", serious.mark(style="count"))] + JUDGE_NOTE)
                           if has_audio else [NO_AUDIO_MORE, JUDGE_NOTE[0], JUDGE_NOTE[-1]]},
            "noAudio": not has_audio,
            # The diagram's footnote: how many rated spots the card-picking models learned from.
            # Only pages with audio have cards, so only they show the diagram (21 Nov 2026).
            "flowRated": site_stats.get("card-model-rated").mark() if has_audio else None,
            "doubtLine": for_corpus("Claude Sonnet, reading the cases found here, thinks the human transcript itself "
                                    "looks wrong in {stat:reference-doubt-{c}} of them.", corpus),
            "bigHead": findings_page.leader_line(corpus),
            # The word error rate before the first card (3 Dec 2026): it was ten screens down.
            "rateLine": findings_page.rate_range(corpus),
            "failures": wrong,
            # One line over the table, the definition folded (20 Nov 2026).
            "scores": scores(corpus) | {
                "head": "Word error rate, term by term" if corpus == "scotus" else "Word error rate, part by part",
                "intro": "Errors per 100 words of the human transcript. Lower is better.",
                "more": "Word error rate (WER): errors over every reference word, pooled over the "
                        + ("arguments" if corpus == "scotus" else "recordings")
                        + ", in percent, scored on normalized text (the benchmark rule: case, punctuation and fillers ignored). "
                          "Click a heading to sort."},
            "extras": spec["extras"], "coverage": coverage(corpus),
            "credit": spec["credit"], "credits": [CREDITS[corpus]],
            "referenceDoubt": reference_doubt(corpus),
            "whole": whole_recordings(corpus),
        }
        for k in data["failures"]:
            if k["kind"] == "opposite":
                k["tally"] = opposite_tally(corpus, f"{facts[0]['n']} {spec['unit']}")
        if "odds" in spec["extras"]:
            data["odds"] = error_model(corpus)
        assign_card_ids(corpus, data["failures"], card_ids, built["date"])
        page = fill("dataset.html", data, f"{spec['name']}: Writing Down Speech Is Harder Than It Sounds")
        (SITE / spec["file"]).write_text(page, encoding="utf-8")
        pages[corpus] = data
        print(f"site/{spec['file']}: {len(page) / 1e6:.2f} MB; "
              f"{sum(len(k['cards']) for k in data['failures'])} cards")
    # Every card's quality check, shown or not (card_quality()).
    if QC_ROWS:
        qc = pd.DataFrame(QC_ROWS).drop_duplicates()
        qc.to_csv(FINDINGS / "audit" / "card-quality.csv", index=False, encoding="utf-8")
        print(f"card quality: {(qc.shown == 'yes').sum()} shown, {(qc.shown == 'no').sum()} held back "
              f"(findings/audit/card-quality.csv)")
    if LOUDNESS:
        (CARD_CLIPS / "loudness.json").write_text(json.dumps(LOUDNESS, indent=1), encoding="utf-8")
    card_pages(card_ids, built)
    # The findings as statements, each on its own page, and the pages that use their examples (25 Nov 2026).
    import finding_pages
    stated, shared = finding_pages.build(findings, pages)
    base = {"built": built["date"], "pages": built["pages"]}
    by_id = {f["id"]: f for s in findings["sections"] for f in s["findings"]}
    for old in SITE.glob("finding-*.html"):
        if old.name not in {p["file"] for p in stated}:
            old.unlink()
    for i, p in enumerate(stated):
        after = stated[(i + 1) % len(stated)]
        data = base | {"names": findings["names"], "engines": findings["engines"], "literature": findings["literature"] if p.get("literature") else [],
                       "page": p | {"findings": [by_id[f] for f in p["findings"]], "next": {"file": after["file"], "title": after["title"]}}}
        (SITE / p["file"]).write_text(fill("finding.html", data, p["title"]), encoding="utf-8")
    (SITE / "basics.html").write_text(fill("basics.html", base | finding_pages.basics(shared, pages), "Transcription Basics"), encoding="utf-8")
    (SITE / "explore.html").write_text(fill("explore.html", base | {"datasets": [
        {"name": s["name"], "file": s["file"], "corpus": c, "text": finding_pages.DATASET_TEXT[c], "whole": whole_recordings(c)}
        for c, s in DATASETS.items()]}, "Listen and Explore"), encoding="utf-8")
    (SITE / "how.html").write_text(fill("how.html", base, "How It Was Done"), encoding="utf-8")
    first = stated[0]
    page = fill("front.html", front(pages, built, shared["moments"]) | {"point": {"title": first["title"], "file": first["file"], "scored": first["scored"]},
                                                                      "points": shared["points"]})
    (SITE / "index.html").write_text(page, encoding="utf-8")
    # Where the work stands and what is planned: off the front page since 14 Nov 2026.
    (SITE / "about.html").write_text(fill("about.html", {"built": built["date"], "pages": built["pages"],
                                                         "queue": queue(), "roadmap": roadmap()},
                                          "About This Project"), encoding="utf-8")
    (SITE / "compare.html").write_text(fill("compare.html", compare(pages, built), "Comparing the data sets"), encoding="utf-8")
    (SITE / "smoothing.html").write_text(fill("smoothing.html", smoothing(pages, built), "Which Engines Tidy Speech"), encoding="utf-8")
    import models_page     # the engines as their makers describe them (findings/models/)
    (SITE / "models.html").write_text(fill("models.html", {"built": built["date"], "pages": built["pages"],
                                                          **models_page.page_data()}, "The Models"), encoding="utf-8")
    (SITE / "findings.html").write_text(fill("findings.html", base | finding_pages.listed(stated, {"severity": SEVERITY_STATEMENT, "audio": AUDIO_STATEMENT}) | {
        "moved": finding_pages.moved(stated), "factChecks": findings["factChecks"]}, "Findings"), encoding="utf-8")
    (SITE / "ai.html").write_text(fill("ai.html", ai_use(built), "How AI Was Used"), encoding="utf-8")
    # Where the standard scoring counts the same words as an error (Noah, 21 Nov 2026).
    import normalizer_page
    (SITE / "normalizer.html").write_text(fill("normalizer.html", normalizer_page.page_data(built),
                                               "How Errors Are Counted"), encoding="utf-8")
    # How serious the errors are: the judged sample's error profile (Noah, 8 Dec 2026).
    import severity_page
    (SITE / "severity.html").write_text(fill("severity.html", severity_page.page_data(built) | {"credit": " ".join(DATASETS[c]["credit"] for c in DATASETS)},
                                             "How Serious the Errors Are"), encoding="utf-8")
    # Where in the audio the errors are: the audio-condition labels (Noah, 10 Dec 2026).
    import audio_page
    (SITE / "audio.html").write_text(fill("audio.html", audio_page.page_data(built) | {"credit": " ".join(DATASETS[c]["credit"] for c in DATASETS)},
                                          "Where in the Audio the Errors Are"), encoding="utf-8")
    # Every presentation chart, redrawn so it can be hovered and filtered (Noah, 11 Dec 2026).
    import site_charts
    (SITE / "charts.html").write_text(fill("charts.html", site_charts.page_data(built), "All the Charts"), encoding="utf-8")
    # The data page lists the tables tools/build_data.py wrote; run that first.
    tables = SITE / "data" / "tables.json"
    (SITE / "data.html").write_text(fill("data.html", {
        "built": built["date"], "pages": built["pages"], "credits": list(CREDITS.values()),
        # Restart deletions the edits search counted (fact-check site-44: the typed-in
        # "about 80,000" had gone stale), rounded to the thousand.
        "restarts": restart_total(),
        # The numbers in the page's sentences (rows not counted, Play buttons, clip length),
        # worked out from errors.csv and row-clips.json (claims fact-check, 14 Nov 2026).
        **build_data.page_data(),
        "tables": json.loads(tables.read_text(encoding="utf-8")) if tables.exists() else {}}), encoding="utf-8")
    clips = sorted((SITE / "clips" / "failures").rglob("*.mp3"))
    print(f"site/index.html: {len(page) / 1e6:.2f} MB; {len(clips)} card clips, "
          f"{sum(p.stat().st_size for p in clips) / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
