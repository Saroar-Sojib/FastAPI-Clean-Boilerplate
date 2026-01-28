from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware

import app.infrastructure.audit_events # noqa     # timestamps: create_uid/write_uid
import app.modules.audit.events.audit_log_events  # audit log: CREATE/UPDATE/DELETE

from app.core.dependencies import set_user_context
from app.core.config import settings
from app.modules.users.api.v1.router import router as users_router
from app.modules.audit.api.v1.router import router as audit_log_router
from app.modules.file_storage_management.api.v1.router import router as minio_router
from app.core.exception_handlers import register_exception_handlers
from app.modules.clients.api.v1.router import router as client_router
from app.modules.chat_management.api.v1.router import router as chat_management_router
app = FastAPI(
    title=settings.PROJECT_NAME,
    debug=settings.DEBUG,
    dependencies=[Depends(set_user_context)]
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(users_router)
app.include_router(client_router)
app.include_router(audit_log_router)
app.include_router(minio_router)
app.include_router(chat_management_router)

register_exception_handlers(app)
@app.get("/")
def root():
    return {
        "message": f"{settings.PROJECT_NAME} is running"
    }
