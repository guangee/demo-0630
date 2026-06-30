from datetime import datetime

from pydantic import BaseModel, Field

from app.models.student import Gender
from app.schemas.clazz import ClassInfo


class StudentCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=50)
    full_name: str = Field(min_length=2, max_length=50)
    student_no: str = Field(min_length=4, max_length=30)
    gender: Gender
    phone: str | None = Field(default=None, max_length=20)
    class_id: int | None = None


class StudentUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=50)
    student_no: str | None = Field(default=None, min_length=4, max_length=30)
    gender: Gender | None = None
    phone: str | None = Field(default=None, max_length=20)
    class_id: int | None = None
    is_active: bool | None = None


class StudentInfo(BaseModel):
    id: int
    user_id: int
    username: str
    full_name: str | None
    student_no: str | None
    gender: Gender | None
    phone: str | None
    class_id: int | None
    class_name: str | None = None
    grade: str | None = None
    major: str | None = None
    department: str | None = None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class StudentPageResult(BaseModel):
    items: list[StudentInfo]
    total: int
    page: int
    page_size: int
