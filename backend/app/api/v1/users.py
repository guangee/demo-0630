from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_admin
from app.models.user import User, UserRole
from app.schemas.auth import UserInfo
from app.schemas.common import ResponseModel
from app.schemas.user import PageResult, UserCreate, UserResetPassword, UserUpdate
from app.services import user as user_service

router = APIRouter(prefix="/users", tags=["用户管理"])


@router.get("", response_model=ResponseModel[PageResult])
def list_users(
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    role: UserRole | None = None,
    keyword: str | None = None,
):
    data = user_service.list_users(db, page=page, page_size=page_size, role=role, keyword=keyword)
    return ResponseModel(data=data)


@router.post("", response_model=ResponseModel[UserInfo])
def create_user(
    payload: UserCreate,
    operator: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        user = user_service.create_student_user(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=UserInfo.model_validate(user), message="创建成功")


@router.put("/{user_id}", response_model=ResponseModel[UserInfo])
def update_user(
    user_id: int,
    payload: UserUpdate,
    operator: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        user = user_service.update_user(db, user_id, payload, operator=operator)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=UserInfo.model_validate(user), message="更新成功")


@router.put("/{user_id}/reset-password", response_model=ResponseModel[None])
def reset_password(
    user_id: int,
    payload: UserResetPassword,
    operator: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        user_service.reset_user_password(db, user_id, payload.new_password, operator=operator)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(message="密码已重置")
