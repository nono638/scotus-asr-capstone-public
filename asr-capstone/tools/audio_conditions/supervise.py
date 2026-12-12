"""Audio-condition labels: keep the full run going unattended, and collect each family when done.

Written 9 Dec 2026 for the night (Noah: keep the work going even if the laptop loses the
internet). Every two minutes it:
  1. checks each family's parts on D:/scotus-corpus/experiments/audio-conditions/full/;
  2. for a family with work left, makes sure each of its workers is running (found by command
     line, so workers started by hand count) and starts any that is not, at most MAX_STARTS
     times each, so a recording that always fails cannot loop forever;
  3. when a family is finished, runs its --collect step once, in the order the steps need
     (voice and noise again once speakers is done, since they use the speaker turns). A family
     whose workers have given up with recordings still missing is NOT collected (since 11 Dec
     2026: a collect of 19 recordings out of 135 looked the same downstream as a whole one):
     the status file says how many are missing, and the supervisor stops with
     full/supervise/supervise.stopped once nothing else can move. To collect what exists
     anyway, run it with --collect-partial, or run the family's --collect by hand.
A pass whose process listing fails or comes back empty is skipped (the listing always holds at
least this script's own line), so a slow PowerShell call can neither end the supervisor nor make
every live worker look dead and be started a second time.
It holds the machine awake while it runs (SetThreadExecutionState; no setting is changed) and
exits when every step is done, writing full/supervise/supervise.done. Workers are started with
the Hugging Face libraries set to offline, so nothing needs the network. It changes no script's
output: it only runs the families' own --full and --collect modes.

Status: full/supervise/status.txt (rewritten each pass) and full/supervise/supervise.log.

Run it detached from any terminal, so it outlives the session that started it (PowerShell):
    Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
        CommandLine = '"C:\\...\\.venv\\Scripts\\python.exe" tools\\audio_conditions\\supervise.py';
        CurrentDirectory = 'C:\\...\\asr-capstone' }
Stop it with Stop-Process on its id (in status.txt); workers it started keep going.
"""
from __future__ import annotations

import ctypes
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

CAPSTONE = Path(__file__).resolve().parents[2]
FULL = Path(os.environ.get("AUDIO_CONDITIONS_DIR",
                           "D:/scotus-corpus/experiments/audio-conditions/full"))
STATE = FULL / "supervise"
VENV = Path("D:/audio-labels-env/venvs")
PY = {"tagging": VENV / "tagging/Scripts/python.exe", "diarize": VENV / "diarize/Scripts/python.exe",
      "brouhaha": VENV / "brouhaha/Scripts/python.exe"}
MAX_STARTS = 3
PASS_S = 120

# Workers: name -> (environment, script, arguments, log name)
WORKERS = {
    "speakers": ("diarize", "speakers.py", ["--full"], "speakers.log"),
    "speakers-rev": ("diarize", "speakers.py", ["--full", "--reverse"], "speakers-rev.log"),
    "speaker-scores": ("diarize", "speakers.py", ["--full-scores"], "speaker-scores.log"),
    "noise": ("brouhaha", "noise.py", ["--full"], "noise.log"),
    "noise-rev": ("brouhaha", "noise.py", ["--full", "--reverse"], "noise-rev.log"),
    "language": ("tagging", "language.py", ["--full"], "language.log"),
    "language-rev": ("tagging", "language.py", ["--full", "--reverse"], "language-rev.log"),
    "dnsmos": ("tagging", "quality.py", ["--full"], "quality.log"),
    "squim": ("tagging", "quality.py", ["--full-squim"], "squim.log"),
}
FAMILY_WORKERS = {"speakers": ["speakers", "speakers-rev"], "speaker-scores": ["speaker-scores"],
                  "noise": ["noise", "noise-rev"], "language": ["language", "language-rev"],
                  "dnsmos": ["dnsmos"], "squim": ["squim"]}
