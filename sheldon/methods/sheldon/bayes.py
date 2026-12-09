"""`contender_update: bayes` (with `atomic_tests`): every live piece carries a chance of being its
group's answer, and each checked test answer moves the chances instead of striking pieces.

    prior        equal over each group's live pieces
    likelihood   per test and piece, a weight per outcome (rule): 1 if the rule keeps the piece,
                 `bayes_weaken` if it weakens it, `bayes_rule_out` if it rules it out; divided by
                 the piece's weights summed over the test's outcomes, so a piece every outcome
                 keeps gets 1/K (no change) and one that bet on the outcome that came up gains
    reliability  r from the denoise check's reruns of the method (`denoise.apply_check`): the share
                 of `bayes_reruns` reruns that landed on the fired rule with a printed value,
                 rescaled so chance agreement (1/K) is 0; an artifact tier is 0
    noise        L' = r * L + (1 - r) / K: r = 0 moves nothing
    near-copies  tests whose `measures` match (`atomic_tests.same_measure`) form one cluster that
                 contributes the geometric mean of its tests' L'
    chance       prior x product over clusters, rescaled within each group's live pieces

The chances are recomputed from the tests each time; nothing is stored but each test's r.
`score_temper` (1): the score tests' log factors are multiplied by it, so correlated score tests on the same data
count less than independent ones would. `bayes_prune` > 0 removes a piece whose chance falls below that fraction of its group's leader
(never the leader, never "none of these"). `bayes_settle`: a run settles when every group's leader
holds that chance and is not "none of these". `pick_score: info` picks the tests with the largest
expected information gain. `contender_widen: bayes` reopens a group whose "none of these" holds
`bayes_widen_at` or more; its list then restarts at equal chances (`State.restart`).
`rule_raise` adds a third level to a rule: its `raise` pieces, the ones its answer fits better than most
others, weigh `bayes_raise` (1.5) where a kept piece weighs 1, in the table and in the row.

No prompt text here gives a worked example from any domain.
"""

from __future__ import annotations

import math
import statistics
from typing import Any

from sheldon.methods.sheldon import contenders as ct


def on(run: Any) -> bool:
    return str(run.param("contender_update", "strikes")).lower() == "bayes"


def _weights(run: Any) -> tuple[float, float]:
    return float(run.param("bayes_weaken", 0.35)), float(run.param("bayes_rule_out", 0.05))


def raise_on(run: Any) -> bool:
    """`rule_raise: true`: a rule may also list `raise`, the pieces its answer fits better than most others."""
    return bool(run.param("rule_raise", False))


def raise_weight(run: Any) -> float:
    """A raised piece's weight: `bayes_raise` (1.5) under `rule_raise`, else 1 (a raise counts as a keep)."""
    return float(run.param("bayes_raise", 1.5)) if raise_on(run) else 1.0


def raised(rule: dict[str, Any] | None) -> list[str]:
    """The rule's `raise` ids; a rule stored without the key raises nothing."""
    return list((rule or {}).get("raise") or [])


def links_on(run: Any) -> bool:
    """`test_links: true`: each test says how its rules tie the answer to the pieces, and that kind caps
    its row (`test_weights`)."""
    return bool(run.param("test_links", False))


def expected_is_neutral(run: Any) -> bool:
    """`link_text_matches_floor: true`: the writer is told that a test linked expected moves no chance when
    `link_expected_floor` is 1 or more (its rows are then all 1). Off: the writer reads that such a rule can weaken,
    which holds only for a floor below 1."""
    return (bool(run.param("link_text_matches_floor", False)) and links_on(run)
            and float(run.param("link_expected_floor", 0.5)) >= 1.0)


def expected_counts(run: Any) -> bool:
    """`link_expected_floor` 0 under `test_links`: a test linked expected weakens and rules out with the run's
    weights, like a rule test with no link kind."""
    return links_on(run) and float(run.param("link_expected_floor", 0.5)) <= 0.0


def counts_nothing(t: Any) -> bool:
    """A test whose answer moves no chance: another reading of the question (link method), or a test about
    items none of which occurs in the task's data (`presence_gate`)."""
    return t.link == "method" or t.in_data is False


