from uuid import UUID

from sqlalchemy.orm import Session

from app.core.enums import UserRole
from app.core.exceptions import AuthenticationException, AuthorizationException, ConflictException
from app.core.security import create_access_token, create_refresh_token, decode_token, get_password_hash, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import RegisterRequest, TokenPair


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repository = UserRepository(db)

    def register(self, payload: RegisterRequest, created_by_admin: bool = False) -> User:
        if self.user_repository.get_by_email(payload.email):
            raise ConflictException("A user with this email already exists.")

        if payload.role != UserRole.candidate and not created_by_admin:
            raise AuthorizationException("Self-registration is only available for candidates.")

        user = User(
            full_name=payload.full_name,
            email=payload.email,
            hashed_password=get_password_hash(payload.password),
            role=payload.role,
        )
        self.user_repository.create(user)
        self.db.commit()
        return user

    def authenticate(self, email: str, password: str) -> TokenPair:
        user = self.user_repository.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise AuthenticationException("Invalid email or password.")
        if not user.is_active:
            raise AuthenticationException("Inactive users cannot sign in.")

        return TokenPair(
            access_token=create_access_token(str(user.id), user.role.value),
            refresh_token=create_refresh_token(str(user.id), user.role.value),
            user=user,
        )

    def refresh(self, refresh_token: str) -> TokenPair:
        payload = decode_token(refresh_token, refresh=True)
        if payload.get("type") != "refresh":
            raise AuthenticationException("Invalid refresh token.")

        user = self.user_repository.get_by_id(UUID(payload["sub"]))
        if not user or not user.is_active:
            raise AuthenticationException("User not found or inactive.")

        return TokenPair(
            access_token=create_access_token(str(user.id), user.role.value),
            refresh_token=create_refresh_token(str(user.id), user.role.value),
            user=user,
        )
