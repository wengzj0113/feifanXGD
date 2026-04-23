from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Optional, Callable
from functools import lru_cache

from app.database import get_db
from app.core.security import verify_token
from app.core.exceptions import UnauthorizedException, ForbiddenException

security = HTTPBearer()

# -------------------------------------------------------------------------- #
# Token parsing helper
# -------------------------------------------------------------------------- #

def _parse_bearer_token(authorization: Optional[str]) -> tuple[str, str]:
    """Extract and validate the bearer token from an Authorization header.

    Returns:
        A (scheme, token) tuple.

    Raises:
        UnauthorizedException: When the header is missing, malformed, or not bearer.
    """
    if not authorization:
        raise UnauthorizedException("Missing authorization header")

    try:
        scheme, token = authorization.split(maxsplit=1)
    except ValueError:
        raise UnauthorizedException("Invalid authorization header format")

    if scheme.lower() != "bearer":
        raise UnauthorizedException("Invalid authentication scheme: expected Bearer token")

    return scheme, token


# -------------------------------------------------------------------------- #
# User identity dependencies
# -------------------------------------------------------------------------- #

async def get_current_user_id(
    authorization: Optional[str] = Header(None),
) -> int:
    """Return the authenticated user's ID (integer).

    Raises UnauthorizedException when no valid access token is provided.
    """
    _, token = _parse_bearer_token(authorization)
    payload = verify_token(token, "access")

    if not payload:
        raise UnauthorizedException("Invalid or expired token")

    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Invalid token payload: missing 'sub' claim")

    return int(user_id)


async def get_current_user(
    authorization: Optional[str] = Header(None),
) -> dict:
    """Return the authenticated user's full payload as a dict.

    Keys: user_id (int), username, role_id, role_code.
    Raises UnauthorizedException when no valid access token is provided.
    """
    _, token = _parse_bearer_token(authorization)
    payload = verify_token(token, "access")

    if not payload:
        raise UnauthorizedException("Invalid or expired token")

    try:
        user_id = int(payload["sub"])
    except (KeyError, TypeError, ValueError):
        raise UnauthorizedException("Invalid token payload: 'sub' must be an integer")

    return {
        "user_id": user_id,
        "username": payload.get("username"),
        "role_id": payload.get("role_id"),
        "role_code": payload.get("role_code"),
    }


# -------------------------------------------------------------------------- #
# Role-based access control
# -------------------------------------------------------------------------- #

def require_roles(*roles: str) -> Callable:
    """Return a FastAPI dependency that enforces one or more allowed role codes.

    Usage:
        @router.get("/admin", dependencies=[Depends(require_roles("admin"))])
        async def admin_only(user: dict = Depends(require_roles("admin"))):
            ...

        @router.get("/editor", dependencies=[Depends(require_roles("admin", "editor"))])
    """
    async def check_role(
        current_user: dict = Depends(get_current_user),
    ) -> dict:
        user_role = (current_user.get("role_code") or "").lower()
        allowed_roles = [r.lower() for r in roles]
        if user_role not in allowed_roles:
            raise ForbiddenException(
                message="Insufficient permissions",
                detail=f"Required role: {', '.join(roles)}",
            )
        return current_user

    return check_role


# -------------------------------------------------------------------------- #
# Optional authentication
# -------------------------------------------------------------------------- #

async def get_optional_user(
    authorization: Optional[str] = Header(None, alias="Authorization"),
) -> Optional[dict]:
    """Return user info if a valid token is present, otherwise None.

    Unlike get_current_user this does NOT raise an exception for missing
    or invalid tokens; it silently returns None instead.
    """
    if not authorization:
        return None

    try:
        scheme, token = authorization.split(maxsplit=1)
        if scheme.lower() != "bearer":
            return None
    except ValueError:
        return None

    payload = verify_token(token, "access")
    if not payload:
        return None

    try:
        user_id = int(payload["sub"])
    except (KeyError, TypeError, ValueError):
        return None

    return {
        "user_id": user_id,
        "username": payload.get("username"),
        "role_id": payload.get("role_id"),
        "role_code": payload.get("role_code"),
    }


# -------------------------------------------------------------------------- #
# Database session shortcut
# -------------------------------------------------------------------------- #

def get_db_session() -> Session:
    """Alias for get_db() so callers can import a consistent name."""
    return next(get_db())
