from pydantic import BaseModel, Field
from typing import Generic, TypeVar, Optional
from datetime import datetime

T = TypeVar('T')


class PaginationResponse(BaseModel):
    page: int
    page_size: int
    total: int
    total_pages: int


class BaseFilter(BaseModel):
    is_active: Optional[bool] = None
    page: int = 1
    page_size: int = 10


class BaseCreateSchema(BaseModel):
    pass


class BaseUpdateSchema(BaseModel):
    pass


class BaseResponseSchema(BaseModel):
    id: int
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True