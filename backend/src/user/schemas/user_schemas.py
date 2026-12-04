from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict

class UserCreate(BaseModel):
    email: EmailStr
    # Accept plaintext password from client, NOT password_hash!
    password: str = Field(min_length=8, description="Plaintext password to be hashed on the backend")
    role: int = Field(
        default=1, 
        ge=0, 
        le=2, 
        description="0 = admin, 1 = doctor, 2 = secretary",
    )
    first_name: str
    last_name: str
    phone_number: str | None = None
    public_key_pem: str | None = None

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    role: str
    first_name: str
    last_name: str
    phone_number: str | None = None
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class UserAuthResponse(BaseModel):
    user: UserResponse
    tokens: TokenResponse
