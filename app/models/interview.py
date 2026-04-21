from uuid import UUID

from sqlalchemy import Enum, ForeignKey, Integer, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import QuestionCategory
from app.models.base import Base
from app.models.mixins import ActiveMixin, TimestampMixin, UUIDPrimaryKeyMixin


class Interview(UUIDPrimaryKeyMixin, TimestampMixin, ActiveMixin, Base):
    __tablename__ = "interviews"

    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[QuestionCategory] = mapped_column(
        Enum(QuestionCategory, name="interview_category", native_enum=False, validate_strings=True),
        index=True,
    )
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    minimum_score: Mapped[int] = mapped_column(Integer, default=70, nullable=False)
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)

    created_by_user: Mapped["User"] = relationship("User", back_populates="created_interviews")
    questions: Mapped[list["InterviewQuestion"]] = relationship(
        "InterviewQuestion",
        back_populates="interview",
        cascade="all, delete-orphan",
    )
    attempts: Mapped[list["Attempt"]] = relationship("Attempt", back_populates="interview")


class InterviewQuestion(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "interview_questions"
    __table_args__ = (UniqueConstraint("interview_id", "question_id", name="uq_interview_question"),)

    interview_id: Mapped[UUID] = mapped_column(ForeignKey("interviews.id", ondelete="CASCADE"), nullable=False)
    question_id: Mapped[UUID] = mapped_column(ForeignKey("questions.id"), nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)
    max_score: Mapped[int] = mapped_column(Integer, default=10, nullable=False)

    interview: Mapped["Interview"] = relationship("Interview", back_populates="questions")
    question: Mapped["Question"] = relationship("Question", back_populates="interviews")
    answers: Mapped[list["AttemptAnswer"]] = relationship("AttemptAnswer", back_populates="interview_question")
