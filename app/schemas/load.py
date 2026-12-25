from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class DataLoadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    filename: str
    status: str
    records_count: int
    created_at: datetime
    completed_at: datetime | None
