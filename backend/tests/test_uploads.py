from io import BytesIO

from tests.conftest import auth_header

# 最小合法 PNG（1x1 透明像素）
MINI_PNG = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01"
    b"\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)


class TestUploads:
    def test_upload_image(self, client, student_token):
        resp = client.post(
            "/api/v1/uploads",
            headers=auth_header(student_token),
            files={"file": ("test.png", BytesIO(MINI_PNG), "image/png")},
        )
        assert resp.status_code == 200
        url = resp.json()["data"]["url"]
        assert url.startswith("/uploads/")

        static = client.get(url)
        assert static.status_code == 200

    def test_upload_rejects_non_image(self, client, student_token):
        resp = client.post(
            "/api/v1/uploads",
            headers=auth_header(student_token),
            files={"file": ("test.txt", BytesIO(b"hello"), "text/plain")},
        )
        assert resp.status_code == 400

    def test_upload_requires_auth(self, client):
        resp = client.post(
            "/api/v1/uploads",
            files={"file": ("test.png", BytesIO(MINI_PNG), "image/png")},
        )
        assert resp.status_code == 401
