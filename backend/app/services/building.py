"""宿舍楼管理业务。"""

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.building import Building
from app.models.dorm import Room
from app.schemas.building import BuildingCreate, BuildingInfo, BuildingPageResult, BuildingUpdate


def _to_building_info(building: Building, room_count: int = 0) -> BuildingInfo:
    return BuildingInfo(
        id=building.id,
        name=building.name,
        description=building.description,
        room_count=room_count,
        created_at=building.created_at,
    )


def list_buildings(
    db: Session,
    *,
    page: int = 1,
    page_size: int = 20,
    keyword: str | None = None,
) -> BuildingPageResult:
    """分页查询宿舍楼，支持按名称模糊搜索，附带每栋楼房间数量。"""
    query = select(Building)
    count_query = select(func.count()).select_from(Building)

    if keyword:
        pattern = f"%{keyword.strip()}%"
        query = query.where(or_(Building.name.like(pattern), Building.description.like(pattern)))
        count_query = count_query.where(or_(Building.name.like(pattern), Building.description.like(pattern)))

    total = db.scalar(count_query) or 0
    buildings = db.scalars(
        query.order_by(Building.id.desc()).offset((page - 1) * page_size).limit(page_size)
    ).all()

    items = []
    for b in buildings:
        room_count = db.scalar(select(func.count()).select_from(Room).where(Room.building_id == b.id)) or 0
        items.append(_to_building_info(b, room_count))

    return BuildingPageResult(items=items, total=total, page=page, page_size=page_size)


def get_building(db: Session, building_id: int) -> BuildingInfo | None:
    building = db.get(Building, building_id)
    if building is None:
        return None
    room_count = db.scalar(select(func.count()).select_from(Room).where(Room.building_id == building_id)) or 0
    return _to_building_info(building, room_count)


def create_building(db: Session, payload: BuildingCreate) -> Building:
    if db.query(Building).filter(Building.name == payload.name).first():
        raise ValueError("宿舍楼名称已存在")
    building = Building(**payload.model_dump())
    db.add(building)
    db.commit()
    db.refresh(building)
    return building


def update_building(db: Session, building_id: int, payload: BuildingUpdate) -> Building:
    building = db.get(Building, building_id)
    if building is None:
        raise ValueError("宿舍楼不存在")

    data = payload.model_dump(exclude_unset=True)
    if "name" in data and data["name"] != building.name:
        if db.query(Building).filter(Building.name == data["name"]).first():
            raise ValueError("宿舍楼名称已存在")

    for key, value in data.items():
        setattr(building, key, value)
    db.commit()
    db.refresh(building)
    return building


def delete_building(db: Session, building_id: int) -> None:
    """删除宿舍楼及其下属房间（级联）。若房间有入住记录则数据库外键会阻止或级联删除。"""
    building = db.get(Building, building_id)
    if building is None:
        raise ValueError("宿舍楼不存在")
    db.delete(building)
    db.commit()