def test_weights(run: Any, t: Any) -> tuple[float, float, float]:
    """(weaken, rule out, floor) for test `t`. Under `test_links` a computed test rules out at
    `link_computed_rule_out` and weakens at `link_computed_weaken` (default: the run's weaken; an answer
    that contradicts what a piece states does not fit it "less"); an expected one (also a test that names no link) is floored at
    `link_expected_floor`, so it can only weaken; a method test, or one about items absent from the data,
    is neutral (floor 1). Off: the run's weights and no floor."""
    wk, wo = _weights(run)
    if not links_on(run) and t.in_data is not False:
        return wk, wo, 0.0
    if counts_nothing(t):
        return 1.0, 1.0, 1.0
    if t.link == "agreed":
        return (float(run.param("link_agreed_weaken", wk)), float(run.param("link_agreed_rule_out", 0.3)), 0.0)
    if t.link == "computed":
        return (float(run.param("link_computed_weaken", wk)), float(run.param("link_computed_rule_out", 0.1)), 0.0)
    floor = float(run.param("link_expected_floor", 0.5))
    return max(wk, floor), max(wo, floor), floor


def test_raise(run: Any, t: Any) -> float:
    """The raise weight for test `t`: 1 when `rule_raise` is off or the test is neutral (floor 1, `test_weights`)."""
    if not raise_on(run):
        return 1.0
    return 1.0 if test_weights(run, t)[2] >= 1.0 else raise_weight(run)


def _rule_weight(r: dict[str, Any], p: str, wk: float, wo: float, wr: float) -> float:
    """p's weight in rule r: rule out wo, weaken wk, raise wr, keep 1."""
    return wo if p in r["rule_out"] else wk if p in r["weaken"] else wr if p in raised(r) else 1.0


def likelihood(t: Any, p: str, wk: float, wo: float, wr: float = 1.0) -> dict[str, float]:
    """L(outcome | p) for each rule of `t`: the rule's weight for `p` over the sum of its weights."""
    w = {r["id"]: _rule_weight(r, p, wk, wo, wr) for r in t.rules}
    tot = sum(w.values()) or 1.0
    return {k: v / tot for k, v in w.items()}


def blended(t: Any, p: str, r: float, wk: float, wo: float, wr: float = 1.0) -> dict[str, float]:
    """L'(outcome | p) = r * L + (1 - r) / K."""
    k = len(t.rules) or 1
    return {o: r * v + (1 - r) / k for o, v in likelihood(t, p, wk, wo, wr).items()}


def reliability_of(share: float, k: int) -> float:
    """Rerun agreement rescaled so chance agreement (1/K) is 0 and full agreement is 1."""
    if k < 2:
        return 0.0
    return max(0.0, (share - 1 / k) / (1 - 1 / k))


def rules_of(t: Any) -> list[dict[str, Any]]:
    """The rules a test's answer is read by: the judge's table under `rule_judge: rewrite`."""
    return t.judged_rules or t.rules


def effective_log(t: Any, p: str, wk: float, wo: float, wr: float = 1.0) -> float:
    """log L'(fired | p) for the update: the judged rules if any; under `rule_judge: dials` each
    candidate's push away from no information (1/K) times the dial of its side."""
    view = t if not t.judged_rules else _View(t)
    k = len(view.rules) or 1
    lp = math.log(blended(view, p, t.reliability, wk, wo, wr)[t.fired])
    delta = lp - math.log(1 / k)
    dial = t.dial_for if delta > 0 else t.dial_against
    return math.log(1 / k) + dial * delta


ROW_VALUES = (1.0, 0.7, 0.05)


def row_mode(run: Any) -> bool:
    """`bayes_score: row`: after a test runs, only the row of the answer that came up is used, its
    numbers applied directly (default `share`: every answer's weights, then each candidate's share)."""
    return str(run.param("bayes_score", "share")) == "row"


def share_row_mode(run: Any) -> bool:
    """`bayes_score: share_row`: the update comes from the whole table (each candidate's share for the
    answer that came up), shown to the judge as one row scaled so the best-fitting candidate is 1."""
    return str(run.param("bayes_score", "share")) == "share_row"


def share_row(t: Any, live: list[str], wk: float, wo: float, wr: float = 1.0) -> tuple[dict[str, float], float]:
    """The table's row for the answer that came up: each candidate's share over the max share, and the max."""
    ls = {p: likelihood(t, p, wk, wo, wr)[t.fired] for p in live}
    top = max(ls.values()) if ls else 1.0
    return ({p: (v / top if top > 0 else 1.0) for p, v in ls.items()}, top)


