# app/modules/users/repositories/external_user_repository.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.modules.clients.models.external_user import ExternalUser

class ExternalUserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, external_user_id: int):
        result = await self.db.execute(select(ExternalUser).where(ExternalUser.id == external_user_id))
        return result.scalars().first()

    async def get_by_email(self, client_id: int, email: str):
        result = await self.db.execute(
            select(ExternalUser)
            .where(ExternalUser.client_id == client_id, ExternalUser.email == email)
        )
        return result.scalars().first()

    async def create(self, client_id: int, username: str = None, email: str = None, metadata: dict = None):
        user = ExternalUser(
            client_id=client_id,
            username=username,
            email=email,
            metadata=metadata or {}
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user
