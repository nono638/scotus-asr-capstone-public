"""Build the website's data: two big tables of all the ASR work, and the smaller ones.

    python tools/build_data.py
    python tools/build_data.py --tables     # only the smaller tables (seconds; needs no runs)

Writes into site/data/ (not in git; rebuilt from findings/ and the saved line-ups):

- recordings.csv: one row per recording and engine, every data set, the current
  runs only (tools/lineup.py). Error rate on the benchmark rule, counted from the
  same line-up the failure searches use, and how many cases of each kind the
  searches found there.
- errors.csv: one row per case the failure searches list (meaning changes,
  invented words, edits, skips, breakdowns, and the spots where every engine
  disagrees with the reference), with what the AI judge said about it. The
  restarts an engine tidied away (about 80,000) are counted, not listed. Qwen's
  answers are left out while its run is unfinished (build_site.SHOW_QWEN).
- tables-<group>.json and tables-rerun-<group>.json: the tables from findings/ that
  tools/data_tables.csv names, a few bundles of them (the host allows 511 files a
  page). Tier 1 backs something the site shows and is grouped by the page it backs;
  tier 2 ("rerun") is for re-running the analysis. Nothing else under findings/ is
  published: a CSV that data_tables.csv does not name stays off the site and is
  printed under "not sorted yet" (Noah, 12 Dec 2026).
- tables.json: the list of those bundles, with the counts the page's sentences use.

The per-second table is not built or published here: it is too big for the host, and is a
release on the public GitHub repository. seconds_release() reads where it is and what it
holds from tools/seconds_release.json, for the data page's fourth tab.

The data page (site/data.html, from tools/site_page/data.html) loads these.
page_data() works out the numbers in that page's own sentences, with their hover
boxes and site/data/stat-data-*.csv; build_site.py puts them in the page.
"""

from __future__ import annotations

import csv
import fnmatch
import functools
import json
import re
import sys
from datetime import date
from pathlib import Path

import pandas as pd

CAPSTONE = Path(__file__).resolve().parent.parent
FINDINGS = CAPSTONE / "findings"
OUT = CAPSTONE / "site" / "data"
sys.path.insert(0, str(Path(__file__).resolve().parent))

