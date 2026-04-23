from fastapi import HTTPException, status
from typing import Any, Optional


class AppException(HTTPException):
    """Base exception for the application.

    Attributes:
        status_code:  HTTP status code.
        message:      Short, user-facing summary of the error.
        detail:       Optional structured detail (field errors, context, etc.).
        error_code:   Application-level error code for client-side handling.
    """

    error_code: str = "APP_ERROR"

    def __init__(
        self,
        status_code: int,
        message: str,
        detail: Any = None,
        error_code: Optional[str] = None,
    ):
        self.message = message
        self.detail = detail
        if error_code is not None:
            self.error_code = error_code
        super().__init__(
            status_code=status_code,
            detail=detail or message,
        )

    def to_dict(self) -> dict:
        """Structured representation suitable for JSON responses."""
        return {
            "code": self.status_code,
            "error_code": self.error_code,
            "message": self.message,
            "detail": self.detail,
        }


# -------------------------------------------------------------------------- #
# 4xx Client Errors
# -------------------------------------------------------------------------- #

class NotFoundException(AppException):
    """404 — A requested resource was not found."""

    error_code = "NOT_FOUND"

    def __init__(self, resource: str = "Resource", identifier: Any = None):
        detail = f"The requested {resource.lower()} was not found"
        if identifier is not None:
            detail += f": {identifier}"
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            message=f"{resource} not found",
            detail=detail,
        )


class UnauthorizedException(AppException):
    """401 — Authentication is required or has failed."""

    error_code = "UNAUTHORIZED"

    def __init__(self, message: str = "Unauthorized", detail: Any = None):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            message=message,
            detail=detail or "Authentication credentials were missing or invalid",
        )


class ForbiddenException(AppException):
    """403 — The caller does not have permission."""

    error_code = "FORBIDDEN"

    def __init__(self, message: str = "Forbidden", detail: Any = None):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            message=message,
            detail=detail or "You do not have permission to access this resource",
        )


class BadRequestException(AppException):
    """400 — The request was malformed or invalid."""

    error_code = "BAD_REQUEST"

    def __init__(self, message: str = "Bad Request", detail: Any = None):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            message=message,
            detail=detail or "The request was invalid or cannot be served",
        )


class ConflictException(AppException):
    """409 — The request conflicts with the current state of the resource."""

    error_code = "CONFLICT"

    def __init__(self, message: str = "Conflict", detail: Any = None):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            message=message,
            detail=detail or "The request conflicts with the current state of the resource",
        )


class ValidationException(AppException):
    """422 — Input validation failed."""

    error_code = "VALIDATION_ERROR"

    def __init__(
        self,
        message: str = "Validation Error",
        detail: Any = None,
        field_errors: dict | list | None = None,
    ):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message=message,
            detail=detail or field_errors,
        )


class TooManyRequestsException(AppException):
    """429 — Rate-limit or quota exceeded."""

    error_code = "RATE_LIMITED"

    def __init__(self, message: str = "Too Many Requests", detail: Any = None, retry_after: int = 60):
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            message=message,
            detail=detail or f"Retry after {retry_after} seconds",
        )
        self.retry_after = retry_after


# -------------------------------------------------------------------------- #
# 5xx Server Errors
# -------------------------------------------------------------------------- #

class InternalServerError(AppException):
    """500 — Unexpected server-side error."""

    error_code = "INTERNAL_ERROR"

    def __init__(self, message: str = "Internal Server Error", detail: Any = None):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message=message,
            detail=detail,
        )


class ServiceUnavailableException(AppException):
    """503 — A downstream service is temporarily unavailable."""

    error_code = "SERVICE_UNAVAILABLE"

    def __init__(self, service: str = "Service", detail: Any = None):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            message=f"{service} is temporarily unavailable",
            detail=detail or f"The {service.lower()} is experiencing issues. Please try again later.",
        )


class DatabaseException(AppException):
    """500 — Database operation failed."""

    error_code = "DATABASE_ERROR"

    def __init__(self, message: str = "Database Error", detail: Any = None):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message=message,
            detail=detail,
        )


class CacheException(AppException):
    """500 — Redis / cache operation failed."""

    error_code = "CACHE_ERROR"

    def __init__(self, message: str = "Cache Error", detail: Any = None):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message=message,
            detail=detail,
        )


class ExternalServiceException(AppException):
    """502 — An external service call failed."""

    error_code = "EXTERNAL_SERVICE_ERROR"

    def __init__(self, service: str = "External Service", detail: Any = None):
        super().__init__(
            status_code=status.HTTP_502_BAD_GATEWAY,
            message=f"{service} error",
            detail=detail,
        )


class PaymentRequiredException(AppException):
    """402 — Payment is required to access this resource."""

    error_code = "PAYMENT_REQUIRED"

    def __init__(self, message: str = "Payment Required", detail: Any = None):
        super().__init__(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            message=message,
            detail=detail,
        )


class PreconditionFailedException(AppException):
    """412 — A precondition in the request headers evaluated to false."""

    error_code = "PRECONDITION_FAILED"

    def __init__(self, message: str = "Precondition Failed", detail: Any = None):
        super().__init__(
            status_code=status.HTTP_412_PRECONDITION_FAILED,
            message=message,
            detail=detail,
        )


# -------------------------------------------------------------------------- #
# Factory helpers
# -------------------------------------------------------------------------- #

def not_found(resource: str = "Resource", identifier: Any = None) -> NotFoundException:
    return NotFoundException(resource, identifier)


def bad_request(message: str = "Bad Request", detail: Any = None) -> BadRequestException:
    return BadRequestException(message, detail)


def unauthorized(message: str = "Unauthorized", detail: Any = None) -> UnauthorizedException:
    return UnauthorizedException(message, detail)


def forbidden(message: str = "Forbidden", detail: Any = None) -> ForbiddenException:
    return ForbiddenException(message, detail)
