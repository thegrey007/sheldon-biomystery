"""`atomic_tests: true` (with `contenders`, `contender_set`): atomic tests with decision rules in
place of yes/no claims.

    each round TESTS   `n_tests` different questions about the data, each with one answer (a
                       name, number, share or count) and decision rules on it: "when the answer is
                       ..., rule out these pieces, weaken those"; a which-test names the piece that
                       fills a group and code writes its rules
               PICK    code: the greedy set of `contender_k` tests expected to remove the most
               RUN     one call per test, in parallel, blind to the pieces (it sees the conditions)
               DENOISE the existing check tiers each answer
               WHITTLE a robust answer removes the fired rule's rule_out pieces and strikes its
                       weaken pieces (`contenders.apply_result`)

One run of one measurement is one test, so its whole answer is used: a test that asks which piece
tops a ranking removes every other piece at once, where yes/no claims about each piece shared one
test and only one could be run.

`rule_raise` (with `contender_update: bayes`): a rule may also list `raise`, the pieces its answer fits better
than most others; the chances read them (`bayes`), the form checks count a raise as a move, and the strike paths
(`whittle` without bayes, `net_strikes`, `corroborated`, `weigh`) and the removal picker read a raise as a keep.

No prompt text here gives a worked example from any domain.
"""

from __future__ import annotations

import asyncio
import builtins
import re
from dataclasses import replace
from types import SimpleNamespace
from typing import Any

from sheldon.core.types import Usage
from sheldon.methods.sheldon import bayes, score_tests, test_log
from sheldon.methods.sheldon import contenders as ct
from sheldon.methods.sheldon.schemas import (
    SUBMIT_RUNNER_SETUP,
    SUBMIT_TEST_ITEM_SCORES,
    SUBMIT_TEST_NAME,
    SUBMIT_TEST_RESULT,
    SUBMIT_TEST_SCORE_ROWS,
    SUBMIT_TEST_SCORES,
    SUBMIT_TESTS,
    SUBMIT_TESTS_LINKED,
    SUBMIT_TESTS_MARKED,
    SUBMIT_TESTS_NET,
    SUBMIT_TESTS_SCORED,
    AtomicItemScoreResultOut,
    AtomicNameResultOut,
    AtomicResultOut,
    AtomicScoreResultOut,
    AtomicScoreRowsResultOut,
    AtomicTestsLinkedOut,
    AtomicTestsMarkedOut,
    AtomicTestsNetOut,
    AtomicTestsOut,
    AtomicTestsScoredOut,
    RunnerSetupOut,
    raised_ids,
    with_raise,
    with_setup,
)
from sheldon.methods.stage import submit_tool

NOT_LISTED = "the answer is not one of the listed pieces"
REPEAT = 0.8  # word-set overlap at which a test counts as one already run


def enabled(run: Any) -> bool:
    return bool(run.param("atomic_tests", False)) and getattr(run.state, "contenders_on", False)


def _words(t: Any) -> set[str]:
    return set(ct._norm(f"{t.question} {t.method}").split())


def _similar(a: set[str], b: set[str]) -> bool:
    return bool(a and b) and len(a & b) / len(a | b) >= REPEAT


_TOKEN = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.+-]*")


def _entity_words(t: Any) -> set[str]:
    """The normalized words of the tokens in a test's question and method that name a thing: a token with a digit,
    an underscore, a hyphen or a capital after its first letter, an all-capital token, or a capitalized token that
    does not open its field."""
    out: set[str] = set()
    for text in (t.question, t.method):
        for i, tok in enumerate(_TOKEN.findall(str(text or ""))):
            named = (any(c.isdigit() or c in "_-" for c in tok) or any(c.isupper() for c in tok[1:])
                     or (len(tok) > 1 and tok.isupper()) or (i > 0 and tok[0].isupper()))
            if named:
                out.update(ct._norm(tok).split())
    return out


def groups_of(run: Any, t: Any) -> set[str]:
    """The answer groups test `t` is about: a score or name test's group, a which-test's blank, else the groups of
    the pieces its rules name. Takes a stored test or a draft from the writer's form."""
    items = getattr(t, "score_items", None) or score_tests.template_of(run, getattr(t, "scores_group", ""))
    if items:
        return set(items)
    one = next((str(getattr(t, f, "") or "").strip() for f in ("score_group", "scores_group", "names_candidate", "blank")
                if str(getattr(t, f, "") or "").strip()), "")
    if one:
        return {one}
    hyps = run.state.hypotheses
    out: set[str] = set()
    for r in getattr(t, "rules", None) or []:
        for key in ("rule_out", "weaken", "raise"):
            ids = r.get(key) if isinstance(r, dict) else getattr(r, key, None)
            out.update(hyps[p].group for p in ids or [] if p in hyps and hyps[p].group)
    return out


def same_group(run: Any, t: Any, x: Any) -> bool:
    """Whether tests `t` and `x` can measure one quantity: always, unless `repeats_need_same_group` is on and both
    are about known answer groups with none in common. A template run once per item of an answer (one test per
    column, sample or group) is then not a repeat, a clash or a near copy."""
    if not run.param("repeats_need_same_group", False):
        return True
    a, b = groups_of(run, t), groups_of(run, x)
    return not (a and b) or bool(a & b)


def _repeat(run: Any, t: Any, x: Any) -> bool:
    """Whether test `t` repeats test `x`: word overlap of at least `REPEAT`; with `atest_repeat_entities`, not when
    a word that differs between them names a thing (`_entity_words`), so one template over different entities is
    kept; never when `same_group` says they are about different answer groups."""
    if not same_group(run, t, x):
        return False
    a, b = _words(t), _words(x)
    if not _similar(a, b):
        return False
    if not run.param("atest_repeat_entities", False):
        return True
    return not ((a ^ b) & (_entity_words(t) | _entity_words(x)))


def _named_words(text: str) -> set[str]:
    """The normalized words of one text's tokens that name a thing, by `_entity_words`' token rule."""
    return _entity_words(SimpleNamespace(question=text, method=""))


def distinct_entities(run: Any) -> bool:
    """`distinct_entities: true`: two tests that differ in a word naming a thing (a gene, a sample, a mass) are
    never a near copy or one measurement, in the picker or in the chance update's clusters."""
    return bool(run.param("distinct_entities", False))


def differ_by_name(t: Any, x: Any) -> bool:
    """Whether a word that differs between two tests' question + method, or between their `measures`, names a
    thing in either one (`_entity_words`)."""
    a, b = _words(t), _words(x)
    if (a ^ b) & (_entity_words(t) | _entity_words(x)):
        return True
    mt, mx = str(getattr(t, "measures", "") or ""), str(getattr(x, "measures", "") or "")
    wa, wb = set(ct._norm(mt).split()), set(ct._norm(mx).split())
    return bool((wa ^ wb) & (_named_words(mt) | _named_words(mx)))


def same_measure_t(run: Any, t: Any, x: Any) -> bool:
    """Whether tests `t` and `x` measure one quantity (`same_measure` on `measure_key`); under
    `distinct_entities`, not when they differ by a name (`differ_by_name`)."""
    if not same_measure(measure_key(t), measure_key(x)):
        return False
    return not (distinct_entities(run) and differ_by_name(t, x))


def _ran(run: Any) -> list[Any]:
    return [t for t in run.state.atests.values() if t.status not in ("proposed", "dropped")]


# -- which-tests: rules written by code ------------------------------------------------------------

ALL_KINDS = ("name", "number", "category", "yes/no")
YESNO = {"yes", "no", "y", "n", "true", "false"}


def kinds(run: Any) -> tuple[str, ...]:
    """`test_kinds`: the answer kinds a test may have. Left out, every kind and which-tests are
    allowed (configs 55-57); a list restricts both kinds and turns which-tests off."""
    k = run.param("test_kinds", None)
    return tuple(x for x in ALL_KINDS if x in k) if k else ALL_KINDS


def which_on(run: Any) -> bool:
    return not run.param("test_kinds", None)


