"""`item_templates` and `score_templates`: an answer that gives a value for each item, scored by one test per
template; and the CLI hand-in (`handin_resume`) that sends a checked form back to the same session."""

from __future__ import annotations

import asyncio
import math
from types import SimpleNamespace

import pytest

from sheldon.core import claude_cli
from sheldon.engines.claude_cli.engine import ClaudeCliEngine
from sheldon.methods.sheldon import atomic_tests as at
from sheldon.methods.sheldon import bayes
from sheldon.methods.sheldon import contenders as ct
from sheldon.methods.sheldon import final_contenders as fc
from sheldon.methods.sheldon import score_tests
from sheldon.methods.sheldon.prompts import render
from sheldon.methods.sheldon.schemas import AtomicItemScoreResultOut, AtomicTestsScoredOut, ContendersOut
from tests.test_bayes import _bay
from tests.test_cl2_v5 import V5, _printed
from tests.test_contenders import _list

ON = dict(item_templates=True, score_templates=True, score_combine="sum", score_row="outlier", **V5)
ITEMS = [f"S{i}" for i in range(1, 9)]
TISSUES = ("liver", "heart", "brain")
#: the tissue whose markers each item's data show; S4 carries the "liver" label of S1-S3 but is heart
TRUE = {"S1": "liver", "S2": "liver", "S3": "liver", "S4": "heart", "S5": "heart", "S6": "brain", "S7": "brain",
        "S8": "brain"}


def _template(run, items=ITEMS, values=TISSUES, name="Tissue"):
    ct.apply_contenders(run, ContendersOut(groups=[{"name": name, "answers": "the tissue of the sample",
                                                    "items": list(items), "values": list(values)}]))
    return run.state.templates[name]


def _matrix(true=TRUE, high=5.0, noise=None):
    """Each item scores `high` (plus a small item-specific offset) for its own tissue and about 0 for the rest."""
    noise = noise or {}
    return {item: {v: (high if v == t else 0.0) + noise.get(item, 0.03 * i) for v in TISSUES}
            for i, (item, t) in enumerate(true.items())}


def _table(matrix, sep="\t"):
    values = list(next(iter(matrix.values())))
    return "\n".join([sep.join(["item", *values])]
                     + [sep.join([i, *(str(row.get(v, "")) for v in values)]) for i, row in matrix.items()])


def _score_template(run, matrix, better="higher", name="Tissue"):
    [tid] = at.apply_tests(run, AtomicTestsScoredOut(tests=[{
        "question": "How strongly does each sample express each tissue's markers?", "method": "mean marker level",
        "measures": "marker level", "scores_group": name, "better": better}]))
    t = run.state.atests[tid]
    t.status = "picked"
    text = _table(matrix)
    out = AtomicItemScoreResultOut(answer="scored", rule="scored", finding="mean marker level", score_table=text)
    at.apply_answer(run, t, out, [_printed(text)])
    return t


def _leaders(run, groups):
    ch = bayes.chances(run)
    return {g.split(": ", 1)[1]: max(ct._live(run, g), key=lambda h: ch[h.id]).subject for g in groups}


# ---- the per-item row ----

def test_item_rows_keep_each_items_own_best_and_drop_the_far_values():
    pieces = {(i, v): f"{i}-{v}" for i in ITEMS for v in TISSUES}
    scores = {i: {pieces[(i, v)]: s for v, s in row.items()} for i, row in _matrix().items()}
    rows, scale = score_tests.item_rows(scores, {p: v for (i, v), p in pieces.items()}, "higher")
    assert scale > 0
    for i, t in TRUE.items():
        assert rows[pieces[(i, t)]] == 1.0
        assert all(rows[pieces[(i, v)]] == 0.0 for v in TISSUES if v != t)


