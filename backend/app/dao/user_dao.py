from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from backend.app.models import Address, CustomerProfile, User


class UserDAO:
    """Data access operations for users, customer profiles, and addresses."""

    @staticmethod
    def get_by_id(db: Session, user_id: int) -> User | None:
        stmt = (
            select(User)
            .options(joinedload(User.customer_profile), joinedload(User.provider_profile))
            .where(User.id == user_id)
        )
        return db.scalar(stmt)

    @staticmethod
    def get_by_email(db: Session, email: str) -> User | None:
        stmt = (
            select(User)
            .options(joinedload(User.provider_profile))
            .where(User.email == email.lower().strip())
        )
        return db.scalar(stmt)

    @staticmethod
    def get_by_reset_token(db: Session, token: str) -> User | None:
        return db.scalar(select(User).where(User.reset_token == token))

    @staticmethod
    def list_addresses(db: Session, user_id: int) -> list[Address]:
        stmt = (
            select(Address)
            .where(Address.user_id == user_id)
            .order_by(Address.is_default.desc(), Address.created_at.desc())
        )
        return list(db.scalars(stmt).all())

    @staticmethod
    def get_address(db: Session, address_id: int, user_id: int) -> Address | None:
        return db.scalar(
            select(Address).where(Address.id == address_id, Address.user_id == user_id)
        )

    @staticmethod
    def clear_default_addresses(db: Session, user_id: int) -> None:
        db.execute(
            update(Address).where(Address.user_id == user_id).values(is_default=False)
        )

    @staticmethod
    def get_or_create_customer_profile(db: Session, user_id: int) -> CustomerProfile:
        prof = db.scalar(select(CustomerProfile).where(CustomerProfile.user_id == user_id))
        if not prof:
            prof = CustomerProfile(user_id=user_id)
            db.add(prof)
            db.flush()
        return prof
