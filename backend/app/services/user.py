"""账号管理业务：管理员维护系统用户。"""

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.user import User, UserRole
from app.schemas.auth import UserInfo
from app.schemas.user import PageResult, UserCreate, UserUpdate


def list_users(
    db: Session,
    *,
    page: int = 1,
    page_size: int = 20,
    role: UserRole | None = None,
    keyword: str | None = None,
) -> PageResult:
    """
    分页查询用户列表。

    支持按角色（admin/student）筛选，以及按用户名、姓名、学号模糊搜索。
    返回当前页数据及符合条件的总记录数。
    """
    query = select(User)
    count_query = select(func.count()).select_from(User)

    if role is not None:
        query = query.where(User.role == role)
        count_query = count_query.where(User.role == role)

    if keyword:
        pattern = f"%{keyword.strip()}%"
        condition = or_(
            User.username.like(pattern),
            User.full_name.like(pattern),
            User.student_no.like(pattern),
        )
        query = query.where(condition)
        count_query = count_query.where(condition)

    total = db.scalar(count_query) or 0
    users = db.scalars(
        query.order_by(User.id.desc()).offset((page - 1) * page_size).limit(page_size)
    ).all()

    return PageResult(
        items=[UserInfo.model_validate(u) for u in users],
        total=total,
        page=page,
        page_size=page_size,
    )


def create_student_user(db: Session, payload: UserCreate) -> User:
    """
    管理员创建学生登录账号。

    仅创建 User 记录（不含 StudentProfile），适用于快速开通账号；
    完整档案请走学生管理模块的 create_student。
    """
    if db.query(User).filter(User.username == payload.username).first():
        raise ValueError("用户名已存在")
    if db.query(User).filter(User.student_no == payload.student_no).first():
        raise ValueError("学号已被使用")

    user = User(
        username=payload.username,
        password_hash=get_password_hash(payload.password),
        role=UserRole.STUDENT,
        full_name=payload.full_name,
        student_no=payload.student_no,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(db: Session, user_id: int, payload: UserUpdate, *, operator: User) -> User:
    """
    管理员更新用户信息。

    安全规则：
    - 不能修改其他管理员账号（只能改自己）
    - 不能禁用自己的账号
    - 学号变更时校验全局唯一
    """
    user = db.get(User, user_id)
    if user is None:
        raise ValueError("用户不存在")

    if user.role == UserRole.ADMIN and operator.id != user.id:
        raise ValueError("不能修改其他管理员账号")

    if user.id == operator.id and payload.is_active is False:
        raise ValueError("不能禁用自己的账号")

    if payload.student_no is not None and payload.student_no != user.student_no:
        exists = db.query(User).filter(User.student_no == payload.student_no, User.id != user_id).first()
        if exists:
            raise ValueError("学号已被使用")
        user.student_no = payload.student_no

    if payload.full_name is not None:
        user.full_name = payload.full_name
    if payload.is_active is not None:
        user.is_active = payload.is_active

    db.commit()
    db.refresh(user)
    return user


def reset_user_password(db: Session, user_id: int, new_password: str, *, operator: User) -> User:
    """
    管理员重置指定用户密码。

    允许管理员重置自己的密码；不允许重置其他管理员的密码。
    """
    user = db.get(User, user_id)
    if user is None:
        raise ValueError("用户不存在")
    if user.role == UserRole.ADMIN and user.id != operator.id:
        raise ValueError("不能重置其他管理员密码")

    user.password_hash = get_password_hash(new_password)
    db.commit()
    db.refresh(user)
    return user
