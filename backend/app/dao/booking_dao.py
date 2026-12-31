from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from backend.app.models import Booking, Payment


class BookingDAO:
    """Data access operations for bookings and payments."""

    @staticmethod
    def _base_query():
        return select(Booking).options(
            joinedload(Booking.customer),
            joinedload(Booking.provider),
            joinedload(Booking.address),
            joinedload(Booking.items),
            joinedload(Booking.payment),
            joinedload(Booking.review),
        )

    @staticmethod
    def get_by_id(db: Session, booking_id: int) -> Booking | None:
        return db.scalar(BookingDAO._base_query().where(Booking.id == booking_id))

    @staticmethod
    def get_by_code(db: Session, booking_code: str) -> Booking | None:
        return db.scalar(BookingDAO._base_query().where(Booking.booking_code == booking_code))

    @staticmethod
    def list_by_customer(db: Session, customer_id: int, status: str | None = None) -> list[Booking]:
        stmt = BookingDAO._base_query().where(Booking.customer_id == customer_id)
        if status:
            stmt = stmt.where(Booking.status == status)
        stmt = stmt.order_by(Booking.created_at.desc())
        return list(db.scalars(stmt).unique().all())

    @staticmethod
    def list_by_provider(db: Session, provider_id: int, status: str | None = None) -> list[Booking]:
        stmt = BookingDAO._base_query().where(Booking.provider_id == provider_id)
        if status:
            stmt = stmt.where(Booking.status == status)
        stmt = stmt.order_by(Booking.created_at.desc())
        return list(db.scalars(stmt).unique().all())

    @staticmethod
    def get_payment_by_booking(db: Session, booking_id: int) -> Payment | None:
        return db.scalar(select(Payment).where(Payment.booking_id == booking_id))
