from fastapi import APIRouter, Depends, HTTPException,Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List,Optional
from app.modules.users.schemas.user_request import UserCreate, UserLogin, UserUpdate
from app.modules.users.schemas.user_response import UserResponse, TokenResponse
from app.modules.users.services.user_service import UserService
from app.infrastructure.database import get_db
from app.modules.users.dependencies.dependencies import get_current_user
from app.core.security import verify_token
from fastapi.security import HTTPAuthorizationCredentials
from app.core.security import security

router = APIRouter()

def get_user_service(db: AsyncSession = Depends(get_db)) -> UserService:
    return UserService(db)

@router.post("/signup", response_model=UserResponse)
async def signup_api(data: UserCreate, service: UserService = Depends(get_user_service)):
    user = await service.signup(str(data.email), data.password, data.user_name, data.full_name)
    return user

@router.post("/signin", response_model=TokenResponse)
async def signin_api(data: UserLogin, service: UserService = Depends(get_user_service)):
    tokens = await service.signin(str(data.email), data.password)
    if not tokens:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return TokenResponse(**tokens)

@router.post("/auth", response_model=TokenResponse)
async def auth_api(
    data: UserCreate,
    service: UserService = Depends(get_user_service)
):
    tokens = await service.auth(
        email=str(data.email),
        password=data.password,
        username=data.user_name,
        full_name=data.full_name
    )

    if not tokens:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return tokens

@router.post("/logout")
async def logout(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    service: UserService = Depends(get_user_service),
):
    if not credentials:
        raise HTTPException(401)

    await service.logout(credentials.credentials)
    return {"detail": "Logged out successfully"}

@router.get("/me", response_model=UserResponse)
async def me_api(current_user: int = Depends(get_current_user), service: UserService = Depends(get_user_service)):
    user = await service.get_by_id(current_user)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.get("/", response_model=List[UserResponse])
async def list_users(
    is_active: Optional[bool] = Query(None),
    page: int = 1,
    page_size: int = 10,
    service: UserService = Depends(get_user_service),
    user_data: dict = Depends(verify_token)
):
    result = await service.list_users(is_active,page, page_size)
    return result["data"]

@router.get("/{user_id}", response_model=UserResponse)
async def user_detail(user_id: int, service: UserService = Depends(get_user_service), user_data: dict = Depends(verify_token)):
    user = await service.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/{user_id}", response_model=UserResponse)
async def update_user_api(
    user_id: int,
    payload: UserUpdate,
    service: UserService = Depends(get_user_service),
    user_data: dict = Depends(verify_token)
):
    user = await service.update_user(user_id, payload)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if payload.role_ids is not None:
        user = await service.assign_roles(user_id, payload.role_ids)
    return user

@router.delete("/{user_id}")
async def delete_user_api(
    user_id: int,
    service: UserService = Depends(get_user_service),
    user_data: dict = Depends(verify_token)
):
    success = await service.delete_user(user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    return {"detail": "User archived successfully"}

@router.post("/{user_id}/roles")
async def assign_roles_to_user(
    user_id: int,
    role_ids: list[int],
    service: UserService = Depends(get_user_service),
    user_data: dict = Depends(verify_token)
):
    user = await service.assign_roles(user_id, role_ids)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"detail": "Roles assigned", "user_id": user.id}
