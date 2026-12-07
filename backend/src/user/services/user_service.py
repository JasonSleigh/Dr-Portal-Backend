from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from uuid import UUID
from datetime import datetime, timezone
from passlib.context import CryptContext
from typing import Any

from src.user.model.user_model import User
from src.user.schemas.user_schemas import UserCreate, UserUpdate
from src.core.security import TokenError, create_access_token, create_refresh_token, decode_token, verify_password_timing_safe

# Set up Argon2 password context
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

# Creates a hash from a string
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

# MARK: Create user
def create_user(db: Session, user: UserCreate) -> User:
    normalized_email = user.email.strip().lower()
    # 1. Check if email already exists
    existing_user = db.query(User).filter(User.email == normalized_email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # 2. Hash the plaintext password securely using Argon2
    secure_password_hash = hash_password(user.password)

    # 3. Create user record
    db_user = User(
        email=normalized_email,
        password_hash=secure_password_hash,
        role=user.role,
        first_name=user.first_name,
        last_name=user.last_name,
        phone_number=user.phone_number,
        public_key_pem=user.public_key_pem,
        is_active=True,
        is_verified=False,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        deleted_at=None
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# MARK: Get single user
def get_user(db: Session, user_id: UUID) -> User:
    db_user = db.query(User).filter(User.id == user_id, User.deleted_at.is_(None)).first()
    if db_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return db_user

# MARK: Update user
def update_user(db: Session, user_id: UUID, payload: UserUpdate) -> User:
    db_user = get_user(db, user_id) # Reuses the 404 check

    # make sure email is normalized
    if payload.email is not None:
        normalized_email = payload.email.strip().lower()
        email_owner = (
            db.query(User)
            .filter(User.email == normalized_email, User.id != user_id)
            .first()
        )
        if email_owner is not None:
            raise HTTPException(
                status_code = status.HTTP_400_BAD_REQUEST,
                detail = "Email already in use"
            )
        db_user.email = normalized_email
    if payload.password is not None:
        db_user.password_hash = hash_password(payload.password)
    if payload.first_name is not None:
        db_user.first_name = payload.first_name
    if payload.last_name is not None:
        db_user.last_name = payload.last_name
    if payload.phone_number is not None:
        db_user.phone_number = payload.phone_number

        
    db_user.updated_at = datetime.now(timezone.utc)
    
    db.commit()
    db.refresh(db_user)
    return db_user

# MARK: Delete user
def delete_user(db: Session, user_id: UUID) -> None:
    db_user = get_user(db, user_id) # Reuses the 404 check
    
    db_user.deleted_at = datetime.now(timezone.utc)
    db_user.is_active = False
    db.commit()

# MARK: Build token bundle
def _build_token_bundle(user: User) -> dict[str, Any]:
    extra_claims: dict[str, Any] = {
        "role": user.role,
        "is_verified": bool(user.is_verified)
    }

    subject = str(user.id)
    access_token = create_access_token(subject=subject, extra_claims=extra_claims)
    refresh_token = create_refresh_token(subject=subject, extra_claims=extra_claims)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token, 
        "token_type": "bearer",
    }

def _is_user_usable(user: User | None) -> bool:
    if user is None:
        return False
    if user.deleted_at is not None:
        return False
    if not user.is_active:
        return False
    return True

# MARK: Authenticate user
def authenticate_user(db: Session, email: str, password: str) -> User | None:
    normalized_email = email.strip().lower()
    user = (
        db.query(User).filter(User.email == normalized_email, User.deleted_at.is_(None)).first()
    )

    # Always run password verification (even if user is None) to keep timing consistent
    stored_hash = user.password_hash if user else None
    if not verify_password_timing_safe(password, stored_hash):
        return None
    if not _is_user_usable(user):
        return None

    return user

# MARK: Get token
def get_token(db: Session, user: User) -> dict[str, Any]:
    if not _is_user_usable(user):
        raise ValueError("User account is inactive or deleted")

    user.updated_at = datetime.now(timezone.utc)
    db.add(user)
    db.commit()
    db.refresh(user)

    return _build_token_bundle(user)

# MARK: Update token
def update_token(db:Session, refresh_token: str) -> dict[str, Any]:
    payload = decode_token(refresh_token, expected_type="refresh")
    raw_sub = payload.get("sub")

    try:
        user_id = UUID(str(raw_sub))
    except (TypeError, ValueError) as exc:
        raise TokenError("Invalid token subject.") from exc

    user = (
        db.query(User).filter(User.id == user_id, User.deleted_at.is_(None)).first()
    )
    if not _is_user_usable(user):
        raise TokenError("User no longer exists or is inactive")

    return _build_token_bundle(user)

#* Admin only

# MARK: Get all users 
def get_all_users(db: Session) -> list[User]:
    return db.query(User).filter(User.deleted_at.is_(None)).all()

# MARK: Get user by email
def get_user_by_email(
        db: Session,
        email: str,
) -> User:
    normalized_email = email.strip().lower()
    db_user = (
        db.query(User)
        .filter(User.email == normalized_email, User.deleted_at.is_(None))
        .first()
    )
    if db_user is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "User not found"
        )
    return db_user