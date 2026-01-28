from pydantic import BaseModel, EmailStr
from typing import Optional,List

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    user_name: str
    full_name: str | None

class UserUpdate(BaseModel):
    email: Optional[str] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    role_ids: Optional[List[int]] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str
