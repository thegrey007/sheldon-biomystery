"""Per-round counts for the arm 3 (contender loop) runs -> rounds.json.

For every task and round: live pieces, claims written, how many pieces each claim speaks about,
the best guaranteed / possible removal, tests run, outcomes, denoise tiers, pieces removed,
observations filed (and how many of them anything ever used), shell commands, spend.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "runs"
P = "biomysterybench__sheldon__full__"
SOURCES = [  # (arm label, run folder, rounds to take from it)
    ("arm 3 · 4 rounds", "bmb-e-contenders__1ac7e5370e", None),
    ("arm 3 · 8 rounds", "bmb-e-contenders-resume__01dba03b96", (5, 99)),  # recx4 rounds 5-8
    ("arm 3 · 8 rounds", "bmb-e-contenders-rest__6b1a04f4b9", None),
    ("arm 3 + fixes · 5 rounds", "bmb-e-contenders-fixed-lost__2d859f0cc7", None),
]
GOLD = {"recx4bsaa5zoxy3nv": "MBNL1", "hb028": "type 2 diabetes", "hb048": "diphenhydramine",
        "hb041": "tomato", "recsvhviava5okg19": "SBS3", "hb003": "ITGAV"}
SHORT = {"recx4bsaa5zoxy3nv": "recx4", "recsvhviava5okg19": "recsvh"}


def side(e: str) -> str:
    e = str(e).lower()
    return "true" if "true" in e else "false" if "false" in e else ""


def firm(e: str) -> bool:
    e = str(e).lower()
    return "likely" not in e and side(e) != ""


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.open()]


def task_rows(arm: str, run: str, task: str, events: list[dict], keep: tuple | None,
              claim_rows: list, start_live: int | None = None) -> list[dict]:
    final = next(e for e in events if e["kind"] == "sheldon.final")
    claims = {c["id"]: c for c in final["claims"]}
    obs = {o["id"]: o for o in final["observations"]}
    hyps = {h["id"]: h for h in final["hypotheses"]} if isinstance(final["hypotheses"], list) \
        else final["hypotheses"]
    claim_obs = {c.get("observation") for c in claims.values() if c.get("observation")}

    # round boundaries from round.done
    ends = {e["round"]: e["t"] for e in events if e["kind"] == "round.done"}
    rounds = sorted(ends)
    live_after = {e["round"]: sum(len(v) for v in e["live"].values())
                  for e in events if e["kind"] == "contenders.round"}
    listed = next((e for e in events if e["kind"] == "contenders.listed"), None)

    def rnd_of(t: float) -> int | None:
        for r in rounds:
            if t <= ends[r]:
                return r
        return None

    cost, shell, calls, cprompt, sendback = Counter(), Counter(), Counter(), Counter(), Counter()
    for e in events:
        r = rnd_of(e["t"])
        if r is None:
            continue
        if e["kind"] == "llm":
            cost[r] += (e.get("usage") or {}).get("cost_usd", 0) or 0
            calls[r] += 1
            if e.get("tag") == "claims":
                cprompt[r] = max(cprompt[r], (e.get("usage") or {}).get("input_tokens", 0) or 0)
        elif e["kind"] == "tool":
            shell[r] += 1
        elif e["kind"] == "handin" and e.get("tag") == "claims":
            sendback[r] += sum(1 for x in e.get("events", []) if x == "rejected")

    rows = []
    prev_live = len(listed["added"]) if listed else start_live
    for r in rounds:
        ev = [e for e in events if e.get("round") == r]
        written = [c for c in claims.values() if c.get("round") == r]
        pick = next((e for e in ev if e["kind"] == "contenders.pick"), {})
        tests = [e for e in ev if e["kind"] == "contenders.test"]
        tiers = {}
        for e in ev:
            if e["kind"] == "denoise.done":
                tiers.update(e.get("tiers", {}))
        removed = sum(len(e.get("removed", [])) for e in ev if e["kind"] == "contenders.whittle")
        widened = [e for e in ev if e["kind"] in ("contenders.listed", "contenders.widen") and r > 1]
        live0 = prev_live if r > 1 or not listed else len(listed["added"])
        # how many live pieces each claim speaks about (true/false, not "-")
        speak = [sum(1 for v in c["expects"].values() if side(v)) for c in written]
        firm_speak = [sum(1 for v in c["expects"].values() if firm(v)) for c in written]
        best_sure = max((v[0] for v in pick.get("scores", {}).values()), default=0)
        # most pieces a claim could remove if it came out on its bigger side
        best_max = 0
        for c in written:
            t = sum(1 for v in c["expects"].values() if side(v) == "true")
            f = sum(1 for v in c["expects"].values() if side(v) == "false")
            best_max = max(best_max, max(t, f))
        new_obs = [o for o in obs.values() if o.get("round") == r]
        used = [o for o in new_obs if o["id"] in claim_obs]
        out = Counter(e["outcome"] for e in tests)
        tc = Counter(tiers.values())
        unchecked = sum(1 for e in tests if e["outcome"] != "unclear" and e["observation"] not in tiers)
        rows.append(dict(
            arm=arm, run=run, task=SHORT.get(task, task), gold=GOLD.get(task, ""), round=r,
            live_start=live0, live_end=live_after.get(r, live0),
            removed=removed, widened=len(widened),
            claims=len(written),
            speak_mean=round(sum(speak) / len(speak), 1) if speak else 0,
            firm_mean=round(sum(firm_speak) / len(firm_speak), 1) if firm_speak else 0,
            best_sure=best_sure, best_max=best_max,
            picked=len(pick.get("picked", [])), tested=len(tests),
            true=out["true"], false=out["false"], unclear=out["unclear"],
            robust=tc["robust"], fragile=tc["fragile"], artifact=tc["artifact"],
            unconfirmed=tc["unconfirmed"], unchecked=unchecked,
            obs_new=len(new_obs), obs_used=len(used), obs_side=len(new_obs) - len(used),
            obs_total=sum(1 for o in obs.values() if (o.get("round") or 0) <= r),
            shell=shell[r], calls=calls[r], cost=round(cost[r], 4),
            claims_prompt=cprompt[r], sendbacks=sendback[r],
        ))
        picked = set(pick.get("picked", []))
        result = {e["claim"]: e for e in tests}
        for c in written:
            t = sum(1 for v in c["expects"].values() if side(v) == "true")
            f = sum(1 for v in c["expects"].values() if side(v) == "false")
            res = result.get(c["id"], {})
            o = res.get("outcome", "")
            tier = tiers.get(res.get("observation", ""), "") if o in ("true", "false") else ""
            claim_rows.append(dict(
                arm=arm, task=SHORT.get(task, task), round=r, id=c["id"], live=live0,
                true=t, false=f, dash=live0 - t - f if live0 else 0,
                sure=min(t, f), most=max(t, f), picked=c["id"] in picked, outcome=o, tier=tier,
                would_remove=(f if o == "true" else t if o == "false" else 0),
                text=c["text"][:220]))
        prev_live = live_after.get(r, live0)
    if keep:
        rows = [x for x in rows if keep[0] <= x["round"] <= keep[1]]
        claim_rows[:] = [x for x in claim_rows if x["arm"] != arm or x["task"] != SHORT.get(task, task)
                         or keep[0] <= x["round"] <= keep[1]]
    return rows


def answers(run: str) -> dict[str, dict]:
    out = {}
    d = RUNS / (P + run)
    scores = {json.loads(line)["task_id"]: json.loads(line) for line in (d / "scores.jsonl").open()} \
        if (d / "scores.jsonl").exists() else {}
    for line in (d / "predictions.jsonl").open():
        p = json.loads(line)
        s = scores.get(p["task_id"], {})
        out[p["task_id"]] = dict(answer=str(p.get("answer") or p.get("prediction") or "")[:120],
                                 correct=s.get("correct", s.get("score")))
    return out


def main() -> None:
    rows, tasks, claim_rows = [], [], []
    for arm, run, keep in SOURCES:
        ans = answers(run)
        for f in sorted((RUNS / (P + run) / "traces").glob("*.jsonl")):
            ev = load(f)
            start = None
            if keep:  # a resume: rounds 1..keep[0]-1 come from the first run, under this arm's label
                early = [dict(x, arm=arm) for x in rows if x["task"] == SHORT.get(f.stem, f.stem)
                         and x["round"] < keep[0]]
                claim_rows += [dict(x, arm=arm) for x in claim_rows
                               if x["task"] == SHORT.get(f.stem, f.stem) and x["round"] < keep[0]]
                rows += early
                start = early[-1]["live_end"] if early else None
            rs = task_rows(arm, run, f.stem, ev, keep, claim_rows, start)
            rows += rs
            if keep:
                rs = early + rs
            final = next(e for e in ev if e["kind"] == "sheldon.final")
            a = ans.get(f.stem, {})
            tasks.append(dict(arm=arm, run=run, task=SHORT.get(f.stem, f.stem), gold=GOLD.get(f.stem, ""),
                              answer=a.get("answer", ""), correct=a.get("correct"),
                              stop=final.get("stop_reason"), rounds=len(rs),
                              cost=round(sum(x["cost"] for x in rs), 3)))
    out = Path(__file__).with_name("rounds.json")
    out.write_text(json.dumps(dict(rows=rows, tasks=tasks, claims=claim_rows), indent=1))
    print(f"{len(rows)} rows, {len(claim_rows)} claims, {len(tasks)} task runs -> {out}")


if __name__ == "__main__":
    main()
