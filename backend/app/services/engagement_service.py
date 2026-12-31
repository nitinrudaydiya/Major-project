from datetime import datetime, timezone
import secrets
from sqlalchemy.orm import Session

from backend.app.core.exceptions import AppException, ConflictException, ForbiddenException, NotFoundException
from backend.app.dao.booking_dao import BookingDAO
from backend.app.dao.engagement_dao import EngagementDAO
from backend.app.models import Complaint, Review
from backend.app.schemas.engagement import ComplaintCreate, ComplaintOut, ReviewCreate, ReviewOut
from backend.app.services.serializers import serialize_complaint, serialize_review


class EngagementService:
    """Customer verified reviews and support complaint filing."""

    @staticmethod
    def create_review(db: Session, customer_id: int, payload: ReviewCreate) -> ReviewOut:
        booking = BookingDAO.get_by_id(db, payload.booking_id)
        if not booking:
            raise NotFoundException("Booking not found")
        if booking.customer_id != customer_id:
            raise ForbiddenException("You can only review your own bookings")
        if booking.status != "completed":
            raise AppException("You can only review a completed booking")
        if booking.review is not None:
            raise ConflictException("A review has already been submitted for this booking")
        if not booking.items:
            raise AppException("Booking has no service items to review")

        primary_service_id = booking.items[0].service_id
        review = Review(
            booking_id=booking.id,
            service_id=primary_service_id,
            customer_id=customer_id,
            provider_id=booking.provider_id,
            rating=payload.rating,
            comment=payload.comment.strip(),
            is_visible=True,
        )
        db.add(review)
        db.flush()

        EngagementDAO.recalculate_service_and_provider_ratings(
            db, service_id=primary_service_id, provider_id=booking.provider_id
        )
        db.commit()
        db.refresh(review)
        # Re-fetch relationships cleanly
        reviews = EngagementDAO.list_service_reviews(db, primary_service_id)
        created = next((r for r in reviews if r.id == review.id), review)
        return serialize_review(created)

    @staticmethod
    def create_complaint(db: Session, customer_id: int, payload: ComplaintCreate) -> ComplaintOut:
        booking = BookingDAO.get_by_id(db, payload.booking_id)
        if not booking:
            raise NotFoundException("Booking not found")
        if booking.customer_id != customer_id:
            raise ForbiddenException("You can only file complaints for your own bookings")

        ticket = f"TKT-{datetime.now(timezone.utc).strftime('%y%m')}-{secrets.token_hex(3).upper()}"
        complaint = Complaint(
            ticket_number=ticket,
            booking_id=booking.id,
            customer_id=customer_id,
            subject=payload.subject.strip(),
            description=payload.description.strip(),
            status="open",
        )
        db.add(complaint)
        db.commit()

        rows = EngagementDAO.list_customer_complaints(db, customer_id)
        created = next((c for c in rows if c.id == complaint.id), complaint)
        return serialize_complaint(created)

    @staticmethod
    def list_customer_complaints(db: Session, customer_id: int) -> list[ComplaintOut]:
        return [serialize_complaint(c) for c in EngagementDAO.list_customer_complaints(db, customer_id)]
