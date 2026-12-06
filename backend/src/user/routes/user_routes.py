from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID

from src.user.services.user_service import create_user, get_user, update_user, delete_user, get_all_users
from src.user.schemas.user_schemas import UserCreate, UserAuthResponse, UserResponse
from src.core.database import get_db
from src.user.model.user_model import User
from src.auth.dependencies.auth_dependencies import require_roles, get_current_user


router = APIRouter(prefix="/users", tags=["Users"])

def _self_or_admin(target_user_id: UUID, current_user: User) -> None:
    if current_user.role != 0 and current_user.id != target_user_id:
        raise HTTPException(status_code= status.HTTP_403_FORBIDDEN, detail="Not authorised to access or update this user. ")

# MARK: Create user
@router.post("/", response_model=UserAuthResponse, status_code=status.HTTP_201_CREATED)
def create_new_user(user: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, user)

# MARK: Get all users
#? Admin only
@router.get(
        "/all_users", 
        response_model=list[UserResponse],
        status_code=status.HTTP_200_OK,
        )
def all_users(
    db: Session = Depends(get_db), 
    _admin: User = Depends(require_roles(0)),
    ):
    return get_all_users(db)

# MARK: Get user by ID
@router.get(
        "/{user_id}",
        response_model=UserResponse,
        )
def read_user(
    user_id: UUID, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user),
    ):
    _self_or_admin(user_id, current_user)
    # FastAPI automatically validates user_id is a valid UUID!
    return get_user(db, user_id)

# MARK: Put user by ID
@router.put("/{user_id}", response_model=UserResponse)
def update_existing_user(
    user_id: UUID, 
    first_name: str | None = None, 
    last_name: str | None = None, 
    phone_number: str | None = None, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _self_or_admin(user_id, current_user)
    return update_user(db, user_id, first_name=first_name, last_name=last_name, phone_number=phone_number)

# MARK: Delete user by ID
@router.delete(
        "/{user_id}", 
        status_code=status.HTTP_204_NO_CONTENT, 
        )
def delete_user_by_id(
    user_id: UUID, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user),
    ):
    _self_or_admin(user_id, current_user)
    delete_user(db, user_id)
    return None
