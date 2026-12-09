"""`contenders: true`: list every answer the task could have, then test the
atomic claims that remove the most of them, round after round.

    round 1    CONTENDERS  the answer's blanks (rival groups) and every piece that
                           could fill each, a very wide net; "none of these" per group
    each round CLAIMS      atomic claims, each with one test and what every live
                           piece expects it to show (true / false / -)
               PICK        code: the k claims sure to remove the most pieces; with
                           `contender_set`, the set of k expected to remove the most
               TEST        one call per claim, in parallel, blind to the pieces
               DENOISE     the existing check tiers each result (no judge)
               WHITTLE     code: a robust result rejects the pieces it went against
    stop       every group has one live piece, not "none of these", ranges fine enough
    later      CONTENDERS again only when a group has only "none of these" left or a
               live range is not yet as fine as asked

A piece is an ordinary `Hypothesis` (statement, `subject` = its value,
`group`, `form`, `precise`), live while `tested` and removed by `State.reject`,
so counts, ranking, the reject marks and finalize work as they are. Replaces
explore, select, candidate analysis, comparative analysis and exploit; keeps
the plan, the budget, the denoise tiers and finalize. Staged mode only.

No prompt text here gives a worked example from any domain.
"""

from __future__ import annotations

import asyncio
import builtins
import math
import os
import re
from typing import Any

from sheldon.core.types import Usage
from sheldon.methods.sheldon.schemas import (
    SUBMIT_CLAIM_RESULT,
    SUBMIT_CLAIMS,
    SUBMIT_CLAIMS_GRADED,
    SUBMIT_CONTENDERS,
    SUBMIT_CONTENDERS_BACK,
    SUBMIT_CONTENDERS_KIND,
    SUBMIT_CONTENDERS_KIND_BACK,
    SUBMIT_EXPECTS_CHECK,
    ClaimResultOut,
    ClaimsOut,
    ClaimsOutGraded,
    ContendersOut,
    ContendersOutBack,
    ContendersOutKind,
    ContendersOutKindBack,
    ExpectsCheckOut,
    with_methods,
    with_sets,
)
from sheldon.methods.sheldon.state import SHELVED
from sheldon.methods.stage import Prompt

NONE_FORM = "none"


def enabled(run: Any) -> bool:
    return bool(run.param("contenders", False))


def configure(run: Any) -> None:
    """Set the switch; refuse what it cannot run with, before anything is spent."""
    s = run.state
    s.contenders_on = enabled(run)
    if not s.contenders_on:
        return
    clash = []
    if str(run.param("mode", "staged")) != "staged":
        clash.append("mode: session")
    if str(run.param("select_mode", "default")) != "default":
        clash.append("select_mode")
    clash += [k for k in ("exploit_split", "assumptions", "predictions", "prove_disprove", "atomic")
              if run.param(k, False)]
    if s.attached:
        clash.append("observations: attached")
    if not s.denoise_on:
        clash.append("denoise off (pieces are removed only on robust results)")
    if run.param("expects_check", False) and not grades(run):
        clash.append("expects_check without expect_grades")
    if run.param("atomic_tests", False):
        if not set_mode(run):
            clash.append("atomic_tests without contender_set")
        if run.param("expects_check", False):
            clash.append("atomic_tests with expects_check")
    bayes = str(run.param("contender_update", "strikes")).lower() == "bayes"
    if bayes and not run.param("atomic_tests", False):
        clash.append("contender_update: bayes without atomic_tests")
    if widen_mode(run) == "bayes" and not (bayes and run.param("contender_none", True)):
        clash.append("contender_widen: bayes without contender_update: bayes and contender_none")
    if str(run.param("finalize", "ranked")) == "contenders" and not bayes:
        clash.append("finalize: contenders without contender_update: bayes")
    if run.param("rule_judge", False) and not bayes:
        clash.append("rule_judge without contender_update: bayes")
    if run.param("rule_judge", False) and str(run.param("rule_judge")).lower() not in ("rewrite", "dials", "row"):
        clash.append("rule_judge other than rewrite, dials or row")
    if str(run.param("rule_judge", "") or "").lower() == "row" and \
            str(run.param("bayes_score", "share")) not in ("row", "share_row"):
        clash.append("rule_judge: row without bayes_score: row or share_row")
    if str(run.param("pick_score", "removal")) in ("info", "edges") and not bayes:
        clash.append(f"pick_score: {run.param('pick_score')} without contender_update: bayes")
    for k in ("test_links", "presence_gate", "denoise_code_check", "score_tests"):
        if run.param(k, False) and not (bayes and str(run.param("bayes_score", "share")) == "row"):
            clash.append(f"{k} without contender_update: bayes and bayes_score: row")
    unknown = [c for c in (run.param("contender_checks", None) or []) if c not in LIST_CHECKS]
    if unknown:
        clash.append(f"contender_checks naming {', '.join(map(str, unknown))} (known: {', '.join(LIST_CHECKS)})")
    if clash:
        raise ValueError(f"sheldon: contenders cannot run with {', '.join(clash)}")
    run.ctx.trace.log("contenders.on")


def widen_mode(run: Any) -> str:
    """`contender_widen`: "" (off), "small" (true: reopen a group down to one named piece, and
    after a conflict), "evidence" (reopen only when the results go against the list) or "bayes"
    (reopen when "none of these" holds `bayes_widen_at` of the chance; the list restarts)."""
    v = run.param("contender_widen", False)
    if not v:
        return ""
    v = str(v).lower()
    return v if v in ("evidence", "bayes") else "small"


def sets(run: Any) -> bool:
    """`contender_sets`: a piece may be a set, a rule computed on the data that keeps many candidates;
    a set is never final and is narrowed in later rounds like a range. Off: a set piece is a value."""
    return bool(run.param("contender_sets", False))


def final_check(run: Any) -> bool:
    """`final_check`: before the loop stops on one piece per group, each last piece must have survived a
    robust test that could have removed it; a group whose last piece has not is listed again once, for
    pieces of other kinds, as if the answer were "none of these". Atomic tests only."""
    return bool(run.param("final_check", False)) and bool(run.param("atomic_tests", False))


def check_final(run: Any, last_round_next: bool = False) -> list[str]:
    """`final_check`: the groups reopened now because no live named piece has a test in its favour.
    It runs when the loop has settled, and before the last round (`last_round_next`), when a run
    that never settles would otherwise answer with a piece no test could have removed."""
    from sheldon.methods.sheldon import atomic_tests  # noqa: PLC0415

    s, opened = run.state, []
    if not final_check(run) or not (settled(run) or last_round_next):
        return opened
    for g in s.groups:
        named = [h for h in _live(run, g) if h.form != NONE_FORM]
        if g not in s.final_reopened and not any(atomic_tests.corroborated(run, h.id) for h in named):
            s.final_reopened.add(g)
            s.reopen_now.add(g)
            opened.append(g)
    if opened:
        run.ctx.trace.log("contenders.final_check", round=run.round, reopened=opened)
    return opened


def fixed_list(run: Any) -> bool:
    """`contender_fixed_list`: the round-1 list is final. It holds only named values (a range or set is sent
    back once), no list step runs after round 1, and pieces only leave."""
    return bool(run.param("contender_fixed_list", False))


def explore_on(run: Any) -> bool:
    """`list_explore`: the round-1 list step analyses the data first (at least `list_methods` methods, each with
    its answer in `methods`) and lists at most `list_max` best guesses per group."""
    return bool(run.param("list_explore", False))


def list_max(run: Any) -> int:
    return int(run.param("list_max", 20))


