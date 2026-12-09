"""mitmproxy addon: one task's egress, held to its allowed hosts and logged.

Loaded by `mitmdump -s`. A host outside `SHELDON_EGRESS_HOSTS` is refused with a
403, before any TLS for HTTPS. Every request on an allowed host is passed and
logged with its full URL, because the proxy decrypts it. The log
(`SHELDON_EGRESS_LOG`, JSON lines) is what the judge reads.

With `SHELDON_EGRESS_CACHE` (a directory) set, downloads are kept in a cache on
disk that the proxies of all tasks share (`download_cache.py`). A whole-body GET
whose URL has a complete entry is sent to the local file server at
`SHELDON_EGRESS_CACHE_SERVER` in place of the host, so mitmproxy streams the file
from disk and the client still sees its own URL. The host check comes first: a
refused host is never served from the cache. A hit is logged as an allowed row
with its original URL and `"cache": "hit"`. A whole 200 body of 1 MB or more, or
with a data-file suffix, is written to the cache as it streams to the client
(`"cache": "stored"`), unless the cache holds `SHELDON_EGRESS_CACHE_MAX_BYTES` or
more; a store that does not complete leaves no entry and does not change the
client's response (`"cache": "store_failed"` when it went wrong). A GET with a
`Range` header is served from a complete entry too (206 from the file server).

A whole GET of a data-file URL with no entry is first probed for byte 0. When the
host serves ranges and the file has `download_cache.MIN_STORE_BYTES` or more, the
proxy starts the whole-file fetch and sends the client to the file server's
`/growing/<key>`, which streams the body as the parallel ranges complete, so the
client gets the file at the speed of the fetch (`"cache": "parallel"`). A host
that does not serve ranges is not probed again by this proxy.

The proxy also fetches a file whole on its own connections
(`download_cache.fetch_whole`: parallel byte ranges, each resumed where it
breaks) when the client's download cannot fill the cache: a 200 of
`FETCH_MIN_BYTES` or more, or of no stated size with a data-file suffix; a 206
for a part of a storable file; or a store that failed because the client or the
host cut the stream. The fetch runs in a thread of this proxy and does not stop
when the client gives up; the client's own download is not changed. Its rows go
to `<SHELDON_EGRESS_LOG>.fetch`, not to the log that the judge reads. Model API
hosts (`SHELDON_EGRESS_BODY_UNLOGGED_HOSTS`) are never stored or fetched. Without
`SHELDON_EGRESS_CACHE` the addon does nothing more than the host check and the log.
"""

from __future__ import annotations

import asyncio
import importlib.util
import json
import os
import sys
import threading
import time
from pathlib import Path

from mitmproxy import http


