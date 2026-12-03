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


class UserListResponse(BaseModel):
    data: List[UserResponse]
    page: int
    page_size: int
    total: int
