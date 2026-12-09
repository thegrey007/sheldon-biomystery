"""`rule_judge: rewrite | dials` (with `contender_update: bayes`): after denoise, a no-tools call
decides what each checked answer should do to the chances, before the update.

The test writer's rules say which candidates each answer keeps, weakens or rules out. Denoise
re-checks the answer blind to the candidates and writes what it does not establish, how common the
pattern is and its weak point, but cannot connect those notes to the rules. The judge sees both
(not the current chances) and, per test counted this round (r > 0; artifacts never reach it):

    rewrite   returns the whole rule table: which candidates every answer rules out or weakens
              (ids and conditions fixed); it may move a candidate to another answer, drop or add it
    dials     the rules stay; it sets how much the answer counts for the candidates it favours and
              against those it hits: full, half or none (never more than written)

A change needs a `quote` found in that test's check notes, check results or printed finding
(case and spacing ignored); without one the change is ignored (`rule_judge.uncited`). The
chances read the judged rules / dials (`bayes.effective_log`).

No prompt text here gives a worked example from any domain.
"""

from __future__ import annotations

import re
from typing import Any

from sheldon.core.types import Usage
from sheldon.methods.sheldon.schemas import (
    SUBMIT_RULE_JUDGE_DIALS,
    SUBMIT_RULE_JUDGE_DIALS_R,
    SUBMIT_RULE_JUDGE_REWRITE,
    SUBMIT_RULE_JUDGE_REWRITE_R,
    SUBMIT_RULE_JUDGE_ROW,
    SUBMIT_RULE_JUDGE_ROW_CAPPED,
    SUBMIT_RULE_JUDGE_ROW_FREE,
    SUBMIT_RULE_JUDGE_ROW_FREE_ADD,
    RuleJudgeDialsOut,
    RuleJudgeDialsOutR,
    RuleJudgeRewriteOut,
    RuleJudgeRewriteOutR,
    RuleJudgeRowCappedOut,
    RuleJudgeRowFreeAddOut,
    RuleJudgeRowFreeOut,
    RuleJudgeRowOut,
)

DIALS = {"full": 1.0, "half": 0.5, "none": 0.0}


def mode(run: Any) -> str:
    v = str(run.param("rule_judge", "") or "").lower()
    return v if v in ("rewrite", "dials", "row") else ""


def reasoning_on(run: Any) -> bool:
    """`judge_reasoning: true`: each verdict carries a few sentences of reasoning (shown to finalize)."""
    return bool(run.param("judge_reasoning", False))


def pending(run: Any) -> list[Any]:
    """Tests whose answer counts (r > 0) and that this judge mode has not seen (a test judged under
    another mode, e.g. a resumed run, is judged again)."""
    from sheldon.methods.sheldon import bayes  # noqa: PLC0415

    m = mode(run)
    return [t for t in bayes.counted(run) if not t.judge or t.judge.get("mode") != m]


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip().lower()


def notes(run: Any, t: Any) -> str:
    """Everything the judge may quote for test `t`: the check's notes, its check results and the
    answer as filed."""
    o = run.state.observations.get(t.observation)
    parts = [t.answer]
    if o is not None:
        wp = o.weak_point or {}
        parts += [o.content, o.denoised, o.limits, wp.get("check", ""), wp.get("result", "")]
    parts += [f"{c.get('check', '')}: {c.get('result', '')}" for c in t.checks]
    return "\n".join(p for p in parts if p)


def _two_down(run: Any, scale: str) -> dict[str, str]:
    """On the two-value scale, the numbers a row can push down to when `bayes_rule_out` is not 0.05."""
    wo = run.param("bayes_rule_out", None)
    if scale != "two" or wo is None or abs(float(wo) - 0.05) < 1e-12:
        return {}
    return {"two_down": f"0.7 or {float(wo):g}", "w_out": f"{float(wo):g}"}


def add_on(run: Any) -> bool:
    """`judge_add` (with `free_tests` and `rule_judge: row`): the judge may add up to `judge_add_max` candidates
    the tests point to, each at a chance it names (0.1 / 0.3 / 0.6)."""
    return bool(run.param("judge_add", False)) and mode(run) == "row" and bool(run.param("free_tests", False))


def add_max(run: Any) -> int:
    return int(run.param("judge_add_max", 2))


ADD_CHANCES = (0.1, 0.3, 0.6)


