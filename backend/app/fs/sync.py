from __future__ import annotations

import json
import subprocess
from datetime import datetime
from typing import Any

from app.fs.cache import replace_cached_permissions


def _ps_get_acl_json(path: str) -> list[dict[str, Any]]:
    script = r"""
$p = $args[0]
$acl = Get-Acl -LiteralPath $p
$acl.Access | ForEach-Object {
  [pscustomobject]@{
    IdentityName = $_.IdentityReference.Value
    Rights = $_.FileSystemRights.ToString()
    AccessType = $_.AccessControlType.ToString()
    IsInherited = [bool]$_.IsInherited
    InheritanceFlags = $_.InheritanceFlags.ToString()
    PropagationFlags = $_.PropagationFlags.ToString()
  }
} | ConvertTo-Json -Depth 4
"""
    p = subprocess.run(
        ["powershell", "-NoProfile", "-Command", script, path],
        capture_output=True,
        text=True,
        check=False,
    )
    if p.returncode != 0:
        raise RuntimeError((p.stderr or p.stdout or "").strip() or "获取 ACL 失败")
    raw = (p.stdout or "").strip()
    if not raw:
        return []
    data = json.loads(raw)
    if isinstance(data, dict):
        return [data]
    return data


def read_acl(path: str) -> list[dict[str, Any]]:
    return _ps_get_acl_json(path)


def sync_one_path(path: str) -> dict[str, Any]:
    items = _ps_get_acl_json(path)
    replace_cached_permissions(path, items)
    return {"sharePath": path, "count": len(items), "updatedAt": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")}