def kind_of(run: Any, d: Any) -> str:
    """The answer kind of a drafted test. When `test_kinds` is set and the form leaves `answer`
    out (the schema default is number), it is read from the conditions: all yes/no -> yes/no,
    else category, or number where that is allowed and no category is."""
    if which_on(run) or "answer" in getattr(d, "model_fields_set", {"answer"}):
        return d.answer
    whens = [ct._norm(r.when) for r in d.rules if r.when.strip()]
    if whens and all(w in YESNO for w in whens):
        return "yes/no"
    ks = kinds(run)
    return "category" if "category" in ks or "number" not in ks else "number"


def _kinds_text(ks: tuple[str, ...]) -> str:
    say = {"yes/no": "yes or no", "category": "one of a few named outcomes (a category; give each outcome's "
           "bounds in the question)", "number": "a single number (one quantity; write ranges on it)",
           "name": "a name"}
    return "; ".join(say[k] for k in ks)


def guidance(run: Any) -> bool:
    return bool(run.param("test_guidance", False))


def which_rules(run: Any, group: str, grade: str) -> list[dict[str, Any]]:
    """One rule per live named piece of `group` (the answer is that piece: every other piece goes)
    and one for an answer not on the list (every named piece goes; with `test_guidance` it touches
    nothing, since a top item off the list says nothing against the listed ones). With grade lean
    the pieces are weakened instead of removed."""
    live = ct._live(run, group)
    named = [h.id for h in live if h.form != ct.NONE_FORM]
    every = [h.id for h in live]
    key = "weaken" if grade == "lean" else "rule_out"
    rules = []
    for i, p in enumerate(named, 1):
        hit = [x for x in every if x != p]
        rules.append({"id": f"r{i}", "when": f"the answer is {run.state.hypotheses[p].subject}",
                      "rule_out": hit if key == "rule_out" else [], "weaken": hit if key == "weaken" else [],
                      "raise": [], "then": "", "match": p})
    off = [] if guidance(run) else named
    rules.append({"id": f"r{len(named) + 1}", "when": NOT_LISTED, "rule_out": off if key == "rule_out" else [],
                  "weaken": off if key == "weaken" else [], "raise": [], "then": "", "match": ""})
    return rules


def match(run: Any, group: str, answer: str) -> tuple[str, bool]:
    """The piece of `group` an answer names: (id, live). Exact after normalising, else the one piece
    whose value appears as whole words in the answer; ("", False) when none or several do."""
    a = ct._norm(answer)
    if not a:
        return "", False
    pieces = [h for h in run.state.pieces(group) if h.form != ct.NONE_FORM]
    exact = [h for h in pieces if ct._norm(h.subject) == a]
    found = exact or [h for h in pieces if ct._norm(h.subject)
                      and re.search(rf"\b{re.escape(ct._norm(h.subject))}\b", a)]
    if len(found) != 1:
        return "", False
    h = found[0]
    return h.id, h.status != ct.SHELVED


# -- writing ----------------------------------------------------------------------------------------

def _ids(run: Any, refs: list[str]) -> tuple[list[str], list[str]]:
    """(live piece ids, refs naming no live piece)."""
    s, live, bad = run.state, [], []
    for r in refs or []:
        pid = ct._pid(r)
        h = s.hypotheses.get(pid)
        if h is not None and h.group and h.status != ct.SHELVED:
            live.append(pid)
        elif str(r).strip():
            bad.append(str(r).strip())
    return list(dict.fromkeys(live)), bad


def _need_tests(run: Any) -> Any:
    s = run.state
    sent: set[str] = set()

    def soft(key: str, problem: str, **log: Any) -> str | None:
        if key in sent:
            run.ctx.trace.log(f"atomic_tests.{key}", round=run.round, **log)
            return None
        sent.add(key)
        return problem

    lifts = bayes.raise_on(run)
    moves = "removes, weakens or raises" if lifts else "removes or weakens"

    def need(out: Any) -> str | None:
        seen_q, seen_m = {}, {}
        covered: set[str] = set()
        levels: set[str] = set()
        subjects = {ct._norm(h.subject): h for h in ct._live(run) if h.form != ct.NONE_FORM and ct._norm(h.subject)}
        naming = []
        ks = kinds(run)
        for i, t in enumerate(out.tests, 1):
            sg = str(getattr(t, "scores_group", "") or "").strip()
            items = score_tests.template_of(run, sg)
            if items:
                if not any(len(score_tests.candidates(run, g)) >= 2 for g in items):
                    return f'test {i} scores the template "{sg}", but no item of it has two named pieces live.'
                if getattr(t, "better", "") not in ("higher", "lower"):
                    return f"test {i} is a score test; say in `better` whether a higher or a lower score fits better."
                for name in ("question", "method"):
                    if not str(getattr(t, name, "") or "").strip():
                        return f"test {i} has no {name}. Each test needs one question and the method that answers it."
                covered |= {h.id for g in items for h in ct._live(run, g)}
                continue
            if sg:
                if sg not in s.groups:
                    return f'test {i} scores the group "{sg}", which is not a group. Use one of: {", ".join(s.groups)}.'
                if len(score_tests.candidates(run, sg)) < 2:
                    return f'test {i} scores "{sg}", but fewer than two named pieces are live there.'
                if getattr(t, "better", "") not in ("higher", "lower"):
                    return f"test {i} is a score test; say in `better` whether a higher or a lower score fits better."
                for name in ("question", "method"):
                    if not str(getattr(t, name, "") or "").strip():
                        return f"test {i} has no {name}. Each test needs one question and the method that answers it."
                problem = marker_problem(run, i, sg, t)
                if problem:
                    return problem
                covered |= {h.id for h in ct._live(run, sg)}
                continue
            if not which_on(run) and not score_tests.enabled(run) and t.names_candidate.strip():
                return (f"test {i} uses names_candidate, which this run does not allow. Write the rules on its "
                        f"answer yourself. Allowed answers: {_kinds_text(ks)}.")
            if kind_of(run, t) not in ks and not (score_tests.enabled(run) and t.names_candidate.strip()):
                return (f"test {i} has answer kind {kind_of(run, t)}, which this run does not allow. Allowed "
                        f"answers: {_kinds_text(ks)}. Write one rule per outcome.")
            for name in ("question", "method"):
                if not str(getattr(t, name, "") or "").strip():
                    return f"test {i} has no {name}. Each test needs one question and the method that answers it."
            for key, store in (("question", seen_q), ("method", seen_m)):
                k = ct._norm(getattr(t, key))
                if k in store:
                    return (f"tests {store[k]} and {i} have the same {key}. Make them one test whose rules cover "
                            "every answer it can give, and write a different test in its place.")
                store[k] = i
            if t.names_candidate.strip():
                g = t.names_candidate.strip()
                if g not in s.groups:
                    return f'test {i} names the group "{g}", which is not a group. Use one of: {", ".join(s.groups)}.'
                if len([h for h in ct._live(run, g) if h.form != ct.NONE_FORM]) < 2:
                    return f'test {i} asks which piece fills "{g}", but fewer than two named pieces are live there.'
                covered |= {h.id for h in ct._live(run, g)}
                levels.add("strong" if t.grade == "strong" else "lean")
                continue
            if len([r for r in t.rules if r.when.strip()]) < 2:
                return (f"test {i} has fewer than two rules. Write a condition for each answer it could give, and "
                        "what each answer removes or weakens.")
            sets, ups = [], []
            for j, r in enumerate(t.rules, 1):
                out_ids, bad1 = _ids(run, r.rule_out)
                weak_ids, bad2 = _ids(run, r.weaken)
                up_ids, bad3 = _ids(run, raised_ids(r)) if lifts else ([], [])
                if bad1 or bad2 or bad3:
                    return (f"rule {j} of test {i} names {', '.join(bad1 + bad2 + bad3)}, which are not live pieces. "
                            "Name live pieces by id.")
                sets.append(set(out_ids) | set(weak_ids))
                ups.append(set(up_ids))
                covered |= set(out_ids) | set(weak_ids) | set(up_ids)
                levels |= ({"strong"} if out_ids else set()) | ({"lean"} if weak_ids else set())
                text = ct._norm(r.when)
                naming += [h.subject for k, h in subjects.items() if re.search(rf"\b{re.escape(k)}\b", text)]
            if not any(sets) and not any(ups):
                return f"no rule of test {i} {moves} any piece, so its answer changes nothing. Replace it."
            always = set.intersection(*sets) if sets else set()
            if always:
                return (f"every rule of test {i} removes or weakens {', '.join(sorted(always))}, so it goes whichever "
                        "way the answer comes out; that does not test it. Keep it in the rules where the answer "
                        "really counts against it.")
            lifted = set.intersection(*ups) if ups else set()
            if lifted:
                return (f"every rule of test {i} raises {', '.join(sorted(lifted))}, so it gains whichever way the "
                        "answer comes out; that does not test it. Raise it only in the rules whose answer fits it "
                        "better than most other pieces.")
        apart = [(g, a, b) for g, a, b in tied_leaders(run) if not any(
            splits([(_ids(run, r.rule_out)[0], _ids(run, r.weaken)[0], _ids(run, raised_ids(r))[0] if lifts else [])
                    for r in t.rules if r.when.strip()], a, b)
            for t in out.tests)]
        if apart:
            problem = soft("contrast", (
                "no test sets apart " + "; ".join(f"[{a}] and [{b}] in `{g}`" for g, a, b in apart) + ". For each "
                "pair, add a test with one rule that rules out the second piece, one that rules out the first, and "
                "one for any other answer that removes neither."), pairs=[[g, a, b] for g, a, b in apart])
            if problem:
                return problem
        if score_tests.enabled(run) and not any(
                str(getattr(t, "scores_group", "") or "").strip() or t.names_candidate.strip() for t in out.tests):
            problem = soft("no_score_tests", (
                "the form has no score test and no name test. Only those, and rule tests that compute what the "
                "pieces state (`link: computed`), move the chances. Add at least two: a score test where the data "
                "(with reference data the task allows) give a number for each piece, or a name test that computes "
                "the answer itself." + (" When the pieces are names that the data cannot give a value for, write a "
                "feature score test: list in `markers` the features each piece predicts." if score_tests.markers_on(run)
                else "")))
            if problem:
                return problem
        if naming:
            problem = soft("names_piece", (
                f"some conditions name pieces ({', '.join(dict.fromkeys(naming))}). The person who runs the test does "
                "not see the pieces: write each condition about the answer alone, or use names_candidate for a test "
                "whose answer names a piece."), pieces=list(dict.fromkeys(naming)))
            if problem:
                return problem
        if measured(run):
            bare_m = [i for i, t in enumerate(out.tests, 1) if not str(getattr(t, "measures", "") or "").strip()]
            if bare_m:
                problem = soft("measures", (
                    f"test{'s' if len(bare_m) > 1 else ''} {', '.join(map(str, bare_m))} name no measurement. In "
                    "`measures`, name the quantity each method computes in a few words, without its filters, "
                    "cut-offs, normalisation or thresholds; tests of the same quantity count once."), tests=bare_m)
                if problem:
                    return problem
        n = int(run.param("n_tests", 12))
        if len(out.tests) < n:
            problem = soft("few", (f"the form has {len(out.tests)} tests; write {n}, each a different question or "
                                   "measurement."), tests=len(out.tests), n=n)
            if problem:
                return problem
        repeats = [(i, old.id) for i, t in enumerate(out.tests, 1) for old in _ran(run) if _repeat(run, t, old)]
        if repeats:
            problem = soft("repeat", (
                "these tests repeat ones already run: " + ", ".join(f"test {i} (like {o})" for i, o in repeats)
                + ". Their answers are in the tests already run; replace them with different tests."),
                repeats=[o for _, o in repeats])
            if problem:
                return problem
        if ct.grades(run) and len(levels) == 1:
            lv = next(iter(levels))
            problem = soft("flat_grades", (
                f"every rule you wrote {'removes' if lv == 'strong' else 'only weakens'} pieces. Use the whole scale: "
                "rule_out where the answer would surprise you if that piece were the answer, weaken where it would "
                "not. Revise and submit again."), level=lv)
            if problem:
                return problem
        bare = [h.id for h in ct._live(run) if h.form != ct.NONE_FORM and h.id not in covered]
        if bare:
            problem = soft("uncovered", (
                f"no test {moves} {', '.join(bare)}, so this round cannot touch "
                f"{'it' if len(bare) == 1 else 'them'}. Add or change tests so every live piece is "
                f"{'removed, weakened or raised' if lifts else 'removed or weakened'} by some rule, then submit "
                "again."), pieces=bare)
            if problem:
                return problem
        return None
    return need


