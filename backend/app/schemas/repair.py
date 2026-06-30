from datetime import datetime

from pydantic import BaseModel, Field

from app.models.repair import FaultType, RepairStatus


class RepairCreate(BaseModel):
    fault_type: FaultType
    description: str = Field(min_length=5, max_length=1000)
    room_id: int | None = None
    image_url: str | None = Field(default=None, max_length=500)


class RepairUpdate(BaseModel):
    status: RepairStatus
    admin_note: str | None = Field(default=None, max_length=1000)


class RepairInfo(BaseModel):
    id: int
    student_profile_id: int
    student_name: str | None
    student_no: str | None
    building_name: str | None
    floor: int | None
    room_no: str | None
    bed_no: int | None
    fault_type: FaultType
    description: str
    image_url: str | None
    status: RepairStatus
    admin_note: str | None
    processed_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class RepairPageResult(BaseModel):
    items: list[RepairInfo]
    total: int
    page: int
    page_size: int
