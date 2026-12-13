"""One command that brings every number on the website up to date (23 Nov 2026).

Noah (23 Nov): "There should be one place where summary statistics are calculated. Anytime ASR
results are changed, or, for example, a new ASR engine is added or a new dataset is added, the
page can dynamically update itself from these new calculated values."

The site's sentences already take their numbers from tools/site_stats.py, which reads findings/.
What went stale was findings/ itself: about twenty tools make it, and they were run by hand in an
order kept in notes. A step left out went unnoticed (the whole-recording pages were not rebuilt
after the scoring change of 22 Nov). This runs every step, in order, from the line-ups to the
checked site:

    python tools/rebuild.py                # bring everything up to date, then check the site
    python tools/rebuild.py --dry-run      # say what would run, and why, without running it
    python tools/rebuild.py --from spots   # run from this step on, whatever has changed
    python tools/rebuild.py --deploy       # and publish when every check has passed
    python tools/rebuild.py --status       # are the site's numbers from the current data? (exit 1 if not)

Which steps run. Everything starts from the sources: every transcript and reference the line-ups
use (tools/lineup.py finds the current runs, so a re-run engine, a new engine or a new recording
changes them by itself), the scoring code and the list of engines. Each step also has its code,
and the steps after the judges read the judgements: Sonnet's answers, the author's ratings by
ear, the card fact-checks. A step's fingerprint covers all that. The first step whose fingerprint
differs from its last good run is run, and so is every step after it, since each reads what the
ones before it wrote. Nothing is skipped after a step has run.

What it never does, and says instead when it is needed:
- spend money: cases with no Sonnet answer are counted and priced (judge_failures --estimate-only);
  sending the batch is the author's call, then `rebuild.py --from spots`;
- use the graphics card, or start or stop the Qwen judge;
- move the Qwen judge's answers while that judge runs: its answers to questions that changed wait
  for the next rebuild (each judge keeps its own "before" fingerprints for that);
- go on after the case list loses more than MAX_GONE of its live cases at once, which has only
  ever meant a fault in the pipeline: it puts the list back and stops (--accept-gone to go on).

The judges' "before" fingerprints (reask_changed.py) are saved at the end of every rebuild, so the
next one always compares against the state the answers were given in. Taking them by hand after
the scoring code had already changed was the mistake of 22 Nov.

tools/check_public.py calls status() before a deploy: if the sources or the judgements changed
after the numbers were worked out, the check fails. A change to a page's wording needs only
build_site and build_public, and passes; a change to the data needs this.

State, logs and fingerprints live on the corpus drive (EXPERIMENTS/rebuild/), since only the
laptop with the corpus can rebuild. On the other laptop --status says it cannot tell.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

CAPSTONE = Path(__file__).resolve().parents[1]
TOOLS = CAPSTONE / "tools"
FINDINGS = CAPSTONE / "findings"
REPO = CAPSTONE.parent
sys.path.insert(0, str(TOOLS))

#: Share of the live cases the case list may lose in one rebuild before it stops (22 Nov: 794 of
#: 55,913 went, 1.4%; a broken run or a misread folder loses far more).
MAX_GONE = 0.10
#: The site's address, for --deploy (site-decisions.md: one site since 22 Nov).
PROJECT = "asrproject2026"
LIVE = "https://asrproject2026.pages.dev"
#: The Sonnet batch for cases with no answer: always this question, at this size (WHERE-I-LEFT-OFF).
SONNET = ["--prompt", "0.4", "--model", "claude-sonnet-5-5", "--think", "--batch",
          "--sample", "full-v1", "--ask", "meaning", "--sizes", "minute"]
#: Files of judgement the later steps read: they change without the searches running.
#: (Not audit/card-quality.csv: the site step writes it, and no step reads it.)
JUDGEMENTS = ["judge/answers-claude-sonnet-5-5-full-v1.csv", "screening/labels.csv", "screening/rerate.csv",
              "audit/cards.csv", "../hosting/check-spots.csv"]
#: Studies the site quotes that no step here remakes (a model fit, a listening test, a GPU probe):
#: their numbers are dated on the page. Listed so the report can say how old each is.
SNAPSHOTS = ["error-model", "audit/probe.csv", "harmonise/before-after.csv", "smoothing", "flip/per-argument.csv",
             "literature-vs-ours/claims.csv", "corpus/terms.csv", "audio-conditions", "severity/judged-profile.csv"]
#: Results files in findings/ that the site step's pages read and that no step here remakes (the
#: audio page's and the severity page's). They are in the site step's fingerprint, so new listening
#: answers or a refit model make the pages out of date (11 Dec 2026: before this the rebuild said
#: "nothing to do" and the audio page kept its old numbers).
SITE_INPUTS = ["audio-conditions/error-shares.csv", "audio-conditions/adjusted.csv", "audio-conditions/clean-audio.csv",
               "audio-conditions/overlap-listening-totals.csv", "audio-conditions/heldout/verdicts.csv",
               "severity/judged-profile.csv", "severity/judged-per-hour.csv", "judge/sentences-v1.csv",
               "severity/judged-profile-v2.csv", "severity/judged-per-hour-v2.csv", "severity/engine-pairs-v2.csv",
               # The charts page and the two finding pages drawn from the presentation charts (site_charts.py).
               "combine/recordings-confirm.csv", "combine/recordings-ot2018.csv", "overnight-2", "overnight-audit",
               "followup-11dec", "accuracy-bars/per-recording.csv"]


@dataclass
class Step:
    name: str
    what: str                        # what it does, for the report
    run: list[str] | None = None     # a tool and its arguments; None: a function below
    code: list[str] = field(default_factory=list)  # more code it depends on, beyond the tool itself
    judged: bool = False             # reads the judgements
    inputs: list[str] = field(default_factory=list)  # results files in findings/ it reads that no step makes
    check: bool = False              # a check of the result, not a maker of numbers


STEPS = [
    Step("lineups", "line every engine up against the human transcript (only changed recordings are redone)",
         ["lineup.py"]),
    Step("meaning", "search for meaning changes", ["find_meaning_changes.py"], ["lineup.py"]),
    Step("edits", "search for edits (dialect features, restarts tidied away)", ["find_edits.py"], ["lineup.py"]),
    # piece_map.py (where the joins are) added to the steps that use it, 8 Dec 2026: a fix to it
    # changes which skips count as at a seam, and the rebuild did not notice.
    Step("skips", "search for left-out speech", ["find_skips.py"], ["lineup.py", "piece_map.py"]),
    Step("breakdowns", "search for stretches where an engine broke down", ["find_breakdowns.py"],
         ["lineup.py", "find_skips.py", "piece_map.py"]),
    Step("invented", "search for invented words in pauses", ["find_invented_words.py"], ["lineup.py"]),
    Step("normalizer", "count what OpenAI's normalizer would score differently", ["normalizer_audit.py"], ["lineup.py"]),
    Step("cases", "bring the judges' case list up to date, keeping its ids", None, ["update_cases.py"]),
    Step("judges", "set aside answers to questions that changed; price the Sonnet batch", None,
         ["reask_changed.py", "judge_failures.py"]),
    Step("audit-skips", "check the left-out speech for signs of our own handling", ["audit_skips.py"],
         ["piece_map.py"]),
    Step("spots", "list the error spots", ["build_spots.py"], ["piece_map.py"], judged=True),
    Step("card-topics", "work out what each spot's passage is about", ["card_model_v3.py", "--topics-only"],
         ["card_model.py"], judged=True),
    Step("card-scores", "score the spots for the cards", ["card_scores.py", "--score"],
         ["card_model.py", "card_model_v3.py"], judged=True),
    Step("queue", "list the spots again, with the cards' scores, for the raters' queue", ["build_spots.py"],
         ["piece_map.py"], judged=True),
    # data_tables.csv: which tables go on the data page (12 Dec 2026); a change to it is a change to the page.
    # seconds_release.json: the per-second table's addresses and counts, which the data page prints (site step too).
    Step("data", "build the data page's tables and findings/recordings.csv", ["build_data.py"], ["data_tables.csv", "seconds_release.json"],
         judged=True),
    Step("benchmark", "build the benchmark tables", ["benchmark_tables.py"], judged=True),
    Step("explorer", "build the whole-recording pages", ["build_explorer.py"], ["explorer_page"], judged=True),
    Step("site", "build the pages, with every statistic worked out (site_stats.py)", ["build_site.py"],
         ["site_stats.py", "findings_page.py", "finding_pages.py", "examples.py", "normalizer_page.py", "severity_page.py", "audio_page.py", "site_charts.py", "site_plots.py", "final_visualizations.py", "build_error_profile.py", "smoothing_page.py", "models_page.py",
          "site_page", "seconds_release.json", "../web/widget"], judged=True, inputs=SITE_INPUTS),   # the widgets every page inlines (cards.js, listen.js)
    Step("check-page", "check the pages", ["check_page.py", "--site", "site"], judged=True, check=True),
    Step("public", "put together the public site", ["build_public.py"], ["public_page"], judged=True),
    Step("check-public", "check the public site", ["check_public.py"], judged=True, check=True),
]
NAMES = [s.name for s in STEPS]


# --- where things are --------------------------------------------------------------------

def experiments() -> Path:
    import lineup
    return lineup.scotus_root() / "experiments"


def home() -> Path:
    """The rebuild's own folder: state, the judges' fingerprints, one log folder a run."""
    return experiments() / "rebuild"


def state_path() -> Path:
    return home() / "state.json"


def read_state() -> dict:
    p = state_path()
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def write_state(state: dict) -> None:
    p = state_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".part")
    tmp.write_text(json.dumps(state, indent=1), encoding="utf-8")
    tmp.replace(p)


# --- fingerprints ------------------------------------------------------------------------

def _hash(parts) -> str:
    h = hashlib.sha256()
    for p in parts:
        h.update(str(p).encode("utf-8"))
        h.update(b"\0")
    return h.hexdigest()[:16]


def _file_print(path: Path) -> str:
    """Size and time for a data file (the line-up cache trusts the same); contents for code."""
    if not path.exists():
        return f"{path.name}:missing"
    if path.is_dir():
        return _hash(_file_print(p) for p in sorted(path.rglob("*")) if p.is_file() and "__pycache__" not in p.parts)
    if path.suffix in (".py", ".html", ".js", ".css", ".json", ".csv") and path.stat().st_size < 2_000_000:
        return hashlib.sha256(path.read_bytes()).hexdigest()[:16]
    st = path.stat()
    return f"{st.st_size}:{st.st_mtime_ns}"


def sources() -> dict:
    """What every number comes from: each data set's engines, and a fingerprint of every
    transcript and reference the line-ups read and of the scoring code."""
    import lineup
    engines, files, recordings = {}, [], 0
    for corpus in lineup.PARTS:
        jobs = lineup.recordings(corpus)
        recordings += len(jobs)
        engines[corpus] = sorted({m.name for j in jobs for m in j["models"]})
        for j in jobs:
            for m in j["models"]:
                for f in (m.asr_file(j["docket"]), m.reference_file(j["docket"])):
                    st = f.stat()
                    files.append(f"{f}:{st.st_size}:{st.st_mtime_ns}")
    scoring = [_file_print(p) for p in lineup.SCORING_CODE]
    return {"print": _hash([json.dumps(engines, sort_keys=True), *files, *scoring]),
            "engines": engines, "recordings": recordings}


def judgements() -> str:
    return _hash(f"{name}:{_file_print(FINDINGS / name)}" for name in JUDGEMENTS)


def code_print(step: Step) -> str:
    files = ([step.run[0]] if step.run else []) + step.code
    return _hash(f"{f}:{_file_print(TOOLS / f)}" for f in files)


def inputs_print(step: Step) -> str:
    """A fingerprint of the results files a step reads (Step.inputs); "" for a step with none."""
    return _hash(f"{name}:{_file_print(FINDINGS / name)}" for name in step.inputs) if step.inputs else ""


def step_print(step: Step, src: str, judged: str) -> str:
    return _hash([src, code_print(step), judged if step.judged else "", " ".join(step.run or [])])


# --- what is out of date -----------------------------------------------------------------

def plan(state: dict, src: str, judged: str) -> tuple[int, str]:
    """The first step to run, and why."""
    for i, step in enumerate(STEPS):
        last = state.get("steps", {}).get(step.name)
        if not last or not last.get("ok"):
            return i, "it has not run since the rebuild tool began keeping track" if not last else "it failed last time"
        if last["sources"] != src:
            return i, "the transcripts, the references, the engines or the scoring code changed"
        if step.judged and last.get("judgements") != judged:
            return i, "the judgements changed (Sonnet's answers, the ratings by ear or the card fact-checks)"
        if last["print"] != step_print(step, src, judged):
            return i, f"its code changed ({', '.join(([step.run[0]] if step.run else []) + step.code)})"
        if step.inputs and last.get("inputs") != inputs_print(step):
            return i, f"a results file it reads changed, or was never recorded ({', '.join(step.inputs)})"
    return len(STEPS), "everything is up to date"


def status() -> list[str]:
    """What is wrong with the numbers on the site, for check_public: steps that made them from
    sources or judgements that have changed since. Code changes are not counted here: a wording
    change, built by hand, is fine to publish. An empty list means up to date."""
    try:
        state = read_state()
        src = sources()["print"]
    except Exception as e:   # the other laptop: no corpus drive
        return [f"cannot tell whether the site's numbers are current: {type(e).__name__}: {e}"[:200]]
    if not state:
        return ["the rebuild has never run on this laptop (python tools/rebuild.py)"]
    judged = judgements()
    problems = []
    for step in STEPS:
        if step.check:
            continue
        last = state.get("steps", {}).get(step.name)
        if not last or not last.get("ok"):
            problems.append(f"{step.name}: no good run recorded")
        elif last["sources"] != src:
            problems.append(f"{step.name}: made before the transcripts or scoring changed")
        elif step.judged and last.get("judgements") != judged:
            problems.append(f"{step.name}: made before the judgements changed")
        elif step.inputs and "inputs" in last and last["inputs"] != inputs_print(step):
            problems.append(f"{step.name}: made before a results file it reads changed")
    if problems:
        first = next((s.name for s in STEPS if any(p.startswith(s.name + ":") for p in problems)), "lineups")
        problems.append(f"fix: python tools/rebuild.py --from {first}")
    return problems


# --- the steps that are functions ----------------------------------------------------------

def py(args: list[str], log, cwd: Path = CAPSTONE) -> int:
    """Run a tool with this environment's Python, its output into the log."""
    log.write(f"\n$ python tools/{' '.join(args)}\n")
    log.flush()
    return subprocess.run([sys.executable, str(TOOLS / args[0]), *args[1:]], cwd=cwd,
                          stdout=log, stderr=subprocess.STDOUT).returncode


