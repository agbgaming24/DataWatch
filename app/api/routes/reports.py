from fastapi import APIRouter, Depends
from sqlalchemy import func, select

from app.api.deps import SessionDep, require_roles
from app.models.incident import Incident, IncidentStatus
from app.models.instrument import Instrument
from app.models.price_record import PriceRecord
from app.models.user import User, UserRole
from app.schemas.report import ReportSummary

router = APIRouter()


@router.get("/summary", response_model=ReportSummary)
async def get_summary(
    session: SessionDep,
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.ANALYST, UserRole.VIEWER)),
):
    instruments = await session.scalar(select(func.count(Instrument.id)))
    records = await session.scalar(select(func.count(PriceRecord.id)))

    rows = await session.execute(
        select(Incident.status, func.count()).group_by(Incident.status)
    )
    by_status = {s.value: n for s, n in rows}

    rows = await session.execute(
        select(Incident.check_type, func.count()).group_by(Incident.check_type)
    )
    by_check = {c or "unknown": n for c, n in rows}

    # A point with several incidents counts as one bad point
    flagged_points = (
        select(Incident.instrument_id, Incident.price_date).distinct().subquery()
    )
    flagged = await session.scalar(select(func.count()).select_from(flagged_points))

    # Missing prices have no record, so add them to the expected total
    expected = records + by_check.get("missing", 0)

    seconds = await session.scalar(
        select(func.avg(func.extract("epoch", Incident.resolved_at - Incident.opened_at)))
    )

    return ReportSummary(
        total_instruments=instruments,
        total_price_records=records,
        open_incidents=by_status.get(IncidentStatus.OPEN.value, 0),
        incidents_by_status=by_status,
        incidents_by_check=by_check,
        accuracy_percent=round(100 * (1 - flagged / expected), 2) if expected else None,
        avg_resolution_minutes=None if seconds is None else round(float(seconds) / 60, 2),
    )