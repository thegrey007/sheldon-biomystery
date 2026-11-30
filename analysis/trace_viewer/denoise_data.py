#!/usr/bin/env python
"""Arm E (`denoise: true`) runs -> denoise.json.

Per task: the answer and judge score, cost, and every observation the check
filed (tier, the check's own statement, what it does not establish, the checks
it ran), plus every hypothesis with how many robust findings the judge counted
for and against it. Earlier arms' answers on the same tasks come from
assumptions.json in the page itself, so they are not repeated here.
"""

from __future__ import annotations

import json
from pathlib import Path

from assumptions_data import _folder, _jsonl

OUT = Path(__file__).parent / "denoise.json"
RUNS = [("bmb-e-denoise", "first three"), ("bmb-e-denoise-next", "next three"),
        ("bmb-e-denoise-fixed", "fixes 1-3"), ("bmb-e-reject", "fixes 1-4"),
        ("bmb-e-reject-rest", "fixes 1-4"), ("bmb-e-decay", "fix 5 decay"), ("bmb-e-support", "fix 5 support"),
        ("bmb-e-prove", "arm 1"), ("bmb-e-atomic", "arm 2"), ("bmb-e-contenders", "arm 3"),
        ("bmb-e-contenders-resume", "arm 3 resumed"), ("bmb-e-contenders-rest", "arm 3, 8 rounds"),
        ("bmb-e-contenders-fixed-lost", "arm 3 + fixes, 5 rounds")]
#: runs that repeat a task with a changed method: the label their rows carry, kept apart
FIXED = {"bmb-e-denoise-fixed": "fixes 1–3", "bmb-e-reject": "fixes 1–4", "bmb-e-reject-rest": "fixes 1–4",
         "bmb-e-decay": "fix 5 · decay", "bmb-e-support": "fix 5 · support",
         "bmb-e-prove": "arm 1 · prover/disprover", "bmb-e-atomic": "arm 2 · atomic",
         "bmb-e-contenders": "arm 3 · contenders, 4 rounds", "bmb-e-contenders-resume": "arm 3 · contenders, 8 rounds",
         "bmb-e-contenders-rest": "arm 3 \u00b7 contenders, 8 rounds",
         "bmb-e-contenders-fixed-lost": "arm 3 + fixes \u00b7 5 rounds"}
#: what to look for in a hypothesis to say it names the right answer
GOLD = {"hb003": ("ITGAV", "F3 "), "hb048": ("diphenhydramine",), "recx4bsaa5zoxy3nv": ("MBNL1 is", "is MBNL1"),
        "recsvhviava5okg19": ("SBS3",), "hb028": ("diabet", "insulin resistance"), "hb041": ("tomato",)}