def list_methods(run: Any) -> int:
    return int(run.param("list_methods", 3))


def _open_piece(h: Any) -> bool:
    """A piece a later round must narrow: a range not yet fine enough, or any set."""
    return (h.form == "range" and not h.precise) or h.form == "set"


def kinds(run: Any) -> int:
    """`contender_kinds`: how many kinds of answer each group must span (0: off)."""
    return int(run.param("contender_kinds", 0) or 0)


def first_solve_on(run: Any) -> bool:
    """`contender_first_solve`: one direct solve runs before the first list, and its answer is a piece."""
    return bool(run.param("contender_first_solve", False))


FIRST_SOLVE_END = "End with one line that starts with `Final answer:` and holds only the answer, with no reasons."
_FINAL_LINE = re.compile(r"^[\s*_#>-]*final answer[\s*_]*:[\s*_]*(.+?)[\s*_]*$", re.I | re.M)


def first_solve_answer(text: str) -> str:
    """The answer on the last `Final answer:` line of a first solve, or ""."""
    found = _FINAL_LINE.findall(str(text or ""))
    return found[-1].strip()[:400] if found else ""


async def first_solve(run: Any) -> Usage:
    """Runs one direct solve of the task and keeps its answer in `state.first_solve`."""
    from sheldon.methods.base import answer_from_text, ask  # noqa: PLC0415
    from sheldon.methods.direct import SYSTEM, build_prompt  # noqa: PLC0415

    prompt = f"{build_prompt(run.task, run.ctx, False)}\n\n{FIRST_SOLVE_END}"
    text, usage = await ask(run.ctx, prompt, system=SYSTEM, tag="first_solve",
                            max_tool_calls=run.param("first_solve_calls", None))
    run.state.first_solve = first_solve_answer(text) or str(answer_from_text(run.ctx, run.task, text) or "")[:400].strip()
    run.ctx.trace.log("contenders.first_solve", answer=run.state.first_solve[:300], chars=len(text))
    return usage


def grades(run: Any) -> bool:
    """`expect_grades`: expectations are strong / lean, and a lean miss is a strike."""
    return bool(run.param("expect_grades", False))


def set_mode(run: Any) -> bool:
    """`contender_set`: write more claims, pick the set of k expected to remove the most pieces."""
    return bool(run.param("contender_set", False))


def odds(run: Any) -> str:
    """`contender_odds`: equal (every live piece equally likely) or evidence (weights from robust results)."""
    return "evidence" if str(run.param("contender_odds", "equal")) == "evidence" else "equal"


_LEAN = ("lean", "likely")  # "likely" / "must": the earlier spellings, still read


def _side(e: str) -> str:
    """The result an expectation predicts: "true", "false", or "" for "–"."""
    e = str(e or "")
    return "true" if e.endswith("true") else "false" if e.endswith("false") else ""


def _firm(e: str) -> bool:
    """A firm expectation removes on one robust miss: "strong ..." when graded,
    and every true / false when not."""
    return bool(_side(e)) and not str(e).startswith(_LEAN)


def _level(e: str) -> str:
    """"strong", "lean" or "" (no view); an ungraded true / false is strong."""
    return "" if not _side(e) else "lean" if str(e).startswith(_LEAN) else "strong"


def _gw(e: str) -> float:
    """How much of a removal one robust miss is: 1 for strong, 1/2 for lean (one of two strikes)."""
    return {"strong": 1.0, "lean": 0.5}.get(_level(e), 0.0)


# -- helpers ----------------------------------------------------------------------------

def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()).strip()


_OFFER = re.compile(r"\b(candidates?|choose from|from the following)\b", re.I)
_SEQ = re.compile(r"[^,:;\n]{1,60}(?:,[^,:;\n]{1,60}){3,}")


_NUMBER_WORDS = r"two|three|four|five|six|seven|eight|nine|ten|twelve|\d+"
_MANY = re.compile(rf"\b(which|what)\s+(\w+\s+){{0,2}}\w+[^s\W]s\s+(are|were|have|had)\b"
                   rf"|\b(identify|name|list|find)\s+(the\s+)?({_NUMBER_WORDS})\s+(\w+\s+){{0,2}}\w+s\b"
                   rf"|\b(identify|name|list|find)\s+(all|every)\b", re.I)


def asks_many(question: str) -> bool:
    """True when the question asks for several values: a plural "which/what ...s are/were/have", or
    "identify/name/list/find" with a count or "all"."""
    return bool(_MANY.search(str(question or "")))


_PER_ITEM = re.compile(
    r"\bfor (each|every)\b|\beach (of the |of these )?\w+|\bper[- ](sample|cell|column|row|item|individual|patient"
    r"|subject|donor|group|cluster|file|isolate|strain|species|condition|well|specimen|animal|unit)s?\b"
    r"|\bone row (per|for each)\b|\b(as|in|into) a table\b|\btable (with|of|listing|giving)\b", re.I)


def asks_per_item(text: str) -> bool:
    """True when the text asks for a value for each of several items: "for each", "each <noun>", "per <data
    unit>", "one row per" or an answer as a table."""
    return bool(_PER_ITEM.search(str(text or "")))


def item_templates_on(run: Any) -> bool:
    """`item_templates`: the list step frames an answer that gives a value for each item as a template over the
    items themselves (sent back once when the question or the plan asks per item and no template was written),
    template groups are shown one line each, and the final step answers every item of a template."""
    return bool(run.param("item_templates", False))


def many_on(run: Any) -> bool:
    """`contender_many`: a question that asks for several values must not be one group of single values."""
    return bool(run.param("contender_many", False))


def offered(question: str) -> list[str]:
    """The candidates a question lists: a comma list of four or more items in the sentence that follows
    "candidate(s)", "choose from" or "from the following", or []. The search stops at the end of that sentence
    (a full stop before a capital letter, or a blank line), so a later list of the task statement, such as its
    allowed network hosts, is not taken."""
    q = str(question or "")
    for m in _OFFER.finditer(q):
        para = q[m.end():].lstrip(" \t:\n").split("\n\n", 1)[0]
        sentence = re.split(r"\.\s+(?=[A-Z])", para, maxsplit=1)[0]
        seqs = _SEQ.findall(sentence)
        if not seqs:
            continue
        items = []
        for raw in max(seqs, key=lambda x: x.count(",")).split(","):
            item = re.sub(r"^\s*(and|or)\s+", "", raw.strip(), flags=re.I).strip().rstrip(".").strip()
            if item:
                items.append(item)
        return items
    return []


def _pid(text: str) -> str:
    m = re.search(r"\bh\d+\b", str(text or "").lower())
    return m.group(0) if m else ""


def _live(run: Any, group: str | None = None) -> list[Any]:
    return run.state.live_pieces(group)


# -- contenders ---------------------------------------------------------------------------

def needed(run: Any) -> tuple[list[str], list[str]]:
    """Groups whose only live piece is "none of these", and live ranges not yet
    fine enough: what a later contenders turn is asked to fix."""
    s, groups, ranges = run.state, [], []
    widen = widen_mode(run)
    for g in s.groups:
        live = _live(run, g)
        named = [h for h in live if h.form != NONE_FORM]
        if live and not named:
            groups.append(g)
        elif (widen in ("evidence", "bayes") or final_check(run)) and g in s.reopen_now:
            groups.append(g)
        elif widen == "small" and (g in s.reopen_now or (len(named) <= 1 and len(live) > len(named)
                                                         and run.round - s.reopened.get(g, -9) > 2)):
            groups.append(g)
        for h in live:
            if _open_piece(h) and not fixed_list(run):
                ranges.append(h.id)
                if g not in groups:
                    groups.append(g)
    if relist_due(run):
        groups += [g for g in s.groups if g not in groups and _live(run, g)]
    return groups, ranges


