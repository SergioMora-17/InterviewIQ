from collections.abc import Callable
from uuid import UUID

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.enums import UserRole
from app.core.exceptions import AuthorizationException, NotFoundException
from app.core.security import decode_token
from app.models.user import User
from app.repositories.user_repository import UserRepository


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    payload = decode_token(token)
    if payload.get("type") != "access":
        raise AuthorizationException("Invalid access token.")

    subject = payload.get("sub")
    if not subject:
        raise AuthorizationException("Token subject is missing.")

    user = UserRepository(db).get_by_id(UUID(subject))
    if not user or not user.is_active:
        raise NotFoundException("User not found or inactive.")
    return user


def require_roles(*roles: UserRole) -> Callable[[User], User]:
    def role_dependency(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise AuthorizationException("You do not have permission to perform this action.")
        return current_user

    return role_dependency
