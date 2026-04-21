from sqlalchemy import Enum, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import DifficultyLevel, QuestionCategory
from app.models.base import Base
from app.models.mixins import ActiveMixin, TimestampMixin, UUIDPrimaryKeyMixin


class Question(UUIDPrimaryKeyMixin, TimestampMixin, ActiveMixin, Base):
    __tablename__ = "questions"

    title: Mapped[str] = mapped_column(String(160), nullable=False)
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[QuestionCategory] = mapped_column(
        Enum(QuestionCategory, name="question_category", native_enum=False, validate_strings=True),
        index=True,
    )
    difficulty: Mapped[DifficultyLevel] = mapped_column(
        Enum(DifficultyLevel, name="difficulty_level", native_enum=False, validate_strings=True),
        index=True,
    )
    tags: Mapped[list[str]] = mapped_column(JSON, default=list)
    expected_answer: Mapped[str | None] = mapped_column(Text, nullable=True)
    accepted_answers: Mapped[list[str]] = mapped_column(JSON, default=list)

    interviews: Mapped[list["InterviewQuestion"]] = relationship("InterviewQuestion", back_populates="question")
    attempt_answers: Mapped[list["AttemptAnswer"]] = relationship("AttemptAnswer", back_populates="question")
