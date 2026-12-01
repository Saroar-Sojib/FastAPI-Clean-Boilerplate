from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.database import get_db
from app.modules.clients.services.client_service import ClientService
from app.modules.rbac.dependencies import require_permission
from app.modules.users.models.user import User
from app.modules.clients.schemas.client_schema import (
    ClientCreateSchema,
    ClientUpdateSchema,
    ClientResponseSchema
)

router = APIRouter(prefix="/clients", tags=["Clients"])
def get_client_service(db: AsyncSession = Depends(get_db)) -> ClientService:
    return ClientService(db)

@router.post("", status_code=201)
async def create_client(
    payload: ClientCreateSchema,
    user: User = Depends(require_permission("client", "create")),
    service: ClientService = Depends(get_client_service)
):
    try:
        client, api_key = await service.create_client(user.id, payload)
        return {
            "client": ClientResponseSchema.from_orm(client),
            "api_key": api_key
        }
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/me", response_model=ClientResponseSchema)
async def get_my_client(
    user: User = Depends(require_permission("client", "read")),
    service: ClientService = Depends(get_client_service)
):
    return await service.get_client_by_user_id(user.id)


@router.put("/{client_id}", response_model=ClientResponseSchema)
async def update_client(
    client_id: int,
    payload: ClientUpdateSchema,
    service: ClientService = Depends(get_client_service),
    _actor: User = Depends(require_permission("client", "update")),
):
    return await service.update_client(client_id, payload)


@router.delete("/{client_id}")
async def delete_client(
    client_id: int,
    service: ClientService = Depends(get_client_service),
    _actor: User = Depends(require_permission("client", "delete")),
):
    await service.delete_client(client_id)
    return {"message": "deleted"}


@router.post("/rotate-key")
async def rotate_api_key(
    client_id: int,
    service: ClientService = Depends(get_client_service),
    _actor: User = Depends(require_permission("client", "update")),
):
    new_key = await service.rotate_api_key(client_id)
    return {"api_key": new_key}
