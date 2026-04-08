from __future__ import annotations

import os

from app.core.config import settings


def _norm(p: str) -> str:
    return os.path.normcase(os.path.normpath(p.strip()))


def is_allowed_path(path: str) -> bool:
    roots_raw = settings.fs_allowed_roots.strip()
    if not roots_raw:
        return False
    roots = [_norm(r) for r in roots_raw.split(";") if r.strip()]
    target = _norm(path)
    for r in roots:
        if not r:
            continue
        if target == r:
            return True
        if target.startswith(r + os.sep):
            return True
    return False

