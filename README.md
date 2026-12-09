# SHELDON and the contender loop on BioMysteryBench

This repository runs SHELDON and the methods built on it on [BioMysteryBench](https://huggingface.co/datasets/Anthropic/BioMysteryBench-full) (BMB): mystery bioinformatics questions over anonymized raw data, graded by an Opus judge. The upstream SHELDON README (paper, other benchmarks, engines, every hyperparameter) is in [README_OLD.md](README_OLD.md).

## Run the methods of the report

The report compares six methods. Their code is on three branches of this repository. Each command below runs one method with the settings of the report: Claude Haiku 5.5 through the Claude Code CLI, graded by Claude Opus 5.5.

| Method in the report | Branch | Config |
|:--|:--|:--|
| Direct | `report-cl` (20 tasks), `main` (22 tasks) | `configs/report/direct.yaml`; `configs/sheldon_bmb_experiments/116_direct_haiku_cli_51.yaml` |
| SHELDON | `report-cl` (20 tasks), `main` (22 tasks) | `configs/report/sheldon.yaml`; `configs/sheldon_bmb_experiments/90_sheldon_no_stop_4_rounds_haiku_cli.yaml` |
| CL | `report-cl` | `configs/report/cl.yaml` (config 76a) |
| MA | `candidate-analysis-batch` | `configs/biomysterybench/114_multi_angle_items_rules_haiku_cli.yaml` |
| MA + basic CL | `candidate-analysis-batch` | `configs/biomysterybench/155_cl2_v5_analyses_deciding_property_check_haiku_cli.yaml` |
| MA + SHELDON | `main` | `configs/sheldon_bmb_experiments/142_sheldon_analyses_seed_22_haiku_cli.yaml` |

The 20 tasks are those of the main results table. The 22 tasks are those of the table of the tasks that are not in the main results table.

### Set up once

1. Do steps 1, 3, 4 and 5 of `BIOMYSTERY.md` on the `report-cl` or `main` branch: install Git, uv, Docker and Claude Code; get a Hugging Face token and a Claude token (`claude setup-token`); set `HF_TOKEN` and `CLAUDE_CODE_OAUTH_TOKEN` in the terminal.
2. Clone one folder per branch:
   ```bash
   git clone -b report-cl https://github.com/thegrey007/sheldon-biomystery.git sheldon-report-cl
   git clone -b candidate-analysis-batch https://github.com/thegrey007/sheldon-biomystery.git sheldon-ma
   git clone -b main https://github.com/thegrey007/sheldon-biomystery.git sheldon-main
   ```
3. In each folder, download the data of the tasks that you will run (the full set is 155 GB):
   ```bash
   uv run --extra biomystery scripts/prepare_biomysterybench.py --ids hb041,hb003
   ```
   `--list` prints every task ID and its size and downloads nothing.

On Windows, use `.\docker\biomystery\run.ps1` in place of `docker/biomystery/run.sh`, with the same arguments. Add `--dry-run` to any command to print the resolved config and spend nothing. Add `--task id,id` to run fewer tasks.

### The 20 tasks of the main results table

The report has two runs per task. Give the second run its own tag or seed, so that it gets its own run folder. For BMB the seed is a label: it does not change a run.

Direct, SHELDON and CL, in the `sheldon-report-cl` folder (see its README):
```bash
make run ARM=direct
```
```bash
make run ARM=sheldon
```
```bash
make run ARM=cl
```
`make run ARM=cl` runs `docker/biomystery/run.sh run -c configs/report/cl.yaml`. With no `make` (for example on Windows), run that command directly. For the second run of each, add `ARGS="--tag report-cl-2"` (with the method's name in place of `cl`). In the report, SHELDON's 5th round was run by resuming its 4-round runs (`scripts/sheldon_extra_round.sh`).

MA and MA + basic CL, in the `sheldon-ma` folder. Run each command once with `--seed 11` and once with `--seed 12`:
```bash
docker/biomystery/run.sh run -c configs/biomysterybench/114_multi_angle_items_rules_haiku_cli.yaml --seed 11 --task hb041,hb003,recx4bsaa5zoxy3nv,rec35farlwqz6kmy7,recav6jt6q0aa9sjs,hb023,hb052,hb038,reci6iglwiertmyyk,recbkqinqhpfdn9bq,hb029,recc3vmqjrsefqw57,recmiryoehog9bvce,hb009,rec6xeqyddiz6desi,recvnlq3i6id6qqge,hb035,hb015,rechnr2wkqiqxjwlv,hb044
```
```bash
docker/biomystery/run.sh run -c configs/biomysterybench/155_cl2_v5_analyses_deciding_property_check_haiku_cli.yaml --seed 11 --task hb041,hb003,recx4bsaa5zoxy3nv,rec35farlwqz6kmy7,recav6jt6q0aa9sjs,hb023,hb052,hb038,reci6iglwiertmyyk,recbkqinqhpfdn9bq,hb029,recc3vmqjrsefqw57,recmiryoehog9bvce,hb009,rec6xeqyddiz6desi,recvnlq3i6id6qqge,hb035,hb015,rechnr2wkqiqxjwlv,hb044
```
- MA (config 114): a reading call with no tools, three analyses with a shell from three fixed angles (30 tool calls each), then a check call that gives the answer.
- MA + basic CL (config 155): the reading call and the three analyses give the first candidate list, then at most 2 rounds of the contender loop, then the deciding-property check before the final step. The cap is $5 per task.

### The 22 tasks that are not in the main results table

These configs list the 22 tasks, so a command with no `--task` runs all of them. Run each command once with `--seed 11` and once with `--seed 12`.

In the `sheldon-main` folder:
```bash
docker/biomystery/run.sh run -c configs/sheldon_bmb_experiments/90_sheldon_no_stop_4_rounds_haiku_cli.yaml --seed 11
```
```bash
docker/biomystery/run.sh run -c configs/sheldon_bmb_experiments/142_sheldon_analyses_seed_22_haiku_cli.yaml --seed 11
```
```bash
docker/biomystery/run.sh run -c configs/sheldon_bmb_experiments/116_direct_haiku_cli_51.yaml --seed 11 --task hb012,hb024,hb025,hb026,hb028,hb030,hb045,hb047,hb048,hb050,rec5xuqc70ithi19c,rec6urlqzwqkhmhaj,recaikavdwoimjy3b,recartntbrx7kwzkv,reccslfjnjcfdpgak,rece8yuamgclcpj9i,recjgwpbyodqoihqc,recmp75e1chtpzx3c,recn5sa8gwpqsx15g,recnayu0v8zttjlgf,recsvhviava5okg19,rectaxd8eganpl4lw
```
- SHELDON (config 90): staged SHELDON, 4 rounds. The report has 4 or 5 runs per task for it.
- MA + SHELDON (config 142): config 90 with the three analyses before round 1 (their leading answers and rivals, at most 4, become the round-1 hypotheses) and a check before the final step.
- Direct (config 116) lists 51 tasks, so give it the 22 with `--task`.

In the `sheldon-ma` folder:
```bash
docker/biomystery/run.sh run -c configs/biomysterybench/114_multi_angle_items_rules_haiku_cli.yaml --seed 11
```
```bash
docker/biomystery/run.sh run -c configs/biomysterybench/155_cl2_v5_analyses_deciding_property_check_haiku_cli.yaml --seed 11
```
In the report, MA + basic CL on these 22 tasks was run in two steps that have the same behaviour as config 155: a config 121 run (analyses and contender loop), then a final-step replay of it with config 154 (the check and the final step only):
```bash
docker/biomystery/run.sh run -c configs/biomysterybench/121_cl2_v5_with_analyses_haiku_cli.yaml --seed 11
```
```bash
docker/biomystery/run.sh run -c configs/biomysterybench/154_cl2_v5_check_deciding_property_replay_haiku_cli.yaml --seed 11 -p resume_from=<run folder of the config 121 run> --rounds 0
```

### Read the results

```bash
docker/biomystery/run.sh report
```
Each run writes `runs/<benchmark>__<method>__<split>__<tag>__<hash>/` with `predictions.jsonl` (the answers and token counts), `scores.jsonl` (the Opus judge's grade per task) and `traces/<task>.jsonl` (every call and stage).

On a Claude subscription the calls count against the plan's usage limits. When the limit is reached, the calls wait for the reset and then continue. An interrupted run resumes when you run the same command again.

## Safety rules (always)
- **Run BMB only inside Docker** (`docker/biomystery/run.sh`). `data/biomysterybench/meta/problems.csv` holds every task's answer rubric. Outside the container the agent's shell is not isolated and can read it. Never open, print or copy that file yourself, and never pass it to a model.
- Never print `.env` or API keys.
- Runs cost real money. Before every run, tell the person how many tasks, which arms and the expected spend (below), and wait for a yes. Launch one run per command, never chained.

## Earlier arms on this branch (configs 55 to 62)

The rest of this README describes the earlier contender-loop arms of this branch. They are not in the report.

**If you are an agent asked to run this, follow these steps in order. Do not skip the cost check or the safety rules.**

The method is the **contender loop with atomic tests**:
1. List every candidate answer.
2. Each round, write 12 different tests about the data, each a question with decision rules on its answer.
3. Run the 8 tests expected to cross off the most candidates, each blind to the candidates.
4. Re-check every result.
5. Cross candidates off on the robust results only.

The design is in `docs/contender_loop_design.md`, with an interactive version in `docs/contender_loop_design.html`. There are two arms, identical except for how likely each candidate is taken to be when tests are picked. **Equal odds is the default** (`contender_odds: equal`, also what you get when the setting is left out); evidence odds is opt-in:

| Arm | Config | Odds |
|:--|:--|:--|
| equal (default) | `configs/biomysterybench/55_atomic_tests_equal.yaml` | every live candidate equally likely |
| evidence (opt-in) | `configs/biomysterybench/56_atomic_tests_evidence.yaml` | candidates that robust results backed count more (floor 0.2); set `contender_odds: evidence` |

Both configs default to hb048 and hb028 with 5 rounds. Results on those two tasks: equal 0/2 for $0.90, evidence 1/2 for $0.61. Two tasks is far too few to rank the arms.

### 1. Set up once
```bash
make setup                                   # venv + editable install (needs uv)
cp .env.example .env                         # then fill in your key (see below)
```
- `.env`: the BMB configs use `provider: anthropic`. Set `ANTHROPIC_API_KEY`, and `ANTHROPIC_BASE_URL` if you go through a proxy.
- Model names: the configs name our proxy's aliases, `system.ai.claude-haiku-5-5` for the solver and `claude-opus-5.5` for the judge. On another endpoint, pass your own names on every run:
  ```bash
  --model <solver> -p benchmark_opts='{"judge_model":"<judge>"}'
  ```
  `-p` merges into the config's `benchmark_opts`, so the other settings are kept.
- Docker must be running. The first `docker/biomystery/run.sh` call builds the image. Use `REBUILD=1` after Dockerfile edits.

### 2. Get the tasks' data
The dataset is gated (`Anthropic/BioMysteryBench-full` on the Hugging Face Hub). Accept its terms, then run `hf auth login`. Fetch only the problems you will run, because the full set is 155 GB:
```bash
.venv/bin/python scripts/prepare_biomysterybench.py --list            # ids, sizes; fetches nothing
.venv/bin/python scripts/prepare_biomysterybench.py --ids hb048,hb028  # just these problems
```
Splits: `full`, `human-solvable`, `human-difficult`, `mixed10`. `--split mixed10` fetches 5 solvable and 5 difficult problems.

### 3. Check before spending
```bash
docker/biomystery/run.sh check -b biomysterybench
docker/biomystery/run.sh run -c configs/biomysterybench/55_atomic_tests_equal.yaml --task hb041,hb003 --dry-run
```
`--dry-run` prints the resolved config and spends nothing. Confirm three things in it:
- `tasks` is your list;
- `atomic_tests: true`;
- `contender_odds` is `equal` (55) or `evidence` (56).
- **Configs 60a / 60b / 60c** replace strikes with Bayesian chances (`contender_update: bayes`): each checked answer moves every candidate's chance by how much its rules expected that answer, weighted by a reliability r that code computes from 10 reruns of the test made during denoise (an artifact call sets r = 0); tests are picked by expected information gain (`pick_score: info`). 60a removes a candidate at 20× below its blank's leader; 60b removes nothing; 60c adds "none of these" back and widens when it reaches 50% (bring back or add up to 5 candidates, then the blank restarts at equal chances). 60a/60b have no "none of these" (`contender_none: false`). Rule weights 0.7 / 0.05 were tuned on recorded runs (`analysis/contender_explainer/tune_bayes.py`).
- **Configs 60d / 60e** add a rule judge to 60a (`rule_judge`): after denoise, a no-tools call sees each test's rules, answer and denoise notes (not the chances). 60d may rewrite the rule table (including flips); 60e keeps the rules and may only turn the for / against side down to half or none (none/none when the rules misread the answer). Every change must quote the test's notes.
- Config 59a is 58a with weak strikes netted against robust support (`net_strikes: true`: a candidate goes when strikes − support ≥ 2, one strike per measurement) and no widening (`contender_widen: false`). Config 59b adds single-number tests.
- **Start from config 58a.** It is config 57 with every test limited to a yes/no or category answer (no "which candidate is it?" tests, no names, no bare numbers; `test_kinds: [yes/no, category]`). Config 58b also allows single-number tests (`test_kinds: [yes/no, category, number]`).
- Config 57 is 55 with 9 tests written and 5 run per round, plus two fixes: `pick_score: survive` (the picker favours tests that cut the candidates about in half) and `test_guidance: true` (the test writer is told not to count "not seen" as evidence against, to prefer numbers and cuts over "which is top?", and not to write near-copies).

### 4. Run both arms on any tasks
Pick tasks with `--task id,id,...` (comma-separated, any number). Run each arm as its own command:
```bash
docker/biomystery/run.sh run -c configs/biomysterybench/55_atomic_tests_equal.yaml    --task hb041,hb003,hb021
```
```bash
docker/biomystery/run.sh run -c configs/biomysterybench/56_atomic_tests_evidence.yaml --task hb041,hb003,hb021
```
- Each arm's tasks run 2 at a time (`concurrency: 2`). `-j N` changes that.
- `--rounds N` changes the number of rounds (default 5). `--max-usd X` changes the per-task cap (default $1, plus $0.25 for the final answer).
- Add `--tag <name>` to label a batch. A changed setting or task list is a new run id, so runs never overwrite each other.
- An interrupted run resumes when you rerun the same command.

**Expected spend**, at Haiku 5.5 prices: about $0.30–0.45 per task per arm for 5 rounds, measured on hb048/hb028. Allow ×1.3 for proxy billing. A task stops early when every blank has one candidate left. The cap is about $1.25 per task per arm.

Example: 10 tasks × 2 arms ≈ $6–9, with a $25 worst case.

### 5. Read the results
```bash
docker/biomystery/run.sh report --tag <tag>      # score and cost of the runs with that tag (55: bmb-e-atests-equal, 56: bmb-e-atests-evidence)
docker/biomystery/run.sh failures <run_id>       # tasks graded wrong
docker/biomystery/run.sh show <run_id> <task_id> # one task's trace
```
Each run writes `runs/biomysterybench__sheldon__full__<tag>__<hash>/`:
- `scores.jsonl`: the Opus judge's grade per task;
- `predictions.jsonl`: the answers;
- `traces/<task>.jsonl`: every call, test, tier and crossed-off candidate.

Useful trace events:
- `contenders.listed`: the candidates;
- `atomic_tests.written`: the tests;
- `contenders.pick`: which tests ran;
- `atomic_tests.run`: answer and fired rule;
- `contenders.whittle`: who was crossed off;
- `sheldon.final`: the end state.

To compare the arms with charts, run `analysis/contender_explainer/build.py`. It reads the runs tagged `bmb-e-atests-equal` and `bmb-e-atests-evidence` and writes `index.html` with a Results tab. If you used `--tag`, edit the tags in `atest_results()` first.

## Where the code is
- `sheldon/methods/sheldon/contenders.py`: the contender loop (listing candidates, odds, picker, crossing off, stopping, widening).
- `sheldon/methods/sheldon/atomic_tests.py`: atomic tests (form checks, which-tests, picking, blind runs, applying answers).
- `sheldon/methods/sheldon/prompts/`: `contenders.prompt` (listing), `tests.prompt` (writing tests), `test_run.prompt` (the blind runner). No domain worked examples, on purpose: they leak into answers.
- `sheldon/methods/sheldon/denoise.py`: the re-check that files every result robust / fragile / artifact / unconfirmed.
- `sheldon/benchmarks/biomystery.py`: the BMB loader and judge.
- `configs/biomysterybench/`: `base.yaml` (model, budget, isolation); 55 and 56 are the two arms.

## Tests
```bash
make test     # unit tests, no key or data needed
make smoke    # the whole pipeline against a scripted fake model, no key
```
