from decimal import Decimal
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.schemas.catalog import ServiceListResponse, ServiceOut
from backend.app.schemas.engagement import ContactInquiryRequest, ReviewOut
from backend.app.services.catalog_service import CatalogService


router = APIRouter(prefix="/services", tags=["Services"])


@router.get("", response_model=ServiceListResponse)
def list_services(
    q: str | None = Query(default=None, max_length=120),
    category_id: int | None = Query(default=None),
    category_slug: str | None = Query(default=None),
    min_price: Decimal | None = Query(default=None, ge=0),
    max_price: Decimal | None = Query(default=None, ge=0),
    min_rating: Decimal | None = Query(default=None, ge=0, le=5),
    sort_by: str = Query(default="popular", pattern="^(popular|price_asc|price_desc|rating|newest)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=60),
    db: Session = Depends(get_db),
):
    return CatalogService.search_services(
        db,
        query=q,
        category_id=category_id,
        category_slug=category_slug,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        sort_by=sort_by,
        page=page,
        page_size=page_size,
    )


@router.get("/highlights/reviews", response_model=list[ReviewOut])
def get_public_reviews(limit: int = Query(default=6, ge=1, le=20), db: Session = Depends(get_db)):
    return CatalogService.get_public_highlights(db, limit=limit)


@router.post("/contact")
def submit_contact_inquiry(payload: ContactInquiryRequest):
    return {
        "status": "received",
        "message": f"Thank you, {payload.name}. Our LocalFix support team has received your inquiry about '{payload.topic}' and will reach out to {payload.email}.",
    }


@router.get("/{service_id}", response_model=ServiceOut)
def get_service_detail(service_id: int, db: Session = Depends(get_db)):
    return CatalogService.get_service_detail(db, service_id)


@router.get("/{service_id}/reviews", response_model=list[ReviewOut])
def get_service_reviews(service_id: int, db: Session = Depends(get_db)):
    return CatalogService.get_service_reviews(db, service_id)
