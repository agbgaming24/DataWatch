from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select

from app.api.deps import SessionDep, require_roles
from app.models.audit_log import AuditLog
from app.models.incident import Incident, IncidentStatus
from app.models.user import User, UserRole
from app.schemas.incident import IncidentResponse, IncidentUpdate

router = APIRouter()

can_read = require_roles(UserRole.ADMIN, UserRole.ANALYST, UserRole.VIEWER)
can_write = require_roles(UserRole.ADMIN, UserRole.ANALYST)

NEXT_STATUS = {
    IncidentStatus.OPEN: IncidentStatus.INVESTIGATING,
    IncidentStatus.INVESTIGATING: IncidentStatus.RESOLVED,
}


@router.get("", response_model=list[IncidentResponse])
async def list_incidents(
    session: SessionDep,
    status: IncidentStatus | None = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    _: User = Depends(can_read),
):
    query = select(Incident).order_by(Incident.opened_at.desc(), Incident.id)
    if status:
        query = query.where(Incident.status == status)
    return (await session.scalars(query.limit(limit).offset(offset))).all()


@router.get("/{incident_id}", response_model=IncidentResponse)
async def get_incident(
    incident_id: UUID, session: SessionDep, _: User = Depends(can_read)
):
    incident = await session.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(404, "Incident not found")
    return incident


@router.patch("/{incident_id}", response_model=IncidentResponse)
async def update_incident(
    incident_id: UUID,
    payload: IncidentUpdate,
    session: SessionDep,
    user: User = Depends(can_write),
):
    # Lock the row so two users can't change it at the same time
    incident = await session.scalar(
        select(Incident)
        .where(Incident.id == incident_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if incident is None:
        raise HTTPException(404, "Incident not found")

    old = incident.status
    if NEXT_STATUS.get(old) != payload.status:
        raise HTTPException(409, f"Cannot move from {old.value} to {payload.status.value}")

    incident.status = payload.status
    if payload.status == IncidentStatus.RESOLVED:
        incident.resolved_at = datetime.now(timezone.utc)

    session.add(AuditLog(
        user_id=user.id,
        action="incident.status_changed",
        resource_type="incident",
        resource_id=str(incident.id),
        details={"from": old.value, "to": payload.status.value},
    ))
    await session.commit()  # status and audit entry are saved together
    return incident