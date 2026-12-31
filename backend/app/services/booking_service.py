from collections import defaultdict
from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
import secrets

from sqlalchemy.orm import Session

from backend.app.core.exceptions import AppException, ForbiddenException, NotFoundException
from backend.app.dao.booking_dao import BookingDAO
from backend.app.dao.catalog_dao import CatalogDAO
from backend.app.dao.user_dao import UserDAO
from backend.app.models import Booking, BookingItem, Payment
from backend.app.schemas.booking import BookingOut, CheckoutRequest
from backend.app.services.serializers import serialize_booking


TAX_RATE = Decimal("0.05")  # 5% platform & service GST


class BookingService:
    """Customer checkout, booking tracking, and cancellation transactions."""

    @staticmethod
    def checkout(db: Session, customer_id: int, payload: CheckoutRequest) -> list[BookingOut]:
        if payload.scheduled_date < date.today():
            raise AppException("Scheduled date cannot be in the past")

        address = UserDAO.get_address(db, payload.address_id, customer_id)
        if not address:
            raise NotFoundException("Selected service address was not found")

        # Validate items and group by provider so each booking maps to one provider
        grouped_items: dict[int, list[tuple]] = defaultdict(list)
        for item_in in payload.items:
            svc = CatalogDAO.get_service_by_id(db, item_in.service_id)
            if not svc or not svc.is_active:
                raise NotFoundException(f"Service #{item_in.service_id} is unavailable")
            if not svc.provider or svc.provider.approval_status != "approved":
                raise AppException(f"Provider for '{svc.title}' is not currently approved")
            grouped_items[svc.provider_id].append((svc, item_in.quantity))

        created_ids: list[int] = []
        for provider_id, lines in grouped_items.items():
            subtotal = Decimal("0.00")
            discount_saved = Decimal("0.00")
            booking_items: list[BookingItem] = []

            for svc, qty in lines:
                effective = svc.discount_price if svc.discount_price is not None else svc.price
                line_total = (Decimal(effective) * qty).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                )
                subtotal += line_total
                if svc.discount_price is not None and svc.price > svc.discount_price:
                    discount_saved += (svc.price - svc.discount_price) * qty

                booking_items.append(
                    BookingItem(
                        service_id=svc.id,
                        service_title_snapshot=svc.title,
                        unit_price=Decimal(effective),
                        quantity=qty,
                        line_total=line_total,
                    )
                )

            tax_amount = (subtotal * TAX_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            total_amount = (subtotal + tax_amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

            booking_code = f"LF-{datetime.now(timezone.utc).strftime('%y%m%d')}-{secrets.token_hex(3).upper()}"
            booking = Booking(
                booking_code=booking_code,
                customer_id=customer_id,
                provider_id=provider_id,
                address_id=address.id,
                scheduled_date=payload.scheduled_date,
                scheduled_time_slot=payload.scheduled_time_slot.strip(),
                status="pending",
                subtotal_amount=subtotal,
                discount_amount=discount_saved,
                tax_amount=tax_amount,
                total_amount=total_amount,
                customer_notes=payload.customer_notes,
            )
            db.add(booking)
            db.flush()

            for bi in booking_items:
                bi.booking_id = booking.id
                db.add(bi)

            payment = Payment(
                booking_id=booking.id,
                payment_method=payload.payment_method,
                payment_status="pending",
                amount=total_amount,
                transaction_reference=f"TXN-{secrets.token_hex(6).upper()}",
                gateway_name="cod_doorstep" if payload.payment_method == "cod" else "localfix_test_pay",
                gateway_response_json={
                    "mode": "test" if payload.payment_method == "online_test" else "cod",
                    "status": "initiated",
                },
            )
            db.add(payment)
            db.flush()
            created_ids.append(booking.id)

        db.commit()
        return [serialize_booking(BookingDAO.get_by_id(db, bid)) for bid in created_ids]

    @staticmethod
    def list_customer_bookings(
        db: Session, customer_id: int, status: str | None = None
    ) -> list[BookingOut]:
        bookings = BookingDAO.list_by_customer(db, customer_id, status=status)
        return [serialize_booking(b) for b in bookings]

    @staticmethod
    def get_customer_booking(db: Session, customer_id: int, booking_id: int) -> BookingOut:
        booking = BookingDAO.get_by_id(db, booking_id)
        if not booking:
            raise NotFoundException("Booking not found")
        if booking.customer_id != customer_id:
            raise ForbiddenException("You cannot access another customer's booking")
        return serialize_booking(booking)

    @staticmethod
    def cancel_booking(
        db: Session, customer_id: int, booking_id: int, reason: str
    ) -> BookingOut:
        booking = BookingDAO.get_by_id(db, booking_id)
        if not booking:
            raise NotFoundException("Booking not found")
        if booking.customer_id != customer_id:
            raise ForbiddenException("You cannot cancel another customer's booking")
        if booking.status not in {"pending", "accepted"}:
            raise AppException(
                f"Booking in '{booking.status}' status can no longer be cancelled"
            )

        booking.status = "cancelled"
        booking.cancellation_reason = reason.strip() or "Cancelled by customer"

        if booking.payment:
            if booking.payment.payment_status == "paid":
                booking.payment.payment_status = "refunded"
            elif booking.payment.payment_status == "pending":
                booking.payment.payment_status = "failed"

        db.commit()
        return serialize_booking(BookingDAO.get_by_id(db, booking_id))
