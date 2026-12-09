"""`finalize: contenders` (with `contender_update: bayes`): the closing call for the contender loop.

It is shown the task as the benchmark states it (question, data, rules; not the plan's split, whose
deliverable can carry the plan step's own reply format), the candidates ordered by their chance of
being the answer, the tests in the order they ran (what each asked and found, how denoise checked
it, what the rule judge said, and how it moved the chances), and the raw command outputs. It answers
with `answer`, a `reason` that names the robust tests behind it, and `confidence`.

A field a run never recorded (no judge in 60a-60c, no judge `reasoning` before `judge_reasoning`)
is printed as "none", so the prompt reads the same on old states.

No prompt text here gives a worked example from any domain.
"""

from __future__ import annotations

import math
import re
from typing import Any

from sheldon.methods.sheldon import bayes
from sheldon.methods.sheldon import contenders as ct


def on(run: Any) -> bool:
    return str(run.param("finalize", "ranked")) == "contenders"


def _none(x: Any) -> str:
    s = str(x or "").strip()
    return s if s else "none"


def _pct(v: float) -> str:
    return f"{100 * v:.1f}%"


def _names(run: Any, ids: list[str]) -> str:
    s = run.state
    return ", ".join(s.hypotheses[i].subject or i for i in ids if i in s.hypotheses)


def _effect(run: Any, rule: dict[str, Any] | None) -> str:
    if rule is None:
        return "none"
    parts = [f"rules out {_names(run, rule['rule_out'])}" if rule.get("rule_out") else "",
             f"weakens {_names(run, rule['weaken'])}" if rule.get("weaken") else "",
             f"raises {_names(run, rule['raise'])}" if rule.get("raise") else ""]
    hit = "; ".join(p for p in parts if p)
    return f"{rule['id']} ({rule['when']}): {hit or 'removes and weakens nothing'}"


def _table(run: Any, rules: list[dict[str, Any]]) -> str:
    return "; ".join(_effect(run, r) for r in rules) or "none"


def _label(run: Any, pid: str) -> str:
    """A candidate's value; under `item_templates`, with its item group in front when it is one."""
    h = run.state.hypotheses[pid]
    name = h.subject or pid
    if templates_shown(run) and any(h.group in gs for gs in run.state.templates.values()):
        return f"{h.group} = {name}"
    return name


def _ordered_tests(run: Any) -> list[Any]:
    def key(t: Any) -> tuple[int, int]:
        m = re.search(r"\d+", t.id)
        return int(t.round), int(m.group()) if m else 0
    return sorted((t for t in run.state.atests.values() if t.status in ("done", "unclear")), key=key)


def _trail(run: Any, tests: list[Any]) -> tuple[dict[str, list[tuple[str, float]]], dict[int, dict[str, float]]]:
    """Replay the chances test by test over the current live candidates: each counted test's
    chance factors (moves over 10%) and the chances after each round."""
    from sheldon.methods.sheldon import bayes  # noqa: PLC0415

    s = run.state
    saved = {t.id: t.reliability for t in s.atests.values()}
    moves: dict[str, list[tuple[str, float]]] = {}
    after: dict[int, dict[str, float]] = {}
    try:
        for t in s.atests.values():
            t.reliability = -1.0
        before = bayes.chances(run)
        for i, t in enumerate(tests):
            t.reliability = saved[t.id]
            now = bayes.chances(run)
            ms = [(_label(run, p), now[p] / before[p]) for p in now
                  if p in before and before[p] > 0 and abs(math.log(now[p] / before[p])) > 0.1]
            moves[t.id] = sorted(ms, key=lambda m: -abs(math.log(m[1])))
            before = now
            if i + 1 == len(tests) or int(tests[i + 1].round) != int(t.round):
                after[int(t.round)] = now
    finally:
        for t in s.atests.values():
            t.reliability = saved[t.id]
    return moves, after


def findings_only(run: Any) -> bool:
    """`final_weighs_findings`: the final step is shown the tests' findings and no chance numbers."""
    return bool(run.param("final_weighs_findings", False))


