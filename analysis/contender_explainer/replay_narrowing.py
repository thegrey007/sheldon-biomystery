"""Replay every recorded Bayes contender run under other narrowing settings (no model calls, no spend).

For each run the final state is restored, every piece starts live (pieces listed in a later round join
at its start), and the recorded tests are replayed round by round: each counted test multiplies a
piece's odds by r * w + (1 - r), tests that measure one quantity count once (geometric mean, as in
`bayes.chances`), and pieces below `prune` x their group's leader are removed after each round.

Settings varied:
- scheme: the numbers for the four levels a piece can take in the row of the answer that came up:
  favoured (named by some rule of the test, kept by this answer), not named, weaken, rule out.
- cap: the judge's limit on how far it may move a row number (none = the judge's asked numbers apply).
  The judge's asked numbers are read from the trace (`rule_judge.verdict`: `clipped` holds asked vs
  applied); under a cap the judge prompt said so, and edits it held back for that reason are not
  recoverable, so "no cap" here is a lower bound on what an uncapped judge would do.
- prune: remove a piece below this fraction of its group's leader (0 = never).
- robust: own (the run's setting), on (only robust results count), off (every tier but artifact).

Fixed: the tests that were written, picked and run (a setting cannot change what the writer wrote).

    .venv/bin/python analysis/contender_explainer/replay_narrowing.py
"""
from __future__ import annotations

import copy
import glob
import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sheldon.methods.sheldon import bayes  # noqa: E402
from sheldon.methods.sheldon import contenders as ct  # noqa: E402
from sheldon.methods.sheldon.state import State  # noqa: E402

GOLD = {"hb048": lambda s: s == "diphenhydramine", "hb028": lambda s: "diabet" in s,
        "recx4bsaa5zoxy3nv": lambda s: "mbnl1" in s, "hb041": lambda s: s == "tomato",
        "recsvhviava5okg19": lambda s: s == "sbs3", "hb003": lambda s: s in ("itgav", "f3")}

#: favoured / not named / weaken / rule out
SCHEMES = {
    "now 1 / 0.7 / 0.05": (1.0, 1.0, 0.7, 0.05),
    "weaken 0.5": (1.0, 1.0, 0.5, 0.05),
    "up 1.25": (1.25, 1.0, 0.7, 0.05),
    "up 1.5": (1.5, 1.0, 0.7, 0.05),
    "up 1.25, weaken 0.5": (1.25, 1.0, 0.5, 0.05),
    "up 1.5, weaken 0.5": (1.5, 1.0, 0.5, 0.05),
    "two values 1 / 0.5": (1.0, 1.0, 0.5, 0.5),
    "two values 1 / 0.7": (1.0, 1.0, 0.7, 0.7),
    "rule out 0.2": (1.0, 1.0, 0.7, 0.2),
    "rule out 0.3": (1.0, 1.0, 0.7, 0.3),
    "up 1.25, rule out 0.3": (1.25, 1.0, 0.7, 0.3),
    "up 1.5, rule out 0.3": (1.5, 1.0, 0.7, 0.3),
    "weaken 0.5, rule out 0.3": (1.0, 1.0, 0.5, 0.3),
}
CAPS = (None, 0.1, 0.25, 0.5)
PRUNES = (0.0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.5)
ROBUST = ("own", "on", "off")
F, N, W, O = range(4)  # noqa: E741 (favoured, not named, weaken, rule out)


def level(v: float, named: bool) -> int:
    return O if v < 0.3 else W if v < 0.95 else (F if named else N)


def arm_of(tag: str) -> str:
    return tag.replace("bmb-e-", "")


def load() -> list[dict]:
    out = []
    for d in sorted(glob.glob(str(ROOT / "runs/biomysterybench__sheldon__full__bmb-e-*"))):
        cfg = json.loads(Path(d, "config.json").read_text())["config"]
        params = cfg.get("method_params") or cfg.get("params") or {}
        if params.get("contender_update") != "bayes":
            continue
        judged = params.get("rule_judge") == "row" and params.get("bayes_score") == "row"
        for f in sorted(glob.glob(d + "/traces/*.jsonl")):
            task = Path(f).stem
            if "." in task or task not in GOLD:
                continue
            ev = [json.loads(x) for x in open(f)]
            fins = [e for e in ev if e.get("kind") == "sheldon.final"]
            if not fins or not any(e.get("kind") == "round.done" for e in ev):
                continue
            out.append({"run": Path(d).name, "arm": arm_of(Path(d).name.split("__")[3]), "task": task,
                        "params": params, "judged": judged, "ev": ev, "final": fins[-1]})
    return out


