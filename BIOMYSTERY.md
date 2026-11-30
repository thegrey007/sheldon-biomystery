# Running BioMysteryBench

This guide runs SHELDON and a plain-agent baseline on BioMysteryBench problems. Part 1 uses Claude models
on a Claude subscription (no API key). Part 2 uses an API key or an OpenAI-compatible proxy.

## How it works

- `docker/biomystery/run.sh` (macOS, Linux) or `docker\biomystery\run.ps1` (Windows PowerShell) starts a
  Linux Docker container with the bioinformatics tools and runs the `sheldon` command in it.
- The repository folder is mounted into the container, so the data, the configs and the results stay in
  this folder on your computer.
- The agent's shell commands run in a sandbox: it cannot read the answer key, and its only network is a
  proxy that lets through the problem's allowed sites and logs every URL.
- With a Claude subscription, every model call (SHELDON, the baseline and the grader) goes to the Claude
  Code CLI inside the container, on your login. The calls count against your plan's usage limits.

## Part 1. Quick start on a Claude subscription (macOS, Linux, Windows)

You need a Claude Pro, Max, Team or Enterprise subscription, a Hugging Face account, about 20 GB of free
disk for the Docker images, and space for the problems you download (from 56 MB to many GB each).

### Step 1. Install the tools

| Tool | macOS | Linux | Windows |
|---|---|---|---|
| Git | `xcode-select --install` | your package manager, for example `sudo apt install git` | https://git-scm.com/download/win |
| uv (Python manager) | `curl -LsSf https://astral.sh/uv/install.sh \| sh` | same as macOS | `powershell -c "irm https://astral.sh/uv/install.ps1 \| iex"` |
| Docker | Docker Desktop: https://www.docker.com/products/docker-desktop/ | Docker Engine: https://docs.docker.com/engine/install/ | Docker Desktop (WSL 2 backend) |
| Claude Code | `curl -fsSL https://claude.ai/install.sh \| bash` | same as macOS | `irm https://claude.ai/install.ps1 \| iex` |

Open a new terminal after the installs, so that the new commands are found. On Windows, use PowerShell
for every step of this guide. Start Docker Desktop and wait until it shows that the engine runs.

Check: each of these commands prints a version and no error. `docker version` must print a `Server:`
section; a message such as `error during connect` or `Cannot connect to the Docker daemon` means that
Docker Desktop is not running yet.

```bash
git --version
uv --version
docker version
claude --version
```

### Step 2. Get the code

```bash
git clone https://github.com/thegrey007/sheldon-biomystery.git
cd sheldon-biomystery
```

All later commands run in this folder.

### Step 3. Install the Python package

```bash
uv venv --python 3.12
uv pip install -e ".[dev,biomystery]"
```

uv downloads Python 3.12 when it is not installed. On macOS and Linux, `make setup` does the same.

Check: `.venv/bin/sheldon --help` (Windows: `.venv\Scripts\sheldon --help`) prints the command list.

### Step 4. Get access to the benchmark data

1. Make an account on https://huggingface.co and log in.
2. Open https://huggingface.co/datasets/Anthropic/BioMysteryBench-full and accept the terms.
3. Make an access token with read access at https://huggingface.co/settings/tokens.
4. Log in with the token:
   ```bash
   .venv/bin/hf auth login          # Windows: .venv\Scripts\hf auth login
   ```
   Paste the token when it asks. Answer "n" to the question about a git credential.

Check: `.venv/bin/hf auth whoami` (Windows: `.venv\Scripts\hf auth whoami`) prints your Hugging Face user
name. A hint about "skills" in its output is not a step of this guide; ignore it.

### Step 5. Download one small problem

```bash
.venv/bin/python scripts/prepare_biomysterybench.py --ids hb030
```

Windows: `.venv\Scripts\python scripts\prepare_biomysterybench.py --ids hb030`.

The data goes to `data/biomysterybench/` in this folder (when the variable `SHELDON_DATA` is set, to that
folder instead; see "Other options"). `--list` prints the problem IDs and sizes and downloads nothing.
`--ids` takes a list such as `hb030,hb012`.

Check: the folder `data/biomysterybench/problems/hb030/` holds files.

### Step 6. Make a Claude login token

```bash
claude setup-token
```

It opens a browser login to your Claude account and then prints a token that starts with `sk-ant-oat`.
The token is shown only once: copy it now and keep it in a password manager. It gives access to your
subscription: do not put it in a file in this folder, in a commit or in a chat. If it is lost, run
`claude setup-token` again.

### Step 7. Run SHELDON and the baseline on the problem

macOS and Linux:

```bash
export CLAUDE_CODE_LOGIN=1
export CLAUDE_CODE_OAUTH_TOKEN='sk-ant-oat01-...'     # the token from step 6, in single quotes
docker/biomystery/run.sh run -c configs/sheldon_bmb_experiments/03_sheldon_haiku_cli.yaml --task hb030 --tag first
docker/biomystery/run.sh run -c configs/sheldon_bmb_experiments/04_direct_haiku_cli.yaml --task hb030 --tag first
```