def _apply_adds(run: Any, adds: list[Any]) -> list[str]:
    """`judge_add`: make each valid add a piece whose chance in its group, right now, is the judge's number."""
    import math  # noqa: PLC0415

    from sheldon.methods.sheldon import bayes  # noqa: PLC0415
    from sheldon.methods.sheldon import contenders as ct  # noqa: PLC0415

    s, made = run.state, []
    done = [t for t in s.atests.values() if t.status in ("done", "unclear")]
    for a in adds[:add_max(run)]:
        group, value = a.group.strip(), a.value.strip()
        skip = ("no such group" if group not in s.groups else "no value" if not value else
                "already listed" if any(ct._norm(h.subject) == ct._norm(value) for h in s.pieces(group)) else
                "quote not found" if not any(quoted(run, t, a.quote) for t in done) else "")
        if skip:
            run.ctx.trace.log("rule_judge.add_skipped", round=run.round, group=group, value=value[:80], why=skip,
                              quote=a.quote[:200])
            continue
        want = min(ADD_CHANCES, key=lambda v: abs(v - float(a.chance or 0)))
        h = ct._piece(run, group, f"{group}: {value}", value, "value", True, a.because.strip())
        if h is None:
            continue
        now = bayes.chances(run).get(h.id, 0.0)
        if 0 < now < 1:
            h.prior_log = math.log(want / (1 - want)) - math.log(now / (1 - now))
        made.append(h.id)
        run.ctx.trace.log("rule_judge.added", round=run.round, piece=h.id, group=group, value=value[:80],
                          chance=want, was=round(now, 4), quote=a.quote[:200], because=a.because[:300])
    return made


def quoted(run: Any, t: Any, quote: str) -> bool:
    q = _flat(quote).strip(" .\"'")
    return len(q) >= 8 and q in _flat(notes(run, t))


def _view(run: Any, t: Any) -> dict[str, Any]:
    s = run.state
    o = s.observations.get(t.observation)
    name = lambda ids: [f"{i} ({s.hypotheses[i].subject})" for i in ids if i in s.hypotheses]  # noqa: E731
    return {"id": t.id, "question": t.question, "method": t.method, "answer": t.answer, "fired": t.fired,
            "rules": [{"id": r["id"], "when": r["when"], "rule_out": ", ".join(name(r["rule_out"])) or "-",
                       "weaken": ", ".join(name(r["weaken"])) or "-"} for r in t.rules],
            "tier": o.tier if o is not None else "", "statement": (o.denoised or o.content) if o is not None else "",
            "limits": o.limits if o is not None else "",
            "weak_point": " - ".join(x for x in ((o.weak_point or {}).get("check", ""),
                                                  (o.weak_point or {}).get("result", "")) if x) if o is not None else "",
            "checks": [f"{c.get('check', '')}: {c.get('result', '')}" for c in t.checks],
            "agree": t.agree, "reruns": len(t.reruns), "reliability": t.reliability,
            "row": _row_view(run, t),
            "options": "; ".join(f"{r['id']}: {r['when']}" for r in t.rules)}


def _row_view(run: Any, t: Any) -> str:
    """The row of the answer that came up, as the writer's rule gives it, grouped by number."""
    from sheldon.methods.sheldon import bayes  # noqa: PLC0415
    from sheldon.methods.sheldon import contenders as ct  # noqa: PLC0415

    s = run.state
    row = bayes.given_row(run, t, [h.id for h in ct._live(run)])
    return row_text(s, {p: round(w, 2) for p, w in row.items()})


def row_text(s: Any, row: dict[str, float]) -> str:
    groups: dict[float, list[str]] = {}
    for p, w in row.items():
        groups.setdefault(w, []).append(f"{p} ({s.hypotheses[p].subject})" if p in s.hypotheses else p)
    return "; ".join(f"{w:g}: {', '.join(ps)}" for w, ps in sorted(groups.items(), reverse=True)) or "(no candidates)"


