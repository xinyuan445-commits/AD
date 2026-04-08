from __future__ import annotations

import os
from collections.abc import Iterator

from app.core.config import settings
from app.fs.path_policy import is_allowed_path
from app.fs.sync import sync_one_path


def _iter_dirs(root: str, *, max_depth: int) -> Iterator[str]:
    root = os.path.normpath(root)
    for dirpath, dirnames, _filenames in os.walk(root):
        rel = os.path.relpath(dirpath, root)
        depth = 0 if rel == "." else len([p for p in rel.split(os.sep) if p])
        if depth >= max_depth:
            dirnames[:] = []
            continue
        yield dirpath


def sync_configured_roots() -> dict[str, int]:
    roots_raw = settings.fs_sync_roots.strip()
    if not roots_raw:
        return {"queued": 0, "synced": 0}
    roots = [r.strip() for r in roots_raw.split(";") if r.strip()]
    synced = 0
    for root in roots:
        if not is_allowed_path(root):
            continue
        for p in _iter_dirs(root, max_depth=settings.fs_sync_max_depth):
            if synced >= settings.fs_sync_max_paths:
                return {"queued": len(roots), "synced": synced}
            if not is_allowed_path(p):
                continue
            sync_one_path(p)
            synced += 1
    return {"queued": len(roots), "synced": synced}

