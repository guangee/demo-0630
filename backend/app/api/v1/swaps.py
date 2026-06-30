from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_admin, require_student
from app.models.swap import SwapStatus
from app.models.user import User
from app.schemas.common import ResponseModel
from app.schemas.swap import SwapCreate, SwapInfo, SwapPageResult, SwapReject
from app.services import swap as swap_service

router = APIRouter(prefix="/swaps", tags=["调换宿舍"])


@router.post("", response_model=ResponseModel[SwapInfo])
def create_swap(
    payload: SwapCreate,
    current_user: Annotated[User, Depends(require_student)],
    db: Session = Depends(get_db),
):
    try:
        swap = swap_service.create_swap(db, current_user.id, payload)
        info = swap_service.get_swap(db, swap.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="申请已提交")


@router.get("/mine", response_model=ResponseModel[list[SwapInfo]])
def my_swaps(
    current_user: Annotated[User, Depends(require_student)],
    db: Session = Depends(get_db),
):
    data = swap_service.list_my_swaps(db, current_user.id)
    return ResponseModel(data=data)


@router.get("", response_model=ResponseModel[SwapPageResult])
def list_swaps(
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: SwapStatus | None = None,
    keyword: str | None = None,
):
    data = swap_service.list_swaps(db, page=page, page_size=page_size, status=status, keyword=keyword)
    return ResponseModel(data=data)


@router.put("/{swap_id}/approve", response_model=ResponseModel[SwapInfo])
def approve_swap(
    swap_id: int,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        swap = swap_service.approve_swap(db, swap_id)
        info = swap_service.get_swap(db, swap.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="已通过并完成宿舍调整")


@router.put("/{swap_id}/reject", response_model=ResponseModel[SwapInfo])
def reject_swap(
    swap_id: int,
    payload: SwapReject,
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    try:
        swap = swap_service.reject_swap(db, swap_id, payload.reject_reason)
        info = swap_service.get_swap(db, swap.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=info, message="已驳回")
