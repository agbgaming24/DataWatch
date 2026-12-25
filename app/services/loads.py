import csv
import io
from datetime import date, datetime, time, timezone
from decimal import Decimal, InvalidOperation
from types import SimpleNamespace

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from app.checks.duplicate import DuplicateDataCheck
from app.models.data_load import DataLoad
from app.models.instrument import Instrument
from app.models.price_record import PriceRecord
from app.services.checks import run_checks, save_incidents


def parse_csv(text: str) -> list[tuple[str, date, Decimal]]:
    reader = csv.DictReader(io.StringIO(text))
    if not {"symbol", "date", "price"} <= set(reader.fieldnames or []):
        raise ValueError("CSV needs the columns: symbol,date,price")

    rows = []
    for line, row in enumerate(reader, start=2):
        try:
            symbol = row["symbol"].strip().upper()
            day = date.fromisoformat(row["date"].strip())
            price = Decimal(row["price"].strip())
            if not (0 < len(symbol) <= 32 and price.is_finite() and 0 < price < 10**12):
                raise ValueError
        except (ValueError, InvalidOperation, AttributeError):
            raise ValueError(f"Invalid data on line {line}") from None
        rows.append((symbol, day, price))

    if not rows:
        raise ValueError("CSV has no data rows")
    return rows


async def process_load(session, filename, rows, user_id) -> DataLoad:
    load = DataLoad(filename=filename[:255], uploaded_by=user_id)
    session.add(load)
    await session.flush()

    symbols = sorted({s for s, _, _ in rows})
    await session.execute(
        insert(Instrument)
        .values([{"symbol": s, "name": s} for s in symbols])
        .on_conflict_do_nothing(index_elements=["symbol"])
    )
    instruments = (await session.scalars(select(Instrument))).all()
    ids = {i.symbol: i.id for i in instruments}

    duplicates = DuplicateDataCheck().run(
        [SimpleNamespace(instrument_id=ids[s], price_date=d) for s, d, _ in rows]
    )

    unique = {}
    for symbol, day, price in rows:
        unique.setdefault((ids[symbol], day), price)  # first row wins
    values = [
        {
            "instrument_id": i,
            "data_load_id": load.id,
            "observed_at": datetime.combine(d, time.min, timezone.utc),
            "price": price,
            "source": "csv",
        }
        for (i, d), price in unique.items()
    ]

    inserted = 0
    for start in range(0, len(values), 1000):
        result = await session.execute(
            insert(PriceRecord)
            .values(values[start : start + 1000])
            .on_conflict_do_nothing(index_elements=["instrument_id", "observed_at"])
            .returning(PriceRecord.id)
        )
        inserted += len(result.all())

    findings = await run_checks(session, [ids[s] for s in symbols], sorted({d for _, d, _ in rows}))
    await save_incidents(session, duplicates + findings)

    load.records_count = inserted
    load.status = "completed"
    load.completed_at = datetime.now(timezone.utc)
    await session.commit()
    await session.refresh(load)
    return load