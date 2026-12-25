from collections import Counter

from app.checks.base import BaseDataCheck


class DuplicateDataCheck(BaseDataCheck):
    name = "duplicate"

    def run(self, records):
        counts = Counter((r.instrument_id, r.price_date) for r in records)
        return [self.finding(i, d, f"{n} rows for one date")
                for (i, d), n in counts.items() if n > 1]