class Replay:
    """One recorded task-run, ready to replay under any setting."""

    def __init__(self, rec: dict) -> None:
        self.rec, p = rec, rec["params"]
        st = State.restore(copy.deepcopy(rec["final"]))
        st.contenders_on = True
        for pid in [k for k, h in st.hypotheses.items() if h.group and h.form == ct.NONE_FORM]:
            del st.hypotheses[pid]
        self.state = st
        self.run = SimpleNamespace(state=st, param=lambda k, d=None: p.get(k, d), round=0)
        self.pieces = {k: h for k, h in st.hypotheses.items() if h.group}
        joined, first = {}, True
        for e in rec["ev"]:
            if e.get("kind") == "contenders.listed":
                for x in e.get("added", []):
                    joined.setdefault(x, 0 if first else e.get("round", 0))
                first = False
        self.joined = {k: joined.get(k, 0) for k in self.pieces}
        self.gold = [k for k, h in self.pieces.items() if GOLD[rec["task"]]((h.subject or "").strip().lower())]
        self.gold_group = self.pieces[self.gold[0]].group if self.gold else None
        rel = {e["test"]: e for e in rec["ev"] if e.get("kind") == "bayes.reliability"}
        verdicts = {e["test"]: e for e in rec["ev"] if e.get("kind") == "rule_judge.verdict"}
        self.tests = [t for t in st.atests.values() if t.status == "done" and t.fired and len(t.rules) >= 2
                      and any(r["id"] == t.fired for r in t.rules)]
        self.rounds = sorted({int(t.round) for t in st.atests.values()} | {1})
        self.r = {}
        for t in self.tests:
            e = rel.get(t.id)
            tier = e["tier"] if e else ""
            if e and e.get("reruns"):
                raw = 0.0 if tier == "artifact" else bayes.reliability_of(e["agree"] / e["reruns"], e["outcomes"])
            else:
                raw = max(t.reliability, 0.0)
            own = max(t.reliability, 0.0)
            self.r[t.id] = {"own": own, "off": raw, "on": raw if tier == "robust" else 0.0}
        # each test's row as levels: the writer's, and the judge's asked row (None = kept the writer's)
        self.writer, self.asked, self.neutral = {}, {}, set()
        for t in self.tests:
            rule = next(r for r in t.rules if r["id"] == t.fired)
            named = {x for r in t.rules for x in list(r.get("rule_out", [])) + list(r.get("weaken", []))}
            self.writer[t.id] = {k: (O if k in rule["rule_out"] else W if k in rule["weaken"]
                                     else F if k in named else N) for k in self.pieces}
            v = verdicts.get(t.id)
            if not rec["judged"] or not v or not v.get("applied"):
                continue
            if v.get("neutral") and v.get("verdict") == "neutral":
                self.neutral.add(t.id)
                continue
            row = dict(v.get("row") or {})
            for k, (want, _) in (v.get("clipped") or {}).items():
                row[k] = want
            if set(round(x, 6) for x in row.values()) == {1.0}:
                self.neutral.add(t.id)
                continue
            self.asked[t.id] = {k: level(x, k in named or x < 0.95) for k, x in row.items()}
        self.clusters_cache: dict = {}

    def weight(self, t, k: str, scheme, cap) -> float:
        if t.id in self.neutral:
            return 1.0
        given = scheme[self.writer[t.id].get(k, N)]
        asked = self.asked.get(t.id)
        if asked is None:
            return given
        w = scheme[asked.get(k, self.writer[t.id].get(k, N))]
        if cap is not None:
            w = min(max(w, given * (1 - cap)), given * (1 + cap))
        return min(w, max(scheme))

    def chances(self, upto: int, scheme, cap, robust) -> dict[str, float]:
        tests = [t for t in self.tests if int(t.round) <= upto and self.r[t.id][robust] > 0]
        key = (upto, robust)
        if key not in self.clusters_cache:
            for t in self.tests:
                t.reliability = self.r[t.id][robust]
            self.clusters_cache[key] = bayes._clusters(self.run, tests)
        out = {}
        for g in self.state.groups:
            live = [h.id for h in self.state.live_pieces(g)]
            if not live:
                continue
            logp = dict.fromkeys(live, 0.0)
            for members in self.clusters_cache[key]:
                for k in live:
                    logp[k] += sum(math.log(self.r[t.id][robust] * self.weight(t, k, scheme, cap)
                                            + 1 - self.r[t.id][robust]) for t in members) / len(members)
            top = max(logp.values())
            e = {k: math.exp(v - top) for k, v in logp.items()}
            tot = sum(e.values())
            out |= {k: v / tot for k, v in e.items()}
        return out

    def play(self, scheme, cap, prune, robust) -> dict:
        for k, h in self.pieces.items():
            h.status = "shelved" if self.joined[k] > 1 else "tested"
        first_lost, ch = None, {}
        for r in self.rounds:
            for k, h in self.pieces.items():
                if 1 < self.joined[k] <= r and h.status == "shelved" and not getattr(h, "_pruned", False):
                    h.status = "tested"
            ch = self.chances(r, scheme, cap, robust)
            if prune > 0:
                for g in self.state.groups:
                    live = self.state.live_pieces(g)
                    if not live:
                        continue
                    lead = max(live, key=lambda h: ch.get(h.id, 0.0))
                    top = ch.get(lead.id, 0.0)
                    for h in live:
                        if h is not lead and ch.get(h.id, 0.0) < prune * top:
                            h.status, h._pruned = "shelved", True
                            if h.id in self.gold and first_lost is None:
                                first_lost = r
                ch = self.chances(r, scheme, cap, robust)
        for h in self.pieces.values():
            h._pruned = False
        g = self.gold_group
        live = [h.id for h in self.state.live_pieces(g)] if g else []
        start = [k for k, h in self.pieces.items() if h.group == g]
        gold_ch = sum(ch.get(k, 0.0) for k in self.gold if k in live)
        lost = bool(self.gold) and not any(k in live for k in self.gold)
        rank = None if lost or not self.gold else 1 + sum(1 for k in live if k not in self.gold and ch[k] >= gold_ch - 1e-12)  # ties count against
        top = max((ch[k] for k in live), default=0.0)
        return {"listed": bool(self.gold), "start": len(start), "live": len(live), "lost": lost,
                "lost_round": first_lost, "rank": rank, "chance": round(gold_ch, 4),
                "lead_x": round(top * len(live), 2) if live else None}


