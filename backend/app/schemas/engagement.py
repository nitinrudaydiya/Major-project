from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class ReviewCreate(BaseModel):
    booking_id: int
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=5, max_length=1000)


class ReviewOut(BaseModel):
    id: int
    booking_id: int
    service_id: int
    service_title: str | None = None
    customer_id: int
    customer_name: str | None = None
    provider_id: int
    rating: int
    comment: str
    is_visible: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class ComplaintCreate(BaseModel):
    booking_id: int
    subject: str = Field(min_length=4, max_length=180)
    description: str = Field(min_length=10, max_length=2000)


class ComplaintOut(BaseModel):
    id: int
    ticket_number: str
    booking_id: int
    booking_code: str | None = None
    customer_id: int
    customer_name: str | None = None
    subject: str
    description: str
    status: str
    admin_resolution_notes: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ComplaintResolveRequest(BaseModel):
    status: str = Field(pattern="^(open|in_review|resolved|closed)$")
    admin_resolution_notes: str | None = Field(default=None, max_length=1000)


class ContactInquiryRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=20)
    topic: str = Field(min_length=2, max_length=120)
    message: str = Field(min_length=10, max_length=2000)