#: The keep-list: which tables from findings/ are on the data page, one line per table
#: (tier, group, path, description). Until 12 Dec 2026 every CSV under findings/ went out
#: unless LEAVE_OUT named it, which is how Noah's own ratings came to be published. Now a
#: table is published only if this file names it for tier 1 or tier 2.
KEEP_LIST = Path(__file__).resolve().parent / "data_tables.csv"
#: The per-second table's release on GitHub: its addresses, sizes and counts, as read from the
#: release on 12 Dec 2026. The file's own note says how to update it.
SECONDS_RELEASE = Path(__file__).resolve().parent / "seconds_release.json"
#: Where the working files that are not on the site can be found.
REPO_FINDINGS = "https://github.com/nono638/scotus-asr-capstone-public/tree/main/asr-capstone/findings"
#: Tier 1, the tables behind what the site shows: a bundle's key, its name on the page, and
#: the pages it backs (words, address). Shown in this order.
TIER_1 = [
    ("rates", "Error rates on each data set", [("the front page", "index.html"), ("the data-set pages", "scotus.html"), ("the charts", "charts.html")]),
    ("scoring", "How errors are counted", [("How errors are counted", "normalizer.html"), ("the findings", "findings.html")]),
    ("searches", "The error searches", [("the engines compared", "compare.html"), ("the data-set pages", "scotus.html")]),
    ("cards", "The example cards", [("the cards on the data-set pages", "scotus.html")]),
    ("factcheck", "The fact-checks", [("the findings", "findings.html")]),
    ("severity", "How serious the errors are", [("How serious the errors are", "severity.html")]),
    ("audio", "Where in the audio the errors are", [("Where in the audio the errors are", "audio.html"), ("the charts", "charts.html")]),
    ("smoothing", "The smoothing study", [("the smoothing study", "smoothing.html")]),
    ("engines", "Which words go wrong, and engines combined", [("the data-set pages", "scotus.html"), ("the charts", "charts.html")]),
]
#: Tier 2, for re-running the analysis: a bundle's key (its file is tables-rerun-<key>.json) and its name.
TIER_2 = [
    ("rates", "Error rates and scoring rules"),
    ("searches", "The error searches and the smoothing study"),
    ("judge", "The AI judges: the cases they read and their answers"),
    ("severity", "Severity: the measures, the samples and the checks"),
    ("people", "Listening and rating by people"),
    ("hypotheses", "The hypothesis tests"),
    ("audio", "Audio conditions"),
    ("words", "Which words go wrong"),
    ("crowd", "Engines compared word by word"),
    ("pipeline", "Checks of the pipeline"),
    ("overnight", "The audits of the paper's figures"),
]
#: Never in the bundles, whatever data_tables.csv says: already in errors.csv or
#: recordings.csv, scored before later fixes, or made by an older search a newer one replaced.
LEAVE_OUT = ["failures/meaning/candidates.csv", "failures/edits/candidates.csv", "failures/skips/candidates.csv",
             "failures/invented/candidates.csv", "failures/breakdown/candidates.csv", "failures/meaning/all-agree.csv",
             "judge/full-v1.csv", "judge/answers-claude-sonnet-5-5-full-v1.csv", "judge/answers-qwen3.8-27b-full-v1.csv",
             # Answers set aside when a case's text changed, and Qwen's while it runs.
             "-superseded.csv", "judge/answers-qwen3.8-27b-full-v1-",
             "harmonise/run-scotus250-parakeet/", "llm-format/", "invented-words/", "/cache/",
             # A side study's copies of the searches (LINEUP_EXTRA); Nemotron's are now the main ones.
             "with-"]
#: Bigger than this goes into a bundle only as its first rows.
MOST_ROWS = 5000

#: The list of what stays out of the public repo. Its findings/ lines are Noah's own
#: row-by-row ratings and listening labels (11 Dec 2026: "Leave my ratings out"), and they
#: stay off the data page too. Read from the one list, so the two cannot drift apart
#: (12 Dec 2026: the data page had been publishing them). Totals made from them still go out.
EXCLUDE_TXT = CAPSTONE.parent / ".claude" / "skills" / "publish-public" / "exclude.txt"


@functools.cache
def private_files() -> frozenset[str]:
    """The findings/ paths exclude.txt names, relative to findings/. Stops the build if it cannot tell."""
    prefix = "asr-capstone/findings/"
    try:
        lines = EXCLUDE_TXT.read_text(encoding="utf-8").splitlines()
    except OSError as e:
        raise SystemExit(f"build_data: cannot read {EXCLUDE_TXT} ({e}). It names the private ratings files that "
                         "must stay off the data page, so nothing is built without it.")
    found = frozenset(line.strip()[len(prefix):] for line in lines if line.strip().startswith(prefix))
    if not any(x.endswith(".csv") for x in found):
        raise SystemExit(f"build_data: {EXCLUDE_TXT} names no CSV under {prefix}; the private ratings files "
                         "should be listed there. Nothing is built until they are.")
    return found


def error_counts(alignment) -> tuple[int, int, int, int]:
    """(substituted, dropped, added, reference words) from one engine's line-up."""
    s = d = i = 0
    for c in alignment.chunks:
        if c.kind == "equal":
            continue
        r, h = c.ref_end - c.ref_start, c.hyp_end - c.hyp_start
        s += min(r, h)
        d += max(0, r - h)
        i += max(0, h - r)
    return s, d, i, len(alignment.reference.tokens)