def main() -> None:
    recs = load()
    reps = [Replay(r) for r in recs]
    reps = [x for x in reps if x.gold]
    print(f"{len(recs)} task-runs, right answer listed in {len(reps)}")
    rows = []
    for name, scheme in SCHEMES.items():
        for cap in CAPS:
            for prune in PRUNES:
                for robust in ROBUST:
                    runs = []
                    for x in reps:
                        res = x.play(scheme, cap, prune, robust)
                        runs.append({"run": x.rec["run"], "arm": x.rec["arm"], "task": x.rec["task"],
                                     "judged": x.rec["judged"], **res})
                    n = len(runs)
                    rows.append({
                        "scheme": name, "cap": cap, "prune": prune, "robust": robust,
                        "lost": sum(r["lost"] for r in runs),
                        "lost_judged": sum(r["lost"] for r in runs if r["judged"]),
                        "pool_left": round(sum(r["live"] / r["start"] for r in runs) / n, 3),
                        "live_mean": round(sum(r["live"] for r in runs) / n, 1),
                        "top1": sum(1 for r in runs if r["rank"] == 1),
                        "top3": sum(1 for r in runs if r["rank"] is not None and r["rank"] <= 3),
                        "chance_mean": round(sum(r["chance"] for r in runs) / n, 4),
                        "runs": runs})
    # check: each run replayed under its own settings, against what the run recorded
    check = []
    for x in reps:
        p = x.rec["params"]
        res = x.play(SCHEMES["now 1 / 0.7 / 0.05"], p.get("judge_cap"), float(p.get("bayes_prune", 0) or 0), "own")
        fin = State.restore(copy.deepcopy(x.rec["final"]))
        g = x.gold_group
        rec_live = [h.id for h in fin.live_pieces(g) if h.form != ct.NONE_FORM]
        check.append({"run": x.rec["run"], "task": x.rec["task"], "replay_live": res["live"],
                      "recorded_live": len(rec_live), "replay_lost": res["lost"],
                      "recorded_lost": not any(k in rec_live for k in x.gold)})
    out = {"n_runs": len(reps), "schemes": SCHEMES, "caps": CAPS, "prunes": PRUNES, "rows": rows, "check": check}
    (Path(__file__).parent / "replay_narrowing.json").write_text(json.dumps(out, indent=1))
    bad = [c for c in check if c["replay_live"] != c["recorded_live"] or c["replay_lost"] != c["recorded_lost"]]
    print(f"own-setting check: {len(check) - len(bad)}/{len(check)} match the recorded live count and loss")
    for c in bad:
        print("  ", c)


if __name__ == "__main__":
    main()
