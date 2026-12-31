from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class UserSummary(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    phone: str
    role: str
    is_active: bool
    approval_status: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class RegisterCustomerRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str = Field(min_length=7, max_length=20)
    password: str = Field(min_length=6, max_length=100)
    preferred_city: str | None = Field(default="Bengaluru", max_length=100)


class RegisterProviderRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str = Field(min_length=7, max_length=20)
    password: str = Field(min_length=6, max_length=100)
    business_name: str = Field(min_length=2, max_length=160)
    bio: str | None = Field(default=None, max_length=1000)
    experience_years: int = Field(default=1, ge=0, le=60)
    city: str = Field(default="Bengaluru", min_length=2, max_length=100)
    service_area: str | None = Field(default=None, max_length=200)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserSummary


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ForgotPasswordResponse(BaseModel):
    message: str
    reset_token_preview: str | None = None


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=8)
    new_password: str = Field(min_length=6, max_length=100)
