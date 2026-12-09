"""The run's state: hypotheses, observations, and the regions both sit in.

Deliberately small. A hypothesis is a claim, the
reason it was proposed, where it sits, and what testing it produced; an
observation is something another reader could check, with a verdict per
hypothesis it was gathered to tell apart. Nothing here calls a model.

A hypothesis is in one of three states:

    pending   waiting for a local test: new, refined, repaired or revived
    tested    tested locally, and live -- kept rounds carry it without retest
    shelved   set aside; recoverable, never deleted

A refinement is a sibling with `parent` set, never an edit: the trace must show
every claim in the form it was actually tested.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Any

PENDING, TESTED, SHELVED = "pending", "tested", "shelved"
#: what a stage is shown in place of the shared list under `observations: attached`
ATTACHED_NOTE = "(each hypothesis lists its own evidence above; there is no shared list)"
RELATIONS = ("supports", "refutes", "neutral")


def _key(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()).strip()


@dataclass
class Region:
    axis: str
    name: str
    description: str = ""
    #: the regions this one was merged from, and the round it was made
    merged_from: list[str] = field(default_factory=list)
    round: int = 0


@dataclass
class Hypothesis:
    id: str
    statement: str
    rationale: str = ""
    region: str = ""
    born: int = 0
    parent: str = ""
    status: str = PENDING
    #: the last round anything happened to it: born, tested, shelved, revived
    touched: int = 0
    #: why it was shelved, or what revise asked a repair to fix
    reason: str = ""
    repair: str = ""
    #: the best artifact found by the local loop, and every score it measured
    artifact: str = ""
    scores: list[float] = field(default_factory=list)
    #: every number the objective reported for the best-scoring artifact: the
    #: combined score hides which parts of the task a claim wins on
    metrics: dict[str, float] = field(default_factory=dict)
    #: what the local loop reported, in its own words
    notes: str = ""
    #: `assumptions: true`: ids of the premises the claim rests on
    assumptions: list[str] = field(default_factory=list)
    #: `predictions: true`: ids of the downstream consequences it predicts
    predictions: list[str] = field(default_factory=list)
    #: `denoise: true`: the observations it was built from, [{observation, how}].
    #: They count as explained by it, not as support for it.
    built_from: list[dict[str, str]] = field(default_factory=list)
    #: `reject: true`: the robust findings that refute it. A rejected
    #: hypothesis is shelved with this mark; it is never revived.
    rejected: list[str] = field(default_factory=list)
    #: `prove_disprove: true`: ids of its tests (a prover and a disprover, or
    #: under `atomic: true` the one test that settles it), and the one thing an
    #: atomic claim is about
    tests: list[str] = field(default_factory=list)
    subject: str = ""
    #: `contenders: true`: a hypothesis is an answer piece -- its rival group
    #: (one blank in the answer), its form (value / position / method / range /
    #: none) and, for a range, whether it is already as fine as asked
    group: str = ""
    form: str = ""
    precise: bool = False
    #: `contender_kinds`: the family, class or mechanism the piece belongs to;
    #: `expect_grades`: the claims whose robust result went against a likely
    #: expectation of this piece (strikes; enough of them remove it)
    kind: str = ""
    strikes: list[str] = field(default_factory=list)
    #: `contender_soft`: the piece's log weight from robust results; it is dormant (shelved, revivable)
    #: while it is far enough under its group's leader
    log_weight: float = 0.0
    #: `net_strikes`: robust answers that kept this piece where another outcome of the same test
    #: would have counted against it (test id -> 1 if that outcome rules it out, 1/2 if it weakens
    #: it), and the measurements that already struck or supported it (key -> test id)
    support: dict[str, float] = field(default_factory=dict)
    measured: dict[str, str] = field(default_factory=dict)

    @property
    def best(self) -> float | None:
        return max(self.scores) if self.scores else None


@dataclass
class Observation:
    id: str
    content: str
    region: str = ""
    sources: list[str] = field(default_factory=list)
    round: int = 0
    origin: str = ""
    #: hypothesis id -> {"relation", "why"}
    verdicts: dict[str, dict[str, str]] = field(default_factory=dict)
    #: `assumptions: true`: the assumption ids this reading depends on
    rests_on: list[str] = field(default_factory=list)
    #: `denoise: true`: what an independent check made of it -- "" (not
    #: checked yet), robust, fragile, artifact or unconfirmed -- the strongest
    #: statement that survived, what it does not establish, and the commands
    #: of the check. Only a robust observation counts as evidence.
    tier: str = ""
    denoised: str = ""
    limits: str = ""
    checked_by: list[str] = field(default_factory=list)
    #: whether the check's numbers match the first report (yes / partly / no),
    #: and for a fragile one, the check that pulled against it ({check, result})
    matches_original: str = ""
    weak_point: dict[str, str] = field(default_factory=dict)
    #: the verdicts written against the raw reading, kept when a judge of the
    #: robust statement replaces them; and the hypotheses that judge has seen
    raw_verdicts: dict[str, dict[str, str]] = field(default_factory=dict)
    judged: list[str] = field(default_factory=list)


@dataclass
class Prediction:
    """A downstream consequence one hypothesis predicts (`predictions: true`).
    `status` is the latest check's; every check is kept in `checks`."""

    id: str
    text: str
    hypothesis: str = ""
    round: int = 0
    status: str = "unchecked"
    why: str = ""
    sources: list[str] = field(default_factory=list)
    checks: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class Test:
    """A test one hypothesis carries (`prove_disprove: true`): its prover, its
    disprover, or under `atomic: true` the one test that settles it. `status`
    is the latest result's; every result is kept in `checks`, and each was also
    filed as an observation (`observations`)."""

    id: str
    hypothesis: str
    kind: str
    text: str
    round: int = 0
    status: str = "not run"
    why: str = ""
    sources: list[str] = field(default_factory=list)
    checks: list[dict[str, Any]] = field(default_factory=list)
    observations: list[str] = field(default_factory=list)


@dataclass
class Claim:
    """An atomic claim that tells answer pieces apart (`contenders: true`): one
    test, the results that make it true and false, and what each live piece
    predicts the test will show (`expects`: piece id -> true / false / -)."""

    id: str
    text: str
    test: str
    true_if: str
    false_if: str
    expects: dict[str, str] = field(default_factory=dict)
    round: int = 0
    #: proposed, picked, then the test's outcome: true, false or unclear
    status: str = "proposed"
    observation: str = ""
    applied: bool = False
    score: float = 0


