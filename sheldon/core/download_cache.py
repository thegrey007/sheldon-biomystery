"""A download cache on local disk, shared by the egress proxies of all tasks.

The rules here are plain functions on URLs, headers and files, with no
mitmproxy import, so that `egress_addon.py` (which runs in mitmproxy's own
interpreter and loads this file by path) and the tests use the same code.

An entry is two files in the cache directory: `<key>`, the body as the host sent
it, and `<key>.json`, its metadata (url, content_type, size, time). The key is
the sha256 of the full URL. The body is written to a temporary file with a
unique name and moved to `<key>` with `os.replace` only when it is complete; the
metadata is written last, the same way. A reader takes only an entry whose
metadata exists and whose body has the size the metadata gives, so two proxies
that fill one key at the same time cannot make a reader see a part of a file.

`fetch_whole` downloads one URL into the cache on its own connections, in
parallel byte ranges when the host allows them, and resumes a range that breaks.
It does not depend on a client: a client that gives up does not stop it. Its
progress file `<key>.progress` lets the file server stream the body to clients
while it arrives (`cache_file_server.py`, path `/growing/<key>`). A claim
file `<key>.fetch` lets one proxy of all those that share the directory fetch a
URL; a claim with no write for `CLAIM_STALE_SECONDS` is free again.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import threading
import time
import urllib.request
import uuid
from pathlib import Path
from urllib.parse import urlsplit

#: A body this large is stored whatever its URL.
MIN_STORE_BYTES = 1 << 20
DEFAULT_MAX_BYTES = 20 * 10**9
#: URL path endings of data files, which are stored at any size.
DATA_SUFFIXES = (
    ".gz", ".bz2", ".xz", ".zip", ".tar", ".fa", ".fasta", ".fna", ".faa", ".gtf", ".gff",
    ".gff3", ".vcf", ".bed", ".tsv", ".csv", ".txt", ".sdf", ".obo", ".h5", ".bam", ".bai",
    ".tbi", ".pdb", ".cif",
)
PART_SUFFIX = ".part"
CLAIM_SUFFIX = ".fetch"
PROGRESS_SUFFIX = ".progress"
#: A claim or a temporary file with no write for this long belongs to a proxy that has ended.
CLAIM_STALE_SECONDS = 600
PART_STALE_SECONDS = 3600
#: `fetch_whole`: the most parallel connections, and the bytes of one segment (taken in byte order).
FETCH_CONNECTIONS = 8
FETCH_SEGMENT_BYTES = 4 << 20
#: The least bytes of one segment when a file is cut into twice as many segments as connections.
FETCH_MIN_SEGMENT_BYTES = 256 << 10
FETCH_READ_TIMEOUT_SECONDS = 60
#: How many times one range starts again (from where it broke) before the fetch gives up.
FETCH_RETRIES = 8
CHUNK_BYTES = 1 << 20
#: Request headers that `fetch_whole` does not copy from the client's request.
_UNCOPIED_HEADERS = {"host", "range", "if-range", "accept-encoding", "connection", "keep-alive", "proxy-connection",
                     "proxy-authorization", "te", "trailer", "transfer-encoding", "upgrade", "content-length"}
_CONTENT_RANGE = re.compile(r"^\s*bytes\s+(\d+)-(\d+)/(\d+|\*)\s*$", re.I)


def cache_key(url: str) -> str:
    return hashlib.sha256(url.encode("utf-8")).hexdigest()


def has_data_suffix(url: str) -> bool:
    return urlsplit(url).path.lower().endswith(DATA_SUFFIXES)


def parse_length(value: str | None) -> int | None:
    """A Content-Length header as a count of bytes, or None when absent or not a number."""
    try:
        length = int(str(value).strip()) if value is not None else None
    except ValueError:
        return None
    return length if length is not None and length >= 0 else None


def is_servable_request(method: str) -> bool:
    """Whether a request can be answered from the cache: a GET, whole or of a byte range."""
    return method.upper() == "GET"


def is_storable_request(method: str, has_range: bool) -> bool:
    """Whether a response streamed to the client can be written to the cache as it passes: a whole-body GET."""
    return method.upper() == "GET" and not has_range


def parse_content_range(value: str | None) -> tuple[int, int, int | None] | None:
    """A Content-Range header as (first byte, last byte, whole size or None), or None when it is not one."""
    match = _CONTENT_RANGE.match(str(value or ""))
    if not match:
        return None
    total = None if match.group(3) == "*" else int(match.group(3))
    return int(match.group(1)), int(match.group(2)), total


def is_storable_response(
    *, method: str, has_range: bool, status: int, has_content_range: bool,
    content_encoding: str | None, content_length: int | None, url: str,
) -> bool:
    """Whether a response can start a store, from its headers.

    A body with no Content-Length can start one; `is_storable_size` decides at
    its end. An encoded body is not stored, because the cache serves it with no
    Content-Encoding.
    """
    if not is_storable_request(method, has_range) or status != 200 or has_content_range:
        return False
    if (content_encoding or "identity").strip().lower() not in ("", "identity"):
        return False
    return content_length is None or is_storable_size(content_length, url)


def is_storable_size(size: int, url: str) -> bool:
    return size >= MIN_STORE_BYTES or has_data_suffix(url)


def cache_size_bytes(directory: str | Path) -> int:
    """The bytes of every file in the cache directory, temporary files included."""
    total = 0
    try:
        with os.scandir(directory) as entries:
            for entry in entries:
                try:
                    if entry.is_file(follow_symlinks=False):
                        total += entry.stat(follow_symlinks=False).st_size
                except OSError:
                    continue
    except OSError:
        return 0
    return total


def has_room(directory: str | Path, max_bytes: int, incoming_bytes: int | None) -> bool:
    """Whether a body of `incoming_bytes` (0 when not known) keeps the cache within `max_bytes`."""
    return cache_size_bytes(directory) + (incoming_bytes or 0) <= max_bytes


def lookup(directory: str | Path, url: str) -> dict | None:
    """The metadata of a complete entry for `url`, with its `key`; None when there is none."""
    key = cache_key(url)
    base = Path(directory)
    try:
        meta = json.loads((base / f"{key}.json").read_text(encoding="utf-8"))
        if meta.get("url") != url or (base / key).stat().st_size != int(meta["size"]):
            return None
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return {**meta, "key": key}


class CacheWriter:
    """One body on its way into the cache: `write` each chunk, then `finish` or `discard`.

    `write` never raises; a write that fails discards the temporary file and
    makes `finish` return False.
    """

    def __init__(self, directory: str | Path, url: str, content_type: str | None,
                 content_length: int | None) -> None:
        self.directory = Path(directory)
        self.url = url
        self.key = cache_key(url)
        self.content_type = content_type
        self.content_length = content_length
        self.size = 0
        self.is_failed = False
        self.is_done = False
        self.is_stored = False
        self._path = part_path(self.directory, url)
        self._file = open(self._path, "wb")

    def write(self, chunk: bytes) -> None:
        if self.is_failed or self.is_done or not chunk:
            return
        try:
            self._file.write(chunk)
            self.size += len(chunk)
        except OSError:
            self.discard()
            self.is_failed = True

    def finish(self) -> bool:
        """Make the entry when the body is complete and storable; True when it was made.

        A body is complete when its size matches Content-Length, if that header was sent.
        Calls after the first return the first answer.
        """
        if self.is_done or self.is_failed:
            return self.is_stored
        self.is_done = True
        try:
            self._file.close()
            if (self.content_length is not None and self.size != self.content_length) or \
                    not is_storable_size(self.size, self.url):
                self._remove_part()
                return False
            commit_entry(self.directory, self.url, self._path, self.content_type, self.size)
            self.is_stored = True
            return True
        except OSError:
            self.is_failed = True
            self._remove_part()
            return False

    def discard(self) -> None:
        self.is_done = True
        try:
            self._file.close()
        except OSError:
            pass
        self._remove_part()

    def _remove_part(self) -> None:
        try:
            self._path.unlink()
        except OSError:
            pass


def part_path(directory: str | Path, url: str) -> Path:
    """A new temporary file name for a body of `url`."""
    return Path(directory) / f"{cache_key(url)}.{uuid.uuid4().hex}{PART_SUFFIX}"


def commit_entry(directory: str | Path, url: str, part: Path, content_type: str | None, size: int) -> None:
    """Move a complete body from `part` to its entry and write the metadata last. Raises OSError."""
    base, key = Path(directory), cache_key(url)
    os.replace(part, base / key)
    meta = {"url": url, "content_type": content_type, "size": size, "time": time.time()}
    meta_part = base / f"{key}.{uuid.uuid4().hex}.json{PART_SUFFIX}"
    meta_part.write_text(json.dumps(meta), encoding="utf-8")
    os.replace(meta_part, base / f"{key}.json")


def claim_fetch(directory: str | Path, url: str) -> Path | None:
    """The claim file for fetching `url`, made now; None when another live fetch holds it."""
    claim = Path(directory) / f"{cache_key(url)}{CLAIM_SUFFIX}"
    for _attempt in range(2):
        try:
            fd = os.open(claim, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f"{os.getpid()} {time.time()}".encode())
            os.close(fd)
            return claim
        except FileExistsError:
            try:
                if time.time() - claim.stat().st_mtime < CLAIM_STALE_SECONDS:
                    return None
                claim.unlink()
            except OSError:
                return None
        except OSError:
            return None
    return None


def remove_stale_files(directory: str | Path) -> int:
    """Remove temporary files and claims that no live proxy writes; returns how many. Entries are never removed."""
    removed, now = 0, time.time()
    try:
        with os.scandir(directory) as entries:
            for entry in entries:
                limit = (PART_STALE_SECONDS if entry.name.endswith(PART_SUFFIX)
                         else CLAIM_STALE_SECONDS if entry.name.endswith((CLAIM_SUFFIX, PROGRESS_SUFFIX)) else None)
                try:
                    if limit and now - entry.stat(follow_symlinks=False).st_mtime > limit:
                        os.unlink(entry.path)
                        removed += 1
                except OSError:
                    continue
    except OSError:
        return removed
    return removed


def copied_headers(headers) -> dict[str, str]:
    """The client's request headers that a fetch of the same URL sends, with an identity encoding."""
    out = {k: v for k, v in headers.items() if k.lower() not in _UNCOPIED_HEADERS}
    out["Accept-Encoding"] = "identity"
    return out


