from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    code: int
    message: str
    data: T


def ok(data: T, message: str = "操作成功") -> ApiResponse[T]:
    return ApiResponse[T](code=200, message=message, data=data)


def fail(message: str, code: int = 500) -> ApiResponse[dict]:
    return ApiResponse[dict](code=code, message=message, data={})