def recordings_table(cases: pd.DataFrame) -> pd.DataFrame:
    import lineup
    # A spot where every engine differs from the record is kept once, under whichever
    # engine came first (find_meaning_changes.py), so it says nothing about that engine.
    cases = cases[cases.found_by != "every engine differs"]
    # Double-counted spots, skips at a chunk seam, and cases gone after the repair stay on
    # the data page with their reason, and out of the counts (tools/update_cases.py).
    cases = cases[cases.not_counted == ""]
    found = cases.groupby(["corpus", "recording", "engine", "kind"]).size().unstack(fill_value=0)
    judged = cases[cases.sonnet_meaning == "opposite"].groupby(["corpus", "recording", "engine"]).size()
    rows = []
    for corpus in lineup.PARTS:
        index = {}
        if corpus != "scotus":
            for line in (lineup.corpus_root(corpus) / "recordings.jsonl").read_text(encoding="utf-8").splitlines():
                e = json.loads(line)
                index[e["id"]] = e["duration"]
        jobs = lineup.recordings(corpus)
        for n, job in enumerate(jobs, 1):
            lined = lineup.load(job)
            runs = {m.name: m.run_dir.name for m in job["models"]}
            for engine, (_, _, alignment, words) in lined.items():
                s, d, i, words_in_ref = error_counts(alignment)
                seconds = index.get(job["docket"]) or max((w.end or 0) for w in words)
                key = (corpus, job["docket"], engine)
                row = {"corpus": corpus, "part": job["term"], "recording": job["docket"], "engine": engine,
                       "run": runs.get(engine, ""), "minutes": round(seconds / 60, 1),
                       "reference_words": words_in_ref, "error_rate": round(100 * (s + d + i) / words_in_ref, 2),
                       "substituted": s, "dropped": d, "added": i}
                for kind in ["meaning", "invented", "edits", "skips", "breakdown"]:
                    row[f"found_{kind}"] = int(found.loc[key, kind]) if key in found.index and kind in found.columns else 0
                row["judged_opposite"] = int(judged.get(key, 0))
                rows.append(row)
            if n % 50 == 0:
                print(f"  {corpus}: {n} of {len(jobs)}", flush=True)
    return pd.DataFrame(rows)


#: The site takes text files up to 16 MB. With every case judged, Sonnet's reasons
#: alone were 8.4 MB, so errors.csv keeps the first sentence of each (the whole
#: answer is in findings/judge/answers-claude-sonnet-5-5-full-v1.csv), and drops
#: the rule's evidence, which repeats record, engine_wrote and others_right.
REASON_MOST = 140
#: An edit spanning more than this many seconds has lost its place (the longest real one is a few seconds).
LOST_SPAN = 120


def first_sentence(text: str) -> str:
    end = re.search(r"[.!?](\s|$)", text)
    short = text[:end.end()].strip() if end else text
    return short if len(short) <= REASON_MOST else short[:REASON_MOST - 1].rstrip() + "…"


