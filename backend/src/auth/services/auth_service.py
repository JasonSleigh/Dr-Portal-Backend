from sqlalchemy.orm import Session

from src.user.model.user_model import User
from src.user.schemas.user_schemas import TokenResponse, UserAuthResponse, UserResponse
from src.user.services.user_service import authenticate_user, get_token, update_token


# MARK: Login user
def login_user(db: Session, email: str, password: str) -> UserAuthResponse:
    user: User | None = authenticate_user(db, email=email, password=password)
    if user is None:
        raise LookupError("Invalid email or password")

    token_bundle = get_token(db, user)
    return UserAuthResponse(
        user=UserResponse.model_validate(user),
        tokens=TokenResponse(**token_bundle),
    )


# MARK: Refresh tokens
def refresh_auth_tokens(db: Session, refresh_token: str) -> TokenResponse:
    token_bundle = update_token(db, refresh_token=refresh_token)
    return TokenResponse(**token_bundle)