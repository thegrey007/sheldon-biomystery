"""The hand-in check (`handin_checks`): a stage's form is read before its
conversation ends, so work is not discarded at the last step.

Each case below is a shape seen in the BioMysteryBench arm runs
(`analysis/trace_viewer/handin.py`): a form wrapped in an extra key, a list
written out as YAML or as half a JSON object, a model that stops talking
without submitting, a test cut off by the budget mid-call."""

from __future__ import annotations

from types import SimpleNamespace

from sheldon.core.budget import Budget
from sheldon.core.llm import FakeLLM, ToolCall
from sheldon.core.types import Usage
from sheldon.methods import handin, stage
from sheldon.methods.sheldon.schemas import ExploreOut, LocalBatchOut, LocalOut
from sheldon.methods.stage import Prompt, ask, from_call

SUBMIT = "submit_local_batch"
TOOLS = [{"name": "run_shell", "description": "run", "input_schema": {"type": "object"}},
         {"name": SUBMIT, "description": "submit", "input_schema": {"type": "object"}}]
GOOD = {"observations": [{"content": "x", "verdicts": [{"hypothesis": "h1", "relation": "supports"}]}]}


# ---- reading the form ----

def test_a_form_wrapped_in_an_extra_key_is_unwrapped():
    wrapped = {"parameter": GOOD}
    parsed, problem = handin.read(LocalBatchOut, wrapped)
    assert problem is None and parsed.observations[0].verdicts[0].hypothesis == "h1"
    # what it was before: valid, and empty
    old = from_call(SimpleNamespace(tool_calls=[ToolCall(SUBMIT, wrapped)]), SUBMIT, LocalBatchOut)
    assert old is not None and old.observations == []
    new = from_call(SimpleNamespace(tool_calls=[ToolCall(SUBMIT, wrapped)]), SUBMIT, LocalBatchOut, repair=True)
    assert len(new.observations) == 1


def test_observations_written_as_yaml_are_read():
    text = "\n- region: A\n  content: x\n  verdicts:\n    - hypothesis: h1\n      relation: supports\n"
    parsed, problem = handin.read(LocalOut, {"observations": text})
    assert problem is None and parsed.observations[0].region == "A"
    assert parsed.observations[0].verdicts[0].relation == "supports"


def test_every_field_pasted_into_the_first_one_is_split_back_out():
    text = ('[{"name": "A", "axis": "x", "description": "d"}],\n"observation_regions": [], '
            '"hypotheses": [{"statement": "S", "rationale": "R"}]')
    parsed, problem = handin.read(ExploreOut, {"hypothesis_regions": text})
    assert problem is None
    assert [r.name for r in parsed.hypothesis_regions] == ["A"] and parsed.hypotheses[0].statement == "S"


def test_a_form_with_no_known_field_is_named_as_such():
    parsed, problem = handin.read(LocalBatchOut, {"foo": 1})
    assert parsed is None and "foo" in problem and "observations" in problem


def test_every_claim_in_a_batch_needs_a_verdict_naming_it():
    need = handin.judged(["h1", "h2"])
    parsed, _ = handin.read(LocalBatchOut, GOOD)
    assert "h2" in need(parsed) and "h1" not in need(parsed).split("untested")[0]
    both = {"observations": [{"content": "x", "verdicts": [{"hypothesis": "h1"}, {"hypothesis": "h2"}]}]}
    assert need(handin.read(LocalBatchOut, both)[0]) is None


def test_round_one_explore_needs_hypotheses():
    assert handin.proposed(ExploreOut()) is not None
    assert handin.proposed(handin.read(ExploreOut, {"hypotheses": [{"statement": "S"}]})[0]) is None


# ---- the loop ----

def _llm(responder):
    return FakeLLM(model="fake", tool_responder=responder)


async def _loop(llm, *, should_continue=None, max_iterations=4, require=None, **kw):
    return await llm.converse(
        "test it", tools=TOOLS, execute=lambda n, a: _ran(n), max_iterations=max_iterations,
        stop_on={SUBMIT}, should_continue=should_continue,
        **{**handin.loop_kwargs(SUBMIT, LocalBatchOut, require), **kw},
    )


async def _ran(name):
    return f"{name} output"


async def test_an_unreadable_form_goes_back_and_the_second_one_is_kept():
    sent = []

    def responder(prompt, tools):
        sent.append(prompt)
        if len(sent) == 1:
            return {"name": SUBMIT, "input": {"foo": "bar"}}
        return {"name": SUBMIT, "input": GOOD}

    c = await _loop(_llm(responder))
    assert c.handin == ["rejected"] and c.stopped_by == SUBMIT
    assert "Not recorded" in sent[1]  # the model was told why, in the same conversation
    out = from_call(c, SUBMIT, LocalBatchOut, repair=True)
    assert out.observations[0].verdicts[0].hypothesis == "h1"


async def test_a_missing_verdict_goes_back_and_retries_are_capped():
    n = []

    def responder(prompt, tools):
        n.append(1)
        return {"name": SUBMIT, "input": GOOD}  # never names h2

    c = await _loop(_llm(responder), require=handin.judged(["h1", "h2"]))
    assert c.handin == ["rejected", "rejected"] and c.stopped_by == SUBMIT and len(n) == 3
    # accepted after the retries, so h1's evidence is still kept
    assert len(from_call(c, SUBMIT, LocalBatchOut, repair=True).observations) == 1


