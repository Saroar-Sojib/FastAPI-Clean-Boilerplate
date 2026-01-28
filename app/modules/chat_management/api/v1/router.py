from fastapi import APIRouter,Depends
from app.core.security import verify_token
from app.modules.chat_management.api.v1.endpoints.llm_gateway_endpoints import router as llm_gateway_router
from app.modules.chat_management.api.v1.endpoints.chat_message_endpoints import router as chat_message_router
from app.core.config import settings
router = APIRouter()

router.include_router(llm_gateway_router,prefix=f"{settings.API_V1_PREFIX}",dependencies=[Depends(verify_token)])
router.include_router(chat_message_router,prefix=f"{settings.API_V1_PREFIX}",dependencies=[Depends(verify_token)])