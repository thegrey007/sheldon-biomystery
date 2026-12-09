# HANDOFF: where things stand (2026-12-06)

New chat: read this file first, then `CLAUDE.md` (every switch and config, through 62a / 62b), `findings.md` (the poster master file: every result, §5.5–5.6 has the latest pipeline and arms) and `RESEARCH_CONTEXT.md` (older history). The "Latest" section below is the state right now; everything after "The six test tasks" is older history, newest first.

## Ground rules (from the user)
- **Runs cost real money.** Ask before every run and state the expected spend. Use the smallest run that answers the question, one run per arm.
- **BMB runs only inside Docker:** `docker/biomystery/run.sh run -c configs/biomysterybench/<file>.yaml [--task a,b,...] [-j 2]`. Launch one paid run per command, never chained; run it in the background.
- **Never expose `meta/problems.csv` to an agent.** It holds every rubric. Never print `.env` or API keys (listing variable names is fine).
- **Any fix to the method goes through plan mode first** (memory `fixes-as-plan-first.md`). Show the plan, wait for approval, then build. Page/analysis changes don't need a plan.
- **Prompt wording:** the user edits prompt text closely. Keep their wording, keep bullet order, don't drop existing bullets when adding. Prompts for feature switches contain no domain worked examples (they leak into answers). New prompt text sits behind a switch, and the default render must stay byte-identical (use `{{ '' }}` after an inline `{% endif %}` to keep newlines).
- **Explaining:** beginner style, with real numbers from the traces and a "whole story in N sentences" ending. Draw diagrams with show_widget, not text flowcharts.
- **Results:** publish them as interactive artifacts with graded colours, from the real run files. Short, clean, one-line captions.
- **Git:** this folder is a git repo (branch `candidate-analysis-batch`, remote `cs224v` = github.com/thegrey007/sheldon-biomystery). Commit/push only when asked. Don't merge Mete's commit (`dcd42c1` / `5ca6e53` on `cs224v/main`, unrelated history, Claude-CLI engine); the user said leave it.
- Models: Haiku 5.5 for every stage (the user declined Opus for the judge/writer on cost). Judge on the benchmark side: Opus 5.5.

## Latest (2026-12-08): configs 76a / 76b built (not run): list from analysis, judge may add

- Why: on rectax, run 75's test t1 measured 77.06% in round 1, but the blind round-1 list stopped at 70% and the fixed list could not grow; only finalize, reading t1's number, answered 77%. The list step had the data guide and tool calls but used 2-11 of them (its prompt said not to test).
- Common issues in 75 (Results 6 tab of the contender loop page): the right answer was on the list in all 7 wrong tasks; chances barely moved (leader x1.2-1.8 the even share on 5 of 7), near-copy tests compounded one misleading measurement (recsvh: SBS3 pruned), some runners handed in placeholders (reccsl 5 of 15), finalize followed a flat leader.
- 76a = 75 + `list_explore` (3 methods, at most 20 guesses); 76b = 76a + `judge_add` (up to 2 a call at 0.1 / 0.3 / 0.6). Tests: `tests/test_list_explore.py` (11, incl. an offline loop per arm); frozen 61/62a/62b unchanged; 779 passed, smoke passes. Not run: one run per arm waits for the user's go.

## Latest (2026-12-07, latest): config 75 built (not run): free multiple-choice tests + fixed list

- Why: run 74 (4/16) only counts tests answered by printed numbers (yes/no or a band), so interpretive tasks (hb050: plain SHELDON 2/3, 74 wrong) never get evidence; and range narrowing blew reccsl's list up to 168 pieces and rectax's to 329.
- Offline replay of 47 recorded task-runs (`/private` scratch, not kept): trusting every answer (no denoise) drops top-1 from 15 to 10 and loses the right answer in 6; counting fragile by rerun agreement gives 12 top-1, 2 lost. So the check stays, the robust-only gate goes.
- `free_tests` + `contender_fixed_list` (CLAUDE.md has the detail); config `75_free_mcq_fixed_list_cli.yaml`: 5 tests a round, all run, judge rows 1 / 0.7 / 0.3 uncapped. Tests: `tests/test_free_tests.py` (8, incl. an offline loop with both switches); frozen 61/62a/62b unchanged; 768 passed.
- Run 75 on the original 6 (`bmb-e-mcq-cli__24237a1d5e`): 2/6, $2.99 list. Right: hb048 (diphenhydramine, first time in 70b-75; it was first on the round-1 list), hb041. Wrong: hb028 (Friedreich ataxia; T2D was listed), recsvh (SBS5; 74 had SBS3), recx4 (ACTB; MBNL1 listed), hb003 (PCSK9). Same total as 74 (2/6), different tasks.
- Run 75 on reccsl, rectax, hb050, hb047 (`bmb-e-mcq-cli__8098a429e9`): rectax right (77%, by finalize running CRISPResso -w 0 itself; 77% was not on the list, which stopped at 70%), hb047 wrong (the judge's rows moved Samples 1-6 to 47%, the right set 2nd at 13%), hb050 wrong (chances flat; pesticides), reccsl wrong (answered 11, right is 10, same as run 74); 4-task total 1/4, $1.83 list (slow reruns).

## Latest (2026-12-07, later): run 73 (1/6), config 74 built (not run)

- Run 73 (`bmb-e-favoured-cli__b90d949849`): 1/6 (hb041 tomato), $3.22 list. The right answer was never pruned; recsvh's picker stall fixed (6, 8, 6, 3, 7 tests), SBS3 #2 of 50 but finalize said SBS5; hb048 lost at the list step (diphenhydramine never listed). Row on Results 4 of the contender loop page.
- Its picker kept fewer than 8 tests in 15 of 28 rounds: of the skips, 74 same measure, 52 near-copy, 18 already run, almost all tests that differ only by a gene / scan / mass (`measure_key` strips numbers; 80% word overlap).
- Config 74 = 73 + `distinct_entities` (new) + `atest_repeat_entities`. Replay of 73's pools: 26 / 28 rounds fill 8 (the off replay matches the real picks exactly); `replay_narrowing.py` with the switch: right answer lost in 0 of 38 runs. Run 74 (`bmb-e-entities-cli__3d907264ca`, 16 tasks: our 6 + 10 from Mete's audit where plain SHELDON is unreliable): 4/16, $13.70 list ($0.86 a task); 74 of 80 rounds ran 8 tests. Right: hb041 tomato, recsvh SBS3 (first time in 70b-74), hb017, rece8y. On our 6: 2/6 (73: 1/6). Wrong on the new 10 where Mete's plain SHELDON was often right: hb050 (2/3), reccsl (2/3), hb047 (1/3); rectax answered 79% (direct 64%). hb048 lost at the list step again (hydrocodone); hb028 named diabetic cardiomyopathy (judge: heart, samples are muscle). Results 5 tab of the contender loop page.

