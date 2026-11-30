# Cost saving: where SHELDON's money goes, and how to keep the loops' context

Notes from the 10-task ARC-AGI-2 runs (`runs/arc-agi-2__sheldon__eval__arc2-10-*`,
config `087_arc_agi_2_sheldon_session.yaml`, $2.50 a task, gpt-5.6-terra, no effort
sent). Nothing here is built yet.

## Where the money goes

Every task in all three arms ended on the $2.50 cap after 1.7 to 1.8 rounds, and
74 to 81% of the spend was candidate analysis, the per-hypothesis loops.

Full method, 10 tasks:

| | per task | total |
|---|---|---|
| hypotheses tested | 10.4 | 104 |
| candidate-analysis iterations | 12.4 | 124 |
| model calls in candidate analysis | 88.5 | 885 |
| model calls elsewhere (plan, explore, select, finalize) | about 8 | |
| `run_python` runs | 76 | 763 |

What the $18.38 of candidate analysis was spent on ($2.50 per M input, $15 per M
output, cached input at 10%):

| | tokens | cost | share |
|---|---|---|---|
| output | 778k (879 a call) | $11.67 | 63% |
| new input | 1.83M (2.1k a call) | $4.57 | 25% |
| cached input | 8.58M (9.7k a call) | $2.15 | 12% |

- **Output is mostly reasoning.** A `run_python` snippet averages 856 characters
  (about 250 tokens) against about 880 output tokens a call. Hidden reasoning,
  at the model's default effort, is billed as output.
- **The code does not retype grids.** 618 of the 763 runs use the preloaded
  `demos` and `test_input` variables; only 10 typed a grid in.
- **The budget ends tasks early.** Round 1's five loops spend most of the
  budget, so the later rounds, where explore, the shared observations and
  exploit matter, mostly do not happen.

## What runs in parallel, and how many iterations

| setting | ARC (087) | ORCA / DiagnosisArena (096 / 098) | meaning |
|---|---|---|---|
| `n_initial` | 5 | 5 | hypotheses opened and tested in round 1 |
| `select_k` | 5 | 5 | at most this many tested in a later round; kept hypotheses take no slot |
| `candidate_analysis_concurrent` | true | true | a round's chosen hypotheses all run at once: up to 5 per task |
| `candidate_analysis_max_evals` | 3 | 3 | iterations per hypothesis per round; unscored tasks also stop when the agent says `done` or an iteration files nothing new |
| `candidate_analysis_probe_calls` | 12 (default) | 12 (default) | tool calls in one iteration, then one tool-free closing call |
| candidate analysis engine | our tool loop | codex (`timeout: 600`) | |
| task concurrency | 8 (we ran `-j 5`) | 10 per node | |

In the 10-task full run, 104 hypotheses got 124 iterations: most stopped after
one, at about 7 model calls each.

## How a hypothesis's loop holds its context today

- **Within one iteration**: one conversation. Each step appends the code and its
  output, and the next call resends the whole thread. Caching works: on hypothesis
  h3 of `1818057f`, new input per call was 100 to 3,000 tokens while the cached
  part grew from 6k to 18k.