def test_a_two_value_row_counts_when_the_items_split_clearly():
    """A row of 2 values has no spread of its own; the scale comes from the items with the same best value."""
    sexes = {f"S{i}": ("female" if i % 2 else "male") for i in range(1, 9)}
    scores = {i: {f"{i}-f": (6.0 if s == "female" else 0.5) + 0.1 * k, f"{i}-m": (0.4 if s == "female" else 5.5)}
              for k, (i, s) in enumerate(sexes.items())}
    rows, _ = score_tests.item_rows(scores, {p: p.split("-")[1] for row in scores.values() for p in row}, "higher")
    for i, s in sexes.items():
        assert rows[f"{i}-{s[0]}"] == 1.0 and rows[f"{i}-{'m' if s == 'female' else 'f'}"] == 0.0


def test_a_row_whose_gap_is_inside_the_noise_of_its_value_tells_nothing():
    scores = {f"S{k}": {f"S{k}-a": 10.0 + 2.0 * (k % 3), f"S{k}-b": 0.0} for k in range(6)}
    scores["S9"] = {"S9-a": 0.6, "S9-b": 0.0}
    rows, _ = score_tests.item_rows(scores, {p: p.split("-")[1] for row in scores.values() for p in row}, "higher")
    assert rows["S9-a"] == rows["S9-b"] == 1.0
    assert rows["S0-b"] == 0.0


def test_lower_better_flips_the_row():
    scores = {"S1": {"S1-a": 0.0, "S1-b": 9.0, "S1-c": 9.5}, "S2": {"S2-a": 9.0, "S2-b": 0.2, "S2-c": 9.1},
              "S3": {"S3-a": 0.1, "S3-b": 9.2, "S3-c": 8.8}}
    rows, _ = score_tests.item_rows(scores, {p: p.split("-")[1] for row in scores.values() for p in row}, "lower")
    assert [p for p, w in rows.items() if w == 1.0] == ["S1-a", "S2-b", "S3-a"]


@pytest.mark.parametrize("text", [
    "item\tliver\theart\nS1\t5.1\t\nS2\t0.2\t4.0",
    "| item | liver | heart |\n|---|---|---|\n| S1 | 5.1 | |\n| S2 | 0.2 | 4.0 |",
    "item,liver,heart\nS1,5.1,n/a\nS2,0.2,4.0",
    "item   liver   heart\nS1     5.1     NaN\nS2     0.2     4.0",
])
def test_the_score_table_is_read_with_any_common_separator_and_empty_cells_skipped(text):
    assert score_tests.table_entries(text) == [("S1", "liver", 5.1), ("S2", "liver", 0.2), ("S2", "heart", 4.0)]


def test_a_table_with_fewer_than_two_scores_is_sent_back():
    assert score_tests.need_item_scores(AtomicItemScoreResultOut(score_table="item\tliver\nS1\t5")) is not None
    assert score_tests.need_item_scores(AtomicItemScoreResultOut(score_table="item\tliver\nS1\t5\nS2\t1")) is None


# ---- one score test over a template ----

def test_the_list_step_records_the_template_and_its_item_groups():
    run = _bay(**ON)
    groups = _template(run)
    assert groups == [f"Tissue: {i}" for i in ITEMS]
    assert run.state.snapshot()["templates"]["Tissue"] == groups


def test_one_template_score_test_sets_every_items_leader_including_the_mislabelled_one():
    run = _bay(**ON)
    groups = _template(run)
    t = _score_template(run, _matrix())
    assert t.status == "done" and t.score_items == groups
    assert at.groups_of(run, t) == set(groups)
    assert _leaders(run, groups) == TRUE
    ch = bayes.chances(run)
    lead = max(ct._live(run, "Tissue: S4"), key=lambda h: ch[h.id])
    # one method moves a piece by at most score_floor_one (0.3): leader share 1 / (1 + 2 x 0.3)
    assert math.isclose(ch[lead.id], 1 / (1 + 2 * 0.3), rel_tol=1e-6)
    assert "S4: heart" in t.answer


