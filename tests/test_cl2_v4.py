"""CL-2 version 4 switches: link kinds (`test_links`), the presence gate, the code check in place of the
reruns (`denoise_code_check`), the edge-cut pick (`pick_score: edges`), the test turn notice, number
readings in the list prompt, and the CLI's answer turns."""

from __future__ import annotations

import math
from types import SimpleNamespace

from sheldon.engines.claude_cli.engine import ClaudeCliEngine
from sheldon.methods.sheldon import atomic_tests as at
from sheldon.methods.sheldon import bayes, denoise
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import AtomicResultOut, AtomicTestsLinkedOut
from tests.test_bayes import _bay, _four
from tests.test_contenders import _list

ROW = dict(bayes_score="row", bayes_weaken=0.7, bayes_rule_out=0.05)


def _linked(run, *drafts):
    return [run.state.atests[t] for t in at.apply_tests(run, AtomicTestsLinkedOut(tests=list(drafts)))]


def _ran(run, t, rule, answer="yes", r=1.0):
    t.status = "picked"
    at.apply_answer(run, t, AtomicResultOut(answer=answer, rule=rule, finding="printed"), [])
    t.reliability = r
    run.state.observations[t.observation].tier = "robust"
    return t


def _chance_ratio(run, a, b):
    ch = bayes.chances(run)
    return ch[a] / ch[b]


# ---- link kinds ----

def test_links_off_keeps_the_old_weights():
    run = _bay(**ROW)
    ids, rules = _four(run)
    [t] = _linked(run, {"question": "q?", "method": "m", "rules": rules, "measures": "x"})
    assert t.link == "" and bayes.test_weights(run, t) == (0.7, 0.05, 0.0)


def test_a_computed_test_rules_out_at_its_own_value():
    run = _bay(test_links=True, link_computed_rule_out=0.1, **ROW)
    ids, rules = _four(run)
    [t] = _linked(run, {"question": "q?", "method": "m", "rules": rules, "measures": "x", "link": "computed"})
    _ran(run, t, "r1")
    assert math.isclose(_chance_ratio(run, ids["A"], ids["tomato"]), 0.1)


def test_a_computed_test_can_weaken_at_its_own_value():
    run = _bay(test_links=True, link_computed_weaken=0.1, **ROW)
    ids, rules = _four(run)
    [t] = _linked(run, {"question": "q?", "method": "m", "rules": rules, "measures": "x", "link": "computed"})
    _ran(run, t, "r2", answer="no")
    assert math.isclose(_chance_ratio(run, ids["C"], ids["A"]), 0.1)


def test_an_expected_test_can_only_weaken():
    run = _bay(test_links=True, link_expected_floor=0.5, **ROW)
    ids, rules = _four(run)
    [t] = _linked(run, {"question": "q?", "method": "m", "rules": rules, "measures": "x", "link": "expected"})
    _ran(run, t, "r1")
    assert math.isclose(_chance_ratio(run, ids["A"], ids["tomato"]), 0.5)


def test_a_judged_row_is_floored_too():
    run = _bay(test_links=True, link_expected_floor=0.5, **ROW)
    ids, rules = _four(run)
    [t] = _linked(run, {"question": "q?", "method": "m", "rules": rules, "measures": "x", "link": "expected"})
    _ran(run, t, "r1")
    t.judged_row = {ids["A"]: 0.05}
    assert math.isclose(_chance_ratio(run, ids["A"], ids["tomato"]), 0.5)


def test_a_method_test_moves_nothing():
    run = _bay(test_links=True, **ROW)
    ids, rules = _four(run)
    [t] = _linked(run, {"question": "q?", "method": "m", "rules": rules, "measures": "x", "link": "method"})
    _ran(run, t, "r1")
    assert len(set(round(v, 9) for v in bayes.chances(run).values())) == 1


# ---- presence gate ----

def test_items_absent_from_the_data_make_the_test_count_for_nothing(tmp_path, monkeypatch):
    (tmp_path / "table.csv").write_text("genus,s1\nNavicula,1\nNitzschia,0\n", encoding="utf-8")
    monkeypatch.setattr(at, "data_files", lambda run: [tmp_path / "table.csv"])
    run = _bay(presence_gate=True, **ROW)
    ids, rules = _four(run)
    [gone, here] = _linked(run,
                           {"question": "any Ulva?", "method": "grep", "rules": rules, "measures": "ulva",
                            "presence_items": ["Ulva", "Cladophora"]},
                           {"question": "any Navicula?", "method": "grep b", "rules": rules, "measures": "navicula",
                            "presence_items": ["navicula"]})
    _ran(run, gone, "r1", answer="no")
    assert gone.in_data is False
    assert len(set(round(v, 9) for v in bayes.chances(run).values())) == 1
    _ran(run, here, "r1", answer="yes")
    assert here.in_data is True
    assert bayes.chances(run)[ids["A"]] < bayes.chances(run)[ids["tomato"]]


def test_no_data_files_means_no_gate(monkeypatch):
    monkeypatch.setattr(at, "data_files", lambda run: [])
    run = _bay(presence_gate=True, **ROW)
    assert at.data_has_any(run, ["x"]) is None