#: one hand-written line per task: what decided it (read from the traces)
NOTE = {
    "hb003": "PCSK9's 2.5x drop was shown not to be unique (F3, ITGAV and ANO2 fall as much); ITGAV won on 12 robust findings to 1.",
    "recx4bsaa5zoxy3nv": "QKI's drop was filed TPM-only, so the answer had to be a gene missing from the file. MBNL1's one clue (splicing shifts about 40x the shuffled control) was filed fragile because the original counts did not reproduce exactly, so ACTB, written after the fact to fit the findings, won.",
    "hb048": "The chlorine-isotope clue was filed as an artifact of the window width. Nothing robust pointed to a drug before the $1 cap.",
    "recsvhviava5okg19": "Crashed in round 1 on a proxy rate limit that was never retried (now fixed). It had been looking at SBS3, the right answer.",
    "hb028": "The diabetes hypothesis said lipids rise in every tissue; one robust finding (soleus TG falls) refuted the over-wide claim, so it was shelved in round 1.",
    "hb041": "Solved in every earlier arm too; this task does not separate the arms.",
}
#: the same, for the reruns (keyed by label, then task; each has a task once)
NOTE_FIXED = {"fixes 1–3": {
    "hb028": "Fix 3 fired: in round 1 exploit narrowed the diabetes claim to heart and gastrocnemius (h4) instead of shelving it on the soleus finding. h4 lasted all four rounds and won.",
    "recx4bsaa5zoxy3nv": "Went a different way: SRSF1-201 falling to ~0 TPM. Its own leading hypothesis called that a technical dropout (16 other transcripts vanish the same way), yet it answered SRSF1. MBNL1 was never proposed and the splicing clue never came up, so fixes 1 and 2 were not tested on it.",
}, "fixes 1–4": {
    "recx4bsaa5zoxy3nv": "Fix 4 worked: four refuted parts were rejected and finalize answered from the live list, consistent with its leader (target outside the measured set). But select dropped h16 (one of MBNL1, ACTB, ALB) and explore then wrote only ACTB, on a generic stress-gene rise; MBNL1's splicing signal was credited to SF3B1.",
    "hb028": "Fix 3 fired again (diabetes claim narrowed to h4 in round 1), but round 2's select passed h4 over, so it was shelved untested and never came back. The live list named only mechanisms (carnitine supply, glycosphingolipid block), and finalize, at confidence 0.35, answered Barth from shelved h1 although robust o9 shows MLCL falling, against Barth.",
    "hb048": "Diphenhydramine was never proposed. The leader h1 (5 robust) was a C17H19NO3 ion with no drug name; finalize answered sulfamethizole (h10, 3 robust, a 2.46 min peak). Stopped by the $1 cap after 3 rounds.",
    "hb003": "Fix 4 cost it the answer: ITGAV (h7, proposed in round 3) was split and its core part 'ITGAV is the knocked-out gene' rejected because its drop (about 1,000 to 420 counts) is no larger than PCSK9's, F3's or ANO2's. Not unique is not refuted. EED, live since round 1, won. 10 commands were killed for memory; the $1 cap stopped it after 3 rounds.",
    "hb041": "Solved again; this task does not separate the arms.",
    "recsvhviava5okg19": "No crash this time. SBS3 was proposed in round 1 (it leads the pooled, mutation-weighted share, 35% vs 28%), but robust o2 shows SBS5 leads the per-sample mean (36% vs 24%), so the per-sample SBS3 part was rejected and the run answered on that measure.",
}, "fix 5 · decay": {
    "recx4bsaa5zoxy3nv": "SRSF1 won (h7, live from round 2). The quota never had to trim: round 3 took 2 build-on + 1 new, round 4 had too few build-on candidates so new ones filled the slots. MBNL1 only ever appeared inside a list (ACTB, MBNL1, ALB absent from the file) and that part (h22) was rejected on SRSF1 being expressed, which says nothing about the absent genes. Cut by the $1 cap in round 4 revise.",
}, "fix 5 · support": {
    "recx4bsaa5zoxy3nv": "QKI won, the answer arms B, C and D also gave. The $1 cap stopped it after 3 rounds. Select chose by support as told, mostly hypotheses that build on robust findings (stress-gene module, 'no expressed candidate drops'). MBNL1 again appeared only inside a list of unexpressed or absent genes (h6), and the single-gene version written in round 3 was ACTB (h17, never tested).",
}, "arm 1 · prover/disprover": {
    "recx4bsaa5zoxy3nv": "Closest yet: h2 'MBNL1 is the knocked-down gene' was proposed in round 1 (24 transcripts in the annotation, zero rows; prover seen, disprover unclear) and stayed live to the end with no robust evidence either way. Its downstream test h16 (MBNL1 target transcripts) was written in round 3 but not selected in round 4. ACTB won on a robust prover: ACTG1 +0.58 in both kd vs +0.08 between controls, 6 robust for, 0 against.",
    "hb028": "The diabetes hypothesis (systemic lipid overload) had its disprover seen in round 1 and was shelved. 19 hypotheses, mostly disease mechanisms; finalize answered Barth.",
}, "arm 2 · atomic": {
    "recx4bsaa5zoxy3nv": "Claims were atomic (0 violations) but drifted from one gene each (QKI, SRSF1, ADD3) to single transcripts (SRSF1-201, PTBP1-216). MBNL1, ACTB and ALB were never proposed. Answered SRSF1.",
    "hb028": "All 12 hypotheses became lipid facts (heart acylcarnitines depleted, soleus HexCer depleted) naming no disease, so finalize guessed Barth, though 'heart MLCL enriched' came out false.",
}, "arm 3 · contenders, 4 rounds": {
    "recx4bsaa5zoxy3nv": "All 19 listed genes were contenders from round 1. Robust tests cut them 15, 13, 9, 8; MBNL1 survived but never got a claim of its own. At the 4-round cap finalize took SRSF1, whose two claims were only fragile. Cost $0.21 per task.",
    "hb028": "Type 2 diabetes was removed in round 1 with six others by one robust result ('heart acylcarnitine enriched' came out false), because the claim writer had all seven expecting true. Settled on Friedreich ataxia.",
}, "arm 3 · contenders, 8 rounds": {
    "recx4bsaa5zoxy3nv": "Resumed from the 4-round run. Round 5 removed SRSF1 (its gene-level TPM is not 10% lower), round 7 PTBP1, HNRNPA1 and SF3B1, leaving MBNL1, ALB, ACTB and none of these, each 5 robust for, 0 against. Finalize chose MBNL1 from that tie; its reasoning is not readable. First correct SHELDON answer on recx4.",
    "hb048": "Never had a chance: the 20-piece list was all sulfonamides built around the first ion (m/z 271.032), so diphenhydramine was never a contender. Round 1 cut it to sulfamethizole (4 robust for) and none of these; settled in 2 rounds.",
    "hb041": "Tomato, settled in 2 rounds. Solved by every arm.",
    "hb028": "The diabetes pieces were removed by single robust results on guessed expectations: diabetic cardiomyopathy by c11 (heart cardiolipin reduced) and type 2 diabetes by c45 (bis(monoacylglycerol) phosphate in heart and gastrocnemius). 17 pieces still live at the cap, none with more than 1 robust for; answered hypertrophic cardiomyopathy. 9 of 20 tests were fragile.",
    "recsvhviava5okg19": "SBS3 stayed live to the end but so did 62 others: claims touched only a few signatures each and 10 of 19 tests were fragile, so 79 pieces only came down to 63. Finalize answered SBS5.",
    "hb003": "ITGAV stayed live but 39 of 40 pieces did: 9 tests were artifacts, 6 fragile and 7 never checked (the denoise check takes 8 findings per pass), so only 1 robust result in 8 rounds. Answered CD28 (1 robust for).",
}, "arm 3 + fixes \u00b7 5 rounds": {
    "hb048": "The kinds rule worked: 15 pieces across 13 kinds (morphinan opioids, hydantoin, tolbutamide, unidentified ions; one sulfonamide-type) instead of 20 sulfonamides. Diphenhydramine was still not listed. But no claim was ever tested: the model wrote only likely and - expectations (no must), the score counts only must, so every claim scored 0 and none was picked in 5 rounds. Finalize answered morphine with no robust evidence.",
    "hb028": "Both diabetes pieces were listed and stayed live with no strikes, but for the same reason nothing was tested in 5 rounds: 522 expectations, 0 must (182 likely, 340 -), so every claim scored 0. Finalize answered Barth from 18 untouched pieces. $0.25 for both tasks.",
}}


