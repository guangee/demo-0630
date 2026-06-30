from tests.conftest import auth_header


class TestDashboard:
    def test_admin_dashboard(self, client, admin_token, seed_student, seed_assignment):
        resp = client.get("/api/v1/dashboard/admin", headers=auth_header(admin_token))
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["stats"]["student_total"] >= 1
        assert data["stats"]["assigned_total"] >= 1
        assert "occupancy_rate" in data["stats"]
        assert "pending_swaps" in data["stats"]
        assert "pending_repairs" in data["stats"]

    def test_student_dashboard(self, client, student_token, seed_assignment):
        resp = client.get("/api/v1/dashboard/student", headers=auth_header(student_token))
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["my_dorm"] is not None
        assert data["my_dorm"]["room_no"] == "201"

    def test_admin_dashboard_forbidden_for_student(self, client, student_token):
        resp = client.get("/api/v1/dashboard/admin", headers=auth_header(student_token))
        assert resp.status_code == 403

    def test_student_dashboard_forbidden_for_admin(self, client, admin_token):
        resp = client.get("/api/v1/dashboard/student", headers=auth_header(admin_token))
        assert resp.status_code == 403

    def test_admin_reports(self, client, admin_token, seed_student, seed_assignment, seed_building):
        resp = client.get("/api/v1/dashboard/admin/reports", headers=auth_header(admin_token))
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert len(data["building_occupancy"]) >= 1
        assert len(data["repair_by_status"]) == 4
        assert len(data["swap_by_status"]) == 4

    def test_admin_reports_forbidden_for_student(self, client, student_token):
        resp = client.get("/api/v1/dashboard/admin/reports", headers=auth_header(student_token))
        assert resp.status_code == 403
