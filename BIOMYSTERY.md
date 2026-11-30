# Running BioMysteryBench

This guide runs SHELDON and a plain-agent baseline on BioMysteryBench problems. Part 1 uses Claude models
on a Claude subscription (no API key). Part 2 uses an API key or an OpenAI-compatible proxy.

## How it works

- `docker/biomystery/run.sh` (macOS, Linux) or `docker\biomystery\run.ps1` (Windows PowerShell) starts a
  Linux Docker container with the bioinformatics tools and runs the `sheldon` command in it.
- The repository folder is mounted into the container. The data, the configs and the results stay in this
  folder on your computer; the Docker image holds only the tools.
- The agent's shell commands run in a sandbox: it cannot read the answer key, and its only network is a
  proxy that lets through the problem's allowed sites and logs every URL.
- With a Claude subscription, every model call (SHELDON, the baseline and the grader) goes to the Claude
  Code CLI inside the container, on your login. The calls count against your plan's usage limits.

## Part 1. Quick start on a Claude subscription (macOS, Linux, Windows)

You need a Claude Pro, Max, Team or Enterprise subscription, a Hugging Face account, and about 20 GB of
free disk for the Docker images. On Windows, use PowerShell for every step.

### Step 1. Install the tools

| Tool | macOS and Linux | Windows |
|---|---|---|
| Git | macOS: `xcode-select --install`; Linux: your package manager | https://git-scm.com/download/win |
| uv (Python manager) | `curl -LsSf https://astral.sh/uv/install.sh \| sh` | `powershell -c "irm https://astral.sh/uv/install.ps1 \| iex"` |
| Docker | macOS: Docker Desktop, https://www.docker.com/products/docker-desktop/; Linux: Docker Engine, https://docs.docker.com/engine/install/ | Docker Desktop |
| Claude Code | `curl -fsSL https://claude.ai/install.sh \| bash` | `irm https://claude.ai/install.ps1 \| iex` |

Open a new terminal after the installs. Start Docker Desktop; it is ready when `docker version` prints a
`Server:` part.

### Step 2. Get the code

```bash
git clone https://github.com/thegrey007/sheldon-biomystery.git
cd sheldon-biomystery
```

All later commands run in this folder.

### Step 3. Get two tokens

1. Hugging Face: log in at https://huggingface.co, accept the terms on
   https://huggingface.co/datasets/Anthropic/BioMysteryBench-full, then make a token with read access at
   https://huggingface.co/settings/tokens.
2. Claude: run `claude setup-token`. It opens a browser login and prints a token that starts with
   `sk-ant-oat`. It is shown only once.

Both tokens give access to your accounts: keep them out of files in this folder, commits and chats.

### Step 4. Set the tokens in the terminal

macOS and Linux:

```bash
export HF_TOKEN='hf_...'
export CLAUDE_CODE_OAUTH_TOKEN='sk-ant-oat01-...'
```

Windows:

```powershell
$env:HF_TOKEN = 'hf_...'
$env:CLAUDE_CODE_OAUTH_TOKEN = 'sk-ant-oat01-...'
```

Run steps 4 to 7 in this one terminal window. The tokens last until you close it; in a new window, set
them again.

### Step 5. Download one small problem (56 MB)

```bash
uv run --extra biomystery scripts/prepare_biomysterybench.py --ids hb030
```

The first time, uv downloads Python and the packages that the script needs. The data goes to
`data/biomysterybench/` in this folder. `--ids` takes a list such as `hb030,hb012`; `--list` prints all
problem IDs and sizes and downloads nothing. hb030 is small but hard, so a wrong answer on it does not
mean that the setup is broken.

### Step 6. Run SHELDON and the baseline

macOS and Linux:

```bash
docker/biomystery/run.sh run -c configs/sheldon_bmb_experiments/03_sheldon_haiku_cli.yaml --task hb030 --tag first
docker/biomystery/run.sh run -c configs/sheldon_bmb_experiments/04_direct_haiku_cli.yaml --task hb030 --tag first
```

Windows:

```powershell
.\docker\biomystery\run.ps1 run -c configs/sheldon_bmb_experiments/03_sheldon_haiku_cli.yaml --task hb030 --tag first
.\docker\biomystery\run.ps1 run -c configs/sheldon_bmb_experiments/04_direct_haiku_cli.yaml --task hb030 --tag first
```

The first run builds two Docker images. This downloads several GB and can take a long time; later runs
start at once. One problem can take from a few minutes up to the 4-hour limit per problem. The calls count
against your plan's usage limits, and SHELDON makes many more calls than the baseline.

### Step 7. Read the results

```bash
docker/biomystery/run.sh report          # Windows: .\docker\biomystery\run.ps1 report
```

It prints a table of the finished runs and their grades. Each run has a folder
`runs/<benchmark>__<method>__<split>__<tag>__<hash>/` with the answers, the grades, the trace of every
step, and the proxy's log of every URL.

