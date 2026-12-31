from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class ProviderDocumentOut(BaseModel):
    id: int
    provider_id: int
    document_type: str
    document_number: str | None = None
    file_url: str
    verification_status: str
    uploaded_at: datetime
    reviewed_at: datetime | None = None

    model_config = {"from_attributes": True}


class ProviderProfileOut(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    phone: str
    business_name: str
    bio: str | None = None
    experience_years: int
    city: str
    service_area: str | None = None
    profile_picture_url: str | None = None
    approval_status: str
    rejection_reason: str | None = None
    average_rating: Decimal
    total_reviews: int
    is_available: bool
    documents: list[ProviderDocumentOut] = []


class ProviderProfileUpdate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=7, max_length=20)
    business_name: str = Field(min_length=2, max_length=160)
    bio: str | None = Field(default=None, max_length=1000)
    experience_years: int = Field(ge=0, le=60)
    city: str = Field(min_length=2, max_length=100)
    service_area: str | None = Field(default=None, max_length=200)
    is_available: bool = True


class ProviderEarningsOut(BaseModel):
    total_earnings: Decimal
    paid_earnings: Decimal
    pending_cod_earnings: Decimal
    completed_jobs: int
    active_jobs: int
    pending_requests: int
    average_rating: Decimal
    total_reviews: int
