from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.core.enums import UserRole
from app.models.user import User
from app.schemas.common import ListResponse, SuccessResponse
from app.schemas.user import UserCreate, UserRead, UserUpdate
from app.services.user_service import UserService


router = APIRouter(prefix="/users", tags=["Users"])


@router.post("", response_model=SuccessResponse[UserRead], status_code=201)
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.admin)),
):
    user = UserService(db).create(payload, actor=current_user)
    return SuccessResponse(message="User created successfully.", data=user)


@router.get("", response_model=ListResponse[UserRead])
def list_users(
    role: UserRole | None = None,
    is_active: bool | None = None,
    created_from: datetime | None = Query(default=None),
    created_to: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin)),
):
    users = UserService(db).list_users(role, is_active, created_from, created_to)
    return ListResponse(message="Users retrieved successfully.", data=users, total=len(users))


@router.get("/{user_id}", response_model=SuccessResponse[UserRead])
def get_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin)),
):
    user = UserService(db).get(user_id)
    return SuccessResponse(message="User retrieved successfully.", data=user)


@router.patch("/{user_id}", response_model=SuccessResponse[UserRead])
def update_user(
    user_id: UUID,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.admin)),
):
    user = UserService(db).update(user_id, payload, actor=current_user)
    return SuccessResponse(message="User updated successfully.", data=user)


@router.delete("/{user_id}", response_model=SuccessResponse[UserRead])
def deactivate_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.admin)),
):
    user = UserService(db).deactivate(user_id, actor=current_user)
    return SuccessResponse(message="User deactivated successfully.", data=user)