def relist_due(run: Any) -> bool:
    """`contender_relist: N` (0 = off): the list turn at the start of round N + 1 reopens every group, so
    pieces the first N rounds of tests point to can be added."""
    n = int(run.param("contender_relist", 0) or 0)
    return n > 0 and run.round == n + 1 and bool(run.state.groups) and bool(run.state.atests)


def relist_k(run: Any) -> int:
    return int(run.param("relist_k", 5))


def _need_relist(run: Any, out: Any, sent: set[str]) -> str | None:
    """`contender_relist`: more than `relist_k` new pieces is sent back once."""
    if not relist_due(run):
        return None
    n = len(out.pieces)
    if n > relist_k(run) and "relist_many" not in sent:
        sent.add("relist_many")
        return (f"you added {n} pieces; add at most {relist_k(run)} in all, the ones the findings point to "
                "most directly.")
    return None


def widen_k(run: Any) -> int:
    return int(run.param("bayes_widen_k", 5))


def _back_ids(run: Any, out: Any) -> list[str]:
    return [_pid(x) for x in (getattr(out, "bring_back", None) or []) if str(x).strip()]


def _need_back(run: Any, out: Any, sent: set[str]) -> str | None:
    """`contender_widen: bayes`, a later turn: `bring_back` names removed pieces of the reopened
    groups (hard); more than `bayes_widen_k` brought back and added is sent back once."""
    if widen_mode(run) != "bayes":
        return None
    s = run.state
    groups, _ = needed(run)
    bad = [x for x in _back_ids(run, out) if x not in s.hypotheses or s.hypotheses[x].status != SHELVED
           or s.hypotheses[x].group not in groups]
    if bad:
        return (f"bring_back names {', '.join(bad)}, which are not removed pieces of the groups being reopened "
                f"({', '.join(groups)}). Name removed pieces of those groups by id, or add new pieces.")
    n = len(_back_ids(run, out)) + len([p for p in out.pieces if p.group.strip() in groups])
    if n > widen_k(run) and "back_many" not in sent:
        sent.add("back_many")
        return (f"you brought back or added {n} pieces; bring back or add at most {widen_k(run)} in all, the "
                "ones that fit the tests run best.")
    return None


#: The list-step checks that `contender_checks` can name (unset = all). A form with no groups, a piece with no
#: value or a piece in a group not written is always sent back.
LIST_CHECKS = ("first_solve", "per_item", "many", "listed", "size", "kinds")


def _check_on(run: Any, name: str) -> bool:
    names = run.param("contender_checks", None)
    return names is None or name in names


def _need_contenders(run: Any, later: bool) -> Any:
    s, least = run.state, int(run.param("contender_min", 8))
    sent: set[str] = set()

    def need(out: Any) -> str | None:
        if not later and not out.groups:
            return "the form has no groups. Write the groups first, then the pieces."
        names = {g.name.strip() for g in out.groups if g.name.strip()} | set(s.groups)
        template = {g.name.strip() for g in out.groups if g.items and g.values}
        for i, p in enumerate(out.pieces, 1):
            if not p.value.strip():
                return f"piece {i} has no value. Name the one value it stands for in `value`."
            if p.group.strip() not in names:
                return (f'piece {i} names the group "{p.group}", which is not in `groups`. Put every piece in '
                        "one of the groups you wrote.")
        if later:
            return _need_back(run, out, sent) or _need_relist(run, out, sent)
        if fixed_list(run) and "fixed" not in sent:
            for i, p in enumerate(out.pieces, 1):
                if (p.form == "range" and not p.precise) or p.form == "set":
                    sent.add("fixed")
                    run.ctx.trace.log("contenders.fixed_list_sent_back", round=run.round, piece=i)
                    return f"piece {i} is a range or a set. Write each value it covers as its own piece."
        if explore_on(run):
            done = [m for m in (getattr(out, "methods", None) or []) if m.method.strip() and m.answer.strip()]
            if len(done) < list_methods(run) and "few_methods" not in sent:
                sent.add("few_methods")
                run.ctx.trace.log("contenders.few_methods", round=run.round, methods=len(done))
                return (f"`methods` holds {len(done)} method(s) with an answer. Answer the question with at least "
                        f"{list_methods(run)} different reasonable methods (tools, settings, definitions or readings "
                        "of the question), record each with the answer it gave, and list those answers as pieces.")
            over = _over_max(run, out)
            if over and "too_many" not in sent:
                sent.add("too_many")
                run.ctx.trace.log("contenders.too_many", round=run.round, groups=over)
                return (f"group(s) {', '.join(f'{g!r} ({n} pieces)' for g, n in over.items())} hold more than "
                        f"{list_max(run)} pieces. Keep at most {list_max(run)} best guesses in each group.")
        first = run.state.first_solve
        if first and "first_solve" not in sent and _check_on(run, "first_solve"):
            have = " | ".join(_norm(p.value) for p in out.pieces)
            if _norm(first) not in have and not any(_norm(p.value) and _norm(p.value) in _norm(first)
                                                    for p in out.pieces):
                sent.add("first_solve")
                return (f"the first solve answered {first!r}, and no piece holds that answer. List it as a piece "
                        "in the group it answers, with its value written as the first solve wrote it.")
        if item_templates_on(run) and _check_on(run, "per_item") and "per_item" not in sent and not template \
                and asks_per_item(" ".join([str(run.task.question or "")] + list(run.requirements()))):
            sent.add("per_item")
            run.ctx.trace.log("contenders.per_item_sent_back", round=run.round)
            return ("the question asks for a value for each of several items. If the answer gives each item its "
                    "own value, write a template: its items are every item the answer must cover, as the data "
                    "name them (the units the question asks about, including those whose value looks known), "
                    "not labels or groups that several items share, since items that share a label can still "
                    "differ; its values are every value an item can take. If the answer is one value for the "
                    "whole question, keep your groups and submit them again.")
        if many_on(run) and _check_on(run, "many") and "many" not in sent and asks_many(run.task.question):
            plain = [g.name.strip() for g in out.groups if g.name.strip() and g.name.strip() not in template]
            if len(plain) == 1 and not template:
                sent.add("many")
                return (f'the question asks for several values, but group "{plain[0]}" holds pieces of which '
                        "only one can be right. Write a template instead: each candidate is an item, and the "
                        "values say whether it is part of the answer (for example in / not in), so each "
                        "candidate is decided on its own.")
        listed = offered(run.task.question)
        if listed:
            have = {_norm(p.value) for p in out.pieces} | {_norm(v) for g in out.groups for v in g.values}
            missing = [x for x in listed if _norm(x) not in have]
            if missing and _check_on(run, "listed"):
                return (f"the question lists candidates that are not among your pieces: {', '.join(missing)}. "
                        "Copy every listed candidate into its group, word for word.")
            return None
        k = kinds(run)
        for g in out.groups:
            name = g.name.strip()
            if not name or name in template:
                continue
            mine = [p for p in out.pieces if p.group.strip() == name]
            n = len(mine)
            if n < least and _check_on(run, "size"):
                return (f'group "{name}" has {n} pieces. Cast a wider net: list at least {least} pieces that '
                        "could fill this blank, including the unlikely ones not yet ruled out.")
            if not k or not _check_on(run, "kinds"):
                continue
            for i, p in enumerate(out.pieces, 1):
                if p.group.strip() == name and not str(getattr(p, "kind", "") or "").strip():
                    return f"piece {i} has no kind. Give the family, class or mechanism it belongs to in `kind`."
            count: dict[str, int] = {}
            label: dict[str, str] = {}
            for p in mine:
                key = _norm(p.kind)
                count[key] = count.get(key, 0) + 1
                label.setdefault(key, p.kind.strip())
            if len(count) < k:
                return (f'group "{name}" spans {len(count)} kind(s) ({", ".join(label.values())}). List pieces of '
                        f"at least {k} different kinds, so a lead outside the first family is not missed.")
            top = max(count, key=count.get)
            if count[top] * 2 > n:
                return (f'kind "{label[top]}" holds {count[top]} of {n} pieces in group "{name}". No kind may hold '
                        "more than half; add pieces of other kinds.")
        return None
    return need


