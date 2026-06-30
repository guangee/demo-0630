from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenData, UserInfo
from app.schemas.common import ResponseModel
from app.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register", response_model=ResponseModel[UserInfo])
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    try:
        user = auth_service.register_user(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=UserInfo.model_validate(user), message="注册成功")


@router.post("/login", response_model=ResponseModel[TokenData])
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    try:
        token_data = auth_service.login_user(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=token_data, message="登录成功")


@router.get("/me", response_model=ResponseModel[UserInfo])
def me(current_user: User = Depends(get_current_user)):
    return ResponseModel(data=UserInfo.model_validate(current_user))
