"""mitmproxy addon: one task's egress, held to its allowed hosts and logged.

Loaded by `mitmdump -s`. A host outside `SHELDON_EGRESS_HOSTS` is refused with a
403, before any TLS for HTTPS. Every request on an allowed host is passed and
logged with its full URL, because the proxy decrypts it. The log
(`SHELDON_EGRESS_LOG`, JSON lines) is what the judge reads.
"""

from __future__ import annotations

import json
import os
import time

from mitmproxy import http

ALLOWED_HOSTS = tuple(h.strip().lower() for h in os.environ["SHELDON_EGRESS_HOSTS"].split(",") if h.strip())
#: Allowed hosts whose request bodies are not logged: a model API's bodies are
#: the agent's whole context, and its sign-in requests carry tokens.
BODY_UNLOGGED_HOSTS = tuple(
    h.strip().lower() for h in os.environ.get("SHELDON_EGRESS_BODY_UNLOGGED_HOSTS", "").split(",") if h.strip()
)
LOG = os.environ["SHELDON_EGRESS_LOG"]
MAX_BODY_CHARS = 2048
REFUSAL = "[egress] Refused: host {host!r} is not in this task's allowed domains.\n"


def _matches(host: str, hosts: tuple[str, ...]) -> bool:
    host = host.lower().rstrip(".")
    return any(host == h or host.endswith("." + h) for h in hosts)


def is_host_allowed(host: str) -> bool:
    return _matches(host, ALLOWED_HOSTS)


def _log(**row) -> None:
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({"t": time.time(), **row}) + "\n")


def _refuse(flow: http.HTTPFlow) -> None:
    flow.response = http.Response.make(403, REFUSAL.format(host=flow.request.host),
                                       {"Content-Type": "text/plain"})


class TaskEgress:
    def http_connect(self, flow: http.HTTPFlow) -> None:
        if not is_host_allowed(flow.request.host):
            _log(decision="refused", method="CONNECT", url=f"https://{flow.request.host}:{flow.request.port}")
            _refuse(flow)

    def request(self, flow: http.HTTPFlow) -> None:
        if not is_host_allowed(flow.request.host):
            _log(decision="refused", method=flow.request.method, url=flow.request.pretty_url)
            _refuse(flow)

    def response(self, flow: http.HTTPFlow) -> None:
        if flow.request.method == "CONNECT" or not is_host_allowed(flow.request.host):
            return
        body = "" if _matches(flow.request.host, BODY_UNLOGGED_HOSTS) else flow.request.get_text(strict=False) or ""
        _log(decision="allowed", method=flow.request.method, url=flow.request.pretty_url,
             status=flow.response.status_code if flow.response else None,
             request_body=body[:MAX_BODY_CHARS])

    def error(self, flow: http.HTTPFlow) -> None:
        if is_host_allowed(flow.request.host):
            _log(decision="allowed", method=flow.request.method, url=flow.request.pretty_url,
                 status=None, error=str(flow.error))


addons = [TaskEgress()]
