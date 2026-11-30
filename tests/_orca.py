"""The one ORCA-bench task the tests build their data from."""

from __future__ import annotations

#: One task as `scripts/orca_tasks_from_pipeline.py` writes it. The id is
#: deliberately descriptive: nothing an agent sees may carry it.
ORCA_ROW = {
    "id": "d1-x1-cartfailure-on-00-hard_ttd60m_range30m_off+10m",
    "report": "Checkout is failing for some users.",
    "difficulty": "medium",
    "granularity": "hard",
    "section": "exact_range",
    "ttd_minutes": 60,
    "reported_styled": "between 4:28 PM and 5:28 PM today ET",
    "reported_time": "2026-04-19T21:28:00+00:00",
    "current_time": "2026-04-19T21:48:14+00:00",
    "snapshot_name": "20260419T215712Z-abc",
    "root_cause": "cartFailure",
    "event_id": "d1-x1-cartFailure-on",
    "incident_time": "2026-04-19T20:40:00Z",
    "rubric_file": "d1-x1-cartFailure-on.json",
    "symptoms": ["cart errors"],
    "mechanism": "the flag fails the cart",
    "meta": {
        "source": "upstream-pipeline",
        "section": "exact_range",
        "ttd_minutes": 60,
        "snapshot_name": "20260419T215712Z-abc",
    },
}

#: Its answer entry: one fault before the report, one after the stated window.
ORCA_ANSWER = {
    "task_id": ORCA_ROW["id"],
    "events": [
        {
            "event_id": "d1-x1-cartFailure-on",
            "root_cause": "cartFailure",
            "event_time": "2026-04-19T20:40:00+00:00",
        },
        {
            "event_id": "d1-y2-adFailure-on",
            "root_cause": "adFailure",
            "event_time": "2026-04-19T21:40:00+00:00",
        },
    ],
    "current": "2026-04-19T21:48:14+00:00",
}

TEMPLATE = (
    "You are an SRE. The current time is {current}.\n\n"
    "The following issue was reported at {reported}:\n\n{user_facing_issue}\n\n"
    "The source is at `/app/opentelemetry-demo`.\n"
    "Write the report to `/app/report.md`.\n"
)
