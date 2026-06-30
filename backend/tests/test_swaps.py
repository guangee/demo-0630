from tests.conftest import auth_header


class TestSwapRequests:
    def test_create_and_list_mine(
        self, client, student_token, seed_assignment, seed_room, db_session
    ):
        # 第二个空房间作为调换目标
        from app.models.dorm import Room, RoomGenderLimit

        room2 = Room(
            building_id=seed_room.building_id,
            floor=2,
            room_no="202",
            bed_count=4,
            gender_limit=RoomGenderLimit.MALE,
        )
        db_session.add(room2)
        db_session.commit()
        db_session.refresh(room2)

        resp = client.post(
            "/api/v1/swaps",
            headers=auth_header(student_token),
            json={
                "target_room_id": room2.id,
                "target_bed_no": 1,
                "reason": "希望调换到靠窗床位",
            },
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["status"] == "pending"

        mine = client.get("/api/v1/swaps/mine", headers=auth_header(student_token))
        assert mine.json()["data"][0]["target_room_no"] == "202"

    def test_admin_approve_updates_dorm(
        self, client, admin_token, student_token, seed_student, seed_assignment, seed_room, db_session
    ):
        from app.models.dorm import Room, RoomGenderLimit

        room2 = Room(
            building_id=seed_room.building_id,
            floor=2,
            room_no="203",
            bed_count=4,
            gender_limit=RoomGenderLimit.MALE,
        )
        db_session.add(room2)
        db_session.commit()
        db_session.refresh(room2)

        create = client.post(
            "/api/v1/swaps",
            headers=auth_header(student_token),
            json={"target_room_id": room2.id, "target_bed_no": 3, "reason": "申请换到203房间"},
        )
        swap_id = create.json()["data"]["id"]

        approve = client.put(f"/api/v1/swaps/{swap_id}/approve", headers=auth_header(admin_token))
        assert approve.status_code == 200
        assert approve.json()["data"]["status"] == "completed"

        dorm = client.get("/api/v1/students/me/dorm", headers=auth_header(student_token))
        assert dorm.json()["data"]["room_no"] == "203"
        assert dorm.json()["data"]["bed_no"] == 3

    def test_admin_reject(self, client, admin_token, student_token, seed_assignment, seed_room, db_session):
        from app.models.dorm import Room, RoomGenderLimit

        room2 = Room(
            building_id=seed_room.building_id,
            floor=2,
            room_no="204",
            bed_count=4,
            gender_limit=RoomGenderLimit.MALE,
        )
        db_session.add(room2)
        db_session.commit()
        db_session.refresh(room2)

        create = client.post(
            "/api/v1/swaps",
            headers=auth_header(student_token),
            json={"target_room_id": room2.id, "target_bed_no": 1, "reason": "想换宿舍试试"},
        )
        swap_id = create.json()["data"]["id"]

        reject = client.put(
            f"/api/v1/swaps/{swap_id}/reject",
            headers=auth_header(admin_token),
            json={"reject_reason": "目标房间暂不开放"},
        )
        assert reject.status_code == 200
        assert reject.json()["data"]["status"] == "rejected"
        assert reject.json()["data"]["reject_reason"] == "目标房间暂不开放"

    def test_duplicate_pending_fails(
        self, client, student_token, seed_assignment, seed_room, db_session
    ):
        from app.models.dorm import Room, RoomGenderLimit

        room2 = Room(
            building_id=seed_room.building_id,
            floor=2,
            room_no="205",
            bed_count=4,
            gender_limit=RoomGenderLimit.MALE,
        )
        db_session.add(room2)
        db_session.commit()
        db_session.refresh(room2)

        payload = {"target_room_id": room2.id, "target_bed_no": 1, "reason": "第一次申请调换宿舍"}
        client.post("/api/v1/swaps", headers=auth_header(student_token), json=payload)
        resp = client.post("/api/v1/swaps", headers=auth_header(student_token), json=payload)
        assert resp.status_code == 400

    def test_admin_list(self, client, admin_token):
        resp = client.get("/api/v1/swaps?status=pending", headers=auth_header(admin_token))
        assert resp.status_code == 200