@dataclass
class AtomicTest:
    """One atomic test (`atomic_tests: true`): a question about the data with one answer (a name,
    number, share or count), the method that answers it, and decision rules on that answer. Each
    rule is {"id", "when", "rule_out": [piece ids], "weaken": [piece ids], "raise": [piece ids], "then",
    "match"}: when its condition holds, robust results remove the `rule_out` pieces and strike the `weaken`
    ones; `raise` (`rule_raise`, read with `.get`) lists the pieces the answer fits better than most others.
    A which-test (`blank` set) names one piece of that group; its rules are built by code, one per
    live piece (`match` = that piece) plus one for an answer not on the list."""

    id: str
    question: str
    method: str
    answer_type: str = "number"
    rules: list[dict[str, Any]] = field(default_factory=list)
    blank: str = ""
    grade: str = "strong"
    round: int = 0
    #: proposed, picked, dropped, then done (a rule fired or none did) or unclear
    status: str = "proposed"
    answer: str = ""
    fired: str = ""
    observation: str = ""
    applied: bool = False
    score: float = 0
    #: `net_strikes`: the quantity the method computes, without filters or thresholds
    measures: str = ""
    #: `contender_update: bayes`: the denoise check's reruns of the method ([{variant, value,
    #: rule}]), how many landed on the fired rule with a printed value, and the reliability code
    #: computed from them (-1: not yet checked; 0: the answer moves nothing)
    reruns: list[dict[str, Any]] = field(default_factory=list)
    agree: int = 0
    reliability: float = -1.0
    #: the denoise check's results for this answer ([{check, result}]), shown to the rule judge
    checks: list[dict[str, Any]] = field(default_factory=list)
    #: `rule_judge`: the verdict ({mode, applied, quote, because, ...}); under rewrite the judged
    #: rule table used in place of `rules`; under dials how much the answer counts for and against
    judge: dict[str, Any] = field(default_factory=dict)
    judged_rules: list[dict[str, Any]] = field(default_factory=list)
    dial_for: float = 1.0
    dial_against: float = 1.0
    #: `rule_judge: row`: the judge's edited row for the answer that came up (candidate id -> 1 / 0.7 /
    #: 0.05; an unlisted candidate is 1); empty when it kept the writer's row
    judged_row: dict[str, float] = field(default_factory=dict)
    #: `test_links`: how the rules tie the answer to the pieces: computed (the test computes the quantity the
    #: pieces state), expected (what is usual in the field), method (another reading of the question; counts
    #: for nothing); "" when the switch is off
    link: str = ""
    #: `expected_rater`: the writer's rules before a second rater's lists cut them to the entries both share
    writer_rules: list[dict[str, Any]] = field(default_factory=list)
    #: `presence_gate`: the items whose presence the test checks, and whether any of them occurs in the task's
    #: own data files (None: not checked; False: none occurs, so the answer counts for nothing)
    presence_items: list[str] = field(default_factory=list)
    in_data: bool | None = None
    #: `denoise_code_check`: the answer's numbers appear in what the test's own commands printed
    printed: bool | None = None
    #: `score_tests`: the group whose live pieces this test scores, whether a higher or a lower score fits
    #: better, the kept scores (piece id -> number) and the row code built from them
    score_group: str = ""
    better: str = ""
    scores: dict[str, float] = field(default_factory=dict)
    score_row: dict[str, float] = field(default_factory=dict)
    absent: list[str] = field(default_factory=list)
    #: `score_templates`: the item groups of the template this test scores (empty for a test of one group)
    score_items: list[str] = field(default_factory=list)
    #: `score_markers`: piece id -> the features that piece predicts; the score is the share the data show
    markers: dict[str, list[str]] = field(default_factory=dict)
    #: `test_log`: the runner's own report of what it found (set only under the switch)
    finding: str = ""


@dataclass
class Assumption:
    """A premise one or more hypotheses rest on (`assumptions: true`).
    `status` is the latest check's; every check is kept in `checks`."""

    id: str
    text: str
    round: int = 0
    status: str = "untested"
    why: str = ""
    sources: list[str] = field(default_factory=list)
    checks: list[dict[str, Any]] = field(default_factory=list)


