"""Tune `bayes_weaken` / `bayes_rule_out` by replaying recorded atomic-tests runs through the real
`bayes` code (no model calls, no spend).

Each run's final state is restored; "none of these" is dropped (configs 60a/60b have none); every
piece starts live; a test counts with reliability 1 if its answer was tiered robust, 0 otherwise
(old runs have no reruns). Rounds are replayed in order, pieces listed in a later round join at its
start, and `bayes_prune` (0.05, arm 60a) is applied after each round. Old runs have no `measures`,
so every test is its own measurement.

Score per run: log of the right answer's final chance (pruned or never reached = log 1e-4).
Train on hb048, recx4, hb041, recsvh; hold out hb028 and hb003. Writes tune_bayes.json.

    .venv/bin/python analysis/contender_explainer/tune_bayes.py
"""
from __future__ import annotations

import copy
import glob
import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from sheldon.methods.sheldon import bayes  # noqa: E402
from sheldon.methods.sheldon import contenders as ct  # noqa: E402
from sheldon.methods.sheldon.state import State  # noqa: E402
from tests.test_contenders import _run  # noqa: E402

GOLD = {"hb048": lambda s: s == "diphenhydramine", "hb028": lambda s: "diabet" in s,
        "recx4bsaa5zoxy3nv": lambda s: "mbnl1" in s, "hb041": lambda s: s == "tomato",
        "recsvhviava5okg19": lambda s: s == "sbs3", "hb003": lambda s: s in ("itgav", "f3")}
TRAIN = {"hb048", "recx4bsaa5zoxy3nv", "hb041", "recsvhviava5okg19"}
HELD = {"hb028", "hb003"}
WEAKEN = (0.2, 0.35, 0.5, 0.7)
RULE_OUT = (0.01, 0.05, 0.1, 0.2)
DEFAULT = (0.35, 0.05)
FLOOR = 1e-4


def recorded() -> list[tuple[str, str, list[dict]]]:
    out = []
    for d in sorted(glob.glob("runs/*bmb-e-atests-*__*")):
        arm = d.split("__")[3].replace("bmb-e-atests-", "")
        if "bayes" in arm:
            continue
        for f in sorted(glob.glob(d + "/traces/*.jsonl")):
            ev = [json.loads(x) for x in open(f)]
            if any(e.get("kind") == "sheldon.final" for e in ev):
                out.append((arm, Path(f).stem, ev))
    return out


def replay(ev: list[dict], task: str, wk: float, wo: float, prune: float) -> dict:
    fin = next(e for e in ev if e.get("kind") == "sheldon.final")
    run = _run("q", expect_grades=True, contender_set=True, atomic_tests=True, contender_update="bayes",
               pick_score="info", contender_none=False, bayes_weaken=wk, bayes_rule_out=wo, bayes_prune=prune)
    st = State.restore(copy.deepcopy(fin))
    st.contenders_on, st.reject_on = True, True
    joined, first = {}, True
    for e in ev:
        if e.get("kind") == "contenders.listed":
            for p in e["added"]:
                joined.setdefault(p, 0 if first else e["round"])
            first = False
    for pid in [p for p, h in st.hypotheses.items() if h.group and h.form == ct.NONE_FORM]:
        del st.hypotheses[pid]
    pieces = {pid: h for pid, h in st.hypotheses.items() if h.group}
    for h in pieces.values():
        h.status, h.reason, h.rejected = "tested", "", []
    hold = {pid: h for pid, h in pieces.items() if joined.get(pid, 0) > 0}
    for pid in hold:
        del st.hypotheses[pid]
    tier = {t.id: (st.observations[t.observation].tier if t.observation in st.observations else "")
            for t in st.atests.values()}
    for t in st.atests.values():
        t.reliability, t.measures = -1.0, ""
    run.state = st
    for r in sorted({int(t.round) for t in st.atests.values()}):
        run.round = r
        for pid, h in list(hold.items()):
            if joined[pid] <= r:
                st.hypotheses[pid] = h
                del hold[pid]
        for t in st.atests.values():
            if int(t.round) == r:
                t.reliability = 1.0 if tier[t.id] == "robust" else 0.0
        bayes.prune(run)
    gold = [p for p, h in pieces.items() if GOLD[task]((h.subject or "").strip().lower())]
    ch = bayes.chances(run)
    g = sum(ch.get(p, 0.0) for p in gold)
    live = [h.id for h in ct._live(run)]
    rank = 1 + sum(1 for p in live if p not in gold and ch.get(p, 0.0) > g) if g > 0 else None
    return {"listed": bool(gold), "chance": g, "log": math.log(max(g, FLOOR)),
            "pruned": bool(gold) and not any(p in live for p in gold), "rank": rank, "live": len(live)}


