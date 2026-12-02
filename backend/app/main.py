import json
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field
from sqlalchemy.exc import SQLAlchemyError
from starlette.middleware.base import RequestResponseEndpoint

from app.analyzers import Finding, analyze_python
from app.database import create_database_engine, database_url, schema_is_current


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    url = database_url()
    engine = create_database_engine(url) if url else None
    application.state.database = engine
    try:
        yield
    finally:
        if engine is not None:
            engine.dispose()


app = FastAPI(title="GitHub Code Review Platform", version="0.1.0", lifespan=lifespan)
logger = logging.getLogger("uvicorn.error")
MAX_BODY_BYTES = 256 * 1024


@app.middleware("http")
async def request_metadata(request: Request, call_next: RequestResponseEndpoint) -> Response:
    request_id = uuid4().hex
    started = perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        logger.error(json.dumps({"event": "request_failed", "request_id": request_id}))
        response = JSONResponse(status_code=500, content={"detail": "Internal server error"})
    response.headers["X-Request-ID"] = request_id
    logger.info(json.dumps({
        "event": "request",
        "request_id": request_id,
        "method": request.method,
        "status": response.status_code,
        "duration_ms": round((perf_counter() - started) * 1000, 2),
    }))
    return response


@app.exception_handler(RequestValidationError)
async def validation_error(_request: Request, _error: RequestValidationError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": "Invalid review input"})


class ReviewInput(BaseModel):
    path: str = Field(
        max_length=256,
        pattern=r"^[A-Za-z0-9_][A-Za-z0-9_.-]*(/[A-Za-z0-9_][A-Za-z0-9_.-]*)*\.py$",
    )
    source: str = Field(min_length=1, max_length=64_000)


class ReviewResult(BaseModel):
    findings: list[Finding]


@app.get("/api/v1/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/ready", responses={503: {"description": "Database is not ready"}})
def readiness(request: Request) -> dict[str, str]:
    engine = request.app.state.database
    if engine is None:
        return {"status": "ready", "database": "disabled"}
    try:
        with engine.connect() as connection:
            if schema_is_current(connection):
                return {"status": "ready", "database": "current"}
    except SQLAlchemyError:
        raise HTTPException(503, "Database unavailable") from None
    raise HTTPException(503, "Database migration required")


@app.post("/api/v1/static-reviews", openapi_extra={
    "requestBody": {
        "required": True,
        "content": {"application/json": {"schema": ReviewInput.model_json_schema()}},
    },
})
async def static_review(request: Request) -> ReviewResult:
    from pydantic import ValidationError
    from starlette.concurrency import run_in_threadpool

    if request.headers.get("content-type", "").split(";")[0].lower() != "application/json":
        raise HTTPException(415, "Expected application/json")
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_BODY_BYTES:
            raise HTTPException(413, "Request exceeds size limit")
        body.extend(chunk)
    try:
        review = ReviewInput.model_validate_json(body)
    except ValidationError:
        raise HTTPException(422, "Expected a relative Python path and source up to 64,000 characters") from None
    findings = await run_in_threadpool(analyze_python, review.path, review.source)
    return ReviewResult(findings=findings)
