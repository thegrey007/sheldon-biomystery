"""The review method: verdict parsing and the solve, review, revise loop."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from sheldon.core.types import Task, Usage
from sheldon.methods import review as review_method
from sheldon.methods.direct import build_prompt
from sheldon.methods.protocol import ANALYSIS_PROTOCOL


def test_verdict_takes_the_last_marked_line():
    assert review_method.review_verdict("x\nVERDICT: **BROKEN**\n") == "BROKEN"
    assert review_method.review_verdict("VERDICT: HOLDS ... later VERDICT: uncertain") == "UNCERTAIN"
    assert review_method.review_verdict("no line") == "MISSING"


class Budget:
    def ok(self):
        return True

    def reason(self):
        return ""


class Trace:
    def __init__(self):
        self.events = []

    def log(self, kind, **kw):
        self.events.append((kind, kw))


def context():
    bench = SimpleNamespace(answer_format="Answer in one line.", parse_answer=lambda text: text.strip())
    return SimpleNamespace(budget=Budget(), trace=Trace(), benchmark=bench)


def run_with(monkeypatch, replies: list[str], rounds: int):
    prompts = []

    async def fake_ask(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append((tag, prompt))
        return replies[len(prompts) - 1], Usage(calls=1)

    monkeypatch.setattr(review_method, "ask", fake_ask)
    task = Task(id="t", benchmark="b", question="Which group?", answer=None)
    method = review_method.Review(review_rounds=rounds)
    return asyncio.run(method.run(task, context())), prompts


def test_review_that_holds_ends_the_loop(monkeypatch):
    pred, prompts = run_with(monkeypatch, ["answer A", "fine\nVERDICT: HOLDS"], rounds=2)
    assert [tag for tag, _ in prompts] == ["solve", "review1"]
    assert pred.answer == "answer A" and pred.rounds == 1
    assert ANALYSIS_PROTOCOL in prompts[0][1]
    assert "answer A" in prompts[1][1]


def test_broken_answer_is_revised_and_reviewed_again(monkeypatch):
    replies = ["answer A", "wrong\nVERDICT: BROKEN", "answer B", "VERDICT: HOLDS"]
    pred, prompts = run_with(monkeypatch, replies, rounds=2)
    assert [tag for tag, _ in prompts] == ["solve", "review1", "revise1", "review2"]
    assert "wrong" in prompts[2][1] and "answer A" in prompts[2][1]
    assert "answer B" in prompts[3][1]
    assert pred.answer == "answer B" and pred.extra["answers"] == ["answer A", "answer B"]
    assert pred.usage.calls == 4


def test_last_round_revision_is_the_answer(monkeypatch):
    replies = ["answer A", "VERDICT: UNCERTAIN", "answer B"]
    pred, prompts = run_with(monkeypatch, replies, rounds=1)
    assert [tag for tag, _ in prompts] == ["solve", "review1", "revise1"]
    assert pred.answer == "answer B"


def test_direct_protocol_option_adds_the_protocol():
    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    ctx = context()
    assert ANALYSIS_PROTOCOL in build_prompt(task, ctx, False, True)
    assert ANALYSIS_PROTOCOL not in build_prompt(task, ctx, False)


def test_direct_regularity_option_ends_the_prompt_with_the_check():
    from sheldon.methods.protocol import REGULARITY_CHECK

    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    ctx = context()
    assert build_prompt(task, ctx, False, True, True, True).endswith(REGULARITY_CHECK)
    assert REGULARITY_CHECK not in build_prompt(task, ctx, False, True, True)


def test_direct_missing_data_option_adds_the_audit():
    from sheldon.methods.direct import MISSING_DATA_AUDIT

    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    ctx = context()
    assert build_prompt(task, ctx, False, missing_data_audit=True).endswith(MISSING_DATA_AUDIT)
    assert MISSING_DATA_AUDIT not in build_prompt(task, ctx, False)


def test_panel_adjudicates_independent_analysts(monkeypatch):
    from sheldon.methods import panel as panel_method

    prompts = []

    async def fake_ask(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append((tag, prompt))
        return ("final C" if tag == "adjudicate" else f"report {tag}"), Usage(calls=1)

    monkeypatch.setattr(panel_method, "ask", fake_ask)
    task = Task(id="t", benchmark="b", question="Which group?", answer=None)
    pred = asyncio.run(panel_method.Panel(n_analysts=3).run(task, context()))
    tags = [tag for tag, _ in prompts]
    assert sorted(tags[:3]) == ["analyst1", "analyst2", "analyst3"] and tags[3] == "adjudicate"
    assert all(f"report analyst{i}" in prompts[3][1] for i in (1, 2, 3))
    assert "analyst2/" in dict(prompts)["analyst2"]
    assert pred.answer == "final C" and pred.usage.calls == 4


def test_evidence_checks_reach_every_prompt(monkeypatch):
    from sheldon.methods import panel as panel_method
    from sheldon.methods.protocol import EVIDENCE_CHECKS

    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    assert EVIDENCE_CHECKS in build_prompt(task, context(), False, True, True)
    assert EVIDENCE_CHECKS not in build_prompt(task, context(), False, True)

    prompts = []

    async def fake_ask(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append((tag, prompt))
        return ("VERDICT: BROKEN" if tag.startswith("review") else "report"), Usage(calls=1)

    monkeypatch.setattr(review_method, "ask", fake_ask)
    monkeypatch.setattr(panel_method, "ask", fake_ask)
    asyncio.run(review_method.Review(review_rounds=1, evidence_checks=True).run(task, context()))
    asyncio.run(panel_method.Panel(n_analysts=2, evidence_checks=True).run(task, context()))
    by_tag = dict(prompts)
    assert EVIDENCE_CHECKS in by_tag["solve"] and EVIDENCE_CHECKS in by_tag["analyst1"]
    assert review_method.REVIEW_CHECKS in by_tag["review1"]
    assert panel_method.ADJUDICATE_CHECKS in by_tag["adjudicate"]
    assert "{review_checks}" not in by_tag["review1"] and "{adjudicate_checks}" not in by_tag["adjudicate"]


def test_gap_closure_sends_open_items_back(monkeypatch):
    from sheldon.methods.review import OpenItems

    prompts = []
    open_lists = [["did not test direction of change"], []]

    async def fake_ask(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append((tag, prompt))
        return {"solve": "answer A, not tested: direction", "close-solve1": "answer B"}.get(tag, "VERDICT: HOLDS"), \
            Usage(calls=1)

    class FakeLLM:
        async def complete(self, prompt, *, schema=None, tag=""):
            return SimpleNamespace(parsed=OpenItems(items=open_lists.pop(0)), usage=Usage(calls=1))

    charged = []
    monkeypatch.setattr(review_method, "ask", fake_ask)
    ctx = context()
    ctx.llm = FakeLLM()
    ctx.budget.charge = lambda u: charged.append(u)
    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    pred = asyncio.run(review_method.Review(review_rounds=1, gap_rounds=3).run(task, ctx))
    tags = [tag for tag, _ in prompts]
    assert tags == ["solve", "close-solve1", "review1"]
    assert "did not test direction of change" in dict(prompts)["close-solve1"]
    assert pred.answer == "answer B" and len(charged) == 2
    assert [g["items"] for g in pred.extra["gaps"]] == [["did not test direction of change"], []]


def test_verified_closure_sends_weaker_checks_back(monkeypatch):
    from sheldon.methods.review import ClosureCheck, ItemStatus, OpenItems

    prompts = []
    replies = [OpenItems(items=["calibrate the test", "check direction"]),
               ClosureCheck(items=[ItemStatus(item="calibrate the test", status="weaker", reason="ranking only"),
                                   ItemStatus(item="check direction", status="closed", reason="ran")]),
               ClosureCheck(items=[ItemStatus(item="calibrate the test", status="closed", reason="permuted")])]
    schemas = []

    async def fake_ask(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append((tag, prompt))
        return {"solve": "answer A"}.get(tag, "answer B" if tag.startswith("close") else "VERDICT: HOLDS"), \
            Usage(calls=1)

    class FakeLLM:
        async def complete(self, prompt, *, schema=None, tag=""):
            schemas.append(tag)
            return SimpleNamespace(parsed=replies.pop(0), usage=Usage(calls=1))

    monkeypatch.setattr(review_method, "ask", fake_ask)
    ctx = context()
    ctx.llm = FakeLLM()
    ctx.budget.charge = lambda u: None
    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    pred = asyncio.run(review_method.Review(review_rounds=1, gap_rounds=2, verify_closure=True).run(task, ctx))
    assert [tag for tag, _ in prompts] == ["solve", "close-solve1", "close-solve2", "review1"]
    assert schemas == ["gaps", "closure", "closure"]
    second = dict(prompts)["close-solve2"]
    assert "calibrate the test (still open: ranking only)" in second and "check direction" not in second
    assert review_method.CLOSE_STRICT in second
    assert pred.extra["gaps"][0]["still_open"] == ["calibrate the test (still open: ranking only)"]


def test_strict_verdict_needs_every_rule_done():
    ok = "\n".join(f"RULE {n}: DONE cmd" for n in range(1, 7)) + "\nVERDICT: HOLDS"
    assert review_method.ledger_verdict(ok, 6) == "HOLDS"
    assert review_method.ledger_verdict(ok.replace("RULE 3: DONE", "RULE 3: SKIPPED"), 6) == "UNCERTAIN"
    assert review_method.ledger_verdict(ok, 8) == "UNCERTAIN"
    assert review_method.ledger_verdict("VERDICT: HOLDS", 6) == "UNCERTAIN"
    assert review_method.ledger_verdict("RULE 1: SKIPPED\nVERDICT: BROKEN", 6) == "BROKEN"
    assert review_method.ledger_verdict("- **RULE 1:** DONE x", 1) == "MISSING"


def test_strict_verdict_revises_a_holds_with_a_skipped_rule(monkeypatch):
    review = "\n".join(f"RULE {n}: DONE" for n in range(1, 6)) + "\nRULE 6: SKIPPED\nVERDICT: HOLDS"
    prompts = []

    async def fake_ask(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append((tag, prompt))
        return {"solve": "answer A", "review1": review, "revise1": "answer B"}[tag], Usage(calls=1)

    monkeypatch.setattr(review_method, "ask", fake_ask)
    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    pred = asyncio.run(review_method.Review(review_rounds=1, strict_verdict=True).run(task, context()))
    assert [tag for tag, _ in prompts] == ["solve", "review1", "revise1"]
    assert "There are 6 rules" in dict(prompts)["review1"]
    assert pred.extra["reviews"][0]["verdict"] == "UNCERTAIN" and pred.answer == "answer B"


def test_gap_checklist_adds_the_kinds_of_open_item():
    from sheldon.methods.review import GAPS, GAPS_CHECKLIST, OpenItems, open_items

    seen = []

    class FakeLLM:
        async def complete(self, prompt, *, schema=None, tag=""):
            seen.append(prompt)
            return SimpleNamespace(parsed=OpenItems(items=[f"i{k}" for k in range(12)]), usage=Usage(calls=1))

    ctx = context()
    ctx.llm = FakeLLM()
    ctx.budget.charge = lambda u: None
    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    plain, _ = asyncio.run(open_items(ctx, task, "report"))
    listed, _ = asyncio.run(open_items(ctx, task, "report", 10, checklist=True))
    assert GAPS_CHECKLIST not in seen[0] and GAPS_CHECKLIST in seen[1]
    assert "{checklist}" not in seen[0] and len(plain) == 8 and len(listed) == 10


def test_specific_answer_goes_into_close_and_revise(monkeypatch):
    from sheldon.methods.review import SPECIFIC_ANSWER, OpenItems

    prompts = []

    async def fake_ask(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append((tag, prompt))
        return {"review1": "VERDICT: BROKEN"}.get(tag, "answer"), Usage(calls=1)

    class FakeLLM:
        async def complete(self, prompt, *, schema=None, tag=""):
            return SimpleNamespace(parsed=OpenItems(items=["subtype not resolved"]), usage=Usage(calls=1))

    monkeypatch.setattr(review_method, "ask", fake_ask)
    ctx = context()
    ctx.llm = FakeLLM()
    ctx.budget.charge = lambda u: None
    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    asyncio.run(review_method.Review(review_rounds=1, gap_rounds=1, specific_answer=True).run(task, ctx))
    by_tag = dict(prompts)
    assert SPECIFIC_ANSWER in by_tag["close-solve1"] and SPECIFIC_ANSWER in by_tag["revise1"]
    assert SPECIFIC_ANSWER not in by_tag["solve"] and SPECIFIC_ANSWER not in by_tag["review1"]


def test_direct_regularity_audit_answers_from_a_second_call(monkeypatch):
    from sheldon.methods import direct as direct_method

    prompts = []

    async def fake_ask(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append((tag, prompt))
        return ["groups 2,10,12", "groups 1,2,3"][len(prompts) - 1], Usage(calls=1)

    monkeypatch.setattr(direct_method, "ask", fake_ask)
    task = Task(id="t", benchmark="b", question="Which group?", answer=None)
    pred = asyncio.run(direct_method.Direct(regularity_audit=True).run(task, context()))
    assert [tag for tag, _ in prompts] == ["direct", "regularity-audit"]
    assert "groups 2,10,12" in prompts[1][1]
    assert pred.answer == "groups 1,2,3" and pred.usage.calls == 2


def test_doubt_sentences_finds_the_open_points_only():
    from sheldon.methods.direct import doubt_sentences

    text = ("The best pair is Sample_05 and Sample_13 with 332 violations. "
            "The chrX call set is small, so I could not fully confirm the assignment. "
            "Final answer: Sample_05, Sample_13")
    assert doubt_sentences(text) == ["The chrX call set is small, so I could not fully confirm the assignment."]


def test_direct_rival_check_answers_from_a_second_call(monkeypatch):
    from sheldon.methods import direct as direct_method

    prompts = []

    async def fake_ask(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append((tag, prompt))
        return ["pollen", "root"][len(prompts) - 1], Usage(calls=1)

    monkeypatch.setattr(direct_method, "ask", fake_ask)
    task = Task(id="t", benchmark="b", question="Which tissue?", answer=None)
    pred = asyncio.run(direct_method.Direct(rival_check=True).run(task, context()))
    assert [tag for tag, _ in prompts] == ["direct", "rival-check"]
    assert "strongest rival" in prompts[1][1] and "pollen" in prompts[1][1]
    assert pred.answer == "root" and pred.usage.calls == 2


def test_direct_feature_family_check_replaces_the_answer(monkeypatch):
    from sheldon.methods import direct as direct_method

    prompts = []
    replies = ["answer A", "second family disagrees\nanswer B"]

    async def fake_ask(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append((tag, prompt))
        return replies[len(prompts) - 1], Usage(calls=1)

    monkeypatch.setattr(direct_method, "ask", fake_ask)
    task = Task(id="t", benchmark="b", question="Which group?", answer=None)
    pred = asyncio.run(direct_method.Direct(feature_family_check=True).run(task, context()))
    assert [tag for tag, _ in prompts] == ["direct", "feature-family-check"]
    assert "answer A" in prompts[1][1]
    assert pred.answer.endswith("answer B")


def test_direct_uniform_detail_option_adds_the_rule():
    from sheldon.methods.direct import UNIFORM_DETAIL

    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    assert build_prompt(task, context(), False, uniform_detail=True).endswith(UNIFORM_DETAIL)
    assert UNIFORM_DETAIL not in build_prompt(task, context(), False)


def test_direct_label_audit_option_adds_the_rule():
    from sheldon.methods.direct import LABEL_AUDIT

    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    assert build_prompt(task, context(), False, label_audit=True).endswith(LABEL_AUDIT)
    assert LABEL_AUDIT not in build_prompt(task, context(), False)


def test_direct_same_standard_option_adds_the_rule():
    from sheldon.methods.direct import SAME_STANDARD

    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    assert build_prompt(task, context(), False, same_standard=True).endswith(SAME_STANDARD)
    assert SAME_STANDARD not in build_prompt(task, context(), False)


def test_direct_distinct_labels_option_adds_the_rule():
    from sheldon.methods.direct import DISTINCT_LABELS

    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    assert build_prompt(task, context(), False, distinct_labels=True).endswith(DISTINCT_LABELS)
    assert DISTINCT_LABELS not in build_prompt(task, context(), False)


def test_direct_names_from_file_option_adds_the_rule():
    from sheldon.methods.direct import NAMES_FROM_FILE

    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    assert build_prompt(task, context(), False, names_from_file=True).endswith(NAMES_FROM_FILE)
    assert NAMES_FROM_FILE not in build_prompt(task, context(), False)


def test_direct_prediction_check_option_adds_the_rule():
    from sheldon.methods.direct import PREDICTION_CHECK

    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    assert build_prompt(task, context(), False, prediction_check=True).endswith(PREDICTION_CHECK)
    assert PREDICTION_CHECK not in build_prompt(task, context(), False)


def test_direct_signal_census_option_adds_the_rule():
    from sheldon.methods.direct import SIGNAL_CENSUS

    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    assert build_prompt(task, context(), False, signal_census=True).endswith(SIGNAL_CENSUS)
    assert SIGNAL_CENSUS not in build_prompt(task, context(), False)


def test_direct_standard_resource_option_adds_the_rule():
    from sheldon.methods.direct import STANDARD_RESOURCE

    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    assert build_prompt(task, context(), False, standard_resource=True).endswith(STANDARD_RESOURCE)
    assert STANDARD_RESOURCE not in build_prompt(task, context(), False)


def test_direct_test_search_option_adds_the_rule():
    from sheldon.methods.direct import TEST_SEARCH

    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    assert build_prompt(task, context(), False, test_search=True).endswith(TEST_SEARCH)
    assert TEST_SEARCH not in build_prompt(task, context(), False)


def test_direct_proof_check_gets_the_work_log_and_replaces_the_answer(monkeypatch):
    from sheldon.methods import direct as direct_method

    prompts = []

    async def fake_ask_with_notes(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append((tag, prompt))
        return "mother Sample_05", Usage(calls=1), "$ zcat x.vcf.gz\nchrX het 37 of 104 in Sample_05"

    async def fake_ask(ctx, prompt, *, system=None, tag="", max_tool_calls=None):
        prompts.append((tag, prompt))
        return "the deciding step does not separate\nmother Sample_13", Usage(calls=1)

    monkeypatch.setattr(direct_method, "ask_with_notes", fake_ask_with_notes)
    monkeypatch.setattr(direct_method, "ask", fake_ask)
    task = Task(id="t", benchmark="b", question="Which sample is the mother?", answer=None)
    pred = asyncio.run(direct_method.Direct(proof_check=True).run(task, context()))
    assert [tag for tag, _ in prompts] == ["direct", "proof-check"]
    assert "chrX het 37 of 104" in prompts[1][1] and "mother Sample_05" in prompts[1][1]
    assert pred.answer.endswith("mother Sample_13") and pred.usage.calls == 2


def test_work_log_keeps_text_commands_and_outputs_in_order():
    import json as json_module

    from sheldon.engines.claude_cli.engine import work_log

    stream = "\n".join(json_module.dumps(e) for e in [
        {"type": "assistant", "message": {"content": [{"type": "text", "text": "Look at the file."},
                                                      {"type": "tool_use", "input": {"command": "head a.txt"}}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "content": "line one"}]}},
    ])
    log = work_log(stream)
    assert log.index("Look at the file.") < log.index("$ head a.txt") < log.index("line one")


def test_independent_methods_rule_is_added_only_when_set():
    from sheldon.methods.direct import INDEPENDENT_METHODS
    task = Task(id="t", benchmark="b", question="Q?", answer=None)
    assert build_prompt(task, context(), False, independent_methods=True).endswith(INDEPENDENT_METHODS)
    assert INDEPENDENT_METHODS not in build_prompt(task, context(), False)