def main() -> None:
    runs = [(a, t, ev) for a, t, ev in recorded() if t in GOLD]
    grid = {}
    for wk in WEAKEN:
        for wo in RULE_OUT:
            rows = []
            for arm, task, ev in runs:
                for prune in (0.05, 0.0):
                    x = replay(ev, task, wk, wo, prune)
                    if x["listed"]:
                        rows.append({"arm": arm, "task": task, "prune": prune, **x})
            grid[(wk, wo)] = rows

    def summ(rows: list[dict], tasks: set[str], prune: float) -> dict:
        sel = [r for r in rows if r["task"] in tasks and r["prune"] == prune]
        return {"n": len(sel), "mean_log": round(sum(r["log"] for r in sel) / max(len(sel), 1), 3),
                "pruned": sum(r["pruned"] for r in sel),
                "top1": sum(1 for r in sel if r["rank"] == 1),
                "mean_chance": round(sum(r["chance"] for r in sel) / max(len(sel), 1), 3)}

    table = []
    for (wk, wo), rows in grid.items():
        table.append({"weaken": wk, "rule_out": wo,
                      "train_prune": summ(rows, TRAIN, 0.05), "train_rank": summ(rows, TRAIN, 0.0),
                      "held_prune": summ(rows, HELD, 0.05), "held_rank": summ(rows, HELD, 0.0)})
    best = max(table, key=lambda r: (r["train_prune"]["mean_log"], r["train_rank"]["mean_log"]))
    default = next(r for r in table if (r["weaken"], r["rule_out"]) == DEFAULT)
    keep = best["held_prune"]["mean_log"] >= default["held_prune"]["mean_log"]
    chosen = best if keep else default
    print(f"{len(runs)} recorded runs; right answer listed in "
          f"{len([r for r in grid[DEFAULT] if r['prune'] == 0.05])}")
    print(f"{'weaken':>6} {'out':>5} | train prune: log  lost top1 | train rank: log top1 | held prune: log lost top1"
          " | held rank: log top1")
    for r in table:
        tp, tr, hp, hr = r["train_prune"], r["train_rank"], r["held_prune"], r["held_rank"]
        mark = " <- best on train" if r is best else (" <- default" if r is default else "")
        print(f"{r['weaken']:>6} {r['rule_out']:>5} | {tp['mean_log']:>8} {tp['pruned']:>4} {tp['top1']:>4} |"
              f" {tr['mean_log']:>8} {tr['top1']:>4} | {hp['mean_log']:>8} {hp['pruned']:>4} {hp['top1']:>4} |"
              f" {hr['mean_log']:>8} {hr['top1']:>4}{mark}")
    print(f"chosen: weaken {chosen['weaken']}, rule_out {chosen['rule_out']}"
          f" ({'best on train, held-out no worse than default' if keep else 'default kept: best on train did worse held out'})")
    out = {"table": table, "best_train": [best["weaken"], best["rule_out"]], "default": list(DEFAULT),
           "chosen": [chosen["weaken"], chosen["rule_out"]], "kept_best": keep,
           "runs": [{"arm": r["arm"], "task": r["task"], "prune": r["prune"], "chance": round(r["chance"], 4),
                     "pruned": r["pruned"], "rank": r["rank"], "live": r["live"]}
                    for r in grid[(chosen["weaken"], chosen["rule_out"])]]}
    (Path(__file__).parent / "tune_bayes.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
