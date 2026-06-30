from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_admin, require_student
from app.models.user import User
from app.schemas.clazz import ClassCreate, ClassInfo, ClassPageResult, ClassUpdate
from app.schemas.common import ResponseModel
from app.schemas.student import StudentCreate, StudentInfo, StudentPageResult, StudentUpdate
from app.services import clazz as clazz_service
from app.services import student as student_service

router = APIRouter(prefix="/classes", tags=["班级管理"])


@router.get("", response_model=ResponseModel[ClassPageResult])
def list_classes(
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str | None = None,
):
    data = clazz_service.list_classes(db, page=page, page_size=page_size, keyword=keyword)
    return ResponseModel(data=data)


@router.post("", response_model=ResponseModel[ClassInfo])
def create_class(
    payload: ClassCreate,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        cls = clazz_service.create_class(db, payload)
        info = clazz_service.get_class(db, cls.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="创建成功")


@router.get("/{class_id}", response_model=ResponseModel[ClassInfo])
def get_class(
    class_id: int,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    info = clazz_service.get_class(db, class_id)
    if info is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="班级不存在")
    return ResponseModel(data=info)


@router.put("/{class_id}", response_model=ResponseModel[ClassInfo])
def update_class(
    class_id: int,
    payload: ClassUpdate,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        clazz_service.update_class(db, class_id, payload)
        info = clazz_service.get_class(db, class_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="更新成功")


@router.delete("/{class_id}", response_model=ResponseModel[None])
def delete_class(
    class_id: int,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        clazz_service.delete_class(db, class_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(message="删除成功")
