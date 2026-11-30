"""ORCA-bench: what a task is shown, what it is graded against, what is graded."""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import pytest
from _orca import ORCA_ROW

from sheldon.benchmarks import orca_bench
from sheldon.benchmarks.orca_bench import LOCAL_TZ, OrcaBench, stated_window_end
from sheldon.benchmarks.orca_stack import Stack
from sheldon.core import isolation
from sheldon.core.io import opaque_name
from sheldon.core.types import Prediction

TID = ORCA_ROW["id"]


def bench(tmp_path: Path, opts: dict, **more) -> OrcaBench:
    b = OrcaBench(**{**opts, **more})
    b.bind_run(tmp_path / "run")
    return b


def task(b: OrcaBench):
    return next(t for t in b.load("published") if t.id == TID)


# -- the instruction ----------------------------------------------------------


def test_the_instruction_is_rendered_as_upstream_renders_it(orca_data, orca_opts, tmp_path):
    b = bench(tmp_path, orca_opts)
    q = task(b).question
    assert "The current time is Apr 19, 2026 at 17:48 ET." in q
    # the styled phrase carries its own preposition, so the template's "at" goes
    assert "was reported between 4:28 PM and 5:28 PM today ET:" in q
    assert "Checkout is failing for some users." in q
    assert "{" not in q and "/app/" not in q


def test_nothing_the_agent_reads_carries_the_task_id(orca_data, orca_opts, tmp_path):
    b = bench(tmp_path, orca_opts)
    t = task(b)
    report = b.report_path(TID)
    assert TID not in t.question and "cartfailure" not in t.question.lower()
    assert report.parent.name == opaque_name(TID) and str(report) in t.question
    assert report.is_relative_to((tmp_path / "run").resolve())


def test_gold_stays_out_of_what_a_method_is_given(orca_data, orca_opts, tmp_path):
    t = task(bench(tmp_path, orca_opts))
    blind = t.blind()
    assert blind.answer is None
    for gold in ("root_cause", "event_id", "incident_time", "rubric_file", "mechanism"):
        assert gold not in blind.meta
    assert blind.meta["snapshot_name"] == ORCA_ROW["snapshot_name"]
    assert t.answer["event_id"] == ORCA_ROW["event_id"]
    assert blind.payload["reported_styled"] == ORCA_ROW["reported_styled"]


def test_nothing_is_appended_to_upstreams_instruction(orca_data, orca_opts, tmp_path):
    assert bench(tmp_path, orca_opts).answer_format == ""
    assert "four sections" in OrcaBench(interface="probes").answer_format


def test_a_hub_row_is_rendered_from_the_runs_template(orca_data, orca_opts, tmp_path):
    d = orca_data / "orca-bench"
    row = {**ORCA_ROW, "id": "0123456789abcdef", "instruction": "SHIPPED TEXT /app/report.md"}
    (d / "published.jsonl").write_text(json.dumps(row) + "\n")
    b = bench(tmp_path, orca_opts)
    assert "SHIPPED TEXT" not in b.load("published")[0].question
    shipped = bench(tmp_path, {**orca_opts, "instruction_template": None})
    q = shipped.load("published")[0].question
    assert q.startswith("SHIPPED TEXT") and "/app/" not in q


def test_loading_a_split_leaves_no_report_folders_and_the_sandbox_makes_the_tasks(
    orca_data, orca_opts, tmp_path, monkeypatch
):
    monkeypatch.setattr(isolation, "available", lambda: True)
    b = bench(tmp_path, orca_opts)
    t = task(b)
    assert not (tmp_path / "run" / "reports").exists()
    b.sandbox(t.blind())
    assert b.report_path(TID).parent.is_dir()
    assert [p.name for p in (tmp_path / "run" / "reports").iterdir()] == [opaque_name(TID)]


# -- the clock ----------------------------------------------------------------


def test_the_fake_clock_is_said_in_the_instruction_and_set_in_the_sandbox(
    orca_data, orca_opts, tmp_path, monkeypatch
):
    lib = tmp_path / "lib" / "libfaketime.so.1"
    lib.parent.mkdir()
    lib.write_text("")
    monkeypatch.setattr(isolation, "available", lambda: True)
    b = bench(tmp_path, orca_opts, fake_clock=True, faketime_lib=str(lib))
    t = task(b)
    line = next(x for x in t.question.splitlines() if "current time" in x)
    assert line.endswith("where it was recorded.)") and "scenario's clock" in line
    sb = b.sandbox(t.blind())
    env = dict(sb.env)
    assert env["FAKETIME"] == "@2026-04-19 21:48:14"  # UTC, which is what the sandbox reads in
    assert env["LD_PRELOAD"] == str(lib.resolve()) and env["FAKETIME_DONT_FAKE_MONOTONIC"] == "1"
    assert sb.holds_read_only(lib)
    plain = bench(tmp_path, orca_opts)
    assert "scenario's clock" not in task(plain).question
    assert "FAKETIME" not in dict(plain.sandbox(task(plain).blind()).env)


