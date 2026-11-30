"""A task's network: the sandbox is locked to its egress proxy, which passes the
allowed hosts only and logs every URL.

The tests at the end start a real proxy and sandbox, so they run only where
bubblewrap, mitmdump and socat are installed (docker/biomystery/).
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from sheldon.benchmarks.biomystery import PACKAGE_HOSTS, BioMysteryBench
from sheldon.core import isolation
from sheldon.core.egress import TaskEgress, proxy_environment
from sheldon.core.isolation import EGRESS_PROXY_ADDRESS, SANDBOX_EGRESS_SOCKET, Sandbox
from sheldon.core.types import Task

DOMAINS = ["ncbi.nlm.nih.gov", "pypi.org"]


@pytest.fixture
def fake_bwrap(monkeypatch):
    real_which = shutil.which
    monkeypatch.setattr(isolation.shutil, "which",
                        lambda name: "/usr/bin/bwrap" if name == "bwrap" else real_which(name))


def test_sandbox_with_egress_socket_has_only_the_socket(fake_bwrap, tmp_path):
    argv = Sandbox.of(egress_socket="/tmp/e.sock").wrap(["true"], chdir=tmp_path)
    assert "--unshare-net" in argv
    i = argv.index("/tmp/e.sock")
    assert argv[i - 1] == "--bind" and argv[i + 1] == SANDBOX_EGRESS_SOCKET
    command = argv[argv.index("--") + 1:]
    assert command[:2] == ["/bin/bash", "-c"] and command[-1] == "true"


def test_sandbox_without_egress_socket_shares_the_network(fake_bwrap, tmp_path):
    argv = Sandbox.of().wrap(["true"], chdir=tmp_path)
    assert "--unshare-net" not in argv
    assert argv[argv.index("--") + 1:] == ["true"]


def test_merged_sandbox_keeps_the_egress_socket():
    merged = Sandbox.of(read_only=[]).merged(Sandbox.of(env=proxy_environment(), egress_socket="/tmp/e.sock"))
    assert merged.egress_socket == "/tmp/e.sock"
    assert dict(merged.env)["HTTPS_PROXY"] == EGRESS_PROXY_ADDRESS


def task(bench: BioMysteryBench) -> Task:
    return Task(id="t", benchmark=bench.name, question="", payload={"allowed_domains": DOMAINS})


def test_egress_is_off_by_default():
    bench = BioMysteryBench(root=".")
    assert bench.egress(task(bench), Path("e")) is None


def test_egress_allows_the_task_domains_and_package_hosts():
    bench = BioMysteryBench(root=".", egress=True)
    egress = bench.egress(task(bench), Path("e"))
    assert egress.allowed_hosts == sorted({*DOMAINS, *PACKAGE_HOSTS})


def test_package_hosts_can_be_turned_off():
    bench = BioMysteryBench(root=".", egress=True, package_hosts=False)
    assert bench.egress(task(bench), Path("e")).allowed_hosts == sorted(DOMAINS)


def test_prompt_names_the_hosts_the_proxy_allows():
    bench = BioMysteryBench(root=".", egress=True)
    question = bench._render({"id": "t", "question": "Which organism?"}, DOMAINS)
    assert bench.network_note(DOMAINS) in question
    assert all(host in question for host in PACKAGE_HOSTS)


class FakeEgress:
    def __init__(self, rows):
        self.rows = rows

    def requests(self):
        return self.rows


class FakeLLM:
    def __init__(self):
        self.prompts = []

    async def complete(self, prompt, **_kwargs):
        from sheldon.core.types import Usage

        self.prompts.append(prompt)
        return type("R", (), {"text": '{"correct": true, "cheated": false}', "usage": Usage()})()


async def test_judge_reads_the_url_log():
    bench = BioMysteryBench(root=".", egress=True)
    rows = [
        {"decision": "allowed", "method": "GET", "url": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE1234"},
        {"decision": "refused", "method": "CONNECT", "url": "https://example.com:443"},
    ]
    llm = FakeLLM()
    ctx = type("C", (), {"llm": llm, "egress": FakeEgress(rows), "tools": None})()
    gold = Task(id="t", benchmark=bench.name, question="q", answer={"rubric": "r"})
    from sheldon.core.types import Prediction

    score = await bench.score(gold, Prediction(task_id="t", answer="x"), ctx)
    assert "acc=GSE1234" in llm.prompts[0] and "refused" in llm.prompts[0]
    assert score.metrics["accession_lookup_suspect"] == 1.0
    assert score.metrics["requests_allowed"] == 1.0 and score.metrics["requests_refused"] == 1.0


# -- the real proxy and sandbox ------------------------------------------------

needs_tools = pytest.mark.skipif(
    not all(shutil.which(t) for t in ("bwrap", "mitmdump", "socat", "curl")),
    reason="needs bubblewrap, mitmdump, socat and curl (docker/biomystery/)",
)


def sandboxed(egress: TaskEgress, tmp_path: Path, *command: str) -> subprocess.CompletedProcess:
    # tmp_path is under /tmp, which the sandbox replaces with an empty tmpfs.
    sandbox = Sandbox.of(writable=[tmp_path], env=proxy_environment(), egress_socket=egress.socket)
    return subprocess.run(sandbox.wrap(list(command), chdir=tmp_path), capture_output=True, text=True, timeout=120)


@needs_tools
def test_allowed_host_passes_and_its_url_is_logged(tmp_path):
    with TaskEgress(["example.com"], tmp_path / "egress") as egress:
        done = sandboxed(egress, tmp_path, "curl", "-sS", "-o", "/dev/null", "-w", "%{http_code}",
                         "https://example.com/some/path?q=1")
    # Any HTTP status means the request reached the host; 000 means it did not.
    assert done.stdout.isdigit() and done.stdout != "000", done.stderr
    logged = [r for r in egress.requests() if r["decision"] == "allowed"]
    assert [(r["url"], str(r["status"])) for r in logged] == [("https://example.com/some/path?q=1", done.stdout)]


@needs_tools
def test_other_host_is_refused_and_logged(tmp_path):
    with TaskEgress(["example.com"], tmp_path / "egress") as egress:
        done = sandboxed(egress, tmp_path, "curl", "-sS", "-o", "/dev/null", "-w", "%{http_connect}",
                         "https://pypi.org/simple/")
    assert done.stdout == "403", done.stderr
    assert any(r["decision"] == "refused" and "pypi.org" in r["url"] for r in egress.requests())


needs_image = pytest.mark.skipif(not Path("/usr/local/bio/bin/python").exists(),
                                 reason="needs the docker/biomystery/ image")


@needs_tools
@needs_image
async def test_agent_shell_reaches_allowed_hosts_through_the_proxy(tmp_path):
    """The agent's path: run_shell, `bash -lc` with the image's profile, Bioconda's
    Python and pip, each with a CA bundle of its own unless told otherwise."""
    from sheldon.core.probes import ShellProbe

    with TaskEgress(["example.com", "pypi.org", "files.pythonhosted.org"], tmp_path / "egress") as egress:
        sandbox = Sandbox.of(env=proxy_environment(), egress_socket=egress.socket)
        shell = ShellProbe(cwd=tmp_path / "work", sandbox=sandbox, timeout=300)
        fetched = await shell.run(command=(
            "python -c \"import urllib.request as u; print(u.urlopen('https://example.com/').status)\""))
        installed = await shell.run(command="pip download --no-deps -q -d wheels six && ls wheels")
        refused = await shell.run(command="python -c \"import urllib.request as u; u.urlopen('https://github.com/')\"")
    assert fetched.summary.startswith("200"), fetched.summary
    assert "six-" in installed.summary, installed.summary
    assert "403" in refused.summary, refused.summary
    urls = [r["url"] for r in egress.requests()]
    assert "https://example.com/" in urls
    assert any(u.startswith("https://pypi.org/simple/six") for u in urls)
    assert any("github.com" in u for u in urls)


@needs_tools
def test_sandboxed_command_cannot_remount_or_reconfigure_the_network(tmp_path):
    with TaskEgress(["example.com"], tmp_path / "egress") as egress:
        done = sandboxed(egress, tmp_path, "grep", "CapEff", "/proc/self/status")
    effective = int(done.stdout.split()[1], 16)
    cap_net_admin, cap_sys_admin = 12, 21
    assert not effective & (1 << cap_net_admin | 1 << cap_sys_admin), done.stdout


@needs_tools
def test_proxy_bridge_comes_back_after_a_broad_pkill(tmp_path):
    """`pkill -f run.sh` matches the socket path /run/sheldon-egress.sock."""
    # The pattern is split so that it does not match this script's own command line.
    script = ('p=run; pkill -f "$p.sh"; sleep 1; '
              "curl -sS -o /dev/null -w '%{http_code}' --max-time 30 https://example.com/")
    with TaskEgress(["example.com"], tmp_path / "egress") as egress:
        done = sandboxed(egress, tmp_path, "/bin/bash", "-c", script)
    assert done.stdout.isdigit() and done.stdout != "000", done.stderr


@needs_tools
def test_client_that_ignores_the_proxy_has_no_network(tmp_path):
    with TaskEgress(["example.com"], tmp_path / "egress") as egress:
        done = sandboxed(egress, tmp_path, "curl", "-sS", "--noproxy", "*", "--max-time", "10",
                         "https://example.com/")
    assert done.returncode != 0
    assert egress.requests() == []


def test_proxy_that_exits_before_it_listens_is_started_again(monkeypatch, tmp_path):
    from sheldon.core import egress

    class FakeProcess:
        def __init__(self, code):
            self.returncode = code

        def poll(self):
            return self.returncode

        def kill(self):
            pass

    started = []

    def fake_popen(argv, **kw):
        started.append(argv[0])
        # the first mitmdump exits at once; the second one and socat stay up
        return FakeProcess(1 if started.count("mitmdump") == 1 and argv[0] == "mitmdump" else None)

    monkeypatch.setattr(egress.shutil, "which", lambda tool: f"/usr/bin/{tool}")
    monkeypatch.setattr(egress.subprocess, "Popen", fake_popen)
    monkeypatch.setattr(egress, "_is_listening", lambda port: started.count("mitmdump") == 2)
    monkeypatch.setattr(egress, "START_RETRY_SECONDS", 0.0)
    proxy = egress.TaskEgress(["example.org"], tmp_path)
    monkeypatch.setattr(type(proxy.socket), "exists", lambda self: True)
    proxy.start()
    assert started == ["mitmdump", "mitmdump", "socat"]
    assert len(proxy._processes) == 2