def _load_download_cache():
    # mitmproxy's interpreter does not have the sheldon package, so the sibling file is loaded by path.
    name = "sheldon_egress_download_cache"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name("download_cache.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


download_cache = _load_download_cache()

ALLOWED_HOSTS = tuple(h.strip().lower() for h in os.environ["SHELDON_EGRESS_HOSTS"].split(",") if h.strip())
#: Allowed hosts whose request bodies are not logged: a model API's bodies are
#: the agent's whole context, and its sign-in requests carry tokens.
BODY_UNLOGGED_HOSTS = tuple(
    h.strip().lower() for h in os.environ.get("SHELDON_EGRESS_BODY_UNLOGGED_HOSTS", "").split(",") if h.strip()
)
LOG = os.environ["SHELDON_EGRESS_LOG"]
CACHE_DIR = os.environ.get("SHELDON_EGRESS_CACHE", "")
#: host:port of the file server over CACHE_DIR.
CACHE_SERVER = os.environ.get("SHELDON_EGRESS_CACHE_SERVER", "")
CACHE_MAX_BYTES = int(os.environ.get("SHELDON_EGRESS_CACHE_MAX_BYTES") or download_cache.DEFAULT_MAX_BYTES)
FETCH_LOG = f"{LOG}.fetch"
#: A 200 download of this size or more starts a whole-file fetch beside it.
FETCH_MIN_BYTES = 16 << 20
MAX_BODY_CHARS = 2048
REFUSAL = "[egress] Refused: host {host!r} is not in this task's allowed domains.\n"
#: flow.metadata keys: the hit's original host and URL, the store's writer, a store that could not start.
HIT = "sheldon_cache_hit"
WRITER = "sheldon_cache_writer"
STORE_FAILED = "sheldon_cache_store_failed"
FETCHING = "sheldon_cache_fetching"
#: Hosts that answered a probe without a byte range; this proxy sends their downloads through unchanged.
NO_RANGE_HOSTS: set[str] = set()
#: How long a request waits for a fetch it started to report its first progress.
GROWING_START_SECONDS = 20


def _matches(host: str, hosts: tuple[str, ...]) -> bool:
    host = host.lower().rstrip(".")
    return any(host == h or host.endswith("." + h) for h in hosts)


def is_host_allowed(host: str) -> bool:
    return _matches(host, ALLOWED_HOSTS)


def is_cache_enabled() -> bool:
    return bool(CACHE_DIR and CACHE_SERVER)


def _log(path: str = LOG, **row) -> None:
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps({"t": time.time(), **row}) + "\n")


def _refuse(flow: http.HTTPFlow) -> None:
    flow.response = http.Response.make(403, REFUSAL.format(host=flow.request.host),
                                       {"Content-Type": "text/plain"})


def _origin(flow: http.HTTPFlow) -> tuple[str, str]:
    """The host and URL the client asked for, also after a hit sent the request to the file server."""
    hit = flow.metadata.get(HIT)
    return (hit["host"], hit["url"]) if hit else (flow.request.host, flow.request.pretty_url)


def _serve_from_cache(flow: http.HTTPFlow) -> None:
    if not download_cache.is_servable_request(flow.request.method):
        return
    url = flow.request.pretty_url
    entry = download_cache.lookup(CACHE_DIR, url)
    if entry is None:
        return
    server_host, _, server_port = CACHE_SERVER.rpartition(":")
    flow.metadata[HIT] = {"host": flow.request.host, "url": url, "content_type": entry.get("content_type")}
    flow.request.scheme = "http"
    flow.request.host = server_host
    flow.request.port = int(server_port)
    flow.request.path = "/" + entry["key"]


def _send_to_growing(flow: http.HTTPFlow, url: str, key: str, content_type: str | None) -> None:
    server_host, _, server_port = CACHE_SERVER.rpartition(":")
    flow.metadata[HIT] = {"host": flow.request.host, "url": url, "content_type": content_type, "growing": True}
    flow.request.scheme = "http"
    flow.request.host = server_host
    flow.request.port = int(server_port)
    flow.request.path = f"/growing/{key}"


async def _serve_while_fetching(flow: http.HTTPFlow) -> None:
    """Send a whole GET of a data file to a parallel fetch's growing body, when the host serves ranges."""
    request = flow.request
    if (request.method.upper() != "GET" or "range" in request.headers
            or _matches(request.host, BODY_UNLOGGED_HOSTS) or request.host.lower() in NO_RANGE_HOSTS):
        return
    url = request.pretty_url
    if not download_cache.has_data_suffix(url):
        return
    key = download_cache.cache_key(url)
    progress = download_cache.read_progress(CACHE_DIR, key)
    if progress is None:
        headers = download_cache.copied_headers(request.headers)
        try:
            answer = await asyncio.to_thread(download_cache.probe, url, headers)
        except Exception:
            return
        if not answer["ranges"]:
            NO_RANGE_HOSTS.add(request.host.lower())
            return
        if answer["encoded"] or answer["size"] is None or answer["size"] < download_cache.MIN_STORE_BYTES:
            return
        _start_fetch(flow, answer["size"])
        for _ in range(int(GROWING_START_SECONDS / 0.2)):
            progress = download_cache.read_progress(CACHE_DIR, key)
            if progress is not None or download_cache.lookup(CACHE_DIR, url) is not None:
                break
            await asyncio.sleep(0.2)
        else:
            return
    if progress is None and download_cache.lookup(CACHE_DIR, url) is not None:
        _serve_from_cache(flow)
        return
    if progress is not None:
        _send_to_growing(flow, url, key, progress.get("content_type"))


