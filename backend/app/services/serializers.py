from decimal import Decimal
from backend.app.models import Booking, Complaint, ProviderProfile, Review, Service
from backend.app.schemas.booking import BookingAddressOut, BookingItemOut, BookingOut, PaymentOut
from backend.app.schemas.catalog import ProviderBriefOut, ServiceImageOut, ServiceOut
from backend.app.schemas.engagement import ComplaintOut, ReviewOut
from backend.app.schemas.provider import ProviderDocumentOut, ProviderProfileOut


def serialize_service(svc: Service) -> ServiceOut:
    """Convert a Service ORM instance into ServiceOut."""
    primary_img = None
    if svc.images:
        primaries = [img.image_url for img in svc.images if img.is_primary]
        primary_img = primaries[0] if primaries else svc.images[0].image_url
    elif svc.category and svc.category.image_url:
        primary_img = svc.category.image_url

    effective = svc.discount_price if svc.discount_price is not None else svc.price

    return ServiceOut(
        id=svc.id,
        category_id=svc.category_id,
        category_name=svc.category.name if svc.category else None,
        category_slug=svc.category.slug if svc.category else None,
        provider_id=svc.provider_id,
        provider=ProviderBriefOut.model_validate(svc.provider) if svc.provider else None,
        title=svc.title,
        slug=svc.slug,
        short_description=svc.short_description,
        description=svc.description,
        price=Decimal(svc.price),
        discount_price=Decimal(svc.discount_price) if svc.discount_price is not None else None,
        effective_price=Decimal(effective),
        duration_minutes=svc.duration_minutes,
        average_rating=Decimal(svc.average_rating),
        total_reviews=svc.total_reviews,
        is_active=svc.is_active,
        primary_image=primary_img,
        images=[ServiceImageOut.model_validate(img) for img in svc.images],
        created_at=svc.created_at,
    )


def serialize_booking(b: Booking) -> BookingOut:
    """Convert a Booking ORM instance into BookingOut."""
    return BookingOut(
        id=b.id,
        booking_code=b.booking_code,
        customer_id=b.customer_id,
        customer_name=b.customer.full_name if b.customer else None,
        customer_phone=b.customer.phone if b.customer else None,
        provider_id=b.provider_id,
        provider_business_name=b.provider.business_name if b.provider else None,
        address=BookingAddressOut.model_validate(b.address) if b.address else None,
        scheduled_date=b.scheduled_date,
        scheduled_time_slot=b.scheduled_time_slot,
        status=b.status,
        subtotal_amount=Decimal(b.subtotal_amount),
        discount_amount=Decimal(b.discount_amount),
        tax_amount=Decimal(b.tax_amount),
        total_amount=Decimal(b.total_amount),
        customer_notes=b.customer_notes,
        cancellation_reason=b.cancellation_reason,
        items=[BookingItemOut.model_validate(item) for item in b.items],
        payment=PaymentOut.model_validate(b.payment) if b.payment else None,
        has_review=b.review is not None,
        created_at=b.created_at,
        updated_at=b.updated_at,
    )


def serialize_provider(p: ProviderProfile) -> ProviderProfileOut:
    """Convert a ProviderProfile ORM instance into ProviderProfileOut."""
    return ProviderProfileOut(
        id=p.id,
        user_id=p.user_id,
        full_name=p.user.full_name if p.user else "",
        email=p.user.email if p.user else "",
        phone=p.user.phone if p.user else "",
        business_name=p.business_name,
        bio=p.bio,
        experience_years=p.experience_years,
        city=p.city,
        service_area=p.service_area,
        profile_picture_url=p.profile_picture_url,
        approval_status=p.approval_status,
        rejection_reason=p.rejection_reason,
        average_rating=Decimal(p.average_rating),
        total_reviews=p.total_reviews,
        is_available=p.is_available,
        documents=[ProviderDocumentOut.model_validate(d) for d in p.documents],
    )


def serialize_review(r: Review) -> ReviewOut:
    """Convert a Review ORM instance into ReviewOut."""
    return ReviewOut(
        id=r.id,
        booking_id=r.booking_id,
        service_id=r.service_id,
        service_title=r.service.title if r.service else None,
        customer_id=r.customer_id,
        customer_name=r.customer.full_name if r.customer else None,
        provider_id=r.provider_id,
        rating=r.rating,
        comment=r.comment,
        is_visible=r.is_visible,
        created_at=r.created_at,
    )


def serialize_complaint(c: Complaint) -> ComplaintOut:
    """Convert a Complaint ORM instance into ComplaintOut."""
    return ComplaintOut(
        id=c.id,
        ticket_number=c.ticket_number,
        booking_id=c.booking_id,
        booking_code=c.booking.booking_code if c.booking else None,
        customer_id=c.customer_id,
        customer_name=c.customer.full_name if c.customer else None,
        subject=c.subject,
        description=c.description,
        status=c.status,
        admin_resolution_notes=c.admin_resolution_notes,
        created_at=c.created_at,
        updated_at=c.updated_at,
    )
