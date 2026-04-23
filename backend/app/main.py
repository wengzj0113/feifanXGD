import logging
import time
import traceback
import uuid
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import settings
from app.redis import init_redis, close_redis, redis_health_check
from app.database import db_health_check, db_pool_info
from app.core.exceptions import AppException
from app.core.exceptions import (
    NotFoundException,
    UnauthorizedException,
    ForbiddenException,
    BadRequestException,
    ConflictException,
    ValidationException,
    TooManyRequestsException,
    InternalServerError,
    ServiceUnavailableException,
    DatabaseException,
    CacheException,
    ExternalServiceException,
    PaymentRequiredException,
    PreconditionFailedException,
)

# Load all models so SQLAlchemy relationships are fully resolved at startup.
# Using a plain import (not "from app.models import *") to avoid shadowing
# Python's built-in `dict` type, which FastAPI relies on for response models.
import app.models as _app_models  # noqa: F401

# Import routers
from app.api import (
    auth,
    bom,
    custom_demand,
    work_order,
    part,
    inventory,
    work_record,
    debug_record,
    trace,
    report,
    system,
    upload,
    print_label,
    calibration,
    purchase,
    design_file,
    production_exception,
    kit_check,
    quality,
    notification,
    approval,
    schedule,
    oee,
    performance,
    websocket,
    process_template,
    piece_rate,
    equipment,
    print_template,
    andon,
    alert,
    grab_order,
)

logger = logging.getLogger(__name__)

# -------------------------------------------------------------------------- #
# Lifespan: startup / shutdown
# -------------------------------------------------------------------------- #

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle.

    Startup:  Initialize Redis, log server info.
    Shutdown: Close Redis pool, dispose DB pool.
    """
    logger.info(
        "Starting %s v%s (debug=%s)",
        settings.APP_NAME,
        settings.APP_VERSION,
        settings.DEBUG,
    )

    # Initialize Redis asynchronously
    try:
        await init_redis()
        logger.info("Redis connection established")
    except Exception as e:
        logger.warning("Redis initialization failed (service will retry on first use): %s", e)

    yield

    # ------------------------------------------------------------------ #
    # Shutdown
    # ------------------------------------------------------------------ #
    logger.info("Shutting down %s …", settings.APP_NAME)

    try:
        await close_redis()
    except Exception as e:
        logger.warning("Error during Redis shutdown: %s", e)

    try:
        from app.database import dispose_pool
        dispose_pool()
    except Exception as e:
        logger.warning("Error disposing DB pool during shutdown: %s", e)

    logger.info("Shutdown complete")


# -------------------------------------------------------------------------- #
# FastAPI app
# -------------------------------------------------------------------------- #

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="锂电池非标设备自研小工单系统 - 完整API文档",
    lifespan=lifespan,
)

# -------------------------------------------------------------------------- #
# CORS
# -------------------------------------------------------------------------- #

cors_origins = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID", "X-Idempotency-Key"],
)


# -------------------------------------------------------------------------- #
# Security headers middleware
# -------------------------------------------------------------------------- #

@app.middleware("http")
async def security_headers_middleware(request: Request, call_next) -> Response:
    """Add security headers to all responses."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if request.url.scheme == "https":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


# -------------------------------------------------------------------------- #
# Request logging & request-ID middleware
# -------------------------------------------------------------------------- #

@app.middleware("http")
async def request_logging_middleware(request: Request, call_next) -> Response:
    """Log every request with timing and request ID.

    Adds headers:
        X-Request-ID   Unique identifier for this request (returned to client).
        X-Process-Time Seconds spent in the application layer.
    """
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    start_time = time.monotonic()

    # Attach request ID to request state so it can be accessed in route handlers
    request.state.request_id = request_id

    # Structured log line (readable, grep-friendly)
    logger.info(
        "[%s] --> %s %s",
        request_id,
        request.method,
        request.url.path,
    )

    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
    except Exception:
        logger.exception("[%s] <-- %s %s %d (%.3fs) [ERROR]",
            request_id, request.method, request.url.path,
            status_code, time.monotonic() - start_time)
        raise
    finally:
        duration_s = time.monotonic() - start_time
        logger.info(
            "[%s] <-- %s %s %d (%.3fs)",
            request_id,
            request.method,
            request.url.path,
            status_code,
            duration_s,
        )

    # Always include request ID and timing in response headers
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = f"{duration_s:.4f}"

    return response


# -------------------------------------------------------------------------- #
# Exception handlers
# -------------------------------------------------------------------------- #

