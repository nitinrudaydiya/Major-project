from decimal import Decimal
from pydantic import BaseModel, Field


class CategoryRevenueItem(BaseModel):
    category_name: str
    bookings_count: int
    revenue: Decimal


class MonthlyRevenueItem(BaseModel):
    month: str
    bookings_count: int
    revenue: Decimal


class AdminStatsOut(BaseModel):
    total_customers: int
    total_providers: int
    pending_providers: int
    approved_providers: int
    total_categories: int
    total_services: int
    total_bookings: int
    completed_bookings: int
    open_complaints: int
    total_revenue: Decimal
    paid_revenue: Decimal
    category_breakdown: list[CategoryRevenueItem] = []
    monthly_revenue: list[MonthlyRevenueItem] = []


class ProviderApprovalRequest(BaseModel):
    approval_status: str = Field(pattern="^(approved|rejected|pending)$")
    rejection_reason: str | None = Field(default=None, max_length=500)


class UserStatusUpdateRequest(BaseModel):
    is_active: bool


class ReviewVisibilityUpdate(BaseModel):
    is_visible: bool
