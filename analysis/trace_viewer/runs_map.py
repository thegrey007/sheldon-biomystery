"""Which run folder holds each (method, task), and every try behind it.

Haiku sometimes hands in its explore submit with a list field pasted as one
block of text; SHELDON cannot read it, so the run stores no hypotheses and
tests nothing ("lost"), or the retry step crashes ("crashed"). Where a later
try stored its hypotheses, that try replaces the first one; where no try did,
the run is shown as it is.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_BASE = ROOT / "runs"
#: the runs made in the old repo (exp097-exp106), linked in as runs_old/
_OLD = ROOT / "runs_old"


def _run(tag: str) -> Path:
    hits = sorted([*_BASE.glob(f"biomysterybench__*__full__{tag}__*"),
                   *_OLD.glob(f"biomysterybench__*__full__{tag}__*")])
    if len(hits) != 1:
        raise SystemExit(f"run tag {tag!r}: expected one folder, found {len(hits)}")
    return hits[0]


T8 = ["hb041", "hb048", "hb003", "recn4p43tkgazjeqy", "recoyp6qrymldcjle", "hb030", "recx4bsaa5zoxy3nv", "hb021"]
FIRST4 = ["hb041", "hb048", "hb003", "recx4bsaa5zoxy3nv"]
REST4 = [t for t in T8 if t not in FIRST4]

# every try, in order: (run tag, outcome). outcome: ok | lost | crashed
TRIES: dict[tuple[str, str], list[tuple[str, str]]] = {}
for t in FIRST4:
    TRIES[("haiku", t)] = [("exp101haikucontrol", "ok")]
    TRIES[("haiku_gold", t)] = [("exp100goldhaiku", "ok")]
TRIES[("haiku", "recx4bsaa5zoxy3nv")] = [("exp101haikucontrol", "lost"), ("exp103haikucontrolrerun", "lost"), ("exp104haikucontrolrerun2", "ok")]
TRIES[("haiku_gold", "hb048")] = [("exp100goldhaiku", "lost"), ("exp102goldhaikurerun", "ok")]
TRIES[("haiku_gold", "recx4bsaa5zoxy3nv")] = [("exp100goldhaiku", "lost"), ("exp102goldhaikurerun", "ok")]
for t in REST4:
    TRIES[("haiku", t)] = [("exp106haikucontrolrest", "ok")]
    TRIES[("haiku_gold", t)] = [("exp105goldhaikurest", "ok")]
TRIES[("haiku", "hb021")] = [("exp106haikucontrolrest", "lost")]
TRIES[("haiku_gold", "hb030")] = [("exp105goldhaikurest", "lost")]
TRIES[("haiku_gold", "recoyp6qrymldcjle")] = [("exp105goldhaikurest", "crashed")]


def _shown(tries):
    """The try the page shows: the last one that stored its hypotheses, else the last one."""
    ok = [x for x in tries if x[1] == "ok"]
    return (ok or tries)[-1]


# method -> task -> run folder
RUN_OF: dict[str, dict[str, Path]] = {
    "direct": {t: _run("exp098") for t in T8},
    "sheldon": {t: _run("exp097") for t in T8},
    "haiku": {}, "haiku_gold": {},
}
STATUS: dict[tuple[str, str], str] = {}
for (m, t), tries in TRIES.items():
    tag, outcome = _shown(tries)
    RUN_OF[m][t] = _run(tag)
    STATUS[(m, t)] = outcome


def tries_of(method: str, task: str) -> list[dict]:
    return [{"tag": tag, "outcome": o} for tag, o in TRIES.get((method, task), [])]
