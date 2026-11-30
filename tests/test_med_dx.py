"""DiagnosisArena: every section of the record reachable, a specific answer
asked for, and the agent offline. EviDx's Examiner is stood in for by a small
one with the same interface, so no checkout of it is needed."""

from __future__ import annotations

import json

import pytest

from sheldon.benchmarks import med_dx
from sheldon.benchmarks.med_dx import MedDx
from sheldon.core import isolation

EHR = {
    "history": {"past_medical_history": "Discoid lupus.", "social_history": "Non-smoker."},
    "review_of_systems": {"Skin": "A painless nodule."},
    "physical_exam": {"Lower Extremity": "A 2 cm nodule on the right leg."},
    "other_procedures": [
        {"procedure": "Punch biopsy", "findings": "granulomatous inflammation"},
        {"procedure": "ECG", "findings": "sinus rhythm"},
    ],
}


class FakeExaminer:
    """The parts of EviDx's Examiner the benchmark calls: dict lookups by key."""

    def load_ehr(self, ehr):
        self.ehr_db = ehr

    def _summarize_list(self, names):
        return ", ".join(names) if names else "None"

    def execute_tool(self, name, kwargs):
        if name == "get_available_data_menu":
            return "=== PATIENT DATA INDEX ===\n• Labs (0): None\n• Imaging (0): None"
        if name == "get_history":
            return self.ehr_db["history"].get(kwargs.get("category"), "None recorded.")
        section = {"review_system": "review_of_systems", "perform_physical_exam": "physical_exam"}[
            name
        ]
        return self.ehr_db[section].get(kwargs.get("system_name"), "None recorded.")


def _definition(name, *params):
    return {
        "function": {
            "name": name,
            "description": name,
            "parameters": {"type": "object", "properties": {p: {"type": "string"} for p in params}},
        }
    }


DEFINITIONS = [
    _definition("get_available_data_menu"),
    _definition("get_history", "category"),
    _definition("review_system", "system_name"),
    _definition("perform_physical_exam", "system_name"),
]


@pytest.fixture
def bench(tmp_path, monkeypatch):
    row = {
        "id": "case-1",
        "ehr": EHR,
        "chief_complaint": "A leg nodule.",
        "presentation": "A long story.",
        "question": "What is the most likely diagnosis?",
        "gold_text": "Sporotrichosis",
        "options": {"A": "Sarcoidosis", "B": "Sporotrichosis"},
        "answer_idx": "B",
        "golden_evidence": [{"tool": "get_procedure_reports"}],
    }
    (tmp_path / "ehr-DiagnosisArena.jsonl").write_text(json.dumps(row) + "\n")
    monkeypatch.setattr(med_dx, "_examiner_module", lambda root: (FakeExaminer, DEFINITIONS))
    return MedDx(root=str(tmp_path), narrative="chief_complaint")


def probes(bench):
    task = bench.load("DiagnosisArena")[0].blind()
    return {p.name: p for p in bench.probes(task)}


async def test_a_section_asked_for_by_its_menu_name_is_answered_from_the_record(bench):
    tools = probes(bench)
    by_name = await tools["get_history"].run(category="Past Medical History")
    by_key = await tools["get_history"].run(category="past_medical_history")
    assert by_name.summary == by_key.summary == "Discoid lupus."
    exam = await tools["perform_physical_exam"].run(system_name="lower extremity")
    assert exam.summary == "A 2 cm nodule on the right leg."
    ros = await tools["review_system"].run(system_name="SKIN")
    assert ros.summary == "A painless nodule."
    missing = await tools["get_history"].run(category="Family History")
    assert missing.summary == "None recorded."


async def test_the_other_procedures_have_a_tool_and_a_line_in_the_menu(bench):
    tools = probes(bench)
    menu = (await tools["get_available_data_menu"].run()).summary.splitlines()
    assert menu[-1] == "• Other Procedures (2): Punch biopsy, ECG"
    assert menu[-2].startswith("• Imaging")  # the line sits after the Examiner's own
    everything = await tools["get_procedure_reports"].run()
    assert (
        everything.ok
        and "Punch biopsy -- findings: granulomatous inflammation" in everything.summary
    )
    assert "ECG" in everything.summary
    one = await tools["get_procedure_reports"].run(procedure_name="biopsy")
    assert "Punch biopsy" in one.summary and "ECG" not in one.summary
    none = await tools["get_procedure_reports"].run(procedure_name="endoscopy")
    assert not none.ok and "No procedure matching 'endoscopy'" in none.summary


def test_the_procedures_tool_has_no_switch(bench, tmp_path, monkeypatch):
    off = MedDx(root=str(tmp_path), narrative="chief_complaint", all_records=False)
    assert "get_procedure_reports" in probes(off)


def test_the_answer_format_asks_for_the_entity_not_the_family(bench, tmp_path):
    assert "Be specific: name the entity the findings indicate" in bench.answer_format
    assert "not the family it belongs to" in bench.answer_format
    off = MedDx(root=str(tmp_path), answer_specificity=False)
    assert off.answer_format == bench.answer_format  # no switch


def test_the_task_opens_with_the_chief_complaint_and_keeps_the_gold_apart(bench):
    task = bench.load("DiagnosisArena")[0]
    assert task.question == "A leg nodule.\n\nClinical question: What is the most likely diagnosis?"
    assert task.answer == "Sporotrichosis" and task.blind().answer is None


def test_the_choices_their_key_and_the_gold_evidence_never_ride_on_the_task(bench):
    task = bench.load("DiagnosisArena")[0]
    handed = json.dumps(task.blind().to_dict())
    for gold in ("Sporotrichosis", "Sarcoidosis", "answer_idx", "options", "golden_evidence"):
        assert gold not in handed
    assert bench._choices[task.id] == ({"A": "Sarcoidosis", "B": "Sporotrichosis"}, "B")


def test_the_agent_gets_an_empty_view_and_the_benchmark_takes_the_jail(
    bench, tmp_path, monkeypatch
):
    monkeypatch.setattr(isolation, "available", lambda: True)
    task = bench.load("DiagnosisArena")[0].blind()
    sb = bench.sandbox(task)
    assert sb.read_only == () and sb.writable == () and dict(sb.env) == {}
    assert MedDx.jails_network is True
    with pytest.raises(ValueError, match="always isolates"):
        MedDx(root=str(tmp_path), isolate=False).sandbox(task)
    monkeypatch.setattr(isolation, "available", lambda: False)
    with pytest.raises(RuntimeError, match="bubblewrap"):
        bench.sandbox(task)