## 2026-12-07: run 72, the narrowing replay, config 73 built
- **Run 72** (`bmb-e-testlog-cli__08646ddac4`, 70b + test log + robust only + 8 of 12): 2/6 (hb041 tomato, hb048 diphenhydramine, its first ever), $3.62 list price (70b: 1/6, $4.17). The writer cost fell only $2.73 → $2.03, not to ~$0.6 as planned.
  - Bug found: on recsvh all 7 round-1 tests were fragile/artifact, so under robust-only every r = 0; the info picker's expected r (`bayes.expected_r`, the mean r so far) became 0, every gain 0, and rounds 2-5 picked no test. Fixed behind `pick_fixed_r`.
- **Narrowing replay** (`analysis/contender_explainer/replay_narrowing.py` → `replay_narrowing.json`, Narrowing tab of the contender loop artifact, v24): 33 recorded Bayes runs replayed offline under 13 number schemes × judge cap (none / 0.1 / 0.25 / 0.5) × prune (0-0.5) × robust (own / on / off). Exact on the 23 row-judged runs.
  - No setting narrows the pool by more than ~4% without losing the right answer in some run; today's (1 / 0.7 / 0.05, cap 0.25, prune 0.05) already loses it in 2 (70b recx4, 71 recsvh).
  - Losses come from single wrong ×0.05 rule-outs by robust tests (a failed lookup "MBNL1 has no transcript rows", a top-of-ranking question "is SBS5 largest"), not from pile-ups of weakens.
  - The judge cap barely matters (0-1 run, ~1 point of pool): only 19 edits were ever clipped; 34 judge reasonings say it held back because of the limit, which the replay cannot recover.
  - Best safe setting: favoured ×1.25, rule out 0.3, cap 0.25, prune 0.05, robust only: 0 lost, right answer top-1 in 8 (today 6).
- **Config 73** (`73_favoured_ruleout_cli.yaml`, tag `bmb-e-favoured-cli`, built, tested offline, not run): 72 + `pick_fixed_r` + `bayes_rule_out: 0.3` + `row_favoured: 1.25`. Real `bayes.chances`/`prune` under its numbers reproduce the replay on all 22 capped recorded runs. Expected about $3.5-4.5 list price for the 6 tasks. Ask before launching.
- Tests: 757 passed, 7 skipped on the Mac; frozen 61 / 62a / 62b unchanged. Nothing committed.

## 2026-12-06: data guide runs, config 72 built
- **Data guide** (`data_guide`, `data_guide_no_answer`; CLAUDE.md has the details), all through the Claude Code CLI on the subscription, 6 tasks:
  - run 70 (`bmb-e-guide-cli__253c01fcc9`): stopped in round 1, two of its first three guides stated a guess; no answers.
  - 70b (`bmb-e-guide-strict-cli__5692149b5c`): 1/6 (hb041), $4.17 list price. 62a (API) was 3/6. Guides clean; runner re-reads (ls/head/wc) fell from ~35% to ~0-23%. The two lost tasks (recx4, recsvh) were lost at finalize on near-flat chances; route (CLI vs API) is a confound.
  - 71 (`bmb-e-guide-until10-cli__9a0f085030`, `until_live: 10`): 1/6, $23.81. The user dropped this direction.
  - Page: Results 4 tab of the contender loop design artifact (62a / 70b / 71 as an arm × task grid); `analysis/data_guide/compare.py` makes the per-task guide table.
- **Findings behind config 72** (62a and the 60a-71 runs):
  - the writer is 36% of 62a's cost and 65% of 70b's; 85% of its prompt is the Observations block, half of it verdict lines;
  - fragile tests count whenever their reruns agree (269 counted); per test they move the right answer at random (16 up / 14 down / 42 flat), and a replay without them changes no run's right/wrong result.
- **Config 72** (`72_test_log_cli.yaml`, built, tested offline, not run): 70b + `test_log` + `bayes_robust_only` + 12 written / 8 run, $1.5 per task. Expected about $3-3.5 list price for the 6 tasks. Ask before launching.
- Tests: 752 passed, 7 skipped on the Mac; 759 passed in the egress container. Nothing committed.

