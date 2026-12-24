# Study Planner

A web app for tracking study tasks and asking questions about your own study notes.

Built with FastAPI, React and PostgreSQL. So far it contains the project skeleton: a page that shows whether the backend and database are working.

## What you need

- Python 3.15
- Node.js 24
- PostgreSQL 19, running locally

The commands below are for macOS and Linux. Run each block from the project's root folder.

## Set up

### 1. Create the databases

One is for development and one is only for tests.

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

### 3. Frontend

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

The tests use `TEST_DATABASE_URL` and refuse to run if it points to the development database.

GitHub Actions runs the tests and builds the frontend on every pull request.

## Project documents

The [mission](specs/mission.md), [tech stack](specs/tech-stack.md) and [roadmap](specs/roadmap.md) are in `specs/`.