def _open(opener, url: str, headers: dict[str, str], first: int | None = None, last: int | None = None):
    request = urllib.request.Request(url, headers=dict(headers))
    if first is not None:
        request.add_header("Range", f"bytes={first}-" + ("" if last is None else str(last)))
    return opener.open(request, timeout=FETCH_READ_TIMEOUT_SECONDS)


class _Progress:
    """What one fetch has written: the claim file kept fresh, and the length of the body that is complete
    from byte 0 (`<key>.progress`, read by the file server to stream the body to a client while it arrives)."""

    def __init__(self, directory: str | Path, url: str, claim: Path | None) -> None:
        self.claim = claim
        self.touched = time.time()
        self.path = Path(directory) / f"{cache_key(url)}{PROGRESS_SUFFIX}"
        self.lock = threading.Lock()
        self.done: set[int] = set()
        self.prefix = 0
        self.meta: dict = {}

    def wrote(self) -> None:
        now = time.time()
        if now - self.touched > 30:
            self.touched = now
            for path in (self.claim, self.path if self.meta else None):
                if path is not None:
                    try:
                        os.utime(path)
                    except OSError:
                        pass

    def start(self, part: Path, total: int, content_type: str | None, segments: list[tuple[int, int]]) -> None:
        self.meta = {"part": part.name, "total": total, "content_type": content_type}
        self.segments = segments
        self._write()

    def segment_done(self, index: int) -> None:
        with self.lock:
            self.done.add(index)
            grew = False
            while self.prefix_index() in self.done:
                self.prefix = self.segments[self.prefix_index()][1] + 1
                grew = True
            if grew:
                self._write()

    def prefix_index(self) -> int:
        return next((i for i, (a, _b) in enumerate(self.segments) if a >= self.prefix), len(self.segments))

    def _write(self) -> None:
        if not self.meta:
            return
        try:
            tmp = self.path.with_name(f"{self.path.name}.{uuid.uuid4().hex}{PART_SUFFIX}")
            tmp.write_text(json.dumps({**self.meta, "prefix": self.prefix}), encoding="utf-8")
            os.replace(tmp, self.path)
        except OSError:
            pass

    def remove(self) -> None:
        try:
            self.path.unlink()
        except OSError:
            pass


