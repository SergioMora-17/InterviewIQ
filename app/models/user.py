from sqlalchemy import Enum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import UserRole
from app.models.base import Base
from app.models.mixins import ActiveMixin, TimestampMixin, UUIDPrimaryKeyMixin


class User(UUIDPrimaryKeyMixin, TimestampMixin, ActiveMixin, Base):
    __tablename__ = "users"

    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role", native_enum=False, validate_strings=True),
        index=True,
        nullable=False,
    )

    created_interviews: Mapped[list["Interview"]] = relationship("Interview", back_populates="created_by_user")
    attempts: Mapped[list["Attempt"]] = relationship("Attempt", back_populates="candidate")
    audit_logs: Mapped[list["AuditLog"]] = relationship("AuditLog", back_populates="actor")
