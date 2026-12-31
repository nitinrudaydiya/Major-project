from decimal import Decimal
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from backend.app.models import Booking, Payment, ProviderDocument, ProviderProfile, Service


class ProviderDAO:
    """Data access operations for service providers, documents, services, and earnings."""

    @staticmethod
    def get_by_user_id(db: Session, user_id: int) -> ProviderProfile | None:
        stmt = (
            select(ProviderProfile)
            .options(joinedload(ProviderProfile.user), joinedload(ProviderProfile.documents))
            .where(ProviderProfile.user_id == user_id)
        )
        return db.scalar(stmt)

    @staticmethod
    def get_by_id(db: Session, provider_id: int) -> ProviderProfile | None:
        stmt = (
            select(ProviderProfile)
            .options(joinedload(ProviderProfile.user), joinedload(ProviderProfile.documents))
            .where(ProviderProfile.id == provider_id)
        )
        return db.scalar(stmt)

    @staticmethod
    def list_services(db: Session, provider_id: int) -> list[Service]:
        stmt = (
            select(Service)
            .options(
                joinedload(Service.category),
                joinedload(Service.provider),
                joinedload(Service.images),
            )
            .where(Service.provider_id == provider_id)
            .order_by(Service.created_at.desc())
        )
        return list(db.scalars(stmt).unique().all())

    @staticmethod
    def get_document(db: Session, doc_id: int, provider_id: int) -> ProviderDocument | None:
        return db.scalar(
            select(ProviderDocument).where(
                ProviderDocument.id == doc_id, ProviderDocument.provider_id == provider_id
            )
        )

    @staticmethod
    def compute_earnings(db: Session, provider_id: int) -> dict:
        completed_total = db.scalar(
            select(func.coalesce(func.sum(Booking.total_amount), 0)).where(
                Booking.provider_id == provider_id, Booking.status == "completed"
            )
        ) or Decimal("0.00")

        paid_total = db.scalar(
            select(func.coalesce(func.sum(Payment.amount), 0))
            .join(Booking, Booking.id == Payment.booking_id)
            .where(
                Booking.provider_id == provider_id,
                Payment.payment_status == "paid",
                Booking.status != "cancelled",
            )
        ) or Decimal("0.00")

        pending_cod = db.scalar(
            select(func.coalesce(func.sum(Payment.amount), 0))
            .join(Booking, Booking.id == Payment.booking_id)
            .where(
                Booking.provider_id == provider_id,
                Payment.payment_method == "cod",
                Payment.payment_status == "pending",
                Booking.status.in_(["accepted", "in_progress", "completed"]),
            )
        ) or Decimal("0.00")

        completed_jobs = db.scalar(
            select(func.count(Booking.id)).where(
                Booking.provider_id == provider_id, Booking.status == "completed"
            )
        ) or 0
        active_jobs = db.scalar(
            select(func.count(Booking.id)).where(
                Booking.provider_id == provider_id,
                Booking.status.in_(["accepted", "in_progress"]),
            )
        ) or 0
        pending_requests = db.scalar(
            select(func.count(Booking.id)).where(
                Booking.provider_id == provider_id, Booking.status == "pending"
            )
        ) or 0

        return {
            "total_earnings": Decimal(completed_total),
            "paid_earnings": Decimal(paid_total),
            "pending_cod_earnings": Decimal(pending_cod),
            "completed_jobs": int(completed_jobs),
            "active_jobs": int(active_jobs),
            "pending_requests": int(pending_requests),
        }
