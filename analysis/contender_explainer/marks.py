"""Score every tested claim (first version: expects tables) and test (atomic: rules) against the
right answer. Writes marks.json (one row per tested item) and prints a summary per arm."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "runs"
pre = "biomysterybench__sheldon__full__"
JOBS = {
    "first version (claims)": [(["bmb-e-contenders__1ac7e5370e", "bmb-e-contenders-resume__01dba03b96"], "recx4bsaa5zoxy3nv")]
    + [(["bmb-e-contenders-rest__6b1a04f4b9"], t) for t in ("hb048", "hb028", "hb041", "recsvhviava5okg19", "hb003")],
    "equal odds": [(["bmb-e-atests-equal__7da66e1dcd"], t) for t in ("hb048", "hb028")]
    + [(["bmb-e-atests-equal__ca05fb0620"], t) for t in ("recx4bsaa5zoxy3nv", "hb041", "recsvhviava5okg19", "hb003")],
    "evidence odds": [(["bmb-e-atests-evidence__89339071e5"], t) for t in ("hb048", "hb028")]
    + [(["bmb-e-atests-evidence__eff944ff45"], t) for t in ("recx4bsaa5zoxy3nv", "hb041", "recsvhviava5okg19", "hb003")],
}
SHORT = {"recx4bsaa5zoxy3nv": "recx4", "recsvhviava5okg19": "recsvh"}


def isgold(task, name):
    n = name.lower().strip()
    return {"hb048": n == "diphenhydramine", "hb028": "diabet" in n, "recx4bsaa5zoxy3nv": "mbnl1" in n,
            "hb041": n == "tomato", "recsvhviava5okg19": n == "sbs3", "hb003": n == "itgav"}[task]


rows = []
for arm, jobs in JOBS.items():
    for runs, task in jobs:
        ev = []
        for r in runs:
            ev += [json.loads(x) for x in (P / f"{pre}{r}" / "traces" / f"{task}.jsonl").open()]
        fin = [e for e in ev if e["kind"] == "sheldon.final"][-1]
        H = fin["hypotheses"]
        H = {x["id"]: x for x in (H if isinstance(H, list) else H.values())}
        O = {o["id"]: o for o in fin["observations"]}
        gold = {p for p, h in H.items() if h.get("group") and isgold(task, h["subject"])}
        rnd = {}
        if arm.startswith("first"):
            for e in ev:
                if e["kind"] == "contenders.test":
                    rnd[e["claim"]] = e["round"]
            cl = fin.get("claims") or []
            items = []
            for c in (cl if isinstance(cl, list) else cl.values()):
                if c["id"] not in rnd:
                    continue
                res = c.get("status")
                ex = {p: str(v).lower() for p, v in c.get("expects", {}).items()}
                stake = {p for p, v in ex.items() if v in ("true", "false")}
                hit = {p for p in stake if res in ("true", "false") and ex[p] != res}
                items.append(dict(id=c["id"], text=c["text"], method=c["test"], answer=res,
                                  cond=f"true if: {c.get('true_if','')} | false if: {c.get('false_if','')}",
                                  gold_entry={H[p]["subject"]: ex.get(p, "–") for p in gold},
                                  stake=stake, hit=hit, strong=hit, obs=c.get("observation") or "",
                                  unclear=res not in ("true", "false")))
        else:
            for e in ev:
                if e["kind"] == "atomic_tests.run":
                    rnd[e["test"]] = e["round"]
            items = []
            for t in fin.get("atests", []):
                if t["id"] not in rnd:
                    continue
                stake = {p for r in t["rules"] for p in r["rule_out"] + r["weaken"]}
                fired = next((r for r in t["rules"] if r["id"] == t.get("fired")), None)
                hit = set((fired or {}).get("rule_out", []) + (fired or {}).get("weaken", []))
                gold_rules = [f"{r['id']}: {r['when']} -> {'OUT' if any(p in r['rule_out'] for p in gold) else 'weaken' if any(p in r['weaken'] for p in gold) else 'keep'}"
                              for r in t["rules"]] if not t.get("blank") else ["which-test: answer names the candidate"]
                items.append(dict(id=t["id"], text=t["question"], method=t["method"], answer=t.get("answer", ""),
                                  cond=" ; ".join(gold_rules)[:600], which=bool(t.get("blank")),
                                  gold_entry={}, stake=stake, hit=hit,
                                  strong=set((fired or {}).get("rule_out", [])), obs=t.get("observation") or "",
                                  unclear=fired is None))
        for it in items:
            o = O.get(it["obs"], {})
            g_stake, g_hit = bool(gold & it["stake"]), bool(gold & it["hit"])
            rows.append(dict(arm=arm, task=SHORT.get(task, task), round=rnd[it["id"]], id=it["id"],
                             which=it.get("which", False), text=it["text"], method=it["method"],
                             answer=str(it["answer"])[:160], cond=it["cond"], tier=o.get("tier", ""),
                             finding=(o.get("content") or "")[:500], gold_listed=bool(gold),
                             gold_stake=g_stake, gold_hit=g_hit, gold_strong=bool(gold & it["strong"]),
                             gold_spared=g_stake and not g_hit and not it["unclear"],
                             unclear=it["unclear"], n_live=len([p for p in H if H[p].get("group")]),
                             n_stake=len(it["stake"]), n_marked_other=len(it["hit"] - gold), n_stake_other=len(it["stake"] - gold)))

(Path(__file__).resolve().parent / "marks.json").write_text(json.dumps(rows, indent=1))
for arm in JOBS:
    R = [r for r in rows if r["arm"] == arm]
    rb = [r for r in R if r["tier"] == "robust"]
    st = [r for r in rb if r["gold_stake"] and not r["unclear"]]
    print(f"\n{arm}: tested {len(R)}, robust {len(rb)}")
    print(f"  robust & answer had a stake: {len(st)}  -> went against the answer {sum(r['gold_hit'] for r in st)}, "
          f"spared it {sum(r['gold_spared'] for r in st)}")
    print(f"  any tier with stake: {sum(r['gold_stake'] and not r['unclear'] for r in R)} -> against {sum(r['gold_hit'] for r in R)}")
    print(f"  robust marks on other candidates: {sum(r['n_marked_other'] for r in rb)}; per robust item "
          f"{sum(r['n_marked_other'] for r in rb)/max(1,len(rb)):.1f}")
    print(f"  stake = share of tested items that said something about the answer: "
          f"{sum(r['gold_stake'] for r in R if r['gold_listed'])}/{sum(1 for r in R if r['gold_listed'])}")
