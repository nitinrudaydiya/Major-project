from decimal import Decimal
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from backend.app.models import Complaint, ProviderProfile, Review, Service


class EngagementDAO:
    """Data access operations for customer reviews and support complaints."""

    @staticmethod
    def list_service_reviews(db: Session, service_id: int) -> list[Review]:
        stmt = (
            select(Review)
            .options(joinedload(Review.customer), joinedload(Review.service))
            .where(Review.service_id == service_id, Review.is_visible.is_(True))
            .order_by(Review.created_at.desc())
        )
        return list(db.scalars(stmt).all())

    @staticmethod
    def list_public_highlights(db: Session, limit: int = 6) -> list[Review]:
        stmt = (
            select(Review)
            .options(joinedload(Review.customer), joinedload(Review.service))
            .where(Review.is_visible.is_(True), Review.rating >= 4)
            .order_by(Review.created_at.desc())
            .limit(limit)
        )
        return list(db.scalars(stmt).all())

    @staticmethod
    def list_provider_reviews(db: Session, provider_id: int) -> list[Review]:
        stmt = (
            select(Review)
            .options(joinedload(Review.customer), joinedload(Review.service))
            .where(Review.provider_id == provider_id, Review.is_visible.is_(True))
            .order_by(Review.created_at.desc())
        )
        return list(db.scalars(stmt).all())

    @staticmethod
    def recalculate_service_and_provider_ratings(
        db: Session, service_id: int, provider_id: int
    ) -> None:
        svc_avg, svc_cnt = db.execute(
            select(
                func.coalesce(func.avg(Review.rating), 0),
                func.count(Review.id),
            ).where(Review.service_id == service_id, Review.is_visible.is_(True))
        ).one()

        svc = db.scalar(select(Service).where(Service.id == service_id))
        if svc:
            svc.average_rating = Decimal(str(round(float(svc_avg or 0), 2)))
            svc.total_reviews = int(svc_cnt or 0)

        prov_avg, prov_cnt = db.execute(
            select(
                func.coalesce(func.avg(Review.rating), 0),
                func.count(Review.id),
            ).where(Review.provider_id == provider_id, Review.is_visible.is_(True))
        ).one()

        prov = db.scalar(select(ProviderProfile).where(ProviderProfile.id == provider_id))
        if prov:
            prov.average_rating = Decimal(str(round(float(prov_avg or 0), 2)))
            prov.total_reviews = int(prov_cnt or 0)

    @staticmethod
    def list_customer_complaints(db: Session, customer_id: int) -> list[Complaint]:
        stmt = (
            select(Complaint)
            .options(joinedload(Complaint.booking), joinedload(Complaint.customer))
            .where(Complaint.customer_id == customer_id)
            .order_by(Complaint.created_at.desc())
        )
        return list(db.scalars(stmt).all())
