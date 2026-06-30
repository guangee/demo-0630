from tests.conftest import auth_header


class TestBuildings:
    def test_create_and_list_building(self, client, admin_token):
        resp = client.post(
            "/api/v1/buildings",
            headers=auth_header(admin_token),
            json={"name": "1号宿舍楼", "description": "男生楼"},
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["name"] == "1号宿舍楼"

        list_resp = client.get("/api/v1/buildings", headers=auth_header(admin_token))
        assert list_resp.json()["data"]["total"] >= 1


class TestRooms:
    def test_create_room(self, client, admin_token, seed_building):
        resp = client.post(
            "/api/v1/rooms",
            headers=auth_header(admin_token),
            json={
                "building_id": seed_building.id,
                "floor": 3,
                "room_no": "301",
                "bed_count": 4,
                "gender_limit": "male",
            },
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["room_no"] == "301"

    def test_list_rooms_with_free_bed_filter(self, client, admin_token, seed_room):
        resp = client.get("/api/v1/rooms?has_free_bed=true", headers=auth_header(admin_token))
        assert resp.status_code == 200
        assert resp.json()["data"]["total"] >= 1


class TestAssignments:
    def test_assign_and_my_dorm(
        self, client, admin_token, student_token, seed_student, seed_room
    ):
        assign_resp = client.post(
            "/api/v1/assignments",
            headers=auth_header(admin_token),
            json={
                "student_profile_id": seed_student.id,
                "room_id": seed_room.id,
                "bed_no": 1,
            },
        )
        assert assign_resp.status_code == 200
        assert assign_resp.json()["data"]["bed_no"] == 1

        dorm_resp = client.get("/api/v1/students/me/dorm", headers=auth_header(student_token))
        assert dorm_resp.status_code == 200
        assert dorm_resp.json()["data"]["room_no"] == seed_room.room_no

    def test_duplicate_bed_fails(self, client, admin_token, seed_student, seed_room, db_session):
        from app.models.dorm import DormAssignment
        from app.models.student import Gender, StudentProfile
        from app.models.user import User, UserRole
        from app.core.security import get_password_hash

        db_session.add(
            DormAssignment(student_profile_id=seed_student.id, room_id=seed_room.id, bed_no=1)
        )
        user2 = User(
            username="stu2", password_hash=get_password_hash("123456"),
            role=UserRole.STUDENT, full_name="王五", student_no="20249998",
        )
        profile2 = StudentProfile(user=user2, gender=Gender.MALE)
        db_session.add(profile2)
        db_session.commit()

        resp = client.post(
            "/api/v1/assignments",
            headers=auth_header(admin_token),
            json={"student_profile_id": profile2.id, "room_id": seed_room.id, "bed_no": 1},
        )
        assert resp.status_code == 400

    def test_revoke_assignment(self, client, admin_token, seed_assignment):
        resp = client.delete(
            f"/api/v1/assignments/{seed_assignment.id}",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 200


class TestFloorView:
    def test_floor_view(self, client, admin_token, seed_building, seed_room, seed_assignment):
        resp = client.get(
            f"/api/v1/floors/{seed_building.id}/{seed_room.floor}",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["floor"] == seed_room.floor
        assert len(data["rooms"]) >= 1
        room = next(r for r in data["rooms"] if r["room_no"] == seed_room.room_no)
        assert room["occupied_count"] == 1