def test_scores_for_unknown_items_values_or_unprinted_numbers_are_dropped():
    run = _bay(**ON)
    groups = _template(run)
    matrix = _matrix()
    matrix["S99"] = {"liver": 3.0, "heart": 0.0, "brain": 0.0}
    matrix["S1"]["kidney"] = 7.0
    t = _score_template(run, matrix)
    assert all(run.state.hypotheses[p].group in groups for p in t.scores)
    assert len(t.scores) == len(ITEMS) * len(TISSUES)


def test_off_a_template_name_is_not_a_score_group():
    run = _bay(**V5)
    _template(run)
    assert score_tests.template_of(run, "Tissue") == []
    assert at.apply_tests(run, AtomicTestsScoredOut(tests=[{
        "question": "q?", "method": "m", "measures": "x", "scores_group": "Tissue", "better": "higher"}])) == []


def test_the_runner_is_shown_the_items_and_the_values():
    run = _bay(**ON)
    _template(run)
    [tid] = at.apply_tests(run, AtomicTestsScoredOut(tests=[{
        "question": "q?", "method": "m", "measures": "x", "scores_group": "Tissue", "better": "higher"}]))
    step = at.run_step(run, run.state.atests[tid])
    assert step.schema is AtomicItemScoreResultOut
    text = render("test_run", **step.context)
    assert "Items (8): S1, S2" in text.user and "liver, heart, brain" in text.user and "score_table" in text.system


def test_template_groups_render_one_line_each():
    run = _bay(**ON)
    _template(run)
    pieces = ct.render_pieces(run)
    assert len([ln for ln in pieces.splitlines() if ln.startswith("- group `Tissue: ")]) == len(ITEMS)
    assert "S1 is liver" not in pieces
    final = fc.candidates_text(run)
    assert len(final.splitlines()) == len(ITEMS)
    assert fc.templates_shown(run)


# ---- framing the list at the item ----

@pytest.mark.parametrize("text,want", [
    ("Determine the true tissue for each sample.", True),
    ("Present the answer as a table with columns Sample and Tissue.", True),
    ("Report the cluster per cell.", True),
    ("Which gene was knocked down?", False),
    ("Give the expression in counts per million.", False),
])
def test_the_per_item_cue(text, want):
    assert ct.asks_per_item(text) is want


def test_the_list_is_sent_back_once_when_a_per_item_question_has_no_template():
    run = _bay(**ON)
    run.task.question = "Give the tissue of each sample."
    need = ct._need_contenders(run, later=False)
    plain = ContendersOut(groups=[{"name": "label A", "answers": "tissue of label A"}],
                          pieces=[{"group": "label A", "statement": f"A is {v}", "value": v} for v in "abcdefgh"])
    assert "write a template" in need(plain)
    assert need(plain) is None
    with_template = ContendersOut(groups=[{"name": "Tissue", "answers": "x", "items": ["S1", "S2"],
                                           "values": ["a", "b"]}])
    assert ct._need_contenders(run, later=False)(with_template) is None
    off = _bay(**V5)
    off.task.question = run.task.question
    assert ct._need_contenders(off, later=False)(plain) is None


def test_prompts_carry_the_item_lines_only_when_on():
    on, off = _bay(**ON), _bay(**V5)
    for run in (on, off):
        _template(run)
    assert "smallest unit" in render("contenders", **ct.contenders_step(on).context).system
    assert "smallest unit" not in render("contenders", **ct.contenders_step(off).context).system
    assert "score a whole template" in render("tests", **at.tests_step(on).context).system
    assert "score a whole template" not in render("tests", **at.tests_step(off).context).system


# ---- the CLI hand-in ----

def _engine(**params):
    e = ClaudeCliEngine.__new__(ClaudeCliEngine)
    e.params = params
    e.param = lambda k, d=None: params.get(k, d)
    return e


def _res(form, turns=3):
    return claude_cli.CliResult(text="", structured=form, num_turns=turns)


def test_the_cli_engine_takes_the_handin_only_when_on():
    assert not _engine().takes_handin and _engine(handin_resume=True).takes_handin


