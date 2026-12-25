from pydantic import BaseModel


class ReportSummary(BaseModel):
    total_instruments: int
    total_price_records: int
    open_incidents: int
    incidents_by_status: dict[str, int]
    incidents_by_check: dict[str, int]
    accuracy_percent: float | None
    avg_resolution_minutes: float | None