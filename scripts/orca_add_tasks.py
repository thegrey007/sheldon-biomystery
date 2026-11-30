#!/usr/bin/env python3
"""Copy named tasks from one ORCA-bench split into another.

A task list can draw on more than one source -- some of upstream's published
tasks and some from the Harbor Hub -- but a run reads one split. This copies
the named rows of ``<from>.jsonl`` and their entries in ``answers.<from>.json``
into ``<into>.jsonl`` and ``answers.<into>.json``, unchanged. A task already
in the target is left alone, so the step can be repeated.

Each copied task's graded events need a rubric where the target split's runs
look for one (``benchmark_opts.rubrics_dir``); pass that directory as
``--rubrics`` and the step refuses a task whose rubric is missing there.

    scripts/orca_add_tasks.py --data data/orca-bench --from hub --into published \
        --ids <id>,<id> --rubrics data/orca-bench/upstream/share-2w/json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", type=Path, default=Path("data/orca-bench"))
    ap.add_argument("--from", dest="src", required=True, help="split to copy from")
    ap.add_argument("--into", dest="dst", required=True, help="split to copy into")
    ap.add_argument("--ids", required=True, help="comma-separated task ids")
    ap.add_argument("--rubrics", type=Path, default=None,
                    help="the target split's rubric directory, to check coverage")
    args = ap.parse_args()

    wanted = [t.strip() for t in args.ids.split(",") if t.strip()]
    src_rows = {}
    for line in (args.data / f"{args.src}.jsonl").read_text().splitlines():
        if line.strip():
            row = json.loads(line)
            src_rows[str(row["id"])] = row
    src_answers = json.loads((args.data / f"answers.{args.src}.json").read_text())
    dst_path = args.data / f"{args.dst}.jsonl"
    dst_answers_path = args.data / f"answers.{args.dst}.json"
    dst_text = dst_path.read_text()
    dst_ids = {str(json.loads(line)["id"]) for line in dst_text.splitlines() if line.strip()}
    dst_answers = json.loads(dst_answers_path.read_text())

    problems = [f"{t}: not in {args.src}.jsonl" for t in wanted if t not in src_rows]
    problems += [f"{t}: no entry in answers.{args.src}.json" for t in wanted
                 if t in src_rows and t not in src_answers]
    if args.rubrics:
        for t in wanted:
            for event in (src_answers.get(t) or {}).get("events") or []:
                if not (args.rubrics / f"{event['event_id']}.json").is_file():
                    problems.append(f"{t}: no rubric for {event['event_id']} in {args.rubrics}")
    if problems:
        raise SystemExit("\n".join(problems))

    added = [t for t in wanted if t not in dst_ids]
    if added:
        if dst_text and not dst_text.endswith("\n"):
            dst_text += "\n"
        dst_text += "".join(json.dumps(src_rows[t], ensure_ascii=False) + "\n" for t in added)
        dst_path.write_text(dst_text)
    for t in wanted:
        dst_answers.setdefault(t, src_answers[t])
    dst_answers_path.write_text(json.dumps(dst_answers, indent=1))
    print(f"{len(added)} task(s) added to {dst_path}; "
          f"{len(wanted) - len(added)} already there")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
