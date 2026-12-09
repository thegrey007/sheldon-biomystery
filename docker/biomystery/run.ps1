# Run sheldon inside the BioMysteryBench container from Windows PowerShell; run.sh is the same
# for macOS, Linux and Git Bash. Arguments go to `sheldon`; see run.sh for what the flags allow.
#
#   .\docker\biomystery\run.ps1 check -b biomysterybench
#   .\docker\biomystery\run.ps1 run -c configs/sheldon_bmb_experiments/01_sheldon.yaml
#   $env:REBUILD = "1"; .\docker\biomystery\run.ps1 ...   # after editing the Dockerfile
# $env:SHELDON_DATA, when set, is the host folder that holds the benchmark data
# (for example on a drive with more space); it is mounted at /data/sheldon.
# $env:SHELDON_RUNS_HOST, when set, is the host folder that holds runs/ (task
# workspaces can be many GB); it is mounted over /work/sheldon/runs.
# $env:CLAUDE_CODE_OAUTH_TOKEN (from `claude setup-token`) is for configs with
# `provider: claude-cli` or `engine: claude-cli`: the run uses the image that has
# the Claude Code CLI (claude-code.Dockerfile) and gets the token. With no token,
# $env:CLAUDE_CODE_LOGIN = "1" does the same with the CLI's login folder, mounted
# at /claude-config: claude-config\ in the repo, or $env:CLAUDE_CODE_CONFIG_DIR.
$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$repo = (Resolve-Path (Join-Path $here "..\..")).Path
# Images: sheldon-biomystery-batch (Dockerfile, the image the 61-62b runs used) for API runs; with a
# Claude login, or $env:SHELDON_EGRESS = "1", the egress layer on top (egress.Dockerfile: socat,
# mitmproxy, pytest), and with a login the Claude Code CLI on top of that.
$image = "sheldon-biomystery-batch"

$claudeLogin = [bool]($env:CLAUDE_CODE_LOGIN -or $env:CLAUDE_CODE_OAUTH_TOKEN)
$loginMount = @()
if ($claudeLogin) {
    if ($env:CLAUDE_CODE_OAUTH_TOKEN) {
        # `-e NAME` with no value copies it from this shell, so the token is not on the command line.
        $loginMount = @("-e", "CLAUDE_CODE_OAUTH_TOKEN")
    } else {
        $configDir = if ($env:CLAUDE_CODE_CONFIG_DIR) { $env:CLAUDE_CODE_CONFIG_DIR } else { Join-Path $repo "claude-config" }
        if (-not (Test-Path (Join-Path $configDir ".credentials.json"))) {
            throw "No Claude Code login: set CLAUDE_CODE_OAUTH_TOKEN (claude setup-token), or log in to $configDir."
        }
        $configDir = (Resolve-Path $configDir).Path
        $loginMount = @("-v", "${configDir}:/claude-config", "-e", "SHELDON_CLAUDE_CONFIG_DIR=/claude-config")
    }
}

docker image inspect $image *> $null
if ($env:REBUILD -or $LASTEXITCODE -ne 0) {
    docker build -t $image -f (Join-Path $here "Dockerfile") $repo
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
if ($claudeLogin -or $env:SHELDON_EGRESS) {
    $base = $image
    $image = "sheldon-biomystery-batch-egress"
    docker image inspect $image *> $null
    if ($env:REBUILD -or $LASTEXITCODE -ne 0) {
        docker build -t $image --build-arg "BASE=$base" -f (Join-Path $here "egress.Dockerfile") $here
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }
}
if ($claudeLogin) {
    $base = $image
    $image = "sheldon-biomystery-batch-claude-code"
    docker image inspect $image *> $null
    if ($env:REBUILD -or $LASTEXITCODE -ne 0) {
        docker build -t $image --build-arg "BASE=$base" -f (Join-Path $here "claude-code.Dockerfile") $here
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }
}

$dataMount = @()
if ($env:SHELDON_DATA) {
    $dataMount = @("-v", "$((Resolve-Path $env:SHELDON_DATA).Path):/data/sheldon", "-e", "SHELDON_DATA=/data/sheldon")
}
$runsMount = @()
if ($env:SHELDON_RUNS_HOST) {
    New-Item -ItemType Directory -Force -Path $env:SHELDON_RUNS_HOST | Out-Null
    $runsMount = @("-v", "$((Resolve-Path $env:SHELDON_RUNS_HOST).Path):/work/sheldon/runs")
}
# $env:SHELDON_WORKSPACE_VOLUME, when set, is a Docker volume that holds the task workspaces
# (mounted at /workspaces). Heavy I/O on a Windows host folder can fail with EIO; a volume is
# on the Docker disk. Traces and scores stay in runs/.
$workspaceMount = @()
if ($env:SHELDON_WORKSPACE_VOLUME) {
    $workspaceMount = @("-v", "$($env:SHELDON_WORKSPACE_VOLUME):/workspaces", "-e", "SHELDON_WORKSPACES=/workspaces")
}
# $env:SHELDON_MEMORY, when set (for example "3g"), is the memory limit of the container. When a
# task goes over it, the kernel ends a process in that container only, not in other runs.
$memoryLimit = @()
if ($env:SHELDON_MEMORY) {
    $memoryLimit = @("--memory", $env:SHELDON_MEMORY, "--memory-swap", $env:SHELDON_MEMORY)
}
# All runs share the plan gate (sheldon/core/plan_gate.py): the plan-limit readings of every CLI call go to one
# file under runs/; when the plan limit is reached, calls wait for the reset and the sessions then go on.
$planGate = @("-e", "SHELDON_PLAN_STATE=/work/sheldon/runs/.plan_state.json")
$tty = @()
if (-not [Console]::IsInputRedirected -and -not [Console]::IsOutputRedirected) { $tty = @("-it") }
# --init puts a small init as PID 1, which reaps the ended sandbox processes of each shell call.
docker run --rm --init @tty `
    --cap-add SYS_ADMIN --cap-add NET_ADMIN --security-opt seccomp=unconfined --security-opt apparmor=unconfined `
    @memoryLimit `
    -v "${repo}:/work/sheldon" `
    -v sheldon-biomystery-batch-cache:/var/cache/sheldon `
    -e SHELDON_CACHE=/var/cache/sheldon/llm.db `
    @dataMount `
    @runsMount `
    @workspaceMount `
    @loginMount `
    @planGate `
    $image @args
exit $LASTEXITCODE
