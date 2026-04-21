from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_router
from app.core.config import settings
from app.core.database import SessionLocal
from app.core.exceptions import register_exception_handlers
from app.core.logging_config import configure_logging, RequestLoggingMiddleware
from app.core.security import get_password_hash
from app.core.enums import UserRole
from app.models.user import User
from app.repositories.user_repository import UserRepository


logger = logging.getLogger("interviewiq.bootstrap")


def ensure_default_admin() -> None:
    db = SessionLocal()
    try:
        repository = UserRepository(db)
        existing_user = repository.get_by_email(settings.default_admin_email)
        if existing_user:
            return

        admin_user = User(
            full_name="InterviewIQ Admin",
            email=settings.default_admin_email,
            hashed_password=get_password_hash(settings.default_admin_password),
            role=UserRole.admin,
        )
        repository.create(admin_user)
        db.commit()
        logger.info("Default admin user created for %s", settings.default_admin_email)
    except Exception as exc:
        db.rollback()
        logger.warning("Default admin bootstrap skipped: %s", exc)
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging(settings.log_level)
    ensure_default_admin()
    yield


def create_application() -> FastAPI:
    application = FastAPI(
        title=settings.project_name,
        description=settings.project_description,
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url=f"{settings.api_v1_prefix}/openapi.json",
        lifespan=lifespan,
    )

    application.add_middleware(RequestLoggingMiddleware)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(application)

    @application.get("/health", tags=["health"])
    def healthcheck() -> dict[str, str]:
        return {"status": "ok"}

    application.include_router(api_router, prefix=settings.api_v1_prefix)
    return application


app = create_application()
