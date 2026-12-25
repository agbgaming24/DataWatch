import csv
import random
from datetime import date, timedelta
from types import SimpleNamespace

from app.checks.duplicate import DuplicateDataCheck
from app.checks.missing import MissingDataCheck
from app.checks.outlier import OutlierDataCheck
from app.checks.stale import StaleDataCheck

random.seed(42)

days, d = [], date(2025, 1, 1)
while len(days) < 120:
    if d.weekday() < 5:
        days.append(d)
    d += timedelta(1)

symbols = [f"SYN{n:02}" for n in range(20)]
rows, planted = [], set()

for s in symbols:
    prices, p = [], 100.0
    for _ in days:
        p *= 1 + random.gauss(0, 0.01)
        prices.append(round(p, 2))

    kinds = ["duplicate", "missing", "stale", "outlier"]
    errors = dict(zip(random.sample(range(15, 115, 6), 4), kinds))
    for i, kind in errors.items():
        if kind == "stale":
            prices[i + 1] = prices[i + 2] = prices[i]
            planted.add((kind, s, days[i + 2]))
            continue
        if kind == "outlier":
            move = random.uniform(0.03, 0.30) * random.choice([-1, 1])
            prices[i] = round(prices[i] * (1 + move), 2)
        planted.add((kind, s, days[i]))

    for i, (day, price) in enumerate(zip(days, prices)):
        if errors.get(i) == "missing":
            continue
        row = SimpleNamespace(instrument_id=s, price_date=day, close_price=price)
        rows.extend([row, row] if errors.get(i) == "duplicate" else [row])

with open("synthetic.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["symbol", "date", "price"])
    writer.writerows((r.instrument_id, r.price_date, r.close_price) for r in rows)

checks = [DuplicateDataCheck(), MissingDataCheck(symbols, days),
          StaleDataCheck(), OutlierDataCheck()]
found = {(f.check, f.instrument_id, f.price_date) for c in checks for f in c.run(rows)}

for kind in ["duplicate", "missing", "stale", "outlier"]:
    truth = {x for x in planted if x[0] == kind}
    print(f"{kind}: caught {len(truth & found)}/{len(truth)}")

# The day after a spike is also flagged, when the price jumps back
echoes = {("outlier", s, days[days.index(day) + 1])
          for k, s, day in planted if k == "outlier"}
print(f"total: {len(planted & found)}/{len(planted)}")
print(f"spike echoes: {len(found & echoes)}")
print(f"false alarms: {len(found - planted - echoes)}")