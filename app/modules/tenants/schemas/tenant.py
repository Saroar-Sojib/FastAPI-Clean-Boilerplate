from pydantic import BaseModel

class TenantCreate(BaseModel):
    name: str
    slug: str

class TenantOut(BaseModel):
    id: int
    name: str
    slug: str
    is_active: bool

    class Config:
        orm_mode = True

class TenantUpdate(BaseModel):
    name: str | None = None
    slug: str | None = None
    is_active: bool | None = None
