# Run stock Claude Code on one BioMysteryBench problem inside the BioMysteryBench
# container, with the harness's sandbox and network lock. See scripts/run_claude_code.py.
#
#   .\docker\biomystery\run_claude_code.ps1 hb012 --model claude-sonnet-5-5
#   $env:REBUILD = "1"; .\docker\biomystery\run_claude_code.ps1 ...   # after editing claude-code.Dockerfile
#
# The login is $env:CLAUDE_CODE_OAUTH_TOKEN (from `claude setup-token`) when set, else
# a Claude Code config folder of its own (CLAUDE_CONFIG_DIR), so the user's CLAUDE.md,
# hooks, plugins and MCP servers stay out of the run. The default folder is
# claude-config\ in the repo; $env:CLAUDE_CODE_CONFIG_DIR overrides it.
# $env:SHELDON_DATA, when set, is the host folder that holds the benchmark data
# (for example on a drive with more space); it is mounted at /data/sheldon.
$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$repo = (Resolve-Path (Join-Path $here "..\..")).Path
$image = "sheldon-biomystery-claude-code"
if ($env:CLAUDE_CODE_OAUTH_TOKEN) {
    $loginMount = @("-e", "CLAUDE_CODE_OAUTH_TOKEN")
} else {
    $configDir = if ($env:CLAUDE_CODE_CONFIG_DIR) { $env:CLAUDE_CODE_CONFIG_DIR } else { Join-Path $repo "claude-config" }
    if (-not (Test-Path (Join-Path $configDir ".credentials.json"))) {
        throw "No Claude Code login: set CLAUDE_CODE_OAUTH_TOKEN (claude setup-token), or log in to $configDir."
    }
    $loginMount = @("-v", "$((Resolve-Path $configDir).Path):/claude-config")
}

docker image inspect sheldon-biomystery *> $null
if ($LASTEXITCODE -ne 0) {
    docker build -t sheldon-biomystery -f (Join-Path $here "Dockerfile") $repo
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

docker image inspect $image *> $null
if ($env:REBUILD -or $LASTEXITCODE -ne 0) {
    docker build -t $image -f (Join-Path $here "claude-code.Dockerfile") $here
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

$dataMount = @()
if ($env:SHELDON_DATA) {
    $dataMount = @("-v", "$((Resolve-Path $env:SHELDON_DATA).Path):/data/sheldon", "-e", "SHELDON_DATA=/data/sheldon")
}
docker run --rm `
    --cap-add SYS_ADMIN --cap-add NET_ADMIN --security-opt seccomp=unconfined --security-opt apparmor=unconfined `
    -v "${repo}:/work/sheldon" `
    @loginMount `
    @dataMount `
    --entrypoint /opt/harness/bin/python `
    $image scripts/run_claude_code.py @args
exit $LASTEXITCODE
