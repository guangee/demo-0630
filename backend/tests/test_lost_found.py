from datetime import datetime, timezone

from tests.conftest import auth_header

SAMPLE_PAYLOAD = {
    "item_type": "found",
    "title": "黑色钱包",
    "description": "在食堂门口拾到黑色皮质钱包，内有校园卡",
    "location": "第一食堂门口",
    "event_time": "2026-06-28T10:00:00+00:00",
    "contact": "宿管办公室 12345678",
}


class TestLostFound:
    def test_admin_create_and_list(self, client, admin_token):
        resp = client.post(
            "/api/v1/lost-found",
            headers=auth_header(admin_token),
            json=SAMPLE_PAYLOAD,
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["status"] == "active"

        listing = client.get("/api/v1/lost-found", headers=auth_header(admin_token))
        assert listing.status_code == 200
        assert listing.json()["data"]["total"] >= 1

    def test_student_browse_active_only(self, client, admin_token, student_token):
        create = client.post(
            "/api/v1/lost-found",
            headers=auth_header(admin_token),
            json={
                **SAMPLE_PAYLOAD,
                "title": "蓝色雨伞",
                "item_type": "lost",
            },
        )
        item_id = create.json()["data"]["id"]

        student_list = client.get(
            "/api/v1/lost-found?keyword=雨伞",
            headers=auth_header(student_token),
        )
        assert student_list.status_code == 200
        assert any(i["title"] == "蓝色雨伞" for i in student_list.json()["data"]["items"])

        client.put(
            f"/api/v1/lost-found/{item_id}/status",
            headers=auth_header(admin_token),
            json={"status": "offline"},
        )
        student_list2 = client.get("/api/v1/lost-found", headers=auth_header(student_token))
        assert all(i["id"] != item_id for i in student_list2.json()["data"]["items"])

    def test_admin_update_and_status(self, client, admin_token):
        create = client.post(
            "/api/v1/lost-found",
            headers=auth_header(admin_token),
            json={**SAMPLE_PAYLOAD, "title": "红色水杯"},
        )
        item_id = create.json()["data"]["id"]

        update = client.put(
            f"/api/v1/lost-found/{item_id}",
            headers=auth_header(admin_token),
            json={"contact": "新联系方式 99999"},
        )
        assert update.status_code == 200
        assert update.json()["data"]["contact"] == "新联系方式 99999"

        claimed = client.put(
            f"/api/v1/lost-found/{item_id}/status",
            headers=auth_header(admin_token),
            json={"status": "claimed"},
        )
        assert claimed.status_code == 200
        assert claimed.json()["data"]["status"] == "claimed"

    def test_admin_delete(self, client, admin_token):
        create = client.post(
            "/api/v1/lost-found",
            headers=auth_header(admin_token),
            json={**SAMPLE_PAYLOAD, "title": "待删除物品"},
        )
        item_id = create.json()["data"]["id"]

        delete = client.delete(f"/api/v1/lost-found/{item_id}", headers=auth_header(admin_token))
        assert delete.status_code == 200

        detail = client.get(f"/api/v1/lost-found/{item_id}", headers=auth_header(admin_token))
        assert detail.status_code == 404

    def test_student_forbidden_to_create(self, client, student_token):
        resp = client.post(
            "/api/v1/lost-found",
            headers=auth_header(student_token),
            json=SAMPLE_PAYLOAD,
        )
        assert resp.status_code == 403

    def test_get_detail(self, client, admin_token, student_token):
        create = client.post(
            "/api/v1/lost-found",
            headers=auth_header(admin_token),
            json={**SAMPLE_PAYLOAD, "title": "学生证"},
        )
        item_id = create.json()["data"]["id"]

        detail = client.get(f"/api/v1/lost-found/{item_id}", headers=auth_header(student_token))
        assert detail.status_code == 200
        assert detail.json()["data"]["title"] == "学生证"