def read_progress(directory: str | Path, key: str) -> dict | None:
    """The progress of a running fetch of the entry `key` ({"part", "total", "content_type", "prefix"}),
    or None when no fetch runs or its file has had no write for `CLAIM_STALE_SECONDS`."""
    path = Path(directory) / f"{key}{PROGRESS_SUFFIX}"
    try:
        if time.time() - path.stat().st_mtime > CLAIM_STALE_SECONDS:
            return None
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def probe(url: str, headers: dict[str, str], opener=None, timeout_seconds: float = 15) -> dict:
    """Ask the host for byte 0 of `url`: {"ranges": whether it serves byte ranges, "size": the whole size or
    None, "encoded": whether the body has a content encoding}. Raises OSError when the host does not answer."""
    opener = opener or urllib.request.build_opener(urllib.request.ProxyHandler({}))
    request = urllib.request.Request(url, headers={**headers, "Range": "bytes=0-0"})
    with opener.open(request, timeout=timeout_seconds) as response:
        got = parse_content_range(response.headers.get("content-range"))
        encoding = (response.headers.get("content-encoding") or "identity").strip().lower()
        ranges = response.status == 206 and got is not None and got[2] is not None
        size = got[2] if ranges else parse_length(response.headers.get("content-length"))
        return {"ranges": ranges, "size": size, "encoded": encoding not in ("", "identity")}


