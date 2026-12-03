"""Score tests (`score_tests: true`, needs `contender_update: bayes` and `bayes_score: row`).

A score test computes one number for every live piece of one group by the same commands (the runner is shown
the piece values, not their rationales). Code turns the numbers into a row: a piece's distance from the best
score, in robust units of the spread (1.4826 x the median absolute deviation), gives w = 2 (1 - Phi(z)), the
two-sided normal tail. A name test (`names_candidate`) computes the answer over all the data without seeing the
pieces; code matches the name to a piece (or lists it as a new piece, at most `name_new_max` per group) and its
row keeps that piece at 1 and puts the other named pieces at 0.

Tests of the same quantity (`measures`) are one method; their rows are averaged in log space. Across methods,
`score_combine: max` keeps a piece's most favourable row (floored at `score_floor_one` for one method and at
`score_floor_two` for two or more); `score_combine: sum` multiplies the methods' rows, each floored at
`score_floor_one`, so one method costs a piece at most that factor and agreeing methods add up.
"""

from __future__ import annotations

import math
import re
import statistics
from typing import Any

#: The pick runs a score test before any rule test.
PRIORITY = 100.0


def enabled(run: Any) -> bool:
    return bool(run.param("score_tests", False))


def absent_on(run: Any) -> bool:
    """`score_absent: keep | median`: a score test reports the data rows behind each score; a piece with 0 rows
    has no score and the final step is told the data has no rows for it. Under `keep` the test cannot count
    against such a piece (factor 1); under `median` it counts as a typical piece of the test."""
    return str(run.param("score_absent", "") or "") in ("keep", "median")


def is_score(t: Any) -> bool:
    return bool(getattr(t, "score_group", ""))


def candidates(run: Any, group: str) -> list[Any]:
    from sheldon.methods.sheldon import contenders as ct  # noqa: PLC0415

    return [h for h in ct._live(run, group) if h.form != ct.NONE_FORM]


def markers_on(run: Any) -> bool:
    """`score_markers` (needs `score_tests`): a score test may list, for every live piece of its group, the
    features that piece predicts; the runner scores each piece by the share of its features the data show. This
    gives a score to pieces whose fit to the data rests on what is known of each, not on a value they state."""
    return enabled(run) and bool(run.param("score_markers", False))


def markers_of(run: Any, group: str, draft: Any) -> dict[str, list[str]]:
    """Piece id -> its listed features (stripped, duplicates dropped), for the live named pieces of `group` only."""
    if not markers_on(run):
        return {}
    live = {h.id for h in candidates(run, group)}
    out: dict[str, list[str]] = {}
    for m in getattr(draft, "markers", None) or []:
        pid = str(getattr(m, "piece", "") or "").strip()
        if pid in live:
            feats = [str(f).strip() for f in (getattr(m, "features", None) or []) if str(f).strip()]
            out[pid] = list(dict.fromkeys(out.get(pid, []) + feats))
    return out


def candidates_text(run: Any, group: str, markers: dict[str, list[str]] | None = None) -> str:
    rows = []
    for h in candidates(run, group):
        feats = (markers or {}).get(h.id)
        rows.append(f"- {h.id}: {h.subject}" + (f" (features: {'; '.join(feats)})" if feats else ""))
    return "\n".join(rows)


def outlier_row(scores: dict[str, float], better: str) -> dict[str, float]:
    """`score_row: outlier`: z = distance from the median score toward the better side, in units of 1.4826 x MAD.
    The pieces with z at or above sqrt(2 ln K), about where the best of K scores with no real effect lands, keep
    1 and the rest go to 0 (floored later); when no piece reaches it, the test tells nothing (all 1)."""
    vals = list(scores.values())
    if len(vals) < 3:
        return dict.fromkeys(scores, 1.0)
    med = statistics.median(vals)
    scale = 1.4826 * statistics.median(abs(v - med) for v in vals) or statistics.pstdev(vals)
    if scale <= 0:
        return dict.fromkeys(scores, 1.0)
    cut = math.sqrt(2 * math.log(len(vals)))
    sign = -1.0 if better == "lower" else 1.0
    z = {p: sign * (v - med) / scale for p, v in scores.items()}
    if max(z.values()) < cut:
        return dict.fromkeys(scores, 1.0)
    return {p: (1.0 if z[p] >= cut else 0.0) for p in scores}


