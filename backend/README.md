# Leads Management System — API

FastAPI + SQLAlchemy + PostgreSQL, structured as a layered application
(`api` → `services` → `crud` → `models`) with Alembic migrations, JWT auth,
role-based access control, tests, and a production Docker image.

## Project layout

```
backend/
├── app/
│   ├── main.py              # app factory: CORS, routers, exception handlers
│   ├── core/                 # config, security (JWT/bcrypt), logging, exceptions
│   ├── db/                   # engine/session, declarative base
│   ├── models/                # SQLAlchemy models (User, Ticket, TicketHistory)
│   ├── schemas/                # Pydantic request/response shapes
│   ├── crud/                   # plain data access, no business rules
│   ├── services/                 # business rules: routing, SLA, workflow transitions
│   └── api/v1/endpoints/           # route handlers (thin — delegate to services)
├── alembic/                  # migrations (0001_initial_schema creates all tables)
├── tests/                     # pytest, isolated in-memory SQLite per test
├── seed.py                     # creates 4 demo accounts (password: demo1234)
├── Dockerfile                   # gunicorn + uvicorn workers, non-root user
└── docker-compose.yml             # Postgres + API, runs migrations + seed on boot
```

## Quick start (Docker — recommended)

```bash
cp .env.example .env        # edit SECRET_KEY at minimum
docker compose up --build
```

API is live at `http://localhost:8000` (`/docs` for Swagger UI). The `api`
service runs `alembic upgrade head` and `seed.py` automatically before starting.

## Local development (without Docker)

```bash
uv sync --all-groups          # creates .venv/ and installs everything, incl. dev deps
uv run alembic upgrade head
uv run python seed.py
uv run uvicorn app.main:app --reload
```

## Migrations

```bash
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
alembic downgrade -1          # roll back one revision
```

## Tests

```bash
pytest --cov=app
```

Tests run against an isolated in-memory SQLite database (see `tests/conftest.py`)
— no Postgres or network access required.

## Demo accounts (password `demo1234` for all)

| Username      | Role          | Team   |
|---------------|---------------|--------|
| priya.exec    | Executive     | —      |
| arjun.cards   | Team Member   | Cards  |
| leela.loan    | Team Member   | Loan   |
| sameer.mgr    | Manager       | —      |

## Security notes before deploying

- Replace `SECRET_KEY` with a long random value (`.env.example` shows how to generate one) and never commit `.env`.
- `BACKEND_CORS_ORIGINS` defaults to the local frontend dev URL — restrict it to your real frontend origin(s) in production.
- `/docs` and `/redoc` are disabled automatically when `ENV=production`.
- Role checks live in `app/api/deps.py` (`require_role`) and are enforced per-endpoint in `app/api/v1/endpoints/`.
