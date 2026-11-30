#!/usr/bin/env python
"""Overthinking, spend and stopping analysis over the runs we already have.

    python3 analysis/trace_viewer/findings.py      # -> findings.json (build.py puts it on the page)

Runs (no new experiments): direct exp098 and SHELDON exp097 on Opus 5.5 (8 tasks), and
SHELDON on Haiku 4.5 without (exp101) and with (exp100) the gold answer in the
prompt (4 tasks). Hypotheses are hand-labelled in labels.json (gold / rival / side, and
the answer each proposes).

For each run:
  spend     every llm call's cost, by stage, and for tests by the kind of hypothesis
            tested: a new answer, an answer already proposed, or a side question
  moments   when the gold answer first appears in a command output, in a hypothesis,
            and in an observation that supports it; what was spent after that
  commands  repeats, re-reads of the shared retrieval log, orientation and errors
  related   each hypothesis's word overlap with the closest earlier one
  stopping  three stopping rules replayed on the observation verdicts as they arrived
"""

from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
import compare_gold as cg  # noqa: E402  (lost_hypotheses, _decode)

from runs_map import RUN_OF, STATUS, T8, tries_of  # noqa: E402
LABELS = json.loads((HERE / "labels.json").read_text())
STEPS = json.loads((HERE / "steps.json").read_text())
OUT = HERE / "findings.json"

#: the gold answer as it would appear in a command's output (None: not detectable by text)
GOLD_RX = {
    "hb041": r"tomato|lycopersicum", "hb048": r"diphenhydramine|dimenhydrinate", "hb003": r"\bITGAV\b(?!-)",
    "recx4bsaa5zoxy3nv": r"\bMBNL1\b(?!-)", "hb021": r"pancrea", "recn4p43tkgazjeqy": r"Q331\*|Gln331|codon 331|991C>T",
    "recoyp6qrymldcjle": r"wolbachia", "hb030": None,
}
STAGE = [(r"^plan$", "plan"), (r"^session\.explore$", "explore"), (r"^session\.select$", "select"),
         (r"^candidate_analysis\.", "test"), (r"^session\.comparative_analysis$", "compare"),
         (r"^session\.exploit$", "revise"), (r"^finalize$", "finalize"), (r"^direct$", "agent")]
STOP = set("the a an and or of to in is are be by for with from that this as at on its it not than which their "
           "should would will can if into all both only one two any more most each also".split())


def lit(v):
    if isinstance(v, (dict, list)) or v is None:
        return v
    try:
        return ast.literal_eval(str(v))
    except (ValueError, SyntaxError):
        return v


def cost(r: dict) -> float:
    u = lit(r.get("usage")) or {}
    return float(u.get("cost_usd", 0) or 0) if isinstance(u, dict) else 0.0


def stage(tag: str) -> str:
    return next((n for p, n in STAGE if re.search(p, tag or "")), tag or "")


def words(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9][a-z0-9\-]+", s.lower()) if w not in STOP and len(w) > 2}