def row_from_scores(scores: dict[str, float], better: str) -> dict[str, float]:
    """w = 2 (1 - Phi(|best - s| / scale)), scale = 1.4826 x MAD of the scores (the standard deviation when the
    MAD is 0); all 1 when the scores do not spread."""
    if len(scores) < 2:
        return dict.fromkeys(scores, 1.0)
    vals = list(scores.values())
    best = max(vals) if better != "lower" else min(vals)
    med = statistics.median(vals)
    scale = 1.4826 * statistics.median(abs(v - med) for v in vals)
    if scale <= 0:
        scale = statistics.pstdev(vals)
    if scale <= 0:
        return dict.fromkeys(scores, 1.0)
    return {p: math.erfc(abs(best - v) / scale / math.sqrt(2)) for p, v in scores.items()}


def _number_printed(value: float, printed: str) -> bool:
    for m in re.finditer(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", printed):
        try:
            x = float(m.group())
        except ValueError:
            continue
        if math.isclose(x, value, rel_tol=0.01, abs_tol=1e-9):
            return True
    return False


def first_named(run: Any, group: str, answer: str) -> tuple[str, bool]:
    """The piece of `group` whose value the answer names first (exact match first; among pieces with the same
    value, a live one): (id, live); ("", False) when it names none."""
    from sheldon.methods.sheldon import contenders as ct  # noqa: PLC0415

    a = ct._norm(answer)
    pieces = [h for h in run.state.pieces(group) if h.form != ct.NONE_FORM and ct._norm(h.subject)]
    if not a or not pieces:
        return "", False
    exact = [h for h in pieces if ct._norm(h.subject) == a]
    if exact:
        h = min(exact, key=lambda h: (h.status == ct.SHELVED, h.id))
        return h.id, h.status != ct.SHELVED
    found = []
    for h in pieces:
        m = re.search(rf"\b{re.escape(ct._norm(h.subject))}\b", a)
        if m:
            found.append((m.start(), -len(ct._norm(h.subject)), h.status == ct.SHELVED, h.id, h))
    if not found:
        return "", False
    h = min(found)[-1]
    return h.id, h.status != ct.SHELVED


def apply_name(run: Any, t: Any, out: Any) -> None:
    """A name test's answer: the piece it names keeps 1, every other live named piece goes to 0. A name that
    matches no piece is listed as a new piece of the group (at most `name_new_max` per group)."""
    from sheldon.methods.sheldon import atomic_tests as at  # noqa: PLC0415
    from sheldon.methods.sheldon import contenders as ct  # noqa: PLC0415

    name = str(out.answer or "").strip()
    unclear = ct._norm(out.rule) == "unclear" or not name
    pid, live = ("", False) if unclear else first_named(run, t.score_group, name)
    if not pid and not unclear:
        name = re.split(r"[.;,(\n]", name, maxsplit=1)[0].strip() or name
    if pid and not live:
        from sheldon.methods.sheldon import bayes  # noqa: PLC0415

        live = bayes.revive(run, run.state.hypotheses[pid])
    added = ""
    if not unclear and not pid:
        made = [h for h in run.state.pieces(t.score_group) if h.statement.startswith("Named by test ")]
        if len(name) <= 80 and len(made) < int(run.param("name_new_max", 3)):
            h = ct._piece(run, t.score_group, f"Named by test {t.id}: {name}", name, "value", False,
                          f"a name test returned {name}, which matched no listed piece")
            if h is not None:
                pid, live, added = h.id, True, h.id
    t.answer, t.fired = name, ""
    ranked = set()
    if pid and live and run.param("name_ranking", False):
        # every live piece in the reported top of the ranking ties with the first: the test does not split them
        for e in (getattr(out, "ranking", None) or [])[:10]:
            got, is_live = first_named(run, t.score_group, str(getattr(e, "name", "") or ""))
            if got and is_live:
                ranked.add(ct._norm(run.state.hypotheses[got].subject))
    if pid and live:
        same = {ct._norm(run.state.hypotheses[pid].subject)} | ranked
        t.scores = {h.id: (1.0 if h.id == pid or ct._norm(h.subject) in same else 0.0)
                    for h in candidates(run, t.score_group)}
        t.score_row = dict(t.scores)
        t.status = "done"
    else:
        t.scores, t.score_row = {}, {}
        t.status = "unclear" if unclear else "done"
    t.printed = bool(t.scores)
    run.ctx.trace.log("score_tests.named", round=run.round, test=t.id, group=t.score_group, answer=name[:200],
                      piece=pid, live=live, added=added)


def apply(run: Any, t: Any, out: Any, retrievals: list[Any]) -> None:
    """Keep each reported score that names a live piece of the group (by id or by its value) and, under
    `denoise_code_check`, that the test's own commands printed; build the row from those."""
    from sheldon.methods.sheldon import atomic_tests as at  # noqa: PLC0415

    if t.better == "name":
        apply_name(run, t, out)
        return
    live = {h.id: h for h in candidates(run, t.score_group)}
    printed = "\n".join(r.result.render(limit=200_000) for r in retrievals)
    check = bool(run.param("denoise_code_check", False))
    kept, dropped, absent = {}, [], []
    for e in getattr(out, "scores", None) or []:
        name = str(e.candidate).strip()
        pid = name if name in live else ""
        if not pid:
            got, is_live = at.match(run, t.score_group, name)
            pid = got if got in live and is_live else ""
        if absent_on(run) and pid and int(getattr(e, "rows", -1)) == 0:
            absent.append(pid)
            continue
        try:
            value = float(e.score)
        except (TypeError, ValueError):
            value = math.nan
        if not pid or math.isnan(value) or (check and not _number_printed(value, printed)):
            dropped.append(name)
            continue
        kept[pid] = value
    t.scores = kept
    t.absent = absent
    t.score_row = (outlier_row if run.param("score_row", "tail") == "outlier" else row_from_scores)(kept, t.better)
    t.printed = bool(kept)
    t.fired = ""
    t.status = "done" if len(kept) >= 2 else "unclear"
    order = sorted(kept, key=lambda p: -kept[p] if t.better != "lower" else kept[p])
    t.answer = "; ".join(f"{live[p].subject} = {kept[p]:g}" for p in order)
    if absent:
        t.answer += "; no data rows for: " + ", ".join(live[p].subject for p in absent)
    run.ctx.trace.log("score_tests.scored", round=run.round, test=t.id, group=t.score_group, better=t.better,
                      scores=kept, row={p: round(w, 4) for p, w in t.score_row.items()}, dropped=dropped,
                      absent=absent)


def chance_logs(run: Any, group: str, live: list[str]) -> dict[str, float]:
    """Each live piece's log factor from the counted score tests of this group (from its restart round on)."""
    from sheldon.methods.sheldon import atomic_tests as at  # noqa: PLC0415

    s = run.state
    since = s.restart.get(group, 0)
    tests = [t for t in s.atests.values() if is_score(t) and t.score_group == group and t.status == "done"
             and len(t.score_row) >= 2 and int(t.round) >= since]
    methods: list[tuple[str, list[Any]]] = []
    for t in tests:
        key = at.measure_key(t)
        if t.better == "name" and run.param("name_ranking", False):
            # name tests of a group read the top of similar rankings: they count as one method
            key = "name test"
            hit = next((m for k, m in methods if k == key), None)
            if hit is not None:
                hit.append(t)
            else:
                methods.append((key, [t]))
            continue
        for k, members in methods:
            if at.same_measure(k, key):
                members.append(t)
                break
        else:
            methods.append((key, [t]))
    one = float(run.param("score_floor_one", 0.3))
    two = float(run.param("score_floor_two", 0.02))
    out = {}
    summed = run.param("score_combine", "max") == "sum"
    keep_absent = str(run.param("score_absent", "") or "") == "keep"
    for p in live:
        per_method = []
        for _, members in methods:
            rows = [t.score_row[p] for t in members if p in t.score_row]
            if not rows and keep_absent and any(p in getattr(t, "absent", []) for t in members):
                # the method found no data for this piece, so it cannot count against it
                rows = [1.0]
            if not rows and summed:
                # a piece the method did not score counts as a typical piece of that method
                rows = [statistics.median(max(w, one) for w in t.score_row.values()) for t in members]
            if rows:
                per_method.append(math.exp(sum(math.log(max(w, 1e-12)) for w in rows) / len(rows)))
        if not per_method:
            out[p] = 0.0
            continue
        if run.param("score_combine", "max") == "sum":
            out[p] = sum(math.log(max(w, one)) for w in per_method)
            continue
        floor = one if len(per_method) == 1 else two
        out[p] = math.log(max(max(per_method), floor))
    return out


def need_scores(out: Any) -> str | None:
    if len(getattr(out, "scores", None) or []) >= 2:
        return None
    return ("the form has fewer than two scores. Give the score of every listed piece the commands scored, "
            "by its id, with the number they printed.")