def templates_shown(run: Any) -> bool:
    """`item_templates` with a template listed: its item groups are shown one line each."""
    return ct.item_templates_on(run) and bool(run.state.templates)


def tied_groups(run: Any) -> list[str]:
    """`final_decides_ties`: the answer groups (not template items) whose two most likely live pieces are within
    `tie_ratio` (1.5) of each other, so the tests did not separate the leaders; [] when off."""
    if not run.param("final_decides_ties", False):
        return []
    s, ch = run.state, ct.shares(run)
    items = {g for gs in s.templates.values() for g in gs}
    ratio = float(run.param("tie_ratio", 1.5))
    out = []
    for g in s.groups:
        if g in items:
            continue
        top = sorted((ch.get(h.id, 0.0) for h in ct._live(run, g)), reverse=True)
        if len(top) >= 2 and top[0] < ratio * top[1]:
            out.append(g)
    return out


def candidates_text(run: Any) -> str:
    """Every candidate, most likely first, with its chance; removed ones after, with why. Under
    `item_templates` each item group of a template is one line: its live values by chance, and the count
    removed. Under `findings_only` the live candidates keep the order of the list and carry no chance."""
    s, ch, out = run.state, ct.shares(run), []
    plain = findings_only(run)
    pct = (lambda v: "") if plain else (lambda v: " " + _pct(v))
    items = {g for gs in s.templates.values() for g in gs} if templates_shown(run) else set()
    for g, blank in s.groups.items():
        live = ct._live(run, g) if plain else sorted(ct._live(run, g), key=lambda h: -ch.get(h.id, 0.0))
        if g in items:
            gone = len([h for h in s.pieces(g) if h.status == "shelved"])
            out.append(f"Blank `{g}`: " + (", ".join(f"[{h.id}] {h.subject or h.id}{pct(ch.get(h.id, 0.0))}"
                                                     for h in live) or "(none live)")
                       + (f"; {gone} removed" if gone else ""))
            continue
        out.append(f"Blank `{g}`: {blank}")
        for i, h in enumerate(live, 1):
            kind = f" (kind: {h.kind})" if h.kind else ""
            chance = "" if plain else f" — {_pct(ch.get(h.id, 0.0))}"
            out.append(f"{i}. [{h.id}] {h.subject or h.id}{chance} — {h.statement}{kind}")
        gone = [h for h in s.pieces(g) if h.status == "shelved"]
        out.append("Removed: " + ("; ".join(f"[{h.id}] {h.subject} ({h.reason})" for h in gone) if gone else "(none)"))
    return "\n".join(out) or "(no candidates)"


def _judge_lines(run: Any, t: Any) -> list[str]:
    j = t.judge or {}
    if not j:
        return ["  Judge: none"]
    if j.get("missing"):
        return ["  Judge: gave no verdict for this test"]
    mode = j.get("mode", "")
    if mode == "row":
        if j.get("applied"):
            head = "edited the row" + (" to neutral: every candidate 1, so the test counts for nothing" if j.get("neutral") else "")
        elif j.get("verdict") == "edit":
            head = "proposed an edit, ignored (its quote was not in the notes, or it matched the row as written)"
        else:
            head = "kept the row"
        return [f"  Judge: {head}",
                f"    Judge's transcript: quote \"{_none(j.get('quote'))}\"; because: {_none(j.get('because'))}; "
                f"reasoning: {_none(j.get('reasoning'))}"]
    if mode == "dials":
        if j.get("applied"):
            head = f"counts {j.get('for_side')} for, {j.get('against_side')} against"
        elif j.get("for_side", "full") == "full" and j.get("against_side", "full") == "full":
            head = "kept the rule"
        else:
            head = f"asked for {j.get('for_side')} for, {j.get('against_side')} against, ignored (its quote was not in the notes)"
    elif j.get("applied"):
        head = f"rewrote the rules; this answer now: {_effect(run, next((r for r in t.judged_rules if r['id'] == t.fired), None))}"
    elif j.get("rules") and not j.get("quote"):
        head = "kept the rules"
    else:
        head = "proposed a rewrite, ignored (its quote was not in the notes)" if j.get("quote") else "kept the rules"
    lines = [f"  Judge: {head}",
             f"    Judge's transcript: quote \"{_none(j.get('quote'))}\"; because: {_none(j.get('because'))}; "
             f"reasoning: {_none(j.get('reasoning'))}"]
    if mode == "rewrite" and j.get("rules"):
        lines.append(f"    Rules it returned: {_table(run, j['rules'])}")
    return lines


