# Running BioMysteryBench on your own task IDs

## Setup (once)

1. `make setup`
2. Accept the terms for `Anthropic/BioMysteryBench-full` on Hugging Face, then `hf auth login`.
3. Put your genie proxy key in `.env`:
   ```
   ANTHROPIC_BASE_URL=https://models.genie.stanford.edu
   ANTHROPIC_API_KEY=<your key>
   ```
4. Start Docker. The first run builds the image.

## Run

```bash
# download only these problems (--list shows every ID and its size)
.venv/bin/python scripts/prepare_biomysterybench.py --ids hb012,hb055

# SHELDON
docker/biomystery/run.sh run -c configs/sheldon_bmb_experiments/01_sheldon.yaml --task hb012,hb055 --tag myrun

# plain-agent baseline on the same IDs
docker/biomystery/run.sh run -c configs/sheldon_bmb_experiments/02_baseline.yaml --task hb012,hb055 --tag myrun
```

Both in one go, SHELDON first, then the baseline:

```bash
IDS=hb012,hb055 TAG=myrun; for c in 01_sheldon 02_baseline; do docker/biomystery/run.sh run -c configs/sheldon_bmb_experiments/$c.yaml --task $IDS --tag $TAG; done
```

Defaults (both): Claude Opus 5.5 (effort high), $5 and 4 h per task, 4 tasks at a time, the
agent's shell sandboxed so it cannot read the answer key, graded by an Opus judge.

- SHELDON (`01_sheldon.yaml`): session mode, up to 4 rounds, 3 hypotheses tested per round.
- Baseline (`02_baseline.yaml`): one agent with the shell, up to 200 tool calls; if the $5 runs out
  mid-analysis it is asked for a final answer.

Override with flags such as `--max-usd 3` or `-p select_k=5`.

Results go to `runs/<...>__myrun__<hash>/`. Run `docker/biomystery/run.sh report` for the score table.
Always run through `docker/biomystery/run.sh`: outside Docker there is no sandbox.
