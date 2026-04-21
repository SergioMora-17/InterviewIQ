from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.models.interview import Interview, InterviewQuestion
from app.models.user import User
from app.repositories.interview_repository import InterviewRepository
from app.repositories.question_repository import QuestionRepository
from app.schemas.interview import InterviewCreate, InterviewUpdate
from app.services.audit_log_service import AuditLogService


class InterviewService:
    def __init__(self, db: Session):
        self.db = db
        self.interview_repository = InterviewRepository(db)
        self.question_repository = QuestionRepository(db)
        self.audit_logs = AuditLogService(db)

    def create(self, payload: InterviewCreate, actor: User) -> Interview:
        interview = Interview(
            title=payload.title,
            description=payload.description,
            category=payload.category,
            duration_minutes=payload.duration_minutes,
            minimum_score=payload.minimum_score,
            created_by=actor.id,
        )
        self.interview_repository.create(interview)

        questions = []
        if payload.question_ids:
            if len(set(payload.question_ids)) != len(payload.question_ids):
                raise ConflictException("Duplicate question IDs are not allowed in an interview.")
            for order, question_id in enumerate(payload.question_ids, start=1):
                question = self.question_repository.get_by_id(question_id)
                if not question or not question.is_active:
                    raise NotFoundException(f"Question {question_id} was not found or is inactive.")
                questions.append(question)
        else:
            questions = self.question_repository.get_random_questions(
                category=payload.category,
                count=payload.random_question_count or 0,
                difficulty=payload.random_difficulty,
            )
            if len(questions) < (payload.random_question_count or 0):
                raise ConflictException("Not enough active questions to build the random interview.")

        for order, question in enumerate(questions, start=1):
            interview.questions.append(
                InterviewQuestion(question_id=question.id, display_order=order, max_score=10)
            )

        self.audit_logs.create_log("interview.created", "Interview", str(interview.id), actor=actor)
        self.db.commit()
        return self.get(interview.id)

    def list(self) -> list[Interview]:
        return self.interview_repository.get_all()

    def get(self, interview_id: UUID) -> Interview:
        interview = self.interview_repository.get_with_relations(interview_id)
        if not interview:
            raise NotFoundException("Interview not found.")
        return interview

    def update(self, interview_id: UUID, payload: InterviewUpdate, actor: User) -> Interview:
        interview = self.get(interview_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(interview, field, value)
        self.audit_logs.create_log("interview.updated", "Interview", str(interview.id), actor=actor)
        self.db.commit()
        return self.get(interview.id)