def presence_gate(run: Any) -> bool:
    """`presence_gate: true`: a test about whether things occur counts for nothing when none of the things it
    names occurs anywhere in the task's own data files (`in_data`)."""
    return bool(run.param("presence_gate", False))


def linked(run: Any) -> bool:
    return bayes.links_on(run) or presence_gate(run)


def marker_problem(run: Any, i: int, group: str, draft: Any) -> str | None:
    """A feature score test (`score_markers`) must list features for every live named piece of its group, at
    least `marker_min` each, and no piece may get more than twice the features of another."""
    if not score_tests.markers_on(run) or not getattr(draft, "markers", None):
        return None
    lists = score_tests.markers_of(run, group, draft)
    want = [h.id for h in score_tests.candidates(run, group)]
    least = int(run.param("marker_min", 3))
    missing = [p for p in want if len(lists.get(p, [])) < least]
    if missing:
        return (f"test {i} is a feature score test, but {', '.join(missing)} {'has' if len(missing) == 1 else 'have'} "
                f"fewer than {least} features. List at least {least} features for every live piece of the group, "
                "the same number for each where you can.")
    sizes = [len(v) for v in lists.values()]
    if max(sizes) > 2 * min(sizes):
        return (f"test {i} lists {min(sizes)} features for one piece and {max(sizes)} for another. A piece with more "
                "features has more chances to be found: give every piece about the same number.")
    return None


def row_numbers(run: Any) -> dict[str, str]:
    """The writer's weaken and rule-out numbers for the test-writing prompt. Under `row_numbers_in_prompts`
    both (`bayes_weaken`, `bayes_rule_out`); else only those the config sets. A number not given leaves the
    prompt's own 0.7 / 0.05 text, as the frozen arms send."""
    if run.param("row_numbers_in_prompts", False):
        wk, wo = bayes._weights(run)
        return {"w_weaken": f"{wk:g}", "w_out": f"{wo:g}"}
    out = {}
    for key, name in (("bayes_weaken", "w_weaken"), ("bayes_rule_out", "w_out")):
        v = run.param(key, None)
        if v is not None:
            out[name] = f"{float(v):g}"
    return out


def _template_line(run: Any, name: str, groups: list[str]) -> str:
    """A template as the writer sees it: its name and item count; under `shared_value_templates`, whose item
    groups need not start with the name, also the groups."""
    if not ct.shared_values_on(run):
        return f"{name} ({len(groups)} items)"
    shown = ", ".join(f"`{g}`" for g in groups[:12]) + (f" and {len(groups) - 12} more" if len(groups) > 12 else "")
    return f"{name} ({len(groups)} items: groups {shown})"


