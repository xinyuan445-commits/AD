from __future__ import annotations

import os
import subprocess
from datetime import datetime

from app.core.config import settings


def _run(args: list[str]) -> str:
    p = subprocess.run(args, capture_output=True, text=True, check=False)
    out = (p.stdout or "") + (p.stderr or "")
    if p.returncode != 0:
        raise RuntimeError(out.strip() or "icacls 执行失败")
    return out


def backup_acl(path: str) -> str:
    backup_dir = settings.fs_acl_backup_dir
    os.makedirs(backup_dir, exist_ok=True)
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    safe_name = path.replace("\\", "_").replace(":", "_").replace("/", "_")
    dst = os.path.join(backup_dir, f"acl_{ts}_{safe_name}.txt")
    _run(["icacls", path, "/save", dst])
    return dst


def disable_inheritance_copy(path: str) -> None:
    _run(["icacls", path, "/inheritance:d"])


def grant(path: str, identity: str, rights: str, inheritance: str) -> None:
    _run(["icacls", path, "/grant", f"{identity}:{inheritance}{rights}"])

def deny(path: str, identity: str, rights: str, inheritance: str) -> None:
    _run(["icacls", path, "/deny", f"{identity}:{inheritance}{rights}"])


def remove(path: str, identity: str) -> None:
    _run(["icacls", path, "/remove", identity])

