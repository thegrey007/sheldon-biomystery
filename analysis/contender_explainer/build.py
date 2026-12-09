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


def _usd(e: dict) -> float:
    """What one trace event cost: an API call (`llm`) or a Claude Code CLI step (`engine.claude_cli`, list price)."""
    if e["kind"] == "llm":
        return (e.get("usage") or {}).get("cost_usd", 0) or 0
    return (e.get("usd", 0) or 0) if e["kind"] == "engine.claude_cli" else 0


def cost(ev: list[dict]) -> float:
    return round(sum(_usd(e) for e in ev), 3)


def claim(c: dict, H: dict, O: dict) -> dict:
    o = O.get(c.get("observation") or "", {})
    return dict(id=c["id"], round=c["round"], status=c["status"], text=c["text"], test=c["test"],
                true_if=c["true_if"], false_if=c["false_if"],
                expects={H[p]["subject"]: e for p, e in c["expects"].items() if p in H},
                tier=o.get("tier", ""), finding=o.get("content", ""))


# -- results of the atomic-test runs (configs 55 / 56) ----------------------------------------------

GOLD = {"hb048": "diphenhydramine", "hb028": "type 2 diabetes (diabetic cardiomyopathy)",
        "recx4bsaa5zoxy3nv": "MBNL1 knockdown", "hb041": "tomato", "recsvhviava5okg19": "SBS3",
        "hb003": "ITGAV", "rectaxd8eganpl4lw": "77%", "reccslfjnjcfdpgak": "10",
        "hb047": "Sample_1, 2, 3, 7, 8, 9", "hb050": "aquaculture nutrients (N, P)"}
SHORT = {"recx4bsaa5zoxy3nv": "recx4", "recsvhviava5okg19": "recsvh", "reccslfjnjcfdpgak": "reccsl",
         "rectaxd8eganpl4lw": "rectax"}


def tag_runs(label: str, tag: str) -> list[dict]:
    """Every task of every run folder with this tag, the latest folder winning per task."""
    out = []
    runs = sorted(Path(ROOT / "runs").glob(f"biomysterybench__sheldon__full__{tag}__*"),
                  key=lambda x: x.stat().st_mtime)
    seen = {}  # task -> latest run folder that finished it
    for d in runs:
        for f in (d / "traces").glob("*.jsonl"):
            if '"round.done"' in f.read_text():  # skip finalize-only replays (resumed with 0 rounds)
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


BAYES_ARMS = (("60a prune", "bmb-e-atests-bayes-prune"), ("60b rank only", "bmb-e-atests-bayes-rank"),
              ("60c none + widen", "bmb-e-atests-bayes-widen"), ("60d judge rewrites", "bmb-e-atests-bayes-judge-rewrite"),
              ("60e judge dials", "bmb-e-atests-bayes-judge-dials"),
              ("61 row judge + new finalize", "bmb-e-atests-final"),
              ("62a conservative, capped", "bmb-e-atests-final-a"), ("62b whole table, capped", "bmb-e-atests-final-b"),
              ("70b 62a + data guide (CLI)", "bmb-e-guide-strict-cli"),
              ("71 70b until ≤10 live (CLI)", "bmb-e-guide-until10-cli"))
GOLD_MATCH = {"hb048": lambda s: s == "diphenhydramine", "hb028": lambda s: "diabet" in s,
              "recx4bsaa5zoxy3nv": lambda s: "mbnl1" in s, "hb041": lambda s: s == "tomato",
              "recsvhviava5okg19": lambda s: s == "sbs3", "hb003": lambda s: s in ("itgav", "f3"),
              "rectaxd8eganpl4lw": lambda s: s.strip() in ("77%", "77"), "reccslfjnjcfdpgak": lambda s: s.strip() == "10",
              "hb047": lambda s: s == "sample_1, sample_2, sample_3, sample_7, sample_8, sample_9",
              "hb050": lambda s: any(k in s for k in ("nutrient", "nitrogen", "nitrate", "ammon", "phosph", "aquacult"))}


