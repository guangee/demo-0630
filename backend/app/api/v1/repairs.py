from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user, require_admin, require_student
from app.models.repair import RepairStatus
from app.models.student import StudentProfile
from app.models.user import User, UserRole
from app.schemas.common import ResponseModel
from app.schemas.repair import RepairCreate, RepairInfo, RepairPageResult, RepairUpdate
from app.services import repair as repair_service

router = APIRouter(prefix="/repairs", tags=["故障报修"])


@router.post("", response_model=ResponseModel[RepairInfo])
def create_repair(
    payload: RepairCreate,
    current_user: Annotated[User, Depends(require_student)],
    db: Session = Depends(get_db),
):
    try:
        order = repair_service.create_repair(db, current_user.id, payload)
        info = repair_service.get_repair(db, order.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="报修已提交")


@router.get("/mine", response_model=ResponseModel[list[RepairInfo]])
def my_repairs(
    current_user: Annotated[User, Depends(require_student)],
    db: Session = Depends(get_db),
):
    data = repair_service.list_my_repairs(db, current_user.id)
    return ResponseModel(data=data)


@router.get("", response_model=ResponseModel[RepairPageResult])
def list_repairs(
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: RepairStatus | None = None,
    building_id: int | None = None,
    keyword: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
):
    data = repair_service.list_repairs(
        db,
        page=page,
        page_size=page_size,
        status=status,
        building_id=building_id,
        keyword=keyword,
        date_from=date_from,
        date_to=date_to,
    )
    return ResponseModel(data=data)


@router.get("/{repair_id}", response_model=ResponseModel[RepairInfo])
def get_repair(
    repair_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db),
):
    info = repair_service.get_repair(db, repair_id)
    if info is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="工单不存在")
    if current_user.role != UserRole.ADMIN:
        profile = db.scalar(select(StudentProfile).where(StudentProfile.user_id == current_user.id))
        if profile is None or info.student_profile_id != profile.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权查看该工单")
    return ResponseModel(data=info)


@router.put("/{repair_id}", response_model=ResponseModel[RepairInfo])
def update_repair(
    repair_id: int,
    payload: RepairUpdate,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        order = repair_service.update_repair(db, repair_id, payload)
        info = repair_service.get_repair(db, order.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="工单已更新")
