from datetime import datetime

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.core.enums import UserRole
from app.models.user import User
from app.services.export_service import ExportService


router = APIRouter(prefix="/exports", tags=["Exports"])


@router.get("/attempts.csv")
def export_attempts_csv(
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin, UserRole.recruiter)),
):
    csv_content, _ = ExportService(db).attempts_csv(start_date, end_date)
    return StreamingResponse(
        iter([csv_content]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=attempt-results.csv"},
    )
