"""What each stage hands back, and the `submit_*` tool generated from it."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, create_model

from sheldon.methods.stage import submit_tool


class PlanOut(BaseModel):
    situation: str = Field(default="", description="The problem and its environment, copied verbatim")
    deliverable: str = Field(default="", description="The specification of the final answer, copied verbatim")
    requirements: list[str] = Field(default_factory=list, description="What the answer must contain, one line each")


class RegionDraft(BaseModel):
    axis: str = Field(default="", description="The dimension this region splits along")
    name: str = Field(default="", description="Short unique name")
    description: str = Field(default="", description="What falls in this region")
    replaces_axis: str = Field(
        default="", description="Only for a new axis that subsumes an existing one: the axis it replaces"
    )


class MergeDraft(BaseModel):
    space: Literal["h", "o"] = Field(default="h", description="h: hypothesis regions; o: observation regions")
    members: list[str] = Field(default_factory=list, description="Two or more existing regions to fold into one")
    name: str = Field(default="", description="The merged region's name: new, or one of the members")
    axis: str = Field(default="", description="The axis it sits on")
    description: str = Field(default="", description="What the merged region covers")
    why: str = Field(default="", description="Why these belong together, or why they go nowhere apart")


class MergeOut(BaseModel):
    merges: list[MergeDraft] = Field(default_factory=list)


class HypothesisDraft(BaseModel):
    statement: str = Field(default="", description="The claim, stated so it can be tested")
    rationale: str = Field(default="", description="Why it could be true, and what would show it false")
    region: str = Field(default="", description="The hypothesis region it sits in")


class ExploreOut(BaseModel):
    hypothesis_regions: list[RegionDraft] = Field(default_factory=list)
    observation_regions: list[RegionDraft] = Field(default_factory=list)
    hypotheses: list[HypothesisDraft] = Field(default_factory=list)
    revive: list[str] = Field(default_factory=list, description="Ids of shelved hypotheses to bring back")


class SeenDraft(BaseModel):
    """What explore saw while looking: filed as a provisional observation,
    seen and not tested, so it carries no verdict."""

    content: str = Field(default="", description="What was seen, stated so another reader can check it")
    region: str = Field(default="", description="The observation region it belongs to")
    sources: list[str] = Field(default_factory=list, description="What it rests on: the command, query or file")


class ExploreOutSeeing(ExploreOut):
    """`explore_observations: true`: explore also files what it saw."""

    observations: list[SeenDraft] = Field(
        default_factory=list, description="What you saw while looking; provisional, not tested")


class SelectOut(BaseModel):
    chosen: list[str] = Field(default_factory=list, description="Hypothesis ids, most valuable first")
    reasoning: str = ""


class VerdictDraft(BaseModel):
    hypothesis: str = Field(default="", description="Hypothesis id")
    relation: Literal["supports", "refutes", "neutral"] = "neutral"
    why: str = ""


class ObservationDraft(BaseModel):
    content: str = Field(default="", description="What was found, checkable by another reader")
    region: str = Field(default="", description="The observation region it belongs to")
    sources: list[str] = Field(default_factory=list, description="Retrieval ids it rests on")
    verdicts: list[VerdictDraft] = Field(default_factory=list)


class LocalCore(BaseModel):
    """What one local-test iteration reports about one hypothesis, without its
    observations: `LocalOut` for one hypothesis, `LocalResult` per hypothesis
    in a batch."""

    file_path: str = Field(default="", description="Path of the artifact this iteration built, if any")
    statement: str = Field(
        default="",
        description="Only with a revision_basis: the revised claim, stated as a claim (what will happen), "
        "never as a summary of results. Else empty",
    )
    revision_basis: Literal["", "evidence", "approach"] = Field(
        default="",
        description="Why the claim is revised: 'evidence' you gathered contradicts it, or a small change "
        "of 'approach' (not a code fix) should help. Empty when the claim stands",
    )
    rationale: str = Field(default="", description="The evidence or the reasoning behind the revision; empty if none")
    predicts_improvement: bool = Field(
        default=False,
        description="True only if the revised claim predicts a better score than the best so far on this "
        "line. A finding that something does not help is an observation, not a revision",
    )
    notes: str = Field(default="", description="What you built or checked, and what it showed")


class LocalOut(LocalCore):
    observations: list[ObservationDraft] = Field(default_factory=list)
    done: bool = Field(default=False, description="True when another iteration would not add anything")


class LocalResult(LocalCore):
    hypothesis: str = Field(default="", description="Id of the hypothesis this result is for")
    done: bool = Field(default=False, description="True when another iteration on this hypothesis would not add anything")


class LocalBatchOut(BaseModel):
    """One iteration over several hypotheses at once: a result per hypothesis,
    and observations shared between them, each judged against every
    hypothesis it bears on."""

    results: list[LocalResult] = Field(default_factory=list)
    observations: list[ObservationDraft] = Field(default_factory=list)


class EvidenceOut(BaseModel):
    observations: list[ObservationDraft] = Field(default_factory=list)
    summary: str = ""


class ReviseOp(BaseModel):
    hypothesis: str = Field(default="", description="Hypothesis id")
    op: Literal["keep", "repair", "refine", "shelve"] = "keep"
    statement: str = Field(default="", description="refine only: the updated claim")
    rationale: str = Field(default="", description="Why, citing observation ids")


class ReviseOut(BaseModel):
    ops: list[ReviseOp] = Field(default_factory=list)


class PartDraft(BaseModel):
    statement: str = Field(default="", description="One part of the claim, stated as a claim of its own")
    refuted: bool = Field(default=False, description="True if the evidence refutes this part")
    why: str = Field(default="", description="The evidence on this part, citing observation ids")


class ReviseOpSplit(ReviseOp):
    """`exploit_split: true`: a claim that joins several can be split, so
    evidence against one part does not take the others with it."""

    op: Literal["keep", "repair", "refine", "shelve", "split"] = "keep"
    parts: list[PartDraft] = Field(
        default_factory=list, description="split only: the claim's parts, one claim each")


class ReviseOutSplit(BaseModel):
    ops: list[ReviseOpSplit] = Field(default_factory=list)


class FinalOut(BaseModel):
    answer: str = Field(default="", description="The final answer in exactly the requested format")
    file_path: str = Field(default="", description="If the answer is an artifact on disk, its path")
    confidence: float = 0.5


class FinalContendersOut(BaseModel):
    """`finalize: contenders`: the answer, the reason behind it, and the confidence."""

    answer: str = Field(default="", description="The final answer in exactly the requested format")
    reason: str = Field(default="", description="The robust tests (by id) that support the answer and what each "
                        "showed, then any further reasoning, including why this candidate over the next most likely "
                        "ones. Several lines are fine")
    confidence: float = Field(default=0.5, description="From 0 to 1")
    file_path: str = Field(default="", description="If the answer is an artifact on disk, its path")


# -- `observation_regions: false`: the same stages with no observation space. The
# tool names stay, so a fixture that answers by tool name still answers.


class ExploreOutNoObs(BaseModel):
    hypothesis_regions: list[RegionDraft] = Field(default_factory=list)
    hypotheses: list[HypothesisDraft] = Field(default_factory=list)
    revive: list[str] = Field(default_factory=list, description="Ids of shelved hypotheses to bring back")


class SeenDraftNoRegion(BaseModel):
    content: str = Field(default="", description="What was seen, stated so another reader can check it")
    sources: list[str] = Field(default_factory=list, description="What it rests on: the command, query or file")


class ExploreOutNoObsSeeing(ExploreOutNoObs):
    observations: list[SeenDraftNoRegion] = Field(
        default_factory=list, description="What you saw while looking; provisional, not tested")


class ObservationDraftNoRegion(BaseModel):
    content: str = Field(default="", description="What was found, checkable by another reader")
    sources: list[str] = Field(default_factory=list, description="Retrieval ids it rests on")
    verdicts: list[VerdictDraft] = Field(default_factory=list)


class LocalOutNoRegion(LocalOut):
    observations: list[ObservationDraftNoRegion] = Field(default_factory=list)


class LocalBatchOutNoRegion(LocalBatchOut):
    observations: list[ObservationDraftNoRegion] = Field(default_factory=list)


class EvidenceOutNoRegion(EvidenceOut):
    observations: list[ObservationDraftNoRegion] = Field(default_factory=list)


SUBMIT_MERGES = submit_tool("submit_merges", "Submit the region merges. Call once, at the end.", MergeOut)
SUBMIT_EXPLORATION = submit_tool("submit_exploration", "Submit regions and hypotheses. Call once, at the end.", ExploreOut)
SUBMIT_SELECTION = submit_tool("submit_selection", "Submit the hypotheses to test this round.", SelectOut)
SUBMIT_LOCAL = submit_tool("submit_local", "Submit this iteration's artifact and findings. Call once, at the end.", LocalOut)
SUBMIT_EVIDENCE = submit_tool("submit_evidence", "Submit the observations gathered. Call once, at the end.", EvidenceOut)
SUBMIT_REVISION = submit_tool("submit_revision", "Submit one decision per hypothesis. Call once, at the end.", ReviseOut)
SUBMIT_FINAL = submit_tool("submit_final", "Submit the final answer. Call once, at the end.", FinalOut)

SUBMIT_EXPLORATION_NO_OBS = submit_tool(
    "submit_exploration", "Submit regions and hypotheses. Call once, at the end.", ExploreOutNoObs
)
SUBMIT_LOCAL_NO_REGION = submit_tool(
    "submit_local", "Submit this iteration's artifact and findings. Call once, at the end.", LocalOutNoRegion
)
SUBMIT_LOCAL_BATCH = submit_tool(
    "submit_local_batch", "Submit this iteration's result for every hypothesis and the observations. Call once, at the end.",
    LocalBatchOut,
)
SUBMIT_LOCAL_BATCH_NO_REGION = submit_tool(
    "submit_local_batch", "Submit this iteration's result for every hypothesis and the observations. Call once, at the end.",
    LocalBatchOutNoRegion,
)
SUBMIT_EVIDENCE_NO_REGION = submit_tool(
    "submit_evidence", "Submit the observations gathered. Call once, at the end.", EvidenceOutNoRegion
)


_EXPLORE = "Submit regions and hypotheses. Call once, at the end."
SUBMIT_EXPLORATION_SEEING = submit_tool("submit_exploration", _EXPLORE, ExploreOutSeeing)
SUBMIT_EXPLORATION_NO_OBS_SEEING = submit_tool("submit_exploration", _EXPLORE, ExploreOutNoObsSeeing)
SUBMIT_REVISION_SPLIT = submit_tool(
    "submit_revision", "Submit one decision per hypothesis. Call once, at the end.", ReviseOutSplit)


class HypothesisDraftNoRegion(BaseModel):
    statement: str = Field(default="", description="The claim, stated so it can be tested")
    rationale: str = Field(default="", description="Why it could be true, and what would show it false")


def _explore_without_hypothesis_regions(o_space: bool, seeing: bool) -> type[BaseModel]:
    """Explore's answer under `hypothesis_regions: false`: no hypothesis map,
    and hypotheses with no region. The observation map and what explore saw
    are as the other two switches leave them."""
    fields: dict[str, Any] = {}
    if o_space:
        fields["observation_regions"] = (list[RegionDraft], Field(default_factory=list))
    fields["hypotheses"] = (list[HypothesisDraftNoRegion], Field(default_factory=list))
    fields["revive"] = (list[str], Field(default_factory=list, description="Ids of shelved hypotheses to bring back"))
    if seeing:
        fields["observations"] = (
            list[SeenDraft if o_space else SeenDraftNoRegion],
            Field(default_factory=list, description="What you saw while looking; provisional, not tested"))
    name = "ExploreOutNoHypothesisRegions" + ("" if o_space else "NoObs") + ("Seeing" if seeing else "")
    return create_model(name, __base__=BaseModel, **fields)


#: (observation regions on, explore files what it saw) -> (answer shape, submit tool)
EXPLORE_NO_HYPOTHESIS_REGIONS: dict[tuple[bool, bool], tuple[type[BaseModel], dict[str, Any]]] = {}
for _o in (True, False):
    for _seeing in (False, True):
        _model = _explore_without_hypothesis_regions(_o, _seeing)
        EXPLORE_NO_HYPOTHESIS_REGIONS[(_o, _seeing)] = (_model, submit_tool("submit_exploration", _EXPLORE, _model))


def explore_schema(o_space: bool, seeing: bool = False, h_space: bool = True) -> tuple[type[BaseModel], dict[str, Any]]:
    """`seeing` (`explore_observations`) adds the observations explore files;
    `h_space` off (`hypothesis_regions: false`) drops the hypothesis map."""
    if not h_space:
        return EXPLORE_NO_HYPOTHESIS_REGIONS[(o_space, seeing)]
    if seeing:
        return ((ExploreOutSeeing, SUBMIT_EXPLORATION_SEEING) if o_space
                else (ExploreOutNoObsSeeing, SUBMIT_EXPLORATION_NO_OBS_SEEING))
    return (ExploreOut, SUBMIT_EXPLORATION) if o_space else (ExploreOutNoObs, SUBMIT_EXPLORATION_NO_OBS)


def revise_schema(split: bool = False) -> tuple[type[BaseModel], dict[str, Any]]:
    """`split` (`exploit_split`) adds the `split` decision and its parts."""
    return (ReviseOutSplit, SUBMIT_REVISION_SPLIT) if split else (ReviseOut, SUBMIT_REVISION)


def local_schema(o_space: bool) -> tuple[type[BaseModel], dict[str, Any]]:
    return (LocalOut, SUBMIT_LOCAL) if o_space else (LocalOutNoRegion, SUBMIT_LOCAL_NO_REGION)


def local_batch_schema(o_space: bool) -> tuple[type[BaseModel], dict[str, Any]]:
    return (LocalBatchOut, SUBMIT_LOCAL_BATCH) if o_space else (LocalBatchOutNoRegion, SUBMIT_LOCAL_BATCH_NO_REGION)


def evidence_schema(o_space: bool) -> tuple[type[BaseModel], dict[str, Any]]:
    return (EvidenceOut, SUBMIT_EVIDENCE) if o_space else (EvidenceOutNoRegion, SUBMIT_EVIDENCE_NO_REGION)


#: every submit tool and its schema, for fixtures that answer by tool name
SUBMIT_SCHEMAS = {
    "submit_merges": MergeOut,
    "submit_exploration": ExploreOut,
    "submit_selection": SelectOut,
    "submit_local": LocalOut,
    "submit_local_batch": LocalBatchOut,
    "submit_evidence": EvidenceOut,
    "submit_revision": ReviseOut,
    "submit_final": FinalOut,
}


# -- `contenders: true` ---------------------------------------------------------------


class GroupDraft(BaseModel):
    name: str = Field(default="", description="A short name for the group")
    answers: str = Field(default="", description="The blank in the answer this group fills")
    items: list[str] = Field(default_factory=list,
                             description="Template only: the items that each get a group of their own")
    values: list[str] = Field(default_factory=list,
                              description="Template only: the values every item's group holds")


class PieceDraft(BaseModel):
    group: str = Field(default="", description="The name of the group it belongs to")
    statement: str = Field(default="", description="One short, self-contained statement of this piece as the answer")
    value: str = Field(default="", description="The one value it names")
    form: Literal["value", "position", "method", "range"] = Field(
        default="value", description="value, position (found in the data), method (a value with the method that "
        "produces it), or range")
    precise: bool = Field(default=False,
                          description="Ranges only: true if the range is already as fine as the question asks")
    narrows: str = Field(default="", description="Later rounds: the id of the range this piece narrows")
    why: str = Field(default="", description="Later rounds: the id of the observation that raised it")


#: `contender_sets`: the piece fields that also offer a set (`with_sets`). Off, the list step's schema is the
#: one configs 61-62b ran with (tests/test_frozen_pipelines.py).
_SET_FIELDS: dict[str, Any] = {
    "form": (Literal["value", "position", "method", "range", "set"], Field(
        default="value", description="value, position (found in the data), method (a value with the method that "
        "produces it), range, or set (a rule computed on the data that keeps many candidates at once)")),
    "narrows": (str, Field(default="", description="Later rounds: the id of the range or set this piece narrows")),
}
_WITH_SETS: dict[type, tuple[type, dict[str, Any]]] = {}


def with_sets(schema: type[BaseModel]) -> tuple[type[BaseModel], dict[str, Any]]:
    """`contender_sets`: the list step's form `schema` with pieces that may be sets, and its submit tool. The
    models keep their names, so the tool schema is the one the switch was built with."""
    if schema not in _WITH_SETS:
        piece = schema.model_fields["pieces"].annotation.__args__[0]
        piece_set = create_model(piece.__name__, __base__=piece, **_SET_FIELDS)
        out = create_model(schema.__name__, __base__=schema,
                           pieces=(list[piece_set], Field(default_factory=list)))
        tool = submit_tool("submit_contenders", "Submit the groups and pieces. Call once, at the end.", out)
        _WITH_SETS[schema] = (out, tool)
    return _WITH_SETS[schema]


class ContendersOut(BaseModel):
    groups: list[GroupDraft] = Field(default_factory=list)
    pieces: list[PieceDraft] = Field(default_factory=list)


class ExpectDraft(BaseModel):
    piece: str = Field(default="", description="The piece's id")
    expects: Literal["true", "false", "–"] = "–"


class ClaimDraft(BaseModel):
    statement: str = Field(default="", description="One atomic claim: a short, self-contained sentence that "
                           "conveys one piece of information")
    test: str = Field(default="", description="The one check that settles it: the command or measurement to run "
                      "on the data")
    true_if: str = Field(default="", description="The result of that test that makes the claim true")
    false_if: str = Field(default="", description="The result of that test that makes the claim false")
    expects: list[ExpectDraft] = Field(default_factory=list)


class ClaimsOut(BaseModel):
    claims: list[ClaimDraft] = Field(default_factory=list)


class ClaimResultOut(BaseModel):
    outcome: Literal["true", "false", "unclear"] = "unclear"
    finding: str = Field(default="", description="What the commands printed, with the numbers")
    sources: list[str] = Field(default_factory=list, description="Retrieval ids it rests on")
    observations: list[ObservationDraft] = Field(default_factory=list)


class PieceDraftKind(PieceDraft):
    kind: str = Field(default="", description="The kind of answer this is: a short label for the family, class or "
                      "mechanism it belongs to. Pieces of the same kind share the label.")


class ContendersOutKind(ContendersOut):
    pieces: list[PieceDraftKind] = Field(default_factory=list)


_BRING_BACK = ("`contender_widen: bayes`, a reopened group: ids of removed pieces to bring back, if the tests run "
               "leave them open")


class ContendersOutBack(ContendersOut):
    bring_back: list[str] = Field(default_factory=list, description=_BRING_BACK)


class ContendersOutKindBack(ContendersOutKind):
    bring_back: list[str] = Field(default_factory=list, description=_BRING_BACK)


GRADES = ("strong true", "lean true", "–", "lean false", "strong false")


class ExpectDraftGraded(BaseModel):
    piece: str = Field(default="", description="The piece's id")
    expects: Literal["strong true", "lean true", "–", "lean false", "strong false"] = "–"


class ClaimDraftGraded(ClaimDraft):
    expects: list[ExpectDraftGraded] = Field(default_factory=list)


class ClaimsOutGraded(BaseModel):
    claims: list[ClaimDraftGraded] = Field(default_factory=list)


class RuleDraft(BaseModel):
    when: str = Field(default="", description="A condition on the test's answer alone, e.g. a range, a "
                      "threshold or a category; it does not name any piece")
    rule_out: list[str] = Field(default_factory=list, description="Ids of the pieces this answer removes: if one "
                                "of them were the answer, this answer would surprise you")
    weaken: list[str] = Field(default_factory=list, description="Ids of the pieces this answer counts against "
                              "without ruling them out: the answer is unusual for them but would not surprise you")
    then: str = Field(default="", description="Optional: what to test next if this answer comes out")


class AtomicTestDraft(BaseModel):
    question: str = Field(default="", description="One question about the data with one answer, of a kind this "
                          "run allows (yes/no, a named outcome, a single number or a name)")
    method: str = Field(default="", description="The command or measurement that answers it")
    answer: Literal["name", "number", "category", "yes/no"] = "number"
    names_candidate: str = Field(default="", description="Only for a test whose answer names which piece fills a "
                                 "group: that group's name. Its rules are then written for you; leave `rules` empty")
    grade: Literal["strong", "lean"] = Field(default="strong", description="Only with names_candidate: strong if "
                                             "the answer settles the group, lean if it only points to the piece")
    rules: list[RuleDraft] = Field(default_factory=list)


class AtomicTestsOut(BaseModel):
    tests: list[AtomicTestDraft] = Field(default_factory=list)


class AtomicTestNetDraft(AtomicTestDraft):
    """`net_strikes`: a test also names its measurement, so tests of one quantity count once."""
    measures: str = Field(default="", description="The quantity the method computes, in a few words, without its "
                          "filters, cut-offs, normalisation or thresholds")


class AtomicTestsNetOut(BaseModel):
    tests: list[AtomicTestNetDraft] = Field(default_factory=list)


class AtomicTestLinkedDraft(AtomicTestNetDraft):
    """`test_links` / `presence_gate`: a test also says how its rules tie the answer to the pieces, and which
    items it checks the presence of."""
    link: Literal["computed", "expected", "method"] = Field(
        default="expected", description="computed: the test computes the quantity the named pieces state, the way "
        "they state it; expected: the rules rest on what is usual in the field, not on what the pieces state; "
        "method: the test computes the answer by another method or reading than the pieces state")
    presence_items: list[str] = Field(default_factory=list, description="Only for a test about whether things are "
                                      "present, absent or how often they occur: the names of those things, as "
                                      "the data would spell them")


class AtomicTestsLinkedOut(BaseModel):
    tests: list[AtomicTestLinkedDraft] = Field(default_factory=list)


class AtomicTestScoredDraft(AtomicTestLinkedDraft):
    """`score_tests`: a test may instead compute one score for every live piece of a group."""
    scores_group: str = Field(default="", description="Only for a score test: the group whose live pieces the "
                              "method scores, one number each; leave rules empty")
    better: Literal["higher", "lower", ""] = Field(default="", description="Only for a score test: whether a "
                                                   "higher or a lower score fits the question better")


class AtomicTestsScoredOut(BaseModel):
    tests: list[AtomicTestScoredDraft] = Field(default_factory=list)


class PieceFeatures(BaseModel):
    piece: str = Field(default="", description="The piece's id (h1, h2, ...)")
    features: list[str] = Field(default_factory=list, description="The things in the data that this piece "
                                "predicts, spelled as the data would spell them")


class AtomicTestMarkedDraft(AtomicTestScoredDraft):
    """`score_markers`: a score test may list, for each live piece, the features that piece predicts."""
    markers: list[PieceFeatures] = Field(default_factory=list, description="Only for a feature score test: for "
                                         "every live piece of the group, the features it predicts; the score is "
                                         "the share of them the data show")


class AtomicTestsMarkedOut(BaseModel):
    tests: list[AtomicTestMarkedDraft] = Field(default_factory=list)



class AtomicResultOut(BaseModel):
    answer: str = Field(default="", description="The answer the commands gave: yes/no, the named outcome, the "
                        "number or the name, with the printed value")
    rule: str = Field(default="unclear", description="The id of the rule whose condition the answer meets (r1, "
                      "r2, ...); none if it meets no condition; unclear if what you ran does not answer the question")
    finding: str = Field(default="", description="What the commands printed, with the numbers")
    sources: list[str] = Field(default_factory=list, description="Retrieval ids it rests on")
    observations: list[ObservationDraft] = Field(default_factory=list)

class PieceScore(BaseModel):
    candidate: str = Field(default="", description="The piece's id as listed (h1, h2, ...)")
    score: float = Field(default=0.0, description="The score the commands printed for it")


class RankedName(BaseModel):
    name: str = Field(default="", description="The item as the data or the reference spells it")
    value: float = Field(default=0.0, description="The method's value for it, as printed")


class AtomicNameResultOut(AtomicResultOut):
    ranking: list[RankedName] = Field(default_factory=list, description="The method's top items, best first, at "
                                      "most 10, each with its printed value; the answer is the first")


class AtomicScoreResultOut(AtomicResultOut):
    scores: list[PieceScore] = Field(default_factory=list, description="One entry per listed piece the commands "
                                     "scored")


class AtomicItemScoreResultOut(AtomicResultOut):
    """`score_templates`: the scores of every listed value for every listed item, as one table."""
    score_table: str = Field(default="", description="The scores as a tab-separated table: a header line with "
                             "the word item and then the values as listed, then one line per item with the item as "
                             "listed and its score for each value, as printed; leave a cell empty where the method "
                             "gives no score")


class PieceScoreRows(PieceScore):
    rows: int = Field(default=-1, description="How many data rows or records the piece's score rests on, as the "
                      "commands printed; 0 when the commands found no data for the piece")


class AtomicScoreRowsResultOut(AtomicResultOut):
    scores: list[PieceScoreRows] = Field(default_factory=list, description="One entry per listed piece, with the "
                                         "number of data rows its score rests on")


class RaterRule(BaseModel):
    rule: str = Field(default="", description="The rule's id (r1, r2, ...)")
    against: list[str] = Field(default_factory=list, description="Ids of the pieces this outcome counts against")


class RaterTest(BaseModel):
    test: str = Field(default="", description="The test's id (t1, t2, ...)")
    rules: list[RaterRule] = Field(default_factory=list)


class ExpectedRaterOut(BaseModel):
    tests: list[RaterTest] = Field(default_factory=list)


class DowngradeDraft(BaseModel):
    claim: str = Field(default="", description="The claim's id")
    piece: str = Field(default="", description="The piece's id")
    why: str = Field(default="", description="Why the piece could still be the answer if the test came out the other way")


class ExpectsCheckOut(BaseModel):
    downgrade: list[DowngradeDraft] = Field(default_factory=list)


SUBMIT_CONTENDERS = submit_tool("submit_contenders", "Submit the groups and pieces. Call once, at the end.",
                                ContendersOut)
SUBMIT_CLAIMS = submit_tool("submit_claims", "Submit the claims. Call once, at the end.", ClaimsOut)
SUBMIT_CONTENDERS_KIND = submit_tool("submit_contenders", "Submit the groups and pieces. Call once, at the end.",
                                     ContendersOutKind)
SUBMIT_CONTENDERS_BACK = submit_tool("submit_contenders", "Submit the groups and pieces. Call once, at the end.",
                                     ContendersOutBack)
SUBMIT_CONTENDERS_KIND_BACK = submit_tool("submit_contenders", "Submit the groups and pieces. Call once, at the end.",
                                          ContendersOutKindBack)
SUBMIT_CLAIMS_GRADED = submit_tool("submit_claims", "Submit the claims. Call once, at the end.", ClaimsOutGraded)
SUBMIT_EXPECTED_RATER = submit_tool("submit_expected_rater", "Submit, per test and rule, the pieces each outcome "
                                    "counts against. Call once, at the end.", ExpectedRaterOut)
SUBMIT_EXPECTS_CHECK = submit_tool("submit_expects_check", "Submit the expectations to downgrade. Call once, at the end.",
                                   ExpectsCheckOut)
SUBMIT_CLAIM_RESULT = submit_tool("submit_claim_result", "Submit what the test showed. Call once, at the end.",
                                  ClaimResultOut)
SUBMIT_TESTS = submit_tool("submit_tests", "Submit the atomic tests. Call once, at the end.", AtomicTestsOut)
SUBMIT_TESTS_NET = submit_tool("submit_tests", "Submit the atomic tests. Call once, at the end.", AtomicTestsNetOut)
SUBMIT_TESTS_LINKED = submit_tool("submit_tests", "Submit the atomic tests. Call once, at the end.",
                                  AtomicTestsLinkedOut)
SUBMIT_TESTS_SCORED = submit_tool("submit_tests", "Submit the atomic tests. Call once, at the end.",
                                  AtomicTestsScoredOut)
SUBMIT_TESTS_MARKED = submit_tool("submit_tests", "Submit the atomic tests. Call once, at the end.",
                                  AtomicTestsMarkedOut)
class JudgedRule(BaseModel):
    id: str = Field(default="", description="The rule's id (r1, r2, ...), unchanged")
    rule_out: list[str] = Field(default_factory=list, description="Ids of the candidates this answer rules out")
    weaken: list[str] = Field(default_factory=list, description="Ids of the candidates this answer counts against")


_QUOTE = ("Words copied exactly from this test's check notes, check results or printed finding that give the "
          "reason for the change; empty if nothing changes")


class RuleJudgeRewrite(BaseModel):
    test: str = Field(default="", description="The test's id (t1, t2, ...)")
    rules: list[JudgedRule] = Field(default_factory=list, description="Every rule of the test, by id, with what "
                                    "each answer really implies; copy a rule unchanged where it is right")
    quote: str = Field(default="", description=_QUOTE)
    because: str = Field(default="", description="Why the rules change, in one sentence; empty if nothing changes")


class RuleJudgeRewriteOut(BaseModel):
    tests: list[RuleJudgeRewrite] = Field(default_factory=list)


class RuleJudgeDials(BaseModel):
    test: str = Field(default="", description="The test's id (t1, t2, ...)")
    for_side: Literal["full", "half", "none"] = Field(
        default="full", description="How much the answer counts for the candidates it favours")
    against_side: Literal["full", "half", "none"] = Field(
        default="full", description="How much the answer counts against the candidates it weakens or rules out")
    quote: str = Field(default="", description=_QUOTE)
    because: str = Field(default="", description="Why a side counts less, in one sentence; empty if both are full")


class RuleJudgeDialsOut(BaseModel):
    tests: list[RuleJudgeDials] = Field(default_factory=list)


_JUDGE_REASONING = ("A few sentences: what this answer, as checked, implies for the candidates, and why you kept or "
                    "changed the rules")


class RuleJudgeRewriteR(RuleJudgeRewrite):
    reasoning: str = Field(default="", description=_JUDGE_REASONING)


class RuleJudgeRewriteOutR(BaseModel):
    tests: list[RuleJudgeRewriteR] = Field(default_factory=list)


class RuleJudgeDialsR(RuleJudgeDials):
    reasoning: str = Field(default="", description=_JUDGE_REASONING)


class RuleJudgeDialsOutR(BaseModel):
    tests: list[RuleJudgeDialsR] = Field(default_factory=list)


class RowEntry(BaseModel):
    candidate: str = Field(default="", description="The candidate's id (h1, h2, ...)")
    weight: float = Field(default=1.0, description="1 = leave its odds as they are; 0.7 = push them down; 0.05 = push "
                          "them down severely")


class RuleJudgeRow(BaseModel):
    test: str = Field(default="", description="The test's id (t1, t2, ...)")
    verdict: Literal["keep", "edit"] = Field(default="keep", description="keep: the row stands; edit: the numbers in "
                                             "`row` replace it")
    row: list[RowEntry] = Field(default_factory=list, description="edit only: the candidates whose number is not 1, "
                                "each with its number; every candidate not listed gets 1. All 1 (an empty list) = the "
                                "test counts for nothing")
    quote: str = Field(default="", description=_QUOTE)
    because: str = Field(default="", description="Why the row changes, in one sentence; empty if you keep it")
    reasoning: str = Field(default="", description=_JUDGE_REASONING)


class RuleJudgeRowOut(BaseModel):
    tests: list[RuleJudgeRow] = Field(default_factory=list)


class RuleJudgeRowCapped(RuleJudgeRow):
    """`judge_cap`: unlisted candidates keep their number, and neutral is its own verdict."""

    verdict: Literal["keep", "edit", "neutral"] = Field(
        default="keep", description="keep: the row stands; edit: the numbers in `row` replace those candidates' "
        "numbers; neutral: every candidate 1, the test counts for nothing")
    row: list[RowEntry] = Field(default_factory=list, description="edit only: each candidate whose number you change, "
                                "with its new number; every candidate not listed keeps its number")


class RuleJudgeRowCappedOut(BaseModel):
    tests: list[RuleJudgeRowCapped] = Field(default_factory=list)


SUBMIT_RULE_JUDGE_ROW_CAPPED = submit_tool("submit_rule_judgement", "Submit your verdict on every test's row. "
                                           "Call once.", RuleJudgeRowCappedOut)


SUBMIT_RULE_JUDGE_ROW = submit_tool("submit_rule_judgement", "Submit your verdict on every test's row. Call once.",
                                    RuleJudgeRowOut)
SUBMIT_RULE_JUDGE_REWRITE_R = submit_tool("submit_rule_judgement", "Submit the judged rules for every test. Call "
                                          "once.", RuleJudgeRewriteOutR)
SUBMIT_RULE_JUDGE_DIALS_R = submit_tool("submit_rule_judgement", "Submit how much each test counts. Call once.",
                                        RuleJudgeDialsOutR)
SUBMIT_RULE_JUDGE_REWRITE = submit_tool("submit_rule_judgement", "Submit the judged rules for every test. Call once.",
                                        RuleJudgeRewriteOut)
SUBMIT_RULE_JUDGE_DIALS = submit_tool("submit_rule_judgement", "Submit how much each test counts. Call once.",
                                      RuleJudgeDialsOut)
SUBMIT_FINAL_CONTENDERS = submit_tool("submit_final", "Submit the final answer, its reason and your confidence. "
                                      "Call once.", FinalContendersOut)
SETUP_DESCRIPTION = ("What you set up in the workspace that a later test on the same data can reuse: each file you "
                     "saved (its path and what it holds), the source or command that worked to get a reference, an "
                     "annotation or a tool, and each setup step that did not work and why. No scores and no results "
                     "about the question; empty if you set up nothing.")


def with_setup(model: type[BaseModel]) -> type[BaseModel]:
    """`runner_setup_notes`: the runner form `model` with a `setup` field for what later runners can reuse."""
    return create_model(f"{model.__name__}Setup", __base__=model,
                        setup=(str, Field(default="", description=SETUP_DESCRIPTION)))


class RunnerSetupOut(BaseModel):
    """`runner_setup_call`: the shared setup made before a round's test runners."""
    setup: str = Field(default="", description=SETUP_DESCRIPTION)
    sources: list[str] = Field(default_factory=list, description="Retrieval ids of the setup commands")


