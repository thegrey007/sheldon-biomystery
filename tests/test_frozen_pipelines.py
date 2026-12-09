"""61, 62a and 62b are frozen: they must send exactly what they sent when they ran (code at 32706d9).

The fixtures in `tests/fixtures/frozen/` were recorded at that commit with `tests/frozen_pipeline.py`: a
scripted model drives the whole offline contender loop under each arm's own params, and every request it is sent
(system, messages, tool schemas, model settings) is hashed. The offline loop's system prompts were checked
against the real 62a run (`bmb-e-atests-final-a__1e1e37bff6`): every stage identical but finalize's last line,
which is the benchmark's answer format. `bmb.json` (macOS) and `bmb_linux.json` (the BMB container) hold the BMB side: each test task's text, the shell's tool and
environment, the sandbox command line, the judge's request and the shell's output text.

A failure here means a change reached a frozen arm. Put it behind a switch that is off by default instead of
re-recording. Re-record only for a change the user has approved for these arms:
`.venv/bin/python tests/frozen_pipeline.py tests/fixtures/frozen` (and the same in the container for
`bmb_linux.json`).
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import frozen_pipeline as fp
import pytest

FIXTURES = Path(__file__).parent / "fixtures" / "frozen"


def _load(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("arm", sorted(fp.FROZEN))
async def test_frozen_arm_sends_the_same_requests(arm):
    want = [tuple(x) for x in _load(f"{arm}.json")]
    got = [tuple(x) for x in fp.fingerprint(await fp.record(arm))]
    if got != want:
        missing, extra = Counter(want) - Counter(got), Counter(got) - Counter(want)
        stages = sorted({s for _t, s, _h in [*missing, *extra]})
        pytest.fail(f"{arm}: {sum(missing.values())} recorded requests no longer sent and {sum(extra.values())} "
                    f"new ones, in stages {stages}")


async def test_frozen_bmb_side_is_unchanged():
    if not (FIXTURES / fp.bmb_fixture()).exists():
        pytest.skip(f"no BMB fixture recorded on this platform ({fp.bmb_fixture()})")
    want, got = _load(fp.bmb_fixture()), await fp.bmb_fingerprint()
    diffs = [f"{tid}.{k}" for tid in want["tasks"] for k in want["tasks"][tid]
             if want["tasks"][tid][k] != got["tasks"].get(tid, {}).get(k)]
    diffs += ["judge"] if want["judge"] != got["judge"] else []
    diffs += [f"shell[{c}]" for c in want["shell"] if want["shell"][c] != got["shell"].get(c)]
    assert not diffs, f"the BMB side changed: {diffs}"
