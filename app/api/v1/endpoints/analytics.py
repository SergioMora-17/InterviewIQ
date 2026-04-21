from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.core.enums import UserRole
from app.models.user import User
from app.schemas.analytics import AnalyticsOverview, CategoryScoreMetric, DifficultInterviewMetric, TopCandidateMetric
from app.schemas.common import ListResponse, SuccessResponse
from app.services.analytics_service import AnalyticsService


router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview", response_model=SuccessResponse[AnalyticsOverview])
def analytics_overview(
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin, UserRole.recruiter)),
):
    metrics = AnalyticsService(db).overview(start_date, end_date)
    return SuccessResponse(message="Overview analytics retrieved successfully.", data=metrics)


@router.get("/category-performance", response_model=ListResponse[CategoryScoreMetric])
def category_performance(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin, UserRole.recruiter)),
):
    metrics = AnalyticsService(db).score_by_category()
    return ListResponse(message="Category metrics retrieved successfully.", data=metrics, total=len(metrics))


@router.get("/top-candidates", response_model=ListResponse[TopCandidateMetric])
def top_candidates(
    limit: int = Query(default=5, ge=1, le=20),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin, UserRole.recruiter)),
):
    metrics = AnalyticsService(db).top_candidates(limit)
    return ListResponse(message="Top candidates retrieved successfully.", data=metrics, total=len(metrics))


@router.get("/hardest-interviews", response_model=ListResponse[DifficultInterviewMetric])
def hardest_interviews(
    limit: int = Query(default=5, ge=1, le=20),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin, UserRole.recruiter)),
):
    metrics = AnalyticsService(db).hardest_interviews(limit)
    return ListResponse(message="Hardest interviews retrieved successfully.", data=metrics, total=len(metrics))