SUBMIT_RUNNER_SETUP = submit_tool("submit_setup", "Submit what you set up. Call once, at the end.", RunnerSetupOut)


class DataGuideOut(BaseModel):
    """`data_guide`: the guide to the task's data, written before the first list."""
    summary: str = Field(default="", description="The guide's main points in a few lines: the files, how they "
                         "relate, and which lookups were saved where")
    files: list[str] = Field(default_factory=list, description="Every file you saved, by path")
    sources: list[str] = Field(default_factory=list, description="Retrieval ids of the commands that built the guide")


SUBMIT_DATA_GUIDE = submit_tool("submit_guide", "Submit the guide's summary. Call once, at the end.", DataGuideOut)
SUBMIT_TEST_RESULT = submit_tool("submit_test_result", "Submit the test's answer. Call once, at the end.",
                                 AtomicResultOut)
SUBMIT_TEST_NAME = submit_tool("submit_test_result", "Submit the test's answer and the top of its ranking. Call "
                               "once, at the end.", AtomicNameResultOut)
SUBMIT_TEST_SCORES = submit_tool("submit_test_result", "Submit the test's scores. Call once, at the end.",
                                 AtomicScoreResultOut)
SUBMIT_TEST_SCORE_ROWS = submit_tool("submit_test_result", "Submit the test's scores. Call once, at the end.",
                                     AtomicScoreRowsResultOut)
