from decimal import Decimal
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from backend.app.models import (
    Booking,
    BookingItem,
    Category,
    Complaint,
    Payment,
    ProviderProfile,
    Review,
    Service,
    User,
)


class AdminDAO:
    """Data access and live aggregation queries for the Admin dashboard."""

    @staticmethod
    def get_dashboard_stats(db: Session) -> dict:
        total_customers = db.scalar(select(func.count(User.id)).where(User.role == "customer")) or 0
        total_providers = db.scalar(select(func.count(ProviderProfile.id))) or 0
        pending_providers = db.scalar(
            select(func.count(ProviderProfile.id)).where(
                ProviderProfile.approval_status == "pending"
            )
        ) or 0
        approved_providers = db.scalar(
            select(func.count(ProviderProfile.id)).where(
                ProviderProfile.approval_status == "approved"
            )
        ) or 0
        total_categories = db.scalar(select(func.count(Category.id))) or 0
        total_services = db.scalar(select(func.count(Service.id))) or 0
        total_bookings = db.scalar(select(func.count(Booking.id))) or 0
        completed_bookings = db.scalar(
            select(func.count(Booking.id)).where(Booking.status == "completed")
        ) or 0
        open_complaints = db.scalar(
            select(func.count(Complaint.id)).where(Complaint.status.in_(["open", "in_review"]))
        ) or 0

        total_revenue = db.scalar(
            select(func.coalesce(func.sum(Booking.total_amount), 0)).where(
                Booking.status.notin_(["cancelled", "rejected"])
            )
        ) or Decimal("0.00")

        paid_revenue = db.scalar(
            select(func.coalesce(func.sum(Payment.amount), 0)).where(
                Payment.payment_status == "paid"
            )
        ) or Decimal("0.00")

        cat_rows = db.execute(
            select(
                Category.name,
                func.count(func.distinct(BookingItem.booking_id)).label("b_count"),
                func.coalesce(func.sum(BookingItem.line_total), 0).label("rev"),
            )
            .join(Service, Service.category_id == Category.id)
            .join(BookingItem, BookingItem.service_id == Service.id)
            .join(Booking, Booking.id == BookingItem.booking_id)
            .where(Booking.status.notin_(["cancelled", "rejected"]))
            .group_by(Category.id, Category.name)
            .order_by(func.sum(BookingItem.line_total).desc())
        ).all()

        category_breakdown = [
            {
                "category_name": row[0],
                "bookings_count": int(row[1]),
                "revenue": Decimal(row[2] or 0),
            }
            for row in cat_rows
        ]

        # Monthly revenue grouping computed portably in Python from non-cancelled bookings
        bookings_for_months = db.execute(
            select(Booking.created_at, Booking.total_amount).where(
                Booking.status.notin_(["cancelled", "rejected"])
            )
        ).all()
        month_buckets: dict[str, dict] = {}
        for created_at, amt in bookings_for_months:
            key = created_at.strftime("%Y-%m")
            bucket = month_buckets.setdefault(key, {"bookings_count": 0, "revenue": Decimal("0.00")})
            bucket["bookings_count"] += 1
            bucket["revenue"] += Decimal(amt or 0)

        monthly_revenue = [
            {"month": k, "bookings_count": v["bookings_count"], "revenue": v["revenue"]}
            for k, v in sorted(month_buckets.items())
        ]

        return {
            "total_customers": int(total_customers),
            "total_providers": int(total_providers),
            "pending_providers": int(pending_providers),
            "approved_providers": int(approved_providers),
            "total_categories": int(total_categories),
            "total_services": int(total_services),
            "total_bookings": int(total_bookings),
            "completed_bookings": int(completed_bookings),
            "open_complaints": int(open_complaints),
            "total_revenue": Decimal(total_revenue),
            "paid_revenue": Decimal(paid_revenue),
            "category_breakdown": category_breakdown,
            "monthly_revenue": monthly_revenue,
        }

    @staticmethod
    def list_customers(db: Session) -> list[User]:
        stmt = (
            select(User)
            .where(User.role == "customer")
            .order_by(User.created_at.desc())
        )
        return list(db.scalars(stmt).all())

    @staticmethod
    def list_providers(db: Session, status: str | None = None) -> list[ProviderProfile]:
        stmt = select(ProviderProfile).options(
            joinedload(ProviderProfile.user),
            joinedload(ProviderProfile.documents),
        )
        if status:
            stmt = stmt.where(ProviderProfile.approval_status == status)
        stmt = stmt.order_by(ProviderProfile.created_at.desc())
        return list(db.scalars(stmt).unique().all())

    @staticmethod
    def list_all_bookings(db: Session, status: str | None = None) -> list[Booking]:
        stmt = select(Booking).options(
            joinedload(Booking.customer),
            joinedload(Booking.provider),
            joinedload(Booking.address),
            joinedload(Booking.items),
            joinedload(Booking.payment),
            joinedload(Booking.review),
        )
        if status:
            stmt = stmt.where(Booking.status == status)
        stmt = stmt.order_by(Booking.created_at.desc())
        return list(db.scalars(stmt).unique().all())

    @staticmethod
    def list_all_payments(db: Session) -> list[Payment]:
        stmt = select(Payment).order_by(Payment.created_at.desc())
        return list(db.scalars(stmt).all())

    @staticmethod
    def list_all_complaints(db: Session, status: str | None = None) -> list[Complaint]:
        stmt = select(Complaint).options(
            joinedload(Complaint.customer),
            joinedload(Complaint.booking),
        )
        if status:
            stmt = stmt.where(Complaint.status == status)
        stmt = stmt.order_by(Complaint.created_at.desc())
        return list(db.scalars(stmt).unique().all())

    @staticmethod
    def list_all_reviews(db: Session) -> list[Review]:
        stmt = select(Review).options(
            joinedload(Review.customer),
            joinedload(Review.service),
        ).order_by(Review.created_at.desc())
        return list(db.scalars(stmt).unique().all())