def given_row(run: Any, t: Any, live: list[str]) -> dict[str, float]:
    """The row the judge is shown: the table-derived row under share_row, else the writer's row."""
    wk, wo = _weights(run)
    wr = test_raise(run, t)
    return share_row(t, live, wk, wo, wr)[0] if share_row_mode(run) else writer_row(t, live, wk, wo, wr)


def share_row_logs(t: Any, live: list[str], wk: float, wo: float, wr: float = 1.0) -> dict[str, float]:
    """log L' per candidate under share_row: r * w * top + (1 - r) / K, with w the judge's row if it
    edited one, else the table's row (so a kept row scores exactly like `share`)."""
    row, top = share_row(t, live, wk, wo, wr)
    k, r = len(t.rules) or 1, t.reliability
    return {p: math.log(r * (t.judged_row.get(p, 1.0) if t.judged_row else row[p]) * top + (1 - r) / k)
            for p in live}


def snap(w: float, wr: float = 1.0) -> float:
    """A judged row number, snapped to 1 / 0.7 / 0.05 (0 reads as 0.05), or to the raise weight `wr` when it is
    not 1 (`rule_raise`)."""
    values = ROW_VALUES + ((wr,) if wr != 1.0 else ())
    return min(values, key=lambda v: abs(v - max(float(w), 0.05)))


def favoured(t: Any, p: str) -> bool:
    """The fired rule keeps p and another rule of the test rules it out or weakens it: the test bore on p and
    the answer that came up fits it."""
    rule = next((r for r in t.rules if r["id"] == t.fired), None)
    if rule is None or p in rule.get("rule_out", []) or p in rule.get("weaken", []):
        return False
    return any(p in r.get("rule_out", []) or p in r.get("weaken", []) for r in t.rules if r["id"] != t.fired)


def favour(run: Any) -> float:
    """`row_favoured`: the factor on a favoured piece's row number (1 = off)."""
    return float(run.param("row_favoured", 1.0) or 1.0)


def row_weight(t: Any, p: str, wk: float, wo: float, fav: float = 1.0, wr: float = 1.0) -> float:
    """Candidate p's number in the row of the answer that came up: the judge's edited row if any
    (an unlisted candidate is 1), else the writer's rule (keep 1, weaken wk, rule out wo, raise wr).
    With `fav` != 1 (`row_favoured`), a `favoured` piece's number is times fav, unless the judge's row is
    neutral (all 1)."""
    if t.judged_row:
        w = t.judged_row.get(p, 1.0)
        if fav != 1.0 and set(t.judged_row.values()) != {1.0} and favoured(t, p):
            w *= fav
        return w
    rule = next((r for r in t.rules if r["id"] == t.fired), None)
    if rule is None:
        return 1.0
    w = _rule_weight(rule, p, wk, wo, wr)
    return w * fav if fav != 1.0 and favoured(t, p) else w


def scored_row(run: Any, t: Any, live: list[str]) -> dict[str, float]:
    """The row the chances use for `t`'s answer: the judge's row or the writer's, with `row_favoured`."""
    wk, wo = _weights(run)
    return {p: row_weight(t, p, wk, wo, favour(run), wr=test_raise(run, t)) for p in live}


def writer_row(t: Any, live: list[str], wk: float, wo: float, wr: float = 1.0) -> dict[str, float]:
    rule = next((r for r in t.rules if r["id"] == t.fired), None)
    return {p: (_rule_weight(rule, p, wk, wo, wr) if rule else 1.0) for p in live}


def row_log(t: Any, p: str, wk: float, wo: float, floor: float = 0.0, fav: float = 1.0, wr: float = 1.0) -> float:
    """log of r * w + (1 - r): the row number softened by the reruns' reliability; w is at least `floor`."""
    r = t.reliability
    return math.log(r * max(row_weight(t, p, wk, wo, fav, wr=wr), floor) + (1 - r))


def covered(t: Any) -> set[str]:
    """The pieces some rule of `t` (or the judge's row) names: the ones the test says something about."""
    out = {p for r in t.rules for p in list(r.get("rule_out", [])) + list(r.get("weaken", [])) + raised(r)}
    return out | {p for p, w in (t.judged_row or {}).items() if w != 1.0}