def _task(folder: Path, tid: str, score: dict, pred: dict) -> dict:
    ev = _jsonl(folder / "traces" / f"{tid}.jsonl")
    checks, passes = {}, []
    for e in ev:
        if e.get("kind") == "denoise.done":
            checks.update(e.get("checks") or {})
        if e.get("kind") == "denoise.pass":
            passes.append({"round": e["round"], "where": e["where"], "checked": len(e["checked"])})
    fin = next((e for e in ev if e.get("kind") == "sheldon.final"), None)
    obs, hyps = [], []
    if fin:
        L = fin["observations"] if isinstance(fin["observations"], list) else list(fin["observations"].values())
        for o in L:
            obs.append({
                "id": o["id"], "round": o["round"], "tier": o.get("tier") or "not checked",
                "content": o["content"], "statement": o.get("denoised") or "", "limits": o.get("limits") or "",
                "checks": checks.get(o["id"], []),
                # recorded from the tier fix on; runs before it have neither
                "matches_original": o.get("matches_original") or "", "weak_point": o.get("weak_point") or {},
                "verdicts": {h: v["relation"] for h, v in (o.get("verdicts") or {}).items()},
            })
        robust = [o for o in obs if o["tier"] == "robust"]
        for h in fin["hypotheses"]:
            # recorded from the built_from fix on; runs before it have none, so nothing is excluded
            basis = {b["observation"] for b in h.get("built_from") or []}
            hyps.append({
                "id": h["id"], "born": h["born"], "status": h["status"], "statement": h["statement"],
                "reason": h.get("reason") or "", "built_from": h.get("built_from") or [],
                "sup": sum(o["verdicts"].get(h["id"]) == "supports" and o["id"] not in basis for o in robust),
                "explained": sum(o["verdicts"].get(h["id"]) == "supports" and o["id"] in basis for o in robust),
                "ref": sum(o["verdicts"].get(h["id"]) == "refutes" for o in robust),
                "gold": any(k.lower() in h["statement"].lower() for k in GOLD.get(tid, ())),
            })
    d = score.get("detail") or {}
    return {
        "task": tid, "answer": (d.get("extracted_answer") or "").strip() or "(none)", "correct": bool(score.get("score")),
        "usd": round((pred.get("usage") or {}).get("cost_usd", 0), 3),
        "judge_usd": round((d.get("judge_usage") or {}).get("cost_usd", 0), 3),
        "rounds": int(pred.get("rounds") or 0), "error": (pred.get("error") or "")[:160],
        "stop": fin["stop_reason"] if fin else "crashed",
        "passes": passes, "obs": obs, "hyps": hyps,
        # hypotheses proposed after round 1 that name nothing they were built from
        "no_basis_late": sum(1 for h in hyps if h["born"] > 1 and not h["built_from"]),
    }


