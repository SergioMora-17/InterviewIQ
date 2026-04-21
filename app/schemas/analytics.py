from datetime import datetime

from pydantic import BaseModel

from app.core.enums import QuestionCategory


class AnalyticsOverview(BaseModel):
    total_users: int
    total_interviews: int
    completed_attempts: int
    average_score: float


class CategoryScoreMetric(BaseModel):
    category: QuestionCategory
    average_score: float


class TopCandidateMetric(BaseModel):
    full_name: str
    email: str
    average_score: float
    completed_attempts: int


class DifficultInterviewMetric(BaseModel):
    interview_title: str
    category: QuestionCategory
    average_score: float


class DateRangeFilter(BaseModel):
    start_date: datetime | None = None
    end_date: datetime | None = None
