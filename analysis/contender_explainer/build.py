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


def main() -> None:
    out: dict = {}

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
