"""When to stop spending. Pure decisions: no network, no clock of its own.

RunPod bills by the second, but the balance it reports is updated about every five
minutes. So the guard does not trust the last reading alone. It estimates the
balance now as the last reading minus the pod's hourly rate times the time since
that reading, and decides on the estimate. With a floor of $0.50 and a rate under
$3 an hour, five minutes of lag is at most $0.25, so the floor still holds.

It stops a session when any of these is true:
* the estimated balance has reached the floor (default $0.50);
* this session has spent its cap (`max_spend`), if one was set;
* the session has run longer than `max_hours`;
* the model server is up but no piece has finished for `stall_minutes`.

The last one matters most on a broken night: a server that accepts requests but
never answers would otherwise bill until the money ran out.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .runpod_api import Balance

#: Stop when the balance is estimated to reach this.
DEFAULT_FLOOR = 0.50
#: Stop when the server has been up this long with no piece finished.
DEFAULT_STALL_MINUTES = 15.0


@dataclass
class BudgetGuard:
    """Tracks one session's spending and says when it must stop.

    Attributes:
        rate_per_hour: What the pod costs, from RunPod's pod record.
        floor: Stop when the estimated balance reaches this.
        max_spend: Stop when this session has spent this much (None: no cap).
        max_hours: Stop when the session has run this long.
        stall_minutes: Stop when no piece has finished for this long.
    """

    rate_per_hour: float
    floor: float = DEFAULT_FLOOR
    max_spend: float | None = None
    max_hours: float = 12.0
    stall_minutes: float = DEFAULT_STALL_MINUTES
    started_at: float | None = None
    start_balance: float | None = None
    last: Balance | None = None
    last_progress_at: float | None = None
    history: list[tuple[float, float]] = field(default_factory=list)

    def start(self, balance: Balance, now: float) -> None:
        """Begin the session with a fresh balance reading."""
        self.started_at = now
        self.start_balance = balance.dollars
        self.observe(balance)

    def observe(self, balance: Balance) -> None:
        """Take a new balance reading."""
        self.last = balance
        self.history.append((balance.read_at, balance.dollars))

    def progress(self, now: float) -> None:
        """A piece has finished."""
        self.last_progress_at = now

    def estimated_balance(self, now: float) -> float:
        """The balance now: the last reading less what the pod has cost since."""
        if self.last is None:
            raise RuntimeError("No balance reading yet.")
        rate = max(self.rate_per_hour, self.last.spend_per_hour or 0.0)
        since = max(0.0, now - self.last.read_at)
        return self.last.dollars - rate * since / 3600.0

    def spent(self, now: float) -> float:
        """What this session has cost so far (estimated)."""
        if self.start_balance is None:
            return 0.0
        return max(0.0, self.start_balance - self.estimated_balance(now))

    def check(self, now: float) -> tuple[bool, str]:
        """Should the session stop now? Returns (stop, why)."""
        if self.started_at is None:
            return True, "the session was never started"
        left = self.estimated_balance(now)
        if left <= self.floor:
            return True, f"balance is about ${left:.2f}, at the ${self.floor:.2f} floor"
        if self.max_spend is not None and self.spent(now) >= self.max_spend:
            return True, f"this session has spent about ${self.spent(now):.2f}, its cap"
        hours = (now - self.started_at) / 3600.0
        if hours >= self.max_hours:
            return True, f"the session has run {hours:.1f} h, its limit"
        if self.last_progress_at is not None:
            idle = (now - self.last_progress_at) / 60.0
            if idle >= self.stall_minutes:
                return True, f"no piece has finished for {idle:.0f} min"
        return False, ""

    def hours_left(self, now: float) -> float:
        """How long the money lasts at this rate before the floor."""
        if self.rate_per_hour <= 0:
            return float("inf")
        return max(0.0, (self.estimated_balance(now) - self.floor) / self.rate_per_hour)


def can_start(balance: Balance, rate_per_hour: float, floor: float = DEFAULT_FLOOR) -> tuple[bool, str]:
    """Is there enough credit to rent a pod at this rate at all?

    RunPod itself needs one hour's worth of credit to start an on-demand pod. On top
    of that the session must be able to run a little above the floor, or it would
    pay for setup and stop before any work was done.
    """
    need = floor + rate_per_hour  # one hour, RunPod's own rule
    if balance.dollars < need:
        return False, (f"balance ${balance.dollars:.2f} is under ${need:.2f} "
                       f"(one hour at ${rate_per_hour:.2f}/h plus the ${floor:.2f} floor)")
    return True, ""
