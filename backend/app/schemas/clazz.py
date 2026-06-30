from datetime import datetime

from pydantic import BaseModel, Field


class ClassCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    grade: str = Field(min_length=2, max_length=20)
    major: str = Field(min_length=2, max_length=50)
    department: str = Field(min_length=2, max_length=50)


class ClassUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=50)
    grade: str | None = Field(default=None, min_length=2, max_length=20)
    major: str | None = Field(default=None, min_length=2, max_length=50)
    department: str | None = Field(default=None, min_length=2, max_length=50)


class ClassInfo(BaseModel):
    id: int
    name: str
    grade: str
    major: str
    department: str
    student_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class ClassPageResult(BaseModel):
    items: list[ClassInfo]
    total: int
    page: int
    page_size: int
