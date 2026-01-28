from pydantic import BaseModel
from typing import Optional

class ChatMessageResponse(BaseModel):
    id: int
    session_id: Optional[int] = None
    role: Optional[str] = None
    content: Optional[str] = None
    tokens: Optional[int] = None

    model_config = {
        "from_attributes": True
    }