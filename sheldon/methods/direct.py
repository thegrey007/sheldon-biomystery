"""Baselines. Every number in the headline table needs one of these next to it.

Both get the same `ctx.tools` the loop gets, so they can run code and query
the task exactly as `sheldon` can. Without that, the headline comparison
measures tool access, not method.

`direct` is one question, with tool calls allowed. `best-of-n` samples it n
times and takes the most common answer — the cost-matched control, because a
loop that spends 5 calls should be compared against 5 calls of sampling.
"""

from __future__ import annotations

import asyncio
import re
from collections import Counter
from typing import Any

from sheldon.core.registry import methods
from sheldon.core.types import Prediction, RunContext, Task, Usage
from sheldon.methods.base import Method, answer_format_hint, answer_from_text, ask, ask_with_notes, timer
from sheldon.methods.protocol import REGULARITY_AUDIT, REGULARITY_CHECK, protocol

SYSTEM = (
    "You solve problems carefully and end with a clearly marked final answer. "
    "If you have tools, use them."
)

#: The instructed arm. Off by default, because the naive baseline is the
#: in-the-wild measurement. Switched on with `-p test_rule=true`
#: it becomes the ablation that prices the loop -- one round of "state a rule,
#: run it against the evidence" with no belief state and no repair -- and it
#: gives the baseline a trajectory in the same unit the loop has, since every
#: sandbox call then defines a `transform` that can be replayed afterwards.
#: It is a prompt, not a tool, so the offered toolbox stays identical.
TEST_RULE = (
    "Before you answer, state your rule as code and test it. In the sandbox, "
    "define `transform(grid)` implementing the rule you believe, run it on every "
    "demonstration input (`demos` is preloaded), and compare each result with "
    "the demonstration output. Say which pairs it reproduces. If any pair fails, "
    "revise the rule and test again. When it reproduces every pair, or you are "
    "out of steps, apply it to `test_input`. In your final message include the "
    "final `transform` in a ```python block, then the answer."
)


#: Words that mark a sentence where the solver leaves a point open.
DOUBT = re.compile(
    r"\b(not (fully |directly )?(confirm|verif|resolv|test|check|support)\w*|could not|couldn't|cannot|can't|"
    r"uncertain|less certain|not certain|not sure|weak(er)?|may be|might|possibl\w*|ambiguous|caveat|"
    r"did not (check|test|verify|run)|didn't (check|test|verify|run)|unresolved|rests on|assum\w*|inference)\b",
    re.IGNORECASE,
)
DOUBT_FOLLOWUP = (
    "A solver gave the answer below. In it, the solver wrote these sentences, which leave a point open:\n\n"
    "{sentences}\n\nFor each point, run the commands that settle it with the data. If a result changes the "
    "answer, change the answer. Do not only restate the doubt. End with the final answer.\n\n"
    "## The solver's answer\n\n{answer}"
)


RIVAL_CHECK = (
    "A solver gave the answer below. Check it against its strongest rival.\n\n"
    "1. Name the answer, other than the solver's, that best fits the data. If several fit, take the "
    "one that the solver's evidence supports almost as well.\n"
    "2. Design one analysis whose result must differ between the two answers. Before you run it, write "
    "what result each answer predicts. If both answers predict the same result, the analysis does not "
    "decide between them: design another one.\n"
    "3. Run the analysis on the data and compare the result with both predictions.\n"
    "4. Keep the answer whose prediction the result matches. If neither prediction clearly matches, say "
    "so and keep the answer with the better direct evidence.\n\n"
    "End with the final answer.\n\n## The solver's answer\n\n{answer}"
)


ANSWER_SPACE_CHECK = (
    "A solver gave the answer below. Check it against every answer that the data allows.\n\n"
    "1. List the possible answers. If the question allows only a few (for example, which one of three "
    "groups is the control, or which order of two samples is right), list all of them. If it allows "
    "many, list the solver's answer and the three strongest other answers.\n"
    "2. For each answer, write one result that the answer forbids: a result that cannot occur if that "
    "answer is true. Use a measure that does not depend on an assumption that only one answer needs.\n"
    "3. Run the commands that measure each forbidden result in the data.\n"
    "4. Remove each answer whose forbidden result clearly occurs. Keep the answer that remains. If more "
    "than one remains, keep the one with the fewest and weakest violations, and name the others that remain.\n\n"
    "End with the final answer.\n\n## The solver's answer\n\n{answer}"
)


