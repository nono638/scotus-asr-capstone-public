"""The only code that talks to RunPod.

REST API v2 (`https://api.runpod.io/v2`) for pods and the GPU catalogue. v1 is
retired on 15 November 2026, so nothing here uses it. The account balance is only
offered by the older GraphQL API (`myself { clientBalance currentSpendPerHr }`),
which RunPod says will be retired in early 2027.

Error handling follows RunPod's own guidance for creating pods:
    402  not enough credit       -> InsufficientBalance; nothing will succeed, stop
    400  no capacity, or a rule  -> NoCapacity; try the next GPU type
    422  the request is wrong    -> BadRequest; never retry
    429  too many requests       -> wait for Retry-After, then try again
    5xx  RunPod's side           -> back off and try again

The key goes in the Authorization header and nowhere else. Every message that
could carry it (a response body, an exception from `requests`, which can include
the URL) passes through `keys.scrub` first.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Any

import requests

from .keys import api_key, scrub

logger = logging.getLogger(__name__)

REST = "https://api.runpod.io/v2"
GRAPHQL = "https://api.runpod.io/graphql"

#: Seconds to wait for RunPod to answer one call.
TIMEOUT = 30
#: Attempts for a call that failed on RunPod's side or the network.
ATTEMPTS = 4


class RunPodError(RuntimeError):
    """RunPod refused or failed a call. `status` is the HTTP status, 0 for network."""

    def __init__(self, message: str, status: int = 0, body: str = ""):
        super().__init__(message)
        self.status = status
        self.body = body


class InsufficientBalance(RunPodError):
    """402: the account cannot pay for this. Stop; nothing else will work either."""


class NoCapacity(RunPodError):
    """400: no machine free with this GPU, or a rule was broken. Try another GPU."""


class BadRequest(RunPodError):
    """422: the request itself is wrong. A bug here, never worth retrying."""


@dataclass
class Balance:
    """What the account has left, and what it is spending now."""

    dollars: float
    spend_per_hour: float
    read_at: float  # time.time() when it was read


class RunPodApi:
    """A thin client: one method per thing the project needs from RunPod."""

    def __init__(self, key: str | None = None, session: requests.Session | None = None):
        self._key = key or api_key()
        self._http = session or requests.Session()
        self._http.headers.update({
            "Authorization": f"Bearer {self._key}",
            "Content-Type": "application/json",
            "User-Agent": "scotus-asr-capstone/remote",
        })

    # --- the calls -----------------------------------------------------------

    def balance(self) -> Balance:
        """The account's credit and current spend per hour (GraphQL)."""
        query = {"query": "query { myself { clientBalance currentSpendPerHr } }"}
        data = self._call("POST", GRAPHQL, json=query)
        if data.get("errors"):
            raise RunPodError(f"GraphQL said: {scrub(str(data['errors']), self._key)}")
        me = (data.get("data") or {}).get("myself") or {}
        if "clientBalance" not in me:
            raise RunPodError(f"No balance in the reply: {scrub(str(data), self._key)[:300]}")
        return Balance(float(me["clientBalance"]), float(me.get("currentSpendPerHr") or 0.0),
                       time.time())

    def gpu_catalog(self) -> Any:
        """Every GPU type for pods, with availability and CUDA versions."""
        return self._call("GET", f"{REST}/catalog/gpus",
                          params={"include": "AVAILABILITY", "product": "POD"})

    def create_pod(self, body: dict) -> dict:
        """Rent a pod. `body` is the v2 create request (see pod.py). Returns the pod."""
        return self._call("POST", f"{REST}/pods", json=body, creating=True)

    def get_pod(self, pod_id: str) -> dict | None:
        """One pod, or None if RunPod no longer knows it (terminated)."""
        try:
            return self._call("GET", f"{REST}/pods/{pod_id}")
        except RunPodError as error:
            if error.status == 404:
                return None
            raise

    def list_pods(self) -> list[dict]:
        """Every pod on the account."""
        data = self._call("GET", f"{REST}/pods")
        if isinstance(data, dict):
            data = data.get("data") or data.get("pods") or data.get("items") or []
        return list(data)

    def terminate_pod(self, pod_id: str) -> None:
        """Terminate a pod for good. Already gone counts as done."""
        try:
            self._call("DELETE", f"{REST}/pods/{pod_id}")
        except RunPodError as error:
            if error.status != 404:
                raise
        logger.info("Terminated pod %s.", pod_id)

    # --- one HTTP call, with RunPod's error rules ----------------------------

    def _call(self, method: str, url: str, creating: bool = False, **kwargs) -> Any:
        for attempt in range(1, ATTEMPTS + 1):
            try:
                reply = self._http.request(method, url, timeout=TIMEOUT, **kwargs)
            except requests.RequestException as error:
                # The exception text can include the URL; scrub it.
                message = scrub(f"{type(error).__name__}: {error}", self._key)
                if attempt == ATTEMPTS:
                    raise RunPodError(f"{method} {_short(url)} failed: {message}") from None
                logger.warning("%s %s: %s. Trying again.", method, _short(url), message)
                time.sleep(2 ** attempt)
                continue

            status = reply.status_code
            body = scrub(reply.text, self._key)[:2000]
            if status < 300:
                return reply.json() if reply.content else {}
            if status == 429 and attempt < ATTEMPTS:
                wait = float(reply.headers.get("Retry-After") or 2 ** attempt)
                logger.warning("RunPod says slow down; waiting %.0f s.", wait)
                time.sleep(wait)
                continue
            if status >= 500 and attempt < ATTEMPTS:
                logger.warning("RunPod %d on %s %s; trying again. %s",
                               status, method, _short(url), body[:200])
                time.sleep(2 ** attempt)
                continue
            message = f"{method} {_short(url)} -> {status}: {body[:500]}"
            if status == 402:
                raise InsufficientBalance(message, status, body)
            if status == 400 and creating:
                raise NoCapacity(message, status, body)
            if status == 422:
                raise BadRequest(message, status, body)
            raise RunPodError(message, status, body)
        raise RunPodError(f"{method} {_short(url)}: gave up after {ATTEMPTS} attempts")


def _short(url: str) -> str:
    """The URL without its scheme, host or query, for messages."""
    path = url.split("://", 1)[-1]
    path = path.split("/", 1)[-1] if "/" in path else path
    return "/" + path.split("?", 1)[0]


# --- reading pods, whatever exact shape v2 returns ---------------------------

def pod_status(pod: dict | None) -> str:
    """`RUNNING`, `PROVISIONING`, ... or `TERMINATED` when the pod is gone."""
    if not pod:
        return "TERMINATED"
    return str(pod.get("status") or pod.get("desiredStatus") or "UNKNOWN").upper()


def pod_cost_per_hour(pod: dict | None) -> float | None:
    """What the pod costs an hour, as RunPod reports it."""
    if not pod:
        return None
    for key in ("cost", "costPerHr", "adjustedCostPerHr"):
        value = pod.get(key)
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, dict):
            for inner in ("perHour", "hourly", "costPerHr"):
                if isinstance(value.get(inner), (int, float)):
                    return float(value[inner])
    return None


def pod_gpu(pod: dict | None) -> str:
    """Which GPU the pod got, as RunPod names it."""
    if not pod:
        return "?"
    gpu = pod.get("gpu") or {}
    if isinstance(gpu, dict):
        return str(gpu.get("id") or gpu.get("displayName") or gpu.get("name") or "?")
    return str(gpu)
