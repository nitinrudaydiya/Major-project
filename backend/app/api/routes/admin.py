from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.app.api.deps import require_admin
from backend.app.db.session import get_db
from backend.app.models import User
from backend.app.schemas.admin import (
    AdminStatsOut,
    ProviderApprovalRequest,
    ReviewVisibilityUpdate,
    UserStatusUpdateRequest,
)
from backend.app.schemas.auth import UserSummary
from backend.app.schemas.booking import BookingOut, PaymentOut
from backend.app.schemas.catalog import CategoryCreate, CategoryOut, CategoryUpdate, ServiceOut
from backend.app.schemas.engagement import ComplaintOut, ComplaintResolveRequest, ReviewOut
from backend.app.schemas.provider import ProviderProfileOut
from backend.app.services.admin_service import AdminService
from backend.app.services.catalog_service import CatalogService


router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats", response_model=AdminStatsOut)
def get_dashboard_stats(
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService.get_dashboard_stats(db)


@router.get("/customers", response_model=list[UserSummary])
def list_customers(
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService.list_customers(db)


@router.patch("/users/{user_id}/status", response_model=UserSummary)
def toggle_user_status(
    user_id: int,
    payload: UserStatusUpdateRequest,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService.toggle_user_status(db, user_id, payload.is_active)


@router.get("/providers", response_model=list[ProviderProfileOut])
def list_providers(
    approval_status: str | None = Query(default=None, alias="status"),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService.list_providers(db, status=approval_status)


@router.patch("/providers/{provider_id}/approval", response_model=ProviderProfileOut)
def review_provider(
    provider_id: int,
    payload: ProviderApprovalRequest,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService.review_provider(db, provider_id, payload)


@router.get("/categories", response_model=list[CategoryOut])
def list_all_categories(
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return CatalogService.list_categories(db, include_inactive=True)


@router.post("/categories", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(
    payload: CategoryCreate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService.create_category(db, payload)


@router.put("/categories/{category_id}", response_model=CategoryOut)
def update_category(
    category_id: int,
    payload: CategoryUpdate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService.update_category(db, category_id, payload)


@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: int,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    AdminService.delete_category(db, category_id)


@router.get("/services", response_model=list[ServiceOut])
def list_all_services(
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService.list_all_services(db)


@router.patch("/services/{service_id}/status", response_model=ServiceOut)
def toggle_service_status(
    service_id: int,
    payload: UserStatusUpdateRequest,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService.toggle_service_active(db, service_id, payload.is_active)


@router.get("/bookings", response_model=list[BookingOut])
def list_all_bookings(
    booking_status: str | None = Query(default=None, alias="status"),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService.list_bookings(db, status=booking_status)


@router.get("/payments", response_model=list[PaymentOut])
def list_all_payments(
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService.list_payments(db)


@router.get("/complaints", response_model=list[ComplaintOut])
def list_all_complaints(
    complaint_status: str | None = Query(default=None, alias="status"),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService.list_complaints(db, status=complaint_status)


@router.patch("/complaints/{complaint_id}", response_model=ComplaintOut)
def resolve_complaint(
    complaint_id: int,
    payload: ComplaintResolveRequest,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService.resolve_complaint(db, admin_user.id, complaint_id, payload)


@router.get("/reviews", response_model=list[ReviewOut])
def list_all_reviews(
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService.list_reviews(db)


@router.patch("/reviews/{review_id}/visibility", response_model=ReviewOut)
def update_review_visibility(
    review_id: int,
    payload: ReviewVisibilityUpdate,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService.update_review_visibility(db, review_id, payload.is_visible)