def results3() -> list[dict]:
    """Configs 60a-60e: Bayesian chances (prune, rank only, none + widen, rule judge)."""
    out = []
    for label, tag in BAYES_ARMS:
        out += tag_runs(label, tag)
    order = [a for a, _ in BAYES_ARMS]
    out.sort(key=lambda r: (r["task_id"], order.index(r["arm"]) if r["arm"] in order else 99))
    return out


#: Results 4: 62a and the data-guide runs, each from its own run folder (run 70 was stopped in round 1: no answers)
GUIDE_RUNS = (("62a conservative, capped", "bmb-e-atests-final-a__1e1e37bff6"),
              ("70b 62a + data guide (CLI)", "bmb-e-guide-strict-cli__5692149b5c"),
              ("71 70b until ≤10 live (CLI)", "bmb-e-guide-until10-cli__9a0f085030"),
              ("72 70b + test log, robust only, 8 of 12 (CLI)", "bmb-e-testlog-cli__08646ddac4"),
              ("73 72 + fixed-trust picker, rule out 0.3, favoured x1.25 (CLI)", "bmb-e-favoured-cli__b90d949849"))


def results4() -> list[dict]:
    """62a vs 70b (62a + data guide) vs 71 (70b run on until 10 or fewer live), the 6 tasks each."""
    out = []
    for label, run in GUIDE_RUNS:
        d = Path(f"{P}{run}")
        out += one_run(label, d, [f.stem for f in (d / "traces").glob("*.jsonl")
                                  if "." not in f.stem and '"round.done"' in f.read_text()])
    order, tasks = [a for a, _ in GUIDE_RUNS], list(GOLD)
    out.sort(key=lambda r: (order.index(r["arm"]), tasks.index(r["task_id"]) if r["task_id"] in tasks else 99))
    return out


#: Results 5: config 74 on 16 tasks (our 6 + 10 from Mete's exp179 / exp180 audit), with 73 on our 6
RESULTS5_RUNS = (("74 73 + names are not copies (CLI)", "bmb-e-entities-cli__3d907264ca"),
                 ("73 72 + fixed-trust picker, rule out 0.3, favoured x1.25 (CLI)", "bmb-e-favoured-cli__b90d949849"))
RESULTS5_TASKS = ("hb048", "hb028", "recx4bsaa5zoxy3nv", "hb041", "recsvhviava5okg19", "hb003",
                  "rectaxd8eganpl4lw", "rece8yuamgclcpj9i", "hb017", "hb050", "reccslfjnjcfdpgak", "hb047",
                  "recmp75e1chtpzx3c", "hb024", "recaikavdwoimjy3b", "hb025")


def results5() -> dict:
    """Run 74 (and 73 where it ran) per task, plus Mete's plain-SHELDON and direct shares right per task."""
    runs = []
    for label, run in RESULTS5_RUNS:
        d = Path(f"{P}{run}")
        if not d.exists():
            continue
        runs += one_run(label, d, [f.stem for f in (d / "traces").glob("*.jsonl")
                                   if "." not in f.stem and '"round.done"' in f.read_text()])
    order = [a for a, _ in RESULTS5_RUNS]
    runs.sort(key=lambda r: (order.index(r["arm"]), RESULTS5_TASKS.index(r["task_id"])
                             if r["task_id"] in RESULTS5_TASKS else 99))
    base = json.loads((Path(__file__).parent / "mete_baseline.json").read_text())["tasks"]
    return {"runs": runs, "tasks": [SHORT.get(t, t) for t in RESULTS5_TASKS],
            "baseline": {SHORT.get(t, t): base.get(t) for t in RESULTS5_TASKS}}


#: Results 6: config 75 (multiple-choice tests, all run; fixed list) on 10 tasks, with 74 on the same 10
RESULTS6_RUNS = (("75 multiple choice, fixed list (CLI)", "bmb-e-mcq-cli__24237a1d5e"),
                 ("75 multiple choice, fixed list (CLI)", "bmb-e-mcq-cli__8098a429e9"),
                 ("74 73 + names are not copies (CLI)", "bmb-e-entities-cli__3d907264ca"))
