from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.auth import RefreshTokenRequest, RegisterRequest, TokenPair
from app.schemas.common import SuccessResponse
from app.schemas.user import UserRead
from app.services.auth_service import AuthService


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=SuccessResponse[UserRead], status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    user = AuthService(db).register(payload)
    return SuccessResponse(message="User registered successfully.", data=user)


@router.post("/login", response_model=SuccessResponse[TokenPair])
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    token_pair = AuthService(db).authenticate(form_data.username, form_data.password)
    return SuccessResponse(message="Login successful.", data=token_pair)


@router.post("/refresh", response_model=SuccessResponse[TokenPair])
def refresh_token(payload: RefreshTokenRequest, db: Session = Depends(get_db)):
    token_pair = AuthService(db).refresh(payload.refresh_token)
    return SuccessResponse(message="Token refreshed successfully.", data=token_pair)


@router.get("/me", response_model=SuccessResponse[UserRead])
def read_current_profile(current_user: User = Depends(get_current_user)):
    return SuccessResponse(message="Current user profile retrieved.", data=current_user)
