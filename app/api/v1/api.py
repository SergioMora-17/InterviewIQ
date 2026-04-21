from fastapi import APIRouter

from app.api.v1.endpoints.analytics import router as analytics_router
from app.api.v1.endpoints.attempts import router as attempts_router
from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.exports import router as exports_router
from app.api.v1.endpoints.interviews import router as interviews_router
from app.api.v1.endpoints.questions import router as questions_router
from app.api.v1.endpoints.users import router as users_router


api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(questions_router)
api_router.include_router(interviews_router)
api_router.include_router(attempts_router)
api_router.include_router(analytics_router)
api_router.include_router(exports_router)
