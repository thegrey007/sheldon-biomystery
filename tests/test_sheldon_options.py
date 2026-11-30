"""The SHELDON options `observations`, `observation_regions`, `finalize` and `finalize_retrievals`."""

from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest
import sheldon_prompt_fixture as fx
from test_round_check import run_loop

from sheldon.core.types import Usage
from sheldon.methods.sheldon import loop, stages
from sheldon.methods.sheldon.schemas import SUBMIT_EXPLORATION
from sheldon.methods.sheldon.session import Session, session_submit_tools
from sheldon.methods.sheldon.state import ATTACHED_NOTE

FIXTURE = json.loads((Path(__file__).parent / "fixtures" / "sheldon_default_prompts.json").read_text(encoding="utf-8"))

#: what a prompt shows of an observation that is shared: an id, a verdict line, or a count of evidence
SHARED_OBSERVATION_FORMS = [
    r"\[o\d+\]", r"\bo\d+\b", r"\b(supports|refutes|neutral) (h\d+|\[)", r"\d+ supporting", r"\d+ refuting",
    r"observation regions?", r"\bunplaced, sources", r"\[region `",
]


def attached_run(**params):
    run = fx.build_run(observed=False, observations="attached", **params)
    fx.configure(run)
    stages.file_observations(run, fx.DRAFTS, [], "local", "h1")
    return run


def every_text(prompts: dict[str, dict[str, str]]):
    for name, prompt in prompts.items():
        for part, text in prompt.items():
            yield f"{name}.{part}", text


# -- the defaults change nothing --------------------------------------------------


@pytest.mark.parametrize("params", [
    {},
    {"observations": "shared", "observation_regions": True, "finalize": "ranked", "finalize_retrievals": True},
])
def test_default_parameters_render_every_stage_prompt_as_before(params):
    run = fx.build_run(**params)
    fx.configure(run)
    prompts = fx.stage_prompts(run)
    assert prompts.keys() == FIXTURE["prompts"].keys()
    for name, expected in FIXTURE["prompts"].items():
        assert prompts[name] == expected, name


def test_default_parameters_file_observations_as_before():
    run = fx.build_run()
    fx.configure(run)
    assert fx.filed_state(run) == FIXTURE["filed_state"]


def test_default_settle_check_asks_the_ranked_final_step(monkeypatch):
    run = fx.build_run()
    fx.configure(run)
    asked = ask_interim_answer(monkeypatch, run)
    assert asked.template == "finalize" and asked.context == stages.final_step(run).context


# -- observations: attached ---------------------------------------------------------


def test_attached_files_an_observation_once_under_each_hypothesis_it_was_judged_against():
    run = attached_run()
    s = run.state
    shown = [(o.content, list(o.verdicts)) for o in s.observations.values()]
    assert shown == [
        ("Gene A is up 3 fold in treated samples.", ["h1"]),
        ("Gene A is up 3 fold in treated samples.", ["h2"]),
        ("Gene B has no reads in sample 4.", ["h2"]),
        ("The control group has 3 samples.", ["h1"]),
    ]
    assert [o.content for o in s.attached_to("h1")] == [
        "Gene A is up 3 fold in treated samples.", "The control group has 3 samples."]
    assert [o.content for o in s.attached_to("h2")] == [
        "Gene A is up 3 fold in treated samples.", "Gene B has no reads in sample 4."]
    assert s.observations["o1"].verdicts["h1"]["relation"] == "supports"
    assert s.observations["o2"].verdicts["h2"]["relation"] == "refutes"
    assert s.observations["o4"].verdicts["h1"]["relation"] == "neutral"


def test_attached_filing_the_same_finding_again_folds_into_its_copy():
    run = attached_run()
    stages.file_observations(run, fx.DRAFTS[:1], [SimpleNamespace(id="r9")], "local", "h1")
    assert len(run.state.observations) == 4
    assert run.state.observations["o1"].sources == ["r1"]


def test_attached_drops_a_finding_that_has_no_verdict_and_no_owner():
    run = fx.build_run(observed=False, observations="attached")
    fx.configure(run)
    stages.file_observations(run, fx.DRAFTS[2:], [], "global_test")
    assert run.state.observations == {}


def test_attached_files_observations_without_a_region():
    run = attached_run()
    assert {o.region for o in run.state.observations.values()} == {""}
    assert "design" not in run.state.o_regions


