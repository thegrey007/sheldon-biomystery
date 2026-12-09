"""`final_votes: N` (N >= 2, `finalize: contenders`): the final step runs N times at once from the same inputs, each
in its own work folder, and one call with no tools picks the answer that agrees with the most others (universal
self-consistency). The picked sample's form is the final answer; a sample with no form takes no part."""

from __future__ import annotations

import asyncio
from typing import Any

from sheldon.methods.sheldon import stages
from sheldon.methods.sheldon.run import Asked, Step, staged
from sheldon.methods.sheldon.schemas import SUBMIT_FINAL_VOTE, FinalVoteOut

#: the part of each sample's reason that the vote call reads
REASON_CHARS = 600


def count(run: Any) -> int:
    return int(run.param("final_votes", 1) or 1)


def on(run: Any) -> bool:
    return count(run) >= 2 and str(run.param("finalize", "ranked")) == "contenders"


def answers_text(samples: list[Any]) -> str:
    return "\n\n".join(f"Answer {i + 1} (confidence {float(getattr(o, 'confidence', 0.5)):g}):\n{o.answer}\n"
                       f"Reason, start: {str(getattr(o, 'reason', ''))[:REASON_CHARS]}"
                       for i, o in enumerate(samples))


async def decide(run: Any) -> Asked:
    """The final step N times, then the vote. Returns the picked sample's Asked, with the usage of all calls."""
    n = count(run)
    steps = []
    for i in range(n):
        step = stages.final_step(run)
        step.context["work_folder"] = f"votes/v{i + 1}"
        steps.append(step)
    asked = await asyncio.gather(*(staged(run, s) for s in steps))
    usage = sum((a.usage for a in asked[1:]), asked[0].usage)
    valid = [a for a in asked if a.parsed is not None and str(a.parsed.answer).strip()]
    if len(valid) <= 1:
        run.ctx.trace.log("finalize.votes", samples=n, valid=len(valid), pick=1 if valid else None)
        out = valid[0] if valid else asked[0]
        return Asked(out.parsed, usage, out.retrievals, out.stopped_by)
    samples = [a.parsed for a in valid]
    vote = Step("final_votes", {"task": run.task.question, "answers": answers_text(samples)}, FinalVoteOut,
                SUBMIT_FINAL_VOTE, "final_votes", steps=0, tools=False, required=True)
    picked = await staged(run, vote)
    usage += picked.usage
    k = int(picked.parsed.pick) if picked.parsed is not None else 0
    if not 1 <= k <= len(valid):
        # No usable vote: the sample with the highest confidence.
        k = 1 + max(range(len(samples)), key=lambda i: float(getattr(samples[i], "confidence", 0.5)))
    run.ctx.trace.log("finalize.votes", samples=n, valid=len(valid), pick=k,
                      agreeing=(picked.parsed.agreeing if picked.parsed is not None else []),
                      note=(picked.parsed.note if picked.parsed is not None else ""),
                      answers=[str(o.answer)[:300] for o in samples],
                      confidences=[float(getattr(o, "confidence", 0.5)) for o in samples])
    out = valid[k - 1]
    return Asked(out.parsed, usage, out.retrievals, out.stopped_by)