CONTROL_CHECK = (
    "A solver gave the answer below. Check the tests that the answer rests on.\n\n"
    "1. List every number already printed in the solver's work that bears on the answer, and say what "
    "each one implies. Name any number that points away from the answer.\n"
    "2. For each test that the answer rests on, name a control that must fail the test if the test "
    "measures what the solver says it measures: for example an unrelated sample, shuffled labels, or "
    "the other candidate.\n"
    "3. Run the same test on each control. If a control passes as well as the answer does, the test does "
    "not support the answer: find a test that the control fails, and run it.\n"
    "4. Keep or change the answer by the tests that the controls fail.\n\n"
    "End with the final answer.\n\n## The solver's answer\n\n{answer}"
)


FEATURE_FAMILY_CHECK = (
    "A solver gave the answer below. Check that the answer does not rest on one kind of measurement.\n\n"
    "1. Name the family of features that the answer rests on: for example one marker gene set, k-mer "
    "counts, one normalization, or one distance.\n"
    "2. Choose a second family that measures the same biology in an independent way: marker genes of a "
    "different pathway, a technical signature, a different normalization, or the standard tool for the "
    "data type.\n"
    "3. For each family, measure whether it separates the proposed groups at all: compare the spread "
    "between the groups with the spread inside them, sample by sample.\n"
    "4. Run the answer's test with the second family. If the two families agree, keep the answer. If they "
    "disagree, keep the answer that the family with the clearer separation supports, and say why the "
    "other family fails.\n\n"
    "End with the final answer.\n\n## The solver's answer\n\n{answer}"
)


UNIFORM_DETAIL = (
    "Give every part of the answer at the same level of detail. If you name some items by a subregion, "
    "subtype or subgroup, name every item at that level, and use the data to choose the subregion of "
    "each one; do not leave one item at the general name."
)


MISSING_DATA_AUDIT = (
    "Before you analyse, check the data for items that are missing. Compare each file with what a "
    "complete file of its kind contains: for example, a quantification against a full annotation lists "
    "every gene and transcript, even at zero, and a table of samples lists every sample that the question "
    "names. If an expected item is absent, find out whether the tool would have left it out or someone "
    "removed it. Do not exclude a removed item from the answer because it cannot be measured directly: "
    "its removal is a fact to explain. Test it by its effects on the items that remain."
)


LABEL_AUDIT = (
    "Do not take any label, group or annotation in the question or the metadata as true. Check each one "
    "against the data, also the labels that the question does not mark as hidden, masked or suspect, and "
    "correct every label that the data contradict. Check every sample, not only the samples that look odd."
)

SAME_STANDARD = (
    "Before you answer, apply to your chosen answer every test, threshold and control that you used to "
    "reject another candidate, with the same numbers. If your answer fails a test that rejected another "
    "candidate, reject your answer as well, or show from the data why that test does not apply to it."
)

DISTINCT_LABELS = (
    "Before you answer, compare the labels in your answer with each other. If the question says that the "
    "items come from a number of different groups, tissues or classes, your labels must name that many "
    "different ones: no two labels may name the same thing, a synonym of it, or a part of it. If two "
    "labels overlap, use the data to decide which item has which label."
)

NAMES_FROM_FILE = (
    "When you find an item by its position (a column, row or field number), print the name that the file "
    "gives to that position in the same command, next to its value, and report that name. Do not convert a "
    "position to a name in your head."
)

PREDICTION_CHECK = (
    "Before you answer, write down the main findings that your answer predicts in this data, also the ones "
    "that you named yourself. Check each finding against the data. If a main finding that your answer "
    "predicts is absent or goes in the other direction, do not keep that answer: test the other candidates "
    "against all the main signals, also the signals that your first answer did not explain, and choose the "
    "candidate that explains the most of them. Make sure that the answer is the kind of thing that the "
    "question asks for."
)

SIGNAL_CENSUS = (
    "Before you choose candidates, make a list of at least ten main signals in the data: the strongest "
    "features after you remove background and technical signals (for example blank, solvent, tube, column "
    "or batch signals), and every group, class or set that changes clearly. For each signal, name what "
    "could cause it. Choose the answer from these causes, also from the weaker signals, and for each strong "
    "signal that you do not use, say why it is background or not the kind of answer that the question "
    "asks for."
)

