"""Unit tests for the RBAC resolver and the default catalog.

No database or Redis needed: DB lookups are stubbed and Redis is an
in-memory fake. Runs under pytest without any async plugin.
"""
import asyncio

from app.modules.rbac import constants as c
from app.modules.rbac.services import resolver as resolver_mod
from app.modules.rbac.services.resolver import (
    PermissionResolver,
    invalidate_user_permissions,
)


class FakeRedis:
    def __init__(self, broken: bool = False):
        self.store: dict[str, str] = {}
        self.broken = broken

    def _check(self):
        if self.broken:
            raise ConnectionError("redis down")

    async def get(self, key):
        self._check()
        return self.store.get(key)

    async def set(self, key, value, ex=None):
        self._check()
        self.store[key] = value

    async def delete(self, key):
        self._check()
        self.store.pop(key, None)

    async def scan_iter(self, match):
        self._check()
        prefix = match.rstrip("*")
        for key in list(self.store):
            if key.startswith(prefix):
                yield key


def make_resolver(redis=None, *, super_admin=False, perms=None):
    """Resolver whose DB lookups are stubbed; counts DB hits."""
    r = PermissionResolver(db=None, redis=redis)
    r.db_hits = 0

    async def _is_super_admin(user_id):
        r.db_hits += 1
        return super_admin

    async def _permissions_for_user(user_id):
        return set(perms or set())

    r._is_super_admin = _is_super_admin
    r._permissions_for_user = _permissions_for_user
    return r


def run(coro):
    return asyncio.run(coro)


# --- resolver ---------------------------------------------------------------

def test_super_admin_gets_wildcard_and_passes_everything():
    r = make_resolver(super_admin=True)
    assert run(r.resolve_set(1)) == {c.WILDCARD}
    assert run(r.has(1, "anything", "at_all"))


def test_regular_user_only_has_granted_pairs():
    r = make_resolver(perms={("user", "read")})
    assert run(r.has(1, "user", "read"))
    assert not run(r.has(1, "user", "delete"))
    assert not run(r.has(1, "role", "manage"))


def test_no_roles_means_no_access():
    r = make_resolver(perms=set())
    assert not run(r.has(1, "user", "read"))


def test_result_is_cached_in_redis():
    redis = FakeRedis()
    r = make_resolver(redis, perms={("file", "create")})
    run(r.resolve_set(7))
    run(r.resolve_set(7))
    assert r.db_hits == 1
    assert "perms:u7" in redis.store


def test_invalidate_one_user():
    redis = FakeRedis()
    redis.store.update({"perms:u1": "[]", "perms:u2": "[]", "other": "x"})
    run(invalidate_user_permissions(redis, 1))
    assert set(redis.store) == {"perms:u2", "other"}


def test_invalidate_all_users_keeps_unrelated_keys():
    redis = FakeRedis()
    redis.store.update({"perms:u1": "[]", "perms:u2": "[]", "auth:revoked:x": "1"})
    run(invalidate_user_permissions(redis))
    assert set(redis.store) == {"auth:revoked:x"}


def test_redis_down_falls_back_to_db():
    r = make_resolver(FakeRedis(broken=True), perms={("user", "read")})
    assert run(r.has(1, "user", "read"))
    assert not run(r.has(1, "user", "delete"))
    run(invalidate_user_permissions(FakeRedis(broken=True)))  # must not raise


def test_corrupt_cache_entry_is_ignored():
    redis = FakeRedis()
    redis.store[resolver_mod._cache_key(3)] = "not json"
    r = make_resolver(redis, perms={("file", "read")})
    assert run(r.has(3, "file", "read"))


# --- default catalog invariants ---------------------------------------------

def test_admin_cannot_manage_roles():
    assert ("role", "manage") not in c.ROLE_GRANTS["admin"]
    assert ("role", "read") in c.ROLE_GRANTS["admin"]


def test_auditor_is_read_only():
    assert c.ROLE_GRANTS["auditor"]
    assert all(action == "read" for _, action in c.ROLE_GRANTS["auditor"])


def test_every_grant_exists_in_catalog():
    for slug, grants in c.ROLE_GRANTS.items():
        assert grants <= c.ALL_PERMISSIONS, slug


def test_every_default_role_has_grants_and_catalog_has_no_duplicates():
    assert {slug for slug, _, _ in c.DEFAULT_ROLES} == set(c.ROLE_GRANTS)
    pairs = [(r, a) for r, a, _ in c.DEFAULT_PERMISSIONS]
    assert len(pairs) == len(set(pairs))