RESULTS6_TASKS = ("hb048", "hb028", "recx4bsaa5zoxy3nv", "hb041", "recsvhviava5okg19", "hb003",
                  "rectaxd8eganpl4lw", "hb050", "reccslfjnjcfdpgak", "hb047")


def issues(d: Path, task: str, correct) -> dict:
    """What went on in one run-75 task: where the leader and the right answer ended, how much the
    judge and the checks moved things, and every test that pushed the right answer down."""
    ev = [json.loads(x) for x in (d / "traces" / f"{task}.jsonl").open()]
    fin = next(e for e in ev if e["kind"] == "sheldon.final")
    H = {h["id"]: h["subject"] for h in fin["hypotheses"] if h.get("group")}
    match = GOLD_MATCH.get(task, lambda s: False)
    gold = {pid for pid, n in H.items() if match((n or "").lower())}
    ups = [e for e in ev if e["kind"] == "bayes.update"]
    end = {pid: v for g in ups[-1]["chances"].values() for pid, v in g.items()} if ups else {}
    groups = ups[-1]["chances"] if ups else {}
    gg = next((g for g, c in groups.items() if gold & set(c)), next(iter(groups), ""))
    c = groups.get(gg, {})
    order = sorted(c, key=lambda x: -c[x])
    lead = order[0] if order else ""
    gbest = max((p for p in gold if p in c), key=lambda p: c[p], default="")
    tied = [H[p] for p in order if c[p] == c[lead]] if lead else []
    rel = [e for e in ev if e["kind"] == "bayes.reliability"]
    jv = [e for e in ev if e["kind"] == "rule_judge.verdict"]
    runs = [e for e in ev if e["kind"] == "atomic_tests.run"]
    T = {t["id"]: t for t in fin.get("atests", [])}
    pred = next((json.loads(x) for x in (d / "predictions.jsonl").open() if json.loads(x)["task_id"] == task), {})
    ans = str(pred.get("answer") or "")
    down = []
    for t in T.values():
        row = t.get("judged_row") or {}
        r = t.get("reliability", 0) or 0
        w = min((row.get(p, 1) for p in gold), default=1)
        if gold and w < 1 and r > 0:
            down.append(dict(id=t["id"], round=t.get("round"), question=t.get("question", ""),
                             measures=t.get("measures", ""), picked=(t.get("answer") or "")[:220],
                             w=w, r=round(r, 3), factor=round(r * w + 1 - r, 3),
                             because=((t.get("judge") or {}).get("because") or "")[:260]))
    trail = [dict(round=u.get("round"), lead=round(max(u["chances"].get(gg, {0: 0}).values()), 4),
                  gold=round(max((u["chances"].get(gg, {}).get(p, 0) for p in gold), default=0), 4))
             for u in ups]
    return dict(task=SHORT.get(task, task), correct=correct, n=len(c), gold=GOLD.get(task, ""),
                lead=H.get(lead, ""), lead_ch=round(c.get(lead, 0), 4), tied=len(tied),
                gold_name=H.get(gbest, "") if gbest else "", gold_ch=round(c.get(gbest, 0), 4) if gbest else None,
                gold_rank=order.index(gbest) + 1 if gbest else None,
                gold_listed=bool(gold), gold_gone=bool(gold) and not gbest,
                flat=round(1 / len(c), 4) if c else 0,
                judged=len(jv), kept=sum(1 for e in jv if not e.get("applied")),
                mean_r=round(sum(e["reliability"] for e in rel) / max(1, len(rel)), 2),
                artifact=sum(1 for e in rel if e["tier"] == "artifact"),
                robust=sum(1 for e in rel if e["tier"] == "robust"),
                unclear=sum(1 for e in runs if e["status"] == "unclear" or not e["rule"]), tests=len(runs),
                follows=bool(lead) and H[lead].strip().lower() in ans.lower(), answer=ans[:120],
                trail=trail, down=sorted(down, key=lambda x: x["factor"]))