STANDARD_RESOURCE = (
    "If a standard tool, reference or annotation for this data type would decide the answer (for example "
    "a tool that the question names, a population reference panel, a probe or gene annotation, or a "
    "spectral library) and it is not installed, install or download it from the allowed hosts and use it "
    "before you answer. Do not answer from the data alone a point that such a resource would settle. If "
    "the install fails, say what you tried."
)


TEST_SEARCH = (
    "Before you choose the test that decides the answer, search for it. List at least five different tests "
    "that could decide the question, from different kinds of evidence: a result that one answer makes "
    "impossible, the known biology of the system named in the question, the output of the standard tool "
    "for this data type, a technical signature of the samples, and the structure of the design. For each "
    "test, write the result that each candidate answer predicts. Run first the tests whose predictions "
    "differ most between the candidates. Do not decide with a test that gives the same result for every "
    "candidate."
)

INDEPENDENT_METHODS = (
    "Decide the answer with at least two independent methods that use different kinds of evidence, for "
    "example a marker or response-gene panel from known biology, the standard tool or reference for this "
    "data type, and a structure in the data such as sex-chromosome genes or genotype fingerprints. Write "
    "the answer that each method gives. If the methods do not agree, run a third method or find the cause "
    "before you answer. When you use known biology, list many markers for every candidate, also the "
    "downstream response genes and not only the direct target, and score every candidate with the same "
    "list. When you set a threshold, report the gap between the chosen items and the next item. Do not "
    "replace the result of your own analysis with the candidate that is best known or most studied; if "
    "you choose against your own ranking, give the test result that shows why."
)

PROOF_CHECK = (
    "A solver worked on the question above. Its work log (its notes, its commands and the start of each "
    "output, the newest part if the log is long) and its answer are below. The files that it wrote are "
    "still in the working directory. Check the proof of the answer, step by step.\n\n"
    "1. Write the chain of steps from the data to the answer as a numbered list. For each step, quote the "
    "output in the log that supports it. A step with no output behind it is an assumption: run the command "
    "that checks it.\n"
    "2. Name the step that decides between the answer and the main other answer (another answer that the "
    "question allows, or the one that the solver's evidence supports next best). Write the result that "
    "this step gives if the answer is true and the result it gives if the other answer is true. If the two "
    "results are the same, the step does not decide: design a test whose result differs between the two "
    "answers, write both predictions, and run it.\n"
    "3. List every result in the log that points away from the answer, also each result that the solver "
    "wrote as a caveat or did not mention. For each one, run a test that settles it, or show from the data "
    "why it does not apply.\n"
    "4. Keep the answer if it passes steps 1 to 3. If a result contradicts it, change the answer to the "
    "one that the results support.\n\n"
    "End with the final answer.\n\n## The solver's work log\n\n{log}\n\n## The solver's answer\n\n{answer}"
)


CONFLICT_BLOCK = (
    "Before the final answer, write one line for each result that you listed in step 3, in this form:\n"
    "CONFLICT <n>: <the result> | TEST: <what you ran, or none> | OUTCOME: supports / contradicts / does not apply\n"
    "Write OUTCOME supports if the test result fits the answer, contradicts if it fits the other answer, and does "
    "not apply if the test shows that the result has no bearing on the question."
)

CONFLICT_FOLLOW_UP = (
    "A check of a solver's answer to the question above left these results without a settled test:\n\n"
    "{open}\n\nThe check and its answer are below. The files that the solver and the check wrote are still in the "
    "working directory. For each result above, write what the answer predicts and what the main other answer "
    "predicts, then run one command that tells them apart. If a result contradicts the answer, change the "
    "answer, or run the test that shows why the result does not apply. Then write the CONFLICT lines again, "
    "each with its TEST and OUTCOME, and end with the final answer.\n\n## The check\n\n{check}"
)

CONFLICT_LINE = re.compile(r"CONFLICT\s*(\d+)\s*:\s*(.*?)\|\s*TEST\s*:\s*(.*?)\|\s*OUTCOME\s*:\s*([^\n|]*)", re.I)
OUTCOMES = ("supports", "contradicts", "does not apply")


def last_line(text: str) -> str:
    lines = [" ".join(line.strip(" *#").split()).lower() for line in (text or "").splitlines() if line.strip(" *#")]
    return lines[-1] if lines else ""


