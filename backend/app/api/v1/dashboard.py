from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_admin, require_student
from app.models.user import User
from app.schemas.common import ResponseModel
from app.schemas.dashboard import AdminDashboardResult, AdminReportsResult, StudentDashboardResult
from app.services import dashboard as dashboard_service

router = APIRouter(prefix="/dashboard", tags=["首页仪表盘"])


@router.get("/admin", response_model=ResponseModel[AdminDashboardResult])
def admin_dashboard(
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    data = dashboard_service.get_admin_dashboard(db)
    return ResponseModel(data=data)


@router.get("/student", response_model=ResponseModel[StudentDashboardResult])
def student_dashboard(
    current_user: Annotated[User, Depends(require_student)],
    db: Session = Depends(get_db),
):
    data = dashboard_service.get_student_dashboard(db, current_user.id)
    return ResponseModel(data=data)


@router.get("/admin/reports", response_model=ResponseModel[AdminReportsResult])
def admin_reports(
    _: Annotated[User, Depends(require_admin)],
    db: Session = Depends(get_db),
):
    data = dashboard_service.get_admin_reports(db)
    return ResponseModel(data=data)