def test_the_followup_sends_a_form_back_until_it_passes_or_the_retries_end():
    events, log = [], []
    ctx = SimpleNamespace(trace=SimpleNamespace(log=lambda kind, **kw: log.append(kind)))
    check = lambda name, form: None if form.get("ok") else "it is not ok."  # noqa: E731
    f = _engine(handin_resume=True).handin_followup(ctx, {"check": check, "check_retries": 2}, "submit", "contenders",
                                                    events)
    assert "it is not ok." in f(_res({"ok": False}))
    assert f(_res({"ok": True})) is None
    assert "it is not ok." in f(_res({"ok": False}))
    assert f(_res({"ok": False})) is None
    assert events == ["rejected", "rejected"] and log.count("engine.handin_sent_back") == 2
    only = _engine(handin_resume=True, handin_resume_stages=["contenders"])
    assert only.handin_followup(ctx, {"check": check}, "submit", "tests", []) is None
    assert only.handin_followup(ctx, {"check": check}, "submit", "contenders.later", []) is not None


def test_cli_run_resumes_the_session_with_the_followup_message(monkeypatch):
    calls = []

    async def fake(argv, prompt, **kw):
        calls.append((list(argv), prompt))
        return _res({"n": len(calls)}, turns=4)

    monkeypatch.setattr(claude_cli, "_run_gated", fake)
    monkeypatch.setattr(claude_cli, "forget_session", lambda env, s: None)
    monkeypatch.setattr(claude_cli.plan_gate, "is_enabled", lambda: False)
    seen = []

    def followup(res):
        seen.append(res.structured)
        return "send it again" if len(seen) == 1 else None

    argv = ["claude", "-p", "--no-session-persistence", "--max-turns", "5"]
    res = asyncio.run(claude_cli.run(argv, "go", cwd=".", env={}, timeout_seconds=10, followup=followup,
                                     followup_turns=8))
    assert res.structured == {"n": 2} and res.num_turns == 8
    first, second = calls
    assert "--session-id" in first[0] and "--no-session-persistence" not in first[0]
    assert second[1] == "send it again" and "--resume" in second[0]
    assert second[0][second[0].index("--max-turns") + 1] == "8"


# ---- the final step decides groups the tests did not separate (final_decides_ties) ----

def test_tied_groups_are_the_plain_groups_whose_two_leaders_are_within_the_tie_ratio(monkeypatch):
    run = _bay(**ON, final_decides_ties=True)
    _template(run)
    ids = _list(run, ["A", "B", "C"], group="gene")
    monkeypatch.setattr(fc.ct, "shares", lambda r: {ids["A"]: 0.4, ids["B"]: 0.35, ids["C"]: 0.25})
    assert fc.tied_groups(run) == ["gene"]
    monkeypatch.setattr(fc.ct, "shares", lambda r: {ids["A"]: 0.7, ids["B"]: 0.2, ids["C"]: 0.1})
    assert fc.tied_groups(run) == []
    off = _bay(**ON)
    _list(off, ["A", "B"], group="gene")
    assert fc.tied_groups(off) == []


def test_the_final_prompt_tells_the_step_to_decide_a_tied_group_from_the_data():
    from sheldon.methods.sheldon import stages  # noqa: PLC0415

    run = _bay(**ON, final_decides_ties=True, finalize="contenders")
    _list(run, ["A", "B", "C"], group="gene")
    step = stages.final_contenders_step(run)
    assert step.context["tied"] == "`gene`"
    text = render("finalize_contenders", **step.context).system
    assert "did not separate the leading candidates of the blank(s) `gene`" in text
    assert "a bullet below says what to do for the others" in text and "you may run new commands" not in text
    plain = _bay(**ON, finalize="contenders")
    _list(plain, ["A", "B", "C"], group="gene")
    text = render("finalize_contenders", **stages.final_contenders_step(plain).context).system
    assert "did not separate" not in text and "you may run new commands" in text


# ---- the writer reads what a test linked expected does under the run's floor (link_text_matches_floor) ----

