# HANDOFF: where things stand (2026-11-29)

New chat: read this file first, then `CLAUDE.md` and `RESEARCH_CONTEXT.md`. Those two have the full architecture and every run result. This file is the short version, plus what is open right now.

## Ground rules (from the user)
- **Runs cost real money.** Ask before every run and state the expected spend. Use the smallest run that answers the question, one run per arm.
- **BMB runs only inside Docker:** `docker/biomystery/run.sh run -c configs/biomysterybench/<file>.yaml`. Launch one paid run per command, never chained.
- **Never expose `meta/problems.csv` to an agent.** It holds every rubric. Never print `.env` or API keys.
- **Any fix goes through plan mode first** (memory `fixes-as-plan-first.md`). Show the plan, wait for approval, then build.
- **Explaining:** beginner style, with real numbers from the traces and a "whole story in N sentences" ending. The user dislikes text flowcharts, so draw diagrams with show_widget.
- **Results:** publish them as interactive artifacts. The main page is the Trace Audit at https://claude.ai/artifact/Cm4W7YnoBjAqsmj1KQHTA2 (currently version 27). To rebuild it:
  1. Run `analysis/trace_viewer/denoise_data.py`.
  2. Run `build.py`.
  3. Publish `analysis/trace_viewer/index.html`.
- **Prompts for feature switches contain no domain worked examples**, because they leak into answers.
- Work only in this folder. It is not a git repo.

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

## DONE 2026-11-30 (latest): answer kinds (`test_kinds`), configs 58a / 58b (running)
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

## Where things live
- Arm 3 code:
  - `sheldon/methods/sheldon/contenders.py`
  - prompts: `contenders.prompt`, `claims.prompt`, `claim_test.prompt`, `expects_check.prompt`
  - schemas: `schemas.py`
  - state: `state.py` (`Claim`, `groups`, `pieces`, `strikes`, `kind`)
- Configs: `configs/biomysterybench/47_*` through `52_*`.
- Resume a run for more rounds: `-p resume_from=<run id> --rounds N`.
- Run folders are in `runs/`. The traces are `runs/<run>/traces/<task>.jsonl`.
- Other artifact: the recx4 Hypothesis Ledger, https://claude.ai/artifact/3yhpzSoGiv2JqWHVwmRq3P (file `analysis/recx4_hyps/index.html`).