def errors_table() -> pd.DataFrame:
    import build_site
    t = build_site.judged().copy()
    breakdown = pd.read_csv(FINDINGS / "failures" / "breakdown" / "candidates.csv", dtype=str, keep_default_na=False)
    breakdown = breakdown[[c for c in t.columns if c in breakdown.columns]].copy()
    breakdown["case"] = [f"b{n:05d}" for n in range(1, len(breakdown) + 1)]
    breakdown["source"] = "breakdown"
    breakdown["start"] = breakdown.start.astype(float).round(2)
    t = pd.concat([t, breakdown], ignore_index=True)
    out = pd.DataFrame({
        "case": t.case, "corpus": t.corpus, "part": t.part, "recording": t.recording, "engine": t.engine,
        "kind": t.kind, "subkind": t.subkind, "start": t.start, "end": t.end,
        "record": t.record, "engine_wrote": t.engine_wrote,
        "record_context": t.record_context, "engine_context": t.engine_context,
        "others_right": t.others_right,
        "found_by": t.source.replace({"candidates": "failure search", "all-agree": "every engine differs"}),
        "not_counted": t.get("not_counted", pd.Series("", index=t.index)),
        "sonnet_meaning": t.get("s_meaning"), "sonnet_severity": t.get("s_severity"),
        "sonnet_reference_doubt": t.get("s_reference_doubt"),
        "sonnet_reason": t.get("s_reason", pd.Series(dtype=str)).fillna("").map(first_sentence),
        "qwen_meaning": t.get("q_meaning"), "qwen_severity": t.get("q_severity"),
        "sonnet_story_score": t.get("story_example"),
    })
    # A case whose place the search lost (both times 0, or an edit running from the
    # start of the recording to far into it) has no real time: shown as unknown,
    # with no clip and no link to a moment that isn't it.
    span = pd.to_numeric(out.end, errors="coerce") - out.start
    lost = (out.kind != "breakdown") & (((out.start == 0) & (span == 0)) | ((out.kind == "edits") & (span > LOST_SPAN)))
    out.loc[lost, "start"] = float("nan")
    out.loc[lost, "end"] = ""
    print(f"  {int(lost.sum())} rows have no real time: {', '.join(out.case[lost])}", flush=True)
    if not build_site.SHOW_QWEN:
        out = out.drop(columns=["qwen_meaning", "qwen_severity"])
    out["sonnet_severity"] = pd.to_numeric(out.sonnet_severity, errors="coerce").astype("Int64")
    if "qwen_severity" in out:
        out["qwen_severity"] = pd.to_numeric(out.qwen_severity, errors="coerce").astype("Int64")
    out["sonnet_story_score"] = pd.to_numeric(out.sonnet_story_score, errors="coerce").astype("Int64")
    text = [c for c in out.columns if c not in ("sonnet_severity", "qwen_severity", "sonnet_story_score", "start")]
    out[text] = out[text].fillna("")
    return out


#: The claude.ai host takes text files up to 16 MB. With Nemotron's cases (10 November
#: 2026) errors.csv passed that, so it is also written in parts under this size, each with
#: the header, named in errors-parts.json; the data page reads the parts and joins them.
#: errors.csv itself stays whole for the tools that read it.
PART_BYTES = 14_000_000


def write_parts(errors: pd.DataFrame) -> None:
    for old in OUT.glob("errors-*.csv"):
        old.unlink()
    import csv
    import io

    def as_line(values) -> str:
        buffer = io.StringIO()
        csv.writer(buffer, lineterminator="\n").writerow(["" if pd.isna(v) else v for v in values])
        return buffer.getvalue().replace("�", "?")

    # Row by row, so a field holding a line break never splits between two parts.
    header = as_line(errors.columns)
    lines = [as_line(row) for row in errors.itertuples(index=False)]
    parts, chunk, size = [], [], len(header.encode("utf-8"))
    for line in lines:
        n = len(line.encode("utf-8"))
        if chunk and size + n > PART_BYTES:
            parts.append(chunk)
            chunk, size = [], len(header.encode("utf-8"))
        chunk.append(line)
        size += n
    parts.append(chunk)
    names = []
    for i, chunk in enumerate(parts, 1):
        name = f"errors-{i}.csv"
        (OUT / name).write_text(header + "".join(chunk), encoding="utf-8", newline="\n")
        names.append(name)
    (OUT / "errors-parts.json").write_text(json.dumps(names), encoding="utf-8")
    print(f"  also in {len(names)} parts: " + ", ".join(
        f"{n} {(OUT / n).stat().st_size / 1e6:.1f} MB" for n in names), flush=True)