def shared_values_on(run: Any) -> bool:
    """`shared_value_templates`: answer groups that the list wrote apart but with the same values (several items
    that each take one value of one list) are joined as the items of one template, so one score test scores them
    all (`score_templates`) and the final step answers them item by item."""
    return bool(run.param("shared_value_templates", False))


def _shared_name(s: Any, groups: list[str]) -> str:
    """The common start of the groups' descriptions, cut at a word end, else the first and last group; made
    unique among the groups and templates."""
    texts = [str(s.groups.get(g) or g) for g in groups]
    head = os.path.commonprefix(texts)
    if any(len(t) > len(head) and t[len(head)].isalnum() for t in texts) and head[-1:].isalnum():
        head = head[:head.rfind(" ") + 1] if " " in head else ""
    head = head.strip(" :;,-(")
    name = head if len(head) >= 8 else f"{groups[0]} to {groups[-1]}"
    taken = set(s.groups) | set(s.templates)
    out, i = name, 2
    while out in taken:
        out, i = f"{name} ({i})", i + 1
    return out


def join_shared_values(run: Any) -> list[str]:
    """Join the groups that list the same 2 or more values (by `_norm`, "none of these" not counted) and are
    outside a template, or alone in a template of one item, into one template each; a one-item template whose
    group is joined is dropped. Returns the new template names."""
    s = run.state
    single = {gs[0]: name for name, gs in s.templates.items() if len(gs) == 1}
    joined = {g for gs in s.templates.values() if len(gs) >= 2 for g in gs}
    by_values: dict[frozenset[str], list[str]] = {}
    for g in s.groups:
        if g in joined:
            continue
        values = frozenset(_norm(h.subject) for h in s.pieces(g) if h.form != NONE_FORM and _norm(h.subject))
        if len(values) >= 2:
            by_values.setdefault(values, []).append(g)
    made = []
    for values, groups in by_values.items():
        if len(groups) < 2:
            continue
        for g in groups:
            s.templates.pop(single.get(g, ""), None)
        name = _shared_name(s, groups)
        s.templates[name] = list(groups)
        made.append(name)
        run.ctx.trace.log("contenders.shared_values", round=run.round, template=name, items=groups,
                          values=len(values), one_item_templates=sum(1 for g in groups if g in single))
    return made


def contenders_step(run: Any, later: bool = False) -> Any:
    from sheldon.methods.sheldon.run import Step  # noqa: PLC0415 - run imports this module

    s = run.state
    groups, ranges = needed(run) if later else ([], [])
    ctx = dict(situation=run.situation(), later=later, pieces=render_pieces(run),
               observations=s.render_observations(), groups=", ".join(groups) or "none",
               ranges=", ".join(ranges) or "none", kinds=kinds(run), sets=sets(run) and not fixed_list(run),
               unsupported=", ".join(g for g in groups if g in s.final_reopened and g in s.reopen_now),
               widen={"": False, "small": True}.get(widen_mode(run), widen_mode(run)),
               widen_k=widen_k(run), tests=s.render_atests() if later else "",
               readings=bool(run.param("contender_number_readings", False)),
               standard_reading=bool(run.param("standard_reading", False)),
               first_solve=s.first_solve if not later else "", many=many_on(run),
               item_templates=item_templates_on(run),
               relist=later and relist_due(run), relist_k=relist_k(run),
               **({"fixed_list": True} if fixed_list(run) else {}),
               **({"explore": True, "list_max": list_max(run), "list_methods": list_methods(run),
                   "judge_add": bool(run.param("judge_add", False))} if explore_on(run) and not later else {}))
    if widen_mode(run) == "bayes":
        schema, tool = (ContendersOutKindBack, SUBMIT_CONTENDERS_KIND_BACK) if kinds(run) else \
            (ContendersOutBack, SUBMIT_CONTENDERS_BACK)
    else:
        schema, tool = (ContendersOutKind, SUBMIT_CONTENDERS_KIND) if kinds(run) else (ContendersOut, SUBMIT_CONTENDERS)
    if sets(run):
        schema, tool = with_sets(schema)
    if explore_on(run) and not later:
        schema, tool = with_methods(schema)
    return Step("contenders", ctx, schema, tool, "contenders",
                steps=int(run.param("contenders_probe_calls", 15)), require=_need_contenders(run, later))


def _piece(run: Any, group: str, statement: str, value: str, form: str, precise: bool, why: str,
           kind: str = "") -> Any:
    s = run.state
    if run.param("piece_dedupe", False) and _norm(value):
        # one value is one rival: a second piece with it would split its chance
        same = [x for x in s.pieces(group) if _norm(x.subject) == _norm(value) and not x.rejected]
        if same:
            run.ctx.trace.log("contenders.duplicate", round=run.round, group=group, value=value[:80], kept=same[0].id)
            return None
    h = s.add(statement, why, "", run.round)
    if h is None:
        return None
    if form == "set" and not sets(run):
        form = "value"
    h.group, h.subject, h.form, h.precise, h.kind = group, value.strip(), form, bool(precise), kind.strip()
    s.tested(h, run.round)
    return h


def _over_max(run: Any, out: Any) -> dict[str, int]:
    """`list_explore`: the plain groups holding more than `list_max` pieces (a question that lists its own options
    keeps them all)."""
    if offered(run.task.question):
        return {}
    count: dict[str, int] = {}
    for p in out.pieces:
        if p.value.strip():
            count[p.group.strip()] = count.get(p.group.strip(), 0) + 1
    return {g: n for g, n in count.items() if n > list_max(run)}


def _cut(run: Any, out: Any) -> Any:
    """`list_explore`: keep the first `list_max` pieces of each group that is still over after the send-back."""
    over = _over_max(run, out)
    if not over:
        return out
    seen: dict[str, int] = {}
    keep = []
    for p in out.pieces:
        g = p.group.strip()
        seen[g] = seen.get(g, 0) + (1 if p.value.strip() else 0)
        if g not in over or seen[g] <= list_max(run):
            keep.append(p)
    run.ctx.trace.log("contenders.cut", round=run.round, groups=over, kept=list_max(run))
    return out.model_copy(update={"pieces": keep})