def test_attached_hypothesis_shows_what_was_filed_on_it_as_content_and_sources():
    run = attached_run()
    text = run.state.render_hypothesis(run.state.hypotheses["h2"])
    assert "  - Gene A is up 3 fold in treated samples.  [sources r1]" in text
    assert "  - Gene B has no reads in sample 4.  [sources r2]" in text
    assert "evidence:" not in text


def test_attached_shows_the_note_where_the_shared_list_and_the_evidence_map_stood():
    run = attached_run()
    assert run.state.render_observations() == ATTACHED_NOTE
    assert run.state.render_evidence(["h1", "h2"]) == ATTACHED_NOTE


def test_attached_prompts_carry_no_observation_id_verdict_region_or_count():
    run = attached_run()
    prompts = fx.stage_prompts(run)
    for where, text in every_text(prompts):
        for form in SHARED_OBSERVATION_FORMS:
            assert not re.search(form, text, re.IGNORECASE), (where, form)
    assert "Gene A is up 3 fold in treated samples.  [sources r1]" in prompts["explore"]["user"]
    assert "Gene B has no reads in sample 4." in prompts["candidate_analysis"]["user"]


@pytest.mark.parametrize("finalize", ["ranked", "evidence"])
def test_attached_finalize_prompts_carry_no_observation_id_verdict_region_or_count(finalize):
    run = attached_run(finalize=finalize)
    text = stages.final_step(run)
    prompt = fx.prompt_of(text)
    for part in prompt.values():
        for form in SHARED_OBSERVATION_FORMS:
            assert not re.search(form, part, re.IGNORECASE), (finalize, form)
        assert "r1" not in part.replace("[sources r1]", "").replace("[sources r2]", "")


def test_attached_comparative_analysis_asks_for_no_region_and_still_asks_for_verdicts():
    run = attached_run()
    step = stages.comparative_analysis_step(run)
    assert "region" not in step.schema.model_fields["observations"].annotation.__args__[0].model_fields
    assert "verdict" in fx.prompt_of(step)["system"]


def test_attached_ranking_uses_scores_alone():
    shared = fx.build_run(observed=False)
    attached = fx.build_run(observed=False, observations="attached")
    for run in (shared, attached):
        fx.configure(run)
        h1, h2 = run.state.hypotheses["h1"], run.state.hypotheses["h2"]
        h1.scores = h2.scores = [0.5]
        stages.file_observations(run, [
            fx.ObservationDraft(content="Counts agree.", verdicts=[fx.VerdictDraft(hypothesis="h1", relation="refutes")]),
            fx.ObservationDraft(content="Reads agree.", verdicts=[fx.VerdictDraft(hypothesis="h2", relation="supports")]),
            fx.ObservationDraft(content="Depth agrees.", verdicts=[fx.VerdictDraft(hypothesis="h2", relation="supports")]),
        ], [], "global_test")
    assert [h.id for h in shared.state.ranked()][:2] == ["h2", "h1"]
    assert [h.id for h in attached.state.ranked()][:2] == ["h1", "h2"]
    attached.state.hypotheses["h2"].scores = [0.51]
    assert [h.id for h in attached.state.ranked()][:2] == ["h2", "h1"]


def test_attached_session_turns_send_no_observation_list():
    run = attached_run()
    session = Session(run)
    session.seen_all()
    run.state.observe_all("Gene E is silent.", "", ["r1"], 2, "local",
                          [{"hypothesis": "h1", "relation": "refutes", "why": ""}])
    delta = session.delta()
    assert delta["observations"] == ""
    assert "Gene E is silent." in delta["hypotheses"]


def test_attached_refuses_measured_tests():
    run = fx.build_run(observations="attached", measured_tests="add")
    with pytest.raises(ValueError, match="measured_tests"):
        fx.configure(run)


# -- observation_regions: false -------------------------------------------------------


def test_without_observation_regions_no_prompt_shows_an_observation_map_or_asks_for_a_region():
    run = fx.build_run(observation_regions=False)
    fx.configure(run)
    for where, text in every_text(fx.stage_prompts(run)):
        for form in (r"observation regions?", r"\[region `", r"\bunplaced, sources", r"its region"):
            assert not re.search(form, text, re.IGNORECASE), (where, form)
    assert "region `regulation`" in fx.stage_prompts(run)["explore"]["user"]


