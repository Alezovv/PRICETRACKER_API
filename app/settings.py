from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "PriceTracker API"

    database_url: str = "postgresql+psycopg://pricetracker:pricetracker@postgres:5432/pricetracker"
    redis_url: str = "redis://redis:6379/0"

    # Celery
    celery_broker_url: str | None = None
    celery_result_backend: str | None = None

    # Notifications (MVP: log to console; later: SMTP/webhook)
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_from_email: str | None = None

    # Tracker
    poll_interval_minutes: int = 5
    cache_ttl_seconds: int = 600

    def resolved_celery_broker_url(self) -> str:
        return self.celery_broker_url or self.redis_url

    def resolved_celery_result_backend(self) -> str:
        return self.celery_result_backend or self.redis_url


settings = Settings()

