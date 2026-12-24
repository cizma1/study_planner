# Skeleton: Requirements

## Context

This feature completes [phase 1 of the roadmap](../roadmap.md). The constitution is already merged. The skeleton proves that the React app, the API and PostgreSQL work together before any real feature is built on them.

It follows the [mission](../mission.md) and [tech stack](../tech-stack.md).

## In scope

- FastAPI app with `GET /api/health`, which runs a trivial query against PostgreSQL
- Backend settings read from `backend/.env`
- CORS limited to the origins in `CORS_ORIGINS`
- One React page showing the backend's health, through `services/api.js` and a Zustand store
- `.env.example` files for the backend and frontend
- README steps for setup, running and testing
- CI on every pull request: backend tests and frontend build

## Out of scope

- Tables, models, Alembic and seed data (phase 2)
- Login, routing and navigation (phase 3)
- Deployment (phase 9)
- Linting and frontend tests
- Docker for local development

## Health endpoint

`GET /api/health` needs no login.

| Database | Status | Body |
|---|---|---|
| Reachable | 200 | `{"status": "ok", "database": "ok"}` |
| Unreachable | 503 | `{"status": "error", "database": "unavailable"}` |

- The backend starts even when the database is down.
- A connection timeout of a few seconds keeps the 503 from hanging.
- The response never includes connection details or the raw error. Log the error on the server without the password.

## Health page

| State | When | What the user sees |
|---|---|---|
| Loading | The request is in progress | A loading message |
| Healthy | 200 | Backend and database are working |
| Database down | 503 | Backend is working, database is unavailable, retry button |
| Unreachable | No response, or any other response | Backend cannot be reached, retry button |

The page is designed for phone width first.

## Configuration

| File | Variable | Example |
|---|---|---|
| `backend/.env` | `DATABASE_URL` | `postgresql+psycopg://USER:PASSWORD@localhost:5432/study_planner` |
| `backend/.env` | `TEST_DATABASE_URL` | `postgresql+psycopg://USER:PASSWORD@localhost:5432/study_planner_test` |
| `backend/.env` | `CORS_ORIGINS` | `http://localhost:5173` (comma-separated for more than one) |
| `frontend/.env` | `VITE_API_URL` | `http://localhost:8000/api` |

## Decisions

| Decision | Reason |
|---|---|
| Health page only, no router | There is nothing to navigate to until login arrives in phase 3 |
| Synchronous SQLAlchemy with the psycopg 3 driver | Simpler code, tests and migrations; fast enough for this app |
| pip with pinned `requirements.txt` and `requirements-dev.txt` | Nothing extra to install, and most hosts support it |
| Merge checks are backend tests and the frontend build only | Keeps setup small; linting can be added later if it is missed |
| Python 3.15, Node 24 and PostgreSQL 19 | The versions on the development machine; CI uses the same |
