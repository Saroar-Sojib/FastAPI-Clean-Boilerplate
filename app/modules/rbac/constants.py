"""Default RBAC catalog (single tenant).

Permissions are ``(resource, action)`` pairs. When you add a guarded endpoint
with a new pair, add it to ``DEFAULT_PERMISSIONS`` and re-run
``python -m scripts.seed_rbac`` (idempotent).
"""

# The bypass role: the resolver gives it the ("*", "*") wildcard, so it never
# needs new permissions granted explicitly.
SUPER_ADMIN = "super_admin"

# Role given to every self-registered user (POST /auth/signup).
DEFAULT_USER_ROLE = "user"

WILDCARD = ("*", "*")

# (slug, display name, description)
DEFAULT_ROLES: list[tuple[str, str, str]] = [
    (SUPER_ADMIN, "Super Admin", "Full access, including role management"),
    ("admin", "Admin", "Full operational access, cannot manage roles"),
    ("auditor", "Auditor", "Read-only access to everything"),
    (DEFAULT_USER_ROLE, "User", "Self-service access for registered users"),
]

# (resource, action, display name)
DEFAULT_PERMISSIONS: list[tuple[str, str, str]] = [
    ("user", "read", "Read users"),
    ("user", "create", "Create users"),
    ("user", "update", "Update users / reset passwords"),
    ("user", "delete", "Delete users"),
    ("role", "read", "Read roles, permissions and assignments"),
    ("role", "manage", "Manage roles, permissions and assignments"),
    ("audit", "read", "Read audit log"),
    ("file", "read", "Read files"),
    ("file", "create", "Upload files"),
    ("file", "delete", "Delete files"),
    ("client", "read", "Read API clients"),
    ("client", "create", "Create API clients"),
    ("client", "update", "Update API clients / rotate keys"),
    ("client", "delete", "Delete API clients"),
    ("chat", "read", "Read chat messages"),
    ("chat", "create", "Send LLM requests"),
]

# Governance actions only super_admin holds, however the catalog grows.
# role:manage would let a holder grant themselves any authority, so "admin"
# gets role:read only.
RESERVED_PERMISSIONS: set[tuple[str, str]] = {
    ("role", "manage"),
}

ALL_PERMISSIONS: set[tuple[str, str]] = {(r, a) for r, a, _ in DEFAULT_PERMISSIONS}

# Role slug -> granted (resource, action) pairs.
ROLE_GRANTS: dict[str, set[tuple[str, str]]] = {
    SUPER_ADMIN: ALL_PERMISSIONS,
    "admin": ALL_PERMISSIONS - RESERVED_PERMISSIONS,
    "auditor": {(r, a) for r, a in ALL_PERMISSIONS if a == "read"},
    DEFAULT_USER_ROLE: {
        ("client", "read"),
        ("client", "create"),
        ("client", "update"),
        ("chat", "read"),
        ("chat", "create"),
        ("file", "read"),
        ("file", "create"),
    },
}
