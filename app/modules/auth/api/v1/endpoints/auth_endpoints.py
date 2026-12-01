from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_claims, get_current_user
from app.infrastructure.database import get_db
from app.infrastructure.redis import get_redis
from app.modules.auth.schemas.auth_schemas import (
    ChangePasswordRequest,
    CurrentUserResponse,
    LogoutRequest,
    RefreshRequest,
    SigninRequest,
    SignupRequest,
    TokenResponse,
)
from app.modules.auth.services.auth_service import AuthService
from app.modules.users.models.user import User
from app.modules.users.schemas.user_response import UserResponse

router = APIRouter()


def get_auth_service(request: Request, db: AsyncSession = Depends(get_db)) -> AuthService:
    return AuthService(db, get_redis(request))


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def signup(payload: SignupRequest, service: AuthService = Depends(get_auth_service)):
    return await service.signup(payload)


@router.post("/signin", response_model=TokenResponse)
async def signin(payload: SigninRequest, service: AuthService = Depends(get_auth_service)):
    return await service.signin(str(payload.email), payload.password)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(payload: RefreshRequest, service: AuthService = Depends(get_auth_service)):
    return await service.refresh(payload.refresh_token)


@router.post("/logout")
async def logout(
    payload: LogoutRequest | None = None,
    claims: dict = Depends(get_current_claims),
    service: AuthService = Depends(get_auth_service),
):
    await service.logout(claims, payload.refresh_token if payload else None)
    return {"detail": "Logged out"}


@router.post("/logout-all")
async def logout_all(
    user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
):
    await service.logout_all(user.id)
    return {"detail": "All sessions revoked"}


@router.post("/change-password", response_model=TokenResponse)
async def change_password(
    payload: ChangePasswordRequest,
    user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
):
    return await service.change_password(user, payload.current_password, payload.new_password)


@router.get("/me", response_model=CurrentUserResponse)
async def me(
    user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
):
    return await service.me(user)
