"""python -m scotus_asr.remote <command> --run <run folder> ...

Commands, in the order they are first used:

  check            Free. The key works, the balance, the GPU catalogue, any pods
                   left running, and what the run would cost.
  prepare          Free. Cut every recording in the run's jobs.json into pieces.
  lifecycle-test   About 5 cents. Rent the cheapest card with only the watchdog
                   running, and check the pod deletes itself.
  run              Rent the real card, run the smoke test (first time), transcribe
                   until done or the money rules stop it. Safe to run again: it
                   carries on where it stopped.
  status           Free, no network. What is done and left, and what it cost.
  cleanup          Terminate every pod this project started (named asr-nemotron-*).

Make the run folder and its jobs.json first with tools/nemotron_jobs.py.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from pathlib import Path

from .budget import DEFAULT_FLOOR


def _setup_logging(run_dir: Path | None) -> None:
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]
    if run_dir is not None:
        run_dir.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(run_dir / "remote.log", encoding="utf-8"))
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-7s %(message)s",
                        datefmt="%H:%M:%S", handlers=handlers, force=True)
    # requests' connection pool chatter is not useful here.
    logging.getLogger("urllib3").setLevel(logging.WARNING)


def _minutes_until(clock: str) -> float:
    """Minutes from now until the next time the clock reads HH:MM."""
    from datetime import datetime, timedelta

    hour, minute = (int(x) for x in clock.split(":"))
    now = datetime.now()
    target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if target <= now:
        target += timedelta(days=1)
    return (target - now).total_seconds() / 60


def _run_config(run: Path) -> dict:
    """The run folder's own settings, if it has them (remote-run.json).

    A run made for an experiment fixes its prompt, piece length and where its cut
    audio is, so `--then` can name it without repeating them:
        {"prompt": "verbatim-numbers", "chunk_seconds": 3300, "overlap_seconds": 5,
         "pieces": "D:/.../nemotron-pieces-3300s"}
    """
    path = Path(run) / "remote-run.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _apply_run_config(args):
    """Settings from remote-run.json win over the command line's defaults."""
    config = _run_config(Path(args.run))
    if config:
        args.prompt = config.get("prompt", args.prompt)
        args.pieces = config.get("pieces", args.pieces)
    args.chunk_seconds = float(config.get("chunk_seconds", 280.0))
    args.overlap_seconds = float(config.get("overlap_seconds", 8.0))
    return args


def _pieces_dir(args) -> Path:
    return Path(args.pieces) if args.pieces else Path(args.run).parent / "nemotron-pieces"


def _work(args):
    from .runner import engine_name
    from .work import WorkSet

    _apply_run_config(args)
    return WorkSet(Path(args.run), _pieces_dir(args),
                   engine_name(args.prompt, args.precision, args.chunk_seconds),
                   "nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B",
                   {"chunk_seconds": args.chunk_seconds, "overlap_seconds": args.overlap_seconds})


# --- commands -------------------------------------------------------------------

def cmd_check(args) -> int:
    from .keys import api_key, describe
    from .runpod_api import RunPodApi

    key = api_key()
    print(f"Key: {describe(key)}.")
    api = RunPodApi(key)
    balance = api.balance()
    print(f"Balance: ${balance.dollars:.2f}; spending ${balance.spend_per_hour:.2f}/h right now.")
    pods = api.list_pods()
    print(f"Pods on the account: {len(pods)}")
    for pod in pods:
        print(f"   {pod.get('id')}  {pod.get('name')}  {pod.get('status') or pod.get('desiredStatus')}")

    catalog = api.gpu_catalog()
    entries = catalog.get("data", catalog) if isinstance(catalog, dict) else catalog
    if isinstance(entries, dict):
        entries = entries.get("gpus") or entries.get("items") or list(entries.values())
    keep = [e for e in entries if isinstance(e, dict)
            and any(k in json.dumps(e) for k in ("PRO 6000", "H100", "H200", "A100", "L4", "A4000", "2000"))]
    print(f"\nGPU catalogue: {len(entries)} types; the relevant ones, as RunPod returns them:")
    for entry in keep:
        print("  ", json.dumps(entry)[:600])
    if args.raw:
        out = Path(args.run) / "gpu-catalog.json" if args.run else Path("gpu-catalog.json")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(catalog, indent=1), encoding="utf-8")
        print(f"Whole catalogue saved to {out}")

    if args.run and (Path(args.run) / "jobs.json").exists():
        summary = _work(args).summary()
        hours = summary["audio_hours"] or 0
        print(f"\nRun {Path(args.run).name}: {summary['recordings']} recordings, "
              f"{summary['cut']} cut ({hours:.1f} h), {summary['finished']} finished, "
              f"{summary['hours_left']:.1f} h of audio left.")
        for speed in (50, 100, 200):
            gpu_hours = summary["hours_left"] / speed + 0.5
            print(f"   at {speed}x real time: ~{gpu_hours:.1f} GPU-hours, "
                  f"${gpu_hours * 1.69:.2f} Community / ${gpu_hours * 2.49:.2f} Secure "
                  f"(estimate; 0.5 h setup included)")
    return 0


