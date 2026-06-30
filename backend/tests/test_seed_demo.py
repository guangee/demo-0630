from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import get_password_hash
from app.database import Base
from app.models.clazz import SchoolClass
from app.models.user import User, UserRole
from scripts.seed_demo import _has_demo_data, seed_demo


class TestSeedDemo:
    def test_seed_demo_writes_data(self):
        engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(bind=engine)
        db = sessionmaker(bind=engine)()
        try:
            admin = User(
                username="admin",
                password_hash=get_password_hash("admin123"),
                role=UserRole.ADMIN,
                full_name="系统管理员",
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)

            assert _has_demo_data(db) is False
            seed_demo(db, admin)
            assert db.scalar(select(SchoolClass.id).limit(1)) is not None
        finally:
            db.close()