def test_a_symlinked_clock_library_is_mounted_where_it_resolves(
    orca_data, orca_opts, tmp_path, monkeypatch
):
    real = tmp_path / "elsewhere" / "libfaketime.so.1"
    real.parent.mkdir()
    real.write_text("")
    link = tmp_path / "data-lib" / "libfaketime.so.1"
    link.parent.mkdir()
    link.symlink_to(real)
    monkeypatch.setattr(isolation, "available", lambda: True)
    b = bench(tmp_path, orca_opts, fake_clock=True, faketime_lib=str(link))
    sb = b.sandbox(task(b).blind())
    assert dict(sb.env)["LD_PRELOAD"] == str(real.resolve())
    assert sb.holds_read_only(real.resolve())  # the file the loader opens, not the link


def test_a_fake_clock_without_its_library_is_an_error(orca_data, orca_opts, tmp_path, monkeypatch):
    monkeypatch.setattr(isolation, "available", lambda: True)
    b = bench(tmp_path, orca_opts, fake_clock=True, faketime_lib=str(tmp_path / "missing.so"))
    with pytest.raises(RuntimeError, match="faketime_lib"):
        b.sandbox(task(b).blind())


# -- the sandbox and the stack ------------------------------------------------


def test_the_sandbox_cannot_be_switched_off(orca_data, orca_opts, tmp_path, monkeypatch):
    monkeypatch.setattr(isolation, "available", lambda: True)
    b = bench(tmp_path, orca_opts)
    sb = b.sandbox(task(b).blind())
    assert sb.holds_read_only(orca_data / "orca-bench" / "src")
    assert not sb.holds_read_only(b.report_path(TID).parent)
    off = bench(tmp_path, orca_opts, isolate=False)
    with pytest.raises(ValueError, match="always isolates"):
        off.sandbox(task(off).blind())
    monkeypatch.setattr(isolation, "available", lambda: False)
    with pytest.raises(RuntimeError, match="bubblewrap"):
        b.sandbox(task(b).blind())
    assert OrcaBench.jails_network is True


async def test_prepare_brings_the_tasks_stack_up_and_release_takes_it_down(
    orca_data, orca_opts, tmp_path, monkeypatch
):
    b = bench(tmp_path, orca_opts, per_task_stack=True)
    calls: list[tuple] = []
    stack = Stack(
        task_id=TID,
        project="p",
        workdir=tmp_path,
        grafana_url="http://127.0.0.1:31000",
        snapshot="s",
        restored="s",
        prometheus_url="http://127.0.0.1:31001",
        opensearch_url="http://127.0.0.1:31002",
        jaeger_url="http://127.0.0.1:31004/jaeger/ui",
    )

    class Fake:
        live: dict = {}

        async def up(self, task_id, snapshot):
            calls.append(("up", task_id, snapshot))
            self.live[task_id] = stack

        async def down(self, task_id):
            calls.append(("down", task_id))
            self.live.pop(task_id, None)

    fake = Fake()
    monkeypatch.setattr(b, "_stack_manager", lambda: fake)
    t = task(b).blind()
    await b.prepare(t)
    b._stacks = fake
    assert calls == [("up", TID, ORCA_ROW["snapshot_name"])]
    env = b._shell_env(TID)
    assert env == stack.env() and set(env) == {
        "GRAFANA_URL",
        "PROMETHEUS_URL",
        "OPENSEARCH_URL",
        "JAEGER_URL",
    }
    await b.release(t)
    assert calls[-1] == ("down", TID) and b._shell_env(TID) == {}


async def test_a_stale_report_is_set_aside_not_graded(orca_data, orca_opts, tmp_path):
    b = bench(tmp_path, orca_opts)
    t = task(b)
    report = b.report_path(TID)
    report.parent.mkdir(parents=True)
    report.write_text("an earlier attempt")
    await b.prepare(t.blind())
    assert not report.exists()
    kept = list((tmp_path / "run").resolve().glob("reports-superseded/*/report.*.md"))
    assert [p.read_text() for p in kept] == ["an earlier attempt"]


# -- grading ------------------------------------------------------------------


@pytest.mark.parametrize(
    ("phrase", "end"),
    [
        ("at 5:19 PM today ET", "2026-04-19T17:19"),
        ("between 4:32 PM and 5:32 PM today ET", "2026-04-19T17:32"),
        ("sometime in the morning today ET", "2026-04-19T12:00"),
        ("sometime in the afternoon today ET", "2026-04-19T18:00"),
        ("sometime in the evening today ET", "2026-04-19T23:59"),
        ("sometime yesterday", "2026-04-18T23:59"),
    ],
)
def test_the_stated_window_ends_where_the_phrase_does(phrase, end):
    got = stated_window_end(
        {"reported_styled": phrase, "current_time": "2026-04-20T01:00:00+00:00"}
    )
    assert got is not None and got.tzinfo == LOCAL_TZ
    assert got.strftime("%Y-%m-%dT%H:%M") == end


