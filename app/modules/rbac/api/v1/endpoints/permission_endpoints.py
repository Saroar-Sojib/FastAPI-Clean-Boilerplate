from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.modules.rbac.dependencies import get_permission_service, require_permission
from app.modules.rbac.schemas.permission_schema import (
    PermissionCreate,
    PermissionResponse,
    PermissionUpdate,
)
from app.modules.rbac.services.permission_service import PermissionService
from app.modules.users.models.user import User

router = APIRouter()


@router.post("/", response_model=PermissionResponse, status_code=status.HTTP_201_CREATED)
async def create_permission(
    payload: PermissionCreate,
    service: PermissionService = Depends(get_permission_service),
    _actor: User = Depends(require_permission("role", "manage")),
):
    return await service.create(payload)


@router.get("/", response_model=List[PermissionResponse])
async def list_permissions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    service: PermissionService = Depends(get_permission_service),
    _actor: User = Depends(require_permission("role", "read")),
):
    return await service.list(skip, limit)


@router.get("/{permission_id}", response_model=PermissionResponse)
async def get_permission(
    permission_id: int,
    service: PermissionService = Depends(get_permission_service),
    _actor: User = Depends(require_permission("role", "read")),
):
    permission = await service.get(permission_id)
    if not permission:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Permission not found")
    return permission


@router.patch("/{permission_id}", response_model=PermissionResponse)
async def update_permission(
    permission_id: int,
    payload: PermissionUpdate,
    service: PermissionService = Depends(get_permission_service),
    _actor: User = Depends(require_permission("role", "manage")),
):
    permission = await service.update(permission_id, payload)
    if not permission:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Permission not found")
    return permission


@router.delete("/{permission_id}")
async def delete_permission(
    permission_id: int,
    service: PermissionService = Depends(get_permission_service),
    _actor: User = Depends(require_permission("role", "manage")),
):
    if not await service.delete(permission_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Permission not found")
    return {"detail": "Permission deleted"}
