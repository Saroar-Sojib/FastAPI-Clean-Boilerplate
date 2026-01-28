from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.users.repositories.role_repository import RoleRepository
from app.modules.users.schemas.role_schema import RoleCreate, RoleUpdate, RoleResponse

class RoleService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = RoleRepository(db)

    async def create_role(self, payload: RoleCreate) -> RoleResponse:
        role = await self.repo.create(
            name=payload.name,
            description=payload.description,
            permission_ids=payload.permission_ids,
        )
        return RoleResponse.from_orm(role)

    async def get_role(self, role_id: int) -> RoleResponse | None:
        role = await self.repo.get_by_id(role_id)
        if not role:
            return None
        return RoleResponse.from_orm(role)

    async def list_roles(self, skip: int = 0, limit: int = 10) -> list[RoleResponse]:
        roles = await self.repo.get_all(skip=skip, limit=limit)
        return [RoleResponse.from_orm(role) for role in roles]

    async def update_role(self, role_id: int, payload: RoleUpdate) -> RoleResponse | None:
        role = await self.repo.get_by_id(role_id)
        if not role:
            return None
        updated_role = await self.repo.update(role, payload.model_dump(exclude_unset=True))
        return RoleResponse.from_orm(updated_role)

    async def delete_role(self, role_id: int) -> bool:
        role = await self.repo.get_by_id(role_id)
        if not role:
            return False
        await self.repo.delete(role)
        return True
