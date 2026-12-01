from typing import List

from pydantic import BaseModel


class UserResponse(BaseModel):
    id: int
    email: str
    username: str | None
    full_name: str | None
    is_active: bool

    model_config = {"from_attributes": True}


class UserListResponse(BaseModel):
    data: List[UserResponse]
    page: int
    page_size: int
    total: int
