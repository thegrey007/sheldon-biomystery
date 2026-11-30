"""How select chooses: `select_mode`.

Unset, select reads its usual instructions: prefer tests that would settle what
the evidence leaves open, spread across regions. Each round explore proposes
hypotheses in the least explored regions, so the slots keep going to new ideas
and nothing narrows the run as it learns (hb028: revise's diabetes refinement
was dropped in round 2 for three new regions).

- `decay`: a candidate is *new* when explore proposed it this round, and
  *builds on* what was tested otherwise (a refinement, a standing part of a
  split, a repair, a revived hypothesis). At most
  round_half_up(k * e0 * d^(r - 2)) of round r's slots go to new candidates
  (`select_decay: {e0, d}`, default 2/3 and 0.4: with k = 3 that is 2, 1, 0
  in rounds 2, 3, 4); slots the build-on candidates cannot fill go to new ones.
  The form is sent back once when it takes more new candidates than that while
  build-on candidates were left out; past that, code keeps select's first new
  picks and fills the freed slots with build-on candidates, best-backed first.
- `support`: no quota and no word about new hypotheses or regions: choose the
  k candidates the evidence supports most.

Round 1 has no select either way.
"""

from __future__ import annotations

from typing import Any

MODES = ("default", "decay", "support")


def mode(run: Any) -> str:
    m = str(run.param("select_mode", "default") or "default")
    if m not in MODES:
        raise ValueError(f"sheldon: unknown select_mode {m!r}; use one of {', '.join(MODES)}")
    return m


def _decay(run: Any) -> tuple[float, float]:
    cfg = run.param("select_decay", None) or {}
    return float(cfg.get("e0", 2 / 3)), float(cfg.get("d", 0.4))


def is_new(run: Any, h: Any) -> bool:
    """Proposed by explore this round: born now, with no parent."""
    return h.born == run.round and not h.parent


def candidates(run: Any) -> tuple[list[Any], list[Any]]:
    """The pending candidates, split into (new, build-on)."""
    from sheldon.methods.sheldon.state import PENDING  # noqa: PLC0415

    pending = run.state.of(PENDING)
    return [h for h in pending if is_new(run, h)], [h for h in pending if not is_new(run, h)]


def quota(run: Any) -> int | None:
    """How many of this round's slots may go to new candidates; None when no quota."""
    if mode(run) != "decay":
        return None
    k = int(run.param("select_k", 5))
    e0, d = _decay(run)
    share = e0 * d ** max(run.round - 2, 0)
    n = min(k, max(0, int(k * share + 0.5)))
    _, build = candidates(run)
    # slots the build-on candidates cannot fill are not wasted
    return max(n, k - len(build))


def context(run: Any) -> dict[str, Any]:
    """What the select prompt needs: the mode, and under `decay` the quota and the two lists."""
    m = mode(run)
    ctx: dict[str, Any] = {"select_mode": m, "quota": None, "new_ids": [], "build_ids": []}
    if m == "decay":
        new, build = candidates(run)
        ctx.update(quota=quota(run), new_ids=[h.id for h in new], build_ids=[h.id for h in build])
    return ctx


def require(run: Any) -> Any:
    """Under `decay`, the hand-in check: too many new candidates while build-on ones were left out."""
    if mode(run) != "decay":
        return None
    n = quota(run)
    new, build = candidates(run)
    new_ids, build_ids = {h.id for h in new}, [h.id for h in build]

    def need(out: Any) -> str | None:
        chosen = list(dict.fromkeys(getattr(out, "chosen", None) or []))
        took = [c for c in chosen if c in new_ids]
        left = [b for b in build_ids if b not in chosen]
        if len(took) <= n or not left:
            return None
        return (f"you chose {len(took)} new hypotheses ({', '.join(took)}); this round at most {n} may be new. "
                f"Fill the other slots from the hypotheses that build on what was tested: {', '.join(left)}.")
    return need


def trim(run: Any, chosen: list[str]) -> list[str]:
    """Under `decay`, hold the choice to the quota: keep the first new picks,
    fill the freed slots with build-on candidates, best-backed first."""
    n = quota(run)
    if n is None:
        return chosen
    s, k = run.state, int(run.param("select_k", 5))
    new, build = candidates(run)
    new_ids = {h.id for h in new}
    took = [c for c in chosen if c in new_ids]
    if len(took) <= n:
        return chosen
    dropped = took[n:]
    kept = [c for c in chosen if c not in dropped]

    def backing(h: Any) -> tuple[int, int]:
        sup, ref = s.counts(h.parent or h.id)
        return (sup - ref, h.born)

    fill = [h.id for h in sorted(build, key=backing, reverse=True) if h.id not in kept][: k - len(kept)]
    out = kept + fill
    run.ctx.trace.log("select.quota", round=run.round, quota=n, dropped=dropped, filled=fill)
    return out
