from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user, require_admin, require_student
from app.models.user import User
from app.schemas.common import ResponseModel
from app.schemas.student import StudentCreate, StudentInfo, StudentPageResult, StudentUpdate
from app.schemas.dorm import MyDormInfo
from app.services import dorm as dorm_service
from app.services import student as student_service

router = APIRouter(prefix="/students", tags=["学生管理"])


@router.get("", response_model=ResponseModel[StudentPageResult])
def list_students(
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    class_id: int | None = None,
    keyword: str | None = None,
):
    data = student_service.list_students(
        db, page=page, page_size=page_size, class_id=class_id, keyword=keyword
    )
    return ResponseModel(data=data)


@router.post("", response_model=ResponseModel[StudentInfo])
def create_student(
    payload: StudentCreate,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        profile = student_service.create_student(db, payload)
        info = student_service.get_student(db, profile.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="创建成功")


@router.get("/me/dorm", response_model=ResponseModel[MyDormInfo | None])
def my_dorm(
    current_user: Annotated[User, Depends(require_student)],
    db: Session = Depends(get_db),
):
    """学生查看本人当前宿舍分配信息，未分配时 data 为 null。"""
    info = dorm_service.get_my_dorm(db, current_user.id)
    return ResponseModel(data=info)


@router.get("/me/profile", response_model=ResponseModel[StudentInfo])
def my_profile(
    current_user: Annotated[User, Depends(require_student)],
    db: Session = Depends(get_db),
):
    student_service.ensure_student_profile(db, current_user)
    info = student_service.get_student_by_user_id(db, current_user.id)
    return ResponseModel(data=info)


@router.get("/{student_id}", response_model=ResponseModel[StudentInfo])
def get_student(
    student_id: int,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    info = student_service.get_student(db, student_id)
    if info is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="学生不存在")
    return ResponseModel(data=info)


@router.put("/{student_id}", response_model=ResponseModel[StudentInfo])
def update_student(
    student_id: int,
    payload: StudentUpdate,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        student_service.update_student(db, student_id, payload)
        info = student_service.get_student(db, student_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="更新成功")


@router.delete("/{student_id}", response_model=ResponseModel[None])
def delete_student(
    student_id: int,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        student_service.delete_student(db, student_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(message="删除成功")
