from app.checks.base import BaseDataCheck, series_by_instrument


class StaleDataCheck(BaseDataCheck):
    name = "stale"

    def __init__(self, max_repeats=3):
        self.max_repeats = max_repeats

    def run(self, records):
        findings = []
        for i, series in series_by_instrument(records).items():
            streak, last = 0, None
            for d, price in series:
                streak = streak + 1 if price == last else 1
                last = price
                if streak >= self.max_repeats:
                    findings.append(self.finding(i, d, f"unchanged for {streak} records"))
        return findings