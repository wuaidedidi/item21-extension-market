from pydantic import BaseModel, ConfigDict, Field, EmailStr

from app.schemas.common import ORMBaseModel


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=30)
    display_name: str = Field(min_length=2, max_length=80)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=30)


class LoginRequest(BaseModel):
    username: str
    password: str


class PasswordChangeRequest(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6, max_length=30)


class ProfileUpdateRequest(BaseModel):
    display_name: str = Field(min_length=2, max_length=80)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=30)
    bio: str | None = Field(default=None, max_length=280)


class UserOut(ORMBaseModel):
    id: int
    username: str
    display_name: str
    email: str | None
    phone: str | None
    bio: str | None
    role: str
    is_active: bool


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
