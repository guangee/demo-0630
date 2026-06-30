from app.core.security import get_password_hash, verify_password
from app.models.user import UserRole
from app.schemas.auth import LoginRequest, RegisterRequest
from app.services import auth as auth_service
from app.services import user as user_service
from app.schemas.user import UserCreate, UserUpdate


class TestSecurity:
    def test_password_hash_and_verify(self):
        hashed = get_password_hash("secret123")
        assert hashed != "secret123"
        assert verify_password("secret123", hashed)
        assert not verify_password("wrong", hashed)


class TestAuthService:
    def test_register_and_login(self, db_session):
        user = auth_service.register_user(
            db_session,
            RegisterRequest(
                username="svc_user",
                password="123456",
                full_name="服务测试",
                student_no="20241111",
            ),
        )
        assert user.role == UserRole.STUDENT

        token_data = auth_service.login_user(
            db_session,
            LoginRequest(username="svc_user", password="123456"),
        )
        assert token_data.user.username == "svc_user"
        assert token_data.access_token


class TestUserService:
    def test_list_users_pagination(self, db_session, seed_users):
        result = user_service.list_users(db_session, page=1, page_size=1)
        assert result.total == 2
        assert len(result.items) == 1

    def test_create_and_update_student(self, db_session, seed_users):
        created = user_service.create_student_user(
            db_session,
            UserCreate(
                username="svc_stu",
                password="123456",
                full_name="服务学生",
                student_no="20242222",
            ),
        )
        updated = user_service.update_user(
            db_session,
            created.id,
            UserUpdate(full_name="新名字"),
            operator=seed_users["admin"],
        )
        assert updated.full_name == "新名字"
