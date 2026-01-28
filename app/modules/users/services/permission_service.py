from app.modules.users.repositories.permission_repository import PermissionRepository
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.users.schemas.permission_schema import PermissionCreate, PermissionResponse

class PermissionService:
    def __init__(self, db: AsyncSession):
        self.repo = PermissionRepository(db)

    async def create_permission(self, payload: PermissionCreate):
        return await self.repo.create_permission(
            name=payload.name,
            description=payload.description
        )

    async def get_permission(self, permission_id: int) -> PermissionResponse | None:
        permission = await self.repo.get_permission_by_id(permission_id)
        if not permission:
            return None
        return PermissionResponse.from_orm(permission)

    async def get_all_permissions(self, skip: int = 0, limit: int = 10) -> list[PermissionResponse]:
        permissions = await self.repo.get_all(skip=skip, limit=limit)
        return [PermissionResponse.from_orm(p) for p in permissions]

    async def update_permission(self, permission_id: int, data: dict) -> PermissionResponse | None:
        permission = await self.repo.get_permission_by_id(permission_id)
        if not permission:
            return None
        updated_permission = await self.repo.update(permission, data)
        return PermissionResponse.from_orm(updated_permission)

    async def delete_permission(self, permission_id: int) -> bool:
        permission = await self.repo.get_permission_by_id(permission_id)
        if not permission:
            return False
        await self.repo.delete(permission)
        return True
