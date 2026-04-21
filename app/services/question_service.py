from uuid import UUID

from sqlalchemy.orm import Session

from app.core.enums import DifficultyLevel, QuestionCategory
from app.core.exceptions import NotFoundException
from app.models.question import Question
from app.models.user import User
from app.repositories.question_repository import QuestionRepository
from app.schemas.question import QuestionCreate, QuestionUpdate
from app.services.audit_log_service import AuditLogService


class QuestionService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = QuestionRepository(db)
        self.audit_logs = AuditLogService(db)

    def create(self, payload: QuestionCreate, actor: User) -> Question:
        question = Question(**payload.model_dump())
        self.repository.create(question)
        self.audit_logs.create_log("question.created", "Question", str(question.id), actor=actor)
        self.db.commit()
        return question

    def list(
        self,
        category: QuestionCategory | None = None,
        difficulty: DifficultyLevel | None = None,
        is_active: bool | None = None,
        tag: str | None = None,
    ) -> list[Question]:
        return self.repository.get_filtered(category=category, difficulty=difficulty, is_active=is_active, tag=tag)

    def get(self, question_id: UUID) -> Question:
        question = self.repository.get_by_id(question_id)
        if not question:
            raise NotFoundException("Question not found.")
        return question

    def update(self, question_id: UUID, payload: QuestionUpdate, actor: User) -> Question:
        question = self.get(question_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(question, field, value)
        self.audit_logs.create_log("question.updated", "Question", str(question.id), actor=actor)
        self.db.commit()
        self.db.refresh(question)
        return question

    def deactivate(self, question_id: UUID, actor: User) -> Question:
        question = self.get(question_id)
        question.is_active = False
        self.audit_logs.create_log("question.deactivated", "Question", str(question.id), actor=actor)
        self.db.commit()
        self.db.refresh(question)
        return question
