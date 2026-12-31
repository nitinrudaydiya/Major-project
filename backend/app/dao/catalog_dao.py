from decimal import Decimal
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from backend.app.models import Category, ProviderProfile, Service, ServiceImage


class CatalogDAO:
    """Data access operations for dynamic categories and services."""

    @staticmethod
    def list_categories(db: Session, include_inactive: bool = False) -> list[tuple[Category, int]]:
        service_count_sq = (
            select(Service.category_id, func.count(Service.id).label("svc_count"))
            .join(ProviderProfile, ProviderProfile.id == Service.provider_id)
            .where(Service.is_active.is_(True), ProviderProfile.approval_status == "approved")
            .group_by(Service.category_id)
            .subquery()
        )
        stmt = select(
            Category, func.coalesce(service_count_sq.c.svc_count, 0)
        ).outerjoin(service_count_sq, Category.id == service_count_sq.c.category_id)
        if not include_inactive:
            stmt = stmt.where(Category.is_active.is_(True))
        stmt = stmt.order_by(Category.display_order.asc(), Category.name.asc())
        return list(db.execute(stmt).all())

    @staticmethod
    def get_category_by_id(db: Session, category_id: int) -> Category | None:
        return db.scalar(select(Category).where(Category.id == category_id))

    @staticmethod
    def get_category_by_slug(db: Session, slug: str) -> Category | None:
        return db.scalar(select(Category).where(Category.slug == slug))

    @staticmethod
    def search_services(
        db: Session,
        *,
        query: str | None = None,
        category_id: int | None = None,
        category_slug: str | None = None,
        min_price: Decimal | None = None,
        max_price: Decimal | None = None,
        min_rating: Decimal | None = None,
        sort_by: str = "popular",
        page: int = 1,
        page_size: int = 12,
        include_inactive: bool = False,
    ) -> tuple[list[Service], int]:
        stmt = (
            select(Service)
            .join(Category, Category.id == Service.category_id)
            .join(ProviderProfile, ProviderProfile.id == Service.provider_id)
            .options(
                joinedload(Service.category),
                joinedload(Service.provider),
                joinedload(Service.images),
            )
        )
        count_stmt = (
            select(func.count(Service.id))
            .join(Category, Category.id == Service.category_id)
            .join(ProviderProfile, ProviderProfile.id == Service.provider_id)
        )

        filters = []
        if not include_inactive:
            filters.extend([
                Service.is_active.is_(True),
                Category.is_active.is_(True),
                ProviderProfile.approval_status == "approved",
            ])
        if query:
            like = f"%{query.strip()}%"
            filters.append(
                or_(
                    Service.title.ilike(like),
                    Service.short_description.ilike(like),
                    Service.description.ilike(like),
                    Category.name.ilike(like),
                )
            )
        if category_id:
            filters.append(Service.category_id == category_id)
        if category_slug:
            filters.append(Category.slug == category_slug)

        effective_price = func.coalesce(Service.discount_price, Service.price)
        if min_price is not None:
            filters.append(effective_price >= min_price)
        if max_price is not None:
            filters.append(effective_price <= max_price)
        if min_rating is not None:
            filters.append(Service.average_rating >= min_rating)

        if filters:
            stmt = stmt.where(*filters)
            count_stmt = count_stmt.where(*filters)

        total = db.scalar(count_stmt) or 0

        if sort_by == "price_asc":
            stmt = stmt.order_by(effective_price.asc(), Service.id.desc())
        elif sort_by == "price_desc":
            stmt = stmt.order_by(effective_price.desc(), Service.id.desc())
        elif sort_by == "rating":
            stmt = stmt.order_by(Service.average_rating.desc(), Service.total_reviews.desc())
        elif sort_by == "newest":
            stmt = stmt.order_by(Service.created_at.desc())
        else:
            stmt = stmt.order_by(Service.total_reviews.desc(), Service.average_rating.desc(), Service.id.asc())

        offset = (page - 1) * page_size
        items = list(db.scalars(stmt.offset(offset).limit(page_size)).unique().all())
        return items, int(total)

    @staticmethod
    def get_service_by_id(db: Session, service_id: int) -> Service | None:
        stmt = (
            select(Service)
            .options(
                joinedload(Service.category),
                joinedload(Service.provider),
                joinedload(Service.images),
            )
            .where(Service.id == service_id)
        )
        return db.scalar(stmt)

    @staticmethod
    def set_primary_image(db: Session, service_id: int, image_url: str, alt_text: str) -> None:
        existing = db.scalar(
            select(ServiceImage).where(
                ServiceImage.service_id == service_id, ServiceImage.is_primary.is_(True)
            )
        )
        if existing:
            existing.image_url = image_url
            existing.alt_text = alt_text
        else:
            db.add(
                ServiceImage(
                    service_id=service_id,
                    image_url=image_url,
                    alt_text=alt_text,
                    is_primary=True,
                    sort_order=0,
                )
            )
