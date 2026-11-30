#!/usr/bin/env python
"""Build the SHELDON-vs-direct trace viewer page.

    python3 analysis/trace_viewer/extract.py   # traces -> steps.json
    python3 analysis/trace_viewer/build.py     # steps.json + highlights.json -> index.html

Each curated quote in highlights.json must occur verbatim in that method's trace;
the build stops if one does not. Answer-mention counts are computed here from the
same steps the page shows.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
STEPS = HERE / "steps.json"
HIGHLIGHTS = HERE / "highlights.json"
FINDINGS = HERE / "findings.json"
ASSUME = HERE / "assumptions.json"
HANDIN = HERE / "handin.json"
DENOISE = HERE / "denoise.json"
TEMPLATE = HERE / "template.html"
OUT = HERE / "index.html"


def strings(x) -> list[str]:
    if isinstance(x, str):
        return [x]
    if isinstance(x, dict):
        return [s for k, v in x.items() if k not in ("type", "rid", "cost", "where") for s in strings(v)]
    if isinstance(x, list):
        return [s for v in x for s in strings(v)]
    return []


def find_step(flat: list[dict], needle: str):
    """The first step whose text contains this snippet (whitespace-insensitive), or None."""
    core = re.sub(r"\s+", " ", (needle or "").strip("…").strip())[:60]
    if len(core) < 12:
        return None
    for s in flat:
        if any(core in re.sub(r"\s+", " ", x) for x in strings(s)):
            return s["i"]
    return None


def main() -> None:
    data = json.loads(STEPS.read_text())
    H = json.loads(HIGHLIGHTS.read_text())
    hl = H["tasks"]
    problems = []
    flats = {}
    for e in data:
        t = e["task"]
        h = hl[t]
        e["topic"], e["split"] = h["topic"], h["split"]
        e["terms"] = {m: h["terms"][m] for m in e["methods"]}
        for m in e["methods"]:
            flat = [s for g in e[m]["groups"] for s in g["steps"]]
            flats[(m, t)] = flat
            for i, s in enumerate(flat, 1):
                s["i"] = i
            e[m]["n_steps"] = len(flat)
            rx_r, rx_w = re.compile(h["right"], re.I), re.compile(h["wrong"], re.I)
            for s in flat:
                if s["type"] in ("shell", "plan", "budget"):
                    continue  # only the model's own words are scored
                txt = " ".join(strings(s))
                r_, w_ = bool(rx_r.search(txt)), bool(rx_w.search(txt))
                if r_ or w_:
                    s["says"] = "both" if r_ and w_ else "right" if r_ else "wrong"
                if s["type"] == "hypotheses" or (s["type"] == "revised" and s.get("accepted")):
                    s["proposes"] = True
            keys = []
            for k in h.get(m, []):
                hit = next((s for s in flat if any(k["quote"] in x for x in strings(s))), None)
                if hit is None:
                    problems.append(f"{t}/{m}: quote not found: {k['quote'][:70]}")
                    continue
                keys.append({"step": hit["i"], "quote": k["quote"], "label": k["label"]})
            e[m]["keys"] = sorted(keys, key=lambda k: k["step"])
            mentions = {}
            for who in e["methods"]:
                rx = re.compile(e["terms"][who], re.I)
                steps = [s["i"] for s in flat if s["type"] != "plan" and any(rx.search(x) for x in strings(s))]
                mentions[who] = {"first": steps[0] if steps else None, "steps": len(steps)}
            e[m]["mentions"] = mentions
    findings = json.loads(FINDINGS.read_text())
    snips = []
    for sn in H.get("findings_snippets", []):
        flat = flats.get((sn["method"], sn["task"]), [])
        hit = next((s for s in flat if any(sn["quote"] in x for x in strings(s))), None)
        if hit is None:
            problems.append(f"snippet {sn['id']}: quote not found")
            continue
        snips.append({**sn, "step": hit["i"]})
    findings["snippets"] = {s["id"]: s for s in snips}
    for r in findings["runs"]:
        flat = flats.get((r["method"], r["task"]), [])
        hy = {h["id"]: h for h in r.get("hyps", [])}
        for ev in r.get("events", []):
            if ev.get("line"):
                needle = ev["line"]
            elif ev["type"] == "written":
                needle = hy.get(ev["ids"][0], {}).get("statement", "")[:60]
            else:
                needle = ev["v"][0][2] if ev.get("v") else ""
            ev["step"] = find_step(flat, needle)
        for k in ("gold_in_output", "gold_in_text"):
            mo = (r.get("moments") or {}).get(k)
            if mo and mo.get("line"):
                mo["step"] = find_step(flat, mo["line"])
        fsu = r.get("first_support") or {}
        if fsu.get("rid"):
            fsu["step"] = next((s["i"] for s in flat if s.get("rid") == fsu["rid"]), None)
            if fsu["step"] is None:
                problems.append(f"{r['method']}/{r['task']}: first-support command {fsu['rid']} not in the trace")
        r.pop("timeline", None)
    if problems:
        sys.exit("\n".join(problems))
    enc = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE.read_text().replace("/*__DATA__*/null", enc(data)).replace("/*__FINDINGS__*/null", enc(findings))
    html = html.replace("/*__ASSUME__*/null", enc(json.loads(ASSUME.read_text())))
    html = html.replace("/*__HANDIN__*/null", enc(json.loads(HANDIN.read_text())))
    html = html.replace("/*__DENOISE__*/null", enc(json.loads(DENOISE.read_text())))
    OUT.write_text(html)
    print(f"wrote {OUT} ({OUT.stat().st_size / 1e6:.2f} MB)")
    for e in data:
        print(e["task"][:10], {m: (e[m]["n_steps"], [k["step"] for k in e[m]["keys"]]) for m in e["methods"]})


if __name__ == "__main__":
    main()
