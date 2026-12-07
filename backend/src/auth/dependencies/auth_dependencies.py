from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.core.security import TokenError, decode_token
from src.user.model.user_model import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def _unauthorized(detail: str = "Could not validate credentials") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def _forbidden(detail: str = "Insufficient permissions") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=detail,
    )


# MARK: Get current user
def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    try:
        payload = decode_token(token, expected_type="access")
        raw_sub = payload.get("sub")
        user_id = UUID(str(raw_sub))
    except (TokenError, TypeError, ValueError) as exc:
        raise _unauthorized() from exc

    user = (
        db.query(User)
        .filter(User.id == user_id, User.deleted_at.is_(None))
        .first()
    )
    if user is None or not user.is_active:
        raise _unauthorized("User account is inactive or does not exist")

    return user


# MARK: Security check for admin or self
def require_self_or_admin(
        user_id: UUID, 
        current_user: User = Depends(get_current_user),                  
    ) -> User:
        if current_user.role != 0 and current_user.id != user_id:
            raise HTTPException(
                status_code = status.HTTP_403_FORBIDDEN, 
                detail = "Not authorized to access or modify this resource"
            )
        return current_user


# MARK: Require verified user
def get_current_verified_user(
    current_user: User = Depends(get_current_user),
) -> User:
    if not current_user.is_verified:
        raise _forbidden("Account verification required")
    return current_user


# MARK: Require role
def require_roles(*allowed_roles: int):
    def _role_guard(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise _forbidden("Insufficient permissions")
        return current_user

    return _role_guard


# MARK: Require verified role
def require_verified_roles(*allowed_roles: int):
    def _verified_role_guard(
        current_user: User = Depends(get_current_verified_user),
    ) -> User:
        if current_user.role not in allowed_roles:
            raise _forbidden("Insufficient permissions")
        return current_user

    return _verified_role_guard