def apply_contenders(run: Any, out: ContendersOut | None) -> dict[str, Any]:
    s, r = run.state, run.round
    out = out or ContendersOut()
    if explore_on(run) and not s.groups:
        out = _cut(run, out)
        s.list_methods = [{"method": m.method.strip(), "answer": m.answer.strip()}
                          for m in (getattr(out, "methods", None) or []) if m.method.strip()]
        run.ctx.trace.log("contenders.methods", round=r, methods=s.list_methods)
    added, narrowed, back = [], {}, []
    reopened = needed(run)[0] if widen_mode(run) == "bayes" and s.groups else []
    budget = widen_k(run) if reopened else None
    for pid in _back_ids(run, out):
        h = s.hypotheses.get(pid)
        if h is None or h.status != SHELVED or h.group not in reopened or (budget is not None and budget <= 0):
            continue
        s.tested(h, r)
        h.rejected, h.reason = [], ""
        back.append(pid)
        budget = budget - 1 if budget is not None else None
        run.ctx.trace.log("bayes.bring_back", round=r, piece=pid, group=h.group)
    for g in out.groups:
        name = g.name.strip()
        if not name:
            continue
        if g.items and g.values:
            for item in (x.strip() for x in g.items if x.strip()):
                gname = f"{name}: {item}"
                s.groups.setdefault(gname, f"{g.answers.strip() or name} ({item})")
                if gname not in s.templates.setdefault(name, []):
                    s.templates[name].append(gname)
                for v in (x.strip() for x in g.values if x.strip()):
                    h = _piece(run, gname, f"{item} is {v}", v, "value", False, "")
                    added += [h.id] if h else []
        else:
            s.groups.setdefault(name, g.answers.strip() or name)
    for p in out.pieces:
        group = p.group.strip()
        if group not in s.groups or not p.value.strip():
            continue
        if budget is not None and group in reopened:
            if budget <= 0:
                continue
            budget -= 1
        h = _piece(run, group, p.statement.strip() or f"{group}: {p.value.strip()}", p.value, p.form,
                   p.precise, p.why.strip(), str(getattr(p, "kind", "") or ""))
        if h is None:
            same = [x for x in s.pieces(group) if run.param("piece_dedupe", False) and _norm(x.subject) == _norm(p.value)
                    and not x.rejected and x.status != SHELVED]
            parent = s.hypotheses.get(_pid(p.narrows))
            if same and parent is not None and parent.form in ("range", "set") and parent.status != SHELVED:
                narrowed.setdefault(parent.id, []).append(same[0].id)
            continue
        added.append(h.id)
        parent = s.hypotheses.get(_pid(p.narrows))
        if parent is not None and parent.form in ("range", "set") and parent.status != SHELVED:
            narrowed.setdefault(parent.id, []).append(h.id)
    for pid, kids in narrowed.items():
        s.shelve(s.hypotheses[pid], f"narrowed into {', '.join(kids)}", r)
    for g in s.groups:
        if run.param("contender_none", True) and not any(h.form == NONE_FORM for h in s.pieces(g)):
            h = _piece(run, g, f"None of the pieces listed for {g}", "none of these", NONE_FORM, False, "")
            added += [h.id] if h else []
    if shared_values_on(run):
        join_shared_values(run)
    run.ctx.trace.log("contenders.listed", round=r, groups=list(s.groups), added=added, narrowed=narrowed,
                      **({"brought_back": back} if back else {}))
    return {"added": added, "narrowed": narrowed, "brought_back": back}


# -- claims -----------------------------------------------------------------------------------

def _expects(run: Any, drafts: list[Any]) -> dict[str, str]:
    s, out = run.state, {}
    for e in drafts or []:
        pid = _pid(e.piece)
        if pid in s.hypotheses and s.hypotheses[pid].group and pid not in out:
            out[pid] = str(e.expects)
    return out


def _need_claims(run: Any) -> Any:
    s = run.state
    sent: set[str] = set()  # the soft checks (spread, coverage) send a form back once each

    def soft(key: str, problem: str, **log: Any) -> str | None:
        if key in sent:
            run.ctx.trace.log(f"contenders.{key}", round=run.round, **log)
            return None
        sent.add(key)
        return problem

    def need(out: Any) -> str | None:
        whole = set_mode(run)
        tables = []
        for i, c in enumerate(out.claims, 1):
            for name in ("test", "true_if", "false_if"):
                if not str(getattr(c, name, "") or "").strip():
                    return f"claim {i} has no {name}. Each claim needs one test and the results that make it true and false."
            exp = _expects(run, c.expects)
            tables.append(exp)
            groups = {s.hypotheses[p].group for p in exp}
            live = [h.id for g in groups for h in _live(run, g)]
            left = [h for h in live if h not in exp]
            if left and not whole:  # with contender_set a piece left out predicts nothing (–)
                options = "strong true, strong false, lean true, lean false or –" if grades(run) else "true, false or –"
                return (f"claim {i} leaves out live pieces of its group: {', '.join(left)}. Say what each one "
                        f"predicts: {options}.")
            if len({_side(exp.get(h, "")) for h in live} - {""}) < 2:
                return (f"every piece in claim {i} expects the same result, so it removes nothing whichever way "
                        "it comes out. Replace it with a claim the pieces disagree on.")
        if grades(run):
            levels = {_level(e) for exp in tables for e in exp.values()} - {""}
            if len(levels) == 1:
                lv = next(iter(levels))
                problem = soft("flat_grades", (
                    f"every expectation you wrote is {lv}. Use the whole scale: strong where the other result "
                    "would surprise you if that piece were the answer, lean where it would not. Revise the "
                    "expectations and submit again."), level=lv)
                if problem:
                    return problem
        if whole:
            named = [h.id for h in _live(run) if h.form != NONE_FORM]
            seen = {p for exp in tables for p, e in exp.items() if _side(e)}
            bare = [p for p in named if p not in seen]
            if bare:
                problem = soft("uncovered", (
                    f"no claim says what {', '.join(bare)} would show, so this round cannot remove "
                    f"{'it' if len(bare) == 1 else 'them'}. Add or change claims so every live piece is on one "
                    "side of at least one claim, then submit again."), pieces=bare)
                if problem:
                    return problem
        return None
    return need


def claims_step(run: Any) -> Any:
    from sheldon.methods.sheldon.run import Step  # noqa: PLC0415

    s = run.state
    ctx = dict(situation=run.situation(), n=int(run.param("n_claims", 6)), pieces=render_pieces(run),
               claims=s.render_claims(), observations=s.render_observations(), grades=grades(run),
               whole=set_mode(run), k=int(run.param("contender_k", 3)))
    schema, tool = (ClaimsOutGraded, SUBMIT_CLAIMS_GRADED) if grades(run) else (ClaimsOut, SUBMIT_CLAIMS)
    return Step("claims", ctx, schema, tool, "claims",
                steps=int(run.param("claims_probe_calls", 4)), require=_need_claims(run))


def score(run: Any, c: Any) -> tuple[int, int, int, int]:
    """(pieces sure to be removed, the same counting likely expectations too,
    pieces with any expectation, minus those that predict nothing). Removed if
    true: the live pieces firmly expecting false; if false: those firmly
    expecting true. Ungraded, every true / false is firm."""
    live = {h.id for h in _live(run)}
    mine = [(p, e) for p, e in c.expects.items() if p in live]
    ft = sum(1 for _, e in mine if _firm(e) and _side(e) == "true")
    ff = sum(1 for _, e in mine if _firm(e) and _side(e) == "false")
    at = sum(1 for _, e in mine if _side(e) == "true")
    af = sum(1 for _, e in mine if _side(e) == "false")
    dash = sum(1 for _, e in mine if not _side(e))
    return min(ft, ff), min(at, af), at + af, -dash


# -- the odds of each result, and what a claim is expected to remove (`contender_set`) ----------