def test_the_writer_is_told_an_expected_test_moves_nothing_only_when_the_floor_makes_it_so():
    def text(**extra):
        run = _bay(**{**V5, **extra})
        _list(run, ["A", "B", "C"], group="gene")
        return render("tests", **at.tests_step(run).context).system

    on = text(link_text_matches_floor=True)
    assert "Such a test moves no chance: its answer is only shown to the final step." in on
    assert "can only weaken; it can never rule out" not in on
    for extra in ({}, {"link_text_matches_floor": True, "link_expected_floor": 0.5}):
        rest = text(**extra)
        assert "Such a rule can only weaken; it can never rule out." in rest and "moves no chance: its answer" not in rest


# ---- groups written apart with one value list, and the value baseline ----

SHARED = dict(shared_value_templates=True, score_value_baseline=True, **ON)
REGIONS = ("cap", "rim", "pole")


def _apart(run, items=("T1", "T2", "T3"), values=REGIONS):
    """The list writes one plain group per item, each with the same values, and one group with other values."""
    groups = [{"name": i, "answers": f"Region of column pair {i}"} for i in items]
    groups.append({"name": "dose", "answers": "the dose used"})
    pieces = [{"group": i, "statement": f"{i} is {v}", "value": v} for i in items for v in values]
    pieces += [{"group": "dose", "statement": f"dose {d}", "value": d} for d in ("low", "high")]
    ct.apply_contenders(run, ContendersOut(groups=groups, pieces=pieces))


def test_groups_written_apart_with_the_same_values_join_one_template_named_by_their_common_description():
    run = _bay(**SHARED)
    seen = []
    run.ctx.trace = SimpleNamespace(log=lambda kind, **kw: seen.append(kind))
    _apart(run)
    assert run.state.templates == {"Region of column pair": ["T1", "T2", "T3"]}
    assert score_tests.template_of(run, "Region of column pair") == ["T1", "T2", "T3"]
    assert "contenders.shared_values" in seen


def test_off_groups_with_the_same_values_stay_apart():
    run = _bay(**ON)
    _apart(run)
    assert run.state.templates == {}


def test_a_shared_template_name_falls_back_to_the_first_and_last_group_and_is_unique():
    run = _bay(**SHARED)
    groups = [{"name": n, "answers": a} for n, a in (("A", "x"), ("B", "y"), ("A to B", "z"))]
    pieces = [{"group": g, "statement": f"{g} {v}", "value": v} for g in ("A", "B") for v in REGIONS]
    pieces += [{"group": "A to B", "statement": "z1", "value": "z1"}, {"group": "A to B", "statement": "z2",
                                                                       "value": "z2"}]
    ct.apply_contenders(run, ContendersOut(groups=groups, pieces=pieces))
    assert run.state.templates == {"A to B (2)": ["A", "B"]}


def test_the_value_baseline_takes_away_a_value_that_scores_high_in_every_item():
    # "cap" scores 10 everywhere (a large set); each item's own region is 6 above the others
    scores = {"T1": {"T1-cap": 10.0, "T1-rim": 8.0, "T1-pole": 2.0},
              "T2": {"T2-cap": 10.0, "T2-rim": 2.0, "T2-pole": 2.0},
              "T3": {"T3-cap": 10.0, "T3-rim": 2.0, "T3-pole": 8.0}}
    value_of = {p: p.split("-")[1] for row in scores.values() for p in row}
    plain, _ = score_tests.item_rows(scores, value_of, "higher", "tail")
    based, _ = score_tests.item_rows(scores, value_of, "higher", "tail", value_baseline=True)
    assert all(plain[f"{i}-cap"] == 1.0 for i in ("T1", "T2", "T3"))
    assert based["T1-rim"] == 1.0 and based["T1-cap"] < 1.0
    assert based["T3-pole"] == 1.0 and based["T3-cap"] < 1.0


