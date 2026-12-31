from decimal import Decimal
import re
from sqlalchemy.orm import Session

from backend.app.dao.booking_dao import BookingDAO
from backend.app.dao.catalog_dao import CatalogDAO
from backend.app.models import User


STOPWORDS = {
    "what", "is", "the", "price", "of", "for", "how", "much", "does", "cost",
    "book", "need", "help", "with", "my", "booking", "status", "can", "you",
    "recommend", "best", "service", "services", "in", "a", "an", "to", "me",
    "please", "tell", "about", "available", "options", "show", "find", "and",
}


def extract_keywords(message: str) -> list[str]:
    """Extract meaningful search tokens from a customer message."""
    tokens = re.findall(r"[a-z0-9]+", message.lower())
    return [t for t in tokens if len(t) >= 2 and t not in STOPWORDS]


def build_database_context(db: Session, user: User | None, message: str) -> dict:
    """Gather live categories, matching services/prices, and user bookings from MySQL."""
    categories = CatalogDAO.list_categories(db, include_inactive=False)
    keywords = extract_keywords(message)

    matched_services = []
    seen_ids = set()
    for kw in keywords[:4]:
        items, _ = CatalogDAO.search_services(db, query=kw, page=1, page_size=4)
        for svc in items:
            if svc.id not in seen_ids:
                seen_ids.add(svc.id)
                matched_services.append(svc)

    if not matched_services:
        items, _ = CatalogDAO.search_services(db, sort_by="popular", page=1, page_size=6)
        matched_services = items

    user_bookings = []
    if user and user.role == "customer":
        user_bookings = BookingDAO.list_by_customer(db, user.id)[:5]

    cat_lines = [f"- {cat.name} (slug: {cat.slug}, {cnt} services)" for cat, cnt in categories]
    svc_lines = []
    suggested_actions = []
    for svc in matched_services[:6]:
        eff = Decimal(svc.discount_price if svc.discount_price is not None else svc.price)
        svc_lines.append(
            f"- [ID {svc.id}] {svc.title} ({svc.category.name if svc.category else 'General'}): "
            f"INR {eff:.0f} (MRP INR {Decimal(svc.price):.0f}), {svc.duration_minutes} mins, "
            f"rating {svc.average_rating}/5 — {svc.short_description}"
        )
        suggested_actions.append(
            {
                "label": f"View {svc.title} (Rs.{eff:.0f})",
                "url": f"/service-detail.html?id={svc.id}",
            }
        )

    booking_lines = []
    for b in user_bookings:
        item_names = ", ".join(i.service_title_snapshot for i in b.items)
        pay_status = b.payment.payment_status if b.payment else "unknown"
        booking_lines.append(
            f"- {b.booking_code}: status={b.status}, date={b.scheduled_date} ({b.scheduled_time_slot}), "
            f"total=INR {b.total_amount}, payment={pay_status}, items=[{item_names}]"
        )

    return {
        "categories_text": "\n".join(cat_lines) or "No active categories.",
        "services_text": "\n".join(svc_lines) or "No matching services found.",
        "bookings_text": "\n".join(booking_lines) if booking_lines else None,
        "matched_services": matched_services[:6],
        "user_bookings": user_bookings,
        "suggested_actions": suggested_actions[:3],
        "is_authenticated": user is not None,
        "user_name": user.full_name if user else "Guest",
        "user_role": user.role if user else "guest",
    }
