from statistics import median

from app.checks.base import BaseDataCheck, series_by_instrument


class OutlierDataCheck(BaseDataCheck):
    name = "outlier"

    def __init__(self, window=20, min_history=10, threshold=5.0):
        self.window = window
        self.min_history = min_history
        self.threshold = threshold

    def run(self, records):
        findings = []
        for i, series in series_by_instrument(records).items():
            returns = []
            for (_, prev), (d, price) in zip(series, series[1:]):
                if prev <= 0 or price <= 0:
                    findings.append(self.finding(i, d, "non-positive price involved"))
                    continue
                change = price / prev - 1
                past = returns[-self.window:]
                if len(past) >= self.min_history:
                    mid = median(past)
                    mad = median(abs(x - mid) for x in past)
                    if mad and 0.6745 * abs(change - mid) / mad > self.threshold:
                        findings.append(self.finding(i, d, f"daily move of {change:.1%}"))
                returns.append(change)
        return findings