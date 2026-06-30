from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.deps import get_current_user
from app.models.user import User
from app.schemas.common import ResponseModel
from app.schemas.upload import UploadResult
from app.services import upload as upload_service

router = APIRouter(prefix="/uploads", tags=["文件上传"])


@router.post("", response_model=ResponseModel[UploadResult])
async def upload_file(
    _: Annotated[User, Depends(get_current_user)],
    file: UploadFile = File(...),
):
    try:
        url = await upload_service.save_upload(file)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ResponseModel(data=UploadResult(url=url), message="上传成功")
