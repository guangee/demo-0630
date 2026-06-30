from datetime import datetime

from pydantic import BaseModel, Field

from app.models.swap import SwapStatus


class SwapCreate(BaseModel):
    target_room_id: int
    target_bed_no: int = Field(ge=1, le=20)
    reason: str = Field(min_length=5, max_length=500)


class SwapReject(BaseModel):
    reject_reason: str = Field(min_length=2, max_length=500)


class SwapInfo(BaseModel):
    id: int
    student_profile_id: int
    student_name: str | None
    student_no: str | None
    from_building_name: str | None
    from_floor: int | None
    from_room_no: str | None
    from_bed_no: int | None
    target_building_name: str
    target_floor: int
    target_room_no: str
    target_bed_no: int
    reason: str
    status: SwapStatus
    reject_reason: str | None
    reviewed_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class SwapPageResult(BaseModel):
    items: list[SwapInfo]
    total: int
    page: int
    page_size: int