def weights(run: Any) -> dict[str, float]:
    """Each live piece's weight. Equal odds: 1 each. Evidence odds: 1, then for every robust
    result already applied, x2 when a strong (or ungraded) expectation matched, x1.5 when a lean
    one matched, x0.5 when a lean one missed (a strong miss removes the piece). Other tiers count
    for nothing, as for removal."""
    s = run.state
    w = {h.id: 1.0 for h in _live(run)}
    if odds(run) != "evidence":
        return w
    for c in s.claims.values():
        o = s.observations.get(c.observation) if c.observation else None
        if not c.applied or c.status not in ("true", "false") or o is None or o.tier != "robust":
            continue
        for pid, e in c.expects.items():
            if pid not in w or not _side(e):
                continue
            lean = _level(e) == "lean"
            if _side(e) == c.status:
                w[pid] *= 1.5 if lean else 2.0
            elif lean:
                w[pid] *= 0.5
    from sheldon.methods.sheldon import atomic_tests  # noqa: PLC0415

    atomic_tests.weigh(run, w)
    return w


def shares(run: Any) -> dict[str, float]:
    """Each live piece's chance of being its group's answer. Equal: 1 / live. Evidence: the
    weight's share of the group, mixed with `evidence_floor` of the equal share. Under
    `contender_update: bayes`, the Bayes chances (`bayes.chances`)."""
    from sheldon.methods.sheldon import bayes  # noqa: PLC0415

    if bayes.on(run):
        return bayes.chances(run)
    w, out = weights(run), {}
    floor = float(run.param("evidence_floor", 0.2)) if odds(run) == "evidence" else 1.0
    for g in run.state.groups:
        live = [h.id for h in _live(run, g)]
        tot = sum(w[p] for p in live) or 1.0
        for p in live:
            out[p] = (1 - floor) * w[p] / tot + floor / len(live)
    return out


def render_pieces(run: Any) -> str:
    from sheldon.methods.sheldon import bayes  # noqa: PLC0415

    compact = item_templates_on(run)
    if bayes.on(run):
        return run.state.render_pieces(bayes.chances(run), label="chance", compact=compact)
    return run.state.render_pieces(shares(run) if set_mode(run) and odds(run) == "evidence" else None,
                                   compact=compact)


def p_true(run: Any, c: Any, sh: dict[str, float]) -> float:
    """The chance the claim's test comes out true: per group it bears on, the share of the pieces
    expecting true plus half the share of those predicting nothing; averaged over its groups."""
    s = run.state
    groups = {s.hypotheses[p].group for p, e in c.expects.items()
              if p in s.hypotheses and _side(e) and s.hypotheses[p].group}
    ps = []
    for g in groups:
        live = [h.id for h in _live(run, g)]
        tot = sum(sh.get(p, 0.0) for p in live) or 1.0
        t = sum(sh.get(p, 0.0) * {"true": 1.0, "false": 0.0}.get(_side(c.expects.get(p, "")), 0.5) for p in live)
        ps.append(t / tot)
    return sum(ps) / len(ps) if ps else 0.5


def removal(run: Any, c: Any, sh: dict[str, float]) -> dict[str, float]:
    """Each live piece's chance of being removed by this claim: its grade weight times the chance
    the test comes out the way it does not expect."""
    pt, live = p_true(run, c, sh), {h.id for h in _live(run)}
    return {p: _gw(e) * ((1 - pt) if _side(e) == "true" else pt)
            for p, e in c.expects.items() if p in live and _side(e)}


def expected(run: Any, c: Any) -> float:
    """The number of pieces the claim is expected to remove, on its own."""
    return sum(removal(run, c, shares(run)).values())


def apply_claims(run: Any, out: ClaimsOut | None) -> list[str]:
    s, made = run.state, []
    for c in s.claims.values():
        if c.status == "proposed":  # an earlier round's unpicked claim: its expects may be stale
            c.status = "dropped"
    for d in (out.claims if out else []):
        if not d.test.strip():
            continue
        c = s.add_claim(d.statement, d.test, d.true_if, d.false_if, _expects(run, d.expects), run.round)
        c.score = builtins.round(expected(run, c), 3) if set_mode(run) else score(run, c)[0]
        made.append(c.id)
    levels = [_level(e) for cid in made for e in s.claims[cid].expects.values()]
    run.ctx.trace.log("contenders.claims", round=run.round, claims=made,
                      scores={cid: s.claims[cid].score for cid in made},
                      grades={"strong": levels.count("strong"), "lean": levels.count("lean"),
                              "dash": levels.count("")})
    return made


def pick(run: Any, k: int) -> list[Any]:
    s = run.state
    run_tests = {_norm(c.test) for c in s.claims.values() if c.status not in ("proposed", "dropped")}
    pool = [c for c in s.claims.values() if c.status == "proposed" and _norm(c.test) not in run_tests]
    if set_mode(run):
        return _pick_set(run, k, pool)
    ranked = sorted(pool, key=lambda c: score(run, c), reverse=True)
    chosen = []
    for c in ranked:
        if len(chosen) >= k:
            break
        if score(run, c)[1] <= 0:  # no split at all, even counting lean / likely entries
            continue
        if _norm(c.test) in {_norm(x.test) for x in chosen}:
            continue
        c.status = "picked"
        chosen.append(c)
    run.ctx.trace.log("contenders.pick", round=run.round, picked=[c.id for c in chosen],
                      scores={c.id: list(score(run, c)) for c in ranked})
    return chosen


def greedy(pool: list[Any], rem: dict[str, dict[str, float]], k: int, clash: Any) -> tuple[list[Any], dict]:
    """Take the item with the largest expected removal among pieces not yet likely removed by the
    items already taken (gain = sum of survival x removal chance), then lower those pieces'
    survival, k times. `clash(item, chosen)` skips an item that repeats one already taken. Stops
    early only when no item adds anything."""
    surv: dict[str, float] = {}
    chosen, gains, left = [], {}, list(pool)
    while len(chosen) < k:
        best, best_gain = None, 1e-9
        for c in left:
            if clash(c, chosen):
                continue
            g = sum(surv.get(p, 1.0) * r for p, r in rem[c.id].items())
            if g > best_gain:
                best, best_gain = c, g
        if best is None:
            break
        chosen.append(best)
        left.remove(best)
        gains[best.id] = builtins.round(best_gain, 3)
        for p, r in rem[best.id].items():
            surv[p] = surv.get(p, 1.0) * (1 - r)
    return chosen, gains


def _pick_set(run: Any, k: int, pool: list[Any]) -> list[Any]:
    """The greedy set of k claims expected to remove the most pieces (`greedy`)."""
    sh = shares(run)
    rem = {c.id: removal(run, c, sh) for c in pool}
    chosen, gains = greedy(pool, rem, k, lambda c, ch: _norm(c.test) in {_norm(x.test) for x in ch})
    for c in chosen:
        c.status = "picked"
    if len(chosen) < k:
        run.ctx.trace.log("contenders.pick_short", round=run.round, picked=len(chosen), k=k, pool=len(pool))
    run.ctx.trace.log("contenders.pick", round=run.round, picked=[c.id for c in chosen], gains=gains,
                      expected={c.id: builtins.round(sum(rem[c.id].values()), 3) for c in pool}, odds=odds(run))
    return chosen


# -- the expects check (`expects_check`) -------------------------------------------------------