# Collect steps: name -> (environment, script, arguments, families that must be finished first)
COLLECTS = [
    ("quality", "tagging", "quality.py", ["--collect"], ["dnsmos", "squim"]),
    ("speaker-scores", "diarize", "speakers.py", ["--collect-scores"], ["speaker-scores"]),
    ("language", "tagging", "language.py", ["--collect"], ["language"]),
    ("speakers", "diarize", "speakers.py", ["--collect"], ["speakers"]),
    ("voice-again", "tagging", "voice.py", ["--collect"], ["speakers"]),
    ("noise", "brouhaha", "noise.py", ["--collect"], ["noise", "speakers"]),
]


def log(msg: str) -> None:
    line = f"{datetime.now():%d %b %H:%M:%S} {msg}"
    print(line, flush=True)
    with open(STATE / "supervise.log", "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def files() -> list[str]:
    import csv  # noqa: PLC0415
    with open(FULL / "list.csv", newline="", encoding="utf-8") as fh:
        return [row["file"] for row in csv.DictReader(fh)]


def left(family: str, todo: list[str]) -> int:
    """How many recordings the family still has to do."""
    p = FULL / "parts"
    checks = {
        "speakers": lambda f: (p / "speakers" / f"{f}.format-2").exists(),
        "speaker-scores": lambda f: (p / "speaker-scores" / f"{f}.frames.csv").exists(),
        "noise": lambda f: (p / "noise" / f"{f}.spans.csv").exists() and (p / "noise" / f"{f}.frames.npz").exists(),
        "language": lambda f: (p / "language" / f"{f}.spans.csv").exists(),
        "dnsmos": lambda f: (p / "quality" / f"{f}.frames.csv").exists(),
        "squim": lambda f: (p / "squim" / f"{f}.frames.csv").exists(),
    }
    return sum(not checks[family](f) for f in todo)


def running() -> list[str] | None:
    """Command lines of every python process running one of the family scripts, or None when
    the listing could not be had (the call failed, timed out or printed nothing: this script is
    itself a python process, so a true listing is never empty)."""
    try:
        got = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | ForEach-Object { $_.CommandLine }"],
            capture_output=True, text=True, timeout=120)
    except (subprocess.TimeoutExpired, OSError) as exc:
        log(f"process listing failed ({type(exc).__name__}); skipping this pass")
        return None
    lines = [line for line in got.stdout.splitlines() if line.strip()]
    if got.returncode != 0 or not lines:
        log(f"process listing came back empty or with an error (exit {got.returncode}); skipping this pass")
        return None
    return [line for line in lines if "audio_conditions" in line]


#: The flags that say which worker a process is. Others (--limit, --batch, --check) do not.
MODE_FLAGS = {a for _, _, args, _ in WORKERS.values() for a in args}


def is_running(name: str, lines: list[str]) -> bool:
    _, script, args, _ = WORKERS[name]
    for line in lines:
        words = line.replace('"', " ").split()
        if not any(w.endswith(script) for w in words):
            continue
        if {w for w in words if w in MODE_FLAGS} == set(args):
            return True
    return False


def child_env() -> dict:
    env = dict(os.environ)
    env.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_DATASETS_OFFLINE="1",
               PYTHONUNBUFFERED="1")
    return env


def start(name: str) -> None:
    venv, script, args, logname = WORKERS[name]
    out = open(FULL / logname, "a", encoding="utf-8")  # noqa: SIM115 - the child keeps it
    err = open(FULL / logname.replace(".log", ".err.log"), "a", encoding="utf-8")  # noqa: SIM115
    out.write(f"--- started by supervise.py {datetime.now():%d %b %H:%M} ---\n")
    out.flush()
    proc = subprocess.Popen([str(PY[venv]), "-u", f"tools/audio_conditions/{script}", *args],
                            cwd=CAPSTONE, stdout=out, stderr=err, env=child_env(),
                            creationflags=0x08000000 | 0x00000200)  # no window, own group
    log(f"started {name} (pid {proc.pid}): {script} {' '.join(args)}")


