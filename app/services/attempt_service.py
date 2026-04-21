from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.enums import AttemptStatus, UserRole
from app.core.exceptions import AuthorizationException, ConflictException, NotFoundException
from app.models.attempt import Attempt, AttemptAnswer
from app.models.interview import InterviewQuestion
from app.models.user import User
from app.repositories.attempt_repository import AttemptRepository
from app.repositories.interview_repository import InterviewRepository
from app.schemas.attempt import AttemptAnswerSubmit
from app.services.audit_log_service import AuditLogService


class AttemptService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = AttemptRepository(db)
        self.interview_repository = InterviewRepository(db)
        self.audit_logs = AuditLogService(db)

    def start(self, interview_id: UUID, candidate: User) -> Attempt:
        interview = self.interview_repository.get_with_relations(interview_id)
        if not interview or not interview.is_active:
            raise NotFoundException("Interview not found or inactive.")
        if candidate.role != UserRole.candidate:
            raise AuthorizationException("Only candidates can start interview attempts.")

        attempt = Attempt(
            interview_id=interview.id,
            candidate_id=candidate.id,
            started_at=datetime.now(timezone.utc),
            status=AttemptStatus.in_progress,
        )
        self.repository.create(attempt)
        self.audit_logs.create_log("attempt.started", "Attempt", str(attempt.id), actor=candidate)
        self.db.commit()
        return self.repository.get_with_relations(attempt.id)  # type: ignore[return-value]

    def submit_answer(self, attempt_id: UUID, payload: AttemptAnswerSubmit, candidate: User) -> Attempt:
        attempt = self._get_owned_attempt(attempt_id, candidate)
        self._validate_attempt_window(attempt)
        interview_question = next(
            (item for item in attempt.interview.questions if item.question_id == payload.question_id),
            None,
        )
        if not interview_question:
            raise NotFoundException("Question is not part of the interview.")

        is_correct = self._evaluate_answer(interview_question, payload.response_text)
        awarded_score = interview_question.max_score if is_correct else 0

        answer = self.repository.get_answer(attempt.id, payload.question_id)
        if answer:
            answer.response_text = payload.response_text
            answer.is_correct = is_correct
            answer.awarded_score = awarded_score
        else:
            answer = AttemptAnswer(
                attempt_id=attempt.id,
                question_id=payload.question_id,
                interview_question_id=interview_question.id,
                response_text=payload.response_text,
                is_correct=is_correct,
                awarded_score=awarded_score,
            )
            self.db.add(answer)

        self.db.commit()
        return self.repository.get_with_relations(attempt.id)  # type: ignore[return-value]

    def submit_attempt(self, attempt_id: UUID, candidate: User) -> Attempt:
        attempt = self._get_owned_attempt(attempt_id, candidate)
        self._validate_attempt_window(attempt)

        total_possible = sum(item.max_score for item in attempt.interview.questions)
        total_scored = sum(item.awarded_score for item in attempt.answers)
        final_score = round((total_scored / total_possible) * 100) if total_possible else 0

        attempt.final_score = final_score
        attempt.status = AttemptStatus.completed
        attempt.completed_at = datetime.now(timezone.utc)

        self.audit_logs.create_log("attempt.completed", "Attempt", str(attempt.id), actor=candidate)
        self.db.commit()
        return self.repository.get_with_relations(attempt.id)  # type: ignore[return-value]

    def get(self, attempt_id: UUID, current_user: User) -> Attempt:
        attempt = self.repository.get_with_relations(attempt_id)
        if not attempt:
            raise NotFoundException("Attempt not found.")
        if current_user.role == UserRole.candidate and attempt.candidate_id != current_user.id:
            raise AuthorizationException("Candidates can only view their own attempts.")
        return attempt

    def list_for_user(self, current_user: User) -> list[Attempt]:
        if current_user.role == UserRole.candidate:
            return self.repository.list_by_candidate(current_user.id)
        raise AuthorizationException("This history view is only available for candidates.")

    def _get_owned_attempt(self, attempt_id: UUID, candidate: User) -> Attempt:
        attempt = self.repository.get_with_relations(attempt_id)
        if not attempt:
            raise NotFoundException("Attempt not found.")
        if attempt.candidate_id != candidate.id:
            raise AuthorizationException("You can only modify your own attempts.")
        if attempt.status != AttemptStatus.in_progress:
            raise ConflictException("This attempt is no longer accepting answers.")
        return attempt

    def _validate_attempt_window(self, attempt: Attempt) -> None:
        started_at = attempt.started_at
        if started_at.tzinfo is None:
            started_at = started_at.replace(tzinfo=timezone.utc)
        deadline = started_at + timedelta(minutes=attempt.interview.duration_minutes)
        if datetime.now(timezone.utc) > deadline:
            attempt.status = AttemptStatus.expired
            self.db.commit()
            raise ConflictException("This attempt has expired.")

    @staticmethod
    def _evaluate_answer(interview_question: InterviewQuestion, response_text: str) -> bool:
        question = interview_question.question
        normalized_response = response_text.strip().lower()
        accepted_answers = {answer.strip().lower() for answer in question.accepted_answers}
        if question.expected_answer:
            accepted_answers.add(question.expected_answer.strip().lower())
        return normalized_response in accepted_answers if accepted_answers else False
