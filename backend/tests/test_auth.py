from tests.conftest import auth_header


class TestRegister:
    def test_register_success(self, client):
        resp = client.post(
            "/api/v1/auth/register",
            json={
                "username": "newstudent",
                "password": "123456",
                "full_name": "新学生",
                "student_no": "20249999",
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        assert data["message"] == "注册成功"
        assert data["data"]["username"] == "newstudent"
        assert data["data"]["role"] == "student"
        assert data["data"]["student_no"] == "20249999"

    def test_register_duplicate_username(self, client):
        payload = {
            "username": "student1",
            "password": "123456",
            "full_name": "重复用户",
            "student_no": "20249998",
        }
        resp = client.post("/api/v1/auth/register", json=payload)
        assert resp.status_code == 400
        assert resp.json()["detail"] == "用户名已存在"

    def test_register_duplicate_student_no(self, client):
        payload = {
            "username": "another",
            "password": "123456",
            "full_name": "重复学号",
            "student_no": "20240001",
        }
        resp = client.post("/api/v1/auth/register", json=payload)
        assert resp.status_code == 400
        assert resp.json()["detail"] == "学号已被注册"


class TestLogin:
    def test_login_admin_success(self, client):
        resp = client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"})
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["token_type"] == "bearer"
        assert data["access_token"]
        assert data["user"]["role"] == "admin"

    def test_login_student_success(self, client):
        resp = client.post("/api/v1/auth/login", json={"username": "student1", "password": "123456"})
        assert resp.status_code == 200
        assert resp.json()["data"]["user"]["role"] == "student"

    def test_login_wrong_password(self, client):
        resp = client.post("/api/v1/auth/login", json={"username": "admin", "password": "wrong1"})
        assert resp.status_code == 400
        assert resp.json()["detail"] == "用户名或密码错误"

    def test_login_disabled_user(self, client, db_session, seed_users):
        user = seed_users["student"]
        user.is_active = False
        db_session.commit()

        resp = client.post("/api/v1/auth/login", json={"username": "student1", "password": "123456"})
        assert resp.status_code == 400
        assert resp.json()["detail"] == "账号已被禁用"


class TestMe:
    def test_me_with_valid_token(self, client, student_token):
        resp = client.get("/api/v1/auth/me", headers=auth_header(student_token))
        assert resp.status_code == 200
        assert resp.json()["data"]["username"] == "student1"

    def test_me_without_token(self, client):
        resp = client.get("/api/v1/auth/me")
        assert resp.status_code == 401

    def test_me_with_invalid_token(self, client):
        resp = client.get("/api/v1/auth/me", headers=auth_header("invalid.token.here"))
        assert resp.status_code == 401