def row_logs(run: Any, t: Any, live: list[str], wk: float, wo: float, floor: float = 0.0) -> dict[str, float]:
    """`row_log` for every live piece. Under `row_uncovered: median` a piece that no rule of the test names
    (written before it was listed, while it was dormant, or left out) gets the median number of the pieces
    the test names, so the test moves it as a typical named piece and not as one it fits best."""
    wr = test_raise(run, t)
    out = {p: row_log(t, p, wk, wo, floor, favour(run), wr=wr) for p in live}
    if str(run.param("row_uncovered", "keep")) != "median":
        return out
    named = covered(t)
    seen = [out[p] for p in live if p in named]
    if not seen:
        return out
    mid = statistics.median(seen)
    return {p: (v if p in named else mid) for p, v in out.items()}


class _View:
    """A test read by its judged rule table."""

    def __init__(self, t: Any) -> None:
        self.rules, self.fired, self.id = t.judged_rules, t.fired, t.id


def counted(run: Any) -> list[Any]:
    """Tests whose answer moves the chances: a rule fired and the check gave a reliability > 0."""
    return [t for t in run.state.atests.values()
            if t.status == "done" and t.fired and t.reliability > 0 and len(t.rules) >= 2
            and any(r["id"] == t.fired for r in t.rules)]


def _clusters(run: Any, tests: list[Any]) -> list[list[Any]]:
    """Tests that measure one quantity (`same_measure`) about one answer group (`same_group`), one cluster each;
    under `distinct_entities` a test that differs by a name from the cluster's first test starts its own."""
    from sheldon.methods.sheldon import atomic_tests as at  # noqa: PLC0415

    out: list[tuple[str, list[Any]]] = []
    for t in tests:
        key = at.measure_key(t)
        for k, members in out:
            if at.same_measure(k, key) and all(at.same_group(run, t, m) for m in members) and not (
                    at.distinct_entities(run) and at.differ_by_name(t, members[0])):
                members.append(t)
                break
        else:
            out.append((key, [t]))
    return [m for _, m in out]


def chances(run: Any) -> dict[str, float]:
    """Each live piece's chance of being its group's answer, from every counted test (from the
    group's restart round on)."""
    s, (wk, wo) = run.state, _weights(run)
    gated = links_on(run) or bool(run.param("presence_gate", False))
    clusters = _clusters(run, counted(run))
    out: dict[str, float] = {}
    for g in s.groups:
        live = [h.id for h in ct._live(run, g)] + [h.id for h in dormant(run, g)]
        if not live:
            continue
        since = s.restart.get(g, 0)
        logp = dict.fromkeys(live, 0.0)
        for members in clusters:
            ts = [t for t in members if int(t.round) >= since]
            if not ts:
                continue
            if share_row_mode(run):
                logs = [share_row_logs(t, live, wk, wo, test_raise(run, t)) for t in ts]
                for p in live:
                    logp[p] += sum(lg[p] for lg in logs) / len(ts)
                continue
            if gated and row_mode(run):
                logs = [row_logs(run, t, live, *test_weights(run, t)) for t in ts]
                for p in live:
                    logp[p] += sum(lg[p] for lg in logs) / len(ts)
                continue
            if row_mode(run):
                logs = [row_logs(run, t, live, wk, wo) for t in ts]
                for p in live:
                    logp[p] += sum(lg[p] for lg in logs) / len(ts)
                continue
            for p in live:
                logp[p] += sum(effective_log(t, p, wk, wo, test_raise(run, t)) for t in ts) / len(ts)
        if run.param("score_tests", False):
            from sheldon.methods.sheldon import score_tests  # noqa: PLC0415

            temper = float(run.param("score_temper", 1.0))
            for p, v in score_tests.chance_logs(run, g, live).items():
                logp[p] += temper * v
        top = max(logp.values())
        e = {p: math.exp(v - top) for p, v in logp.items()}
        tot = sum(e.values())
        out |= {p: v / tot for p, v in e.items()}
    return out


def _leader(run: Any, g: str, ch: dict[str, float]) -> Any:
    live = ct._live(run, g)
    return max(live, key=lambda h: ch.get(h.id, 0.0)) if live else None


DORMANT = "dormant: "


def dormant(run: Any, group: str) -> list[Any]:
    """`bayes_dormant`: the group's pieces set aside because their chance fell far below the leader's. They keep
    their chance (every counted test still applies to them) but are hidden from the test writer and the runner."""
    return [h for h in run.state.pieces(group) if h.status == ct.SHELVED and (h.reason or "").startswith(DORMANT)]


