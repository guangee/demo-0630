"""认证相关业务：学生注册、登录。"""

from sqlalchemy.orm import Session

from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.user import User, UserRole
from app.schemas.auth import LoginRequest, RegisterRequest, TokenData, UserInfo


def register_user(db: Session, payload: RegisterRequest) -> User:
    """
    学生自助注册。

    校验用户名、学号唯一后创建 User 账号，并同步创建空的 StudentProfile 档案，
    便于后续在个人资料页和班级管理中关联扩展信息。
    """
    if db.query(User).filter(User.username == payload.username).first():
        raise ValueError("用户名已存在")
    if db.query(User).filter(User.student_no == payload.student_no).first():
        raise ValueError("学号已被注册")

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

    from app.models.student import StudentProfile

    db.add(StudentProfile(user_id=user.id))
    db.commit()
    return user


def login_user(db: Session, payload: LoginRequest) -> TokenData:
    """
    用户登录校验并签发 JWT。

    依次验证：用户是否存在 → 密码是否正确 → 账号是否被禁用，
    通过后生成 access_token 并返回用户基本信息。
    """
    user = db.query(User).filter(User.username == payload.username).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise ValueError("用户名或密码错误")
    if not user.is_active:
        raise ValueError("账号已被禁用")

    token = create_access_token(str(user.id), user.role.value)
    return TokenData(access_token=token, user=UserInfo.model_validate(user))
