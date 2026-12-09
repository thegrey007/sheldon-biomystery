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


# -- the download cache ---------------------------------------------------------

class FakeProcess:
    returncode = None

    def poll(self):
        return None


def start_with_fake_processes(monkeypatch, bench, directory):
    """Start the bench's egress with no real process; the argv and env of each start."""
    from sheldon.core import egress

    started = []
    monkeypatch.setattr(egress.shutil, "which", lambda tool: f"/usr/bin/{tool}")
    monkeypatch.setattr(egress.subprocess, "Popen",
                        lambda argv, env=None, **kw: started.append((argv, env)) or FakeProcess())
    monkeypatch.setattr(egress, "_is_listening", lambda port: True)
    proxy = bench.egress(task(bench), directory)
    monkeypatch.setattr(type(proxy.socket), "exists", lambda self: True)
    proxy.start()
    return proxy, started


def test_download_cache_is_off_without_the_option(monkeypatch, tmp_path):
    from sheldon.core import egress

    monkeypatch.setenv("SHELDON_EGRESS_CACHE", "/inherited")
    bench = BioMysteryBench(root=".", egress=True, download_cache="")
    proxy, started = start_with_fake_processes(monkeypatch, bench, tmp_path / "e")
    assert proxy.cache_dir is None
    assert [argv[0] for argv, _ in started] == ["mitmdump", "socat"]
    assert not any(name in started[0][1] for name in egress.CACHE_VARIABLES)


def test_download_cache_option_starts_a_file_server(monkeypatch, tmp_path):
    cache = tmp_path / "downloads"
    bench = BioMysteryBench(root=".", egress=True, download_cache=str(cache), download_cache_max_gb=2)
    proxy, started = start_with_fake_processes(monkeypatch, bench, tmp_path / "e")
    (server, _), (mitmdump, env), (socat, _) = started
    assert server[1:2] == ["-I"] and server[2].endswith("cache_file_server.py") and server[3] == "--bind"
    assert str(cache) in server and cache.is_dir()
    assert mitmdump[0] == "mitmdump" and socat[0] == "socat"
    assert env["SHELDON_EGRESS_CACHE"] == str(cache)
    assert env["SHELDON_EGRESS_CACHE_SERVER"] == f"127.0.0.1:{server[-1]}"
    assert env["SHELDON_EGRESS_CACHE_MAX_BYTES"] == str(2 * 10**9)
    assert len(proxy._processes) == 3


def test_cache_key_and_eligibility_rules():
    from sheldon.core import download_cache as dc

    url = "https://ftp.ensembl.org/pub/release-110/fasta/x.cdna.all.fa.gz"
    assert dc.cache_key(url) == dc.cache_key(url) != dc.cache_key(url + "?x=1")
    assert len(dc.cache_key(url)) == 64
    assert dc.has_data_suffix(url) and dc.has_data_suffix("https://h/a.TSV?download=1")
    assert not dc.has_data_suffix("https://h/blast/Blast.cgi?CMD=Get&RID=1.txt")
    assert dc.is_servable_request("GET") and not dc.is_servable_request("POST")
    assert dc.is_storable_request("GET", False)
    assert not dc.is_storable_request("POST", False) and not dc.is_storable_request("GET", True)
    assert dc.parse_content_range("bytes 0-0/1234") == (0, 0, 1234)
    assert dc.parse_content_range("bytes 5-9/*") == (5, 9, None) and dc.parse_content_range("x") is None
    ok = dict(method="GET", has_range=False, status=200, has_content_range=False,
              content_encoding=None, content_length=5, url=url)
    assert dc.is_storable_response(**ok)
    assert dc.is_storable_response(**{**ok, "url": "https://h/api", "content_length": dc.MIN_STORE_BYTES})
    assert dc.is_storable_response(**{**ok, "url": "https://h/api", "content_length": None})
    for change in ({"url": "https://h/api"}, {"status": 206}, {"status": 304}, {"has_range": True},
                   {"has_content_range": True}, {"method": "POST"}, {"content_encoding": "gzip"}):
        assert not dc.is_storable_response(**{**ok, **change}), change
    assert dc.is_storable_response(**{**ok, "content_encoding": "identity"})
    assert dc.parse_length("12") == 12 and dc.parse_length(None) is None and dc.parse_length("x") is None


