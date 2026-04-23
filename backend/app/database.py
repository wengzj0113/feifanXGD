from sqlalchemy import create_engine, event, text, exc as sa_exc
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from sqlalchemy.pool import QueuePool, Pool
from typing import Generator, Optional
import logging
import time

from app.config import settings
from urllib.parse import quote_plus

logger = logging.getLogger(__name__)

# URL-encode the password to handle special characters safely
encoded_password = quote_plus(settings.DB_PASSWORD)
DATABASE_URL = (
    f"mysql+pymysql://{settings.DB_USER}:{encoded_password}"
    f"@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}?charset=utf8mb4"
)

# Engine with QueuePool for connection reuse
engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,          # Verify connections before checkout
    pool_recycle=3600,            # Recycle connections after 1 hour
    pool_timeout=10,             # Seconds to wait for a connection
    connect_args={
        "connect_timeout": 10,
        "init_command": "SET NAMES utf8mb4",
    },
    echo=settings.DEBUG,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# -------------------------------------------------------------------------- #
# Event listeners for connection health monitoring
# -------------------------------------------------------------------------- #

@event.listens_for(engine, "connect")
def on_connect(dbapi_conn, connection_record):
    """Log each new physical connection."""
    logger.debug("New DB connection established (pool size: %s)", engine.pool.size())


@event.listens_for(engine, "checkout")
def on_checkout(dbapi_conn, connection_record, connection_proxy):
    """Log connection checkout from pool."""
    logger.debug("Connection checked out from pool")


@event.listens_for(engine, "checkin")
def on_checkin(dbapi_conn, connection_record):
    """Log connection returned to pool."""
    logger.debug("Connection returned to pool")


# -------------------------------------------------------------------------- #
# Session dependency
# -------------------------------------------------------------------------- #

def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that provides a SQLAlchemy session.

    The session is committed on success or rolled back on exception.
    It is always returned to the pool regardless of outcome.
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


# -------------------------------------------------------------------------- #
# Health check
# -------------------------------------------------------------------------- #

def db_health_check() -> dict:
    """Run a lightweight query to verify database connectivity.

    Returns a dict with status, latency_ms, and optional error message.
    """
    start = time.monotonic()
    healthy = False
    latency_ms: Optional[float] = None
    error_msg: Optional[str] = None

    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"), execution_options={"isolation_level": "AUTOCOMMIT"})
            healthy = True
            latency_ms = (time.monotonic() - start) * 1000
    except sa_exc.OperationalError as e:
        error_msg = f"Operational error: {e.orig}"
    except sa_exc.SQLAlchemyError as e:
        error_msg = str(e)
    except Exception as e:
        error_msg = f"Unexpected error: {e}"

    return {
        "status": "healthy" if healthy else "unhealthy",
        "latency_ms": round(latency_ms, 2) if latency_ms is not None else None,
        "error": error_msg,
    }


# -------------------------------------------------------------------------- #
# Connection pool info (useful for /debug endpoints)
# -------------------------------------------------------------------------- #

def db_pool_info() -> dict:
    """Return current connection pool statistics."""
    pool = engine.pool
    return {
        "pool_size": pool.size(),
        "checked_in": pool.checkedin(),
        "checked_out": pool.checkedout(),
        "overflow": pool.overflow(),
        "invalid": pool.invalidatedcount() if hasattr(pool, "invalidatedcount") else None,
    }


# -------------------------------------------------------------------------- #
# Optional: dispose / reconnect helpers
# -------------------------------------------------------------------------- #

def dispose_pool() -> None:
    """Dispose the current pool and create a fresh one.

    Use this when a connection has become stale or when you want to
    force re-establishment of all connections.
    """
    logger.info("Disposing database connection pool")
    engine.dispose()


def ensure_connection() -> bool:
    """Attempt a single ping-like query to validate the current pool.

    Returns True if the database is reachable, False otherwise.
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"), execution_options={"isolation_level": "AUTOCOMMIT"})
        return True
    except Exception as e:
        logger.warning("Database reachability check failed: %s", e)
        return False