def jacc(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def commands(run: Path, task: str) -> list[dict]:
    d = run / "retrievals" / task
    out = []
    for p in sorted(d.glob("r*.json"), key=lambda p: int(p.stem[1:])):
        j = json.loads(p.read_text())
        a = lit(j.get("arguments"))
        out.append({"id": j.get("id"), "cmd": (a or {}).get("command", "") if isinstance(a, dict) else str(a),
                    "out": j.get("summary", "") or "", "ok": j.get("ok", True)})
    return out


def command_patterns(cmds: list[dict]) -> dict:
    """Each command in exactly one bucket, first match wins: re-reading the shared
    retrieval log, a bare look at the files (ls/head/wc), an exact repeat of an
    earlier command, a command that errored, and everything else (work)."""
    seen = set()
    out = {"n": len(cmds), "reread_log": 0, "orientation": 0, "duplicate": 0, "error": 0, "work": 0}
    for c in cmds:
        k = re.sub(r"\s+", " ", c["cmd"]).strip()
        if "SHELDON_RETRIEVALS" in c["cmd"] and "SHELDON_WORKSPACE" not in c["cmd"].split(";")[0] or c["cmd"].lstrip().startswith("cd $SHELDON_RETRIEVALS"):
            b = "reread_log"
        elif re.search(r"\bls\b", c["cmd"]) and re.search(r"\bhead\b", c["cmd"]) and "python" not in c["cmd"] and len(c["cmd"]) < 260:
            b = "orientation"
        elif k in seen:
            b = "duplicate"
        elif not c["ok"] or re.search(r"Traceback|No such file|command not found|SyntaxError|NameError|KeyError", c["out"]):
            b = "error"
        else:
            b = "work"
        seen.add(k)
        out[b] += 1
    return out


def first_gold_output(rows: list[dict], cmds: list[dict], rx: str | None) -> dict | None:
    """The first command whose output names the gold answer unprompted. Skipped:
    re-reads of the shared retrieval log (they replay earlier commands), any
    command whose own text names the answer (a grep, a candidate list, a print
    of the hint), and file names in the output."""
    if not rx:
        return None
    hits = {}
    for c in cmds:
        if "SHELDON_RETRIEVALS" in c["cmd"] or "/retrievals/" in c["cmd"]:
            continue
        if '"tool": "run_shell"' in c["out"] or re.search(r'"id": "r\d+"', c["out"]):
            continue  # a replayed entry of the shared retrieval log, read by another path
        if re.match(r"\s*(?:cd \S+\s*(?:&&|;)\s*)?(?:cat|head|tail|less)\s+\S+\.(?:py|sh|R)\b", c["cmd"]):
            continue  # printing a script it wrote
        if re.search(rx, c["cmd"], re.I):
            continue  # the command itself names it (a grep, a candidate list, a print): its echo is not news
        out = re.sub(r"\S+\.(?:py|sh|R|txt|csv|tsv|json|log)\b", "", c["out"].replace(c["cmd"], ""))  # file names it made
        if re.search(rx, out, re.I):
            hits.setdefault(c["out"], c)
    if not hits:
        return None
    cum = 0.0
    for r in rows:
        if r["kind"] == "llm":
            cum += cost(r)
        if r["kind"] == "tool" and (r.get("summary") or "") in hits:
            c = hits[r["summary"]]
            return {"t": r["t"], "cost": round(cum, 3), "cmd": short(c["cmd"], 110),
                    "line": around(c["out"].replace(c["cmd"], ""), rx)}
    return None


VERDICTS = ROOT / "analysis/audit/verdicts"


def first_support(method: str, task: str, n_cmds: int) -> dict:
    """The leak reviewer's reading: the first command whose output supports the right answer."""
    p = VERDICTS / f"{ {'direct': 'baseline'}.get(method, method)}__{task}.json"
    if not p.exists():
        return {"reviewed": False, "of": n_cmds}
    v = json.loads(p.read_text())
    rid = v.get("answer_first_supported_at")
    ev = v.get("evidence") or []
    why = next((e for e in ev if rid and re.match(rf"{rid}\b", e)), ev[0] if ev else "") if rid else v.get("notes", "")
    return {"reviewed": True, "rid": rid, "n": int(rid[1:]) if rid else None, "of": n_cmds, "why": short(why, 240)}


def short(x: str, n: int) -> str:
    x = re.sub(r"\s+", " ", x or "").strip()
    return x if len(x) <= n else x[: n - 1].rstrip() + "…"


def around(text: str, rx: str, before: int = 70, after: int = 80) -> str:
    """The stretch of text around the first match, on one line."""
    flat = re.sub(r"\s+", " ", text or "")
    m = re.search(rx, flat, re.I)
    if not m:
        return ""
    a, b = max(0, m.start() - before), min(len(flat), m.end() + after)
    return ("…" if a else "") + flat[a:b].strip() + ("…" if b < len(flat) else "")


def lab(method: str, task: str, hid: str) -> tuple[str, str]:
    x = LABELS.get(f"{method}/{task}", {}).get(hid)
    return (x[0], x[1]) if x else ("side", "")


def nick(method: str, task: str, hid: str) -> str:
    x = LABELS.get(f"{method}/{task}", {}).get(hid)
    return x[2] if x and len(x) > 2 else ""


def sheldon_run(method: str, task: str) -> dict:
    run = RUN_OF[method][task]
    rows = [json.loads(l) for l in (run / "traces" / f"{task}.jsonl").open()]
    final = next((r for r in rows if r["kind"] == "sheldon.final"), {"hypotheses": [], "round": 1, "stop_reason": "crashed"})
    hyps = [dict(h) for h in final["hypotheses"]] + cg.lost_hypotheses(rows)
    gold_answer = next((lab(method, task, h["id"])[1] for h in hyps if lab(method, task, h["id"])[0] == "gold"), None)

    # birth times
    born_t, lost_t, rnd = {}, None, 1
    for r in rows:
        if r["kind"] == "explore.done":
            for h in lit(r.get("added")) or []:
                born_t.setdefault(h, r["t"])
            if not lit(r.get("added")):
                lost_t = lost_t or r["t"]
        elif r["kind"] == "candidate_analysis.revision" and r.get("accepted") and r.get("child"):
            born_t.setdefault(r["child"], r["t"])
    for h in hyps:
        h["t"] = born_t.get(h["id"], lost_t if h["id"].startswith("x") else None)

    # spend: cumulative, by stage, by hypothesis tested
    timeline, cum, stage_cost, test_cost, test_cmds, rounds_of = [], 0.0, {}, {}, {}, {}
    verdict_events = []  # (t, llm index, kind, tested hid, [(hid, rel, key)])
    rnd = 1
    finalize_cost = 0.0
    for r in rows:
        if r["kind"] == "round.done":
            rnd += 1
            timeline.append({"t": r["t"], "c": round(cum, 4), "ev": f"round {r['round']} done"})
        if r["kind"] != "llm":
            continue
        c, st = cost(r), stage(r.get("tag"))
        cum += c
        stage_cost[st] = stage_cost.get(st, 0) + c
        if st == "finalize":
            finalize_cost += c
        hid = ""
        if st == "test":
            hid = r["tag"].split(".")[1]
            test_cost[hid] = test_cost.get(hid, 0) + c
            rounds_of.setdefault(hid, set()).add(rnd)
        tus = lit(r.get("tool_use")) or []
        if st == "test":
            test_cmds[hid] = test_cmds.get(hid, 0) + sum(1 for u in tus if u["name"] == "run_shell")
        for u in tus:
            if u["name"] in ("submit_local", "submit_evidence"):
                inp = cg._decode(u["input"])
                vs = []
                for o in inp.get("observations") or []:
                    if not isinstance(o, dict):
                        continue
                    for v in o.get("verdicts") or []:
                        if isinstance(v, dict) and v.get("relation") in ("supports", "refutes"):
                            vs.append((v.get("hypothesis", ""), v["relation"], (o.get("content", "")[:80])))
                verdict_events.append({"t": r["t"], "cum": cum, "kind": u["name"], "hid": hid, "round": rnd, "v": vs})
        timeline.append({"t": r["t"], "c": round(cum, 4), "st": st, "h": hid})
    total = cum

    # hypotheses: label, answer, novelty, similarity
    seen_answers, earlier = set(), []
    hyps.sort(key=lambda h: (h["t"] if h["t"] is not None else 1e9, int(re.sub(r"\D", "", h["id"]) or 0)))
    for h in hyps:
        h["label"], h["answer"] = lab(method, task, h["id"])
        h["kind"] = "side" if not h["answer"] else ("repeat" if h["answer"] in seen_answers else "new")
        h["nick"] = nick(method, task, h["id"]) or (h["answer"] + (" (again)" if h["kind"] == "repeat" else ""))
        if h["answer"]:
            seen_answers.add(h["answer"])
        w = words(h["statement"])
        h["sim"] = round(max((jacc(w, e) for e in earlier), default=0), 2)
        par = next((x for x in hyps if x["id"] == h.get("parent")), None)
        h["sim_parent"] = round(jacc(w, words(par["statement"])), 2) if par else None
        earlier.append(w)
        h["cost"] = round(test_cost.get(h["id"], 0), 3)
        h["cmds"] = test_cmds.get(h["id"], 0)
        h["tested_in"] = sorted(rounds_of.get(h["id"], []))
    by_id = {h["id"]: h for h in hyps}
    # a test loop's spend belongs to the hypothesis it started on; revisions continue in the child's id
    bucket = {"new": 0.0, "repeat": 0.0, "side": 0.0}
    for hid, c in test_cost.items():
        bucket[by_id[hid]["kind"] if hid in by_id else "side"] += c
    gold_bucket = {"gold": 0.0, "rival": 0.0, "side": 0.0}
    for hid, c in test_cost.items():
        gold_bucket[by_id[hid]["label"] if hid in by_id else "side"] += c

    def cost_at(t):
        return round(max((p["c"] for p in timeline if p["t"] <= t), default=0), 3) if t is not None else None

    # moments
    # told the answer in the prompt, a gold-hint run's printing it is not news: not tracked
    first_out = None if method.startswith("haiku_gold") else first_gold_output(rows, commands(run, task), GOLD_RX.get(task))
    gold_ids = {h["id"] for h in hyps if h["label"] == "gold"}
    first_hyp = min((h["t"] for h in hyps if h["id"] in gold_ids and h["t"] is not None), default=None)
    first_sup = next((e for e in verdict_events if any(h in gold_ids and rel == "supports" for h, rel, _ in e["v"])), None)

    after = None
    if first_sup:
        t0 = first_sup["t"]
        post = {"new": 0.0, "repeat": 0.0, "side": 0.0, "rival": 0.0, "overhead": 0.0}
        for r in rows:
            if r["kind"] == "llm" and r["t"] > t0:
                st = stage(r.get("tag"))
                if st == "test":
                    hh = by_id.get(r["tag"].split(".")[1])
                    k = "side" if hh is None else ("rival" if hh["label"] == "rival" else hh["kind"] if hh["label"] == "gold" else "side")
                    post[k if k in post else "side"] += cost(r)
                else:
                    post["overhead"] += cost(r)
        after = {"t": t0, "cost_at": round(first_sup["cum"], 3), "spent_after": round(total - first_sup["cum"], 3),
                 "share_after": round((total - first_sup["cum"]) / total, 3) if total else 0,
                 "by": {k: round(v, 3) for k, v in post.items()}}

    # stopping rules, replayed on verdicts in arrival order, tallied per answer
    ans_of = {h["id"]: h["answer"] for h in hyps}
    gold_ans = {h["answer"] for h in hyps if h["label"] == "gold"}
    tally: dict[str, list[int]] = {}
    seen_v = set()
    sims = {"clear_leader": None, "first_clean_test": None, "one_round": None}
    for e in verdict_events:
        own = [0, 0]
        for hid, rel, key in e["v"]:
            a = ans_of.get(hid)
            if not a or (hid, rel, key) in seen_v:
                continue
            seen_v.add((hid, rel, key))
            t = tally.setdefault(a, [0, 0])
            t[0 if rel == "supports" else 1] += 1
            if hid == e["hid"]:
                own[0 if rel == "supports" else 1] += 1
        stop_cost = round(e["cum"] + finalize_cost, 3)
        if sims["first_clean_test"] is None and e["kind"] == "submit_local" and ans_of.get(e["hid"]) and own[0] >= 1 and own[1] == 0:
            a = ans_of[e["hid"]]
            sims["first_clean_test"] = {"answer": a, "correct": a in gold_ans, "cost": stop_cost, "t": e["t"]}
        if sims["clear_leader"] is None and tally:
            lead = max(tally, key=lambda a: tally[a][0] - tally[a][1])
            s, f = tally[lead]
            others = all(v[0] - v[1] <= 0 for a, v in tally.items() if a != lead)
            if s >= 2 and f == 0 and others:
                sims["clear_leader"] = {"answer": lead, "correct": lead in gold_ans, "cost": stop_cost, "t": e["t"]}
        if sims["one_round"] is None and e["round"] >= 2:
            lead = max(tally, key=lambda a: tally[a][0] - tally[a][1]) if tally else None
            r1 = next((p for p in timeline if p.get("ev") == "round 1 done"), None)
            sims["one_round"] = {"answer": lead, "correct": lead in gold_ans, "cost": round(r1["c"] + finalize_cost, 3) if r1 else stop_cost}
    sims["tally"] = {a: v for a, v in tally.items()}

    # rules that need no verdicts
    ex1 = next((r for r in rows if r["kind"] == "explore.done"), None)
    explore_cost = cost_at(ex1["t"]) if ex1 else round(total, 3)  # crashed before explore finished
    first = next((h for h in hyps if h.get("born", 1) == 1 and not h.get("parent")), None)
    sims["first_hypothesis"] = {"answer": first["answer"] if first else "", "correct": bool(first) and first["label"] == "gold",
                                "cost": round(explore_cost + finalize_cost, 3), "id": first["id"] if first else ""}
    r1 = next((p for p in timeline if p.get("ev") == "round 1 done"), None)
    r2_new = [h for h in hyps if h.get("born") == 2 and h["kind"] == "new"]
    if final["round"] >= 2 and r1:
        sims["no_new_answer"] = {"fires": not r2_new, "answer": None, "correct": None,
                                 "cost": round(r1["c"] + finalize_cost, 3) if not r2_new else round(total, 3)}
    side_cost = sum(test_cost.get(h["id"], 0) for h in hyps if h["kind"] == "side")
    repeat_cost = sum(test_cost.get(h["id"], 0) for h in hyps if h["kind"] == "repeat")
    first_verdict = verdict_events[0]["cum"] if verdict_events else None

    def finding(e, typ):
        return {"type": typ, "t": e["t"], "cost": round(e["cum"], 3), "by": e["hid"], "kind": e["kind"],
                "v": [list(x) for x in e["v"][:4]], "nv": len(e["v"])}
    written = {}
    for h in hyps:
        if h["t"] is not None:
            written.setdefault(h["t"], []).append(h["id"])
    events = [{"type": "written", "t": t, "cost": cost_at(t), "ids": ids} for t, ids in sorted(written.items())]
    if first_out:
        events.append({"type": "gold_in_output", **first_out})
    if verdict_events:
        events.append(finding(verdict_events[0], "first_finding"))
    if first_sup and first_sup is not (verdict_events[0] if verdict_events else None):
        events.append(finding(first_sup, "gold_supported"))
    events.sort(key=lambda e: (e["cost"] or 0, e["t"] or 0))

    return {
        "rounds": final["round"], "stop": final["stop_reason"], "total": round(total, 3),
        "stage_cost": {k: round(v, 3) for k, v in stage_cost.items()},
        "test_by_kind": {k: round(v, 3) for k, v in bucket.items()},
        "test_by_label": {k: round(v, 3) for k, v in gold_bucket.items()},
        "hyps": [{k: h.get(k) for k in ("id", "label", "answer", "nick", "kind", "parent", "status", "sim", "sim_parent",
                                        "cost", "cmds", "tested_in")} | {"statement": h["statement"][:240], "born": h.get("born", 1)}
                 for h in hyps],
        "moments": {"gold_in_output": first_out, "gold_hypothesis": {"t": first_hyp, "cost": cost_at(first_hyp)} if first_hyp is not None else None,
                    "gold_supported": {"t": first_sup["t"], "cost": round(first_sup["cum"], 3)} if first_sup else None},
        "after_gold": after, "sims": sims, "explore_cost": explore_cost, "first_verdict_cost": first_verdict and round(first_verdict, 3),
        "side_cost": round(side_cost, 3), "repeat_cost": round(repeat_cost, 3),
        "round1_cost": r1 and r1["c"], "compare_ran": any(r["kind"] == "comparative_analysis.done" and r.get("summary") for r in rows), "finalize_cost": round(finalize_cost, 3),
        "timeline": [p for p in timeline if p.get("ev") or True][::1],
        "gold_answer_label": gold_answer,
        "events": events, "n_findings": len(verdict_events),
    }


def stage_at(rows: list[dict], tool_row: dict) -> str:
    """The stage of the llm call that issued this tool call (the last llm row before it)."""
    i = rows.index(tool_row)
    for r in reversed(rows[:i]):
        if r["kind"] == "llm":
            return stage(r.get("tag"))
    return ""


def direct_run(task: str) -> dict:
    run = RUN_OF["direct"][task]
    rows = [json.loads(l) for l in (run / "traces" / f"{task}.jsonl").open()]
    cum, timeline, first_out, first_txt = 0.0, [], None, None
    rx = GOLD_RX.get(task)
    for r in rows:
        if r["kind"] == "llm":
            cum += cost(r)
            timeline.append({"t": r["t"], "c": round(cum, 4), "st": "agent"})
            if rx and first_txt is None and r.get("text") and re.search(rx, r["text"], re.I):
                first_txt = {"t": r["t"], "cost": round(cum, 3), "line": around(r["text"], rx)}
    first_out = first_gold_output(rows, commands(run, task), rx)
    return {"total": round(cum, 3), "timeline": timeline,
            "moments": {"gold_in_output": first_out, "gold_in_text": first_txt}}


def main() -> None:
    out = {"runs": []}
    for e in STEPS:
        t = e["task"]
        for m in e["methods"]:
            if m.endswith("_lost"):
                continue  # earlier tries that lost their guesses: shown in the Traces tab only
            x = e[m]
            row = {"method": m, "task": t, "correct": x["correct"], "answer": x["answer"], "cost": x["cost"],
                   "commands": x["commands"], "minutes": x["minutes"], "cheated": x.get("cheated", False)}
            cmds = commands(RUN_OF[m][t], t)
            row["patterns"] = command_patterns(cmds)
            row["first_support"] = first_support(m, t, len(cmds))
            row["status"], row["tries"] = x.get("status", "ok"), x.get("tries", [])
            row |= direct_run(t) if m == "direct" else sheldon_run(m, t)
            out["runs"].append(row)
    # drop dense timelines to a light series: one point per llm call is enough for a chart
    OUT.write_text(json.dumps(out, ensure_ascii=False))
    print(f"wrote {OUT} ({OUT.stat().st_size/1e3:.0f} kB)")
    for r in out["runs"]:
        line = f"{r['method']:10} {r['task'][:10]:10} {'✓' if r['correct'] else '✗'} ${r['cost']:.2f} cmds={r['commands']:3} pat={r['patterns']}"
        if r["method"] != "direct":
            line += (f"\n{'':22}kind={r['test_by_kind']} label={r['test_by_label']} stage={r['stage_cost']}"
                     f"\n{'':22}moments={r['moments']} after={r['after_gold'] and (r['after_gold']['cost_at'], r['after_gold']['share_after'], r['after_gold']['by'])}"
                     f"\n{'':22}sims={ {k: v for k, v in r['sims'].items()} }"
                     f"\n{'':22}hyps={[(h['id'], h['label'][0], h['kind'][0], h['sim'], h['sim_parent'], h['cost']) for h in r['hyps']]}")
        else:
            line += f" moments={r['moments']}"
        print(line)


if __name__ == "__main__":
    main()
