from tests.conftest import auth_header


class TestRepairOrders:
    def test_create_and_list_mine(self, client, student_token, seed_assignment):
        resp = client.post(
            "/api/v1/repairs",
            headers=auth_header(student_token),
            json={
                "fault_type": "water_electric",
                "description": "宿舍水龙头漏水严重",
            },
        )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["status"] == "pending"
        assert data["room_no"] == "201"
        assert data["bed_no"] == 2

        mine = client.get("/api/v1/repairs/mine", headers=auth_header(student_token))
        assert len(mine.json()["data"]) == 1

    def test_admin_list_and_update(self, client, admin_token, student_token, seed_assignment, seed_building):
        create = client.post(
            "/api/v1/repairs",
            headers=auth_header(student_token),
            json={"fault_type": "furniture", "description": "书桌抽屉损坏无法使用"},
        )
        repair_id = create.json()["data"]["id"]

        listing = client.get(
            f"/api/v1/repairs?status=pending&building_id={seed_building.id}",
            headers=auth_header(admin_token),
        )
        assert listing.status_code == 200
        assert listing.json()["data"]["total"] >= 1

        update = client.put(
            f"/api/v1/repairs/{repair_id}",
            headers=auth_header(admin_token),
            json={"status": "in_progress", "admin_note": "已安排维修师傅上门"},
        )
        assert update.status_code == 200
        assert update.json()["data"]["status"] == "in_progress"
        assert update.json()["data"]["admin_note"] == "已安排维修师傅上门"

        complete = client.put(
            f"/api/v1/repairs/{repair_id}",
            headers=auth_header(admin_token),
            json={"status": "completed", "admin_note": "维修完成"},
        )
        assert complete.status_code == 200
        assert complete.json()["data"]["processed_at"] is not None

    def test_invalid_status_transition(self, client, admin_token, student_token, seed_assignment):
        create = client.post(
            "/api/v1/repairs",
            headers=auth_header(student_token),
            json={"fault_type": "network", "description": "宿舍网络无法连接路由器"},
        )
        repair_id = create.json()["data"]["id"]

        resp = client.put(
            f"/api/v1/repairs/{repair_id}",
            headers=auth_header(admin_token),
            json={"status": "closed", "admin_note": "直接关闭"},
        )
        assert resp.status_code == 200

        resp2 = client.put(
            f"/api/v1/repairs/{repair_id}",
            headers=auth_header(admin_token),
            json={"status": "pending"},
        )
        assert resp2.status_code == 400

    def test_student_cannot_view_others(self, client, student_token, seed_assignment, db_session, seed_users):
        from app.core.security import get_password_hash
        from app.models.student import Gender, StudentProfile
        from app.models.user import User, UserRole

        other = User(
            username="student2",
            password_hash=get_password_hash("123456"),
            role=UserRole.STUDENT,
            full_name="李四",
            student_no="20240002",
        )
        db_session.add(other)
        db_session.commit()
        profile2 = StudentProfile(user_id=other.id, gender=Gender.MALE)
        db_session.add(profile2)
        db_session.commit()

        create = client.post(
            "/api/v1/repairs",
            headers=auth_header(student_token),
            json={"fault_type": "other", "description": "其他故障需要处理一下"},
        )
        repair_id = create.json()["data"]["id"]

        login = client.post("/api/v1/auth/login", json={"username": "student2", "password": "123456"})
        other_token = login.json()["data"]["access_token"]
        resp = client.get(f"/api/v1/repairs/{repair_id}", headers=auth_header(other_token))
        assert resp.status_code == 403

    def test_create_without_dorm_requires_room(self, client, student_token, seed_room):
        resp = client.post(
            "/api/v1/repairs",
            headers=auth_header(student_token),
            json={"fault_type": "door_window", "description": "门窗损坏需要维修处理"},
        )
        assert resp.status_code == 400

        resp2 = client.post(
            "/api/v1/repairs",
            headers=auth_header(student_token),
            json={
                "fault_type": "door_window",
                "description": "门窗损坏需要维修处理",
                "room_id": seed_room.id,
            },
        )
        assert resp2.status_code == 200