def test_without_observation_regions_observations_are_filed_without_a_region():
    run = fx.build_run(observed=False, observation_regions=False)
    fx.configure(run)
    filed = stages.file_observations(run, fx.DRAFTS, [], "global_test", "h1")
    assert filed == ["o1", "o2", "o3"]
    assert {o.region for o in run.state.observations.values()} == {""}
    assert "Gene B has no reads in sample 4.  [sources r2]" in run.state.render_observations()
    assert "design" not in run.state.o_regions


def test_without_observation_regions_every_schema_drops_the_region_and_the_map():
    run = fx.build_run(observation_regions=False)
    fx.configure(run)

    def draft_fields(step):
        return step.schema.model_fields["observations"].annotation.__args__[0].model_fields

    assert "observation_regions" not in stages.explore_step(run).schema.model_fields
    assert "observation_regions" not in stages.explore_step(run).tool["input_schema"]["properties"]
    assert "region" not in draft_fields(stages.comparative_analysis_step(run))
    assert "region" not in draft_fields(stages.round_check_step(run, "Gene A"))
    assert "region" not in draft_fields(fx.local_step(run))
    assert [t["name"] for t in session_submit_tools(False)] == [t["name"] for t in session_submit_tools(True)]
    assert "observation_regions" in SUBMIT_EXPLORATION["input_schema"]["properties"]
    assert "observation_regions" not in next(
        t for t in session_submit_tools(False) if t["name"] == "submit_exploration")["input_schema"]["properties"]


def test_without_observation_regions_a_full_observation_map_asks_for_no_merge():
    run = fx.build_run(observation_regions=False, max_regions=2)
    fx.configure(run)
    assert stages.merge_needed(run) == ["h"]


def test_without_observation_regions_explore_ignores_drafted_observation_regions():
    run = fx.build_run(observation_regions=False)
    fx.configure(run)
    out = SimpleNamespace(hypothesis_regions=[], observation_regions=[SimpleNamespace(
        axis="where", name="isoform", description="", replaces_axis="")], hypotheses=[], revive=[])
    stages.apply_explore(run, out, [])
    assert "isoform" not in run.state.o_regions


# -- finalize: evidence ------------------------------------------------------------------


def evidence_run(**params):
    run = fx.build_run(finalize="evidence", **params)
    fx.configure(run)
    run.state.hypotheses["h2"].scores = [0.9]
    return run


def test_evidence_finalize_gets_the_task_as_given_and_the_hypotheses_unranked():
    run = evidence_run()
    step = stages.final_step(run)
    prompt = fx.prompt_of(step)
    assert step.template == "finalize_evidence" and step.required
    assert f"## Task\n\n{fx.QUESTION}\n\n{fx.ANSWER_FORMAT}\n" in prompt["user"]
    listed = re.findall(r"^- (Gene \w is the cause\.)$", prompt["user"], re.MULTILINE)
    assert listed == ["Gene A is the cause.", "Gene B is the cause.", "Gene C is the cause.",
                      "Gene D is the cause."]
    assert "[h1]" not in prompt["user"] and "scores" not in prompt["user"] and "tested" not in prompt["user"]
    assert [h.id for h in run.state.ranked()][0] == "h2"


def test_evidence_finalize_lists_observations_as_content_in_the_order_filed():
    prompt = fx.prompt_of(stages.final_step(evidence_run()))["user"]
    block = prompt.split("## Observations made (in the order filed)\n\n")[1].split("\n\n##")[0]
    assert block.splitlines() == [
        "- Gene A is up 3 fold in treated samples.", "- Gene B has no reads in sample 4.",
        "- Gene C lies 2 kb from the locus."]


def test_evidence_finalize_shows_every_retrieved_result_in_full():
    prompt = fx.prompt_of(stages.final_step(evidence_run()))["user"]
    assert "## Evidence retrieved" in prompt
    assert '### [r1] query_counts(gene="A")\n3 rows for gene A\n{"gene": "A", "fold": 3.0}' in prompt
    assert '### [r2] query_counts(gene="B")\n1 row for gene B\n{"gene": "B", "reads": 0}' in prompt


def test_evidence_finalize_without_retrievals_shows_hypotheses_and_observations_only():
    prompt = fx.prompt_of(stages.final_step(evidence_run(finalize_retrievals=False)))["user"]
    assert "Evidence retrieved" not in prompt and "###" not in prompt and '"fold"' not in prompt
    assert "## Hypotheses considered" in prompt and "## Observations made" in prompt
    assert "evidence it retrieved" not in prompt


