from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.core.enums import AttemptStatus
from app.schemas.common import ORMModel, TimestampedSchema
from app.schemas.interview import InterviewRead
from app.schemas.user import UserSummary


class AttemptAnswerSubmit(BaseModel):
    question_id: UUID
    response_text: str = Field(min_length=1)


class AttemptStartResponse(BaseModel):
    attempt_id: UUID
    interview: InterviewRead
    status: AttemptStatus
    started_at: datetime


class AttemptAnswerRead(ORMModel):
    question_id: UUID
    response_text: str
    is_correct: bool
    awarded_score: int


class AttemptRead(TimestampedSchema):
    interview: InterviewRead
    candidate: UserSummary
    status: AttemptStatus
    started_at: datetime
    completed_at: datetime | None
    final_score: int | None
    answers: list[AttemptAnswerRead]