def judge_running(name: str) -> bool:
    """Whether a judge is at work on full-v1 now (and may write its answers file)."""
    import psutil
    for p in psutil.process_iter(["cmdline"]):
        c = " ".join(p.info["cmdline"] or []).lower()
        if name == "qwen" and ("run_qwen_judge" in c or "resume_qwen_judge" in c or
                               ("judge_failures.py" in c and "qwen" in c)):
            return True
        if name == "sonnet" and "judge_failures.py" in c and "claude-sonnet" in c and "--estimate-only" not in c:
            return True
    return False


def live_cases(path: Path) -> int:
    import pandas as pd
    t = pd.read_csv(path, dtype=str, keep_default_na=False, usecols=lambda c: c in ("case", "not_counted"))
    return int((~t.get("not_counted", pd.Series("", index=t.index)).str.startswith("gone")).sum())


def run_cases(log, args, notes: list[str]) -> int:
    case_list = FINDINGS / "judge" / "full-v1.csv"
    backup = home() / "full-v1-before.csv"
    shutil.copy2(case_list, backup)
    before = live_cases(case_list)
    code = py(["update_cases.py", "--gone-reason", f"gone in the rebuild of {datetime.now():%d %b %Y}"], log)
    if code:
        return code
    after = live_cases(case_list)
    lost = (before - after) / before if before else 0
    notes.append(f"case list: {before:,} live cases before, {after:,} after")
    if lost > MAX_GONE and not args.accept_gone:
        shutil.copy2(backup, case_list)
        log.write(f"\nSTOP: {before - after:,} of {before:,} live cases would go ({lost:.0%}); list put back.\n")
        notes.append(f"STOPPED: the case list would lose {lost:.0%} of its live cases. That has only ever meant a "
                     "fault upstream. Look at the searches' logs; if the loss is real, run again with --accept-gone.")
        return 1
    return 0


