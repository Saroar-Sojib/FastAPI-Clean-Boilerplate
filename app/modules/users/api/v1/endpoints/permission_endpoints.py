from fastapi import APIRouter,HTTPException,Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.infrastructure.database import get_db
from app.modules.users.services.permission_service import PermissionService
from app.modules.users.schemas.permission_schema import (
 PermissionCreate,PermissionUpdate,PermissionResponse
)
from app.core.security import verify_token
router = APIRouter()

def get_permission_service(db: AsyncSession = Depends(get_db)) -> PermissionService:
    return PermissionService(db)

@router.post("/", response_model=PermissionResponse)
async def create_permission(
    data: PermissionCreate,
    service: PermissionService = Depends(get_permission_service),
    user_data: dict = Depends(verify_token)
):
    return await service.create_permission(data)

@router.get("/", response_model=List[PermissionResponse])
async def get_permissions(
    skip: int = 0,
    limit: int = 10,
    service: PermissionService = Depends(get_permission_service),
    user_data: dict = Depends(verify_token)
):
    return await service.get_all_permissions(skip=skip, limit=limit)

@router.get("/{permission_id}", response_model=PermissionResponse)
async def get_permission(
    permission_id: int,
    service: PermissionService = Depends(get_permission_service),
    user_data: dict = Depends(verify_token)
):
    permission = await service.get_permission(permission_id)
    if not permission:
        raise HTTPException(status_code=404, detail="Permission not found")
    return permission

@router.put("/{permission_id}", response_model=PermissionResponse)
async def update_permission(
    permission_id: int,
    data: PermissionUpdate,
    service: PermissionService = Depends(get_permission_service),
    user_data: dict = Depends(verify_token)
):
    permission = await service.update_permission(permission_id, data.dict(exclude_unset=True))
    if not permission:
        raise HTTPException(status_code=404, detail="Permission not found")
    return permission

@router.delete("/{permission_id}", response_model=PermissionResponse)
async def delete_permission(
    permission_id: int,
    service: PermissionService = Depends(get_permission_service),
    user_data: dict = Depends(verify_token)
):
    deleted = await service.delete_permission(permission_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Permission not found")
    return {"detail": "Permission deleted successfully"}