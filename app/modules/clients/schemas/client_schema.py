from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class ClientCreateSchema(BaseModel):
    company_name: str
    company_email: EmailStr
    company_website: Optional[str] = None


class ClientUpdateSchema(BaseModel):
    company_name: Optional[str] = None
    company_email: Optional[EmailStr] = None
    company_website: Optional[str] = None
    plan_type: Optional[str] = None
    is_active: Optional[bool] = None


class ClientResponseSchema(BaseModel):
    id: int
    company_name: Optional[str] = None
    company_email: Optional[str] = None
    plan_type: Optional[str] = None
    subscription_status: Optional[str] = None
    api_key_hash: Optional[str] = None
    api_key_last_rotated_at: Optional[datetime] = None
    is_active: bool

    model_config = {
        "from_attributes": True
    }
