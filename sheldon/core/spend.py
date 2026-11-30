"""Local ledger of what each provider call cost, for a key that others also spend.

A shared gateway key reports only its total, and only once the total passes its
cap. Every billed call appends one row here, so this machine's share of the key
stays known. A cached replay is not billed and writes no row.

The key itself is never written: a row names it by `key_fingerprint`, the first
12 hex digits of its SHA-256.
"""

from __future__ import annotations

import hashlib
import json
import os
import threading
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from sheldon.core.io import REPO_ROOT, append_jsonl, read_jsonl
from sheldon.core.types import Usage

_lock = threading.Lock()


def ledger_path() -> Path:
    return Path(os.environ.get("SHELDON_SPEND_LEDGER", REPO_ROOT / ".spend" / "ledger.jsonl"))


def key_fingerprint(api_key: str | None) -> str:
    if not api_key:
        return "none"
    return hashlib.sha256(api_key.encode()).hexdigest()[:12]


def endpoint_host(base_url: Any) -> str:
    """The host a client sends to, or `default` when the client has none set."""
    return urlparse(str(base_url or "")).netloc or "default"


def record_spend(
    *, model: str, usage: Usage, tag: str, api_key: str | None, base_url: Any,
    task_id: str | None = None, source: str = "call", account: str | None = None,
) -> None:
    """Append one billed call to the ledger. Never raises: a ledger that cannot
    be written must not end the run that paid for the call. `account` names a
    login that has no API key (a Claude subscription) in place of the key's
    fingerprint."""
    row = {
        "time_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "key_fingerprint": account or key_fingerprint(api_key),
        "endpoint": endpoint_host(base_url),
        "model": model,
        "tag": tag,
        "task_id": task_id,
        "source": source,
        **usage.to_dict(),
    }
    try:
        with _lock:
            append_jsonl(ledger_path(), row)
    except OSError:
        pass


def summarize_spend(path: Path | None = None, since: str | None = None) -> dict[str, Any]:
    """Totals of the ledger by key, by key and day, and by key and model.
    `since` is an ISO date (UTC); rows before it are left out."""
    path = path or ledger_path()
    by_key: dict[str, float] = defaultdict(float)
    by_day: dict[tuple[str, str], float] = defaultdict(float)
    by_model: dict[tuple[str, str], float] = defaultdict(float)
    calls: dict[str, int] = defaultdict(int)
    if path.exists():
        for row in read_jsonl(path):
            if since and row.get("time_utc", "") < since:
                continue
            key = f"{row.get('key_fingerprint')}@{row.get('endpoint')}"
            cost = float(row.get("cost_usd") or 0)
            by_key[key] += cost
            by_day[(key, row.get("time_utc", "")[:10])] += cost
            by_model[(key, row.get("model") or "?")] += cost
            calls[key] += int(row.get("calls") or 0)
    return {"by_key": dict(by_key), "by_day": dict(by_day), "by_model": dict(by_model),
            "calls": dict(calls)}


def import_run_spend(run_dir: Path, api_key: str | None, base_url: Any) -> int:
    """Ledger rows for a run that finished before the ledger existed: each billed
    model call in its traces and each judge call in its scores, charged to
    `api_key`. A run already in the ledger is skipped. Returns the rows written."""
    source = f"import:{run_dir.name}"
    path = ledger_path()
    if path.exists() and any(r.get("source") == source for r in read_jsonl(path)):
        return 0
    when = datetime.fromtimestamp(run_dir.stat().st_mtime, UTC).isoformat(timespec="seconds")
    rows: list[dict[str, Any]] = []

    def add(model: str, usage: dict[str, Any], tag: str, task_id: str | None) -> None:
        rows.append({"time_utc": when, "key_fingerprint": key_fingerprint(api_key),
                     "endpoint": endpoint_host(base_url), "model": model, "tag": tag,
                     "task_id": task_id, "source": source, **Usage(**usage).to_dict()})

    for trace in sorted((run_dir / "traces").glob("*.jsonl")):
        for event in read_jsonl(trace):
            if event.get("kind") == "llm" and not event.get("cached"):
                add(event.get("model", ""), event.get("usage") or {}, event.get("tag", ""), trace.stem)
    scores = run_dir / "scores.jsonl"
    if scores.exists():
        config_path = run_dir / "config.json"
        config = json.loads(config_path.read_text(encoding="utf-8")).get("config", {}) if config_path.exists() else {}
        judge_model = ((config.get("params") or {}).get("benchmark_opts") or {}).get("judge_model") or "judge"
        for row in read_jsonl(scores):
            usage = (row.get("detail") or {}).get("judge_usage")
            if usage:
                add(judge_model, usage, "judge", row.get("task_id"))
    with _lock:
        for row in rows:
            append_jsonl(path, row)
    return len(rows)
