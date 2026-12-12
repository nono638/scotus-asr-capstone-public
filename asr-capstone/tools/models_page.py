"""The Models page: each engine as its makers describe it.

Written on 13 November 2026. Reads findings/models/models.json and README.md (a sourced
fact sheet: every fact from model cards, release posts and technical reports, with its link
and mostly a verbatim quote; a benchmark one maker reported about another's model says so
in reported_by, and the repository's own counts say so; null where the makers don't say) and lays
them out for tools/site_page/models.html. Nothing is typed in here.

    import models_page; models_page.page_data()   # called by tools/build_site.py
"""

from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path

CAPSTONE = Path(__file__).resolve().parents[1]
MODELS = CAPSTONE / "findings" / "models"
DATA = CAPSTONE / "site" / "data"


def md(text: str) -> str:
    """A line of the README's markdown as safe HTML: escaped first, then bold, italics,
    code and links put back."""
    out = html.escape(text, quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", out)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', out)
    return out


def section(name: str, stop: str | None = None) -> list[dict]:
    """One '## name' section of the README as paragraphs and lists ('- ' or '1. ' items,
    continued on indented lines), up to a line starting with `stop` if given."""
    text = (MODELS / "README.md").read_text(encoding="utf-8")
    m = re.search(rf"^## {re.escape(name)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        return []
    blocks, para, items = [], [], None
    item = re.compile(r"^(?:[-*]|\d+\.)\s+")

    def close():
        nonlocal para, items
        if para:
            blocks.append({"p": md(" ".join(para))})
        if items:
            blocks.append({"list": [md(x) for x in items]})
        para, items = [], None

    for line in m.group(1).strip().splitlines():
        if stop and line.startswith(stop):
            break
        if line.startswith("|"):
            continue   # tables are drawn from models.json instead
        if not line.strip():
            close()
        elif item.match(line):
            if para:
                blocks.append({"p": md(" ".join(para))})
                para = []
            items = (items or []) + [item.sub("", line).strip()]
        elif items and line.startswith(" "):
            items[-1] += " " + line.strip()
        else:
            para.append(line.strip())
    close()
    return blocks


def value(x) -> str:
    """The plain value of a field that may be a string, a {value/summary/total} record or null."""
    if x is None:
        return ""
    if isinstance(x, dict):
        for k in ("value", "summary", "total"):
            if x.get(k):
                return str(x[k])
        return ""
    if isinstance(x, list):
        return ", ".join(map(str, x))
    return str(x)


def quoted(x, label: str = "") -> list[dict]:
    """Every {quote, source} found in a field, as [{label, quote, source}]."""
    out = []
    if isinstance(x, dict):
        if x.get("quote"):
            out.append({"label": x.get("label_note") or label, "quote": x["quote"], "source": x.get("source", "")})
        for q in x.get("quotes") or []:
            if isinstance(q, dict) and q.get("quote"):
                out.append({"label": label, "quote": q["quote"], "source": q.get("source", x.get("source", ""))})
            elif isinstance(q, str):
                out.append({"label": label, "quote": q, "source": x.get("source", "")})
    elif isinstance(x, list):
        for item in x:
            out += quoted(item, label)
    return out


LIMIT_LABELS = {"hallucination": "Hallucination", "repetition": "Repetition", "loops": "Loops",
                "fillers_disfluencies": "Fillers and disfluencies", "limits": "Limits", "known_risks": "Known risks",
                "output_robustness": "Output", "paper_failure_modes": "Failure modes", "training_overlap": "Training overlap"}


def engine(e: dict) -> dict:
    p = e.get("parameters") or {}
    out = e.get("outputs") or {}
    limits = e.get("hallucination_fillers_limits") or {}
    limit_quotes = []
    for k, label in LIMIT_LABELS.items():
        limit_quotes += quoted(limits.get(k), label)
    return {
        "id": e["id"], "name": e["name"], "maker": e.get("maker", ""), "checkpoint": e.get("checkpoint_id", ""),
        "usedOn": e.get("used_on") or [],
        "released": value(e.get("release_date")), "releasedSource": (e.get("release_date") or {}).get("source", ""),
        "size": value(p), "textSide": p.get("text_side") or "", "encoder": p.get("audio_encoder") or "",
        "design": e.get("architecture_plain", ""),
        "training": value(e.get("training_data")), "trainingSource": (e.get("training_data") or {}).get("source", ""),
        "transcriptOrigin": (e.get("training_data") or {}).get("transcript_origin") or "",
        "languages": value(e.get("languages")), "audioLength": value(e.get("audio_length")),
        "punctuation": out.get("punctuation_and_capitals") or "", "style": out.get("style") or "",
        "timestamps": out.get("timestamps") or "", "licence": value(e.get("licence")),
        "intended": quoted(e.get("intended_use"), "Intended use"),
        "aims": quoted(e.get("design_aims"), "Design aims"),
        "limits": limit_quotes,
        "limitsNote": limits.get("note") or "",
        "benchmarks": [{"name": b.get("benchmark", ""), "value": b.get("value") or "", "quote": b.get("quote") or "",
                        "source": b.get("source", ""),
                        "by": b.get("reported_by", "")} for b in e.get("benchmarks") or []],
    }


#: Each engine's design, one of three, as the README's "In short" groups them: an
#: encoder-decoder whose text side learned only from transcripts (Whisper, Canary); a
#: transducer with almost no text side (Parakeet); an audio encoder bolted onto a pretrained
#: text LLM (Qwen3, Voxtral, both Granites, Nemotron). Each agrees with the engine's own
#: architecture_plain in models.json. The page's diagram (models.html) draws the three.
FAMILY = {"qwen3-asr-1.7b": "llm", "whisper-large-v3": "encdec", "parakeet-tdt-0.6b-v3": "transducer",
          "nemotron-3.5-transcribe": "llm", "canary-1b-v2": "encdec", "granite-speech-4.1-2b": "llm",
          "voxtral-mini-3b-2507": "llm", "granite-speech-4.1-2b-plus": "llm"}

#: Each maker's philosophy in one plain line, reworded from the bold titles of the README's
#: "The philosophies, in the makers' words" (20 Nov 2026, Noah: one-liners, the rest folded).
#: Keyed by the names before the title's colon; a title not listed here is shown as it is.
IDEA = {"Whisper": "Learn from the internet's transcripts, as they are.",
        "Canary and Parakeet": "Speed for the accuracy, learned mostly from text that Whisper wrote.",
        "Qwen3-ASR": "Understand first, then write.",
        "Voxtral Mini": "An audio chat model that can also transcribe.",
        "Granite Speech 4.1": "Small and efficient, for business use, trained mostly on public data.",
        "Nemotron 3.5 Transcribe": "There is no single correct transcript, so you pick the style."}


def philosophies(engines: list[dict]) -> list[dict]:
    """Gives each engine its maker's philosophy from the README (`idea`, one line, and
    `ideaBody`, the paragraph in the makers' words) and returns what is left: the closing
    "In short" paragraph, which sums up the three designs."""
    rest = []
    for b in section("The philosophies, in the makers' words"):
        m = re.match(r"<strong>(.+?)</strong>\s*(.*)", b.get("p", ""), re.S)
        if not m or ":" not in m.group(1):
            rest.append({"p": m.group(2)} if m else b)   # "In short." loses its bold label
            continue
        who, idea = (x.strip() for x in m.group(1).split(":", 1))
        names = [n.strip() for n in re.split(r"\band\b", who)]
        for e in engines:
            if any(e["name"].startswith(n) for n in names):
                e["idea"] = IDEA.get(who) or idea[:1].upper() + idea[1:]
                e["ideaBody"] = m.group(2)
    missing = [e["name"] for e in engines if "idea" not in e]
    if missing:
        raise SystemExit(f"models_page: no philosophy in findings/models/README.md for {missing}")
    return rest


def page_data() -> dict:
    d = json.loads((MODELS / "models.json").read_text(encoding="utf-8"))
    DATA.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(MODELS / "models.json", DATA / "models.json")
    engines = [engine(e) for e in d["engines"]]
    for e in engines:
        if e["id"] not in FAMILY:
            raise SystemExit(f"models_page: {e['id']} has no design family in FAMILY")
        e["family"] = FAMILY[e["id"]]
    return {"checked": d.get("checked", ""), "engines": engines,
            "inShort": philosophies(engines),
            # Only the disagreements between sources; the notes on this repository's own
            # files stay in the README (fact-check models-42).
            "conflicts": section("Conflicts found", stop="With this repository")}


if __name__ == "__main__":
    got = page_data()
    for e in got["engines"]:
        print(e["name"], "|", e["family"], "|", e["idea"], "|", e["released"], "|", e["size"][:60], "|",
              len(e["aims"]), "aims,", len(e["limits"]), "limit quotes")
    print(len(got["inShort"]), "summary blocks;", len(got["conflicts"]), "conflict blocks")