def cmd_prepare(args) -> int:
    from . import chunks
    from .work import load_jobs

    run = Path(args.run)
    _setup_logging(run)
    _apply_run_config(args)
    jobs = [{"docket": j.docket, "audio": j.audio} for j in load_jobs(run)]
    if args.limit:
        jobs = jobs[: args.limit]
    started = time.time()
    done = chunks.cut_all(_pieces_dir(args), jobs, workers=args.processes,
                          chunk=args.chunk_seconds, overlap=args.overlap_seconds)
    size = sum(d["bytes"] for d in done)
    hours = sum(d["seconds"] for d in done) / 3600
    logging.info("Cut %d of %d recordings: %.1f h of audio, %.2f GB of pieces, in %.0f min.",
                 len(done), len(jobs), hours, size / 1e9, (time.time() - started) / 60)
    return 0 if len(done) == len(jobs) else 1


def cmd_lifecycle(args) -> int:
    from .pod import PodSession
    from .runpod_api import RunPodApi, pod_status

    run = Path(args.run) / "lifecycle-test"
    _setup_logging(run)
    api = RunPodApi()
    before = api.balance()
    logging.info("Lifecycle test: balance $%.2f. Renting %s with only the watchdog running.",
                 before.dollars, args.gpu)
    env = {"MODE": "watchdog-only", "SETUP_TIMEOUT_S": "150", "MAX_LIFETIME_S": "900"}
    session = PodSession(api, run, "asr-nemotron-lifecycle-test", args.cloud, env,
                         gpus=[args.gpu], image="python:3.12", disk_gb=20, min_cuda=None,
                         max_rate=1.0)
    deleted_itself = False
    with session:
        started = time.time()
        seen = set()
        while time.time() - started < 9 * 60:
            pod = api.get_pod(session.pod_id)
            status = pod_status(pod)
            if status not in seen:
                logging.info("Pod %s is %s after %.0f s.", session.pod_id, status,
                             time.time() - started)
                seen.add(status)
            if status == "RUNNING":
                session.follow_log("watchdog.log", "watchdog")
            if status == "TERMINATED":
                deleted_itself = True
                break
            time.sleep(15)
        if deleted_itself:
            session._terminated = True  # nothing left for the laptop to do
            session.state_path.unlink(missing_ok=True)
    left = [p for p in api.list_pods() if str(p.get("name", "")).startswith("asr-nemotron")]
    after = api.balance()
    verdict = "PASS" if deleted_itself and not left else "FAIL"
    logging.info("Lifecycle test %s: the pod %s itself; pods left: %d; balance $%.2f -> $%.2f.",
                 verdict, "deleted" if deleted_itself else "did NOT delete", len(left),
                 before.dollars, after.dollars)
    return 0 if verdict == "PASS" else 1


def cmd_run(args) -> int:
    from .pod import SetupFailed
    from .runner import Session
    from .runpod_api import RunPodApi

    run = Path(args.run)
    _setup_logging(run)
    if args.wait_until:
        args.wait_for_card = _minutes_until(args.wait_until)
        logging.info("Will keep trying %s cloud until %s (%.0f min)%s.", args.cloud,
                     args.wait_until, args.wait_for_card,
                     f", then {args.fallback_cloud}" if args.fallback_cloud else "")
    work = _work(args)
    (run / "remote-STOP").unlink(missing_ok=True)
    then = []
    from .nemotron_client import PROMPTS

    for item in args.then or []:
        path, _, prompt = item.partition("::")
        prompt = prompt or args.prompt
        if prompt not in PROMPTS:
            raise SystemExit(f"Unknown prompt {prompt!r} in --then {item}")
        extra = argparse.Namespace(**{**vars(args), "run": path, "pieces": None, "prompt": prompt})
        extra_work = _work(extra)  # the folder's remote-run.json, if any, sets its prompt
        then.append((extra_work, extra.prompt))
    try:
        why = Session(args, work, RunPodApi(), then=then).run()
    except SetupFailed as error:  # no card free, or too dear: nothing was spent
        why = f"not started: {error}"
        logging.error("%s", why)
    summary = work.summary()
    logging.info("Run %s: %d of %d recordings finished, %.1f h of audio left. Stopped: %s",
                 run.name, summary["finished"], summary["recordings"], summary["hours_left"], why)
    return 0 if why.startswith("finished") or why == "nothing left to do" else 3


def cmd_status(args) -> int:
    work = _work(args)
    summary = work.summary()
    print(f"{Path(args.run).name}: {summary['finished']}/{summary['recordings']} recordings "
          f"finished; {summary['cut']} cut ({summary['audio_hours']:.1f} h); "
          f"{summary['hours_left']:.1f} h of audio left.")
    ledger = Path(args.run) / "remote-ledger.jsonl"
    if ledger.exists():
        sessions = [json.loads(l) for l in ledger.read_text(encoding="utf-8").splitlines()
                    if '"session_' in l]
        spent = sum(s.get("spent_estimate", 0) for s in sessions if s["event"] == "session_end")
        for s in sessions[-6:]:
            print("   ", json.dumps(s)[:300])
        print(f"Spent across sessions (estimate): ${spent:.2f}")
    return 0