def run_judges(log, args, notes: list[str]) -> int:
    """Fingerprints of every case's question now, compared with each judge's last ones: the
    answers to questions that changed move aside, so the judge asks them again."""
    folder = home()
    now = folder / "prints-now.csv"
    code = py(["reask_changed.py", "--prints", str(now)], log)
    if code:
        return code
    for judge in ("sonnet", "qwen"):
        last = folder / f"prints-last-{judge}.csv"
        if not last.exists():
            shutil.copy2(now, last)
            notes.append(f"{judge}: no earlier fingerprints, so none of its answers could be checked this time; "
                         "from now on they are")
            continue
        if judge_running(judge):
            notes.append(f"{judge}: the judge is running, so its answers were not touched; questions that changed "
                         "since its last check are checked at the next rebuild")
            continue
        code = py(["reask_changed.py", "--compare", str(last), str(now), "--move", "--body", "--judges", judge], log)
        if code:
            return code
        shutil.copy2(now, last)
    # What a Sonnet batch for the cases without an answer would cost. Never sent from here.
    out = folder / "sonnet-estimate.txt"
    with out.open("w", encoding="utf-8") as f:
        subprocess.run([sys.executable, str(TOOLS / "judge_failures.py"), *SONNET, "--estimate-only"],
                       cwd=CAPSTONE, stdout=f, stderr=subprocess.STDOUT)
    line = next((l.strip() for l in out.read_text(encoding="utf-8").splitlines() if l.startswith("Estimated cost")), "")
    if line and "for 0 requests" not in line:
        notes.append(f"Sonnet has not answered every case. {line}. The site counts those cases as not yet judged. "
                     f"To send it (the author's call): python tools/judge_failures.py {' '.join(SONNET)}; "
                     "collect it with the same command, then python tools/rebuild.py --from spots")
    return 0


