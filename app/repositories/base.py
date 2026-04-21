from typing import Any, Generic, TypeVar
from uuid import UUID

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.base import Base


ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    model: type[ModelType]

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, entity_id: UUID) -> ModelType | None:
        return self.db.get(self.model, entity_id)

    def list(self, statement: Select[Any]) -> list[ModelType]:
        return list(self.db.execute(statement).unique().scalars().all())

    def count(self, statement: Select[Any]) -> int:
        count_stmt = select(func.count()).select_from(statement.subquery())
        return self.db.scalar(count_stmt) or 0

    def create(self, instance: ModelType) -> ModelType:
        self.db.add(instance)
        self.db.flush()
        self.db.refresh(instance)
        return instance

    def delete(self, instance: ModelType) -> None:
        self.db.delete(instance)
