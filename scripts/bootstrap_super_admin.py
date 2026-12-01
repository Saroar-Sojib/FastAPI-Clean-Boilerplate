"""Give a user the super_admin role (seeds the RBAC catalog first).

    python -m scripts.bootstrap_super_admin admin@example.com
    python -m scripts.bootstrap_super_admin admin@example.com --password 'S3cret!pass'

Without --password the user must already exist (e.g. via /auth/signup).
With --password a missing user is created with that password.
"""
import argparse
import asyncio
import sys

import app.main  # noqa: F401  load every model so relationships resolve
from app.infrastructure.database import AsyncSessionLocal
from app.infrastructure.redis import create_redis_client
from app.modules.rbac.constants import SUPER_ADMIN
from app.modules.rbac.repositories.role_repository import RoleRepository
from app.modules.rbac.repositories.user_role_repository import UserRoleRepository
from app.modules.rbac.services.resolver import invalidate_user_permissions
from app.modules.rbac.services.seeder import seed_default_rbac
from app.modules.users.repositories.user_repository import UserRepository
from app.modules.users.services.password_service import hash_password


async def main(email: str, password: str | None) -> None:
    async with AsyncSessionLocal() as db:
        await seed_default_rbac(db)

        users = UserRepository(db)
        user = await users.get_by_email(email)
        if user is None:
            if not password:
                sys.exit(f"User {email} not found. Sign up first, or pass --password.")
            if len(password) < 8:
                sys.exit("Password must be at least 8 characters.")
            user = await users.create(
                email=email, hashed_password=await hash_password(password), commit=False
            )
            print(f"+ created user {email}")
        elif not user.is_active:
            user.is_active = True
            print(f"~ re-activated user {email}")

        role = await RoleRepository(db).get_by_slug(SUPER_ADMIN)
        assignments = UserRoleRepository(db)
        if role.id not in await assignments.role_ids_for_user(user.id):
            await assignments.add(user.id, role.id, granted_by=None)
        await db.commit()
        user_id = user.id

    redis = create_redis_client()
    try:
        await invalidate_user_permissions(redis, user_id)
    finally:
        await redis.aclose()
    print(f"{email} is now {SUPER_ADMIN}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("email")
    parser.add_argument("--password", default=None)
    args = parser.parse_args()
    asyncio.run(main(args.email, args.password))