def results6() -> dict:
    """Run 75 (two run folders) and run 74 on the same 10 tasks, plus what went wrong in 75."""
    runs, iss = [], []
    for label, run in RESULTS6_RUNS:
        d = Path(f"{P}{run}")
        if not d.exists():
            continue
        done = [f.stem for f in (d / "traces").glob("*.jsonl")
                if "." not in f.stem and '"round.done"' in f.read_text() and f.stem in RESULTS6_TASKS]
        got = one_run(label, d, done)
        runs += got
        if label.startswith("75"):
            iss += [issues(d, r["task_id"], r["correct"]) for r in got]
    order = list(dict.fromkeys(a for a, _ in RESULTS6_RUNS))
    runs.sort(key=lambda r: (order.index(r["arm"]), RESULTS6_TASKS.index(r["task_id"])))
    tasks = [SHORT.get(t, t) for t in RESULTS6_TASKS]
    iss.sort(key=lambda x: tasks.index(x["task"]))
    base = json.loads((Path(__file__).parent / "mete_baseline.json").read_text())["tasks"]
    return {"runs": runs, "tasks": tasks, "issues": iss,
            "baseline": {SHORT.get(t, t): base.get(t) for t in RESULTS6_TASKS}}


def bayes_trail(d: Path, ev: list[dict], fin: dict) -> dict:
    """Chances replayed with the real `bayes` code: per round the chances at its start, after each
    test (in pick order) and at its end, plus what each test did to each candidate."""
    import sys  # noqa: PLC0415
    from types import SimpleNamespace  # noqa: PLC0415

    sys.path.insert(0, str(ROOT))
    from sheldon.methods.sheldon import bayes  # noqa: PLC0415
    from sheldon.methods.sheldon.state import State  # noqa: PLC0415

    cfg = json.loads((d / "config.json").read_text())["config"]
    params = cfg.get("method_params") or cfg.get("params") or {}
    st = State.restore(fin)
    st.contenders_on = True
    run = SimpleNamespace(state=st, param=lambda k, dflt=None: params.get(k, dflt), round=0)
    H = {h.id: h for h in st.hypotheses.values() if h.group}
    pruned = {e["piece"]: e["round"] for e in ev if e["kind"] == "bayes.prune"}
    added_at, first = {}, True
    for e in ev:
        if e["kind"] == "contenders.listed":
            for pid in e["added"]:
                added_at.setdefault(pid, 0 if first else e["round"])
            first = False
    restart = dict(st.restart)
    rel = {t.id: t.reliability for t in st.atests.values()}
    picks = {e["round"]: e["picked"] for e in ev if e["kind"] == "contenders.pick"}
    gold = [pid for pid, h in H.items() if GOLD_MATCH.get(fin.get("task", ""), lambda s: False)((h.subject or "").lower())]

    def state_at(r: int, done: set[str], after_prune: bool) -> dict[str, float]:
        for pid, h in H.items():
            gone = pid in pruned and (pruned[pid] < r or (after_prune and pruned[pid] == r))
            h.status = "shelved" if gone or added_at.get(pid, 0) > r else "tested"
        st.restart = {g: x for g, x in restart.items() if x <= r}
        for t in st.atests.values():
            t.reliability = rel[t.id] if t.id in done else -1.0
        ch = bayes.chances(run)
        return {H[p].subject: round(v, 4) for p, v in ch.items() if p in H}

    rounds, done = {}, set()
    wk, wo = float(params.get("bayes_weaken", 0.35)), float(params.get("bayes_rule_out", 0.05))
    for r in sorted(picks):
        start = state_at(r, done, False)
        steps = []
        for tid in picks[r]:
            t = st.atests.get(tid)
            if t is None or not t.fired or rel.get(tid, -1) <= 0:
                steps.append(dict(test=tid, counted=False))
                continue
            before = state_at(r, done, False)
            done.add(tid)
            after = state_at(r, done, False)
            fired = next(x for x in bayes.rules_of(t) if x["id"] == t.fired)
            others = [x for x in bayes.rules_of(t) if x["id"] != t.fired]
            rowmode = bayes.row_mode(run)
            moves = []
            for pid, h in H.items():
                if h.subject not in after or h.subject not in before or before[h.subject] <= 0:
                    continue
                f = after[h.subject] / before[h.subject]
                if rowmode:
                    w = bayes.row_weight(t, pid, wk, wo)
                    how = (f"row {w:g}" + (" (judge's row)" if t.judged_row else "")) if w != 1 else \
                        ("row 1 (judge's row)" if t.judged_row else "row 1")
                else:
                    how = ("rules out" if pid in fired["rule_out"] else "weakens" if pid in fired["weaken"] else
                           "kept where another answer hits it" if any(pid in x["rule_out"] + x["weaken"] for x in others)
                           else "untouched")
                if abs(f - 1) > 0.02:
                    moves.append(dict(name=h.subject, factor=round(f, 3), how=how))
            moves.sort(key=lambda m: -abs(m["factor"] - 1))
            steps.append(dict(test=tid, counted=True, r=round(rel[tid], 2), agree=t.agree, after=after, moves=moves,
                              judge=t.judge or {}))
        # tests tiered in this round but checked later (e.g. the final pass) are added at the end
        for t in st.atests.values():
            if int(t.round) == r and t.id not in done and rel.get(t.id, -1) > 0 and t.id not in picks[r]:
                done.add(t.id)
        end = state_at(r, done, True)
        rounds[r] = dict(start=start, steps=steps, end=end)
    for h in H.values():
        h.status = "tested"
    return dict(rounds=rounds, gold=[H[p].subject for p in gold])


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


