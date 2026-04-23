from pydantic import BaseModel, Field
from typing import Generic, TypeVar, Optional, List

T = TypeVar('T')


class PageParams(BaseModel):
    """Pagination parameters."""
    page: int = Field(default=1, ge=1, description="Page number")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")


class PageResponse(BaseModel, Generic[T]):
    """Paginated response wrapper."""
    list: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int


class ApiResponse(BaseModel, Generic[T]):
    """Standard API response."""
    code: int = 200
    message: str = "success"
    data: Optional[T] = None
    timestamp: int = Field(default_factory=lambda: int(__import__('time').time()))


class ListDataResponse(BaseModel, Generic[T]):
    """List data response with pagination."""
    list: List[T]
    pagination: dict
