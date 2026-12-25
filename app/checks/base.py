from abc import ABC, abstractmethod
from collections import defaultdict
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Finding:
    check: str
    instrument_id: int
    price_date: date
    message: str


class BaseDataCheck(ABC):
    name: str

    @abstractmethod
    def run(self, records) -> list[Finding]: ...

    def finding(self, instrument_id, price_date, message):
        return Finding(self.name, instrument_id, price_date, message)


def series_by_instrument(records):
    """{instrument_id: [(date, price), ...]} sorted, one price per date."""
    grouped = defaultdict(dict)
    for r in records:
        grouped[r.instrument_id].setdefault(r.price_date, float(r.close_price))
    return {i: sorted(prices.items()) for i, prices in grouped.items()}