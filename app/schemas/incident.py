from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.incident import IncidentStatus


class IncidentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str | None
    status: IncidentStatus
    instrument_id: int | None
    check_type: str | None
    price_date: date | None
    opened_at: datetime
    resolved_at: datetime | None


class IncidentUpdate(BaseModel):
    status: IncidentStatus