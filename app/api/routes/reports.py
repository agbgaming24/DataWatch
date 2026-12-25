from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import require_roles
from app.models.user import User, UserRole
from app.schemas.report import ReportSummary

router = APIRouter()


@router.get("/summary", response_model=ReportSummary)
async def get_summary(
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.ANALYST, UserRole.VIEWER)),
) -> ReportSummary:
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Not implemented")