def open_conflicts(check: str, solver_answer: str) -> list[str]:
    """The CONFLICT lines of `check` that still need a test: no test, an outcome outside OUTCOMES, or a
    contradiction while the last answer line is the solver's. A check with no CONFLICT line at all
    gives one entry that asks for the block."""
    found = CONFLICT_LINE.findall(check or "")
    if not found:
        return ["(no CONFLICT lines were written: list each result that points away from the answer)"]
    kept = last_line(check) == last_line(solver_answer)
    pending = []
    for number, result, test, outcome in found:
        outcome = " ".join(outcome.strip(" .*").lower().split())
        untested = not test.strip(" .*") or test.strip(" .*").lower() in ("none", "no", "n/a", "-")
        if untested or outcome not in OUTCOMES or (outcome == "contradicts" and kept):
            pending.append(f"CONFLICT {number}: {result.strip()} | TEST: {test.strip()} | OUTCOME: {outcome}")
    return pending


def doubt_sentences(text: str, limit: int = 6) -> list[str]:
    """The sentences of `text` that leave a point open, at most `limit`, in order."""
    parts = re.split(r"(?<=[.!?])\s+|\n+", text or "")
    found = [" ".join(p.strip(" -*").split()) for p in parts if DOUBT.search(p)]
    return [s for s in found if len(s) > 20][:limit]


def build_prompt(task: Task, ctx: RunContext, test_rule: bool, analysis_protocol: bool = False,
                 evidence_checks: bool = False, regularity_check: bool = False,
                 missing_data_audit: bool = False, uniform_detail: bool = False,
                 label_audit: bool = False, same_standard: bool = False,
                 distinct_labels: bool = False, names_from_file: bool = False,
                 prediction_check: bool = False, signal_census: bool = False,
                 standard_resource: bool = False, test_search: bool = False,
                 independent_methods: bool = False) -> str:
    if analysis_protocol:
        prompt = f"{task.question}\n\n{protocol(evidence_checks)}\n{answer_format_hint(ctx)}"
    else:
        prompt = f"{task.question}\n\n{answer_format_hint(ctx)}"
    if test_rule:
        prompt = f"{prompt}\n\n{TEST_RULE}"
    if regularity_check:
        prompt = f"{prompt}\n\n{REGULARITY_CHECK}"
    if missing_data_audit:
        prompt = f"{prompt}\n\n{MISSING_DATA_AUDIT}"
    if uniform_detail:
        prompt = f"{prompt}\n\n{UNIFORM_DETAIL}"
    if label_audit:
        prompt = f"{prompt}\n\n{LABEL_AUDIT}"
    if same_standard:
        prompt = f"{prompt}\n\n{SAME_STANDARD}"
    if distinct_labels:
        prompt = f"{prompt}\n\n{DISTINCT_LABELS}"
    if names_from_file:
        prompt = f"{prompt}\n\n{NAMES_FROM_FILE}"
    if prediction_check:
        prompt = f"{prompt}\n\n{PREDICTION_CHECK}"
    if signal_census:
        prompt = f"{prompt}\n\n{SIGNAL_CENSUS}"
    if standard_resource:
        prompt = f"{prompt}\n\n{STANDARD_RESOURCE}"
    if test_search:
        prompt = f"{prompt}\n\n{TEST_SEARCH}"
    if independent_methods:
        prompt = f"{prompt}\n\n{INDEPENDENT_METHODS}"
    return prompt


