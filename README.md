# DataWatch

A FastAPI and PostgreSQL service that finds bad data in daily stock price files,
tracks each problem as an incident and reports data accuracy.

## Features
- CSV upload that skips prices already stored
- Checks for duplicate, missing, stale and outlier prices
- Incident workflow: open → investigating → resolved
- JWT login with admin, analyst and viewer roles
- Audit log of incident status changes
- Accuracy and resolution time report

## Tech stack
Python, FastAPI, SQLAlchemy 2.0 (async), PostgreSQL, Alembic, Pydantic, pytest

## Project structure
```
app/api        routes and role checks
app/services   upload and check workflow
app/checks     data quality rules
app/models     database tables
app/schemas    request and response shapes
scripts        admin user, synthetic data, daily load
tests          health and check tests
```

## Run locally
Needs a PostgreSQL database. Tested with Python 3.13. Commands are for PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env   # then set DATABASE_URL and JWT_SECRET_KEY
python -m alembic upgrade head
python -m scripts.create_user admin@example.com admin
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs, log in and use **Authorize** with the token.

## Daily load
Run from Git Bash or Linux with the server running:

```bash
export DATAWATCH_EMAIL=you@example.com
export DATAWATCH_PASSWORD=your-password
export PYTHON=python   # on Windows
bash scripts/daily_load.sh prices.csv
```

## API (under /api/v1)
| Method | Path | Access |
|---|---|---|
| POST | /auth/login | Public |
| GET | /auth/me | Any logged-in user |
| POST | /loads | Admin, analyst |
| GET | /incidents, /incidents/{id} | All roles |
| PATCH | /incidents/{id} | Admin, analyst |
| GET | /reports/summary | All roles |

## CSV format
```
symbol,date,price
AAA,2026-01-05,100
```

## Results on synthetic data
The checks were run on generated data with 80 planted errors (seed 42):

- Caught 78 of 80: all duplicate, missing and stale errors, and 18 of 20 outliers
- 18 extra flags from prices returning to normal after a spike
- 3 false alarms

Reproduce with `python -m scripts.generate_data`.

## Limitations
- One price per symbol per day
- No holiday calendar, so a date missing for all symbols is not flagged
- Uploads are processed within the request
- Docker setup is not yet verified