@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """Handle known application exceptions (our own AppException subclasses)."""
    logger.warning(
        "[%s] AppException %s: %s",
        getattr(request.state, "request_id", "?"),
        exc.error_code,
        exc.message,
        extra={"path": request.url.path},
    )

    content = exc.to_dict()

    # Attach request ID so the client can correlate logs
    if hasattr(request.state, "request_id"):
        content["request_id"] = request.state.request_id

    return JSONResponse(status_code=exc.status_code, content=content)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle any unhandled exception.

    In production (DEBUG=False) the full traceback is hidden to avoid
    leaking implementation details. In development it is included.
    """
    request_id = getattr(request.state, "request_id", "?")
    error_id = str(uuid.uuid4())[:8]   # Short ID for client-side bug reports

    if settings.DEBUG:
        # Full traceback for developers
        tb = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
        logger.exception("[%s] Unhandled exception (%s): %s", request_id, error_id, tb)
        detail = tb
    else:
        # Suppress internal details in production
        logger.exception(
            "[%s] Unhandled exception (%s) %s: %s",
            request_id,
            error_id,
            type(exc).__name__,
            str(exc),
        )
        detail = (
            "An unexpected error occurred. "
            f"Please quote error ID {error_id} when contacting support."
        )

    return JSONResponse(
        status_code=500,
        content={
            "code": 500,
            "error_code": "INTERNAL_ERROR",
            "message": "Internal server error",
            "detail": detail,
            "request_id": request_id,
            "error_id": error_id,
        },
    )


# -------------------------------------------------------------------------- #
# Health & diagnostics endpoints
# -------------------------------------------------------------------------- #

@app.get("/")
async def root() -> dict:
    """Root endpoint returning service identity."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check() -> dict:
    """Liveness check — returns 200 if the process is up."""
    return {"status": "healthy"}


@app.get("/health/ready")
async def readiness_check() -> dict:
    """Readiness check — verifies DB and Redis connectivity."""
    db_info = db_health_check()
    redis_info = await redis_health_check()

    all_healthy = db_info["status"] == "healthy" and redis_info["status"] == "healthy"

    return {
        "status": "ready" if all_healthy else "degraded",
        "database": db_info,
        "redis": redis_info,
    }


@app.get("/health/pool")
async def pool_status() -> dict:
    """Return database connection pool statistics."""
    return db_pool_info()


# -------------------------------------------------------------------------- #
# Routers
# -------------------------------------------------------------------------- #

router_prefix = "/api"

app.include_router(auth.router, prefix=router_prefix)
app.include_router(bom.router, prefix=router_prefix)
app.include_router(custom_demand.router, prefix=router_prefix)
app.include_router(work_order.router, prefix=router_prefix)
app.include_router(part.router, prefix=router_prefix)
app.include_router(inventory.router, prefix=router_prefix)
app.include_router(work_record.router, prefix=router_prefix)
app.include_router(debug_record.router, prefix=router_prefix)
app.include_router(trace.router, prefix=router_prefix)
app.include_router(report.router, prefix=router_prefix)
app.include_router(system.router, prefix=router_prefix)
app.include_router(upload.router, prefix=router_prefix)
app.include_router(print_label.router, prefix=router_prefix)
app.include_router(calibration.router, prefix=router_prefix)
app.include_router(purchase.router, prefix=router_prefix)
app.include_router(design_file.router, prefix=router_prefix)
app.include_router(production_exception.router, prefix=router_prefix)
app.include_router(kit_check.router, prefix=router_prefix)
app.include_router(quality.router, prefix=router_prefix)
app.include_router(notification.router, prefix=router_prefix)
app.include_router(approval.router, prefix=router_prefix)
app.include_router(schedule.router, prefix=router_prefix)
app.include_router(oee.router, prefix=router_prefix)
app.include_router(performance.router, prefix=router_prefix)
app.include_router(process_template.router, prefix=router_prefix)
app.include_router(piece_rate.router, prefix=router_prefix)
app.include_router(equipment.router, prefix=router_prefix)
app.include_router(print_template.router, prefix=router_prefix)
app.include_router(andon.router, prefix=router_prefix)
app.include_router(alert.router, prefix=router_prefix)
app.include_router(grab_order.router, prefix=router_prefix)
# WebSocket router defines its own /api/ws path internally
app.include_router(websocket.router, prefix=router_prefix)


# -------------------------------------------------------------------------- #
# Development runner
# -------------------------------------------------------------------------- #

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
