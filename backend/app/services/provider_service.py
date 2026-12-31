from datetime import datetime, timezone
import secrets
from sqlalchemy.orm import Session

from backend.app.core.exceptions import AppException, ForbiddenException, NotFoundException
from backend.app.dao.booking_dao import BookingDAO
from backend.app.dao.catalog_dao import CatalogDAO
from backend.app.dao.engagement_dao import EngagementDAO
from backend.app.dao.provider_dao import ProviderDAO
from backend.app.models import ProviderDocument, Service, ServiceImage, User
from backend.app.schemas.booking import BookingOut
from backend.app.schemas.catalog import ServiceCreate, ServiceOut, ServiceUpdate
from backend.app.schemas.engagement import ReviewOut
from backend.app.schemas.provider import (
    ProviderDocumentOut,
    ProviderEarningsOut,
    ProviderProfileOut,
    ProviderProfileUpdate,
)
from backend.app.services.catalog_service import slugify
from backend.app.services.serializers import (
    serialize_booking,
    serialize_provider,
    serialize_review,
    serialize_service,
)


ALLOWED_PROVIDER_TRANSITIONS = {
    "pending": {"accepted", "rejected"},
    "accepted": {"in_progress", "completed"},
    "in_progress": {"completed"},
}


class ProviderService:
    """Service provider profile, documents, service catalog, jobs, and earnings."""

    @staticmethod
    def _require_provider_profile(db: Session, user: User):
        prof = ProviderDAO.get_by_user_id(db, user.id)
        if not prof:
            raise NotFoundException("Provider profile not found")
        return prof

    @staticmethod
    def _require_approved(prof) -> None:
        if prof.approval_status != "approved":
            raise ForbiddenException(
                f"Provider account is '{prof.approval_status}'. Admin approval is required before managing services or jobs."
            )

    @staticmethod
    def get_profile(db: Session, user: User) -> ProviderProfileOut:
        prof = ProviderService._require_provider_profile(db, user)
        return serialize_provider(prof)

    @staticmethod
    def update_profile(
        db: Session, user: User, payload: ProviderProfileUpdate
    ) -> ProviderProfileOut:
        prof = ProviderService._require_provider_profile(db, user)
        user.full_name = payload.full_name.strip()
        user.phone = payload.phone.strip()
        prof.business_name = payload.business_name.strip()
        prof.bio = payload.bio
        prof.experience_years = payload.experience_years
        prof.city = payload.city.strip()
        prof.service_area = payload.service_area
        prof.is_available = payload.is_available
        db.commit()
        return serialize_provider(ProviderDAO.get_by_id(db, prof.id))

    @staticmethod
    def set_profile_picture(db: Session, user: User, file_url: str) -> ProviderProfileOut:
        prof = ProviderService._require_provider_profile(db, user)
        prof.profile_picture_url = file_url
        db.commit()
        return serialize_provider(ProviderDAO.get_by_id(db, prof.id))

    @staticmethod
    def add_document(
        db: Session,
        user: User,
        document_type: str,
        document_number: str | None,
        file_url: str,
    ) -> ProviderDocumentOut:
        if document_type not in {"id_proof", "certificate", "license"}:
            raise AppException("document_type must be id_proof, certificate, or license")
        prof = ProviderService._require_provider_profile(db, user)
        doc = ProviderDocument(
            provider_id=prof.id,
            document_type=document_type,
            document_number=document_number.strip() if document_number else None,
            file_url=file_url,
            verification_status="pending",
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)
        return ProviderDocumentOut.model_validate(doc)

    @staticmethod
    def list_services(db: Session, user: User) -> list[ServiceOut]:
        prof = ProviderService._require_provider_profile(db, user)
        return [serialize_service(s) for s in ProviderDAO.list_services(db, prof.id)]

    @staticmethod
    def create_service(db: Session, user: User, payload: ServiceCreate) -> ServiceOut:
        prof = ProviderService._require_provider_profile(db, user)
        ProviderService._require_approved(prof)

        cat = CatalogDAO.get_category_by_id(db, payload.category_id)
        if not cat:
            raise NotFoundException("Selected category not found")
        if payload.discount_price is not None and payload.discount_price >= payload.price:
            raise AppException("Discount price must be lower than regular price")

        slug = f"{slugify(payload.title)}-{secrets.token_hex(3)}"
        svc = Service(
            category_id=cat.id,
            provider_id=prof.id,
            title=payload.title.strip(),
            slug=slug,
            short_description=payload.short_description.strip(),
            description=payload.description.strip(),
            price=payload.price,
            discount_price=payload.discount_price,
            duration_minutes=payload.duration_minutes,
            is_active=payload.is_active,
        )
        db.add(svc)
        db.flush()

        img_url = payload.image_url or cat.image_url or "/assets/images/cat-appliance.jpg"
        db.add(
            ServiceImage(
                service_id=svc.id,
                image_url=img_url,
                alt_text=svc.title,
                is_primary=True,
                sort_order=0,
            )
        )
        db.commit()
        return serialize_service(CatalogDAO.get_service_by_id(db, svc.id))

    @staticmethod
    def update_service(
        db: Session, user: User, service_id: int, payload: ServiceUpdate
    ) -> ServiceOut:
        prof = ProviderService._require_provider_profile(db, user)
        ProviderService._require_approved(prof)

        svc = CatalogDAO.get_service_by_id(db, service_id)
        if not svc or svc.provider_id != prof.id:
            raise NotFoundException("Service not found in your catalog")

        data = payload.model_dump(exclude_unset=True)
        image_url = data.pop("image_url", None)

        if "category_id" in data and not CatalogDAO.get_category_by_id(db, data["category_id"]):
            raise NotFoundException("Category not found")

        for field, value in data.items():
            setattr(svc, field, value)

        if svc.discount_price is not None and svc.discount_price >= svc.price:
            raise AppException("Discount price must be lower than regular price")

        if image_url:
            CatalogDAO.set_primary_image(db, svc.id, image_url, svc.title)

        db.commit()
        return serialize_service(CatalogDAO.get_service_by_id(db, svc.id))

    @staticmethod
    def delete_service(db: Session, user: User, service_id: int) -> None:
        prof = ProviderService._require_provider_profile(db, user)
        svc = CatalogDAO.get_service_by_id(db, service_id)
        if not svc or svc.provider_id != prof.id:
            raise NotFoundException("Service not found in your catalog")
        if svc.booking_items:
            svc.is_active = False
        else:
            db.delete(svc)
        db.commit()

    @staticmethod
    def list_bookings(db: Session, user: User, status: str | None = None) -> list[BookingOut]:
        prof = ProviderService._require_provider_profile(db, user)
        return [
            serialize_booking(b)
            for b in BookingDAO.list_by_provider(db, prof.id, status=status)
        ]

    @staticmethod
    def update_booking_status(
        db: Session, user: User, booking_id: int, new_status: str
    ) -> BookingOut:
        prof = ProviderService._require_provider_profile(db, user)
        ProviderService._require_approved(prof)

        booking = BookingDAO.get_by_id(db, booking_id)
        if not booking or booking.provider_id != prof.id:
            raise NotFoundException("Booking not found for this provider")

        allowed = ALLOWED_PROVIDER_TRANSITIONS.get(booking.status, set())
        if new_status not in allowed:
            raise AppException(
                f"Cannot transition booking from '{booking.status}' to '{new_status}'"
            )

        booking.status = new_status
        # Collect COD payment automatically when job is marked completed
        if new_status == "completed" and booking.payment:
            if booking.payment.payment_method == "cod" and booking.payment.payment_status == "pending":
                booking.payment.payment_status = "paid"
                booking.payment.paid_at = datetime.now(timezone.utc).replace(tzinfo=None)
                booking.payment.gateway_response_json = {"mode": "cod", "status": "collected"}

        db.commit()
        return serialize_booking(BookingDAO.get_by_id(db, booking_id))

    @staticmethod
    def get_earnings(db: Session, user: User) -> ProviderEarningsOut:
        prof = ProviderService._require_provider_profile(db, user)
        metrics = ProviderDAO.compute_earnings(db, prof.id)
        return ProviderEarningsOut(
            **metrics,
            average_rating=prof.average_rating,
            total_reviews=prof.total_reviews,
        )

    @staticmethod
    def list_reviews(db: Session, user: User) -> list[ReviewOut]:
        prof = ProviderService._require_provider_profile(db, user)
        return [serialize_review(r) for r in EngagementDAO.list_provider_reviews(db, prof.id)]
