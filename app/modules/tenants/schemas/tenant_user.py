from pydantic import BaseModel
from app.modules.tenants.enum.tenants_enum import TenantRoleEnum

class TenantUserCreate(BaseModel):
    user_id: int
    role: TenantRoleEnum

class TenantUserUpdate(BaseModel):
    role: TenantRoleEnum

class TenantUserOut(BaseModel):
    user_id: int
    role: TenantRoleEnum

    class Config:
        orm_mode = True