def rebalance(run: Any) -> dict[str, list[str]]:
    """`bayes_dormant` > 0: a live piece under that fraction of its group's leader goes dormant; a dormant piece
    back at `bayes_revive` x the leader or more is live again. Never the leader and never "none of these"."""
    low = float(run.param("bayes_dormant", 0.0) or 0.0)
    if low <= 0:
        return {}
    high = max(low, float(run.param("bayes_revive", 2 * low)))
    s, ch, out = run.state, chances(run), {"dormant": [], "revived": []}
    for g in s.groups:
        lead = _leader(run, g, ch)
        if lead is None:
            continue
        top = ch.get(lead.id, 0.0)
        for h in dormant(run, g):
            if ch.get(h.id, 0.0) >= high * top:
                s.tested(h, run.round)
                h.reason = ""
                out["revived"].append(h.id)
        for h in ct._live(run, g):
            if h is lead or h.form == ct.NONE_FORM or ch.get(h.id, 0.0) >= low * top:
                continue
            s.shelve(h, f"{DORMANT}chance {ch.get(h.id, 0.0):.4f} under {low:g} x the leader "
                        f"{lead.subject or lead.id} ({top:.3f})", run.round)
            out["dormant"].append(h.id)
    if out["dormant"] or out["revived"]:
        run.ctx.trace.log("bayes.dormant", round=run.round, **out)
    return out


def revive(run: Any, h: Any) -> bool:
    """Make a dormant piece live again (a name test named it). False when it is not dormant."""
    if h.status != ct.SHELVED or not (h.reason or "").startswith(DORMANT):
        return False
    run.state.tested(h, run.round)
    h.reason = ""
    run.ctx.trace.log("bayes.dormant", round=run.round, dormant=[], revived=[h.id], by="name test")
    return True


def prune(run: Any) -> list[str]:
    """`bayes_prune` > 0: remove each live piece whose chance is below that fraction of its group's
    leader; never the leader and never "none of these"."""
    frac = float(run.param("bayes_prune", 0.0) or 0.0)
    if frac <= 0:
        return []
    s, ch, removed = run.state, chances(run), []
    for g in s.groups:
        lead = _leader(run, g, ch)
        if lead is None:
            continue
        top = ch.get(lead.id, 0.0)
        for h in ct._live(run, g):
            if h is lead or h.form == ct.NONE_FORM or ch.get(h.id, 0.0) >= frac * top:
                continue
            against = [t.observation for t in counted(run) if t.observation and any(
                r["id"] == t.fired and (h.id in r["rule_out"] or h.id in r["weaken"]) for r in rules_of(t))]
            s.reject(h, against, f"chance {ch.get(h.id, 0.0):.3f} fell below {frac:g} x the leader "
                                 f"{lead.subject or lead.id} ({top:.3f})", run.round)
            removed.append(h.id)
            run.ctx.trace.log("bayes.prune", round=run.round, group=g, piece=h.id,
                              chance=round(ch.get(h.id, 0.0), 4), leader=lead.id, leader_chance=round(top, 4))
    return removed


def widen(run: Any) -> list[str]:
    """`contender_widen: bayes`: mark each group whose "none of these" holds `bayes_widen_at` or
    more to reopen next round."""
    if ct.widen_mode(run) != "bayes":
        return []
    s, ch, at = run.state, chances(run), float(run.param("bayes_widen_at", 0.5))
    marked = []
    for g in s.groups:
        nones = [h.id for h in ct._live(run, g) if h.form == ct.NONE_FORM]
        share = sum(ch.get(n, 0.0) for n in nones)
        if nones and share >= at:
            s.reopen_now.add(g)
            marked.append(g)
            run.ctx.trace.log("bayes.widen", round=run.round, group=g, none_chance=round(share, 4), at=at)
    return marked


def pool(run: Any, g: str, ch: dict[str, float]) -> list[Any]:
    """The group's live pieces whose chance is at least `bayes_pool_ratio` (0.25) of its leader's."""
    lead = _leader(run, g, ch)
    if lead is None:
        return []
    floor = float(run.param("bayes_pool_ratio", 0.25)) * ch.get(lead.id, 0.0)
    return [h for h in ct._live(run, g) if ch.get(h.id, 0.0) >= floor]


def settled(run: Any) -> bool:
    """A run settles when every group's leader holds `bayes_settle`; with `bayes_settle_pool` N > 0, when every
    group's pool (`pool`) holds N pieces or fewer. Never while a group is reopened or led by an open range."""
    size = int(run.param("bayes_settle_pool", 0) or 0)
    if size > 0:
        return _pool_settled(run, size)
    s, ch, at = run.state, chances(run), float(run.param("bayes_settle", 0.9))
    for g in s.groups:
        lead = _leader(run, g, ch)
        if lead is None or lead.form == ct.NONE_FORM or ch.get(lead.id, 0.0) < at or g in s.reopen_now:
            return False
        if lead.form == "range" and not lead.precise:
            return False
    return bool(s.groups)


