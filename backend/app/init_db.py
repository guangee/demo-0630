"""数据库初始化：建表与默认管理员种子数据。"""

from pathlib import Path

from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.database import SessionLocal, engine
from app.models.user import User as UserModel, UserRole

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def init_db() -> None:
    """
    应用启动时执行：确保 data 目录存在、创建所有表、写入默认管理员。

    测试环境通过 TESTING=1 跳过，避免污染测试库。
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    from app.database import Base
    from app.models import Building, DormAssignment, LostFound, RepairOrder, Room, SchoolClass, StudentProfile, SwapRequest, User  # noqa: F401

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        seed_default_admin(db)
    finally:
        db.close()


def seed_default_admin(db: Session) -> None:
    """
    插入默认管理员账号 admin / admin123（仅当不存在时）。

    方便首次启动即可登录管理后台。
    """
    admin = db.query(UserModel).filter(UserModel.username == "admin").first()
    if admin is None:
        db.add(
            UserModel(
                username="admin",
                password_hash=get_password_hash("admin123"),
                role=UserRole.ADMIN,
                full_name="系统管理员",
            )
        )
        db.commit()