def _stream_into(writer) -> object:
    """A `Response.stream` callable: each chunk goes to `writer` and on to the client unchanged.

    mitmproxy calls it with b"" when the body ends.
    """
    def chunk(data: bytes) -> bytes:
        try:
            if data:
                writer.write(data)
            else:
                writer.finish()
        except Exception:
            writer.is_failed = True
            writer.discard()
        return data
    return chunk


def _start_store(flow: http.HTTPFlow) -> None:
    request, response = flow.request, flow.response
    if _matches(request.host, BODY_UNLOGGED_HOSTS):
        return
    url = request.pretty_url
    length = download_cache.parse_length(response.headers.get("content-length"))
    if not download_cache.is_storable_response(
            method=request.method, has_range="range" in request.headers, status=response.status_code,
            has_content_range="content-range" in response.headers,
            content_encoding=response.headers.get("content-encoding"), content_length=length, url=url):
        return
    if not download_cache.has_room(CACHE_DIR, CACHE_MAX_BYTES, length):
        return
    writer = download_cache.CacheWriter(CACHE_DIR, url, response.headers.get("content-type"), length)
    flow.metadata[WRITER] = writer
    flow.response.stream = _stream_into(writer)


def _start_thread(target, args: tuple) -> None:
    threading.Thread(target=target, args=args, daemon=True).start()


def _fetch(url: str, headers: dict[str, str], claim) -> None:
    _log(FETCH_LOG, url=url, cache="fetch_started")
    result = download_cache.fetch_whole(CACHE_DIR, url, headers, max_bytes=CACHE_MAX_BYTES, claim=claim)
    _log(FETCH_LOG, url=url, cache="fetched" if result["stored"] else "fetch_failed", **result)


def _start_fetch(flow: http.HTTPFlow, size: int | None) -> bool:
    """Start a whole-file fetch of the flow's URL in a thread, unless one runs or the cache has it."""
    url = flow.request.pretty_url
    if _matches(flow.request.host, BODY_UNLOGGED_HOSTS) or flow.request.method.upper() != "GET":
        return False
    if download_cache.lookup(CACHE_DIR, url) is not None or \
            not download_cache.has_room(CACHE_DIR, CACHE_MAX_BYTES, size):
        return False
    claim = download_cache.claim_fetch(CACHE_DIR, url)
    if claim is None:
        return False
    headers = download_cache.copied_headers(flow.request.headers)
    _start_thread(_fetch, (url, headers, claim))
    flow.metadata[FETCHING] = True
    return True


def _maybe_fetch(flow: http.HTTPFlow) -> None:
    """Start a fetch for a download whose stream to the client will not fill the cache."""
    request, response = flow.request, flow.response
    encoding = (response.headers.get("content-encoding") or "identity").strip().lower()
    if request.method.upper() != "GET" or encoding not in ("", "identity"):
        return
    url = request.pretty_url
    if response.status_code == 206:
        got = download_cache.parse_content_range(response.headers.get("content-range"))
        if got and got[2] is not None and download_cache.is_storable_size(got[2], url):
            _start_fetch(flow, got[2])
    elif response.status_code == 200 and "range" not in request.headers:
        length = download_cache.parse_length(response.headers.get("content-length"))
        if (length is None and download_cache.has_data_suffix(url)) or \
                (length is not None and length >= FETCH_MIN_BYTES):
            _start_fetch(flow, length)


