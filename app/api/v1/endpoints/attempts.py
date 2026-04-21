from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.attempt import AttemptAnswerSubmit, AttemptRead, AttemptStartResponse
from app.schemas.common import ListResponse, SuccessResponse
from app.services.attempt_service import AttemptService


router = APIRouter(tags=["Attempts"])


@router.post("/interviews/{interview_id}/start", response_model=SuccessResponse[AttemptStartResponse], status_code=201)
def start_attempt(
    interview_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    attempt = AttemptService(db).start(interview_id, candidate=current_user)
    payload = AttemptStartResponse(
        attempt_id=attempt.id,
        interview=attempt.interview,
        status=attempt.status,
        started_at=attempt.started_at,
    )
    return SuccessResponse(message="Interview attempt started successfully.", data=payload)


@router.post("/attempts/{attempt_id}/answers", response_model=SuccessResponse[AttemptRead])
def submit_answer(
    attempt_id: UUID,
    payload: AttemptAnswerSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    attempt = AttemptService(db).submit_answer(attempt_id, payload, candidate=current_user)
    return SuccessResponse(message="Answer saved successfully.", data=attempt)


@router.post("/attempts/{attempt_id}/submit", response_model=SuccessResponse[AttemptRead])
def submit_attempt(
    attempt_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    attempt = AttemptService(db).submit_attempt(attempt_id, candidate=current_user)
    return SuccessResponse(message="Attempt submitted successfully.", data=attempt)


@router.get("/attempts/me", response_model=ListResponse[AttemptRead])
def my_attempts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    attempts = AttemptService(db).list_for_user(current_user)
    return ListResponse(message="Attempt history retrieved successfully.", data=attempts, total=len(attempts))


@router.get("/attempts/{attempt_id}", response_model=SuccessResponse[AttemptRead])
def get_attempt(
    attempt_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    attempt = AttemptService(db).get(attempt_id, current_user=current_user)
    return SuccessResponse(message="Attempt retrieved successfully.", data=attempt)
