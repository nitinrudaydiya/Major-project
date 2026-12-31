from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from sqlalchemy.orm import Session

from backend.app.core.exceptions import ForbiddenException, UnauthorizedException
from backend.app.core.security import decode_access_token
from backend.app.dao.user_dao import UserDAO
from backend.app.db.session import get_db
from backend.app.models import User


bearer_scheme = HTTPBearer(auto_error=False)


def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User | None:
    """Return authenticated user if a valid bearer token is provided, else None."""
    if not credentials or not credentials.credentials:
        return None
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload.get("sub", 0))
    except (jwt.PyJWTError, ValueError, TypeError):
        return None

    user = UserDAO.get_by_id(db, user_id)
    if not user or not user.is_active:
        return None
    return user


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Require a valid JWT bearer token and active user account."""
    if not credentials or not credentials.credentials:
        raise UnauthorizedException("Missing authentication token")
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload.get("sub", 0))
    except (jwt.PyJWTError, ValueError, TypeError) as exc:
        raise UnauthorizedException("Invalid or expired authentication token") from exc

    user = UserDAO.get_by_id(db, user_id)
    if not user:
        raise UnauthorizedException("User account no longer exists")
    if not user.is_active:
        raise ForbiddenException("Account is disabled")
    return user


def require_role(*roles: str):
    """Dependency factory enforcing RBAC role membership."""

    def _checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise ForbiddenException(
                f"Role '{current_user.role}' is not authorized for this resource"
            )
        return current_user

    return _checker


require_customer = require_role("customer")
require_provider = require_role("provider")
require_admin = require_role("admin")