def cmd_cleanup(args) -> int:
    from .runpod_api import RunPodApi

    _setup_logging(None)
    api = RunPodApi()
    pods = api.list_pods()
    mine = [p for p in pods if str(p.get("name", "")).startswith("asr-nemotron")]
    for pod in mine:
        api.terminate_pod(str(pod.get("id")))
    others = len(pods) - len(mine)
    print(f"Terminated {len(mine)} pod(s). {others} other pod(s) on the account left alone.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m scotus_asr.remote", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    def with_run(p, required=True):
        p.add_argument("--run", required=required, help="the run folder (holds jobs.json)")
        p.add_argument("--pieces", help="where the cut audio is (default: beside the run, nemotron-pieces/)")
        p.add_argument("--prompt", choices=["verbatim", "clean", "verbatim-card", "verbatim-numbers"],
                       default="verbatim",
                       help="verbatim/clean: the card's prompts plus 'Write numbers in their "
                            "standard written form.'; verbatim-card: the card's word for word")
        p.add_argument("--precision", choices=["bf16", "fp8"], default="bf16")
        return p

    p = with_run(sub.add_parser("check", help="free: key, balance, catalogue, cost"), required=False)
    p.add_argument("--raw", action="store_true", help="save the whole GPU catalogue as JSON")
    p.set_defaults(func=cmd_check)

    p = with_run(sub.add_parser("prepare", help="free: cut the audio into pieces"))
    p.add_argument("--processes", type=int, default=4)
    p.add_argument("--limit", type=int)
    p.set_defaults(func=cmd_prepare)

    p = with_run(sub.add_parser("lifecycle-test", help="~5 cents: does the pod delete itself?"))
    p.add_argument("--gpu", required=True, help="a cheap GPU id from `check`")
    p.add_argument("--cloud", default="COMMUNITY", choices=["COMMUNITY", "SECURE"])
    p.set_defaults(func=cmd_lifecycle)

    p = with_run(sub.add_parser("run", help="rent the card and transcribe"))
    p.add_argument("--cloud", default="COMMUNITY", choices=["COMMUNITY", "SECURE"])
    p.add_argument("--gpu", action="append", help="GPU id to try (repeatable; default: the list in pod.py)")
    p.add_argument("--case", action="append", help="only these recordings (repeatable)")
    p.add_argument("--floor", type=float, default=DEFAULT_FLOOR, help="stop at this balance ($)")
    p.add_argument("--max-spend", type=float, help="stop when this session has spent this ($)")
    p.add_argument("--max-hours", type=float, default=10.0)
    p.add_argument("--max-rate", type=float, default=3.0, help="refuse a pod dearer than this ($/h)")
    p.add_argument("--wait-for-card", type=float, default=0.0,
                   help="minutes to keep retrying every 2 min when no card is free (not billed)")
    p.add_argument("--wait-until", help="keep retrying until this clock time, e.g. 04:00 (next one)")
    p.add_argument("--then", action="append", metavar="RUN[::PROMPT]",
                   help="another run folder to do on the same pod afterwards (repeatable); "
                        "its cut audio is beside it in nemotron-pieces/")
    p.add_argument("--fallback-cloud", choices=["COMMUNITY", "SECURE"],
                   help="if no card turns up in time, try this cloud for up to an hour more")
    p.add_argument("--expected-rate", type=float, default=2.49,
                   help="$/h assumed before the pod reports its price")
    p.add_argument("--workers", type=int, default=12)
    p.add_argument("--idle-minutes", type=float, default=20.0, help="pod watchdog idle limit")
    p.add_argument("--setup-minutes", type=float, default=60.0)
    p.add_argument("--stall-minutes", type=float, default=15.0)
    p.add_argument("--max-num-seqs", type=int, default=64)
    p.add_argument("--gpu-mem", type=float, default=0.92)
    p.add_argument("--nemo-commit", help="NeMo Speech commit (default: main)")
    p.add_argument("--no-fp8-fallback", dest="fp8_fallback", action="store_false")
    p.add_argument("--smoke", action="store_true", help="run the smoke test even if it passed before")
    p.add_argument("--smoke-only", action="store_true", help="smoke test, then stop")
    p.add_argument("--direct", action="store_true",
                   help="talk to the model server on the pod's public TCP port, not the web "
                        "proxy (needed for pieces over about a minute; Secure Cloud)")
    p.set_defaults(func=cmd_run)

    p = with_run(sub.add_parser("status", help="free: done, left, spent"))
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("cleanup", help="terminate every asr-nemotron pod")
    p.set_defaults(func=cmd_cleanup)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
