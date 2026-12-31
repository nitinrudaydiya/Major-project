from decimal import Decimal
import re
from sqlalchemy.orm import Session

from backend.app.core.exceptions import NotFoundException
from backend.app.dao.catalog_dao import CatalogDAO
from backend.app.dao.engagement_dao import EngagementDAO
from backend.app.schemas.catalog import CategoryOut, ServiceListResponse, ServiceOut
from backend.app.schemas.engagement import ReviewOut
from backend.app.services.serializers import serialize_review, serialize_service


def slugify(text: str) -> str:
    """Create a URL-safe slug from text."""
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "item"


class CatalogService:
    """Public service catalog browsing, search, and details."""

    @staticmethod
    def list_categories(db: Session, include_inactive: bool = False) -> list[CategoryOut]:
        rows = CatalogDAO.list_categories(db, include_inactive=include_inactive)
        return [
            CategoryOut(
                id=cat.id,
                name=cat.name,
                slug=cat.slug,
                description=cat.description,
                icon_class=cat.icon_class,
                image_url=cat.image_url,
                display_order=cat.display_order,
                is_active=cat.is_active,
                service_count=int(cnt),
            )
            for cat, cnt in rows
        ]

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
    ) -> ServiceListResponse:
        items, total = CatalogDAO.search_services(
            db,
            query=query,
            category_id=category_id,
            category_slug=category_slug,
            min_price=min_price,
            max_price=max_price,
            min_rating=min_rating,
            sort_by=sort_by,
            page=page,
            page_size=page_size,
        )
        return ServiceListResponse(
            items=[serialize_service(s) for s in items],
            total=total,
            page=page,
            page_size=page_size,
        )

    @staticmethod
    def get_service_detail(db: Session, service_id: int) -> ServiceOut:
        svc = CatalogDAO.get_service_by_id(db, service_id)
        if not svc:
            raise NotFoundException("Service not found")
        return serialize_service(svc)

    @staticmethod
    def get_service_reviews(db: Session, service_id: int) -> list[ReviewOut]:
        svc = CatalogDAO.get_service_by_id(db, service_id)
        if not svc:
            raise NotFoundException("Service not found")
        reviews = EngagementDAO.list_service_reviews(db, service_id)
        return [serialize_review(r) for r in reviews]

    @staticmethod
    def get_public_highlights(db: Session, limit: int = 6) -> list[ReviewOut]:
        return [serialize_review(r) for r in EngagementDAO.list_public_highlights(db, limit=limit)]
