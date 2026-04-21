from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.attempt import Attempt, AttemptAnswer
from app.models.interview import Interview, InterviewQuestion
from app.repositories.base import BaseRepository


class AttemptRepository(BaseRepository[Attempt]):
    model = Attempt

    def __init__(self, db: Session):
        super().__init__(db)

    def get_with_relations(self, attempt_id: UUID) -> Attempt | None:
        statement = (
            select(Attempt)
            .options(
                joinedload(Attempt.candidate),
                joinedload(Attempt.interview).joinedload(Interview.created_by_user),
                joinedload(Attempt.interview).joinedload(Interview.questions).joinedload(InterviewQuestion.question),
                joinedload(Attempt.answers),
            )
            .where(Attempt.id == attempt_id)
        )
        return self.db.execute(statement).unique().scalar_one_or_none()

    def list_by_candidate(self, candidate_id: UUID) -> list[Attempt]:
        statement = (
            select(Attempt)
            .options(
                joinedload(Attempt.interview).joinedload(Interview.created_by_user),
                joinedload(Attempt.interview).joinedload(Interview.questions).joinedload(InterviewQuestion.question),
                joinedload(Attempt.answers),
                joinedload(Attempt.candidate),
            )
            .where(Attempt.candidate_id == candidate_id)
            .order_by(Attempt.created_at.desc())
        )
        return self.list(statement)

    def get_answer(self, attempt_id: UUID, question_id: UUID) -> AttemptAnswer | None:
        statement = select(AttemptAnswer).where(
            AttemptAnswer.attempt_id == attempt_id,
            AttemptAnswer.question_id == question_id,
        )
        return self.db.scalar(statement)
