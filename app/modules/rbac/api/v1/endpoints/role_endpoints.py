from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.modules.rbac.dependencies import get_role_service, require_permission
from app.modules.rbac.schemas.role_schema import RoleCreate, RoleResponse, RoleUpdate
from app.modules.rbac.services.role_service import RoleService
from app.modules.users.models.user import User

router = APIRouter()


@router.post("/", response_model=RoleResponse, status_code=status.HTTP_201_CREATED)
async def create_role(
    payload: RoleCreate,
    service: RoleService = Depends(get_role_service),
    _actor: User = Depends(require_permission("role", "manage")),
):
    return await service.create(payload)


@router.get("/", response_model=List[RoleResponse])
async def list_roles(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    service: RoleService = Depends(get_role_service),
    _actor: User = Depends(require_permission("role", "read")),
):
    return await service.list(skip, limit)


@router.get("/{role_id}", response_model=RoleResponse)
async def get_role(
    role_id: int,
    service: RoleService = Depends(get_role_service),
    _actor: User = Depends(require_permission("role", "read")),
):
    role = await service.get(role_id)
    if not role:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Role not found")
    return role


@router.patch("/{role_id}", response_model=RoleResponse)
async def update_role(
    role_id: int,
    payload: RoleUpdate,
    service: RoleService = Depends(get_role_service),
    _actor: User = Depends(require_permission("role", "manage")),
):
    role = await service.update(role_id, payload)
    if not role:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Role not found")
    return role


@router.delete("/{role_id}")
async def delete_role(
    role_id: int,
    service: RoleService = Depends(get_role_service),
    _actor: User = Depends(require_permission("role", "manage")),
):
    if not await service.delete(role_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Role not found")
    return {"detail": "Role deleted"}
