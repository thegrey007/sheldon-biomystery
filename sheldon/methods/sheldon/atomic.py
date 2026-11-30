"""`atomic: true`: what makes a hypothesis atomic, as code can check it.

An atomic claim is a short, self-contained sentence that conveys one piece of
information about one subject (the atomic facts of FActScore, Min et al. 2023;
"self-contained" as in SAFE, Wei et al. 2024), settled by one test. Code can
check the form, not the meaning: one subject, named by the statement, and no
list of several things in either. The rest is asked of the model in the
prompt (`prove.py`).
"""

from __future__ import annotations

import re

#: a subject that is several things
_SUBJECT_SEP = re.compile(r",|;|/|\bor\b|\band\b|&|\+", re.I)
#: a statement that hedges over several things
_HEDGE = re.compile(r"\b(one of|either|any of|among)\b", re.I)
#: "A, B and C" / "A, B, C or D": three or more items in a row
_LIST = re.compile(r"\b[\w.\-]+(?:\s*,\s*[\w.\-]+)+\s*,?\s+(?:and|or)\s+[\w.\-]+", re.I)
#: "A or B" between two names (a capital or a digit in each)
_OR_NAMES = re.compile(r"\b([A-Z0-9][\w.\-]*[A-Z0-9][\w.\-]*)\s+or\s+([A-Z0-9][\w.\-]*[A-Z0-9][\w.\-]*)\b")


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()).strip()


def several(subject: str, statement: str) -> str:
    """The text that names several things, or "" if the claim is about one."""
    subj = str(subject or "").strip()
    if subj and _SUBJECT_SEP.search(subj):
        return subj
    st = str(statement or "")
    for pat in (_LIST, _OR_NAMES, _HEDGE):
        m = pat.search(st)
        if m:
            return m.group(0).strip()
    return ""


def names_subject(subject: str, statement: str) -> bool:
    s = _norm(subject)
    return bool(s) and f" {s} " in f" {_norm(statement)} "


def same(a: str, b: str) -> bool:
    return _norm(a) == _norm(b)
