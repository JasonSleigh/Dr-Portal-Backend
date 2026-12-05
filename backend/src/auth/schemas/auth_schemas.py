from pydantic import BaseModel, EmailStr


# MARK: Login
class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# MARK: Refresh token
class RefreshRequest(BaseModel):
    refresh_token: str