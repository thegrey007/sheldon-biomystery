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

`score_templates` (with `item_templates`): a score test may score a whole template (the groups `T: item` that
one template of the list step made). The runner scores every value of every item with the same commands, and
code makes one row per item (`item_rows`), so one test informs every item of the template.
"""

from __future__ import annotations

import bisect
import collections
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


def templates_on(run: Any) -> bool:
    return enabled(run) and bool(run.param("score_templates", False))


def scores_group(t: Any, group: str) -> bool:
    """Whether score test `t` scores the pieces of `group`: its one group, or an item group of its template."""
    return t.score_group == group or group in (getattr(t, "score_items", None) or [])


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


def template_of(run: Any, name: str) -> list[str]:
    """The item groups of the template `name` (`score_templates`), or [] when it is not a template."""
    if not templates_on(run):
        return []
    return [g for g in run.state.templates.get(str(name or "").strip(), []) if g in run.state.groups]


def _item(group: str, template: str) -> str:
    return group[len(template) + 2:] if group.startswith(template + ": ") else group


def table_ids_on(run: Any) -> bool:
    """`score_table_ids`: the runner of a template score test sees each value with an id (v1, v2, ...) and heads
    the table with the ids, and is told that every number must be one the commands printed; the header is read by
    id, by name, or by a short name whose words fit one value only."""
    return templates_on(run) and bool(run.param("score_table_ids", False))


def columns_on(run: Any) -> bool:
    """`score_columns`: a template score table in which no item has two scored values is read down each value's
    column (`column_rows`)."""
    return templates_on(run) and bool(run.param("score_columns", False))


def template_values(run: Any, t: Any) -> list[str]:
    """Every value of the template's item groups, in group order then piece order, any status, "none of these"
    left out; the position in this list is the value's id (v1 is the first), so the ids do not move when a
    piece is removed."""
    from sheldon.methods.sheldon import contenders as ct  # noqa: PLC0415

    values: list[str] = []
    seen: set[str] = set()
    for g in t.score_items:
        for h in run.state.pieces(g):
            if h.form != ct.NONE_FORM and ct._norm(h.subject) and ct._norm(h.subject) not in seen:
                seen.add(ct._norm(h.subject))
                values.append(h.subject)
    return values


def items_text(run: Any, t: Any) -> str:
    """What the runner of a template score test scores: the items, and the values live in any of them (with
    their ids under `score_table_ids`)."""
    from sheldon.methods.sheldon import contenders as ct  # noqa: PLC0415

    values: list[str] = []
    for g in t.score_items:
        for h in candidates(run, g):
            if ct._norm(h.subject) not in {ct._norm(v) for v in values}:
                values.append(h.subject)
    items = [_item(g, t.score_group) for g in t.score_items]
    if table_ids_on(run):
        ids = {ct._norm(v): i for i, v in enumerate(template_values(run, t), 1)}
        shown = "; ".join(f"v{ids[ct._norm(v)]} = {v}" for v in values if ct._norm(v) in ids)
        return (f"Items ({len(items)}): " + ", ".join(items) + f"\n\nValues ({len(values)}), to score for every "
                f"item, each with its id: {shown}")
    return (f"Items ({len(items)}): " + ", ".join(items) + f"\n\nValues ({len(values)}), to score for every item: "
            + ", ".join(values))


_VALUE_ID = re.compile(r"\[?\s*v\s*(\d+)\s*\]?", re.I)


def header_value(header: str, values: list[str]) -> str:
    """The template value a table header cell names: by id (v3, [v3]), by its name, or by a short name of two or
    more words that all occur in exactly one value; "" when none fits."""
    from sheldon.methods.sheldon import contenders as ct  # noqa: PLC0415

    cell = str(header or "").strip()
    m = _VALUE_ID.fullmatch(cell)
    if m and 1 <= int(m.group(1)) <= len(values):
        return values[int(m.group(1)) - 1]
    for v in values:
        if ct._norm(v) == ct._norm(cell):
            return v
    words = set(re.findall(r"[a-z0-9]+", cell.lower()))
    if len(words) >= 2:
        fits = [v for v in values if words <= set(re.findall(r"[a-z0-9]+", v.lower()))]
        if len(fits) == 1:
            return fits[0]
    return ""


def column_rows(scores: dict[str, dict[str, float]], value_of: dict[str, str],
                better: str) -> tuple[dict[str, float], float]:
    """Rows from a table read down each value's column (group -> piece id -> score, one value per item): within a
    column of 2 or more items, scores are signed so that higher fits better, the noise scale is 1.4826 x their
    median absolute deviation (their standard deviation when that is 0), and an item whose gap below the
    column's best is at least sqrt(2 ln n) x sqrt(2) x scale puts that value at 0; the rest keep 1. Returns
    (piece id -> weight, the mean scale over the columns)."""
    sign = -1.0 if better == "lower" else 1.0
    by_value: dict[str, dict[str, float]] = collections.defaultdict(dict)
    for row in scores.values():
        for p, v in row.items():
            by_value[value_of.get(p, p)][p] = sign * v
    out: dict[str, float] = {}
    scales = []
    for col in by_value.values():
        if len(col) < 2:
            out.update(dict.fromkeys(col, 1.0))
            continue
        xs = list(col.values())
        med = statistics.median(xs)
        scale = 1.4826 * statistics.median(abs(x - med) for x in xs) or statistics.pstdev(xs)
        if scale <= 0:
            out.update(dict.fromkeys(col, 1.0))
            continue
        scales.append(scale)
        top, cut = max(xs), math.sqrt(2 * math.log(len(xs)))
        out.update({p: 0.0 if (top - x) / (math.sqrt(2) * scale) >= cut else 1.0 for p, x in col.items()})
    return out, (sum(scales) / len(scales) if scales else 0.0)


def _lower_quartile(values: list[float]) -> float:
    xs = sorted(values)
    at = 0.25 * (len(xs) - 1)
    lo = int(at)
    return xs[lo] + (at - lo) * (xs[min(lo + 1, len(xs) - 1)] - xs[lo])


def value_baselined(scores: dict[str, dict[str, float]], value_of: dict[str, str],
                    better: str) -> dict[str, dict[str, float]]:
    """`score_value_baseline`: each score, signed so that higher fits better, minus the same value's lower
    quartile over the items that scored it. The quartile stands for the value's level in items that do not hold
    it, so a value that scores high in every item (a large or broadly expressed set) gains nothing; this holds
    while each value is absent from at least a quarter of the items. A value scored in one item only keeps its
    score."""
    sign = -1.0 if better == "lower" else 1.0
    by_value: dict[str, list[float]] = collections.defaultdict(list)
    for row in scores.values():
        for p, v in row.items():
            by_value[value_of.get(p, p)].append(sign * v)
    base = {k: _lower_quartile(vs) for k, vs in by_value.items() if len(vs) >= 2}
    return {g: {p: sign * v - base.get(value_of.get(p, p), 0.0) for p, v in row.items()}
            for g, row in scores.items()}


def is_item_blind(scores: dict[str, dict[str, float]], value_of: dict[str, str]) -> bool:
    """True when 2 or more items are scored and every value scored in 2 or more items has the same score in each
    of them: the test does not tell the items apart, so its row is evidence on which values the answer uses."""
    by_value: dict[str, list[float]] = collections.defaultdict(list)
    for row in scores.values():
        for p, v in row.items():
            by_value[value_of.get(p, p)].append(v)
    shared = [vs for vs in by_value.values() if len(vs) >= 2]
    if len(scores) < 2 or not shared:
        return False
    size = max(abs(v) for vs in shared for v in vs) or 1.0
    return all(max(vs) - min(vs) <= 1e-9 * size for vs in shared)


def item_rows(scores: dict[str, dict[str, float]], value_of: dict[str, str], better: str,
              mode: str = "outlier", value_baseline: bool = False) -> tuple[dict[str, float], float]:
    """One row per item from an items-by-values score matrix (group -> piece id -> score); returns (piece id ->
    weight, the noise scale used).

    With `value_baseline`, the scores are first `value_baselined`. Each item's scores are then centred on that
    item's median. The noise scale is the spread of the centred scores
    that the test puts on the same value (each item's best), 1.4826 x their median absolute deviation from that
    value's median, pooled over the values; so a row whose scores differ by less than items with the same best
    value differ from each other does not count as clear. A gap below the item's best is in units of sqrt(2) x
    scale (the spread of a difference of two scores). Under `outlier`, values whose gap is at least sqrt(2 ln K)
    go to 0 and the rest keep 1 (all 1 when none is that far); else w = erfc(gap / sqrt(2))."""
    sign = -1.0 if better == "lower" else 1.0
    if value_baseline:
        scores, sign = value_baselined(scores, value_of, better), 1.0
    centred: dict[str, dict[str, float]] = {}
    for g, row in scores.items():
        if len(row) >= 2:
            med = statistics.median(row.values())
            centred[g] = {p: sign * (v - med) for p, v in row.items()}
    same: dict[str, list[float]] = collections.defaultdict(list)
    for row in centred.values():
        top = max(row.values())
        best = [p for p, v in row.items() if v == top]
        if len(best) == 1:
            same[value_of.get(best[0], best[0])].append(top)
    dev = [abs(v - statistics.median(vs)) for vs in same.values() if len(vs) >= 2 for v in vs]
    scale = 1.4826 * statistics.median(dev) if len(dev) >= 3 else 0.0
    every = [v for row in centred.values() for v in row.values()]
    if scale <= 0 and every:
        scale = 1.4826 * statistics.median(abs(v) for v in every)
    if scale <= 0 and len(every) >= 2:
        scale = statistics.pstdev(every)
    out: dict[str, float] = {}
    for g, row in scores.items():
        c = centred.get(g)
        if c is None or scale <= 0:
            out.update(dict.fromkeys(row, 1.0))
            continue
        top = max(c.values())
        gap = {p: (top - v) / (math.sqrt(2) * scale) for p, v in c.items()}
        if mode == "outlier":
            cut = math.sqrt(2 * math.log(len(c)))
            far = {p for p, x in gap.items() if x >= cut}
            out.update({p: (0.0 if p in far else 1.0) for p in c})
        else:
            out.update({p: math.erfc(x / math.sqrt(2)) for p, x in gap.items()})
    return out, scale


def _printed_numbers(printed: str) -> list[float]:
    out = []
    for m in re.finditer(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", printed):
        try:
            out.append(float(m.group()))
        except ValueError:
            continue
    return sorted(out)


def _in_printed(value: float, numbers: list[float]) -> bool:
    """`_number_printed` on numbers read once: a printed number within 1% of `value`."""
    tol = max(abs(value) * 0.01, 1e-9)
    i = bisect.bisect_left(numbers, value - tol)
    return i < len(numbers) and numbers[i] <= value + tol


def _cells(line: str, sep: str) -> list[str]:
    if sep == "|":
        return [c.strip() for c in line.strip().strip("|").split("|")]
    if sep == "  ":
        return [c.strip() for c in re.split(r"\s{2,}", line.strip())]
    return [c.strip() for c in line.split(sep)]


def table_entries(text: str) -> list[tuple[str, str, float]]:
    """The (item, value, score) entries of a score table: a header line that names the values after a first
    cell, then one line per item with its scores. Cells are split by the first of tab, `|` or comma found in the
    header line, else by runs of 2 or more spaces; separator lines and cells that are not finite numbers are
    skipped."""
    lines = [ln for ln in str(text or "").splitlines() if ln.strip() and not re.fullmatch(r"[\s|:+=-]+", ln)]
    if len(lines) < 2:
        return []
    sep = next((s for s in ("\t", "|", ",") if s in lines[0]), "  ")
    values = _cells(lines[0], sep)[1:]
    out: list[tuple[str, str, float]] = []
    for ln in lines[1:]:
        cells = _cells(ln, sep)
        if not cells or not cells[0]:
            continue
        for value, cell in zip(values, cells[1:]):
            try:
                x = float(cell)
            except ValueError:
                continue
            if value and math.isfinite(x):
                out.append((cells[0], value, x))
    return out


def apply_items(run: Any, t: Any, out: Any, retrievals: list[Any]) -> None:
    """A template score test's answer: keep each (item, value, score) of the form's table that names an item of
    the template and a live piece of that item's group (and, under `denoise_code_check`, a number its commands
    printed), then build one row per item (`item_rows`); under `score_columns`, a table in which no item is scored
    on two values is read down its columns (`column_rows`)."""
    from sheldon.methods.sheldon import atomic_tests as at  # noqa: PLC0415
    from sheldon.methods.sheldon import contenders as ct  # noqa: PLC0415

    by_item = {ct._norm(_item(g, t.score_group)): g for g in t.score_items}
    check = bool(run.param("denoise_code_check", False))
    numbers = _printed_numbers("\n".join(r.result.render(limit=200_000) for r in retrievals)) if check else []
    values = template_values(run, t) if table_ids_on(run) else []
    kept: dict[str, dict[str, float]] = {}
    dropped = unprinted = 0
    for item, name, value in table_entries(getattr(out, "score_table", "")):
        g = by_item.get(ct._norm(item))
        live = {h.id for h in candidates(run, g)} if g else set()
        if values:
            name = header_value(name, values) or name
        pid = name if name in live else ""
        if g and not pid:
            got, is_live = at.match(run, g, name)
            pid = got if got in live and is_live else ""
        if pid and check and not _in_printed(value, numbers):
            unprinted += 1
        if not pid or (check and not _in_printed(value, numbers)):
            dropped += 1
            continue
        kept.setdefault(g, {})[pid] = value
    hyps = run.state.hypotheses
    value_of = {p: ct._norm(hyps[p].subject) for row in kept.values() for p in row}
    by_column = columns_on(run) and len(kept) >= 2 and not any(len(row) >= 2 for row in kept.values())
    blind = bool(run.param("item_blind_keeps_scores", False)) and is_item_blind(kept, value_of)
    if by_column:
        rows, scale = column_rows(kept, value_of, t.better)
    else:
        rows, scale = item_rows(kept, value_of, t.better,
                                "outlier" if run.param("score_row", "tail") == "outlier" else "tail",
                                value_baseline=bool(run.param("score_value_baseline", False)) and not blind)
    t.scores = {p: v for row in kept.values() for p, v in row.items()}
    t.score_row = rows
    t.absent = []
    t.printed = bool(t.scores)
    t.fired = ""
    t.status = "done" if any(len(row) >= 2 for row in kept.values()) or (by_column and scale > 0) else "unclear"
    best = []
    for g in t.score_items:
        row = kept.get(g, {})
        ones = [p for p in row if rows.get(p) == 1.0]
        if by_column and row:
            best.append(f"{_item(g, t.score_group)}: " + ", ".join(
                f"{hyps[p].subject} {'kept' if rows.get(p) == 1.0 else 'far below the best item'}" for p in row))
            continue
        if len(row) < 2:
            best.append(f"{_item(g, t.score_group)}: not scored")
        elif len(ones) == len(row):
            best.append(f"{_item(g, t.score_group)}: no clear best")
        else:
            best.append(f"{_item(g, t.score_group)}: " + " or ".join(hyps[p].subject for p in ones))
    t.answer = "; ".join(best)
    run.ctx.trace.log("score_tests.item_scored", round=run.round, test=t.id, template=t.score_group,
                      better=t.better, items=len(t.score_items), scored=len(kept), entries=len(t.scores),
                      dropped=dropped, scale=round(scale, 6),
                      clear=sum(1 for g in kept if any(rows.get(p) == 0.0 for p in kept[g])),
                      **({"unprinted": unprinted} if check else {}), **({"by_column": True} if by_column else {}),
                      **({"item_blind": True} if blind else {}))


def apply(run: Any, t: Any, out: Any, retrievals: list[Any]) -> None:
    """Keep each reported score that names a live piece of the group (by id or by its value) and, under
    `denoise_code_check`, that the test's own commands printed; build the row from those."""
    from sheldon.methods.sheldon import atomic_tests as at  # noqa: PLC0415

    if t.better == "name":
        apply_name(run, t, out)
        return
    if getattr(t, "score_items", None):
        apply_items(run, t, out, retrievals)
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
    tests = [t for t in s.atests.values() if is_score(t) and scores_group(t, group) and t.status == "done"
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


def need_item_scores(out: Any) -> str | None:
    if len(table_entries(getattr(out, "score_table", ""))) >= 2:
        return None
    return ("the score table has fewer than two scores. Give it tab-separated: a header line with the word item "
            "and then the values as listed, then one line per item with the item as listed and its score for "
            "each value, as the commands printed it.")
