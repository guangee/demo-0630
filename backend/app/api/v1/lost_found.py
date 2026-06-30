from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user, require_admin
from app.models.lost_found import LostFoundStatus, LostFoundType
from app.models.user import User, UserRole
from app.schemas.common import ResponseModel
from app.schemas.lost_found import (
    LostFoundCreate,
    LostFoundInfo,
    LostFoundPageResult,
    LostFoundStatusUpdate,
    LostFoundUpdate,
)
from app.services import lost_found as lost_found_service

router = APIRouter(prefix="/lost-found", tags=["失物招领"])


@router.get("", response_model=ResponseModel[LostFoundPageResult])
def list_lost_found(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str | None = None,
    item_type: LostFoundType | None = None,
    status: LostFoundStatus | None = None,
):
    is_student = current_user.role == UserRole.STUDENT
    data = lost_found_service.list_lost_found(
        db,
        page=page,
        page_size=page_size,
        keyword=keyword,
        item_type=item_type,
        status=None if is_student else status,
        student_only_active=is_student,
    )
    return ResponseModel(data=data)


@router.post("", response_model=ResponseModel[LostFoundInfo])
def create_lost_found(
    payload: LostFoundCreate,
    current_user: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    item = lost_found_service.create_lost_found(db, current_user.id, payload)
    info = lost_found_service.get_lost_found(db, item.id)
    return ResponseModel(data=info, message="发布成功")


@router.get("/{item_id}", response_model=ResponseModel[LostFoundInfo])
def get_lost_found(
    item_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db),
):
    info = lost_found_service.get_lost_found(db, item_id)
    if info is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="信息不存在")
    if current_user.role == UserRole.STUDENT and info.status != LostFoundStatus.ACTIVE:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="信息不存在")
    return ResponseModel(data=info)


@router.put("/{item_id}", response_model=ResponseModel[LostFoundInfo])
def update_lost_found(
    item_id: int,
    payload: LostFoundUpdate,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        lost_found_service.update_lost_found(db, item_id, payload)
        info = lost_found_service.get_lost_found(db, item_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="更新成功")


@router.put("/{item_id}/status", response_model=ResponseModel[LostFoundInfo])
def update_lost_found_status(
    item_id: int,
    payload: LostFoundStatusUpdate,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        lost_found_service.update_lost_found_status(db, item_id, payload)
        info = lost_found_service.get_lost_found(db, item_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="状态已更新")


@router.delete("/{item_id}", response_model=ResponseModel[None])
def delete_lost_found(
    item_id: int,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        lost_found_service.delete_lost_found(db, item_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(message="删除成功")
