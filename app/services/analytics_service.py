from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.enums import AttemptStatus
from app.models.attempt import Attempt
from app.models.interview import Interview
from app.models.user import User
from app.schemas.analytics import AnalyticsOverview, CategoryScoreMetric, DifficultInterviewMetric, TopCandidateMetric


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    def overview(self, start_date: datetime | None = None, end_date: datetime | None = None) -> AnalyticsOverview:
        attempt_filters = [Attempt.status == AttemptStatus.completed]
        if start_date:
            attempt_filters.append(Attempt.created_at >= start_date)
        if end_date:
            attempt_filters.append(Attempt.created_at <= end_date)

        average_score = self.db.scalar(select(func.avg(Attempt.final_score)).where(*attempt_filters)) or 0
        return AnalyticsOverview(
            total_users=self.db.scalar(select(func.count()).select_from(User)) or 0,
            total_interviews=self.db.scalar(select(func.count()).select_from(Interview)) or 0,
            completed_attempts=self.db.scalar(select(func.count()).select_from(Attempt).where(*attempt_filters)) or 0,
            average_score=round(float(average_score), 2),
        )

    def score_by_category(self) -> list[CategoryScoreMetric]:
        statement = (
            select(Interview.category, func.avg(Attempt.final_score))
            .join(Attempt, Attempt.interview_id == Interview.id)
            .where(Attempt.status == AttemptStatus.completed)
            .group_by(Interview.category)
        )
        return [
            CategoryScoreMetric(category=category, average_score=round(float(avg_score), 2))
            for category, avg_score in self.db.execute(statement).all()
        ]

    def top_candidates(self, limit: int = 5) -> list[TopCandidateMetric]:
        statement = (
            select(
                User.full_name,
                User.email,
                func.avg(Attempt.final_score).label("average_score"),
                func.count(Attempt.id).label("completed_attempts"),
            )
            .join(Attempt, Attempt.candidate_id == User.id)
            .where(Attempt.status == AttemptStatus.completed)
            .group_by(User.id)
            .order_by(func.avg(Attempt.final_score).desc())
            .limit(limit)
        )
        return [
            TopCandidateMetric(
                full_name=full_name,
                email=email,
                average_score=round(float(average_score), 2),
                completed_attempts=completed_attempts,
            )
            for full_name, email, average_score, completed_attempts in self.db.execute(statement).all()
        ]

    def hardest_interviews(self, limit: int = 5) -> list[DifficultInterviewMetric]:
        statement = (
            select(
                Interview.title,
                Interview.category,
                func.avg(Attempt.final_score).label("average_score"),
            )
            .join(Attempt, Attempt.interview_id == Interview.id)
            .where(Attempt.status == AttemptStatus.completed)
            .group_by(Interview.id)
            .order_by(func.avg(Attempt.final_score).asc())
            .limit(limit)
        )
        return [
            DifficultInterviewMetric(
                interview_title=title,
                category=category,
                average_score=round(float(average_score), 2),
            )
            for title, category, average_score in self.db.execute(statement).all()
        ]
