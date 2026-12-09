"""The file server over the download cache: a static server that also answers a single byte range.

Run as `python cache_file_server.py --bind HOST --directory DIR PORT` (standard library only). A GET
with `Range: bytes=a-b`, `bytes=a-` or `bytes=-n` gets 206 with Content-Range; a range past the end
gets 416; several ranges in one header are answered with the whole file (200), which HTTP allows.

`GET /growing/<key>` streams the body of a fetch that is still running (`download_cache.fetch_whole`):
200 with the whole size, then the bytes as `<key>.progress` reports them complete from byte 0, then the
rest from the entry when the fetch has made it. When the fetch ends without an entry, or no byte
arrives for `GROWING_STALL_SECONDS`, the connection is closed before the body is complete, as a broken
download is.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import time
from functools import partial
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

GROWING_STALL_SECONDS = 600
GROWING_POLL_SECONDS = 0.2
#: How long a request for a growing body waits for its fetch to report the first progress.
GROWING_FIND_SECONDS = 30
_KEY = re.compile(r"^/growing/([0-9a-f]{64})$")
_RANGE = re.compile(r"^\s*bytes\s*=\s*(\d*)\s*-\s*(\d*)\s*$", re.I)


def parse_range(value: str | None, size: int) -> tuple[int, int] | None | str:
    """(first, last) of a single range within `size`; None for no or several ranges; "unsatisfiable"."""
    match = _RANGE.match(value or "")
    if not match or (not match.group(1) and not match.group(2)):
        return None
    first, last = match.group(1), match.group(2)
    if not first:
        count = int(last)
        if count == 0:
            return "unsatisfiable"
        return max(0, size - count), size - 1
    a = int(first)
    b = min(int(last), size - 1) if last else size - 1
    if a >= size or b < a:
        return "unsatisfiable"
    return a, b


class RangeHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):  # noqa: A002 - the base class's name
        pass

    def do_GET(self):
        match = _KEY.match(self.path.split("?", 1)[0])
        if match:
            self.send_growing(match.group(1))
            return
        super().do_GET()

    def _entry_size(self, key: str) -> int | None:
        try:
            meta = json.loads(open(os.path.join(self.directory, f"{key}.json"), encoding="utf-8").read())
            size = int(meta["size"])
            return size if os.path.getsize(os.path.join(self.directory, key)) == size else None
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def _progress(self, key: str) -> dict | None:
        try:
            return json.loads(open(os.path.join(self.directory, f"{key}.progress"), encoding="utf-8").read())
        except (OSError, ValueError):
            return None

    def send_growing(self, key: str) -> None:
        waited, progress, size = 0.0, None, self._entry_size(key)
        while size is None and progress is None and waited < GROWING_FIND_SECONDS:
            progress = self._progress(key)
            size = self._entry_size(key)
            if size is None and progress is None:
                time.sleep(GROWING_POLL_SECONDS)
                waited += GROWING_POLL_SECONDS
        if size is None and progress is None:
            self.send_error(404, "No fetch of this entry runs")
            return
        total = size if size is not None else int(progress["total"])
        self.send_response(200)
        self.send_header("Content-Type", (progress or {}).get("content_type") or "application/octet-stream")
        self.send_header("Content-Length", str(total))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        sent, last_growth = 0, time.time()
        part = os.path.join(self.directory, progress["part"]) if progress else None
        while sent < total:
            if self._entry_size(key) == total:
                source, limit = os.path.join(self.directory, key), total
            else:
                progress = self._progress(key)
                if progress is None:
                    if self._entry_size(key) == total:
                        continue
                    self.close_connection = True
                    return
                source, limit = part, int(progress["prefix"])
            if limit > sent:
                try:
                    f = open(source, "rb")
                except OSError:
                    time.sleep(GROWING_POLL_SECONDS)  # the part was just moved to the entry
                    continue
                with f:
                    f.seek(sent)
                    while sent < limit:
                        chunk = f.read(min(1 << 20, limit - sent))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        sent += len(chunk)
                last_growth = time.time()
            elif time.time() - last_growth > GROWING_STALL_SECONDS:
                self.close_connection = True
                return
            else:
                time.sleep(GROWING_POLL_SECONDS)

    def send_head(self):
        self._range = None
        header = self.headers.get("Range")
        path = self.translate_path(self.path)
        if not header or os.path.isdir(path):
            return super().send_head()
        try:
            f = open(path, "rb")
        except OSError:
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return None
        size = os.fstat(f.fileno()).st_size
        asked = parse_range(header, size)
        if asked is None:
            f.close()
            return super().send_head()
        if asked == "unsatisfiable":
            f.close()
            self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
            self.send_header("Content-Range", f"bytes */{size}")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return None
        first, last = asked
        self._range = (first, last)
        self.send_response(HTTPStatus.PARTIAL_CONTENT)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {first}-{last}/{size}")
        self.send_header("Content-Length", str(last - first + 1))
        self.end_headers()
        f.seek(first)
        return f

    def copyfile(self, source, outputfile):
        if getattr(self, "_range", None) is None:
            return shutil.copyfileobj(source, outputfile)
        left = self._range[1] - self._range[0] + 1
        while left > 0:
            chunk = source.read(min(1 << 20, left))
            if not chunk:
                break
            outputfile.write(chunk)
            left -= len(chunk)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bind", default="127.0.0.1")
    parser.add_argument("--directory", required=True)
    parser.add_argument("port", type=int)
    args = parser.parse_args()
    handler = partial(RangeHandler, directory=args.directory)
    with ThreadingHTTPServer((args.bind, args.port), handler) as server:
        server.serve_forever()


if __name__ == "__main__":
    main()
