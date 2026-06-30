"""密码哈希与 JWT 令牌工具。"""

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

ALGORITHM = "HS256"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证明文密码是否与 bcrypt 哈希匹配。"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """将明文密码转为 bcrypt 哈希，用于入库存储。"""
    return pwd_context.hash(password)


def create_access_token(subject: str, role: str) -> str:
    """
    签发 JWT 访问令牌。

    payload 包含：sub（用户 ID）、role（角色）、exp（过期时间）。
    过期时长由配置 access_token_expire_minutes 控制。
    """
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {"sub": subject, "role": role, "exp": expire}
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    """
    解码并校验 JWT。

    签名无效或已过期时返回 None，由调用方决定如何处理（通常返回 401）。
    """
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
    except JWTError:
        return None
