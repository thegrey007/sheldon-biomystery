"""The `rlm_tools` engine's ground rules, and the spend counter in the jail's
model proxy that stands in for a price the engine cannot ask RLM for."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace

import pytest

from sheldon.core import isolation
from sheldon.core.budget import Budget
from sheldon.core.llm import estimate_cost
from sheldon.core.netjail import Spend, _proxy_handler
from sheldon.engines import get
from sheldon.engines.rlm_tools import engine as rlm_tools

CHAT = {
    "model": "gpt-5.6-terra",
    "choices": [{"message": {"role": "assistant", "content": "hi"}}],
    "usage": {
        "prompt_tokens": 1000,
        "completion_tokens": 50,
        "prompt_tokens_details": {"cached_tokens": 400},
    },
}
ONE_CALL = (600 * 2.0 + 400 * 0.2 + 50 * 12) / 1_000_000  # gpt-5.6-terra at the proxy's prices


def test_spend_counts_a_completion_with_its_cached_tokens_apart():
    spend = Spend(estimate_cost)
    spend.add(json.dumps(CHAT).encode())
    u = spend.usage
    assert (u.calls, u.input_tokens, u.cache_read_tokens, u.output_tokens) == (1, 600, 400, 50)
    assert u.cost_usd == pytest.approx(ONE_CALL)


def test_spend_reads_the_responses_api_shape_and_ignores_what_is_not_a_completion():
    spend = Spend(estimate_cost)
    spend.add(
        json.dumps(
            {
                "model": "gpt-5.6-terra",
                "usage": {
                    "input_tokens": 200,
                    "output_tokens": 10,
                    "input_tokens_details": {"cached_tokens": 50},
                },
            }
        ).encode()
    )
    spend.add(b"data: not json")
    spend.add(b'{"data": []}')
    u = spend.usage
    assert (u.calls, u.input_tokens, u.cache_read_tokens, u.output_tokens) == (1, 150, 50, 10)


def test_spend_refuses_once_the_dollars_are_gone_and_counts_the_refusals():
    spend = Spend(estimate_cost, cap_usd=ONE_CALL * 1.5)
    assert spend.refusal() is None
    spend.add(json.dumps(CHAT).encode())
    assert spend.refusal() is None  # one call in, under the cap
    spend.add(json.dumps(CHAT).encode())
    assert "budget spent" in spend.refusal()
    assert spend.refusals == 1
    assert Spend(estimate_cost).refusal() is None  # no cap, never refused


@pytest.fixture
def endpoint():
    """A model endpoint on localhost that answers every POST with `CHAT`."""
    seen: list[str] = []

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):  # noqa: N802
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            seen.append(self.headers.get("Authorization") or "")
            body = json.dumps(CHAT).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    server = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}/v1", seen
    server.shutdown()


def _post(url: str, token: str):
    req = urllib.request.Request(
        url,
        data=b'{"model": "gpt-5.6-terra", "messages": []}',
        method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:  # noqa: S310 - localhost
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_the_proxy_counts_what_passes_and_answers_a_spent_budget_itself(endpoint):
    upstream, seen = endpoint
    spend = Spend(estimate_cost, cap_usd=ONE_CALL * 1.5)
    proxy = ThreadingHTTPServer(
        ("127.0.0.1", 0), _proxy_handler(upstream, "REAL-KEY", "CALL-TOKEN", spend)
    )
    threading.Thread(target=proxy.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{proxy.server_address[1]}/v1/chat/completions"
    try:
        assert _post(url, "CALL-TOKEN") == (200, CHAT)  # passed through unchanged
        assert _post(url, "CALL-TOKEN")[0] == 200
        status, body = _post(url, "CALL-TOKEN")
        assert status == 402 and body["error"]["type"] == "budget_spent"
    finally:
        proxy.shutdown()
    assert seen == ["Bearer REAL-KEY", "Bearer REAL-KEY"]  # the third never left
    assert spend.usage.calls == 2 and spend.usage.cost_usd == pytest.approx(2 * ONE_CALL)


def test_the_repl_is_given_each_tool_as_a_signature_and_none_of_the_providers_own():
    probes = SimpleNamespace(
        probes={
            "get_history": SimpleNamespace(
                description="One  section of\nthe history.",
                input_schema={
                    "properties": {"category": {}, "limit": {}},
                    "required": ["category"],
                },
            ),
            "web_search": SimpleNamespace(description="search", input_schema={}, server_side=True),
            "menu": SimpleNamespace(description="What there is.", input_schema=None),
        }
    )
    assert rlm_tools.tool_list(probes) == [
        {
            "name": "get_history",
            "description": "get_history(category, limit=None): One section of the history.",
        },
        {"name": "menu", "description": "menu(): What there is."},
    ]


def _ctx(sandbox):
    return SimpleNamespace(
        sandbox=sandbox,
        tools=None,
        budget=Budget(max_usd=5.0, max_calls=None),
        trace=SimpleNamespace(log=lambda *a, **k: None, path=None),
        llm=SimpleNamespace(model="gpt-5.6-terra"),
    )


@pytest.mark.parametrize("sandbox", [None, isolation.Sandbox.of()])
async def test_the_engine_runs_only_in_a_sandbox_under_the_network_jail(sandbox, monkeypatch):
    monkeypatch.setattr(rlm_tools, "environment_roots", lambda python: [])
    assert sandbox is None or sandbox.network  # a sandbox that still has the network
    with pytest.raises(RuntimeError, match="network jail"):
        await get("rlm_tools").run(_ctx(sandbox), "task")


def test_a_python_without_the_rlm_package_is_reported_before_anything_runs(tmp_path):
    assert "not found" in get("rlm_tools", rlm_python=str(tmp_path / "none")).check()[0]


def test_it_is_a_second_engine_and_the_first_is_untouched():
    assert get("rlm").name == "rlm" and get("rlm_tools").name == "rlm_tools"
    assert get("rlm").brings_own_tools and not get("rlm_tools").brings_own_tools


def test_the_worker_can_still_sleep_where_the_clock_is_faked(monkeypatch):
    import time

    from sheldon.engines.rlm_tools import worker

    def broken(seconds):
        raise OSError(22, "Invalid argument")

    monkeypatch.setattr(time, "sleep", broken)
    worker.steady_sleep()
    started = time.monotonic()
    time.sleep(0.05)  # the replacement: waits, and does not raise
    assert 0.04 <= time.monotonic() - started < 1.0
    real = time.sleep
    worker.steady_sleep()  # a sleep that works is left alone
    assert time.sleep is real


def test_rlms_own_log_is_kept_beside_the_trace_compressed(tmp_path):
    import gzip

    logs = tmp_path / "logs"
    logs.mkdir()
    (logs / "rlm_run.jsonl").write_text('{"iteration": 1}\n' * 1000)
    ctx = SimpleNamespace(trace=SimpleNamespace(path=tmp_path / "traces" / "task-1.jsonl"))
    (tmp_path / "traces").mkdir()
    get("rlm_tools")._keep_logs(ctx, logs, b"a warning", "direct")
    kept = tmp_path / "traces" / "task-1.rlm.direct"
    assert sorted(p.name for p in kept.iterdir()) == ["rlm_run.jsonl.gz", "stderr.txt"]
    assert gzip.open(kept / "rlm_run.jsonl.gz", "rt").read().count("iteration") == 1000
    assert (kept / "rlm_run.jsonl.gz").stat().st_size < 1000