SUBMIT_TEST_ITEM_SCORES = submit_tool("submit_test_result", "Submit the test's item scores. Call once, at the end.",
                                      AtomicItemScoreResultOut)


# -- `free_tests`: multiple-choice tests, all run, the judge sets the row --------------------------------

class FreeTestDraft(BaseModel):
    question: str = Field(default="", description="One question the data can answer")
    method: str = Field(default="", description="How to answer it: commands on the data, a reading of the data "
                        "with what is known in the field, or both")
    options: list[str] = Field(default_factory=list, description="Two to six short answer options that do not "
                               "overlap, about what the data show; none of the above is added for you")
    measures: str = Field(default="", description="What the test looks at, in a few words")


class FreeTestsOut(BaseModel):
    tests: list[FreeTestDraft] = Field(default_factory=list)


SUBMIT_TESTS_FREE = submit_tool("submit_tests", "Submit the tests. Call once, at the end.", FreeTestsOut)


class FreeResultOut(AtomicResultOut):
    answer: str = Field(default="", description="The option your answer fits and, in one or two sentences, why; "
                        "for none, what you found instead")
    rule: str = Field(default="unclear", description="The letter of the option your answer fits (a, b, ...); none "
                      "if no option fits; unclear if what you ran does not answer the question")


SUBMIT_TEST_RESULT_FREE = submit_tool("submit_test_result", "Submit the test's answer. Call once, at the end.",
                                      FreeResultOut)