def keep_list() -> list[tuple[int, str, str, str]]:
    """The lines of data_tables.csv, in order: (tier, group, path or pattern, description)."""
    try:
        text = KEEP_LIST.read_text(encoding="utf-8")
    except OSError as e:
        raise SystemExit(f"build_data: cannot read {KEEP_LIST} ({e}). It says which tables go on the data page; "
                         "without it nothing would be published.")
    groups = {1: {k for k, *_ in TIER_1}, 2: {k for k, *_ in TIER_2}, 3: {""}}
    lines = []
    for n, row in enumerate(csv.reader(text.splitlines()), 1):
        if not row or row[0].lstrip().startswith("#") or row[0] == "tier":
            continue
        if len(row) != 4 or row[0] not in ("1", "2", "3"):
            raise SystemExit(f"build_data: {KEEP_LIST.name} line {n}: expected tier (1, 2 or 3), group, table, description; got {row}")
        tier, group, table, desc = int(row[0]), row[1].strip(), row[2].strip(), row[3].strip()
        if group not in groups[tier]:
            raise SystemExit(f"build_data: {KEEP_LIST.name} line {n}: tier {tier} has no group {group!r} "
                             f"(the groups are TIER_1 and TIER_2 in build_data.py; tier 3 has none)")
        if tier < 3 and any(c in table for c in "*?["):
            raise SystemExit(f"build_data: {KEEP_LIST.name} line {n}: a tier {tier} line names one file, not a pattern "
                             f"({table}), so that a new file is never published without being named")
        lines.append((tier, group, table, desc))
    return lines


def left_out(rel: str) -> bool:
    return (any(x in f"/{rel}" for x in LEAVE_OUT if x.startswith(("/", "-")))
            or any(rel.startswith(x) for x in LEAVE_OUT))


def sort_tables() -> dict:
    """Every CSV under findings/, sorted by data_tables.csv.

    Returns {"keep": [(tier, group, rel, description)], "tier3": [rel], "left_out": [rel],
    "private": [rel], "unsorted": [rel]}. Only "keep" is published. The first line of the
    keep-list that matches a table decides. Two guards come before it: a file exclude.txt
    names (Noah's own ratings) stops the build if a tier 1 or 2 line matches it, and a file
    LEAVE_OUT names is left out whatever the keep-list says."""
    lines = keep_list()
    out = {"keep": [], "tier3": [], "left_out": [], "private": [], "unsorted": []}
    for path in sorted(FINDINGS.rglob("*.csv")):
        rel = path.relative_to(FINDINGS).as_posix()
        if any(fnmatch.fnmatchcase(rel, x) for x in private_files()):
            listed = [f"tier {t}: {table}" for t, _, table, _ in lines if t < 3 and fnmatch.fnmatchcase(rel, table)]
            if listed:
                raise SystemExit(f"build_data: {KEEP_LIST.name} lists findings/{rel} for the data page ({'; '.join(listed)}), "
                                 f"but {EXCLUDE_TXT.name} keeps that file private (Noah's own ratings). "
                                 f"Take the line out of {KEEP_LIST.name}. Nothing was built.")
            out["private"].append(rel)
            continue
        if left_out(rel):
            out["left_out"].append(rel)
            continue
        line = next((x for x in lines if fnmatch.fnmatchcase(rel, x[2])), None)
        if line is None:
            out["unsorted"].append(rel)
        elif line[0] == 3:
            out["tier3"].append(rel)
        else:
            out["keep"].append((line[0], line[1], rel, line[3]))
    named = {rel for _, _, rel, _ in out["keep"]}
    missing = [table for t, _, table, _ in lines if t < 3 and table not in named
               and not (FINDINGS / table).exists()]
    if missing:
        print(f"  {KEEP_LIST.name} names {len(missing)} tables that are not in findings/: {', '.join(missing)}", flush=True)
    return out


def bundle_key(tier: int, group: str) -> str:
    return group if tier == 1 else f"rerun-{group}"


def bundles(keep: list[tuple[int, str, str, str]]) -> dict[str, dict]:
    import build_explorer
    out = {bundle_key(1, key): {"title": title, "tier": 1, "backs": [list(b) for b in backs], "tables": []}
           for key, title, backs in TIER_1}
    out |= {bundle_key(2, key): {"title": title, "tier": 2, "backs": [], "tables": []} for key, title in TIER_2}
    for tier, group, rel, desc in keep:
        path = FINDINGS / rel
        try:
            table = pd.read_csv(path, dtype=str, keep_default_na=False)
        except Exception as e:
            print(f"  {rel}: could not be read ({e}); left out", flush=True)
            continue
        rows = len(table)
        if rows > MOST_ROWS:
            table = table.head(MOST_ROWS)
        out[bundle_key(tier, group)]["tables"].append({"path": rel, "rows": rows, "shown": len(table),
                                                       "desc": desc or build_explorer.describe(path),
                                                       "csv": table.to_csv(index=False)})
    return out


