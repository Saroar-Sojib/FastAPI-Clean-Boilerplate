from typing import Optional

from pydantic import BaseModel, Field

# lowercase identifiers, e.g. "user", "chat_session"
_IDENT = r"^[a-z][a-z0-9_]*$"


class PermissionCreate(BaseModel):
    resource: str = Field(max_length=100, pattern=_IDENT)
    action: str = Field(max_length=50, pattern=_IDENT)
    name: str = Field(max_length=255)
    description: Optional[str] = Field(default=None, max_length=255)


class PermissionUpdate(BaseModel):
    """resource/action are the permission's identity and cannot change."""

    name: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = Field(default=None, max_length=255)
    is_active: Optional[bool] = None


class PermissionResponse(BaseModel):
    id: int
    resource: str
    action: str
    code: str
    name: str
    description: Optional[str]
    is_active: bool

    model_config = {"from_attributes": True}
