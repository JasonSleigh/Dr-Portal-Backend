from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

from src.core.config import settings

password_hasher = PasswordHash.recommended()

# Precomputed dummy hash so login timing doesn't reveal whether an email/user exists
_DUMMY_PASSWORD_HASH = password_hasher.hash("dummy-timing-guard-password")


class TokenError(Exception):
    """Raised when a JWT cannot be decoded or fails claim/type validation."""


def hash_password(plain_password: str) -> str:
    return password_hasher.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hasher.verify(plain_password, hashed_password)


def verify_password_timing_safe(plain_password: str, hashed_password: str | None) -> bool:
    """Verifies against a real hash if present, or a dummy hash to equalize response timing."""
    target_hash = hashed_password if hashed_password else _DUMMY_PASSWORD_HASH
    is_valid = password_hasher.verify(plain_password, target_hash)
    return bool(hashed_password and is_valid)


def _create_token(
    subject: str,
    token_type: str,
    expires_delta: timedelta,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": subject,
        "type": token_type,
        "iat": int(now.timestamp()),
        "nbf": int(now.timestamp()),
        "exp": now + expires_delta,
    }
    if extra_claims:
        payload.update(extra_claims)

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def create_access_token(
    subject: str,
    extra_claims: dict[str, Any] | None = None,
    expires_minutes: int | None = None,
) -> str:
    ttl = timedelta(
        minutes=expires_minutes if expires_minutes is not None else settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    return _create_token(
        subject=subject,
        token_type="access",
        expires_delta=ttl,
        extra_claims=extra_claims,
    )


def create_refresh_token(
    subject: str,
    extra_claims: dict[str, Any] | None = None,
    expires_days: int | None = None,
) -> str:
    ttl = timedelta(
        days=expires_days if expires_days is not None else settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    return _create_token(
        subject=subject,
        token_type="refresh",
        expires_delta=ttl,
        extra_claims=extra_claims,
    )


def decode_token(token: str, expected_type: str | None = "access") -> dict[str, Any]:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={"require": ["sub", "exp", "iat"]},
        )
    except InvalidTokenError as exc:
        raise TokenError("Invalid or expired token.") from exc

    if expected_type is not None and payload.get("type") != expected_type:
        raise TokenError(f"Expected '{expected_type}' token.")

    return payload