def write_tables() -> dict:
    """Write the bundles and tables.json; returns what tables.json holds."""
    found = sort_tables()
    for old in OUT.glob("tables*.json"):      # a bundle no longer made must not stay on the site
        old.unlink()
    groups = []
    for key, bundle in bundles(found["keep"]).items():
        if not bundle["tables"]:
            continue
        leaked = [t["path"] for t in bundle["tables"]
                  if any(fnmatch.fnmatchcase(t["path"], x) for x in private_files())]
        if leaked:     # the second guard again, on what is about to be written
            raise SystemExit(f"build_data: {', '.join(leaked)} is private ({EXCLUDE_TXT.name}) and was about to be published.")
        path = OUT / f"tables-{key}.json"
        path.write_text(json.dumps({"title": bundle["title"], "tables": bundle["tables"]},
                                   ensure_ascii=False).replace("\ufffd", "?"), encoding="utf-8")
        size = path.stat().st_size / 1e6
        groups.append({"key": key, "title": bundle["title"], "tier": bundle["tier"], "backs": bundle["backs"],
                       "file": path.name, "mb": round(size, 1),
                       "tables": [{"path": t["path"], "rows": t["rows"], "shown": t["shown"], "desc": t["desc"]}
                                  for t in bundle["tables"]]})
        print(f"site/data/{path.name}: tier {bundle['tier']}, {len(bundle['tables'])} tables, {size:.1f} MB")
        if size > 15:
            print("  over 15 MB: the host takes at most 16 MB a file")
    count = lambda tier: sum(len(g["tables"]) for g in groups if g["tier"] == tier)  # noqa: E731
    # Not on the site, and in the public code repository: everything unpublished but Noah's ratings.
    elsewhere = len(found["tier3"]) + len(found["left_out"]) + len(found["unsorted"])
    index = {"repo": REPO_FINDINGS, "most_rows": MOST_ROWS,
             "counts": {"tier1": count(1), "tier2": count(2), "elsewhere": elsewhere},
             "groups": groups}
    (OUT / "tables.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    print(f"the data page's other tables: {count(1)} behind what the site shows, {count(2)} for re-running the analysis; "
          f"not on the site: {len(found['tier3'])} internal (tier 3), {len(found['left_out'])} already in the big tables "
          f"or replaced (LEAVE_OUT), {len(found['private'])} private ({EXCLUDE_TXT.name})", flush=True)
    if found["unsorted"]:
        print(f"  not sorted yet, so not on the site ({len(found['unsorted'])}; add a line to tools/{KEEP_LIST.name}):", flush=True)
        for rel in found["unsorted"]:
            print(f"    {rel}", flush=True)
    return index


#: The rule tools/build_row_clips.py cuts a clip by: a data set whose audio may be
#: played here, and a row Sonnet called opposite or gave severity 3 or 4.
CLIP_SETS = ("scotus", "edacc", "coraal")
ROW_COLS = ["case", "corpus", "recording", "engine", "kind", "subkind", "start", "record", "engine_wrote",
            "sonnet_meaning", "sonnet_severity", "not_counted"]


