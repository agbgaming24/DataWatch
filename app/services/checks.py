from datetime import datetime, time, timedelta, timezone
from types import SimpleNamespace

from sqlalchemy import select

from app.checks.missing import MissingDataCheck
from app.checks.outlier import OutlierDataCheck
from app.checks.stale import StaleDataCheck
from app.models.incident import Incident
from app.models.price_record import PriceRecord


async def run_checks(session, instrument_ids, trading_dates):
    if not instrument_ids or not trading_dates:
        return []
    end = datetime.combine(max(trading_dates) + timedelta(days=1), time.min, timezone.utc)
    rows = await session.scalars(
        select(PriceRecord).where(
            PriceRecord.instrument_id.in_(instrument_ids),
            PriceRecord.observed_at < end,
        )
    )
    records = [
        SimpleNamespace(
            instrument_id=r.instrument_id,
            price_date=r.observed_at.astimezone(timezone.utc).date(),
            close_price=r.price,
        )
        for r in rows
    ]
    checks = [MissingDataCheck(instrument_ids, trading_dates), StaleDataCheck(), OutlierDataCheck()]
    return [f for c in checks for f in c.run(records) if f.price_date in set(trading_dates)]


async def save_incidents(session, findings):
    if not findings:
        return []
    result = await session.execute(
        select(Incident.instrument_id, Incident.check_type, Incident.price_date).where(
            Incident.instrument_id.in_({f.instrument_id for f in findings})
        )
    )
    seen = {tuple(row) for row in result}
    created = []
    for f in findings:
        key = (f.instrument_id, f.check, f.price_date)
        if key not in seen:
            seen.add(key)
            created.append(Incident(
                title=f"{f.check} price on {f.price_date}",
                description=f.message,
                instrument_id=f.instrument_id,
                check_type=f.check,
                price_date=f.price_date,
            ))
    session.add_all(created)
    await session.flush()
    return created  # the caller commits