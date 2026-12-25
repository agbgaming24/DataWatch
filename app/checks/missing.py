from app.checks.base import BaseDataCheck


class MissingDataCheck(BaseDataCheck):
    name = "missing"

    def __init__(self, instrument_ids, trading_dates):
        self.instrument_ids = instrument_ids
        self.trading_dates = trading_dates

    def run(self, records):
        present = {(r.instrument_id, r.price_date) for r in records}
        return [self.finding(i, d, "no price received")
                for i in self.instrument_ids
                for d in self.trading_dates
                if (i, d) not in present]