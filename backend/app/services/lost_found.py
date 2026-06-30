"""失物招领业务。"""

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.lost_found import LostFound, LostFoundStatus, LostFoundType
from app.models.user import User
from app.schemas.lost_found import (
    LostFoundCreate,
    LostFoundInfo,
    LostFoundPageResult,
    LostFoundStatusUpdate,
    LostFoundUpdate,
)


def _to_info(item: LostFound) -> LostFoundInfo:
    return LostFoundInfo(
        id=item.id,
        item_type=item.item_type,
        title=item.title,
        description=item.description,
        location=item.location,
        event_time=item.event_time,
        contact=item.contact,
        status=item.status,
        created_by_name=item.created_by.full_name if item.created_by else None,
        created_at=item.created_at,
        updated_at=item.updated_at,
    )


def _base_query():
    return select(LostFound).options(joinedload(LostFound.created_by))


def list_lost_found(
    db: Session,
    *,
    page: int = 1,
    page_size: int = 20,
    keyword: str | None = None,
    item_type: LostFoundType | None = None,
    status: LostFoundStatus | None = None,
    student_only_active: bool = False,
) -> LostFoundPageResult:
    """分页查询失物招领信息，学生端默认仅展示进行中的条目。"""
    query = _base_query()
    count_query = select(func.count()).select_from(LostFound)

    if student_only_active:
        query = query.where(LostFound.status == LostFoundStatus.ACTIVE)
        count_query = count_query.where(LostFound.status == LostFoundStatus.ACTIVE)
    elif status is not None:
        query = query.where(LostFound.status == status)
        count_query = count_query.where(LostFound.status == status)

    if item_type is not None:
        query = query.where(LostFound.item_type == item_type)
        count_query = count_query.where(LostFound.item_type == item_type)

    if keyword:
        pattern = f"%{keyword.strip()}%"
        condition = or_(
            LostFound.title.like(pattern),
            LostFound.description.like(pattern),
            LostFound.location.like(pattern),
        )
        query = query.where(condition)
        count_query = count_query.where(condition)

    total = db.scalar(count_query) or 0
    items = db.scalars(
        query.order_by(LostFound.id.desc()).offset((page - 1) * page_size).limit(page_size)
    ).unique().all()

    return LostFoundPageResult(
        items=[_to_info(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_lost_found(db: Session, item_id: int) -> LostFoundInfo | None:
    item = db.scalar(_base_query().where(LostFound.id == item_id))
    if item is None:
        return None
    return _to_info(item)


def create_lost_found(db: Session, admin_id: int, payload: LostFoundCreate) -> LostFound:
    """管理员发布失物招领或寻物启事。"""
    item = LostFound(**payload.model_dump(), created_by_id=admin_id, status=LostFoundStatus.ACTIVE)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_lost_found(db: Session, item_id: int, payload: LostFoundUpdate) -> LostFound:
    """管理员编辑失物招领信息。"""
    item = db.get(LostFound, item_id)
    if item is None:
        raise ValueError("信息不存在")

    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


def update_lost_found_status(db: Session, item_id: int, payload: LostFoundStatusUpdate) -> LostFound:
    """管理员更新状态：标记已认领或下架。"""
    item = db.get(LostFound, item_id)
    if item is None:
        raise ValueError("信息不存在")

    if payload.status == LostFoundStatus.ACTIVE and item.status != LostFoundStatus.OFFLINE:
        raise ValueError("仅已下架的信息可重新上架")

    if payload.status not in (LostFoundStatus.CLAIMED, LostFoundStatus.OFFLINE, LostFoundStatus.ACTIVE):
        raise ValueError("无效的状态变更")

    item.status = payload.status
    db.commit()
    db.refresh(item)
    return item


def delete_lost_found(db: Session, item_id: int) -> None:
    """管理员删除失物招领信息。"""
    item = db.get(LostFound, item_id)
    if item is None:
        raise ValueError("信息不存在")
    db.delete(item)
    db.commit()
