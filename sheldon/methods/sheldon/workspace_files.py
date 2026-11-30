"""The list of files in a run's shared workspace that a session's prompt shows."""

from __future__ import annotations

import os
from pathlib import Path

#: The most lines the list has.
MAX_LINES = 40

#: Files smaller than this many bytes are left out.
MIN_SIZE_BYTES = 1024

#: The folder of the workspace that holds one installed environment per subfolder.
ENVIRONMENTS_FOLDER = "envs"


def _size_text(size_bytes: int) -> str:
    if size_bytes >= 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    return f"{size_bytes / 1024:.1f} KB"


#: A file's identity in a snapshot: its size in bytes and its modification time in nanoseconds.
FileStamp = tuple[int, int]


def snapshot_workspace(workspace: str) -> dict[str, FileStamp]:
    """Every regular file of `workspace` (hidden ones too, symbolic links not) by relative path."""
    root = Path(workspace) if workspace else None
    if root is None or not root.is_dir():
        return {}
    stamps: dict[str, FileStamp] = {}
    for folder, _subfolders, names in os.walk(root):
        for name in names:
            path = Path(folder) / name
            if not path.is_symlink():
                info = path.stat()
                stamps[path.relative_to(root).as_posix()] = (info.st_size, info.st_mtime_ns)
    return stamps


def list_workspace_files(workspace: str, snapshot: dict[str, FileStamp] | None = None) -> str:
    """The files of `workspace`, newest first, one `relative path (size)` line each, at most MAX_LINES
    lines. A file with the same path, size and modification time as in `snapshot` is left out. Hidden
    files and folders, symbolic links and files under MIN_SIZE_BYTES are left out, and each environment
    under `envs/` is one line. Returns "(none)" for a missing or empty folder."""
    snapshot = snapshot or {}
    root = Path(workspace) if workspace else None
    if root is None or not root.is_dir():
        return "(none)"
    entries: list[tuple[float, str]] = []
    for folder, subfolders, names in os.walk(root):
        relative_folder = Path(folder).relative_to(root)
        subfolders[:] = sorted(d for d in subfolders if not d.startswith("."))
        if relative_folder == Path(ENVIRONMENTS_FOLDER):
            for name in subfolders:
                entries.append((os.stat(Path(folder) / name).st_mtime,
                                f"{ENVIRONMENTS_FOLDER}/{name}/ (environment)"))
            subfolders[:] = []
            continue
        for name in names:
            if name.startswith("."):
                continue
            path = Path(folder) / name
            if path.is_symlink():
                continue
            info = path.stat()
            if snapshot.get((relative_folder / name).as_posix()) == (info.st_size, info.st_mtime_ns):
                continue
            if info.st_size >= MIN_SIZE_BYTES:
                entries.append((info.st_mtime, f"{(relative_folder / name).as_posix()} ({_size_text(info.st_size)})"))
    if not entries:
        return "(none)"
    entries.sort(key=lambda entry: (-entry[0], entry[1]))
    return "\n".join(f"- {line}" for _, line in entries[:MAX_LINES])
