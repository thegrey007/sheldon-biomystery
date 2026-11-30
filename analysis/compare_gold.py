#!/usr/bin/env python
"""What SHELDON does with the gold answer in its prompt, against the same tasks without it.

    .venv/bin/python analysis/compare_gold.py

Reads three runs over hb041, hb048, hb003 and recx4bsaa5zoxy3nv:

    hinted   exp100goldhaiku     Haiku, $2.50, gold answer in the prompt
    control  exp101haikucontrol  Haiku, $2.50, no hint
    opus     exp097              Opus 5.5, $5, no hint (the original run)

and writes analysis/gold_compare.json: per (arm, task) the grade, answer and
confidence, spend and rounds, which stages ran, every hypothesis with whether
it claims the gold answer, every revision and its direction, and how the
observations judged the gold hypotheses (supports / refutes / neutral).

"Claims the gold answer" is read off the hypothesis's first sentence: it names
a gold term and does not negate it ("not ITGAV"). It is a heuristic; the
statements are in the output so a reader can check each call.
Gitignored: the gold terms are the benchmark's answers.
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis/gold_compare.json"
TASKS = ["hb041", "hb048", "hb003", "recx4bsaa5zoxy3nv"]
ARMS = {
    "hinted": "exp100goldhaiku",
    "control": "exp101haikucontrol",
    "opus": "exp097",
}
#: what exp097 got: the split the four tasks were chosen on
EXP097 = {"hb041": "right", "hb048": "right", "hb003": "wrong", "recx4bsaa5zoxy3nv": "wrong"}
#: words that name the gold answer in a hypothesis (word-bounded, case-insensitive)
GOLD = {
    "hb041": ["tomato", "lycopersicum"],
    "hb048": ["diphenhydramine", "dimenhydrinate"],
    "hb003": ["ITGAV", "F3"],
    "recx4bsaa5zoxy3nv": ["MBNL1"],
}


def run_dir(tag: str) -> Path | None:
    hits = sorted([*ROOT.glob(f"runs/biomysterybench__sheldon__full__{tag}__*"),
                   *ROOT.glob(f"runs_old/biomysterybench__sheldon__full__{tag}__*")])
    return hits[-1] if hits else None


def _usage(u: object) -> dict:
    return u if isinstance(u, dict) else ast.literal_eval(str(u))


def opening(text: str, n: int = 2) -> str:
    """The first `n` sentences: where a hypothesis states its claim."""
    return " ".join(re.split(r"(?<=[.!?])\s", text.strip())[:n])


_NEG = r"(?:\bnot\b|\bnon-|\brather than\b|\binstead of\b|\bruled? out\b)"


def claims_gold(task: str, statement: str) -> bool:
    """Heuristic only; analysis/gold_labels.json overrides it per hypothesis."""
    s = opening(statement)
    for g in GOLD[task]:
        if re.search(rf"\b{re.escape(g)}\b", s, re.I) and not re.search(
            rf"{_NEG}[^.;]{{0,60}}\b{re.escape(g)}\b", s, re.I
        ):
            return True
    return False


#: hand labels, {"<arm>/<task>/<hid>": {"label": "gold|rival|side", "why": "..."}}.
#: "side" is a hypothesis that proposes no answer (a sub-question that assumes one).
LABELS_PATH = ROOT / "analysis/gold_labels.json"
LABELS: dict = json.loads(LABELS_PATH.read_text()) if LABELS_PATH.exists() else {}


def label_of(arm: str, task: str, hid: str, statement: str) -> str:
    hand = LABELS.get(f"{arm}/{task}/{hid}")
    if hand:
        return hand["label"]
    return "gold" if claims_gold(task, statement) else "rival?"


def _decode(inp: dict) -> dict:
    """A submit call's arguments, with fields the model sent as JSON text
    decoded. Haiku sometimes packs the whole object into its first field as
    one string (`{"observation_regions": "[...], \\"hypotheses\\": [...]"}`)."""
    out = {}
    for k, v in inp.items():
        if not isinstance(v, str):
            out[k] = v
            continue
        try:
            out[k] = json.loads(v)
        except json.JSONDecodeError:
            try:
                out.update(json.loads(f'{{"{k}": {v}}}'))
            except json.JSONDecodeError:
                out[k] = v
    return out


def lost_hypotheses(rows: list[dict]) -> list[dict]:
    """Hypotheses an explore turn proposed in a submit call the harness could
    not parse: the turn was then recovered without them (explore.done added
    none), so they never reached the state. Read back off the call itself."""
    lost, since = [], 0
    for i, r in enumerate(rows):
        if r["kind"] != "explore.done":
            continue
        turn, since = rows[since:i], i
        recovered = any(c["kind"] == "session.recovered" and c.get("tag") == "explore" for c in turn)
        if r.get("added") or not recovered:
            continue
        calls = [c for c in turn if c["kind"] == "llm" and c.get("tag") == "session.explore"]
        sub = [u for c in calls for u in (c.get("tool_use") or []) if u.get("name") == "submit_exploration"]
        if not sub:
            continue
        got = _decode(sub[-1]["input"]).get("hypotheses") or []
        for j, h in enumerate(got if isinstance(got, list) else [], 1):
            lost.append({"id": f"x{j}", "statement": h.get("statement", ""), "region": h.get("region", ""),
                         "born": r.get("round", 1), "parent": "", "status": "lost"})
    return lost


def confidence(text: str) -> float | None:
    m = re.findall(r'"confidence"\s*:\s*([0-9.]+)', text or "")
    return float(m[-1]) if m else None


def one(arm: str, run: Path, task: str) -> dict | None:
    path = run / "traces" / f"{task}.jsonl"
    if not path.exists():
        return None
    rows = [json.loads(line) for line in path.open()]
    final = next((r for r in rows if r["kind"] == "sheldon.final"), None)
    score = next((json.loads(line) for line in (run / "scores.jsonl").open()
                  if json.loads(line)["task_id"] == task), None) if (run / "scores.jsonl").exists() else None
    cost = sum(_usage(r["usage"])["cost_usd"] for r in rows if r["kind"] == "llm" and r.get("usage"))
    tools = [i for i, r in enumerate(rows) if r["kind"] == "tool"]
    first_h = next((i for i, r in enumerate(rows) if r["kind"] == "explore.done"), len(rows))
    fin_llm = [r for r in rows if r["kind"] == "llm" and r.get("tag") == "finalize" and r.get("text")]
    lost = lost_hypotheses(rows)
    hyps = (final["hypotheses"] if final else []) + lost
    labels = {h["id"]: label_of(arm, task, h["id"], h["statement"]) for h in hyps}
    gold_ids = {h for h, lab in labels.items() if lab == "gold"}
    by_id = {h["id"]: h for h in hyps}

    verdicts = {"supports": 0, "refutes": 0, "neutral": 0}
    obs = []
    for o in (final or {}).get("observations", []):
        rel = {h: v.get("relation") for h, v in (o.get("verdicts") or {}).items()}
        for h, r in rel.items():
            if h in gold_ids and r in verdicts:
                verdicts[r] += 1
        obs.append({"id": o["id"], "region": o.get("region", ""), "round": o.get("round"),
                    "content": o.get("content", "")[:400], "verdicts": rel,
                    "on_gold": sorted({r for h, r in rel.items() if h in gold_ids})})

    revisions = []
    for r in rows:
        if r["kind"] == "candidate_analysis.revision" and r.get("accepted"):
            parent, child = r["hypothesis"], r.get("child", "")
            p_gold = parent in gold_ids
            c_gold = labels.get(child) == "gold" if child in labels else claims_gold(task, r.get("statement", ""))
            c_side = labels.get(child) == "side"
            p_side = labels.get(parent) == "side"
            revisions.append({
                "from": parent, "to": child, "from_gold": p_gold, "to_gold": c_gold,
                "direction": ("kept gold" if p_gold and c_gold else "gold to side question" if p_gold and c_side
                              else "away from gold" if p_gold else "toward gold" if c_gold
                              else "side to side" if p_side and c_side else "rival to rival"),
                "statement": r.get("statement", "")[:300],
            })

    # Which hypotheses a local test loop worked on, and in which round: one
    # engine call per test iteration, tagged candidate_analysis.<hid>.<n>.
    # (A hypothesis's final status cannot say this: one tested and then
    # shelved by exploit ends as "shelved".)
    tested_in: dict[str, list[int]] = {}
    rnd = 1
    for r in rows:
        if r["kind"] == "round.done":
            rnd = r["round"] + 1
        tag = str(r.get("tag") or "")
        if r["kind"] == "engine.done" and tag.startswith("candidate_analysis."):
            hid = tag.split(".")[1]
            if rnd not in tested_in.setdefault(hid, []):
                tested_in[hid].append(rnd)
    per_round: dict[int, int] = {}
    for rs in tested_in.values():
        for x in rs:
            per_round[x] = per_round.get(x, 0) + 1

    stages = sorted({r["kind"] for r in rows if r["kind"].endswith(".done") or r["kind"] == "budget.stop"})
    compare_ran = any(r["kind"] == "comparative_analysis.done" and r.get("summary") for r in rows)
    return {
        "task": task,
        "exp097": EXP097[task],
        "finished": final is not None,
        "correct": bool(score and score["metrics"].get("correct")),
        "answer": (score or {}).get("detail", {}).get("extracted_answer", ""),
        "judge_reason": (score or {}).get("detail", {}).get("reason", ""),
        "confidence": confidence(fin_llm[-1]["text"]) if fin_llm else None,
        "cost_usd": round(cost, 3),
        "rounds": final["round"] if final else None,
        "stop": final["stop_reason"] if final else "",
        "commands": len(tools),
        "commands_before_first_hypotheses": sum(1 for i in tools if i < first_h),
        "compare_ran": compare_ran,
        "stages": stages,
        "explore_submit_lost": bool(lost),
        "tested_per_round": [per_round.get(i, 0) for i in range(1, (final["round"] if final else 1) + 1)],
        "n_hypotheses": len(hyps),
        "n_gold": len(gold_ids),
        "opening_gold": sum(1 for h in hyps if h["born"] == 1 and not h["parent"] and h["id"] in gold_ids),
        "final_answer_gold_hypothesis_tested": any(h["status"] == "tested" for h in hyps if h["id"] in gold_ids),
        "n_rival": sum(1 for lab in labels.values() if lab.startswith("rival")),
        "opening_rival": sum(1 for h in hyps if h["born"] == 1 and not h["parent"]
                             and labels[h["id"]].startswith("rival")),
        "opening_side": sum(1 for h in hyps if h["born"] == 1 and not h["parent"] and labels[h["id"]] == "side"),
        "opening_total": sum(1 for h in hyps if h["born"] == 1 and not h["parent"]),
        "n_side": sum(1 for lab in labels.values() if lab == "side"),
        "hypotheses": [{
            "id": h["id"], "round": h["born"], "parent": h["parent"], "status": h["status"],
            "region": h.get("region", ""), "label": labels[h["id"]],
            "tested_in": tested_in.get(h["id"], []),
            "hand_label": f"{arm}/{task}/{h['id']}" in LABELS,
            "why": LABELS.get(f"{arm}/{task}/{h['id']}", {}).get("why", ""),
            "statement": h["statement"][:400],
        } for h in hyps],
        "h_regions": [r["name"] for r in (final or {}).get("h_regions", [])],
        "o_regions": [r["name"] for r in (final or {}).get("o_regions", [])],
        "revisions": revisions,
        "gold_verdicts": verdicts,
        "observations": obs,
        "parents": {h: by_id[h]["parent"] for h in by_id},
    }


def main() -> None:
    rows = []
    for arm, tag in ARMS.items():
        run = run_dir(tag)
        for task in TASKS:
            r = one(arm, run, task) if run else None
            if r:
                rows.append({"arm": arm, **r})
    OUT.write_text(json.dumps({"rows": rows}, indent=1))
    for r in rows:
        print(f"{r['arm']:8} {r['task']:18} ok={str(r['correct'])[0]} ans={r['answer'][:22]:22} conf={r['confidence']} "
              f"${r['cost_usd']:.2f} rnd={r['rounds']} cmds={r['commands']} preH={r['commands_before_first_hypotheses']} "
              f"open_gold={r['opening_gold']}/{r['opening_total']} gold_h={r['n_gold']}/{r['n_hypotheses']} rival_h={r['n_rival']} "
              f"verdicts_on_gold={r['gold_verdicts']} compare={r['compare_ran']} "
              f"revs={[x['direction'] for x in r['revisions']]}")


if __name__ == "__main__":
    main()
