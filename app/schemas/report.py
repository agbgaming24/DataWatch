from pydantic import BaseModel


class ReportSummary(BaseModel):
    total_instruments: int
    total_price_records: int
    open_incidents: int