def tests_text(run: Any) -> str:
    """One block per test run, grouped by round: question, method, answer, the rule as written,
    the check, the judge, and how the chances moved (not under `findings_only`)."""
    s = run.state
    plain = findings_only(run)
    tests = _ordered_tests(run)
    if not tests:
        return "(no tests were run)"
    moves, after = _trail(run, tests)
    out, cur = [], None
    for t in tests:
        if int(t.round) != cur:
            if cur is not None and cur in after and not plain:
                out.append(_after_line(run, cur, after[cur]))
            cur = int(t.round)
            out.append(f"### Round {cur}")
        o = s.observations.get(t.observation) if t.observation else None
        fired = next((r for r in t.rules if r["id"] == t.fired), None)
        answer = t.answer or "?"
        out.append(f"[{t.id}] {t.question}")
        out.append(f"  Method: {t.method}")
        out.append(f"  Answer: {answer}" + ("" if t.status == "done" else " (unclear: the method did not answer the question)"))
        out.append(f"  Rules as written ({t.fired + ' fired' if fired else 'no rule fired'}): {_table(run, t.rules)}")
        if fired and bayes.row_mode(run) and not plain:
            live = [h.id for h in ct._live(run)]
            if bayes.favour(run) != 1.0:
                row = bayes.scored_row(run, t, live)
            else:
                row = {p: t.judged_row.get(p, 1.0) for p in live} if t.judged_row else bayes.writer_row(t, live, *bayes._weights(run), bayes.test_raise(run, t))
            from sheldon.methods.sheldon.rule_judge import row_text  # noqa: PLC0415
            out.append(f"  Row used for this answer ({'the judge' if t.judged_row else 'as written'}; number: candidates): "
                       f"{row_text(s, row)}")
        reruns = f"{t.agree} of {len(t.reruns)} agree (reliability {t.reliability:.2f})" if t.reruns else \
            (f"none (reliability {max(t.reliability, 0):.2f})" if t.reliability >= 0 else "none")
        out.append(f"  Check: {_none(o.tier if o else '')}; reruns: {reruns}")
        out.append(f"    What held: {_none(o.denoised if o else '')}")
        out.append(f"    Does not establish: {_none(o.limits if o else '')}")
        wp = (o.weak_point or {}) if o else {}
        if wp:
            out.append(f"    Weak point: {_none(' - '.join(x for x in (wp.get('check', ''), wp.get('result', '')) if x))}")
        out += _judge_lines(run, t)
        mv = moves.get(t.id)
        if plain:
            pass
        elif mv is None or (not mv and t.reliability <= 0):
            out.append("  Chances: unchanged (the answer does not count)")
        elif not mv:
            out.append("  Chances: every candidate moved less than 10%")
        else:
            out.append("  Chances: " + ", ".join(f"{n} ×{f:.2f}" for n, f in mv[:8])
                       + (f", +{len(mv) - 8} more" if len(mv) > 8 else "") + " (others rescaled)")
        out.append("")
    if cur is not None and cur in after and not plain:
        out.append(_after_line(run, cur, after[cur]))
    return "\n".join(out).strip()


def _after_line(run: Any, r: int, ch: dict[str, float]) -> str:
    s = run.state
    top = sorted(ch.items(), key=lambda kv: -kv[1])[:6]
    return f"After round {r}: " + ", ".join(f"{_label(run, p)} {_pct(v)}" for p, v in top) + "\n"