## Latest (2026-12-05): Mete's Claude CLI work merged, 61 / 62a / 62b frozen
- **Merged** Mete's two commits on `cs224v/candidate-analysis-batch` (`3ab9297` Claude CLI engine/provider, plan gate, spend ledger, per-task egress proxy, about 60 new contender switches; `1735489` BIOMYSTERY.md, Docker) by fast-forward; not committed on top yet.
- **The user's rule:** keep his switches, but 61 / 62a / 62b must send exactly what they sent when they ran. "Run 62a" means that exact pipeline.
- **How that is checked:** `tests/test_frozen_pipelines.py` + `tests/frozen_pipeline.py` + `tests/fixtures/frozen/` (recorded at `32706d9`):
  - every model request of the offline contender loop under each arm's own params (a scripted model drives all stages: list, writer, runners, denoise with reruns, row judge, Bayesian update, prune, finalize; 90-108 requests per arm);
  - the BMB side: task text, shell tool, sandbox command line, judge request, shell output.
  - The offline system prompts were compared with the real 62a / 62b / 61 traces: every stage identical (finalize identical once its last line is BMB's answer format).
- **What Mete's code changed for those arms, now behind switches or put back:**
  - plan prompt bullets + `kept_passages` rejection → `plan_keeps_question` (on in his config 63);
  - the list step's `set` piece form → only under `contender_sets` (`schemas.with_sets`);
  - the shell's truncation note → the old wording;
  - two whitespace slips in his `test_run.prompt` / `finalize_contenders.prompt` edits → fixed;
  - Docker: `Dockerfile` back to the old recipe, tinyproxy at 8888 back in the entrypoint, image `sheldon-biomystery-batch` and cache volume `sheldon-biomystery-batch-cache` kept; his additions are a layer on top (`egress.Dockerfile`) used for CLI runs.
- **Kept on purpose:** inside the sandbox, a root command drops CAP_SYS_ADMIN / CAP_NET_ADMIN (closes a remount route to `meta/problems.csv`); OOM priority on agent commands; leftover commands killed after a task; rebuildable workspace files deleted after scoring; 50 GB free-disk gate; spend ledger `.spend/`.
- **New configs** (none run):
  - `62a_row_conservative_capped_mykey.yaml`: the exact 62a pipeline on the user's own API key (only model ids change; new run id);
  - `62a_row_conservative_capped_cli.yaml` (tag `bmb-e-atests-final-a-cli`): 62a's method on the subscription through the Claude Code CLI. **A separate arm**: Claude Code runs the turn loop, every form field is required, the CLI caches prompts itself (1 h), the $1 cap is CLI list price, egress proxy instead of 8888.
  - Our poster baselines were renamed `65_sheldon_plain*` / `66_direct*` (were 63 / 64; run ids unchanged), since Mete's `63_contenders_claude_cli.yaml` took 63.
- **Mete's CLAUDE.md text** (now in CLAUDE.md) documents his switches and names configs 57-98 that live in his own repo, including `68_row_conservative_capped_haiku_cli.yaml`, "the partner's 62a in the CLI environment", which is not in this repo.
- **To run on the subscription:** the user runs `claude setup-token` and `export CLAUDE_CODE_OAUTH_TOKEN=...` in their own terminal (never handle the token), then `docker/biomystery/run.sh run -c configs/biomysterybench/62a_row_conservative_capped_cli.yaml -j 2`. Calls count against the plan's limits; the plan gate waits for resets.
- **A rerun of 62a lands in a new folder:** the 3/6 run `bmb-e-atests-final-a__1e1e37bff6` was launched with `--task recx4bsaa5zoxy3nv,hb028,hb048,hb041,recsvhviava5okg19,hb003 -j 2` (task order is in the hash) and is complete, so resume would skip it.
- Tests: 740 passed, 7 skipped.

## Latest (2026-12-01 → 12-04)

### Money / keys: read before any run
- The genie proxy key (`sheldon-runtime-1`, `ANTHROPIC_BASE_URL` in `.env`) **hit its $200 budget on 2026-12-01**. `.env` still points at the proxy (has `ANTHROPIC_BASE_URL`).
- To run on the user's own key: `.env` needs `ANTHROPIC_API_KEY` set to their key and `ANTHROPIC_BASE_URL` unset, and the config needs Anthropic's own model ids (`model: claude-haiku-5-5`, `params.benchmark_opts.judge_model: claude-opus-5-5`), because the proxy aliases (`system.ai.claude-haiku-5-5`, `claude-opus-5.5`) don't exist on the public API. Examples: `65b_sheldon_plain_mykey.yaml`, `66b_direct_mykey.yaml`, `62a_row_conservative_capped_mykey.yaml` (61 / 62b have none yet). Changing the model id changes the run hash (a new run folder).
- No prompt caching on either route (the proxy drops markers; see CLAUDE.md).

### The default arm and the two latest arms
- **Config 61** (`61_finalize_contenders.yaml`) is the default contender-loop arm. In order: list candidates → write 9 yes/no or category tests a round → pick up to 5 by expected information gain → a blind runner answers each test → denoise (six checks plus 10 reruns → reliability r) → row judge → Bayesian update → prune below 1/20 of the leader → stop at 90% or after 5 rounds → contender finalize. In the update, only the row of the answer that came up is used: chance × (r · w + 1 − r). The finalize is told to adhere to the chances, start from the leader and treat the judge as the final authority. Full step table + worked example: `findings.md` §5.5.
- **62a** (`62a_row_conservative_capped.yaml`, tag `bmb-e-atests-final-a`) = 61 with three changes:
  - the writer is told to update conservatively and use rule-out sparingly (`writer_conservative: true`);
  - the judge may only use 1 and 0.7 (`judge_values: [1, 0.7]`);
  - each judge edit is capped at ±25% of the row it was given (`judge_cap: 0.25`); neutral (all 1) is uncapped.
- **62b** (`62b_share_row_capped.yaml`, tag `bmb-e-atests-final-b`) = 61 with the whole-table share scoring (`bayes_score: share_row`), shown to the judge as one row scaled to max 1, plus the ±25% cap. The writer is back to 60d's instructions.
- The code for these is in commit `32706d9`, which is pushed. Tests: 528 passed, 1 skipped.

### Results (one run per arm, all six tasks, Haiku 5.5, $1 cap)
| Arm | Right | Cost | Notes |
|---|---|---|---|
| 62a | **3 / 6** (recx4 MBNL1, hb041 tomato, recsvh SBS3) | $2.86 | recx4: MBNL1 tied 1st at 10.1%, the first Bayesian-arm win there. recsvh: SBS3 was 12th of 25 at 3.5%; finalize ran its own spectra-to-signatures fit (7 commands) and answered SBS3 against the chances. Judge: 53 keep / 4 edit / 40 neutral of 97. Nothing settled. |
| 62b | 1 / 6 (hb041) | $3.00 | recx4: QKI (MBNL1 2nd at 7.1%, RBM39 led). hb048 hit the $1 cap; diphenhydramine never listed (53 common drugs). Judge: 47 / 10 / 45 of 102. |
| 61 | 0 / 1 (recx4 only, SRSF1 settled at 93% in r3) | ~$0.4 | the writer and judge over-pushed, hence 62a / 62b |
| 62a, recx4 alone (earlier) | 0 / 1 | $0.43 | same config as the 3/6 run, so recx4 is noisy |
| **65 plain SHELDON** (`65_sheldon_plain.yaml`, was 63; made in another session) | 2 / 6 (hb028, hb041) | $2.33 | run `bmb-sheldon-plain__fbb7c594af`; an earlier folder `__892ddfa1c3` has no summary (abandoned) |
| **66 direct** (`66_direct.yaml`, was 64; one prompt + shell, made in another session) | 1 / 6 (hb041) | $0.36 | run `bmb-direct__ef0a4c5713` |

Caveat on 65's hb028 ✓: the handed-in answer is the plan step's JSON object (`situation` / `deliverable` / `requirements`), with "type 2 diabetes mellitus … diabetic cardiomyopathy" written inside `requirements`. This is the old finalize's leaked-plan-format bug. The judge graded it right, but it is not a clean answer. 65 / 66 are poster baselines on the same model and cap. **They are not yet in `findings.md` or on any page.**

**The very last run** (another session, 2026-12-01 15:49–16:18): a resume of config 41 (arm E denoise, tag `bmb-e-denoise-next`, `runs/..._bmb-e-denoise-next__261415caf3`) to redo recsvh, which had crashed on a rate limit on 11-27. It **failed with no answer**: the proxy returned 422 "Budget has been exceeded" ($200.03 of $200) partway through ($0.43 spent). That folder's hb028 (✗) and hb041 (✓) are from the original 11-27 run, so arm E on recsvh still has no result.

Per-task tables for 62a / 62b, with the leader and where the right answer ended: `findings.md` §5.6.

### Open problems (what the next fix should target)
1. **The judge neutralises about 40% of tests** (62a and 62b), so the chances stay flat, nothing settles and finalize decides. The over-pushing from 61 is fixed, but now almost nothing moves.
2. **Finalize often overrides the chances.** It answered against the ranking in 62a recsvh (and was right) and in 62b recx4 (wrong). In 60d it went against the chances too.
3. **hb048 never lists diphenhydramine** unless the listing step happens to (it did only in config 56).
4. **hb003 and hb028:** the right answer stays live but low (1–6%).
5. One run per arm is noise-level (recx4 went both ways under 62a).

### Pages
- **Contender Loop Design** (the main page now): https://claude.ai/artifact/8PP3UrqWKzzjM1HWov56yL (version 18). Tabs:
  - How it works: config 61, with a made-up "Which fruit?" example;
  - Results: 55 / 56;
  - Results 2: 58a;
  - Results 3: 60a–62b. Pick a run, then a round, then a test to step the chances. Every run now has a **Finalize** row after round 5: the chances finalize was given, its pick (✔) and its rank, its confidence, every command it ran with the output (expandable), and its reason. Finalize doesn't change the chances.
- To rebuild it: run `.venv/bin/python analysis/contender_explainer/build.py`, then `cp analysis/contender_explainer/index.html docs/contender_loop_design.html`, then publish `docs/contender_loop_design.html` to that URL.
  - A new arm needs a line in `BAYES_ARMS` and a colour in `col` in `template.html`.
  - `tag_runs` takes the newest folder per task and skips finalize-only replays.
- Local preview: launch config `contender-explainer` (port 8766). It shows "Â" mojibake because the local server sends no charset; the published page is fine.
- Older pages: the Trace Audit https://claude.ai/artifact/Cm4W7YnoBjAqsmj1KQHTA2; Contender Loop Rounds https://claude.ai/artifact/Bj7nHdHczAosdkbMKZKABj; the recx4 Hypothesis Ledger https://claude.ai/artifact/3yhpzSoGiv2JqWHVwmRq3P.

### Uncommitted right now (since `32706d9`)
- `findings.md`: §5.6 results for 62a / 62b.
- `analysis/contender_explainer/{build.py, template.html, data.json, index.html}` and `docs/contender_loop_design.html`: the 62 arms and the Finalize round (`finalize_step` in `build.py`; `finalRow` / `finalPanel` in `template.html`).
- `configs/biomysterybench/65*.yaml`, `66*.yaml` (were 63 / 64): from another session, untracked.
- Since 2026-12-05: the merge fixes (see the section above), `tests/test_frozen_pipelines.py` + fixtures, the two 62a configs, `egress.Dockerfile`.

### Useful commands
- Finalize-only replay of a finished run: `-p resume_from=<run> -p finalize='"contenders"' -p rounds=0 --rounds 0` on its own config.
- Per-task summary for an arm (answer, leader, the right answer's chance and rank): import `analysis/contender_explainer/build.py` and read `results3()`. Each run dict has `rounds[-1]["bayes"]["end"]`, `finalize`, `final_reason`, `pieces`.
- Judge verdict counts: `rule_judge.verdict` events in `runs/<run>/traces/<task>.jsonl` (`applied`, `neutral`, `verdict`).

## The six test tasks
| Task | Gold (short form) |
|---|---|
| recx4 | MBNL1 knockdown |
| hb028 | diabetes (diabetic cardiomyopathy / type 2 diabetes) |
| hb048 | diphenhydramine |
| hb041 | tomato |
| recsvh | SBS3 |
| hb003 | ITGAV |

## What was built this session (all switches off by default)
**Arm 1: `prove_disprove: true`** (`prove.py`)
- Every hypothesis carries a prover test and a disprover test.
- Candidate analysis must report each test's result. The result is filed as an observation, so denoise tiers it.

**Arm 2: `atomic: true`** (`atomic.py`, which turns arm 1 on)
- Every hypothesis is one atomic claim, with these fields: subject, statement, test, true_if, false_if.
- The wording follows FActScore and SAFE.
- A claim that names several things is sent back. If it is still over the line after that, it is logged as `atomic.violation`.

**Arm 3: `contenders: true`** (`contenders.py`; staged mode only; needs `denoise`)
- Round 1 lists rival groups of answer pieces as a wide net. Every group gets a "none of these" piece.
- Each round:
  1. The model writes atomic claims, each with an `expects` table (what each live piece predicts).
  2. Code picks the top `contender_k` claims by min(pieces expecting true, pieces expecting false).
  3. Each picked claim is tested in its own call, blind to the pieces.
  4. Denoise tiers the result.
  5. `whittle` removes the pieces that a robust result refutes, but never empties a group.
- The run stops as `settled` when every group has one survivor.

**Arm 3 fixes** (on in config 51/52):
| Switch | What it does |
|---|---|
| `contender_kinds: N` | Each group must span N kinds, with no kind holding more than half the group. |
| `contender_widen` | Reopens a group's list when only one named piece plus "none of these" is left, or after a conflict. |
| `expect_grades` | Expectations are "must" or "likely". A robust miss on "must" removes the piece; a miss on "likely" is a strike, and `likely_strikes: 2` strikes from different claims remove it. The score counts only "must". |
| `expects_check` | A no-tools call downgrades doubtful "must" entries to "likely" before picking. |
| `contender_blind` | Planned as fix 1a. **Dropped and not built.** |

**Tests:** `tests/test_prove.py` (33) and `tests/test_contenders.py` (32). Full suite: 407 passed, 1 skipped.

## Results
| Config | What | Result | Cost (model / billed) |
|---|---|---|---|
| 47 | arm 1 on recx4, hb028 | 0/2 (ACTB, Barth). MBNL1 was live the whole run but its test was never selected. | $1.79 / $2.02 |
| 48 | arm 2 on recx4, hb028 | 0/2 (SRSF1, Barth). Claims drifted to single facts; MBNL1 was never proposed. | $1.08 / $1.29 |
| 49 | arm 3, 4 rounds, recx4 + hb028 | 0/2 (SRSF1 with MBNL1 still live; Friedreich ataxia). Type 2 diabetes was removed by one robust result on a wrong expectation. | $0.41 / $0.56 |
| 49 resumed (`bmb-e-contenders-resume__01dba03b96`) | recx4 run on to 8 rounds | **MBNL1 ✓**, the first correct SHELDON answer on recx4. It won a 4-way tie at finalize. | $0.28 / $0.44 |
| 50 | arm 3, 8 rounds, the other 5 tasks | 1/5 (hb041 ✓), so 2/6 across all six tasks. See the list below. | $1.44 / $1.92 |
| 52 | arm 3 + fixes, 5 rounds, hb048 + hb028 | 0/2 (morphine, Barth). **No claim was ever tested** (bug below). | $0.25 / $0.31 |
| 51 | arm 3 + fixes, 8 rounds, hb048 + hb028 + recx4 | written, **never run** | – |

Config 50, task by task:
- **hb048:** the gold answer was never listed (all 20 pieces were sulfonamides).
- **hb028:** the gold answer was dropped by a wrong expectation.
- **recsvh:** SBS3 was still live, among 63 live pieces.
- **hb003:** ITGAV was still live, with 39 of 40 pieces live.

Config 52 also showed:
- The kinds fix worked: hb048 listed 15 pieces across 13 kinds. Diphenhydramine was still missing.
- Both diabetes pieces were listed and stayed live.

## Failure patterns in arm 3 (from config 50)
1. The list anchors on the first strong signal (hb048).
2. One wrong expectation removes the right answer for good (hb028).
3. Claims touch only a few pieces, so pools stay huge (recsvh, hb003).
4. Fragile tests waste rounds.
5. Ties are broken by finalize.

The fixes target patterns 1 and 2.

## DONE 2026-11-29 (later): picker fix, strong/lean grades, set of 8 claims (built, not yet run)
- Analysis page: **Contender Loop Rounds** https://claude.ai/artifact/Bj7nHdHczAosdkbMKZKABj (`analysis/contenders_rounds/extract.py` → `rounds.json`, `index.html`). Over 50 arm 3 rounds: 299 claims, 111 tested, 45 robust, 94 pieces removed; 9 of 251 claims split the pool well; 15 rounds tested fewer than 3.
- Built (plan: `~/.claude/plans/zesty-squishing-umbrella.md`):
  - `expect_grades` is now strong / lean, and a one-level form is sent back once.
  - `contender_set`: 12 claims are written, omitted pieces count as "–", an uncovered piece is sent back once, and a greedy set of 8 is picked by expected removal.
  - `contender_odds: equal | evidence`.
  - The old picker no longer stops at a 0 sure-score.
- Tests: 418 passed, 1 skipped.
- Offline replay on recorded claims: config 52's rounds now pick 4–6 claims (was 0); config 50's pick 6 of 6 (was 3).
- New problem seen: recsvh rounds 7–8 wrote the same test 5–6 times, so only 1 claim could be picked.
- **Superseded:** 53/54 were never run; see the atomic tests section below.
- **After that, the next plan:** trim the claim-writing prompt, which grows 16k → 71k tokens and is 38% of spend. Ideas: past claims without their expects tables, drop test side-notes, a compact pool view.

## DONE 2026-12-01 (latest): row scoring + row judge + finalize that adheres to the chances (61, built, not run)
- Finalize-only replays of the first 61 finalize on 60a-60e: all SRSF1 (0/5); on 60d it ignored the chances and counted fragile t1. The judge's t1 rewrite was incomplete (SRSF1 still hit in the other rows, so still favoured ×1.61 under share scoring).
- Built: `bayes_score: row`, `rule_judge: row`, the writer's direct-read row rule, the new finalize "How to answer" + judge bullet. Offline: on 60d's state, row scoring with the old writer rows drops MBNL1 9.6% → 5.6% (confirming rows were written as all-1s), hence the writer rule. Tests 523 passed; smoke passes; default prompts unchanged.

## DONE 2026-12-01: contender finalize, config 61 (built, not run)
- Why: 60d's chances had MBNL1 tied first (9.6%) and SRSF1 6th (4.9%), yet finalize answered SRSF1 (0.3) with no reason; 60c did the same. The old finalize prompt was 106k characters of SHELDON material (observations repeated per candidate, pre-judge verdicts, the chances last) plus the plan step's leaked JSON-format requirements.
- `finalize: contenders` + `judge_reasoning` built (see CLAUDE.md); example render from 60d: `docs/finalize_61_example_60d.md`. Tests 516 passed; smoke passes; default prompts unchanged.
- Next: step 1 = finalize-only replays on 60a-60e (about $0.7), then step 2 = full 61 on recx4.

## DONE 2026-12-01: rule judge, configs 60d / 60e
- Why: 60a and 60b (recx4) both answered SRSF1. The deciding tests were robust readings whose rules were wrong: "SRSF1-201 lost" counted for SRSF1 (denoise: only one isoform, 11 of 11,022 do it, "does not show SRSF1 is the knocked-down gene"), and "MBNL1 missing from the files" counted against MBNL1 (60b t1, ×3.6). Replaying 60a's 22 tests under rerun r, tier weights or both left MBNL1 second in every case.
- `rule_judge.py`: `pending` (counted, unjudged), `judge_step` (no tools; candidates, rules with names, denoise notes, checks, reruns; no chances), `_need` (one send-back), `apply_judge` (quote must be in the test's notes), `run_pass` (round and final pass). `bayes.effective_log` / `rules_of` read `judged_rules` and the dials. Prompt `rule_judge.prompt` (rewrite / dials blocks; dials told to set both to none when the rules misread the answer).
- Replay with hand verdicts: 60a t10 none/none → SRSF1 31.7 → 16.7%, MBNL1 10.9 → 13.3%; 60b t1 flipped → SRSF1 35.6 → 28.0%, MBNL1 5.2 → 25.4%.
- Tests 507 passed, 1 skipped; ruff clean on changed files; smoke passes.
- Runs on recx4: 60a ✗ SRSF1 ($0.44), 60b ✗ SRSF1 ($0.45), 60c running; 60d and 60e next.

## DONE 2026-12-01: Bayesian chances, configs 60a / 60b / 60c
- Plan: `~/.claude/plans/zesty-squishing-umbrella.md` (approved).
- `bayes.py`: `likelihood` (rule weights divided by their sum over outcomes), `blended` (r · L + (1 − r)/K), `chances` (recomputed from counted tests; same-`measures` tests count once; tests before a group's `State.restart` skipped), `prune`, `widen`, `settled`, `info_gain`, `expected_r`. Wired in `atomic_tests._bayes_update` (replaces strikes in `whittle`), `_pick_info`, `contenders.shares` / `render_pieces` ("chance x") / `settled` / finalize text.
- Reliability: `denoise.check_step` shows a test's question, method and rule conditions; `DenoiseBayesOut` adds `reruns` (soft send-back once under 10); `apply_check` → `_reliability` (agree = reruns on the fired rule with a printed value; artifact → 0). `AtomicTest.reruns`, `agree`, `reliability`.
- `contender_none` (default true) and `contender_widen: bayes` (`bring_back` schema `ContendersOut(Kind)Back`, cap 5 sent back once, `bayes.bring_back` / `bayes.restart` logs).
- Weight tuning replay (`analysis/contender_explainer/tune_bayes.py` → `tune_bayes.json`): chosen weaken 0.7 / rule_out 0.05 (train lost 0 vs 1 at default; held out lost 1 vs 3).
- Default prompts render byte-identical (checked for contenders, tests, denoise). Tests 497 passed, 1 skipped (+33 in `tests/test_bayes.py`, incl. offline loops for all three arms); smoke passes; ruff clean on the changed files (2 old errors elsewhere: `engines/rlm/engine.py`, `tests/test_predictions.py`).
- 59a ran 2026-12-01 on hb028 + hb003: 0/2 (Barth syndrome, PCSK9), right answer still live in both, 12/13 and 20/27 candidates left.

## DONE 2026-11-30: net strikes + widen off, config 59 (built, not run)
- Plan: `~/.claude/plans/zesty-squishing-umbrella.md` (approved).
- `net_strikes` (`atomic_tests._net_marks`, `_kept_against`, `measure_key`, `same_measure`; `contenders.apply_result`): support from robust answers (1 / ½), crossed off when strikes − support ≥ 2, rule-out unchanged; `measures` per test (schema `AtomicTestsNetOut` only when on), one strike and one support per measurement. `weigh()` now shares `_kept_against`.
- Replay of 15 recorded runs through the real whittle: right answer lost 9 → 5 runs, wrong crossed off 251 → 205 of 371.
- `59a_net_two_kinds.yaml` = 58a + `net_strikes` + `contender_widen: false`; `59b_net_with_number.yaml` = 59a + number tests. Tests 464 passed, 1 skipped; ruff clean; smoke passes. Default tool schema and prompt unchanged (diff: additions only).
- 58a finished 2026-11-30: 1/6 (hb041 tomato ✓), but recsvh, recx4, hb048 crashed on a proxy connection drop (RemoteProtocolError); resuming the same command reruns them from cache. 58b not launched yet.

## DONE 2026-11-30: answer kinds (`test_kinds`), configs 58a / 58b
- Plan: `~/.claude/plans/zesty-squishing-umbrella.md` (approved).
- Per-kind record in 55/56 (378 tests run): which 6 robust, all hit the right answer; yes/no 14 clean vs 2; category 15 vs 4; number 57 vs 8 with 42 robust answers marking no one; name 5 vs 0 but some are hand-written which-tests.
- `test_kinds` (`atomic_tests.kinds`, `which_on`, `kind_of`): limits answer kinds and turns which-tests off; disallowed kinds sent back (hard) and dropped at apply (`atomic_tests.kind_dropped`); a form with no `answer` is read from its conditions. Both prompts get per-kind text; left out, the prompt renders byte-identical to the committed one (checked).
- `58a_atomic_two_kinds.yaml` = 57 + [yes/no, category] (the arm to start from); `58b_atomic_with_number.yaml` = 57 + number. Tests 458 passed, 1 skipped; ruff clean; smoke passes.
- Runs launched 2026-11-30 at the user's request: 58a then 58b, all 6 tasks (about $2 model each). Results go on the artifact's new "Results 2" tab.

## DONE 2026-11-30 (latest): half-cut pick score + writer guidance (built, not run)
- Plan: `~/.claude/plans/zesty-squishing-umbrella.md` (approved).
- Why: across the 12 runs there were 20 robust hits on the right answer. 8 were "not seen = against" (hb028 "not significant" ×4, recx4 "MBNL1 has 0 rows" while ACTB/ALB were also scrubbed, hb048 "fragment 0%", hb041 "0 MADS genes"); 6 were one-name which-tests on stand-in rankings (recsvh t1 SBS5, hb003 t37/t47/t48 INSL4); 2 were a rival's own clue used against everyone (recx4 t2 SRSF1-201 collapse); 2 a single textbook lipid direction (hb028); 2 naming counts (hb041 LOC share, Le prefix). The scan script: `rescore.py`/`gold_hits` in the session scratchpad (not kept).
- `pick_score: survive` (`atomic_tests.removal`, `_touched`): each rule's term × (1 − share of the group it touches). recsvh t1 30.0 → 0.97, hb003 lean which 17.5 → 0.49.
- `test_guidance: true` (`tests.prompt`, `which_rules`): three writer bullets (not seen ≠ against; numbers / half-keeping cuts over top-of-ranking, no narrow tests early; no near-copies) and the "not one of the listed pieces" rule touches nothing.
- Offline re-score from the traces (old formula reproduces the logged scores exactly): the which-tests drop to the number tests' level but the picker still fills 8 slots, so recsvh t1 would still run (3rd) and hb003 round 4 would still run 6 which-tests (9 of 12 written were which-tests). The score reorders only; the effect has to come from the writer prompt. A worst-case filter (skip a test any of whose answers touches > ~60% of a group) would be the fix if the run shows the writer still writes them.
- Tests 453 passed, 1 skipped (7 new in `tests/test_atomic_tests.py`); ruff clean; smoke passes.
- Config `57_atomic_tests_guided.yaml`: 55 + both switches, `n_tests: 9`, `contender_k: 5` (55 used 12 / 8), the 6 test tasks, 5 rounds, `concurrency: 4`. Not run (about $2.3 model / $3 billed; ask first).

## DONE 2026-11-29 (latest): atomic tests + widen on evidence (built; run on 6 tasks)
- Plan: `~/.claude/plans/zesty-squishing-umbrella.md` (approved).
- `atomic_tests: true` (`atomic_tests.py`): 12 different tests a round, each a question whose answer can be a name, number, share or count, with decision rules ("when the answer is …, rule out / weaken …"). Which-tests (`names_candidate`) get code-written rules. 8 are picked by the same greedy expected-removal picker. The runner sees the conditions but never the pieces. Past tests are shown one line each.
- `contender_widen: evidence`: reopen only when a robust result goes against the last named piece, or "none of these" survives while every named piece goes down. A reopened group is not settled.
- Tests: 446 passed, 1 skipped (`tests/test_atomic_tests.py`, 28 new). Smoke passes.
- Offline replay of recsvh round 7 (63 live): the 6 recorded "SBSx is top" claims score 1.97 each and only 1 can be picked. One which-test scores 62.0 and is picked.
- Configs `55_atomic_tests_equal.yaml` / `56_atomic_tests_evidence.yaml` (hb048 + hb028, 5 rounds) supersede 53/54, which were never run.
- **RAN 2026-11-29:**
  - 55 (equal odds): 0/2, $0.90. hb028 answered hypertensive heart disease; hb048 answered piperine (diphenhydramine never listed).
  - 56 (evidence odds): 1/2, $0.61. **hb048 = diphenhydramine ✓**, settled in round 3 for $0.33 (the first correct hb048). hb028 answered dilated cardiomyopathy.
  - Caveat: round 1 is identical in both odds modes, so the hb048 difference comes from the listing step (56 listed diphenhydramine, 55 did not), not from the odds.
  - Results are on the explainer page's Results tab (https://claude.ai/artifact/8PP3UrqWKzzjM1HWov56yL, version 3).
- **RAN 2026-11-30, the other 4 tasks** (recx4, hb041, recsvh, hb003; one command per arm, `--task ... -j 4`; separate run folders `..._bmb-e-atests-{equal,evidence}__ca05fb0620 / __eff944ff45`):
  - 55 (equal): 1/4, $1.34 (hb041 tomato ✓; recx4 SRSF1, recsvh SBS5, hb003 PCSK9). **All 6 tasks: 1/6, $2.24.**
  - 56 (evidence): 1/4, $1.67 (hb041 tomato ✓; recx4 SRSF1, recsvh SBS5, hb003 INSL4). **All 6 tasks: 2/6, $2.28.**
  - Where the gold went:
    - Never listed: hb048 in 55.
    - Still live at the end but not answered: hb003 in 55 (ITGAV, 16 live); recsvh in 56 (SBS3, 22 live); recx4 in 56 (a second MBNL1 piece, 29 live).
    - Removed: recsvh in 55, round 1, by which-test t1 ("largest share" answered SBS5), which ruled out all 30 others and settled at once. Every other removal was by 2 lean strikes: hb028 in both arms, recx4 in 55 (r2), hb003 in 56 (r4).
  - `build.py` now merges every run folder per tag, so the Results tab shows 6 tasks per arm, a score card per arm and the chart per task (artifact version 6).
- **Problems seen:**
  1. Type 2 diabetes was removed both times on hb028 by two lean strikes: t3 + t9 in 55 round 1; t13 + t20 (and t10 + t13 for the diabetic cardiomyopathy piece) in 56 round 2.
  2. The within-round repeat check (word overlap ≥ 0.8) treats templated tests that differ only in the class name ("direction of Class_X in the Heart sheet") as repeats, so hb028 in 56 ran only 4 tests in rounds 1–2.
  3. Which-tests were barely used: 2 in 4 task runs.
  4. Most rules were lean.
- **Old next step (done):** ask, then run 55 and 56 (about $1.2 billed each, one command each, in Docker). Then add both to `analysis/contenders_rounds/extract.py` (it reads claims; it needs a test path) and update the explainer page (`analysis/contender_explainer/`: "Write claims" → "Write tests", new widen triggers).

## (fixed above) the bug in the pattern 2 fix
**What happened in config 52:**
- The model wrote no "must" entries. On hb028 the counts were 0 must, 182 likely and 340 "–".
- The expects check downgraded 8 more "must" entries to "likely".
- So every claim scored 0 on the must-only score.

**Cause:** `pick` in `contenders.py` skips any claim with `score(run, c)[0] <= 0`. So nothing was picked in all 10 rounds, and finalize answered from pools that had never been tested.

**Candidate fix, not yet planned or approved:** when no claim has a "must" split, fall back to the likely-based score (`score[1]`). One option is to also rank on `score[1]` when `score[0]` ties at 0.

Plan it in plan mode first. Then ask before rerunning config 52 (about $0.30) or 51 (about $1.50).

## Where things live (older; see CLAUDE.md for the current map)
- Arm 3 code:
  - `sheldon/methods/sheldon/contenders.py`
  - prompts: `contenders.prompt`, `claims.prompt`, `claim_test.prompt`, `expects_check.prompt`
  - schemas: `schemas.py`
  - state: `state.py` (`Claim`, `groups`, `pieces`, `strikes`, `kind`)
- Configs: `configs/biomysterybench/47_*` through `52_*`.
- Resume a run for more rounds: `-p resume_from=<run id> --rounds N`.
- Run folders are in `runs/`. The traces are `runs/<run>/traces/<task>.jsonl`.
- Other artifact: the recx4 Hypothesis Ledger, https://claude.ai/artifact/3yhpzSoGiv2JqWHVwmRq3P (file `analysis/recx4_hyps/index.html`).