def seconds_release() -> tuple[dict, str]:
    """The per-second table the data page offers as a download from GitHub (Noah, 12 Dec 2026:
    "Could we host the master files somewhere else, and just have links to them?"): the facts
    in tools/seconds_release.json, and the number of recordings as a statistic.

    The recordings are counted from findings/recordings.csv, not taken from the file; the
    build stops if the two differ, because the page would then describe a table that no
    longer matches the study."""
    from site_stats import Stat, put
    release = json.loads(SECONDS_RELEASE.read_text(encoding="utf-8"))
    release.pop("_note", None)
    rec = pd.read_csv(FINDINGS / "recordings.csv", dtype=str).drop_duplicates(["corpus", "recording"])
    by = rec.groupby("corpus", sort=False).size().rename("recordings").reset_index()
    if len(rec) != release["recordings"] or len(by) != release["data_sets"]:
        raise SystemExit(f"tools/{SECONDS_RELEASE.name} says the per-second table has {release['recordings']} recordings in "
                         f"{release['data_sets']} data sets, and findings/recordings.csv has {len(rec)} in {len(by)}. "
                         "Correct the file from the release, or take the table off the data page.")
    counted = put(Stat("data-seconds-recordings", "recordings in the four data sets ("
                       + ", ".join(f"{r.corpus} {r.recordings}" for r in by.itertuples()) + "), each one in the per-second table",
                       "recordings.csv", n=len(rec), unit="recordings", rows=by))
    return release, f"[[{len(rec):,}|{counted.detail()}|{counted.id}]]"


def page_data() -> dict:
    """The numbers in the data page's sentences, worked out from the files the page
    loads (site/data/errors.csv from main(), and row-clips.json from build_row_clips.py).

    build_site.py adds this to the page's data block; the page writes each of `facts`
    into the element with that id, hover box and all (site.js, rich). Written for the
    claims fact-check of 14 November 2026: the page said every serious row had "about
    15 seconds" of audio, when a fifth had none and the clips run nearer 17."""
    from site_stats import Stat, put
    errors = pd.read_csv(OUT / "errors.csv", dtype=str, keep_default_na=False)
    facts = {}

    left = errors[errors.not_counted != ""]
    facts["not-counted"] = put(Stat(
        "data-not-counted", "rows of the table that are listed but left out of the rates; the not_counted column gives "
        "the reason, most often a case gone after a later repair of a transcript or of the line-up",
        "failures/*/candidates.csv, as listed in site/data/errors.csv",
        n=len(left), of=len(errors), rows=left[ROW_COLS])).mark(style="ten")

    # Sonnet was not asked about breakdowns (a loop or a blackout has no meaning to judge).
    unjudged = errors[errors.sonnet_meaning == ""]
    facts["unjudged"] = ("every case" if unjudged.empty
                         else f"every case but the {len(unjudged):,} breakdowns" if (unjudged.kind == "breakdown").all()
                         else f"all but {len(unjudged):,} of the cases")

    index = OUT / "row-clips.json"
    if index.exists():
        clips = json.loads(index.read_text(encoding="utf-8"))["rows"]
        made = date.fromtimestamp(index.stat().st_mtime)
        cut = f"{made.day} {made:%B %Y}"
        severity = pd.to_numeric(errors.sonnet_severity, errors="coerce")
        serious = errors[errors.corpus.isin(CLIP_SETS) & ((errors.sonnet_meaning == "opposite") | (severity >= 3))].copy()
        serious["clip_seconds"] = [round(clips[c][2] - clips[c][1], 1) if c in clips else None for c in serious.case]
        # Why a row has no clip: the same tests build_row_clips.py makes, and otherwise
        # the row became serious (a repair, a re-judging) after the clips were last cut.
        serious["no_clip_because"] = [
            "" if pd.notna(s) else "gone after a repair" if n.startswith("gone") else "no real time" if not t
            else "not cut yet"
            for s, n, t in zip(serious.clip_seconds, serious.not_counted, serious.start)]
        has = serious.clip_seconds.notna()
        why = serious.no_clip_because[~has].value_counts()
        share = Stat("data-play-button", "rows Sonnet called opposite or gave severity 3 or 4 on the three data sets "
                     "whose audio may be played (Supreme Court, EdAcc, CORAAL) that have a Play button",
                     "judge/answers-claude-sonnet-5-5-full-v1.csv; the clips are listed in site/data/row-clips.json",
                     n=int(has.sum()), of=len(serious), rows=serious[ROW_COLS + ["clip_seconds", "no_clip_because"]],
                     note=(f"Without one: {', '.join(f'{k} {v:,}' for k, v in why.items())}; the clips were last "
                           f"cut on {cut}") if len(why) else "")
        facts["clip-share"] = put(share).mark(style="ten")
        lengths = pd.DataFrame([{"case": c, "file": f, "from": a, "to": b, "seconds": round(b - a, 1)}
                                for c, (f, a, b) in clips.items()])
        length = Stat("data-clip-length", f"the median length of the {len(lengths):,} clips on this page, from "
                      f"{lengths.seconds.min():.1f} to {lengths.seconds.max():.1f} seconds: each is cut to about 15 "
                      "seconds and ends between sentences where it can",
                      "judge/answers-claude-sonnet-5-5-full-v1.csv (which rows); the clips' times are in "
                      "site/data/row-clips.json", n=round(float(lengths.seconds.median())), unit="seconds", rows=lengths)
        facts["clip-length"] = put(length).mark()
    release, recordings = seconds_release()
    facts["seconds-recordings"] = recordings
    return {"facts": facts, "example": example_row(errors), "seconds": release}


