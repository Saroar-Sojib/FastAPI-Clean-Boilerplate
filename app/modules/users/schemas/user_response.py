from pydantic import BaseModel
from typing import List

class PermissionResponse(BaseModel):
    id: int
    name: str
    model_config = {
        "from_attributes": True
    }

class RoleResponse(BaseModel):
    id: int
    name: str
    permissions: List[PermissionResponse]
    model_config = {
        "from_attributes": True
    }

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str | None
    username: str | None
    is_active: bool
    roles: List[RoleResponse]

    model_config = {
        "from_attributes": True
    }

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
