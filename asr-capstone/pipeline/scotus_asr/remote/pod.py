"""Renting one pod, waiting for the model server, and always terminating it.

`PodSession` is a context manager. However the block is left - finished, out of
money, an exception, Ctrl+C - `__exit__` terminates the pod, and an `atexit` hook
does the same if Python is closing down some other way. If the laptop dies outright
(power, a crash), the pod's own watchdog deletes it after the idle limit
(`pod_setup.sh`). And `python -m scotus_asr.remote cleanup` terminates any pod this
project started, by name.

`pod-state.json` in the run folder records the pod in use. A run that starts while
that pod is still alive and serving reuses it instead of paying for setup again.

The laptop's RunPod key never goes to the pod. The pod gets a one-off token for its
model server, and RunPod gives it a pod-scoped key of its own for the watchdog.
"""

from __future__ import annotations

import atexit
import base64
import json
import logging
import secrets
import time
from pathlib import Path
from typing import Any

import requests

from ..store import atomic_write_json, read_json
from .runpod_api import (InsufficientBalance, NoCapacity, RunPodApi, RunPodError,
                         pod_cost_per_hour, pod_gpu, pod_status)

logger = logging.getLogger(__name__)

SETUP_SCRIPT = Path(__file__).with_name("pod_setup.sh")

#: vLLM at the version the model card names. Its CUDA 13.0 build, with nvcc, which
#: FlashInfer needs to compile its kernels on first start.
IMAGE = "vllm/vllm-openai:v0.32.0"

#: Cards that hold the full-precision model (67.5 GB of weights), best fit first.
#: Ids as RunPod's v1 list spelled them; `check` shows the v2 catalogue's spelling.
GPU_CANDIDATES = [
    "NVIDIA RTX PRO 6000 Blackwell Server Edition",
    "NVIDIA RTX PRO 6000 Blackwell Workstation Edition",
    "NVIDIA H100 NVL",
    "NVIDIA H200",
]

#: Refuse any pod dearer than this an hour, whatever RunPod offers.
MAX_RATE = 3.00

#: Container disk: weights 67.5 GB (+35 GB if it falls back to FP8), the Python
#: environment about 15 GB. Erased when the pod goes; nothing on it is kept.
DISK_GB = 150


class SetupFailed(RuntimeError):
    """The pod said its setup failed, or never became ready in time."""


def _port_entries(pod: dict) -> list[dict]:
    """The pod's live port mappings, wherever the record keeps them."""
    runtime = pod.get("runtime") or {}
    entries = (runtime.get("ports") if isinstance(runtime, dict) else None) or pod.get("ports") or []
    return [e for e in entries if isinstance(e, dict)]


def proxy_url(pod_id: str, port: int) -> str:
    return f"https://{pod_id}-{port}.proxy.runpod.net"


def setup_b64() -> str:
    """The setup script, with Windows line endings removed, as base64."""
    text = SETUP_SCRIPT.read_text(encoding="utf-8").replace("\r\n", "\n")
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


#: Ports: the model server behind RunPod's web proxy (100 s limit per request), and
#: the read-only log server. DIRECT_PORTS opens the model server as a plain TCP port
#: on the pod's public address instead, for whole-recording requests.
PROXY_PORTS = ["8000/http", "8001/http"]
DIRECT_PORTS = ["8000/tcp", "8001/http"]


def create_body(name: str, gpu_id: str, cloud: str, env: dict[str, str],
                image: str = IMAGE, disk_gb: int = DISK_GB,
                min_cuda: str | None = "13.0",
                ports: list[str] | None = None) -> dict[str, Any]:
    """A REST v2 create-pod request. Unknown fields are refused by RunPod (422)."""
    gpu: dict[str, Any] = {"id": gpu_id, "count": 1}
    if min_cuda:
        gpu["minCudaVersion"] = min_cuda
    return {
        "name": name,
        "image": image,
        "gpu": gpu,
        "cloud": cloud,
        "disk": disk_gb,
        "ports": list(ports or PROXY_PORTS),
        "env": {**env, "SETUP_B64": setup_b64()},
        "entrypoint": ["/bin/bash", "-c"],
        "cmd": ['echo "$SETUP_B64" | base64 -d > /setup.sh && exec bash /setup.sh'],
    }


