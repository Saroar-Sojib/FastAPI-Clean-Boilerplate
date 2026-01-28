from pydantic import BaseModel
from typing import Optional
class LLMRequestSchema(BaseModel):
    session_id: Optional[int] = None
    message: str
    message_type: str = "text"
    client_id: Optional[int] = None
    external_user_id: Optional[int] = None
    external_user_email: Optional[str] = None
    external_user_username: Optional[str] = None
    model: str = "gemini-pro"