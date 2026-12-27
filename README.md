# Study Planner

A web app for tracking study tasks and asking questions about your own study notes.

Built with FastAPI, React and PostgreSQL. So far it contains the database schema and a page that shows whether the backend and database are working.

## What you need

- Python 3.15
- Node.js 24
- PostgreSQL 19, running locally

The commands below are for macOS and Linux. Run each block from the project's root folder.

## Set up

### 1. Create the databases

One is for development. The other is only for tests, which erase it on every run.

```sh
createdb study_planner
createdb study_planner_test
```

### 2. Backend

```sh
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
cp .env.example .env
```

Open `backend/.env` and replace `USER` and `PASSWORD` in both database addresses with your PostgreSQL login. If your PostgreSQL needs no password, which is the default for Postgres.app, use `YOUR_USER@localhost` instead of `USER:PASSWORD@localhost`.

### 3. Tables and demo data

```sh
cd backend
.venv/bin/alembic upgrade head
.venv/bin/python -m app.seed
```

Run `alembic upgrade head` again whenever you pull new migrations. Seeding is optional, works only with a database on your own machine, and can be repeated safely: demo users that already exist are left alone.

| Demo user | Password |
|---|---|
| `ana@example.com` | `demo-password` |
| `ben@example.com` | `demo-password` |

Logging in is not available yet.

### 4. Frontend

```sh
cd frontend
npm ci
cp .env.example .env
```

## Run

Start the backend and the frontend in separate terminals.

```sh
cd backend
.venv/bin/uvicorn app.main:app --reload
```

```sh
cd frontend
npm run dev
```

- App: http://localhost:5173
- API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/api/health

## Test

```sh
cd backend
.venv/bin/pytest
```

The tests use `TEST_DATABASE_URL` and refuse to run if its database name is the same as the development one. They create the tables themselves, so the test database needs no migration.

GitHub Actions runs the tests and builds the frontend on every pull request.

## Project documents

The [mission](specs/mission.md), [tech stack](specs/tech-stack.md) and [roadmap](specs/roadmap.md) are in `specs/`.