async def test_a_model_that_stops_talking_is_asked_once_to_submit():
    sent = []

    def responder(prompt, tools):
        sent.append(prompt)
        if "without calling" in prompt:
            return {"name": SUBMIT, "input": GOOD}
        if len(sent) == 1:
            return {"name": "run_shell", "input": {"cmd": "ls"}}
        return None  # ends its turn with text, no submit

    c = await _loop(_llm(responder))
    assert c.handin == ["nudged"] and c.stopped_by == SUBMIT
    assert c.calls_to("run_shell")[0].result == "run_shell output"


async def test_a_test_the_budget_cuts_off_gets_one_closing_turn_that_can_only_submit():
    sent = []

    def responder(prompt, tools):
        sent.append(prompt)
        if "No more tool calls" in prompt:
            return {"name": SUBMIT, "input": GOOD}
        return {"name": "run_shell", "input": {"cmd": "ls"}}

    def gate(_i):
        return len(sent) < 2  # the budget is gone after two turns

    c = await _loop(_llm(responder), should_continue=gate)
    assert c.handin == ["closed"] and c.stopped_by == SUBMIT
    assert len(sent) == 3  # two gated turns, then one past the budget


async def test_the_closing_turn_runs_no_other_tool():
    def responder(prompt, tools):
        return {"name": "run_shell", "input": {"cmd": "ls"}}

    ran = []

    async def execute(name, args):
        ran.append(name)
        return "out"

    c = await FakeLLM(model="fake", tool_responder=responder).converse(
        "test it", tools=TOOLS, execute=execute, max_iterations=2, stop_on={SUBMIT},
        **handin.loop_kwargs(SUBMIT, LocalBatchOut, None),
    )
    assert c.handin == ["closed"] and len(ran) == 2  # the closing turn's shell call was refused
    assert "Not run" in str(c.messages[-1]["content"])


async def test_without_the_hand_in_options_the_loop_is_unchanged():
    def responder(prompt, tools):
        return {"name": SUBMIT, "input": {"foo": "bar"}}

    c = await FakeLLM(model="fake", tool_responder=responder).converse(
        "test it", tools=TOOLS, execute=lambda n, a: _ran(n), max_iterations=4, stop_on={SUBMIT})
    assert c.handin == [] and c.stopped_by == SUBMIT and len(c.tool_calls) == 1


# ---- the stage ----

def test_the_digest_keeps_commands_and_their_output_newest_first():
    calls = [ToolCall("run_shell", {"cmd": f"step {i}"}, result=f"printed {i}") for i in range(5)]
    calls.append(ToolCall(SUBMIT, GOOD, result=None))
    d = handin.digest(calls, {SUBMIT})
    assert "step 0" in d and "printed 4" in d and SUBMIT not in d
    short = handin.digest(calls, {SUBMIT}, limit=60)
    assert "printed 4" in short and "step 0" not in short


async def test_ask_hands_the_engine_the_check_and_gives_recovery_the_outputs(monkeypatch):
    seen, events = {}, []

    class Engine:
        takes_handin = True

        async def run(self, ctx, user, **kw):
            seen.update(kw)
            return SimpleNamespace(usage=Usage(), text="my notes", stopped_by="end_turn", handin=["nudged"],
                                   tool_calls=[ToolCall("run_shell", {"cmd": "ls"}, result="file_a")])

    async def complete(user, *, system=None, schema=None, tag=None):
        seen["recovery"] = user
        return SimpleNamespace(parsed=None, usage=Usage(), cached=False, stop_reason="end")

    ctx = SimpleNamespace(budget=Budget(max_usd=5.0, max_calls=None), llm=SimpleNamespace(complete=complete),
                          trace=SimpleNamespace(log=lambda kind, **kw: events.append(kind)))
    monkeypatch.setattr(stage, "will_search", lambda *a, **k: True)
    monkeypatch.setattr(stage, "stage_engine", lambda *a, **k: Engine())

    async def go(params):
        seen.clear()
        await ask(ctx, param=lambda k, d=None: params.get(k, d), schema=LocalOut,
                  tool={"name": "submit_local"}, tag="candidate_analysis.h1.1",
                  prompt=Prompt(system="s", user="u"), require=handin.observed)
        return dict(seen)

    on = await go({})
    assert set(on["handin"]) == {"check", "check_retries", "nudge", "close"}
    assert "file_a" in on["recovery"] and "handin" in events
    off = await go({"handin_checks": False})
    assert "handin" not in off and "file_a" not in off["recovery"]


async def test_a_reply_cut_off_mid_tool_call_is_answered_before_the_nudge():
    from sheldon.core.llm import LLMResult

    class CutOff(FakeLLM):
        async def _api_call(self, req, schema):
            if self.tool_turns == 0:
                self.tool_turns += 1
                return LLMResult(text="", usage=Usage(calls=1), model="fake", stop_reason="max_tokens",
                                 content=[{"type": "tool_use", "id": "cut1", "name": "run_shell", "input": {}}])
            return await super()._api_call(req, schema)

    def responder(prompt, tools):
        return {"name": SUBMIT, "input": GOOD} if "without calling" in prompt else None

    c = await _loop(CutOff(model="fake", tool_responder=responder))
    assert c.handin == ["nudged"] and c.stopped_by == SUBMIT
    # every tool call in the transcript has its result in the very next turn
    for i, m in enumerate(c.messages):
        if m["role"] == "assistant" and isinstance(m["content"], list):
            ids = {b["id"] for b in m["content"] if b.get("type") == "tool_use"}
            if ids:
                nxt = c.messages[i + 1]["content"]
                assert ids <= {b.get("tool_use_id") for b in nxt if b.get("type") == "tool_result"}
    cut = c.messages[2]["content"]
    assert cut[0]["tool_use_id"] == "cut1" and cut[0]["is_error"] and "without calling" in cut[-1]["text"]
