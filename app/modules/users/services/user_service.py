from datetime import datetime
from fastapi import HTTPException, status

from app.modules.users.repositories.user_repository import UserRepository
from app.modules.users.repositories.token_blacklist_repository import TokenBlacklistRepository
from app.modules.users.services.password_service import hash_password, verify_password
from app.core.security import create_access_token, create_refresh_token, decode_token
from sqlalchemy.ext.asyncio import AsyncSession


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = UserRepository(db)
        self.token_repo = TokenBlacklistRepository(db)

    async def signup(self, email: str, password: str, username: str = None, full_name: str = None):
        hashed = await hash_password(password)

        if email and await self.repo.exists_by_email(email, 0):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )

        if username and await self.repo.exists_by_username(username, 0):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already exists"
            )

        user = await self.repo.create(
            email=email,
            username=username,
            full_name=full_name,
            hashed_password=hashed
        )
        return await self.repo.get_by_id(user.id)

    async def signin(self, email: str, password: str):
        user = await self.repo.get_by_email(email)
        if not user or not await verify_password(password, user.hashed_password):
            return None

        access = create_access_token(str(user.id))
        refresh = create_refresh_token(str(user.id))

        return {"access_token": access, "refresh_token": refresh}

    async def logout(self, token: str) -> bool:
        payload = decode_token(token)
        jti = payload.get("jti")
        token_type = payload.get("type")
        exp_timestamp = payload.get("exp")
        user_id = payload.get("sub")

        if not jti or not token_type or not exp_timestamp:
            return False

        expires_at = datetime.utcfromtimestamp(exp_timestamp)

        await self.token_repo.add(
            jti=jti,
            token_type=token_type,
            expires_at=expires_at,
            user_id=int(user_id)
        )
        return True

    async def get_by_id(self, user_id: int):
        return await self.repo.get_by_id(user_id)

    async def list_users(self,is_active, page: int = 1, page_size: int = 10):
        if is_active is None:
            is_active = True
        skip = (page - 1) * page_size
        users = await self.repo.get_user_list(is_active,skip=skip, limit=page_size)
        total = await self.repo.get_total_user_count()

        return {
            "data": users,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total
            }
        }

    async def get_user_with_role(self, user_id: int):
        user = await self.repo.get_by_id(user_id)
        return user

    async def update_user(self, user_id: int, payload):
        user = await self.repo.get_by_id(user_id)
        if not user:
            return None

        data = payload.model_dump(exclude_unset=True, exclude={"role_ids"})

        if "email" in data and await self.repo.exists_by_email(data["email"], user_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )

        if "username" in data and await self.repo.exists_by_username(data["username"], user_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already exists"
            )

        user = await self.repo.update(user, data)
        return user

    async def delete_user(self, user_id: int) -> bool:
        user = await self.repo.get_by_id(user_id)  # fetch user
        if not user:
            return False

        user.is_active = False
        self.db.add(user)
        await self.db.commit()
        return True

    async def assign_roles(self, user_id: int, role_ids: list[int]):
        user = await self.repo.get_by_id(user_id)
        if not user:
            return None
        return await self.repo.assign_roles(user, role_ids)

    async def unassign_roles(self, user_id: int):
        user = await self.repo.get_by_id(user_id)
        if not user:
            return None
        return await self.repo.unassign_roles(user)

    async def auth(self, email: str, password: str, username=None, full_name=None):
        user = await self.repo.get_by_email(email)

        if user:
            if not await verify_password(password, user.hashed_password):
                return None
        else:
            if username and await self.repo.exists_by_username(username, 0):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username already exists"
                )
            hashed = await hash_password(password)
            user = await self.repo.create(
                email=email,
                username=username,
                full_name=full_name,
                hashed_password=hashed
            )

        return {
            "access_token": create_access_token(str(user.id)),
            "refresh_token": create_refresh_token(str(user.id))
        }
