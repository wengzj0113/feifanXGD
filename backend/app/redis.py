import redis.asyncio as aioredis
from redis.asyncio.connection import ConnectionPool, Connection
from redis.exceptions import ConnectionError, TimeoutError, RedisError
import logging
import time
import asyncio
from typing import Optional
from app.config import settings

logger = logging.getLogger(__name__)

# Global connection pool and client
_pool: Optional[ConnectionPool] = None
redis_client: Optional[aioredis.Redis] = None

# Reconnect configuration
_MAX_RETRIES: int = 3
_RETRY_DELAY: float = 1.0
_RETRY_BACKOFF: float = 2.0
_POOL_CHECKOUT_TIMEOUT: float = 5.0


def _build_redis_url() -> str:
    """Build Redis URL from settings."""
    return settings.REDIS_URL


async def init_redis() -> aioredis.Redis:
    """Initialize Redis connection pool and client.

    Creates a shared connection pool and wraps it with a Redis client.
    Safe to call multiple times -- returns the existing client if already initialized.
    """
    global _pool, redis_client

    if redis_client is not None:
        return redis_client

    try:
        _pool = ConnectionPool.from_url(
            _build_redis_url(),
            max_connections=20,
            decode_responses=True,
            socket_timeout=5.0,
            socket_connect_timeout=5.0,
            socket_keepalive=True,
            health_check_interval=30,
        )
        redis_client = aioredis.Redis(connection_pool=_pool)
        # Verify connectivity
        await redis_client.ping()
        logger.info("Redis connection pool initialized successfully")
        return redis_client
    except (ConnectionError, TimeoutError) as e:
        logger.warning("Redis initial connection failed on startup: %s", e)
        # Return client anyway so the app can start; health checks will surface the issue
        redis_client = aioredis.Redis(connection_pool=_pool)
        return redis_client


async def close_redis() -> None:
    """Close Redis connection pool gracefully."""
    global _pool, redis_client

    if redis_client is not None:
        try:
            await redis_client.aclose()
        except Exception as e:
            logger.warning("Error closing Redis client: %s", e)
        redis_client = None

    if _pool is not None:
        try:
            await _pool.disconnect()
        except Exception as e:
            logger.warning("Error disconnecting Redis pool: %s", e)
        _pool = None

    logger.info("Redis connection pool closed")


async def get_redis() -> aioredis.Redis:
    """Get the Redis client, initializing on first call."""
    global redis_client
    if redis_client is None:
        return await init_redis()
    return redis_client


async def get_redis_with_retry() -> aioredis.Redis:
    """Get Redis client with automatic reconnection logic.

    Attempts to reconnect up to _MAX_RETRIES times with exponential backoff.
    """
    client = await get_redis()

    delay = _RETRY_DELAY
    for attempt in range(1, _MAX_RETRIES + 1):
        try:
            await client.ping()
            return client
        except (ConnectionError, TimeoutError, RedisError) as e:
            logger.warning(
                "Redis health check failed (attempt %d/%d): %s",
                attempt, _MAX_RETRIES, e
            )
            if attempt < _MAX_RETRIES:
                await asyncio.sleep(delay)
                delay = min(delay * _RETRY_BACKOFF, 30.0)
            else:
                logger.error(
                    "Redis reconnection exhausted after %d attempts",
                    _MAX_RETRIES
                )
                # Force a fresh pool
                await close_redis()
                return await init_redis()
    return client


async def redis_health_check() -> dict:
    """Return a health status dict for the Redis connection."""
    client = await get_redis()
    start = time.monotonic()
    healthy = False
    latency_ms: Optional[float] = None
    error_msg: Optional[str] = None

    try:
        await asyncio.wait_for(client.ping(), timeout=3.0)
        healthy = True
        latency_ms = (time.monotonic() - start) * 1000
    except asyncio.TimeoutError:
        error_msg = "Ping timed out after 3s"
    except RedisError as e:
        error_msg = str(e)

    return {
        "status": "healthy" if healthy else "unhealthy",
        "latency_ms": round(latency_ms, 2) if latency_ms is not None else None,
        "error": error_msg,
    }
