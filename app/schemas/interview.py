from uuid import UUID

from pydantic import BaseModel, Field, model_validator

from app.core.enums import DifficultyLevel, QuestionCategory
from app.schemas.common import ORMModel, TimestampedSchema
from app.schemas.question import QuestionSummaryRead
from app.schemas.user import UserSummary


class InterviewQuestionAssignment(BaseModel):
    question_id: UUID
    display_order: int = Field(ge=1)
    max_score: int = Field(default=10, ge=1, le=100)


class InterviewCreate(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    description: str | None = None
    category: QuestionCategory
    duration_minutes: int = Field(ge=15, le=240)
    minimum_score: int = Field(default=70, ge=0, le=100)
    question_ids: list[UUID] = Field(default_factory=list)
    random_question_count: int | None = Field(default=None, ge=1, le=20)
    random_difficulty: DifficultyLevel | None = None

    @model_validator(mode="after")
    def validate_question_strategy(self) -> "InterviewCreate":
        if not self.question_ids and not self.random_question_count:
            raise ValueError("Either question_ids or random_question_count must be provided.")
        return self


class InterviewUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=160)
    description: str | None = None
    duration_minutes: int | None = Field(default=None, ge=15, le=240)
    minimum_score: int | None = Field(default=None, ge=0, le=100)
    is_active: bool | None = None


class InterviewQuestionRead(ORMModel):
    id: UUID
    display_order: int
    max_score: int
    question: QuestionSummaryRead


class InterviewRead(TimestampedSchema):
    title: str
    description: str | None
    category: QuestionCategory
    duration_minutes: int
    minimum_score: int
    is_active: bool
    created_by_user: UserSummary
    questions: list[InterviewQuestionRead]
