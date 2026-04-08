from __future__ import annotations

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.router import router as api_router
from app.core.response import fail, ok

app = FastAPI(title="AD & File Server Management Center")


@app.get("/api/health")
def health():
    return ok({"status": "ok"})


@app.exception_handler(HTTPException)
def http_exception_handler(_request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=fail(str(exc.detail), code=exc.status_code).model_dump(),
    )


@app.exception_handler(RequestValidationError)
def validation_exception_handler(_request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=fail("参数校验失败", code=422).model_dump(),
    )


@app.exception_handler(Exception)
def unhandled_exception_handler(_request: Request, _exc: Exception):
    return JSONResponse(
        status_code=500,
        content=fail("服务异常", code=500).model_dump(),
    )


app.include_router(api_router)

