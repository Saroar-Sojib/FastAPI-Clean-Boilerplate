from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

import app.infrastructure.audit_events  # noqa: F401  timestamps: create_uid/write_uid
import app.modules.audit.events.audit_log_events  # noqa: F401  audit log: CREATE/UPDATE/DELETE

from app.core.config import settings
from app.core.dependencies import set_user_context
from app.core.exception_handlers import register_exception_handlers
from app.infrastructure.redis import create_redis_client
from app.modules.audit.api.v1.router import router as audit_log_router
from app.modules.auth.api.v1.router import router as auth_router
from app.modules.chat_management.api.v1.router import router as chat_management_router
from app.modules.clients.api.v1.router import router as client_router
from app.modules.file_storage_management.api.v1.router import router as minio_router
from app.modules.rbac.api.v1.router import router as rbac_router
from app.modules.users.api.v1.router import router as users_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Used by the permission cache and the token denylist (both best-effort).
    app.state.redis = create_redis_client()
    try:
        yield
    finally:
        await app.state.redis.aclose()


app = FastAPI(
    title=settings.PROJECT_NAME,
    debug=settings.DEBUG,
    lifespan=lifespan,
    dependencies=[Depends(set_user_context)],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(rbac_router)
app.include_router(client_router)
app.include_router(audit_log_router)
app.include_router(minio_router)
app.include_router(chat_management_router)

register_exception_handlers(app)


@app.get("/")
def root():
    return {"message": f"{settings.PROJECT_NAME} is running"}