def _pool_settled(run: Any, size: int) -> bool:
    s, ch = run.state, chances(run)
    sizes = {}
    for g in s.groups:
        lead = _leader(run, g, ch)
        if lead is None or g in s.reopen_now or (lead.form == "range" and not lead.precise):
            return False
        sizes[g] = len(pool(run, g, ch))
        if sizes[g] > size:
            return False
    run.ctx.trace.log("bayes.pool_settled", round=run.round, sizes=sizes, size=size)
    return bool(s.groups)


def expected_r(run: Any) -> float:
    """The mean reliability of this run's checked tests, or `bayes_expect_r` before any (always, under
    `pick_fixed_r`, so that a round of unconfirmed tests cannot make every later test score near 0)."""
    if run.param("pick_fixed_r", False):
        return float(run.param("bayes_expect_r", 0.8))
    rs = [t.reliability for t in run.state.atests.values() if t.reliability >= 0]
    return sum(rs) / len(rs) if rs else float(run.param("bayes_expect_r", 0.8))


def _entropy(ps: list[float]) -> float:
    return -sum(p * math.log(p) for p in ps if p > 0)


def info_gain(run: Any, t: Any, ch: dict[str, float], r: float) -> float:
    """Expected drop in the entropy of the chances from running `t` (reliability r), summed over the
    groups its rules name."""
    from sheldon.methods.sheldon import atomic_tests as at  # noqa: PLC0415

    wk, wo = test_weights(run, t)[:2]
    wr = test_raise(run, t)
    gain = 0.0
    for g in at._groups_of(run, t):
        live = [h.id for h in ct._live(run, g)]
        tot = sum(ch.get(p, 0.0) for p in live)
        if not live or tot <= 0:
            continue
        pi = {p: ch.get(p, 0.0) / tot for p in live}
        lk = {p: blended(t, p, r, wk, wo, wr) for p in live}
        after = 0.0
        for rule in t.rules:
            o = rule["id"]
            po = sum(pi[p] * lk[p][o] for p in live)
            if po > 0:
                after += po * _entropy([pi[p] * lk[p][o] / po for p in live])
        gain += _entropy(list(pi.values())) - after
    return gain


def edge_cut(run: Any, t: Any, ch: dict[str, float], r: float) -> float:
    """`pick_score: edges`: the expected weight of the links between rival pieces that the test cuts, summed over
    the groups its rules name: for each pair of live pieces, chance x chance x (1 - the Bhattacharyya overlap of
    their outcome distributions). Once a group's leader holds `edges_leader_at`, only pairs with the leader count.
    Equivalence-class edge cutting (Golovin, Krause and Ray 2010) with one class per piece."""
    from sheldon.methods.sheldon import atomic_tests as at  # noqa: PLC0415

    wk, wo = test_weights(run, t)[:2]
    wr = test_raise(run, t)
    at_lead = float(run.param("edges_leader_at", 0.35))
    cut = 0.0
    for g in at._groups_of(run, t):
        live = [h.id for h in ct._live(run, g)]
        tot = sum(ch.get(p, 0.0) for p in live)
        if len(live) < 2 or tot <= 0:
            continue
        pi = {p: ch.get(p, 0.0) / tot for p in live}
        lk = {p: blended(t, p, r, wk, wo, wr) for p in live}
        lead = max(live, key=lambda p: pi[p])

        def apart(a: str, b: str) -> float:
            return 1.0 - sum(math.sqrt(lk[a][o] * lk[b][o]) for o in lk[a])

        if pi[lead] >= at_lead:
            cut += sum(pi[lead] * pi[q] * apart(lead, q) for q in live if q != lead)
            continue
        for i, a in enumerate(live):
            for b in live[i + 1:]:
                cut += pi[a] * pi[b] * apart(a, b)
    return cut


def snapshot(run: Any) -> dict[str, dict[str, float]]:
    """The chances by group, rounded, for the trace."""
    ch = chances(run)
    return {g: {h.id: round(ch.get(h.id, 0.0), 4) for h in ct._live(run, g)} for g in run.state.groups}
