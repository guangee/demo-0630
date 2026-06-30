from datetime import datetime

from pydantic import BaseModel, Field

from app.models.user import UserRole


class UserInfo(BaseModel):
    id: int
    username: str
    role: UserRole
    full_name: str | None = None
    student_no: str | None = None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class LoginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=50)


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=50)
    full_name: str = Field(min_length=2, max_length=50)
    student_no: str = Field(min_length=4, max_length=30)


class TokenData(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserInfo
