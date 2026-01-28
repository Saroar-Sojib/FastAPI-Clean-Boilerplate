import secrets, hashlib
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.clients.models.client import Client
from app.modules.clients.repositories.client_repositories import ClientRepository


class ClientService:

    def __init__(self, db: AsyncSession):
        self.repo = ClientRepository(db)

    async def create_client(self, user_id: int, data):
        if await self.repo.get_by_user_id(user_id):
            raise ValueError("Client already exists")

        raw_key = secrets.token_hex(32)
        key_hash = hashlib.sha256(raw_key.encode()).hexdigest()

        client = Client(
            user_id=user_id,
            company_name=data.company_name,
            company_email=data.company_email,
            company_website=data.company_website,
            api_key_hash=key_hash,
            trial_ends_at=datetime.utcnow() + timedelta(days=14),
            subscription_status="trial"
        )

        client = await self.repo.create(client)
        return client, raw_key

    async def get_my_client(self, client_id: int):
        client = await self.repo.get_by_id(client_id)
        if not client:
            raise ValueError("Client not found")
        return client

    async def get_client_by_user_id(self, user_id: int):
        client = await self.repo.get_by_user_id(user_id)
        if not client:
            raise ValueError("Client not found")
        return client

    async def update_client(self, client_id: int, data):
        client = await self.get_my_client(client_id)

        for field, value in data.dict(exclude_unset=True).items():
            setattr(client, field, value)

        return await self.repo.update(client)

    async def delete_client(self, client_id: int):
        client = await self.get_my_client(client_id)
        return await self.repo.delete(client)

    async def rotate_api_key(self, client_id: int):
        client = await self.get_my_client(client_id)

        raw_key = secrets.token_hex(32)
        client.api_key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
        client.api_key_last_rotated_at = datetime.utcnow()

        await self.repo.update(client)
        return raw_key
