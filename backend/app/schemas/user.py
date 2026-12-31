from datetime import date, datetime
from pydantic import BaseModel, Field


class CustomerProfileOut(BaseModel):
    id: int
    full_name: str
    email: str
    phone: str
    role: str
    avatar_url: str | None = None
    date_of_birth: date | None = None
    preferred_city: str | None = None


class CustomerProfileUpdate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=7, max_length=20)
    date_of_birth: date | None = None
    preferred_city: str | None = Field(default=None, max_length=100)


class AddressCreate(BaseModel):
    label: str = Field(default="Home", max_length=40)
    recipient_name: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=7, max_length=20)
    street_line1: str = Field(min_length=4, max_length=255)
    street_line2: str | None = Field(default=None, max_length=255)
    landmark: str | None = Field(default=None, max_length=150)
    city: str = Field(min_length=2, max_length=100)
    state: str = Field(min_length=2, max_length=100)
    postal_code: str = Field(min_length=4, max_length=20)
    is_default: bool = False


class AddressUpdate(AddressCreate):
    pass


class AddressOut(AddressCreate):
    id: int
    user_id: int
    created_at: datetime

    model_config = {"from_attributes": True}