class State:
    def __init__(self) -> None:
        self.hypotheses: dict[str, Hypothesis] = {}
        self.observations: dict[str, Observation] = {}
        #: region name -> Region; one namespace per space
        self.h_regions: dict[str, Region] = {}
        self.o_regions: dict[str, Region] = {}
        #: regions per space, or None for no cap; set by the stage from its param
        self.region_limit: int | None = None
        #: space -> {normalized retired name: the live region it merged into}
        self.aliases: dict[str, dict[str, str]] = {"h": {}, "o": {}}
        #: every add, merge and refusal, in order: the map's history
        self.region_log: list[dict[str, Any]] = []
        #: best score seen at the end of each round, for the stagnation rule
        self.best_by_round: list[float | None] = []
        self.obs_by_round: list[int] = []
        #: the task's starting program and what it scored, measured before round 1
        self.seed_path: str = ""
        self.seed_score: float | None = None
        #: `observation_memory: round`: when set, every stage is shown only the
        #: observations filed in this round, verdict counts are taken over
        #: those alone, and a hypothesis's analysis notes and set-aside reason
        #: show only in the round they were written. Everything is still
        #: recorded -- the snapshot and the traces keep it all.
        self.memory_round: int | None = None
        #: round -> ids of the hypotheses whose local test ended in it
        self.tested_by_round: dict[int, list[str]] = {}
        #: `observations: attached`: no shared list and no evidence map. Every
        #: observation is filed on exactly one hypothesis and shown only under
        #: it, content and sources only -- no id, region, verdict, reason or
        #: support/refute count reaches any stage, and the ranking does not use
        #: them. One judged
        #: against k hypotheses is filed as k copies. The verdict is still
        #: recorded (it is what files an observation on a hypothesis). Set by
        #: the method from its param, after any resume.
        self.attached: bool = False
        #: `observation_regions: false`: no observation space. Observations are
        #: filed without a region and no stage is shown a map of evidence.
        self.o_space: bool = True
        #: `hypothesis_regions: false`: hypotheses carry no region and there is
        #: no hypothesis map to keep, show or merge
        self.h_space: bool = True
        #: `assumptions: true`: the run's premises, by id, and the switch
        self.assumptions: dict[str, Assumption] = {}
        self.assume_on: bool = False
        self.predictions: dict[str, Prediction] = {}
        self.predict_on: bool = False
        #: `prove_disprove: true` / `atomic: true`: every hypothesis's tests
        self.tests: dict[str, Test] = {}
        self.tests_on: bool = False
        self.atomic_on: bool = False
        #: `contenders: true`: the claims, and the groups (name -> the blank it fills)
        self.claims: dict[str, Claim] = {}
        #: `atomic_tests: true`: the atomic tests, in place of the claims
        self.atests: dict[str, AtomicTest] = {}
        self.groups: dict[str, str] = {}
        #: template name -> its item groups, in the order the list step gave the items
        self.templates: dict[str, list[str]] = {}
        #: `runner_setup_notes` / `runner_setup_call`: what runners set up in the shared workspace (by, round, text)
        self.setup_notes: list[dict] = []
        self.contenders_on: bool = False
        #: `contender_widen`: group -> the round its list was last reopened
        self.reopened: dict[str, int] = {}
        #: groups a conflict asks to reopen next round
        self.reopen_now: set[str] = set()
        #: `final_check`: groups already reopened once because their last piece had no test in its favour
        self.final_reopened: set[str] = set()
        #: `contender_widen: bayes`: group -> the round its list restarted (only tests from that
        #: round on update its chances)
        self.restart: dict[str, int] = {}
        #: `contender_first_solve`: the answer of one direct solve made before the first list
        self.first_solve: str = ""
        #: `contender_analyses`: per multi-angle analysis, its leading answer and strongest rival
        self.analysis_candidates: list[dict[str, Any]] = []
        #: `contender_analyses`: each analysis's report (its last `REPORT_CHARS` characters)
        self.analysis_reports: list[str] = []
        #: `data_guide`: the guide written before the first list (summary, text, lookups, files, round)
        self.data_guide: dict = {}
        #: `denoise: true`: observations carry a tier and only robust ones count
        self.denoise_on: bool = False
        #: `reject: true`: exploit can reject a claim on the robust findings that refute it
        self.reject_on: bool = False

    def visible(self) -> list[Observation]:
        """The observations the stages may see: all of them, or this round's."""
        obs = self.observations.values()
        if self.memory_round is None:
            return list(obs)
        return [o for o in obs if o.round == self.memory_round]

    def _current(self, h: Hypothesis) -> bool:
        """Whether what was written about `h` belongs to the visible round."""
        return self.memory_round is None or h.touched == self.memory_round

    # -- regions ---------------------------------------------------------------

    def regions(self, space: str) -> dict[str, Region]:
        return self.h_regions if space == "h" else self.o_regions

    def full(self, space: str) -> bool:
        return self.region_limit is not None and len(self.regions(space)) >= self.region_limit

    def add_region(self, space: str, axis: str, name: str, description: str = "",
                   round_i: int = 0) -> str:
        """Add a region. Returns `added`, `folded` (one of that name exists --
        the name is the identity, a near-duplicate folds), `full` (the map is
        at `region_limit`; only a merge makes room), or `empty`."""
        if not name.strip():
            return "empty"
        if self.resolve_region(space, name) in self.regions(space):
            return "folded"
        if self.full(space):
            self.region_log.append({"round": round_i, "op": "refuse", "space": space, "name": name.strip()})
            return "full"
        self.regions(space)[name.strip()] = Region(axis.strip() or "general", name.strip(),
                                                   description.strip(), round=round_i)
        self.region_log.append({"round": round_i, "op": "add", "space": space, "name": name.strip()})
        return "added"

    def merge_regions(self, space: str, members: list[str], name: str, axis: str,
                      description: str, why: str, round_i: int) -> tuple[bool, str]:
        """Fold two or more regions into one, moving every hypothesis or
        observation in them. The merged region records what it came from, and
        the retired names stay as aliases, so a later draft naming one lands
        here rather than recreating it."""
        regions = self.regions(space)
        live = list(dict.fromkeys(self.resolve_region(space, m) for m in members if m.strip()))
        missing = [m for m in live if m not in regions]
        if missing:
            return False, f"not on the map: {', '.join(missing)}"
        name = name.strip()
        if not name:
            return False, "the merged region needs a name"
        target = self.resolve_region(space, name)
        if target in regions and target not in live:
            live.append(target)  # an existing target absorbs the members
        if len(live) < 2:
            return False, "a merge needs two or more distinct regions"
        name = target if target in regions else name
        origin: list[str] = []
        for m in live:
            origin += regions[m].merged_from or [m]
        merged = Region(axis.strip() or regions[live[0]].axis, name, description.strip(),
                        merged_from=list(dict.fromkeys(origin)), round=round_i)
        for m in live:
            if m != name:
                del regions[m]
        regions[name] = merged
        items = self.hypotheses.values() if space == "h" else self.observations.values()
        moved = 0
        for item in items:
            if item.region in live and item.region != name:
                item.region, moved = name, moved + 1
        aliases = self.aliases.setdefault(space, {})
        for old, new in list(aliases.items()):
            if new in live:
                aliases[old] = name
        for m in live:
            if m != name:
                aliases[_key(m)] = name
        self.region_log.append({"round": round_i, "op": "merge", "space": space, "name": name,
                                "members": live, "moved": moved, "why": why.strip()})
        return True, f"{' + '.join(live)} -> {name} ({moved} moved)"

    def replace_axis(self, space: str, old: str, new: str) -> int:
        """A superset axis absorbs an old one: its regions move under it."""
        moved = 0
        for r in self.regions(space).values():
            if _key(r.axis) == _key(old):
                r.axis = new
                moved += 1
        return moved

    def resolve_region(self, space: str, name: str) -> str:
        """The live region a name refers to: itself, a case-insensitive match,
        or what it was merged into. An unknown name comes back as given."""
        k = _key(name)
        seen: set[str] = set()
        while k in self.aliases.get(space, {}) and k not in seen:
            seen.add(k)
            k = _key(self.aliases[space][k])
        for r in self.regions(space):
            if _key(r) == k:
                return r
        return name.strip()

    def place(self, space: str, name: str, round_i: int) -> str:
        """The region an item sits in: an existing one, else a new one under
        `general` while the map has room, else nothing -- an undeclared name
        must not open a region past the cap."""
        if not name.strip():
            return ""
        live = self.resolve_region(space, name)
        if live in self.regions(space):
            return live
        return name.strip() if self.add_region(space, "general", name, "", round_i) == "added" else ""

    def unplaced(self, space: str) -> list[str]:
        """Region names refused at the cap and never since merged or added."""
        wanted = [e["name"] for e in self.region_log if e["op"] == "refuse" and e["space"] == space]
        return [n for n in dict.fromkeys(wanted) if self.resolve_region(space, n) not in self.regions(space)]

    # -- hypotheses ------------------------------------------------------------

    def _next(self, prefix: str, items: dict[str, Any]) -> str:
        return f"{prefix}{len(items) + 1}"

    def find(self, statement: str) -> Hypothesis | None:
        k = _key(statement)
        return next((h for h in self.hypotheses.values() if _key(h.statement) == k), None)

    def add(self, statement: str, rationale: str, region: str, round_i: int, parent: str = "") -> Hypothesis | None:
        """A new pending hypothesis, or None when the same claim is already held."""
        if not statement.strip() or self.find(statement) is not None:
            return None
        h = Hypothesis(
            id=self._next("h", self.hypotheses), statement=statement.strip(),
            rationale=rationale.strip(), region=self.place("h", region, round_i) if self.h_space else "",
            born=round_i, parent=parent, touched=round_i,
        )
        self.hypotheses[h.id] = h
        return h

    def refine(self, h: Hypothesis, statement: str, rationale: str, round_i: int) -> Hypothesis | None:
        """A sibling that inherits the region and the assumptions; the parent
        is left as it was."""
        child = self.add(statement, rationale, h.region, round_i, parent=h.id)
        if child is not None:
            child.assumptions = list(h.assumptions)
            child.built_from = [dict(b) for b in h.built_from]
        return child

    # -- assumptions (`assumptions: true`) ---------------------------------------

    def assume(self, text: str, round_i: int) -> Assumption | None:
        """File a premise; the same premise, worded the same, folds into the
        one already held."""
        if not text.strip():
            return None
        k = _key(text)
        a = next((x for x in self.assumptions.values() if _key(x.text) == k), None)
        if a is None:
            a = Assumption(id=self._next("a", self.assumptions), text=text.strip(), round=round_i)
            self.assumptions[a.id] = a
        return a

    def check_assumption(self, aid: str, status: str, why: str, sources: list[str], round_i: int,
                         origin: str) -> None:
        a = self.assumptions[aid]
        a.status, a.why = status, why.strip()
        a.sources = list(dict.fromkeys([*a.sources, *sources]))
        a.checks.append({"round": round_i, "status": status, "why": why.strip(), "sources": list(sources),
                         "origin": origin})

    # -- predictions (`predictions: true`) ---------------------------------------

    def predict(self, text: str, hid: str, round_i: int) -> Prediction | None:
        if not text.strip():
            return None
        k = _key(text)
        p = next((x for x in self.predictions.values() if x.hypothesis == hid and _key(x.text) == k), None)
        if p is None:
            p = Prediction(id=self._next("p", self.predictions), text=text.strip(), hypothesis=hid, round=round_i)
            self.predictions[p.id] = p
        return p

    def check_prediction(self, pid: str, status: str, why: str, sources: list[str], round_i: int,
                         origin: str) -> None:
        p = self.predictions[pid]
        p.status, p.why = status, why.strip()
        p.sources = list(dict.fromkeys([*p.sources, *sources]))
        p.checks.append({"round": round_i, "status": status, "why": why.strip(), "sources": list(sources),
                         "origin": origin})

    def render_prediction(self, p: Prediction) -> str:
        status = p.status if p.status == "unchecked" else f"{p.status} (round {p.checks[-1]['round']}: {p.why})"
        return f"[{p.id}] {p.text} -- {status}"

    def render_predictions(self) -> str:
        if not self.predictions:
            return "(no predictions filed yet)"
        out = []
        for h in self.hypotheses.values():
            ps = [self.predictions[x] for x in h.predictions if x in self.predictions]
            if ps:
                shelved = " (shelved)" if h.status == SHELVED else ""
                out.append(f"- {h.id}{shelved}:")
                out += [f"  - {self.render_prediction(p)}" for p in ps]
        return "\n".join(out) or "(no predictions filed yet)"

    # -- tests (`prove_disprove: true`) -------------------------------------------

    def add_test(self, hid: str, kind: str, text: str, round_i: int) -> Test | None:
        """File a test on `hid`; the same test, worded the same, is filed once."""
        h = self.hypotheses.get(hid)
        if h is None or not text.strip():
            return None
        k = _key(text)
        t = next((self.tests[x] for x in h.tests if x in self.tests and self.tests[x].kind == kind
                  and _key(self.tests[x].text) == k), None)
        if t is None:
            t = Test(id=self._next("t", self.tests), hypothesis=hid, kind=kind, text=text.strip(), round=round_i)
            self.tests[t.id] = t
            h.tests.append(t.id)
        return t

    def check_test(self, tid: str, status: str, why: str, sources: list[str], round_i: int, origin: str,
                   observations: list[str]) -> None:
        t = self.tests[tid]
        t.status, t.why = status, why.strip()
        t.sources = list(dict.fromkeys([*t.sources, *sources]))
        t.observations = list(dict.fromkeys([*t.observations, *observations]))
        t.checks.append({"round": round_i, "status": status, "why": why.strip(), "sources": list(sources),
                         "origin": origin, "observations": list(observations)})

    def render_test(self, t: Test) -> str:
        status = t.status if not t.checks else f"{t.status} (round {t.checks[-1]['round']}: {t.why})"
        label = {"prover": "prover", "disprover": "disprover"}.get(t.kind, "test")
        return f"[{t.id}] {label}: {t.text} -- {status}"

    def render_tests(self) -> str:
        out = []
        for h in self.hypotheses.values():
            ts = [self.tests[x] for x in h.tests if x in self.tests]
            if ts:
                shelved = " (shelved)" if h.status == SHELVED else ""
                out.append(f"- {h.id}{shelved}:")
                out += [f"  - {self.render_test(t)}" for t in ts]
        return "\n".join(out) or "(no tests filed yet)"

    # -- contenders (`contenders: true`) ------------------------------------------

    def add_claim(self, text: str, test: str, true_if: str, false_if: str, expects: dict[str, str],
                  round_i: int) -> Claim:
        c = Claim(id=self._next("c", self.claims), text=text.strip(), test=test.strip(),
                  true_if=true_if.strip(), false_if=false_if.strip(), expects=dict(expects), round=round_i)
        self.claims[c.id] = c
        return c

    def add_atest(self, question: str, method: str, answer_type: str, rules: list[dict[str, Any]],
                  round_i: int, blank: str = "", grade: str = "strong", measures: str = "") -> AtomicTest:
        t = AtomicTest(id=self._next("t", self.atests), question=question.strip(), method=method.strip(),
                       answer_type=answer_type, rules=[dict(r) for r in rules], blank=blank, grade=grade,
                       round=round_i, measures=measures.strip())
        self.atests[t.id] = t
        return t

    def render_atests(self) -> str:
        """The tests already run, one line each: question -> answer, the rule that fired, its tier,
        what it removed or struck, and the rule's hint. The rules themselves are not repeated."""
        out = []
        for t in self.atests.values():
            if t.status not in ("done", "unclear"):
                continue
            o = self.observations.get(t.observation)
            tier = f", {o.tier}" if o is not None and o.tier else ""
            r = next((x for x in t.rules if x["id"] == t.fired), None)
            if t.status == "unclear" or r is None:
                note = "no rule fired" if t.status == "done" else "unclear"
                out.append(f"- [{t.id}] {t.question} (method: {t.method}) -> {t.answer or '?'} ({note}{tier})")
                continue
            name = lambda ids: ", ".join(self.hypotheses[i].subject for i in ids if i in self.hypotheses)  # noqa: E731
            hit = "; ".join(x for x in (f"rules out {name(r['rule_out'])}" if r.get("rule_out") else "",
                                        f"weakens {name(r['weaken'])}" if r.get("weaken") else "",
                                        f"raises {name(r['raise'])}" if r.get("raise") else "") if x)
            then = f"; then: {r['then']}" if r.get("then") else ""
            out.append(f"- [{t.id}] {t.question} (method: {t.method}) -> {t.answer} ({t.fired}: {r['when']}{tier})"
                       f"{': ' + hit if hit else ''}{then}{self._judge_note(t)}")
        return "\n".join(out) or "(none yet)"

    def _judge_note(self, t: AtomicTest) -> str:
        """`rule_judge`: what the judge changed about this answer, if anything."""
        j = t.judge
        if not j or not j.get("applied"):
            return ""
        if j.get("mode") == "dials":
            return f" [judge: counts {j.get('for_side')} for, {j.get('against_side')} against: {j.get('because', '')}]"
        r = next((x for x in t.judged_rules if x["id"] == t.fired), None)
        if r is None:
            return ""
        name = lambda ids: ", ".join(self.hypotheses[i].subject for i in ids if i in self.hypotheses)  # noqa: E731
        hit = "; ".join(x for x in (f"rules out {name(r['rule_out'])}" if r.get("rule_out") else "",
                                    f"weakens {name(r['weaken'])}" if r.get("weaken") else "",
                                    f"raises {name(r['raise'])}" if r.get("raise") else "") if x)
        return f" [judge rewrote the rules; this answer now {hit or 'removes and weakens nothing'}: {j.get('because', '')}]"

    def pieces(self, group: str | None = None) -> list[Hypothesis]:
        return [h for h in self.hypotheses.values() if h.group and (group is None or h.group == group)]

    def live_pieces(self, group: str | None = None) -> list[Hypothesis]:
        return [h for h in self.pieces(group) if h.status != SHELVED]

    def render_pieces(self, shares: dict[str, float] | None = None, label: str = "evidence share",
                      compact: bool = False, bare: bool = False) -> str:
        """Every group and its pieces; with `shares` (contender_odds: evidence, or the Bayes chances
        under `contender_update: bayes`, labelled "chance"), each live piece's chance of being the
        answer on the results so far. With `compact`, each item group of a template is one line. With `bare`
        (`test_log`), the live pieces only: no counts, strikes, support or chance, and no removed pieces."""
        out = []
        items = {g for gs in self.templates.values() for g in gs} if compact else set()
        for g, blank in self.groups.items():
            if g in items:
                live = ", ".join(f"[{h.id}] {h.subject}" + (f" {shares[h.id]:.2f}" if shares and h.id in shares else "")
                                 for h in self.live_pieces(g))
                gone = 0 if bare else len([h for h in self.pieces(g) if h.status == SHELVED])
                out.append(f"- group `{g}`: {live or '(none live)'}" + (f"; {gone} removed" if gone else ""))
                continue
            out.append(f"- group `{g}`: {blank}")
            for h in self.live_pieces(g):
                sup, ref = self.counts(h.id)
                rng = (" (range, fine enough)" if h.precise else " (range, not yet fine enough)") \
                    if h.form == "range" else (" (set: narrow it into named members)" if h.form == "set" else "")
                hit = f"; {len(h.strikes)} strike{'s' if len(h.strikes) != 1 else ''}: {', '.join(h.strikes)}" \
                    if h.strikes else ""
                if h.support:
                    hit += f"; support {sum(h.support.values()):g}: {', '.join(h.support)}"
                kind = f" (kind: {h.kind})" if h.kind else ""
                if bare:
                    out.append(f"  - [{h.id}] {h.statement}{kind}{rng}")
                    continue
                share = f"; {label} {shares[h.id]:.2f}" if shares and h.id in shares else ""
                out.append(f"  - [{h.id}] {h.statement}{kind}{rng} -- robust for {sup}, against {ref}{hit}{share}")
            gone = [] if bare else [h for h in self.pieces(g) if h.status == SHELVED]
            for h in gone:
                out.append(f"  - removed [{h.id}] {h.statement} -- {h.reason}")
        return "\n".join(out) or "(no pieces yet)"

    def render_claims(self) -> str:
        done = [c for c in self.claims.values() if c.status not in ("proposed",)]
        return "\n".join(f"- [{c.id}] {c.text} (test: {c.test}) -- {c.status}" for c in done) or "(none yet)"

    def holders(self, aid: str) -> list[str]:
        """The hypotheses resting on `aid`, shelved ones included."""
        return [h.id for h in self.hypotheses.values() if aid in h.assumptions]

    def render_assumption(self, a: Assumption, exclude: str = "") -> str:
        others = [x for x in self.holders(a.id) if x != exclude]
        status = a.status if a.status == "untested" else f"{a.status} (round {a.checks[-1]['round']}: {a.why})"
        shared = f"; also under {', '.join(others)}" if others else ""
        return f"[{a.id}] {a.text} -- {status}{shared}"

    def render_assumptions(self) -> str:
        """The ledger: every premise, its status and who rests on it."""
        if not self.assumptions:
            return "(no assumptions filed yet)"
        lines = []
        for a in self.assumptions.values():
            holders = self.holders(a.id)
            live = [h for h in holders if self.hypotheses[h].status != SHELVED]
            who = f"under {', '.join(holders)}" if holders else "under no hypothesis"
            mark = " -- SHARED by every live hypothesis" if len(live) > 1 and len(live) == len(
                [h for h in self.hypotheses.values() if h.status != SHELVED]) else ""
            status = a.status if a.status == "untested" else f"{a.status}: {a.why}"
            lines.append(f"- [{a.id}] {a.text} -- {status} -- {who}{mark}")
        return "\n".join(lines)

    def shelve(self, h: Hypothesis, reason: str, round_i: int) -> None:
        h.status, h.reason, h.touched = SHELVED, reason, round_i

    def reject(self, h: Hypothesis, refuted_by: list[str], reason: str, round_i: int) -> None:
        """Shelve `h` as refuted by the robust findings `refuted_by`."""
        self.shelve(h, reason, round_i)
        h.rejected = list(refuted_by)

    def children(self, hid: str) -> list[Hypothesis]:
        return [h for h in self.hypotheses.values() if h.parent == hid]

    def closed(self, hid: str, _seen: frozenset[str] = frozenset()) -> bool:
        """`reject: true`: rejected, or shelved behind refinements or parts
        that are all closed. Revise shelves a parent behind its refinement or
        its split; when every child was rejected, so is the line of claims."""
        h = self.hypotheses.get(hid)
        if h is None or h.status != SHELVED or hid in _seen:
            return False
        if h.rejected:
            return True
        if not h.reason.startswith(("refined into ", "split into ")):
            return False
        kids = self.children(hid)
        return bool(kids) and all(self.closed(k.id, _seen | {hid}) for k in kids)

    def shelf_story(self, hid: str, _seen: frozenset[str] = frozenset()) -> str:
        """Why `hid` was set aside, followed down its refinements and parts:
        a parent's own reason is often only "refined into h10"."""
        h = self.hypotheses.get(hid)
        if h is None or hid in _seen:
            return ""
        own = (f"rejected by {', '.join(h.rejected)}: {h.reason}" if h.rejected
               else h.reason or h.status)
        if h.status != SHELVED or not h.reason.startswith(("refined into ", "split into ")):
            return own
        kids = [k for k in self.children(hid) if k.id not in _seen]
        told = [f"{k.id} {self.shelf_story(k.id, _seen | {hid})}" if k.status == SHELVED
                else f"{k.id} {k.status}" for k in kids]
        return f"{own}; then " + "; ".join(f"[{t}]" for t in told) if told else own

    def revive(self, h: Hypothesis, round_i: int) -> None:
        h.status, h.touched = PENDING, round_i

    def tested(self, h: Hypothesis, round_i: int) -> None:
        h.status, h.touched, h.repair = TESTED, round_i, ""
        ids = self.tested_by_round.setdefault(round_i, [])
        if h.id not in ids:
            ids.append(h.id)

    def request_repair(self, h: Hypothesis, reason: str, round_i: int) -> None:
        h.status, h.repair, h.touched = PENDING, reason, round_i

    def of(self, status: str) -> list[Hypothesis]:
        return [h for h in self.hypotheses.values() if h.status == status]

    def eligible(self, round_i: int, cooldown: int, stagnating: bool) -> list[Hypothesis]:
        """Shelved hypotheses explore may revive: untouched for `cooldown`
        rounds, or any of them once the run has stopped making progress."""
        return [h for h in self.of(SHELVED) if (stagnating or round_i - h.touched >= cooldown)
                and not (self.reject_on and self.closed(h.id))]

    def ranked(self) -> list[Hypothesis]:
        """Every hypothesis ever tested, best first: score, then evidence --
        score alone under `attached`, where there is no evidence map to count."""
        def key(h: Hypothesis) -> tuple[float, int]:
            sup, ref = (0, 0) if self.attached else self.counts(h.id)
            fits = 0 if self.attached else len(self.explained(h.id))
            return (h.best if h.best is not None else float("-inf"), sup - ref, fits)
        tested = [h for h in self.hypotheses.values() if h.status != PENDING or h.scores]
        return sorted(tested, key=key, reverse=True)

    def lineage_best(self, h: Hypothesis) -> float | None:
        """The best score of `h` or any hypothesis it was refined from: what a
        revision has to beat to count as progress."""
        values, cur, seen = [], h, set()
        while cur is not None and cur.id not in seen:
            seen.add(cur.id)
            if cur.best is not None:
                values.append(cur.best)
            cur = self.hypotheses.get(cur.parent)
        return max(values) if values else None

    def lineage_artifact(self, h: Hypothesis) -> tuple[str, str]:
        """The artifact a hypothesis starts from: its own, else the nearest
        ancestor's it was refined from, else nothing. With the id it came from."""
        cur, seen = h, set()
        while cur is not None and cur.id not in seen:
            seen.add(cur.id)
            if cur.artifact:
                return cur.artifact, cur.id
            cur = self.hypotheses.get(cur.parent)
        return "", ""

    def leader(self) -> Hypothesis | None:
        """The hypothesis holding the run's best score, if any has one."""
        scored = [h for h in self.hypotheses.values() if h.best is not None and h.artifact]
        return max(scored, key=lambda h: h.best) if scored else None

    def best(self) -> float | None:
        values = [h.best for h in self.hypotheses.values() if h.best is not None]
        return max(values) if values else None

    # -- observations ----------------------------------------------------------

    def observe(
        self, content: str, region: str, sources: list[str], round_i: int, origin: str,
        verdicts: list[dict[str, str]] | None = None,
    ) -> Observation | None:
        """File an observation; an exact repeat folds into the existing one."""
        if not content.strip():
            return None
        k = _key(content)
        # A repeat folds only into what the stages can see: under round memory
        # a finding from an earlier round is filed afresh, verdicts and all.
        o = next((x for x in self.visible() if _key(x.content) == k), None)
        if o is None:
            o = Observation(
                id=self._next("o", self.observations), content=content.strip(),
                region=self.place("o", region, round_i) if self.o_space else "", round=round_i, origin=origin,
            )
            self.observations[o.id] = o
        o.sources = list(dict.fromkeys([*o.sources, *sources]))
        for v in verdicts or []:
            hid, rel = v.get("hypothesis", ""), v.get("relation", "")
            if hid in self.hypotheses and rel in RELATIONS:
                o.verdicts[hid] = {"relation": rel, "why": v.get("why", "")}
        return o

    def observe_all(
        self, content: str, region: str, sources: list[str], round_i: int, origin: str,
        verdicts: list[dict[str, str]] | None = None, owner: str = "",
    ) -> tuple[list[Observation], int]:
        """File what a stage found, as the run keeps observations. Returns the
        observations filed and how many extra copies a split made.

        Shared (the default): one observation, `observe` as before.
        Attached: one observation per hypothesis it has a verdict on, each
        holding only that verdict, so no observation is ever shown under two
        hypotheses. A finding with no verdict goes to `owner` (the hypothesis
        whose candidate analysis filed it) as neutral; with no owner it is
        dropped."""
        if not self.attached:
            o = self.observe(content, region, sources, round_i, origin, verdicts)
            return ([o] if o is not None else []), 0
        valid = [v for v in (verdicts or [])
                 if v.get("hypothesis", "") in self.hypotheses and v.get("relation", "") in RELATIONS]
        valid = list({v["hypothesis"]: v for v in valid}.values())
        if not valid and owner in self.hypotheses:
            valid = [{"hypothesis": owner, "relation": "neutral", "why": ""}]
        filed = [o for v in valid
                 if (o := self._observe_attached(content, region, sources, round_i, origin, v)) is not None]
        return filed, max(0, len(filed) - 1)

    def _observe_attached(self, content: str, region: str, sources: list[str], round_i: int,
                          origin: str, verdict: dict[str, str]) -> Observation | None:
        """One hypothesis's copy. A repeat of the same finding on the same
        hypothesis folds into it; on another hypothesis it does not."""
        if not content.strip():
            return None
        hid, k = verdict["hypothesis"], _key(content)
        o = next((x for x in self.visible() if _key(x.content) == k and hid in x.verdicts), None)
        if o is None:
            o = Observation(
                id=self._next("o", self.observations), content=content.strip(),
                region=self.place("o", region, round_i) if self.o_space else "", round=round_i, origin=origin,
            )
            self.observations[o.id] = o
        o.sources = list(dict.fromkeys([*o.sources, *sources]))
        o.verdicts = {hid: {"relation": verdict["relation"], "why": verdict.get("why", "")}}
        return o

    def attached_to(self, hid: str) -> list[Observation]:
        """The visible observations filed on `hid`."""
        return [o for o in self.visible() if hid in o.verdicts]

    def _built_from(self, hid: str) -> set[str]:
        h = self.hypotheses.get(hid)
        return {b["observation"] for b in h.built_from} if (self.denoise_on and h is not None) else set()

    def counts(self, hid: str) -> tuple[int, int]:
        """Support and refutation from the evidence. Under `denoise: true` an
        observation the hypothesis was built from is not support for it (it is
        `explained`); it can still refute it."""
        basis = self._built_from(hid)
        sup = sum(1 for o in self.evidence() if o.id not in basis
                  and o.verdicts.get(hid, {}).get("relation") == "supports")
        ref = sum(1 for o in self.evidence() if o.verdicts.get(hid, {}).get("relation") == "refutes")
        return sup, ref

    def explained(self, hid: str) -> list[Observation]:
        """The robust findings a hypothesis was built from that fit it: they
        break ties in the ranking, and are never support."""
        basis = self._built_from(hid)
        return [o for o in self.evidence() if o.id in basis
                and o.verdicts.get(hid, {}).get("relation") == "supports"]

    def evidence(self) -> list[Observation]:
        """The visible observations that count as evidence: all of them, or
        under `denoise: true` only the ones an independent check found robust."""
        if not self.denoise_on:
            return self.visible()
        return [o for o in self.visible() if o.tier == "robust"]

    # -- progress --------------------------------------------------------------

    def close_round(self) -> None:
        self.best_by_round.append(self.best())
        self.obs_by_round.append(len(self.observations))

    def stagnating(self, window: int) -> bool:
        """No new best score and no new observation over the last `window`
        rounds. What unlocks the shelf early."""
        if window <= 0 or len(self.best_by_round) <= window:
            return False
        then_best, now_best = self.best_by_round[-window - 1], self.best_by_round[-1]
        better = now_best is not None and (then_best is None or now_best > then_best)
        grew = self.obs_by_round[-1] > self.obs_by_round[-window - 1]
        return not better and not grew

    # -- rendering -------------------------------------------------------------

    def render_regions(self, space: str) -> str:
        regions = self.regions(space)
        if not regions:
            return "(no regions declared)"
        by_axis: dict[str, list[Region]] = {}
        for r in regions.values():
            by_axis.setdefault(r.axis, []).append(r)
        lines = [self.render_fill(space)]
        # Under round memory the observation map keeps its regions but not its
        # counts: how much was found where is itself carried-over evidence.
        counted = space == "h" or self.memory_round is None
        for axis, rs in by_axis.items():
            lines.append(f"- axis `{axis}`" + (f"  [{self._axis_stats(space, rs)}]" if counted else ""))
            for r in rs:
                origin = (f"  (merged from {', '.join(f'`{m}`' for m in r.merged_from)} in round {r.round})"
                          if r.merged_from else "")
                stats = f"  [{self._region_stats(space, r.name)}]" if counted else ""
                lines.append(f"  - `{r.name}`: {r.description}{stats}{origin}")
        unplaced = self.unplaced(space)
        if unplaced:
            lines.append("- refused at the cap, their items unplaced: " + ", ".join(f"`{n}`" for n in unplaced))
        return "\n".join(lines)

    def render_fill(self, space: str) -> str:
        n = len(self.regions(space))
        if self.region_limit is None:
            return f"{n} regions"
        state = "FULL: a new region needs a merge first" if n >= self.region_limit else "room for more"
        return f"{n} of {self.region_limit} regions ({state})"

    def _axis_stats(self, space: str, regions: list[Region]) -> str:
        names = {r.name for r in regions}
        if space == "o":
            n = sum(1 for o in self.observations.values() if o.region in names)
            return f"{len(regions)} regions, {n} observations"
        hs = [h for h in self.hypotheses.values() if h.region in names]
        tested = [h for h in hs if h.status != PENDING or h.scores]
        return f"{len(regions)} regions, {len(hs)} hypotheses, {len(tested)} tested"

    def _region_stats(self, space: str, name: str) -> str:
        if space == "o":
            n = sum(1 for o in self.observations.values() if o.region == name)
            return f"{n} observations"
        hs = [h for h in self.hypotheses.values() if h.region == name]
        tested = [h for h in hs if h.status != PENDING or h.scores]
        best = [h.best for h in hs if h.best is not None]
        stats = f"{len(hs)} hypotheses, {len(tested)} tested"
        return stats + (f", best {max(best):.4g}" if best else "") if hs else "UNTRIED"

    def render_hypothesis(self, h: Hypothesis) -> str:
        sup, ref = self.counts(h.id)
        where = (f", region `{h.region}`" if h.region else ", unplaced") if self.h_space else ""
        lines = [f"- [{h.id}] {h.statement}  ({h.status}{where})"]
        if h.rationale:
            lines.append(f"  - rationale: {h.rationale}")
        if h.parent:
            lines.append(f"  - refines {h.parent}")
        if h.scores:
            lines.append(f"  - scores: {', '.join(f'{s:.4g}' for s in h.scores)} (best {h.best:.4g})")
        if (sup or ref) and not self.attached:
            lines.append(f"  - evidence: {sup} supporting, {ref} refuting")
        if self.assume_on and h.assumptions:
            lines.append("  - assumes:")
            lines += [f"    - {self.render_assumption(self.assumptions[a], h.id)}"
                      for a in h.assumptions if a in self.assumptions]
        if self.atomic_on and h.subject:
            lines.append(f"  - subject: {h.subject}")
        if self.tests_on and h.tests:
            lines.append("  - tests:")
            lines += [f"    - {self.render_test(self.tests[x])}" for x in h.tests if x in self.tests]
        if self.predict_on and h.predictions:
            lines.append("  - predicts:")
            lines += [f"    - {self.render_prediction(self.predictions[x])}"
                      for x in h.predictions if x in self.predictions]
        if self.attached:
            # What was found on this hypothesis: no verdict, id or region.
            for o in self.attached_to(h.id):
                rests = f"; rests on {', '.join(o.rests_on)}" if self.assume_on and o.rests_on else ""
                lines.append(f"  - {o.content}  [sources {', '.join(o.sources) or '-'}{rests}]")
        if h.metrics:
            shown = ", ".join(f"{k}={v:.4g}" for k, v in sorted(h.metrics.items()))
            lines.append(f"  - metrics of its best artifact: {shown}")
        if h.artifact:
            lines.append(f"  - artifact: {h.artifact}")
        if h.notes and self._current(h):
            lines.append(f"  - local test notes: {h.notes}")
        if h.repair:
            lines.append(f"  - repair requested: {h.repair}")
        if h.status == SHELVED and h.rejected and self._current(h):
            lines.append(f"  - rejected (round {h.touched}) by {', '.join(h.rejected)}: {h.reason}")
        elif h.status == SHELVED and h.reason and self._current(h):
            lines.append(f"  - shelved (round {h.touched}): {h.reason}")
        return "\n".join(lines)

    def distinct_on_parts(self, rel: float = 0.02) -> list[Hypothesis]:
        """Shelved hypotheses whose metrics differ from the leader's by more
        than `rel` on some part of the task. Which direction is better is not
        assumed here: the stage reading it knows what each metric means. A
        claim that loses overall and wins somewhere is the ingredient a
        combination needs, and shelving it hides it from every later stage."""
        lead = self.leader()
        if lead is None or not lead.metrics:
            return []
        out = []
        for h in self.of(SHELVED):
            if not h.metrics or not h.artifact:
                continue
            for k, v in h.metrics.items():
                base = lead.metrics.get(k)
                if base is not None and abs(v - base) > rel * max(abs(base), 1e-9):
                    out.append(h)
                    break
        return out

    def render_hypotheses(self, statuses: tuple[str, ...] = (PENDING, TESTED)) -> str:
        hs = [h for h in self.hypotheses.values() if h.status in statuses]
        return "\n".join(self.render_hypothesis(h) for h in hs) or "(none)"

    def render_observation(self, o: Observation) -> str:
        where = (f"region `{o.region}`, " if o.region else "unplaced, ") if self.o_space else ""
        # Seen by explore and judged by nothing since: provisional, not tested.
        mark = "  (provisional: seen while exploring, not tested)" if self.provisional(o) else ""
        lines = [f"- [{o.id}] {o.content}  [{where}sources {', '.join(o.sources) or '-'}]{mark}"]
        if self.denoise_on:
            lines += self._tier_lines(o)
        if self.assume_on and o.rests_on:
            lines.append(f"  - rests on {', '.join(o.rests_on)}")
        for hid, v in o.verdicts.items():
            lines.append(f"  - {v['relation']} {hid}: {v['why']}")
        return "\n".join(lines)

    #: what each tier means where an observation is shown (`denoise: true`)
    TIER_NOTE = {
        "": "not checked yet; does not count as evidence until it is",
        "robust": "robust: an independent check found that its statement held in every check it ran; "
                  "counts as evidence",
        "fragile": "fragile: a check pulled against it; does not count as evidence",
        "artifact": "artifact: the same pattern occurs at the chance rate or disappears once a technical "
                    "factor is accounted for; does not count as evidence",
        "unconfirmed": "unconfirmed: the check could not reproduce it; does not count as evidence",
    }

    def _tier_lines(self, o: Observation) -> list[str]:
        lines = [f"  - checked: {self.TIER_NOTE.get(o.tier, o.tier)}"]
        if o.denoised and o.denoised.strip() != o.content.strip():
            lines.append(f"  - what survived the check: {o.denoised}")
        if o.matches_original in ("partly", "no"):
            lines.append(f"  - matches the original report: {o.matches_original}")
        if o.limits:
            lines.append(f"  - does not establish: {o.limits}")
        return lines

    @staticmethod
    def provisional(o: Observation) -> bool:
        """An observation explore filed that no test has judged since."""
        return o.origin == "explore" and not o.verdicts

    def render_evidence(self, hids: list[str]) -> str:
        """For each hypothesis, the observations that support or refute it,
        each with the verdict's reason and the observation itself. Attached:
        each hypothesis already carries its evidence, so this says where it is."""
        if self.attached:
            return ATTACHED_NOTE
        blocks = []
        for hid in hids:
            h = self.hypotheses.get(hid)
            if h is None:
                continue
            best = f", best {h.best:.4g}" if h.best is not None else ""
            lines = [f"- [{hid}] {h.statement}  ({h.status}{best})"]
            basis = self._built_from(hid)
            for rel in ("supports", "refutes"):
                for o in self.evidence():
                    v = o.verdicts.get(hid)
                    if v and v.get("relation") == rel and not (rel == "supports" and o.id in basis):
                        why = f" -- {v['why']}" if v.get("why") else ""
                        lines.append(f"  - {rel} [{o.id}]: {o.denoised or o.content}{why}")
            if basis and h is not None:
                how = {b["observation"]: b.get("how", "") for b in h.built_from}
                named = [f"{b} ({how[b][:80]})" if how.get(b) else b for b in how]
                lines.append(f"  - explained, built from (not counted as support): {', '.join(named)}")
            if len(lines) == 1:
                lines.append("  - no observation supports or refutes it yet")
            if self.denoise_on:
                held = [o.id for o in self.visible() if o.tier != "robust"
                        and (o.verdicts.get(hid) or {}).get("relation") in ("supports", "refutes")]
                if held:
                    lines.append(f"  - not counted (not robust): {', '.join(held)}")
            blocks.append("\n".join(lines))
        return "\n".join(blocks) or "(none)"

    def render_observations(self) -> str:
        if self.attached:
            return ATTACHED_NOTE
        return "\n".join(self.render_observation(o) for o in self.visible()) or "(none yet)"

    def render_attached_plain(self, h: Hypothesis) -> str:
        """A hypothesis and what was filed on it, content only: no status,
        counts or verdicts, as `finalize: evidence` shows hypotheses."""
        lines = [f"- {h.statement.strip()}"]
        if self.assume_on and h.assumptions:
            lines += [f"  - assumes {self.render_assumption(self.assumptions[a], h.id)}"
                      for a in h.assumptions if a in self.assumptions]
        if self.predict_on and h.predictions:
            lines += [f"  - predicts {self.render_prediction(self.predictions[x])}"
                      for x in h.predictions if x in self.predictions]
        lines += [f"  - {o.content}" + (f" [rests on {', '.join(o.rests_on)}]" if self.assume_on and o.rests_on else "")
                  for o in self.attached_to(h.id)]
        return "\n".join(lines)

    # -- persistence -----------------------------------------------------------

    def snapshot(self) -> dict[str, Any]:
        return {
            "hypotheses": [asdict(h) for h in self.hypotheses.values()],
            "observations": [asdict(o) for o in self.observations.values()],
            "h_regions": [asdict(r) for r in self.h_regions.values()],
            "o_regions": [asdict(r) for r in self.o_regions.values()],
            "seed": {"path": self.seed_path, "score": self.seed_score},
            "aliases": self.aliases,
            "region_log": self.region_log,
            "best_by_round": self.best_by_round,
            "obs_by_round": self.obs_by_round,
            # Which round tested what is how explore and revise are shown the
            # evidence for last round's hypotheses. Left out of the snapshot it
            # would come back empty and a resumed run would open blind to the
            # round it is answering.
            "tested_by_round": {str(k): v for k, v in self.tested_by_round.items()},
            "assumptions": [asdict(a) for a in self.assumptions.values()],
            "predictions": [asdict(p) for p in self.predictions.values()],
            "tests": [asdict(t) for t in self.tests.values()],
            "claims": [asdict(c) for c in self.claims.values()],
            "atests": [asdict(t) for t in self.atests.values()],
            "groups": dict(self.groups),
            "templates": {k: list(v) for k, v in self.templates.items()},
            "restart": dict(self.restart),
            "first_solve": self.first_solve,
            "analysis_candidates": list(self.analysis_candidates),
            "analysis_reports": list(self.analysis_reports),
            **({"data_guide": dict(self.data_guide)} if self.data_guide else {}),
        }

    @classmethod
    def restore(cls, snap: dict[str, Any]) -> State:
        """The state a `snapshot()` recorded, rebuilt.

        Read defensively on purpose: a snapshot written before a field existed
        is still a resumable run, and a field this version does not know is not
        a reason to refuse one. Ids come back as they were -- `_next` counts
        entries, so h1..h99 continues at h100 -- and that is what keeps the
        observations' verdicts, which name hypotheses by id, pointing at the
        same claims.
        """
        s = cls()
        for r in snap.get("h_regions") or []:
            s.h_regions[r["name"]] = Region(**{k: v for k, v in r.items() if k in Region.__annotations__})
        for r in snap.get("o_regions") or []:
            s.o_regions[r["name"]] = Region(**{k: v for k, v in r.items() if k in Region.__annotations__})
        for h in snap.get("hypotheses") or []:
            s.hypotheses[h["id"]] = Hypothesis(**{k: v for k, v in h.items() if k in Hypothesis.__annotations__})
        for o in snap.get("observations") or []:
            s.observations[o["id"]] = Observation(**{k: v for k, v in o.items() if k in Observation.__annotations__})
        seed = snap.get("seed") or {}
        s.seed_path, s.seed_score = seed.get("path", ""), seed.get("score")
        for space, table in (snap.get("aliases") or {}).items():
            s.aliases[space] = {str(k): str(v) for k, v in (table or {}).items()}
        s.region_log = [dict(e) for e in (snap.get("region_log") or [])]
        s.best_by_round = list(snap.get("best_by_round") or [])
        s.obs_by_round = list(snap.get("obs_by_round") or [])
        s.tested_by_round = {int(k): list(v) for k, v in (snap.get("tested_by_round") or {}).items()}
        for a in snap.get("assumptions") or []:
            s.assumptions[a["id"]] = Assumption(**{k: v for k, v in a.items() if k in Assumption.__annotations__})
        for x in snap.get("predictions") or []:
            s.predictions[x["id"]] = Prediction(**{k: v for k, v in x.items() if k in Prediction.__annotations__})
        for x in snap.get("tests") or []:
            s.tests[x["id"]] = Test(**{k: v for k, v in x.items() if k in Test.__annotations__})
        for x in snap.get("claims") or []:
            s.claims[x["id"]] = Claim(**{k: v for k, v in x.items() if k in Claim.__annotations__})
        for x in snap.get("atests") or []:
            s.atests[x["id"]] = AtomicTest(**{k: v for k, v in x.items() if k in AtomicTest.__annotations__})
        s.groups = {str(k): str(v) for k, v in (snap.get("groups") or {}).items()}
        s.templates = {str(k): [str(g) for g in v] for k, v in (snap.get("templates") or {}).items()}
        s.restart = {str(k): int(v) for k, v in (snap.get("restart") or {}).items()}
        s.first_solve = str(snap.get("first_solve") or "")
        s.analysis_candidates = list(snap.get("analysis_candidates") or [])
        s.analysis_reports = [str(r) for r in (snap.get("analysis_reports") or [])]
        s.data_guide = dict(snap.get("data_guide") or {})
        return s