Windows (PowerShell, not Git Bash):

```powershell
$env:CLAUDE_CODE_LOGIN = "1"
$env:CLAUDE_CODE_OAUTH_TOKEN = 'sk-ant-oat01-...'    # the token from step 6, in single quotes
.\docker\biomystery\run.ps1 run -c configs/sheldon_bmb_experiments/03_sheldon_haiku_cli.yaml --task hb030 --tag first
.\docker\biomystery\run.ps1 run -c configs/sheldon_bmb_experiments/04_direct_haiku_cli.yaml --task hb030 --tag first
```

The first run builds two Docker images (`sheldon-biomystery` and `sheldon-biomystery-claude-code`). This
downloads several GB and can take a long time. Later runs start at once. The variables last until you
close the terminal; set them again in a new terminal.

One problem can take from a few minutes up to the 4-hour limit per problem. SHELDON makes many more model
calls than the baseline.

### Step 8. Read the results

```bash
docker/biomystery/run.sh report          # Windows: .\docker\biomystery\run.ps1 report
```

It prints a table of the finished runs with their scores (it also runs in Docker, and it shows a run only
after the run is finished). Each run has a folder
`runs/<benchmark>__<method>__<split>__<tag>__<hash>/` with the answers, the grades, the trace of every
step, and the proxy's log of every URL.

### The two configs

- `03_sheldon_haiku_cli.yaml`: SHELDON on Claude Haiku 5.5, staged mode, up to 4 rounds, 3 hypotheses
  tested per round.
- `04_direct_haiku_cli.yaml`: the baseline, one Haiku agent with the shell, up to 200 tool calls.

`claude-haiku-5-5`, `claude-sonnet-5-5` and `claude-opus-5-5` are Claude model names; your plan must
include the model. Both configs grade the answer with Claude Opus 5.5 through the same login. Change the model with
`--model claude-sonnet-5-5`, and other settings with `-p name=value` (for example `-p select_k=5`). The
SHELDON settings and their defaults are read in `sheldon/methods/sheldon/loop.py` and `stages.py`
(`self.param(...)`).

### When something goes wrong

- `No Claude Code login`: `CLAUDE_CODE_LOGIN` is set but `CLAUDE_CODE_OAUTH_TOKEN` is not. Set it again
  (step 7).
- `docker: command not found`, `error during connect`, or `Cannot connect to the Docker daemon`: start
  Docker Desktop and wait until the engine runs.
- `uv: command not found`: open a new terminal after the uv install (on Windows, a new PowerShell).
- The image build stops in the `micromamba create` step on a Mac with Apple silicon: some bioinformatics
  packages have no ARM build. Build and run the x86 image under emulation (slower):
  ```bash
  export DOCKER_DEFAULT_PLATFORM=linux/amd64
  REBUILD=1 docker/biomystery/run.sh run -c configs/sheldon_bmb_experiments/03_sheldon_haiku_cli.yaml --task hb030 --tag first
  ```
- `no data for hb030`: do step 5 again.
- A 401 or 403 from Hugging Face in step 5: accept the terms on the dataset page (step 4.2), then log in
  again.
- The grader stops with a message that the model is not available on your plan: grade with Sonnet,
  `-p benchmark_opts.judge_model=claude-sonnet-5-5`. Grades from different grader models are not
  comparable.
- A message that the plan limit is reached: your subscription's usage limit is used up. The calls wait for
  the reset and then continue.

### Other options

Set these before a run when you need them (macOS and Linux: `export NAME=value`; Windows:
`$env:NAME = "value"`):

- `SHELDON_DATA`: a folder in another place that holds the benchmark data.
- `SHELDON_RUNS_HOST`: a folder in another place for `runs/` (task work folders can be many GB).
- `SHELDON_WORKSPACE_VOLUME`: a Docker volume for the task work folders.
- `SHELDON_MEMORY`: the memory limit of the container, for example `8g`.
- `CLAUDE_CODE_CONFIG_DIR`: on Linux and Windows, a Claude Code login folder in place of the token. Log
  in once with `CLAUDE_CONFIG_DIR` set to that folder, so that it holds `.credentials.json`. macOS keeps
  the login in the Keychain, not in a folder, so on macOS use the token.

`docker/biomystery/run_claude_code.sh` (Windows: `run_claude_code.ps1`) runs stock Claude Code on one
problem in the same sandbox, as a second baseline:

```bash
docker/biomystery/run_claude_code.sh hb030 --model claude-haiku-5-5
```

## Part 2. API key or OpenAI-compatible proxy

Do steps 1 to 5 of Part 1 (Claude Code is not needed). Then put the endpoint and key in `.env` (see
`.env.example`), for example:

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

On Windows, use `.\docker\biomystery\run.ps1` in place of `docker/biomystery/run.sh`.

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
