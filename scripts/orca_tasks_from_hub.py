#!/usr/bin/env python3
"""Turn a downloaded Harbor dataset of ORCA-bench tasks into a task split.

    harbor datasets download orca-bench/orca-bench@<ref> -o data/orca-bench/hub
    scripts/orca_tasks_from_hub.py --hub data/orca-bench/hub/orca-bench --split hub

Each task package holds ``task.toml`` (``[metadata]``: the complaint, the
styled report phrase, the current time, section, TTD, the public difficulty
label, the graded events), ``tests/expected.json``, ``tests/rubrics/*.json``
(one rubric per graded event -- the hub ships rubrics the public
``share-2w`` set does not), ``instruction.md`` fully rendered, and an
``environment/Dockerfile`` whose ``SNAPSHOT_NAME`` binds the telemetry.

The task id is the hub's package hash. The hub's own qid names the flag
(``d1-i2-adFailure-on-01-hard``) and so is gold, kept in the answer. The
rendered instruction is carried on the row and used verbatim, with only the
container paths rewritten, so the agent reads exactly what the leaderboard
agents read.

Writes ``<out>/<split>.jsonl``, ``<out>/answers.<split>.json`` and collects
every rubric into ``<out>/<split>-rubrics/`` for the verifier.
"""
from __future__ import annotations

import argparse
import json
import re
import tomllib
from collections import Counter
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hub", required=True, type=Path, help="directory of task packages")
    ap.add_argument("--out", type=Path, default=Path("data/orca-bench"))
    ap.add_argument("--split", default="hub")
    ap.add_argument("--snapshots", type=Path, default=None,
                    help="local Prometheus snapshots dir, to report tasks whose snapshot is missing")
    args = ap.parse_args()

    rubrics_out = args.out / f"{args.split}-rubrics"
    rubrics_out.mkdir(parents=True, exist_ok=True)
    have_snaps = set(p.name for p in args.snapshots.iterdir()) if args.snapshots else None

    rows, answers, problems = [], {}, []
    for pkg in sorted(p for p in args.hub.iterdir() if (p / "task.toml").is_file()):
        meta = tomllib.loads((pkg / "task.toml").read_text())["metadata"]
        expected = json.loads((pkg / "tests" / "expected.json").read_text())
        m = re.search(r"SNAPSHOT_NAME=(\S+)", (pkg / "environment" / "Dockerfile").read_text())
        snapshot = m.group(1) if m else None
        if have_snaps is not None and snapshot and snapshot not in have_snaps:
            problems.append(f"{pkg.name}: snapshot {snapshot} not present locally")
        events = expected.get("events") or []
        for rp in sorted((pkg / "tests" / "rubrics").glob("*.json")):
            dst = rubrics_out / rp.name
            if dst.exists() and dst.read_bytes() != rp.read_bytes():
                problems.append(f"{pkg.name}: rubric {rp.name} differs from an earlier copy")
            elif not dst.exists():
                dst.write_bytes(rp.read_bytes())
        qid = str(meta.get("qid") or "")
        event_id = events[0]["event_id"] if events else re.sub(r"-\d\d-(easy|medium|hard)$|-univ\d\d-universal$", "", qid)
        rubric = {}
        rf = pkg / "tests" / "rubrics" / f"{event_id}.json"
        if rf.is_file():
            rubric = json.loads(rf.read_text())
        rows.append({
            "id": pkg.name,
            "report": meta.get("user_facing_issue", ""),
            "difficulty": meta.get("difficulty") or "",
            "granularity": meta.get("granularity"),
            "section": meta.get("section"),
            "phrasing": meta.get("phrasing"),
            "ttd_minutes": int(meta.get("ttd_minutes") or 0),
            "offset_minutes": meta.get("offset_minutes"),
            "reported_styled": meta.get("reported_styled"),
            "reported_time": meta.get("reported"),
            "current_time": meta.get("current"),
            "snapshot_name": snapshot,
            "instruction": (pkg / "instruction.md").read_text(),
            # gold
            "root_cause": meta.get("flag") or "",
            "event_id": event_id,
            "qid": qid,
            "incident_time": meta.get("incident_time") or "",
            "rubric_file": f"{event_id}.json" if event_id else "",
            "symptoms": rubric.get("symptoms") or [],
            "mechanism": (rubric.get("mechanism") or "")[:2000],
            "meta": {"source": "harbor-hub", "section": meta.get("section"),
                     "ttd_minutes": int(meta.get("ttd_minutes") or 0), "snapshot_name": snapshot},
        })
        answers[pkg.name] = {
            "task_id": pkg.name, "qid": qid,
            "events": events, "current": expected.get("current") or meta.get("current"),
            "quiet_window_start": expected.get("quiet_window_start"),
            "quiet_window_end": expected.get("quiet_window_end"),
            "no_incident": not events, "source": "harbor-hub",
        }

    # The verifier the leaderboard grades with is the one baked into each task
    # package, not the repo's current script; they differ (token ceiling, model
    # naming). It is identical across the dataset -- refuse if it is not.
    import hashlib
    verifiers = {}
    for pkg in args.hub.iterdir():
        v = pkg / "tests" / "check_prediction.py"
        if v.is_file():
            verifiers[hashlib.sha256(v.read_bytes()).hexdigest()] = v
    if len(verifiers) != 1:
        raise SystemExit(f"expected one verifier across the dataset, found {len(verifiers)}")
    vdir = args.out / f"{args.split}-verifier"
    vdir.mkdir(parents=True, exist_ok=True)
    (vdir / "check_prediction.py").write_bytes(next(iter(verifiers.values())).read_bytes())

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / f"{args.split}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    (args.out / f"answers.{args.split}.json").write_text(json.dumps(answers, indent=1))
    print(f"{len(rows)} tasks -> {args.out / (args.split + '.jsonl')}; {len(list(rubrics_out.glob('*.json')))} rubrics -> {rubrics_out}; verifier -> {vdir}")
    print("  difficulty:", dict(Counter(r["difficulty"] for r in rows)))
    print("  section   :", dict(Counter(r["section"] for r in rows)))
    print("  ttd       :", dict(sorted(Counter(r["ttd_minutes"] for r in rows).items())))
    print("  graded rubrics/task:", dict(sorted(Counter(len(a["events"]) for a in answers.values()).items())))
    print("  distinct snapshots:", len({r["snapshot_name"] for r in rows}))
    for p in problems[:15]:
        print("  !", p)
    if len(problems) > 15:
        print(f"  ! ... {len(problems) - 15} more")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