- **Across iterations of one hypothesis**: a fresh conversation each time
  (`candidate_analysis.py`, the `for i in range(1, cap + 1)` loop). It carries only
  a summary under "Previous iterations" (iteration, score, artifact path, the
  loop's own notes, cut to 400 characters) and starts from the last artifact.
  The first call of each iteration is fully uncached (`cached 0`).
- **Across hypotheses**: separate conversations, run concurrently, sharing only
  the run's state and the retrievals directory.
- **Across rounds**: a kept, repaired or revived hypothesis is tested again in a
  new conversation.

Cost of the restarts: about 6k uncached tokens per iteration restart, 124
restarts over 10 tasks, so about $1.90 of the $18.38. More important is lost
context: the next iteration sees the notes, not the code it tried or the outputs
it saw.

## Proposal: one conversation per hypothesis per round

A param, `candidate_analysis_conversation`, default `per_iteration` (today), with
`per_round`:

- Iteration 1: the full prompt, as today.
- Iteration 2 and later: a short follow-up turn in the same conversation:
  - the iteration number and the cap
  - what the harness recorded: the score, the artifact
  - the revised claim, if the agent's revision was accepted
  - "build on your last file, refine, end with `submit_local`"
- The harness is unchanged between iterations: it reads the answer, files
  observations, applies the stop rules and charges the budget after each one.
- Expected effect: no re-read of the ~6k prompt per iteration, and the earlier
  code and outputs stay in view. Contexts grow (to about 40 to 50k over three
  iterations), so later steps cost more input. It changes the method, so it has
  to be measured against today's on the same tasks before an ablation uses it.

### On our tool loop (ARC)

`ctx.llm.converse(..., history=messages)` already continues a transcript; session
mode uses it for a round's deciding stages. The loop keeps each hypothesis's
`messages` for the round and sends the follow-up as the next user turn.

### On codex (ORCA-Bench, DiagnosisArena)

Codex continues a session with `codex exec resume <SESSION_ID> "<next message>"`.
Both the 0.128 the runs used and the 0.166 installed here have it.

1. Iteration 1 as today, but keep the call's working directory (it holds the
   call's private `CODEX_HOME=<work>/.codex` and session rollout) and record the
   session id (from `--json`'s first event, or the rollout's file name).
2. Iteration 2 and later: `codex exec resume <id> -` in the same directory, with
   the same `CODEX_HOME`, sandbox, jail and `-c` flags, the follow-up on stdin.
3. The harness reads the answer and charges the iteration as it does today.

What has to be handled:

| issue | what to do |
|---|---|
| `--output-schema` (forces the `submit_local` shape) is not on `exec resume` in 0.128; 0.166 has it | on 0.128: state the shape in the follow-up and rely on the existing structured-output recovery. Or move to 0.166 for every arm, which changes codex's version against the `hdo2` / `mdx8c` baselines |
| spend is read from the session rollout, and a resumed session appends to it with cumulative token counts | charge only the increase since the last iteration, or each one double-charges everything before it |
| `usd_watchdog` kills codex at the remaining budget, read off the same rollout | subtract the session's earlier spend the same way |
| working directories are throwaway, one per call | keep one per hypothesis per round; delete it after the last iteration |
| context grows | fine for 3 iterations; codex compacts long sessions itself |

Tests: offline, with a stand-in codex binary that records argv and stdin. Check
that iteration 2 and later use `exec resume` with the right id, directory and
message, and are charged only the increase.

Open question: on codex 0.128, rely on the text instruction plus recovery, or
move ORCA-Bench and DiagnosisArena to 0.166 for every arm, control included?

## Other levers

Each changes the method's settings, so each needs a decision.

- **A cheaper model for candidate analysis only**: the loops are most of the cost.
- **Fewer steps per loop**: lower `candidate_analysis_probe_calls` (12) or
  `candidate_analysis_max_evals` (3).
- **Fewer hypotheses per round**: `n_initial` and `select_k` from 5 to 3.
  Cheaper rounds mean more rounds fit in a budget.
- **More budget**: about $2.50 buys 1.7 rounds on ARC today.
- **Effort**: nothing sends an effort today; the model runs at its default. A
  lower effort for candidate analysis would cut the reasoning tokens that make
  up most of its output, at some cost in quality. Neither path can send one
  yet. The harness client (`sheldon/core/llm.py`) would need to pass
  `reasoning_effort`. Codex puts no effort on the wire for this endpoint
  whatever `model_reasoning_effort` says (`sheldon/engines/codex/engine.py`'s
  docstring); it needs `-c model_supports_reasoning_summaries=true`, which
  this repo has no option for. grill-hd's copy has one, `send_reasoning`.
