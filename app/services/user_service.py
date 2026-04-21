from datetime import datetime
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.enums import UserRole
from app.core.exceptions import ConflictException, NotFoundException
from app.core.security import get_password_hash
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate
from app.services.audit_log_service import AuditLogService


class UserService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = UserRepository(db)
        self.audit_logs = AuditLogService(db)

    def create(self, payload: UserCreate, actor: User) -> User:
        if self.repository.get_by_email(payload.email):
            raise ConflictException("A user with this email already exists.")
        user = User(
            full_name=payload.full_name,
            email=payload.email,
            hashed_password=get_password_hash(payload.password),
            role=payload.role,
        )
        self.repository.create(user)
        self.audit_logs.create_log("user.created", "User", str(user.id), actor=actor, metadata={"email": user.email})
        self.db.commit()
        return user

    def list_users(
        self,
        role: UserRole | None = None,
        is_active: bool | None = None,
        created_from: datetime | None = None,
        created_to: datetime | None = None,
    ) -> list[User]:
        return self.repository.get_filtered(role, is_active, created_from, created_to)

    def get(self, user_id: UUID) -> User:
        user = self.repository.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found.")
        return user

    def update(self, user_id: UUID, payload: UserUpdate, actor: User) -> User:
        user = self.get(user_id)
        changes = payload.model_dump(exclude_unset=True)
        if "password" in changes:
            user.hashed_password = get_password_hash(changes.pop("password"))
        for field, value in changes.items():
            setattr(user, field, value)
        self.audit_logs.create_log("user.updated", "User", str(user.id), actor=actor)
        self.db.commit()
        self.db.refresh(user)
        return user

    def deactivate(self, user_id: UUID, actor: User) -> User:
        user = self.get(user_id)
        user.is_active = False
        self.audit_logs.create_log("user.deactivated", "User", str(user.id), actor=actor)
        self.db.commit()
        self.db.refresh(user)
        return user
