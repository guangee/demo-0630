from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_admin
from app.models.user import User
from app.schemas.common import ResponseModel
from app.schemas.dorm import (
    AssignmentCreate,
    AssignmentInfo,
    AssignmentPageResult,
    AssignmentUpdate,
    FloorViewResult,
)
from app.services import dorm as dorm_service

router = APIRouter(tags=["宿舍分配"])


@router.get("/assignments", response_model=ResponseModel[AssignmentPageResult])
def list_assignments(
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    building_id: int | None = None,
    keyword: str | None = None,
):
    data = dorm_service.list_assignments(
        db, page=page, page_size=page_size, building_id=building_id, keyword=keyword
    )
    return ResponseModel(data=data)


@router.post("/assignments", response_model=ResponseModel[AssignmentInfo])
def create_assignment(
    payload: AssignmentCreate,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        a = dorm_service.create_assignment(db, payload)
        info = dorm_service.get_assignment(db, a.id)
        if info is None:
            raise ValueError("分配失败")
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="分配成功")


@router.put("/assignments/{assignment_id}", response_model=ResponseModel[AssignmentInfo])
def update_assignment(
    assignment_id: int,
    payload: AssignmentUpdate,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        dorm_service.update_assignment(db, assignment_id, payload)
        info = dorm_service.get_assignment(db, assignment_id)
        if info is None:
            raise ValueError("分配记录不存在")
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="更新成功")


@router.delete("/assignments/{assignment_id}", response_model=ResponseModel[None])
def delete_assignment(
    assignment_id: int,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        dorm_service.delete_assignment(db, assignment_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(message="已撤销分配")


@router.get("/floors/{building_id}/{floor}", response_model=ResponseModel[FloorViewResult])
def floor_view(
    building_id: int,
    floor: int,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        data = dorm_service.get_floor_view(db, building_id, floor)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=data)
