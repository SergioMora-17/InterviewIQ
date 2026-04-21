import csv
from datetime import datetime
from io import StringIO

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.enums import AttemptStatus
from app.models.attempt import Attempt


class ExportService:
    def __init__(self, db: Session):
        self.db = db

    def attempts_csv(self, start_date: datetime | None = None, end_date: datetime | None = None) -> tuple[str, int]:
        statement = (
            select(Attempt)
            .options(joinedload(Attempt.candidate), joinedload(Attempt.interview))
            .where(Attempt.status == AttemptStatus.completed)
            .order_by(Attempt.completed_at.desc())
        )
        if start_date:
            statement = statement.where(Attempt.created_at >= start_date)
        if end_date:
            statement = statement.where(Attempt.created_at <= end_date)

        attempts = list(self.db.scalars(statement).all())
        buffer = StringIO()
        writer = csv.writer(buffer)
        writer.writerow(
            ["attempt_id", "candidate_name", "candidate_email", "interview_title", "category", "final_score", "completed_at"]
        )
        for attempt in attempts:
            writer.writerow(
                [
                    str(attempt.id),
                    attempt.candidate.full_name,
                    attempt.candidate.email,
                    attempt.interview.title,
                    attempt.interview.category.value,
                    attempt.final_score,
                    attempt.completed_at.isoformat() if attempt.completed_at else "",
                ]
            )
        return buffer.getvalue(), len(attempts)
