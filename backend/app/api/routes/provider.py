from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.orm import Session

from backend.app.api.deps import require_provider
from backend.app.db.session import get_db
from backend.app.models import User
from backend.app.schemas.booking import BookingOut, BookingStatusUpdateRequest
from backend.app.schemas.catalog import ServiceCreate, ServiceOut, ServiceUpdate
from backend.app.schemas.engagement import ReviewOut
from backend.app.schemas.provider import (
    ProviderDocumentOut,
    ProviderEarningsOut,
    ProviderProfileOut,
    ProviderProfileUpdate,
)
from backend.app.services.provider_service import ProviderService
from backend.app.services.upload_helper import save_upload_file


router = APIRouter(prefix="/provider", tags=["Provider"])


@router.get("/profile", response_model=ProviderProfileOut)
def get_profile(
    current_user: User = Depends(require_provider),
    db: Session = Depends(get_db),
):
    return ProviderService.get_profile(db, current_user)


@router.put("/profile", response_model=ProviderProfileOut)
def update_profile(
    payload: ProviderProfileUpdate,
    current_user: User = Depends(require_provider),
    db: Session = Depends(get_db),
):
    return ProviderService.update_profile(db, current_user, payload)


@router.post("/profile/picture", response_model=ProviderProfileOut)
async def upload_profile_picture(
    file: UploadFile = File(...),
    current_user: User = Depends(require_provider),
    db: Session = Depends(get_db),
):
    file_url = await save_upload_file(file, "avatars")
    return ProviderService.set_profile_picture(db, current_user, file_url)


@router.post("/documents", response_model=ProviderDocumentOut, status_code=status.HTTP_201_CREATED)
async def upload_verification_document(
    document_type: str = Form(...),
    document_number: str | None = Form(default=None),
    file: UploadFile = File(...),
    current_user: User = Depends(require_provider),
    db: Session = Depends(get_db),
):
    file_url = await save_upload_file(file, "documents")
    return ProviderService.add_document(db, current_user, document_type, document_number, file_url)


@router.get("/services", response_model=list[ServiceOut])
def list_my_services(
    current_user: User = Depends(require_provider),
    db: Session = Depends(get_db),
):
    return ProviderService.list_services(db, current_user)


@router.post("/services", response_model=ServiceOut, status_code=status.HTTP_201_CREATED)
def create_service(
    payload: ServiceCreate,
    current_user: User = Depends(require_provider),
    db: Session = Depends(get_db),
):
    return ProviderService.create_service(db, current_user, payload)


@router.post("/services/upload-image")
async def upload_service_image(
    file: UploadFile = File(...),
    _current_user: User = Depends(require_provider),
):
    file_url = await save_upload_file(file, "services")
    return {"image_url": file_url}


@router.put("/services/{service_id}", response_model=ServiceOut)
def update_service(
    service_id: int,
    payload: ServiceUpdate,
    current_user: User = Depends(require_provider),
    db: Session = Depends(get_db),
):
    return ProviderService.update_service(db, current_user, service_id, payload)


@router.delete("/services/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_service(
    service_id: int,
    current_user: User = Depends(require_provider),
    db: Session = Depends(get_db),
):
    ProviderService.delete_service(db, current_user, service_id)


@router.get("/bookings", response_model=list[BookingOut])
def list_provider_bookings(
    booking_status: str | None = Query(default=None, alias="status"),
    current_user: User = Depends(require_provider),
    db: Session = Depends(get_db),
):
    return ProviderService.list_bookings(db, current_user, status=booking_status)


@router.patch("/bookings/{booking_id}/status", response_model=BookingOut)
def update_booking_status(
    booking_id: int,
    payload: BookingStatusUpdateRequest,
    current_user: User = Depends(require_provider),
    db: Session = Depends(get_db),
):
    return ProviderService.update_booking_status(db, current_user, booking_id, payload.status)


@router.get("/earnings", response_model=ProviderEarningsOut)
def get_earnings(
    current_user: User = Depends(require_provider),
    db: Session = Depends(get_db),
):
    return ProviderService.get_earnings(db, current_user)


@router.get("/reviews", response_model=list[ReviewOut])
def get_provider_reviews(
    current_user: User = Depends(require_provider),
    db: Session = Depends(get_db),
):
    return ProviderService.list_reviews(db, current_user)
