"""SHELDON vs the contender loop (arm 3): traces -> data.json, filled into template.html -> index.html.

Every number and quote on the page comes from the run folders below. The hand-made part is
LABELS (which recx4 SHELDON hypotheses are multi-part or name no answer); everything else is
computed. Statements are copied from `sheldon.final` verbatim.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "runs"
P = "biomysterybench__sheldon__full__"
RECX4 = "recx4bsaa5zoxy3nv"

SHELDON_RECX4 = ["bmb-e-denoise__9758a9282f", "bmb-e-denoise-fixed__f0738fdd7d", "bmb-e-reject__73e9c8b2e1",
                 "bmb-e-decay__89701f9b57", "bmb-e-support__c9576eab6a", "bmb-e-prove__110239b2f6",
                 "bmb-e-atomic__53c4e29211"]
SHELDON_HB041 = ["bmb-e-denoise-next__261415caf3", "bmb-e-reject-rest__d512db9425"]
CONT_RECX4 = ["bmb-e-contenders__1ac7e5370e", "bmb-e-contenders-resume__01dba03b96"]  # rounds 1-4, 5-8
CONT_HB041 = "bmb-e-contenders-rest__6b1a04f4b9"
SHOWCASE = "bmb-e-reject__73e9c8b2e1"  # the SHELDON recx4 run drawn in full

# recx4 SHELDON showcase: hand labels (read from the statements).
LABELS = {
    "many": {"h3": "names five genes and two reasons in one claim",
             "h16": "\"one of MBNL1, ACTB or ALB\": a yes cannot say which",
             "h24": "gene + splicing route + genome-wide intron rise + immediate-early genes",
             "h2": "gene, isoform, and which isoforms stay flat, all in one"},
    "none": {"h6": "says no candidate falls: names no gene",
             "h10": "says no candidate falls: names no gene",
             "h18": "says no candidate falls: names no gene"},
}
STAGE = {"session": "explore / select / compare / exploit", "candidate_analysis": "test hypotheses",
         "denoise": "denoise", "denoise_judge": "denoise", "claims": "write claims", "claim_test": "test claims",
         "contenders": "list candidates", "finalize": "finalize", "plan": "plan", "merge": "other",
         "expects_check": "write claims"}


def trace(run: str, task: str) -> list[dict]:
    return [json.loads(x) for x in (RUNS / (P + run) / "traces" / f"{task}.jsonl").open()]


def final(ev: list[dict]) -> dict:
    return [e for e in ev if e["kind"] == "sheldon.final"][-1]


def hyps(fin: dict) -> dict:
    h = fin["hypotheses"]
    return {x["id"]: x for x in (h if isinstance(h, list) else h.values())}


def cost(ev: list[dict]) -> float:
    return sum((e.get("usage") or {}).get("cost_usd", 0) or 0 for e in ev if e["kind"] == "llm")


def stages(ev: list[dict]) -> Counter:
    c = Counter()
    for e in ev:
        if e["kind"] == "llm":
            c[STAGE.get((e.get("tag") or "").split(".")[0], "other")] += (e.get("usage") or {}).get("cost_usd", 0) or 0
    return c


def result(run: str, task: str) -> tuple[str, bool]:
    d = RUNS / (P + run)
    ans = next((json.loads(x).get("answer") for x in (d / "predictions.jsonl").open()
                if json.loads(x)["task_id"] == task), "")
    sc = next((json.loads(x) for x in (d / "scores.jsonl").open() if json.loads(x)["task_id"] == task), {})
    return str(ans or ""), bool(sc.get("score"))


def robust_counts(fin: dict) -> tuple[Counter, Counter]:
    sup, ref = Counter(), Counter()
    for o in fin["observations"]:
        if o.get("tier") != "robust":
            continue
        for h, v in (o.get("verdicts") or {}).items():
            if v.get("relation") == "supports":
                sup[h] += 1
            elif v.get("relation") == "refutes":
                ref[h] += 1
    return sup, ref


def sheldon_showcase() -> dict:
    ev = trace(SHOWCASE, RECX4)
    fin, H = final(ev), hyps(final(ev))
    tested = {h: int(r) for r, hs in (fin.get("tested_by_round") or {}).items() for h in hs}
    sup, ref = robust_counts(fin)
    rows = []
    for h in H.values():
        tags = []
        if h["id"] in LABELS["many"]:
            tags.append("many")
        if h["id"] in LABELS["none"]:
            tags.append("none")
        if "MBNL1" not in h["statement"] and "none" not in tags:
            tags.append("off")
        if "not selected" in (h.get("reason") or ""):
            tags.append("skipped")
        rows.append(dict(id=h["id"], born=h["born"], tested=tested.get(h["id"]), text=h["statement"],
                         reason=(h.get("reason") or "")[:260], sup=sup[h["id"]], ref=ref[h["id"]], tags=tags,
                         why=LABELS["many"].get(h["id"]) or LABELS["none"].get(h["id"]) or ""))
    ans, ok = result(SHOWCASE, RECX4)
    stop = fin["stop_reason"]
    return dict(run=SHOWCASE, answer=ans, ok=ok, cost=round(cost(ev), 2), rounds=fin["round"], stop=stop, hyps=rows,
                observations=len(fin["observations"]),
                robust=sum(1 for o in fin["observations"] if o.get("tier") == "robust"))


def contender_trail(parts: list[tuple[str, str, int]]) -> dict:
    """parts: (run, task, first round to take). Returns pieces, rounds of tested claims and removals."""
    pieces, rounds, spend, ans, ok, stop = {}, {}, 0.0, "", False, ""
    for run, task, start in parts:
        ev = trace(run, task)
        fin, H = final(ev), hyps(final(ev))
        C = {c["id"]: c for c in fin["claims"]}
        O = {o["id"]: o for o in fin["observations"]}
        for h in H.values():
            if h.get("group"):
                pieces.setdefault(h["id"], h.get("subject") or h["statement"][:40])
        ends = {e["round"]: e["t"] for e in ev if e["kind"] == "round.done"}
        for e in ev:
            r = e.get("round")
            if r is None or r < start:
                continue
            R = rounds.setdefault(r, dict(round=r, tests=[], removed=[], written=0, cost=0.0, live=[]))
            if e["kind"] == "contenders.claims":
                R["written"] = len(e["claims"])
            elif e["kind"] == "contenders.test":
                c = C[e["claim"]]
                o = O.get(e["observation"], {})
                R["tests"].append(dict(id=c["id"], text=c["text"], outcome=e["outcome"],
                                       tier=o.get("tier", "") if e["outcome"] != "unclear" else "unclear"))
            elif e["kind"] == "contenders.whittle":
                R["removed"] += [H[p].get("subject") for p in e["removed"]]
            elif e["kind"] == "contenders.round":
                R["live"] = [H[p].get("subject") for g in e["live"].values() for p in g]
        for e in ev:  # spend per round
            if e["kind"] != "llm":
                continue
            r = next((k for k in sorted(ends) if e["t"] <= ends[k]), None)
            if r is not None and r >= start:
                rounds[r]["cost"] += (e.get("usage") or {}).get("cost_usd", 0) or 0
        spend += sum(rounds[r]["cost"] for r in rounds if r >= start and r in ends)
        ans, ok = result(run, task)
        stop = fin["stop_reason"]
    out = [rounds[r] for r in sorted(rounds)]
    for r in out:
        r["cost"] = round(r["cost"], 3)
    return dict(pieces=list(pieces.values()), rounds=out, cost=round(sum(r["cost"] for r in out), 2),
                answer=ans, ok=ok, stop=stop)


def sheldon_hb041() -> dict:
    ev = trace(SHELDON_HB041[0], "hb041")
    fin, H = final(ev), hyps(final(ev))
    tested = {h: int(r) for r, hs in (fin.get("tested_by_round") or {}).items() for h in hs}
    rows = [dict(id=h["id"], born=h["born"], tested=tested.get(h["id"]), text=h["statement"],
                 species=any(s in h["statement"].lower() for s in ("tomato", "solanum")))
            for h in H.values()]
    ans, ok = result(SHELDON_HB041[0], "hb041")
    return dict(run=SHELDON_HB041[0], answer=ans, ok=ok, cost=round(cost(ev), 2), rounds=fin["round"], hyps=rows)


def runs_table() -> list[dict]:
    rows = []
    for task, sheldon in ((RECX4, SHELDON_RECX4), ("hb041", SHELDON_HB041)):
        for run in sheldon:
            ev = trace(run, task)
            fin = final(ev)
            ans, ok = result(run, task)
            H = hyps(fin)
            t = [h for hs in (fin.get("tested_by_round") or {}).values() for h in hs]
            rows.append(dict(paradigm="SHELDON", task="recx4" if task == RECX4 else task, run=run.split("__")[0],
                             cost=round(cost(ev), 2), answer=ans, ok=ok, rounds=fin["round"],
                             stop=fin["stop_reason"], hyps=len(H), tested=len(t),
                             skipped=sum(1 for h in H.values() if "not selected" in (h.get("reason") or "")),
                             stages={k: round(v, 4) for k, v in stages(ev).items()}))
    st = Counter()
    for run in CONT_RECX4:
        st += stages(trace(run, RECX4))
    ans, ok = result(CONT_RECX4[1], RECX4)
    rows.append(dict(paradigm="Contenders", task="recx4", run="bmb-e-contenders (8 rounds)",
                     cost=round(sum(cost(trace(r, RECX4)) for r in CONT_RECX4), 2), answer=ans, ok=ok, rounds=8,
                     stop="max_rounds", stages={k: round(v, 4) for k, v in st.items()}))
    ev = trace(CONT_HB041, "hb041")
    ans, ok = result(CONT_HB041, "hb041")
    rows.append(dict(paradigm="Contenders", task="hb041", run="bmb-e-contenders-rest", cost=round(cost(ev), 2),
                     answer=ans, ok=ok, rounds=final(ev)["round"], stop=final(ev)["stop_reason"],
                     stages={k: round(v, 4) for k, v in stages(ev).items()}))
    return rows


def recx4_mentions() -> dict:
    tested = mention = 0
    for run in SHELDON_RECX4:
        fin = final(trace(run, RECX4))
        H = hyps(fin)
        t = [h for hs in (fin.get("tested_by_round") or {}).values() for h in hs]
        tested += len(t)
        mention += sum(1 for h in t if "MBNL1" in H[h]["statement"])
    return dict(tested=tested, mention=mention)


def main() -> None:
    data = dict(
        sheldon_recx4=sheldon_showcase(),
        contender_recx4=contender_trail([(CONT_RECX4[0], RECX4, 1), (CONT_RECX4[1], RECX4, 5)]),
        sheldon_hb041=sheldon_hb041(),
        contender_hb041=contender_trail([(CONT_HB041, "hb041", 1)]),
        runs=runs_table(),
        recx4_mentions=recx4_mentions(),
    )
    out = Path(__file__).with_name("data.json")
    out.write_text(json.dumps(data, indent=1))
    page = Path(__file__).with_name("template.html").read_text()
    blob = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    Path(__file__).with_name("index.html").write_text(page.replace("__DATA__", blob))
    s = data["sheldon_recx4"]
    print(f"-> {out}\nSHELDON recx4 {s['answer']} ${s['cost']}; contenders recx4 {data['contender_recx4']['answer']} "
          f"${data['contender_recx4']['cost']}; mentions {data['recx4_mentions']}")


if __name__ == "__main__":
    main()
