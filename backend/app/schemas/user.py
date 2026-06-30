from pydantic import BaseModel, Field

from app.models.user import UserRole
from app.schemas.auth import UserInfo


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=50)
    full_name: str = Field(min_length=2, max_length=50)
    student_no: str = Field(min_length=4, max_length=30)


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=50)
    student_no: str | None = Field(default=None, min_length=4, max_length=30)
    is_active: bool | None = None


class UserResetPassword(BaseModel):
    new_password: str = Field(min_length=6, max_length=50)


class UserListQuery(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    role: UserRole | None = None
    keyword: str | None = None


class PageResult(BaseModel):
    items: list[UserInfo]
    total: int
    page: int
    page_size: int
