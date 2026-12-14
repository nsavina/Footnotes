import logging
import time
import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse, Response
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.middleware.base import RequestResponseEndpoint

from footnotes.accounts.routers import router
from footnotes.auth.routers import router as auth_router
from footnotes.config import get_settings
from footnotes.db import engine, get_session
from footnotes.log import init_logging, request_id_var


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    init_logging(json_logs=get_settings().json_logs)
    yield
    await engine.dispose()


app = FastAPI(title="Footnotes", lifespan=lifespan)
app.include_router(router)
app.include_router(auth_router)
logger = logging.getLogger(__name__)


@app.middleware("http")
async def request_context(
    request: Request, call_next: RequestResponseEndpoint
) -> Response:
    request_id = uuid.uuid4().hex
    token = request_id_var.set(request_id)
    started = time.perf_counter()
    try:
        response = await call_next(request)
        logger.info(
            "request handled",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "duration_ms": round((time.perf_counter() - started) * 1000, 1),
            },
        )
    except Exception:
        logger.exception("request failed")
        raise
    finally:
        request_id_var.reset(token)

    response.headers["X-Request-ID"] = request_id
    return response


SessionDep = Annotated[AsyncSession, Depends(get_session)]


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")


@app.get("/health")
async def health(session: SessionDep) -> JSONResponse:
    try:
        await session.execute(text("SELECT 1"))
    except (SQLAlchemyError, OSError):
        return JSONResponse(
            status_code=503,
            content={"status": "error", "database": "unavailable"},
        )

    return JSONResponse(content={"status": "ok", "database": "ok"})
