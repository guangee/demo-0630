from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_admin
from app.models.user import User
from app.schemas.building import BuildingCreate, BuildingInfo, BuildingPageResult, BuildingUpdate
from app.schemas.common import ResponseModel
from app.services import building as building_service

router = APIRouter(prefix="/buildings", tags=["宿舍楼管理"])


@router.get("", response_model=ResponseModel[BuildingPageResult])
def list_buildings(
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str | None = None,
):
    data = building_service.list_buildings(db, page=page, page_size=page_size, keyword=keyword)
    return ResponseModel(data=data)


@router.post("", response_model=ResponseModel[BuildingInfo])
def create_building(
    payload: BuildingCreate,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        b = building_service.create_building(db, payload)
        info = building_service.get_building(db, b.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="创建成功")


@router.get("/{building_id}", response_model=ResponseModel[BuildingInfo])
def get_building(
    building_id: int,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    info = building_service.get_building(db, building_id)
    if info is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="宿舍楼不存在")
    return ResponseModel(data=info)


@router.put("/{building_id}", response_model=ResponseModel[BuildingInfo])
def update_building(
    building_id: int,
    payload: BuildingUpdate,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        building_service.update_building(db, building_id, payload)
        info = building_service.get_building(db, building_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="更新成功")


@router.delete("/{building_id}", response_model=ResponseModel[None])
def delete_building(
    building_id: int,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        building_service.delete_building(db, building_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(message="删除成功")
