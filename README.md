# DataWatch

DataWatch is a FastAPI starter service for market data quality monitoring.
The API and check implementations are scaffolding; non-health endpoints return
`501 Not Implemented` until application behavior is added.

## Requirements

- Python 3.12
- Docker and Docker Compose

## Run with Docker Compose

1. Copy `.env.example` to `.env` and set a strong `JWT_SECRET_KEY`.
2. Start the API and PostgreSQL:

   ```sh
   docker compose up --build
   ```

3. Check `http://localhost:8000/health` and open
   `http://localhost:8000/docs`.

## Run locally

1. Create and activate a Python 3.12 virtual environment.
2. Install dependencies and configure the database:

   ```sh
   pip install -r requirements.txt
   cp .env.example .env
   ```

   Set `DATABASE_URL` to a reachable PostgreSQL instance.
3. Start the API:

   ```sh
   uvicorn app.main:app --reload
   ```

4. Run the health test:

   ```sh
   pytest
   ```

## Database migrations

Generate and apply migrations after changing models:

```sh
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

## Daily CSV upload

After implementing the load endpoint, provide a bearer token and pass a CSV file:

```sh
export DATAWATCH_TOKEN="your-access-token"
./scripts/daily_load.sh ./prices.csv
```