def main() -> None:
    out = {"runs": [], "tasks": []}
    for tag, label in RUNS:
        f = _folder(tag)
        preds = {p["task_id"]: p for p in _jsonl(f / "predictions.jsonl")}
        # a run still going has no summary yet: its finished tasks only
        sf = f / "summary.json"
        s = json.loads(sf.read_text()) if sf.exists() else {
            "cost_usd": sum((p.get("usage") or {}).get("cost_usd", 0) for p in preds.values()),
            "model": json.loads((f / "config.json").read_text()).get("model"), "running": True}
        out["runs"].append({"tag": tag, "label": label, "folder": f.name, "usd": s["cost_usd"],
                            "billed": s.get("billed_usd"), "model": s["model"], "running": s.get("running", False)})
        for sc in _jsonl(f / "scores.jsonl"):
            t = _task(f, sc["task_id"], sc, preds.get(sc["task_id"], {}))
            t["run"], t["key"], t["fixed"] = tag, f"{tag}:{t['task']}", FIXED.get(tag, "")
            t["note"] = (NOTE_FIXED.get(t["fixed"], {}) if t["fixed"] else NOTE).get(t["task"], "")
            out["tasks"].append(t)
    OUT.write_text(json.dumps(out, ensure_ascii=False))
    print(f"wrote {OUT}: {len(out['tasks'])} tasks, {sum(len(t['obs']) for t in out['tasks'])} observations")


if __name__ == "__main__":
    main()
