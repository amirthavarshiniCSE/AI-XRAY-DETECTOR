"""All routes under /api."""
from fastapi import APIRouter

from ..core.responses import ok
from .routes import account, analysis, analytics, auth, heatmaps, history, patients, reports, reviews

api_router = APIRouter(prefix="/api")
for module in (auth, account, patients, analysis, reports, reviews, heatmaps, history, analytics):
    api_router.include_router(module.router)


@api_router.get("/health", tags=["health"])
def health():
    return ok({"status": "ok"})