def test_the_value_baseline_keeps_the_sign_of_a_lower_better_score():
    scores = {"T1": {"T1-cap": 1.0, "T1-rim": 3.0}, "T2": {"T2-cap": 1.0, "T2-rim": 9.0},
              "T3": {"T3-cap": 1.0, "T3-rim": 9.0}}
    value_of = {p: p.split("-")[1] for row in scores.values() for p in row}
    based = score_tests.value_baselined(scores, value_of, "lower")
    assert based["T1"]["T1-cap"] == 0.0 and based["T1"]["T1-rim"] == 6.0
    assert based["T2"]["T2-rim"] == 0.0


def test_the_writer_sees_a_shared_template_with_its_groups_and_the_baseline_line_only_when_on():
    run = _bay(**SHARED)
    _apart(run)
    text = render("tests", **at.tests_step(run).context).user + render("tests", **at.tests_step(run).context).system
    assert "Region of column pair (3 items: groups `T1`, `T2`, `T3`)" in text
    assert "same value's scores in the other items" in text
    run = _bay(**ON)
    _template(run)
    text = render("tests", **at.tests_step(run).context).system + render("tests", **at.tests_step(run).context).user
    assert "Tissue (8 items)" in text and "same value's scores in the other items" not in text


def test_templates_of_one_item_each_with_the_same_values_join_one_template():
    run = _bay(**SHARED)
    groups = [{"name": n, "answers": f"Whether {n} is in the sample", "items": [n], "values": ["present", "absent"]}
              for n in ("alpha", "beta", "gamma")]
    ct.apply_contenders(run, ContendersOut(groups=groups))
    assert list(run.state.templates.values()) == [["alpha: alpha", "beta: beta", "gamma: gamma"]]
    name = next(iter(run.state.templates))
    assert score_tests.template_of(run, name) == ["alpha: alpha", "beta: beta", "gamma: gamma"]


# ---- template tables: value ids, printed numbers, one-value columns ----

FORM = dict(score_table_ids=True, score_columns=True, **SHARED)


def _run_table(run, text, printed=None, better="higher"):
    [tid] = at.apply_tests(run, AtomicTestsScoredOut(tests=[{
        "question": "How strongly does each sample express the markers?", "method": "mean marker level",
        "measures": "marker level", "scores_group": "Tissue", "better": better}]))
    t = run.state.atests[tid]
    t.status = "picked"
    out = AtomicItemScoreResultOut(answer="scored", rule="scored", finding="m", score_table=text)
    at.apply_answer(run, t, out, [_printed(printed if printed is not None else text)])
    return t


def test_a_header_cell_is_read_by_id_by_name_or_by_a_short_name_that_fits_one_value():
    values = ["the same gene (single locus)", "different genes (not single locus)", "no gene"]
    assert score_tests.header_value("v2", values) == values[1]
    assert score_tests.header_value("[v1]", values) == values[0]
    assert score_tests.header_value("No gene", values) == values[2]
    assert score_tests.header_value("same gene", values) == values[0]
    assert score_tests.header_value("single locus", values) == ""
    assert score_tests.header_value("v9", values) == ""


def test_the_runner_sees_value_ids_and_the_printed_numbers_line_only_when_on():
    run = _bay(**FORM)
    _template(run)
    [tid] = at.apply_tests(run, AtomicTestsScoredOut(tests=[{
        "question": "q?", "method": "m", "measures": "x", "scores_group": "Tissue", "better": "higher"}]))
    text = render("test_run", **at.run_step(run, run.state.atests[tid]).context)
    assert "v1 = liver; v2 = heart; v3 = brain" in text.user
    assert "each value's id as listed" in text.system and "a number worked out outside the commands" in text.system
    run = _bay(**ON)
    _template(run)
    [tid] = at.apply_tests(run, AtomicTestsScoredOut(tests=[{
        "question": "q?", "method": "m", "measures": "x", "scores_group": "Tissue", "better": "higher"}]))
    text = render("test_run", **at.run_step(run, run.state.atests[tid]).context)
    assert "v1 = liver" not in text.user and "a number worked out outside the commands" not in text.system


