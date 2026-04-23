"""
Pagination and query filter utilities for API route handlers.

Provides consistent pagination and filtering patterns to reduce code duplication
across API endpoints.
"""

from typing import Any, Optional, TypeVar, List, TYPE_CHECKING
from sqlalchemy.orm import Query

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

T = TypeVar("T")


def validate_pagination(
    page: int,
    page_size: int,
    max_page_size: int = 200,
    default_page_size: int = 20,
) -> tuple[int, int]:
    """
    Validate and normalize pagination parameters.
    
    Args:
        page: Requested page number (1-indexed)
        page_size: Requested items per page
        max_page_size: Maximum allowed page size (default: 200)
        default_page_size: Default page size if invalid (default: 20)
    
    Returns:
        Tuple of (page, page_size) with validated values
    """
    if page < 1:
        page = 1
    if page_size < 1:
        page_size = default_page_size
    if page_size > max_page_size:
        page_size = max_page_size
    return page, page_size


def paginate(
    query: Query,
    page: int = 1,
    page_size: int = 20,
    max_page_size: int = 200,
) -> dict:
    """
    Execute paginated query and return structured response.
    
    Args:
        query: SQLAlchemy query object
        page: Page number (1-indexed)
        page_size: Items per page
        max_page_size: Maximum allowed page size
    
    Returns:
        Dict with 'list' (results) and 'pagination' metadata
    """
    page, page_size = validate_pagination(page, page_size, max_page_size)
    
    total = query.count()
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0
    
    items = (
        query
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    
    return {
        "list": items,
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": total_pages,
        }
    }


def apply_filter(
    query: Query,
    field: Any,
    value: Optional[str],
    exact: bool = False,
) -> Query:
    """
    Apply safe LIKE filter with SQL special character escaping.
    
    Prevents SQL injection via LIKE wildcards by escaping %, _, and backslash.
    
    Args:
        query: SQLAlchemy query object
        field: Model field to filter on
        value: Filter value (None or empty string skips filter)
        exact: If True, match exact value; otherwise use contains (LIKE %value%)
    
    Returns:
        Updated query with filter applied (if value provided)
    """
    if not value:
        return query
    
    escaped = (
        value
        .replace("\\", "\\\\")
        .replace("%", r"\%")
        .replace("_", r"\_")
    )
    
    if exact:
        return query.filter(field == escaped)
    
    return query.filter(field.like(f"%{escaped}%"))


def apply_date_filter(
    query: Query,
    field: Any,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> Query:
    """
    Apply date range filter to query.
    
    Args:
        query: SQLAlchemy query object
        field: Date/datetime field to filter on
        start_date: Start of range (inclusive)
        end_date: End of range (inclusive)
    
    Returns:
        Updated query with date filters applied
    """
    if start_date:
        query = query.filter(field >= start_date)
    if end_date:
        query = query.filter(field <= end_date)
    return query
