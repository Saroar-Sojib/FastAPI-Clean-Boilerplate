from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.modules.rbac.dependencies import require_permission
from app.modules.users.dependencies.dependencies import (
    get_user_admin_service,
    get_user_service,
)
from app.modules.users.models.user import User
from app.modules.users.schemas.user_request import (
    PasswordResetRequest,
    UserCreate,
    UserUpdate,
)
from app.modules.users.schemas.user_response import (
    UserDetailResponse,
    UserListResponse,
    UserResponse,
)
from app.modules.users.services.user_admin_service import UserAdminService
from app.modules.users.services.user_service import UserService

router = APIRouter()


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreate,
    service: UserAdminService = Depends(get_user_admin_service),
    _actor: User = Depends(require_permission("user", "create")),
):
    return await service.create_user(payload)


@router.get("/", response_model=UserListResponse)
async def list_users(
    is_active: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    service: UserService = Depends(get_user_service),
    _actor: User = Depends(require_permission("user", "read")),
):
    return await service.list_users(is_active, page, page_size)


@router.get("/{user_id}", response_model=UserDetailResponse)
async def get_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
    _actor: User = Depends(require_permission("user", "read")),
):
    user = await service.get_detail(user_id)
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    return user


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    payload: UserUpdate,
    service: UserAdminService = Depends(get_user_admin_service),
    actor: User = Depends(require_permission("user", "update")),
):
    if user_id == actor.id and payload.is_active is False:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "You cannot deactivate yourself")
    user = await service.update_user(user_id, payload)
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    return user


@router.delete("/{user_id}")
async def delete_user(
    user_id: int,
    service: UserAdminService = Depends(get_user_admin_service),
    actor: User = Depends(require_permission("user", "delete")),
):
    if user_id == actor.id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "You cannot delete yourself")
    if not await service.delete_user(user_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    return {"detail": "User deleted"}


@router.post("/{user_id}/reset-password")
async def reset_password(
    user_id: int,
    payload: PasswordResetRequest,
    service: UserAdminService = Depends(get_user_admin_service),
    _actor: User = Depends(require_permission("user", "update")),
):
    if not await service.reset_password(user_id, payload.new_password):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    return {"detail": "Password reset; existing sessions revoked"}