### The two configs

- `03_sheldon_haiku_cli.yaml`: SHELDON on Claude Haiku 5.5, staged mode, up to 4 rounds, 3 hypotheses
  tested per round.
- `04_direct_haiku_cli.yaml`: the baseline, one Haiku agent with the shell, up to 200 tool calls.

Both grade the answer with Claude Opus 5.5 through the same login; your plan must include the models.
Change the model with `--model claude-sonnet-5-5`, and other settings with `-p name=value` (for example
`-p select_k=5`). The SHELDON settings and their defaults are read in `sheldon/methods/sheldon/loop.py`
and `stages.py` (`self.param(...)`).

### When something goes wrong

- `error during connect` or `Cannot connect to the Docker daemon`: start Docker Desktop and wait until the
  engine runs.
- `uv: command not found` or `claude: command not found`: open a new terminal after the install.
- A 401 or 403 in step 5: accept the terms on the dataset page, and check that `HF_TOKEN` is set in this
  terminal.
- `no data for hb030`: do step 5 again in this folder.
- The image build stops in the `micromamba create` step on a Mac with Apple silicon: some bioinformatics
  packages have no ARM build. Build the x86 images under emulation (slower):
  ```bash
  export DOCKER_DEFAULT_PLATFORM=linux/amd64
  REBUILD=1 docker/biomystery/run.sh run -c configs/sheldon_bmb_experiments/03_sheldon_haiku_cli.yaml --task hb030 --tag first
  ```
- The grader stops with a message that the model is not available on your plan: add
  `-p benchmark_opts.judge_model=claude-sonnet-5-5`. Grades from different grader models are not
  comparable.
- A message that the plan limit is reached: the calls wait for the reset and then continue.

### Other options

Set these before a run when you need them (macOS and Linux: `export NAME=value`; Windows:
`$env:NAME = "value"`):

- `SHELDON_DATA`: a folder in another place for the benchmark data (set it for step 5 too).
- `SHELDON_RUNS_HOST`: a folder in another place for `runs/` (task work folders can be many GB).
- `SHELDON_WORKSPACE_VOLUME`: a Docker volume for the task work folders.
- `SHELDON_MEMORY`: the memory limit of the container, for example `8g`.
- `CLAUDE_CODE_LOGIN=1` with no token: on Linux and Windows, use a Claude Code login folder
  (`CLAUDE_CODE_CONFIG_DIR`, default `claude-config/` in this folder, which must hold `.credentials.json`).
  macOS keeps the login in the Keychain, so on macOS use the token.

`docker/biomystery/run_claude_code.sh hb030 --model claude-haiku-5-5` (Windows: `run_claude_code.ps1`) runs
stock Claude Code on one problem in the same sandbox, as a second baseline.

For development outside Docker (tests, editing): `uv sync --extra dev`, then
`uv run python -m pytest -q tests`.

## Part 2. API key or OpenAI-compatible proxy

Do steps 1, 2 and 5 of Part 1, with only the Hugging Face token (Claude Code is not needed). Then put the
endpoint and key in `.env` (see `.env.example`), for example:

```
ANTHROPIC_BASE_URL=https://models.genie.stanford.edu
ANTHROPIC_API_KEY=<your key>
```

Run:

```bash
# SHELDON
docker/biomystery/run.sh run -c configs/sheldon_bmb_experiments/01_sheldon.yaml --task hb030 --tag myrun

# plain-agent baseline on the same IDs
docker/biomystery/run.sh run -c configs/sheldon_bmb_experiments/02_baseline.yaml --task hb030 --tag myrun
```

On Windows, use `.\docker\biomystery\run.ps1` in place of `docker/biomystery/run.sh`. Do not set
`CLAUDE_CODE_OAUTH_TOKEN` for these configs.

Defaults (both): Claude Opus 5.5 (effort high), $5 and 4 h per task, one task at a time, no
response cache, graded by an Opus judge. The agent's shell is sandboxed so it cannot read the
answer key, and its only network is a proxy that lets through the task's `allowed_domains`
(plus `files.pythonhosted.org` and `cloud.r-project.org`; `-p benchmark_opts.package_hosts=false`
removes them). The proxy logs every URL to `runs/<...>/egress/<task>/egress.jsonl`, and the
judge reads that log beside the commands. Only HTTP and HTTPS pass: FTP and other protocols do
not, and a client that does not use the proxy variables gets no network.

To repeat a trial, run the same config again under a new tag (`--tag myrun-t2`).

- SHELDON (`01_sheldon.yaml`): session mode, up to 4 rounds, 3 hypotheses tested per round.
- Baseline (`02_baseline.yaml`): one agent with the shell, up to 200 tool calls; if the $5 runs out
  mid-analysis it is asked for a final answer.

Override with flags such as `--max-usd 3` or `-p select_k=5`.

Always run through `docker/biomystery/run.sh` or `run.ps1`: outside Docker there is no sandbox.