def test_cache_store_completes_only_on_a_full_body(tmp_path):
    from sheldon.core import download_cache as dc

    url = "https://h/ref.fa.gz"
    short = dc.CacheWriter(tmp_path, url, "application/gzip", 10)
    short.write(b"12345")
    assert not short.finish() and dc.lookup(tmp_path, url) is None
    assert list(tmp_path.iterdir()) == []

    small = dc.CacheWriter(tmp_path, "https://h/api", None, None)
    small.write(b"tiny")
    assert not small.finish() and list(tmp_path.iterdir()) == []

    full = dc.CacheWriter(tmp_path, url, "application/gzip", 10)
    full.write(b"12345")
    assert dc.lookup(tmp_path, url) is None
    full.write(b"67890")
    assert full.finish() and full.finish()
    entry = dc.lookup(tmp_path, url)
    assert entry["key"] == dc.cache_key(url) and entry["size"] == 10
    assert entry["content_type"] == "application/gzip"
    assert (tmp_path / entry["key"]).read_bytes() == b"1234567890"
    assert sorted(p.name for p in tmp_path.iterdir()) == [entry["key"], entry["key"] + ".json"]

    (tmp_path / entry["key"]).write_bytes(b"123")
    assert dc.lookup(tmp_path, url) is None


def test_cache_cap(tmp_path):
    from sheldon.core import download_cache as dc

    (tmp_path / "a").write_bytes(b"x" * 100)
    assert dc.cache_size_bytes(tmp_path) == 100
    assert dc.has_room(tmp_path, 150, 50) and dc.has_room(tmp_path, 150, None)
    assert not dc.has_room(tmp_path, 150, 51) and not dc.has_room(tmp_path, 99, None)


# The addon runs under mitmproxy, which is not installed here: these tests load it
# with a stand-in for `mitmproxy.http` that has only what the addon touches.

class FakeHeaders(dict):
    def __init__(self, items=()):
        super().__init__({k.lower(): v for k, v in dict(items).items()})

    def __contains__(self, key):
        return super().__contains__(key.lower())

    def __getitem__(self, key):
        return super().__getitem__(key.lower())

    def __setitem__(self, key, value):
        super().__setitem__(key.lower(), value)

    def get(self, key, default=None):
        return super().get(key.lower(), default)


class FakeRequest:
    def __init__(self, url, method="GET", headers=()):
        from urllib.parse import urlsplit

        parts = urlsplit(url)
        self.method, self.scheme, self.host = method, parts.scheme, parts.hostname
        self.port = parts.port or (443 if parts.scheme == "https" else 80)
        self.path = parts.path + (f"?{parts.query}" if parts.query else "")
        self.headers = FakeHeaders(headers)

    @property
    def pretty_url(self):
        default = 443 if self.scheme == "https" else 80
        port = "" if self.port == default else f":{self.port}"
        return f"{self.scheme}://{self.host}{port}{self.path}"

    def get_text(self, strict=False):
        return ""


class FakeResponse:
    def __init__(self, status_code=200, headers=()):
        self.status_code, self.headers, self.stream = status_code, FakeHeaders(headers), False

    @classmethod
    def make(cls, status_code, content, headers):
        return cls(status_code, headers)


class FakeFlow:
    def __init__(self, url, **kw):
        self.request, self.response, self.metadata, self.error = FakeRequest(url, **kw), None, {}, None


