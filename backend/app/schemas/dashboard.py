from datetime import datetime

from pydantic import BaseModel

from app.schemas.dorm import MyDormInfo
from app.schemas.lost_found import LostFoundInfo
from app.schemas.repair import RepairInfo
from app.schemas.swap import SwapInfo


class AdminDashboardStats(BaseModel):
    student_total: int
    assigned_total: int
    total_beds: int
    occupancy_rate: float
    pending_swaps: int
    pending_repairs: int
    active_lost_found: int


class AdminDashboardResult(BaseModel):
    stats: AdminDashboardStats
    pending_swaps: list[SwapInfo]
    pending_repairs: list[RepairInfo]


class StudentDashboardResult(BaseModel):
    my_dorm: MyDormInfo | None
    recent_swaps: list[SwapInfo]
    recent_repairs: list[RepairInfo]
    latest_lost_found: list[LostFoundInfo]


class BuildingOccupancyItem(BaseModel):
    building_id: int
    building_name: str
    total_beds: int
    assigned: int
    occupancy_rate: float


class StatusCountItem(BaseModel):
    status: str
    count: int


class ClassStudentCountItem(BaseModel):
    class_id: int
    class_name: str
    student_count: int


class AdminReportsResult(BaseModel):
    building_occupancy: list[BuildingOccupancyItem]
    repair_by_status: list[StatusCountItem]
    swap_by_status: list[StatusCountItem]
    students_by_class: list[ClassStudentCountItem]
