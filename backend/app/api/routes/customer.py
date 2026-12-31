from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from sqlalchemy.orm import Session

from backend.app.api.deps import require_customer
from backend.app.db.session import get_db
from backend.app.models import User
from backend.app.schemas.booking import BookingCancelRequest, BookingOut, CheckoutRequest
from backend.app.schemas.engagement import ComplaintCreate, ComplaintOut, ReviewCreate, ReviewOut
from backend.app.schemas.user import (
    AddressCreate,
    AddressOut,
    AddressUpdate,
    CustomerProfileOut,
    CustomerProfileUpdate,
)
from backend.app.services.booking_service import BookingService
from backend.app.services.customer_service import CustomerService
from backend.app.services.engagement_service import EngagementService
from backend.app.services.upload_helper import save_upload_file


router = APIRouter(prefix="/customer", tags=["Customer"])


@router.get("/profile", response_model=CustomerProfileOut)
def get_profile(
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    return CustomerService.get_profile(db, current_user)


@router.put("/profile", response_model=CustomerProfileOut)
def update_profile(
    payload: CustomerProfileUpdate,
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    return CustomerService.update_profile(db, current_user, payload)


@router.post("/profile/avatar", response_model=CustomerProfileOut)
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    file_url = await save_upload_file(file, "avatars")
    return CustomerService.update_avatar(db, current_user, file_url)


@router.get("/addresses", response_model=list[AddressOut])
def list_addresses(
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    return CustomerService.list_addresses(db, current_user.id)


@router.post("/addresses", response_model=AddressOut, status_code=status.HTTP_201_CREATED)
def create_address(
    payload: AddressCreate,
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    return CustomerService.create_address(db, current_user.id, payload)


@router.put("/addresses/{address_id}", response_model=AddressOut)
def update_address(
    address_id: int,
    payload: AddressUpdate,
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    return CustomerService.update_address(db, current_user.id, address_id, payload)


@router.delete("/addresses/{address_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_address(
    address_id: int,
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    CustomerService.delete_address(db, current_user.id, address_id)


@router.post("/checkout", response_model=list[BookingOut], status_code=status.HTTP_201_CREATED)
def checkout(
    payload: CheckoutRequest,
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    return BookingService.checkout(db, current_user.id, payload)


@router.get("/bookings", response_model=list[BookingOut])
def list_bookings(
    booking_status: str | None = Query(default=None, alias="status"),
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    return BookingService.list_customer_bookings(db, current_user.id, status=booking_status)


@router.get("/bookings/{booking_id}", response_model=BookingOut)
def get_booking(
    booking_id: int,
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    return BookingService.get_customer_booking(db, current_user.id, booking_id)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(
    booking_id: int,
    payload: BookingCancelRequest,
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    return BookingService.cancel_booking(db, current_user.id, booking_id, payload.reason)


@router.post("/reviews", response_model=ReviewOut, status_code=status.HTTP_201_CREATED)
def submit_review(
    payload: ReviewCreate,
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    return EngagementService.create_review(db, current_user.id, payload)


@router.post("/complaints", response_model=ComplaintOut, status_code=status.HTTP_201_CREATED)
def submit_complaint(
    payload: ComplaintCreate,
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    return EngagementService.create_complaint(db, current_user.id, payload)


@router.get("/complaints", response_model=list[ComplaintOut])
def list_complaints(
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    return EngagementService.list_customer_complaints(db, current_user.id)
