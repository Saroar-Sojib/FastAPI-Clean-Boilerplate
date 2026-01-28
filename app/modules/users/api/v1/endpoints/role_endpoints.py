from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.infrastructure.database import get_db
from app.modules.users.schemas.role_schema import RoleCreate, RoleResponse, RoleUpdate
from app.modules.users.services.role_service import RoleService
from app.core.security import verify_token

router = APIRouter()
def get_role_service(db: AsyncSession = Depends(get_db)) -> RoleService:
    return RoleService(db)

@router.post("/", response_model=RoleResponse)
async def create_role(
    payload: RoleCreate,
    service: RoleService = Depends(get_role_service),
    user_data: dict = Depends(verify_token)
):
    return await service.create_role(payload)

@router.get("/{role_id}", response_model=RoleResponse)
async def get_role(
    role_id: int,
    service: RoleService = Depends(get_role_service),
    user_data: dict = Depends(verify_token)
):
    role = await service.get_role(role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    return role

@router.get("/", response_model=List[RoleResponse])
async def list_roles(
    skip: int = 0,
    limit: int = 10,
    service: RoleService = Depends(get_role_service),
    user_data: dict = Depends(verify_token)
):
    return await service.list_roles(skip=skip, limit=limit)

@router.put("/{role_id}", response_model=RoleResponse)
async def update_role(
    role_id: int,
    payload: RoleUpdate,
    service: RoleService = Depends(get_role_service),
    user_data: dict = Depends(verify_token)
):
    role = await service.update_role(role_id, payload)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    return role

@router.delete("/{role_id}")
async def delete_role(
    role_id: int,
    service: RoleService = Depends(get_role_service),
    user_data: dict = Depends(verify_token)
):
    success = await service.delete_role(role_id)
    if not success:
        raise HTTPException(status_code=404, detail="Role not found")
    return {"detail": "Role deleted successfully"}