def finalize_step(ev: list[dict], H: dict, pieces: list[dict], answer: str, cost: float) -> dict | None:
    """The closing call as one more round: the chances it was shown (the last `bayes.update`), every
    command it ran with the output's summary, and which candidate its answer is. Finalize picks an
    answer; it does not update the chances."""
    last = max((i for i, e in enumerate(ev) if e["kind"] == "round.done"), default=None)
    if last is None:
        return None
    tail = ev[last:]
    up = [e for e in tail if e["kind"] == "bayes.update"] or [e for e in ev[:last] if e["kind"] == "bayes.update"][-1:]
    shown = {H[p]["subject"]: round(v, 4) for g in (up[-1]["chances"].values() if up else [])
             for p, v in g.items() if p in H}
    calls = [u for e in tail if e["kind"] == "llm" and e.get("tag") == "finalize"
             for u in (e.get("tool_use") or []) if not u["name"].startswith("submit")]
    outs = [e for e in tail if e["kind"] == "tool"]
    cmds = [dict(tool=u["name"], cmd=str((u.get("input") or {}).get("command") or json.dumps(u.get("input")))[:4000],
                 out=str(o.get("summary", ""))[:3000] if o else "", ok=bool(o.get("ok")) if o else None)
            for u, o in zip(calls, outs + [None] * (len(calls) - len(outs)))]
    a = answer.strip().lower()
    names = list(shown) or [p["name"] for p in pieces]
    pick = next((n for n in names if n.lower() == a), None) or \
        next((n for n in sorted(names, key=lambda n: -shown.get(n, 0)) if a and (n.lower() in a or a in n.lower())), None)
    judged = [e for e in tail if e["kind"] == "rule_judge.verdict"]
    return dict(chances=shown, commands=cmds, pick=pick, judged=len(judged),
                rechecked=sum(len(e.get("checked", [])) for e in tail if e["kind"] == "denoise.pass"),
                cost=round(cost, 4))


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
            if e["kind"] in ("llm", "engine.claude_cli"):
                r = rnd_of(e["t"])
                cost[r] = cost.get(r, 0) + _usd(e)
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
        bt = None
        if any(e["kind"] == "bayes.update" for e in ev):
            bt = bayes_trail(d, ev, dict(fin, task=task))
            for x in rounds:
                b = bt["rounds"].get(x["round"])
                if b:
                    x["bayes"] = b
                    by_test = {s["test"]: s for s in b["steps"]}
                    for t in x["tests"]:
                        t["bayes"] = by_test.get(t["id"])
        fz = [e for e in ev if e["kind"] == "finalize"]
        fin_reason = (fz[-1].get("reason") or "") if fz else ""
        fin_conf = fz[-1].get("confidence") if fz else None
        fstep = finalize_step(ev, H, pieces, str(pr.get("answer") or ""), cost.get(None, 0)) if bt else None
        out.append(dict(arm=label, run=d.name.split("__")[-2] + "__" + d.name.split("__")[-1], bayes=bool(bt),
                        final_reason=fin_reason, final_confidence=fin_conf, finalize=fstep,
                        gold_names=bt["gold"] if bt else [],
                        task=SHORT.get(task, task), task_id=task,
                        gold=GOLD.get(task, ""), answer=str(pr.get("answer") or "")[:200],
                        correct=sc.get("correct", sc.get("score")), stop=fin.get("stop_reason"),
                        cost=round(sum(cost.values()), 3), rounds=rounds, pieces=pieces))
    return out