def _fetch_range(opener, url: str, headers: dict[str, str], part: Path, first: int, last: int,
                 progress: _Progress, retries: int) -> None:
    """Write bytes first..last of `url` into `part` at their offset, starting again where a break left off.
    Raises when the range cannot be completed."""
    done, failures = 0, 0
    while first + done <= last:
        try:
            with _open(opener, url, headers, first + done, last) as response, open(part, "r+b") as f:
                got = parse_content_range(response.headers.get("content-range"))
                if response.status != 206 or got is None or got[0] != first + done:
                    raise OSError(f"the host did not send the asked range (status {response.status})")
                f.seek(first + done)
                while first + done <= last:
                    chunk = response.read(min(CHUNK_BYTES, last - first - done + 1))
                    if not chunk:
                        break
                    f.write(chunk)
                    done += len(chunk)
                    progress.wrote()
            if first + done <= last:
                raise OSError("the range ended early")
        except Exception:
            failures += 1
            if failures > retries:
                raise
            time.sleep(min(30, 2 ** failures))


def _run_segments(queue: list, lock: threading.Lock, errors: list, opener, url, headers, part, progress,
                  retries) -> None:
    """Take the next segment from `queue` (in byte order) until it is empty or a segment failed."""
    while not errors:
        with lock:
            if not queue:
                return
            index, (first, last) = queue.pop(0)
        try:
            _fetch_range(opener, url, headers, part, first, last, progress, retries)
            progress.segment_done(index)
        except BaseException as e:  # noqa: BLE001 - the caller reports the first one
            errors.append(e)
            return


