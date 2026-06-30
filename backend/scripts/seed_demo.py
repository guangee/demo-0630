"""
演示数据种子脚本。

用法（在 backend 目录下）：
    python -m scripts.seed_demo          # 若已有演示数据则跳过
    python -m scripts.seed_demo --force  # 清除旧演示数据后重新写入
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone

from sqlalchemy import select

from app.core.security import get_password_hash
from app.database import SessionLocal
from app.init_db import init_db
from app.models.building import Building
from app.models.clazz import SchoolClass
from app.models.dorm import DormAssignment, Room, RoomGenderLimit
from app.models.lost_found import LostFound, LostFoundStatus, LostFoundType
from app.models.repair import FaultType, RepairOrder, RepairStatus
from app.models.student import Gender, StudentProfile
from app.models.swap import SwapRequest, SwapStatus
from app.models.user import User, UserRole

DEMO_STUDENT_USERNAMES = ("demo_s1", "demo_s2", "demo_s3", "demo_s4")


def _has_demo_data(db) -> bool:
    return db.scalar(select(User.id).where(User.username == "demo_s1").limit(1)) is not None


def _clear_demo_data(db) -> None:
    """删除演示学生及其关联业务数据，保留管理员账号。"""
    demo_users = db.scalars(select(User).where(User.username.in_(DEMO_STUDENT_USERNAMES))).all()
    demo_profile_ids = [
        p.id
        for p in db.scalars(
            select(StudentProfile).where(StudentProfile.user_id.in_([u.id for u in demo_users]))
        ).all()
    ]

    if demo_profile_ids:
        db.query(SwapRequest).filter(SwapRequest.student_profile_id.in_(demo_profile_ids)).delete(
            synchronize_session=False
        )
        db.query(RepairOrder).filter(RepairOrder.student_profile_id.in_(demo_profile_ids)).delete(
            synchronize_session=False
        )

    db.query(LostFound).delete(synchronize_session=False)
    db.query(DormAssignment).filter(DormAssignment.student_profile_id.in_(demo_profile_ids)).delete(
        synchronize_session=False
    ) if demo_profile_ids else None

    for user in demo_users:
        db.delete(user)

    db.query(Room).delete(synchronize_session=False)
    db.query(Building).delete(synchronize_session=False)
    db.query(SchoolClass).delete(synchronize_session=False)
    db.commit()


def seed_demo(db, admin: User) -> None:
    """写入班级、学生、宿舍、工单等演示数据。"""
    now = datetime.now(timezone.utc)

    cls_cs = SchoolClass(name="计算机1班", grade="2024", major="计算机科学", department="信息工程学院")
    cls_se = SchoolClass(name="软件2班", grade="2024", major="软件工程", department="信息工程学院")
    db.add_all([cls_cs, cls_se])
    db.flush()

    students_spec = [
        ("demo_s1", "20249901", "张三", Gender.MALE, cls_cs.id, "13800000001"),
        ("demo_s2", "20249902", "李四", Gender.MALE, cls_cs.id, "13800000002"),
        ("demo_s3", "20249903", "王五", Gender.FEMALE, cls_se.id, "13800000003"),
        ("demo_s4", "20249904", "赵六", Gender.FEMALE, cls_se.id, "13800000004"),
    ]
    profiles: list[StudentProfile] = []
    for username, student_no, full_name, gender, class_id, phone in students_spec:
        user = User(
            username=username,
            password_hash=get_password_hash("123456"),
            role=UserRole.STUDENT,
            full_name=full_name,
            student_no=student_no,
        )
        db.add(user)
        db.flush()
        profile = StudentProfile(user_id=user.id, gender=gender, class_id=class_id, phone=phone)
        db.add(profile)
        profiles.append(profile)
    db.flush()

    building_a = Building(name="男生宿舍A栋", description="演示用男生楼")
    building_b = Building(name="女生宿舍B栋", description="演示用女生楼")
    db.add_all([building_a, building_b])
    db.flush()

    rooms_spec = [
        (building_a.id, 2, "201", RoomGenderLimit.MALE),
        (building_a.id, 2, "202", RoomGenderLimit.MALE),
        (building_b.id, 3, "301", RoomGenderLimit.FEMALE),
        (building_b.id, 3, "302", RoomGenderLimit.FEMALE),
    ]
    rooms: list[Room] = []
    for building_id, floor, room_no, gender_limit in rooms_spec:
        room = Room(building_id=building_id, floor=floor, room_no=room_no, bed_count=4, gender_limit=gender_limit)
        db.add(room)
        rooms.append(room)
    db.flush()

    room_a201, room_a202, room_b301, _room_b302 = rooms

    assignments = [
        (profiles[0], room_a201, 1),
        (profiles[1], room_a201, 2),
        (profiles[2], room_b301, 1),
        (profiles[3], room_b301, 2),
    ]
    for profile, room, bed_no in assignments:
        db.add(DormAssignment(student_profile_id=profile.id, room_id=room.id, bed_no=bed_no))

    db.add(
        SwapRequest(
            student_profile_id=profiles[1].id,
            from_room_id=room_a201.id,
            from_bed_no=2,
            target_room_id=room_a202.id,
            target_bed_no=1,
            reason="希望调换到靠窗床位，改善通风",
            status=SwapStatus.PENDING,
        )
    )

    db.add_all(
        [
            RepairOrder(
                student_profile_id=profiles[0].id,
                room_id=room_a201.id,
                building_id=building_a.id,
                bed_no=1,
                fault_type=FaultType.WATER_ELECTRIC,
                description="宿舍水龙头漏水，地面已有积水",
                status=RepairStatus.PENDING,
            ),
            RepairOrder(
                student_profile_id=profiles[2].id,
                room_id=room_b301.id,
                building_id=building_b.id,
                bed_no=1,
                fault_type=FaultType.FURNITURE,
                description="书桌抽屉损坏，无法正常使用",
                status=RepairStatus.IN_PROGRESS,
                admin_note="已安排维修师傅，预计明日上门",
            ),
        ]
    )

    db.add_all(
        [
            LostFound(
                item_type=LostFoundType.FOUND,
                title="黑色钱包",
                description="在第一食堂门口拾到黑色皮质钱包，内有校园卡",
                location="第一食堂门口",
                event_time=now,
                contact="宿管办公室 010-12345678",
                status=LostFoundStatus.ACTIVE,
                created_by_id=admin.id,
            ),
            LostFound(
                item_type=LostFoundType.LOST,
                title="蓝色雨伞",
                description="遗失一把蓝色折叠伞，伞柄有姓名贴",
                location="图书馆三楼",
                event_time=now,
                contact="王五 13800000003",
                status=LostFoundStatus.ACTIVE,
                created_by_id=admin.id,
            ),
            LostFound(
                item_type=LostFoundType.FOUND,
                title="学生证",
                description="拾到一张学生证，请失主联系认领",
                location="男生宿舍A栋大厅",
                event_time=now,
                contact="值班室",
                status=LostFoundStatus.CLAIMED,
                created_by_id=admin.id,
            ),
        ]
    )
    db.commit()


def main() -> None:
    parser = argparse.ArgumentParser(description="写入学生宿舍管理系统演示数据")
    parser.add_argument("--force", action="store_true", help="清除已有演示数据后重新写入")
    args = parser.parse_args()

    init_db()
    db = SessionLocal()
    try:
        admin = db.scalar(select(User).where(User.username == "admin"))
        if admin is None:
            raise RuntimeError("默认管理员不存在，请先启动一次后端完成 init_db")

        if _has_demo_data(db):
            if not args.force:
                print("演示数据已存在，跳过。使用 --force 可重新写入。")
                return
            print("清除旧演示数据...")
            _clear_demo_data(db)

        print("写入演示数据...")
        seed_demo(db, admin)
        print("演示数据写入完成。")
        print("")
        print("演示账号：")
        print("  管理员  admin / admin123")
        print("  学生    demo_s1 ~ demo_s4 / 123456")
    finally:
        db.close()


if __name__ == "__main__":
    main()
