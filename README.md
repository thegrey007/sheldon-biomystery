# SHELDON on BioMysteryBench: contender loop with atomic tests

This branch (`candidate-analysis-batch`) runs a version of SHELDON on [BioMysteryBench](https://huggingface.co/datasets/Anthropic/BioMysteryBench-full) (BMB): mystery bioinformatics questions over anonymized raw data, graded by an Opus judge. The upstream SHELDON README (paper, other benchmarks, engines, every hyperparameter) is in [README_OLD.md](README_OLD.md).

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

## On a Claude subscription (Claude CLI, no API key)

`configs/biomysterybench/63_contenders_claude_cli.yaml` runs the contender loop with Bayesian chances (rule tests
and score tests, 2 rounds) on Haiku 5.5, and grades with Opus 5.5. Every model call is a `claude -p` call in the
container on your Claude login (`engine: claude-cli`, `provider: claude-cli`), so the calls count against your
plan's usage limits. When the plan limit is reached, the calls wait for the reset and then go on.

1. Install Claude Code (`curl -fsSL https://claude.ai/install.sh | bash`), run `claude setup-token`, and set the
   token it prints: `export CLAUDE_CODE_OAUTH_TOKEN='sk-ant-oat01-...'` (PowerShell:
   `$env:CLAUDE_CODE_OAUTH_TOKEN = 'sk-ant-oat01-...'`). Keep it out of files and commits.
2. Get the tasks' data (section 2 below).
3. Check, then run (`dockeriomysteryun.ps1` on Windows):
   ```bash
   docker/biomystery/run.sh run -c configs/biomysterybench/63_contenders_claude_cli.yaml --task hb041 --dry-run
   docker/biomystery/run.sh run -c configs/biomysterybench/63_contenders_claude_cli.yaml --task hb041
   ```
   The first run with the token builds a second image with the Claude Code CLI (`claude-code.Dockerfile`).

## Safety rules (always)
- **Run BMB only inside Docker** (`docker/biomystery/run.sh`). `data/biomysterybench/meta/problems.csv` holds every task's answer rubric. Outside the container the agent's shell is not isolated and can read it. Never open, print or copy that file yourself, and never pass it to a model.
- Never print `.env` or API keys.
- Runs cost real money. Before every run, tell the person how many tasks, which arms and the expected spend (below), and wait for a yes. Launch one run per command, never chained.

## 1. Set up once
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

## 2. Get the tasks' data
The dataset is gated (`Anthropic/BioMysteryBench-full` on the Hugging Face Hub). Accept its terms, then run `hf auth login`. Fetch only the problems you will run, because the full set is 155 GB:
```bash
.venv/bin/python scripts/prepare_biomysterybench.py --list            # ids, sizes; fetches nothing
.venv/bin/python scripts/prepare_biomysterybench.py --ids hb048,hb028  # just these problems
```
Splits: `full`, `human-solvable`, `human-difficult`, `mixed10`. `--split mixed10` fetches 5 solvable and 5 difficult problems.

## 3. Check before spending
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

## 4. Run both arms on any tasks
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

## 5. Read the results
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
