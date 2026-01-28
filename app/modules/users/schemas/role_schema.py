from pydantic import BaseModel
from typing import List,Optional

class PermissionResponse(BaseModel):
    id: int
    name: str

    model_config = {
        "from_attributes": True
    }

class RoleBase(BaseModel):
    name: str
    description: Optional[str] = None

class RoleCreate(RoleBase):
    permission_ids: Optional[List[int]] = None
    pass

class RoleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    permission_ids: Optional[List[int]] = None

class RoleResponse(RoleBase):
    id: int
    permissions: List[PermissionResponse]


    model_config = {
        "from_attributes": True
    }