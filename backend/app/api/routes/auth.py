from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user
from backend.app.db.session import get_db
from backend.app.models import User
from backend.app.schemas.auth import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    LoginRequest,
    RegisterCustomerRequest,
    RegisterProviderRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserSummary,
)
from backend.app.services.auth_service import AuthService, _to_user_summary


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register/customer", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_customer(payload: RegisterCustomerRequest, db: Session = Depends(get_db)):
    return AuthService.register_customer(db, payload)


@router.post("/register/provider", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_provider(payload: RegisterProviderRequest, db: Session = Depends(get_db)):
    return AuthService.register_provider(db, payload)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    return AuthService.login(db, payload)


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    return AuthService.forgot_password(db, payload.email)


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    return AuthService.reset_password(db, payload.token, payload.new_password)


@router.get("/me", response_model=UserSummary)
def get_me(current_user: User = Depends(get_current_user)):
    return _to_user_summary(current_user)
