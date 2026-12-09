from types import SimpleNamespace

from sheldon.methods.sheldon import final_votes
from sheldon.methods.sheldon.prompts import render


def run_with(**params):
    return SimpleNamespace(param=lambda k, d=None: params.get(k, d))


def test_on_needs_two_votes_and_contenders_finalize():
    assert final_votes.on(run_with(final_votes=5, finalize="contenders"))
    assert not final_votes.on(run_with(final_votes=1, finalize="contenders"))
    assert not final_votes.on(run_with(final_votes=5, finalize="ranked"))
    assert not final_votes.on(run_with(finalize="contenders"))


def test_answers_text_numbers_each_sample_and_cuts_the_reason():
    samples = [SimpleNamespace(answer="A", reason="x" * 2000, confidence=0.4),
               SimpleNamespace(answer="B", reason="short", confidence=0.7)]
    text = final_votes.answers_text(samples)
    assert "Answer 1 (confidence 0.4):\nA" in text and "Answer 2 (confidence 0.7):\nB" in text
    assert "x" * final_votes.REASON_CHARS in text and "x" * (final_votes.REASON_CHARS + 1) not in text


def test_vote_prompt_renders_task_and_answers():
    p = render("final_votes", task="Which one?", answers="Answer 1 ...")
    assert "Which one?" in p.user and "Answer 1 ..." in p.user and "submit_vote" in p.system


def test_config_153_turns_votes_on():
    from sheldon.core.config import load_config

    c = load_config("configs/biomysterybench/153_cl2_v5_final_votes_replay_haiku_cli.yaml")
    assert c.params["final_votes"] == 5 and c.params["reuse_check_report"] is True
    assert c.params["check_findings_only"] is True


def test_decide_runs_n_samples_in_own_folders_and_takes_the_vote(monkeypatch):
    import asyncio

    from sheldon.core.types import Usage
    from sheldon.methods.sheldon import final_votes as fv
    from sheldon.methods.sheldon.run import Asked, Step

    logged = []
    run = SimpleNamespace(param=lambda k, d=None: {"final_votes": 3, "finalize": "contenders"}.get(k, d),
                          task=SimpleNamespace(question="Q?"),
                          ctx=SimpleNamespace(trace=SimpleNamespace(log=lambda kind, **f: logged.append((kind, f)))))
    monkeypatch.setattr(fv.stages, "final_step", lambda r: Step("finalize_contenders", {}, None, {}, "finalize"))
    answers = iter(["A", "B", "A"])
    folders = []

    async def fake_staged(r, step, tools=None):
        if step.tag == "final_votes":
            assert "Answer 3" in step.context["answers"]
            return Asked(SimpleNamespace(pick=3, agreeing=[1, 3], note="1 and 3"), Usage(cost_usd=0.01))
        folders.append(step.context["work_folder"])
        return Asked(SimpleNamespace(answer=next(answers), reason="r", confidence=0.5), Usage(cost_usd=0.1))

    monkeypatch.setattr(fv, "staged", fake_staged)
    out = asyncio.run(fv.decide(run))
    assert folders == ["votes/v1", "votes/v2", "votes/v3"]
    assert out.parsed.answer == "A"
    assert abs(out.usage.cost_usd - 0.31) < 1e-9
    assert logged[-1][0] == "finalize.votes" and logged[-1][1]["pick"] == 3


def test_deciding_property_text_only_when_on():
    base = dict(question="Q", answer_hint="H", candidates="C", reports="", folders="", steps=30,
                findings_only=True, item_values=True, all_items=True)
    off = render("check_before_final", **base, deciding_property=False)
    on = render("check_before_final", **base, deciding_property=True)
    assert "deciding property" not in off.user.lower()
    assert "write the deciding property" in on.user and "Deciding property (what the question requires" in on.user
    assert off.user == render("check_before_final", **base).user
