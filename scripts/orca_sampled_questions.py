#!/usr/bin/env python3
"""Turn upstream's published ``sampled_tasks.json`` into question bundles.

The 1,079 ORCA-bench tasks live behind the Harbor Hub, but upstream's repo
publishes 50 of them in the clear -- ``sampled_tasks.json`` -- each with the
exact user-facing issue the leaderboard agents were given, its styled report
time, section, TTD and rubric count. Those 50 are the only tasks we can run
that are *identical* to what the paper scored.

Upstream's pipeline generates complaints with an LLM and then derives every
task from the question bundles that step writes. This script writes bundles
of the same shape -- one file per schedule event, ``{schedule}-{event}-{model}
-{effort}.json``, holding the published questions for that event under their
published ids -- so ``generate_task_specs.py``, ``generate_answers.py`` and
``build_harbor_tasks.py`` run on them unmodified. The spec generator adds the
``universal`` question itself, and with one question per granularity its
sampling has nothing to choose, so the task ids it emits are the published
ones.

    scripts/orca_sampled_questions.py --sampled sampled_tasks.json \
        --schedule <schedule.json> --rubrics <share-2w/json> --out <output_dir> \
        --model gpt-5.4 --effort high
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from slugify import slugify  # the same slugify upstream builds task ids with

KEY = re.compile(r"^(?P<event>.+?)-(?P<q>\d\d|univ\d\d)-(?P<gran>easy|medium|hard|universal)_(?P<suffix>.+)$")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sampled", required=True, type=Path)
    ap.add_argument("--schedule", required=True, type=Path)
    ap.add_argument("--rubrics", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path, help="upstream's output_dir")
    ap.add_argument("--model", default="gpt-5.4")
    ap.add_argument("--effort", default="high")
    args = ap.parse_args()

    sampled = json.loads(args.sampled.read_text())
    schedule = json.loads(args.schedule.read_text())["schedule"]
    # Task ids embed slugify(event id): "d3-d2dep-paymentFailure-10%" becomes
    # "d3-d2dep-paymentfailure-10". Match the published keys the same way, or
    # every severity variant of a flag looks like it has no event and no rubric.
    by_slug = {slugify(e["id"]): e for e in schedule}
    rubric_slugs = {slugify(p.stem) for p in args.rubrics.glob("*.json")}

    # event id (real case) -> {qid: (question, granularity)}
    per_event: dict[str, dict[str, tuple[str, str]]] = {}
    skipped: list[str] = []
    for key, row in sampled.items():
        m = KEY.match(key)
        if not m:
            skipped.append(f"{key}: unparseable")
            continue
        ev = by_slug.get(m["event"])
        if ev is None:
            skipped.append(f"{key}: no schedule event")
            continue
        if slugify(ev["id"]) not in rubric_slugs:
            skipped.append(f"{key}: no public rubric for {ev['id']}")
            continue
        per_event.setdefault(ev["id"], {})
        if m["gran"] == "universal":
            continue  # the spec generator appends this one itself, as univ00
        qid = f"{ev['id']}-{m['q']}-{m['gran']}"
        per_event[ev["id"]][qid] = (row["user_facing_issue"], m["gran"])

    # The spec generator attaches the universal question to every event it
    # loaded a question for, and loads nothing from an empty bundle. An event
    # the published set reaches only through its universal task therefore
    # needs one placeholder at a kept granularity. Its id cannot collide with
    # a published one, and every task it spawns is filtered out downstream.
    for eid, qs in per_event.items():
        if not qs:
            qs[f"{eid}-99-hard"] = ("users are reporting site issues", "hard")

    qdir = args.out / "questions"
    qdir.mkdir(parents=True, exist_ok=True)
    for eid, qs in sorted(per_event.items()):
        ev = by_slug[slugify(eid)]
        bundle = {
            "event": ev, "answer": ev["flag"], "model": args.model, "effort": args.effort,
            "prompt": "", "response": "", "reasoning_summary": [],
            "source": "upstream sampled_tasks.json, verbatim",
            "questions": [{"id": qid, "question": q, "granularity": g}
                          for qid, (q, g) in sorted(qs.items())],
        }
        (qdir / f"{args.schedule.stem}-{eid}-{args.model}-{args.effort}.json").write_text(
            json.dumps(bundle, indent=2))
    n_q = sum(len(v) for v in per_event.values())
    print(f"{len(per_event)} events, {n_q} published questions written to {qdir}")
    for s in skipped:
        print(f"  skipped {s}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