def example_row(errors: pd.DataFrame) -> dict | None:
    """The row the page's "what one row means" picture shows, picked by rule so it is the
    same on every build: a Supreme Court negation Sonnet called opposite with severity 4,
    counted in the rates, where at least three other engines wrote what the record has (so
    the human transcript is well backed there), the lowest case id first."""
    others = errors.others_right.str.split().str.len().fillna(0)
    t = errors[(errors.corpus == "scotus") & (errors.kind == "meaning") & (errors.subkind == "negation")
               & (errors.sonnet_meaning == "opposite") & (errors.sonnet_severity == "4") & (errors.not_counted == "")
               & (others >= 3) & (errors.start != "")]
    if t.empty:
        return None
    r = t.sort_values("case").iloc[0]
    words = lambda s, n, end: " ".join(s.split()[-n:] if end else s.split()[:n])  # noqa: E731

    def around(context: str) -> dict:
        before, _, rest = context.partition("[")
        _, _, after = rest.partition("]")
        return {"before": words(before, 4, True), "after": words(after, 4, False)}
    return {"case": r.case, "corpus": r.corpus, "recording": r.recording, "engine": r.engine, "kind": r.kind,
            "subkind": r.subkind, "start": float(r.start), "record": r.record, "engine_wrote": r.engine_wrote,
            "recordAround": around(r.record_context), "engineAround": around(r.engine_context), "others_right": r.others_right,
            "sonnet_meaning": r.sonnet_meaning, "sonnet_severity": r.sonnet_severity}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    errors = errors_table()
    # Some engines wrote broken characters when they broke down; the host refuses
    # a file holding the replacement character, so it becomes a plain "?".
    # newline="\n": on Windows the default doubles the line endings (\r\r\n), and a
    # browser then reads every row's first column with a line break in front of it.
    (OUT / "errors.csv").write_text(errors.to_csv(index=False, lineterminator="\n").replace("�", "?"),
                                    encoding="utf-8", newline="\n")
    print(f"site/data/errors.csv: {len(errors)} rows, {(OUT / 'errors.csv').stat().st_size / 1e6:.1f} MB", flush=True)
    write_parts(errors)
    recordings = recordings_table(errors)
    recordings.to_csv(OUT / "recordings.csv", index=False)
    # A copy in findings/ (small, in git), so the findings notebook can read it on
    # a laptop without the runs.
    recordings.to_csv(FINDINGS / "recordings.csv", index=False)
    print(f"site/data/recordings.csv: {len(recordings)} rows, {(OUT / 'recordings.csv').stat().st_size / 1e6:.1f} MB")
    write_tables()
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--tables"]:     # only the smaller tables' bundles: seconds, and needs no runs
        OUT.mkdir(parents=True, exist_ok=True)
        write_tables()
        raise SystemExit(0)
    raise SystemExit(main())
