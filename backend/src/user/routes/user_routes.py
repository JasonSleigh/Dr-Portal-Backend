from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from uuid import UUID

from src.user.services.user_service import create_user, get_user, update_user, delete_user, get_all_users
from src.user.schemas.user_schemas import UserCreate, UserAuthResponse, UserResponse
from src.core.database import get_db


router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/", response_model=UserAuthResponse, status_code=status.HTTP_201_CREATED)
def create_new_user(user: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, user)

# TODO: Make this admin only for security purposes.
@router.get("/all_users", response_model=list[UserResponse], status_code=status.HTTP_200_OK)
def all_users(db: Session = Depends(get_db)):
    return get_all_users(db)

@router.get("/{user_id}", response_model=UserResponse)
def read_user(user_id: UUID, db: Session = Depends(get_db)):
    # FastAPI automatically validates user_id is a valid UUID!
    return get_user(db, user_id)

@router.put("/{user_id}", response_model=UserResponse)
def update_existing_user(
    user_id: UUID, 
    first_name: str | None = None, 
    last_name: str | None = None, 
    phone_number: str | None = None, 
    db: Session = Depends(get_db)
):
    return update_user(db, user_id, first_name=first_name, last_name=last_name, phone_number=phone_number)

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user_by_id(user_id: UUID, db: Session = Depends(get_db)):
    delete_user(db, user_id)
    return None
