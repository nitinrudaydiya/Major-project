from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.exceptions import ConflictException, NotFoundException
from backend.app.dao.admin_dao import AdminDAO
from backend.app.dao.catalog_dao import CatalogDAO
from backend.app.dao.engagement_dao import EngagementDAO
from backend.app.dao.provider_dao import ProviderDAO
from backend.app.dao.user_dao import UserDAO
from backend.app.models import Category, Complaint, Review, Service
from backend.app.schemas.admin import AdminStatsOut, ProviderApprovalRequest
from backend.app.schemas.auth import UserSummary
from backend.app.schemas.booking import BookingOut, PaymentOut
from backend.app.schemas.catalog import CategoryCreate, CategoryOut, CategoryUpdate, ServiceOut
from backend.app.schemas.engagement import ComplaintOut, ComplaintResolveRequest, ReviewOut
from backend.app.schemas.provider import ProviderProfileOut
from backend.app.services.catalog_service import CatalogService, slugify
from backend.app.services.serializers import (
    serialize_booking,
    serialize_complaint,
    serialize_provider,
    serialize_review,
    serialize_service,
)


class AdminService:
    """Administrative analytics, approvals, catalog management, and moderation."""

    @staticmethod
    def get_dashboard_stats(db: Session) -> AdminStatsOut:
        return AdminStatsOut(**AdminDAO.get_dashboard_stats(db))

    @staticmethod
    def list_customers(db: Session) -> list[UserSummary]:
        return [UserSummary.model_validate(u) for u in AdminDAO.list_customers(db)]

    @staticmethod
    def toggle_user_status(db: Session, user_id: int, is_active: bool) -> UserSummary:
        user = UserDAO.get_by_id(db, user_id)
        if not user:
            raise NotFoundException("User not found")
        user.is_active = is_active
        db.commit()
        db.refresh(user)
        return UserSummary.model_validate(user)

    @staticmethod
    def list_providers(db: Session, status: str | None = None) -> list[ProviderProfileOut]:
        return [serialize_provider(p) for p in AdminDAO.list_providers(db, status=status)]

    @staticmethod
    def review_provider(
        db: Session, provider_id: int, payload: ProviderApprovalRequest
    ) -> ProviderProfileOut:
        prof = ProviderDAO.get_by_id(db, provider_id)
        if not prof:
            raise NotFoundException("Provider profile not found")

        prof.approval_status = payload.approval_status
        prof.rejection_reason = (
            payload.rejection_reason if payload.approval_status == "rejected" else None
        )

        now = datetime.now(timezone.utc).replace(tzinfo=None)
        if payload.approval_status in {"approved", "rejected"}:
            doc_status = "verified" if payload.approval_status == "approved" else "rejected"
            for doc in prof.documents:
                doc.verification_status = doc_status
                doc.reviewed_at = now

        db.commit()
        return serialize_provider(ProviderDAO.get_by_id(db, provider_id))

    @staticmethod
    def create_category(db: Session, payload: CategoryCreate) -> CategoryOut:
        slug = slugify(payload.slug or payload.name)
        if CatalogDAO.get_category_by_slug(db, slug):
            raise ConflictException(f"Category '{payload.name}' already exists")
        cat = Category(
            name=payload.name.strip(),
            slug=slug,
            description=payload.description,
            icon_class=payload.icon_class,
            image_url=payload.image_url,
            display_order=payload.display_order,
            is_active=payload.is_active,
        )
        db.add(cat)
        db.commit()
        db.refresh(cat)
        return CategoryOut(
            id=cat.id,
            name=cat.name,
            slug=cat.slug,
            description=cat.description,
            icon_class=cat.icon_class,
            image_url=cat.image_url,
            display_order=cat.display_order,
            is_active=cat.is_active,
            service_count=0,
        )

    @staticmethod
    def update_category(db: Session, category_id: int, payload: CategoryUpdate) -> CategoryOut:
        cat = CatalogDAO.get_category_by_id(db, category_id)
        if not cat:
            raise NotFoundException("Category not found")
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(cat, field, value)
        db.commit()
        cats = CatalogService.list_categories(db, include_inactive=True)
        return next(c for c in cats if c.id == category_id)

    @staticmethod
    def delete_category(db: Session, category_id: int) -> None:
        cat = CatalogDAO.get_category_by_id(db, category_id)
        if not cat:
            raise NotFoundException("Category not found")
        if cat.services:
            cat.is_active = False
        else:
            db.delete(cat)
        db.commit()

    @staticmethod
    def list_all_services(db: Session) -> list[ServiceOut]:
        items, _ = CatalogDAO.search_services(
            db, page=1, page_size=200, include_inactive=True
        )
        return [serialize_service(s) for s in items]

    @staticmethod
    def toggle_service_active(db: Session, service_id: int, is_active: bool) -> ServiceOut:
        svc = db.scalar(select(Service).where(Service.id == service_id))
        if not svc:
            raise NotFoundException("Service not found")
        svc.is_active = is_active
        db.commit()
        return serialize_service(CatalogDAO.get_service_by_id(db, service_id))

    @staticmethod
    def list_bookings(db: Session, status: str | None = None) -> list[BookingOut]:
        return [serialize_booking(b) for b in AdminDAO.list_all_bookings(db, status=status)]

    @staticmethod
    def list_payments(db: Session) -> list[PaymentOut]:
        return [PaymentOut.model_validate(p) for p in AdminDAO.list_all_payments(db)]

    @staticmethod
    def list_complaints(db: Session, status: str | None = None) -> list[ComplaintOut]:
        return [serialize_complaint(c) for c in AdminDAO.list_all_complaints(db, status=status)]

    @staticmethod
    def resolve_complaint(
        db: Session, admin_id: int, complaint_id: int, payload: ComplaintResolveRequest
    ) -> ComplaintOut:
        comp = db.scalar(select(Complaint).where(Complaint.id == complaint_id))
        if not comp:
            raise NotFoundException("Complaint ticket not found")
        comp.status = payload.status
        comp.admin_resolution_notes = payload.admin_resolution_notes
        if payload.status in {"resolved", "closed"}:
            comp.resolved_by = admin_id
        db.commit()
        all_rows = AdminDAO.list_all_complaints(db)
        updated = next(c for c in all_rows if c.id == complaint_id)
        return serialize_complaint(updated)

    @staticmethod
    def list_reviews(db: Session) -> list[ReviewOut]:
        return [serialize_review(r) for r in AdminDAO.list_all_reviews(db)]

    @staticmethod
    def update_review_visibility(db: Session, review_id: int, is_visible: bool) -> ReviewOut:
        rev = db.scalar(select(Review).where(Review.id == review_id))
        if not rev:
            raise NotFoundException("Review not found")
        rev.is_visible = is_visible
        db.flush()
        EngagementDAO.recalculate_service_and_provider_ratings(
            db, service_id=rev.service_id, provider_id=rev.provider_id
        )
        db.commit()
        all_rows = AdminDAO.list_all_reviews(db)
        updated = next(r for r in all_rows if r.id == review_id)
        return serialize_review(updated)