@pytest.fixture
def load_addon(monkeypatch, tmp_path):
    import importlib.util
    import sys
    import types

    fake = types.ModuleType("mitmproxy")
    fake.http = types.SimpleNamespace(HTTPFlow=FakeFlow, Response=FakeResponse)
    monkeypatch.setitem(sys.modules, "mitmproxy", fake)
    monkeypatch.setitem(sys.modules, "mitmproxy.http", fake.http)

    def load(cache=True, max_bytes=None):
        monkeypatch.setenv("SHELDON_EGRESS_HOSTS", "ensembl.org,example.com")
        monkeypatch.setenv("SHELDON_EGRESS_LOG", str(tmp_path / "egress.jsonl"))
        for name in ("SHELDON_EGRESS_CACHE", "SHELDON_EGRESS_CACHE_SERVER", "SHELDON_EGRESS_CACHE_MAX_BYTES"):
            monkeypatch.delenv(name, raising=False)
        if cache:
            (tmp_path / "cache").mkdir(exist_ok=True)
            monkeypatch.setenv("SHELDON_EGRESS_CACHE", str(tmp_path / "cache"))
            monkeypatch.setenv("SHELDON_EGRESS_CACHE_SERVER", "127.0.0.1:4567")
        if max_bytes is not None:
            monkeypatch.setenv("SHELDON_EGRESS_CACHE_MAX_BYTES", str(max_bytes))
        spec = importlib.util.spec_from_file_location("egress_addon_under_test",
                                                      Path(__file__).parent.parent / "sheldon/core/egress_addon.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.fetches = []
        monkeypatch.setattr(module, "_fetch", lambda url, headers, claim: module.fetches.append(url))
        monkeypatch.setattr(module, "_start_thread", lambda target, args: target(*args))
        module.probes = []

        def no_probe(url, headers, **kw):
            module.probes.append(url)
            raise OSError("no network in tests")

        monkeypatch.setattr(module.download_cache, "probe", no_probe)
        return module

    return load


def run_request(hooks, flow):
    import asyncio

    asyncio.run(hooks.request(flow))


def log_rows(tmp_path):
    import json

    path = tmp_path / "egress.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def download(addon, url, body, headers=None, **kw):
    """One flow through the addon's hooks, the body streamed in two chunks and an end call."""
    flow = FakeFlow(url, **kw)
    hooks = addon.TaskEgress()
    run_request(hooks, flow)
    if flow.response is not None:
        return flow
    flow.response = FakeResponse(200, headers if headers is not None else {"Content-Length": str(len(body))})
    hooks.responseheaders(flow)
    if callable(flow.response.stream):
        for part in (body[: len(body) // 2], body[len(body) // 2:], b""):
            assert flow.response.stream(part) == part
    hooks.response(flow)
    return flow


URL = "https://ftp.ensembl.org/pub/release-110/fasta/x.cdna.all.fa.gz"


def test_cache_off_leaves_flows_and_log_unchanged(load_addon, tmp_path):
    addon = load_addon(cache=False)
    flow = download(addon, URL, b"0123456789")
    assert flow.response.stream is False and flow.request.host == "ftp.ensembl.org"
    rows = log_rows(tmp_path)
    assert len(rows) == 1 and set(rows[0]) == {"t", "decision", "method", "url", "status", "request_body"}


def test_cache_hit_rewrites_the_request_and_logs_the_original_url(load_addon, tmp_path):
    from sheldon.core import download_cache as dc

    addon = load_addon()
    first = download(addon, URL, b"0123456789", {"Content-Length": "10", "Content-Type": "application/gzip"})
    assert first.request.host == "ftp.ensembl.org"
    key = dc.cache_key(URL)
    assert (tmp_path / "cache" / key).read_bytes() == b"0123456789"

    second = FakeFlow(URL)
    hooks = addon.TaskEgress()
    run_request(hooks, second)
    assert (second.request.scheme, second.request.host, second.request.port, second.request.path) == \
        ("http", "127.0.0.1", 4567, "/" + key)
    second.response = FakeResponse(200, {"Content-Length": "10", "Content-Type": "application/octet-stream"})
    hooks.responseheaders(second)
    assert second.response.stream is True
    assert second.response.headers["content-type"] == "application/gzip"
    hooks.response(second)
    rows = log_rows(tmp_path)
    assert [(r["decision"], r["url"], r["status"], r.get("cache")) for r in rows] == [
        ("allowed", URL, 200, "stored"), ("allowed", URL, 200, "hit")]


def test_cache_hit_that_fails_is_logged_with_the_original_url(load_addon, tmp_path):
    addon = load_addon()
    download(addon, URL, b"0123456789")
    flow = FakeFlow(URL)
    hooks = addon.TaskEgress()
    run_request(hooks, flow)
    flow.error = "connection refused"
    hooks.error(flow)
    row = log_rows(tmp_path)[-1]
    assert (row["url"], row["error"], row["cache"]) == (URL, "connection refused", "hit")


def test_cache_serves_a_range_but_not_a_post_and_does_not_store_a_short_body(load_addon, tmp_path):
    from sheldon.core import download_cache as dc

    addon = load_addon()
    download(addon, URL, b"0123456789")
    ranged = FakeFlow(URL, headers={"Range": "bytes=0-4"})
    hooks = addon.TaskEgress()
    run_request(hooks, ranged)
    assert ranged.request.host == "127.0.0.1" and ranged.request.headers["range"] == "bytes=0-4"
    ranged.response = FakeResponse(206, {"Content-Range": "bytes 0-4/10", "Content-Type": "text/plain"})
    hooks.responseheaders(ranged)
    assert ranged.response.stream is True
    post = FakeFlow(URL, method="POST")
    run_request(addon.TaskEgress(), post)
    assert post.request.host == "ftp.ensembl.org" and not post.metadata

    other = "https://ftp.ensembl.org/pub/other.fa.gz"
    download(addon, other, b"01234", {"Content-Length": "10"})
    assert "cache" not in log_rows(tmp_path)[-1]
    assert dc.lookup(tmp_path / "cache", other) is None
    assert not any(p.name.endswith(".part") for p in (tmp_path / "cache").iterdir())


def test_cache_does_not_store_small_api_answers_or_over_the_cap(load_addon, tmp_path):
    from sheldon.core import download_cache as dc

    addon = load_addon(max_bytes=15)
    api = "https://example.com/blast/Blast.cgi?CMD=Get&RID=X"
    flow = download(addon, api, b"WAITING")
    assert flow.response.stream is False and dc.lookup(tmp_path / "cache", api) is None
    download(addon, URL, b"0123456789")
    assert dc.lookup(tmp_path / "cache", URL) is not None
    second = "https://ftp.ensembl.org/pub/second.fa.gz"
    flow = download(addon, second, b"0123456789")
    assert flow.response.stream is False and dc.lookup(tmp_path / "cache", second) is None


def test_refused_host_is_not_served_from_the_cache(load_addon, tmp_path):
    from sheldon.core import download_cache as dc

    addon = load_addon()
    refused_url = "https://evil.org/data.fa.gz"
    writer = dc.CacheWriter(tmp_path / "cache", refused_url, None, 4)
    writer.write(b"data")
    assert writer.finish()
    flow = FakeFlow(refused_url)
    run_request(addon.TaskEgress(), flow)
    assert flow.response.status_code == 403 and flow.request.host == "evil.org"
    assert [(r["decision"], r.get("cache")) for r in log_rows(tmp_path)] == [("refused", None)]


def test_cache_store_failure_does_not_break_the_response(load_addon, tmp_path, monkeypatch):
    addon = load_addon()

    def broken_write(self, chunk):
        raise RuntimeError("disk gone")

    monkeypatch.setattr(addon.download_cache.CacheWriter, "write", broken_write)
    flow = download(addon, URL, b"0123456789")
    assert log_rows(tmp_path)[-1]["cache"] == "store_failed"
    assert addon.download_cache.lookup(tmp_path / "cache", URL) is None
    assert flow.response.status_code == 200


def test_a_short_body_starts_a_whole_file_fetch(load_addon, tmp_path):
    addon = load_addon()
    other = "https://ftp.ensembl.org/pub/other.fa.gz"
    download(addon, other, b"01234", {"Content-Length": "10"})
    assert addon.fetches == [other]


def test_a_large_download_or_a_range_starts_one_fetch_and_a_small_one_none(load_addon, tmp_path):
    addon = load_addon()
    big = "https://ftp.ensembl.org/pub/big.vcf.gz"
    flow = FakeFlow(big)
    hooks = addon.TaskEgress()
    run_request(hooks, flow)
    flow.response = FakeResponse(200, {"Content-Length": str(addon.FETCH_MIN_BYTES)})
    hooks.responseheaders(flow)
    assert addon.fetches == [big] and callable(flow.response.stream)

    ranged = FakeFlow(URL, headers={"Range": "bytes=100-199"})
    run_request(hooks, ranged)
    ranged.response = FakeResponse(206, {"Content-Range": "bytes 100-199/5000000"})
    hooks.responseheaders(ranged)
    assert addon.fetches == [big, URL]

    small = FakeFlow("https://ftp.ensembl.org/pub/small.fa.gz")
    run_request(hooks, small)
    small.response = FakeResponse(200, {"Content-Length": "100"})
    hooks.responseheaders(small)
    api = FakeFlow("https://example.com/api/x", headers={"Range": "bytes=0-9"})
    run_request(hooks, api)
    api.response = FakeResponse(206, {"Content-Range": "bytes 0-9/100"})
    hooks.responseheaders(api)
    assert addon.fetches == [big, URL]


def test_a_store_cut_by_the_client_starts_a_fetch(load_addon, tmp_path):
    addon = load_addon()
    flow = FakeFlow(URL)
    hooks = addon.TaskEgress()
    run_request(hooks, flow)
    flow.response = FakeResponse(200, {"Content-Length": "10"})
    hooks.responseheaders(flow)
    flow.response.stream(b"01234")
    flow.error = "client disconnected"
    hooks.error(flow)
    assert addon.fetches == [URL] and log_rows(tmp_path)[-1]["cache"] == "store_failed"


def test_a_running_claim_or_a_stored_entry_starts_no_second_fetch(load_addon, tmp_path):
    from sheldon.core import download_cache as dc

    addon = load_addon()
    assert dc.claim_fetch(tmp_path / "cache", URL) is not None
    download(addon, URL, b"01234", {"Content-Length": "10"})
    assert addon.fetches == []
    (tmp_path / "cache" / f"{dc.cache_key(URL)}{dc.CLAIM_SUFFIX}").unlink()
    download(addon, URL, b"0123456789")
    download(addon, URL + "?x", b"01234", {"Content-Length": "10"})
    assert addon.fetches == [URL + "?x"]


def test_fetch_rows_go_to_their_own_log(load_addon, tmp_path, monkeypatch):
    import json

    addon = load_addon()
    monkeypatch.setattr(addon.download_cache, "fetch_whole",
                        lambda *a, **kw: {"stored": True, "size": 10, "connections": 2, "seconds": 0.1,
                                          "reason": ""})
    monkeypatch.setattr(addon, "_fetch", logging_fetch(addon))
    assert addon._start_fetch(FakeFlow(URL), 10)
    rows = [json.loads(x) for x in (tmp_path / "egress.jsonl.fetch").read_text().splitlines()]
    assert [r["cache"] for r in rows] == ["fetch_started", "fetched"] and rows[1]["connections"] == 2
    assert log_rows(tmp_path) == []


def logging_fetch(addon):
    """The addon's own `_fetch`, which the fixture replaces with a recorder."""
    def fetch(url, headers, claim):
        addon._log(addon.FETCH_LOG, url=url, cache="fetch_started")
        result = addon.download_cache.fetch_whole(addon.CACHE_DIR, url, headers, claim=claim)
        addon._log(addon.FETCH_LOG, url=url, cache="fetched" if result["stored"] else "fetch_failed", **result)
    return fetch


# The file server and `fetch_whole` against a local origin that serves byte ranges.

def serve(directory, handler_class=None, **handler_kw):
    import threading
    from functools import partial
    from http.server import ThreadingHTTPServer

    from sheldon.core.cache_file_server import RangeHandler

    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(handler_class or RangeHandler,
                                                           directory=str(directory), **handler_kw))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def get(url, range_header=None):
    import urllib.error
    import urllib.request

    request = urllib.request.Request(url, headers={"Range": range_header} if range_header else {})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(request, timeout=10) as r:
            return r.status, r.headers.get("content-range"), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("content-range"), b""


def test_file_server_answers_whole_files_and_single_ranges(tmp_path):
    (tmp_path / "f").write_bytes(b"0123456789")
    server, base = serve(tmp_path)
    try:
        assert get(base + "/f") == (200, None, b"0123456789")
        assert get(base + "/f", "bytes=2-5") == (206, "bytes 2-5/10", b"2345")
        assert get(base + "/f", "bytes=7-") == (206, "bytes 7-9/10", b"789")
        assert get(base + "/f", "bytes=-3") == (206, "bytes 7-9/10", b"789")
        assert get(base + "/f", "bytes=4-400") == (206, "bytes 4-9/10", b"456789")
        assert get(base + "/f", "bytes=20-30")[:2] == (416, "bytes */10")
        assert get(base + "/f", "bytes=0-1,4-5")[0] == 200
    finally:
        server.shutdown()


def test_file_server_starts_as_the_proxy_starts_it(tmp_path):
    import socket
    import sys
    import time

    from sheldon.core import cache_file_server

    (tmp_path / "f").write_bytes(b"abc")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = subprocess.Popen([sys.executable, "-I", cache_file_server.__file__, "--bind", "127.0.0.1",
                               "--directory", str(tmp_path), str(port)])
    try:
        for _ in range(100):
            try:
                assert get(f"http://127.0.0.1:{port}/f", "bytes=1-") == (206, "bytes 1-2/3", b"bc")
                break
            except OSError:
                assert server.poll() is None, "the file server exited"
                time.sleep(0.1)
        else:
            raise AssertionError("the file server did not answer")
    finally:
        server.kill()


def test_fetch_whole_stores_a_file_in_parallel_ranges(tmp_path):
    from sheldon.core import download_cache as dc

    origin, cache = tmp_path / "origin", tmp_path / "cache"
    origin.mkdir()
    cache.mkdir()
    body = bytes(range(256)) * 400
    (origin / "x.fa.gz").write_bytes(body)
    server, base = serve(origin)
    try:
        url = base + "/x.fa.gz"
        claim = dc.claim_fetch(cache, url)
        result = dc.fetch_whole(cache, url, {"User-Agent": "t"}, connections=4, segment_bytes=10_000, claim=claim)
        assert result["stored"] and result["size"] == len(body) and result["connections"] == 4
        assert (cache / dc.cache_key(url)).read_bytes() == body and dc.lookup(cache, url)["size"] == len(body)
        assert not claim.exists() and not any(p.name.endswith(dc.PART_SUFFIX) for p in cache.iterdir())
        assert dc.fetch_whole(cache, url, {})["reason"] == "already stored"
    finally:
        server.shutdown()


def test_fetch_whole_resumes_a_range_that_breaks(tmp_path, monkeypatch):
    from sheldon.core import cache_file_server
    from sheldon.core import download_cache as dc

    monkeypatch.setattr(dc.time, "sleep", lambda s: None)
    breaks: list[str] = []

    class Breaking(cache_file_server.RangeHandler):
        def copyfile(self, source, outputfile):
            header = self.headers.get("Range")
            if header and header != "bytes=0-0" and len(breaks) < 3:
                breaks.append(header)
                outputfile.write(source.read(100))
                outputfile.flush()
                self.close_connection = True
                raise ConnectionResetError("cut")
            return super().copyfile(source, outputfile)

    origin, cache = tmp_path / "origin", tmp_path / "cache"
    origin.mkdir()
    cache.mkdir()
    body = bytes(range(256)) * 200
    (origin / "y.vcf").write_bytes(body)
    server, base = serve(origin, Breaking)
    try:
        url = base + "/y.vcf"
        result = dc.fetch_whole(cache, url, {}, connections=3, segment_bytes=10_000)
        assert result["stored"], result
        assert (cache / dc.cache_key(url)).read_bytes() == body and len(breaks) == 3
    finally:
        server.shutdown()


def test_fetch_whole_reads_a_host_that_ignores_ranges_in_one_stream(tmp_path):
    from http.server import SimpleHTTPRequestHandler

    from sheldon.core import download_cache as dc

    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    origin, cache = tmp_path / "origin", tmp_path / "cache"
    origin.mkdir()
    cache.mkdir()
    (origin / "z.tsv").write_bytes(b"a\tb\n" * 1000)
    server, base = serve(origin, Quiet)
    try:
        result = dc.fetch_whole(cache, base + "/z.tsv", {})
        assert result["stored"] and result["connections"] == 1 and result["size"] == 4000
    finally:
        server.shutdown()


def test_fetch_whole_makes_no_entry_over_the_cap_or_for_a_missing_file(tmp_path):
    from sheldon.core import download_cache as dc

    origin, cache = tmp_path / "origin", tmp_path / "cache"
    origin.mkdir()
    cache.mkdir()
    (origin / "w.fa").write_bytes(b"x" * 5000)
    server, base = serve(origin)
    try:
        assert not dc.fetch_whole(cache, base + "/w.fa", {}, max_bytes=4000)["stored"]
        assert not dc.fetch_whole(cache, base + "/missing.fa", {})["stored"]
        assert list(cache.iterdir()) == []
    finally:
        server.shutdown()


def test_claims_and_stale_files(tmp_path):
    import os
    import time

    from sheldon.core import download_cache as dc

    url = "https://h/a.fa"
    claim = dc.claim_fetch(tmp_path, url)
    assert claim is not None and dc.claim_fetch(tmp_path, url) is None
    old = time.time() - dc.CLAIM_STALE_SECONDS - 5
    os.utime(claim, (old, old))
    assert dc.claim_fetch(tmp_path, url) is not None
    entry = tmp_path / dc.cache_key(url)
    entry.write_bytes(b"x")
    part = tmp_path / f"{dc.cache_key(url)}.abc{dc.PART_SUFFIX}"
    part.write_bytes(b"y")
    fresh_part = tmp_path / f"{dc.cache_key(url)}.def{dc.PART_SUFFIX}"
    fresh_part.write_bytes(b"z")
    very_old = time.time() - dc.PART_STALE_SECONDS - 5
    os.utime(part, (very_old, very_old))
    os.utime(entry, (very_old, very_old))
    os.utime(claim, (old, old))
    assert dc.remove_stale_files(tmp_path) == 2
    assert entry.exists() and fresh_part.exists() and not part.exists() and not claim.exists()
    assert dc.copied_headers({"Range": "bytes=0-1", "User-Agent": "u", "Accept-Encoding": "gzip"}) == {
        "User-Agent": "u", "Accept-Encoding": "identity"}


def test_a_whole_data_file_download_goes_to_the_growing_parallel_fetch(load_addon, tmp_path, monkeypatch):
    import json

    from sheldon.core import download_cache as dc

    addon = load_addon()
    monkeypatch.setattr(addon.download_cache, "probe",
                        lambda url, headers, **kw: {"ranges": True, "size": 5 << 20, "encoded": False})

    def fetch(url, headers, claim):
        progress = tmp_path / "cache" / f"{dc.cache_key(url)}{dc.PROGRESS_SUFFIX}"
        progress.write_text(json.dumps({"part": "p", "total": 5 << 20, "content_type": "application/gzip",
                                        "prefix": 0}))
        addon.fetches.append(url)

    monkeypatch.setattr(addon, "_fetch", fetch)
    flow = FakeFlow(URL)
    hooks = addon.TaskEgress()
    run_request(hooks, flow)
    assert addon.fetches == [URL] and flow.request.path == f"/growing/{dc.cache_key(URL)}"
    assert flow.request.host == "127.0.0.1"
    flow.response = FakeResponse(200, {"Content-Length": str(5 << 20)})
    hooks.responseheaders(flow)
    assert flow.response.stream is True and flow.response.headers["content-type"] == "application/gzip"
    hooks.response(flow)
    assert [(r["url"], r["cache"]) for r in log_rows(tmp_path)] == [(URL, "parallel")]

    second = FakeFlow(URL)
    run_request(hooks, second)
    assert second.request.path == f"/growing/{dc.cache_key(URL)}" and addon.fetches == [URL]


def test_a_host_without_ranges_or_a_small_file_is_passed_through(load_addon, tmp_path, monkeypatch):
    addon = load_addon()
    answers = {"https://ftp.ensembl.org/a.fa.gz": {"ranges": False, "size": None, "encoded": False},
               "https://example.com/b.fa.gz": {"ranges": True, "size": 1000, "encoded": False}}
    asked = []

    def probe(url, headers, **kw):
        asked.append(url)
        return answers[url]

    monkeypatch.setattr(addon.download_cache, "probe", probe)
    for url in ("https://ftp.ensembl.org/a.fa.gz", "https://example.com/b.fa.gz"):
        flow = FakeFlow(url)
        run_request(addon.TaskEgress(), flow)
        assert flow.request.host != "127.0.0.1" and not flow.metadata
    later = FakeFlow("https://ftp.ensembl.org/c.fa.gz")
    run_request(addon.TaskEgress(), later)
    assert asked == ["https://ftp.ensembl.org/a.fa.gz", "https://example.com/b.fa.gz"]
    assert addon.NO_RANGE_HOSTS == {"ftp.ensembl.org"} and addon.fetches == []


def test_a_client_reads_the_growing_body_while_the_fetch_runs(tmp_path):
    import threading
    import urllib.request

    from sheldon.core import download_cache as dc

    origin, cache = tmp_path / "origin", tmp_path / "cache"
    origin.mkdir()
    cache.mkdir()
    body = bytes(range(256)) * 4000
    (origin / "g.fa.gz").write_bytes(body)
    source, source_base = serve(origin)
    files, files_base = serve(cache)
    try:
        url = source_base + "/g.fa.gz"
        fetch = threading.Thread(target=dc.fetch_whole, args=(cache, url, {}),
                                 kwargs={"connections": 4, "segment_bytes": 50_000})
        fetch.start()
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(f"{files_base}/growing/{dc.cache_key(url)}", timeout=30) as r:
            got = r.read()
            assert r.status == 200 and int(r.headers["content-length"]) == len(body)
        fetch.join()
        assert got == body and dc.lookup(cache, url)["size"] == len(body)
        assert not any(p.name.endswith((dc.PROGRESS_SUFFIX, dc.PART_SUFFIX)) for p in cache.iterdir())
    finally:
        source.shutdown()
        files.shutdown()


def test_growing_path_with_no_fetch_is_not_found(tmp_path, monkeypatch):
    from sheldon.core import cache_file_server

    monkeypatch.setattr(cache_file_server, "GROWING_FIND_SECONDS", 0.1)
    server, base = serve(tmp_path)
    try:
        assert get(base + "/growing/" + "0" * 64)[0] == 404
    finally:
        server.shutdown()