def deploy(log) -> int:
    npx = shutil.which("npx") or shutil.which("npx.cmd")
    if not npx:
        log.write("npx not found\n")
        return 1
    log.write(f"\n$ npx wrangler pages deploy asr-capstone/public --project-name {PROJECT} --branch main\n")
    log.flush()
    code = subprocess.run([npx, "wrangler", "pages", "deploy", "asr-capstone/public", "--project-name", PROJECT,
                           "--branch", "main", "--commit-dirty=true"], cwd=REPO, stdout=log,
                          stderr=subprocess.STDOUT).returncode
    return code or py(["check_public.py", "--live", LIVE], log)


# --- the run -------------------------------------------------------------------------------

def tail(path: Path, n: int = 12) -> str:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    return "\n".join("    " + l[:200] for l in lines[-n:])


def snapshot_ages() -> list[str]:
    """Each study in SNAPSHOTS with the date its newest file was made."""
    out = []
    for name in SNAPSHOTS:
        p = FINDINGS / name
        if not p.exists():
            continue
        newest = max((f.stat().st_mtime for f in ([p] if p.is_file() else p.rglob("*")) if f.is_file()), default=0)
        out.append(f"{name} ({datetime.fromtimestamp(newest):%d %b %Y})")
    return out


def main() -> int:
    # A tool's log can hold characters the Windows console cannot print; print them as "?".
    sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog="Steps: " + ", ".join(NAMES))
    ap.add_argument("--from", dest="start", choices=NAMES, help="run from this step on, whatever has changed")
    ap.add_argument("--dry-run", action="store_true", help="say what would run, and why")
    ap.add_argument("--status", action="store_true", help="are the site's numbers from the current data?")
    ap.add_argument("--deploy", action="store_true", help=f"publish to {PROJECT} when every check has passed")
    ap.add_argument("--accept-gone", action="store_true",
                    help=f"go on when the case list loses more than {round(100 * MAX_GONE)} percent of its live cases")
    args = ap.parse_args()

    if args.status:
        problems = status()
        print("\n".join(problems) if problems else "The site's numbers are from the current transcripts, scoring and judgements.")
        return 1 if problems else 0

    # A data set half added (in lineup.PARTS but with no page text, say) stops here, not two hours in.
    import catalog
    bad = catalog.problems()
    if bad:
        print("The lists of data sets disagree (tools/catalog.py says where each goes):\n- " + "\n- ".join(bad))
        return 1

    started = time.time()
    state = read_state()
    src = sources()
    judged = judgements()
    print(f"Sources: {src['recordings']:,} recordings; engines "
          + "; ".join(f"{c} {', '.join(e)}" for c, e in src["engines"].items()))
    if args.start:
        first, why = NAMES.index(args.start), f"asked to start at {args.start}"
    else:
        first, why = plan(state, src["print"], judged)
    if first == len(STEPS) and not args.deploy:
        print("Everything is up to date; nothing to run.")
        return 0
    todo = STEPS[first:]
    print(f"From {STEPS[first].name if first < len(STEPS) else 'deploy'}: {why}.")
    for s in todo:
        print(f"  {s.name:13} {s.what}")
    if args.deploy:
        print(f"  {'deploy':13} publish to {LIVE} and check it from outside")
    if args.dry_run:
        return 0

    logs = home() / f"{datetime.now():%Y-%m-%d-%H%M}"
    logs.mkdir(parents=True, exist_ok=True)
    notes: list[str] = []
    state.setdefault("steps", {})
    for n, step in enumerate(todo, first + 1):
        log_path = logs / f"{n:02d}-{step.name}.log"
        t0 = time.time()
        print(f"{datetime.now():%H:%M} {step.name} ...", end=" ", flush=True)
        # The judgements as this step reads them: the judges step itself can change them.
        with log_path.open("w", encoding="utf-8") as log:
            if step.name == "cases":
                code = run_cases(log, args, notes)
            elif step.name == "judges":
                code = run_judges(log, args, notes)
            else:
                code = py(step.run, log)
        judged = judgements()
        took = (time.time() - t0) / 60
        state["steps"][step.name] = {"ok": code == 0, "sources": src["print"], "judgements": judged,
                                     "print": step_print(step, src["print"], judged),
                                     "inputs": inputs_print(step),
                                     "finished": f"{datetime.now():%Y-%m-%d %H:%M}", "minutes": round(took, 1),
                                     "log": str(log_path)}
        write_state(state)
        print(f"{'done' if code == 0 else 'FAILED'} ({took:.0f} min)")
        if code:
            print(f"\n{step.name} failed. The end of its log ({log_path}):\n{tail(log_path)}")
            for note in notes:
                print(f"- {note}")
            print(f"\nFix it, then: python tools/rebuild.py --from {step.name}")
            return 1
    if args.deploy:
        problems = status()
        failed = [s.name for s in STEPS if s.check and not state["steps"].get(s.name, {}).get("ok")]
        if problems or failed:
            print("Not published: " + "; ".join(problems + [f"the last {n} did not pass" for n in failed]))
            return 1
        print(f"{datetime.now():%H:%M} deploy ...", end=" ", flush=True)
        with (logs / "99-deploy.log").open("w", encoding="utf-8") as log:
            code = deploy(log)
        print("done" if code == 0 else "FAILED")
        if code:
            print(tail(logs / "99-deploy.log"))
            return 1
    print(f"\nRebuilt in {(time.time() - started) / 60:.0f} minutes. Logs: {logs}")
    for note in notes:
        print(f"- {note}")
    print("- Studies the site quotes that this does not remake (dated on the page): " + "; ".join(snapshot_ages()))
    if not args.deploy:
        print("Not published. To publish: python tools/rebuild.py --deploy (runs only what is out of date first).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