def _store_whole_answer(directory, url, response, part: Path, progress: _Progress, max_bytes: int,
                        result: dict) -> None:
    """Read a 200 answer to its end into `part` and make the entry when it is complete."""
    length = parse_length(response.headers.get("content-length"))
    if length is not None and not has_room(directory, max_bytes, length):
        result["reason"] = "cache full"
        return
    size = 0
    with open(part, "wb") as f:
        while chunk := response.read(CHUNK_BYTES):
            f.write(chunk)
            size += len(chunk)
            progress.wrote()
    result.update(connections=1, size=size)
    if (length is not None and size != length) or not is_storable_size(size, url):
        result["reason"] = "incomplete or too small"
    elif not has_room(directory, max_bytes, 0):
        result["reason"] = "cache full"
    else:
        commit_entry(directory, url, part, response.headers.get("content-type"), size)
        result["stored"] = True


def fetch_whole(directory: str | Path, url: str, headers: dict[str, str], *, max_bytes: int = DEFAULT_MAX_BYTES,
                connections: int = FETCH_CONNECTIONS, segment_bytes: int = FETCH_SEGMENT_BYTES,
                retries: int = FETCH_RETRIES, claim: Path | None = None, opener=None) -> dict:
    """Download `url` whole into the cache. Returns {"stored", "size", "connections", "seconds", "reason"}.

    A first request for byte 0 learns whether the host serves ranges and the whole size. With ranges the
    body is cut into segments of at most `segment_bytes` (smaller for a small file, so that every
    connection has work), which `connections` threads take in byte order, each
    resumed where it breaks; `<key>.progress` gives the length complete from byte 0 as the segments end,
    so a client can read the body while it arrives. A host that ignores the range sends the whole body
    in that first answer, which is read to its end. The entry is made only when every byte arrived and
    the cache stays within `max_bytes`. `claim` and the progress file are removed at the end. Never raises.
    """
    opener = opener or urllib.request.build_opener(urllib.request.ProxyHandler({}))
    started = time.time()
    result = {"stored": False, "size": None, "connections": 0, "seconds": 0.0, "reason": ""}
    part = part_path(directory, url)
    progress = _Progress(directory, url, claim)
    try:
        if lookup(directory, url) is not None:
            result["reason"] = "already stored"
            return result
        with _open(opener, url, headers, 0, 0) as first:
            encoding = (first.headers.get("content-encoding") or "identity").strip().lower()
            if encoding not in ("", "identity"):
                result["reason"] = f"encoded body ({encoding})"
                return result
            content_type = first.headers.get("content-type")
            got = parse_content_range(first.headers.get("content-range"))
            if first.status == 200:
                _store_whole_answer(directory, url, first, part, progress, max_bytes, result)
                return result
            if first.status != 206 or got is None or got[2] is None:
                result["reason"] = f"status {first.status} without a whole size"
                return result
            total = got[2]
        result["size"] = total
        if not is_storable_size(total, url) or not has_room(directory, max_bytes, total):
            result["reason"] = "too small or cache full"
            return result
        with open(part, "wb") as f:
            f.truncate(total)
        step = max(1, min(segment_bytes, max(FETCH_MIN_SEGMENT_BYTES, total // (2 * max(1, connections)))))
        segments = [(a, min(total, a + step) - 1) for a in range(0, total, step)]
        progress.start(part, total, content_type, segments)
        queue, lock, errors = list(enumerate(segments)), threading.Lock(), []
        workers = max(1, min(connections, len(segments)))
        result["connections"] = workers
        threads = [threading.Thread(target=_run_segments, daemon=True,
                                    args=(queue, lock, errors, opener, url, headers, part, progress, retries))
                   for _ in range(workers)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        if errors:
            result["reason"] = f"a range did not complete: {errors[0]}"[:300]
        elif part.stat().st_size != total:
            result["reason"] = "size mismatch"
        else:
            commit_entry(directory, url, part, content_type, total)
            result["stored"] = True
        return result
    except Exception as e:  # noqa: BLE001 - a fetch is best effort; its reason is logged
        result["reason"] = f"{type(e).__name__}: {e}"[:300]
        return result
    finally:
        result["seconds"] = round(time.time() - started, 1)
        progress.remove()
        if not result["stored"]:
            try:
                part.unlink()
            except OSError:
                pass
        if claim is not None:
            try:
                claim.unlink()
            except OSError:
                pass
