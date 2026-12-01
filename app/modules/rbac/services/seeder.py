"""Idempotent seed of the default roles + permissions (see ``constants.py``).

Safe to run any number of times:
  * missing permissions / roles are created (soft-deleted ones are revived);
  * missing grants from ``ROLE_GRANTS`` are added to the system roles;
  * nothing is ever removed, so grants an admin added by hand survive.
"""
from __future__ import annotations

from sqlalchemy import insert, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.rbac.constants import DEFAULT_PERMISSIONS, DEFAULT_ROLES, ROLE_GRANTS
from app.modules.rbac.models.permission import Permission, role_permission
from app.modules.rbac.models.role import Role


async def seed_default_rbac(db: AsyncSession) -> dict[str, int]:
    """Seed into ``db`` and flush. The caller commits."""
    created = {"permissions": 0, "roles": 0, "grants": 0}

    # Permissions, keyed by (resource, action)
    perms: dict[tuple[str, str], Permission] = {
        (p.resource, p.action): p
        for p in (await db.execute(select(Permission))).scalars().all()
    }
    for resource, action, name in DEFAULT_PERMISSIONS:
        perm = perms.get((resource, action))
        if perm is None:
            perm = Permission(resource=resource, action=action, name=name)
            db.add(perm)
            perms[(resource, action)] = perm
            created["permissions"] += 1
        elif perm.deleted_at is not None:
            perm.deleted_at = None
            perm.is_active = True
            created["permissions"] += 1

    # Roles, keyed by slug
    roles: dict[str, Role] = {
        r.slug: r for r in (await db.execute(select(Role))).scalars().all()
    }
    for slug, name, description in DEFAULT_ROLES:
        role = roles.get(slug)
        if role is None:
            role = Role(slug=slug, name=name, description=description, is_system=True)
            db.add(role)
            roles[slug] = role
            created["roles"] += 1
        else:
            if role.deleted_at is not None:
                role.deleted_at = None
                role.is_active = True
                created["roles"] += 1
            role.is_system = True

    await db.flush()  # assign ids

    # Grants: insert only the missing (role_id, permission_id) pairs
    existing = {
        (row.role_id, row.permission_id)
        for row in (await db.execute(select(role_permission))).all()
    }
    missing = [
        {"role_id": roles[slug].id, "permission_id": perms[key].id}
        for slug, keys in ROLE_GRANTS.items()
        for key in keys
        if (roles[slug].id, perms[key].id) not in existing
    ]
    if missing:
        await db.execute(insert(role_permission), missing)
        created["grants"] = len(missing)

    await db.flush()
    return created
