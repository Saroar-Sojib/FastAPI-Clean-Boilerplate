from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.modules.clients.models.client import Client

class ClientRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, client_id: int):
        res = await self.db.execute(
            select(Client).where(Client.id == client_id)
        )
        return res.scalar_one_or_none()

    async def get_by_api_key_hash(self, api_key_hash: str):
        result = await self.db.execute(select(Client).where(Client.api_key_hash == api_key_hash))
        return result.scalars().first()

    async def get_by_user_id(self, user_id: int):
        res = await self.db.execute(
            select(Client).where(Client.user_id == user_id)
        )
        return res.scalar_one_or_none()

    async def create(self, client: Client):
        self.db.add(client)
        await self.db.commit()
        await self.db.refresh(client)
        return client

    async def update(self, client: Client):
        await self.db.commit()
        await self.db.refresh(client)
        return client

    async def delete(self, client: Client):
        await self.db.delete(client)
        await self.db.commit()