@methods.register("direct")
class Direct(Method):
    name = "direct"
    blurb = "single model call (baseline)"

    async def run(self, task: Task, ctx: RunContext) -> Prediction:
        test_rule = bool(self.param("test_rule", False))
        with timer() as t:
            prompt = build_prompt(task, ctx, test_rule, bool(self.param("analysis_protocol", False)),
                                  bool(self.param("evidence_checks", False)),
                                  bool(self.param("regularity_check", False)),
                                  bool(self.param("missing_data_audit", False)),
                                  bool(self.param("uniform_detail", False)),
                                  bool(self.param("label_audit", False)),
                                  bool(self.param("same_standard", False)),
                                  bool(self.param("distinct_labels", False)),
                                  bool(self.param("names_from_file", False)),
                                  bool(self.param("prediction_check", False)),
                                  bool(self.param("signal_census", False)),
                                  bool(self.param("standard_resource", False)),
                                  bool(self.param("test_search", False)),
                                  bool(self.param("independent_methods", False)))
            # A rule-and-test loop needs several calls per rule; the engine's
            # default step ceiling would bind first and the arm would look worse
            # for a reason that has nothing to do with reasoning. Only the
            # instructed arm sets it, so the naive baseline's budget is untouched.
            calls = int(self.param("test_rule_calls", 12)) if test_rule else None
            proof_check = bool(self.param("proof_check", False))
            if proof_check:
                text, usage, work = await ask_with_notes(ctx, prompt, system=SYSTEM, tag="direct",
                                                         max_tool_calls=calls)
            else:
                text, usage = await ask(ctx, prompt, system=SYSTEM, tag="direct", max_tool_calls=calls)
            ctx.trace.log("direct.answer", chars=len(text), test_rule=test_rule)
            # `proof_check`: a new call that gets the solver's work log as well as its answer, checks that
            # the deciding step separates the answer from the main other answer, and settles each result
            # in the log that points away from the answer.
            # `proof_check_required_tests`: the check also writes one CONFLICT line per result that points
            # away from the answer, and one follow-up call gets every line that has no settled test.
            required = bool(self.param("proof_check_required_tests", False))
            if proof_check and ctx.budget.ok():
                block = f"\n{CONFLICT_BLOCK}" if required else ""
                checked, check_usage = await ask(
                    ctx, f"{task.question}\n\n{PROOF_CHECK.format(log=work or '(no work log)', answer=text)}"
                         f"{block}\n{answer_format_hint(ctx)}",
                    system=SYSTEM, tag="proof-check")
                usage += check_usage
                ctx.trace.log("direct.proof_check", chars=len(checked), log_chars=len(work))
                pending = open_conflicts(checked, text) if required and checked else []
                if pending and ctx.budget.ok():
                    followed, follow_usage = await ask(
                        ctx, f"{task.question}\n\n{CONFLICT_FOLLOW_UP.format(open=chr(10).join(pending), check=checked)}"
                             f"\n{answer_format_hint(ctx)}",
                        system=SYSTEM, tag="proof-check-follow-up")
                    usage += follow_usage
                    ctx.trace.log("direct.proof_check_follow_up", open_conflicts=len(pending), chars=len(followed))
                    checked = followed or checked
                text = checked or text
            if self.param("regularity_audit", False) and ctx.budget.ok():
                audit_prompt = (f"{task.question}\n\nA solver gave this answer:\n\n{text}\n\n"
                                f"{REGULARITY_AUDIT}\n{answer_format_hint(ctx)}")
                audited, audit_usage = await ask(ctx, audit_prompt, system=SYSTEM, tag="regularity-audit")
                usage += audit_usage
                ctx.trace.log("direct.regularity_audit", chars=len(audited))
                text = audited or text
            # `doubt_followups` n: up to n more calls, each made only when the answer
            # still holds a sentence that leaves a point open.
            for i in range(int(self.param("doubt_followups", 0))):
                sentences = doubt_sentences(text)
                ctx.trace.log("direct.doubts", round=i + 1, sentences=sentences)
                if not sentences or not ctx.budget.ok():
                    break
                listed = "\n".join(f"{k + 1}. {s}" for k, s in enumerate(sentences))
                followup = (f"{task.question}\n\n{DOUBT_FOLLOWUP.format(sentences=listed, answer=text)}\n"
                            f"{answer_format_hint(ctx)}")
                settled, settle_usage = await ask(ctx, followup, system=SYSTEM, tag=f"doubt-{i + 1}")
                usage += settle_usage
                text = settled or text
            # `rival_check`: one more call that tests the answer against its strongest rival with an
            # analysis whose predicted result differs between the two.
            if self.param("rival_check", False) and ctx.budget.ok():
                checked, check_usage = await ask(
                    ctx, f"{task.question}\n\n{RIVAL_CHECK.format(answer=text)}\n{answer_format_hint(ctx)}",
                    system=SYSTEM, tag="rival-check")
                usage += check_usage
                ctx.trace.log("direct.rival_check", chars=len(checked))
                text = checked or text
            # `answer_space_check`: one more call that lists the possible answers and removes each one
            # whose forbidden result occurs in the data.
            if self.param("answer_space_check", False) and ctx.budget.ok():
                checked, check_usage = await ask(
                    ctx, f"{task.question}\n\n{ANSWER_SPACE_CHECK.format(answer=text)}\n{answer_format_hint(ctx)}",
                    system=SYSTEM, tag="answer-space-check")
                usage += check_usage
                ctx.trace.log("direct.answer_space_check", chars=len(checked))
                text = checked or text
            # `control_check`: one more call that runs each deciding test on a control that must fail it.
            if self.param("control_check", False) and ctx.budget.ok():
                checked, check_usage = await ask(
                    ctx, f"{task.question}\n\n{CONTROL_CHECK.format(answer=text)}\n{answer_format_hint(ctx)}",
                    system=SYSTEM, tag="control-check")
                usage += check_usage
                ctx.trace.log("direct.control_check", chars=len(checked))
                text = checked or text
            # `feature_family_check`: one more call that repeats the deciding test with an independent
            # family of features and keeps the answer that the clearer separation supports.
            if self.param("feature_family_check", False) and ctx.budget.ok():
                checked, check_usage = await ask(
                    ctx, f"{task.question}\n\n{FEATURE_FAMILY_CHECK.format(answer=text)}\n{answer_format_hint(ctx)}",
                    system=SYSTEM, tag="feature-family-check")
                usage += check_usage
                ctx.trace.log("direct.feature_family_check", chars=len(checked))
                text = checked or text
            answer = answer_from_text(ctx, task, text)
        return Prediction(
            task_id=task.id,
            answer=answer,
            attempts=[answer],
            rounds=1,
            usage=usage,
            wall_s=t.elapsed,
            extra={"raw": text[-2000:]},
        )