NOW_TAG, NOW_TASK = "bmb-e-atests-two-kinds", "hb041"


def _scores(t: dict, live: set[str], H: dict) -> tuple[float, float]:
    """A test's expected removal under equal odds: today's score (pick_score: removal) and the
    half-cut score (survive: each rule's term x (1 - share of the group it touches))."""
    groups = [t["blank"]] if t.get("blank") else list(dict.fromkeys(
        H[p]["group"] for r in t["rules"] for p in r["rule_out"] + r["weaken"] if p in H))
    pr = {r["id"]: 0.0 for r in t["rules"]}
    for g in groups:
        lv = [p for p in live if H.get(p, {}).get("group") == g]
        for p in lv:
            keep = [r for r in t["rules"] if p not in r["rule_out"] and p not in r["weaken"]]
            for r in keep:
                pr[r["id"]] += 1 / len(lv) / len(keep)
    pr = {k: v / len(groups) for k, v in pr.items()} if groups else pr
    old = new = 0.0
    for r in t["rules"]:
        hit = (set(r["rule_out"]) | set(r["weaken"])) & live
        f = {}
        for g in groups:
            lv = [p for p in live if H.get(p, {}).get("group") == g]
            f[g] = len([p for p in lv if p in hit]) / max(len(lv), 1)
        for p, w in [(p, 1.0) for p in r["rule_out"]] + [(p, 0.5) for p in r["weaken"]]:
            if p in live:
                old += w * pr[r["id"]]
                new += w * pr[r["id"]] * (1 - f.get(H[p]["group"], 0))
    return round(old, 3), round(new, 3)


