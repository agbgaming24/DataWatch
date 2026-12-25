from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.api.deps import SessionDep, require_roles
from app.models.user import User, UserRole
from app.schemas.load import DataLoadResponse
from app.services.loads import parse_csv, process_load

router = APIRouter()
MAX_BYTES = 5 * 1024 * 1024


@router.post("", response_model=DataLoadResponse, status_code=status.HTTP_201_CREATED)
async def create_load(
    session: SessionDep,
    file: UploadFile = File(...),
    user: User = Depends(require_roles(UserRole.ADMIN, UserRole.ANALYST)),
):
    content = await file.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="File is larger than 5 MB")
    try:
        rows = parse_csv(content.decode("utf-8-sig"))
    except ValueError as exc:  # also covers bad encoding
        raise HTTPException(status_code=422, detail=str(exc)) from None
    return await process_load(session, file.filename or "upload.csv", rows, user.id)