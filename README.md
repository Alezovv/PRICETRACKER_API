## PriceTracker API

Бэкенд-сервис для мониторинга цены и уведомлений (MVP на крипте через CoinGecko).

### Архитектура

- **FastAPI**: REST API + автодоки.
- **PostgreSQL**: пользователи, трекеры, история цен.
- **Redis**: кэш цены (TTL) + брокер Celery.
- **Celery worker + beat**: периодический опрос цен и запись в историю.

Поток:
`FastAPI -> Postgres` (CRUD)  
`Celery beat -> worker -> (Redis cache) -> CoinGecko -> Postgres (history)`  

### Запуск

Требуется Docker и docker-compose.

```bash
docker compose up --build
```

После старта:
- API: `http://localhost:8001`
- Swagger: `http://localhost:8001/docs`

Миграции накатываются сервисом `migrator` при старте compose.

Если у тебя на хосте уже занят порт 5432, в `docker-compose.yml` Postgres проброшен как **5433:5432**.

### Быстрый тест (через Swagger или curl)

1) Создать пользователя:

```bash
curl -s -X POST "http://localhost:8001/users" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com"}'
```

2) Создать трекер (пример: bitcoin / usd):

```bash
curl -s -X POST "http://localhost:8001/trackers?user_id=<USER_UUID>" \
  -H "Content-Type: application/json" \
  -d '{"external_id":"bitcoin","currency":"usd","target_price":1}'
```

3) Посмотреть трекеры пользователя:

```bash
curl -s "http://localhost:8001/trackers?user_id=<USER_UUID>"
```

4) История цен:

```bash
curl -s "http://localhost:8001/analytics/price-history/<TRACKER_UUID>"
```

### Конфигурация (env)

Переменные окружения (в `docker-compose.yml` уже заданы дефолты):
- `DATABASE_URL`
- `REDIS_URL`
- `POLL_INTERVAL_MINUTES` (по умолчанию 5 минут)
- `CACHE_TTL_SECONDS` (по умолчанию 600 секунд)

