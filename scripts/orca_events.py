#!/usr/bin/env python3
"""Reconstruct upstream's ``data/events/<id>.json`` from what it does ship.

Upstream's task pipeline (``generate_task_specs.py``) reads one JSON per
schedule event with a ``wall_clock_utc``: the moment the flag actually fired
while the six-day schedule ran. The snapshot image does not include those
files, but the two things that determine them do. Every ``on`` event that
has a rubric carries its real fire time as ``incident_time``; every event,
``on`` or ``off``, has its scheduled ``day`` and ``time`` (America/New_York),
and day 1 is 2026-04-19 -- read off the rubrics, not assumed: all 42 rubric
times land within minutes of their scheduled slot on that calendar.

So: a rubric's ``incident_time`` where one exists, else the scheduled slot.
The drift between the two is a few minutes, and for ``off`` events, which
only bound the answer window and the flag intervals, that is well inside
the hour-scale tolerances those windows use.

    scripts/orca_events.py --schedule <schedule.json> --rubrics <dir> --out <events dir>
"""
from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

LOCAL_TZ = ZoneInfo("America/New_York")


def day_one(schedule_events: list[dict], rubrics: dict[str, dict]) -> datetime:
    """The local date of schedule day 1, inferred from the rubrics' fire times."""
    dates = set()
    for ev in schedule_events:
        r = rubrics.get(ev["id"])
        if not r:
            continue
        fired = datetime.fromisoformat(r["incident_time"]).astimezone(LOCAL_TZ)
        dates.add(fired.date() - timedelta(days=ev["day"] - 1))
    if len(dates) != 1:
        raise SystemExit(f"rubrics disagree on day 1: {sorted(map(str, dates))}")
    d = dates.pop()
    return datetime(d.year, d.month, d.day, tzinfo=LOCAL_TZ)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--schedule", required=True, type=Path)
    ap.add_argument("--rubrics", required=True, type=Path, help="upstream share-2w/json")
    ap.add_argument("--out", required=True, type=Path, help="the events/ directory to write")
    args = ap.parse_args()

    schedule = json.loads(args.schedule.read_text())["schedule"]
    rubrics = {p.stem: json.loads(p.read_text()) for p in args.rubrics.glob("*.json")}
    base = day_one(schedule, rubrics)
    args.out.mkdir(parents=True, exist_ok=True)

    from_rubric = 0
    for ev in schedule:
        r = rubrics.get(ev["id"])
        if r:
            when = datetime.fromisoformat(r["incident_time"]).astimezone(UTC)
            from_rubric += 1
        else:
            hh, mm = map(int, ev["time"].split(":"))
            local = base + timedelta(days=ev["day"] - 1, hours=hh, minutes=mm)
            when = local.astimezone(UTC)
        (args.out / f"{ev['id']}.json").write_text(json.dumps({
            "id": ev["id"], "category": ev.get("category", ""),
            "description": ev.get("description", ""), "day": ev["day"], "time": ev["time"],
            "action": ev.get("action", "set"), "flag": ev["flag"], "value": ev["value"],
            "wall_clock_utc": when.isoformat(),
            "source": "rubric incident_time" if r else "schedule slot",
        }, indent=2))
    print(f"day 1 = {base.date()} ({base.strftime('%A')}); {len(schedule)} events written, "
          f"{from_rubric} from rubric fire times, {len(schedule) - from_rubric} from schedule slots")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