def check_step(run: Any, claims: list[Any]) -> Any:
    from sheldon.methods.sheldon.run import Step  # noqa: PLC0415

    s = run.state
    lines = []
    for c in claims:
        lines.append(f"- [{c.id}] {c.text} (test: {c.test}; true if: {c.true_if}; false if: {c.false_if})")
        for pid, e in c.expects.items():
            if pid in s.hypotheses and _side(e):
                lines.append(f"  - {pid} ({s.hypotheses[pid].subject}): {e}")
    ctx = dict(situation=run.situation(), pieces=render_pieces(run), claims="\n".join(lines) or "(none)")
    return Step("expects_check", ctx, ExpectsCheckOut, SUBMIT_EXPECTS_CHECK, "expects_check", steps=0,
                tools=False)


def apply_check(run: Any, claims: list[Any], out: ExpectsCheckOut | None) -> list[str]:
    """Each downgrade turns a must entry into likely; nothing else changes."""
    by_id = {c.id: c for c in claims}
    done = []
    for d in (out.downgrade if out else []):
        c = by_id.get(re.sub(r"[^a-z0-9]", "", str(d.claim).lower()))
        pid = _pid(d.piece)
        e = str(c.expects.get(pid, "")) if c is not None else ""
        if c is None or not (e.startswith("must") or e.startswith("strong")):
            continue
        c.expects[pid] = e.replace("must", "likely", 1) if e.startswith("must") else e.replace("strong", "lean", 1)
        done.append(f"{c.id}:{pid}")
    for c in claims:
        c.score = builtins.round(expected(run, c), 3) if set_mode(run) else score(run, c)[0]
    run.ctx.trace.log("contenders.expects_check", round=run.round, downgraded=done)
    return done


# -- the test ----------------------------------------------------------------------------------

def _need_finding(out: Any) -> str | None:
    if str(getattr(out, "finding", "") or "").strip():
        return None
    return "the form has no finding. Say what the commands printed, with the numbers."


def test_step(run: Any, c: Any) -> Any:
    from sheldon.methods.sheldon.run import Step  # noqa: PLC0415

    ctx = dict(situation=run.situation(), id=c.id, statement=c.text, test=c.test, true_if=c.true_if,
               false_if=c.false_if)
    return Step("claim_test", ctx, ClaimResultOut, SUBMIT_CLAIM_RESULT, f"claim_test.{c.id}",
                steps=int(run.param("claim_probe_calls", 6)), require=_need_finding)


def apply_test(run: Any, c: Any, out: ClaimResultOut | None, retrievals: list[Any]) -> str:
    """File the result as one observation whose verdicts follow the claim's
    expects table, plus anything else the test noticed. Returns the result's id."""
    from sheldon.methods.sheldon.stages import file_observations  # noqa: PLC0415

    s = run.state
    out = out or ClaimResultOut()
    c.status = str(out.outcome)
    file_observations(run, out.observations, retrievals, "claim_test")
    verdicts = []
    if c.status in ("true", "false"):
        for pid, e in c.expects.items():
            if _side(e):
                verdicts.append({"hypothesis": pid, "relation": "supports" if _side(e) == c.status else "refutes",
                                 "why": f"{c.id} came out {c.status}; this piece expected {e}"})
    content = f"Claim {c.id}: {c.text} Test: {c.test} Result: {c.status}. {out.finding.strip()}"
    sources = [x for x in out.sources if str(x).strip()] or [r.id for r in retrievals]
    found, _ = s.observe_all(content, "", sources, run.round, "claim_test", verdicts)
    c.observation = found[0].id if found else ""
    run.ctx.trace.log("contenders.test", round=run.round, claim=c.id, outcome=c.status,
                      observation=c.observation, verdicts=len(verdicts))
    return c.observation


# -- whittle and stop -----------------------------------------------------------------------------

def whittle(run: Any) -> list[str]:
    """Every checked result not yet applied: a robust one rejects the live
    pieces it refutes, unless that would empty a group (logged, nothing removed
    there); any other tier removes nothing."""
    s = run.state
    removed = []
    for c in s.claims.values():
        o = s.observations.get(c.observation) if c.observation else None
        if c.applied or o is None or not o.tier:
            continue
        c.applied = True
        if o.tier != "robust":
            run.ctx.trace.log("contenders.not_robust", round=run.round, claim=c.id, tier=o.tier)
            continue
        hit = [pid for pid, v in o.verdicts.items() if v.get("relation") == "refutes"
               and pid in s.hypotheses and s.hypotheses[pid].status != SHELVED]
        firm = [p for p in hit if _firm(c.expects.get(p, ""))]
        lean = [p for p in hit if p not in firm]
        removed += apply_result(run, c.id, c.text, o, firm, lean,
                                lambda p, c=c: f"the test came out {c.status}, this piece expected {c.expects.get(p, '')}")
    from sheldon.methods.sheldon import atomic_tests  # noqa: PLC0415

    removed += atomic_tests.whittle(run)
    if removed:
        run.ctx.trace.log("contenders.whittle", round=run.round, removed=removed)
    return removed


def apply_result(run: Any, src: str, text: str, o: Any, firm: list[str], lean: list[str], why: Any) -> list[str]:
    """One robust result applied: the `firm` pieces are removed, the `lean` ones struck (enough
    strikes from different sources remove them), never emptying a group (logged as a conflict).
    With `contender_widen: evidence` a group is marked to reopen when the result went against its
    last named piece (a conflict or a strike) or "none of these" survived it while every live
    named piece went down. Returns the pieces removed."""
    s = run.state
    need = max(1, int(run.param("likely_strikes", 2)))
    widen = widen_mode(run)
    if widen == "evidence":
        for g in dict.fromkeys(s.hypotheses[p].group for p in firm + lean):
            named = [h.id for h in _live(run, g) if h.form != NONE_FORM]
            against = [p for p in named if p in firm or p in lean]
            nones = [h.id for h in _live(run, g) if h.form == NONE_FORM]
            backs_none = any(o.verdicts.get(n, {}).get("relation") == "supports" for n in nones)
            if (len(named) == 1 and against) or (backs_none and named and len(against) == len(named)):
                s.reopen_now.add(g)
                run.ctx.trace.log("contenders.reopen", round=run.round, source=src, group=g,
                                  why="last named piece" if len(named) == 1 else "none of these")
    if soft(run):
        return _soft_apply(run, src, text, o, firm, lean)
    gone = list(firm)
    for pid in lean:
        h = s.hypotheses[pid]
        if src not in h.strikes:
            h.strikes.append(src)
            run.ctx.trace.log("contenders.strike", round=run.round, claim=src, piece=pid, strikes=list(h.strikes))
        if len(h.strikes) - sum(h.support.values()) >= need:  # support is only set with net_strikes
            gone.append(pid)
    removed = []
    for g in dict.fromkeys(s.hypotheses[p].group for p in gone):
        live = _live(run, g)
        out = [p for p in gone if s.hypotheses[p].group == g]
        if len(out) >= len(live):
            run.ctx.trace.log("contenders.conflict", round=run.round, claim=src, group=g, pieces=out)
            if widen:  # a conflict reopens the list
                s.reopen_now.add(g)
            continue
        for pid in out:
            h = s.hypotheses[pid]
            reason = why(pid) if pid in firm else \
                f"{len(h.strikes)} strikes on lean expectations ({', '.join(h.strikes)})" + \
                (f" - support {sum(h.support.values()):g} ({', '.join(h.support)})" if h.support else "")
            s.reject(h, [o.id], f"removed by {src} ({text[:160]}): {reason}", run.round)
            removed.append(pid)
    return removed


#: `contender_soft` log-weight steps per robust result: rule_out (strong) x1/4, weaken (lean) x2/3. A piece is
#: dormant while its weight is under 1/10 of its group's leader: two rule_outs from different tests, or one and
#: three weakens. Being kept by a result adds nothing, so a dormant piece returns when the leader falls.
SOFT_STEP = {"firm": math.log(1 / 4), "lean": math.log(2 / 3)}
SOFT_GAP = math.log(10)


