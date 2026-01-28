from enum import Enum as PyEnum

class TenantRoleEnum(PyEnum):
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    AGENT = "AGENT"
    USER = "USER"