def run_collect(name: str, venv: str, script: str, args: list[str]) -> bool:
    logpath = FULL / f"collect-{name}.log"
    log(f"collect {name}: {script} {' '.join(args)}")
    with open(logpath, "a", encoding="utf-8") as fh:
        fh.write(f"--- {datetime.now():%d %b %H:%M} ---\n")
        fh.flush()
        rc = subprocess.run([str(PY[venv]), "-u", f"tools/audio_conditions/{script}", *args],
                            cwd=CAPSTONE, stdout=fh, stderr=subprocess.STDOUT, env=child_env(),
                            creationflags=0x08000000).returncode
    log(f"collect {name}: exit {rc}")
    return rc == 0


def main() -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    starts_path = STATE / "starts.json"
    starts = json.loads(starts_path.read_text()) if starts_path.exists() else {}
    # Keep the machine awake (ES_CONTINUOUS | ES_SYSTEM_REQUIRED) while this runs.
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
    log(f"supervise.py started, pid {os.getpid()}")
    todo = files()
    partial = "--collect-partial" in sys.argv
    while True:
        lines = running()
        if lines is None:
            time.sleep(PASS_S)
            continue
        status, finished, stuck = [], {}, {}
        for family, names in FAMILY_WORKERS.items():
            n = left(family, todo)
            alive = [w for w in names if is_running(w, lines)]
            if n:
                for w in names:
                    if w not in alive and starts.get(w, 0) < MAX_STARTS:
                        starts[w] = starts.get(w, 0) + 1
                        starts_path.write_text(json.dumps(starts))
                        start(w)
                        alive.append(w)
            gave_up = n > 0 and not alive
            if gave_up:
                stuck[family] = n
            finished[family] = n == 0 or (gave_up and partial)
            status.append(f"{family:<15} {len(todo) - n:4d} of {len(todo)} done; running: "
                          f"{', '.join(alive) or '-'}"
                          + (f"; GAVE UP after restarts with {n} missing"
                             + ("" if partial else ", NOT collected") if gave_up else ""))
        held = {}
        for name, venv, script, args, needs in COLLECTS:
            marker = STATE / f"collect-{name}.done"
            if not marker.exists() and all(finished[f] for f in needs):
                short = {f: stuck[f] for f in needs if f in stuck}
                if short:
                    log(f"collect {name}: --collect-partial, collecting without {short} recordings")
                if run_collect(name, venv, script, args):
                    marker.write_text(f"{datetime.now():%d %b %H:%M}"
                                      + (f" (partial: missing {short})" if short else "") + "\n")
            if not marker.exists() and any(f in stuck for f in needs) and not partial:
                held[name] = [f for f in needs if f in stuck]
            status.append(f"collect {name:<15} " + ("done" if marker.exists() else
                          f"HELD: {', '.join(held[name])} gave up" if name in held else "waiting"))
        (STATE / "status.txt").write_text(
            f"supervise.py pid {os.getpid()}, as of {datetime.now():%d %b %H:%M}\n" + "\n".join(status) + "\n")
        if all((STATE / f"collect-{c[0]}.done").exists() for c in COLLECTS):
            (STATE / "supervise.done").write_text(f"{datetime.now():%d %b %H:%M}\n")
            log("every family finished and collected; exiting")
            return
        if held and all((STATE / f"collect-{c[0]}.done").exists() or c[0] in held for c in COLLECTS):
            (STATE / "supervise.stopped").write_text(
                f"{datetime.now():%d %b %H:%M}\nnot collected, because a family gave up: {held}\nmissing: {stuck}\n")
            log(f"stopping: {held} not collected because {stuck} gave up with recordings missing")
            return
        time.sleep(PASS_S)


if __name__ == "__main__":
    sys.exit(main())
