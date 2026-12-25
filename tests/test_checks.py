from datetime import date, timedelta
from types import SimpleNamespace

from app.checks.duplicate import DuplicateDataCheck
from app.checks.missing import MissingDataCheck
from app.checks.outlier import OutlierDataCheck
from app.checks.stale import StaleDataCheck

START = date(2026, 1, 1)


def series(*prices):
    return [SimpleNamespace(instrument_id=1, price_date=START + timedelta(n), close_price=p)
            for n, p in enumerate(prices)]


def test_duplicate():
    rows = series(100)
    assert len(DuplicateDataCheck().run(rows + rows)) == 1
    assert DuplicateDataCheck().run(rows) == []


def test_missing():
    check = MissingDataCheck([1], [START, START + timedelta(1)])
    assert len(check.run(series(100))) == 1
    assert check.run(series(100, 101)) == []


def test_stale():
    assert len(StaleDataCheck().run(series(5, 5, 5))) == 1
    assert StaleDataCheck().run(series(5, 6, 7)) == []


def test_outlier():
    normal = [100, 101] * 7 + [100]
    assert OutlierDataCheck().run(series(*normal)) == []
    assert len(OutlierDataCheck().run(series(*normal, 200))) == 1