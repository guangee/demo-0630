from datetime import datetime

from pydantic import BaseModel, Field

from app.models.dorm import RoomGenderLimit


class RoomCreate(BaseModel):
    building_id: int
    floor: int = Field(ge=1, le=99)
    room_no: str = Field(min_length=1, max_length=20)
    bed_count: int = Field(ge=1, le=20)
    gender_limit: RoomGenderLimit


class RoomUpdate(BaseModel):
    floor: int | None = Field(default=None, ge=1, le=99)
    room_no: str | None = Field(default=None, min_length=1, max_length=20)
    bed_count: int | None = Field(default=None, ge=1, le=20)
    gender_limit: RoomGenderLimit | None = None


class RoomInfo(BaseModel):
    id: int
    building_id: int
    building_name: str
    floor: int
    room_no: str
    bed_count: int
    gender_limit: RoomGenderLimit
    occupied_count: int = 0
    free_beds: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class RoomPageResult(BaseModel):
    items: list[RoomInfo]
    total: int
    page: int
    page_size: int


class AssignmentCreate(BaseModel):
    student_profile_id: int
    room_id: int
    bed_no: int = Field(ge=1, le=20)


class AssignmentUpdate(BaseModel):
    room_id: int
    bed_no: int = Field(ge=1, le=20)


class AssignmentInfo(BaseModel):
    id: int
    student_profile_id: int
    student_name: str | None
    student_no: str | None
    room_id: int
    building_name: str
    floor: int
    room_no: str
    bed_no: int
    assigned_at: datetime

    model_config = {"from_attributes": True}


class AssignmentPageResult(BaseModel):
    items: list[AssignmentInfo]
    total: int
    page: int
    page_size: int


class OccupantInfo(BaseModel):
    bed_no: int
    student_profile_id: int
    student_name: str | None
    student_no: str | None


class FloorRoomInfo(BaseModel):
    id: int
    room_no: str
    bed_count: int
    gender_limit: RoomGenderLimit
    occupied_count: int
    occupants: list[OccupantInfo]


class FloorViewResult(BaseModel):
    building_id: int
    building_name: str
    floor: int
    rooms: list[FloorRoomInfo]


class MyDormInfo(BaseModel):
    assignment_id: int
    building_name: str
    floor: int
    room_no: str
    bed_no: int
    bed_count: int
    gender_limit: RoomGenderLimit
    assigned_at: datetime
