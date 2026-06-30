"""文件上传业务。"""

import uuid
from pathlib import Path

from fastapi import UploadFile

UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "uploads"
MAX_FILE_SIZE = 5 * 1024 * 1024
ALLOWED_CONTENT_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/gif": ".gif",
    "image/webp": ".webp",
}


def ensure_upload_dir() -> None:
    """确保上传目录存在。"""
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


async def save_upload(file: UploadFile) -> str:
    """
    保存上传图片，返回可访问的 URL 路径（如 /uploads/xxx.jpg）。

    限制：仅图片类型，最大 5MB。
    """
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise ValueError("仅支持 JPG、PNG、GIF、WEBP 图片")

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise ValueError("图片大小不能超过 5MB")
    if len(content) == 0:
        raise ValueError("文件为空")

    ensure_upload_dir()
    ext = ALLOWED_CONTENT_TYPES[file.content_type]
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = UPLOAD_DIR / filename
    filepath.write_bytes(content)
    return f"/uploads/{filename}"
