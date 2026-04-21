from pydantic import BaseModel, Field

from app.core.enums import DifficultyLevel, QuestionCategory
from app.schemas.common import TimestampedSchema


class QuestionBase(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    prompt: str = Field(min_length=10)
    category: QuestionCategory
    difficulty: DifficultyLevel
    tags: list[str] = Field(default_factory=list)
    expected_answer: str | None = None
    accepted_answers: list[str] = Field(default_factory=list)


class QuestionCreate(QuestionBase):
    pass


class QuestionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=160)
    prompt: str | None = Field(default=None, min_length=10)
    category: QuestionCategory | None = None
    difficulty: DifficultyLevel | None = None
    tags: list[str] | None = None
    expected_answer: str | None = None
    accepted_answers: list[str] | None = None
    is_active: bool | None = None


class QuestionRead(TimestampedSchema):
    title: str
    prompt: str
    category: QuestionCategory
    difficulty: DifficultyLevel
    tags: list[str]
    expected_answer: str | None
    accepted_answers: list[str]
    is_active: bool


class QuestionSummaryRead(TimestampedSchema):
    title: str
    prompt: str
    category: QuestionCategory
    difficulty: DifficultyLevel
    tags: list[str]
    is_active: bool
