"""宿舍房间与入住分配业务。"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.building import Building
from app.models.dorm import DormAssignment, Room, RoomGenderLimit
from app.models.student import Gender, StudentProfile
from app.schemas.dorm import (
    AssignmentCreate,
    AssignmentInfo,
    AssignmentPageResult,
    AssignmentUpdate,
    FloorRoomInfo,
    FloorViewResult,
    MyDormInfo,
    OccupantInfo,
    RoomCreate,
    RoomInfo,
    RoomPageResult,
    RoomUpdate,
)


def _room_occupied_count(db: Session, room_id: int) -> int:
    return db.scalar(
        select(func.count()).select_from(DormAssignment).where(DormAssignment.room_id == room_id)
    ) or 0


def _to_room_info(db: Session, room: Room) -> RoomInfo:
    occupied = _room_occupied_count(db, room.id)
    return RoomInfo(
        id=room.id,
        building_id=room.building_id,
        building_name=room.building.name,
        floor=room.floor,
        room_no=room.room_no,
        bed_count=room.bed_count,
        gender_limit=room.gender_limit,
        occupied_count=occupied,
        free_beds=max(room.bed_count - occupied, 0),
        created_at=room.created_at,
    )


def _base_room_query():
    return select(Room).options(joinedload(Room.building))


def list_rooms(
    db: Session,
    *,
    page: int = 1,
    page_size: int = 20,
    building_id: int | None = None,
    floor: int | None = None,
    has_free_bed: bool | None = None,
    keyword: str | None = None,
) -> RoomPageResult:
    """
    分页查询宿舍房间。

    支持按楼栋、楼层筛选；has_free_bed=True 时仅返回有空床位的房间；
    keyword 可搜房间号。
    """
    query = _base_room_query()
    count_query = select(func.count()).select_from(Room)

    if building_id is not None:
        query = query.where(Room.building_id == building_id)
        count_query = count_query.where(Room.building_id == building_id)
    if floor is not None:
        query = query.where(Room.floor == floor)
        count_query = count_query.where(Room.floor == floor)
    if keyword:
        pattern = f"%{keyword.strip()}%"
        query = query.where(Room.room_no.like(pattern))
        count_query = count_query.where(Room.room_no.like(pattern))

    rooms = db.scalars(query.order_by(Room.building_id, Room.floor, Room.room_no)).all()

    if has_free_bed is True:
        rooms = [r for r in rooms if _room_occupied_count(db, r.id) < r.bed_count]

    total = len(rooms)
    start = (page - 1) * page_size
    page_rooms = rooms[start : start + page_size]

    return RoomPageResult(
        items=[_to_room_info(db, r) for r in page_rooms],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_room(db: Session, room_id: int) -> RoomInfo | None:
    room = db.scalar(_base_room_query().where(Room.id == room_id))
    if room is None:
        return None
    return _to_room_info(db, room)


def create_room(db: Session, payload: RoomCreate) -> Room:
    if db.get(Building, payload.building_id) is None:
        raise ValueError("宿舍楼不存在")
    exists = db.query(Room).filter(
        Room.building_id == payload.building_id,
        Room.room_no == payload.room_no,
    ).first()
    if exists:
        raise ValueError("该楼栋下房间号已存在")

    room = Room(**payload.model_dump())
    db.add(room)
    db.commit()
    db.refresh(room)
    return room


def update_room(db: Session, room_id: int, payload: RoomUpdate) -> Room:
    room = db.get(Room, room_id)
    if room is None:
        raise ValueError("房间不存在")

    data = payload.model_dump(exclude_unset=True)
    if "bed_count" in data and data["bed_count"] < _room_occupied_count(db, room_id):
        raise ValueError("床位数不能小于当前入住人数")

    if "room_no" in data and data["room_no"] != room.room_no:
        exists = db.query(Room).filter(
            Room.building_id == room.building_id,
            Room.room_no == data["room_no"],
            Room.id != room_id,
        ).first()
        if exists:
            raise ValueError("该楼栋下房间号已存在")

    for key, value in data.items():
        setattr(room, key, value)
    db.commit()
    db.refresh(room)
    return room


def delete_room(db: Session, room_id: int) -> None:
    room = db.get(Room, room_id)
    if room is None:
        raise ValueError("房间不存在")
    if _room_occupied_count(db, room_id) > 0:
        raise ValueError("房间仍有学生入住，无法删除")
    db.delete(room)
    db.commit()


def _validate_assignment(db: Session, profile: StudentProfile, room: Room, bed_no: int, *, exclude_id: int | None = None):
    """校验分配合法性：床位范围、床位占用、学生是否已入住、性别是否匹配。"""
    if bed_no < 1 or bed_no > room.bed_count:
        raise ValueError(f"床位号须在 1~{room.bed_count} 之间")

    bed_taken = db.query(DormAssignment).filter(
        DormAssignment.room_id == room.id,
        DormAssignment.bed_no == bed_no,
    )
    if exclude_id:
        bed_taken = bed_taken.filter(DormAssignment.id != exclude_id)
    if bed_taken.first():
        raise ValueError("该床位已被占用")

    occupied = _room_occupied_count(db, room.id)
    if occupied >= room.bed_count:
        if exclude_id is None:
            raise ValueError("房间已满")
        current = db.get(DormAssignment, exclude_id)
        # 跨房间调换时，目标房间仍须有空位（不算学生自己原房间释放的床位）
        if current is None or current.room_id != room.id:
            raise ValueError("房间已满")

    existing = db.query(DormAssignment).filter(DormAssignment.student_profile_id == profile.id)
    if exclude_id:
        existing = existing.filter(DormAssignment.id != exclude_id)
    if existing.first():
        raise ValueError("该学生已有宿舍分配")

    if profile.gender is not None:
        if profile.gender == Gender.MALE and room.gender_limit != RoomGenderLimit.MALE:
            raise ValueError("男生不能入住女生宿舍")
        if profile.gender == Gender.FEMALE and room.gender_limit != RoomGenderLimit.FEMALE:
            raise ValueError("女生不能入住男生宿舍")


def _to_assignment_info(assignment: DormAssignment) -> AssignmentInfo:
    profile = assignment.student_profile
    room = assignment.room
    user = profile.user
    return AssignmentInfo(
        id=assignment.id,
        student_profile_id=profile.id,
        student_name=user.full_name,
        student_no=user.student_no,
        room_id=room.id,
        building_name=room.building.name,
        floor=room.floor,
        room_no=room.room_no,
        bed_no=assignment.bed_no,
        assigned_at=assignment.assigned_at,
    )


def list_assignments(
    db: Session,
    *,
    page: int = 1,
    page_size: int = 20,
    building_id: int | None = None,
    keyword: str | None = None,
) -> AssignmentPageResult:
    query = (
        select(DormAssignment)
        .options(
            joinedload(DormAssignment.student_profile).joinedload(StudentProfile.user),
            joinedload(DormAssignment.room).joinedload(Room.building),
        )
        .join(StudentProfile)
        .join(Room)
    )
    if building_id is not None:
        query = query.where(Room.building_id == building_id)
    if keyword:
        from app.models.user import User

        pattern = f"%{keyword.strip()}%"
        query = query.join(User, StudentProfile.user_id == User.id).where(
            User.full_name.like(pattern) | User.student_no.like(pattern)
        )

    assignments = db.scalars(query.order_by(DormAssignment.id.desc())).unique().all()
    total = len(assignments)
    start = (page - 1) * page_size
    page_items = assignments[start : start + page_size]

    return AssignmentPageResult(
        items=[_to_assignment_info(a) for a in page_items],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_assignment(db: Session, assignment_id: int) -> AssignmentInfo | None:
    assignment = db.scalar(
        select(DormAssignment)
        .options(
            joinedload(DormAssignment.student_profile).joinedload(StudentProfile.user),
            joinedload(DormAssignment.room).joinedload(Room.building),
        )
        .where(DormAssignment.id == assignment_id)
    )
    if assignment is None:
        return None
    return _to_assignment_info(assignment)


def create_assignment(db: Session, payload: AssignmentCreate) -> DormAssignment:
    """为学生分配宿舍床位，执行完整业务校验。"""
    profile = db.get(StudentProfile, payload.student_profile_id)
    if profile is None:
        raise ValueError("学生不存在")
    room = db.scalar(_base_room_query().where(Room.id == payload.room_id))
    if room is None:
        raise ValueError("房间不存在")

    _validate_assignment(db, profile, room, payload.bed_no)

    assignment = DormAssignment(
        student_profile_id=profile.id,
        room_id=room.id,
        bed_no=payload.bed_no,
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


def update_assignment(db: Session, assignment_id: int, payload: AssignmentUpdate) -> DormAssignment:
    """调整学生宿舍（换房间/换床位）。"""
    assignment = db.scalar(
        select(DormAssignment)
        .options(joinedload(DormAssignment.student_profile), joinedload(DormAssignment.room))
        .where(DormAssignment.id == assignment_id)
    )
    if assignment is None:
        raise ValueError("分配记录不存在")

    room = db.scalar(_base_room_query().where(Room.id == payload.room_id))
    if room is None:
        raise ValueError("房间不存在")

    profile = assignment.student_profile
    if payload.room_id != assignment.room_id or payload.bed_no != assignment.bed_no:
        occupied = _room_occupied_count(db, room.id)
        if payload.room_id != assignment.room_id and occupied >= room.bed_count:
            raise ValueError("目标房间已满")
        _validate_assignment(db, profile, room, payload.bed_no, exclude_id=assignment_id)

    assignment.room_id = payload.room_id
    assignment.bed_no = payload.bed_no
    db.commit()
    db.refresh(assignment)
    return assignment


def delete_assignment(db: Session, assignment_id: int) -> None:
    """撤销学生宿舍分配。"""
    assignment = db.get(DormAssignment, assignment_id)
    if assignment is None:
        raise ValueError("分配记录不存在")
    db.delete(assignment)
    db.commit()


def get_floor_view(db: Session, building_id: int, floor: int) -> FloorViewResult:
    """
    楼层入住视图：返回指定楼栋、楼层下所有房间及每个房间的入住学生名单。
    """
    building = db.get(Building, building_id)
    if building is None:
        raise ValueError("宿舍楼不存在")

    rooms = db.scalars(
        select(Room)
        .options(joinedload(Room.assignments).joinedload(DormAssignment.student_profile).joinedload(StudentProfile.user))
        .where(Room.building_id == building_id, Room.floor == floor)
        .order_by(Room.room_no)
    ).unique().all()

    floor_rooms = []
    for room in rooms:
        occupants = []
        for a in sorted(room.assignments, key=lambda x: x.bed_no):
            user = a.student_profile.user
            occupants.append(
                OccupantInfo(
                    bed_no=a.bed_no,
                    student_profile_id=a.student_profile_id,
                    student_name=user.full_name,
                    student_no=user.student_no,
                )
            )
        floor_rooms.append(
            FloorRoomInfo(
                id=room.id,
                room_no=room.room_no,
                bed_count=room.bed_count,
                gender_limit=room.gender_limit,
                occupied_count=len(room.assignments),
                occupants=occupants,
            )
        )

    return FloorViewResult(
        building_id=building.id,
        building_name=building.name,
        floor=floor,
        rooms=floor_rooms,
    )


def get_my_dorm(db: Session, user_id: int) -> MyDormInfo | None:
    """学生查看本人当前宿舍信息。"""
    assignment = db.scalar(
        select(DormAssignment)
        .join(StudentProfile)
        .options(joinedload(DormAssignment.room).joinedload(Room.building))
        .where(StudentProfile.user_id == user_id)
    )
    if assignment is None:
        return None
    room = assignment.room
    return MyDormInfo(
        assignment_id=assignment.id,
        building_name=room.building.name,
        floor=room.floor,
        room_no=room.room_no,
        bed_no=assignment.bed_no,
        bed_count=room.bed_count,
        gender_limit=room.gender_limit,
        assigned_at=assignment.assigned_at,
    )