@methods.register("best-of-n", "bon")
class BestOfN(Method):
    name = "best-of-n"
    blurb = "n independent samples, majority vote (cost-matched baseline)"

    async def run(self, task: Task, ctx: RunContext) -> Prediction:
        n = int(self.param("n", 5))
        test_rule = bool(self.param("test_rule", False))
        calls = int(self.param("test_rule_calls", 12)) if test_rule else None
        with timer() as t:
            prompt = build_prompt(task, ctx, test_rule)
            usage = Usage()

            async def sample(i: int) -> tuple[Any, Usage]:
                if not ctx.budget.ok():
                    ctx.trace.log("budget.stop", where="best-of-n", reason=ctx.budget.reason())
                    return None, Usage()
                # Vary the prompt so the cache doesn't return the same sample n times.
                text, u = await ask(
                    ctx,
                    f"{prompt}\n\n(attempt {i + 1} of {n}; reason independently)",
                    system=SYSTEM,
                    tag="bon",
                    max_tool_calls=calls,
                )
                return answer_from_text(ctx, task, text), u

            # The samples are independent by definition — that is the whole
            # method — so there was never a reason to wait for one before
            # starting the next. Order is restored below so the vote, and the
            # tie-break that falls back to insertion order, stay deterministic.
            results = await asyncio.gather(*(sample(i) for i in range(n)))
            answers: list[Any] = []
            for parsed, u in results:
                usage += u
                if parsed is not None:
                    answers.append(parsed)
            ranked = _rank_by_frequency(answers)
            ctx.trace.log("bon.done", sampled=len(answers), distinct=len(ranked))
        return Prediction(
            task_id=task.id,
            answer=ranked[0] if ranked else None,
            attempts=ranked[: max(1, getattr(ctx.benchmark, "n_attempts", 1))],
            rounds=len(answers),
            usage=usage,
            wall_s=t.elapsed,
            # Every sample, not just the ones that won the vote. The gap between
            # "the right answer was sampled" and "the right answer was chosen"
            # is the difference between needing better hypotheses and needing a
            # better way to pick among them, and only this tells them apart.
            extra={"samples": answers},
        )


def _rank_by_frequency(answers: list[Any]) -> list[Any]:
    """Most-agreed-upon first. Falls back to insertion order for unhashables."""
    try:
        counts = Counter(_freeze(a) for a in answers)
    except TypeError:
        return answers
    seen: dict[Any, Any] = {}
    for a in answers:
        seen.setdefault(_freeze(a), a)
    return [seen[k] for k, _ in counts.most_common()]


def _freeze(obj: Any) -> Any:
    if isinstance(obj, list):
        return tuple(_freeze(x) for x in obj)
    if isinstance(obj, dict):
        return tuple(sorted((k, _freeze(v)) for k, v in obj.items()))
    return obj
