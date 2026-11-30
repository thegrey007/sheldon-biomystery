#!/usr/bin/env python3
"""Re-aggregate an ORCA run graded under `gold_window: upstream` as
`gold_window: stated` would have graded it, without calling the judge.

The verifier's per-rubric verdicts in scores.jsonl are per gold event, in the
answer file's order, so a gold rule that only *drops* events can be applied
after the fact: RCA accuracy becomes "every kept rubric's feature_flag_match",
the reward the mean of the kept rubrics' 0-3 scores over 3. A task left with
no gold is reported separately rather than counted. Both rules are printed
side by side, per difficulty label.

    scripts/orca_regrade_window.py [--split published] <run dir> [<run dir> ...]
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sheldon.benchmarks.orca_bench import LOCAL_TZ, stated_window_end  # noqa: E402
from sheldon.core.io import data_root  # noqa: E402

LABELS = {"easy": "Easy", "medium": "Medium", "hard": "Hard"}


def regrade(run: Path, rows: dict, answers: dict) -> None:
    old: Counter = Counter()
    new: Counter = Counter()
    n: Counter = Counter()
    dropped = 0
    empty: list[str] = []
    rew_old: dict[str, list[float]] = defaultdict(list)
    rew_new: dict[str, list[float]] = defaultdict(list)
    for line in (run / "scores.jsonl").read_text().splitlines():
        s = json.loads(line)
        t = s["task_id"]
        row = rows[t]
        rub = s["detail"]["nested"]["rubrics"]
        ev = answers[t]["events"]
        if len(rub) != len(ev):
            raise SystemExit(
                f"{t}: {len(rub)} rubrics vs {len(ev)} gold events -- was this run "
                "graded under gold_window: upstream?")
        end = stated_window_end({"reported_styled": row.get("reported_styled"),
                                 "current_time": row.get("current_time")})
        keep = [r for r, e in zip(rub, ev, strict=True)
                if end is None or datetime.fromisoformat(e["event_time"]).astimezone(LOCAL_TZ) <= end]
        dropped += len(rub) - len(keep)
        d = LABELS.get(row.get("difficulty"), row.get("difficulty"))
        n[d] += 1
        old[d] += all(r["feature_flag_match"] for r in rub)
        rew_old[d].append(sum(r["score"] for r in rub) / (3 * len(rub)) if rub else 0.0)
        if not keep:
            empty.append(t)
            continue
        new[d] += all(r["feature_flag_match"] for r in keep)
        rew_new[d].append(sum(r["score"] for r in keep) / (3 * len(keep)))
    tot = sum(n.values())
    graded = tot - len(empty)
    print(f"== {run.name}: {tot} tasks, {dropped} gold events dropped, "
          f"{len(empty)} task(s) left with no gold: {empty}")
    print(f"   {'label':8} {'n':>3} {'RCA acc upstream':>17} {'RCA acc stated':>15} "
          f"{'reward upstream':>16} {'reward stated':>14}")
    for d in ("Easy", "Medium", "Hard"):
        if n[d]:
            k = max(1, len(rew_new[d]))
            print(f"   {d:8} {n[d]:3} {old[d] / n[d]:17.2f} {new[d] / k:15.2f} "
                  f"{sum(rew_old[d]) / n[d]:16.2f} {sum(rew_new[d]) / k:14.2f}")
    print(f"   {'All':8} {tot:3} {sum(old.values()) / tot:17.2f} {sum(new.values()) / max(1, graded):15.2f} "
          f"{sum(sum(v) for v in rew_old.values()) / tot:16.2f} "
          f"{sum(sum(v) for v in rew_new.values()) / max(1, graded):14.2f}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", default="published")
    ap.add_argument("runs", nargs="+", type=Path)
    args = ap.parse_args()
    root = data_root() / "orca-bench"
    rows = {}
    for line in (root / f"{args.split}.jsonl").read_text().splitlines():
        if line.strip():
            row = json.loads(line)
            rows[row["id"]] = row
    answers = json.loads((root / f"answers.{args.split}.json").read_text())
    for run in args.runs:
        regrade(run, rows, answers)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