def current_example() -> dict:
    """The running example of the How it works tab: one task of config 58a (yes/no + category
    tests, half-cut pick score, writer guidance), round by round."""
    runs = sorted(Path(ROOT / "runs").glob(f"biomysterybench__sheldon__full__{NOW_TAG}__*"),
                  key=lambda x: x.stat().st_mtime)
    f = next((d / "traces" / f"{NOW_TASK}.jsonl" for d in reversed(runs)
              if (d / "traces" / f"{NOW_TASK}.jsonl").exists()), None)
    if f is None:
        return {}
    ev = [json.loads(x) for x in f.open()]
    fin = next((e for e in ev if e["kind"] == "sheldon.final"), None)
    if fin is None:
        return {}
    H, O = hyps(fin), {o["id"]: o for o in fin["observations"]}
    name = lambda ids: [H[p]["subject"] for p in ids if p in H]  # noqa: E731
    T = {t["id"]: t for t in fin["atests"]}
    rounds, end = [], set()
    for e in [e for e in ev if e["kind"] == "contenders.round"]:
        r = e["round"]
        rv = [x for x in ev if x.get("round") == r]
        # the event's live set is taken after the round's removals: start = last round's end + new
        live = end | {p for x in ev if x["kind"] == "contenders.listed" and x["round"] == r for p in x["added"]}
        end = {p for g in e["live"].values() for p in g}
        pick = next((x for x in rv if x["kind"] == "contenders.pick"), {})
        tests = []
        for t in [t for t in fin["atests"] if int(t["round"]) == r]:
            old, new = _scores(t, live, H)
            o = O.get(t.get("observation", ""), {})
            tests.append(dict(
                id=t["id"], kind=t.get("answer_type", ""), question=t["question"], method=t["method"],
                rules=[dict(id=x["id"], when=x["when"], out=name(x["rule_out"]), weak=name(x["weaken"]))
                       for x in t["rules"]],
                old=old, new=new, logged=pick.get("expected", {}).get(t["id"]), picked=t["id"] in pick.get("picked", []),
                answer=t.get("answer", ""), fired=t.get("fired", ""), tier=o.get("tier", ""), status=t["status"],
                checks=next((x.get("checks", {}).get(t.get("observation", ""), []) for x in rv
                             if x["kind"] == "denoise.done"), [])))
        rounds.append(dict(
            round=r, live=name(sorted(live, key=lambda p: int(p[1:]))), tests=tests,
            picked=pick.get("picked", []), short=any(x["kind"] == "contenders.pick_short" for x in rv),
            removed=name(p for x in rv if x["kind"] == "contenders.whittle" for p in x["removed"]),
            strikes=[dict(test=x["claim"], piece=H[x["piece"]]["subject"], n=len(x["strikes"]))
                     for x in rv if x["kind"] == "contenders.strike"],
            reopen=[x["why"] for x in rv if x["kind"] == "contenders.reopen"],
            added=name(p for x in ev if x["kind"] == "contenders.listed" and x["round"] == r + 1 and r > 0
                       for p in x["added"]),
            dropped=[x["question"] for x in rv if x["kind"] == "atomic_tests.kind_dropped"]))
    pred = {}
    for line in (f.parents[1] / "predictions.jsonl").open() if (f.parents[1] / "predictions.jsonl").exists() else []:
        x = json.loads(line)
        if x["task_id"] == NOW_TASK:
            pred = x
    sc = {}
    if (f.parents[1] / "scores.jsonl").exists():
        for line in (f.parents[1] / "scores.jsonl").open():
            x = json.loads(line)
            if x["task_id"] == NOW_TASK:
                sc = x
    return dict(task=NOW_TASK, run=f.parents[1].name.split("__")[-1], question=question(ev),
                group=list(fin["groups"].items())[0], rounds=rounds, stop=fin.get("stop_reason"),
                answer=str(pred.get("answer") or ""), correct=sc.get("correct", sc.get("score")),
                cost=round(cost(ev), 3), gold=GOLD.get(NOW_TASK, ""))


ARM_LABEL = {"atests-final": "61", "atests-final-a": "62a", "atests-final-b": "62b", "guide-strict-cli": "70b",
             "guide-until10-cli": "71", "testlog-cli": "72", "atests-bayes-prune": "60a", "atests-bayes-rank": "60b",
             "atests-bayes-widen": "60c", "atests-bayes-judge-rewrite": "60d", "atests-bayes-judge-dials": "60e"}


def narrowing() -> dict:
    """`replay_narrowing.py`'s grid, compact: every setting and, per recorded run, [live, start, lost, rank]."""
    p = Path(__file__).parent / "replay_narrowing.json"
    if not p.exists():
        return {}
    d = json.loads(p.read_text())
    first = d["rows"][0]["runs"]
    runs = [{"arm": ARM_LABEL.get(r["arm"], r["arm"]), "task": r["task"][:6], "judged": r["judged"]} for r in first]
    rows = [{"s": r["scheme"], "c": r["cap"], "p": r["prune"], "b": r["robust"],
             "x": [[x["live"], x["start"], int(x["lost"]), x["rank"]] for x in r["runs"]]} for r in d["rows"]]
    return {"runs": runs, "rows": rows, "schemes": d["schemes"]}


def main() -> None:
    out: dict = {"results": atest_results(), "results2": results2(), "results3": results3(), "results4": results4(), "results5": results5(), "results6": results6(),
                 "narrowing": narrowing(), "now": current_example()}
    guide = ROOT / "analysis" / "data_guide" / "compare.json"
    out["guide"] = json.loads(guide.read_text())["rows"] if guide.exists() else []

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
