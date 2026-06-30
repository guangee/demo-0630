from datetime import datetime

from pydantic import BaseModel, Field

from app.models.lost_found import LostFoundStatus, LostFoundType


class LostFoundCreate(BaseModel):
    item_type: LostFoundType
    title: str = Field(min_length=2, max_length=100)
    description: str = Field(min_length=5, max_length=2000)
    location: str = Field(min_length=2, max_length=200)
    event_time: datetime
    contact: str = Field(min_length=2, max_length=100)


class LostFoundUpdate(BaseModel):
    item_type: LostFoundType | None = None
    title: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, min_length=5, max_length=2000)
    location: str | None = Field(default=None, min_length=2, max_length=200)
    event_time: datetime | None = None
    contact: str | None = Field(default=None, min_length=2, max_length=100)


class LostFoundStatusUpdate(BaseModel):
    status: LostFoundStatus


class LostFoundInfo(BaseModel):
    id: int
    item_type: LostFoundType
    title: str
    description: str
    location: str
    event_time: datetime
    contact: str
    status: LostFoundStatus
    created_by_name: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LostFoundPageResult(BaseModel):
    items: list[LostFoundInfo]
    total: int
    page: int
    page_size: int
