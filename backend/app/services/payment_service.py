from datetime import datetime, timezone
import secrets
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.core.exceptions import AppException, ForbiddenException, NotFoundException
from backend.app.dao.booking_dao import BookingDAO
from backend.app.schemas.booking import BookingOut, PaymentTestVerifyRequest
from backend.app.services.serializers import serialize_booking


class PaymentService:
    """Test-mode online payment verification and COD status handling."""

    @staticmethod
    def verify_test_payment(
        db: Session, customer_id: int, payload: PaymentTestVerifyRequest
    ) -> list[BookingOut]:
        settings = get_settings()
        if not settings.PAYMENT_TEST_MODE:
            raise AppException("Test payment mode is disabled")

        updated_ids: list[int] = []
        now = datetime.now(timezone.utc).replace(tzinfo=None)

        for bid in payload.booking_ids:
            booking = BookingDAO.get_by_id(db, bid)
            if not booking:
                raise NotFoundException(f"Booking #{bid} not found")
            if booking.customer_id != customer_id:
                raise ForbiddenException("Cannot pay for another customer's booking")
            if not booking.payment:
                raise NotFoundException(f"Payment record missing for booking #{bid}")
            if booking.payment.payment_method != "online_test":
                raise AppException("Booking is configured for Cash on Delivery, not online checkout")

            if payload.simulate_outcome == "success":
                booking.payment.payment_status = "paid"
                booking.payment.paid_at = now
                booking.payment.transaction_reference = f"LFTEST-{secrets.token_hex(5).upper()}"
                booking.payment.gateway_response_json = {
                    "mode": "test",
                    "channel": payload.payment_channel,
                    "last4": payload.last4,
                    "status": "captured",
                    "verified_at": now.isoformat(),
                }
            else:
                booking.payment.payment_status = "failed"
                booking.payment.gateway_response_json = {
                    "mode": "test",
                    "channel": payload.payment_channel,
                    "status": "declined_by_test_gateway",
                }
            updated_ids.append(booking.id)

        db.commit()
        return [serialize_booking(BookingDAO.get_by_id(db, bid)) for bid in updated_ids]
