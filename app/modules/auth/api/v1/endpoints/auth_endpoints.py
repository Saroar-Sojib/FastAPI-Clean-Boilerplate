from fastapi import APIRouter, BackgroundTasks, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_claims, get_current_user
from app.infrastructure.database import get_db
from app.infrastructure.redis import get_redis
from app.modules.auth.schemas.auth_schemas import (
    ChangePasswordRequest,
    CurrentUserResponse,
    ForgotPasswordRequest,
    LogoutRequest,
    RefreshRequest,
    ResetPasswordRequest,
    SigninRequest,
    SignupRequest,
    TokenResponse,
    VerifyEmailRequest,
)
from app.modules.auth.services.auth_service import AuthService
from app.modules.users.models.user import User
from app.modules.users.schemas.user_response import UserResponse

router = APIRouter()


def get_auth_service(request: Request, db: AsyncSession = Depends(get_db)) -> AuthService:
    return AuthService(db, get_redis(request))


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def signup(
    payload: SignupRequest,
    background: BackgroundTasks,
    service: AuthService = Depends(get_auth_service),
):
    user = await service.signup(payload)
    email = await service.request_email_verification(user)
    if email:
        background.add_task(email.send)
    return user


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


@router.post("/forgot-password", status_code=status.HTTP_202_ACCEPTED)
async def forgot_password(
    payload: ForgotPasswordRequest,
    background: BackgroundTasks,
    service: AuthService = Depends(get_auth_service),
):
    email = await service.forgot_password(str(payload.email))
    if email:
        background.add_task(email.send)
    # Same answer whether or not the account exists.
    return {"detail": "If that email is registered, a reset link has been sent"}


@router.post("/reset-password")
async def reset_password(
    payload: ResetPasswordRequest, service: AuthService = Depends(get_auth_service)
):
    await service.reset_password(payload.token, payload.new_password)
    return {"detail": "Password has been reset; sign in again"}


@router.post("/verify-email/request", status_code=status.HTTP_202_ACCEPTED)
async def request_email_verification(
    background: BackgroundTasks,
    user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
):
    email = await service.request_email_verification(user)
    if email is None:
        return {"detail": "Email is already verified"}
    background.add_task(email.send)
    return {"detail": "Verification email sent"}


@router.post("/verify-email")
async def verify_email(
    payload: VerifyEmailRequest, service: AuthService = Depends(get_auth_service)
):
    await service.verify_email(payload.token)
    return {"detail": "Email verified"}
