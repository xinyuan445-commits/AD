from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Iterator

import pyodbc

from app.core.config import settings


def _conn_str() -> str:
    if not settings.db_password:
        raise RuntimeError("DB 未配置")
    return (
        "DRIVER={"
        + settings.db_driver
        + "};SERVER="
        + settings.db_server_ip
        + ";DATABASE="
        + settings.db_name
        + ";UID="
        + settings.db_user
        + ";PWD="
        + settings.db_password
        + ";TrustServerCertificate=yes;"
    )


@contextmanager
def get_conn() -> Iterator[pyodbc.Connection]:
    conn = pyodbc.connect(_conn_str(), timeout=5)
    try:
        yield conn
    finally:
        conn.close()


def execute(sql: str, params: list[Any] | tuple[Any, ...] = ()) -> None:
    try:
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute(sql, params)
            conn.commit()
    except pyodbc.Error as e:
        raise RuntimeError("数据库执行失败") from e


def query(sql: str, params: list[Any] | tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    try:
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute(sql, params)
            cols = [d[0] for d in cur.description] if cur.description else []
            rows = cur.fetchall()
            return [dict(zip(cols, row, strict=False)) for row in rows]
    except pyodbc.Error as e:
        raise RuntimeError("数据库查询失败") from e

