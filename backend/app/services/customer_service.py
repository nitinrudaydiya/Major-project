from sqlalchemy.orm import Session

from backend.app.core.exceptions import NotFoundException
from backend.app.dao.user_dao import UserDAO
from backend.app.models import Address, User
from backend.app.schemas.user import AddressCreate, AddressUpdate, CustomerProfileOut, CustomerProfileUpdate


class CustomerService:
    """Customer profile and saved address management."""

    @staticmethod
    def get_profile(db: Session, user: User) -> CustomerProfileOut:
        prof = UserDAO.get_or_create_customer_profile(db, user.id)
        db.commit()
        return CustomerProfileOut(
            id=user.id,
            full_name=user.full_name,
            email=user.email,
            phone=user.phone,
            role=user.role,
            avatar_url=prof.avatar_url,
            date_of_birth=prof.date_of_birth,
            preferred_city=prof.preferred_city,
        )

    @staticmethod
    def update_profile(
        db: Session, user: User, payload: CustomerProfileUpdate
    ) -> CustomerProfileOut:
        prof = UserDAO.get_or_create_customer_profile(db, user.id)
        user.full_name = payload.full_name.strip()
        user.phone = payload.phone.strip()
        prof.date_of_birth = payload.date_of_birth
        prof.preferred_city = payload.preferred_city
        db.commit()
        db.refresh(user)
        db.refresh(prof)
        return CustomerProfileOut(
            id=user.id,
            full_name=user.full_name,
            email=user.email,
            phone=user.phone,
            role=user.role,
            avatar_url=prof.avatar_url,
            date_of_birth=prof.date_of_birth,
            preferred_city=prof.preferred_city,
        )

    @staticmethod
    def update_avatar(db: Session, user: User, avatar_url: str) -> CustomerProfileOut:
        prof = UserDAO.get_or_create_customer_profile(db, user.id)
        prof.avatar_url = avatar_url
        db.commit()
        return CustomerService.get_profile(db, user)

    @staticmethod
    def list_addresses(db: Session, user_id: int) -> list[Address]:
        return UserDAO.list_addresses(db, user_id)

    @staticmethod
    def create_address(db: Session, user_id: int, payload: AddressCreate) -> Address:
        existing = UserDAO.list_addresses(db, user_id)
        should_default = payload.is_default or len(existing) == 0
        if should_default:
            UserDAO.clear_default_addresses(db, user_id)

        address = Address(
            user_id=user_id,
            label=payload.label.strip(),
            recipient_name=payload.recipient_name.strip(),
            phone=payload.phone.strip(),
            street_line1=payload.street_line1.strip(),
            street_line2=payload.street_line2.strip() if payload.street_line2 else None,
            landmark=payload.landmark.strip() if payload.landmark else None,
            city=payload.city.strip(),
            state=payload.state.strip(),
            postal_code=payload.postal_code.strip(),
            is_default=should_default,
        )
        db.add(address)
        db.commit()
        db.refresh(address)
        return address

    @staticmethod
    def update_address(
        db: Session, user_id: int, address_id: int, payload: AddressUpdate
    ) -> Address:
        address = UserDAO.get_address(db, address_id, user_id)
        if not address:
            raise NotFoundException("Address not found")

        if payload.is_default:
            UserDAO.clear_default_addresses(db, user_id)

        for field, value in payload.model_dump().items():
            setattr(address, field, value)
        db.commit()
        db.refresh(address)
        return address

    @staticmethod
    def delete_address(db: Session, user_id: int, address_id: int) -> None:
        address = UserDAO.get_address(db, address_id, user_id)
        if not address:
            raise NotFoundException("Address not found")
        db.delete(address)
        db.commit()