def test_a_table_headed_by_value_ids_keeps_every_entry():
    run = _bay(**FORM)
    groups = _template(run)
    matrix = _matrix()
    text = "\n".join(["item\tv1\tv2\tv3"] + [f"{i}\t" + "\t".join(str(matrix[i][v]) for v in TISSUES) for i in ITEMS])
    t = _run_table(run, text)
    assert len(t.scores) == len(ITEMS) * len(TISSUES) and t.status == "done"
    assert _leaders(run, groups) == TRUE


def test_a_table_with_one_scored_value_is_read_down_its_column():
    run = _bay(**FORM)
    _template(run)
    # only the liver column: S1-S3 hold liver, the rest are far below
    col = {"S1": 9.0, "S2": 9.4, "S3": 8.8, "S4": 1.0, "S5": 1.2, "S6": 0.8, "S7": 1.1, "S8": 0.9}
    text = "\n".join(["item\tliver\theart\tbrain"] + [f"{i}\t{v}\t\t" for i, v in col.items()])
    t = _run_table(run, text)
    assert t.status == "done"
    hyps = run.state.hypotheses
    row = {hyps[p].group.split(": ")[1]: w for p, w in t.score_row.items()}
    assert row == {"S1": 1.0, "S2": 1.0, "S3": 1.0, "S4": 0.0, "S5": 0.0, "S6": 0.0, "S7": 0.0, "S8": 0.0}
    assert "S4: liver far below the best item" in t.answer


def test_off_a_one_value_table_is_not_scored():
    run = _bay(**SHARED)
    _template(run)
    col = {"S1": 9.0, "S2": 9.4, "S3": 8.8, "S4": 1.0, "S5": 1.2, "S6": 0.8, "S7": 1.1, "S8": 0.9}
    text = "\n".join(["item\tliver\theart\tbrain"] + [f"{i}\t{v}\t\t" for i, v in col.items()])
    assert _run_table(run, text).status == "unclear"


def test_numbers_the_commands_did_not_print_are_dropped_and_counted():
    run = _bay(**FORM)
    assert run.param("denoise_code_check", False)
    _template(run)
    matrix = _matrix()
    text = "\n".join(["item\tv1\tv2\tv3"] + [f"{i}\t" + "\t".join(str(matrix[i][v]) for v in TISSUES) for i in ITEMS])
    seen = []
    run.ctx.trace = SimpleNamespace(log=lambda kind, **kw: seen.append((kind, kw)))
    t = _run_table(run, text, printed="nothing numeric here")
    assert t.scores == {} and t.status == "unclear"
    [(_, kw)] = [x for x in seen if x[0] == "score_tests.item_scored"]
    assert kw["unprinted"] == len(ITEMS) * len(TISSUES)


def test_a_table_with_the_same_row_in_every_item_is_item_blind():
    # two parents found by one count per candidate; the count does not say which parent is which
    scores = {"mother": {"m-s5": 98.0, "m-s13": 90.0, "m-s1": 941.0, "m-s2": 838.0},
              "father": {"f-s5": 98.0, "f-s13": 90.0, "f-s1": 941.0, "f-s2": 838.0}}
    value_of = {p: p.split("-")[1] for row in scores.values() for p in row}
    assert score_tests.is_item_blind(scores, value_of)
    scores["father"]["f-s1"] = 940.0
    assert not score_tests.is_item_blind(scores, value_of)
    assert not score_tests.is_item_blind({"mother": scores["mother"]}, value_of)


def test_the_value_baseline_takes_all_of_an_item_blind_row_and_without_it_the_row_keeps_the_two_parents():
    scores = {"mother": {"m-s5": 98.0, "m-s13": 90.0, "m-s1": 941.0, "m-s2": 838.0, "m-s3": 850.0},
              "father": {"f-s5": 98.0, "f-s13": 90.0, "f-s1": 941.0, "f-s2": 838.0, "f-s3": 850.0}}
    value_of = {p: p.split("-")[1] for row in scores.values() for p in row}
    based, _ = score_tests.item_rows(scores, value_of, "lower", "outlier", value_baseline=True)
    assert set(based.values()) == {1.0}
    plain, _ = score_tests.item_rows(scores, value_of, "lower", "outlier")
    for g in ("m", "f"):
        assert plain[f"{g}-s5"] == plain[f"{g}-s13"] == 1.0
        assert plain[f"{g}-s1"] == plain[f"{g}-s2"] == plain[f"{g}-s3"] == 0.0


