"""Contender loop explainer: pull real examples from the arm 3 traces -> index.html.

Running example: hb041 (which fruit?, config 50), which goes from listing to settled in 2 rounds.
Grades and kinds: hb028 / hb048 from config 52 (kinds on, graded), hb048 from config 50 (kinds off).
Made-up examples (multi-blank questions, offered options, widen) live in template.html and are
labelled there as made up.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = ROOT / "runs" / "biomysterybench__sheldon__full__"
R50 = "bmb-e-contenders-rest__6b1a04f4b9"
R52 = "bmb-e-contenders-fixed-lost__2d859f0cc7"
R49 = "bmb-e-contenders__1ac7e5370e"


def events(run: str, task: str) -> list[dict]:
    return [json.loads(x) for x in (Path(f"{P}{run}") / "traces" / f"{task}.jsonl").open()]


def final(ev: list[dict]) -> dict:
    return next(e for e in ev if e["kind"] == "sheldon.final")


def hyps(fin: dict) -> dict:
    h = fin["hypotheses"]
    return {x["id"]: x for x in (h if isinstance(h, list) else h.values())}


def question(ev: list[dict]) -> str:
    e = next(e for e in ev if e["kind"] == "llm" and e.get("tag") == "contenders")
    m = e["messages"][0]["content"]
    m = m if isinstance(m, str) else json.dumps(m)
    q = re.search(r"## Question\s+(.*?)\s+## Data", m, re.S)
    return q.group(1).strip() if q else ""


def cost(ev: list[dict]) -> float:
    return round(sum((e.get("usage") or {}).get("cost_usd", 0) or 0 for e in ev if e["kind"] == "llm"), 3)


def claim(c: dict, H: dict, O: dict) -> dict:
    o = O.get(c.get("observation") or "", {})
    return dict(id=c["id"], round=c["round"], status=c["status"], text=c["text"], test=c["test"],
                true_if=c["true_if"], false_if=c["false_if"],
                expects={H[p]["subject"]: e for p, e in c["expects"].items() if p in H},
                tier=o.get("tier", ""), finding=o.get("content", ""))


# -- results of the atomic-test runs (configs 55 / 56) ----------------------------------------------

GOLD = {"hb048": "diphenhydramine", "hb028": "type 2 diabetes (diabetic cardiomyopathy)",
        "recx4bsaa5zoxy3nv": "MBNL1 knockdown", "hb041": "tomato", "recsvhviava5okg19": "SBS3",
        "hb003": "ITGAV"}
SHORT = {"recx4bsaa5zoxy3nv": "recx4", "recsvhviava5okg19": "recsvh"}


def tag_runs(label: str, tag: str) -> list[dict]:
    """Every task of every run folder with this tag, the latest folder winning per task."""
    out = []
    runs = sorted(Path(ROOT / "runs").glob(f"biomysterybench__sheldon__full__{tag}__*"),
                  key=lambda x: x.stat().st_mtime)
    seen = {}  # task -> latest run folder that finished it
    for d in runs:
        for f in (d / "traces").glob("*.jsonl"):
            seen[f.stem] = d
    for d in runs:
        out += one_run(label, d, [t for t, dd in seen.items() if dd == d])
    return out


def results2() -> list[dict]:
    """Configs 58a (yes/no + category tests) and 58b (+ single-number tests)."""
    out = tag_runs("yes/no + category", "bmb-e-atests-two-kinds") + \
        tag_runs("+ number", "bmb-e-atests-with-number")
    order = list(GOLD)
    out.sort(key=lambda r: (order.index(r["task_id"]) if r["task_id"] in order else 99, r["arm"] != "yes/no + category"))
    return out


def atest_results() -> list[dict]:
    out = []
    for label, tag in (("equal odds", "bmb-e-atests-equal"), ("evidence odds", "bmb-e-atests-evidence")):
        out += tag_runs(label, tag)
    out += first_version()
    order = list(GOLD)
    out.sort(key=lambda r: (order.index(r["task_id"]) if r["task_id"] in order else 99, r["arm"]))
    return out


def marks() -> dict:
    """Were the marks right? From marks.json (`marks.py`: every tested claim / test scored against
    the right answer) and the hand-made pattern labels of every robust hit on it."""
    rows = json.loads((HERE / "marks.json").read_text())
    lab = json.loads((HERE / "marks_labels.json").read_text())
    fmts = [("tables (first version)", lambda r: r["arm"] == FIRST),
            ("conditions: number tests", lambda r: r["arm"] != FIRST and not r["which"]),
            ("conditions: which-tests", lambda r: r["arm"] != FIRST and r["which"])]
    summary = []
    for name, f in fmts:
        R = [r for r in rows if f(r)]
        rb = [r for r in R if r["tier"] == "robust" and not r["unclear"] and r["gold_listed"]]
        gs = [r for r in rb if r["gold_stake"]]
        summary.append(dict(
            format=name, tested=len(R), robust=sum(r["tier"] == "robust" for r in R),
            unclear=sum(r["unclear"] for r in R),
            about_answer=sum(bool(re.search(r"\bthe (knocked[- ]?(out|down)|administered|candidate|correct|"
                                            r"answer|source|underlying|disease|dominant|causal|target)\b",
                                            r["text"], re.I)) for r in R),
            gold_stake=len(gs), gold_hit=sum(r["gold_hit"] for r in gs),
            other_stake=sum(r["n_stake_other"] for r in rb), other_hit=sum(r["n_marked_other"] for r in rb)))
    hits = [dict(arm=r["arm"], task=r["task"], round=r["round"], id=r["id"], which=r["which"],
                 question=r["text"], answer=r["answer"], strong=r["gold_strong"],
                 pattern=lab["labels"][f"{r['arm']}|{r['task']}|{r['id']}"])
            for r in rows if r["tier"] == "robust" and r["gold_hit"]]
    return dict(summary=summary, hits=hits, patterns=lab["patterns"])


FIRST = "first version (claims)"
R49R = "bmb-e-contenders-resume__01dba03b96"


def first_version() -> list[dict]:
    """The first contender loop (configs 49/50: yes/no claims with expects tables, 3 of up to 6
    tested a round, 8 rounds). recx4 = config 49 rounds 1-4 + its resume for rounds 5-8; the other
    five tasks from config 50."""
    jobs = [([R49, R49R], "recx4bsaa5zoxy3nv")] + [([R50], t) for t in
                                                  ("hb048", "hb028", "hb041", "recsvhviava5okg19", "hb003")]
    return [claims_run(runs, task) for runs, task in jobs]


def claims_run(runs: list[str], task: str) -> dict:
    ev, cur = [], 1
    for run in runs:  # number rounds across the files: an event belongs to the round after the last done
        for e in events(run, task):
            e["_r"] = e.get("round") or cur
            if e["kind"] == "round.done":
                cur = e["round"] + 1
            ev.append(e)
    last = Path(f"{P}{runs[-1]}")
    sc = next((json.loads(x) for x in (last / "scores.jsonl").open() if json.loads(x)["task_id"] == task), {})
    pr = next((json.loads(x) for x in (last / "predictions.jsonl").open() if json.loads(x)["task_id"] == task), {})
    fin = [e for e in ev if e["kind"] == "sheldon.final"][-1]
    H, O = hyps(fin), {o["id"]: o for o in fin["observations"]}
    cl = fin.get("claims") or []
    C = {c["id"]: c for c in (cl if isinstance(cl, list) else cl.values())}
    cost: dict = {}
    for e in ev:
        if e["kind"] == "llm":
            cost[e["_r"]] = cost.get(e["_r"], 0) + ((e.get("usage") or {}).get("cost_usd", 0) or 0)
    listed = [e for e in ev if e["kind"] == "contenders.listed"]
    rounds, prev = [], len(listed[0]["added"]) if listed else 0
    for r in sorted({e["round"] for e in ev if e["kind"] == "round.done"}):
        rv = [e for e in ev if e.get("round") == r]
        live = next((e["live"] for e in rv if e["kind"] == "contenders.round"), {})
        n_live = sum(len(v) for v in live.values())
        pick = next((e for e in rv if e["kind"] == "contenders.pick"), {})
        written = next((e for e in rv if e["kind"] == "contenders.claims"), {})
        tests = []
        for cid in pick.get("picked", []):
            c = C.get(cid, {})
            o = O.get(c.get("observation") or "", {})
            res = c.get("status", "")
            against = [H[p]["subject"] for p, x in c.get("expects", {}).items()
                       if p in H and res in ("true", "false") and str(x).lower() in ("true", "false")
                       and str(x).lower() != res]
            sc0 = (pick.get("scores", {}).get(cid) or [0])[0]
            tests.append(dict(id=cid, question=c.get("text", ""), method=c.get("test", ""), which=False,
                              answer=res, status="unclear" if res == "unclear" else "done",
                              tier=o.get("tier", ""), expected=sc0,
                              rule=(c.get("true_if") if res == "true" else c.get("false_if") if res == "false" else ""),
                              out=against, weak=[]))
        rounds.append(dict(
            round=r, live_start=prev, live_end=n_live or prev, written=len(written.get("claims", [])),
            which=0, grades={}, tests=tests,
            removed=[H[p]["subject"] for e in rv if e["kind"] == "contenders.whittle" for p in e["removed"] if p in H],
            reopened=[], added=sum(len(e["added"]) for e in rv if e["kind"] == "contenders.listed") if r > 1 else 0,
            conflicts=len([e for e in rv if e["kind"] == "contenders.conflict"]), soft=[],
            cost=round(cost.get(r, 0), 4)))
        prev = n_live or prev
    added_at = {}
    for i, e in enumerate(listed):
        for p in e["added"]:
            added_at.setdefault(p, 0 if i == 0 else e["round"])
    out_at = {p: e["round"] for e in ev if e["kind"] == "contenders.whittle" for p in e["removed"]}

    def by(h):
        m = re.search(r"removed by (\S+)", h.get("reason", ""))
        return m.group(1).rstrip(":") if m else ""
    pieces = [dict(name=h["subject"], kind=h.get("kind", ""), live=h.get("status") != "shelved",
                   why=h.get("reason", "")[:200], added_round=added_at.get(pid, 0),
                   out_round=out_at.get(pid), out_by=by(h) if pid in out_at else "")
              for pid, h in H.items() if h.get("group")]
    return dict(arm=FIRST, run=" + ".join(runs), task=SHORT.get(task, task), task_id=task,
                gold=GOLD.get(task, ""), answer=str(pr.get("answer") or "")[:200],
                correct=sc.get("correct", sc.get("score")), stop=fin.get("stop_reason"),
                cost=round(sum(cost.values()), 3), rounds=rounds, pieces=pieces)


def one_run(label: str, d: Path, tasks: list[str]) -> list[dict]:
    out = []
    scores = {}
    if (d / "scores.jsonl").exists():
        for line in (d / "scores.jsonl").open():
            x = json.loads(line)
            scores[x["task_id"]] = x
    preds = {}
    if (d / "predictions.jsonl").exists():
        for line in (d / "predictions.jsonl").open():
            x = json.loads(line)
            preds[x["task_id"]] = x
    for f in sorted((d / "traces").glob("*.jsonl")):
        task = f.stem
        if task not in tasks:
            continue
        ev = [json.loads(x) for x in f.open()]
        fin = next((e for e in ev if e["kind"] == "sheldon.final"), None)
        if fin is None:
            continue
        H, O = hyps(fin), {o["id"]: o for o in fin["observations"]}
        T = {t["id"]: t for t in fin.get("atests", [])}
        ends = {e["round"]: e["t"] for e in ev if e["kind"] == "round.done"}

        def rnd_of(t, ends=ends):
            return next((r for r in sorted(ends) if t <= ends[r]), None)
        cost = {}
        for e in ev:
            if e["kind"] == "llm":
                r = rnd_of(e["t"])
                cost[r] = cost.get(r, 0) + ((e.get("usage") or {}).get("cost_usd", 0) or 0)
        listed = [e for e in ev if e["kind"] == "contenders.listed"]
        rounds, prev = [], len(listed[0]["added"]) if listed else 0
        for r in sorted(ends):
            rv = [e for e in ev if e.get("round") == r]
            live = next((e["live"] for e in rv if e["kind"] == "contenders.round"), {})
            n_live = sum(len(v) for v in live.values())
            pick = next((e for e in rv if e["kind"] == "contenders.pick"), {})
            tests = []
            for tid in pick.get("picked", []):
                t = T.get(tid, {})
                o = O.get(t.get("observation", ""), {})
                fired = next((x for x in t.get("rules", []) if x["id"] == t.get("fired")), None)
                tests.append(dict(id=tid, question=t.get("question", ""), method=t.get("method", ""),
                                  which=bool(t.get("blank")), kind=t.get("answer_type", ""),
                                  answer=t.get("answer", ""),
                                  status=t.get("status", ""), tier=o.get("tier", ""),
                                  expected=pick.get("expected", {}).get(tid, 0),
                                  rule=fired["when"] if fired else "",
                                  out=[H[p]["subject"] for p in (fired or {}).get("rule_out", []) if p in H],
                                  weak=[H[p]["subject"] for p in (fired or {}).get("weaken", []) if p in H]))
            written = next((e for e in rv if e["kind"] == "atomic_tests.written"), {})
            rounds.append(dict(
                round=r, live_start=prev, live_end=n_live or prev,
                written=len(written.get("tests", [])), which=len(written.get("which", [])),
                grades=written.get("grades", {}), tests=tests,
                removed=[H[p]["subject"] for e in rv if e["kind"] == "contenders.whittle"
                         for p in e["removed"] if p in H],
                reopened=[e["group"] for e in rv if e["kind"] == "contenders.reopen"],
                added=sum(len(e["added"]) for e in rv if e["kind"] == "contenders.listed") if r > 1 else 0,
                conflicts=len([e for e in rv if e["kind"] == "contenders.conflict"]),
                soft=[e["kind"].split(".")[1] for e in rv if e["kind"].startswith("atomic_tests.")
                      and e["kind"].split(".")[1] in ("few", "repeat", "names_piece", "flat_grades", "uncovered")],
                cost=round(cost.get(r, 0), 4)))
            prev = n_live or prev
        sc, pr = scores.get(task, {}), preds.get(task, {})
        added_at = {}
        for i, e in enumerate(listed):
            for p in e["added"]:
                added_at.setdefault(p, 0 if i == 0 else e["round"])
        out_at = {p: e["round"] for e in ev if e["kind"] == "contenders.whittle" for p in e["removed"]}

        def by(h):
            m = re.search(r"removed by (\S+)", h.get("reason", ""))
            return m.group(1) if m else ""
        pieces = [dict(name=h["subject"], kind=h.get("kind", ""), live=h.get("status") != "shelved",
                       why=h.get("reason", "")[:200], added_round=added_at.get(pid, 0),
                       out_round=out_at.get(pid), out_by=by(h) if pid in out_at else "")
                  for pid, h in H.items() if h.get("group")]
        out.append(dict(arm=label, run=d.name.split("__")[-2] + "__" + d.name.split("__")[-1],
                        task=SHORT.get(task, task), task_id=task,
                        gold=GOLD.get(task, ""), answer=str(pr.get("answer") or "")[:200],
                        correct=sc.get("correct", sc.get("score")), stop=fin.get("stop_reason"),
                        cost=round(sum(cost.values()), 3), rounds=rounds, pieces=pieces))
    return out


def main() -> None:
    out: dict = {"results": atest_results(), "results2": results2()}

    # every task's question and its blank (all real tasks have one blank)
    blanks = []
    for run, task, short in [(R50, "hb041", "hb041"), (R50, "hb028", "hb028"), (R50, "hb048", "hb048"),
                             (R50, "hb003", "hb003"), (R50, "recsvhviava5okg19", "recsvh"),
                             (R49, "recx4bsaa5zoxy3nv", "recx4")]:
        ev = events(run, task)
        fin = final(ev)
        H = hyps(fin)
        blanks.append(dict(task=short, question=question(ev),
                           groups=[dict(name=g, means=d, n=sum(1 for h in H.values() if h.get("group") == g))
                                   for g, d in fin["groups"].items()]))
    out["blanks"] = blanks

    # running example: hb041
    ev = events(R50, "hb041")
    fin = final(ev)
    H, O = hyps(fin), {o["id"]: o for o in fin["observations"]}
    rounds = []
    for r in sorted({e["round"] for e in ev if e["kind"] == "contenders.round"}):
        rv = [e for e in ev if e.get("round") == r]
        pick = next(e for e in rv if e["kind"] == "contenders.pick")
        rounds.append(dict(
            round=r, picked=pick["picked"], old_scores=pick["scores"],
            removed=[H[p]["subject"] for e in rv if e["kind"] == "contenders.whittle" for p in e["removed"]],
            conflicts=[dict(claim=e["claim"], pieces=[H[p]["subject"] for p in e["pieces"]])
                       for e in rv if e["kind"] == "contenders.conflict"],
            tiers=next((e["tiers"] for e in rv if e["kind"] == "denoise.done"), {}),
            checks=next((e.get("checks", {}) for e in rv if e["kind"] == "denoise.done"), {}),
            live=[H[p]["subject"] for g in next(e for e in rv if e["kind"] == "contenders.round")["live"].values()
                  for p in g]))
    out["hb041"] = dict(
        question=question(ev), group=list(fin["groups"].items())[0],
        pieces=[h["subject"] for h in H.values() if h.get("group")],
        claims=[claim(c, H, O) for c in fin["claims"]],
        obs_of={c["id"]: c.get("observation", "") for c in fin["claims"]},
        rounds=rounds, stop=fin.get("stop_reason"), cost=cost(ev), answer="")
    for line in (Path(f"{P}{R50}") / "predictions.jsonl").open():
        p = json.loads(line)
        if p["task_id"] == "hb041":
            out["hb041"]["answer"] = str(p.get("answer") or "")[:160]

    # grades: hb028 config 52 claims, all written at one level
    ev = events(R52, "hb028")
    fin = final(ev)
    H, O = hyps(fin), {o["id"]: o for o in fin["observations"]}
    cl = {c["id"]: c for c in fin["claims"]}
    lv = [e for c in fin["claims"] for e in c["expects"].values()]
    out["hb028"] = dict(question=question(ev), claims=[claim(cl[i], H, O) for i in ("c2", "c7")],
                        counts=dict(must=sum(1 for e in lv if str(e).startswith("must")),
                                    likely=sum(1 for e in lv if str(e).startswith("likely")),
                                    dash=sum(1 for e in lv if e == "–")),
                        tested=sum(1 for e in ev if e["kind"] == "contenders.test"),
                        rounds=len({e["round"] for e in ev if e["kind"] == "contenders.round"}),
                        kinds=[dict(piece=h["subject"], kind=h.get("kind", "")) for h in H.values()
                               if h.get("group") and h.get("form") != "none"])

    # kinds: hb048 without kinds (config 50) and with (config 52)
    def kind_list(run: str) -> list[dict]:
        fin = final(events(run, "hb048"))
        return [dict(piece=h["subject"], kind=h.get("kind", "")) for h in hyps(fin).values()
                if h.get("group") and h.get("form") != "none"]
    out["hb048_off"] = kind_list(R50)
    out["hb048_on"] = kind_list(R52)

    html = (HERE / "template.html").read_text().replace("__DATA__", json.dumps(out).replace("</", "<\\/"))
    (HERE / "index.html").write_text(html)
    (HERE / "data.json").write_text(json.dumps(out, indent=1))
    print("wrote index.html,", len(html) // 1024, "KB")


if __name__ == "__main__":
    main()