def test_no_phrase_means_no_window():
    assert stated_window_end({"current_time": "2026-04-20T01:00:00+00:00"}) is None
    assert stated_window_end({"reported_styled": "at 5:19 PM", "current_time": ""}) is None


def test_a_fault_after_the_stated_window_is_not_graded_by_default(orca_data, orca_opts, tmp_path):
    b = bench(tmp_path, orca_opts)
    entry = b._answer_entry(task(b))
    assert [e["root_cause"] for e in entry["events"]] == ["cartFailure"]
    assert [e["root_cause"] for e in entry["dropped_events"]] == ["adFailure"]
    began = datetime.fromisoformat(entry["dropped_events"][0]["event_time"])
    assert began > stated_window_end(task(b).payload)
    up = bench(tmp_path, orca_opts, gold_window="upstream")
    entry = up._answer_entry(task(up))
    assert len(entry["events"]) == 2 and entry["dropped_events"] == []
    with pytest.raises(ValueError, match="gold_window"):
        OrcaBench(**orca_opts, gold_window="state")


def test_the_file_is_graded_and_the_reply_only_when_there_is_no_file(
    orca_data, orca_opts, tmp_path
):
    b = bench(tmp_path, orca_opts)
    t = task(b)
    pred = Prediction(task_id=TID, answer="the reply")
    report = b.report_path(TID)
    assert b._submitted(t, pred) == ("the reply", "reply")
    report.parent.mkdir(parents=True)
    report.write_text("")
    assert b._submitted(t, pred) == ("", "file")  # an empty file is the answer "no incident"
    report.write_text("  the report \n")
    assert (
        b._submitted(t, pred) == ("the report", "file")
        and b.submitted_report(t, pred) == "the report"
    )


VERIFIER = """
import argparse, json, os, shutil
ap = argparse.ArgumentParser()
for a in ("expected", "predictions", "rubrics-dir", "reward", "details", "model", "effort"):
    ap.add_argument("--" + a)
a = ap.parse_args()
out = os.environ["VERIFIER_OUT"]
os.makedirs(out, exist_ok=True)
shutil.copy(a.expected, out + "/expected.json")
shutil.copy(a.predictions, out + "/report.md")
json.dump(sorted(os.listdir(a.rubrics_dir)), open(out + "/rubrics.json", "w"))
json.dump({"reward": 0.5, "rca_accuracy": 1.0}, open(a.reward, "w"))
json.dump({"nested": {"rubrics": []}}, open(a.details, "w"))
"""


async def test_the_verifier_is_handed_the_kept_gold_and_the_score_says_what_was_graded(
    orca_data, orca_opts, tmp_path, monkeypatch
):
    verifier = tmp_path / "check_prediction.py"
    verifier.write_text(VERIFIER)
    monkeypatch.setenv("VERIFIER_OUT", str(tmp_path / "seen"))
    monkeypatch.setattr(sys, "executable", sys.executable)
    b = bench(tmp_path, orca_opts, verifier=str(verifier), rubrics_dir="orca-bench/rubrics")
    t = task(b)
    b.report_path(TID).parent.mkdir(parents=True)
    b.report_path(TID).write_text("a report")
    score = await b._score_upstream(t, Prediction(task_id=TID, answer="a reply"))
    expected = json.loads((tmp_path / "seen" / "expected.json").read_text())
    assert [e["root_cause"] for e in expected["events"]] == ["cartFailure"]
    assert expected["current"] == "2026-04-19T21:48:14+00:00"
    assert json.loads((tmp_path / "seen" / "rubrics.json").read_text()) == [
        "d1-x1-cartFailure-on.json"
    ]
    assert (tmp_path / "seen" / "report.md").read_text() == "a report"
    assert score.score == 0.5 and score.detail["report_source"] == "file"
    assert score.detail["gold_dropped"] == ["adFailure"] and score.detail["grader"] == "upstream"
    b.report_path(TID).unlink()
    score = await b._score_upstream(t, Prediction(task_id=TID, answer="a reply"))
    assert score.detail["report_source"] == "reply"
    assert (tmp_path / "seen" / "report.md").read_text() == "a reply"


def test_a_configured_verifier_that_is_missing_fails_the_check(orca_data, orca_opts, tmp_path):
    b = bench(tmp_path, orca_opts, verifier="orca-bench/nope.py", rubrics_dir="orca-bench/rubrics")
    assert any("verifier" in p and "not present" in p for p in b.check())
    stacks = bench(tmp_path, orca_opts, per_task_stack=True)
    assert any("Prometheus snapshots" in p for p in stacks.check())


def test_the_module_ships_the_minimal_instruction():
    path = Path(orca_bench.__file__).parent / "orca_minimal_instruction.md.template"
    text = path.read_text()
    for placeholder in ("{current}", "{reported}", "{user_facing_issue}", "/app/report.md"):
        assert placeholder in text
    assert "naming the root cause events" in text