class RowEntryFree(RowEntry):
    weight: float = Field(default=1.0, description="1 = the result fits it as well as any candidate; 0.7 = it fits "
                          "it less well than others; 0.3 = it would surprise you if it were the answer")


class RuleJudgeRowFree(RuleJudgeRow):
    verdict: Literal["keep", "edit"] = Field(default="edit", description="edit: `row` holds the numbers; keep: the "
                                             "test changes nothing")
    row: list[RowEntryFree] = Field(default_factory=list, description="Every candidate whose number is not 1, each "
                                    "with its number; every candidate not listed gets 1. Empty = the test changes "
                                    "nothing")
    because: str = Field(default="", description="Why, in one sentence")


class RuleJudgeRowFreeOut(BaseModel):
    tests: list[RuleJudgeRowFree] = Field(default_factory=list)


SUBMIT_RULE_JUDGE_ROW_FREE = submit_tool("submit_rule_judgement", "Submit a row for every test. Call once.",
                                         RuleJudgeRowFreeOut)


# -- `list_explore` (config 76a): the first list is built from analysis -------------------------------

class MethodDraft(BaseModel):
    method: str = Field(default="", description="One reasonable method: the tool, settings, definition or reading "
                        "of the question it uses")
    answer: str = Field(default="", description="The answer this method gave, with the numbers the commands printed")


