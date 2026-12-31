from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class CartItemInput(BaseModel):
    service_id: int
    quantity: int = Field(default=1, ge=1, le=20)


class CheckoutRequest(BaseModel):
    address_id: int
    scheduled_date: date
    scheduled_time_slot: str = Field(min_length=3, max_length=40)
    payment_method: str = Field(pattern="^(online_test|cod)$")
    items: list[CartItemInput] = Field(min_length=1)
    customer_notes: str | None = Field(default=None, max_length=500)


class BookingItemOut(BaseModel):
    id: int
    service_id: int
    service_title_snapshot: str
    unit_price: Decimal
    quantity: int
    line_total: Decimal

    model_config = {"from_attributes": True}


class PaymentOut(BaseModel):
    id: int
    booking_id: int
    payment_method: str
    payment_status: str
    amount: Decimal
    transaction_reference: str
    gateway_name: str
    paid_at: datetime | None = None

    model_config = {"from_attributes": True}


class BookingAddressOut(BaseModel):
    id: int
    label: str
    recipient_name: str
    phone: str
    street_line1: str
    street_line2: str | None = None
    city: str
    state: str
    postal_code: str

    model_config = {"from_attributes": True}


class BookingOut(BaseModel):
    id: int
    booking_code: str
    customer_id: int
    customer_name: str | None = None
    customer_phone: str | None = None
    provider_id: int
    provider_business_name: str | None = None
    address: BookingAddressOut | None = None
    scheduled_date: date
    scheduled_time_slot: str
    status: str
    subtotal_amount: Decimal
    discount_amount: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    customer_notes: str | None = None
    cancellation_reason: str | None = None
    items: list[BookingItemOut] = []
    payment: PaymentOut | None = None
    has_review: bool = False
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class BookingCancelRequest(BaseModel):
    reason: str = Field(default="Cancelled by customer", max_length=300)


class BookingStatusUpdateRequest(BaseModel):
    status: str = Field(pattern="^(accepted|rejected|in_progress|completed)$")


class PaymentTestVerifyRequest(BaseModel):
    booking_ids: list[int] = Field(min_length=1)
    simulate_outcome: str = Field(default="success", pattern="^(success|failed)$")
    payment_channel: str = Field(default="test_card", max_length=40)
    last4: str = Field(default="4242", max_length=8)
