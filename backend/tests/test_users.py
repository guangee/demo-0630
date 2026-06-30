from tests.conftest import auth_header


class TestListUsers:
    def test_list_users_as_admin(self, client, admin_token):
        resp = client.get("/api/v1/users", headers=auth_header(admin_token))
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["total"] == 2
        assert len(data["items"]) == 2

    def test_list_users_with_keyword(self, client, admin_token):
        resp = client.get("/api/v1/users?keyword=张三", headers=auth_header(admin_token))
        assert resp.status_code == 200
        items = resp.json()["data"]["items"]
        assert len(items) == 1
        assert items[0]["username"] == "student1"

    def test_list_users_with_role_filter(self, client, admin_token):
        resp = client.get("/api/v1/users?role=admin", headers=auth_header(admin_token))
        assert resp.status_code == 200
        items = resp.json()["data"]["items"]
        assert len(items) == 1
        assert items[0]["role"] == "admin"

    def test_list_users_forbidden_for_student(self, client, student_token):
        resp = client.get("/api/v1/users", headers=auth_header(student_token))
        assert resp.status_code == 403

    def test_list_users_unauthorized(self, client):
        resp = client.get("/api/v1/users")
        assert resp.status_code == 401


class TestCreateUser:
    def test_create_user_success(self, client, admin_token):
        resp = client.post(
            "/api/v1/users",
            headers=auth_header(admin_token),
            json={
                "username": "stu_new",
                "password": "123456",
                "full_name": "王五",
                "student_no": "20240099",
            },
        )
        assert resp.status_code == 200
        assert resp.json()["message"] == "创建成功"
        assert resp.json()["data"]["username"] == "stu_new"

    def test_create_user_duplicate_username(self, client, admin_token):
        resp = client.post(
            "/api/v1/users",
            headers=auth_header(admin_token),
            json={
                "username": "student1",
                "password": "123456",
                "full_name": "重复",
                "student_no": "20240088",
            },
        )
        assert resp.status_code == 400
        assert resp.json()["detail"] == "用户名已存在"

    def test_create_user_forbidden_for_student(self, client, student_token):
        resp = client.post(
            "/api/v1/users",
            headers=auth_header(student_token),
            json={
                "username": "hack",
                "password": "123456",
                "full_name": "黑客",
                "student_no": "20240077",
            },
        )
        assert resp.status_code == 403


class TestUpdateUser:
    def test_update_user_success(self, client, admin_token, seed_users):
        user_id = seed_users["student"].id
        resp = client.put(
            f"/api/v1/users/{user_id}",
            headers=auth_header(admin_token),
            json={"full_name": "张三（已更新）", "is_active": True},
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["full_name"] == "张三（已更新）"

    def test_disable_user(self, client, admin_token, seed_users):
        user_id = seed_users["student"].id
        resp = client.put(
            f"/api/v1/users/{user_id}",
            headers=auth_header(admin_token),
            json={"is_active": False},
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["is_active"] is False

    def test_cannot_modify_other_admin(self, client, admin_token, db_session):
        from app.core.security import get_password_hash
        from app.models.user import User, UserRole

        other_admin = User(
            username="admin2",
            password_hash=get_password_hash("admin123"),
            role=UserRole.ADMIN,
            full_name="副管理员",
        )
        db_session.add(other_admin)
        db_session.commit()

        resp = client.put(
            f"/api/v1/users/{other_admin.id}",
            headers=auth_header(admin_token),
            json={"full_name": "尝试修改"},
        )
        assert resp.status_code == 400
        assert resp.json()["detail"] == "不能修改其他管理员账号"

    def test_update_nonexistent_user(self, client, admin_token):
        resp = client.put(
            "/api/v1/users/9999",
            headers=auth_header(admin_token),
            json={"full_name": "不存在"},
        )
        assert resp.status_code == 400
        assert resp.json()["detail"] == "用户不存在"


class TestResetPassword:
    def test_reset_password_success(self, client, admin_token, seed_users):
        user_id = seed_users["student"].id
        resp = client.put(
            f"/api/v1/users/{user_id}/reset-password",
            headers=auth_header(admin_token),
            json={"new_password": "newpass123"},
        )
        assert resp.status_code == 200
        assert resp.json()["message"] == "密码已重置"

        login_resp = client.post(
            "/api/v1/auth/login",
            json={"username": "student1", "password": "newpass123"},
        )
        assert login_resp.status_code == 200

    def test_reset_admin_password_by_self(self, client, admin_token, seed_users):
        admin_id = seed_users["admin"].id
        resp = client.put(
            f"/api/v1/users/{admin_id}/reset-password",
            headers=auth_header(admin_token),
            json={"new_password": "newadmin123"},
        )
        assert resp.status_code == 200

    def test_reset_password_forbidden_for_student(self, client, student_token, seed_users):
        user_id = seed_users["student"].id
        resp = client.put(
            f"/api/v1/users/{user_id}/reset-password",
            headers=auth_header(student_token),
            json={"new_password": "hack123"},
        )
        assert resp.status_code == 403