def test_the_writer_hears_of_item_blind_tests_only_when_the_switch_is_on():
    run = _bay(**SHARED)
    _apart(run)
    text = render("tests", **at.tests_step(run).context).system + render("tests", **at.tests_step(run).context).user
    assert "same in every item counts in every item" not in text
    run = _bay(**SHARED, item_blind_keeps_scores=True)
    _apart(run)
    text = render("tests", **at.tests_step(run).context).system + render("tests", **at.tests_step(run).context).user
    assert "same in every item counts in every item" in text


def _lead(run, monkeypatch, leads):
    """Chances where each item of `leads` has its named value at 0.6 and its other values at 0.2."""
    ch = {h.id: (0.6 if leads.get(h.group) == h.subject else 0.2) for h in run.state.hypotheses.values()}
    monkeypatch.setattr(bayes, "chances", lambda run: ch)


def test_items_of_a_template_that_lead_with_one_value_are_named_to_the_writer(monkeypatch):
    run = _bay(**SHARED, separate_shared_leaders=True)
    _apart(run)
    _lead(run, monkeypatch, {"T1": "cap", "T2": "cap", "T3": "pole"})
    assert at.shared_leaders(run) == [("Region of column pair", "cap", ["T1", "T2"])]
    step = at.tests_step(run)
    text = render("tests", **step.context).system + render("tests", **step.context).user
    assert "items `T1`, `T2` all lead with the value `cap`" in text
    _lead(run, monkeypatch, {"T1": "cap", "T2": "rim", "T3": "pole"})
    assert at.shared_leaders(run) == []


def test_no_shared_leader_line_without_the_switch_or_without_a_clear_leader(monkeypatch):
    run = _bay(**SHARED)
    _apart(run)
    _lead(run, monkeypatch, {"T1": "cap", "T2": "cap"})
    assert at.shared_leaders(run) == []
    assert "do not tell some items apart" not in render("tests", **at.tests_step(run).context).user
    run = _bay(**SHARED, separate_shared_leaders=True)
    _apart(run)
    _lead(run, monkeypatch, {})
    assert at.shared_leaders(run) == []


def test_an_expected_test_counts_like_any_rule_when_the_floor_is_zero():
    run = _bay(**{**V5, "link_expected_floor": 0.0})
    _list(run, ["A", "B", "C"], group="gene")
    text = render("tests", **at.tests_step(run).context).system
    assert "Such a rule weakens and rules out like any other rule." in text
    assert "(`link: expected`) moves no chance" not in text and "can never rule out" not in text
    assert bayes.expected_counts(run)
    t = SimpleNamespace(link="expected", in_data=None)
    weaken, rule_out, floor = bayes.test_weights(run, t)
    assert floor == 0.0 and rule_out < 1.0 and weaken < 1.0


def test_the_final_step_weighs_the_findings_and_is_shown_no_chances():
    from sheldon.methods.sheldon import stages  # noqa: PLC0415

    run = _bay(**ON, finalize="contenders", final_weighs_findings=True)
    _list(run, ["A", "B", "C"], group="gene")
    prompt = render("finalize_contenders", **stages.final_contenders_step(run).context)
    assert "the findings support best" in prompt.system
    assert "Adhere to these chances" not in prompt.system and "give its chance" not in prompt.system
    assert "%" not in prompt.user.split("**Tests")[0]
    plain = _bay(**ON, finalize="contenders")
    _list(plain, ["A", "B", "C"], group="gene")
    prompt = render("finalize_contenders", **stages.final_contenders_step(plain).context)
    assert "Adhere to these chances" in prompt.system and "the findings support best" not in prompt.system
    assert "%" in prompt.user.split("**Tests")[0]