class PodSession:
    """One rented pod, from creation to termination.

    Args:
        api: The RunPod client.
        run_dir: Where pod-state.json and the pod's logs are kept.
        name: The pod's name on RunPod. Starts with "asr-nemotron" so cleanup finds it.
        cloud: "COMMUNITY" or "SECURE".
        env: Settings for pod_setup.sh (MODE, PRECISION, timeouts...).
        gpus: Candidate GPU ids, tried in order.
        image, disk_gb, min_cuda: Passed to RunPod.
        max_rate: A pod costing more than this an hour is terminated at once.
        wait_for_card: Minutes to keep retrying, every 2 min, when no card is free.
            Nothing is billed while waiting.
        fallback_cloud: If still nothing, switch to this cloud ("SECURE") and keep
            trying for `fallback_wait` minutes more.
    """

    def __init__(self, api: RunPodApi, run_dir: Path, name: str, cloud: str,
                 env: dict[str, str], gpus: list[str] | None = None, image: str = IMAGE,
                 disk_gb: int = DISK_GB, min_cuda: str | None = "13.0",
                 max_rate: float = MAX_RATE, wait_for_card: float = 0.0,
                 fallback_cloud: str | None = None, fallback_wait: float = 60.0,
                 ports: list[str] | None = None):
        self.api = api
        self.run_dir = Path(run_dir)
        self.name = name
        self.cloud = cloud
        self.env = dict(env)
        self.gpus = gpus or GPU_CANDIDATES
        self.image = image
        self.disk_gb = disk_gb
        self.min_cuda = min_cuda
        self.max_rate = max_rate
        self.wait_for_card = wait_for_card  # minutes to keep retrying when none is free
        self.fallback_cloud = fallback_cloud  # then try this cloud...
        self.fallback_wait = fallback_wait    # ...for this many minutes
        self.ports = list(ports or PROXY_PORTS)
        self.pod_id: str | None = None
        self.token: str = ""
        self.rate: float = 0.0
        self.gpu: str = "?"
        self.reused = False
        self._log_lines_seen: dict[str, int] = {}
        self._terminated = False

    # --- state on disk ------------------------------------------------------

    @property
    def state_path(self) -> Path:
        return self.run_dir / "pod-state.json"

    def _save_state(self) -> None:
        atomic_write_json(self.state_path, {
            "pod_id": self.pod_id, "name": self.name, "token": self.token,
            "rate": self.rate, "gpu": self.gpu, "cloud": self.cloud,
            "created": time.strftime("%Y-%m-%dT%H:%M:%S")})

    def _try_reuse(self) -> bool:
        """Pick up a pod an earlier run left alive and serving."""
        if not self.state_path.exists():
            return False
        state = read_json(self.state_path)
        pod = self.api.get_pod(state.get("pod_id", ""))
        if pod_status(pod) != "RUNNING":
            self.state_path.unlink(missing_ok=True)
            return False
        self.pod_id, self.token = state["pod_id"], state["token"]
        self.rate = pod_cost_per_hour(pod) or state.get("rate", 0.0)
        self.gpu = pod_gpu(pod)
        self.reused = True
        logger.info("Reusing pod %s (%s, $%.2f/h) from an earlier run.",
                    self.pod_id, self.gpu, self.rate)
        return True

    # --- entering and leaving -----------------------------------------------

    def __enter__(self) -> "PodSession":
        atexit.register(self.terminate)
        if self._try_reuse():
            return self
        self.token = secrets.token_urlsafe(32)
        env = {**self.env, "VLLM_TOKEN": self.token}
        tried = self._wait_and_rent(env, self.wait_for_card)
        if not self.pod_id and self.fallback_cloud and self.fallback_cloud != self.cloud:
            logger.warning("No card on %s cloud in time; now trying %s cloud.",
                           self.cloud, self.fallback_cloud)
            self.cloud = self.fallback_cloud
            tried = self._wait_and_rent(env, self.fallback_wait)
        if not self.pod_id:
            raise SetupFailed("No card free. Tried:\n  " + "\n  ".join(tried))

        if not self.rate:
            # The create reply may not carry the price; the pod record does.
            self.rate = pod_cost_per_hour(self.api.get_pod(self.pod_id)) or 0.0
        if self.rate > self.max_rate:
            self.terminate()
            raise SetupFailed(f"Pod costs ${self.rate:.2f}/h, over the ${self.max_rate:.2f} cap.")
        return self

    def _wait_and_rent(self, env: dict[str, str], minutes: float) -> list[str]:
        """Try to rent now, and every 2 min for `minutes` if nothing is free."""
        until = time.time() + minutes * 60
        while True:
            tried = self._rent(env)
            if self.pod_id or time.time() >= until:
                return tried
            logger.info("No card free on %s cloud; trying again in 2 min (until %s).",
                        self.cloud, time.strftime("%H:%M", time.localtime(until)))
            time.sleep(120)

    def _rent(self, env: dict[str, str]) -> list[str]:
        """Try each GPU in turn; on success set pod_id. Returns what was refused."""
        tried = []
        for gpu in self.gpus:
            body = create_body(self.name, gpu, self.cloud, env, self.image,
                               self.disk_gb, self.min_cuda, self.ports)
            try:
                pod = self.api.create_pod(body)
            except NoCapacity as error:
                tried.append(f"{gpu}: {error.body[:160]}")
                logger.info("No %s on %s cloud just now; trying the next card.", gpu, self.cloud)
                continue
            except InsufficientBalance:
                raise SystemExit("RunPod says the balance is too low to start a pod "
                                 "(it needs an hour's worth of credit).") from None
            self.pod_id = str(pod.get("id") or pod.get("podId"))
            self.gpu = pod_gpu(pod) if pod_gpu(pod) != "?" else gpu
            self.rate = pod_cost_per_hour(pod) or 0.0
            self._save_state()
            logger.info("Rented pod %s: %s on %s cloud, $%.2f/h.", self.pod_id, self.gpu,
                        self.cloud, self.rate)
            break
        return tried

    def __exit__(self, kind, value, traceback) -> None:
        if kind is KeyboardInterrupt:
            logger.warning("Stopped by Ctrl+C.")
        self.save_logs()
        self.terminate()

    def terminate(self) -> None:
        """Terminate the pod for good. Safe to call more than once."""
        if self._terminated or not self.pod_id:
            return
        for attempt in range(1, 6):
            try:
                self.api.terminate_pod(self.pod_id)
                break
            except RunPodError as error:
                logger.error("Terminating pod %s failed (attempt %d): %s",
                             self.pod_id, attempt, error)
                time.sleep(5 * attempt)
        else:
            logger.error("COULD NOT TERMINATE pod %s. Run `python -m scotus_asr.remote "
                         "cleanup` now, or delete it at runpod.io. Its watchdog will "
                         "also delete it once idle.", self.pod_id)
            return
        gone = pod_status(self.api.get_pod(self.pod_id))
        logger.info("Pod %s now reports %s.", self.pod_id, gone)
        self._terminated = True
        self.state_path.unlink(missing_ok=True)

    # --- reading what the pod is doing --------------------------------------

    def pod_file(self, name: str, timeout: float = 15) -> str | None:
        """A file from the pod's log folder, through its read-only port 8001."""
        if not self.pod_id:
            return None
        try:
            reply = requests.get(f"{proxy_url(self.pod_id, 8001)}/{name}", timeout=timeout)
        except requests.RequestException:
            return None
        return reply.text if reply.status_code == 200 else None

    def pod_state(self) -> dict[str, Any]:
        text = self.pod_file("state.json")
        try:
            return json.loads(text) if text else {}
        except ValueError:
            return {}

    def follow_log(self, name: str = "setup.log", prefix: str = "pod") -> None:
        """Copy any new lines of a pod log into the laptop's log."""
        text = self.pod_file(name)
        if not text:
            return
        lines = text.splitlines()
        seen = self._log_lines_seen.get(name, 0)
        for line in lines[seen:]:
            if line.strip():
                logger.info("%s| %s", prefix, line[:300])
        self._log_lines_seen[name] = len(lines)

    def save_logs(self) -> None:
        """Keep copies of the pod's logs in the run folder, before it is terminated."""
        if not self.pod_id or self._terminated:
            return
        folder = self.run_dir / "pod-logs" / self.pod_id
        for name in ("setup.log", "serve.log", "watchdog.log", "download.log",
                     "versions.txt", "gpu.txt", "state.json"):
            text = self.pod_file(name, timeout=30)
            if text:
                folder.mkdir(parents=True, exist_ok=True)
                (folder / name).write_text(text[-2_000_000:], encoding="utf-8")

    def versions(self) -> dict[str, str]:
        """What the pod is running: NeMo commit, vLLM, torch, GPU."""
        found: dict[str, str] = {}
        for line in (self.pod_file("versions.txt") or "").splitlines():
            if "=" in line:
                key, value = line.split("=", 1)
                found[key.strip()] = value.strip()
        gpu = (self.pod_file("gpu.txt") or "").strip().splitlines()
        if len(gpu) > 1:
            found["gpu"] = gpu[1].strip()
        return found

    def direct_url(self, port: int = 8000, timeout: float = 900, poll: float = 15) -> str:
        """http://<public ip>:<public port> for a TCP port, once RunPod has mapped it.

        RunPod's REST v2 pod record lists live mappings under `runtime.ports` (or
        `ports`), each with the private port, public port, ip and type. Field names
        are read loosely, since the exact shape was not documented; if no mapping
        shows up in time, the pod record is logged for troubleshooting.
        """
        started = time.monotonic()
        while True:
            pod = self.api.get_pod(self.pod_id) or {}
            for entry in _port_entries(pod):
                private = entry.get("privatePort", entry.get("private"))
                public = entry.get("publicPort", entry.get("public"))
                ip = entry.get("ip") or entry.get("publicIp")
                kind = str(entry.get("type", "tcp")).lower()
                if str(private) == str(port) and public and ip and kind == "tcp":
                    url = f"http://{ip}:{public}"
                    logger.info("Direct connection to the model server: %s", url)
                    return url
            if time.monotonic() - started > timeout:
                logger.error("No public TCP mapping for port %d. Pod record: %s", port,
                             json.dumps(pod)[:1500])
                raise SetupFailed(f"No public address for port {port} after "
                                  f"{timeout / 60:.0f} min (Community pods may have none).")
            time.sleep(poll)

    def wait_until_serving(self, ready, guard_check, timeout: float = 3600,
                           poll: float = 20) -> dict[str, Any]:
        """Wait for the model server, following the setup log as it goes.

        Args:
            ready: Returns True once the server answers with our token.
            guard_check: Returns (stop, why); checked each poll, so setup is
                subject to the same money rules as the work.
            timeout: Give up after this many seconds.

        Returns:
            The pod's last state.json (phase, precision).

        Raises:
            SetupFailed: setup failed, the pod vanished, or the time ran out.
        """
        started = time.monotonic()
        last_phase = ""
        while True:
            status = pod_status(self.api.get_pod(self.pod_id))
            if status in ("TERMINATED", "EXITED", "ERROR"):
                raise SetupFailed(f"The pod is {status} before the server came up.")
            self.follow_log()
            state = self.pod_state()
            phase = state.get("phase", "")
            if phase and phase != last_phase:
                logger.info("Pod phase: %s %s", phase, state.get("note", ""))
                last_phase = phase
            if phase == "failed":
                self.follow_log("serve.log", "serve")
                raise SetupFailed(f"Setup failed on the pod: {state.get('note')}")
            if phase == "serving" and ready():
                logger.info("Model server ready after %.0f min (%s).",
                            (time.monotonic() - started) / 60, state.get("precision"))
                return state
            stop, why = guard_check()
            if stop:
                raise SetupFailed(f"Stopped during setup: {why}")
            if time.monotonic() - started > timeout:
                raise SetupFailed(f"Not serving after {timeout / 60:.0f} min.")
            time.sleep(poll)
