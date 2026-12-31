from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class CategoryBase(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    slug: str | None = Field(default=None, max_length=140)
    description: str | None = None
    icon_class: str | None = Field(default="bi-tools", max_length=80)
    image_url: str | None = Field(default="/assets/images/cat-appliance.jpg", max_length=500)
    display_order: int = 0
    is_active: bool = True


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = None
    icon_class: str | None = None
    image_url: str | None = None
    display_order: int | None = None
    is_active: bool | None = None


class CategoryOut(BaseModel):
    id: int
    name: str
    slug: str
    description: str | None
    icon_class: str | None
    image_url: str | None
    display_order: int
    is_active: bool
    service_count: int = 0

    model_config = {"from_attributes": True}


class ServiceImageOut(BaseModel):
    id: int
    image_url: str
    alt_text: str | None
    is_primary: bool
    sort_order: int

    model_config = {"from_attributes": True}


class ProviderBriefOut(BaseModel):
    id: int
    business_name: str
    city: str
    experience_years: int
    average_rating: Decimal
    total_reviews: int
    profile_picture_url: str | None = None

    model_config = {"from_attributes": True}


class ServiceCreate(BaseModel):
    category_id: int
    title: str = Field(min_length=3, max_length=180)
    short_description: str = Field(min_length=5, max_length=300)
    description: str = Field(min_length=10)
    price: Decimal = Field(gt=0)
    discount_price: Decimal | None = Field(default=None, gt=0)
    duration_minutes: int = Field(default=60, gt=0, le=720)
    image_url: str | None = None
    is_active: bool = True


class ServiceUpdate(BaseModel):
    category_id: int | None = None
    title: str | None = Field(default=None, min_length=3, max_length=180)
    short_description: str | None = Field(default=None, min_length=5, max_length=300)
    description: str | None = Field(default=None, min_length=10)
    price: Decimal | None = Field(default=None, gt=0)
    discount_price: Decimal | None = None
    duration_minutes: int | None = Field(default=None, gt=0, le=720)
    image_url: str | None = None
    is_active: bool | None = None


class ServiceOut(BaseModel):
    id: int
    category_id: int
    category_name: str | None = None
    category_slug: str | None = None
    provider_id: int
    provider: ProviderBriefOut | None = None
    title: str
    slug: str
    short_description: str
    description: str
    price: Decimal
    discount_price: Decimal | None
    effective_price: Decimal
    duration_minutes: int
    average_rating: Decimal
    total_reviews: int
    is_active: bool
    primary_image: str | None = None
    images: list[ServiceImageOut] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class ServiceListResponse(BaseModel):
    items: list[ServiceOut]
    total: int
    page: int
    page_size: int