def test_evidence_finalize_leaves_out_what_a_shell_probe_ran_and_a_result_seen_before():
    run = evidence_run(probes=["run_shell"])
    run.ctx.tools.record.append(run.ctx.tools.record[0].__class__(
        "r3", SimpleNamespace(name="run_shell"), {"cmd": "ls"}, run.ctx.tools.record[0].result))
    run.ctx.tools.record.append(run.ctx.tools.record[0].__class__(
        "r4", SimpleNamespace(name="query_counts"), {"gene": "A", "again": 1}, run.ctx.tools.record[0].result))
    text, stats = stages.render_retrieved(run)
    assert "run_shell" not in text and "[r4]" not in text
    assert (stats["left_out"], stats["repeated"]) == (1, 1)


def test_evidence_finalize_under_attached_shows_each_hypothesis_with_what_was_filed_on_it():
    run = attached_run(finalize="evidence")
    prompt = fx.prompt_of(stages.final_step(run))
    assert "## Hypotheses and the evidence on each" in prompt["user"]
    block = prompt["user"].split("## Hypotheses and the evidence on each\n\n")[1].split("\n\n---")[0]
    assert block.splitlines() == [
        "- Gene A is the cause.",
        "  - Gene A is up 3 fold in treated samples.",
        "  - The control group has 3 samples.",
        "- Gene B is the cause.",
        "  - Gene A is up 3 fold in treated samples.",
        "  - Gene B has no reads in sample 4.",
        "- Gene C is the cause.",
        "- Gene D is the cause.",
    ]
    assert "###" not in prompt["user"] and "Evidence retrieved" not in prompt["user"]


@pytest.mark.parametrize("retrievals", [True, False])
def test_evidence_finalize_under_attached_never_shows_retrievals(retrievals):
    run = attached_run(finalize="evidence", finalize_retrievals=retrievals)
    assert '"fold"' not in fx.prompt_of(stages.final_step(run))["user"]


def test_ranked_finalize_without_retrievals_drops_the_index_and_the_citation_line():
    shown = fx.prompt_of(stages.final_step(fx.build_run()))
    run = fx.build_run(finalize_retrievals=False)
    fx.configure(run)
    hidden = fx.prompt_of(stages.final_step(run))
    assert "**Retrievals**" in shown["user"] and "**Retrievals**" not in hidden["user"]
    assert "the retrieval ids and their contents are below" in shown["system"]
    assert "each observation below names the retrievals it rests on" in hidden["system"]
    assert hidden["user"] == shown["user"].split("\n\n**Retrievals**")[0]


def test_the_settle_check_asks_the_same_final_step_as_finalize_under_evidence(monkeypatch):
    run = evidence_run()
    asked = ask_interim_answer(monkeypatch, run)
    assert asked.template == "finalize_evidence"
    assert asked.context == stages.final_step(run).context


def test_the_settle_check_asks_the_same_final_step_as_finalize_under_attached_evidence(monkeypatch):
    run = attached_run(finalize="evidence")
    asked = ask_interim_answer(monkeypatch, run)
    assert asked.template == "finalize_evidence"
    assert asked.context == stages.final_step(run).context


def ask_interim_answer(monkeypatch, run):
    seen = []

    async def staged(_run, step):
        seen.append(step)
        return SimpleNamespace(parsed=SimpleNamespace(answer="Gene A"), usage=Usage(), stopped_by=None)

    monkeypatch.setattr(loop, "staged", staged)
    answer, _usage = asyncio.run(loop.interim_answer(run))
    assert answer == "Gene A"
    return seen[0]


# -- unknown values ------------------------------------------------------------------------


@pytest.mark.parametrize("params, message", [
    ({"observations": "private"}, "observations must be one of shared, attached, not 'private'"),
    ({"observation_regions": "no"}, "observation_regions must be true or false, not 'no'"),
    ({"finalize": "best"}, "unknown finalize 'best'; use one of ranked, evidence"),
    ({"finalize_retrievals": 0}, "finalize_retrievals must be true or false, not 0"),
    ({"finalize": "evidence", "measured_final": "advice"}, "finalize: evidence does not show the measured tests"),
])
def test_an_unknown_option_value_raises_a_value_error(params, message):
    run = fx.build_run(**params)
    with pytest.raises(ValueError, match=re.escape(message)):
        fx.configure(run)


def test_the_method_checks_the_options_before_it_spends_anything(monkeypatch):
    with pytest.raises(ValueError, match="unknown finalize"):
        run_loop(monkeypatch, finalize="best")
    with pytest.raises(ValueError, match="observations must be"):
        run_loop(monkeypatch, observations="private")
