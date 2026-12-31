from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from backend.app.core.exceptions import (
    AppException,
    ConflictException,
    ForbiddenException,
    UnauthorizedException,
)
from backend.app.core.security import (
    create_access_token,
    generate_reset_token,
    hash_password,
    verify_password,
)
from backend.app.dao.user_dao import UserDAO
from backend.app.models import CustomerProfile, ProviderProfile, User
from backend.app.schemas.auth import (
    ForgotPasswordResponse,
    LoginRequest,
    RegisterCustomerRequest,
    RegisterProviderRequest,
    TokenResponse,
    UserSummary,
)


def _to_user_summary(user: User) -> UserSummary:
    approval = user.provider_profile.approval_status if user.provider_profile else None
    return UserSummary(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        phone=user.phone,
        role=user.role,
        is_active=user.is_active,
        approval_status=approval,
        created_at=user.created_at,
    )


class AuthService:
    """Authentication, registration, and password reset business logic."""

    @staticmethod
    def register_customer(db: Session, payload: RegisterCustomerRequest) -> TokenResponse:
        email = payload.email.lower().strip()
        if UserDAO.get_by_email(db, email):
            raise ConflictException("An account with this email already exists")

        user = User(
            full_name=payload.full_name.strip(),
            email=email,
            phone=payload.phone.strip(),
            password_hash=hash_password(payload.password),
            role="customer",
            is_active=True,
        )
        db.add(user)
        db.flush()

        db.add(
            CustomerProfile(
                user_id=user.id,
                preferred_city=payload.preferred_city,
            )
        )
        db.commit()
        db.refresh(user)

        token = create_access_token(subject=user.id, role=user.role)
        return TokenResponse(access_token=token, user=_to_user_summary(user))

    @staticmethod
    def register_provider(db: Session, payload: RegisterProviderRequest) -> TokenResponse:
        email = payload.email.lower().strip()
        if UserDAO.get_by_email(db, email):
            raise ConflictException("An account with this email already exists")

        user = User(
            full_name=payload.full_name.strip(),
            email=email,
            phone=payload.phone.strip(),
            password_hash=hash_password(payload.password),
            role="provider",
            is_active=True,
        )
        db.add(user)
        db.flush()

        provider = ProviderProfile(
            user_id=user.id,
            business_name=payload.business_name.strip(),
            bio=payload.bio,
            experience_years=payload.experience_years,
            city=payload.city.strip(),
            service_area=payload.service_area,
            approval_status="pending",
        )
        db.add(provider)
        db.commit()
        user = UserDAO.get_by_id(db, user.id) or user

        token = create_access_token(subject=user.id, role=user.role)
        return TokenResponse(access_token=token, user=_to_user_summary(user))

    @staticmethod
    def login(db: Session, payload: LoginRequest) -> TokenResponse:
        user = UserDAO.get_by_email(db, payload.email)
        if not user or not verify_password(payload.password, user.password_hash):
            raise UnauthorizedException("Invalid email or password")
        if not user.is_active:
            raise ForbiddenException("Your account has been suspended. Please contact support.")

        token = create_access_token(subject=user.id, role=user.role)
        return TokenResponse(access_token=token, user=_to_user_summary(user))

    @staticmethod
    def forgot_password(db: Session, email: str) -> ForgotPasswordResponse:
        user = UserDAO.get_by_email(db, email)
        if not user:
            return ForgotPasswordResponse(
                message="If an account exists for that email, password reset instructions have been generated."
            )

        token = generate_reset_token()
        user.reset_token = token
        user.reset_token_expires_at = (
            datetime.now(timezone.utc) + timedelta(minutes=30)
        ).replace(tzinfo=None)
        db.commit()

        return ForgotPasswordResponse(
            message="Password reset token generated. Use it within 30 minutes to set a new password.",
            reset_token_preview=token,
        )

    @staticmethod
    def reset_password(db: Session, token: str, new_password: str) -> dict[str, str]:
        user = UserDAO.get_by_reset_token(db, token.strip())
        if not user or not user.reset_token_expires_at:
            raise AppException("Invalid or expired password reset token")

        now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
        if user.reset_token_expires_at < now_utc:
            raise AppException("Password reset token has expired. Please request a new one.")

        user.password_hash = hash_password(new_password)
        user.reset_token = None
        user.reset_token_expires_at = None
        db.commit()
        return {"message": "Password updated successfully. You can now sign in."}