def judge_step(run: Any, tests: list[Any]) -> Any:
    from sheldon.methods.sheldon import contenders as ct  # noqa: PLC0415
    from sheldon.methods.sheldon.run import Step  # noqa: PLC0415

    m = mode(run)
    pieces = [{"id": h.id, "group": h.group, "statement": h.statement} for h in ct._live(run)]
    why = reasoning_on(run)
    vals = [float(v) for v in (run.param("judge_values", None) or [])]
    from sheldon.methods.sheldon import bayes as _b  # noqa: PLC0415
    scale = "free" if _b.share_row_mode(run) else ("two" if vals and 0.05 not in vals else "three")
    cap = run.param("judge_cap", None)
    ctx = dict(situation=run.situation(), mode=m, tests=[_view(run, t) for t in tests], pieces=pieces, reasoning=why,
               scale=scale, cap=(f"{float(cap) * 100:g}%" if cap is not None else ""),
               table=_b.share_row_mode(run), **_two_down(run, scale))
    if m == "row" and run.param("free_tests", False):  # multiple-choice tests: the judge writes the row
        ctx["free"] = True
        if add_on(run):
            from sheldon.methods.sheldon import test_log  # noqa: PLC0415

            ctx |= {"add_max": add_max(run), "test_log": test_log.text(run),
                    "blanks": "\n".join(f"- {g}: {d}" for g, d in run.state.groups.items())}
            return Step("rule_judge", ctx, RuleJudgeRowFreeAddOut, SUBMIT_RULE_JUDGE_ROW_FREE_ADD, "rule_judge",
                        steps=0, tools=False, require=_need(run, tests))
        return Step("rule_judge", ctx, RuleJudgeRowFreeOut, SUBMIT_RULE_JUDGE_ROW_FREE, "rule_judge", steps=0,
                    tools=False, require=_need(run, tests))
    if m == "row":
        schema, tool = (RuleJudgeRowCappedOut, SUBMIT_RULE_JUDGE_ROW_CAPPED) if cap is not None else \
            (RuleJudgeRowOut, SUBMIT_RULE_JUDGE_ROW)
    elif m == "rewrite":
        schema, tool = (RuleJudgeRewriteOutR, SUBMIT_RULE_JUDGE_REWRITE_R) if why else \
            (RuleJudgeRewriteOut, SUBMIT_RULE_JUDGE_REWRITE)
    else:
        schema, tool = (RuleJudgeDialsOutR, SUBMIT_RULE_JUDGE_DIALS_R) if why else \
            (RuleJudgeDialsOut, SUBMIT_RULE_JUDGE_DIALS)
    return Step("rule_judge", ctx, schema, tool, "rule_judge", steps=0, tools=False, require=_need(run, tests))


def _need(run: Any, tests: list[Any]) -> Any:
    """Every test needs an entry; under rewrite, rule ids must match the test's and candidate ids
    must exist. Sent back once, then kept as filed."""
    sent = False
    ids = {t.id: t for t in tests}

    def need(out: Any) -> str | None:
        nonlocal sent
        if sent:
            return None
        got = {x.test.strip() for x in (getattr(out, "tests", None) or [])}
        missing = [i for i in ids if i not in got]
        problem = (f"no entry for {', '.join(missing)}. Give every test listed an entry, by its id, even one "
                   "you leave as written.") if missing else None
        if problem is None and mode(run) == "row":
            s = run.state
            for x in out.tests:
                bad = [e.candidate for e in x.row if e.candidate.strip() not in s.hypotheses
                       or not s.hypotheses[e.candidate.strip()].group]
                if bad:
                    problem = (f"test {x.test} names {', '.join(bad)}, which are not candidates. Use candidate ids.")
                    break
        if problem is None and mode(run) == "rewrite":
            s = run.state
            for x in out.tests:
                t = ids.get(x.test.strip())
                if t is None:
                    continue
                want = {r["id"] for r in t.rules}
                have = {r.id.strip() for r in x.rules}
                if have != want:
                    problem = (f"test {t.id} must list every one of its rules ({', '.join(sorted(want))}), each "
                               "by its id, and no others.")
                    break
                bad = [p for r in x.rules for p in r.rule_out + r.weaken
                       if p.strip() not in s.hypotheses or not s.hypotheses[p.strip()].group]
                if bad:
                    problem = f"test {t.id} names {', '.join(bad)}, which are not candidates. Use candidate ids."
                    break
        if problem:
            sent = True
        return problem
    return need


def _same(t: Any, rules: list[dict[str, Any]]) -> bool:
    key = lambda rs: {r["id"]: (sorted(r["rule_out"]), sorted(r["weaken"])) for r in rs}  # noqa: E731
    return key(rules) == key(t.rules)


