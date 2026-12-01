from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class RoleIdsRequest(BaseModel):
    role_ids: List[int] = Field(default_factory=list)


class UserRoleResponse(BaseModel):
    role_id: int
    slug: str
    name: str
    granted_at: datetime
    granted_by: Optional[int]


class UserRolesResponse(BaseModel):
    user_id: int
    roles: List[UserRoleResponse]
