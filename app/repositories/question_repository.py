from sqlalchemy import String, func, select
from sqlalchemy.orm import Session

from app.core.enums import DifficultyLevel, QuestionCategory
from app.models.question import Question
from app.repositories.base import BaseRepository


class QuestionRepository(BaseRepository[Question]):
    model = Question

    def __init__(self, db: Session):
        super().__init__(db)

    def get_filtered(
        self,
        category: QuestionCategory | None = None,
        difficulty: DifficultyLevel | None = None,
        is_active: bool | None = None,
        tag: str | None = None,
    ) -> list[Question]:
        statement = select(Question).order_by(Question.created_at.desc())
        if category:
            statement = statement.where(Question.category == category)
        if difficulty:
            statement = statement.where(Question.difficulty == difficulty)
        if is_active is not None:
            statement = statement.where(Question.is_active == is_active)
        if tag:
            statement = statement.where(func.lower(Question.tags.cast(String)).contains(tag.lower()))
        return self.list(statement)

    def get_random_questions(
        self,
        category: QuestionCategory,
        count: int,
        difficulty: DifficultyLevel | None = None,
    ) -> list[Question]:
        statement = select(Question).where(Question.category == category, Question.is_active.is_(True))
        if difficulty:
            statement = statement.where(Question.difficulty == difficulty)
        statement = statement.order_by(func.random()).limit(count)
        return self.list(statement)
