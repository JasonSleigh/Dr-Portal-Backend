from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.user.services.user_service import (
    create_user, 
    update_user, 
    delete_user, 
    get_all_users,
    get_user_by_email,
)
from src.user.schemas.user_schemas import (
    UserCreate, 
    UserAuthResponse, 
    UserResponse, 
    UserUpdate, 
    UserEmailRequest, 
    UserIdRequest, 
    AdminUserUpdateRequest
)
from src.core.database import get_db
from src.user.model.user_model import User
from src.auth.dependencies.auth_dependencies import require_roles, get_current_user


router = APIRouter(prefix="/users", tags=["Users"])

#* User endpoints

# MARK: Create user
@router.post(
        "/", 
        response_model=UserAuthResponse, 
        status_code=status.HTTP_201_CREATED,
        )
def create_new_user(
    user: UserCreate, 
    db: Session = Depends(get_db),
    ):
    return create_user(db, user)

# MARK: Put current user
@router.put(
        "/", 
        response_model=UserResponse,
        )
def update_existing_user(
   payload: UserUpdate, 
   db: Session = Depends(get_db), 
   current_user: User = Depends(get_current_user),
):
    return update_user(db, current_user.id, payload)
    
# MARK: Delete user by ID
@router.delete(
        "/",
        status_code=status.HTTP_204_NO_CONTENT, 
        )
def delete_user_by_id(
        db: Session = Depends(get_db), 
        current_user: User = Depends(get_current_user)
    ):
    delete_user(db, current_user.id)
    return None

#* Admin endpoints

# MARK: Get all users
@router.get(
    "/all", 
    response_model = list[UserResponse],
    include_in_schema = False, 
    )
def get_all_users_route(
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(0)),
):
    return get_all_users(db)

# MARK: Get single user by email
@router.post(
    "/by-email", 
    response_model = UserResponse, 
    include_in_schema = False, 
    )
def get_user_by_email_route(
    payload: UserEmailRequest,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(0))
):
    return get_user_by_email(db, str(payload.email))

# MARK: update single user by ID
@router.put(
    "/by-id", 
    response_model = UserResponse, 
    include_in_schema = False
    )
def update_user_by_id_route(
    payload: AdminUserUpdateRequest,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(0))
):
    update_payload = UserUpdate(
        **payload.model_dump(
            exclude = {"user_id"}, 
            exclude_unset = True,
        )
    )
    return update_user(db, payload.user_id, update_payload)

# MARK: Delete single user by ID
@router.delete(
    "/by-id", 
    status_code = status.HTTP_204_NO_CONTENT)
def delete_user_by_id_route(
    payload: UserIdRequest,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(0))
): 
    delete_user(db, payload.user_id)
    return None