from fastapi import APIRouter, Depends, HTTPException, status

from app.modules.rbac.dependencies import get_assignment_service, require_permission
from app.modules.rbac.schemas.assignment_schema import (
    RoleIdsRequest,
    UserRoleResponse,
    UserRolesResponse,
)
from app.modules.rbac.services.assignment_service import AssignmentService
from app.modules.users.models.user import User

router = APIRouter()


async def _roles_response(service: AssignmentService, user_id: int) -> UserRolesResponse:
    rows = await service.list_roles(user_id)
    return UserRolesResponse(
        user_id=user_id,
        roles=[
            UserRoleResponse(
                role_id=row.role_id,
                slug=row.role.slug,
                name=row.role.name,
                granted_at=row.granted_at,
                granted_by=row.granted_by,
            )
            for row in rows
        ],
    )


@router.get("/{user_id}/roles", response_model=UserRolesResponse)
async def list_user_roles(
    user_id: int,
    service: AssignmentService = Depends(get_assignment_service),
    _actor: User = Depends(require_permission("role", "read")),
):
    return await _roles_response(service, user_id)


@router.post("/{user_id}/roles", response_model=UserRolesResponse)
async def add_user_roles(
    user_id: int,
    payload: RoleIdsRequest,
    service: AssignmentService = Depends(get_assignment_service),
    actor: User = Depends(require_permission("role", "manage")),
):
    """Grant roles, keeping the ones the user already has."""
    await service.add_roles(user_id, payload.role_ids, granted_by=actor.id)
    return await _roles_response(service, user_id)


@router.put("/{user_id}/roles", response_model=UserRolesResponse)
async def set_user_roles(
    user_id: int,
    payload: RoleIdsRequest,
    service: AssignmentService = Depends(get_assignment_service),
    actor: User = Depends(require_permission("role", "manage")),
):
    """Replace the user's roles with exactly ``role_ids``."""
    await service.set_roles(user_id, payload.role_ids, granted_by=actor.id)
    return await _roles_response(service, user_id)


@router.delete("/{user_id}/roles/{role_id}")
async def remove_user_role(
    user_id: int,
    role_id: int,
    service: AssignmentService = Depends(get_assignment_service),
    _actor: User = Depends(require_permission("role", "manage")),
):
    if not await service.remove_role(user_id, role_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User does not have this role")
    return {"detail": "Role removed"}
