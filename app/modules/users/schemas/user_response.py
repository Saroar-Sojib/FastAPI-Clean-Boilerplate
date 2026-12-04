from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class UserResponse(BaseModel):
    id: int
    email: str
    username: str | None
    full_name: str | None
    is_active: bool
    email_verified_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class UserDetailResponse(UserResponse):
    """Single-user view: same shape as ``/auth/me``."""

    roles: List[str]
    # "resource:action" strings; ["*:*"] for super_admin
    permissions: List[str]


class UserListResponse(BaseModel):
    data: List[UserResponse]
    page: int
    page_size: int
    total: int