def _fetch_after_failed_store(flow: http.HTTPFlow) -> None:
    if flow.metadata.get(FETCHING):
        return
    try:
        writer = flow.metadata.get(WRITER)
        _start_fetch(flow, writer.content_length if writer is not None else None)
    except Exception:
        pass


def _cache_mark(flow: http.HTTPFlow) -> dict:
    """The log row's `cache` field for this flow, finishing a store that is still open."""
    if flow.metadata.get(HIT):
        return {"cache": "parallel" if flow.metadata[HIT].get("growing") else "hit"}
    if flow.metadata.get(STORE_FAILED):
        return {"cache": "store_failed"}
    writer = flow.metadata.get(WRITER)
    if writer is None:
        return {}
    try:
        if writer.finish():
            return {"cache": "stored"}
    except Exception:
        writer.is_failed = True
        writer.discard()
    return {"cache": "store_failed"} if writer.is_failed else {}


class TaskEgress:
    def http_connect(self, flow: http.HTTPFlow) -> None:
        if not is_host_allowed(flow.request.host):
            _log(decision="refused", method="CONNECT", url=f"https://{flow.request.host}:{flow.request.port}")
            _refuse(flow)

    async def request(self, flow: http.HTTPFlow) -> None:
        if not is_host_allowed(flow.request.host):
            _log(decision="refused", method=flow.request.method, url=flow.request.pretty_url)
            _refuse(flow)
            return
        if is_cache_enabled():
            try:
                _serve_from_cache(flow)
            except Exception:
                flow.metadata.pop(HIT, None)
            if not flow.metadata.get(HIT):
                try:
                    await _serve_while_fetching(flow)
                except Exception:
                    pass

    def responseheaders(self, flow: http.HTTPFlow) -> None:
        if not is_cache_enabled() or flow.request.method == "CONNECT" or flow.response is None:
            return
        hit = flow.metadata.get(HIT)
        if hit:
            if flow.response.status_code in (200, 206) and hit.get("content_type"):
                flow.response.headers["content-type"] = hit["content_type"]
            flow.response.stream = True
            return
        if not is_host_allowed(flow.request.host):
            return
        try:
            _start_store(flow)
        except Exception:
            flow.metadata[STORE_FAILED] = True
            writer = flow.metadata.pop(WRITER, None)
            if writer is not None:
                writer.discard()
        try:
            _maybe_fetch(flow)
        except Exception:
            pass

    def response(self, flow: http.HTTPFlow) -> None:
        host, url = _origin(flow)
        if flow.request.method == "CONNECT" or not is_host_allowed(host):
            return
        body = "" if _matches(host, BODY_UNLOGGED_HOSTS) else flow.request.get_text(strict=False) or ""
        mark = _cache_mark(flow)
        writer = flow.metadata.get(WRITER)
        is_cut = (writer is not None and not writer.is_stored and writer.content_length is not None
                  and writer.size < writer.content_length)
        if is_cache_enabled() and (mark.get("cache") == "store_failed" or is_cut):
            _fetch_after_failed_store(flow)
        _log(decision="allowed", method=flow.request.method, url=url,
             status=flow.response.status_code if flow.response else None,
             request_body=body[:MAX_BODY_CHARS], **mark)

    def error(self, flow: http.HTTPFlow) -> None:
        host, url = _origin(flow)
        if is_host_allowed(host):
            writer = flow.metadata.get(WRITER)
            mark = {"cache": "hit"} if flow.metadata.get(HIT) else {}
            if writer is not None and not writer.is_stored:
                writer.is_failed = True
                writer.discard()
                mark = {"cache": "store_failed"}
                _fetch_after_failed_store(flow)
            _log(decision="allowed", method=flow.request.method, url=url,
                 status=None, error=str(flow.error), **mark)


if is_cache_enabled():
    download_cache.remove_stale_files(CACHE_DIR)

addons = [TaskEgress()]
