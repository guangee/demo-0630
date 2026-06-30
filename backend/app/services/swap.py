"""调换宿舍申请业务。"""

from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.dorm import DormAssignment, Room
from app.models.student import StudentProfile
from app.models.swap import SwapRequest, SwapStatus
from app.models.user import User
from app.schemas.dorm import AssignmentCreate, AssignmentUpdate
from app.schemas.swap import SwapCreate, SwapInfo, SwapPageResult
from app.services import dorm as dorm_service


def _to_swap_info(swap: SwapRequest) -> SwapInfo:
    profile = swap.student_profile
    user = profile.user
    from_room = swap.from_room
    target_room = swap.target_room
    return SwapInfo(
        id=swap.id,
        student_profile_id=profile.id,
        student_name=user.full_name,
        student_no=user.student_no,
        from_building_name=from_room.building.name if from_room else None,
        from_floor=from_room.floor if from_room else None,
        from_room_no=from_room.room_no if from_room else None,
        from_bed_no=swap.from_bed_no,
        target_building_name=target_room.building.name,
        target_floor=target_room.floor,
        target_room_no=target_room.room_no,
        target_bed_no=swap.target_bed_no,
        reason=swap.reason,
        status=swap.status,
        reject_reason=swap.reject_reason,
        reviewed_at=swap.reviewed_at,
        created_at=swap.created_at,
    )


def _base_query():
    return (
        select(SwapRequest)
        .options(
            joinedload(SwapRequest.student_profile).joinedload(StudentProfile.user),
            joinedload(SwapRequest.from_room).joinedload(Room.building),
            joinedload(SwapRequest.target_room).joinedload(Room.building),
        )
    )


def list_swaps(
    db: Session,
    *,
    page: int = 1,
    page_size: int = 20,
    status: SwapStatus | None = None,
    keyword: str | None = None,
) -> SwapPageResult:
    """管理员分页查询全部调换申请，支持按状态、学生姓名/学号筛选。"""
    query = _base_query()
    if status is not None:
        query = query.where(SwapRequest.status == status)
    if keyword:
        pattern = f"%{keyword.strip()}%"
        query = query.join(StudentProfile).join(User).where(
            User.full_name.like(pattern) | User.student_no.like(pattern)
        )

    swaps = db.scalars(query.order_by(SwapRequest.id.desc())).unique().all()
    total = len(swaps)
    start = (page - 1) * page_size
    page_items = swaps[start : start + page_size]
    return SwapPageResult(
        items=[_to_swap_info(s) for s in page_items],
        total=total,
        page=page,
        page_size=page_size,
    )


def list_my_swaps(db: Session, user_id: int) -> list[SwapInfo]:
    """学生查看自己的全部调换申请记录。"""
    swaps = db.scalars(
        _base_query()
        .join(StudentProfile)
        .where(StudentProfile.user_id == user_id)
        .order_by(SwapRequest.id.desc())
    ).unique().all()
    return [_to_swap_info(s) for s in swaps]


def get_swap(db: Session, swap_id: int) -> SwapInfo | None:
    swap = db.scalar(_base_query().where(SwapRequest.id == swap_id))
    if swap is None:
        return None
    return _to_swap_info(swap)


def create_swap(db: Session, user_id: int, payload: SwapCreate) -> SwapRequest:
    """
    学生提交调换宿舍申请。

    规则：须已有当前宿舍；不能有其他待审核申请；目标房间/床位须合法且未被占用。
    """
    profile = db.scalar(
        select(StudentProfile)
        .options(joinedload(StudentProfile.dorm_assignment))
        .where(StudentProfile.user_id == user_id)
    )
    if profile is None:
        raise ValueError("学生档案不存在")

    pending = db.query(SwapRequest).filter(
        SwapRequest.student_profile_id == profile.id,
        SwapRequest.status == SwapStatus.PENDING,
    ).first()
    if pending:
        raise ValueError("您已有待审核的调换申请，请等待处理")

    assignment = profile.dorm_assignment
    if assignment is None:
        raise ValueError("您尚未分配宿舍，无法申请调换")

    target_room = db.scalar(
        select(Room).options(joinedload(Room.building)).where(Room.id == payload.target_room_id)
    )
    if target_room is None:
        raise ValueError("目标房间不存在")

    if assignment.room_id == payload.target_room_id and assignment.bed_no == payload.target_bed_no:
        raise ValueError("目标宿舍与当前宿舍相同")

    # 复用宿舍分配校验逻辑（排除自身当前占位的影响在审批时处理，提交时检查目标床位可用）
    dorm_service._validate_assignment(
        db, profile, target_room, payload.target_bed_no, exclude_id=assignment.id
    )

    swap = SwapRequest(
        student_profile_id=profile.id,
        from_room_id=assignment.room_id,
        from_bed_no=assignment.bed_no,
        target_room_id=payload.target_room_id,
        target_bed_no=payload.target_bed_no,
        reason=payload.reason,
        status=SwapStatus.PENDING,
    )
    db.add(swap)
    db.commit()
    db.refresh(swap)
    return swap


def approve_swap(db: Session, swap_id: int) -> SwapRequest:
    """
    管理员通过调换申请，并自动更新学生宿舍分配。

    若目标床位正被该生占用（理论上不会），则仅标记完成；否则更新或创建分配记录。
    """
    swap = db.scalar(
        _base_query().where(SwapRequest.id == swap_id)
    )
    if swap is None:
        raise ValueError("申请不存在")
    if swap.status != SwapStatus.PENDING:
        raise ValueError("该申请已处理，无法重复审批")

    profile = swap.student_profile
    assignment = profile.dorm_assignment

    target_room = swap.target_room
    dorm_service._validate_assignment(
        db, profile, target_room, swap.target_bed_no,
        exclude_id=assignment.id if assignment else None,
    )

    if assignment:
        dorm_service.update_assignment(
            db,
            assignment.id,
            AssignmentUpdate(room_id=swap.target_room_id, bed_no=swap.target_bed_no),
        )
    else:
        dorm_service.create_assignment(
            db,
            AssignmentCreate(
                student_profile_id=profile.id,
                room_id=swap.target_room_id,
                bed_no=swap.target_bed_no,
            ),
        )

    swap.status = SwapStatus.COMPLETED
    swap.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(swap)
    return swap


def reject_swap(db: Session, swap_id: int, reject_reason: str) -> SwapRequest:
    """管理员驳回调换申请，须填写驳回原因。"""
    swap = db.get(SwapRequest, swap_id)
    if swap is None:
        raise ValueError("申请不存在")
    if swap.status != SwapStatus.PENDING:
        raise ValueError("该申请已处理，无法重复审批")

    swap.status = SwapStatus.REJECTED
    swap.reject_reason = reject_reason
    swap.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(swap)
    return swap
