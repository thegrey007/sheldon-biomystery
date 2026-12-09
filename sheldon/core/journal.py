"""The call journal of one task: what each finished model call returned, and the CLI session of each call in
progress, so that a task started again after its process stopped (a container restart, a crash) does not pay
again for the work it had done.

A task that starts again runs its method from the start. Each call whose request is the same as a finished one
gets the saved result (`get`), with its usage, so the budget and the reported cost count it once. The method's
own code is deterministic given the same results, so the task follows the same path up to the call that was in
progress; that call goes on in its saved CLI session (`session_of`), which holds every turn and command output it
had. From there the task runs live.

Keys are the hash of the request and its occurrence number in this process: the second identical request of a
task is a different entry from the first. Files: `<dir>/<key>.json` for a result, `<dir>/<key>.session` for the
session id of a call in progress. Writes are atomic (a `.part` file, then a rename).
"""

from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any

from sheldon.core.cache import cache_key


class CallJournal:
    def __init__(self, directory: str | Path) -> None:
        self.dir = Path(directory)
        self._seen: dict[str, int] = {}
        self._lock = threading.Lock()
        self.replayed = 0
        self.resumed = 0

    def key(self, payload: dict[str, Any]) -> str:
        """The key of the next call with this request: its hash and how many calls with the same hash came
        before it in this process."""
        base = cache_key(payload)
        with self._lock:
            n = self._seen.get(base, 0)
            self._seen[base] = n + 1
        return f"{base[:40]}_{n}"

    def get(self, key: str) -> dict[str, Any] | None:
        path = self.dir / f"{key}.json"
        try:
            body = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
        self.replayed += 1
        return body

    def put(self, key: str, body: dict[str, Any]) -> None:
        self._write(self.dir / f"{key}.json", json.dumps(body, default=str))
        (self.dir / f"{key}.session").unlink(missing_ok=True)

    def start_session(self, key: str, session: str) -> None:
        """Record that the call `key` runs in the CLI session `session`."""
        self._write(self.dir / f"{key}.session", session)

    def session_of(self, key: str) -> str | None:
        """The CLI session of the call `key` that a stopped process left in progress, or None."""
        try:
            text = (self.dir / f"{key}.session").read_text(encoding="utf-8").strip()
        except OSError:
            return None
        return text or None

    def _write(self, path: Path, text: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(path.suffix + ".part")
        part.write_text(text, encoding="utf-8")
        part.replace(path)
