"""学生档案管理业务：User 与 StudentProfile 联合维护。"""

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.core.security import get_password_hash
from app.models.clazz import SchoolClass
from app.models.student import Gender, StudentProfile
from app.models.user import User, UserRole
from app.schemas.student import StudentCreate, StudentInfo, StudentPageResult, StudentUpdate


def _to_student_info(profile: StudentProfile) -> StudentInfo:
    """
    将 StudentProfile ORM 对象聚合为 API 响应。

    合并 User（账号/姓名/学号）与 SchoolClass（班级/专业/院系）信息，
    供列表和详情接口统一返回格式。
    """
    user = profile.user
    cls = profile.school_class
    return StudentInfo(
        id=profile.id,
        user_id=user.id,
        username=user.username,
        full_name=user.full_name,
        student_no=user.student_no,
        gender=profile.gender,
        phone=profile.phone,
        class_id=profile.class_id,
        class_name=cls.name if cls else None,
        grade=cls.grade if cls else None,
        major=cls.major if cls else None,
        department=cls.department if cls else None,
        is_active=user.is_active,
        created_at=profile.created_at,
    )


def _base_query():
    """构建带预加载（user、school_class）的基础查询，避免 N+1 查询问题。"""
    return select(StudentProfile).options(
        joinedload(StudentProfile.user),
        joinedload(StudentProfile.school_class),
    )


def list_students(
    db: Session,
    *,
    page: int = 1,
    page_size: int = 20,
    class_id: int | None = None,
    keyword: str | None = None,
) -> StudentPageResult:
    """
    分页查询学生档案列表。

    支持按班级 ID 精确筛选，以及按用户名/姓名/学号模糊搜索。
    关联查询 User 表以获取账号与基本信息。
    """
    query = _base_query()
    count_query = select(func.count()).select_from(StudentProfile).join(User)

    if class_id is not None:
        query = query.where(StudentProfile.class_id == class_id)
        count_query = count_query.where(StudentProfile.class_id == class_id)

    if keyword:
        pattern = f"%{keyword.strip()}%"
        condition = or_(
            User.username.like(pattern),
            User.full_name.like(pattern),
            User.student_no.like(pattern),
        )
        query = query.join(User).where(condition)
        count_query = count_query.where(condition)
    else:
        query = query.join(User)

    total = db.scalar(count_query) or 0
    profiles = db.scalars(
        query.order_by(StudentProfile.id.desc()).offset((page - 1) * page_size).limit(page_size)
    ).unique().all()

    return StudentPageResult(
        items=[_to_student_info(p) for p in profiles],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_student(db: Session, student_id: int) -> StudentInfo | None:
    """按档案 ID 获取学生详情。"""
    profile = db.scalar(
        _base_query().where(StudentProfile.id == student_id)
    )
    if profile is None:
        return None
    return _to_student_info(profile)


def get_student_by_user_id(db: Session, user_id: int) -> StudentInfo | None:
    """按登录用户 ID 获取学生档案，供「个人资料」接口使用。"""
    profile = db.scalar(
        _base_query().where(StudentProfile.user_id == user_id)
    )
    if profile is None:
        return None
    return _to_student_info(profile)


def create_student(db: Session, payload: StudentCreate) -> StudentProfile:
    """
    管理员创建学生（账号 + 档案一次性完成）。

    在同一事务中创建 User 与 StudentProfile，并可选绑定班级。
    校验用户名、学号唯一性及班级是否存在。
    """
    if db.query(User).filter(User.username == payload.username).first():
        raise ValueError("用户名已存在")
    if db.query(User).filter(User.student_no == payload.student_no).first():
        raise ValueError("学号已被使用")

    if payload.class_id is not None and db.get(SchoolClass, payload.class_id) is None:
        raise ValueError("班级不存在")

    user = User(
        username=payload.username,
        password_hash=get_password_hash(payload.password),
        role=UserRole.STUDENT,
        full_name=payload.full_name,
        student_no=payload.student_no,
    )
    profile = StudentProfile(
        user=user,
        class_id=payload.class_id,
        gender=payload.gender,
        phone=payload.phone,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    db.refresh(user)
    return profile


def update_student(db: Session, student_id: int, payload: StudentUpdate) -> StudentProfile:
    """
    更新学生档案。

    User 表字段（姓名、学号、启用状态）与 Profile 表字段（性别、手机、班级）
    分别更新；学号变更时校验唯一，换班时校验班级是否存在。
    """
    profile = db.scalar(
        _base_query().where(StudentProfile.id == student_id)
    )
    if profile is None:
        raise ValueError("学生不存在")

    user = profile.user
    data = payload.model_dump(exclude_unset=True)

    if "student_no" in data and data["student_no"] != user.student_no:
        exists = db.query(User).filter(User.student_no == data["student_no"], User.id != user.id).first()
        if exists:
            raise ValueError("学号已被使用")
        user.student_no = data["student_no"]

    if "full_name" in data:
        user.full_name = data["full_name"]
    if "is_active" in data:
        user.is_active = data["is_active"]
    if "gender" in data:
        profile.gender = data["gender"]
    if "phone" in data:
        profile.phone = data["phone"]
    if "class_id" in data:
        if data["class_id"] is not None and db.get(SchoolClass, data["class_id"]) is None:
            raise ValueError("班级不存在")
        profile.class_id = data["class_id"]

    db.commit()
    db.refresh(profile)
    return profile


def delete_student(db: Session, student_id: int) -> None:
    """
    删除学生及其登录账号。

    先删 StudentProfile，再删关联 User，保证账号与档案同步清除。
    """
    profile = db.get(StudentProfile, student_id)
    if profile is None:
        raise ValueError("学生不存在")

    user = db.get(User, profile.user_id)
    db.delete(profile)
    if user:
        db.delete(user)
    db.commit()


def ensure_student_profile(db: Session, user: User) -> StudentProfile:
    """
    确保学生用户拥有档案记录。

    兼容早期仅注册、未建档案的账号：若 StudentProfile 不存在则自动补建，
    供个人资料页正常展示。
    """
    profile = db.scalar(select(StudentProfile).where(StudentProfile.user_id == user.id))
    if profile is None:
        profile = StudentProfile(user_id=user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile
