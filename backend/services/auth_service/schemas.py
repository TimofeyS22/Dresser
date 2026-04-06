import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class LogoutResponse(BaseModel):
    status: str = "ok"


class DeleteAccountResponse(BaseModel):
    status: str = "ok"
    deleted_user_id: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: "UserResponse | None" = None


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str


class UpdateProfileRequest(BaseModel):
    gender: str | None = None
    age: int | None = None
    height: int | None = None
    weight: int | None = None
    body_type: str | None = None
    style_preferences: dict | None = None
    budget_level: str | None = None
    city: str | None = None
    marketplaces: list[str] | None = None


class ProfileResponse(BaseModel):
    gender: str | None = None
    age: int | None = None
    height: int | None = None
    weight: int | None = None
    body_type: str | None = None
    style_preferences: dict | None = None
    budget_level: str | None = None
    city: str | None = None
    marketplaces: list | None = None

    model_config = {"from_attributes": True}


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    name: str
    avatar_url: str | None = None
    subscription_plan: str
    created_at: datetime
    profile: ProfileResponse | None = None

    model_config = {"from_attributes": True}


