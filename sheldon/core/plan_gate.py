"""The plan gate: runs use the subscription's plan until a limit window is full, wait for its reset, and then go on.

The Claude Code CLI reports the plan's limit windows (for example the five-hour window) in its stream as
`rate_limit_info` events: the share of the window used, its status and its reset time. After each CLI process,
`record` merges its last reading into the JSON file `SHELDON_PLAN_STATE`, which all runs share. A call that reached
the limit marks the window as stopped there (`close_until`), so that every run waits before a new call
(`wait_until_open`) until the window resets.

With `SHELDON_PLAN_STATE` not set, nothing is recorded and no call waits.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import sys
import time
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

#: Statuses of a window that let a call start.
ALLOWED = ("", "allowed", "allowed_warning")
#: Seconds after a window's reset time before it counts as reset.
RESET_MARGIN_SECONDS = 60.0
#: The longest sleep between two reads of the state file while the gate is closed.
CHECK_SECONDS = 300.0
#: The CLI's limit text, for example "You've hit your 5-hour limit · resets 11:30pm (UTC)".
RESET_TEXT = re.compile(
    r"resets\s+(?:(?P<month>[A-Za-z]{3})[a-z]*\s+(?P<day>\d{1,2}),?\s+(?:at\s+)?)?"
    r"(?P<hour>\d{1,2})(?::(?P<minute>\d{2}))?\s*(?P<half>am|pm)\s*\((?P<zone>[^)]+)\)", re.IGNORECASE)


def state_path() -> Path | None:
    value = os.environ.get("SHELDON_PLAN_STATE")
    return Path(value) if value else None


def is_enabled() -> bool:
    return state_path() is not None


def windows_of(info: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """The limit windows of one `rate_limit_info` event: name -> utilization, status, reset time (epoch s)."""
    out: dict[str, dict[str, Any]] = {}
    for name, w in (info.get("unifiedWindows") or {}).items():
        if isinstance(w, dict) and w.get("resetsAt"):
            out[name] = {"utilization": float(w.get("utilization") or 0.0), "status": str(w.get("status") or ""),
                         "resets_at": float(w["resetsAt"])}
    kind = info.get("rateLimitType")
    if kind and info.get("resetsAt"):
        top = {"utilization": float(info.get("utilization") or 0.0), "status": str(info.get("status") or ""),
               "resets_at": float(info["resetsAt"])}
        if kind not in out:
            out[kind] = top
        elif top["status"] not in ALLOWED:
            out[kind]["status"] = top["status"]
    return out


def merge(old: dict[str, dict], new: dict[str, dict]) -> dict[str, dict]:
    """Windows of `old` updated by `new`. A later reset time is a new window and replaces the old one; within
    one window the larger utilization and a status that is not allowed are kept."""
    out = {name: dict(w) for name, w in old.items()}
    for name, w in new.items():
        had = out.get(name)
        if had is None or w["resets_at"] > had["resets_at"] + RESET_MARGIN_SECONDS:
            out[name] = dict(w)
        elif abs(w["resets_at"] - had["resets_at"]) <= RESET_MARGIN_SECONDS:
            had["utilization"] = max(had["utilization"], w["utilization"])
            if had["status"] in ALLOWED:
                had["status"] = w["status"]
    return out


def is_stopped(window: dict[str, Any]) -> bool:
    return window["status"] not in ALLOWED or window["utilization"] >= 1.0


def closed_until(windows: dict[str, dict], now: float) -> float | None:
    """The latest reset time of the full or stopped windows that have not reset at `now`, or None (open)."""
    until = None
    for w in windows.values():
        if now < w["resets_at"] + RESET_MARGIN_SECONDS and is_stopped(w):
            until = max(until or 0.0, w["resets_at"])
    return until


def load(path: Path) -> dict[str, dict]:
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("windows") or {}
    except (OSError, ValueError, AttributeError):
        return {}


def _write(path: Path, windows: dict[str, dict]) -> None:
    try:
        temporary = path.with_name(f"{path.name}.{os.getpid()}.{uuid.uuid4().hex[:6]}.tmp")
        temporary.write_text(json.dumps({"windows": windows, "written_at": time.time()}), encoding="utf-8")
        os.replace(temporary, path)
    except OSError:
        pass


def record(windows: dict[str, dict]) -> None:
    """Merge the readings of one CLI process into the state file. A write that cannot be made is skipped: the
    next reading repairs the state."""
    path = state_path()
    if path is None or not windows:
        return
    _write(path, merge(load(path), windows))


def reset_from_text(text: str, now: float) -> float | None:
    """The reset time that the CLI's limit text names, as the next such time after `now`, or None."""
    m = RESET_TEXT.search(text or "")
    if not m:
        return None
    try:
        zone = timezone.utc if m["zone"].strip().upper() == "UTC" else ZoneInfo(m["zone"].strip())
        hour = int(m["hour"]) % 12 + (12 if m["half"].lower() == "pm" else 0)
        local = datetime.fromtimestamp(now, zone).replace(hour=hour, minute=int(m["minute"] or 0), second=0,
                                                          microsecond=0)
        if m["month"]:
            month = datetime.strptime(m["month"][:3].title(), "%b").month
            local = local.replace(month=month, day=int(m["day"]))
            if local.timestamp() < now - 86400:
                local = local.replace(year=local.year + 1)
        elif local.timestamp() <= now:
            local += timedelta(days=1)
    except (KeyError, ValueError):
        return None
    return local.timestamp()


def reset_of_limit(windows: dict[str, dict], text: str, now: float) -> float | None:
    """The reset time of the limit that a call reached: the latest-resetting full or stopped window of its
    readings and the state file, else the time in its text, else None."""
    path = state_path()
    known = merge(load(path), windows) if path is not None else merge({}, windows)
    until = closed_until(known, now)
    return until if until is not None else reset_from_text(text, now)


def close_until(until: float) -> None:
    """Mark the window that resets at `until` as stopped in the state file, so that no run starts a call before
    then."""
    path = state_path()
    if path is None:
        return
    windows = load(path)
    marked = False
    for w in windows.values():
        if abs(w["resets_at"] - until) <= RESET_MARGIN_SECONDS:
            w["status"], marked = "rejected", True
    if not marked:
        windows["limit_reached"] = {"utilization": 1.0, "status": "rejected", "resets_at": until}
    _write(path, windows)


def _note(text: str) -> None:
    print(f"  plan gate: {text}", file=sys.stderr)


async def wait_until_open() -> float:
    """Wait while the shared state shows a full or stopped window, until it resets; returns the seconds waited."""
    path = state_path()
    if path is None:
        return 0.0
    waited, announced = 0.0, None
    while True:
        until = closed_until(load(path), time.time())
        if until is None:
            return waited
        if until != announced:
            _note(f"the plan limit is reached; calls wait until "
                  f"{time.strftime('%Y-%m-%d %H:%M', time.localtime(until))}")
            announced = until
        step = min(max(until + RESET_MARGIN_SECONDS - time.time(), 1.0), CHECK_SECONDS)
        await asyncio.sleep(step)
        waited += step
