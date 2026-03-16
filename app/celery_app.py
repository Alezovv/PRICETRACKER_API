from __future__ import annotations

from celery import Celery

from app.settings import settings

celery_app = Celery(
    "pricetracker",
    broker=settings.resolved_celery_broker_url(),
    backend=settings.resolved_celery_result_backend(),
)

celery_app.conf.timezone = "UTC"
celery_app.conf.task_serializer = "json"
celery_app.conf.result_serializer = "json"
celery_app.conf.accept_content = ["json"]

celery_app.conf.beat_schedule = {
    "poll-prices": {
        "task": "app.tasks.poll_prices",
        "schedule": settings.poll_interval_minutes * 60,
    }
}

