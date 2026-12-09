# Contender Loop (CL) for BioMysteryBench

CL answers [BioMysteryBench](https://huggingface.co/datasets/Anthropic/BioMysteryBench-full) (BMB) tasks, in
which an agent analyses raw biological data to answer one question. It is built on SHELDON
([arXiv 2610.18025](https://arxiv.org/abs/2610.18025); upstream README in [README_OLD.md](README_OLD.md)), but
in place of SHELDON's hypotheses it keeps a list of **candidate answers**, each with a probability:

0. **Data guide.** One call maps the task's files, how they link and the ID lookups, without answering.
1. **List.** The task is answered with at least 3 different methods; up to 20 best guesses per sub-question
   become the candidates, at equal probability. The list is then fixed.
2. **Write tests.** 5 multiple-choice questions about the data per round.
3. **Run blind.** A runner with a shell answers each test without seeing the candidates.
4. **Denoise.** A fresh call reruns each test 10 times; how often the answer repeats sets its trust.
5. **Judge.** Sets how far the answer pushes each candidate down (weight 1, 0.7 or 0.3).
6. **Bayes update.** Each test multiplies a candidate's probability by trust × weight + (1 − trust).
7. **Prune and stop.** Candidates under 1/20 of the leader are dropped; the loop stops when every leader
   reaches 90%, or after 5 rounds.
8. **Finalize.** One call reads the candidates, every test and its checks, and gives the answer.

## Run it with the report's settings

Setup (Docker, a Claude subscription token, the BMB data): steps 1–5 of [BIOMYSTERY.md](BIOMYSTERY.md). Then:

```bash
make run                      # CL, the default: configs/report/cl.yaml
make run ARM=sheldon          # plain SHELDON: configs/report/sheldon.yaml
make run ARM=direct           # direct agent: configs/report/direct.yaml
```

All three use the report's settings: the report's 20 BMB tasks, Claude Haiku 5.5 through the Claude Code CLI,
answers graded by Claude Opus 5.5, a \$1.5 cost cap and a 4-hour time cap per task. **The default number of
rounds is 5 for both SHELDON and CL** (CL can stop earlier at a 90% leader). Pass extra flags with `ARGS`,
for example `make run ARGS="--task hb041 --dry-run"` (prints the resolved config, spends nothing). The report
has 2 runs per task: give the second run its own tag, `ARGS="--tag report-cl-2"`. In the report, SHELDON's
5th round was run by resuming its 4-round runs (`scripts/sheldon_extra_round.sh`).

`docker/biomystery/run.sh report` prints the grades; each run's answers, grades and traces are in `runs/`.

**Safety:** run BMB only inside Docker (`docker/biomystery/run.sh`, which `make run` uses). Outside it the
agent's shell could read `data/biomysterybench/meta/problems.csv`, which holds every answer.

## Code

The method is `sheldon/methods/sheldon/` (`loop.py` drives the rounds; CL lives in `contenders.py`,
`atomic_tests.py`, `denoise.py`, `rule_judge.py`, `bayes.py` and `final_contenders.py`, with prompts in
`prompts/`). Every feature is a switch in a config's `params:`; `configs/report/cl.yaml` extends
`configs/biomysterybench/76a_list_explore_cli.yaml`, which lists the switches CL turns on. `make test` runs
the unit tests.
