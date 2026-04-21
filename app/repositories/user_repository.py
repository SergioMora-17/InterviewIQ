from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.enums import UserRole
from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    model = User

    def __init__(self, db: Session):
        super().__init__(db)

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def get_filtered(
        self,
        role: UserRole | None = None,
        is_active: bool | None = None,
        created_from: datetime | None = None,
        created_to: datetime | None = None,
    ) -> list[User]:
        statement = select(User).order_by(User.created_at.desc())
        if role:
            statement = statement.where(User.role == role)
        if is_active is not None:
            statement = statement.where(User.is_active == is_active)
        if created_from:
            statement = statement.where(User.created_at >= created_from)
        if created_to:
            statement = statement.where(User.created_at <= created_to)
        return self.list(statement)

    def get_many_by_ids(self, user_ids: list[UUID]) -> list[User]:
        return self.list(select(User).where(User.id.in_(user_ids)))