def soft(run: Any) -> bool:
    return bool(run.param("contender_soft", False))


def _soft_apply(run: Any, src: str, text: str, o: Any, firm: list[str], lean: list[str]) -> list[str]:
    """`contender_soft`: one robust result moves log weights in place of removing pieces, then every group it
    touched is re-split into live and dormant pieces by the gap to its leader (`soft_balance`). A dormant piece is
    shelved with the result as its mark; a later result that lifts it back within the gap makes it live again.
    The leader is never dormant, so a group never empties. Returns the pieces that went dormant."""
    s = run.state
    moved = {}
    for kind, ids in (("firm", firm), ("lean", lean)):
        for pid in ids:
            s.hypotheses[pid].log_weight += SOFT_STEP[kind]
            moved[pid] = builtins.round(s.hypotheses[pid].log_weight, 3)
    run.ctx.trace.log("contenders.soft", round=run.round, source=src, weights=moved)
    out = []
    for g in dict.fromkeys(s.hypotheses[p].group for p in moved):
        out += soft_balance(run, g, src, text, o)
    return out


def soft_balance(run: Any, group: str, src: str, text: str, o: Any) -> list[str]:
    """Shelve the group's pieces more than `SOFT_GAP` under its leader and revive the dormant ones back within
    it. Returns the pieces shelved."""
    from sheldon.methods.sheldon.state import TESTED  # noqa: PLC0415

    s = run.state
    pieces = s.pieces(group)
    if not pieces:
        return []
    top = max(h.log_weight for h in pieces)
    shelved, revived = [], []
    for h in pieces:
        far = h.log_weight < top - SOFT_GAP
        if far and h.status != SHELVED:
            s.reject(h, [o.id], f"dormant after {src} ({text[:160]}): weight {math.exp(h.log_weight - top):.2f} "
                                f"of the group leader", run.round)
            shelved.append(h.id)
        elif not far and h.status == SHELVED and h.rejected:
            h.status, h.rejected, h.reason, h.touched = TESTED, [], "", run.round
            revived.append(h.id)
    if shelved or revived:
        run.ctx.trace.log("contenders.dormant", round=run.round, source=src, group=group, dormant=shelved,
                          revived=revived)
    return shelved


def settled(run: Any) -> bool:
    s = run.state
    if not getattr(s, "contenders_on", False) or not s.groups:
        return False
    from sheldon.methods.sheldon import bayes  # noqa: PLC0415

    if bayes.on(run):
        return bayes.settled(run)
    for g in s.groups:
        live = _live(run, g)
        if (widen_mode(run) == "evidence" or final_check(run)) and g in s.reopen_now:  # the list is reopened
            return False
        if len(live) != 1 or live[0].form == NONE_FORM or (_open_piece(live[0]) and not fixed_list(run)):
            return False
    return True


# -- the round -------------------------------------------------------------------------------------

async def round(run: Any) -> tuple[Usage, bool]:  # noqa: A001 - the method's round, by name
    from sheldon.methods.sheldon import data_guide, denoise  # noqa: PLC0415
    from sheldon.methods.sheldon.run import staged  # noqa: PLC0415

    s, usage = run.state, Usage()
    first = not s.groups
    groups, ranges = needed(run)
    if first and data_guide.due(run) and run.ctx.budget.ok():
        usage += await data_guide.write(run)
    if first and first_solve_on(run) and not s.first_solve and run.ctx.budget.ok():
        usage += await first_solve(run)
    if first or ((groups or ranges) and not fixed_list(run)):
        asked = await staged(run, contenders_step(run, later=not first))
        usage += asked.usage
        apply_contenders(run, asked.parsed)
        for g in groups:
            s.reopened[g] = run.round
            s.reopen_now.discard(g)
            if widen_mode(run) == "bayes":  # the list restarts: equal chances, only new tests count
                s.restart[g] = run.round
                run.ctx.trace.log("bayes.restart", round=run.round, group=g,
                                  live=[h.id for h in _live(run, g)])
    if (settled(run) and not run.param("until_live", 0)) or not run.ctx.budget.ok():
        return usage, True
    if run.param("atomic_tests", False):
        from sheldon.methods.sheldon import atomic_tests  # noqa: PLC0415

        usage += await atomic_tests.round(run)
        picked = [t.id for t in s.atests.values() if t.round == run.round and t.status not in ("dropped", "proposed")]
        run.ctx.trace.log("contenders.round", round=run.round, picked=picked,
                          live={g: [h.id for h in _live(run, g)] for g in s.groups})
        return usage, bool(picked) or not atomic_tests.stop_without_gain(run)
    asked = await staged(run, claims_step(run))
    usage += asked.usage
    made = [s.claims[cid] for cid in apply_claims(run, asked.parsed)]
    if made and run.param("expects_check", False) and run.ctx.budget.ok():
        asked = await staged(run, check_step(run, made))
        usage += asked.usage
        apply_check(run, made, asked.parsed)
    chosen = pick(run, int(run.param("contender_k", 3)))
    if chosen and run.ctx.budget.ok():
        if run.param("candidate_analysis_concurrent", True):
            results = await asyncio.gather(*(staged(run, test_step(run, c)) for c in chosen))
        else:
            results = [await staged(run, test_step(run, c)) for c in chosen]
        for c, got in zip(chosen, results, strict=True):
            usage += got.usage
            apply_test(run, c, got.parsed, got.retrievals)
        usage += await denoise.run_pass(run)
        whittle(run)
    run.ctx.trace.log("contenders.round", round=run.round, picked=[c.id for c in chosen],
                      live={g: [h.id for h in _live(run, g)] for g in s.groups})
    return usage, True


# -- what finalize is told -----------------------------------------------------------------------

_FINALIZE = (
    "## Contenders\n\n"
    "The answer is one surviving piece from each group, joined in the format the question asks. Pieces were "
    "removed only by robust test results; each removed piece names the claim that removed it. Where a group "
    "still has several pieces, choose the one with the most robust support and say which claims would have "
    "told them apart. Do not answer with a removed piece unless a robust finding overturns the claim that "
    "removed it."
)


_FINALIZE_BAYES = (
    "## Contenders\n\n"
    "The answer is one piece from each group, joined in the format the question asks. Each live piece shows "
    "its chance of being the answer, built from every test run: each answer moved the chances by how much "
    "the pieces' rules expected it, weighted by how often reruns of the test gave the same answer. Removed "
    "pieces name why. Answer with the piece of highest chance in each group unless a robust finding gives a "
    "reason not to; if you choose another, say which finding and why."
)


def block(run: Any, tag: str) -> str:
    if tag.split(".")[0] != "finalize" or str(run.param("finalize", "ranked")) == "contenders":
        return ""
    from sheldon.methods.sheldon import bayes  # noqa: PLC0415

    extra = f"\n\n**Tests run**\n\n{run.state.render_atests()}" if run.state.atests else ""
    head = _FINALIZE_BAYES if bayes.on(run) else _FINALIZE
    return f"{head}\n\n**Groups and pieces**\n\n{render_pieces(run)}{extra}"


def extend(run: Any, tag: str, prompt: Prompt) -> Prompt:
    if not getattr(run.state, "contenders_on", False):
        return prompt
    extra = block(run, tag)
    return Prompt(system=prompt.system, user=f"{prompt.user}\n\n{extra}") if extra else prompt
