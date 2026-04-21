from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.core.enums import DifficultyLevel, QuestionCategory, UserRole
from app.models.user import User
from app.schemas.common import ListResponse, SuccessResponse
from app.schemas.question import QuestionCreate, QuestionRead, QuestionUpdate
from app.services.question_service import QuestionService


router = APIRouter(prefix="/questions", tags=["Questions"])


@router.post("", response_model=SuccessResponse[QuestionRead], status_code=201)
def create_question(
    payload: QuestionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.admin, UserRole.recruiter)),
):
    question = QuestionService(db).create(payload, actor=current_user)
    return SuccessResponse(message="Question created successfully.", data=question)


@router.get("", response_model=ListResponse[QuestionRead])
def list_questions(
    category: QuestionCategory | None = None,
    difficulty: DifficultyLevel | None = None,
    is_active: bool | None = True,
    tag: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin, UserRole.recruiter)),
):
    questions = QuestionService(db).list(category, difficulty, is_active, tag)
    return ListResponse(message="Questions retrieved successfully.", data=questions, total=len(questions))


@router.get("/{question_id}", response_model=SuccessResponse[QuestionRead])
def get_question(
    question_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin, UserRole.recruiter)),
):
    question = QuestionService(db).get(question_id)
    return SuccessResponse(message="Question retrieved successfully.", data=question)


@router.patch("/{question_id}", response_model=SuccessResponse[QuestionRead])
def update_question(
    question_id: UUID,
    payload: QuestionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.admin, UserRole.recruiter)),
):
    question = QuestionService(db).update(question_id, payload, actor=current_user)
    return SuccessResponse(message="Question updated successfully.", data=question)


@router.delete("/{question_id}", response_model=SuccessResponse[QuestionRead])
def deactivate_question(
    question_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.admin, UserRole.recruiter)),
):
    question = QuestionService(db).deactivate(question_id, actor=current_user)
    return SuccessResponse(message="Question deactivated successfully.", data=question)
