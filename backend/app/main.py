import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

import app.models  # noqa: F401
from app.api.router import api_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.core.response import AppError, api_response
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.services.market import ensure_seed_data


settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger("app.main")
frontend_dist = Path(__file__).resolve().parents[2] / "frontend_dist"


def validation_message(exc: RequestValidationError) -> str:
    first = exc.errors()[0] if exc.errors() else {}
    error_type = first.get("type", "")
    field = ".".join(str(part) for part in first.get("loc", []) if part not in ("body", "query", "path"))
    label = field or "提交内容"
    if error_type == "missing":
        return f"{label}为必填项"
    if "too_short" in error_type:
        return f"{label}长度不足"
    if "too_long" in error_type:
        return f"{label}长度过长"
    if "email" in error_type:
        return "邮箱格式不正确"
    if "greater_than_equal" in error_type or "less_than_equal" in error_type:
        return f"{label}取值超出范围"
    return "请检查提交内容是否完整且格式正确"


@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs("data", exist_ok=True)
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        ensure_seed_data(db)
    logger.info("application startup completed on http://0.0.0.0:8000")
    yield
    logger.info("application shutdown completed")


app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    logger.info("business error: %s", exc.message)
    return api_response(None, exc.message, code=exc.code, status_code=exc.status_code)


@app.exception_handler(HTTPException)
async def http_error_handler(request: Request, exc: HTTPException):
    message = exc.detail if isinstance(exc.detail, str) else "请求处理失败"
    logger.info("http error: %s", message)
    return api_response(None, message, code=exc.status_code)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    message = validation_message(exc)
    logger.info("validation error: %s", message)
    return api_response(None, message, code=422)


@app.exception_handler(Exception)
async def generic_error_handler(request: Request, exc: Exception):
    logger.exception("unexpected error")
    return api_response(None, "系统内部错误", code=500)


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(api_router, prefix=settings.api_prefix)


@app.get("/{full_path:path}", include_in_schema=False)
async def frontend_router(full_path: str):
    if full_path == "health" or full_path == "api" or full_path.startswith("api/"):
        raise HTTPException(status_code=404)
    if frontend_dist.exists():
        target = frontend_dist / full_path
        if full_path and target.is_file():
            return FileResponse(target)
        index_file = frontend_dist / "index.html"
        if index_file.is_file():
            return FileResponse(index_file)
    raise HTTPException(status_code=404)
