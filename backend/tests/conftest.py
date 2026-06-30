import os

os.environ["TESTING"] = "1"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import get_password_hash
from app.database import Base, get_db
from app.main import app
from app.models.student import Gender
from app.models import Building, DormAssignment, Room, RoomGenderLimit, SchoolClass, StudentProfile, User, UserRole

TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture()
def db_engine():
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture()
def db_session(db_engine):
    session = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)()
    yield session
    session.close()


@pytest.fixture()
def seed_users(db_session):
    admin = User(
        username="admin",
        password_hash=get_password_hash("admin123"),
        role=UserRole.ADMIN,
        full_name="系统管理员",
    )
    student = User(
        username="student1",
        password_hash=get_password_hash("123456"),
        role=UserRole.STUDENT,
        full_name="张三",
        student_no="20240001",
    )
    db_session.add_all([admin, student])
    db_session.commit()
    db_session.refresh(student)
    profile = StudentProfile(user_id=student.id, gender=Gender.MALE, phone="13800000000")
    db_session.add(profile)
    db_session.commit()
    return {"admin": admin, "student": student, "profile": profile}


@pytest.fixture()
def seed_class(db_session):
    cls = SchoolClass(
        name="计算机1班",
        grade="2024",
        major="计算机科学",
        department="信息工程学院",
    )
    db_session.add(cls)
    db_session.commit()
    db_session.refresh(cls)
    return cls


@pytest.fixture()
def seed_building(db_session):
    building = Building(name="测试楼", description="测试用")
    db_session.add(building)
    db_session.commit()
    db_session.refresh(building)
    return building


@pytest.fixture()
def seed_room(db_session, seed_building):
    room = Room(
        building_id=seed_building.id,
        floor=2,
        room_no="201",
        bed_count=4,
        gender_limit=RoomGenderLimit.MALE,
    )
    db_session.add(room)
    db_session.commit()
    db_session.refresh(room)
    return room


@pytest.fixture()
def seed_student(db_session, seed_users, seed_class):
    profile = seed_users["profile"]
    profile.class_id = seed_class.id
    profile.gender = Gender.MALE
    db_session.commit()
    db_session.refresh(profile)
    return profile


@pytest.fixture()
def seed_assignment(db_session, seed_student, seed_room):
    assignment = DormAssignment(
        student_profile_id=seed_student.id,
        room_id=seed_room.id,
        bed_no=2,
    )
    db_session.add(assignment)
    db_session.commit()
    db_session.refresh(assignment)
    return assignment


@pytest.fixture()
def client(db_engine, seed_users):
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def admin_token(client):
    resp = client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"})
    return resp.json()["data"]["access_token"]


@pytest.fixture()
def student_token(client):
    resp = client.post("/api/v1/auth/login", json={"username": "student1", "password": "123456"})
    return resp.json()["data"]["access_token"]


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}
