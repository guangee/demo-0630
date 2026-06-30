from tests.conftest import auth_header


class TestClasses:
    def test_create_class(self, client, admin_token):
        resp = client.post(
            "/api/v1/classes",
            headers=auth_header(admin_token),
            json={
                "name": "计算机1班",
                "grade": "2024",
                "major": "计算机科学",
                "department": "信息工程学院",
            },
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["name"] == "计算机1班"

    def test_list_classes(self, client, admin_token, seed_class):
        resp = client.get("/api/v1/classes", headers=auth_header(admin_token))
        assert resp.status_code == 200
        assert resp.json()["data"]["total"] >= 1

    def test_update_class(self, client, admin_token, seed_class):
        resp = client.put(
            f"/api/v1/classes/{seed_class.id}",
            headers=auth_header(admin_token),
            json={"major": "软件工程"},
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["major"] == "软件工程"

    def test_delete_empty_class(self, client, admin_token, db_session):
        from app.models.clazz import SchoolClass

        cls = SchoolClass(name="临时班", grade="2024", major="测试", department="测试院系")
        db_session.add(cls)
        db_session.commit()

        resp = client.delete(f"/api/v1/classes/{cls.id}", headers=auth_header(admin_token))
        assert resp.status_code == 200

    def test_delete_class_with_students_fails(self, client, admin_token, seed_class, seed_student):
        resp = client.delete(f"/api/v1/classes/{seed_class.id}", headers=auth_header(admin_token))
        assert resp.status_code == 400

    def test_class_forbidden_for_student(self, client, student_token):
        resp = client.get("/api/v1/classes", headers=auth_header(student_token))
        assert resp.status_code == 403


class TestStudents:
    def test_create_student(self, client, admin_token, seed_class):
        resp = client.post(
            "/api/v1/students",
            headers=auth_header(admin_token),
            json={
                "username": "stu001",
                "password": "123456",
                "full_name": "李华",
                "student_no": "20240101",
                "gender": "male",
                "phone": "13800000001",
                "class_id": seed_class.id,
            },
        )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["full_name"] == "李华"
        assert data["class_name"] == seed_class.name

    def test_list_students_with_filter(self, client, admin_token, seed_student, seed_class):
        resp = client.get(
            f"/api/v1/students?class_id={seed_class.id}&keyword=张三",
            headers=auth_header(admin_token),
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["total"] == 1

    def test_update_student(self, client, admin_token, seed_student):
        resp = client.put(
            f"/api/v1/students/{seed_student.id}",
            headers=auth_header(admin_token),
            json={"phone": "13900000000"},
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["phone"] == "13900000000"

    def test_delete_student(self, client, admin_token, seed_student):
        student_id = seed_student.id
        resp = client.delete(f"/api/v1/students/{student_id}", headers=auth_header(admin_token))
        assert resp.status_code == 200

        get_resp = client.get(f"/api/v1/students/{student_id}", headers=auth_header(admin_token))
        assert get_resp.status_code == 404

    def test_my_profile(self, client, student_token, seed_student):
        resp = client.get("/api/v1/students/me/profile", headers=auth_header(student_token))
        assert resp.status_code == 200
        assert resp.json()["data"]["username"] == "student1"

    def test_students_forbidden_for_student(self, client, student_token):
        resp = client.get("/api/v1/students", headers=auth_header(student_token))
        assert resp.status_code == 403
