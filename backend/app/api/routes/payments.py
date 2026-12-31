from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.api.deps import require_customer
from backend.app.core.config import get_settings
from backend.app.db.session import get_db
from backend.app.models import User
from backend.app.schemas.booking import BookingOut, PaymentTestVerifyRequest
from backend.app.services.payment_service import PaymentService


router = APIRouter(prefix="/payments", tags=["Payments"])


@router.get("/config")
def get_payment_config():
    settings = get_settings()
    return {
        "test_mode": settings.PAYMENT_TEST_MODE,
        "currency": settings.PAYMENT_CURRENCY,
        "methods": ["online_test", "cod"],
    }


@router.post("/test/verify", response_model=list[BookingOut])
def verify_test_payment(
    payload: PaymentTestVerifyRequest,
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db),
):
    return PaymentService.verify_test_payment(db, current_user.id, payload)
