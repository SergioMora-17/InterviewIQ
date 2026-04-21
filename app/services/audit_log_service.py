from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.models.user import User
from app.repositories.audit_log_repository import AuditLogRepository


class AuditLogService:
    def __init__(self, db: Session):
        self.repository = AuditLogRepository(db)

    def create_log(
        self,
        action: str,
        entity_name: str,
        entity_id: str,
        actor: User | None = None,
        detail: str | None = None,
        metadata: dict | None = None,
    ) -> AuditLog:
        log = AuditLog(
            actor_id=actor.id if actor else None,
            action=action,
            entity_name=entity_name,
            entity_id=entity_id,
            detail=detail,
            event_metadata=metadata or {},
        )
        return self.repository.create(log)
