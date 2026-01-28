from fastapi import Depends
from app.core.user_context import current_user_id
from app.core.security import get_current_user_id

async def set_user_context(
    user_id: int | None = Depends(get_current_user_id),
):
    current_user_id.set(user_id)