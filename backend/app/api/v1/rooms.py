from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_admin
from app.models.user import User
from app.schemas.common import ResponseModel
from app.schemas.dorm import RoomCreate, RoomInfo, RoomPageResult, RoomUpdate
from app.services import dorm as dorm_service

router = APIRouter(prefix="/rooms", tags=["宿舍房间"])


@router.get("", response_model=ResponseModel[RoomPageResult])
def list_rooms(
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    building_id: int | None = None,
    floor: int | None = None,
    has_free_bed: bool | None = None,
    keyword: str | None = None,
):
    data = dorm_service.list_rooms(
        db,
        page=page,
        page_size=page_size,
        building_id=building_id,
        floor=floor,
        has_free_bed=has_free_bed,
        keyword=keyword,
    )
    return ResponseModel(data=data)


@router.post("", response_model=ResponseModel[RoomInfo])
def create_room(
    payload: RoomCreate,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        room = dorm_service.create_room(db, payload)
        info = dorm_service.get_room(db, room.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="创建成功")


@router.get("/{room_id}", response_model=ResponseModel[RoomInfo])
def get_room(
    room_id: int,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    info = dorm_service.get_room(db, room_id)
    if info is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="房间不存在")
    return ResponseModel(data=info)


@router.put("/{room_id}", response_model=ResponseModel[RoomInfo])
def update_room(
    room_id: int,
    payload: RoomUpdate,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        dorm_service.update_room(db, room_id, payload)
        info = dorm_service.get_room(db, room_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="更新成功")


@router.delete("/{room_id}", response_model=ResponseModel[None])
def delete_room(
    room_id: int,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        dorm_service.delete_room(db, room_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(message="删除成功")