def apply_judge(run: Any, out: Any, tests: list[Any]) -> list[str]:
    """File each verdict on its test; a change without a valid quote is ignored. Returns the ids of
    the tests whose reading changed."""
    s, m, changed = run.state, mode(run), []
    by = {x.test.strip(): x for x in (getattr(out, "tests", None) or [])}
    for t in tests:
        x = by.get(t.id)
        verdict: dict[str, Any] = {"mode": m, "applied": False}
        if x is None:
            t.judge = verdict | {"missing": True}
            continue
        verdict |= {"quote": x.quote.strip(), "because": x.because.strip()}
        if getattr(x, "reasoning", ""):
            verdict["reasoning"] = x.reasoning.strip()
        if m == "row":
            _apply_row(run, t, x, verdict, changed)
            t.judge = verdict
            run.ctx.trace.log("rule_judge.verdict", round=run.round, test=t.id, **verdict)
            continue
        if m == "rewrite":
            new = [{"id": r.id.strip(), "when": next((o["when"] for o in t.rules if o["id"] == r.id.strip()), ""),
                    "rule_out": [p.strip() for p in r.rule_out if p.strip() in s.hypotheses],
                    "weaken": [p.strip() for p in r.weaken if p.strip() in s.hypotheses and p.strip() not in r.rule_out]}
                   for r in x.rules if any(o["id"] == r.id.strip() for o in t.rules)]
            change = len(new) == len(t.rules) and not _same(t, new)
            if change and quoted(run, t, x.quote):
                t.judged_rules = new
                verdict["applied"] = True
                changed.append(t.id)
            elif change:
                run.ctx.trace.log("rule_judge.uncited", round=run.round, test=t.id, quote=x.quote[:200])
            verdict["rules"] = new
        else:
            f, a = DIALS.get(x.for_side, 1.0), DIALS.get(x.against_side, 1.0)
            change = f < 1.0 or a < 1.0
            if change and quoted(run, t, x.quote):
                t.dial_for, t.dial_against = f, a
                verdict["applied"] = True
                changed.append(t.id)
            elif change:
                run.ctx.trace.log("rule_judge.uncited", round=run.round, test=t.id, quote=x.quote[:200])
            verdict |= {"for_side": x.for_side, "against_side": x.against_side}
        t.judge = verdict
        run.ctx.trace.log("rule_judge.verdict", round=run.round, test=t.id, **verdict)
    if add_on(run) and getattr(out, "add", None):
        _apply_adds(run, list(out.add))
    return changed


def _apply_row(run: Any, t: Any, x: Any, verdict: dict[str, Any], changed: list[str]) -> None:
    """`rule_judge: row`: keep the writer's row, or replace it with the judge's numbers (snapped to
    1 / 0.7 / 0.05; unlisted = 1; an all-equal row is neutral = all 1). An edit needs a valid quote;
    with `judge_neutral_unquoted` a neutral row needs none, because it only takes the test's evidence away."""
    from sheldon.methods.sheldon import bayes  # noqa: PLC0415
    from sheldon.methods.sheldon import contenders as ct  # noqa: PLC0415

    live = [h.id for h in ct._live(run)]
    given = bayes.given_row(run, t, live)
    allowed = [float(v) for v in (run.param("judge_values", None) or [])]
    cap = run.param("judge_cap", None)
    neutral_free = bool(run.param("judge_neutral_unquoted", False))
    verdict["verdict"] = x.verdict
    if x.verdict == "neutral":
        row = dict.fromkeys(live, 1.0)
        verdict["row"], verdict["neutral"] = row, True
        if neutral_free or quoted(run, t, x.quote):
            t.judged_row = row
            verdict["applied"] = True
            changed.append(t.id)
        else:
            run.ctx.trace.log("rule_judge.uncited", round=run.round, test=t.id, quote=x.quote[:200])
        return
    if x.verdict != "edit":
        return
    row = dict(given) if cap is not None else dict.fromkeys(live, 1.0)
    for e in x.row:
        if e.candidate.strip() in row:
            w = float(e.weight)
            if allowed:
                w = min(allowed, key=lambda v: abs(v - max(w, 0.0)))
            elif not bayes.share_row_mode(run):
                w = bayes.snap(w)
            row[e.candidate.strip()] = min(1.0, max(0.05, w))
    if len(set(round(v, 9) for v in row.values())) <= 1:
        row = dict.fromkeys(live, 1.0)  # neutral: never capped
    elif cap is not None:
        c = float(cap)
        asked = dict(row)
        row = {p: min(1.0, max(given[p] * (1 - c), min(given[p] * (1 + c), w))) for p, w in row.items()}
        clipped = [p for p in row if abs(row[p] - asked[p]) > 1e-9]
        if clipped:
            verdict["clipped"] = {p: [round(asked[p], 3), round(row[p], 3)] for p in clipped}
    verdict["row"] = {p: round(w, 4) for p, w in row.items()}
    verdict["neutral"] = set(row.values()) == {1.0}
    if all(abs(row[p] - given[p]) < 1e-9 for p in live):
        return
    if (neutral_free and verdict["neutral"]) or quoted(run, t, x.quote):
        t.judged_row = row
        verdict["applied"] = True
        changed.append(t.id)
    else:
        run.ctx.trace.log("rule_judge.uncited", round=run.round, test=t.id, quote=x.quote[:200])


async def run_pass(run: Any) -> Usage:
    """Judge every counted test not yet judged (one call); off, nothing runs."""
    usage = Usage()
    if not mode(run):
        return usage
    tests = pending(run)
    if not tests or not run.ctx.budget.ok():
        return usage
    from sheldon.methods.sheldon.run import staged  # noqa: PLC0415

    asked = await staged(run, judge_step(run, tests))
    usage += asked.usage
    apply_judge(run, asked.parsed, tests)
    return usage