def shared_leaders(run: Any) -> list[tuple[str, str, list[str]]]:
    """`separate_shared_leaders`: per template, the leading values that lead two or more of its items, each as
    (template, value, items). A leader counts when its chance is at least twice its item's median chance."""
    if not run.param("separate_shared_leaders", False) or not bayes.on(run):
        return []
    s, ch, out = run.state, bayes.chances(run), []
    for name, groups in s.templates.items():
        by_value: dict[str, list[str]] = {}
        for g in groups:
            named = [h for h in ct._live(run, g) if h.form != ct.NONE_FORM]
            if len(named) < 2:
                continue
            values = sorted(ch.get(h.id, 0.0) for h in named)
            median = values[len(values) // 2]
            top = max(named, key=lambda h: ch.get(h.id, 0.0))
            if ch.get(top.id, 0.0) >= 2 * median > 0:
                by_value.setdefault(top.subject, []).append(g)
        out += [(name, v, gs) for v, gs in by_value.items() if len(gs) > 1]
    return out


def _shared_leaders_line(found: list[tuple[str, str, list[str]]]) -> str:
    parts = [f"in template {t}, items {', '.join(f'`{g}`' for g in gs)} all lead with the value `{v}`"
             for t, v, gs in found]
    return ("The tests so far do not tell some items apart: " + "; ".join(parts) + ". If the question needs a "
            "different value for each of these items, write at least one test whose answer differs between these "
            "items: it measures a property that one item has and the other does not, not how well each value fits "
            "every item alike.")


def contrast_on(run: Any) -> bool:
    """`contrast_tied_leaders` (needs `contender_update: bayes`): tied leaders get a test that sets them apart."""
    return bool(run.param("contrast_tied_leaders", False)) and bayes.on(run)


def tied_leaders(run: Any) -> list[tuple[str, str, str]]:
    """`contrast_tied_leaders`, from round 2: per answer group (not a template item) whose two most likely live
    named pieces are within `tie_ratio` (1.5) of each other, (group, first piece id, second piece id)."""
    if not contrast_on(run) or int(run.round) < 2:
        return []
    s, ch, out = run.state, bayes.chances(run), []
    items = {g for gs in s.templates.values() for g in gs}
    ratio = float(run.param("tie_ratio", 1.5))
    for g in s.groups:
        if g in items:
            continue
        named = sorted((h for h in ct._live(run, g) if h.form != ct.NONE_FORM), key=lambda h: -ch.get(h.id, 0.0))
        if len(named) >= 2 and ch.get(named[0].id, 0.0) < ratio * ch.get(named[1].id, 0.0):
            out.append((g, named[0].id, named[1].id))
    return out


def _rank(rule_out: Any, weaken: Any, p: str, up: Any = ()) -> int:
    return 0 if p in rule_out else 1 if p in weaken else 3 if p in up else 2


def splits(rules: list[tuple[Any, ...]], a: str, b: str) -> bool:
    """Whether rules, as (rule_out ids, weaken ids[, raise ids]) tuples, include one outcome that puts `b` below
    `a` and one that puts `a` below `b`."""
    ranked = [(_rank(r[0], r[1], a, r[2] if len(r) > 2 else ()), _rank(r[0], r[1], b, r[2] if len(r) > 2 else ()))
              for r in rules]
    return any(rb < ra for ra, rb in ranked) and any(ra < rb for ra, rb in ranked)


def _test_splits(t: Any, a: str, b: str) -> bool:
    return bool(t.rules) and splits([(r["rule_out"], r["weaken"], bayes.raised(r)) for r in t.rules], a, b)


def _contrast_line(run: Any, pairs: list[tuple[str, str, str]]) -> str:
    s = run.state
    shown = "; ".join(f"in `{g}`, [{a}] {s.hypotheses[a].subject} and [{b}] {s.hypotheses[b].subject}"
                      for g, a, b in pairs)
    return ("The tests so far do not set these leading pieces apart: " + shown + ". For each pair, write at least "
            "one test on a property of the data that comes out one way if the first piece is the answer and another "
            "way if the second is: one rule for the answer the first piece predicts, which rules out the second; one "
            "rule for the answer the second piece predicts, which rules out the first; and one rule for any other "
            "answer, which removes neither. Where you can, measure the quantity the question asks for. Code runs the "
            "best such test for each pair before the other tests.")


def tests_step(run: Any) -> Any:
    from sheldon.methods.sheldon.run import Step  # noqa: PLC0415

    s = run.state
    pairs = tied_leaders(run)
    if pairs:
        run.ctx.trace.log("atomic_tests.tied_leaders", round=run.round,
                          pairs=[{"group": g, "first": a, "second": b} for g, a, b in pairs])
    found = shared_leaders(run)
    logged = test_log.on(run)
    log = test_log.text(run) if logged else ""
    if logged:
        test_log.save(run, log)
    ctx = dict(situation=run.situation(), n=int(run.param("n_tests", 12)), k=int(run.param("contender_k", 8)),
               pieces=s.render_pieces(compact=ct.item_templates_on(run), bare=True) if logged else ct.render_pieces(run),
               tests="" if logged else s.render_atests(), observations="" if logged else s.render_observations(),
               test_log=logged, log=log,
               survive=survive(run), guidance=guidance(run), kinds=kinds(run), all_kinds=which_on(run),
               net=measured(run), info=info(run) or edges(run), links=bayes.links_on(run),
               presence=presence_gate(run), scores=score_tests.enabled(run), markers=score_tests.markers_on(run),
               expected_neutral=bayes.expected_is_neutral(run), expected_counts=bayes.expected_counts(run),
               templates=", ".join(_template_line(run, k, v) for k, v in s.templates.items()
                                   if score_tests.template_of(run, k)),
               value_baseline=bool(run.param("score_value_baseline", False)),
               item_blind_keeps=bool(run.param("item_blind_keeps_scores", False)),
               shared_leaders=_shared_leaders_line(found) if found else "",
               contrast=_contrast_line(run, pairs) if pairs else "",
               rows=("conservative" if run.param("writer_conservative", False) else True) if bayes.row_mode(run) else False,
               raise_value=f"{bayes.raise_weight(run):g}" if bayes.raise_on(run) else "",
               **row_numbers(run))
    if found:
        run.ctx.trace.log("atomic_tests.shared_leaders", round=run.round,
                          leaders=[{"template": t, "value": v, "items": gs} for t, v, gs in found])
    if score_tests.markers_on(run):
        schema, tool = AtomicTestsMarkedOut, SUBMIT_TESTS_MARKED
    elif score_tests.enabled(run):
        schema, tool = AtomicTestsScoredOut, SUBMIT_TESTS_SCORED
    elif linked(run):
        schema, tool = AtomicTestsLinkedOut, SUBMIT_TESTS_LINKED
    else:
        schema, tool = (AtomicTestsNetOut, SUBMIT_TESTS_NET) if measured(run) else (AtomicTestsOut, SUBMIT_TESTS)
    if bayes.raise_on(run):
        schema = with_raise(schema)
        tool = submit_tool(tool["name"], tool["description"], schema)
    return Step("tests", ctx, schema, tool, "tests",
                steps=int(run.param("claims_probe_calls", 4)), require=_need_tests(run))


def apply_tests(run: Any, out: AtomicTestsOut | None) -> list[str]:
    s, made = run.state, []
    for t in s.atests.values():
        if t.status == "proposed":  # an earlier round's unpicked test: its rules may be stale
            t.status = "dropped"
    for d in (out.tests if out else []):
        if not d.question.strip() or not d.method.strip():
            continue
        sg = str(getattr(d, "scores_group", "") or "").strip() if score_tests.enabled(run) else ""
        items = score_tests.template_of(run, sg)
        if items and getattr(d, "better", "") in ("higher", "lower"):
            t = s.add_atest(d.question, d.method, "number", [], run.round,
                            measures=str(getattr(d, "measures", "") or ""))
            t.score_group, t.score_items, t.better, t.link = sg, list(items), d.better, "computed"
            t.score = score_tests.PRIORITY
            made.append(t.id)
            continue
        if sg:
            if sg not in s.groups or getattr(d, "better", "") not in ("higher", "lower"):
                continue
            t = s.add_atest(d.question, d.method, "number", [], run.round,
                            measures=str(getattr(d, "measures", "") or ""))
            t.score_group, t.better, t.link = sg, d.better, "computed"
            t.markers = score_tests.markers_of(run, sg, d)
            t.score = score_tests.PRIORITY
            made.append(t.id)
            continue
        ng = d.names_candidate.strip() if score_tests.enabled(run) else ""
        if ng:
            if ng not in s.groups:
                continue
            t = s.add_atest(d.question, d.method, "name", [], run.round,
                            measures=str(getattr(d, "measures", "") or ""))
            t.score_group, t.better, t.link = ng, "name", "computed"
            t.score = score_tests.PRIORITY
            made.append(t.id)
            continue
        kind = kind_of(run, d)
        if (not which_on(run) and d.names_candidate.strip()) or kind not in kinds(run):
            run.ctx.trace.log("atomic_tests.kind_dropped", round=run.round, question=d.question[:120], answer_kind=kind)
            continue
        g = d.names_candidate.strip()
        if g:
            if g not in s.groups:
                continue
            rules = which_rules(run, g, d.grade)
        else:
            rules = []
            for j, r in enumerate(d.rules, 1):
                if not r.when.strip():
                    continue
                out_ids, weak_ids = _ids(run, r.rule_out)[0], _ids(run, r.weaken)[0]
                up_ids = ([p for p in _ids(run, raised_ids(r))[0] if p not in out_ids and p not in weak_ids]
                          if bayes.raise_on(run) else [])
                rules.append({"id": f"r{j}", "when": r.when.strip(), "rule_out": out_ids, "weaken": weak_ids,
                              "raise": up_ids, "then": r.then.strip(), "match": ""})
        t = s.add_atest(d.question, d.method, kind, rules, run.round, blank=g, grade=d.grade if g else "",
                        measures=str(getattr(d, "measures", "") or ""))
        if bayes.links_on(run):
            t.link = str(getattr(d, "link", "") or "expected")
        if presence_gate(run):
            t.presence_items = [str(x).strip() for x in (getattr(d, "presence_items", None) or []) if str(x).strip()]
        if edges(run):
            t.score = builtins.round(bayes.edge_cut(run, t, ct.shares(run), bayes.expected_r(run)), 4)
        else:
            t.score = builtins.round(bayes.info_gain(run, t, ct.shares(run), bayes.expected_r(run)) if info(run)
                                     else sum(removal(run, t, ct.shares(run)).values()), 3)
        made.append(t.id)
    entries = [(p, "strong") for tid in made for r in s.atests[tid].rules for p in r["rule_out"]] + \
              [(p, "lean") for tid in made for r in s.atests[tid].rules for p in r["weaken"]]
    run.ctx.trace.log("atomic_tests.written", round=run.round, tests=made,
                      scores={tid: s.atests[tid].score for tid in made},
                      which=[tid for tid in made if s.atests[tid].blank],
                      grades={"strong": sum(1 for _, g in entries if g == "strong"),
                              "lean": sum(1 for _, g in entries if g == "lean")})
    return made


# -- the odds and the pick --------------------------------------------------------------------------

def _groups_of(run: Any, t: Any) -> list[str]:
    s = run.state
    if t.blank:
        return [t.blank]
    ids = {p for r in t.rules for p in r["rule_out"] + r["weaken"] + bayes.raised(r)}
    return list(dict.fromkeys(s.hypotheses[p].group for p in ids if p in s.hypotheses and s.hypotheses[p].group))


def _keeps(t: Any, p: str) -> list[dict[str, Any]]:
    return [r for r in t.rules if p not in r["rule_out"] and p not in r["weaken"]]


def p_rules(run: Any, t: Any, sh: dict[str, float]) -> dict[str, float]:
    """The chance each rule fires: every live piece's share is spread evenly over the rules that keep
    it (a piece no rule names spreads over all of them); summed per group, averaged over groups."""
    out = {r["id"]: 0.0 for r in t.rules}
    groups = _groups_of(run, t)
    for g in groups:
        live = [h.id for h in ct._live(run, g)]
        tot = sum(sh.get(p, 0.0) for p in live) or 1.0
        for p in live:
            keep = _keeps(t, p)
            for r in keep:
                out[r["id"]] += sh.get(p, 0.0) / tot / len(keep)
    return {k: v / len(groups) for k, v in out.items()} if groups else out


def survive(run: Any) -> bool:
    return str(run.param("pick_score", "removal")) == "survive"


def info(run: Any) -> bool:
    """`pick_score: info` (with `contender_update: bayes`): pick by expected information gain."""
    return str(run.param("pick_score", "removal")) == "info"


def edges(run: Any) -> bool:
    """`pick_score: edges` (with `contender_update: bayes`): pick by the expected weight of the links between
    rival pieces that a test cuts (`bayes.edge_cut`)."""
    return str(run.param("pick_score", "removal")) == "edges"


def _touched(run: Any, r: dict[str, Any], sh: dict[str, float]) -> dict[str, float]:
    """`pick_score: survive`: per group, the share of its live odds that rule `r` touches (ruled out
    or weakened, both counted in full): the chance the answer is among them."""
    s, out = run.state, {}
    hit = set(r["rule_out"]) | set(r["weaken"])
    for g in dict.fromkeys(s.hypotheses[p].group for p in hit if p in s.hypotheses):
        live = [h.id for h in ct._live(run, g)]
        tot = sum(sh.get(p, 0.0) for p in live) or 1.0
        out[g] = sum(sh.get(p, 0.0) for p in live if p in hit) / tot
    return out


def removal(run: Any, t: Any, sh: dict[str, float]) -> dict[str, float]:
    """Each live piece's chance of being removed by this test: summed over rules, the chance the
    rule fires times 1 (it rules the piece out) or 1/2 (it weakens it, one of two strikes). With
    `pick_score: survive` each rule's term is also times (1 - the share of its group the rule
    touches), so a test that cuts a group about in half scores best and one that removes nearly
    every piece, or almost none, scores low."""
    pr, live, s = p_rules(run, t, sh), {h.id for h in ct._live(run)}, run.state
    out: dict[str, float] = {}
    for r in t.rules:
        keep = {g: 1 - f for g, f in _touched(run, r, sh).items()} if survive(run) else None
        for p, w in [(p, 1.0) for p in r["rule_out"]] + [(p, 0.5) for p in r["weaken"]]:
            if p in live:
                d = keep.get(s.hypotheses[p].group, 1.0) if keep is not None else 1.0
                out[p] = out.get(p, 0.0) + w * pr[r["id"]] * d
    return out


def pick(run: Any, k: int) -> list[Any]:
    s = run.state
    ran = _ran(run)
    pool = [t for t in s.atests.values() if t.status == "proposed" and not any(_repeat(run, t, x) for x in ran)]
    skipped = [t.id for t in s.atests.values() if t.status == "proposed" and t not in pool]
    sh = ct.shares(run)

    def clash(t: Any, ch: list[Any]) -> bool:
        return any(same_group(run, t, x) and (
            ct._norm(t.question) == ct._norm(x.question) or ct._norm(t.method) == ct._norm(x.method)
            or (_similar(_words(t), _words(x)) and not (distinct_entities(run) and differ_by_name(t, x))))
            for x in ch)

    if info(run) or edges(run):
        return _pick_info(run, k, pool, skipped, sh, clash)
    rem = {t.id: removal(run, t, sh) for t in pool}
    chosen, gains = ct.greedy(pool, rem, k, clash)
    for t in chosen:
        t.status = "picked"
    if len(chosen) < k:
        run.ctx.trace.log("contenders.pick_short", round=run.round, picked=len(chosen), k=k, pool=len(pool))
    run.ctx.trace.log("contenders.pick", round=run.round, picked=[t.id for t in chosen], gains=gains,
                      expected={t.id: builtins.round(sum(rem[t.id].values()), 3) for t in pool},
                      repeats=skipped, odds=ct.odds(run), score=str(run.param("pick_score", "removal")))
    return chosen


def stop_without_gain(run: Any) -> bool:
    """`stop_without_gain: true`: the picker takes no test whose expected gain is 0 (no fill, `pick_fill` is
    ignored), and a round in which no test is picked ends the loop (`atomic_tests.no_gain`, stop reason
    nothing_to_test), so the final step answers with the tests already run."""
    return bool(run.param("stop_without_gain", False))


def _pick_info(run: Any, k: int, pool: list[Any], skipped: list[str], sh: dict[str, float], clash: Any) -> list[Any]:
    """`pick_score: info`: the `k` tests with the largest expected information gain under the current
    chances, skipping a test that repeats one already taken or measures the same quantity."""
    r = bayes.expected_r(run)
    value = bayes.edge_cut if edges(run) else bayes.info_gain
    gain = {t.id: score_tests.PRIORITY if score_tests.is_score(t) else value(run, t, sh, r) for t in pool}
    chosen: list[Any] = []
    contrast = []
    for g, a, b in tied_leaders(run):
        best = max((t for t in pool if t not in chosen and _test_splits(t, a, b) and not clash(t, chosen)),
                   key=lambda t: gain[t.id], default=None)
        if best is not None and len(chosen) < k:
            chosen.append(best)
            contrast.append({"group": g, "first": a, "second": b, "test": best.id})
    if contrast:
        run.ctx.trace.log("atomic_tests.contrast_picked", round=run.round, picked=contrast)
    for t in sorted(pool, key=lambda t: -gain[t.id]):
        if len(chosen) >= k:
            break
        if gain[t.id] <= 1e-9 or clash(t, chosen):
            continue
        if any(same_group(run, t, x) and same_measure_t(run, t, x) for x in chosen):
            continue
        chosen.append(t)
    filled = []
    if run.param("pick_fill", False) and not stop_without_gain(run) and len(chosen) < k:
        # tests that move no chance still give the final step their answers
        for t in pool:
            if len(chosen) >= k:
                break
            if t not in chosen and not clash(t, chosen):
                chosen.append(t)
                filled.append(t.id)
    for t in chosen:
        t.status = "picked"
    if len(chosen) < k:
        run.ctx.trace.log("contenders.pick_short", round=run.round, picked=len(chosen), k=k, pool=len(pool))
    run.ctx.trace.log("contenders.pick", round=run.round, picked=[t.id for t in chosen], filled=filled,
                      gains={t.id: builtins.round(gain[t.id], 4) for t in chosen},
                      expected={t.id: builtins.round(gain[t.id], 4) for t in pool}, repeats=skipped,
                      odds="bayes", score="edges" if edges(run) else "info", expected_r=builtins.round(r, 3))
    return chosen


# -- running a test ---------------------------------------------------------------------------------

def _need_answer(out: Any) -> str | None:
    if str(getattr(out, "finding", "") or "").strip():
        return None
    return "the form has no finding. Say what the commands printed, with the numbers."


def is_blind(t: Any) -> bool:
    """Whether the test's runner is kept from the pieces: rule tests and name tests are; a score test
    that scores the candidates is shown them."""
    return not score_tests.is_score(t) or t.better == "name"


def run_tools(run: Any, t: Any) -> Any:
    """The probe view for the test's runner, or None for the stage's usual view.

    Under `blind_test_runs_see_retrievals: false` a blind runner gets a shell that cannot read the
    task's retrievals directory, where the list step, the writer and the score-test runners left
    the candidate names."""
    tools = getattr(run.ctx, "tools", None)
    if tools is None or run.param("blind_test_runs_see_retrievals", True) or not is_blind(t):
        return None
    return tools.without_retrievals()


def setup_notes_on(run: Any) -> bool:
    return bool(run.param("runner_setup_notes", False)) or bool(run.param("runner_setup_call", False))


def _names_a_piece(run: Any, text: str) -> bool:
    low = f" {ct._norm(text)} "
    return any(len(v) >= 4 and f" {v} " in low for v in
               {ct._norm(h.subject) for h in run.state.hypotheses.values() if h.group and h.form != ct.NONE_FORM})


def render_setup_notes(run: Any, blind: bool = True) -> str:
    """The setup notes so far, newest last, at most `setup_notes_chars` (4000) characters, oldest cut first; for
    a runner kept from the pieces (`blind`), a note that names a piece's value is left out."""
    notes = [n for n in run.state.setup_notes if not (blind and _names_a_piece(run, n["text"]))]
    lines = [f"- from {n['by']} (round {n['round']}): {n['text']}" for n in notes]
    cap, out, size = int(run.param("setup_notes_chars", 4000)), [], 0
    for line in reversed(lines):
        if size + len(line) > cap and out:
            break
        out.append(line)
        size += len(line) + 1
    return "\n".join(reversed(out))


def keep_setup_note(run: Any, by: str, text: str) -> None:
    text = " ".join(str(text or "").split())[:int(run.param("setup_note_chars", 800))]
    if not text:
        return
    run.state.setup_notes.append({"by": by, "round": run.round, "text": text})
    run.ctx.trace.log("atomic_tests.setup_note", round=run.round, by=by, chars=len(text))


def run_step(run: Any, t: Any) -> Any:
    """The test's runner call; under `runner_setup_notes` (or `runner_setup_call`) the form also asks what was
    set up (`setup`) and the prompt shows the setup notes of earlier runners."""
    step = _plain_run_step(run, t)
    if not setup_notes_on(run):
        return step
    schema = with_setup(step.schema)
    tool = submit_tool(step.tool["name"], step.tool["description"], schema)
    ctx = {**step.context, "setup_on": True, "setup_notes": render_setup_notes(run, blind=is_blind(t))}
    return replace(step, context=ctx, schema=schema, tool=tool)


def setup_step(run: Any, chosen: list[Any]) -> Any:
    """`runner_setup_call`: one call before the round's runners that prepares, in the shared workspace, what the
    chosen tests' methods need, blind to the pieces and to every answer."""
    from sheldon.methods.sheldon.run import Step  # noqa: PLC0415

    tests = "\n".join(f"- [{t.id}] {t.question} Method: {t.method}" for t in chosen)
    ctx = dict(situation=run.situation(), tests=tests, setup_notes=render_setup_notes(run))
    return Step("runner_setup", ctx, RunnerSetupOut, SUBMIT_RUNNER_SETUP, "runner_setup",
                steps=int(run.param("runner_setup_steps", 12)))


def _plain_run_step(run: Any, t: Any) -> Any:
    from sheldon.methods.sheldon.run import Step  # noqa: PLC0415

    rules = "\n".join(f"- {r['id']}: if {r['when']}" for r in t.rules)
    steps = int(run.param("claim_probe_calls", 6))
    if score_tests.is_score(t) and t.better == "name":
        ctx = dict(situation=run.situation(), id=t.id, question=t.question, method=t.method, answer_type="name",
                   which=True, kinds=kinds(run), all_kinds=which_on(run), rules="", candidates="", better="",
                   ranking=bool(run.param("name_ranking", False)),
                   steps=steps if run.param("test_turn_notice", False) else 0)
        if run.param("name_ranking", False):
            return Step("test_run", ctx, AtomicNameResultOut, SUBMIT_TEST_NAME, f"test_run.{t.id}",
                        steps=steps, require=_need_answer)
        return Step("test_run", ctx, AtomicResultOut, SUBMIT_TEST_RESULT, f"test_run.{t.id}",
                    steps=steps, require=_need_answer)
    if score_tests.is_score(t) and t.score_items:
        ctx = dict(situation=run.situation(), id=t.id, question=t.question, method=t.method,
                   answer_type="item scores", which=False, kinds=kinds(run), all_kinds=which_on(run), rules="",
                   better=t.better, candidates="", items=score_tests.items_text(run, t),
                   table_ids=score_tests.table_ids_on(run),
                   steps=steps if run.param("test_turn_notice", False) else 0)
        return Step("test_run", ctx, AtomicItemScoreResultOut, SUBMIT_TEST_ITEM_SCORES, f"test_run.{t.id}",
                    steps=steps, require=score_tests.need_item_scores)
    if score_tests.is_score(t):
        ctx = dict(situation=run.situation(), id=t.id, question=t.question, method=t.method, answer_type="scores",
                   which=False, kinds=kinds(run), all_kinds=which_on(run), rules="", better=t.better,
                   candidates=score_tests.candidates_text(run, t.score_group, t.markers),
                   markers=bool(t.markers),
                   score_absent=score_tests.absent_on(run),
                   steps=steps if run.param("test_turn_notice", False) else 0)
        if score_tests.absent_on(run):
            return Step("test_run", ctx, AtomicScoreRowsResultOut, SUBMIT_TEST_SCORE_ROWS, f"test_run.{t.id}",
                        steps=steps, require=score_tests.need_scores)
        return Step("test_run", ctx, AtomicScoreResultOut, SUBMIT_TEST_SCORES, f"test_run.{t.id}",
                    steps=steps, require=score_tests.need_scores)
    ctx = dict(situation=run.situation(), id=t.id, question=t.question, method=t.method,
               answer_type=t.answer_type, which=bool(t.blank), kinds=kinds(run), all_kinds=which_on(run),
               rules=f"**Rules**\n\n{rules}" if rules else "", candidates="", better="",
               steps=steps if run.param("test_turn_notice", False) else 0)
    return Step("test_run", ctx, AtomicResultOut, SUBMIT_TEST_RESULT, f"test_run.{t.id}",
                steps=steps, require=_need_answer)


def apply_answer(run: Any, t: Any, out: AtomicResultOut | None, retrievals: list[Any]) -> str:
    """File the answer as one observation: the fired rule refutes the pieces it removes or weakens
    and supports the pieces it keeps that another rule would have removed or weakened."""
    from sheldon.methods.sheldon.stages import file_observations  # noqa: PLC0415

    s = run.state
    out = out or AtomicResultOut()
    if setup_notes_on(run):
        keep_setup_note(run, t.id, getattr(out, "setup", ""))
    file_observations(run, out.observations, retrievals, "test_run")
    if score_tests.is_score(t):
        score_tests.apply(run, t, out, retrievals)
        content = (f"Test {t.id}: {t.question} Method: {t.method} Scores ({t.better} fits better): "
                   f"{t.answer or '?'}. {out.finding.strip()}")
        sources = [x for x in out.sources if str(x).strip()] or [r.id for r in retrievals]
        found, _ = s.observe_all(content, "", sources, run.round, "test_run", [])
        t.observation = found[0].id if found else ""
        run.ctx.trace.log("atomic_tests.run", round=run.round, test=t.id, answer=t.answer[:400], rule="scores",
                          status=t.status, observation=t.observation, verdicts=0)
        return t.observation
    t.answer = out.answer.strip()
    said = ct._norm(out.rule)
    fired = None
    if said != "unclear" and (t.answer or said not in ("", "none")):
        if t.blank:
            pid, live = match(run, t.blank, t.answer)
            if pid and not live:
                run.ctx.trace.log("atomic_tests.named_removed", round=run.round, test=t.id, piece=pid)
            want = pid if pid and live else ""
            fired = next((r for r in t.rules if r["match"] == want), None)
        else:
            fired = next((r for r in t.rules if ct._norm(r["id"]) == said), None)
    t.status = "unclear" if said == "unclear" or (not t.answer and fired is None) else "done"
    t.fired = fired["id"] if fired else ""
    if run.param("denoise_code_check", False):
        from sheldon.methods.sheldon.denoise import traced  # noqa: PLC0415

        printed = "\n".join(r.result.render(limit=200_000) for r in retrievals)
        t.printed = bool(retrievals) and traced(f"{t.answer} {out.finding}", printed)
    if presence_gate(run) and t.presence_items:
        t.in_data = data_has_any(run, t.presence_items)
        run.ctx.trace.log("atomic_tests.presence", round=run.round, test=t.id, items=t.presence_items,
                          in_data=t.in_data)
    verdicts = []
    if fired is not None:
        hit = fired["rule_out"] + fired["weaken"]
        others = {p for r in t.rules if r is not fired for p in r["rule_out"] + r["weaken"]}
        for p in hit:
            verdicts.append({"hypothesis": p, "relation": "refutes",
                             "why": f"{t.id} answered {t.answer}; {fired['id']} ({fired['when']}) "
                                    f"{'rules it out' if p in fired['rule_out'] else 'weakens it'}"})
        for p in sorted(others - set(hit)):
            verdicts.append({"hypothesis": p, "relation": "supports",
                             "why": f"{t.id} answered {t.answer}; {fired['id']} keeps it where another answer would not"})
        for p in [x for x in bayes.raised(fired) if x not in hit and x not in others]:
            verdicts.append({"hypothesis": p, "relation": "supports",
                             "why": f"{t.id} answered {t.answer}; {fired['id']} ({fired['when']}) raises it"})
    rule = f"Rule {fired['id']} ({fired['when']}) fired." if fired else \
        ("No rule fired." if t.status == "done" else "Unclear.")
    content = f"Test {t.id}: {t.question} Method: {t.method} Answer: {t.answer or '?'}. {rule} {out.finding.strip()}"
    if test_log.on(run):
        t.finding = out.finding.strip()
    sources = [x for x in out.sources if str(x).strip()] or [r.id for r in retrievals]
    found, _ = s.observe_all(content, "", sources, run.round, "test_run", verdicts)
    t.observation = found[0].id if found else ""
    run.ctx.trace.log("atomic_tests.run", round=run.round, test=t.id, answer=t.answer, rule=t.fired,
                      status=t.status, observation=t.observation, verdicts=len(verdicts))
    return t.observation


# -- the presence gate ------------------------------------------------------------------------------

#: Data files larger than this are not read by the presence gate; an item found only there reads as absent,
#: which makes its test count for nothing (the safe side).
PRESENCE_MAX_BYTES = 200 * 1024 * 1024


def data_files(run: Any) -> list[Any]:
    """The task's own data files: the entries of the shell's start folder that link to files outside it (the
    benchmark's read-only copy), followed into folders. Files the agent wrote are not data."""
    from pathlib import Path  # noqa: PLC0415

    from sheldon.core.probes import ShellProbe  # noqa: PLC0415

    probes = getattr(getattr(run.ctx, "tools", None), "probes", None) or {}
    roots = [Path(p.cwd) for p in probes.values() if isinstance(p, ShellProbe) and getattr(p, "cwd", None)]
    out = []
    for root in roots:
        if not root.is_dir():
            continue
        for entry in sorted(root.iterdir()):
            if not entry.is_symlink():
                continue
            target = entry.resolve()
            files = [target] if target.is_file() else sorted(x for x in target.rglob("*") if x.is_file())
            out += [f for f in files if f.stat().st_size <= PRESENCE_MAX_BYTES]
    return out


def data_has_any(run: Any, items: list[str]) -> bool | None:
    """Whether any item occurs (case-insensitive, as a substring) in a text data file; None when no data file
    is found, so the gate does nothing. Binary and compressed files are skipped."""
    import subprocess  # noqa: PLC0415

    files = data_files(run)
    if not files:
        return None
    argv = ["grep", "-r", "-I", "-i", "-F", "-q"] + [x for item in items for x in ("-e", item)] + ["--"]
    try:
        for i in range(0, len(files), 200):
            res = subprocess.run(argv + [str(f) for f in files[i:i + 200]], capture_output=True, timeout=120)
            if res.returncode == 0:
                return True
    except (OSError, subprocess.SubprocessError):
        return None
    return False


# -- evidence and removal ---------------------------------------------------------------------------

def _robust(run: Any, t: Any) -> Any:
    o = run.state.observations.get(t.observation) if t.observation else None
    return o if o is not None and o.tier == "robust" else None


def corroborated(run: Any, pid: str) -> bool:
    """A robust answer kept the piece while another rule of the same test would have ruled it out or
    weakened it: the piece survived a test that could have removed it."""
    for t in run.state.atests.values():
        fired = next((r for r in t.rules if r["id"] == t.fired), None)
        if not t.applied or fired is None or _robust(run, t) is None:
            continue
        if pid in fired["rule_out"] or pid in fired["weaken"]:
            continue
        if any(pid in r["rule_out"] or pid in r["weaken"] for r in t.rules if r is not fired):
            return True
    return False


def net(run: Any) -> bool:
    return bool(run.param("net_strikes", False))


def measured(run: Any) -> bool:
    """Tests name their measurement (`measures`): under `net_strikes` and `contender_update: bayes`."""
    return net(run) or bayes.on(run)


def _kept_against(t: Any, fired: dict[str, Any]) -> dict[str, float]:
    """Pieces the fired rule keeps that another outcome of the same test would have counted
    against: 1 if that outcome rules them out, 1/2 if it only weakens them."""
    hit = set(fired["rule_out"]) | set(fired["weaken"])
    out = {p for r in t.rules if r is not fired for p in r["rule_out"]} - hit
    weak = {p for r in t.rules if r is not fired for p in r["weaken"]} - hit - out
    return {p: 1.0 for p in out} | {p: 0.5 for p in weak}


def measure_key(t: Any) -> str:
    """The test's measurement, normalised: lowercase words of `measures` without numbers or
    punctuation; a test that names none is its own measurement."""
    ws = sorted({w for w in re.sub(r"[^a-z ]+", " ", t.measures.lower()).split() if w})
    return " ".join(ws) or f"#{t.id}"


def same_measure(a: str, b: str) -> bool:
    if a == b:
        return True
    if a.startswith("#") or b.startswith("#"):
        return False
    x, y = set(a.split()), set(b.split())
    return len(x & y) / len(x | y) >= REPEAT


def _seen(h: Any, kind: str, key: str) -> str:
    """The test that already struck (kind s) or supported (kind p) this piece with the same
    measurement, or ""."""
    return next((tid for k, tid in h.measured.items() if k[:2] == kind + ":" and same_measure(k[2:], key)), "")


def weigh(run: Any, w: dict[str, float]) -> None:
    """Evidence odds from robust answers: x2 for a piece the fired rule keeps that another rule
    would have ruled out, x1.5 if another rule would only have weakened it, x0.5 for a piece the
    fired rule weakens (one it rules out is removed). Pieces every rule keeps do not move."""
    for t in run.state.atests.values():
        fired = next((r for r in t.rules if r["id"] == t.fired), None)
        if not t.applied or fired is None or _robust(run, t) is None:
            continue
        kept = _kept_against(t, fired)
        for p in w:
            if p in fired["weaken"]:
                w[p] *= 0.5
            elif p in kept:
                w[p] *= 2.0 if kept[p] == 1.0 else 1.5


def whittle(run: Any) -> list[str]:
    """Every tiered answer not yet applied: a robust one removes the fired rule's rule_out pieces
    and strikes its weaken pieces (`contenders.apply_result`); any other tier removes nothing.
    Under `contender_update: bayes` the checked answers move the chances instead (`_bayes_update`)."""
    if bayes.on(run):
        return _bayes_update(run)
    s, removed = run.state, []
    for t in s.atests.values():
        o = s.observations.get(t.observation) if t.observation else None
        if t.applied or o is None or not o.tier:
            continue
        t.applied = True
        if o.tier != "robust":
            run.ctx.trace.log("contenders.not_robust", round=run.round, claim=t.id, tier=o.tier)
            continue
        fired = next((r for r in t.rules if r["id"] == t.fired), None)
        if fired is None:
            continue
        live = {h.id for h in ct._live(run)}
        firm = [p for p in fired["rule_out"] if p in live]
        lean = [p for p in fired["weaken"] if p in live]
        if net(run):
            lean = _net_marks(run, t, fired, live, lean)
        removed += ct.apply_result(run, t.id, t.question, o, firm, lean,
                                   lambda p, t=t, f=fired: f"{t.id} answered {t.answer}; {f['id']} ({f['when']})")
    return removed


def _bayes_update(run: Any) -> list[str]:
    """`contender_update: bayes`: mark the checked answers applied, log the chances they lead to,
    prune (`bayes_prune`) and mark groups to widen (`contender_widen: bayes`)."""
    s, applied = run.state, []
    for t in s.atests.values():
        o = s.observations.get(t.observation) if t.observation else None
        if t.applied or o is None or not o.tier:
            continue
        t.applied = True
        applied.append({"test": t.id, "rule": t.fired, "tier": o.tier, "agree": t.agree,
                        "reliability": builtins.round(max(t.reliability, 0.0), 3)})
    run.ctx.trace.log("bayes.update", round=run.round, tests=applied, chances=bayes.snapshot(run))
    removed = bayes.prune(run)
    bayes.rebalance(run)
    bayes.widen(run)
    return removed


def _net_marks(run: Any, t: Any, fired: dict[str, Any], live: set[str], lean: list[str]) -> list[str]:
    """`net_strikes`: record support from this robust answer and keep only strikes from a
    measurement the piece has not already been struck by. Returns the strikes that count."""
    s, key, keep = run.state, measure_key(t), []
    for p, v in _kept_against(t, fired).items():
        h = s.hypotheses.get(p)
        if p not in live or h is None:
            continue
        if (dup := _seen(h, "p", key)):
            run.ctx.trace.log("contenders.same_measure", round=run.round, test=t.id, piece=p, mark="support", like=dup)
            continue
        h.support[t.id] = v
        h.measured["p:" + key] = t.id
        run.ctx.trace.log("contenders.support", round=run.round, test=t.id, piece=p, value=v,
                          support=sum(h.support.values()))
    for p in lean:
        h = s.hypotheses[p]
        if (dup := _seen(h, "s", key)):
            run.ctx.trace.log("contenders.same_measure", round=run.round, test=t.id, piece=p, mark="strike", like=dup)
            continue
        h.measured["s:" + key] = t.id
        keep.append(p)
    return keep


# -- the round --------------------------------------------------------------------------------------

def rater_step(run: Any, tests: list[Any]) -> Any:
    """`expected_rater`: one no-tools call that, for each rule of each test, lists the pieces that outcome
    counts against, without the writer's lists."""
    from sheldon.methods.sheldon.run import Step  # noqa: PLC0415
    from sheldon.methods.sheldon.schemas import SUBMIT_EXPECTED_RATER, ExpectedRaterOut  # noqa: PLC0415

    pieces = "\n".join(f"- {h.id} ({h.group}): {h.subject}" for h in ct._live(run) if h.form != ct.NONE_FORM)
    lines = []
    for t in tests:
        lines.append(f"- [{t.id}] {t.question} Method: {t.method}")
        lines += [f"  - {r['id']}: if {r['when']}" for r in t.rules]
    ctx = dict(situation=run.situation(), pieces=pieces or "(none)", tests="\n".join(lines))
    return Step("expected_rater", ctx, ExpectedRaterOut, SUBMIT_EXPECTED_RATER, "expected_rater", steps=0,
                tools=False)


def apply_rater(run: Any, tests: list[Any], out: Any) -> None:
    """Keep in each rule only the pieces both the writer and the rater count against; the test's link becomes
    `agreed` (weights `link_agreed_weaken` / `link_agreed_rule_out`). A test the rater left out stays as it was."""
    by_test = {}
    for e in (getattr(out, "tests", None) or []):
        tid = re.sub(r"[^a-z0-9]", "", str(e.test).lower())
        by_test[tid] = {re.sub(r"[^a-z0-9]", "", str(r.rule).lower()): {ct._pid(x) for x in r.against}
                        for r in e.rules}
    kept, cut = {}, {}
    for t in tests:
        rated = by_test.get(t.id)
        if rated is None:
            continue
        t.writer_rules = [dict(r) for r in t.rules]
        n_before = sum(len(r["rule_out"]) + len(r["weaken"]) for r in t.rules)
        for r in t.rules:
            against = rated.get(r["id"], set())
            r["rule_out"] = [p for p in r["rule_out"] if p in against]
            r["weaken"] = [p for p in r["weaken"] if p in against]
        t.link = "agreed"
        kept[t.id] = sum(len(r["rule_out"]) + len(r["weaken"]) for r in t.rules)
        cut[t.id] = n_before - kept[t.id]
    run.ctx.trace.log("atomic_tests.rated", round=run.round, kept=kept, cut=cut)


async def round(run: Any) -> Usage:  # noqa: A001 - the module's round, by name
    from sheldon.methods.sheldon import denoise, rule_judge  # noqa: PLC0415
    from sheldon.methods.sheldon.run import staged  # noqa: PLC0415

    usage = Usage()
    asked = await staged(run, tests_step(run))
    usage += asked.usage
    apply_tests(run, asked.parsed)
    if run.param("expected_rater", False) and run.ctx.budget.ok():
        rated = [t for t in run.state.atests.values() if t.round == run.round and t.status == "proposed"
                 and t.link in ("expected", "") and not score_tests.is_score(t) and len(t.rules) >= 2]
        if rated:
            asked = await staged(run, rater_step(run, rated))
            usage += asked.usage
            apply_rater(run, rated, asked.parsed)
    chosen = pick(run, int(run.param("contender_k", 8)))
    if not chosen and stop_without_gain(run):
        run.ctx.trace.log("atomic_tests.no_gain", round=run.round,
                          written=[t.id for t in run.state.atests.values() if t.round == run.round])
    if chosen and run.ctx.budget.ok() and run.param("runner_setup_call", False):
        tools = getattr(run.ctx, "tools", None)
        view = tools.without_retrievals() if tools is not None and not run.param(
            "blind_test_runs_see_retrievals", True) else None
        made = await staged(run, setup_step(run, chosen), view)
        usage += made.usage
        keep_setup_note(run, "setup", getattr(made.parsed, "setup", "") if made.parsed else "")
    if chosen and run.ctx.budget.ok():
        if run.param("candidate_analysis_concurrent", True):
            results = await asyncio.gather(*(staged(run, run_step(run, t), run_tools(run, t)) for t in chosen))
        else:
            results = [await staged(run, run_step(run, t), run_tools(run, t)) for t in chosen]
        for t, got in zip(chosen, results, strict=True):
            usage += got.usage
            apply_answer(run, t, got.parsed, got.retrievals)
        usage += await denoise.run_pass(run)
        usage += await rule_judge.run_pass(run)
        ct.whittle(run)
    return usage
