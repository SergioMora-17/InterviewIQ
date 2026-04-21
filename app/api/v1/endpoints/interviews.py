from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_roles
from app.core.enums import UserRole
from app.models.user import User
from app.schemas.common import ListResponse, SuccessResponse
from app.schemas.interview import InterviewCreate, InterviewRead, InterviewUpdate
from app.services.interview_service import InterviewService


router = APIRouter(prefix="/interviews", tags=["Interviews"])


@router.post("", response_model=SuccessResponse[InterviewRead], status_code=201)
def create_interview(
    payload: InterviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.admin, UserRole.recruiter)),
):
    interview = InterviewService(db).create(payload, actor=current_user)
    return SuccessResponse(message="Interview created successfully.", data=interview)


@router.get("", response_model=ListResponse[InterviewRead])
def list_interviews(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    interviews = InterviewService(db).list()
    return ListResponse(message="Interviews retrieved successfully.", data=interviews, total=len(interviews))


@router.get("/{interview_id}", response_model=SuccessResponse[InterviewRead])
def get_interview(
    interview_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    interview = InterviewService(db).get(interview_id)
    return SuccessResponse(message="Interview retrieved successfully.", data=interview)


@router.patch("/{interview_id}", response_model=SuccessResponse[InterviewRead])
def update_interview(
    interview_id: UUID,
    payload: InterviewUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.admin, UserRole.recruiter)),
):
    interview = InterviewService(db).update(interview_id, payload, actor=current_user)
    return SuccessResponse(message="Interview updated successfully.", data=interview)
