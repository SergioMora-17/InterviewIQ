from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.interview import Interview, InterviewQuestion
from app.repositories.base import BaseRepository


class InterviewRepository(BaseRepository[Interview]):
    model = Interview

    def __init__(self, db: Session):
        super().__init__(db)

    def get_with_relations(self, interview_id: UUID) -> Interview | None:
        statement = (
            select(Interview)
            .options(
                joinedload(Interview.created_by_user),
                joinedload(Interview.questions).joinedload(InterviewQuestion.question),
            )
            .where(Interview.id == interview_id)
        )
        return self.db.execute(statement).unique().scalar_one_or_none()

    def get_all(self) -> list[Interview]:
        statement = (
            select(Interview)
            .options(
                joinedload(Interview.created_by_user),
                joinedload(Interview.questions).joinedload(InterviewQuestion.question),
            )
            .order_by(Interview.created_at.desc())
        )
        return self.list(statement)
