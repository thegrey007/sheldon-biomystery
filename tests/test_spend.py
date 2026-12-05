"""The spend ledger records each billed call once, and never the key itself."""

from __future__ import annotations

import asyncio
import json
from types import SimpleNamespace

from sheldon.core import spend
from sheldon.core.cache import DiskCache
from sheldon.core.llm import LLM, FakeLLM, LLMResult
from sheldon.core.types import Usage

API_KEY = "sk-test-not-a-real-key"


class StubBackend:
    name = "stub"
    supports_server_tools = False

    def __init__(self) -> None:
        self.client = SimpleNamespace(api_key=API_KEY, base_url="https://gateway.test/v1/")

    async def call(self, req, schema):
        return LLMResult(text="ok", model=req["model"],
                         usage=Usage(calls=1, input_tokens=100, output_tokens=10, cost_usd=0.25))


def stub_llm(cache: DiskCache) -> LLM:
    llm = LLM("gpt-test", cache=cache, provider="openai")
    llm._backend_impl = StubBackend()
    return llm


def ledger_rows(path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def test_billed_call_writes_one_row_without_the_key(tmp_path, monkeypatch):
    ledger = tmp_path / "ledger.jsonl"
    monkeypatch.setenv("SHELDON_SPEND_LEDGER", str(ledger))
    asyncio.run(stub_llm(DiskCache(tmp_path / "llm.db", enabled=False)).complete("hi", tag="plan"))
    rows = ledger_rows(ledger)
    assert len(rows) == 1
    assert rows[0]["cost_usd"] == 0.25 and rows[0]["tag"] == "plan" and rows[0]["endpoint"] == "gateway.test"
    assert rows[0]["key_fingerprint"] == spend.key_fingerprint(API_KEY)
    assert API_KEY not in ledger.read_text(encoding="utf-8")


def test_cached_replay_writes_no_row(tmp_path, monkeypatch):
    ledger = tmp_path / "ledger.jsonl"
    monkeypatch.setenv("SHELDON_SPEND_LEDGER", str(ledger))
    llm = stub_llm(DiskCache(tmp_path / "llm.db"))
    asyncio.run(llm.complete("hi"))
    asyncio.run(llm.complete("hi"))
    assert len(ledger_rows(ledger)) == 1


def test_fake_llm_writes_no_row(tmp_path, monkeypatch):
    ledger = tmp_path / "ledger.jsonl"
    monkeypatch.setenv("SHELDON_SPEND_LEDGER", str(ledger))
    asyncio.run(FakeLLM().complete("hi"))
    assert ledger_rows(ledger) == []


def test_import_counts_billed_calls_and_judge_once(tmp_path, monkeypatch):
    ledger = tmp_path / "ledger.jsonl"
    monkeypatch.setenv("SHELDON_SPEND_LEDGER", str(ledger))
    run_dir = tmp_path / "run1"
    (run_dir / "traces").mkdir(parents=True)
    usage = {"calls": 1, "cost_usd": 1.5}
    events = [{"kind": "llm", "cached": False, "model": "m", "tag": "plan", "usage": usage},
              {"kind": "llm", "cached": True, "model": "m", "tag": "plan", "usage": usage},
              {"kind": "tool"}]
    (run_dir / "traces" / "t1.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events), encoding="utf-8")
    (run_dir / "scores.jsonl").write_text(
        json.dumps({"task_id": "t1", "detail": {"judge_usage": {"calls": 1, "cost_usd": 0.1}}}) + "\n",
        encoding="utf-8")
    (run_dir / "config.json").write_text(
        json.dumps({"config": {"params": {"benchmark_opts": {"judge_model": "judge-m"}}}}), encoding="utf-8")
    assert spend.import_run_spend(run_dir, API_KEY, "https://gateway.test/v1") == 2
    assert spend.import_run_spend(run_dir, API_KEY, "https://gateway.test/v1") == 0
    summary = spend.summarize_spend(ledger)
    key = f"{spend.key_fingerprint(API_KEY)}@gateway.test"
    assert round(summary["by_key"][key], 6) == 1.6
    assert summary["by_model"][(key, "judge-m")] == 0.1
