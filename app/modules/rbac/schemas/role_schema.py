from typing import List, Optional

from pydantic import BaseModel, Field

from app.modules.rbac.schemas.permission_schema import PermissionResponse


class RoleCreate(BaseModel):
    slug: str = Field(max_length=64, pattern=r"^[a-z][a-z0-9_]*$")
    name: str = Field(max_length=120)
    description: Optional[str] = Field(default=None, max_length=255)
    permission_ids: List[int] = Field(default_factory=list)


class RoleUpdate(BaseModel):
    """``permission_ids`` replaces the role's whole permission list when given.
    ``slug`` can only be changed on non-system roles."""

    slug: Optional[str] = Field(default=None, max_length=64, pattern=r"^[a-z][a-z0-9_]*$")
    name: Optional[str] = Field(default=None, max_length=120)
    description: Optional[str] = Field(default=None, max_length=255)
    is_active: Optional[bool] = None
    permission_ids: Optional[List[int]] = None


class RoleResponse(BaseModel):
    id: int
    slug: str
    name: str
    description: Optional[str]
    is_system: bool
    is_active: bool
    permissions: List[PermissionResponse]

    model_config = {"from_attributes": True}
