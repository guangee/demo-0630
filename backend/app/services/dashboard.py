"""首页仪表盘数据聚合。"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.building import Building
from app.models.clazz import SchoolClass
from app.models.dorm import DormAssignment, Room
from app.models.lost_found import LostFound, LostFoundStatus
from app.models.repair import RepairOrder, RepairStatus
from app.models.student import StudentProfile
from app.models.swap import SwapRequest, SwapStatus
from app.schemas.dashboard import (
    AdminDashboardResult,
    AdminDashboardStats,
    AdminReportsResult,
    BuildingOccupancyItem,
    ClassStudentCountItem,
    StatusCountItem,
    StudentDashboardResult,
)
from app.services import dorm as dorm_service
from app.services import lost_found as lost_found_service
from app.services import repair as repair_service
from app.services import swap as swap_service


def get_admin_dashboard(db: Session) -> AdminDashboardResult:
    """管理员首页：统计概览与待办快捷列表。"""
    student_total = db.scalar(select(func.count()).select_from(StudentProfile)) or 0
    assigned_total = db.scalar(select(func.count()).select_from(DormAssignment)) or 0
    total_beds = db.scalar(select(func.coalesce(func.sum(Room.bed_count), 0))) or 0
    occupancy_rate = round(assigned_total / total_beds * 100, 1) if total_beds > 0 else 0.0

    pending_swaps = db.scalar(
        select(func.count()).select_from(SwapRequest).where(SwapRequest.status == SwapStatus.PENDING)
    ) or 0
    pending_repairs = db.scalar(
        select(func.count()).select_from(RepairOrder).where(
            RepairOrder.status.in_([RepairStatus.PENDING, RepairStatus.IN_PROGRESS])
        )
    ) or 0
    active_lost_found = db.scalar(
        select(func.count()).select_from(LostFound).where(LostFound.status == LostFoundStatus.ACTIVE)
    ) or 0

    swap_page = swap_service.list_swaps(db, page=1, page_size=5, status=SwapStatus.PENDING)
    repair_page = repair_service.list_repairs(
        db, page=1, page_size=5, status=RepairStatus.PENDING
    )

    return AdminDashboardResult(
        stats=AdminDashboardStats(
            student_total=student_total,
            assigned_total=assigned_total,
            total_beds=total_beds,
            occupancy_rate=occupancy_rate,
            pending_swaps=pending_swaps,
            pending_repairs=pending_repairs,
            active_lost_found=active_lost_found,
        ),
        pending_swaps=swap_page.items,
        pending_repairs=repair_page.items,
    )


def get_student_dashboard(db: Session, user_id: int) -> StudentDashboardResult:
    """学生首页：宿舍摘要、最近申请与最新失物招领。"""
    my_dorm = dorm_service.get_my_dorm(db, user_id)
    swaps = swap_service.list_my_swaps(db, user_id)[:3]
    repairs = repair_service.list_my_repairs(db, user_id)[:3]
    lost_page = lost_found_service.list_lost_found(
        db, page=1, page_size=5, student_only_active=True
    )

    return StudentDashboardResult(
        my_dorm=my_dorm,
        recent_swaps=swaps,
        recent_repairs=repairs,
        latest_lost_found=lost_page.items,
    )


def get_admin_reports(db: Session) -> AdminReportsResult:
    """管理员统计报表：各楼栋入住率、报修/调换状态分布、班级人数。"""
    buildings = db.scalars(select(Building).order_by(Building.id)).all()
    occupancy_items: list[BuildingOccupancyItem] = []
    for building in buildings:
        total_beds = db.scalar(
            select(func.coalesce(func.sum(Room.bed_count), 0)).where(Room.building_id == building.id)
        ) or 0
        assigned = db.scalar(
            select(func.count())
            .select_from(DormAssignment)
            .join(Room, DormAssignment.room_id == Room.id)
            .where(Room.building_id == building.id)
        ) or 0
        rate = round(assigned / total_beds * 100, 1) if total_beds > 0 else 0.0
        occupancy_items.append(
            BuildingOccupancyItem(
                building_id=building.id,
                building_name=building.name,
                total_beds=total_beds,
                assigned=assigned,
                occupancy_rate=rate,
            )
        )

    repair_items = [
        StatusCountItem(
            status=s.value,
            count=db.scalar(
                select(func.count()).select_from(RepairOrder).where(RepairOrder.status == s)
            ) or 0,
        )
        for s in RepairStatus
    ]
    swap_items = [
        StatusCountItem(
            status=s.value,
            count=db.scalar(
                select(func.count()).select_from(SwapRequest).where(SwapRequest.status == s)
            ) or 0,
        )
        for s in SwapStatus
    ]

    classes = db.scalars(select(SchoolClass).order_by(SchoolClass.id)).all()
    class_items = [
        ClassStudentCountItem(
            class_id=cls.id,
            class_name=cls.name,
            student_count=db.scalar(
                select(func.count()).select_from(StudentProfile).where(StudentProfile.class_id == cls.id)
            ) or 0,
        )
        for cls in classes
    ]

    return AdminReportsResult(
        building_occupancy=occupancy_items,
        repair_by_status=repair_items,
        swap_by_status=swap_items,
        students_by_class=class_items,
    )
