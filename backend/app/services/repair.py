"""故障报修业务。"""

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.dorm import Room
from app.models.repair import RepairOrder, RepairStatus
from app.models.student import StudentProfile
from app.models.user import User
from app.schemas.repair import RepairCreate, RepairInfo, RepairPageResult, RepairUpdate

# 允许的状态流转：当前状态 -> 可变更到的状态集合
_STATUS_TRANSITIONS: dict[RepairStatus, set[RepairStatus]] = {
    RepairStatus.PENDING: {RepairStatus.IN_PROGRESS, RepairStatus.COMPLETED, RepairStatus.CLOSED},
    RepairStatus.IN_PROGRESS: {RepairStatus.COMPLETED, RepairStatus.CLOSED},
    RepairStatus.COMPLETED: {RepairStatus.CLOSED},
    RepairStatus.CLOSED: set(),
}


def _to_repair_info(order: RepairOrder) -> RepairInfo:
    profile = order.student_profile
    user = profile.user
    room = order.room
    building_name = order.building.name if order.building else (room.building.name if room else None)
    return RepairInfo(
        id=order.id,
        student_profile_id=profile.id,
        student_name=user.full_name,
        student_no=user.student_no,
        building_name=building_name,
        floor=room.floor if room else None,
        room_no=room.room_no if room else None,
        bed_no=order.bed_no,
        fault_type=order.fault_type,
        description=order.description,
        image_url=order.image_url,
        status=order.status,
        admin_note=order.admin_note,
        processed_at=order.processed_at,
        created_at=order.created_at,
        updated_at=order.updated_at,
    )


def _base_query():
    return (
        select(RepairOrder)
        .options(
            joinedload(RepairOrder.student_profile).joinedload(StudentProfile.user),
            joinedload(RepairOrder.room).joinedload(Room.building),
            joinedload(RepairOrder.building),
        )
    )


def list_repairs(
    db: Session,
    *,
    page: int = 1,
    page_size: int = 20,
    status: RepairStatus | None = None,
    building_id: int | None = None,
    keyword: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
) -> RepairPageResult:
    """管理员分页查询全部报修工单，支持状态、楼栋、关键词与时间范围筛选。"""
    query = _base_query()
    if status is not None:
        query = query.where(RepairOrder.status == status)
    if building_id is not None:
        query = query.where(RepairOrder.building_id == building_id)
    if keyword:
        pattern = f"%{keyword.strip()}%"
        query = query.join(StudentProfile).join(User).where(
            User.full_name.like(pattern) | User.student_no.like(pattern)
        )
    if date_from is not None:
        query = query.where(RepairOrder.created_at >= date_from)
    if date_to is not None:
        query = query.where(RepairOrder.created_at <= date_to)

    orders = db.scalars(query.order_by(RepairOrder.id.desc())).unique().all()
    total = len(orders)
    start = (page - 1) * page_size
    page_items = orders[start : start + page_size]
    return RepairPageResult(
        items=[_to_repair_info(o) for o in page_items],
        total=total,
        page=page,
        page_size=page_size,
    )


def list_my_repairs(db: Session, user_id: int) -> list[RepairInfo]:
    """学生查看自己的全部报修记录。"""
    orders = db.scalars(
        _base_query()
        .join(StudentProfile)
        .where(StudentProfile.user_id == user_id)
        .order_by(RepairOrder.id.desc())
    ).unique().all()
    return [_to_repair_info(o) for o in orders]


def get_repair(db: Session, repair_id: int) -> RepairInfo | None:
    order = db.scalar(_base_query().where(RepairOrder.id == repair_id))
    if order is None:
        return None
    return _to_repair_info(order)


def create_repair(db: Session, user_id: int, payload: RepairCreate) -> RepairOrder:
    """
    学生提交报修工单。

    若未指定 room_id，则自动使用当前宿舍；无宿舍时须手动指定房间。
    """
    profile = db.scalar(
        select(StudentProfile)
        .options(joinedload(StudentProfile.dorm_assignment))
        .where(StudentProfile.user_id == user_id)
    )
    if profile is None:
        raise ValueError("学生档案不存在")

    room_id = payload.room_id
    bed_no = None
    building_id = None

    if room_id is None:
        assignment = profile.dorm_assignment
        if assignment is None:
            raise ValueError("您尚未分配宿舍，请指定报修房间")
        room_id = assignment.room_id
        bed_no = assignment.bed_no
    else:
        room = db.scalar(select(Room).where(Room.id == room_id))
        if room is None:
            raise ValueError("指定房间不存在")
        if profile.dorm_assignment and profile.dorm_assignment.room_id == room_id:
            bed_no = profile.dorm_assignment.bed_no

    room = db.scalar(select(Room).options(joinedload(Room.building)).where(Room.id == room_id))
    if room is None:
        raise ValueError("房间不存在")
    building_id = room.building_id

    order = RepairOrder(
        student_profile_id=profile.id,
        room_id=room_id,
        building_id=building_id,
        bed_no=bed_no,
        fault_type=payload.fault_type,
        description=payload.description,
        image_url=payload.image_url,
        status=RepairStatus.PENDING,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


def update_repair(db: Session, repair_id: int, payload: RepairUpdate) -> RepairOrder:
    """管理员更新工单状态与处理备注，校验状态流转合法性。"""
    order = db.get(RepairOrder, repair_id)
    if order is None:
        raise ValueError("工单不存在")

    allowed = _STATUS_TRANSITIONS.get(order.status, set())
    if payload.status != order.status and payload.status not in allowed:
        raise ValueError(f"不能从「{order.status.value}」变更为「{payload.status.value}」")

    if payload.status in (RepairStatus.COMPLETED, RepairStatus.CLOSED) and order.processed_at is None:
        order.processed_at = datetime.now(timezone.utc)

    order.status = payload.status
    if payload.admin_note is not None:
        order.admin_note = payload.admin_note

    db.commit()
    db.refresh(order)
    return order
