"""Seed the default roles + permissions from ``app/modules/rbac/constants.py``.

Idempotent: safe to run many times (missing rows are added, nothing removed).

    python -m scripts.seed_rbac
"""
import asyncio

import app.main  # noqa: F401  load every model so relationships resolve
from app.infrastructure.database import AsyncSessionLocal
from app.modules.rbac.services.resolver import invalidate_user_permissions
from app.modules.rbac.services.seeder import seed_default_rbac
from app.infrastructure.redis import create_redis_client


async def main() -> None:
    async with AsyncSessionLocal() as db:
        summary = await seed_default_rbac(db)
        await db.commit()
    print(
        f"Seeded: {summary['permissions']} permissions, "
        f"{summary['roles']} roles, {summary['grants']} grants added"
    )

    redis = create_redis_client()
    try:
        await invalidate_user_permissions(redis)
    finally:
        await redis.aclose()


if __name__ == "__main__":
    asyncio.run(main())
