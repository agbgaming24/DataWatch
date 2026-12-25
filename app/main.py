from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings
from app.core.middleware import RequestTimingMiddleware

app = FastAPI(title="DataWatch")
app.add_middleware(RequestTimingMiddleware)
app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
