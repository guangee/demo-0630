from datetime import datetime

from pydantic import BaseModel, Field

from app.models.dorm import RoomGenderLimit


class BuildingCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    description: str | None = None


class BuildingUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=50)
    description: str | None = None


class BuildingInfo(BaseModel):
    id: int
    name: str
    description: str | None
    room_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class BuildingPageResult(BaseModel):
    items: list[BuildingInfo]
    total: int
    page: int
    page_size: int