def test_data_files_are_only_the_linked_inputs(tmp_path):
    data = tmp_path / "problem"
    data.mkdir()
    (data / "a.tsv").write_text("x\n", encoding="utf-8")
    work = tmp_path / "work"
    work.mkdir()
    (work / "a.tsv").symlink_to(data / "a.tsv")
    (work / "mine.txt").write_text("Ulva\n", encoding="utf-8")
    from sheldon.core.probes import ShellProbe

    run = SimpleNamespace(ctx=SimpleNamespace(tools=SimpleNamespace(probes={"shell": ShellProbe(cwd=work)})))
    assert [f.name for f in at.data_files(run)] == ["a.tsv"]


# ---- code check in place of reruns ----

def test_code_check_counts_only_printed_answers():
    run = _bay(denoise_code_check=True, bayes_fixed_r=1.0, **ROW)
    ids, rules = _four(run)
    [t, u] = _linked(run, {"question": "q?", "method": "m", "rules": rules, "measures": "x"},
                     {"question": "p?", "method": "n", "rules": rules, "measures": "y"})
    for x, number in ((t, "12.5"), (u, "99.9")):
        x.status = "picked"
        out = AtomicResultOut(answer=f"yes, {number}", rule="r1", finding=f"value {number}")
        printed = SimpleNamespace(id="R1", result=SimpleNamespace(render=lambda limit=0: "value 12.5"))
        at.apply_answer(run, x, out, [printed])
    denoise.code_check(run)
    assert (t.printed, t.reliability) == (True, 1.0)
    assert (u.printed, u.reliability) == (False, 0.0)
    assert run.state.observations[u.observation].tier == "unconfirmed"


# ---- edge-cut pick ----

def test_edges_prefer_a_test_that_splits_the_likely_pieces():
    run = _bay(pick_score="edges", **ROW)
    ids = _list(run, ["a", "b", "c", "d"], group="fruit")
    split = [{"when": "yes", "rule_out": [ids["a"], ids["b"]]}, {"when": "no", "rule_out": [ids["c"], ids["d"]]}]
    narrow = [{"when": "yes", "rule_out": [ids["a"]]}, {"when": "no", "weaken": [ids["b"]]}]
    a, b = _linked(run, {"question": "split?", "method": "m1", "rules": split, "measures": "s"},
                   {"question": "narrow?", "method": "m2", "rules": narrow, "measures": "n"})
    sh = {h: 0.25 for h in ids.values()}
    assert bayes.edge_cut(run, a, sh, 1.0) > bayes.edge_cut(run, b, sh, 1.0) > 0
    [first] = at.pick(run, 1)
    assert first.id == a.id


# ---- prompts and the CLI ----

def test_prompts_say_the_new_rules_only_when_on():
    base = dict(situation="s", n=3, k=2, pieces="p", tests="t", observations="o", survive=False, guidance=False,
                kinds=("yes/no",), all_kinds=False, net=True, info=True, rows=True)
    off = render("tests", **base, links=False, presence=False)
    on = render("tests", **base, links=True, presence=True)
    assert "`link`" not in off.system and "`link`" in on.system and "presence_items" in on.system
    run_on = render("test_run", situation="s", id="t1", question="q", method="m", answer_type="number",
                    which=False, kinds=("number",), all_kinds=False, rules="", steps=10)
    run_off = render("test_run", situation="s", id="t1", question="q", method="m", answer_type="number",
                     which=False, kinds=("number",), all_kinds=False, rules="", steps=0)
    assert "10 tool calls" in run_on.system and "tool calls" not in run_off.system


def test_answer_turns_extend_the_cli_turn_limit(monkeypatch):
    from sheldon.core import claude_cli

    monkeypatch.setattr(claude_cli, "base_argv", lambda model, effort: ["claude"])
    ctx = SimpleNamespace(llm=SimpleNamespace(effort=None), budget=SimpleNamespace(usd_left=lambda: None))
    eng = ClaudeCliEngine(answer_turns=2)
    argv = eng.argv(ctx, system="", model="m", mcp_url=None, schema=None, max_steps=10)
    assert argv[argv.index("--max-turns") + 1] == "12"
    plain = ClaudeCliEngine()
    argv = plain.argv(ctx, system="", model="m", mcp_url=None, schema=None, max_steps=10)
    assert argv[argv.index("--max-turns") + 1] == "10"


# ---- judge: a neutral row without a quote ----

def test_an_unquoted_neutral_applies_only_with_the_switch():
    from sheldon.methods.sheldon import rule_judge
    from sheldon.methods.sheldon.schemas import RuleJudgeRowCappedOut
    from tests.test_bayes import _test

    for free, applied in ((False, False), (True, True)):
        run = _bay(rule_judge="row", judge_values=[1, 0.7], judge_cap=0.25, judge_neutral_unquoted=free, **ROW)
        ids, rules = _four(run)
        t = _test(run, rules)
        out = RuleJudgeRowCappedOut(tests=[{"test": t.id, "verdict": "neutral", "quote": "words not in the notes"}])
        rule_judge.apply_judge(run, out, [t])
        assert bool(t.judge.get("applied")) is applied
        flat = len(set(round(v, 9) for v in bayes.chances(run).values())) == 1
        assert flat is applied
    run = _bay(rule_judge="row", judge_values=[1, 0.7], judge_cap=0.25, judge_neutral_unquoted=True, **ROW)
    ids, rules = _four(run)
    t = _test(run, rules)
    edit = RuleJudgeRowCappedOut(tests=[{"test": t.id, "verdict": "edit", "quote": "words not in the notes",
                                         "row": [{"candidate": ids["tomato"], "weight": 0.7}]}])
    rule_judge.apply_judge(run, edit, [t])
    assert not t.judge.get("applied")  # an edit that moves a piece still needs its quote