_WITH_METHODS: dict[type, tuple[type, dict[str, Any]]] = {}


def with_methods(schema: type[BaseModel]) -> tuple[type[BaseModel], dict[str, Any]]:
    """`list_explore`: the list step's form `schema` with the methods the list step tried, and its submit tool."""
    if schema not in _WITH_METHODS:
        out = create_model(schema.__name__ + "Explore", __base__=schema,
                           methods=(list[MethodDraft], Field(default_factory=list, description=(
                               "Every method you used to answer the question, each with the answer it gave"))))
        tool = submit_tool("submit_contenders", "Submit the methods, groups and pieces. Call once, at the end.", out)
        _WITH_METHODS[schema] = (out, tool)
    return _WITH_METHODS[schema]


# -- `judge_add` (config 76b): the judge may add a candidate ---------------------------------------------

class JudgeAdd(BaseModel):
    group: str = Field(default="", description="The blank the value answers")
    value: str = Field(default="", description="The value to add, one value")
    chance: float = Field(default=0.1, description="How likely it is the answer: 0.1 possible, 0.3 likely, "
                          "0.6 very likely")
    quote: str = Field(default="", description="The words of a test's answer, finding or check it rests on, copied "
                       "exactly")
    because: str = Field(default="", description="Why, in one sentence")


class RuleJudgeRowFreeAddOut(RuleJudgeRowFreeOut):
    add: list[JudgeAdd] = Field(default_factory=list, description="Values the tests point to that no candidate "
                                "holds; empty when the candidates cover what the tests found")


SUBMIT_RULE_JUDGE_ROW_FREE_ADD = submit_tool("submit_rule_judgement", "Submit a row for every test, and any "
                                             "candidates to add. Call once.", RuleJudgeRowFreeAddOut)
