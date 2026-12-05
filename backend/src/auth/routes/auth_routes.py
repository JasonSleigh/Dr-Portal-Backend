from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.auth.dependencies.auth_dependencies import get_current_user
from src.auth.schemas.auth_schemas import LoginRequest, RefreshRequest
from src.auth.services.auth_service import login_user, refresh_auth_tokens
from src.core.database import get_db
from src.core.security import TokenError
from src.user.model.user_model import User
from src.user.schemas.user_schemas import TokenResponse, UserAuthResponse, UserResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


# MARK: Login
@router.post("/login", response_model=UserAuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    try:
        return login_user(db, email=payload.email, password=payload.password)
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc


# MARK: Refresh tokens
@router.post("/refresh", response_model=TokenResponse)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    try:
        return refresh_auth_tokens(db, refresh_token=payload.refresh_token)
    except (TokenError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


# MARK: Current user
@router.get("/me", response_model=UserResponse)
def read_me(current_user: User = Depends(get_current_user)):
    return current_user