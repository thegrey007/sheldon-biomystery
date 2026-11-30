#!/usr/bin/env python3
"""Turn upstream's pipeline output into a task split and its answer key.

Reads ``<pipeline>/task_specs/<id>.json`` and ``<pipeline>/answers/<id>.json``,
as ``generate_task_specs.py`` and ``generate_answers.py`` write them, and
emits two files:

    <out>/<split>.jsonl          one row per task -- what the agent is given,
                                 plus the gold under keys the loader routes
                                 into Task.answer
    <out>/answers.<split>.json   task id -> the graded answer set, the quiet
                                 window, and the plausibility audit trail;
                                 read at scoring time and nowhere else

The row keeps upstream's public difficulty label, not the question
granularity: upstream's ``easy`` is Easy, ``hard`` is Medium, ``universal``
is Hard, and ``medium`` granularity is a tier the leaderboard drops (kept
here, labelled ``dropped``). ``sampled_tasks.json``'s ``difficulty`` field is
the raw granularity, not this label.

Nothing gold goes into ``meta``: ``Task.blind()`` keeps it, and any stage
can read it. The incident time, the flag, the event id, the rubric file and
the quiet window are gold; the styled report time, the current time, the
section, the TTD and the snapshot name are what upstream's own instruction
and environment already give away, and are not.

    scripts/orca_tasks_from_pipeline.py --pipeline data/orca-bench/pipeline-sampled \
        --split published --only data/orca-bench/sampled_tasks.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

PUBLIC_DIFFICULTY = {"easy": "easy", "hard": "medium", "universal": "hard", "medium": "dropped"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pipeline", required=True, type=Path, help="upstream's output_dir")
    ap.add_argument("--rubrics", type=Path, default=None,
                    help="rubric directory; default <pipeline>/json")
    ap.add_argument("--out", type=Path, default=Path("data/orca-bench"))
    ap.add_argument("--split", default="published")
    ap.add_argument("--only", type=Path, default=None,
                    help="a JSON object or list of task ids to keep (e.g. sampled_tasks.json)")
    ap.add_argument("--source", default="upstream-pipeline")
    args = ap.parse_args()

    specs_dir = args.pipeline / "task_specs"
    answers_dir = args.pipeline / "answers"
    rubrics_dir = args.rubrics or (args.pipeline / "json")
    keep: set[str] | None = None
    if args.only:
        only = json.loads(args.only.read_text())
        keep = set(only if isinstance(only, list) else only.keys())

    rows: list[dict] = []
    answers: dict[str, dict] = {}
    skipped: list[str] = []
    for spec_path in sorted(specs_dir.glob("*.json")):
        spec = json.loads(spec_path.read_text())
        tid = spec["task_id"]
        if keep is not None and tid not in keep:
            continue
        ans_path = answers_dir / f"{tid}.json"
        if not ans_path.is_file():
            skipped.append(f"{tid}: no answer")
            continue
        ans = json.loads(ans_path.read_text())
        rubric_file = f"{spec['event_id']}.json" if spec.get("event_id") else ""
        rubric = json.loads((rubrics_dir / rubric_file).read_text()) if rubric_file and (rubrics_dir / rubric_file).is_file() else {}
        rows.append({
            "id": tid,
            "report": spec.get("user_facing_issue") or "",
            "difficulty": PUBLIC_DIFFICULTY.get(spec.get("granularity") or "", ""),
            "granularity": spec.get("granularity"),
            "section": spec["section"],
            "phrasing": spec.get("phrasing"),
            "ttd_minutes": spec["ttd_minutes"],
            "offset_minutes": spec.get("offset_minutes"),
            "reported_styled": spec["reported_styled"],
            "reported_time": spec.get("reported_dt"),
            "current_time": spec["current_dt"],
            "snapshot_name": spec.get("snapshot_name"),
            "no_incident": bool(spec.get("no_incident")),
            # gold -- routed into Task.answer by the loader, never into meta
            "root_cause": spec.get("flag") or "",
            "event_id": spec.get("event_id") or "",
            "incident_time": spec["incident_dt"],
            "rubric_file": rubric_file,
            "symptoms": rubric.get("symptoms") or [],
            "mechanism": (rubric.get("mechanism") or "")[:2000],
            "meta": {"source": args.source, "section": spec["section"],
                     "ttd_minutes": spec["ttd_minutes"], "snapshot_name": spec.get("snapshot_name")},
        })
        answers[tid] = {
            "task_id": tid,
            "events": ans.get("events") or [],
            "current": spec["current_dt"],
            "quiet_window_start": spec.get("quiet_window_start"),
            "quiet_window_end": spec.get("quiet_window_end"),
            "no_incident": bool(spec.get("no_incident")),
            "authored": spec.get("event_id"),
            "candidates": ans.get("candidate_events") or [],
            "model": ans.get("model"), "effort": ans.get("effort"),
            "source": args.source,
        }

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / f"{args.split}.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    (args.out / f"answers.{args.split}.json").write_text(json.dumps(answers, indent=1))
    from collections import Counter
    print(f"{len(rows)} tasks -> {args.out / (args.split + '.jsonl')}")
    print("  difficulty:", dict(Counter(r['difficulty'] for r in rows)))
    print("  section   :", dict(Counter(r['section'] for r in rows)))
    print("  graded rubrics/task:", dict(sorted(Counter(len(a['events']) for a in answers.values()).items())))
    for s in skipped:
        print("  skipped", s)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
