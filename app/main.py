from fastapi import FastAPI

from app.settings import settings
from app.routers.analytics import router as analytics_router
from app.routers.trackers import router as trackers_router
from app.routers.users import router as users_router

app = FastAPI(title=settings.app_name)

app.include_router(users_router)
app.include_router(trackers_router)
app.include_router(analytics_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

